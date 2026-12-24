"""Gate of Addendum 7 (vnsoc.analysis.addendum7_gate), the schema fixtures and the frame factory of its tests
(tests/addendum7_frames.py). Written by an AI agent (Claude) on 24 December 2026; no person has checked these tests.
Every test works in a throw-away root with synthetic answers: no answer of a model is read, the real prereg/ folder
and the real registry are never written, and configs/addendum7.yaml is not created in the repository."""
import ast
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

import addendum7_frames as a7
from vnsoc import numbers
from vnsoc.analysis import addendum7_gate as gate
from vnsoc.analysis import atom_rules as ar
from vnsoc.analysis import build_frame as bf
from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import extension as ax
from vnsoc.analysis import sensitivity_m2 as sm
from vnsoc.run import filing7

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "review" / "method_upgrade_2026-12-23" / "addendum7_draft_stored.md"
frozen_data = pytest.mark.skipif(not a7.have_frozen(), reason="cần dữ liệu đóng băng")
H = {c: c * 64 for c in "abcdef"}

# an invented module of the plan's shape: module, driver, test; the driver calls the gate
DEMO = "a7demo"
DRIVER = '''"""Synthetic driver of a test of the gate."""
from vnsoc import numbers
from vnsoc.analysis import addendum7_gate as gate


def run(root, **kw):
    return gate.require_filed(root, **kw)


def ext(root, out, rerun=None):
    return gate.extension_gate(out, rerun, root)


def put(root, key):
    numbers.put(key, 1, "1", note="synthetic", root=root)
'''


def demo_files(name: str = DEMO, driver: str = DRIVER) -> dict:
    mod, drv, test = gate.module_files(name)
    return {mod: f"# synthetic module {name}\n", drv: driver, test: f"# synthetic test of {name}\n"}


def load(path: Path):
    spec = importlib.util.spec_from_file_location(f"{path.stem}_synthetic_driver", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_into(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))
    return load(path)


def driver(root: Path, name: str = DEMO):
    return load(root / gate.module_files(name)[1])


GUARDED = (gate.HASH_LIST, gate.AMENDMENTS, gate.RECORD, "/".join(a7.REGISTRY))


def repository_state() -> dict:
    return {f: (filing7.sha256(ROOT / f) if (ROOT / f).is_file() else None) for f in GUARDED}


@pytest.fixture(autouse=True)
def repository_files_untouched():
    """No test of this file creates or changes the hash list, the amendments file, the filing record or the registry
    of the repository. Only the author creates the record; the hash list is written once, at filing."""
    before = repository_state()
    yield
    assert repository_state() == before


def refused(fn, *a, **kw) -> gate.Refused:
    with pytest.raises(gate.Refused) as e:
        fn(*a, **kw)
    assert isinstance(e.value, filing7.NotFiled7) and str(e.value).startswith(f"TỪ CHỐI [{e.value.gate}]")
    return e.value


@pytest.fixture
def root(tmp_path):
    return a7.make_root(tmp_path / "root", files=demo_files())


# ------------------------------------------------------------------ section 7 of the addendum draft
def draft_tables() -> list[tuple[str, tuple]]:
    """(title, files) of every table of section 7 of the draft: the bold sentence before it, the first cell of
    each row."""
    text = DRAFT.read_text(encoding="utf-8")
    body = text[text.index("## 7. Files and hashes"):text.index("## 8. What this addendum does not cover")]
    out: list[tuple[str, list]] = []
    for line in body.splitlines():
        if line.startswith("**"):
            out.append((line[2:line.index("**", 2)], []))
        elif line.startswith("| `") and out:
            out[-1][1].append(line.split("`")[1])
    return [(t, tuple(f)) for t, f in out if f]


def test_files_constant_equals_the_tables_of_the_draft():
    assert [(title, files) for _, title, files in gate.FILES] == draft_tables()
    every = [f for _, _, files in gate.FILES for f in files]
    assert len(every) == len(set(every)) == 39 and every[0] == gate.HASH_LIST == "configs/addendum7.yaml"
    assert gate.listed_files() == tuple(every[1:])                    # a list cannot hold its own SHA-256
    assert gate.AMENDMENTS not in every and gate.RECORD not in every
    for m in gate.MODULES:                                            # the naming rule of the plan, section 0
        assert set(gate.module_files(m)) <= set(every)
    assert len({g for g, _, _ in gate.FILES}) == 4


def test_names_and_rules_of_the_gate_are_those_of_the_draft():
    text = " ".join(DRAFT.read_text(encoding="utf-8").split())
    for name in (gate.HASH_LIST, gate.AMENDMENTS, gate.RECORD, gate.SUMMARY, gate.GATE, "--rerun REASON",
                 "(file, old SHA-256, new SHA-256, DECISIONS number, reason, date)",
                 "it calls `filing7.require_filed`, then `filing7.require_hashes` with the hash list of "
                 "`configs/addendum7.yaml` and with the calling module, its driver and the gate as `need`",
                 "The gate accepts the amended hash and prints the entry",
                 "This file is not in the hash list"):
        assert name in text, name
    assert gate.AMENDMENT_FIELDS == ("file", "old_sha256", "new_sha256", "decision", "reason", "date")
    for which in ("main", "frozen"):                                  # the frames of the plan, section 0
        assert gate.FRAMES[which] in (ROOT / "review" / "method_upgrade_2026-12-23"
                                      / "stored_upgrades_spec_v2.md").read_text(encoding="utf-8")
    assert gate.FRAMES["extension"].startswith("data/processed/analysis_extension/")


def test_gate_makes_no_registry_call():
    tree = ast.parse((ROOT / gate.GATE).read_text(encoding="utf-8"))
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    attrs = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    mods = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    mods |= {f"{n.module}.{a.name}" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) for a in n.names}
    assert "numbers" not in names and "put" not in attrs and not any("numbers" in m for m in mods)
    assert "vnsoc.run.filing7" in mods and "vnsoc.run.filing" not in mods     # the primitives are used, not copied


# ------------------------------------------------------------------ commands: hashes, check
def test_hash_list_is_written_in_the_layout_filing7_reads(tmp_path, capsys):
    r = a7.make_root(tmp_path, full=True, filed=False)
    filing7.hash_list_path(r).unlink()
    text = gate.hash_list_text(r)
    listed = filing7.listed_hashes(yaml.safe_load(text))
    assert tuple(listed) == gate.listed_files() and gate.HASH_LIST not in listed and gate.AMENDMENTS not in listed
    assert all(listed[f] == filing7.sha256(r / f) for f in listed) and text == gate.hash_list_text(r)
    assert not filing7.hash_list_path(r).exists()                     # printing writes nothing
    assert gate.main(["hashes", "--root", str(r)]) == 0 and not filing7.hash_list_path(r).exists()
    assert gate.main(["hashes", "--write", "--root", str(r)]) == 0
    data = filing7.hash_list_path(r).read_bytes()
    assert data == text.encode("utf-8") and b"\r" not in data and "đã ghi" in capsys.readouterr().out
    assert gate.read_hash_list(r) == listed
    assert gate.main(["hashes", "--write"], root=r) == 0 and "không đổi" in capsys.readouterr().out


def test_hashes_refuses_when_a_listed_file_is_missing(tmp_path, capsys):
    r = a7.make_root(tmp_path, full=True, filed=False)
    gone = [gate.module_files("blindspot")[0], "results/tables/size_extension.csv"]
    for f in gone:
        (r / f).unlink()
    filing7.hash_list_path(r).unlink()
    e = refused(gate.hash_list_text, r)
    assert e.gate == "hashes" and all(f in str(e) for f in gone)
    assert gate.main(["hashes", "--write", "--root", str(r)]) == 1 and not filing7.hash_list_path(r).exists()
    assert "TỪ CHỐI [hashes]" in capsys.readouterr().out


def test_hash_list_is_not_written_again_after_the_filing_record(tmp_path, capsys):
    r = a7.make_root(tmp_path, full=True, filed=False)
    assert gate.write_hash_list(r)["written"]                         # before filing the list follows the files
    (r / gate.GATE).write_text("# mã đã sửa trước khi nộp\n", encoding="utf-8")
    w = gate.write_hash_list(r)
    assert w["written"] and w["files"] == 38
    add = filing7.addendum_path(r)
    add.write_text(f"văn bản; {w['sha256']}", encoding="utf-8")
    filing7.write_record(r, a7.URL, a7.FILED_AT)
    before = filing7.hash_list_path(r).read_bytes()
    assert gate.write_hash_list(r) == w | {"written": False}          # the same list: nothing to write
    (r / gate.GATE).write_text("# mã đã sửa sau khi nộp\n", encoding="utf-8")
    assert refused(gate.write_hash_list, r).gate == "filed"
    assert gate.main(["hashes", "--write", "--root", str(r)]) == 1
    assert filing7.hash_list_path(r).read_bytes() == before
    filing7.hash_list_path(r).unlink()                                # a deleted list is not made again either
    assert refused(gate.write_hash_list, r).gate == "filed" and not filing7.hash_list_path(r).exists()
    capsys.readouterr()


def test_check_prints_each_mismatch(tmp_path, capsys):
    r = tmp_path
    assert gate.check(r)["mismatches"] == [f"{gate.HASH_LIST}: chưa có danh sách băm"]
    a7.make_root(r, full=True, filed=False)
    w = gate.write_hash_list(r)
    res = gate.check(r)                                               # the synthetic text names another list
    assert len(res["mismatches"]) == 1 and "không chứa SHA-256" in res["mismatches"][0]
    filing7.addendum_path(r).write_text(f"văn bản; {w['sha256']}", encoding="utf-8")
    assert gate.check(r)["mismatches"] == [] and gate.main(["check", "--root", str(r)]) == 0
    assert "0 chỗ lệch" in capsys.readouterr().out
    changed, gone, dropped = gate.GATE, "results/tables/decoy_balance.csv", gate.module_files("h4_signals")[1]
    (r / changed).write_text("# đã sửa\n", encoding="utf-8")
    (r / gone).unlink()
    lp = filing7.hash_list_path(r)
    text = "".join(x for x in lp.read_text(encoding="utf-8").splitlines(keepends=True) if dropped not in x)
    lp.write_text(text + f'extra:\n  docs/other.md: "{H["a"]}"\n', encoding="utf-8")
    got = gate.check(r)["mismatches"]
    for part in (f"{changed}: SHA-256", f"{gone}: thiếu tệp", f"{dropped}: có trong mục 7 nhưng không có",
                 "docs/other.md: có trong", "docs/other.md: thiếu tệp", "không chứa SHA-256"):
        assert sum(part in x for x in got) == 1, part
    assert len(got) == 6 and gate.main(["check"], root=r) == 1
    out = capsys.readouterr().out
    assert out.count("LỆCH: ") == 6 and "6 chỗ lệch" in out and "chưa có (Addendum 7 chưa nộp)" in out


def test_check_reads_the_record_and_the_amendments(tmp_path):
    r = a7.make_root(tmp_path, full=True, filed=False)
    w = gate.write_hash_list(r)
    filing7.addendum_path(r).write_text(f"văn bản; {w['sha256']}", encoding="utf-8")
    filing7.write_record(r, a7.URL, a7.FILED_AT)
    assert gate.check(r) == {"mismatches": [], "notes": gate.check(r)["notes"]}
    assert any("khớp văn bản" in n for n in gate.check(r)["notes"])
    old = filing7.sha256(r / gate.GATE)
    (r / gate.GATE).write_text("# sửa lỗi sau khi nộp\n", encoding="utf-8")
    assert len(gate.check(r)["mismatches"]) == 1
    entry = {"file": gate.GATE, "old_sha256": old, "new_sha256": filing7.sha256(r / gate.GATE), "decision": "D120",
             "reason": "sửa lỗi", "date": "2027-01-05"}
    (r / gate.AMENDMENTS).write_text(yaml.safe_dump({"amendments": [entry]}), encoding="utf-8")
    res = gate.check(r)
    assert res["mismatches"] == [] and any("D120" in n for n in res["notes"])
    filing7.addendum_path(r).write_text("văn bản đã sửa sau khi nộp", encoding="utf-8")
    assert len(gate.check(r)["mismatches"]) == 2                      # the text lost the hash; the record is void


# ------------------------------------------------------------------ require_filed
def test_gate_refuses_without_the_record_and_passes_with_it(tmp_path):
    r = a7.make_root(tmp_path, files=demo_files(), filed=False)
    drv = driver(r)
    assert refused(drv.run, r).gate == "filed"                        # everything is there but the record
    rec = filing7.write_record(r, a7.URL, a7.FILED_AT)
    g = drv.run(r)
    mod, drv_file, _ = gate.module_files(DEMO)
    assert isinstance(g, gate.Passed) and g.root == r.resolve() and g.summary is None
    assert g["addendum_7"] == {k: rec[k] for k in filing7.FIELDS} and g["callers"] == [DEMO]
    assert g["hash_list"] == {"path": gate.HASH_LIST, "sha256": filing7.sha256(filing7.hash_list_path(r))}
    assert g["code"] == {f: filing7.sha256(r / f) for f in (gate.GATE, mod, drv_file)} and g["amendments"] == []
    assert json.loads(json.dumps(g)) == dict(g) and str(r) not in json.dumps(g)      # storable; no path of the machine
    filing7.addendum_path(r).write_text("văn bản đã sửa sau khi nộp", encoding="utf-8")
    assert refused(drv.run, r).gate == "filed"


def test_the_caller_is_read_from_the_stack(root):
    assert refused(gate.require_filed, root).gate == "caller"         # a test is not analysis code
    assert gate.require_filed(root, caller=DEMO)["callers"] == [DEMO]
    assert gate.require_filed(root, caller=[DEMO])["code"] == driver(root).run(root)["code"]
    g = driver(root).run(root, caller="a7demo")                       # named twice: once on the stack, once by hand
    assert g["callers"] == [DEMO]


def test_a_module_missing_from_the_list_is_refused(tmp_path):
    other = demo_files("a7other")
    r = a7.make_root(tmp_path, files=demo_files())
    for rel, text in other.items():                                   # the files exist, the list does not hold them
        (r / rel).parent.mkdir(parents=True, exist_ok=True)
        (r / rel).write_text(text, encoding="utf-8")
    e = refused(driver(r, "a7other").run, r)
    assert e.gate == "hashes" and "không liệt kê" in str(e)
    assert all(f in str(e) for f in gate.module_files("a7other")[:2])
    assert refused(driver(r).run, r, caller="a7other").gate == "hashes"       # a listed driver cannot vouch for it
    assert refused(gate.require_filed, r, caller="strict_partition").gate == "hashes"
    r2 = a7.make_root(tmp_path / "two", files={gate.module_files(DEMO)[1]: DRIVER})    # the driver without its module
    assert gate.module_files(DEMO)[0] in str(refused(driver(r2).run, r2))


def test_every_analysis_file_on_the_stack_is_needed(tmp_path):
    """A driver that reaches the gate through the helper of another module needs its own files as well."""
    helper = 'from vnsoc.analysis import addendum7_gate as gate\n\n\ndef through(root):\n    return gate.require_filed(root)\n'
    outer = ('import importlib.util\n\n\ndef run(root, path):\n'
             '    spec = importlib.util.spec_from_file_location("a7inner_synthetic", path)\n'
             '    mod = importlib.util.module_from_spec(spec)\n    spec.loader.exec_module(mod)\n'
             '    return mod.through(root)\n')
    files = demo_files("a7inner") | demo_files("a7outer", outer)
    files[gate.module_files("a7inner")[0]] = helper
    r = a7.make_root(tmp_path / "both", files=files)
    inner = r / gate.module_files("a7inner")[0]
    assert driver(r, "a7outer").run(r, inner)["callers"] == ["a7inner", "a7outer"]
    r2 = a7.make_root(tmp_path / "inner_only", files=demo_files("a7inner") | {gate.module_files("a7inner")[0]: helper})
    drv = tmp_path / "code" / gate.module_files("a7outer")[1]
    drv.parent.mkdir(parents=True)
    drv.write_text(outer, encoding="utf-8")
    e = refused(load(drv).run, r2, r2 / gate.module_files("a7inner")[0])
    assert e.gate == "hashes" and gate.module_files("a7outer")[1] in str(e)


def test_need_adds_the_data_files_of_a_command(tmp_path):
    part = "data/interim/addendum7/strict_partition_v1.csv"
    r = a7.make_root(tmp_path / "without", files=demo_files())
    e = refused(driver(r).run, r, need=[part])
    assert e.gate == "hashes" and part in str(e)
    r = a7.make_root(tmp_path / "with", files=demo_files() | {part: "atom_id,part\nS-000,clean\n"})
    assert driver(r).run(r, need=[part.replace("/", "\\")])["code"][part] == filing7.sha256(r / part)
    (r / part).write_text("atom_id,part\nS-000,ambiguous\n", encoding="utf-8")       # the set changed after filing
    assert refused(driver(r).run, r, need=[part]).gate == "hashes"


def test_a_listed_file_that_changed_is_refused_even_when_not_needed(tmp_path):
    r = a7.make_root(tmp_path, files=demo_files() | demo_files("a7other"))
    drv = driver(r)
    assert drv.run(r)
    (r / gate.module_files("a7other")[0]).write_text("# đã sửa sau khi nộp\n", encoding="utf-8")
    e = refused(drv.run, r)
    assert e.gate == "hashes" and "khác giá trị" in str(e)
    filing7.hash_list_path(r).unlink()
    assert "chưa có danh sách băm" in str(refused(drv.run, r))
    filing7.hash_list_path(r).write_text("files: [", encoding="utf-8")
    assert refused(drv.run, r).gate == "hashes"


def test_the_running_code_must_be_the_pinned_code(tmp_path):
    """With another root than the repository, the files that run must still have the listed SHA-256."""
    r = a7.make_root(tmp_path / "root", files=demo_files())
    elsewhere = tmp_path / "code" / gate.module_files(DEMO)[1]
    elsewhere.parent.mkdir(parents=True)
    elsewhere.write_bytes(DRIVER.encode("utf-8"))                     # bytes: write_text would change the line ends
    assert load(elsewhere).run(r)["callers"] == [DEMO]                # another copy of the same bytes
    elsewhere.write_bytes((DRIVER + "\n# một dòng thêm sau khi nộp\n").encode("utf-8"))
    e = refused(load(elsewhere).run, r)
    assert e.gate == "hashes" and "đang chạy" in str(e)
    stale = a7.make_root(tmp_path / "stale", files=demo_files() | {gate.GATE: "# cổng cũ\n"})
    e = refused(driver(stale).run, stale)                             # the root pins another gate than the one running
    assert e.gate == "hashes" and gate.GATE in str(e)


# ------------------------------------------------------------------ amendments
def amend(r: Path, rel: str, text: str, **change) -> dict:
    old = filing7.sha256(r / rel)
    (r / rel).write_text(text, encoding="utf-8")
    return {"file": rel, "old_sha256": old, "new_sha256": filing7.sha256(r / rel), "decision": "D120",
            "reason": "sửa lỗi làm tròn", "date": "2027-01-05"} | change


def write_amendments(r: Path, entries, wrap: bool = True) -> None:
    (r / gate.AMENDMENTS).write_text(yaml.safe_dump({"amendments": entries} if wrap else entries,
                                                    allow_unicode=True), encoding="utf-8")


def test_an_amended_hash_is_accepted_and_the_entry_is_printed(root, capsys):
    drv, mod = driver(root), gate.module_files(DEMO)[0]
    first = amend(root, mod, "# mô-đun đã sửa\n")
    assert refused(drv.run, root).gate == "hashes"                    # changed, and no entry yet
    write_amendments(root, [first])
    capsys.readouterr()
    g = drv.run(root)
    out = capsys.readouterr().out
    assert g["amendments"] == [first] and g["code"][mod] == first["new_sha256"] == g.listed[mod]
    assert all(str(v) in out for v in first.values()) and gate.AMENDMENTS in out
    assert gate.read_hash_list(root)[mod] == first["old_sha256"]      # the filed list itself is not touched
    assert gate.AMENDMENTS not in g.listed and gate.AMENDMENTS not in gate.listed_files()
    second = amend(root, mod, "# mô-đun sửa lần hai\n", decision="D121", date="2027-01-09")
    write_amendments(root, [first, second], wrap=False)               # a bare list is read too
    g = drv.run(root)
    assert g["amendments"] == [first, second] and g["code"][mod] == second["new_sha256"]
    assert capsys.readouterr().out.count("SỬA ĐỔI SAU KHI NỘP") == 2
    (root / mod).write_text("# sửa lần ba, không có mục\n", encoding="utf-8")
    assert refused(drv.run, root).gate == "hashes"
    (root / gate.AMENDMENTS).write_text("amendments: []\n", encoding="utf-8")
    assert gate.load_amendments(root) == []


@pytest.mark.parametrize("field", gate.AMENDMENT_FIELDS)
def test_an_amendment_with_a_missing_field_is_refused(root, field):
    drv, mod = driver(root), gate.module_files(DEMO)[0]
    entry = amend(root, mod, "# mô-đun đã sửa\n")
    write_amendments(root, [{k: v for k, v in entry.items() if k != field}])
    e = refused(drv.run, root)
    assert e.gate == "amendments" and field in str(e)
    write_amendments(root, [entry | {field: "  "}])
    assert refused(drv.run, root).gate == "amendments"
    write_amendments(root, [entry])
    assert drv.run(root)["amendments"] == [entry]


def test_an_amendment_of_another_hash_or_of_an_unlisted_file_is_refused(root):
    drv, mod = driver(root), gate.module_files(DEMO)[0]
    entry = amend(root, mod, "# mô-đun đã sửa\n")
    cases = {"old hash is not the listed one": [entry | {"old_sha256": H["a"]}],
             "file is not listed": [entry | {"file": "src/vnsoc/analysis/unlisted.py"}],
             "the hash list itself": [entry | {"file": gate.HASH_LIST}],
             "the amendments file": [entry | {"file": gate.AMENDMENTS}],
             "second entry does not follow the first": [entry, entry],
             "new equals old": [entry | {"new_sha256": entry["old_sha256"]}],
             "not a hash": [entry | {"new_sha256": "abc"}],
             "upper case": [entry | {"new_sha256": entry["new_sha256"].upper()}],
             "no decision number": [entry | {"decision": "sửa nhỏ"}],
             "date": [entry | {"date": "05/01/2027"}],
             "not an entry": ["sửa"]}
    for name, entries in cases.items():
        write_amendments(root, entries)
        assert refused(drv.run, root).gate == "amendments", name
    (root / gate.AMENDMENTS).write_text("amendments: 3\n", encoding="utf-8")
    assert refused(drv.run, root).gate == "amendments"
    (root / gate.AMENDMENTS).write_text("amendments: [", encoding="utf-8")
    assert refused(drv.run, root).gate == "amendments"
    write_amendments(root, [entry | {"new_sha256": H["b"]}])          # an entry that the file does not match
    assert refused(drv.run, root).gate == "hashes"
    write_amendments(root, [entry])
    assert drv.run(root)["code"][mod] == entry["new_sha256"]


def test_a_hash_list_that_holds_the_amendments_file_is_refused(tmp_path):
    r = a7.make_root(tmp_path, files=demo_files() | {gate.AMENDMENTS: "amendments: []\n"})
    e = refused(driver(r).run, r)
    assert e.gate == "hashes" and gate.AMENDMENTS in str(e)


# ------------------------------------------------------------------ summary, run once, the three in order
def summary(r: Path, data) -> Path:
    p = r / gate.SUMMARY
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
    return p


GOOD = {"rerun": None, "confirmatory": {"core_models": ["m1", "m2"], "E1": {"supported": False}}, "secondary": {}}


def test_require_summary(tmp_path):
    assert refused(gate.require_summary, tmp_path).gate == "summary"
    for bad in ("{", "[]", json.dumps({"confirmatory": {}}), json.dumps({"confirmatory": [], "secondary": {}})):
        summary(tmp_path, bad)
        assert refused(gate.require_summary, tmp_path).gate == "summary"
    summary(tmp_path, GOOD)
    assert gate.require_summary(tmp_path) == GOOD and gate.core_models(GOOD) == ["m1", "m2"]
    for bad in ({}, {"confirmatory": {}}, {"confirmatory": {"core_models": []}}, {"confirmatory": {"core_models": 9}}):
        assert refused(gate.core_models, bad).gate == "summary"


def test_run_once(tmp_path):
    out = tmp_path / "results" / "extension" / "rows.json"
    first = gate.run_once(out)
    assert first == {"rerun": None, "replaces_sha256": None, "earlier": []}
    out.parent.mkdir(parents=True)
    out.write_text(json.dumps({"run_once": first, "rows": 1}), encoding="utf-8")
    for no_reason in (None, "", "   "):
        assert refused(gate.run_once, out, no_reason).gate == "once"
    assert refused(gate.run_once, out, 3).gate == "once"
    second = gate.run_once(out, "  sửa lỗi đọc tệp ")
    assert second == {"rerun": "sửa lỗi đọc tệp", "replaces_sha256": filing7.sha256(out),
                      "earlier": [{"rerun": None, "replaces_sha256": None}]}
    out.write_text(json.dumps({"run_once": second, "rows": 2}), encoding="utf-8")
    third = gate.run_once(out, "lần ba")
    assert third["earlier"] == [{"rerun": None, "replaces_sha256": None},
                                {"rerun": "sửa lỗi đọc tệp", "replaces_sha256": second["replaces_sha256"]}]
    out.write_text("a,b\n1,2\n", encoding="utf-8")                    # an output that is not JSON: nothing to carry on
    assert gate.run_once(out, "lý do") == {"rerun": "lý do", "replaces_sha256": filing7.sha256(out), "earlier": []}
    assert gate.run_once(tmp_path / "new.json", "lý do")["rerun"] == "lý do"


def test_extension_gate_checks_filed_then_summary_then_once(tmp_path):
    r = a7.make_root(tmp_path, files=demo_files(), filed=False)
    drv, out = driver(r), "results/extension/demo.json"
    (r / out).parent.mkdir(parents=True)
    (r / out).write_text("{}", encoding="utf-8")                      # all three fail: the first one is named
    assert refused(drv.ext, r, out).gate == "filed"
    filing7.write_record(r, a7.URL, a7.FILED_AT)
    assert refused(drv.ext, r, out).gate == "summary"
    summary(r, GOOD | {"rerun": "lý do của lần chạy đã đăng ký"})
    assert refused(drv.ext, r, out).gate == "once"
    assert refused(drv.ext, r, r / out, " ").gate == "once"
    g = drv.ext(r, out, "sửa lỗi")
    assert g["run_once"] == {"rerun": "sửa lỗi", "replaces_sha256": filing7.sha256(r / out), "earlier": []}
    assert g["summary"] == {"path": gate.SUMMARY, "sha256": filing7.sha256(r / gate.SUMMARY),
                            "core_models": ["m1", "m2"], "rerun": "lý do của lần chạy đã đăng ký"}
    assert g.summary["confirmatory"]["E1"] == {"supported": False} and g["callers"] == [DEMO]
    (r / out).unlink()
    assert drv.ext(r, out)["run_once"]["rerun"] is None               # a first run needs no reason
    summary(r, {"confirmatory": {"E1": {}}, "secondary": {}})         # no core models: not a run of E1
    assert refused(drv.ext, r, out).gate == "summary"
    (r / gate.SUMMARY).unlink()
    assert refused(drv.ext, r, out).gate == "summary"
    filing7.record_path(r).unlink()
    assert refused(drv.ext, r, out).gate == "filed"


# ------------------------------------------------------------------ schema fixtures
@pytest.mark.parametrize("name", ["main", "frozen"])
def test_schema_fixture_equals_the_real_file(name):
    """pyarrow.parquet.read_schema reads the footer of the file; no row of an answer is read."""
    fx = a7.fixture(f"{name}_frame")
    assert fx["source"] == gate.FRAMES[name] and "No row was read" in fx["_note"]
    assert fx["n_columns"] == len(fx["columns"]) == 98
    p = ROOT / gate.FRAMES[name]
    if not p.is_file():
        pytest.skip(f"chưa có {gate.FRAMES[name]}")
    assert a7.schema_of(p) == fx["columns"]


RUN_RECORD = ("run_id", "model", "model_version", "date", "atom_id", "question_id", "format", "language", "condition",
              "sample_idx", "temperature", "decoding", "max_tokens", "tokens_in", "tokens_out", "finish_reason",
              "logprob", "retrieved_ids", "raw_output", "backend", "engine", "error")      # build_frame.py l.589 to l.600


def test_main_and_frozen_fixtures_have_the_same_columns():
    assert a7.fixture("main_frame")["columns"] == a7.fixture("frozen_frame")["columns"]
    names = [c["name"] for c in a7.fixture("main_frame")["columns"]]
    assert tuple(names[:len(RUN_RECORD)]) == RUN_RECORD and tuple(names[22:37]) == bf._GRADE_KEYS
    for c in cf.REQUIRED + ("parsed", "in_h1", "s1", "s2", "s3", "group_signal", "errata", "value_kind"):
        assert c in {x["name"] for x in a7.fixture("main_frame")["columns"]}, c


@frozen_data
def test_extension_fixture_is_what_the_registered_code_writes():
    fx = a7.fixture("extension")
    assert "did NOT exist" in fx["_note"] and "synthetic" in fx["_note"]
    for kind in ("frame", "outcomes"):
        assert fx[kind]["source"] == gate.FRAMES["extension" if kind == "frame" else kind]
        assert all(c["derived"] for c in fx[kind]["columns"])
    plain = {k: [{x: c[x] for x in ("name", "arrow", "pandas")} for c in fx[k]["columns"]] for k in ("frame", "outcomes")}
    full = {k: [{"name": c["name"], "arrow": c.get("arrow_complete", c["arrow"]),
                 "pandas": c.get("pandas_complete", c["pandas"])} for c in fx[k]["columns"]]
            for k in ("frame", "outcomes")}
    assert a7.derive_extension_schema(True) == plain                  # some answers without a label
    assert a7.derive_extension_schema(False) == full                  # every answer has a label
    h1 = len(a7.item_ids(a7.frozen(), "h1"))                          # the fixture was derived on eight items; the
    assert a7.derive_extension_schema(True, n_items=h1) == plain      # extension uses all H1 items: the same types
    assert a7.derive_extension_schema(False, n_items=h1) == full
    assert [c["name"] for c in fx["frame"]["columns"]] == [c["name"] for c in a7.fixture("main_frame")["columns"]]
    assert [c["name"] for c in fx["outcomes"]["columns"]] == [
        "model", "atom_id", "condition", "language", "conflict_family", "graded", "truncated", "moh", "foreign",
        "foreign_s", "decoy_k", "decoy_ks", "net_s", "k_foreign", "wrong", "abstain", "cued"]


def assert_extension_columns(got: list[dict], kind: str) -> None:
    """A written extension table ('frame' or 'outcomes') against extension_schema.json: the same columns in the same
    order; the same type in the file wherever the fixture does not say that the type depends on the rows."""
    want = a7.fixture("extension")[kind]["columns"]
    assert [c["name"] for c in got] == [c["name"] for c in want]
    for i, (g, w) in enumerate(zip(got, want)):
        if "depends_on_rows" in w:
            continue
        # a column of the run record (the first 22) in which no row has a value has no type in the file
        empty = {"null"} if kind == "frame" and i < len(RUN_RECORD) else set()
        assert g["arrow"] in {w["arrow"], w.get("arrow_complete")} | empty, g["name"]


@pytest.mark.parametrize("kind", ["frame", "outcomes"])
def test_real_extension_table_has_the_fixture_columns_once_it_exists(kind):
    """Not run before the extension is graded. Footer only: no row is read."""
    p = ROOT / gate.FRAMES["extension" if kind == "frame" else kind]
    if not p.is_file():
        pytest.skip("bảng mở rộng chưa có (chưa chấm)")
    assert_extension_columns(a7.schema_of(p), kind)


# ------------------------------------------------------------------ the frame factory
@pytest.fixture(scope="module")
def small():
    return a7.small_frozen(n_items=240, n_families=160, n_guidelines=24, seed=3)


def written_schema(tmp_path, df, kind) -> list[dict]:
    return a7.schema_of(a7.write_frame(df, tmp_path / f"{kind}.parquet", kind))


def test_small_set_has_the_structure_of_the_item_set(small):
    m = small.meta
    assert len(m) == 240 and m["in_h1"].all() and m["in_h4"].all() and m["in_h3"].all()
    assert m["conflict_family"].nunique() == 160 and m["guideline"].nunique() == 24
    assert set(m["k_foreign"]) == {1, 2} and m["has_decoy"].all() and (m["conflict_status"] == "conflict").all()
    assert [c for c in m.columns if c != "atom_id"] == [c["name"] for c in a7.fixture("main_frame")["columns"][37:87]]
    idx = a7.strict_index(small)
    flagged = {a for a in m.index if ar.foreign_matches_moh_elsewhere(small.atoms[a], idx)}
    assert 40 < len(flagged) < 110 and flagged == {a for a in m.index if f"S-E-{a[2:]}" in small.atoms}


def test_main_frame_has_the_fixture_schema(small, tmp_path):
    d = a7.main_frame(fz=small, cells=a7.MAIN_CELLS, seed=1)
    fx = a7.fixture("main_frame")["columns"]
    assert written_schema(tmp_path, d, "main") == fx
    assert list(d.columns) == [c["name"] for c in fx]
    kinds = {c["name"]: c["pandas"] for c in fx}
    assert {c: str(t) for c, t in d.dtypes.items()} == kinds
    assert all(isinstance(v, list) for v in d["parsed"]) and all(isinstance(v, list) for v in d["retrieved_ids"])
    empty = a7.main_frame(fz=small, error=0, pending=0, abstain=0, api_models=(), seed=1)    # no missing answer:
    assert written_schema(tmp_path, empty, "main") == fx and empty["label"].notna().all()    # the same types
    fr = a7.frozen_frame(d, relabel=0.2, seed=2)
    assert written_schema(tmp_path, fr, "frozen") == a7.fixture("frozen_frame")["columns"]
    moved = fr["label"].ne(d["label"]) & d["label"].notna()
    assert 0.05 < moved.mean() < 0.25 and (fr.loc[moved, "label"] == 5).all() and d.loc[moved, "label"].isin([2, 4]).all()
    assert (fr["run_id"] == d["run_id"]).all() and (fr["parsed"] == d["parsed"]).all()


def test_value_domains_of_the_main_frame(small):
    d = a7.main_frame(fz=small, cells=a7.MAIN_CELLS + a7.MCQ_CELLS, seed=1)
    assert set(d["model"]) == set(bf.MAIN_MODELS) | {"claude_haiku_5_5"}
    assert set(d["condition"]) == {"A0", "A1", "A2", "A3"} and set(d["language"]) == {"vi", "en"}
    assert set(d["format"]) == {"short"}                              # the invented set has no multiple-choice question
    assert set(d["label"].dropna()) == {1, 2, 4, 5, 6} and set(d["label_name"].dropna()) <= set(a7.LABELS.values())
    assert d["raw_output"].str.startswith(a7.SYNTHETIC).all() and d["run_id"].is_unique
    api = d["model"].eq("claude_haiku_5_5")
    assert d.loc[api, "decoding"].eq("provider_default").all() and d.loc[api, "temperature"].isna().all()
    assert d.loc[~api, "decoding"].eq("registered").all() and d.loc[~api, "temperature"].eq(0).all()
    assert set(d.loc[api, "condition"]) == {"A0", "A1"} and d.loc[api, "logprob"].isna().all()
    a2 = d["condition"].eq("A2")
    assert set(d.loc[a2, "group_signal"].dropna()) == set(cf.RQ3_GROUPS) and d.loc[~a2, "group_signal"].isna().all()
    assert d.loc[a2 & d["label"].notna(), ["s1", "s2", "s3"]].isin([0.0, 1.0]).all().all()
    err = d["error"].notna()
    assert err.any() and d.loc[err, "label"].isna().all() and d["needs_llm_pending"].any()
    assert d.loc[d["decoy_match"].eq(True), "label"].eq(5).all() and d["truncated"].any()
    assert set(d["side"]) == {"", "foreign", "decoy"}
    conf = bf.confirmatory_frame(d)
    assert set(conf["model"]) == set(bf.MAIN_MODELS)


def test_synthetic_answers_follow_the_planted_rates(small):
    ids = a7.item_ids(small, "h1")
    high = set(ids[::2])
    cells = (("A1", "vi", "short"), ("A1", "en", "short"))
    keep = {"moh": 0.9, "doc": 0.8, "decoy": 0.2, "undoc": 0.3}
    d = a7.main_frame(fz=small, cells=cells, api_models=(), seed=11, moh=0.3, decoy=0.10, abstain=0.0, error=0.0,
                      pending=0.0, superseded=0.0, foreign={a: 0.4 for a in high}, keep_en=keep,
                      model_effect={"qwen3_8b": 0.5})
    vi = d[d["language"].eq("vi")]
    assert len(vi) == 3 * len(ids) and vi["label"].notna().all()
    f4 = vi["label"].eq(4)
    assert not f4[~vi["atom_id"].isin(high)].any()                    # an item outside the mapping: rate 0
    by = f4[vi["atom_id"].isin(high)].groupby(vi["model"]).mean()
    assert by["qwen3_8b"] == pytest.approx(0.2, abs=0.08) and by["sailor2_8b"] == pytest.approx(0.4, abs=0.09)
    assert vi["decoy_match"].mean() == pytest.approx(0.10, abs=0.035)
    assert vi["label"].isin([1, 2]).mean() == pytest.approx(0.3, abs=0.05)
    en = d[d["language"].eq("en")].set_index(["model", "atom_id"])
    v = vi.set_index(["model", "atom_id"])
    same = pd.Series([a == b for a, b in zip(v["parsed"], en["parsed"].reindex(v.index))], index=v.index)
    group = pd.Series(np.select([v["label"].isin([1, 2]), v["label"].isin([3, 4]), v["decoy_match"].eq(True)],
                                ["moh", "doc", "decoy"], "undoc"), index=v.index)
    got = same.groupby(group).mean()
    for g, want in keep.items():
        assert got[g] == pytest.approx(want, abs=0.12), g
    # a label-4 answer states a conflicting foreign value of its item; the strict rule flags it exactly when that
    # value is an MoH value elsewhere
    idx = a7.strict_index(small)
    strict = sm.label4_strict(vi, small.atoms, index=idx)
    rows = vi[f4]
    for (_, row), s in zip(rows.iterrows(), strict[f4]):
        j = [a7.value_repr(small, row["atom_id"], "foreign", k) for k in range(row["k_foreign"])].index(row["parsed"][0])
        hits = ar.foreign_matches_moh_elsewhere(small.atoms[row["atom_id"]], idx)
        assert s is (not (hits and j == 0)) and row["foreign_systems"] and row["foreign_sources"]
    assert strict[f4].eq(False).sum() > 10 and strict[f4].eq(True).sum() > 10 and strict[~f4].isna().all()
    assert sm.decoy_strict(vi, small.atoms, index=idx)[vi["decoy_match"].eq(True)].eq(True).all()
    assert a7.value_repr(small, ids[0], "decoy") and a7.value_repr(small, ids[0], "superseded") is None
    assert a7.value_repr(small, ids[0], "other", 0) != a7.value_repr(small, ids[0], "other", 1)


def test_registered_functions_run_on_the_synthetic_main_frame(small):
    d = a7.main_frame(fz=small, seed=4, foreign=0.25, decoy=0.03)
    conf = bf.confirmatory_frame(d)
    h = cf.h1_delta(conf, n_boot=300)
    assert h["n_atoms"] == 240 and h["n_clusters"] == 160 and h["delta"] > 0.05 and h["ci_lo"] < h["delta"] < h["ci_hi"]
    assert cf.h1_delta(conf, n_boot=300, cluster_by="guideline")["n_clusters"] == 24
    r = cf.h4_risk_ratio(conf, n_boot=300)
    assert r["n_clusters"] == 24 and np.isfinite(r["rr"]) and r["rr"] > 1


@frozen_data
def test_main_frame_on_the_real_items(tmp_path):
    """Synthetic answers on the real item ids, families and guidelines, so that a partition by items joins."""
    fz = a7.frozen()
    ids = a7.item_ids(fz, "h1")
    assert len(ids) == 242 and len(a7.item_ids(fz, "h4")) == 1285 and len(a7.item_ids(fz, "runset")) == 1446
    kinds = fz.meta.loc[ids, "value_kind"]
    pick = [kinds.index[kinds.eq(k)][0] for k in ("num", "bp", "drugs", "cat", "schedule")] + ids[:25]
    pick = list(dict.fromkeys(pick))
    d = a7.main_frame(pick, cells=a7.MAIN_CELLS + a7.MCQ_CELLS, seed=2)
    assert written_schema(tmp_path, d, "main") == a7.fixture("main_frame")["columns"]
    assert set(d["atom_id"]) == set(pick) and set(d["format"]) == {"short", "mcq"} and d["in_h1"].all()
    meta = fz.meta.loc[d["atom_id"]]
    for c in ("conflict_family", "guideline", "k_foreign", "value_kind"):
        assert (d[c].to_numpy() == meta[c].to_numpy()).all(), c
    short = d[d["format"].eq("short") & d["label"].isin([1, 2, 3, 4, 5])]
    assert all(len(p) == 1 and bf.value_from_repr(p[0]) is not None for p in short["parsed"])
    assert (d.loc[d["format"].eq("mcq"), "parsed"].map(len) == 0).all() and d.loc[d["format"].eq("mcq"), "k_mcq"].gt(0).any()
    with pytest.raises(ValueError, match="ngoài tập chạy"):
        a7.item_ids(fz, ["S-000"])
    keys = a7.cue_keys(fz, pick)
    assert all("|" in keys[a] for a in pick)


def test_extension_tables_have_the_fixture_schema(small, tmp_path):
    fx = a7.fixture("extension")
    models = a7.extension_models("core")[:3] + a7.extension_models("medical")[:1]
    frame, out = a7.extension_tables(fz=small, models=models, seed=6, pull=0.6)
    raw_frame, raw_out = a7.extension_tables(fz=small, models=models, seed=6, pull=0.6, raw=True)
    assert out.equals(a7.as_read(ax.outcomes(raw_frame, small, a7.cue_keys(small, a7.item_ids(small)))))
    assert raw_out.equals(ax.outcomes(raw_frame, small, a7.cue_keys(small, a7.item_ids(small))))
    for kind, d in (("extension", frame), ("outcomes", out)):
        want = fx["frame" if kind == "extension" else kind]["columns"]
        got = written_schema(tmp_path, d, kind)
        assert [(c["name"], c["arrow"]) for c in got] == [(c["name"], c["arrow"]) for c in want], kind
    assert set(zip(frame["condition"], frame["language"])) == {(c, lang) for c, lang, _ in a7.extension_cells()}
    assert len(a7.extension_cells()) == 5 and set(frame["model"]) == set(models) and len(out) == len(frame)
    assert len(a7.extension_models("core")) == 9 and len(a7.extension_models("all")) == 11
    assert frame["group_signal"].isna().all() and (frame["retrieved_ids"].map(len) == 0).all()
    assert (~out["graded"]).any() and out["foreign_s"].le(out["foreign"]).all() and out["foreign_s"].lt(out["foreign"]).any()
    cued = out.groupby("condition")["cued"].mean()
    assert cued["PC"] > cued["A0"] + 0.2                              # the planted pull of the named document
    complete = a7.extension_tables(fz=small, models=models, seed=6, error=0, pending=0)
    for kind, d in (("extension", complete[0]), ("outcomes", complete[1])):
        want = fx["frame" if kind == "extension" else kind]["columns"]
        got = written_schema(tmp_path, d, kind)
        assert [(c["name"], c["arrow"]) for c in got] == [(c["name"], c.get("arrow_complete", c["arrow"]))
                                                          for c in want], kind
    assert complete[1]["graded"].all() and str(complete[0]["label"].dtype) == "int64"
    for tables in ((frame, out), complete):                           # the comparison that the real tables will meet
        for kind, d in zip(("frame", "outcomes"), tables):
            assert_extension_columns(written_schema(tmp_path, d, "extension" if kind == "frame" else kind), kind)
    wrong = written_schema(tmp_path, out.assign(cued=out["cued"].astype(bool)), "outcomes")
    with pytest.raises(AssertionError, match="cued"):
        assert_extension_columns(wrong, "outcomes")
    with pytest.raises(AssertionError):
        assert_extension_columns(written_schema(tmp_path, out.drop(columns=["net_s"]), "outcomes"), "outcomes")
    D = ax.design(ROOT)
    core = [m for m in D["core"] if m in models]
    c = ax.cell(out, "A1", "vi", core)
    c = c[c["graded"]]
    b = ax.balanced(c, c["foreign_s"] - c["decoy_ks"], ax.weights(core, D["developer"]), n_boot=200)
    assert b["n_atoms"] == 240 and b["lo"] < b["estimate"] < b["hi"]
    stub = a7.summary_stub(out, e1_supported=False)
    assert stub["confirmatory"]["core_models"] == core and stub["confirmatory"]["E1"] == {"supported": False}
    assert stub["synthetic"] is True and gate.core_models(stub) == core


# ------------------------------------------------------------------ throw-away roots
def test_make_root_opens_the_gate_and_holds_the_frames(small, tmp_path):
    cells = (("A1", "vi", "short"), ("A1", "en", "short"))
    main = a7.main_frame(fz=small, cells=cells, seed=1)
    tables = a7.extension_tables(fz=small, models=a7.extension_models("core")[:2], seed=1)
    r = a7.make_root(tmp_path / "filed", files=demo_files(), main=main, frozen_main=a7.frozen_frame(main),
                     extension=tables, registry={"ext.e1.supported": a7.registry_entry("yes", "yes")})
    drv = driver(r)
    g = drv.run(r)                                                    # one line opens the gate
    got = gate.read_frame(g, "main")
    assert got.equals(main) and all(isinstance(v, list) for v in got["parsed"])
    assert gate.read_frame(g, "frozen", columns=["run_id", "label", "parsed"]).shape == (len(main), 3)
    assert a7.schema_of(r / gate.FRAMES["main"]) == a7.fixture("main_frame")["columns"]
    assert refused(gate.read_frame, g, "outcomes").gate == "summary"  # extension tables: only after extension_gate
    assert refused(gate.read_frame, g, "extension").gate == "summary"
    out = "results/extension/demo.json"
    e = drv.ext(r, out)
    assert e["summary"]["core_models"] == a7.extension_models("core")[:2] and e.summary["synthetic"] is True
    assert gate.read_frame(e, "outcomes").equals(tables[1]) and gate.read_frame(e, "extension").equals(tables[0])
    (r / out).write_text(json.dumps({"run_once": e["run_once"]}), encoding="utf-8")
    assert refused(drv.ext, r, out).gate == "once" and drv.ext(r, out, "lý do")["run_once"]["rerun"] == "lý do"
    assert a7.read_registry(r)["ext.e1.supported"]["value"] == "yes"
    with pytest.raises(ValueError):
        gate.read_frame(g, "samples")
    for forged in (dict(g), gate.Passed(g), None):                    # only the result of the gate reads a frame
        assert refused(gate.read_frame, forged, "main").gate == "filed"
    (r / gate.FRAMES["main"]).unlink()
    assert refused(gate.read_frame, g, "main").gate == "frame"
    r2 = a7.make_root(tmp_path / "not_filed", files=demo_files(), filed=False, main=main, extension=tables)
    assert refused(driver(r2).run, r2).gate == "filed" and refused(driver(r2).ext, r2, out).gate == "filed"
    assert (r2 / gate.FRAMES["main"]).is_file() and not filing7.record_path(r2).exists()
    r3 = a7.make_root(tmp_path / "no_summary", files=demo_files(), extension=tables, summary=False)
    assert refused(driver(r3).ext, r3, out).gate == "summary"


def test_make_root_copies_the_real_files_of_a_module(tmp_path):
    r = a7.make_root(tmp_path, modules=["extension_companion"], amendments=[])
    listed = gate.read_hash_list(r)
    assert set(listed) == {gate.GATE, *gate.module_files("extension_companion")}
    assert (r / gate.GATE).read_bytes() == (ROOT / gate.GATE).read_bytes()
    assert gate.require_filed(r, caller="extension_companion")["callers"] == ["extension_companion"]
    assert gate.load_amendments(r) == [] and filing7.require_filed(r)["url"] == a7.URL
    drv = a7.load_driver("extension_companion")                       # the driver of the repository, as a module
    assert Path(drv.__file__) == ROOT / gate.module_files("extension_companion")[1] and callable(drv.main)


def test_temp_registry_never_reaches_the_real_registry(tmp_path, monkeypatch):
    before = a7.real_registry_sha256()
    direct = "\n\nfrom vnsoc.numbers import put as direct  # noqa: E402\n\n\ndef put_direct(key):\n    direct(key, 2, '2')\n"
    r = a7.make_root(tmp_path, files=demo_files(driver=DRIVER + direct))
    drv = driver(r)                                                   # `direct` is bound before the patch
    target = a7.temp_registry(monkeypatch, r)
    assert target == r.resolve().joinpath(*a7.REGISTRY) and a7.read_registry(r) == {}
    drv.put(r, "demo.key")
    drv.put(None, "demo.other")                                       # no root given: still the temporary registry
    drv.put(ROOT, "demo.third")                                       # the repository given: still the temporary one
    reg = a7.read_registry(r)
    assert set(reg) == {"demo.key", "demo.other", "demo.third"}
    assert reg["demo.key"]["source"] == gate.module_files(DEMO)[1] and reg["demo.key"]["display"] == "1"
    with pytest.raises(ValueError, match="mã phân tích"):
        numbers.put("demo.test", 1, "1")                              # a test is not analysis code
    assert set(a7.read_registry(r)) == {"demo.key", "demo.other", "demo.third"}
    drv.put_direct("demo.direct")                                     # the real function: its paths() is the root's
    reg = a7.read_registry(r)
    assert set(reg) == {"demo.key", "demo.other", "demo.third", "demo.direct"} and reg["demo.direct"]["value"] == 2
    assert reg["demo.direct"]["source"] == gate.module_files(DEMO)[1]
    repo = load_into(tmp_path / "code" / gate.module_files(DEMO)[1], DRIVER + direct)
    with pytest.raises(ValueError, match="mã phân tích"):             # the real function from a file outside the root:
        repo.put_direct("demo.outside")                               # refused, and nothing is written anywhere
    assert "demo.outside" not in a7.read_registry(r)
    assert a7.real_registry_sha256() == before


# ------------------------------------------------------------------ the examples of INTERFACE.md
INTERFACE = ROOT / "review" / "addendum7_build_2026-12-24" / "INTERFACE.md"


def example(marker: str) -> str:
    """The python block that follows the marker `<!-- marker -->` in INTERFACE.md."""
    text = INTERFACE.read_bytes().decode("utf-8").replace("\r\n", "\n")
    body = text[text.index(f"<!-- {marker} -->"):]
    start = body.index("```python\n") + len("```python\n")
    return body[start:body.index("\n```", start)] + "\n"


def test_the_examples_of_the_interface_file_run(tmp_path, monkeypatch):
    """The driver and the test printed in INTERFACE.md, run as printed: the driver as scripts/analysis/a7example.py
    of a stand-in repository, the test with the names its header imports."""
    if not INTERFACE.is_file():
        pytest.skip("không có INTERFACE.md")
    before = a7.real_registry_sha256()
    repo = tmp_path / "repo"
    mod, drv, test = gate.module_files("a7example")
    for rel, data in ((gate.GATE, (ROOT / gate.GATE).read_bytes()), (mod, b"# module of the example\n"),
                      (drv, example("example-driver").encode("utf-8")),
                      (test, example("example-test").encode("utf-8"))):
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_bytes(data)
    monkeypatch.setattr(a7, "ROOT", repo)                             # where the factory looks for the files of a module
    ns = {"a7": a7, "gate": gate, "pytest": pytest}
    exec(compile(example("example-test"), str(repo / test), "exec"), ns)
    ns["test_main_command_needs_the_filing_record"](tmp_path, monkeypatch)
    out = json.loads((tmp_path / "filed" / "results" / "tables" / "a7example_main.json").read_bytes().decode("utf-8"))
    assert out["gate"]["callers"] == ["a7example"] and set(out["gate"]["code"]) == {gate.GATE, mod, drv}
    assert out["n_items"] == 60 and out["n_answers"] > 0 and out["gate"]["addendum_7"]["url"] == a7.URL
    assert not (tmp_path / "closed" / "results").exists()             # the refused run wrote nothing
    monkeypatch.undo()
    assert a7.real_registry_sha256() == before
