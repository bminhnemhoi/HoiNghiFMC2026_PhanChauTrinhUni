"""T3.10 QC numbers (vnsoc.analysis.qc_summary): exact Clopper–Pearson."""
from vnsoc.analysis.qc_summary import cp, precision


def test_cp_and_precision():
    lo, hi = cp(188, 200)
    assert round(lo, 4) == 0.8975 and round(hi, 4) == 0.9686
    assert cp(0, 5)[0] == 0.0 and cp(5, 5)[1] == 1.0
    p = precision([{"verdict": "pass"}] * 9 + [{"verdict": "fail"}])
    assert p["k"] == 9 and p["n"] == 10 and abs(p["p"] - 0.9) < 1e-12
