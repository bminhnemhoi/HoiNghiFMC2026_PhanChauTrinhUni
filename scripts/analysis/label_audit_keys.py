"""Registry keys of the label-audit sensitivity analyses of H3 and H4 and of the models that RQ3 covers.

Addendum 4 §7 (sensitivity analysis h) asks for misclassification-corrected H1, H3 and H4. results_main.py computes
all three but registers only H1. This script copies the H3 and H4 results, and the models for which the RQ3 layer
could be computed, from results/main_dr9/results.json (grader 1.4.0); it computes no new estimate.

  $PY scripts/analysis/label_audit_keys.py            # print
  $PY scripts/analysis/label_audit_keys.py --put      # and write the registry keys
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402

RESULTS = ROOT / "results/main_dr9/results.json"
NAMES = {"qwen3_8b": "Qwen3-8B", "sailor2_8b": "Sailor2-8B-Chat", "vistral_7b": "Vistral-7B-Chat"}


def vn(x: float, nd: int) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


def keys(res: dict) -> dict[str, tuple]:
    """{key: (value, display, note)} from the results of results_main.py."""
    audit, out = res["label_audit"], {}
    src = "results/main_dr9/results.json"

    def est(key, x, lo, hi, nd, note):
        out[key] = (x, vn(x, nd), f"{note}; {src}")
        out[key + "_ci"] = ([lo, hi], f"{vn(lo, nd)}–{vn(hi, nd)}", f"{note}; KTC 95%; {src}")

    h4 = audit["corrected"]["h4"]["corrected"]
    est("label_audit.h4_rr_corrected", h4["rr"], h4["ci_lo"], h4["ci_hi"], 2, "H4: RR_MH hiệu chỉnh phân loại sai (h)")
    ref = audit["h4_reference_labels"]
    est("label_audit.h4_rr_ref", ref["rr"], ref["ci_lo"], ref["ci_hi"], 2, "H4: RR_MH trên nhãn tham chiếu AI của mẫu kiểm")
    n = ref["n_disagree"] + ref["n_agree"]
    out["label_audit.h4_ref_n"] = (n, str(n), f"H4: số câu có nhãn tham chiếu; {src}")
    for m, r in audit["corrected"]["h3"].items():
        c = r["corrected"]
        est(f"label_audit.h3_corrected_{m}", c["estimate"], c["ci_lo"], c["ci_hi"], 3, f"H3: r của {m} hiệu chỉnh phân loại sai (h)")
    rq3 = res["main"]["rq3"]
    ok = [m for m in NAMES if rq3[m]["vi"].get("computed", True)]
    no = [m for m in NAMES if m not in ok]
    if len(ok) != res["rq3_summary"]["n_models"]:
        raise ValueError(f"rq3: {ok} do not match rq3_summary.n_models = {res['rq3_summary']['n_models']}")
    out["rq3.n_models"] = (len(ok), str(len(ok)), f"RQ3 tiếng Việt: số mô hình tính được; {src}")
    why = "; ".join(f"{m}: {rq3[m]['vi'].get('reason')}" for m in no)
    out["rq3.models_not_computed"] = (no, ", ".join(NAMES[m] for m in no) or "none", f"RQ3: mô hình không tính được ({why}); {src}")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--put", action="store_true")
    a = ap.parse_args(argv)
    for k, (value, display, note) in keys(json.loads(RESULTS.read_text(encoding="utf-8"))).items():
        print(k, "=", display)
        if a.put:
            numbers.put(k, value, display, note)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
