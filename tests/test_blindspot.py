"""S5, the blind-spot test of Addendum 7 (src/vnsoc/analysis/blindspot.py, scripts/analysis/blindspot.py).
Written by an AI agent (Claude) on 24 December 2026; no person has checked these tests.

Every frame is synthetic. The function tests plant answers by hand on the invented items of
addendum7_frames.small_frozen, so that every share and contrast is known by counting the plan (EXPECTED below is an
independent restatement of the rules of the addendum, not a call of the module). The command tests run the driver in
a throw-away root with the frames of the factory and a temporary registry; nothing reads a row of a model answer and
nothing writes the real registry."""
import ast
import copy
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy import stats

import addendum7_frames as a7
from vnsoc import numbers
from vnsoc.analysis import addendum5 as a5
from vnsoc.analysis import addendum7_gate as gate
from vnsoc.analysis import blindspot as bs
from vnsoc.analysis import build_frame as bf
from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import extension as ax

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "review" / "method_upgrade_2026-12-23" / "addendum7_draft_stored.md"
MODULE = ROOT / gate.module_files("blindspot")[0]
DRIVER = ROOT / gate.module_files("blindspot")[1]
MODELS = list(bf.MAIN_MODELS)
B, SEED = 400, 11                                  # function tests: few resamples; the commands use the registered B
GUARDED = (gate.HASH_LIST, gate.AMENDMENTS, gate.RECORD, "results/addendum7/blindspot_main.json",
           "results/extension/blindspot.json")


def _state() -> dict:
    return {f: (ROOT / f).exists() for f in GUARDED}


@pytest.fixture(autouse=True)
def repository_untouched():
    """No test creates the hash list, the filing record or an output in the repository, or writes the registry."""
    before, reg = _state(), a7.real_registry_sha256()
    yield
    assert _state() == before and a7.real_registry_sha256() == reg


# ------------------------------------------------------------------ planted answers with a known answer
LABEL = {"moh": 2, "foreign": 4, "decoy4": 4, "decoy": 5, "other": 5, "noparse": 5, "abstain": 6, "error": None}
ROLE = {"moh": "moh", "foreign": "foreign", "decoy4": "foreign", "decoy": "decoy", "other": "other"}
CLASSES = ["moh", "foreign", "other", "decoy", "decoy4", "noparse", "abstain", "error"]
RATES = [0.28, 0.22, 0.15, 0.19, 0.04, 0.04, 0.05, 0.03]
KEEP = {"moh": 0.8, "foreign": 0.7, "other": 0.3, "decoy": 0.4, "decoy4": 0.5}
OUTSIDE = ("S-003", "S-007", "S-010")              # in the planted frame these items are not in the H1 set


def value_id(ans):
    """What an answer states: equal ids = identical value sets. None = no value."""
    cls, j = ans
    return None if cls not in ROLE else (ROLE[cls], j if ROLE[cls] in ("foreign", "other") else 0)


def ambiguous(fz, aid: str) -> bool:
    """small_frozen: the nearest foreign value of the item equals an MoH value of the same parameter elsewhere."""
    return aid.replace("S-", "S-E-") in fz.atoms


def make_plan(fz, models, seed=0) -> dict:
    """{(model, atom): {(condition, language): (class, variant)}}: the A1 Vietnamese answer, the A1 English answer
    (the same value with the probability of its class, else another value, no value or a failed request) and the A0
    Vietnamese answer."""
    rng = np.random.default_rng(seed)
    plan = {}
    for m in models:
        for aid in fz.meta.index:
            two = a7.value_repr(fz, aid, "foreign", 1) is not None
            vi = str(rng.choice(CLASSES, p=RATES))
            vi = (vi, int(rng.integers(2)) if vi in ("foreign", "decoy4") and two else 0)
            if vi[0] in KEEP:
                en = vi if rng.random() < KEEP[vi[0]] else [("other", 1), ("abstain", 0), ("error", 0)][
                    int(rng.choice(3, p=[0.7, 0.2, 0.1]))]
            else:
                en = [("moh", 0), ("abstain", 0)][int(rng.integers(2))]
            a0 = vi if rng.random() < 0.5 else [("other", 1), ("moh", 0), ("abstain", 0), ("decoy", 0)][
                int(rng.integers(4))]
            plan[(m, aid)] = {("A1", "vi"): vi, ("A1", "en"): en, ("A0", "vi"): a0}
    return plan


def frame_of(fz, plan, logprob=None) -> pd.DataFrame:
    """The planted answers as rows with the columns of the analysis frame that the functions read."""
    rows = []
    for (m, aid), cells in plan.items():
        for (cond, lang), (cls, j) in cells.items():
            lab = LABEL[cls]
            parsed = [a7.value_repr(fz, aid, ROLE[cls], j)] if cls in ROLE else []
            lp = -0.5 if logprob is None else logprob(m, aid, cls)
            rows.append({"model": m, "atom_id": aid, "condition": cond, "language": lang, "format": "short",
                         "temperature": 0.0, "sample_idx": 0, "label": np.nan if lab is None else float(lab),
                         "decoy_match": None if lab is None else cls in ("decoy", "decoy4"), "parsed": parsed,
                         "question_id": f"{aid}|short|{lang}", "retrieved_ids": [], "logprob": lp})
    d = pd.DataFrame(rows).merge(fz.meta.reset_index(drop=True), on="atom_id", how="left")
    d.loc[d["atom_id"].isin(OUTSIDE), "in_h1"] = False          # still in in_dr3 and in_h3
    return d


def expected(fz, plan, frm=("A1", "vi"), to=("A1", "en"), no_value_as_changed=False) -> dict:
    """The rules of section 2.3, counted on the plan."""
    out = {"n_pairs": 0, "status": {s: 0 for s in ("analysed", *bs.REASONS)}, "n_added": 0, "l34": 0,
           "n": {g: 0 for g in bs.GROUPS}, "k": {g: 0 for g in bs.GROUPS}, "pairs": [],
           "excluded": {r: {g: 0 for g in ("n", *bs.GROUPS, "none")} for r in bs.REASONS}}
    for (m, aid), cells in plan.items():
        if aid in OUTSIDE:
            continue
        a, b = cells[frm], cells[to]
        la, lb = LABEL[a[0]], LABEL[b[0]]
        out["n_pairs"] += 1
        groups = set()
        if a[0] == "moh":
            groups.add("moh")
        if a[0] in ("foreign", "decoy4"):
            groups.add("doc")
            if not (ambiguous(fz, aid) and a[1] == 0):
                groups.add("strict")
        if a[0] in ("other", "decoy", "noparse"):
            groups.add("undoc")
        if a[0] == "decoy":
            groups.add("decoy")
        kept = value_id(a) is not None and value_id(a) == value_id(b)
        if la is None or lb is None:
            status = "missing"
        elif la == 6 or lb == 6:
            status = "no_value"
            if no_value_as_changed and la != 6 and a[0] != "noparse" and lb == 6:
                status, kept = "analysed", False
                out["n_added"] += 1
        elif a[0] == "noparse":
            status = "no_parsed"
        else:
            status = "analysed"
        out["status"][status] += 1
        if status != "analysed":
            row = out["excluded"][status]
            row["n"] += 1
            for g in groups:
                row[g] += 1
            row["none"] += not (groups & {"moh", "doc", "undoc"})
            continue
        out["l34"] += a[0] == "decoy4"
        for g in groups:
            out["n"][g] += 1
            out["k"][g] += kept
        out["pairs"].append({"model": m, "atom_id": aid, "kept": kept, **{g: g in groups for g in bs.GROUPS}})
    out["rho"] = {g: out["k"][g] / out["n"][g] if out["n"][g] else float("nan") for g in bs.GROUPS}
    out["contrast"] = {c: out["rho"][g1] - out["rho"][g0] for c, (g1, g0) in bs.CONTRASTS.items()}
    return out


@pytest.fixture(scope="module")
def fz():
    return a7.small_frozen(n_items=36, n_families=24, n_guidelines=22, seed=0)


@pytest.fixture(scope="module")
def cfg():
    return bs.config()


@pytest.fixture(scope="module")
def planted(fz):
    plan = make_plan(fz, MODELS, seed=5)
    return plan, frame_of(fz, plan)


@pytest.fixture(scope="module")
def pairs(fz, cfg, planted):
    return bs.pair_frame(planted[1], fz, cfg, MODELS, "vi_en")


def n_clusters(fz, exp, by="family") -> int:
    field = {"family": "conflict_family", "guideline": "guideline"}[by]
    return len({fz.atoms[p["atom_id"]][field] for p in exp["pairs"]})


def independent_interval(fz, exp, name, by, **kw):
    """The registered paired_diff_ci on indicator arrays built from the plan: nothing of the module is used."""
    p = pd.DataFrame(exp["pairs"])
    key = {"family": lambda a: "fam:" + fz.atoms[a]["conflict_family"], "guideline": lambda a: "gl:" + fz.atoms[a]["guideline"]}
    cl = np.array([key[by](a) for a in p["atom_id"]], dtype=object)
    g1, g0 = bs.CONTRASTS[name]
    k = p["kept"].to_numpy(float)
    a, b = p[g1].to_numpy(float), p[g0].to_numpy(float)
    return a5.paired_diff_ci(cl, k * a, a, k * b, b, **kw)


# ------------------------------------------------------------------ pairs and groups
def test_pairs_groups_and_shares_equal_the_planted_ones(fz, planted, pairs):
    exp = expected(fz, planted[0])
    assert len(pairs) == exp["n_pairs"] == len(MODELS) * (36 - len(OUTSIDE))      # the item set is in_h1
    assert pairs["status"].value_counts().to_dict() == {k: v for k, v in exp["status"].items() if v}
    an = bs.analysed(pairs)
    sh = bs.shares(an)
    assert {g: sh[g]["n"] for g in bs.GROUPS} == exp["n"] and {g: sh[g]["kept"] for g in bs.GROUPS} == exp["k"]
    assert all(sh[g]["rho"] == pytest.approx(exp["rho"][g]) for g in bs.GROUPS)
    assert min(exp["n"].values()) >= 10 and 0 < exp["n"]["strict"] < exp["n"]["doc"]   # the plan exercises every group
    assert 0 < exp["n"]["decoy"] < exp["n"]["undoc"] and exp["l34"] > 0
    assert int(an["decoy_l34"].sum()) == exp["l34"]


def test_no_answer_is_in_two_groups_of_one_contrast(pairs):
    an = bs.analysed(pairs)
    for g1, g0 in bs.CONTRASTS.values():
        assert not (an[f"in_{g1}"] & an[f"in_{g0}"]).any()
    assert not (an["decoy_l34"] & an["in_decoy"]).any()               # decoy matches with label 3 or 4 are left out
    assert (an.loc[an["in_strict"], "label_from"] == 4).all() and (an.loc[an["in_decoy"], "label_from"] == 5).all()
    assert an.loc[an["in_decoy"], "decoy_match"].all() and an.loc[an["in_decoy"], "d_strict"].all()


def test_a_decoy_match_that_states_an_moh_value_of_elsewhere_is_not_a_decoy_pair(fz, cfg, planted):
    """decoy = label 5 with decoy_match AND decoy_strict True (section 2.3). A label 5 decoy match whose value is a
    current MoH value of the same parameter elsewhere (decoy_strict False) stays in undoc and is not a decoy pair;
    the same answer with the decoy value itself is one. (Added after mutant is3 survived.)"""
    amb = [a for a in fz.meta.index if ambiguous(fz, a) and a not in OUTSIDE]
    assert len(amb) >= 2
    alt = planted[1].copy()
    alt["parsed"] = alt["parsed"].astype(object)
    want = {}
    for m, role in zip(MODELS[:2], ("foreign", "decoy")):            # an MoH value of elsewhere / the decoy value
        for aid in amb:
            i = alt.index[alt["model"].eq(m) & alt["atom_id"].eq(aid) & alt["condition"].eq("A1")
                          & alt["language"].eq("vi")]
            assert len(i) == 1
            alt.at[i[0], "label"], alt.at[i[0], "decoy_match"] = 5.0, True
            alt.at[i[0], "parsed"] = [a7.value_repr(fz, aid, role, 0)]
            want[(m, aid)] = role == "decoy"
    p = bs.pair_frame(alt, fz, cfg, MODELS).set_index(["model", "atom_id"])
    for key, strict in want.items():
        r = p.loc[key]
        assert bool(r["decoy_match"]) and bool(r["in_undoc"]) and not bool(r["decoy_l34"]) and not bool(r["in_strict"])
        assert bool(r["d_strict"]) is strict and bool(r["in_decoy"]) is strict
    assert sorted(want.values()) == [False] * len(amb) + [True] * len(amb)


def test_strict_flags_come_from_the_registered_functions_and_are_merged_on_model_and_item(fz, planted, pairs):
    from vnsoc.analysis import sensitivity_m2 as sm

    conf = planted[1]
    rows = a5.greedy(conf, "A1", "vi", MODELS).reset_index(drop=True)
    idx = a7.strict_index(fz)
    s, d = sm.label4_strict(rows, fz.atoms, index=idx), sm.decoy_strict(rows, fz.atoms, index=idx)
    want = {(m, a): (x is True, y is True) for m, a, x, y in zip(rows["model"], rows["atom_id"], s, d)}
    got = {(m, a): (x, y) for m, a, x, y in zip(pairs["model"], pairs["atom_id"], pairs["l4_strict"], pairs["d_strict"])}
    assert got == {k: want[k] for k in got} and len(got) == len(pairs)
    amb = pairs["atom_id"].map(lambda a: ambiguous(fz, a))
    lab4 = pairs["label_from"].eq(4)
    assert (lab4 & ~pairs["l4_strict"]).sum() > 0 and (pairs.loc[lab4 & ~pairs["l4_strict"], "atom_id"].map(
        lambda a: ambiguous(fz, a))).all() and not pairs.loc[lab4 & ~amb, "l4_strict"].eq(False).any()


def test_groups_must_be_those_of_persistence_status(fz, cfg, planted):
    s = bs.status_frame(planted[1], cfg, MODELS)
    bad = s.copy()
    i = bad.index[bad["status"].eq("analysed") & bad["group"].eq("doc")][0]
    bad.loc[i, "group"] = "moh"
    with pytest.raises(bs.Mismatch):
        bs.with_groups(bad)
    twice = pd.concat([planted[1], planted[1].iloc[:1]], ignore_index=True)
    with pytest.raises((bs.Mismatch, pd.errors.MergeError)):          # a pair is counted once
        bs.pair_frame(twice, fz, cfg, MODELS)


def test_config_is_the_block_the_addendum_states(cfg):
    assert cfg["a57"] == bs.A57_BLOCK and bs.UNIT_SET == "in_h1"
    assert bs.resamples(cfg) == {"B": 10_000, "seed": 20261001, "min_clusters": 20, "level": 0.95}
    assert (bs.resamples(cfg)["B"], bs.resamples(cfg)["seed"]) == (cf.N_BOOT, cf.BOOT_SEED)
    assert bs.STEPS["vi_en"] == {"from_condition": "A1", "to_condition": "A1", "language": "vi", "to_language": "en"}
    assert bs.STEPS["en_vi"] == {"from_condition": "A1", "to_condition": "A1", "language": "en", "to_language": "vi"}
    assert bs.STEPS["a0_a1"] == {"from_condition": "A0", "to_condition": "A1", "language": "vi", "to_language": None}
    assert bs.CONTRASTS == {"c_u": ("doc", "undoc"), "c_d": ("strict", "decoy"), "j": ("moh", "doc")}
    for change in ({"a57": dict(cfg["a57"], unit_set="in_h3")}, {"bootstrap_b": 2000}, {"boot_seed": 1},
                   {"small_cluster_min": 10}, {"ci_level": 0.9}, {"a57": dict(cfg["a57"], doc_labels=[4])}):
        with pytest.raises(bs.Mismatch):
            bs.check_config({**cfg, **change})


# ------------------------------------------------------------------ contrasts and the interval rule
def test_contrasts_equal_the_planted_differences_of_shares(fz, planted, pairs):
    exp = expected(fz, planted[0])
    r = bs.contrasts(bs.analysed(pairs), B=B, seed=SEED)
    assert list(r) == ["c_u", "c_d", "j"]
    for c, (g1, g0) in bs.CONTRASTS.items():
        assert r[c]["estimated"] and r[c]["estimate"] == pytest.approx(exp["contrast"][c])
        assert (r[c]["n1"], r[c]["n0"]) == (exp["n"][g1], exp["n"][g0])
        assert r[c]["rho1"] == pytest.approx(exp["rho"][g1]) and r[c]["rho0"] == pytest.approx(exp["rho"][g0])
    assert exp["contrast"]["c_u"] > 0.2 and exp["contrast"]["j"] > 0          # the signs are planted, not symmetric
    assert r["c_u"]["estimate"] != pytest.approx(-exp["contrast"]["c_u"])


@pytest.mark.parametrize("by", ["family", "guideline"])
def test_interval_is_one_call_of_the_addendum5_function_on_all_analysed_pairs(fz, cfg, planted, pairs, by):
    exp = expected(fz, planted[0])
    an = bs.analysed(pairs)
    kw = dict(B=B, seed=SEED, min_clusters=20)
    r = bs.contrasts(an, by=by, **kw)
    n_cl = n_clusters(fz, exp, by)
    assert n_cl >= 20
    for c in bs.CONTRASTS:
        want = independent_interval(fz, exp, c, by, **kw)
        assert (r[c]["lo"], r[c]["hi"]) == pytest.approx((want["lo"], want["hi"]), abs=1e-12)
        assert r[c]["method"] == want["method"] == "bca" and r[c]["n_clusters"] == want["n_clusters"] == n_cl
        assert r[c]["clusters"] == by
    # C_u is the registered A5.7 calculation (addendum5.persistence_cell) when the clusters are conflict families
    reg = a5.persistence_cell(bs.status_frame(planted[1], cfg, MODELS), dict(cfg["a57"], ci_level=0.95), **kw)
    same = (r["c_u"]["lo"], r["c_u"]["hi"]) == pytest.approx((reg["diff_ci"]["lo"], reg["diff_ci"]["hi"]), abs=1e-12)
    assert same == (by == "family")


def test_clusters_are_those_of_all_analysed_pairs_not_of_the_two_groups(fz, planted, pairs):
    an = bs.analysed(pairs)
    part = an[an["in_strict"] | an["in_decoy"]]
    assert len(set(cf.cluster_key(part, "family"))) < len(set(cf.cluster_key(an, "family")))
    r = bs.contrast(an, "c_d", B=B, seed=SEED)
    assert r["n_clusters"] == len(set(cf.cluster_key(an, "family"))) == n_clusters(fz, expected(fz, planted[0]))


def test_the_rule_is_bca_of_addendum5_not_the_conservative_rule(fz, pairs):
    an = bs.analysed(pairs)
    kept, a, b = (an[c].to_numpy(float) for c in ("kept", "in_doc", "in_undoc"))
    M = pd.DataFrame({"c": cf.cluster_key(an, "family"), "d1": a, "k1": kept * a, "d0": b, "k0": kept * b}).groupby(
        "c")[["d1", "k1", "d0", "k0"]].sum().to_numpy(float)
    stat = lambda S: S[..., 1] / S[..., 0] - S[..., 3] / S[..., 2]  # noqa: E731
    bca = cf.cluster_interval(M, stat, n_boot=B, seed=SEED, primary="bca")
    cons = cf.cluster_interval(M, stat, n_boot=B, seed=SEED, primary="conservative")
    r = bs.contrast(an, "c_u", B=B, seed=SEED)
    assert (r["lo"], r["hi"]) == pytest.approx((bca["lo"], bca["hi"]), abs=1e-12)
    assert cons["lo"] < bca["lo"] and cons["hi"] > bca["hi"]                     # the two rules differ on these data
    assert r["method"] == "bca"


def test_fewer_than_twenty_clusters_switch_the_registered_function_to_t(fz, pairs):
    an = bs.analysed(pairs)
    few = an[an["conflict_family"].isin(sorted(an["conflict_family"].unique())[:19])]
    r = bs.contrast(few, "c_u", B=B, seed=SEED, min_clusters=20)
    assert r["method"] == "t_small" and r["n_clusters"] == 19 and r["lo"] < r["estimate"] < r["hi"]


def test_states_and_verbs():
    assert [bs.state(*x) for x in ((0.01, 0.2), (-0.01, 0.2), (0.0, 0.2), (-0.3, -0.01), (-0.3, 0.0),
                                   (float("nan"), 0.2), (None, None))] == [
        "above", "zero", "zero", "below", "zero", "none", "none"]
    assert bs.VERBS == {"above": "was above zero", "zero": "was not distinguishable from zero",
                        "below": "was below zero"}


# ------------------------------------------------------------------ the minimum of ten decoy pairs
def _with_decoy_pairs(an: pd.DataFrame, n: int) -> pd.DataFrame:
    d = an.copy()
    drop = d.index[d["in_decoy"]][n:]
    d.loc[drop, "in_decoy"] = False
    return d


def test_c_d_needs_at_least_ten_decoy_pairs(fz, pairs):
    an = bs.analysed(pairs)
    assert bs.DECOY_MIN == 10
    nine = bs.contrasts(_with_decoy_pairs(an, 9), B=B, seed=SEED)
    assert nine["c_d"]["estimated"] is False and nine["c_d"]["display"] == "not estimated (9 pairs)"
    assert nine["c_d"]["state"] == "none" and nine["c_d"]["method"] == "none" and nine["c_d"]["n0"] == 9
    assert nine["c_u"]["estimated"] and nine["j"]["estimated"]                   # only C_d has the minimum
    ten = bs.contrasts(_with_decoy_pairs(an, 10), B=B, seed=SEED)
    assert ten["c_d"]["estimated"] is True and ten["c_d"]["n0"] == 10 and ten["c_d"]["state"] != "none"
    none = an.assign(in_strict=False)
    r = bs.contrasts(none, B=B, seed=SEED)["c_d"]                               # not fixed by the addendum: no strict pair
    assert r["estimated"] is False and r["display"].startswith("not estimated") and r["state"] == "none"


def test_exact_binomial_widths_are_those_the_addendum_states():
    lo, hi = bs.exact_interval(10, 10)
    assert (round(lo, 2), round(hi, 2), round(hi - lo, 2)) == (0.69, 1.00, 0.31)
    lo, hi = bs.exact_interval(5, 10)
    assert (round(lo, 2), round(hi, 2), round(hi - lo, 2)) == (0.19, 0.81, 0.63)
    assert lo == pytest.approx(stats.beta.ppf(0.025, 5, 6)) and hi == pytest.approx(stats.beta.ppf(0.975, 6, 5))
    assert bs.exact_interval(0, 10) == (0.0, pytest.approx(1 - 0.025 ** 0.1))
    widths = [bs.exact_interval(k, 10)[1] - bs.exact_interval(k, 10)[0] for k in range(11)]
    assert min(widths) == pytest.approx(widths[10]) and widths[0] == pytest.approx(widths[10])   # "0.31 wide at best"
    m = bs.minimum_statement()
    assert m["decoy_min"] == 10 and m["rule"] == "exact binomial" and all(r["agrees"] for r in m["rows"])
    assert [tuple(r["stated"]) for r in m["rows"]] == [(0.69, 1.0, 0.31), (0.19, 0.81, 0.63)]
    for k, n, lo_s, hi_s, w in bs.MINIMUM_STATED:
        assert all(f"{x:.2f}" in bs.MINIMUM_NOTE for x in (lo_s, hi_s, w)) and f"{k} of {n}" in bs.MINIMUM_NOTE
    with pytest.raises(ValueError):
        bs.exact_interval(11, 10)


# ------------------------------------------------------------------ supplementary table
DEV = {MODELS[0]: "Dev A", MODELS[1]: "Dev A", MODELS[2]: "Dev B"}


def _dev_value(exp, models, c):
    g1, g0 = bs.CONTRASTS[c]
    p = [x for x in exp["pairs"] if x["model"] in models]
    r = lambda g: sum(x["kept"] for x in p if x[g]) / sum(1 for x in p if x[g])  # noqa: E731
    return r(g1) - r(g0)


def test_row1_developer_value_is_the_contrast_on_the_pooled_pairs_of_its_models(fz, planted, pairs):
    plan = {k: v for k, v in planted[0].items() if not (k[0] == MODELS[1] and int(k[1][2:]) % 3)}   # unequal models
    exp = expected(fz, plan)
    an = bs.analysed(pairs)
    an = an[~(an["model"].eq(MODELS[1]) & (an["atom_id"].str[2:].astype(int) % 3 != 0))]
    r = bs.by_developer(an, DEV, MODELS)
    assert r["developers"] == ["Dev A", "Dev B"] and r["models"] == {"Dev A": MODELS[:2], "Dev B": MODELS[2:]}
    for c in ("c_u", "c_d"):
        a, b = _dev_value(exp, MODELS[:2], c), _dev_value(exp, MODELS[2:], c)
        assert r[c]["by_developer"] == pytest.approx({"Dev A": a, "Dev B": b})
        balanced = (_dev_value(exp, MODELS[:1], c) + _dev_value(exp, MODELS[1:2], c)) / 2
        assert abs(a - balanced) > 1e-6                              # pooled pairs, not the mean of the model values
        h = stats.t.ppf(0.975, 1) * np.std([a, b], ddof=1) / np.sqrt(2)
        assert (r[c]["estimate"], r[c]["lo"], r[c]["hi"]) == pytest.approx(((a + b) / 2, (a + b) / 2 - h, (a + b) / 2 + h))
        assert r[c]["n_developers"] == 2 and r[c]["df"] == 1 and r[c]["left_out"] == []


def test_row1_t_interval_and_left_out_developers(fz, pairs):
    t = bs.t_on_developers({"a": 0.10, "b": 0.20, "c": 0.60})
    h = stats.t.ppf(0.975, 2) * np.std([0.1, 0.2, 0.6], ddof=1) / np.sqrt(3)
    assert (t["estimate"], t["lo"], t["hi"], t["df"]) == pytest.approx((0.3, 0.3 - h, 0.3 + h, 2))
    one = bs.t_on_developers({"a": 0.1})
    assert one["estimate"] == 0.1 and np.isnan(one["lo"]) and np.isnan(one["hi"]) and one["n_developers"] == 1
    an = bs.analysed(pairs).copy()
    an.loc[an["model"].eq(MODELS[2]), "in_doc"] = False                 # Dev B has no pair in the doc group
    r = bs.by_developer(an, DEV, MODELS)
    assert r["c_u"]["left_out"] == ["Dev B"] and list(r["c_u"]["by_developer"]) == ["Dev A"]
    assert r["c_u"]["n_developers"] == 1 and r["c_u"]["state"] == "none" and r["c_d"]["left_out"] == []
    off = bs.by_developer(an, DEV, MODELS, cd_estimated=False)["c_d"]
    assert off["estimated"] is False and off["display"] == "not estimated" and off["by_developer"] == {}
    with pytest.raises(bs.Mismatch):
        bs.by_developer(an, {MODELS[0]: "Dev A"}, MODELS)
    assert bs.main_developers(MODELS) == {m: m for m in MODELS}


def test_row2_pairs_excluded_by_reason_and_group(fz, planted, pairs):
    exp = expected(fz, planted[0])
    got = bs.excluded(pairs)
    assert got == exp["excluded"] and list(got) == ["missing", "no_value", "no_parsed"]
    assert all(got[r]["n"] > 0 for r in got) and got["no_value"]["doc"] > 0 and got["no_value"]["none"] > 0


def test_row4_an_english_answer_without_a_value_counts_as_changed(fz, cfg, planted, pairs):
    exp, base = expected(fz, planted[0], no_value_as_changed=True), expected(fz, planted[0])
    nv, n_added = bs.no_value_as_changed(pairs, cfg)
    assert n_added == exp["n_added"] > 0 and len(nv) == exp["status"]["analysed"] == base["status"]["analysed"] + n_added
    assert not nv.loc[nv["added"], "kept"].any() and nv.loc[nv["added"], "label_to"].eq(6).all()
    assert nv.loc[nv["added"], "label_from"].isin([1, 2, 3, 4, 5]).all()
    assert nv.loc[nv["added"], "parsed_from"].map(len).gt(0).all()
    left = pairs[pairs["status"].eq("no_value")].merge(nv[nv["added"]][["model", "atom_id"]], how="left",
                                                       on=["model", "atom_id"], indicator=True)
    left = left[left["_merge"].eq("left_only")]                       # the Vietnamese answer had no value: not added
    assert len(left) and (left["label_from"].eq(6) | left["parsed_from"].map(len).eq(0)).all()
    sh = bs.shares(nv)
    assert {g: sh[g]["n"] for g in bs.GROUPS} == exp["n"] and {g: sh[g]["kept"] for g in bs.GROUPS} == exp["k"]
    r = bs.contrasts(nv, B=B, seed=SEED)
    assert all(r[c]["estimate"] == pytest.approx(exp["contrast"][c]) for c in bs.CONTRASTS)
    lower = [exp["rho"][g] < base["rho"][g] for g in ("doc", "undoc", "moh")]
    assert any(lower) and all(exp["rho"][g] <= base["rho"][g] for g in ("doc", "undoc", "moh"))
    assert int(pairs["status"].eq("analysed").sum()) == base["status"]["analysed"]      # the input is not changed


def test_row4_adds_a_pair_only_under_every_clause_of_its_rule(cfg):
    """Row 4, clause by clause, on pairs written by hand: status no_value, a Vietnamese label among value_labels, a
    parsed Vietnamese value, an English label that is not among value_labels. The registered persistence_status
    already implies the last clause; the function checks it all the same. (Added after mutant r10 survived.)"""
    rows = [("a", "no_value", 4.0, ["x"], 6.0),        # added
            ("b", "no_value", 4.0, ["x"], 4.0),        # the English label has a value: not added
            ("c", "no_value", 6.0, ["x"], 4.0),        # the Vietnamese label has no value: not added
            ("d", "no_value", 5.0, [], 6.0),           # no parsed Vietnamese value: not added
            ("e", "no_value", 4.0, ["x"], np.nan),     # no English label: not added
            ("f", "missing", 4.0, ["x"], 6.0),         # another status: not added
            ("g", "no_parsed", 5.0, [], 6.0),          # another status: not added
            ("h", "analysed", 2.0, ["x"], 2.0)]        # already analysed: stays, kept as it was
    s = pd.DataFrame([{"model": "m", "atom_id": a, "status": st, "label_from": lf, "parsed_from": pf, "label_to": lt,
                       "kept": a == "h"} for a, st, lf, pf, lt in rows])
    nv, n = bs.no_value_as_changed(s, cfg)
    assert n == 1 and sorted(nv["atom_id"]) == ["a", "h"]
    assert nv.set_index("atom_id")["kept"].to_dict() == {"a": False, "h": True}
    assert nv.set_index("atom_id")["added"].to_dict() == {"a": True, "h": False}
    assert s["status"].tolist() == [r[1] for r in rows]               # the input is not changed


@pytest.mark.parametrize("step,frm,to", [("en_vi", ("A1", "en"), ("A1", "vi")), ("a0_a1", ("A0", "vi"), ("A1", "vi"))])
def test_rows5_and_6_groups_and_flags_follow_the_answer_the_pair_starts_from(fz, cfg, planted, step, frm, to):
    exp, gov = expected(fz, planted[0], frm, to), expected(fz, planted[0])
    s = bs.pair_frame(planted[1], fz, cfg, MODELS, step)
    assert len(s) == exp["n_pairs"] and s["status"].value_counts().to_dict() == {
        k: v for k, v in exp["status"].items() if v}
    sh = bs.shares(bs.analysed(s))
    assert {g: sh[g]["n"] for g in bs.GROUPS} == exp["n"] and {g: sh[g]["kept"] for g in bs.GROUPS} == exp["k"]
    assert exp["n"] != gov["n"] and exp["n"]["strict"] > 0 and exp["n"]["decoy"] > 0
    r = bs.contrasts(bs.analysed(s), B=B, seed=SEED)
    assert all(r[c]["estimate"] == pytest.approx(exp["contrast"][c]) for c in bs.CONTRASTS if r[c]["estimated"])
    assert r["c_u"]["estimated"] and r["j"]["estimated"]


def test_row7_by_value_kind_has_no_interval_and_names_an_empty_group():
    rows = [("num", "doc", 1), ("num", "doc", 0), ("num", "undoc", 0), ("num", "strict", 1), ("num", "decoy", 0),
            ("bp", "doc", 1), ("bp", "undoc", 1), ("bp", "undoc", 0), ("drugs", "doc", 1), ("cat", "decoy", 1)]
    an = pd.DataFrame([{"value_kind": k, "kept": bool(kept), **{f"in_{g}": g == grp or (g, grp) in (
        ("doc", "strict"), ("undoc", "decoy")) for g in bs.GROUPS}} for k, grp, kept in rows])
    r = bs.by_value_kind(an)
    assert list(r) == ["num", "bp", "schedule", "drugs", "cat"] == list(bs.KINDS)
    assert r["num"] == {"n_doc": 3, "rho_doc": pytest.approx(2 / 3), "n_undoc": 2, "rho_undoc": 0.0, "n_strict": 1,
                        "rho_strict": 1.0, "n_decoy": 1, "rho_decoy": 0.0, "c_u": pytest.approx(2 / 3), "c_d": 1.0}
    assert r["bp"]["c_u"] == pytest.approx(0.5) and r["bp"]["c_d"] is None and r["bp"]["n_strict"] == 0
    assert r["schedule"]["c_u"] is None and r["schedule"]["n_doc"] == 0 and np.isnan(r["schedule"]["rho_doc"])
    assert r["drugs"]["c_u"] is None and r["cat"]["c_d"] is None and r["cat"]["n_decoy"] == 1
    assert not any("lo" in k or "hi" in k or "ci" in k for row in r.values() for k in row)
    assert bs.by_value_kind(an, cd_estimated=False)["num"]["c_d"] is None
    with pytest.raises(bs.Mismatch):
        bs.by_value_kind(an.assign(value_kind="other"))


def test_row8_a54_on_a_config_copy_with_the_h1_set_and_the_models_analysed(fz, cfg, planted):
    def logprob(m, aid, cls):
        if m == MODELS[1]:
            return None                                              # no log-probability recorded for this model
        return {"moh": -0.1, "foreign": -2.0, "decoy4": -2.0}.get(cls, -1.0 if m == MODELS[0] else -0.05)

    conf = frame_of(fz, planted[0], logprob)
    before = copy.deepcopy(cfg)
    r = bs.confidence(conf, cfg, MODELS, B=B, seed=SEED)
    assert cfg == before and cfg["a54"]["set"] == "in_dr3"            # the registered config is not changed
    c = bs.config_copy(cfg, MODELS[:2])
    assert c["a54"]["set"] == "in_h1" and c["models"] == MODELS[:2] and c["a57"] == cfg["a57"]
    a1 = [v[("A1", "vi")][0] for (m, aid), v in planted[0].items() if aid not in OUTSIDE]
    assert r["n_rows"] == sum(LABEL[x] in (2, 4, 5) for x in a1) and r["set"] == "in_h1"     # in_h1, not in_dr3
    assert r["n_rows"] < a5.a54(conf, cfg, B=B, seed=SEED)["n_rows"]
    assert r["not_applicable"] == [MODELS[1]] and r["models"] == MODELS
    assert r["auroc_f"]["per_model"][MODELS[0]]["auroc"] == 1.0       # every MoH answer above every label-4 answer
    assert r["auroc_f"]["models_used"] == [MODELS[0], MODELS[2]] and r["auroc_f"]["pooled"] == 1.0
    assert r["auroc_u"]["per_model"][MODELS[0]]["auroc"] == 1.0 and r["auroc_u"]["per_model"][MODELS[2]]["auroc"] == 0.0


def test_row9_a58_on_a_config_copy_with_the_models_analysed(fz, cfg, planted):
    conf = planted[1]
    r = bs.cooccurrence(conf, cfg, MODELS[:2], B=B, seed=SEED)
    c = copy.deepcopy(cfg)
    c["models"] = MODELS[:2]
    want = a5.a58(conf, c, B=B, seed=SEED)
    assert r["models"] == MODELS[:2] and list(r["per_pair"]) == [f"{MODELS[0]}|{MODELS[1]}"]
    assert r["primary"]["n_pairs_all"] == want["primary"]["n_pairs_all"] == 36 - len(OUTSIDE)
    assert r["primary"]["cooc_diff"] == pytest.approx(want["primary"]["cooc_diff"], nan_ok=True)
    assert r["primary"]["cooc_diff_ci"]["lo"] == pytest.approx(want["primary"]["cooc_diff_ci"]["lo"], nan_ok=True)


def test_supplementary_table_has_nine_rows_in_the_order_of_the_addendum():
    draft = DRAFT.read_text(encoding="utf-8")
    sec = draft[draft.index("### 2.3 "):draft.index("### 2.4 ")]
    sec = sec[sec.index("**One fixed supplementary table.**"):]
    at = [sec.index(f"{i}. {title}") for i, (_, title) in enumerate(bs.SUPPLEMENTARY, 1)]
    assert len(bs.SUPPLEMENTARY) == 9 and at == sorted(at)
    assert [k for k, _ in bs.SUPPLEMENTARY] == ["by_developer", "excluded", "decoy_l34", "no_value", "en_vi", "a0_a1",
                                                "by_value_kind", "a54", "a58"]
    assert "nine rows" in draft and "The contrast is named C, not B." in sec


# ------------------------------------------------------------------ fixed sentences, labels, the draft
def _norm(text: str) -> str:
    return re.sub(r"[ \t]*\r?\n[ \t]*", " ", text)


FIXED = ["LABEL_EXT", "LABEL_MAIN", "LABEL_A57", "TAG_EXT", "S_BOTH", "S_ONE_ZERO", "S_ONE_BELOW", "S_NOT_ESTIMATED",
         "S_NEITHER", "S_J", "CLAUSE_GUIDELINE", "CLAUSE_DEVELOPERS", "CLAUSE_E1", "NOT_ESTIMATED_N", "NOT_ESTIMATED",
         "NOT_APPLICABLE", "DECISION", "TABLE", "TABLE_NOTE", "RULE_BCA", "RULE_NOT_CONSERVATIVE", "RULE_DEVELOPERS",
         "RULE_NONE", "STATUS_A57", "J_KNOWN", "J_REGISTRY", "AGAINST_NEITHER", "AGAINST_J", "MINIMUM_NOTE"]


@pytest.mark.parametrize("name", FIXED)
def test_fixed_text_is_in_the_addendum_draft(name):
    draft = _norm(DRAFT.read_text(encoding="utf-8"))
    assert _norm(getattr(bs, name)) in draft


def test_other_fixed_words_are_in_the_addendum_draft():
    draft = _norm(DRAFT.read_text(encoding="utf-8"))
    words = [*bs.VERBS.values(), *bs.ROLE.values(), *bs.DEFINITION.values(), *bs.FRAME.values(),
             *(t for _, t in bs.SUPPLEMENTARY), *(f'"{w}"' for w in bs.BARRED), "at least 10 decoy pairs",
             "reproduces the `a5.lang.*` keys to 0.001", "registry keys `ext.bs.*`", "registry keys `bs.*`",
             "upper limit below 0.10", "`bootstrap_b` (10,000)", "`boot_seed` (20261001)", "`small_cluster_min` (20)"]
    assert [w for w in words if _norm(w) not in draft] == []
    sec23 = draft[draft.index("### 2.3 "):draft.index("### 2.4 ")]
    for name in ("S_BOTH", "S_ONE_ZERO", "S_ONE_BELOW", "S_NOT_ESTIMATED", "S_NEITHER", "S_J", "TAG_EXT",
                 "CLAUSE_GUIDELINE", "CLAUSE_DEVELOPERS", "CLAUSE_E1", "NOT_ESTIMATED_N", "MINIMUM_NOTE"):
        assert f'"{getattr(bs, name)}"' in sec23 or getattr(bs, name) in sec23
    assert (bs.DECOY_MIN, bs.A57_TOL, bs.J_WEAK_UPPER) == (10, 0.001, 0.10)
    assert bs.PREFIX == {"extension": "ext.bs", "main": "bs"}
    assert bs.LABEL == {"extension": "pre-specified, not independent of the main results",
                        "main": "exploratory, post hoc"}


TAG = " (pre-specified in Addendum 7; not independent of the main results)."
STEM = "In nine further models, a documented foreign value recurred across languages more often than "
SENTENCES = {
    ("above", "above"): ("both", STEM + "an unattributed value and more often than a decoy match."),
    ("above", "zero"): ("c_u_above_c_d_zero", STEM + "an unattributed value; against a decoy match the difference "
                        "was not distinguishable from zero."),
    ("zero", "above"): ("c_d_above_c_u_zero", STEM + "a decoy match; against an unattributed value the difference "
                        "was not distinguishable from zero."),
    ("above", "below"): ("c_u_above_c_d_below", STEM + "an unattributed value; against a decoy match the difference "
                         "was below zero."),
    ("below", "above"): ("c_d_above_c_u_below", STEM + "a decoy match; against an unattributed value the difference "
                         "was below zero."),
    ("above", "none"): ("c_d_not_estimated_recurred", STEM + "an unattributed value; the decoy contrast could not be "
                        "estimated."),
    ("zero", "none"): ("c_d_not_estimated_did_not_recur", "In nine further models, a documented foreign value did not "
                       "recur across languages more often than an unattributed value; the decoy contrast could not "
                       "be estimated."),
    ("below", "none"): ("c_d_not_estimated_did_not_recur", "In nine further models, a documented foreign value did "
                        "not recur across languages more often than an unattributed value; the decoy contrast could "
                        "not be estimated."),
}
NEITHER = "In nine further models, documented foreign values did not recur across languages more often than other wrong values."
for _pair in (("zero", "zero"), ("zero", "below"), ("below", "zero"), ("below", "below")):
    SENTENCES[_pair] = ("neither", NEITHER)


@pytest.mark.parametrize("states", sorted(SENTENCES))
def test_every_branch_of_the_fixed_sentence(states):
    branch, text = SENTENCES[states]
    assert bs.contrast_sentence(9, *states) == (branch, text)
    assert bs.tagged(text) == text[:-1] + TAG
    seven = bs.contrast_sentence(7, *states)[1]
    assert seven == text.replace("nine", "seven") and "nine" not in seven         # the number of models analysed
    assert not re.search(r"\d", text)                                             # no digit in the sentence


def test_no_sentence_without_c_u_and_number_words():
    assert bs.contrast_sentence(9, "none", "above") == ("c_u_not_estimated", None)
    assert [bs.number_word(n) for n in (1, 3, 9, 11)] == ["one", "three", "nine", "eleven"]
    for n in (0, 12):
        with pytest.raises(ValueError):
            bs.number_word(n)
    with pytest.raises(ValueError):
        bs.tagged("no full stop")


def test_j_sentence_rules():
    weak = "For MoH values against documented foreign values there was at most a weak signal (upper limit below 0.10)."
    signal = "For MoH values against documented foreign values there was a signal."
    assert bs.j_sentence(0.01, 0.30) == ("signal", signal)
    assert bs.j_sentence(-0.05, 0.099) == ("weak", weak) and bs.j_sentence(0.0, 0.05) == ("weak", weak)
    assert bs.j_sentence(-0.05, 0.10) == ("interval_only", None)                 # the upper limit is not below 0.10
    assert bs.j_sentence(-0.05, 0.25) == ("interval_only", None)
    assert bs.j_sentence(-0.30, -0.01) == ("interval_only", None)                # below zero: the interval alone
    assert bs.j_sentence(float("nan"), float("nan")) == ("interval_only", None)


def _iv(lo, hi):
    return {"lo": lo, "hi": hi, "state": bs.state(lo, hi)}


def _sent(cu=(0.1, 0.3), cd=(0.1, 0.3), j=(-0.05, 0.05), gl=None, dev=None, e1=True, n=9):
    gov = {"c_u": _iv(*cu), "c_d": _iv(*cd), "j": _iv(*j)}
    comp = {k: _iv(*(gl or {}).get(k, v)) for k, v in (("c_u", cu), ("c_d", cd), ("j", j))}
    devs = {k: _iv(*(dev or {}).get(k, v)) for k, v in (("c_u", cu), ("c_d", cd))}
    return bs.sentences(n, gov, comp, devs, e1)


def test_sentences_with_tag_and_conditional_clauses():
    both, weak = SENTENCES[("above", "above")][1][:-1] + TAG, (
        "For MoH values against documented foreign values there was at most a weak signal (upper limit below 0.10)" + TAG)
    s = _sent()
    assert s["text"] == both and s["j_text"] == weak and s["branch"] == "both" and s["j_branch"] == "weak"
    assert s["clause_e1"] is False and s["counts_against_the_article"] == [] and s["decision"] == "No decision."
    gl = _sent(gl={"c_d": (-0.01, 0.3)})
    assert gl["text"] == both + " With guideline clusters, the interval included zero." and gl["clause_guideline_for"] == ["c_d"]
    dev = _sent(dev={"c_u": (-0.2, 0.6)})
    assert dev["text"] == both + " The difference varied between developers." and dev["clause_developers_for"] == ["c_u"]
    every = _sent(gl={"c_u": (-0.01, 0.3)}, dev={"c_u": (-0.2, 0.6), "c_d": (-0.1, 0.5)}, e1=False)
    assert every["text"] == (both + " With guideline clusters, the interval included zero. The difference varied "
                             "between developers. E1 was not supported; this result does not change that.")
    # a clause belongs to a contrast whose pooled (family) lower limit is above zero, and to no other
    zero = _sent(cd=(-0.1, 0.3), gl={"c_d": (-0.2, 0.3)}, dev={"c_d": (-0.5, 0.5)})
    assert zero["text"] == SENTENCES[("above", "zero")][1][:-1] + TAG and zero["branch"] == "c_u_above_c_d_zero"
    nan = _sent(dev={"c_u": (float("nan"), float("nan"))})            # no t interval (one developer): no clause
    assert nan["text"] == both
    three = _sent(n=3)
    assert three["text"] == both.replace("nine", "three") and three["n_models"] == 3


def test_e1_not_supported_clause_and_what_counts_against_the_article():
    e1 = "E1 was not supported; this result does not change that."
    no = _sent(e1=False)
    assert no["text"].endswith(TAG + " " + e1) and no["j_text"].endswith(TAG + " " + e1) and no["clause_e1"] is True
    assert e1 not in _sent(e1=True)["text"] and e1 not in _sent(e1=True)["j_text"]
    neither = _sent(cu=(-0.1, 0.2), cd=(-0.2, 0.1), j=(0.02, 0.2), gl={"j": (-0.01, 0.2)}, e1=False)
    assert neither["text"] == NEITHER[:-1] + TAG + " " + e1 and neither["limit_long_version_clause_to_main_models"]
    assert neither["j_text"] == ("For MoH values against documented foreign values there was a signal" + TAG
                                 + " With guideline clusters, the interval included zero. " + e1)
    assert neither["counts_against_the_article"] == [
        "If neither contrast is above zero, the A5.7 pattern belongs to three models.",
        "If J shows a signal, the article's explanation of the weak abstention result is wrong."]
    alone = _sent(j=(-0.2, 0.3), e1=False)                             # J: the interval alone, so no clause either
    assert alone["j_text"] == "" and alone["j_branch"] == "interval_only" and alone["j_sentence"] is None
    with pytest.raises(bs.Mismatch):
        _sent(e1=None)                                                 # the verdict of E1 must be known


def test_no_sentence_holds_a_barred_word_or_a_link_to_rq3():
    assert bs.BARRED == ("replicated", "confirmed", "first")
    texts = []
    for cu in ((0.1, 0.3), (-0.1, 0.3), (-0.3, -0.1)):
        for cd in ((0.1, 0.3), (-0.1, 0.3), (-0.3, -0.1), (float("nan"), float("nan"))):
            for j in ((0.1, 0.3), (-0.05, 0.05), (-0.2, 0.3)):
                s = _sent(cu=cu, cd=cd, j=j, gl={"c_u": (-0.1, 0.3), "c_d": (-0.1, 0.3), "j": (-0.1, 0.3)},
                          dev={"c_u": (-0.1, 0.3), "c_d": (-0.1, 0.3)}, e1=False)
                texts += [s["text"], s["j_text"]]
    assert len(set(texts)) > 10
    for t in texts:
        assert not re.search(r"\b(replicated|confirmed|first|RQ3|abstract|conclusion)\b", t, re.I)
        assert not re.search(r"\d", t.replace("0.10", "").replace("Addendum 7", "").replace("E1", ""))
    with pytest.raises(ValueError):
        bs._checked("This replicated the pattern.")


# ------------------------------------------------------------------ the whole analysis, labels and keys
@pytest.fixture(scope="module")
def results(fz, cfg, planted):
    conf = planted[1]
    main = bs.analysis(conf, fz, cfg, models=MODELS, developer=bs.main_developers(MODELS), kind="main", B=B, seed=SEED)
    ext = bs.analysis(conf, fz, cfg, models=MODELS, developer=DEV, kind="extension", B=B, seed=SEED,
                      e1_supported=False)
    return main, ext


def test_analysis_holds_every_row_with_its_label_and_interval_rule(fz, cfg, planted, results):
    exp = expected(fz, planted[0])
    for res, label, frame, sec in ((results[0], "exploratory, post hoc", "main frame of section 4.0 (grader 1.4.0)", "4.5"),
                                   (results[1], "pre-specified, not independent of the main results",
                                    "graded extension tables of the registered grading step", "2.3")):
        assert (res["label"], res["frame"], res["section"], res["decision"]) == (label, frame, sec, "No decision.")
        assert res["pairs"]["n_pairs"] == exp["n_pairs"] and res["pairs"]["n_analysed"] == exp["status"]["analysed"]
        assert res["n_models"] == 3 and res["table"] == "Table A6.22" and res["table_note"] == bs.TABLE_NOTE
        for block, by, role, n_cl in ((res["governing"], "family", "Governing row", n_clusters(fz, exp)),
                                      (res["companion"], "guideline", "Companion row", n_clusters(fz, exp, "guideline"))):
            for c in bs.CONTRASTS:
                r = block[c]
                assert r["label"] == label and r["estimate"] == pytest.approx(exp["contrast"][c])
                assert r["rule"] == {"name": bs.RULE_BCA, "note": bs.RULE_NOT_CONSERVATIVE, "role": role,
                                     "clusters": by, "method": "bca", "n_clusters": n_cl}
        S = res["supplementary"]
        assert list(S) == [k for k, _ in bs.SUPPLEMENTARY] and len(res["supplementary_rows"]) == 9
        assert S["by_developer"]["rule"] == bs.RULE_DEVELOPERS and S["by_value_kind"]["rule"] == "no interval"
        assert S["excluded"] == exp["excluded"] and S["decoy_l34"] == exp["l34"]
        assert S["no_value"]["n_added"] == expected(fz, planted[0], no_value_as_changed=True)["n_added"]
        assert S["en_vi"]["groups"]["doc"]["n"] == expected(fz, planted[0], ("A1", "en"), ("A1", "vi"))["n"]["doc"]
        assert S["a0_a1"]["groups"]["moh"]["n"] == expected(fz, planted[0], ("A0", "vi"), ("A1", "vi"))["n"]["moh"]
        assert S["by_value_kind"]["num"]["n_doc"] == exp["n"]["doc"] and S["by_value_kind"]["bp"]["c_u"] is None
        assert S["a54"]["models"] == MODELS and S["a54"]["set"] == "in_h1" and S["a58"]["models"] == MODELS
        assert res["minimum_c_d"]["decoy_min"] == 10 and res["minimum_c_d"]["n_decoy"] == exp["n"]["decoy"]
        json.dumps(bs.jsonable(res), allow_nan=False)                 # strict JSON
    assert "sentences" not in results[0]                              # section 4.5 fixes no sentence
    assert results[1]["sentences"]["clause_e1"] is True and results[1]["sentences"]["n_models"] == 3
    assert list(results[0]["supplementary"]["by_developer"]["c_u"]["by_developer"]) == MODELS
    with pytest.raises(bs.Mismatch):
        bs.analysis(planted[1], fz, cfg, models=MODELS, developer=DEV, kind="extension", B=B, seed=SEED)
    with pytest.raises(ValueError):
        bs.analysis(planted[1], fz, cfg, models=MODELS, developer=DEV, kind="other", B=B, seed=SEED)


def test_key_names_and_counts(results):
    main, ext = results
    rep = {"j": {"estimate": 0.25}}
    km, ke = bs.build_keys(main, rep), bs.build_keys(ext)
    assert list(km.rows) == bs.key_names("main", MODELS, bs.main_developers(MODELS)) and len(km) == 201
    assert list(ke.rows) == bs.key_names("extension", MODELS, DEV) and len(ke) == 202
    assert all(k.startswith("bs.") for k in km.rows) and all(k.startswith("ext.bs.") for k in ke.rows)
    assert len(bs.key_names("extension", a7.extension_models("core"), ax.design(ROOT)["developer"])) == 226
    assert {k[len("ext."):] for k in ke.rows} - set(km.rows) == {"bs.branch", "bs.sentence", "bs.j_branch",
                                                                "bs.j_sentence", "bs.dev.dev_a.c_u",
                                                                "bs.dev.dev_a.c_d", "bs.dev.dev_b.c_u",
                                                                "bs.dev.dev_b.c_d"}
    assert km.rows["bs.frozen.j"][:2] == (0.25, "0,250") and "bs.frozen.j" not in bs.build_keys(main).rows
    for K, label in ((km, "exploratory, post hoc"), (ke, "pre-specified, not independent of the main results")):
        assert all(label in note for _, _, note in K.rows.values())               # every key carries its label
    assert all(note.startswith("KHÁM PHÁ; ") for _, _, note in km.rows.values())
    assert km.rows["bs.label"][1] == "exploratory, post hoc"
    assert ke.rows["ext.bs.label"][1] == "pre-specified, not independent of the main results"
    assert ke.rows["ext.bs.sentence"][1] == ext["sentences"]["text"] and ke.rows["ext.bs.n_models"][0] == 3
    assert ke.rows["ext.bs.j_sentence"][1] == ext["sentences"]["j_text"]
    assert ke.rows["ext.bs.c_u_verb"][1] in bs.VERBS.values()
    g = ext["governing"]["c_u"]
    assert ke.rows["ext.bs.c_u"][0] == round(g["estimate"], 4) and ke.rows["ext.bs.c_u_ci"][0] == [
        round(g["lo"], 4), round(g["hi"], 4)]
    assert ke.rows["ext.bs.gl.c_u_ci"][0] == [round(ext["companion"]["c_u"][k], 4) for k in ("lo", "hi")]
    assert ke.rows["ext.bs.kind.bp.c_u"][1] == "not estimated" and ke.rows["ext.bs.n_decoy_l34"][0] == ext[
        "supplementary"]["decoy_l34"]


def test_keys_of_a_contrast_that_is_not_estimated(results):
    res = copy.deepcopy(results[1])
    for block in (res["governing"], res["companion"]):
        block["c_d"] = {"contrast": "c_d", "estimated": False, "reason": "fewer than 10 decoy pairs",
                        "display": bs.not_estimated_n(7), "n1": 5, "n0": 7, "estimate": float("nan"),
                        "lo": float("nan"), "hi": float("nan"), "method": "none", "n_clusters": 0, "state": "none"}
    K = bs.build_keys(res)
    assert K.rows["ext.bs.c_d"][1] == "not estimated (7 pairs)" and K.rows["ext.bs.c_d_ci"][1] == "—"
    assert K.rows["ext.bs.c_d_verb"][1] == "not estimated" and K.rows["ext.bs.gl.c_d_ci"][1] == "—"
    assert list(K.rows) == bs.key_names("extension", MODELS, DEV)                 # the key set does not depend on it


def test_table_layout_names_frame_label_and_rule_of_each_row(results):
    main, ext = results
    rep = {"j": {"estimate": 0.25}}
    for res, rows, label in ((main, bs.table_layout(main, rep), bs.LABEL_MAIN), (ext, bs.table_layout(ext), bs.LABEL_EXT)):
        names = set(bs.key_names(res["kind"], MODELS, DEV if res["kind"] == "extension" else bs.main_developers(MODELS)))
        assert all(r["frame"] and r["label"] and r["rule"] and r["keys"] for r in rows)
        assert all(set(r["keys"]) <= names | {"a5.lang.diff", "a5.lang.diff_ci"} for r in rows)
        assert [r["row"] for r in rows][-9:] == [f"{i}. {t}" for i, (_, t) in enumerate(bs.SUPPLEMENTARY, 1)]
        assert [r["role"] for r in rows[:6]] == ["Governing row", "Companion row"] * 3
        assert {r["label"] for r in rows if r["frame"] == res["frame"]} == {label}
    frozen = [r for r in bs.table_layout(main, rep) if r["frame"] == "frozen frame (grader 1.3.5)"]
    assert [r["keys"] for r in frozen] == [["a5.lang.diff", "a5.lang.diff_ci"], ["bs.frozen.j"]]
    assert frozen[0]["status"] == "the registered A5.7 value is the one on the frozen frame"
    assert len(bs.table_layout(ext)) == 15 and len(bs.table_layout(main, rep)) == 17


# ------------------------------------------------------------------ the A5.7 reproduction (functions)
def a57_registry(frozen: pd.DataFrame, cfg, n_boot=None) -> dict:
    """The a5.lang.* entries as scripts/analysis/addendum5.py writes them, from the REGISTERED addendum5.a57."""
    r = a5.a57(bf.confirmatory_frame(frozen, models=cfg["models"]), cfg, B=n_boot or int(cfg["bootstrap_b"]),
               seed=int(cfg["boot_seed"]))
    P, rd = r["primary"], lambda x: round(float(x), 4)  # noqa: E731
    out = {"a5.lang.n_pairs": P["n_pairs_all"], "a5.lang.n_analysed": P["n_analysed"], "a5.lang.n_doc": P["n_doc"],
           "a5.lang.n_undoc": P["n_undoc"], "a5.lang.rho_doc": rd(P["rho_doc"]), "a5.lang.rho_undoc": rd(P["rho_undoc"]),
           "a5.lang.rho_moh": rd(P["rho_moh"]), "a5.lang.diff": rd(P["diff"]),
           **{f"a5.lang.{k}": [rd(P[k]["lo"]), rd(P[k]["hi"])] for k in ("rho_doc_ci", "rho_undoc_ci", "diff_ci")}}
    for m, x in r["per_model"].items():
        out |= {f"a5.lang.{a5.SHORT[m]}.{k}": rd(x[k]) for k in ("rho_doc", "rho_undoc", "diff")}
    return {k: a7.registry_entry(v, str(v), source="scripts/analysis/addendum5.py") for k, v in out.items()}


@pytest.fixture(scope="module")
def frames(fz):
    main = a7.main_frame(fz=fz, seed=3, decoy=0.15)
    return main, a7.frozen_frame(main, relabel=0.15, seed=4)


@pytest.fixture(scope="module")
def registry(frames, cfg):
    return a57_registry(frames[1], cfg)


def test_a57_reproduction_compares_every_key_to_the_tolerance(frames, cfg):
    conf = bf.confirmatory_frame(frames[1], models=cfg["models"])
    kw = dict(B=B, seed=int(cfg["boot_seed"]))                        # few resamples on both sides: a function test
    registry = a57_registry(frames[1], cfg, n_boot=B)
    rep = bs.reproduce_a57(conf, cfg, registry, **kw)
    assert rep["reproduced"] and [r["key"] for r in rep["rows"]] == bs.a57_keys(cfg["models"]) and len(rep["rows"]) == 20
    assert set(registry) == set(bs.a57_keys(cfg["models"]))
    bs.require_a57(rep)
    assert rep["tolerance"] == 0.001 and rep["frame"] == "frozen frame (grader 1.3.5)"
    assert rep["label"] == "registered A5.7 value" != bs.LABEL_MAIN  # the registered row is not a post hoc row
    assert rep["status"] == "the registered A5.7 value is the one on the frozen frame"
    assert rep["j"]["label"] == "exploratory, post hoc" and rep["j"]["rule"] == "point value only"
    assert rep["j"]["estimate"] == pytest.approx(rep["j"]["from_registry"], abs=2e-4)
    assert rep["j"]["estimate"] == pytest.approx(rep["groups"]["moh"]["rho"] - rep["groups"]["doc"]["rho"])
    for key in ("a5.lang.diff", "a5.lang.diff_ci", "a5.lang.n_doc", "a5.lang.vistral.rho_undoc"):
        for shift, ok in ((0.0009, True), (0.0011, False)):
            reg = copy.deepcopy(registry)
            v = reg[key]["value"]
            reg[key]["value"] = [v[0], v[1] + shift] if isinstance(v, list) else v + shift
            r = bs.reproduce_a57(conf, cfg, reg, **kw)
            assert r["reproduced"] is ok
            if not ok:
                with pytest.raises(bs.NotReproduced, match=re.escape(key)):
                    bs.require_a57(r)
    missing = {k: v for k, v in registry.items() if k != "a5.lang.rho_moh"}
    with pytest.raises(bs.NotReproduced, match="a5.lang.rho_moh"):
        bs.require_a57(bs.reproduce_a57(conf, cfg, missing, **kw))
    other = bs.reproduce_a57(bf.confirmatory_frame(frames[0], models=cfg["models"]), cfg, registry, **kw)
    assert other["reproduced"] is False                              # the main frame does not reproduce the keys


# ------------------------------------------------------------------ the commands
PUTS: dict = {}


def _root(tmp_path, monkeypatch, name, **kw):
    """A throw-away root that opens the gate for this module, with the temporary registry of the factory
    (a7.temp_registry: after it, vnsoc.numbers.put and vnsoc.numbers.paths can only reach this root). On top of it the
    keys that a command puts are held in memory, under the rule of the real function (the caller must be analysis
    code; its file is recorded as the source): the put of the factory reads and rewrites the whole registry file for
    every key, and a command of this module puts about 200 keys. `registry_of` gives what the registry of the root
    holds: its file together with the keys held."""
    root = a7.make_root(tmp_path / name, modules=["blindspot"], **kw)
    a7.temp_registry(monkeypatch, root)
    base = Path(root).resolve()

    def put(key, value, display, note="", root=None):  # noqa: ARG001 - the signature of vnsoc.numbers.put
        caller = Path(sys._getframe(1).f_code.co_filename).resolve()
        src = next((caller.relative_to(b).as_posix() for b in (ROOT, base) if caller.is_relative_to(b)), None)
        if src is None or not src.startswith(numbers.ALLOWED_SOURCES):
            raise ValueError(f"numbers.put is for analysis code {numbers.ALLOWED_SOURCES}, not for {caller}")
        entry = {"value": value, "display": display, "source": src, "note": note, "generated": "synthetic"}
        PUTS.setdefault(base, {})[key] = json.loads(json.dumps(entry, ensure_ascii=False))

    monkeypatch.setattr(numbers, "put", put)
    return root


def registry_of(root) -> dict:
    return a7.read_registry(root) | PUTS.get(Path(root).resolve(), {})


def test_the_registry_of_the_tests_keeps_the_caller_rule(tmp_path, monkeypatch):
    root = _root(tmp_path, monkeypatch, "rule")
    with pytest.raises(ValueError, match="analysis code"):            # this test file is not analysis code
        numbers.put("bs.x", 1.0, "1,0", root=root)
    assert registry_of(root) == {} and numbers.paths().root == Path(root).resolve()


def test_main_command_is_refused_without_the_filing_record(tmp_path, monkeypatch, fz, frames, registry):
    drv = a7.load_driver("blindspot")
    root = _root(tmp_path, monkeypatch, "closed", main=frames[0], frozen_main=frames[1], registry=registry, filed=False)
    with pytest.raises(gate.Refused) as e:
        drv.main(["main"], root=root, fz=fz)
    assert e.value.gate == "filed" and registry_of(root) == registry and not (root / drv.OUT_MAIN).exists()


def test_main_command_reproduces_a57_then_writes_the_main_model_rows(tmp_path, monkeypatch, fz, frames, registry, cfg):
    drv = a7.load_driver("blindspot")
    root = _root(tmp_path, monkeypatch, "filed", main=frames[0], frozen_main=frames[1], registry=registry)
    assert drv.main(["main"], root=root, fz=fz) == 0
    reg, out = registry_of(root), json.loads((root / drv.OUT_MAIN).read_text(encoding="utf-8"))
    names = bs.key_names("main", MODELS, bs.main_developers(MODELS))
    assert sorted(k for k in reg if k.startswith("bs.")) == sorted(names) and len(names) == 201
    assert not [k for k in reg if k.startswith("ext.")] and set(reg) == set(names) | set(registry)
    assert all(reg[k]["source"] == "scripts/analysis/blindspot.py" for k in names)
    assert all("exploratory, post hoc" in reg[k]["note"] and "KHÁM PHÁ" in reg[k]["note"] for k in names)
    assert out["label"] == "exploratory, post hoc" and out["keys"] == names and out["gate"]["callers"] == ["blindspot"]
    assert out["a57_reproduction"]["reproduced"] is True and len(out["a57_reproduction"]["rows"]) == 20
    assert out["a57_reproduction"]["label"] == "registered A5.7 value"
    res = out["result"]
    assert res["resamples"] == {"B": 10000, "seed": 20261001, "min_clusters": 20, "level": 0.95}
    assert res["frame"] == "main frame of section 4.0 (grader 1.4.0)" and res["models"] == MODELS and "sentences" not in res
    # the rows are those of the functions on the main frame (grader 1.4.0), not on the frozen one
    conf = bf.confirmatory_frame(frames[0], models=MODELS)
    an = bs.analysed(bs.pair_frame(conf, fz, cfg, MODELS))
    want = bs.contrasts(an, B=10_000, seed=20261001)
    for c in bs.CONTRASTS:
        assert reg[f"bs.{c}"]["value"] == round(want[c]["estimate"], 4)
        assert reg[f"bs.{c}_ci"]["value"] == [round(want[c]["lo"], 4), round(want[c]["hi"], 4)]
    assert reg["bs.c_u"]["value"] != registry["a5.lang.diff"]["value"]             # the two frames differ here
    assert reg["bs.frozen.j"]["value"] == pytest.approx(
        registry["a5.lang.rho_moh"]["value"] - registry["a5.lang.rho_doc"]["value"], abs=2e-4)
    assert reg["bs.n_pairs"]["value"] == 3 * 36 and reg["bs.n_models"]["value"] == 3
    frozen_rows = [r for r in out["table"]["rows"] if r["frame"] == "frozen frame (grader 1.3.5)"]
    assert len(frozen_rows) == 2 and out["table"]["note"] == bs.TABLE_NOTE and len(out["table"]["rows"]) == 17


@pytest.mark.parametrize("change", ["shifted", "missing", "none"])
def test_main_command_writes_nothing_when_a57_is_not_reproduced(tmp_path, monkeypatch, fz, frames, registry, change):
    drv = a7.load_driver("blindspot")
    reg = copy.deepcopy(registry)
    if change == "shifted":
        reg["a5.lang.diff"]["value"] += 0.002
    elif change == "missing":
        del reg["a5.lang.diff_ci"]
    root = _root(tmp_path, monkeypatch, change, main=frames[0], frozen_main=frames[1],
                 registry=None if change == "none" else reg)
    with pytest.raises(bs.NotReproduced):
        drv.main(["main"], root=root, fz=fz)
    assert not [k for k in registry_of(root) if k.startswith("bs.")] and not (root / drv.OUT_MAIN).exists()


@pytest.fixture(scope="module")
def ext_tables(fz):
    """Three models of E1 (two developers); a doc or MoH value always recurs in English, another value never does."""
    models = ["qwen35_4b", "qwen35_9b", "gemma3_4b"]
    return models, a7.extension_tables(fz=fz, models=models, seed=6, decoy=0.2, foreign=0.25,
                                       keep_en={"moh": 1.0, "doc": 1.0, "decoy": 0.0, "undoc": 0.0})


def test_extension_command_refusals_in_the_fixed_order(tmp_path, monkeypatch, fz, ext_tables):
    drv = a7.load_driver("blindspot")
    models, tables = ext_tables
    closed = _root(tmp_path, monkeypatch, "closed", extension=tables, filed=False)
    with pytest.raises(gate.Refused) as e:
        drv.main(["extension"], root=closed, fz=fz)
    assert e.value.gate == "filed" and registry_of(closed) == {} and not (closed / drv.OUT_EXT).exists()
    both = _root(tmp_path, monkeypatch, "both", extension=tables, summary=False, filed=False)
    with pytest.raises(gate.Refused) as e:
        drv.main(["extension"], root=both, fz=fz)
    assert e.value.gate == "filed"                                    # filed is checked before the summary
    nosum = _root(tmp_path, monkeypatch, "nosummary", extension=tables, summary=False)
    with pytest.raises(gate.Refused) as e:
        drv.main(["extension"], root=nosum, fz=fz)
    assert e.value.gate == "summary" and registry_of(nosum) == {} and not (nosum / drv.OUT_EXT).exists()
    for i, summary in enumerate((
            {"confirmatory": {"core_models": models}, "secondary": {}},                    # no verdict of E1
            a7.summary_stub(tables[1]) | {"confirmatory": {"core_models": [*models, "phi4_14b"],
                                                           "E1": {"supported": True}}})):  # a model without rows
        bad = _root(tmp_path, monkeypatch, f"bad{i}", extension=tables, summary=summary)
        with pytest.raises(bs.Mismatch):
            drv.main(["extension"], root=bad, fz=fz)
        assert registry_of(bad) == {} and not (bad / drv.OUT_EXT).exists()
    tampered = tables[1].copy()
    i = tampered.index[tampered["condition"].eq("A1") & tampered["language"].eq("vi") & tampered["foreign_s"].eq(1)][0]
    tampered.loc[i, "foreign_s"] = 0.0
    bad = _root(tmp_path, monkeypatch, "tampered", extension=(tables[0], tampered))
    with pytest.raises(bs.Mismatch):                                  # the strict flags are those of the grading step
        drv.main(["extension"], root=bad, fz=fz)
    assert registry_of(bad) == {} and not (bad / drv.OUT_EXT).exists()


def test_extension_command_runs_once_and_writes_the_rows_and_sentences(tmp_path, monkeypatch, fz, ext_tables):
    drv = a7.load_driver("blindspot")
    models, tables = ext_tables
    root = _root(tmp_path, monkeypatch, "filed", extension=tables, summary=a7.summary_stub(tables[1], e1_supported=False))
    assert drv.main(["extension"], root=root, fz=fz) == 0
    reg, out = registry_of(root), json.loads((root / drv.OUT_EXT).read_text(encoding="utf-8"))
    names = bs.key_names("extension", models, ax.design(ROOT)["developer"])
    assert sorted(reg) == sorted(names) and len(names) == 202 and out["keys"] == names
    assert all(reg[k]["source"] == "scripts/analysis/blindspot.py" for k in names)
    assert all("pre-specified, not independent of the main results" in reg[k]["note"] for k in names)
    assert out["label"] == "pre-specified, not independent of the main results" and out["e1_supported"] is False
    assert out["run_once"] == {"rerun": None, "replaces_sha256": None, "earlier": []}
    assert out["gate"]["summary"]["core_models"] == models == out["result"]["models"]
    assert out["result"]["resamples"]["B"] == 10000 and out["strict_flags_against_outcomes"]["agrees"] is True
    # known by construction: rho_doc = rho_strict = rho_moh = 1 and rho_undoc = rho_decoy = 0
    assert reg["ext.bs.n_decoy"]["value"] >= 10 and reg["ext.bs.n_strict"]["value"] > 0
    assert [reg[f"ext.bs.rho_{g}"]["value"] for g in bs.GROUPS] == [1.0, 1.0, 0.0, 1.0, 0.0]
    assert (reg["ext.bs.c_u"]["value"], reg["ext.bs.c_d"]["value"], reg["ext.bs.j"]["value"]) == (1.0, 1.0, 0.0)
    assert reg["ext.bs.c_u_ci"]["value"] == [1.0, 1.0] and reg["ext.bs.j_ci"]["value"] == [0.0, 0.0]
    assert reg["ext.bs.c_u_verb"]["display"] == "was above zero"
    assert reg["ext.bs.j_verb"]["display"] == "was not distinguishable from zero"
    assert reg["ext.bs.dev.c_u"]["value"] == 1.0 and reg["ext.bs.dev.c_u_n"]["value"] == 2
    assert {"ext.bs.dev.alibaba.c_u", "ext.bs.dev.google.c_d"} <= set(reg) and reg["ext.bs.n_models"]["value"] == 3
    e1 = " E1 was not supported; this result does not change that."
    assert reg["ext.bs.sentence"]["display"] == (
        "In three further models, a documented foreign value recurred across languages more often than an "
        "unattributed value and more often than a decoy match" + TAG + e1)
    assert reg["ext.bs.j_sentence"]["display"] == (
        "For MoH values against documented foreign values there was at most a weak signal (upper limit below 0.10)"
        + TAG + e1)
    assert reg["ext.bs.branch"]["display"] == "both" and reg["ext.bs.j_branch"]["display"] == "weak"
    assert len(out["table"]["rows"]) == 15 and {r["label"] for r in out["table"]["rows"]} == {bs.LABEL_EXT}
    # once: a second run is refused, and nothing changes
    before = (root / drv.OUT_EXT).read_bytes()
    with pytest.raises(gate.Refused) as e:
        drv.main(["extension"], root=root, fz=fz)
    assert e.value.gate == "once" and (root / drv.OUT_EXT).read_bytes() == before and registry_of(root) == reg
    with pytest.raises(gate.Refused) as e:
        drv.main(["extension", "--rerun", "  "], root=root, fz=fz)
    assert e.value.gate == "once"
    # a stated reason is stored in the output
    assert drv.main(["extension", "--rerun", "synthetic reason"], root=root, fz=fz) == 0
    again = json.loads((root / drv.OUT_EXT).read_text(encoding="utf-8"))
    assert again["run_once"]["rerun"] == "synthetic reason" and again["run_once"]["replaces_sha256"]
    assert again["run_once"]["earlier"] == [{"rerun": None, "replaces_sha256": None}]
    assert again["result"]["governing"] == out["result"]["governing"]


def test_commands_call_the_gate_first_and_have_no_option_for_the_resamples():
    tree = ast.parse(DRIVER.read_text(encoding="utf-8"))
    fns = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    for name, call in (("cmd_main", "gate.require_filed(root)"), ("cmd_extension", "gate.extension_gate(OUT_EXT, a.rerun, root)")):
        first = fns[name].body[0]
        assert isinstance(first, ast.Assign) and ast.unparse(first.value) == call and ast.unparse(first.targets[0]) == "g"
        calls = [ast.unparse(n.func) for n in ast.walk(fns[name]) if isinstance(n, ast.Call)]
        assert calls.count("gate.read_frame") >= 2 and "_put" in calls
        assert "caller" not in ast.unparse(fns[name])
    src = DRIVER.read_text(encoding="utf-8")
    assert src.count("numbers.put(") == 1 and "numbers.put(key, value, display, note=note, root=root)" in src
    assert "read_parquet" not in src and "data/runs" not in src and "n_boot" not in src and "n-boot" not in src
    mod = MODULE.read_text(encoding="utf-8")                           # functions only: no gate, no put, no file read
    imported = {a.name for n in ast.walk(ast.parse(mod)) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
    assert imported <= {"annotations", "copy", "math", "re", "Iterable", "Mapping", "numpy", "pandas", "addendum5",
                        "atom_rules", "confirmatory", "results_main", "sensitivity_m2", "stats"}
    assert "read_parquet" not in mod and "data/runs" not in mod and "data/processed" not in mod and "open(" not in mod
    drv = a7.load_driver("blindspot")
    for argv in (["main", "--n-boot", "10"], ["extension", "--n-boot", "10"], ["main", "--rerun", "x"], ["other"]):
        with pytest.raises(SystemExit):
            drv.main(argv, root="unused")
    assert drv.OUT_MAIN == "results/addendum7/blindspot_main.json" and drv.OUT_EXT == "results/extension/blindspot.json"
    registered = ax.design(ROOT)                                       # the developers come from the registered config
    assert set(registered["developer"]) >= set(registered["core"]) and len(registered["core"]) == 9
