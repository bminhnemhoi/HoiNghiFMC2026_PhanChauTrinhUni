"""Gate of Addendum 7 for the stored-answer analyses S1 to S7 (plan: review/method_upgrade_2026-12-23/
stored_upgrades_spec_v2.md, section 0; addendum draft: addendum7_draft_stored.md, sections 1.3, 1.4 and 7).
Written by an AI agent (Claude) on 24 December 2026; no person has checked this code.

The deposit record and the code pin are those of vnsoc.run.filing7, which is not edited. This module wraps them and
adds what the plan asks of every command:

  require_filed(root, need)       filing7.require_filed, then filing7.require_hashes with the hash list of
                                  configs/addendum7.yaml (an amended hash in the place of the old one) and, as
                                  `need`, this gate plus the module and the driver of every analysis file on the
                                  call stack. A caller does not name itself: the gate reads the stack, so a command
                                  cannot leave its own files out. Called by every command that reads an answer frame
                                  and by every command that writes a registry key
  require_summary(root)           results/extension/summary.json exists and holds the blocks of the registered driver
  run_once(out_path, rerun)       an extension command runs once; a second run needs a stated reason, kept in the
                                  output
  extension_gate(out_path, ...)   the three checks in the fixed order: filed, summary, once
  read_frame(passed, which)       an answer frame, read only with what require_filed returned
  FILES                           the files of section 7 of the addendum, in the order of its four tables
  python -m vnsoc.analysis.addendum7_gate hashes [--write]   the hash list configs/addendum7.yaml
  python -m vnsoc.analysis.addendum7_gate check              the list against the files, one line per mismatch

Amendments (addendum, section 1.3). A listed file may change after filing only through an entry of
configs/addendum7_amendments.yaml:

  amendments:
    - file: src/vnsoc/analysis/blindspot.py
      old_sha256: <64 hexadecimal digits: the listed value, or the new value of the entry before>
      new_sha256: <64 hexadecimal digits>
      decision: D120
      reason: one sentence
      date: 2027-01-05

filing7.require_hashes takes the list as an argument, so the amended list is computed here and passed to it; filing7
is not changed. The amendments file is not in the hash list. An entry with a missing field, with an old hash that is
not the listed one, or for a file that is not listed is refused. Every entry is printed on every pass.

Every refusal raises Refused, a filing7.NotFiled7 whose attribute `gate` names the failed check: filed, caller,
hashes, amendments, summary, once or frame. This module makes no registry call.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from collections.abc import Iterable, Mapping
from pathlib import Path

from vnsoc.paths import paths
from vnsoc.run import filing7

ANALYSIS_DIR = "src/vnsoc/analysis"
DRIVER_DIR = "scripts/analysis"
GATE = f"{ANALYSIS_DIR}/addendum7_gate.py"
HASH_LIST = "/".join(filing7.HASH_LIST)                              # configs/addendum7.yaml
AMENDMENTS = "configs/addendum7_amendments.yaml"
RECORD = "/".join((*filing7.FOLDER, filing7.RECORD))                 # prereg/addenda/addendum_7_filed.json
SUMMARY = "results/extension/summary.json"
SUMMARY_BLOCKS = ("confirmatory", "secondary")                       # written by scripts/analysis/extension.py results
AMENDMENT_FIELDS = ("file", "old_sha256", "new_sha256", "decision", "reason", "date")
DECISION = re.compile(r"D\d+")

# the modules of the plan, in the order of the first table of section 7
MODULES = ("strict_partition", "size_extension", "e1_companions", "blindspot", "conflict_doubt", "decoy_balance",
           "h4_signals", "registered_completion")


def module_files(name: str) -> tuple[str, str, str]:
    """(module, driver, test) of a module of the plan: the naming rule of its section 0."""
    return (f"{ANALYSIS_DIR}/{name}.py", f"{DRIVER_DIR}/{name}.py", f"tests/test_{name}.py")


# Section 7 of the addendum draft: (group of the hash list, title of the table as printed in the draft, files in the
# order of the table). tests/test_addendum7_gate.py compares this constant with the tables of the draft.
FILES: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("code", "New code and constants of this addendum.",
     (HASH_LIST, GATE, "tests/test_addendum7_gate.py", *(f for m in MODULES for f in module_files(m)))),
    ("computed_before_filing", "Files computed before filing from frozen atoms and audit files (no answer read).",
     ("data/interim/addendum7/strict_partition_v1.csv", "data/interim/addendum7/doubt_strata_v1.csv",
      "results/tables/decoy_balance.csv", "results/tables/size_extension.csv",
      "data/interim/addendum7/companion_sets_v1.csv")),
    ("plan_and_wording", "Plan and wording files.",
     ("review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md",
      "manuscript/jamia/interpretation_rules_addendum6.md")),
    ("deposit_record_and_companion",
     "Deposit record and companion display of D108, written by another AI agent on 24 December 2026.",
     ("src/vnsoc/run/filing7.py", "tests/test_filing7.py", "src/vnsoc/analysis/extension_companion.py",
      "scripts/analysis/extension_companion.py", "tests/test_extension_companion.py")),
)

# answer frames: read only through read_frame, that is only after the gate
FRAMES = {"main": "data/processed/analysis_main_dr9/frame.parquet",          # grader 1.4.0 (plan, section 0)
          "frozen": "data/processed/analysis_main/frame.parquet",            # grader 1.3.5 (D91)
          "extension": "data/processed/analysis_extension/frame.parquet",    # scripts/analysis/extension.py grade
          "outcomes": "data/processed/analysis_extension/outcomes.parquet"}
EXTENSION_TABLES = ("extension", "outcomes")
LIST_COLUMNS = ("parsed", "retrieved_ids")

_CALLER = re.compile(r"(?:^|/)(?:src/vnsoc/analysis|scripts/analysis)/([A-Za-z0-9_]+)\.py$", re.I)
_SCRIPT = re.compile(r"(?:^|/)scripts/analysis/[A-Za-z0-9_]+\.py$", re.I)
_TOKEN = object()


class Refused(filing7.NotFiled7):
    """A refusal of the gate; `gate` names the check that failed."""

    def __init__(self, gate: str, message: str):
        super().__init__(f"TỪ CHỐI [{gate}]: {message}")
        self.gate = gate


class Passed(dict):
    """What require_filed returns: a plain mapping that the caller stores in its output (it holds no path of the
    machine), with the root, the hash list in force and, after extension_gate, the parsed summary as attributes."""

    root: Path
    listed: dict
    summary: dict | None = None
    _token = None


def say(text: str) -> None:
    """print() that cannot fail on a console whose encoding lacks a character."""
    try:
        print(text)
    except UnicodeEncodeError:
        enc = getattr(sys.stdout, "encoding", None) or "ascii"
        print(text.encode(enc, errors="replace").decode(enc))


def _root(root) -> Path:
    return paths(root).root


def listed_files() -> tuple[str, ...]:
    """The files that the hash list holds: every file of FILES except the list itself, in the order of section 7."""
    return tuple(f for _, _, files in FILES for f in files if f != HASH_LIST)


# ------------------------------------------------------------------ who is calling
def _callers() -> tuple[list[str], list[tuple[str, str]]]:
    """Analysis files on the call stack, this module excluded: the module names, nearest first, and the pairs
    (repository path, running file) of each such file."""
    names: list[str] = []
    files: list[tuple[str, str]] = []
    f = sys._getframe(1)
    while f is not None:
        fn = f.f_code.co_filename.replace("\\", "/")
        m = _CALLER.search(fn)
        if m and m.group(1) != "addendum7_gate":
            name = m.group(1)
            if name not in names:
                names.append(name)
            pair = (module_files(name)[1 if _SCRIPT.search(fn) else 0], f.f_code.co_filename)
            if pair not in files:
                files.append(pair)
        f = f.f_back
    return names, files


def _running(root: Path, effective: Mapping[str, str], files: Iterable[tuple[str, str]]) -> None:
    """The code that runs is the code that is pinned. With the repository as root this is what require_hashes has
    checked already; with another root (a copy, a test) a running file must still have the listed SHA-256."""
    for rel, running in files:
        p = Path(running)
        try:
            if p.resolve() == (root / rel).resolve():
                continue
            got = filing7.sha256(p)
        except OSError as e:
            raise Refused("hashes", f"không đọc được tệp mã đang chạy {rel}: {e}") from None
        if got != effective.get(rel):
            raise Refused("hashes", f"{rel}: tệp mã đang chạy (SHA-256 {got[:12]}) không phải tệp ghi trong "
                          f"{HASH_LIST} của thư mục gốc được kiểm")


# ------------------------------------------------------------------ hash list and amendments
def read_hash_list(root=None) -> dict[str, str]:
    """{repository path: SHA-256} of configs/addendum7.yaml as filed (amendments not applied); {} without the file."""
    import yaml

    p = filing7.hash_list_path(_root(root))
    if not p.is_file():
        return {}
    try:
        data = yaml.safe_load(p.read_bytes().decode("utf-8"))
    except (yaml.YAMLError, OSError, UnicodeDecodeError) as e:
        raise Refused("hashes", f"không đọc được {HASH_LIST}: {type(e).__name__}") from None
    try:
        listed = filing7.listed_hashes(data)
    except filing7.NotFiled7 as e:
        raise Refused("hashes", str(e)) from None
    if AMENDMENTS in listed:
        raise Refused("hashes", f"{HASH_LIST} không được liệt kê {AMENDMENTS}: tệp sửa đổi nằm ngoài danh sách băm")
    return listed


def load_amendments(root=None) -> list[dict]:
    """The entries of configs/addendum7_amendments.yaml, each with every field of AMENDMENT_FIELDS; [] without the
    file. The file holds a list, or a mapping with the item 'amendments'."""
    import yaml

    p = _root(root) / AMENDMENTS
    if not p.is_file():
        return []
    try:
        data = yaml.safe_load(p.read_bytes().decode("utf-8"))
    except (yaml.YAMLError, OSError, UnicodeDecodeError) as e:
        raise Refused("amendments", f"không đọc được {AMENDMENTS}: {type(e).__name__}") from None
    if isinstance(data, Mapping):
        data = data.get("amendments")
    if data is None:
        return []
    if not isinstance(data, list):
        raise Refused("amendments", f"{AMENDMENTS} phải là một danh sách các mục sửa đổi")
    out = []
    for i, e in enumerate(data, 1):
        if not isinstance(e, Mapping):
            raise Refused("amendments", f"{AMENDMENTS}, mục {i}: không phải một bản ghi")
        missing = [k for k in AMENDMENT_FIELDS if e.get(k) is None or (isinstance(e[k], str) and not e[k].strip())]
        if missing:
            raise Refused("amendments", f"{AMENDMENTS}, mục {i}: thiếu trường {missing}")
        day = e["date"]
        if isinstance(day, dt.datetime) or not isinstance(day, (dt.date, str)):
            raise Refused("amendments", f"{AMENDMENTS}, mục {i}: ngày phải có dạng YYYY-MM-DD")
        try:
            day = day if isinstance(day, dt.date) else dt.date.fromisoformat(day.strip())
        except ValueError:
            raise Refused("amendments", f"{AMENDMENTS}, mục {i}: ngày phải có dạng YYYY-MM-DD") from None
        bad = [k for k in ("old_sha256", "new_sha256")
               if not (isinstance(e[k], str) and filing7.HEX64.fullmatch(e[k]))]
        if bad:
            raise Refused("amendments", f"{AMENDMENTS}, mục {i}: {bad} phải là 64 chữ số thập lục phân viết thường")
        if not (isinstance(e["decision"], str) and DECISION.fullmatch(e["decision"].strip())):
            raise Refused("amendments", f"{AMENDMENTS}, mục {i}: 'decision' phải là số quyết định trong "
                          "docs/DECISIONS.md, dạng D<số>")
        if not isinstance(e["file"], str) or not isinstance(e["reason"], str):
            raise Refused("amendments", f"{AMENDMENTS}, mục {i}: 'file' và 'reason' phải là chuỗi")
        out.append({"file": e["file"].strip().replace("\\", "/"), "old_sha256": e["old_sha256"],
                    "new_sha256": e["new_sha256"], "decision": e["decision"].strip(), "reason": e["reason"].strip(),
                    "date": day.isoformat()})
    return out


def effective_hashes(listed: Mapping[str, str], amendments: Iterable[Mapping]) -> dict[str, str]:
    """The hash list in force: the listed SHA-256 of every file, with the amended value in the place of the old
    one. Entries are applied in the order of the file, so a file amended twice needs the new value of its first
    entry as the old value of its second."""
    eff = dict(listed)
    for i, e in enumerate(amendments, 1):
        f = e["file"]
        if f not in eff:
            raise Refused("amendments", f"{AMENDMENTS}, mục {i}: {f} không có trong {HASH_LIST}")
        if eff[f] != e["old_sha256"]:
            raise Refused("amendments", f"{AMENDMENTS}, mục {i}: old_sha256 của {f} không phải giá trị đang có hiệu "
                          f"lực ({eff[f][:12]}…)")
        if e["new_sha256"] == e["old_sha256"]:
            raise Refused("amendments", f"{AMENDMENTS}, mục {i}: new_sha256 của {f} trùng old_sha256")
        eff[f] = e["new_sha256"]
    return eff


def _norm(paths_: Iterable[str]) -> list[str]:
    return [str(p).replace("\\", "/") for p in paths_]


# ------------------------------------------------------------------ the checks
def require_filed(root=None, need: Iterable[str] = (), *, caller: str | Iterable[str] | None = None) -> Passed:
    """Addendum 7 is on OSF and the code is the code that was filed. In this order: (1) the deposit record
    (filing7.require_filed); (2) the hash list of configs/addendum7.yaml, with the amendments applied, holds this
    gate, the module and the driver of every analysis file on the call stack, every module named by `caller` and
    every path of `need`, and every listed file has its SHA-256 (filing7.require_hashes); (3) the running files are
    the pinned ones. `caller` adds module names; it is needed only where no analysis file is on the stack (a test of
    this gate). `need` adds data files that the command reads, for example the partition file."""
    r = _root(root)
    try:
        rec = filing7.require_filed(r)
    except filing7.NotFiled7 as e:
        raise Refused("filed", str(e)) from None
    names, running = _callers()
    extra = [caller] if isinstance(caller, str) else list(caller or ())
    names += [n for n in extra if n not in names]
    if not names:
        raise Refused("caller", "cổng Addendum 7 phải được gọi từ một lệnh của mô-đun phân tích "
                      f"({DRIVER_DIR}/<tên>.py hoặc {ANALYSIS_DIR}/<tên>.py), hoặc với caller=<tên mô-đun>")
    needed = sorted({GATE, *(f for n in names for f in module_files(n)[:2]), *_norm(need)})
    listed = read_hash_list(r)
    amendments = load_amendments(r) if listed else []
    effective = effective_hashes(listed, amendments)
    try:
        pin = filing7.require_hashes(r, effective, needed)
    except filing7.NotFiled7 as e:
        raise Refused("hashes", str(e)) from None
    running.append((GATE, __file__))
    running += [(module_files(n)[0], m.__file__) for n in names
                if getattr(m := sys.modules.get(f"vnsoc.analysis.{n}"), "__file__", None)]
    _running(r, effective, running)
    for e in amendments:
        say("SỬA ĐỔI SAU KHI NỘP Addendum 7 (" + AMENDMENTS + "): " + json.dumps(e, ensure_ascii=False))
    out = Passed({"addendum_7": {k: rec.get(k) for k in filing7.FIELDS}, "hash_list": pin["hash_list"],
                  "code": {f: effective[f] for f in needed}, "amendments": amendments, "callers": names})
    out.root, out.listed, out._token = r, effective, _TOKEN
    return out


def require_summary(root=None) -> dict:
    """The parsed results/extension/summary.json. The registered driver writes it when E1 to E4 have run; without it
    no extension command of Addendum 7 runs."""
    p = _root(root) / SUMMARY
    if not p.is_file():
        raise Refused("summary", f"chưa có {SUMMARY}: phân tích đã đăng ký (`scripts/analysis/extension.py results`) "
                      "phải chạy trước; lệnh mở rộng của Addendum 7 chạy sau E1–E4")
    try:
        s = json.loads(p.read_bytes().decode("utf-8"))
        ok = all(isinstance(s[k], dict) for k in SUMMARY_BLOCKS)
    except (OSError, ValueError, KeyError, TypeError):
        ok = False
    if not ok:
        raise Refused("summary", f"{SUMMARY} không đọc được hoặc không có khối {list(SUMMARY_BLOCKS)} của driver đã "
                      "đăng ký")
    return s


def core_models(summary: Mapping) -> list[str]:
    """The models that E1 used: `core_models` of extension.confirmatory, as stored in summary.json."""
    core = summary.get("confirmatory", {}).get("core_models") if isinstance(summary, Mapping) else None
    if not isinstance(core, list) or not core or not all(isinstance(m, str) for m in core):
        raise Refused("summary", f"{SUMMARY} không có danh sách 'core_models' của E1")
    return list(core)


def run_once(out_path, rerun: str | None = None) -> dict:
    """An extension command runs once. When its output exists it is refused unless `rerun` gives a reason. Returns
    the block that the caller stores in its output under the key 'run_once': the reason (None on a first run), the
    SHA-256 of the output that the run replaces, and the blocks of the runs before it (read from the key 'run_once'
    of a JSON output)."""
    if rerun is not None and not isinstance(rerun, str):
        raise Refused("once", "--rerun phải là một câu nêu lý do")
    reason = (rerun or "").strip()
    p = Path(out_path)
    if not p.exists():
        return {"rerun": reason or None, "replaces_sha256": None, "earlier": []}
    if not reason:
        raise Refused("once", f"{p.name} đã có: lệnh này chỉ chạy một lần sau E1–E4; chạy lại phải có "
                      "--rerun \"lý do\", lý do được ghi trong kết quả")
    earlier: list = []
    try:
        block = json.loads(p.read_bytes().decode("utf-8")).get("run_once")
        if isinstance(block, dict):
            earlier = [*(block.get("earlier") or []), {k: block.get(k) for k in ("rerun", "replaces_sha256")}]
    except (OSError, ValueError, AttributeError, TypeError):
        earlier = []
    return {"rerun": reason, "replaces_sha256": filing7.sha256(p) if p.is_file() else None, "earlier": earlier}


def extension_gate(out_path, rerun: str | None = None, root=None, need: Iterable[str] = (), *,
                   caller: str | Iterable[str] | None = None) -> Passed:
    """The three checks of an extension command in the fixed order: filed (require_filed), summary
    (require_summary), once (run_once on `out_path`, taken under the root when it is not absolute). Returns what
    require_filed returns, with the items 'summary' (SHA-256, core models, rerun reason of the registered run) and
    'run_once', and with the parsed summary as the attribute `summary`."""
    g = require_filed(root, need, caller=caller)
    s = require_summary(g.root)
    core = core_models(s)
    out = Path(out_path)
    once = run_once(out if out.is_absolute() else g.root / out, rerun)
    g.summary = s
    g["summary"] = {"path": SUMMARY, "sha256": filing7.sha256(g.root / SUMMARY), "core_models": core,
                    "rerun": s.get("rerun")}
    g["run_once"] = once
    return g


def read_frame(passed: Passed, which: str, columns: list[str] | None = None):
    """An answer frame of FRAMES ('main', 'frozen', 'extension', 'outcomes') under the root of `passed`. Refused
    without the result of require_filed; the extension tables are refused without the result of extension_gate. The
    list columns come back as lists (parquet returns arrays, on which `x or ()` fails)."""
    if not isinstance(passed, Passed) or getattr(passed, "_token", None) is not _TOKEN:
        raise Refused("filed", "khung câu trả lời chỉ được đọc sau cổng: truyền kết quả của require_filed() hoặc "
                      "extension_gate()")
    if which not in FRAMES:
        raise ValueError(f"khung phải thuộc {sorted(FRAMES)}, nhận được {which!r}")
    if which in EXTENSION_TABLES and passed.summary is None:
        raise Refused("summary", "bảng mở rộng chỉ được đọc sau extension_gate() (đã nộp, có summary.json, chạy một "
                      "lần)")
    p = passed.root / FRAMES[which]
    if not p.is_file():
        raise Refused("frame", f"chưa có {FRAMES[which]}")
    import pandas as pd

    return list_columns(pd.read_parquet(p, columns=columns))


def list_columns(d):
    """`d` with the list columns (`parsed`, `retrieved_ids`) as Python lists: parquet returns arrays, on which
    `x or ()` of the registered code fails. A missing entry becomes an empty list."""
    import pandas as pd

    for c in LIST_COLUMNS:
        if c in d.columns:
            d[c] = pd.Series([[] if v is None or isinstance(v, float) else list(v) for v in d[c]], index=d.index,
                             dtype=object)
    return d


# ------------------------------------------------------------------ commands: hashes, check
HEADER = (
    "# Hash list of Addendum 7: every file of section 7 of the addendum with its SHA-256.\n"
    "# Written by `python -m vnsoc.analysis.addendum7_gate hashes --write`; do not edit by hand.\n"
    "# The addendum text holds the SHA-256 of this file. After the filing record exists this file is not written\n"
    "# again: a listed file changes only through an entry of configs/addendum7_amendments.yaml.\n")


def hash_list_text(root=None) -> str:
    """The text of configs/addendum7.yaml for the files as they are now, in the layout that filing7.listed_hashes
    reads (group, then 'path: SHA-256'). The same files give the same bytes. Refused when a listed file is missing."""
    r = _root(root)
    missing = [f for f in listed_files() if not (r / f).is_file()]
    if missing:
        raise Refused("hashes", f"thiếu {len(missing)} tệp của mục 7 Addendum 7, chưa lập được danh sách băm: "
                      f"{missing}")
    lines = [HEADER.rstrip("\n")]
    for group, title, files in FILES:
        lines += [f"# {title}", f"{group}:"]
        lines += [f'  {f}: "{filing7.sha256(r / f)}"' for f in files if f != HASH_LIST]
    return "\n".join(lines) + "\n"


def write_hash_list(root=None) -> dict:
    """Write configs/addendum7.yaml. Once the filing record exists nothing is written: the same list is reported as
    unchanged, another list is refused."""
    r = _root(root)
    data = hash_list_text(r).encode("utf-8")
    p = filing7.hash_list_path(r)
    same = p.is_file() and p.read_bytes() == data
    if filing7.record_path(r).exists() and not same:
        raise Refused("filed", f"đã có bản ghi nộp {RECORD}: không ghi lại {HASH_LIST}; tệp đã liệt kê chỉ đổi qua "
                      f"{AMENDMENTS}")
    if not same:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    return {"path": HASH_LIST, "sha256": filing7.sha256(p), "written": not same, "files": len(listed_files())}


def check(root=None) -> dict:
    """The hash list against the files and against section 7: {'mismatches': [...], 'notes': [...]}. Reads no answer
    frame and needs no filing record."""
    r = _root(root)
    bad: list[str] = []
    notes: list[str] = []
    if not filing7.hash_list_path(r).is_file():
        return {"mismatches": [f"{HASH_LIST}: chưa có danh sách băm"], "notes": notes}
    own = filing7.sha256(filing7.hash_list_path(r))
    notes.append(f"{HASH_LIST}: SHA-256 {own}")
    try:
        listed = read_hash_list(r)
        amendments = load_amendments(r)
        effective = effective_hashes(listed, amendments)
    except Refused as e:
        return {"mismatches": [str(e)], "notes": notes}
    for e in amendments:
        notes.append("sửa đổi: " + json.dumps(e, ensure_ascii=False))
    for f in listed_files():
        if f not in effective:
            bad.append(f"{f}: có trong mục 7 nhưng không có trong {HASH_LIST}")
        elif not (r / f).is_file():
            bad.append(f"{f}: thiếu tệp")
        elif (got := filing7.sha256(r / f)) != effective[f]:
            bad.append(f"{f}: SHA-256 {got[:12]} khác giá trị đang có hiệu lực {effective[f][:12]}")
    for f in effective:
        if f not in listed_files():
            bad.append(f"{f}: có trong {HASH_LIST} nhưng không có trong mục 7 của Addendum 7")
            if not (r / f).is_file():
                bad.append(f"{f}: thiếu tệp")
            elif (got := filing7.sha256(r / f)) != effective[f]:
                bad.append(f"{f}: SHA-256 {got[:12]} khác giá trị đang có hiệu lực {effective[f][:12]}")
    filed = filing7.record_path(r).exists()
    try:
        add = filing7.addendum_path(r)
        if own not in add.read_text(encoding="utf-8", errors="replace"):
            bad.append(f"{add.name}: văn bản không chứa SHA-256 của {HASH_LIST}")
    except (filing7.NotFiled7, OSError) as e:
        (bad if filed else notes).append(f"văn bản Addendum 7: {e}")
    if filed:
        try:
            filing7.require_filed(r)
            notes.append(f"{RECORD}: có, khớp văn bản")
        except filing7.NotFiled7 as e:
            bad.append(str(e))
    else:
        notes.append(f"{RECORD}: chưa có (Addendum 7 chưa nộp)")
    return {"mismatches": bad, "notes": notes}


def main(argv=None, root=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m vnsoc.analysis.addendum7_gate")
    sub = ap.add_subparsers(dest="cmd", required=True)
    h = sub.add_parser("hashes", help="in danh sách băm của mục 7 Addendum 7; --write ghi configs/addendum7.yaml")
    h.add_argument("--write", action="store_true")
    c = sub.add_parser("check", help="đối chiếu configs/addendum7.yaml với các tệp; in từng chỗ lệch")
    for p in (h, c):
        p.add_argument("--root", default=None, help="thư mục gốc khác repo (dùng cho thử nghiệm)")
    a = ap.parse_args(argv)
    r = _root(a.root if a.root is not None else root)
    try:
        if a.cmd == "hashes":
            say(hash_list_text(r).rstrip("\n"))
            if a.write:
                w = write_hash_list(r)
                say(f"{'đã ghi' if w['written'] else 'không đổi'} {w['path']} ({w['files']} tệp); SHA-256 "
                    f"{w['sha256']}")
            return 0
        res = check(r)
    except Refused as e:
        say(str(e))
        return 1
    for line in res["notes"]:
        say("  " + line)
    for line in res["mismatches"]:
        say("LỆCH: " + line)
    say(f"{len(res['mismatches'])} chỗ lệch")
    return 1 if res["mismatches"] else 0


if __name__ == "__main__":
    sys.exit(main())
