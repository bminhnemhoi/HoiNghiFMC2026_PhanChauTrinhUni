"""Driver of S4 of Addendum 7: decoy balance table and wording (analysis code: vnsoc.analysis.decoy_balance; plan:
review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md, section S4; addendum draft, sections 1.3, 4.0 and 4.3).
Written by an AI agent (Claude) on 24 December 2026; no person has checked this code.

A post hoc analysis of the main study, labelled "exploratory, post hoc". Both commands read the frozen atoms
(build_frame.load_frozen, which checks the frozen files and the registered inputs). Neither reads an answer of a
model.

  table [--out PATH]   atoms only; may run before the filing record of Addendum 7 (addendum 1.3, table of commands).
                       Counts, on the items of H1, the nearest foreign values and the decoys that equal a recorded
                       value elsewhere, in both versions (other family; other item), with both cross tables, and
                       part b of Table A6.21 (decoy origin, roundness, side of the decoy). Writes
                       results/tables/decoy_balance.csv, or PATH (taken under the root when it is not absolute).
                       Writes no registry key and calls no gate
  keys                 gated (addendum7_gate.require_filed, first line): refused until Addendum 7 is on file and the
                       code and results/tables/decoy_balance.csv are the filed ones. Computes the table again from
                       the frozen atoms, refuses when it is not the filed file byte for byte, then writes the keys
                       bal.* (names: docstring of vnsoc.analysis.decoy_balance) and the record
                       results/tables/decoy_balance_keys.json (the gate mapping, the keys, the fixed sentences with
                       registry placeholders)

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/decoy_balance.py table [--out PATH]
  ... decoy_balance.py keys
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import addendum7_gate as gate  # noqa: E402
from vnsoc.analysis import build_frame as bf  # noqa: E402
from vnsoc.analysis import decoy_balance as db  # noqa: E402
from vnsoc.paths import paths  # noqa: E402

OUT = db.TABLE_FILE                                   # results/tables/decoy_balance.csv (addendum, section 7)
RECORD = "results/tables/decoy_balance_keys.json"     # written by `keys`, after filing; not in the hash list


class Mismatch(RuntimeError):
    """The table computed from the frozen atoms is not the filed file."""


def _table(fz) -> dict:
    fz = fz if fz is not None else bf.load_frozen()
    return db.balance_table(fz.atoms, db.h1_items(fz))


def _show(table: dict) -> None:
    gate.say(f"{db.PLACE} — {db.LABEL}. {db.INTERVAL_RULE} {db.DECISION}")
    gate.say(f"Số mẩu (tập H1): {table['n_items']}")
    gate.say("Phần a:")
    for line in db.part_a_lines(table):
        gate.say("  " + line)
    gate.say("Phần b:")
    for block, head, rows in db.part_b_layout(table):
        gate.say(f"  {block}: " + " | ".join(head))
        for level, n in rows:
            gate.say(f"    {level} | {n}")


def cmd_table(a, root=None, fz=None) -> int:
    table = _table(fz)
    data = db.table_csv(table).encode("utf-8")
    out = Path(a.out) if a.out else Path(OUT)
    if not out.is_absolute():
        out = paths(root).root / out
    old = out.read_bytes() if out.is_file() else None
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    _show(table)
    state = "ghi mới" if old is None else ("không đổi" if old == data else "THAY tệp cũ có nội dung khác")
    gate.say(f"Đã ghi {out} ({state}); SHA-256 {hashlib.sha256(data).hexdigest()}")
    gate.say("Chưa ghi khóa registry nào: các khóa bal.* chỉ được ghi bằng lệnh `keys`, sau khi Addendum 7 đã nộp.")
    return 0


def cmd_keys(a, root=None, fz=None) -> int:  # noqa: ARG001 - the command takes no option
    g = gate.require_filed(root, need=[OUT])         # first line: record, hash list, this driver, its module, the table
    filed = (g.root / OUT).read_bytes()
    table = db.read_table(filed.decode("utf-8"))
    if db.table_csv(_table(fz)).encode("utf-8") != filed:
        raise Mismatch(f"bảng tính lại từ atoms đóng băng khác tệp đã nộp {OUT}; không ghi khóa nào")
    entries = db.keys(table)
    for key, e in entries.items():
        numbers.put(key, e["value"], e["display"], note=e["note"], root=g.root)
    sentences = {"table": db.sentence_templates(table), "running_text": db.sentence_templates(table, running_text=True)}
    gov = db.governing(table)
    res = {"analysis": "S4, decoy balance table and wording (Addendum 7, section 4.3)", "label": db.LABEL,
           "interval_rule": db.INTERVAL_RULE, "decision": db.DECISION, "place": db.PLACE, "gate": g,
           "table": {"path": OUT, "sha256": hashlib.sha256(filed).hexdigest()},
           "keys": {k: {"value": e["value"], "display": e["display"]} for k, e in entries.items()},
           "second_sentence": db.second_sentence_applies(gov["s_f"], gov["s_d"]), "sentences": sentences,
           "decoy_wording": db.DECOY_WORDING}
    out = g.root / RECORD
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes((json.dumps(res, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    _show(table)
    gate.say(f"Đã ghi {len(entries)} khóa {db.KEY_PREFIX}.* và {RECORD}. Câu cố định (trong văn bản chạy):")
    for s in sentences["running_text"]:
        gate.say("  " + s)
    return 0


def main(argv=None, root=None, fz=None) -> int:
    ap = argparse.ArgumentParser(prog="decoy_balance")
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("table", help="atoms only: both versions, both cross tables, part b; writes the CSV")
    t.add_argument("--out", default=None, help=f"output file (default {OUT} under the root)")
    sub.add_parser("keys", help="gated: writes the registry keys bal.* from the filed table")
    a = ap.parse_args(argv)
    return {"table": cmd_table, "keys": cmd_keys}[a.cmd](a, root, fz)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (gate.Refused, Mismatch) as e:
        raise SystemExit(str(e)) from None
