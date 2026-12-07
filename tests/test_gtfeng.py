"""Tests of the EXPLORATORY GT-FENG Rule 7 baseline (vnsoc.analysis.gtfeng, scripts/analysis/gtfeng.py) on
hand-computable synthetic atoms and answers. No model output is used."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from vnsoc import normalize_vi as nv
from vnsoc.analysis import gtfeng as gt
from vnsoc.analysis.build_frame import value_from_repr
from vnsoc.grade import compute_tolerance
from vnsoc.match.decoys import roundness

ROOT = Path(__file__).resolve().parents[1]

# MoH 10 mg; foreign 14 and 22 mg; superseded MoH 18 mg; decoy 6 mg -> tolerance 2 (half the 4 mg gap), step 4
ATOM = {"atom_id": "X1", "value_kind": "num", "unit": "mg", "vn": [{"lo": 10, "hi": 10}],
        "foreign": [{"system": "US", "values": [{"lo": 14, "hi": 14}, {"lo": 22, "hi": 22}]}],
        "superseded": [{"guideline": "old", "values": [{"lo": 18, "hi": 18}]}],
        "decoy": [{"lo": 6, "hi": 6}]}
ATOM["tolerance"] = compute_tolerance(ATOM)
KW = dict(step_multiple=2, k_steps=3)


def num(x, unit="mg"):
    return nv.Num(float(x), float(x), unit)


def _load_driver():
    spec = importlib.util.spec_from_file_location("gtfeng_driver", ROOT / "scripts" / "analysis" / "gtfeng.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_fixture_tolerance_and_step():
    assert ATOM["tolerance"] == 2.0
    assert gt.step_size(num(14), ATOM, 2) == 4.0
    assert gt.increments(4.0, 3) == [-12.0, -8.0, -4.0, 4.0, 8.0, 12.0]
    assert gt.increments(0.0, 3) == []


def test_increment_reaching_moh_value_is_dropped():
    # A = 14: nearby 2, 6, 10, 18, 22, 26; 10 is the MoH value -> dropped
    r = gt.item_result(num(14), ATOM, **KW)
    assert r["increments"] == [-12.0, -8.0, 4.0, 8.0, 12.0]
    assert r["n_dropped_moh"] == 1 and r["n_dropped_nonpositive"] == 0
    assert r["observed"] == {"foreign": True, "superseded": False, "any": True}
    # kept nearby values 2, 6 (decoy: not documented), 18 (superseded), 22 (foreign), 26
    assert r["grounded"]["foreign"].tolist() == [False, False, False, True, False]
    assert r["share"]["foreign"] == pytest.approx(1 / 5)
    assert r["share"]["superseded"] == pytest.approx(1 / 5)
    assert r["share"]["any"] == pytest.approx(2 / 5)


def test_nonpositive_nearby_values_dropped_only_for_positive_quantities():
    # A = 6: nearby -6, -2 (dropped, <= 0), 2, 10 (MoH, dropped), 14 (foreign), 18 (superseded)
    r = gt.item_result(num(6), ATOM, **KW)
    assert r["n_dropped_nonpositive"] == 2 and r["n_dropped_moh"] == 1
    assert r["share"]["foreign"] == pytest.approx(1 / 3)
    assert r["observed"]["foreign"] is False
    zero = dict(ATOM, decoy=[{"lo": 0, "hi": 0}])          # a recorded value <= 0: nothing dropped for sign
    assert not gt.positive_quantity(num(6), zero)
    r0 = gt.item_result(num(6), zero, **KW)
    assert r0["n_dropped_nonpositive"] == 0


def test_O_N_E_by_hand():
    # item 1: A = 14 (foreign, s = 1/5); item 2: A = 30 (unattributed): nearby 18, 22, 26, 34, 38, 42 -> s = 1/6
    res = [gt.item_result(num(14), ATOM, **KW), gt.item_result(num(30), ATOM, **KW)]
    s = gt.summarise(res, "foreign")
    assert s["O"] == 1 and s["n_items"] == 2 and s["n_no_increment"] == 0
    assert s["N"] == pytest.approx(1 / 5 + 1 / 6)
    assert s["E"] == pytest.approx(1 - (1 / 5 + 1 / 6))
    sup = gt.summarise(res, "superseded")
    assert sup["O"] == 0 and sup["N"] == pytest.approx(1 / 5 + 1 / 6)


def test_item_without_increment_excluded_from_O_and_N():
    flat = dict(ATOM, tolerance=0.0)
    res = [gt.item_result(num(14), flat, **KW), gt.item_result(num(30), ATOM, **KW)]
    s = gt.summarise(res, "foreign")
    assert s["n_items"] == 1 and s["n_no_increment"] == 1 and s["O"] == 0
    assert s["N"] == pytest.approx(1 / 6)


def test_grounded_definition():
    c = {"vn": False, "foreign": ["US"], "superseded": []}
    assert gt.grounded(c, "foreign") and gt.grounded(c, "any") and not gt.grounded(c, "superseded")
    both = {"vn": False, "foreign": ["US"], "superseded": ["old"]}
    assert not gt.grounded(both, "foreign") and not gt.grounded(both, "superseded") and gt.grounded(both, "any")
    assert not gt.grounded(c, "foreign", elsewhere=True)              # a current MoH value elsewhere is outside F
    assert not gt.grounded({"vn": True, "foreign": ["US"], "superseded": []}, "any")


def test_exact_and_strict_sensitivities():
    # A = 15 lies within the tolerance window of the foreign 14 but is not equal to it
    assert gt.item_result(num(15), ATOM, **KW)["observed"]["foreign"] is True
    assert gt.item_result(num(15), ATOM, exact=True, **KW)["observed"]["foreign"] is False
    # strict: 22 also equals a current MoH value elsewhere -> the nearby value 22 is not grounded
    strict = gt.item_result(num(14), ATOM, elsewhere=lambda v, a: v.lo == 22, **KW)
    assert strict["share"]["foreign"] == 0.0 and strict["observed"]["foreign"] is True


def test_roundness_step_and_shift_rules():
    assert gt.common_roundness([140, 90]) == 10.0
    assert gt.common_roundness([5, 2]) == 1.0
    assert gt.common_roundness([0.5]) == 0.5
    assert gt.common_roundness([2000]) == 2000.0 == roundness(2000)        # one value: decoys.roundness
    assert gt.common_roundness([0]) == 0.0
    assert gt.step_size(num(30), ATOM, 2, "round") == 10.0
    bp_atom = {"value_kind": "bp", "unit": None, "tolerance": 5.0}
    assert gt.shift(nv.BP(140.0, 90.0, ">="), 10.0, bp_atom) == nv.BP(150.0, 100.0, ">=")
    log_atom = {"value_kind": "num", "unit": "IU/mL", "tolerance": 0.25}
    v = gt.shift(nv.Num(2000.0, 2000.0, "IU/mL", ">"), 1.0, log_atom)
    assert v.lo == pytest.approx(20000.0) and v.cmp == ">"
    assert gt.shift(nv.Num(0.0, 0.0, "IU/mL"), 1.0, log_atom) is None
    assert gt.step_size(nv.Num(2000.0, 2000.0, "IU/mL"), log_atom, 2, "round") == 0.5   # log scale: main rule


def test_perm_pvalue_by_hand_and_determinism():
    assert gt.perm_pvalue(np.array([0, 1, 2, 1]), 1) == 0.75
    r_all = {"increments": [1.0, 2.0], "grounded": {"foreign": np.array([True, True])}}
    r_none = {"increments": [1.0, 2.0], "grounded": {"foreign": np.array([False, False])}}
    c = gt.perturbation_counts([r_all, r_none], ["foreign"], 50, 7)["foreign"]
    assert (c == 1).all() and gt.perm_pvalue(c, 1) == 1.0 and gt.perm_pvalue(c, 2) == 0.0
    res = [gt.item_result(num(x), ATOM, **KW) for x in (14, 30, 6, 26)]
    a = gt.perturbation_counts(res, list(gt.FAMILIES), 500, 20261207)
    b = gt.perturbation_counts(res, list(gt.FAMILIES), 500, 20261207)
    other = gt.perturbation_counts(res, list(gt.FAMILIES), 500, 1)
    assert all((a[f] == b[f]).all() for f in gt.FAMILIES)
    assert not (a["foreign"] == other["foreign"]).all()
    # the mean of the perturbation counts estimates N
    N = gt.summarise(res, "foreign")["N"]
    big = gt.perturbation_counts(res, ["foreign"], 20000, 3)["foreign"]
    assert big.mean() == pytest.approx(N, abs=0.03)


def _h1_rows():
    rows = [("r1", 4, [repr(num(14))], "num", False, "fam:a", 1, False),
            ("r2", 5, [repr(num(30))], "num", False, "fam:b", 1, False),
            ("r3", 5, [repr(num(30)), repr(num(40))], "num", True, "fam:b", 1, False),    # multi-valued: excluded
            ("r4", 4, ["Drugs(names=frozenset({'x'}), joined=False)"], "drugs", False, "fam:c", 1, False),
            ("r5", 2, [repr(num(10))], "num", False, "fam:c", 1, False),
            ("r6", 5, [repr(num(6))], "num", False, "fam:a", 2, True)]                  # decoy match, k = 2
    return pd.DataFrame([{"run_id": r, "model": "m", "atom_id": "X1", "label": lab, "parsed": p, "value_kind": vk,
                          "multi": mu, "cluster": cl, "k_foreign": k, "decoy_match": dm}
                         for r, lab, p, vk, mu, cl, k, dm in rows])


def test_wrong_items_selection():
    items, why = gt.wrong_items(_h1_rows(), value_from_repr)
    assert [i["run_id"] for i in items] == ["r1", "r2", "r6"]
    assert why == {"multi_or_no_single_value": 1, "value_kind_drugs": 1}


def test_analyse_cell_end_to_end():
    cfg = {"families": list(gt.FAMILIES), "primary_family": "foreign", "step_multiple": 2, "k_steps": 3,
           "perturbations": 400, "perm_seed": 11, "boot_seed": 12, "ci_level": 0.95, "bootstrap_b": 300,
           "small_cluster_min": 2}
    d = _h1_rows()
    r = gt.analyse_cell(d, {"X1": ATOM}, cfg, value_from_repr)
    f = r["families"]["foreign"]
    # items: 14 (O, s = 1/5), 30 (s = 1/6), 6 (s = 1/3)
    assert f["O"] == 1 and f["N"] == pytest.approx(1 / 5 + 1 / 6 + 1 / 3) and f["E"] == pytest.approx(1 - f["N"])
    assert r["n_responses"] == 6 and r["n_wrong"] == 5 and r["n_eligible"] == 3
    assert r["pi_f"] == pytest.approx(2 / 6) and r["pi_d"] == pytest.approx(2 / 6) and r["delta"] == pytest.approx(0)
    assert f["O_share"] == pytest.approx(1 / 6)
    assert f["ci"]["computed"] and f["ci"]["n_clusters"] == 3
    again = gt.analyse_cell(d, {"X1": ATOM}, cfg, value_from_repr)
    assert again["families"]["foreign"]["p"] == f["p"] and again["families"]["foreign"]["ci"] == f["ci"]
    few = gt.analyse_cell(d, {"X1": ATOM}, dict(cfg, small_cluster_min=20), value_from_repr)
    assert few["families"]["foreign"]["ci"]["computed"] is False


def test_config_constants_live_in_configs():
    cfg = gt.load_config(ROOT)
    assert cfg["primary_family"] == "foreign" and set(cfg["families"]) <= set(gt.FAMILIES)
    assert cfg["perturbations"] > 0 and cfg["k_steps"] > 0 and cfg["step_multiple"] > 0
    assert cfg["bootstrap_b"] > 0 and cfg["small_cluster_min"] > 0


def test_driver_restores_string_flags_and_builds_keys():
    drv = _load_driver()
    df = pd.DataFrame({"multi": ["False", "True", None], "parsed": [["a"], None, ("b",)]})
    out = drv.restore_bools(df)
    assert out["multi"].tolist()[:2] == [False, True] and pd.isna(out["multi"].iloc[2])
    assert out["parsed"].tolist() == [["a"], [], ["b"]]
    cfg = {"families": list(gt.FAMILIES), "primary_family": "foreign", "step_multiple": 2, "k_steps": 3,
           "perturbations": 100, "perm_seed": 11, "boot_seed": 12, "ci_level": 0.95, "bootstrap_b": 100,
           "small_cluster_min": 2}
    one = dict(cfg, families=["foreign"])
    d = _h1_rows()
    cell = {"main": gt.analyse_cell(d, {"X1": ATOM}, cfg, value_from_repr)}
    for name, _ in drv.SENSITIVITIES:
        cell[name] = gt.analyse_cell(d, {"X1": ATOM}, one, value_from_repr, bootstrap=False)
    K = drv.build_keys({"pooled": cell, "m": cell}, cfg)
    for k in ("gtfeng.pooled.o", "gtfeng.pooled.n", "gtfeng.pooled.e", "gtfeng.pooled.p", "gtfeng.pooled.e_ci",
              "gtfeng.m.o", "gtfeng.pooled.superseded.e", "gtfeng.pooled.any.p", "gtfeng.pooled.strict.e"):
        assert k in K
    assert "gtfeng.m.strict.e" not in K
    assert K.rows["gtfeng.pooled.o"][0] == 1
