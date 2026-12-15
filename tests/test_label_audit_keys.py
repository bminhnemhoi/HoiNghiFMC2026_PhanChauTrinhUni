"""Tests of scripts/analysis/label_audit_keys.py on a small synthetic results file."""
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("label_audit_keys", Path(__file__).resolve().parents[1] / "scripts/analysis/label_audit_keys.py")
lak = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lak)


def _res(n_models=2):
    c = {"corrected": {"estimate": 0.0558, "ci_lo": 0.0257, "ci_hi": 0.0973}}
    return {"label_audit": {"corrected": {"h4": {"corrected": {"rr": 2.97, "ci_lo": 2.02, "ci_hi": 5.018}}, "h3": {"vistral_7b": c}},
                            "h4_reference_labels": {"rr": 2.234, "ci_lo": 1.196, "ci_hi": 4.746, "n_disagree": 244, "n_agree": 25}},
            "main": {"rq3": {"qwen3_8b": {"vi": {"ltt": {}}}, "sailor2_8b": {"vi": {"computed": True}},
                             "vistral_7b": {"vi": {"computed": False, "reason": "x"}}}},
            "rq3_summary": {"n_models": n_models}}


def test_keys_copy_the_audit_results_and_name_the_missing_model():
    k = lak.keys(_res())
    assert k["label_audit.h4_rr_corrected_ci"][1] == "2,02–5,02"
    assert k["label_audit.h4_rr_ref"][1] == "2,23" and k["label_audit.h4_ref_n"][0] == 269
    assert k["label_audit.h3_corrected_vistral_7b"][1] == "0,056"
    assert k["rq3.n_models"][0] == 2 and k["rq3.models_not_computed"][1] == "Vistral-7B-Chat"


def test_keys_reject_a_summary_that_counts_other_models():
    with pytest.raises(ValueError):
        lak.keys(_res(n_models=3))
