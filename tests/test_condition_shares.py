"""D101: shares by condition and their paired differences."""
import pandas as pd
import pytest

from vnsoc.analysis import condition_shares as cs


def _frame():
    rows = []
    for i in range(30):
        for c, lab in (("A0", 5), ("A1", 4 if i % 3 == 0 else 1), ("A2", 2), ("A3", 2)):
            if c == "A3" and i < 5:                       # no exact passage for these atoms
                continue
            rows.append({"model": "m", "atom_id": f"a{i}", "condition": c, "language": "vi", "format": "short",
                         "temperature": 0.0, "label": float(lab), "conflict_status": "conflict", "in_dr3": True,
                         "conflict_family": f"f{i}", "guideline": f"g{i % 4}"})
    rows.append(rows[0] | {"atom_id": "ctrl", "conflict_status": "concordant"})
    return pd.DataFrame(rows)


def test_shares_sum_to_one_and_use_conflict_atoms_only():
    s = cs.shares(_frame(), n_boot=200)
    assert [s[c]["n"] for c in ("A0", "A1", "A2", "A3")] == [30, 30, 30, 25]
    for c in s:
        assert sum(s[c][k]["estimate"] for k in cs.OUTCOMES) == pytest.approx(1)
    assert s["A1"]["fs"]["estimate"] == pytest.approx(1 / 3) and s["A1"]["moh"]["estimate"] == pytest.approx(2 / 3)


def test_differences_are_paired_on_common_atoms():
    d = cs.differences(_frame(), n_boot=200)
    assert (d["A1_A0"]["n"], d["A3_A1"]["n"]) == (30, 25)
    assert d["A1_A0"]["moh"]["estimate"] == pytest.approx(2 / 3)
    f = _frame()
    a1 = f[(f.condition == "A1") & ~f.atom_id.isin([f"a{i}" for i in range(5)])]
    assert d["A3_A1"]["moh"]["estimate"] == pytest.approx(1 - a1["label"].isin([1, 2]).mean())
