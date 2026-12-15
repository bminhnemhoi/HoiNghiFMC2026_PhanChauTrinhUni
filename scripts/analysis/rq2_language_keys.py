"""RQ2, A2: retrieval versus in-context errors BY LANGUAGE (descriptive).

results_main.py registers the decomposition pooled over both languages only. Retrieval recall differs strongly between
the languages, so the pooled share must not be read as a Vietnamese result (integrity audit 2026-12-16, E1; D97). This
script applies the same registered function to each language and checks first that it reproduces the pooled record.

  $PY scripts/analysis/rq2_language_keys.py            # print
  $PY scripts/analysis/rq2_language_keys.py --put      # and write the registry keys
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import build_frame as bf  # noqa: E402
from vnsoc.analysis import results_main as res  # noqa: E402

FRAME = ROOT / "data/processed/analysis_main_dr9/frame.parquet"
RESULTS = ROOT / "results/main_dr9/results.json"
QUESTIONS = ROOT / "data/frozen/questions_v1.jsonl"


def by_language(conf: pd.DataFrame, questions: dict) -> dict[str, dict]:
    """{'pooled' | 'vi' | 'en': summary} of results_main.retrieval_decomposition."""
    conf = conf.assign(retrieved_ids=[list(x) if x is not None and not isinstance(x, float) else []
                                      for x in conf["retrieved_ids"]])
    out = {"pooled": res.retrieval_decomposition(conf, questions)["pooled"]}
    for lg in ("vi", "en"):
        out[lg] = res.retrieval_decomposition(conf[conf["language"].eq(lg)], questions)["pooled"]
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--put", action="store_true")
    a = ap.parse_args(argv)
    q = {x["question_id"]: x for x in map(json.loads, QUESTIONS.read_text(encoding="utf-8").splitlines())}
    r = by_language(bf.confirmatory_frame(pd.read_parquet(FRAME)), q)
    rec = next(v["pooled"] for v in json.loads(RESULTS.read_text(encoding="utf-8"))["rq2"].values()
               if isinstance(v, dict) and "pooled" in v)
    if any(abs(r["pooled"][k] - rec[k]) > 1e-12 for k in rec):
        raise SystemExit(f"pooled decomposition {r['pooled']} differs from the record {rec}")
    for lg in ("vi", "en"):
        for k in ("retrieval_err_share", "incontext_err_share"):
            v = r[lg][k]
            disp = f"{100 * v:.1f}%".replace(".", ",")
            note = (f"RQ2, A2, {lg}: {k}; n = {r[lg]['n_nonconcordant']} câu không khớp BYT; bộ chấm 1.4.0; "
                    "results_main.retrieval_decomposition theo ngôn ngữ")
            print(f"rq2.{k}_{lg} =", disp, f"(n = {r[lg]['n_nonconcordant']})")
            if a.put:
                numbers.put(f"rq2.{k}_{lg}", v, disp, note)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
