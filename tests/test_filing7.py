"""Deposit gate of Addendum 7 (vnsoc.run.filing7). Written by an AI agent and revised by an AI agent after a review
by two AI agents (review/method_upgrade_2026-12-23/extension_companion_verify.md); no person has checked these tests.
Every test works in a throw-away root: the real prereg/ folder is never read or written."""
import ast
import datetime as dt
import json
import sys
from pathlib import Path

import pytest

from vnsoc.run import engine, filing, filing7

ROOT = Path(__file__).resolve().parents[1]
URL = "https://osf.io/abcde/files/osfstorage/0123456789abcdef"
TIME = "2026-12-20T08:09:13+00:00"                       # after the deposit of Addendum 6, before these tests ran
TIME6 = "2026-12-16T08:09:13+00:00"


def _addendum(root: Path, name: str = "2026-12-25_addendum_7_companion.md", text: str = "văn bản Addendum 7") -> Path:
    d = root / "prereg" / "addenda"
    d.mkdir(parents=True, exist_ok=True)
    p = d / name
    p.write_text(text, encoding="utf-8")
    return p


def _record(root: Path) -> Path:
    return root / "prereg" / "addenda" / filing7.RECORD


def _edit(root: Path, **change) -> None:
    p = _record(root)
    p.write_text(json.dumps(json.loads(p.read_text(encoding="utf-8")) | change), encoding="utf-8")


def _record6(root: Path, filed_at=TIME6) -> None:
    d = root / "prereg" / "addenda"
    d.mkdir(parents=True, exist_ok=True)
    (d / filing7.RECORD_6).write_text(json.dumps({"filed_at": filed_at, "url": "https://osf.io/abcde"}),
                                      encoding="utf-8")


def test_record_is_created_and_checked(tmp_path):
    with pytest.raises(filing7.NotFiled7, match="chưa có bản ghi"):
        filing7.require_filed(tmp_path)
    add = _addendum(tmp_path)
    with pytest.raises(filing7.NotFiled7, match="chưa có bản ghi"):       # the text alone is not a deposit
        filing7.require_filed(tmp_path)
    rec = filing7.write_record(tmp_path, URL, TIME)
    assert rec["addendum"] == add.name and rec["sha256"] == filing7.sha256(add) and len(rec["sha256"]) == 64
    assert rec["url"] == URL and rec["filed_at"] == TIME and filing7.parse_time(rec["recorded_at"])
    assert filing7.require_filed(tmp_path) == rec == json.loads(_record(tmp_path).read_text(encoding="utf-8"))


def test_refuses_a_wrong_hash(tmp_path):
    add = _addendum(tmp_path)
    filing7.write_record(tmp_path, URL, TIME)
    _edit(tmp_path, sha256="0" * 64)
    with pytest.raises(filing7.NotFiled7, match="SHA-256"):
        filing7.require_filed(tmp_path)
    _record(tmp_path).unlink()
    filing7.write_record(tmp_path, URL, TIME)
    add.write_text("văn bản đã sửa sau khi nộp", encoding="utf-8")         # the text changed after the deposit
    with pytest.raises(filing7.NotFiled7, match="SHA-256"):
        filing7.require_filed(tmp_path)
    add.write_text("văn bản Addendum 7", encoding="utf-8")
    assert filing7.require_filed(tmp_path)["url"] == URL
    _edit(tmp_path, addendum="2026-12-25_addendum_7_other.md")              # a record of another file name
    with pytest.raises(filing7.NotFiled7, match="SHA-256"):
        filing7.require_filed(tmp_path)


@pytest.mark.parametrize("url", [
    "https://example.org/x", "http://osf.io/abcde", "https://osf.io/", "osf.io/abcde",
    "https://osf.io.example.org/abcde", "https://osf.io/abc de", "", None,
    # review: an address without a project id, or with characters that are not printable ASCII
    "https://osf.io//", "https://osf.io/?", "https://osf.io/#", "https://osf.io/abcde\x00",
    "https://osf.io/abcde\u200b", "https://osf.io/abcde\n", "https://osf.io/abcde/tệp", ["https://osf.io/abcde"]])
def test_refuses_a_non_osf_address(tmp_path, url):
    _addendum(tmp_path)
    with pytest.raises(filing7.NotFiled7):
        filing7.write_record(tmp_path, url, TIME)
    assert not _record(tmp_path).exists()
    filing7.write_record(tmp_path, URL, TIME)
    _edit(tmp_path, url=url)                                                # a record edited by hand
    with pytest.raises(filing7.NotFiled7, match="địa chỉ OSF"):
        filing7.require_filed(tmp_path)


@pytest.mark.parametrize("url", ["https://osf.io/abcde", "https://osf.io/s9exr/", URL,
                                 "https://osf.io/abcde?view_only=1", "https://osf.io/abcde#files"])
def test_osf_addresses_that_are_accepted(url):
    assert filing7.is_osf(url)


@pytest.mark.parametrize("names", [(), ("2026-12-25_addendum_7_a.md", "2026-12-26_addendum_7_b.md"),
                                   ("2026-12-25_addendum_7_companion.md", "addendum_7_draft.md")])
def test_refuses_no_or_two_addendum_files(tmp_path, names):
    one = _addendum(tmp_path)
    filing7.write_record(tmp_path, URL, TIME)
    one.unlink()
    for n in names:
        _addendum(tmp_path, n)
    with pytest.raises(filing7.NotFiled7, match=f"thấy {len(names)}"):
        filing7.require_filed(tmp_path)
    _record(tmp_path).unlink()
    with pytest.raises(filing7.NotFiled7, match=f"thấy {len(names)}"):
        filing7.write_record(tmp_path, URL, TIME)
    assert not _record(tmp_path).exists()


@pytest.mark.parametrize("name", ["addendum_7_draft.md", "notes_on_addendum_7.md", "addendum_70_other.md",
                                  "2026-12-25_addendum_70.md", "2026-12-25_ADDENDUM_7.md", "2026-12-25_addendum_7.MD",
                                  "2026-12-25_addendum_7 final.md", "2026-12-25_addendum_7_.md"])
def test_refuses_a_file_name_that_is_not_the_fixed_form(tmp_path, name):
    """Review: drafts and unrelated names were accepted, and the pattern followed the case rules of the file system."""
    _addendum(tmp_path, name)
    with pytest.raises(filing7.NotFiled7, match="dạng"):
        filing7.addendum_path(tmp_path)
    with pytest.raises(filing7.NotFiled7, match="dạng"):
        filing7.write_record(tmp_path, URL, TIME)
    assert not _record(tmp_path).exists()


@pytest.mark.parametrize("name", ["2026-12-25_addendum_7.md", "2026-12-25_addendum_7_companion.md",
                                  "2026-12-25_addendum_7_stored-upgrades_v2.md"])
def test_file_names_that_are_accepted(tmp_path, name):
    p = _addendum(tmp_path, name)
    assert filing7.addendum_path(tmp_path) == p
    (p.parent / "2026-12-25_addendum_7_dir.md").mkdir()                     # a folder is not an addendum text
    assert filing7.addendum_path(tmp_path) == p and filing7.write_record(tmp_path, URL, TIME)["addendum"] == name


def test_refuses_overwriting(tmp_path):
    _addendum(tmp_path)
    first = filing7.write_record(tmp_path, URL, TIME)
    before = _record(tmp_path).read_bytes()
    with pytest.raises(filing7.NotFiled7, match="không ghi đè"):
        filing7.write_record(tmp_path, URL + "x", TIME)
    with pytest.raises(filing7.NotFiled7, match="không ghi đè"):
        filing7.write_record(tmp_path, URL, "2026-12-21T00:00:00+07:00")
    assert _record(tmp_path).read_bytes() == before
    assert filing7.write_record(tmp_path, URL, TIME) == first              # the same deposit again: nothing written
    assert _record(tmp_path).read_bytes() == before
    new = filing7.write_record(tmp_path, URL + "x", TIME, overwrite=True)
    assert new["url"] == URL + "x" and new["replaced"] == first and filing7.require_filed(tmp_path) == new


def test_refuses_overwriting_after_the_text_changed(tmp_path):
    add = _addendum(tmp_path)
    filing7.write_record(tmp_path, URL, TIME)
    add.write_text("văn bản khác", encoding="utf-8")
    with pytest.raises(filing7.NotFiled7, match="không ghi đè"):           # same address and time, another text
        filing7.write_record(tmp_path, URL, TIME)


@pytest.mark.parametrize("t", ["2026-12-20T08:09:13+00:00", "2026-12-20T15:09:13+07:00", "2026-12-20T08:09:13Z",
                               "2026-12-20T08:09+07:00", "2026-12-20T08:09:13.5Z", "2026-12-20T08:09:13.123456-05:00"])
def test_time_with_an_offset_is_accepted(tmp_path, t):
    _addendum(tmp_path)
    assert filing7.write_record(tmp_path, URL, t)["filed_at"] == t
    assert filing7.require_filed(tmp_path)["filed_at"] == t
    assert filing7.parse_time(t).utcoffset() is not None


def test_equal_times_in_two_forms_are_the_same_instant():
    a, b = filing7.parse_time("2026-12-20T08:09:13Z"), filing7.parse_time("2026-12-20T15:09:13.000+07:00")
    assert a == b and filing7.parse_time("2026-12-20T08:09Z") < a


@pytest.mark.parametrize("t", [
    "t", "", None, "2026-12-20", "2026-12-20T08:09:13", "20/12/2026 08:09", "2026-13-40T08:09:13+00:00", "hôm qua",
    # review: forms that only some Python versions read, so that a record could be accepted on one machine only
    "2026-12-20T08:09:13+0000", "20261220T080913+0700", "2026-W51-7T08:09:13+07:00", "2026-12-20T08:09:13 +00:00",
    "2026-12-20T08:09+07", "2026-12-20t08:09:13+00:00", "2026-12-20T08:09:13z", "2026-12-20T08:09:13+25:00",
    "2026-12-20T24:00:00+00:00", "2026-12-20T08:09:13.1234567+00:00", 20261220])
def test_refuses_a_time_without_offset_or_not_in_the_strict_form(tmp_path, t):
    _addendum(tmp_path)
    with pytest.raises(filing7.NotFiled7):
        filing7.write_record(tmp_path, URL, t)
    assert not _record(tmp_path).exists()
    filing7.write_record(tmp_path, URL, TIME)
    _edit(tmp_path, filed_at=t)                                             # a record edited by hand
    with pytest.raises(filing7.NotFiled7):
        filing7.require_filed(tmp_path)


def test_refuses_a_time_of_deposit_in_the_future(tmp_path):
    """Review: 2099-01-01 and 2031-01-01 were accepted as times of deposit."""
    _addendum(tmp_path)
    tomorrow = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=1)).isoformat(timespec="seconds")
    for t in ("2099-01-01T00:00:00+00:00", tomorrow):
        with pytest.raises(filing7.NotFiled7, match="tương lai"):
            filing7.write_record(tmp_path, URL, t)
    assert not _record(tmp_path).exists()
    early = filing7.parse_time("2026-12-19T00:00:00+00:00")
    with pytest.raises(filing7.NotFiled7, match="tương lai"):               # the clock is passed in: no waiting
        filing7.write_record(tmp_path, URL, TIME, now=early)
    rec = filing7.write_record(tmp_path, URL, TIME, now=filing7.parse_time("2026-12-20T08:09:13Z"))   # the same instant
    assert rec["filed_at"] == TIME and filing7.require_filed(tmp_path) == rec
    with pytest.raises(filing7.NotFiled7, match="tương lai"):
        filing7.require_filed(tmp_path, now=early)
    _edit(tmp_path, filed_at="2099-01-01T00:00:00+00:00")                   # a record edited by hand
    with pytest.raises(filing7.NotFiled7, match="tương lai"):
        filing7.require_filed(tmp_path)


def test_refuses_a_time_of_deposit_before_addendum_6(tmp_path):
    """Review: 1999-01-01 and 0001-01-01 were accepted."""
    _addendum(tmp_path)
    _record6(tmp_path)
    assert filing7.addendum6_time(tmp_path) == filing7.parse_time(TIME6)
    for t in ("1999-01-01T00:00:00+00:00", "0001-01-01T00:00:00+00:00", "2026-12-16T08:09:12+00:00"):
        with pytest.raises(filing7.NotFiled7, match="Addendum 6"):
            filing7.write_record(tmp_path, URL, t)
    assert not _record(tmp_path).exists()
    assert filing7.write_record(tmp_path, URL, TIME6)["filed_at"] == TIME6   # the same instant is not earlier
    _edit(tmp_path, filed_at="2026-12-01T00:00:00+00:00")
    with pytest.raises(filing7.NotFiled7, match="Addendum 6"):
        filing7.require_filed(tmp_path)
    _record(tmp_path).unlink()
    _record6(tmp_path, "16/12/2026")                    # the other record is not in the strict form: nothing to compare
    assert filing7.addendum6_time(tmp_path) is None
    assert filing7.write_record(tmp_path, URL, "2026-12-01T00:00:00+00:00")["filed_at"].startswith("2026-12-01")


def test_unreadable_record_is_refused(tmp_path):
    _addendum(tmp_path)
    _record(tmp_path).write_text("{", encoding="utf-8")
    with pytest.raises(filing7.NotFiled7, match="JSON"):
        filing7.require_filed(tmp_path)
    _record(tmp_path).write_text("[]", encoding="utf-8")
    with pytest.raises(filing7.NotFiled7):
        filing7.require_filed(tmp_path)
    with pytest.raises(filing7.NotFiled7, match="không ghi đè"):
        filing7.write_record(tmp_path, URL, TIME)


def test_record_that_is_not_utf8_is_a_refusal_not_a_crash(tmp_path):
    """Review: write_record raised UnicodeDecodeError, against 'every refusal raises NotFiled7'."""
    _addendum(tmp_path)
    _record(tmp_path).write_bytes(b"\xff\xfe{ \x80")
    with pytest.raises(filing7.NotFiled7, match="JSON"):
        filing7.require_filed(tmp_path)
    with pytest.raises(filing7.NotFiled7, match="không ghi đè"):
        filing7.write_record(tmp_path, URL, TIME)
    new = filing7.write_record(tmp_path, URL, TIME, overwrite=True)
    assert "unreadable" in new["replaced"] and filing7.require_filed(tmp_path) == new


def test_the_two_gates_do_not_see_each_other(tmp_path):
    """Addendum 6 and Addendum 7 live in the same folder: each gate finds its own text and its own record only."""
    six = _addendum(tmp_path, "2026-12-16_addendum_6_extension.md", "văn bản Addendum 6")
    seven = _addendum(tmp_path)
    assert filing.addendum_path(tmp_path) == six and filing7.addendum_path(tmp_path) == seven
    assert filing.RECORD != filing7.RECORD and filing7.NotFiled7 is not filing.NotFiled
    assert filing7.RECORD_6 == filing.RECORD
    filing7.write_record(tmp_path, URL, TIME)
    with pytest.raises(filing.NotFiled):                                    # a record of Addendum 7 files nothing else
        filing.require_filed(tmp_path)
    assert filing7.addendum_path(tmp_path) == seven                         # the record is not counted as a text


def test_refuses_an_addendum_7_name_that_the_addendum_6_gate_would_count(tmp_path):
    """Review: with such a name the registered gate of Addendum 6 sees two files and stops the registered study."""
    six = _addendum(tmp_path, "2026-12-16_addendum_6_extension.md", "văn bản Addendum 6")
    bad = _addendum(tmp_path, "2026-12-25_addendum_7_to_addendum_6_companion.md")
    with pytest.raises(filing.NotFiled, match="thấy 2"):                    # what the name does to the registered gate
        filing.addendum_path(tmp_path)
    with pytest.raises(filing7.NotFiled7, match="addendum_6"):
        filing7.addendum_path(tmp_path)
    with pytest.raises(filing7.NotFiled7, match="addendum_6"):
        filing7.write_record(tmp_path, URL, TIME)
    assert not _record(tmp_path).exists()
    bad.unlink()
    seven = _addendum(tmp_path)
    assert filing.addendum_path(tmp_path) == six and filing7.addendum_path(tmp_path) == seven


# ------------------------------------------------------------------ the code pin (hash list)
def _pin(root: Path, files: dict, mention: bool = True) -> dict:
    """Files with their text, a hash list configs/addendum7.yaml of them, and an addendum text that names the list's
    SHA-256 (or not). Returns the parsed list as the driver would pass it."""
    listed = {}
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        listed[rel] = filing7.sha256(p)
    lp = filing7.hash_list_path(root)
    lp.parent.mkdir(parents=True, exist_ok=True)
    lp.write_text("code:\n" + "".join(f"  {k}: {v}\n" for k, v in listed.items()), encoding="utf-8")
    _addendum(root, text=f"văn bản Addendum 7; danh sách băm: {filing7.sha256(lp) if mention else 'chưa có'}")
    return {"code": listed}


def test_listed_hashes_reads_every_group():
    h1, h2 = "a" * 64, "0123456789abcdef" * 4
    data = {"note": "x", "analysis": {"src/a.py": h1, "n": 3, "deep": {"docs\\b.md": h2}},
            "more": [{"src/a.py": h1}], "short": {"src/c.py": "abc"}, "upper": {"src/d.py": "A" * 64},
            "files": [{"path": "src/e.py", "sha256": h2}, {"file": "src/f.py", "sha256": h1, "used_in": "6.1"},
                      {"path": "src/g.py", "sha256": "not a hash"}]}                    # the second layout
    assert filing7.listed_hashes(data) == {"src/a.py": h1, "docs/b.md": h2, "src/e.py": h2, "src/f.py": h1}
    with pytest.raises(filing7.NotFiled7, match="hai giá trị"):
        filing7.listed_hashes({"x": {"src/a.py": h1}, "files": [{"path": "src/a.py", "sha256": h2}]})
    with pytest.raises(filing7.NotFiled7, match="trong repo"):
        filing7.listed_hashes([{"path": "../x", "sha256": h1}])
    assert filing7.listed_hashes(None) == {} and filing7.listed_hashes([]) == {}
    with pytest.raises(filing7.NotFiled7, match="hai giá trị"):
        filing7.listed_hashes({"a": {"src/a.py": h1}, "b": {"src/a.py": h2}})
    for bad in ("/etc/x", "C:/x", "../x", "a/../../x"):
        with pytest.raises(filing7.NotFiled7, match="trong repo"):
            filing7.listed_hashes({bad: h1})


def test_code_pin_is_checked(tmp_path):
    """Review: the gate checked the record against the addendum text only; the code could change after the deposit."""
    _addendum(tmp_path)
    with pytest.raises(filing7.NotFiled7, match="chưa có danh sách băm"):
        filing7.require_hashes(tmp_path, {}, ["src/a.py"])
    files = {"src/a.py": "mã a", "docs/rules.md": "quy tắc"}
    data = _pin(tmp_path, files, mention=False)
    listed = filing7.listed_hashes(data)
    with pytest.raises(filing7.NotFiled7, match="không chứa SHA-256"):      # the text does not name this list
        filing7.require_hashes(tmp_path, listed, ["src/a.py"])
    listed = filing7.listed_hashes(_pin(tmp_path, files))
    got = filing7.require_hashes(tmp_path, listed, ["src/a.py", "docs/rules.md"])
    assert got["files"] == listed and got["hash_list"]["sha256"] == filing7.sha256(filing7.hash_list_path(tmp_path))
    assert got["hash_list"]["path"] == "configs/addendum7.yaml"
    with pytest.raises(filing7.NotFiled7, match="không liệt kê"):           # a file the driver needs is not pinned
        filing7.require_hashes(tmp_path, listed, ["src/a.py", "src/other.py"])
    (tmp_path / "src" / "a.py").write_text("mã a, sửa sau khi nộp", encoding="utf-8")
    with pytest.raises(filing7.NotFiled7, match="khác giá trị"):
        filing7.require_hashes(tmp_path, listed, ["src/a.py"])
    (tmp_path / "src" / "a.py").unlink()
    with pytest.raises(filing7.NotFiled7, match="thiếu tệp"):
        filing7.require_hashes(tmp_path, listed, ["src/a.py"])


def test_code_cannot_change_after_the_deposit(tmp_path):
    """The chain: the record fixes the addendum text, the text fixes the hash list, the list fixes the code."""
    files = {"src/a.py": "mã a"}
    listed = filing7.listed_hashes(_pin(tmp_path, files))
    filing7.write_record(tmp_path, URL, TIME)
    assert filing7.require_filed(tmp_path) and filing7.require_hashes(tmp_path, listed, files)
    (tmp_path / "src" / "a.py").write_text("mã a với một giá trị P thêm vào", encoding="utf-8")
    assert filing7.require_filed(tmp_path)                                  # the record alone does not notice
    with pytest.raises(filing7.NotFiled7, match="khác giá trị"):
        filing7.require_hashes(tmp_path, listed, files)
    new = {"src/a.py": filing7.sha256(tmp_path / "src" / "a.py")}          # the list is edited to follow the code
    filing7.hash_list_path(tmp_path).write_text(f"code:\n  src/a.py: {new['src/a.py']}\n", encoding="utf-8")
    with pytest.raises(filing7.NotFiled7, match="không chứa SHA-256"):
        filing7.require_hashes(tmp_path, new, files)
    add = filing7.addendum_path(tmp_path)                                   # the text is edited to follow the list
    add.write_text(f"văn bản; {filing7.sha256(filing7.hash_list_path(tmp_path))}", encoding="utf-8")
    assert filing7.require_hashes(tmp_path, new, files)
    with pytest.raises(filing7.NotFiled7, match="SHA-256"):                 # and now the record refuses the text
        filing7.require_filed(tmp_path)


def test_module_uses_the_standard_library_only():
    tree = ast.parse((ROOT / "src" / "vnsoc" / "run" / "filing7.py").read_text(encoding="utf-8"))
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            mods.add((node.module or "").split(".")[0])
    assert mods <= set(sys.stdlib_module_names), mods - set(sys.stdlib_module_names)


def test_registered_gate_of_addendum_6_is_unchanged():
    engine.verify_registered("analysis", ROOT, only=["src/vnsoc/run/filing.py"])
