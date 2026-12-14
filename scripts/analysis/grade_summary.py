"""Registry keys grade.* (T6.1): how the greedy main-study answers were parsed, from the analysis frame.

Reads the frame written by scripts/analysis/results_main.py (counts only; no output text):
  data/processed/analysis_main_dr9/frame.parquet   grader 1.4.0 (primary, D90)  -> grade.*
  data/processed/analysis_main/frame.parquet       grader 1.3.5 (reported too)  -> g135.grade.*
For each frame: number of greedy records, error rows, and the share of each parse_method among short answers and
among multiple-choice answers, plus the short-answer share parsed by the fixed LLM extraction prompt.

  $PY scripts/analysis/grade_summary.py            # print
  $PY scripts/analysis/grade_summary.py --put      # and write the registry keys
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402

FRAMES = {"": ROOT / "data/processed/analysis_main_dr9/frame.parquet",
          "g135.": ROOT / "data/processed/analysis_main/frame.parquet"}
GRADES_OUT = ROOT / "data/processed/grades_v1.parquet"
SHORT_METHODS = ("answer_line", "fallback", "fallback_after_answer_line", "llm", "none", "unit_mismatch", "unlisted")
MCQ_METHODS = ("answer_line", "fallback")


def vn_int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def vn_pct(x: float, nd: int = 1) -> str:
    return f"{x:.{nd}f}%".replace(".", ",")


def summary(df) -> dict:
    """Counts and shares by parse_method. Error rows (no output) are counted separately and left out of the
    shares; the shares of each format sum to 100% over the methods present."""
    ok = df[df["error"].isna() | (df["error"] == "")]
    out: dict[str, float] = {"n": len(df), "n_error": len(df) - len(ok)}
    for fmt, methods in (("short", SHORT_METHODS), ("mcq", MCQ_METHODS)):
        sub = ok[ok["format"] == fmt]
        out[f"{fmt}_n"] = len(sub)
        counts = sub["parse_method"].value_counts()
        other = set(counts.index) - set(methods)
        if other:
            raise ValueError(f"unknown parse_method values for {fmt}: {sorted(other)}")
        for m in methods:
            c = int(counts.get(m, 0))
            out[f"{fmt}_{m}_n"] = c
            out[f"{fmt}_{m}_pct"] = 100 * c / len(sub) if len(sub) else float("nan")
    return out


def main(argv=None) -> int:
    import pandas as pd

    ap = argparse.ArgumentParser()
    ap.add_argument("--put", action="store_true")
    a = ap.parse_args(argv)
    if a.put:
        # the per-answer grade table named in the plan (T6.1 outputs): grade fields of the primary (1.4.0) frame
        cols = ["run_id", "model", "atom_id", "question_id", "format", "language", "condition", "sample_idx", "error",
                "label", "label_name", "parse_method", "vn_match", "decoy_match", "foreign_systems", "superseded",
                "multi", "partial", "unit_assumed", "underspecified", "llm_extraction"]
        pd.read_parquet(FRAMES[""], columns=cols).to_parquet(GRADES_OUT, index=False)
        print(f"wrote {GRADES_OUT.relative_to(ROOT).as_posix()}")
    for prefix, path in FRAMES.items():
        df = pd.read_parquet(path, columns=["format", "parse_method", "error"])
        s = summary(df)
        version = "1.4.0" if not prefix else "1.3.5"
        print(prefix or "(primary)", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in s.items()})
        if not a.put:
            continue
        note = f"T6.1; câu trả lời greedy của nghiên cứu chính, bộ chấm {version}; {path.relative_to(ROOT).as_posix()}"
        numbers.put(f"{prefix}grade.n", s["n"], vn_int(s["n"]), note)
        numbers.put(f"{prefix}grade.n_error", s["n_error"], vn_int(s["n_error"]), note)
        for fmt, methods in (("short", SHORT_METHODS), ("mcq", MCQ_METHODS)):
            numbers.put(f"{prefix}grade.{fmt}_n", s[f"{fmt}_n"], vn_int(s[f"{fmt}_n"]), note)
            for m in methods:
                numbers.put(f"{prefix}grade.{fmt}_{m}_n", s[f"{fmt}_{m}_n"], vn_int(s[f"{fmt}_{m}_n"]), note)
                numbers.put(f"{prefix}grade.{fmt}_{m}_pct", s[f"{fmt}_{m}_pct"], vn_pct(s[f"{fmt}_{m}_pct"]),
                            note + "; tỉ lệ trên câu không lỗi cùng dạng")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
