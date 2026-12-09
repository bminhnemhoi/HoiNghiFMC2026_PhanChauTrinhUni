"""Figure 2C reads the registered H1 Delta and the GT-FENG excess and puts both on a per-answer scale."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ftb", ROOT / "scripts" / "analysis" / "figure_two_baselines.py")
ftb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ftb)


def _g(E, lo, hi, n):
    return {"main": {"n_responses": n, "families": {"foreign": {"E": E, "ci": {"E": [lo, hi]}}}}}


def test_rows_scale_and_cells():
    R = {"main": {"h1": {"delta": 0.04, "ci_lo": 0.01, "ci_hi": 0.08},
                  "h1_per_model": {"qwen3_8b": {"delta": 0.05, "ci_lo": -0.03, "ci_hi": 0.12}}}}
    G = {"cells": {"pooled": _g(48.0, 30.0, 66.0, 600), "qwen3_8b": _g(20.0, 10.0, 30.0, 200),
                   "vistral_7b": _g(5.0, 1.0, 9.0, 200)}}
    rs = ftb.rows(R, G)
    assert [r["cell"] for r in rs] == ["pooled", "qwen3_8b"]          # vistral lacks an H1 row: left out
    assert rs[0]["pert"] == 48.0 / 600 and rs[0]["pert_lo"] == 30.0 / 600 and rs[0]["pert_hi"] == 66.0 / 600
    assert rs[1]["decoy"] == 0.05 and rs[1]["decoy_lo"] == -0.03


def test_rows_missing_ci_kept_as_none():
    R = {"main": {"h1": {"delta": 0.02}}}
    G = {"cells": {"pooled": {"main": {"n_responses": 100, "families": {"foreign": {"E": 3.0}}}}}}
    (r,) = ftb.rows(R, G)
    assert r["pert_lo"] is None and r["decoy_lo"] is None
