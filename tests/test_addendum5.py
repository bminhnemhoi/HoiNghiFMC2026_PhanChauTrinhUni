"""Tests of the EXPLORATORY Addendum 5 analyses (vnsoc.analysis.addendum5, scripts/analysis/addendum5.py) on
hand-computable synthetic rows and atoms. No model output is read."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from vnsoc import normalize_vi as nv
from vnsoc.analysis import addendum5 as a5
from vnsoc.analysis import atom_rules as ar
from vnsoc.analysis.build_frame import value_from_repr
from vnsoc.grade import compute_tolerance

ROOT = Path(__file__).resolve().parents[1]
CFG = a5.load_config(ROOT)
KW = dict(B=500, seed=1)


def num(x, unit="mg"):
    return nv.Num(float(x), float(x), unit)


def rp(x, unit="mg"):
    return [repr(num(x, unit))]


def _driver():
    spec = importlib.util.spec_from_file_location("a5_driver", ROOT / "scripts" / "analysis" / "addendum5.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def row(model, atom, cond, label, parsed=(), lang="vi", fam=None, **kw):
    return {"model": model, "atom_id": atom, "condition": cond, "format": "short", "language": lang, "sample_idx": 0,
            "temperature": 0.0, "label": label, "parsed": list(parsed), "conflict_family": fam or f"F{atom}",
            "guideline": "g", "passage_has_alt_value": False, "in_h3": True, "in_dr3": True,
            "question_id": f"{atom}#{cond}#{lang}", "retrieved_ids": [], "decoy_match": False, "partial": False,
            "foreign_sources": "", **kw}


# ------------------------------------------------------------------ configuration
def test_config_constants():
    assert CFG["bootstrap_b"] == 10000 and CFG["boot_seed"] == 20261001
    assert tuple(CFG["a53"]["class_order"]) == a5.CLASSES
    assert CFG["a53"]["scale_exponents"] == [-3, -1, 1, 3] and CFG["a53"]["near_miss_multiple"] == 2
    assert CFG["a51"]["doc_labels"] == [3, 4] and CFG["a51"]["undoc_labels"] == [5]


# ------------------------------------------------------------------ A5.1
def _a51_frame():
    m = "qwen3_8b"
    rows = []
    for aid, (l1, p1, l3, p3) in {
        "a1": (4, rp(20), 4, rp(20)),       # documented, kept
        "a2": (3, rp(30), 2, rp(10)),       # documented, not kept
        "a3": (5, rp(40), 5, rp(40)),       # undocumented, kept
        "a4": (5, rp(50), 2, rp(10)),       # undocumented, not kept
        "a5": (5, rp(60), 5, rp(61)),       # undocumented, another value: not kept (identity, no tolerance)
        "a6": (6, [], 2, rp(10)),           # excluded: no value at A1
        "a7": (4, rp(20), np.nan, []),      # excluded: A3 not graded
        "a8": (5, [], 5, []),               # excluded: no parsed A1 value (unit_mismatch)
        "a9": (2, rp(10), 2, rp(10)),       # MoH, kept (descriptive rho_moh)
    }.items():
        rows += [row(m, aid, "A1", l1, p1), row(m, aid, "A3", l3, p3)]
    return pd.DataFrame(rows)


def test_a51_hand_computed_shares_and_exclusions():
    p = a5.persistence_status(a5.persistence_pairs(_a51_frame(), models=["qwen3_8b"]), CFG["a51"])
    r = a5.persistence_cell(p, CFG, **KW)
    assert r["n_pairs_all"] == 9 and r["n_analysed"] == 6
    assert (r["n_excluded_no_value"], r["n_excluded_missing"], r["n_excluded_no_parsed"]) == (1, 1, 1)
    assert (r["n_doc"], r["k_doc"], r["n_undoc"], r["k_undoc"], r["n_moh"], r["k_moh"]) == (2, 1, 3, 1, 1, 1)
    assert r["rho_doc"] == pytest.approx(1 / 2) and r["rho_undoc"] == pytest.approx(1 / 3)
    assert r["diff"] == pytest.approx(1 / 6) and r["diff_ci"]["estimate"] == pytest.approx(1 / 6)
    assert "p_one_sided" not in r["diff_ci"]                        # no P values
    t = a5.transition_table(p)
    assert t["documented"]["documented"] == 1 and t["documented"]["moh"] == 1 and t["documented"]["missing"] == 1
    assert t["undocumented"]["undocumented"] == 3 and t["no_value"]["moh"] == 1


def test_a51_b22_drops_flagged_passages():
    f = _a51_frame()
    f.loc[f["atom_id"].eq("a3"), "passage_has_alt_value"] = True
    r = a5.a51(f.assign(retrieved_ids=[[] for _ in range(len(f))]), CFG, questions={}, **KW)
    assert r["primary"]["diff"] == pytest.approx(1 / 6)
    assert r["b22"]["n_pairs_flagged_removed"] == 1
    assert r["b22"]["rho_undoc"] == pytest.approx(0.0) and r["b22"]["diff"] == pytest.approx(0.5)


def test_a51_a2_analogue_keeps_only_gold_retrieved():
    m = "qwen3_8b"
    rows = [row(m, "b1", "A1", 4, rp(20)), row(m, "b1", "A2", 4, rp(20), retrieved_ids=["C1", "C9"]),
            row(m, "b2", "A1", 4, rp(20)), row(m, "b2", "A2", 2, rp(10), retrieved_ids=["C8"])]
    q = {"b1#A2#vi": {"gold_chunk_ids": ["C1"]}, "b2#A2#vi": {"gold_chunk_ids": ["C2"]}}
    p = a5.persistence_pairs(pd.DataFrame(rows), to_condition="A2", models=[m], questions=q, gold_only=True)
    assert p.set_index("atom_id")["gold_hit"].to_dict() == {"b1": True, "b2": False}


def test_paired_difference_uses_the_same_resamples():
    # identical numerators and denominators in 25 clusters: a paired bootstrap gives 0 in every replicate
    rng = np.random.default_rng(0)
    cl = np.repeat([f"f{i}" for i in range(25)], 4)
    den = np.ones(100)
    k = rng.integers(0, 2, 100).astype(float)
    r = a5.paired_diff_ci(cl, k, den, k, den, B=300, seed=2)
    assert r["estimate"] == 0 and r["lo"] == 0 and r["hi"] == 0
    s = a5.share_ci(cl, k, den, B=300, seed=2)
    assert s["estimate"] == pytest.approx(k.mean()) and s["lo"] < s["estimate"] < s["hi"]


# ------------------------------------------------------------------ A5.2
def test_a52_phi_by_hand():
    m = "qwen3_8b"
    cue = {f"c{i}": "CDC|2020-01" for i in range(1, 7)}
    conf = pd.DataFrame([
        row(m, "c1", "A1", 4, foreign_sources="CDC|2020-01"),
        row(m, "c2", "A1", 2),
        row(m, "c3", "A1", 4, foreign_sources="CDC|2020-01"),
        row(m, "c4", "A1", 2),
        row(m, "c5", "A1", 4, foreign_sources="CDC|2020-01;WHO|2019"),
        row(m, "c6", "A1", 4, foreign_sources="CDC|2020-01"),
        row(m, "c1", "A3", 2), row(m, "c3", "A3", 5),
    ])
    pc = pd.DataFrame([
        row(m, "c1", "PC", 4, foreign_sources="CDC|2020-01"),      # cued -> A1 cued
        row(m, "c2", "PC", 3, foreign_sources="WHO;CDC|2020-01"),   # cued (key matched with boundaries) -> A1 not
        row(m, "c3", "PC", 4, foreign_sources="WHO|2019"),          # another record: not cued -> A1 cued
        row(m, "c4", "PC", 2),                                      # not cued -> A1 not
        row(m, "c5", "PC", 6),                                      # abstains: not cued -> A1 cued
        row(m, "c6", "PC", np.nan),                                 # not graded: pair excluded
    ])
    r = a5.a52(conf, pc, cue, dict(CFG, models=[m]), **KW)
    P = r["primary"]
    assert P["n_pairs"] == 5 and (P["n_pc_cued"], P["k1"], P["n_pc_other"], P["k0"]) == (2, 1, 3, 2)
    assert P["phi1"] == pytest.approx(1 / 2) and P["phi0"] == pytest.approx(2 / 3)
    assert P["diff"] == pytest.approx(-1 / 6)
    x = r["crosstab_h3"]
    assert x["pc1_a11"]["moh"] == 1 and x["pc0_a11"]["undocumented"] == 1 and x["pc0_a11"]["missing"] == 1
    assert sum(sum(v.values()) for v in x.values()) == 5
    assert a5.a52(conf, None, cue, CFG, **KW)["computed"] is False


# ------------------------------------------------------------------ A5.3 classes and precedence
# MoH 10 mg; foreign 14 and 22 mg; superseded 18 mg; decoy 6 mg -> tolerance 2
X = {"atom_id": "X", "guideline": "g1", "value_kind": "num", "unit": "mg", "slot_type": "dose", "intervention": "x",
     "vn": [{"lo": 10, "hi": 10, "unit": "mg"}],
     "foreign": [{"system": "US", "source": "CDC", "version_date": "2020",
                  "values": [{"lo": 14, "hi": 14, "unit": "mg"}, {"lo": 22, "hi": 22, "unit": "mg"}]}],
     "superseded": [{"guideline": "old", "values": [{"lo": 18, "hi": 18, "unit": "mg"}]}],
     "decoy": [{"lo": 6, "hi": 6, "unit": "mg"}]}
X["tolerance"] = compute_tolerance(X)
# MoH 100 mg; foreign 150 mg -> tolerance 25
W = {"atom_id": "W", "guideline": "g1", "value_kind": "num", "unit": "mg", "slot_type": "dose", "intervention": "w",
     "vn": [{"lo": 100, "hi": 100, "unit": "mg"}],
     "foreign": [{"system": "US", "source": "S", "version_date": "2020", "values": [{"lo": 150, "hi": 150,
                                                                                    "unit": "mg"}]}]}
W["tolerance"] = compute_tolerance(W)
# another atom: foreign 30 mg (dose) and a derived foreign 40 mg; a third: foreign 30 mg but slot 'threshold'
Y = {"atom_id": "Y", "guideline": "g2", "value_kind": "num", "unit": "mg", "slot_type": "dose", "intervention": "y",
     "vn": [{"lo": 5, "hi": 5, "unit": "mg"}],
     "foreign": [{"system": "EU_UK", "values": [{"lo": 30, "hi": 30, "unit": "mg"},
                                                {"lo": 40, "hi": 40, "unit": "mg", "derived": True}]}]}
T = dict(Y, atom_id="T", slot_type="threshold", foreign=[{"system": "US", "values": [{"lo": 50, "hi": 50,
                                                                                      "unit": "mg"}]}])
# an MoH value 30 mg of another atom (T3 elsewhere, scope 'all' for the test)
Z = {"atom_id": "Z", "guideline": "g3", "value_kind": "num", "unit": "mg", "slot_type": "dose", "intervention": "z",
     "vn": [{"lo": 30, "hi": 30, "unit": "mg"}]}


def _cls(vals, atom=X, *, decoy=False, partial=False, elsewhere=False, other=False, near=2.0):
    return a5.classify_unattributed(vals, atom, decoy_match=decoy, partial=partial,
                                    elsewhere=lambda v, a: elsewhere, other_record=lambda v, a: other,
                                    exponents=[-3, -1, 1, 3], near_multiple=near)


def test_fixture_tolerances():
    assert X["tolerance"] == 2.0 and W["tolerance"] == 25.0


def test_class_precedence_first_class_wins():
    every = dict(decoy=True, partial=True, elsewhere=True, other=True)
    assert _cls([num(0.014)], **every) == "T1_decoy"
    assert _cls([num(0.014)], **dict(every, decoy=False)) == "T2_partial_moh"
    assert _cls([num(0.014)], **dict(every, decoy=False, partial=False)) == "T3_moh_elsewhere"
    assert _cls([num(0.014)], other=True) == "T4_other_atom_record"
    assert _cls([num(0.014)]) == "T5_scale"                       # 0.014 x 10^3 = 14 (foreign)
    # T5 before T6: 15 x 10 = 150 (foreign of W) and, with a wide near-miss band, 15 is also near 100
    assert _cls([num(15)], W, near=10.0) == "T5_scale"
    assert _cls([num(70)], W) == "T6_near_moh"                    # |70 - 100| = 30 in (25, 50]
    assert _cls([num(300)], W) == "T7_other"
    assert _cls([], X) == "T7_other"                              # no parsed value (unit_mismatch)


def test_any_parsed_value_decides():
    assert _cls([num(300), num(70)], W) == "T6_near_moh"          # 70 is near the MoH value, 300 is nothing
    assert _cls([num(70), num(0.15)], W) == "T5_scale"            # 0.15 x 10^3 = 150: T5 is tried before T6
    assert _cls([num(70), num(1.5)], W) == "T6_near_moh"          # 1.5 x 10^k (0.0015, 0.15, 15, 1500): no T5


def test_scale_match_exponents_and_kinds():
    assert a5.scale_match(num(0.014), X, [-3, -1, 1, 3]) == 3     # 14 foreign
    assert a5.scale_match(num(100), X, [-3, -1, 1, 3]) == -1      # 10 MoH
    assert a5.scale_match(num(1.0), X, [-3, -1, 1, 3]) == 1       # 10 MoH
    assert a5.scale_match(num(1.8), X, [-3, -1, 1, 3]) is None    # 18 is superseded only: not a T5 target
    assert a5.scale_match(num(1.5), W, [-3, -1, 1, 3]) is None    # 0.0015, 0.15, 15, 1500
    bp = dict(X, value_kind="bp")
    assert a5.scale_match(nv.BP(120.0, 80.0), bp, [1]) is None


def test_near_moh_needs_positive_tolerance_and_numeric_kind():
    assert a5.near_moh(num(70), W, 2.0) and not a5.near_moh(num(70), W, 1.0)
    assert not a5.near_moh(num(70), dict(W, tolerance=0.0), 2.0)
    assert not a5.near_moh(nv.Drugs(frozenset({"x"})), dict(W, value_kind="drugs"), 2.0)
    bp = {"atom_id": "B", "value_kind": "bp", "vn": [{"sys": 140, "dia": 90}], "tolerance": 5.0}
    assert a5.near_moh(nv.BP(148.0, 90.0), bp, 2.0) and not a5.near_moh(nv.BP(152.0, 90.0), bp, 2.0)


def test_other_record_index_same_kind_unit_slot_and_not_self():
    idx = a5.other_record_index([X, Y, T])
    assert a5.matches_other_record(num(30), X, idx) == "Y"        # Y foreign 30 mg, same slot
    assert a5.matches_other_record(num(40), X, idx) is None       # derived value not indexed
    assert a5.matches_other_record(num(50), X, idx) is None       # T: other slot type
    assert a5.matches_other_record(num(22), X, idx) is None       # X's own foreign value: not 'another atom'
    assert a5.matches_other_record(num(18), Y, idx) == "X"        # superseded values count
    assert a5.matches_other_record(num(30, "g"), dict(X, unit="g"), idx) is None   # another unit


def test_classify_frame_with_real_indices_t3_beats_t4():
    atoms = {a["atom_id"]: a for a in (X, Y, Z, W)}
    moh = ar.moh_value_index(atoms.values(), scope="all")
    rec = a5.other_record_index(atoms.values())
    d = pd.DataFrame([
        row("m", "X", "A1", 5, rp(30)),                 # 30: MoH of Z (T3) and foreign of Y (T4) -> T3
        row("m", "X", "A1", 5, rp(0.022)),              # x 10^3 = 22 (own foreign) -> T5
        row("m", "X", "A1", 5, rp(40)),                 # nothing -> T7 (Y's 40 is derived)
        row("m", "X", "A1", 5, rp(30), decoy_match=True),
        row("m", "X", "A1", 4, rp(14)),                 # not label 5 -> no class
    ])
    cfg = dict(CFG, a53=dict(CFG["a53"], elsewhere_scope="all"))
    c = a5.classify_frame(d, atoms, cfg, moh_index=moh, record_index=rec, value_from_repr=value_from_repr)
    assert c.tolist() == ["T3_moh_elsewhere", "T5_scale", "T7_other", "T1_decoy", None]
    comp = a5.composition(d.assign(a53_class=c, parse_method="answer_line"), ci=False, **KW)
    assert comp["n"] == 4 and comp["counts"]["T3_moh_elsewhere"] == 1 and comp["shares"]["T7_other"] == 0.25


# ------------------------------------------------------------------ A5.4
def test_mann_whitney_ties_half():
    assert a5.mann_whitney([3, 2], [1, 2]) == (3.5, 4)
    assert a5.mann_whitney([], [1]) == (0.0, 0)


def test_auroc_strata_weighted_by_pairs_models_equal():
    rows = []
    for lp in (3.0,):
        rows.append({"model": "m1", "value_kind": "num", "label": 2, "lp": lp, "conflict_family": "f1"})
    for lp in (1.0, 2.0):
        rows.append({"model": "m1", "value_kind": "bp", "label": 4, "lp": lp, "conflict_family": "f2"})
    rows += [{"model": "m1", "value_kind": "drugs", "label": 1, "lp": 1.0, "conflict_family": "f3"},
             {"model": "m1", "value_kind": "cat", "label": 4, "lp": 2.0, "conflict_family": "f4"},
             {"model": "m2", "value_kind": "num", "label": 2, "lp": 1.0, "conflict_family": "f1"},
             {"model": "m2", "value_kind": "num", "label": 4, "lp": 2.0, "conflict_family": "f2"},
             {"model": "m3", "value_kind": "num", "label": 2, "lp": 1.0, "conflict_family": "f1"}]
    d = pd.DataFrame(rows).assign(guideline="g")
    r = a5.auroc_by_model(d, d["label"].isin([1, 2]), d["label"].eq(4), CFG["a54"]["strata"], ["m1", "m2", "m3"],
                          ci=False, **KW)
    assert r["per_model"]["m1"]["auroc"] == pytest.approx(2 / 3)    # (2 + 0) / (2 + 1), not the strata mean 1/2
    assert r["per_model"]["m1"]["strata"]["num_bp"]["auroc"] == 1.0
    assert r["per_model"]["m2"]["auroc"] == 0.0
    assert r["models_used"] == ["m1", "m2"]                          # m3 has no label-4 answer
    assert r["pooled"] == pytest.approx(1 / 3)


def test_auroc_bootstrap_degenerate_when_every_family_is_alike():
    rows = []
    for i in range(25):
        rows += [{"model": "m1", "value_kind": "num", "label": 2, "lp": 0.0, "conflict_family": f"f{i}"},
                 {"model": "m1", "value_kind": "num", "label": 4, "lp": -1.0, "conflict_family": f"f{i}"}]
    d = pd.DataFrame(rows).assign(guideline="g")
    r = a5.auroc_by_model(d, d["label"].eq(2), d["label"].eq(4), CFG["a54"]["strata"], ["m1"], B=200, seed=3)
    assert r["pooled"] == 1.0 and r["ci"]["lo"] == 1.0 and r["ci"]["hi"] == 1.0
    few = a5.auroc_by_model(d[d["conflict_family"].isin(["f1", "f2"])], d["label"].eq(2), d["label"].eq(4),
                            CFG["a54"]["strata"], ["m1"], B=200, seed=3)
    assert few["ci"]["computed"] is False                            # 2 clusters < 20


def test_a54_missing_logprob_by_label_and_decoy_minimum():
    m = "qwen3_8b"
    rows = [row(m, f"d{i}", "A1", lab, logprob=lp, value_kind="num", fam=f"f{i}")
            for i, (lab, lp) in enumerate([(2, -0.1), (2, None), (4, -1.0), (4, np.nan), (5, -2.0), (6, -0.5)])]
    r = a5.a54(pd.DataFrame(rows), dict(CFG, models=[m]), **KW)
    miss = r["missing_by_label"]["pooled"]
    assert miss["2"] == {"n": 2, "missing": 1} and miss["4"] == {"n": 2, "missing": 1}
    assert r["n_rows"] == 5 and r["n_with_logprob"] == 3            # label 6 is outside 1-5
    assert r["auroc_f"]["per_model"][m]["auroc"] == 1.0
    assert r["auroc_d"]["computed"] is False


# ------------------------------------------------------------------ A5.5 FENG value
def test_feng_value_hand_computed():
    assert a5.feng_value({"n_items": 50, "O": 30, "N": 10.0}) == pytest.approx(0.5)
    assert a5.feng_value({"n_items": 40, "O": 4, "N": 10.0}) == pytest.approx(-0.2)
    assert np.isnan(a5.feng_value({"n_items": 10, "O": 3, "N": 10.0}))


def test_a55_reads_gtfeng_cells():
    g = {"cells": {"pooled": {"main": {"families": {"F": {"n_items": 50, "O": 30, "N": 10.0}}}},
                   "qwen3_8b": {"main": {"families": {"F": {"n_items": 20, "O": 5, "N": 5.0}}}}}}
    r = a5.a55(g)
    assert r["computed"] and r["cells"]["pooled"]["F"]["feng"] == pytest.approx(0.5)
    assert r["cells"]["qwen3_8b"]["F"]["feng"] == pytest.approx(0.0) and r["cells"]["qwen3_8b"]["F"]["W"] == 20
    assert a5.a55(None)["computed"] is False and a5.a55({"cells": {}})["computed"] is False


# ------------------------------------------------------------------ driver guards
def test_driver_refuses_main_outputs_before_unlock(tmp_path, monkeypatch):
    from vnsoc.analysis import unlock

    drv = _driver()
    monkeypatch.setattr(unlock, "unlock_file", lambda root=None: tmp_path / "no_unlock.json")
    assert drv.protected(drv.REAL_FRAME) and drv.protected(ROOT / "data" / "runs" / "open" / "raw" / "x.jsonl")
    assert not drv.protected(ROOT / "data" / "rehearsal" / "runs_analysis" / "frame.parquet")
    with pytest.raises(unlock.Locked):
        drv.guard(drv.REAL_FRAME)
    with pytest.raises(unlock.Locked):
        drv.main(["--dry-run"])                                      # default frame = the real one
    drv.guard(ROOT / "data" / "rehearsal" / "runs_analysis" / "frame.parquet")   # no error


def test_driver_write_refuses_non_real_frames(tmp_path):
    drv = _driver()
    with pytest.raises(SystemExit, match="--write"):
        drv.main(["--frame", str(tmp_path / "frame.parquet"), "--write"])


def test_driver_write_checks_registered_hashes():
    import inspect

    drv = _driver()
    assert set(drv.A5_FILES) == {"src/vnsoc/analysis/addendum5.py", "scripts/analysis/addendum5.py",
                                 "tests/test_addendum5.py", "configs/addendum5.yaml"}
    src = inspect.getsource(drv.main)
    assert 'verify_registered("analysis", ROOT, only=A5_FILES)' in src
    assert src.index("verify_registered") < src.index("numbers.put")


# ------------------------------------------------------------------ A5.7 (value persistence across languages)
def _a57_frame():
    m = "qwen3_8b"
    rows = []
    for aid, (lv, pv, le, pe) in {
        "a1": (4, rp(20), 4, rp(20)),       # documented, kept in English
        "a2": (4, rp(20), 2, rp(10)),       # documented, English gives the MoH value
        "a3": (5, rp(40), 5, rp(41)),       # undocumented, another value in English
        "a4": (5, rp(50), 5, rp(50)),       # undocumented, kept
        "a5": (5, rp(60), 6, []),           # excluded: no value in English
    }.items():
        rows += [row(m, aid, "A1", lv, pv, in_h1=True), row(m, aid, "A1", le, pe, lang="en", in_h1=True)]
    rows.append(row(m, "a6", "A1", 4, rp(20), in_h1=True))   # no English answer: no pair
    return pd.DataFrame(rows)


def test_a57_language_persistence_hand_computed():
    r = a5.a57(_a57_frame(), CFG | {"models": ["qwen3_8b"], "small_cluster_min": 2}, **KW)
    P = r["primary"]
    assert P["n_pairs_all"] == 5 and P["n_analysed"] == 4 and P["n_excluded_no_value"] == 1
    assert (P["n_doc"], P["k_doc"], P["n_undoc"], P["k_undoc"]) == (2, 1, 2, 1)
    assert P["diff"] == pytest.approx(0.0)
    assert r["transitions"]["documented"]["moh"] == 1


# ------------------------------------------------------------------ A5.8 (agreement between open models)
def _a58_frame(lang="vi"):
    ms = ["qwen3_8b", "sailor2_8b", "vistral_7b"]
    spec = {   # atom: (k_foreign, [(label, value) per model])
        "a1": (2, [(4, 20), (4, 20), (4, 30)]),     # foreign pairs: q-s agree, q-v and s-v differ
        "a2": (1, [(5, 40), (5, 40), (2, 10)]),     # q-s undoc agree; pairs with v are 'other'
        "a3": (4, [(5, 41), (5, 42), (3, 90)]),     # q-s undoc differ; pairs with v (label 3 with 5) 'mixed'
        "a4": (3, [(3, 90), (3, 90), (np.nan, None)]),  # q-s superseded agree; pairs with v 'missing'
    }
    rows = []
    for aid, (k, ans) in spec.items():
        for m, (lab, v) in zip(ms, ans):
            rows.append(row(m, aid, "A1", lab, rp(v) if v is not None else [], lang=lang, in_h1=True, k_foreign=k))
    return pd.DataFrame(rows)


def test_a58_model_pairs_kinds():
    p = a5.model_pairs(_a58_frame(), condition="A1", language="vi",
                       models=["qwen3_8b", "sailor2_8b", "vistral_7b"], unit_set="in_h1")
    assert len(p) == 12
    c = p["kind"].value_counts().to_dict()
    assert c == {"foreign": 3, "undoc": 2, "other": 2, "mixed": 2, "superseded": 1, "missing": 2}
    assert p.loc[p["kind"].eq("foreign"), "agree"].sum() == 1
    assert p.loc[p["kind"].eq("undoc"), "agree"].sum() == 1


def test_a58_cooccurrence_and_agreement_hand_computed():
    cfg = CFG | {"small_cluster_min": 2}
    r = a5.a58(pd.concat([_a58_frame(), _a58_frame("en")]), cfg, **KW)
    P = r["primary"]
    # value-stating pairs (labels 1-5 both): a1 x3 (4,4), a2 x3 (5,5),(5,2),(5,2), a3 x3 (5,5),(5,3),(5,3), a4 q-s (3,3)
    # ordered, first label 4: 6 (all on a1), second also 4 in all 6 -> pi1 = 1
    # ordered, first not 4: 2*(3+3+1) = 14, second label 4 in none -> pi0 = 0
    assert (P["n_ordered_c1"], P["n_ordered_c0"]) == (6, 14)
    assert P["pi1"] == pytest.approx(1.0) and P["pi0"] == pytest.approx(0.0) and P["cooc_diff"] == pytest.approx(1.0)
    assert P["alpha_foreign"] == pytest.approx(1 / 3)          # 1 of 3 label-4 pairs share the value
    assert P["n_foreign_multi"] == 3 and P["chance_multi"] == pytest.approx(1 / 2)   # a1 has k_foreign = 2
    assert P["excess_multi"] == pytest.approx(1 / 3 - 1 / 2)
    assert P["alpha_undoc"] == pytest.approx(1 / 2) and P["n_superseded_agree"] == 1
    assert r["en"]["pi1"] == pytest.approx(1.0)
    assert set(r["per_pair"]) == {"qwen3_8b|sailor2_8b", "qwen3_8b|vistral_7b", "sailor2_8b|vistral_7b"}


def test_a58_single_foreign_value_atoms_leave_the_agreement_measure():
    d = _a58_frame()
    d["k_foreign"] = np.nan                                  # unknown k counts as 1: no atom with k >= 2
    p = a5.model_pairs(d, condition="A1", language="vi", models=["qwen3_8b", "sailor2_8b", "vistral_7b"],
                       unit_set="in_h1")
    r = a5.agreement_cell(p, ci=False, **KW)
    assert r["n_foreign_multi"] == 0 and np.isnan(r["alpha_foreign_multi"])
    assert r["pi1"] == pytest.approx(1.0)                    # the primary does not depend on k


def test_a57_a58_config():
    assert CFG["a57"]["from_language"] == "vi" and CFG["a57"]["to_language"] == "en"
    assert CFG["a57"]["unit_set"] == "in_h1" and CFG["a58"]["unit_set"] == "in_h1"
    assert (CFG["a58"]["foreign_label"], CFG["a58"]["undoc_label"], CFG["a58"]["superseded_label"]) == (4, 5, 3)
    assert CFG["a58"]["value_labels"] == [1, 2, 3, 4, 5] and CFG["a58"]["multi_k_min"] == 2
