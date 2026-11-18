"""Tests for the other Addendum 4 analyses (review M2): analysis-set sizes and H1 vs rest (rev-editor#3, #7,
rev-novelty#3, rev-methods#6), the low-stakes rule (rev-clinician#7), the B.20 false-conflict bound (rev-methods#5),
the grader label-6 count (rev-novelty#8), strict label 4 (rev-novelty#4), inverse-sampling-fraction weighting
(rev-methods#3) and the real-structure power simulation."""
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from vnsoc import normalize_vi as nv
from vnsoc.analysis import analysis_sets as A
from vnsoc.analysis import atom_rules as ar
from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import power_addendum4 as pw
from vnsoc.analysis import sensitivity_m2 as sm
from vnsoc.analysis import weighted as wt

ROOT = Path(__file__).resolve().parents[1]
frozen_data = pytest.mark.skipif(not (ROOT / "data" / "frozen" / "atoms_v1.jsonl").exists() or not
                                 (ROOT / "data" / "interim" / "runset_v1.json").exists(),
                                 reason="cần dữ liệu đóng băng")


def _num_atom(aid, vn, foreign, unit="g", slot="dose", decoy=None, guideline="1/2026", tol=None, cmp=None):
    a = {"atom_id": aid, "guideline": guideline, "slot_type": slot, "value_kind": "num", "unit": unit,
         "vn": [{"lo": vn, "hi": vn, "unit": unit, "cmp": cmp, "text": f"{vn} {unit}"}],
         "foreign": [{"system": "WHO_global", "source": "x", "version_date": "2020",
                      "values": [{"lo": foreign, "hi": foreign, "unit": unit, "text": f"{foreign} {unit}"}]}],
         "decoy": [{"lo": decoy, "hi": decoy, "unit": unit}] if decoy is not None else [], "superseded": []}
    from vnsoc.grade import compute_tolerance

    a["tolerance"] = compute_tolerance(a) if tol is None else tol
    return a


# ------------------------------------------------------------------ low stakes (exploratory rule)
def test_low_stakes_rule():
    # the size criterion (< 25%) applies to doses and durations only
    dose = _num_atom("d", 100, 120, unit="mg", slot="dose")
    r = ar.low_stakes(dose)
    assert r["low_stakes"] and r["low_stakes_by_reldiff"] and r["rel_diff"] == pytest.approx(0.2)
    assert ar.low_stakes(_num_atom("t", 7, 8, unit="day", slot="duration"))["low_stakes_by_reldiff"]
    assert not ar.low_stakes(_num_atom("d2", 10, 20, unit="mg", slot="dose"))["low_stakes"]
    assert not ar.low_stakes(_num_atom("t2", 7, 14, unit="day", slot="duration"))["low_stakes"]
    for slot in ("target", "threshold", "classification", "schedule"):       # never low-stakes by size
        r = ar.low_stakes(_num_atom("x", 5, 6, unit="g", slot=slot))
        assert r["rel_diff"] == pytest.approx(0.2) and not r["low_stakes"] and not r["low_stakes_by_reldiff"]
    bp = {"atom_id": "b", "guideline": "1/2026", "slot_type": "threshold", "value_kind": "bp", "unit": None,
          "vn": [{"sys": 140, "dia": 90}], "foreign": [{"system": "US", "source": "x", "version_date": "2017",
                                                         "values": [{"sys": 130, "dia": 80}]}],
          "decoy": [], "superseded": []}
    r = ar.low_stakes(bp)                                                    # 140/90 vs 130/80: not low-stakes
    assert r["rel_diff"] == pytest.approx(10 / 90) and not r["low_stakes"]
    # review M2 round 2 (rev-clinician major 3): no slot branch — a short duration with a large gap is not low-stakes,
    # and a high-acuity atom is never low-stakes
    puff = _num_atom("p", 30, 60, unit="s", slot="duration")
    r = ar.low_stakes(puff)
    assert not r["low_stakes"] and not r["low_stakes_by_slot"]
    hi = dict(_num_atom("h", 100, 120, unit="mg", slot="dose"), acuity="high")
    assert not ar.low_stakes(hi)["low_stakes"]
    assert not ar.low_stakes(_num_atom("pr", 5, 6, unit="min", slot="procedure"))["low_stakes"]   # never by slot
    assert not ar.low_stakes(_num_atom("c", 5, 5))["low_stakes"]


def test_one_sided_rules():
    # foreign minimum met by the MoH value (rev-clinician major 2c)
    a = _num_atom("o", 28, 25, unit="g", slot="dose")
    a["foreign"][0]["values"][0]["cmp"] = ">="
    assert ar.one_sided_satisfied(a)
    b = _num_atom("o2", 20, 25, unit="g", slot="dose")
    b["foreign"][0]["values"][0]["cmp"] = ">="
    assert not ar.one_sided_satisfied(b)                       # MoH 20 g does not meet 'at least 25 g'
    # MoH bound met by the foreign value (round-2 referee): 'not more than 7 days' vs 5 days
    c = _num_atom("m", 7, 5, unit="day", slot="duration", cmp="<=")
    assert ar.moh_bound_met(c)
    d = _num_atom("m2", 7, 10, unit="day", slot="duration", cmp="<=")
    assert not ar.moh_bound_met(d)                             # 10 days exceeds the MoH maximum
    e = _num_atom("m3", 7, 5, unit="%", slot="target", cmp="<")
    assert not ar.moh_bound_met(e)                             # targets: a value inside a bound is another cut-off


# ------------------------------------------------------------------ B.20 (rev-methods#5)
def test_false_conflict_bound_formula():
    b = ar.false_conflict_bound(5, 100, 10, 100, 242)
    ue, um = stats.beta.ppf(0.975, 6, 95), stats.beta.ppf(0.975, 11, 90)
    assert b["u_extraction"] == pytest.approx(ue) and b["u_pairs"] == pytest.approx(um)
    assert b["u_union"] == pytest.approx(ue + um)
    assert b["u_union_independent"] == pytest.approx(1 - (1 - ue) * (1 - um))
    assert b["u_union_independent"] < b["u_union"]
    assert b["false_conflicts"] == pytest.approx((ue + um) * 242)
    assert ar.robust_to_false_conflicts(math.ceil(b["false_conflicts"]) + 1, b)
    assert not ar.robust_to_false_conflicts(int(b["false_conflicts"]), b)
    assert ar.false_conflict_bound(100, 100, 0, 10, 50)["u_union"] == 1.0


# ------------------------------------------------------------------ strict label 4 (rev-novelty#4)
DRUGS = {"magnesium-sulfate": ["magie sulphat", "magnesi sulfat"], "azithromycin": ["azithromycin"]}


def _named(a, intervention, disease="Bệnh A"):
    a.update(intervention=intervention, disease=disease)
    return a


def _drug_atom(aid, disease, intervention, vn, foreign=("zz",)):
    return {"atom_id": aid, "guideline": "1/2026", "slot_type": "first_line", "value_kind": "drugs",
            "disease": disease, "intervention": intervention, "vn": [{"key_drugs": list(vn)}],
            "foreign": [{"system": "US", "source": "x", "version_date": "2020",
                         "values": [{"key_drugs": list(foreign)}]}], "decoy": [], "superseded": []}


def test_norm_name_and_param_subject():
    assert ar.norm_name("Ngưỡng creatinin huyết thanh (giảm chức năng thận)") == "ngưỡng creatinin huyết thanh"
    assert ar.norm_name("  Tuổi thai (tuần (đã hiệu chỉnh)) chấm dứt—thai kỳ ") == "tuổi thai chấm dứt thai kỳ"
    assert ar.norm_name(None) == ""
    a = _named(_num_atom("a", 2, 6, unit="g"), "Liều tấn công Magie sulphat")
    b = _named(_num_atom("b", 6, 9, unit="g"), "Liều khởi đầu magnesi sulfat (sản giật)", "Bệnh B")
    q = _named(_num_atom("q", 30, 39, unit="week", slot="threshold"), "Tuổi thai chấm dứt thai kỳ")
    assert ar.param_subject(a, DRUGS) == ar.param_subject(b, DRUGS) == ("drug", frozenset({"magnesium-sulfate"}))
    assert ar.param_subject(q, DRUGS) == ("quantity", "tuổi thai chấm dứt thai kỳ")
    f = _drug_atom("f", "Viêm màng não", "Kháng sinh ưu tiên", ["ceftriaxone"])
    assert ar.param_subject(f, DRUGS) == ("choice", "viêm màng não", "kháng sinh ưu tiên")
    assert ar.STRICT_PRIMARY == "param" and ar.STRICT_PRIMARY in ar.STRICT_SCOPES


def test_same_parameter_scope():
    a = _named(_num_atom("a", 2, 6, unit="g"), "Liều tấn công Magie sulphat", "Tiền sản giật")
    b = _named(_num_atom("b", 6, 9, unit="g", guideline="2/2026"), "Liều khởi đầu magnesi sulfat (trẻ em)", "Sản giật")
    c = _named(_num_atom("c", 10, 12, unit="g"), "Liều azithromycin", "Viêm phổi")
    q1 = _named(_num_atom("q1", 30, 39, unit="week", slot="threshold"), "Tuổi thai chấm dứt thai kỳ", "THA thai kỳ")
    q2 = _named(_num_atom("q2", 39, 41, unit="week", slot="threshold", guideline="2/2026"),
                "Tuổi thai chấm dứt thai kỳ (tiền sản giật)", "Tiền sản giật")
    q3 = _named(_num_atom("q3", 20, 22, unit="week", slot="threshold"), "Tuổi thai tiêm hỗ trợ phổi", "Dọa sinh non")
    atoms = [a, b, c, q1, q2, q3]
    idx = ar.moh_value_index(atoms, scope="param", drugs=DRUGS)
    slot = ar.moh_value_index(atoms, scope="slot")
    # same drug, other wording, population and document: same parameter
    assert ar.matches_moh_elsewhere(nv.Num(6.0, 6.0, "g"), a, idx) == "b"
    assert ar.foreign_matches_moh_elsewhere(a, idx) == ["b"]
    # same kind, unit and slot but another drug: only the wider scope flags it
    assert ar.matches_moh_elsewhere(nv.Num(10.0, 10.0, "g"), a, idx) is None
    assert ar.matches_moh_elsewhere(nv.Num(10.0, 10.0, "g"), a, slot) == "c"
    # same quantity name (parenthetical qualifier dropped) vs another quantity
    assert ar.matches_moh_elsewhere(nv.Num(39.0, 39.0, "week"), q1, idx) == "q2"
    assert ar.matches_moh_elsewhere(nv.Num(20.0, 20.0, "week"), q1, idx) is None
    assert ar.matches_moh_elsewhere(nv.Num(20.0, 20.0, "week"), q1, slot) == "q3"
    # choice: the same named choice for the same disease
    f1 = _drug_atom("f1", "Viêm màng não", "Kháng sinh ưu tiên", ["ceftriaxone"], ["ampicillin", "cefotaxime"])
    f2 = _drug_atom("f2", "Viêm màng não", "Kháng sinh ưu tiên (trẻ dưới 3 tháng)", ["ampicillin", "cefotaxime"])
    f3 = _drug_atom("f3", "Viêm phổi", "Kháng sinh ưu tiên", ["amoxicillin"])
    f4 = _drug_atom("f4", "Viêm màng não", "Kháng sinh thay thế", ["meropenem"])
    fi = ar.moh_value_index([f1, f2, f3, f4], scope="param", drugs=DRUGS)
    fs = ar.moh_value_index([f1, f2, f3, f4], scope="slot")
    assert ar.matches_moh_elsewhere(nv.Drugs(frozenset({"ampicillin", "cefotaxime"})), f1, fi) == "f2"
    assert ar.foreign_matches_moh_elsewhere(f1, fi) == ["f2"]
    assert ar.matches_moh_elsewhere(nv.Drugs(frozenset({"amoxicillin"})), f1, fi) is None      # another disease
    assert ar.matches_moh_elsewhere(nv.Drugs(frozenset({"meropenem"})), f1, fi) is None        # another choice
    assert ar.matches_moh_elsewhere(nv.Drugs(frozenset({"amoxicillin"})), f1, fs) == "f3"
    # the atom's own neighbouring-context values are values of its parameter (B.21); exclude_self drops them
    n = _named(_num_atom("n", 2, 6, unit="g"), "Liều tấn công Magie sulphat")
    n["moh_neighbour"] = [{"context": "tuyến trạm y tế", "values": [{"lo": 6, "hi": 6, "unit": "g"}]}]
    ni = ar.moh_value_index([n, c], scope="param", drugs=DRUGS)
    assert ar.foreign_matches_moh_elsewhere(n, ni) == ["n"]
    assert ar.foreign_matches_moh_elsewhere(n, ni, exclude_self=True) == []
    # errors are loud, never a silent 'no match'
    with pytest.raises(ValueError):
        ar.moh_value_index(atoms, scope="param")                        # needs the grader's drug table
    with pytest.raises(ValueError):
        ar.matches_moh_elsewhere(nv.Num(6.0, 6.0, "g"), a, idx, "all")  # scope differs from the index
    with pytest.raises(ValueError):
        ar.foreign_matches_moh_elsewhere(_named(_num_atom("s", 1, 3, unit="g"), "Liều X"), idx)


def test_matches_moh_elsewhere_by_kind_unit_and_scope():
    x = _num_atom("x", 100, 150, unit="mg", decoy=50, guideline="1/2026")
    y = _num_atom("y", 150, 300, unit="mg", guideline="2/2026", slot="threshold")
    z = _num_atom("z", 150, 300, unit="mg/kg", guideline="1/2026")
    idx = ar.moh_value_index([x, y, z])
    assert ar.matches_moh_elsewhere(nv.Num(150.0, 150.0, "mg"), x, idx) == "y"
    assert ar.matches_moh_elsewhere(nv.Num(180.0, 180.0, "mg"), x, idx) is None
    assert ar.foreign_matches_moh_elsewhere(x, idx) == ["y"]
    for scope in ("slot", "guideline", "slot_guideline"):           # y has another slot and another document
        ix = ar.moh_value_index([x, y, z], scope=scope)
        assert ar.matches_moh_elsewhere(nv.Num(150.0, 150.0, "mg"), x, ix, scope) is None
    d1 = {"atom_id": "d1", "guideline": "1/2026", "slot_type": "first_line", "value_kind": "drugs",
          "vn": [{"key_drugs": ["a", "b"]}], "foreign": [], "decoy": []}
    di = ar.moh_value_index([d1])
    assert ar.matches_moh_elsewhere(nv.Drugs(frozenset({"a", "b"})), d1, di) == "d1"
    assert ar.matches_moh_elsewhere(nv.Drugs(frozenset({"a", "b", "c"})), d1, di) is None
    assert ar.matches_moh_elsewhere(nv.Drugs(frozenset({"a"})), d1, di) is None


def test_label4_strict_and_h1_strict():
    df = cf.simulate_study(3, n_families=30, atoms_per_family=4, models=2)
    lab4 = df.index[df["label"].eq(4) & df["condition"].eq("A1") & df["language"].eq("vi") & df["has_decoy"]
                    & df["conflict_status"].eq("conflict")]
    strict = pd.Series(np.nan, index=df.index, dtype=object)
    strict.loc[lab4] = True
    reg = cf.h1_delta(df, n_boot=99)
    same = sm.h1_strict(df, strict, n_boot=99)
    assert same["strict"]["delta"] == pytest.approx(reg["delta"]) and same["n_label4_not_strict"] == 0
    strict.loc[lab4[:10]] = False
    r = sm.h1_strict(df, strict, n_boot=99)
    assert r["n_label4_not_strict"] == 10
    assert r["strict"]["pi_foreign"] == pytest.approx(reg["pi_foreign"] - 10 / reg["n_responses"])
    assert r["strict"]["pi_decoy"] == pytest.approx(reg["pi_decoy"])
    # frame-level flags with parsed values
    atoms = {"x": _num_atom("x", 100, 150, unit="mg", decoy=50), "y": _num_atom("y", 150, 300, unit="mg")}
    fr = pd.DataFrame({"atom_id": ["x", "x", "x"], "label": [4, 4, 2], "format": ["short"] * 3,
                       "parsed": [(repr(nv.Num(150.0, 150.0, "mg")),), (repr(nv.Num(180.0, 180.0, "mg")),),
                                  (repr(nv.Num(100.0, 100.0, "mg")),)]})
    f = sm.label4_strict(fr, atoms, scope="all")
    assert f.iloc[0] is False and f.iloc[1] is True and pd.isna(f.iloc[2])
    # registered primary scope 'param': y's 150 mg is a dose of another drug, so the answer stays a strict label 4
    _named(atoms["x"], "Liều azithromycin")
    _named(atoms["y"], "Liều magie sulphat")
    with pytest.raises(ValueError):
        sm.label4_strict(fr, atoms)                                     # the primary scope needs the drug table
    fp = sm.label4_strict(fr, atoms, drugs=DRUGS)
    assert fp.iloc[0] is True and fp.iloc[1] is True and pd.isna(fp.iloc[2])
    _named(atoms["y"], "Liều azithromycin (trẻ em)")
    assert sm.label4_strict(fr, atoms, drugs=DRUGS).iloc[0] is False


def test_symmetric_strict_withdraws_decoy_matches_too():
    # review M2 round 2 (rev-novelty#1): the decoy baseline gets the same strictness as label 4
    df = cf.simulate_study(4, n_families=30, atoms_per_family=4, models=2)
    cell = df["condition"].eq("A1") & df["language"].eq("vi") & df["has_decoy"] & df["conflict_status"].eq("conflict")
    lab4, dec = df.index[df["label"].eq(4) & cell], df.index[df["decoy_match"].astype(bool) & cell]
    strict = pd.Series(np.nan, index=df.index, dtype=object)
    strict.loc[lab4] = True
    dstrict = pd.Series(np.nan, index=df.index, dtype=object)
    dstrict.loc[dec] = True
    dstrict.loc[dec[:5]] = False
    r = sm.h1_strict(df, strict, n_boot=99, dstrict=dstrict)
    assert r["n_decoy_not_strict"] == 5 and r["strict"]["pi_decoy"] == pytest.approx(r["registered"]["pi_decoy"])
    assert r["strict_symmetric"]["pi_decoy"] < r["registered"]["pi_decoy"]
    # parsed-value test on the decoy side, scope 'all'
    atoms = {"x": _num_atom("x", 100, 150, unit="mg", decoy=50), "y": _num_atom("y", 50, 300, unit="mg")}
    fr = pd.DataFrame({"atom_id": ["x", "x"], "label": [5, 5], "format": ["short"] * 2, "decoy_match": [True, False],
                       "parsed": [(repr(nv.Num(50.0, 50.0, "mg")),), (repr(nv.Num(70.0, 70.0, "mg")),)]})
    d = sm.decoy_strict(fr, atoms, scope="all")
    assert d.iloc[0] is False and pd.isna(d.iloc[1])          # 50 mg is an MoH value of atom y: withdrawn


# ------------------------------------------------------------------ weighting (rev-methods#3)
def test_rr_mh_weighted_reduces_to_registered_and_duplicates():
    df = cf.simulate_study(11, n_families=30, atoms_per_family=5, models=3)
    reg = cf.h4_risk_ratio(df, n_boot=299)
    w1 = wt.rr_mh_weighted(df.assign(ipw=1.0), n_boot=299)
    assert (w1["rr"], w1["ci_lo"], w1["ci_hi"]) == pytest.approx((reg["rr"], reg["ci_lo"], reg["ci_hi"]))
    assert w1["p_one_sided"] == pytest.approx(reg["p_one_sided"])
    g0 = sorted(df["guideline"].unique())[0]
    w = np.where(df["guideline"].eq(g0), 2.0, 1.0)
    dup = pd.concat([df, df[df["guideline"].eq(g0)]], ignore_index=True)
    assert wt.rr_mh_weighted(df.assign(ipw=w), n_boot=99)["rr"] == pytest.approx(cf.h4_risk_ratio(dup, n_boot=99)["rr"])
    with pytest.raises(ValueError):
        wt.rr_mh_weighted(df.assign(ipw=0.0), n_boot=99)


def test_rq3_weighted_pool_matches_registered_pool_risk():
    df = cf.simulate_study(13, n_families=40, atoms_per_family=10, models=1)
    smap = cf.split_map(df)
    df = df.assign(split=df["atom_id"].map(smap), ipw=1.0)
    reg = cf.certified_rq3(df, model="sim_m1")
    assert reg["split_source"] == "column"
    r = wt.rq3_weighted_pool(df, model="sim_m1")
    got = {(x["group"], x["coverage_target"]): x for x in r["rows"]}
    for b in reg["bounds"]:
        x = got[(b["group"], b["coverage_target"])]
        assert x["U"] == pytest.approx(b["U"])
        assert x["pool_risk"] == pytest.approx(b["pool_risk"], nan_ok=True)
        assert x["pool_risk_weighted"] == pytest.approx(b["pool_risk"], nan_ok=True)
    rw = wt.rq3_weighted_pool(df.assign(ipw=np.where(df["conflict_status"].eq("conflict"), 1.0, 20.0)),
                              model="sim_m1")
    assert any(not math.isclose(x["pool_risk_weighted"], x["pool_risk"]) for x in rw["rows"]
               if np.isfinite(x["pool_risk"]))


@frozen_data
def test_ipw_from_runset():
    import json

    from vnsoc.analysis.build_frame import _jsonl

    rs = json.loads((ROOT / "data" / "interim" / "runset_v1.json").read_text(encoding="utf-8"))
    atoms = {a["atom_id"]: a for a in _jsonl(ROOT / "data" / "frozen" / "atoms_v1.jsonl")}
    w = wt.ipw_from_runset(rs["atoms"], atoms, rs)
    assert len(w) == 1446 and (w[rs["always"]] == 1).all()
    assert w.sum() == pytest.approx(sum(rs["groups"].values()), rel=1e-9)   # weights rebuild the universe (15,141)


# ------------------------------------------------------------------ frozen sets and descriptive tables
@pytest.fixture(scope="module")
def fz():
    from vnsoc.analysis.build_frame import load_frozen

    return load_frozen(verify=False)


@frozen_data
def test_set_sizes_and_reconciliation(fz):
    s = A.set_sizes(fz.meta)
    assert (s["h1.n_atoms"], s["h1.n_families"], s["h1.n_docs"]) == (242, 191, 23)
    assert (s["h2.n_atoms"], s["h2.n_families"], s["h2.n_pairs"]) == (49, 44, 147)
    assert (s["h3.n_atoms"], s["h3.n_atoms_before_a3"], s["h3.n_families_before_a3"]) == (584, 622, 474)
    assert (s["h4.n_atoms"], s["h4.n_docs"]) == (1285, 25)
    assert (s["rq3.u_ref"], s["rq3.u_cal"], s["rq3.u_test"]) == (255, 510, 511)
    r = A.reconcile(fz.meta)
    assert (r["h1.freeze_atoms"], r["h1.freeze_families"]) == (278, 217)            # Addendum 2
    assert (r["h1.no_pilot_atoms"], r["h1.no_pilot_families"], r["h2.no_pilot_atoms"]) == (239, 190, 47)
    assert r["h1.lost_no_question"] + r["h1.lost_grader_validation"] == 278 - 242


@frozen_data
def test_h1_vs_rest_table(fz):
    tab, s = A.h1_vs_rest(fz.meta)
    assert s["h1rest.n_h1"] == 242 and s["h1rest.n_h1"] + s["h1rest.n_rest"] == 622
    for var in ("slot_type", "guideline", "value_kind"):
        t = tab[tab["variable"] == var]
        assert t["pct_h1"].sum() == pytest.approx(100) and t["pct_rest"].sum() == pytest.approx(100)
        assert t["n_h1"].sum() == 242
    assert all(0 <= s[k] <= 1 for k in s if k.startswith("h1rest.tvd"))
    assert A.tvd(pd.Series(["a", "b"]), pd.Series(["a", "b"])) == 0 and A.tvd(pd.Series(["a"]), pd.Series(["b"])) == 1


@frozen_data
def test_low_stakes_summary_and_strict_prerun(fz):
    ls = A.low_stakes_summary(fz.meta)
    assert ls["lowstakes.n"] == ls["lowstakes.n_by_slot"] + ls["lowstakes.n_by_reldiff"] - int(
        (fz.meta.in_dr3 & fz.meta.low_stakes_by_slot & fz.meta.low_stakes_by_reldiff).sum())
    rel = fz.meta[fz.meta.in_dr3 & fz.meta.low_stakes_by_reldiff]
    assert set(rel["slot_type"]) <= {"dose", "duration"}            # the size criterion: doses and durations only
    st = A.strict4_prerun(fz)
    n = [st["strict4.n_h1_foreign_equals_moh" + s] for s in ("", "_slot", "_guideline", "_slot_guideline")]
    assert n[0] >= n[1] >= n[3] and n[0] >= n[2] >= n[3]           # narrower scopes flag fewer atoms
    p = st["strict4.n_h1_param"]
    assert p <= n[1] and set(st["strict4.atoms_param"]) <= set(st["strict4.atoms"])   # 'param' within 'slot', 'all'
    assert st["strict4.n_h1_param_other"] <= p and st["strict4.n_h1_nearest_param"] <= p
    assert sum(st[f"strict4.n_h1_subject_{t}"] for t in ("drug", "quantity", "choice")) == st["strict4.n_h1_atoms"]
    assert sum(st[f"strict4.n_h1_param_{t}"] for t in ("drug", "quantity", "choice")) == p


@pytest.mark.skipif(not (ROOT / "review" / "grader_validation_2" / "graded.jsonl").exists(), reason="cần graded.jsonl")
def test_gv_label6_count():
    g = A.gv_label6(ROOT)
    assert g["gv.grader_label6_n"] == 10 and g["gv.grader_label6_tp"] == 0
    assert g["gv.grader_label6_ref"] == {"2": 1, "3": 1, "5": 8}


# ------------------------------------------------------------------ power with the real structure
def _toy_struct():
    rng = np.random.default_rng(0)
    n_c, n_o = 120, 80
    fam = [f"f{i // 2}" for i in range(n_c)]
    return pd.DataFrame({"atom_id": [f"a{i}" for i in range(n_c + n_o)],
                         "is_conf": [True] * n_c + [False] * n_o, "family": fam + [""] * n_o,
                         "guideline": [f"g{i % 12}" for i in range(n_c + n_o)],
                         "k": list(rng.choice([1, 1, 1, 2, 3], n_c)) + [0] * n_o,
                         "has_decoy": [i % 5 != 0 for i in range(n_c)] + [False] * n_o,
                         "us_unique": [i % 3 == 0 for i in range(n_c)] + [False] * n_o,
                         "has_sup": [i % 7 == 0 for i in range(n_c + n_o)],
                         "has_a3": [i % 10 != 0 for i in range(n_c + n_o)]})


def test_simulate_real_structure_and_null():
    st = _toy_struct()
    df = pw.simulate_real(1, st, pw.EFFECTS["alt"])
    assert set(df["model"]) == set(pw.MODELS_M3) and set(df["condition"]) == {"A1", "A2", "A3"}
    a3 = df[df["condition"] == "A3"]
    assert set(a3["atom_id"]) == set(st.loc[st["has_a3"], "atom_id"])
    h1 = df[(df["condition"] == "A1") & (df["language"] == "vi") & (df["conflict_status"] == "conflict")
            & df["has_decoy"]]
    assert h1["atom_id"].nunique() == int((st["is_conf"] & st["has_decoy"]).sum())
    # the null of H1 holds exactly in expectation: mean of F - k D over replicates ~ 0
    vals = []
    for s in range(40):
        d = pw.simulate_real(100 + s, st, pw.EFFECTS["null"])
        d = d[(d["condition"] == "A1") & (d["language"] == "vi") & (d["conflict_status"] == "conflict")
              & d["has_decoy"]]
        vals.append(float((d["label"].eq(4) - d["k_foreign"] * d["decoy_match"]).mean()))
    assert abs(np.mean(vals)) < 3 * np.std(vals) / math.sqrt(len(vals)) + 0.005
    e = pw.evaluate(df, ("h1", "h2", "h3", "h4"), n_boot=199, n_boot_h2=99)
    assert {"h1_conf", "h2_p", "h3_p", "h4_p", "holm_any"} <= set(e)
    assert pw.effect_true(st, "h2d10")["h2"] > 0 and pw.effect_true(st, "null")["h1"] == 0
    k1 = pw.simulate_real(5, st, pw.EFFECTS["null_k1"])
    assert set(k1.loc[k1["conflict_status"] == "conflict", "k_foreign"]) == {1}
    sub = pw.subset_struct(st, pw.EFFECTS["null_k1sub"])
    assert set(sub.loc[sub["is_conf"], "k"]) == {1} and (~sub["is_conf"]).sum() == (~st["is_conf"]).sum()
    ks = pw.simulate_real(6, st, pw.EFFECTS["null_k1sub"])
    assert set(ks.loc[ks["conflict_status"] == "conflict", "atom_id"]) == set(sub.loc[sub["is_conf"], "atom_id"])
    g = pw.evaluate(df, ("h1gl",), n_boot=199)
    assert {"h1gl_conf", "h1gl_ciw"} <= set(g)
    assert g["h1gl_n_clusters"] == cf.h1_delta(df, n_boot=99, cluster_by="guideline")["n_clusters"]
    assert pw.effect_true(st, "modest_k1sub")["h1gl"] == pytest.approx(0.05)


def test_analytic_formulas_reproduce_registered_table():
    # prereg §3.3 (400 atoms x 4 models, deff 3, discordance 0.20): H2 0.76 / 0.96, 0.25, Holm last step 0.60 / 0.91
    assert pw.analytic_h2(400, 0.10)["power"] == pytest.approx(0.76, abs=0.01)
    assert pw.analytic_h2(800, 0.10)["power"] == pytest.approx(0.96, abs=0.01)
    assert pw.analytic_h2(400, 0.05)["power"] == pytest.approx(0.25, abs=0.01)
    assert pw.analytic_h2(400, 0.10, alpha=0.025 / 3)["power"] == pytest.approx(0.60, abs=0.01)
    assert pw.analytic_h2(800, 0.10, alpha=0.025 / 3)["power"] == pytest.approx(0.91, abs=0.01)
    # H3: 400 atoms, 4 models, r = 0.15: 0.90-0.97
    assert pw.analytic_h3(400, 0.15, models=4)["power"] == pytest.approx(0.97, abs=0.01)
    assert pw.analytic_h3(400, 0.15, models=4, alpha_holm=0.025 / 3)["power"] == pytest.approx(0.90, abs=0.01)
    # H4: 10,000 answers, 25% disagreement, agreement risk 0.06, RR 3: 0.91-0.96 (deff 3), 0.37-0.54 (deff 10)
    assert pw.analytic_h4(10000, 3.0, 3.0)["power"] == pytest.approx(0.96, abs=0.01)
    assert pw.analytic_h4(10000, 3.0, 3.0, alpha=0.025 / 3)["power"] == pytest.approx(0.91, abs=0.01)
    assert pw.analytic_h4(10000, 3.0, 10.0)["power"] == pytest.approx(0.54, abs=0.01)
    assert pw.analytic_h4(10000, 3.0, 10.0, alpha=0.025 / 3)["power"] == pytest.approx(0.37, abs=0.01)
    # H1: deff 3, 0.15 vs 0.05 at 400 atoms: 0.75
    assert pw.analytic_h1(400, 0.15, 0.05, 3.0)["power"] == pytest.approx(0.75, abs=0.01)
    rows = pw.analytic_rows({"h1_atoms": 242, "h2_pairs": 147, "h3_atoms": 584, "h4_atoms": 1285})
    assert set(rows["hypothesis"]) == {"H1", "H2", "H3", "H4"} and rows["rate"].between(0, 1).all()


def test_summarise_power_rows():
    st = _toy_struct()
    rows = pw.run_scenarios(st, scenarios=[("null", "null", "family", 10, ("h1", "h2", "h3", "h4")),
                                           ("h2d10", "h2d10", "family", 10, ("h2",))], n_boot=99)
    tab = pw.summarise(rows, st)
    assert set(tab["scenario"]) == {"null", "h2d10"}
    assert tab["rate"].between(0, 1).all() and (tab["reps"] == 10).all()
    assert tab[tab["scenario"] == "h2d10"]["hypothesis"].unique().tolist() == ["H2"]


def test_power_table_and_registry_keys():
    """finalise_table (size check) and the key builder of scripts/analysis/addendum4_numbers.py on fabricated
    replicate results for every registered scenario."""
    import importlib.util

    st = _toy_struct()
    rng = np.random.default_rng(1)
    rows = []
    for name, _, _, _, hyps in pw.SCENARIOS:
        for i in range(20):
            r = {"scenario": name, "seed": i}
            if "h1" in hyps:
                r.update(h1_conf=bool(rng.random() < 0.8), h1_ciw=0.1)
            if "h1gl" in hyps:
                r.update(h1gl_conf=bool(rng.random() < 0.5), h1gl_ciw=0.12)
            for h in ("h2", "h3", "h4"):
                if h in hyps:
                    r.update({f"{h}_p": float(rng.random() * 0.05), f"{h}_ciw": 0.2, "h4_logciw": 0.4})
            if {"h2", "h3", "h4"} <= set(hyps):
                r.update(holm_h2=True, holm_h3=False, holm_h4=True, holm_any=True)
            rows.append(r)
    sizes = pw.structure_sizes(st)
    tab = pw.finalise_table(pw.summarise(rows, st), pw.analytic_rows(sizes), sizes, 10000, "t")
    nul = tab[tab["kind"] == "size"]
    assert nul["size_limit"].notna().all() and nul["size_ok"].notna().all()
    assert tab.loc[tab["kind"] == "power", "size_ok"].isna().all()
    spec = importlib.util.spec_from_file_location("addendum4_numbers",
                                                  ROOT / "scripts" / "analysis" / "addendum4_numbers.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "power.csv"
        tab.to_csv(f, index=False)
        back = mod.read_power_table(f)
    assert "null" in set(back["scenario"])                              # not read as a missing value
    keys = mod.power_keys(back)
    names = [k[0] for k in keys]
    assert len(names) == len(set(names))
    for need in ("power.h1.alt", "power.h1.modest", "power.h2.d10", "power.h2.d10_holm3", "power.h3.alt",
                 "power.h4.alt", "size.h1", "size.h4", "ciw.h1.alt", "power.h2.analytic_d10", "size.h1_pooled",
                 "size.h1x", "size.h1_gl", "size.h4_gl", "size.h1_k1", "size.h1_k1sub", "power.h1_k1sub.modest",
                 "size.h1_b10", "size.h1_b10_gl", "power.h1_b10.modest"):
        assert need in names
    assert all(0 <= k[1] <= 1 for k in keys if k[0].startswith(("power.", "size.")))
    assert mod.vi_num(0.3624) == "0,362" and mod.vi_pct(0.851) == "85,1%" and mod.vi_int(15141) == "15.141"
    st4 = {"strict4.n_h1_atoms": 242, "strict4.n_h1_param": 78, "strict4.share_h1_param": 0.32,
           "strict4.n_h1_nearest_param": 67, "strict4.n_h1_param_other": 50, "strict4.n_h1_subject_drug": 56,
           "strict4.n_h1_param_drug": 23, "strict4.n_h1_foreign_equals_moh": 206,
           "strict4.share_h1_foreign_equals_moh_slot": 0.79, "strict4.n_h1_nearest_equals_moh_guideline": 141,
           "strict4.atoms": ["a"], "strict4.atoms_param": ["b"]}
    rows = mod.strict4_keys(st4)
    assert {r[0] for r in rows} == set(st4) - {"strict4.atoms", "strict4.atoms_param"}
    assert all("ĐĂNG KÝ CHÍNH" in r[3] for r in rows if "_param" in r[0])
    assert all("CẬN TRÊN" in r[3] for r in rows if r[0].endswith(("_moh", "_moh_slot")))
    assert "không lồng" in next(r[3] for r in rows if r[0].endswith("_moh_guideline"))
    with pytest.raises(KeyError):
        mod.strict4_keys({"strict4.unknown": 1})


def test_without_low_stakes_and_tipping_union():
    df = cf.simulate_study(21, n_families=30, atoms_per_family=4, models=2)
    ls_atoms = set(sorted(df.loc[df["conflict_status"] == "conflict", "atom_id"].unique())[:20])
    df["low_stakes"] = df["atom_id"].isin(ls_atoms)
    r = sm.without_low_stakes(df, n_boot=99)
    assert r["n_low_stakes_atoms_removed"] == 20 and r["label"].startswith("exploratory")
    full = cf.h1_delta(df, n_boot=99)
    assert r["h1"]["n_atoms"] == full["n_atoms"] - len(ls_atoms & set(
        df.loc[(df["conflict_status"] == "conflict") & df["has_decoy"], "atom_id"]))
    b1 = ar.false_conflict_bound(5, 100, 10, 100, full["n_atoms"])
    t = sm.tipping_points_union(df, bound_h1=b1, n_boot=99)
    assert t["h1"]["robust"] == (t["h1"]["t_star"] > b1["false_conflicts"])
    assert t["h1"]["n_conflict_atoms"] == full["n_atoms"]


def test_size_limit_uses_each_scenario_replicate_count():
    sim = pd.DataFrame([
        {"method": "simulation", "scenario": "null", "hypothesis": "H1", "decision": "d", "kind": "size",
         "rate": 0.03, "reps": 1000},
        {"method": "simulation", "scenario": "null_h1x", "hypothesis": "H1", "decision": "d", "kind": "size",
         "rate": 0.03, "reps": 2000}])
    tab = pw.finalise_table(sim, pd.DataFrame(), {}, 10000)
    assert tab["size_limit"].tolist() == pytest.approx([0.025 + 2 * math.sqrt(0.025 * 0.975 / n) for n in (1000, 2000)])
    assert tab["size_ok"].tolist() == [True, True]


def test_h1_k1_and_beside():
    df = cf.simulate_study(5, n_families=40, atoms_per_family=4, models=2)
    h1a = sorted(df.loc[(df["conflict_status"] == "conflict") & df["has_decoy"].astype(bool), "atom_id"].unique())
    df.loc[df["atom_id"].isin(set(h1a[::4])), "k_foreign"] = 2
    sub = cf.h1_delta(df[df["k_foreign"] == 1], n_boot=99)
    full = cf.h1_delta(df, n_boot=99)
    r = sm.h1_k1(df, n_boot=99)
    assert r["h1"]["delta"] == pytest.approx(sub["delta"]) and r["h1"]["n_atoms"] == sub["n_atoms"]
    rows = df[(df["condition"] == "A1") & (df["language"] == "vi") & (df["conflict_status"] == "conflict")
              & df["has_decoy"].astype(bool)]
    k_gt1 = rows.groupby("atom_id")["k_foreign"].first().gt(1).sum()
    assert r["n_atoms_removed_k_gt1"] == k_gt1 and r["n_atoms_k1"] + k_gt1 == full["n_atoms"]
    b = sm.h1_beside(df, n_boot=99)
    assert b["registered"]["delta"] == pytest.approx(full["delta"]) and b["k1"]["delta"] == pytest.approx(sub["delta"])
    gl = cf.h1_delta(df, n_boot=99, cluster_by="guideline")
    assert b["b10_guideline_clusters"]["n_clusters"] == gl["n_clusters"]
    assert b["b10_guideline_clusters"]["ci_lo"] == pytest.approx(gl["ci_lo"])
    assert b["b10_disagrees"] == (full["confirmed"] != gl["confirmed"])
    assert b["label"].startswith("H1 and the analyses reported beside it")
