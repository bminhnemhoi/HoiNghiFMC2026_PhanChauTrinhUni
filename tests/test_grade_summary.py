import importlib.util
from pathlib import Path

import pandas as pd
import pytest

spec = importlib.util.spec_from_file_location(
    "grade_summary", Path(__file__).resolve().parents[1] / "scripts" / "analysis" / "grade_summary.py")
gs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gs)


def test_summary_shares_exclude_errors():
    df = pd.DataFrame([
        dict(format="short", parse_method="answer_line", error=None),
        dict(format="short", parse_method="answer_line", error=None),
        dict(format="short", parse_method="llm", error=None),
        dict(format="short", parse_method="none", error=None),
        dict(format="short", parse_method=None, error="refusal"),
        dict(format="mcq", parse_method="fallback", error=None),
    ])
    s = gs.summary(df)
    assert (s["n"], s["n_error"], s["short_n"], s["mcq_n"]) == (6, 1, 4, 1)
    assert s["short_answer_line_pct"] == 50.0 and s["short_llm_n"] == 1 and s["short_fallback_n"] == 0
    assert s["mcq_fallback_pct"] == 100.0
    assert sum(s[f"short_{m}_pct"] for m in gs.SHORT_METHODS) == pytest.approx(100.0)


def test_unknown_method_rejected():
    df = pd.DataFrame([dict(format="short", parse_method="guess", error=None)])
    with pytest.raises(ValueError):
        gs.summary(df)


def test_vn_format():
    assert gs.vn_int(60150) == "60.150" and gs.vn_pct(78.84) == "78,8%"
