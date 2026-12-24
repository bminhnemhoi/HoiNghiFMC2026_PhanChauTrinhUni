"""Driver of the companions of E1 (Addendum 7, section 2.2; plan S2 part B). Analysis code:
vnsoc.analysis.e1_companions. Written by an AI agent (Claude) on 24 December 2026; no person has checked this code.
The registered driver scripts/analysis/extension.py stays the only code that decides E1; this driver takes no decision.

  sets       frozen atoms and the errata file -> data/interim/addendum7/companion_sets_v1.csv, the item sets of the
             three companions. It reads no answer, calls no gate and writes no registry key, so it may run before the
             filing record. The file is not written when the counts differ from those the addendum prints.
             --out PATH writes the file elsewhere.
  extension  gated: Addendum 7 is filed, this driver, its module and the sets file are the pinned ones,
             results/extension/summary.json exists, and the command has not run before (a second run needs
             --rerun REASON; the reason is stored in the output). It starts with the check against the registry key
             h1.b10_delta on the main frame and stops there, before any extension table is read, when the wrapper
             does not reproduce it. Then: the registered inputs of Addendum 6 used here are unchanged; the verdict on
             E1 is read (summary.json and the key ext.e1.supported must agree); the outcomes table gives back E1 of
             summary.json; the three companions are computed with the registered interval (confirmatory.N_BOOT
             resamples, seed confirmatory.BOOT_SEED: no option changes them); results/extension/e1_companions.json is
             written, then the keys ext.c.* (names: e1_companions.key_names()).

It reads data/processed/analysis_main_dr9/frame.parquet (for the check) and
data/processed/analysis_extension/outcomes.parquet, both through the gate; it never reads a raw model output.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/e1_companions.py sets [--out PATH]
  ... e1_companions.py extension [--rerun "reason"]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import addendum7_gate as gate  # noqa: E402
from vnsoc.analysis import build_frame as bf  # noqa: E402
from vnsoc.analysis import confirmatory as cf  # noqa: E402
from vnsoc.analysis import e1_companions as ec  # noqa: E402
from vnsoc.analysis import extension as ax  # noqa: E402
from vnsoc.paths import paths  # noqa: E402


def read_errata(path: Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as h:
        return list(csv.DictReader(h))


def registry(root: Path) -> dict:
    p = paths(root).numbers
    return json.loads(p.read_bytes().decode("utf-8")) if p.is_file() else {}


def cmd_sets(a, root=None, fz=None, errata=None, expected=None) -> int:
    """Atoms only. `fz`, `errata` and `expected` are for tests with an invented item set: the frozen atoms, the rows
    of the errata file and the counts that the set must give."""
    if fz is None:
        fz = bf.load_frozen()          # checks the frozen files and every registered input, the errata file included
        errata = read_errata(fz.root / ec.ERRATA)
    elif errata is None:
        raise ValueError("truyền fz thì phải truyền cả errata")
    sets = ec.companion_sets(fz, errata)
    got = ec.counts(sets)
    for k, v in got.items():
        gate.say(f"  {k} = {v}")
    bad = ec.check_counts(got, ec.ADDENDUM_COUNTS if expected is None else expected)
    if bad:
        for line in bad:
            gate.say("LỆCH: " + line)
        gate.say(f"không ghi {ec.SETS}: số đếm khác văn bản Addendum 7 (mục 2.2); báo tác giả trước khi nộp")
        return 1
    out = Path(a.out) if a.out else paths(root).root / ec.SETS
    data = ec.sets_csv(sets)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    gate.say(f"đã ghi {out} ({len(sets)} mẩu); SHA-256 {hashlib.sha256(data).hexdigest()}")
    return 0


def cmd_extension(a, root=None) -> int:
    g = gate.extension_gate(ec.OUT, a.rerun, root, need=[ec.SETS])      # filed, summary.json, once; pins the sets file
    sets = ec.read_sets(g.root / ec.SETS)
    reg = registry(g.root)
    # (1) the check against h1.b10_delta on the main frame, before any extension table is read
    conf = bf.confirmatory_frame(gate.read_frame(g, "main", columns=list(ec.MAIN_COLUMNS)))
    check = ec.check_b10(ec.h1_guideline_wrapper(conf, ec.guideline_map(sets), n_boot=cf.N_BOOT, seed=cf.BOOT_SEED),
                         reg)
    # (2) the registered constants and the registered verdict
    from vnsoc.run.engine import verify_registered

    verify_registered("analysis", None, ec.REGISTERED)
    design = ax.design()
    verdict = ec.e1_verdict(g.summary, reg)
    core = g["summary"]["core_models"]
    # (3) the companions, on the rows that E1 used
    d = gate.read_frame(g, "outcomes", columns=list(ec.OUTCOME_COLUMNS))
    tie = ec.tie_to_e1(d, core, design, g.summary["confirmatory"]["E1"], n_boot=cf.N_BOOT, seed=cf.BOOT_SEED)
    res = ec.companions(d, sets, core, design, e1_supported=verdict["supported"], n_boot=cf.N_BOOT, seed=cf.BOOT_SEED)
    set_counts = ec.counts(sets)
    K = ec.keys(res, set_counts)
    out = {"what": "Companions of E1 (Addendum 7, section 2.2): secondary, no decision; E1 is decided by the "
                   "registered driver of Addendum 6 and by nothing else",
           "code": "written by an AI agent (Claude); no person has checked it",
           "run_once": g["run_once"], "gate": g,
           "sets": {"path": ec.SETS, "sha256": g["code"][ec.SETS], "counts": set_counts},
           "check_b10": check, "e1": {**verdict, "tie": tie}, **res,
           "table": ec.table(), "statements": ec.statements(),
           "keys": {k: disp for k, (_, disp, _) in K.rows.items()}}
    p = g.root / ec.OUT
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes((json.dumps(out, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    for r in res["rows"]:
        gate.say(f"  {r['row']}: {r['estimate']:.4f} ({r['lo']:.4f} to {r['hi']:.4f}), {r['interval_rule']}, "
                 f"{r['n_clusters']} {r['clusters']}, {r['n_items']} items; {ec.LABEL}"
                 + (f"; {r['note']}" if r["note"] else ""))
    if res["clause"] and res["below_zero"]:
        gate.say(f"CHÚ Ý: mệnh đề nói 'included zero' nhưng khoảng của {res['below_zero']} nằm hẳn dưới 0; báo tác giả")
    gate.say(f"  mệnh đề sau câu E1: {res['clause'] or '(không có)'}")
    for k, (v, disp, note) in K.rows.items():
        numbers.put(k, v, disp, note=note, root=g.root)
    gate.say(f"đã ghi {ec.OUT} và {len(K)} khóa {ec.PREFIX}.*")
    return 0


def main(argv=None, root=None, fz=None, errata=None, expected=None) -> int:
    ap = argparse.ArgumentParser(prog="e1_companions")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sets", help="tập mẩu của ba phân tích đồng hành (chỉ đọc mẩu đóng băng và tệp errata)")
    s.add_argument("--out", default=None, help="ghi tệp ở nơi khác thay vì " + ec.SETS)
    e = sub.add_parser("extension", help="ba phân tích đồng hành của E1 (qua cổng Addendum 7; chạy một lần)")
    e.add_argument("--rerun", default=None, help="lý do chạy lại (ghi vào kết quả)")
    a = ap.parse_args(argv)
    if a.cmd == "sets":
        return cmd_sets(a, root, fz, errata, expected)
    return cmd_extension(a, root)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except gate.Refused as e:
        raise SystemExit(str(e)) from None
