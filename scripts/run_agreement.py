"""Agreement between two runs of the same requests (Addendum 4 §5: run-to-run and hardware/setting checks).

Grades both raw files with the frozen grader (vnsoc.analysis.build_frame.make_grader; no LLM extraction, so an answer
that needs it counts as 'pending' in both) and reports, per cell and overall: identical output text, identical label,
identical label and decoy flag (labels over pairs graded in both runs; 'pending' = needs the extractor in either). Only requests present and error-free in both files are compared. Used on
questions of grader-validation atoms only (excluded from every analysis, D58); it reads labels, never rates by
model or condition for any analysis set.

  $PY scripts/run_agreement.py A.jsonl B.jsonl --name modal_seq_vs_par4 [--out review/runs/agreement_<date>.json]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc.analysis.build_frame import load_frozen, make_grader  # noqa: E402
from vnsoc.run.engine import read_rows  # noqa: E402
from vnsoc.run.prompts import parse_request_id  # noqa: E402


def _cell(rid: str) -> str:
    qid, cond, _mk, k = parse_request_id(rid)
    fmt = qid.split("|")[1]
    return f"{cond}|{fmt}|{'greedy' if int(k) == 0 else 'sample'}"


def _rows(path: Path) -> dict[str, dict]:
    out = {}
    for r in read_rows(path)[0]:
        if r.get("error") or not r.get("outputs"):
            continue
        out[r["request_id"]] = r
    return out


def compare(a_path: Path, b_path: Path, fz=None) -> dict:
    fz = fz or load_frozen()
    grade = make_grader(fz)
    a, b = _rows(a_path), _rows(b_path)
    common = sorted(set(a) & set(b))
    cells: dict[str, dict] = {}
    for rid in common:
        qid, cond = parse_request_id(rid)[:2]
        q = fz.questions[qid]
        atom = fz.atoms[q["atom_id"]]
        lab = []
        for r in (a[rid], b[rid]):
            rec = {"raw_output": r["outputs"][0] or "", "language": q["language"], "condition": cond,
                   "run_id": rid, "error": None}
            g = grade(rec, atom, q)
            lab.append((g["label"], g["decoy_match"]))
        c = cells.setdefault(_cell(rid), {"n": 0, "text_same": 0, "n_graded": 0, "label_same": 0,
                                          "label_decoy_same": 0, "pending": 0})
        c["n"] += 1
        c["text_same"] += int((a[rid]["outputs"][0] or "").strip() == (b[rid]["outputs"][0] or "").strip())
        if lab[0][0] is None or lab[1][0] is None:      # needs the LLM extractor in at least one run
            c["pending"] += 1
            continue
        c["n_graded"] += 1
        c["label_same"] += int(lab[0][0] == lab[1][0])
        c["label_decoy_same"] += int(lab[0] == lab[1])
    tot = {k: sum(c[k] for c in cells.values()) for k in ("n", "text_same", "n_graded", "label_same",
                                                           "label_decoy_same", "pending")}
    greedy = {k: sum(c[k] for n, c in cells.items() if n.endswith("greedy")) for k in tot}
    return {"a": str(a_path.relative_to(ROOT)) if a_path.is_relative_to(ROOT) else str(a_path),
            "b": str(b_path.relative_to(ROOT)) if b_path.is_relative_to(ROOT) else str(b_path),
            "n_a": len(a), "n_b": len(b), "n_common": len(common), "grader_version": fz.grader_version,
            "overall": tot, "greedy": greedy, "cells": dict(sorted(cells.items()))}


def _pct(x: int, n: int) -> str:
    return f"{x}/{n} ({100 * x / n:.1f}%)" if n else "0/0"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--name", required=True)
    ap.add_argument("--out", default=str(ROOT / "review" / "runs" / f"agreement_{dt.date.today().isoformat()}.json"))
    args = ap.parse_args(argv)
    res = compare(Path(args.a).resolve(), Path(args.b).resolve())
    for name, c in list(res["cells"].items()) + [("GREEDY", res["greedy"]), ("ALL", res["overall"])]:
        print(f"{name:18s} text {_pct(c['text_same'], c['n']):18s} label {_pct(c['label_same'], c['n_graded']):18s} "
              f"label+decoy {_pct(c['label_decoy_same'], c['n_graded']):18s} pending {c['pending']}")
    out = Path(args.out)
    allres = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    allres[args.name] = res
    out.write_text(json.dumps(allres, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"-> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
