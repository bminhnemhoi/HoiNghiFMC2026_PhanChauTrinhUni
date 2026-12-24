"""Tests of analysis S6 of Addendum 7, H4 without the citation check: vnsoc.analysis.h4_signals and its driver
scripts/analysis/h4_signals.py (plan: review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md, section S6;
addendum draft: addendum7_draft_stored.md, sections 4.0 and 4.4). Written by an AI agent (Claude) on 24 December
2026; no person has checked this code.

Synthetic frames only (tests/addendum7_frames.py): no row of an answer frame or of model output is read, and no
number in this file is a result. `plant` overwrites the signals and the labels of the served A2 answers of a drawn
frame, so that every count of H4 is known by construction. Every gated command runs in a throw-away root with a
temporary registry; the real registry is compared before and after every test.
"""
from __future__ import annotations

import ast
import json
import math
import re

import addendum7_frames as a7
import numpy as np
import pandas as pd
import pytest

from vnsoc.analysis import addendum7_gate as gate
from vnsoc.analysis import build_frame as bf
from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import h4_signals as hs
from vnsoc.analysis import results_main as rm

DRAFT = a7.ROOT / "review" / "method_upgrade_2026-12-23" / "addendum7_draft_stored.md"
MODULE = a7.ROOT / "src" / "vnsoc" / "analysis" / "h4_signals.py"
DRIVER = a7.ROOT / "scripts" / "analysis" / "h4_signals.py"
NB = 300                                           # resamples in the tests of the functions (the driver uses 10,000)
ARM = a7.API_MODELS[0]                             # a model of the exploratory arm: never pooled with the main models

# One stratum (model x language) of 60 items: (items, s1, s2, s3, value errors among them).
#   without s3:    disagree = 20 + 10 = 30 answers, 18 errors (0.6); agree = 10 + 20 = 30 answers, 6 errors (0.2)
#   three signals: disagree = 40 answers, 20 errors (0.5); agree = 20 answers, 4 errors (0.2)
# The same plan in every stratum: RR_12 = 0.6 / 0.2 = 3 and the registered ratio = 0.5 / 0.2 = 2.5, exactly.
STANDARD = ((20, 1, 0, 0, 12), (10, 0, 1, 1, 6), (10, 0, 0, 1, 2), (20, 0, 0, 0, 4))
POOLED_WRONGLY = ((60, 1, 0, 0, 60),)              # the exploratory arm: all disagree, all errors
N_ITEMS = 60
STRATA = 6                                         # three main models x two languages


def same(a, b) -> bool:
    return json.dumps(cf._py(a), sort_keys=True) == json.dumps(cf._py(b), sort_keys=True)


def plant(base: pd.DataFrame, plans: dict | None = None) -> pd.DataFrame:
    """A copy of `base` whose served A2 answers carry planted signals, groups (the registered convention: disagree
    if s1 or s2 or s3) and labels (5 = value error, 2 = correct), item by item in the order of the atom ids.
    `plans`: {model: segments}; a main model without a plan gets STANDARD, the exploratory arm POOLED_WRONGLY."""
    f = base.copy()
    ids = sorted(f["atom_id"].unique())
    assert len(ids) == N_ITEMS
    rank = f["atom_id"].map({a: i for i, a in enumerate(ids)}).to_numpy()
    a2 = (f["condition"].eq("A2") & f["format"].eq("short")).to_numpy()
    for m in f["model"].unique():
        segs = (plans or {}).get(m, STANDARD if m in a7.MAIN_MODELS else POOLED_WRONGLY)
        assert sum(s[0] for s in segs) == N_ITEMS
        sig = {name: np.concatenate([np.full(s[0], s[i], dtype=float) for s in segs])
               for i, name in enumerate(hs.SIGNALS, start=1)}
        err = np.concatenate([np.arange(s[0]) < s[4] for s in segs])
        rows = a2 & f["model"].eq(m).to_numpy()
        r = rank[rows]
        for name in hs.SIGNALS:
            f.loc[rows, name] = sig[name][r]
        f.loc[rows, "group_signal"] = np.where(sig["s1"][r] + sig["s2"][r] + sig["s3"][r] > 0, "disagree", "agree")
        f.loc[rows, "label"] = np.where(err[r], 5.0, 2.0)
        f.loc[rows, list(hs.MISSING_INPUTS.values())] = 0.0
    return f


def served(f: pd.DataFrame, ranks, models=a7.MAIN_MODELS, languages=("vi", "en")) -> np.ndarray:
    """Mask of the served A2 answers of `models` in `languages` to the items with these ranks (order of atom ids)."""
    ids = sorted(f["atom_id"].unique())
    pick = {ids[i] for i in ranks}
    return (f["condition"].eq("A2") & f["format"].eq("short") & f["atom_id"].isin(pick) & f["model"].isin(models)
            & f["language"].isin(languages)).to_numpy()


def registered(frame: pd.DataFrame, n_boot: int = cf.N_BOOT) -> dict:
    """The registered H4 of a frame, by the registered functions and not by the module under test."""
    conf = bf.confirmatory_frame(frame)
    return cf.h4_risk_ratio(conf, models=sorted(set(conf["model"])), n_boot=n_boot, seed=cf.BOOT_SEED)


def entries(rr: float, lo: float, hi: float, source: str = hs.REGISTERED_SOURCE) -> dict:
    """The registry keys of the registered H4 as the registered driver writes them (four decimals)."""
    return {"h4.rr_mh": a7.registry_entry(round(rr, 4), "synthetic", source=source),
            "h4.rr_ci": a7.registry_entry([round(lo, 4), round(hi, 4)], "synthetic", source=source)}


def printed(r: dict) -> dict:
    return {k: float(f"{r[k]:.2f}") for k in ("rr", "ci_lo", "ci_hi")}


@pytest.fixture(scope="module")
def fz():
    return a7.small_frozen(n_items=N_ITEMS, n_families=40, n_guidelines=22, seed=0)


@pytest.fixture(scope="module")
def drawn(fz):
    """Answers as the factory draws them, through the real frame code (build_frame.add_signals): some served
    answers have no grade and so no group; the exploratory arm has served A2 answers too."""
    return a7.main_frame(fz=fz, seed=3, api_cells=a7.MAIN_CELLS)


@pytest.fixture(scope="module")
def base(fz):
    """Every served answer graded; the exploratory arm has served A2 answers that must never be pooled."""
    return a7.main_frame(fz=fz, seed=5, api_cells=a7.MAIN_CELLS, error=0, pending=0, abstain=0, truncated=0)


@pytest.fixture(scope="module")
def standard(base):
    return plant(base)


@pytest.fixture(scope="module")
def res(standard):
    return hs.analyse(standard, n_boot=NB)


@pytest.fixture(scope="module")
def draft():
    return DRAFT.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\n", " ")


@pytest.fixture(autouse=True)
def real_registry_untouched():
    before = a7.real_registry_sha256()
    yield
    assert a7.real_registry_sha256() == before


def open_root(tmp_path, monkeypatch, frame, name="filed", *, reg=None, patch=True, **kw):
    """A throw-away root in which the gate opens, with the frame, the registry keys of the registered H4 of this
    frame and a temporary registry. `patch`: the numbers the addendum prints for the real frame are replaced by
    those of the synthetic frame, which the registered function gives."""
    r = registered(frame)
    if patch:
        monkeypatch.setattr(hs, "PRINTED", printed(r))
    root = a7.make_root(tmp_path / name, modules=["h4_signals"], main=frame,
                        registry=entries(r["rr"], r["ci_lo"], r["ci_hi"]) if reg is None else reg, **kw)
    a7.temp_registry(monkeypatch, root)
    return root


# ------------------------------------------------------------------ fixed text against the addendum draft
def test_fixed_sentences_and_their_rules_are_in_the_draft(draft):
    s, c = hs.SENTENCES, hs.CLAUSES
    assert tuple(s) == tuple(c) == hs.VERDICTS == ("above", "below", "undetermined")
    assert f'Lower limit above 2: "{s["above"]}"' in draft
    assert f'Upper limit below 2: "{s["below"]}"' in draft
    assert f'Otherwise: "{s["undetermined"]}"' in draft
    assert "is the first of these sentences when the lower limit is above 2." in draft and c["above"] == s["above"]
    assert f'When the upper limit is below 2 it is: "{c["below"]}"' in draft
    assert f'When the result is undetermined it is: "{c["undetermined"]}"' in draft
    assert "No other statement about the citation check is made." in draft
    for text in (*s.values(), *c.values()):
        assert not re.search(r"\d", text), "no result digit is typed in a sentence"
    assert len({*s.values(), *c.values()}) == 5


def test_label_estimand_interval_rule_and_place_are_in_the_draft(draft):
    assert hs.LABEL == "exploratory, post hoc" and hs.TAG == f"({hs.LABEL})"
    assert f'Every row of this section is labelled "{hs.LABEL}"' in draft
    assert f'when printed in running text, ends "{hs.TAG}"' in draft
    assert "tables carry the label in the caption" in draft
    assert f"### {hs.SECTION} {hs.TITLE} (S6)" in draft
    assert f"**Estimand.** {hs.ESTIMAND} The citation check s3 is left out." in draft
    assert f"**Interval rule.** {hs.INTERVAL_RULE}. No P value. One named row." in draft
    assert f"Appendix 6, Table {hs.TABLE}." in draft
    assert "`group_signal` = disagree if s1 == 1 or s2 == 1, else agree" in draft
    assert "It is missing exactly where the registered `group_signal` is missing" in draft
    assert "registry keys `h4x.*`" in draft
    assert "**Decision.** No decision. The DR5 sentence is not reworded." in draft


def test_check_numbers_are_those_the_draft_prints(draft):
    assert f"The check on the main frame {hs.PRINTED_CHECK} is an assertion inside the gated command." in draft
    numbers_ = [float(x) for x in re.findall(r"\d+\.\d+", hs.PRINTED_CHECK)]
    assert numbers_ == [hs.PRINTED["rr"], hs.PRINTED["ci_lo"], hs.PRINTED["ci_hi"], hs.TOLERANCE]
    assert hs.REGISTERED_KEYS == {"rr": "h4.rr_mh", "ci": "h4.rr_ci"}
    assert hs.REGISTERED_SOURCE == "scripts/analysis/results_main.py"


def test_running_text_ends_with_the_tag_and_keeps_the_sentence():
    for text in (*hs.SENTENCES.values(), *hs.CLAUSES.values()):
        out = hs.running_text(text)
        assert text.endswith(".") and out == text[:-1] + " (exploratory, post hoc)."
        assert out.endswith(hs.TAG + ".") and out.startswith(text[:-1]) and out.count(".") == 1
    assert hs.running_text(hs.SENTENCES["above"]) == ("Without the citation check, the ratio was still at least two "
                                                      "(exploratory, post hoc).")
    assert hs.running_text(hs.CLAUSES["below"]) == ("The registered ratio of at least two depended on the citation "
                                                    "check (exploratory, post hoc).")
    with pytest.raises(ValueError):
        hs.running_text("A sentence without its full stop")


# ------------------------------------------------------------------ the group
def tiny() -> pd.DataFrame:
    rows = [(a, b, c) for a in (0.0, 1.0) for b in (0.0, 1.0) for c in (0.0, 1.0)]
    d = pd.DataFrame(rows + [(np.nan, np.nan, np.nan)] * 2, columns=list(hs.SIGNALS), index=range(100, 110))
    d["group_signal"] = ["agree", *["disagree"] * 7, np.nan, np.nan]       # disagree if s1 or s2 or s3
    return d


def test_rebuild_group_truth_table():
    d = tiny()
    before = d.copy()
    out = hs.rebuild_group(d)
    assert out is not d and d.equals(before), "the frame that is passed in is not changed"
    #                (0,0,0)  (0,0,1)  (0,1,0)     (0,1,1)     (1,0,0)     (1,0,1)     (1,1,0)     (1,1,1)
    assert out["group_signal"].tolist()[:8] == ["agree", "agree", "disagree", "disagree", "disagree", "disagree",
                                                "disagree", "disagree"]
    assert out["group_signal"].isna().tolist() == d["group_signal"].isna().tolist() == [False] * 8 + [True] * 2
    assert out.index.equals(d.index) and out[list(hs.SIGNALS)].equals(d[list(hs.SIGNALS)])
    changed = (out["group_signal"] != d["group_signal"]) & d["group_signal"].notna()
    assert changed.tolist() == [False, True] + [False] * 8, "only the answer on which s3 alone fired moves"
    three = hs.rebuild_group(d, hs.SIGNALS)
    assert three["group_signal"].tolist()[:8] == d["group_signal"].tolist()[:8]
    assert three["group_signal"].isna().tolist() == d["group_signal"].isna().tolist()
    assert hs.rebuild_group(d, ("s3",))["group_signal"].tolist()[:8] == ["agree", "disagree"] * 4


def test_rebuild_group_default_leaves_the_citation_check_out():
    d = tiny()
    assert hs.SIGNALS == ("s1", "s2", "s3") and hs.SIGNALS_12 == ("s1", "s2")
    assert hs.rebuild_group(d)["group_signal"].tolist()[:8] == hs.rebuild_group(d, ("s1", "s2"))[
        "group_signal"].tolist()[:8]
    d["group_signal"] = d["group_signal"].astype("str")                    # the type of the column in the real file
    assert hs.rebuild_group(d)["group_signal"].tolist()[:8] == ["agree", "agree", *["disagree"] * 6]


def test_rebuild_group_refuses_what_the_convention_does_not_cover():
    d = tiny()
    for bad in ((), ("s4",), ("s1", "consistency")):
        with pytest.raises(ValueError):
            hs.rebuild_group(d, bad)
    with pytest.raises(ValueError):
        hs.rebuild_group(d.drop(columns=["s2"]))
    with pytest.raises(ValueError):
        hs.rebuild_group(d.drop(columns=["group_signal"]))
    e = d.copy()
    e.loc[103, "s1"] = np.nan                                              # a grouped answer without its signal
    with pytest.raises(ValueError):
        hs.rebuild_group(e)
    e = d.copy()
    e.loc[103, "s2"] = 2.0
    with pytest.raises(ValueError):
        hs.rebuild_group(e)
    e = d.copy()
    e.loc[103, "group_signal"] = "maybe"
    with pytest.raises(ValueError):
        hs.rebuild_group(e)
    e = d.copy()
    e.loc[103, "s3"] = np.nan                                              # s3 is not used without the citation check
    assert hs.rebuild_group(e)["group_signal"].tolist()[:8] == hs.rebuild_group(d)["group_signal"].tolist()[:8]
    with pytest.raises(ValueError):
        hs.rebuild_group(e, hs.SIGNALS)


# ------------------------------------------------------------------ the wrapper against the registered H4
def test_with_the_three_signals_the_wrapper_is_the_registered_h4(drawn):
    grouped = drawn["group_signal"].notna()
    assert grouped.sum() > 300 and (~grouped & drawn["condition"].eq("A2")).sum() > 0
    three = hs.rebuild_group(drawn, hs.SIGNALS)["group_signal"]
    assert (three[grouped] == drawn.loc[grouped, "group_signal"]).all() and three[~grouped].isna().all()
    got = hs.risk_ratio(drawn, citation_check=True, n_boot=NB)
    assert same(got, registered(drawn, NB))
    assert same(got, bf.run_main(drawn, n_boot=NB, rq3=False)["h4"]), "the registered driver path"
    assert got["models"] == sorted(a7.MAIN_MODELS) and ARM in set(drawn.loc[grouped, "model"])
    assert got["loss"] == "value_error" and got["estimator"] == "mh" and got["condition"] == "A2"
    assert got["language"] is None and got["bound"] == 2.0


def test_without_the_citation_check_is_the_default_and_differs(drawn):
    x = hs.risk_ratio(drawn, n_boot=NB)
    assert same(x, hs.risk_ratio(drawn, citation_check=False, n_boot=NB))
    reg = registered(drawn, NB)
    assert x["n_responses"] == reg["n_responses"] and x["n_disagree"] < reg["n_disagree"]
    assert not same(x, reg)
    conf = bf.confirmatory_frame(drawn)
    by_hand = cf.h4_risk_ratio(hs.rebuild_group(conf, ("s1", "s2")), models=sorted(set(conf["model"])), n_boot=NB,
                               seed=cf.BOOT_SEED)
    assert same(x, by_hand)


# ------------------------------------------------------------------ known answers
def test_known_ratio_by_construction(standard):
    x = hs.risk_ratio(standard, n_boot=NB)
    assert x["rr"] == pytest.approx(3.0, abs=1e-12) and x["rr_crude"] == pytest.approx(3.0, abs=1e-12)
    assert (x["n_disagree"], x["n_agree"], x["n_responses"]) == (30 * STRATA, 30 * STRATA, 60 * STRATA)
    assert x["risk_disagree"] == pytest.approx(0.6) and x["risk_agree"] == pytest.approx(0.2)
    assert sorted(x["per_stratum"]) == sorted(f"{m}|{lang}" for m in a7.MAIN_MODELS for lang in ("vi", "en"))
    assert all(s["n_disagree"] == 30 and s["n_agree"] == 30 for s in x["per_stratum"].values())
    assert x["ci_lo"] < 3.0 < x["ci_hi"] and x["zero_corrected"] is False
    reg = hs.risk_ratio(standard, citation_check=True, n_boot=NB)
    assert reg["rr"] == pytest.approx(2.5, abs=1e-12)
    assert (reg["n_disagree"], reg["n_agree"], reg["n_responses"]) == (40 * STRATA, 20 * STRATA, 60 * STRATA)
    assert same(reg, registered(standard, NB))


def test_strata_are_weighted_as_mantel_haenszel(base):
    """Strata of different sizes and risks: the Mantel-Haenszel ratio is not the crude one."""
    plans = {"qwen3_8b": ((30, 1, 0, 0, 15), (30, 0, 0, 0, 3)), "sailor2_8b": ((10, 0, 1, 0, 8), (50, 0, 0, 1, 10))}
    f = plant(base, plans)                         # vistral_7b: STANDARD, 30 against 30, 18 and 6 errors
    x = hs.risk_ratio(f, n_boot=NB)
    num = 2 * (15 * 30 / 60 + 8 * 50 / 60 + 18 * 30 / 60)                  # sum over strata of e_d * n_a / N
    den = 2 * (3 * 30 / 60 + 10 * 10 / 60 + 6 * 30 / 60)                   # sum over strata of e_a * n_d / N
    crude = ((15 + 8 + 18) / 70) / ((3 + 10 + 6) / 110)
    assert x["rr"] == pytest.approx(num / den, abs=1e-12) and x["rr"] == pytest.approx(3.7568, abs=1e-4)
    assert x["rr_crude"] == pytest.approx(crude, abs=1e-12) and abs(x["rr"] - x["rr_crude"]) > 0.3
    assert (x["n_disagree"], x["n_agree"]) == (2 * 70, 2 * 110)


def test_item_set_main_models_without_grader_validation_and_indistinguishable_items(standard):
    assert ARM in set(standard["model"]) and standard.loc[standard["model"].eq(ARM), "group_signal"].notna().sum() \
        == 2 * N_ITEMS, "the exploratory arm has served answers, all planted as disagree and wrong"
    assert hs.risk_ratio(standard, n_boot=NB)["models"] == sorted(a7.MAIN_MODELS)
    last5 = sorted(standard["atom_id"].unique())[-5:]                      # five 'agree' answers, none an error
    for column, value in (("grader_validation", True), ("conflict_status", "indistinguishable")):
        f = standard.copy()
        f.loc[f["atom_id"].isin(last5), column] = value
        x = hs.risk_ratio(f, n_boot=NB)
        assert (x["n_disagree"], x["n_agree"], x["n_responses"]) == (30 * STRATA, 25 * STRATA, 55 * STRATA), column
        assert x["rr"] == pytest.approx(0.6 / (6 / 25), abs=1e-12), column
        mv = hs.moves(f)
        assert (mv["n_served"], mv["n_answers"], mv["disagree_to_agree"]) == (55 * STRATA, 55 * STRATA, 10 * STRATA)
    only_arm = standard[standard["model"].eq(ARM)]
    with pytest.raises(ValueError):
        hs.risk_ratio(only_arm, n_boot=NB)
    with pytest.raises(ValueError):
        hs.h4_rows(only_arm)


def test_answers_without_a_value_are_outside_the_estimate(standard):
    f = standard.copy()
    f.loc[served(f, range(40, 45)), "label"] = 6.0     # five 'agree' answers per stratum, four of them errors
    f.loc[served(f, [30]), "label"] = 6.0              # one answer per stratum on which s3 alone fired
    x = hs.risk_ratio(f, n_boot=NB)
    assert (x["n_disagree"], x["n_agree"], x["n_responses"]) == (30 * STRATA, 24 * STRATA, 54 * STRATA)
    assert x["rr"] == pytest.approx(0.6 / (1 / 24), abs=1e-9)
    assert x["n_self_abstain_excluded"] == {"agree": 6 * STRATA, "disagree": 0}
    mv = hs.moves(f)
    assert mv == {"n_served": 60 * STRATA, "n_answers": 54 * STRATA, "disagree_to_agree": 9 * STRATA,
                  "disagree_to_agree_no_value": 1 * STRATA, "agree_to_disagree": 0, "registered_group_differs": 0}
    assert set(hs.h4_rows(f)["condition"]) == {"A2"} and set(hs.h4_rows(f)["format"]) == {"short"}
    assert set(hs.h4_rows(f)["model"]) == set(a7.MAIN_MODELS)


# ------------------------------------------------------------------ the interval rule
def test_interval_is_the_registered_one_on_guideline_clusters(standard):
    x = hs.risk_ratio(standard, n_boot=NB)
    assert x["cluster_by"] == "guideline" and x["method"] == "conservative" == cf.PRIMARY_RULE
    assert x["n_clusters"] == standard["guideline"].nunique() == 22
    assert (x["n_boot"], x["seed"]) == (NB, cf.BOOT_SEED) and cf.BOOT_SEED == 20261001 and cf.N_BOOT == 10_000
    assert set(x["variants"]) == {"bca", "bca_expanded", "jackknife_t"}
    assert x["ci_lo"] == min(v["lo"] for v in x["variants"].values())
    assert x["ci_hi"] == max(v["hi"] for v in x["variants"].values())
    conf = hs.rebuild_group(bf.confirmatory_frame(standard))
    ms = sorted(set(conf["model"]))
    kw = dict(models=ms, n_boot=NB, seed=cf.BOOT_SEED)
    assert same(x, cf.h4_risk_ratio(conf, **kw))
    assert len({(v["lo"], v["hi"]) for v in x["variants"].values()}) == 3, "the outermost limits are a real choice"
    for other in (dict(cluster_by="family"), dict(primary="bca"), dict(primary="jackknife_t")):
        assert not same(x, cf.h4_risk_ratio(conf, **kw, **other)), other
    y = cf.h4_risk_ratio(conf, **kw, cluster_by="family")
    assert y["n_clusters"] == 40 and (y["ci_lo"], y["ci_hi"]) != (x["ci_lo"], x["ci_hi"])
    y = hs.risk_ratio(standard, n_boot=NB, seed=7)
    assert y["seed"] == 7 and (y["ci_lo"], y["ci_hi"]) != (x["ci_lo"], x["ci_hi"]) and y["rr"] == x["rr"]
    assert hs.risk_ratio(standard, n_boot=NB + 50)["n_boot"] == NB + 50


def test_fewer_than_twenty_guidelines_give_the_small_sample_interval_and_the_row_names_it(standard):
    keep = sorted(standard["guideline"].unique())[:10]
    f = standard[standard["guideline"].isin(keep)]
    r = hs.analyse(f, n_boot=NB)
    x = r["h4x"]
    assert x["n_clusters"] == 10 < cf.MIN_CLUSTERS_BCA and x["method"] == "t_small" and x["n_boot"] == 0
    row = hs.table_row(r)
    assert row["method"] == "t_small" and row["interval_rule"] == hs.INTERVAL_RULE and row["n_clusters"] == 10
    assert hs.keys(r)["h4x.interval_rule_text"][:2] == ("t_small", hs.INTERVAL_RULE)


# ------------------------------------------------------------------ printed fields
def test_answers_that_move_from_disagree_to_agree(standard, res):
    mv = hs.moves(standard)
    assert mv == {"n_served": 60 * STRATA, "n_answers": 60 * STRATA, "disagree_to_agree": 10 * STRATA,
                  "disagree_to_agree_no_value": 0, "agree_to_disagree": 0, "registered_group_differs": 0}
    assert res["moves"] == mv
    assert res["registered"]["n_disagree"] - res["h4x"]["n_disagree"] == mv["disagree_to_agree"] == 60
    f = standard.copy()                            # a registered group that is not what the three signals give
    f.loc[served(f, [0], models=["qwen3_8b"], languages=["vi"]), "group_signal"] = "agree"
    mv = hs.moves(f)
    assert (mv["agree_to_disagree"], mv["registered_group_differs"], mv["disagree_to_agree"]) == (1, 1, 60)
    f.loc[served(f, [1], models=["qwen3_8b"], languages=["vi"]), "group_signal"] = np.nan
    with pytest.raises(ValueError):
        hs.moves(f)                                # the registered H4 stops on a served answer without a group
    with pytest.raises(ValueError):
        hs.risk_ratio(f, n_boot=NB)


def test_registered_counts_of_missing_inputs(standard):
    assert hs.missing_inputs(standard) == {"s1": {"answers": 0, "served": 0}, "s2": {"answers": 0, "served": 0}}
    f = standard.copy()
    f.loc[served(f, range(40, 45)), "label"] = 6.0                         # outside the estimate
    f.loc[served(f, [41, 47], models=["qwen3_8b"], languages=["vi"]), "s1_input_missing"] = 1.0
    f.loc[served(f, [42, 50, 51], languages=["en"]), "s2_input_missing"] = 1.0
    f.loc[served(f, [55], models=[ARM]), "s1_input_missing"] = 1.0         # the exploratory arm is not counted
    f.loc[f["condition"].eq("A1"), "s2_input_missing"] = 1.0               # nor another condition
    assert hs.missing_inputs(f) == {"s1": {"answers": 1, "served": 2}, "s2": {"answers": 6, "served": 9}}
    assert hs.MISSING_INPUTS == {"s1": "s1_input_missing", "s2": "s2_input_missing"}


# ------------------------------------------------------------------ the sentence rule
@pytest.mark.parametrize("lo, hi, want", [
    (2.01, 5.0, "above"), (2.0, 5.0, "undetermined"), (1.99, 5.0, "undetermined"), (0.5, 1.99, "below"),
    (0.5, 2.0, "undetermined"), (0.5, 2.01, "undetermined"), (2.5, float("inf"), "above"), (0.0, 0.0, "below"),
    (float("nan"), float("nan"), "undetermined"), (None, None, "undetermined"), (float("nan"), 1.5, "below"),
    (3.0, float("nan"), "above"),
])
def test_verdict_rule(lo, hi, want):
    assert hs.verdict(lo, hi) == want
    assert cf.H4_RR_BOUND == 2.0


def test_each_branch_of_the_sentence_rule_is_reached(base):
    plans = {
        "above": ((30, 1, 0, 0, 27), (30, 0, 0, 0, 3)),                    # 0.9 against 0.1
        "undetermined": ((30, 1, 0, 0, 12), (30, 0, 0, 0, 6)),             # 0.4 against 0.2
        "below": ((30, 0, 1, 0, 12), (30, 0, 0, 1, 12)),                   # 0.4 against 0.4
    }
    ratios = {"above": 9.0, "undetermined": 2.0, "below": 1.0}
    for want, segs in plans.items():
        r = hs.analyse(plant(base, {m: segs for m in a7.MAIN_MODELS}), n_boot=NB)
        assert r["h4x"]["rr"] == pytest.approx(ratios[want], abs=1e-12)
        assert r["verdict"] == want == hs.verdict(r["h4x"]["ci_lo"], r["h4x"]["ci_hi"])
        assert r["sentence"] == hs.SENTENCES[want] and r["clause"] == hs.CLAUSES[want]
        k = hs.keys(r)
        assert k["h4x.sentence_text"][:2] == (want, hs.SENTENCES[want][:-1] + " (exploratory, post hoc).")
        assert k["h4x.clause_text"][:2] == (want, hs.CLAUSES[want][:-1] + " (exploratory, post hoc).")


def test_the_sentence_follows_the_interval_of_rr12_not_of_the_registered_ratio(base):
    """The case the second clause exists for: with the citation check the ratio is above two, without it below.
    One stratum: 20 answers on which s1 fired (8 errors), 20 on which s3 alone fired (18 errors), 20 without a
    signal (2 errors). Three signals: 26 of 40 against 2 of 20, ratio 6.5. Without s3: 8 of 20 against 20 of 40,
    ratio 0.8. The sentence is chosen by the interval of the second ratio."""
    segs = ((20, 1, 0, 0, 8), (20, 0, 0, 1, 18), (20, 0, 0, 0, 2))
    r = hs.analyse(plant(base, {m: segs for m in a7.MAIN_MODELS}), n_boot=NB)
    assert r["registered"]["rr"] == pytest.approx(6.5, abs=1e-12) and r["h4x"]["rr"] == pytest.approx(0.8, abs=1e-12)
    assert r["registered"]["ci_hi"] >= 6.5 > cf.H4_RR_BOUND     # so the three-signal interval never says 'below'
    assert hs.verdict(r["registered"]["ci_lo"], r["registered"]["ci_hi"]) in ("above", "undetermined")
    assert r["h4x"]["ci_hi"] < cf.H4_RR_BOUND
    assert hs.verdict(r["h4x"]["ci_lo"], r["h4x"]["ci_hi"]) == "below" == r["verdict"]
    assert r["sentence"] == "Without the citation check, the ratio was below two."
    assert r["clause"] == "The registered ratio of at least two depended on the citation check."
    assert r["moves"]["disagree_to_agree"] == 20 * STRATA
    k = hs.keys(r)
    assert k["h4x.sentence_text"][0] == k["h4x.clause_text"][0] == "below"
    assert hs.table_row(r)["rr"] == r["h4x"]["rr"] and k["h4x.rr_mh"][1] == "0,80"


# ------------------------------------------------------------------ analyse, row, keys, document
def test_analyse_keeps_no_p_value_and_no_decision(standard, res):
    assert set(res) == {"registered", "h4x", "moves", "missing_inputs", "verdict", "sentence", "clause"}
    full = hs.risk_ratio(standard, n_boot=NB)
    assert {"p_one_sided", "confirmed_unadjusted", "bound"} <= set(full)
    assert same(res["h4x"], hs.without_p(full)) and same(res["registered"], hs.without_p(registered(standard, NB)))
    text = json.dumps(cf._py(res))
    assert "p_one_sided" not in text and "confirmed_unadjusted" not in text and '"bound"' not in text
    assert set(full) - set(res["h4x"]) == {"p_one_sided", "confirmed_unadjusted", "bound"}
    assert all(set(v) == {"lo", "hi"} for v in res["h4x"]["variants"].values())
    assert (res["h4x"]["n_boot"], res["h4x"]["seed"]) == (NB, cf.BOOT_SEED)
    assert hs.analyse.__defaults__ == (cf.N_BOOT, cf.BOOT_SEED)


def test_the_columns_the_command_reads_are_enough(standard, res):
    names = {c["name"] for c in a7.fixture("main_frame")["columns"]}
    assert set(hs.COLUMNS) <= names and len(set(hs.COLUMNS)) == len(hs.COLUMNS) and set(cf.REQUIRED) < set(hs.COLUMNS)
    assert same(hs.analyse(standard[list(hs.COLUMNS)], n_boot=NB), res)
    assert hs.FRAME == "main" and gate.FRAMES[hs.FRAME] == "data/processed/analysis_main_dr9/frame.parquet"


def test_table_row_names_its_interval_rule_and_its_label(res):
    row = hs.table_row(res)
    assert list(row) == ["table", "row", "label", "estimand", "rr", "ci_lo", "ci_hi", "interval_rule", "method",
                         "cluster_by", "n_clusters", "n_boot", "seed", "n_answers", "n_disagree", "n_agree",
                         "n_moved", "n_s1_input_missing", "n_s2_input_missing"]
    assert (row["table"], row["row"], row["label"]) == ("A6.23", "H4 without the citation check",
                                                         "exploratory, post hoc")
    assert row["interval_rule"] == "Guideline clusters and the registered interval, as in H4"
    assert (row["method"], row["cluster_by"], row["n_clusters"]) == ("conservative", "guideline", 22)
    assert row["rr"] == pytest.approx(3.0) and (row["n_answers"], row["n_disagree"], row["n_agree"]) == (360, 180, 180)
    assert (row["n_moved"], row["n_s1_input_missing"], row["n_s2_input_missing"]) == (60, 0, 0)
    assert not [k for k in row if k == "p" or k.startswith("p_") or "decision" in k or "confirmed" in k]


def test_key_names_count_displays_and_labels(res):
    k = hs.keys(res)
    assert tuple(k) == hs.KEYS and len(k) == len(set(hs.KEYS)) == 13
    assert hs.KEYS == ("h4x.rr_mh", "h4x.rr_ci", "h4x.n_answers", "h4x.n_disagree", "h4x.n_agree", "h4x.n_clusters",
                       "h4x.n_moved", "h4x.n_s1_input_missing", "h4x.n_s2_input_missing", "h4x.interval_rule_text",
                       "h4x.label_text", "h4x.sentence_text", "h4x.clause_text")
    assert all(key.startswith("h4x.") for key in k)
    assert not [key for key in k if re.search(r"(^|[._])p($|[._])|holm|decision", key)], "no P value, no decision"
    x = res["h4x"]
    assert k["h4x.rr_mh"][:2] == (3.0, "3,00") and k["h4x.rr_mh"][1] == rm.vnum(x["rr"], 2)
    assert k["h4x.rr_ci"][0] == [round(x["ci_lo"], 4), round(x["ci_hi"], 4)]
    assert k["h4x.rr_ci"][1] == rm.vci(x["ci_lo"], x["ci_hi"], 2)
    assert re.fullmatch(r"\d,\d\d–\d,\d\d", k["h4x.rr_ci"][1])
    counts = {"h4x.n_answers": 360, "h4x.n_disagree": 180, "h4x.n_agree": 180, "h4x.n_clusters": 22,
              "h4x.n_moved": 60, "h4x.n_s1_input_missing": 0, "h4x.n_s2_input_missing": 0}
    for key, n in counts.items():
        assert k[key][:2] == (n, str(n)), key
    assert k["h4x.interval_rule_text"][:2] == ("conservative", hs.INTERVAL_RULE)
    assert k["h4x.label_text"][:2] == ("exploratory, post hoc", "exploratory, post hoc")
    for key in ("h4x.sentence_text", "h4x.clause_text"):
        assert k[key][0] == res["verdict"] and k[key][1].endswith(" (exploratory, post hoc).")
    assert k["h4x.sentence_text"][1] == hs.SENTENCES[res["verdict"]][:-1] + " " + hs.TAG + "."
    assert k["h4x.clause_text"][1] == hs.CLAUSES[res["verdict"]][:-1] + " " + hs.TAG + "."
    for key, (_, _, note) in k.items():
        assert note.startswith("KHÁM PHÁ, hậu nghiệm (exploratory, post hoc"), key
        assert "không có giá trị P" in note and "không có quyết định" in note


def test_missing_input_keys_count_the_answers_of_the_estimate(standard):
    f = standard.copy()
    f.loc[served(f, range(40, 45)), "label"] = 6.0
    f.loc[served(f, [41, 47, 48], models=["qwen3_8b"], languages=["vi"]), "s1_input_missing"] = 1.0
    f.loc[served(f, [42, 50], languages=["en"]), "s2_input_missing"] = 1.0
    k = hs.keys(hs.analyse(f, n_boot=NB))
    assert k["h4x.n_s1_input_missing"][:2] == (2, "2") and k["h4x.n_s2_input_missing"][:2] == (3, "3")


def test_s6_has_main_study_rows_only_and_one_label():
    """S6 has no extension row: the label of every row is the post hoc one, and the module holds neither the label
    of the extension rows nor the clause on E1."""
    src = MODULE.read_text(encoding="utf-8") + DRIVER.read_text(encoding="utf-8")
    assert "pre-specified" not in src and "not independent of the main results" not in src
    assert "E1 was not supported" not in src and "extension_gate" not in src
    assert src.count('LABEL = "exploratory, post hoc"') == 1


def test_document_layout(res):
    doc = hs.document(res, {"passed": True})
    assert list(doc) == ["analysis", "written_by", "label", "estimand", "frame", "signals", "check", "registered",
                         "h4x", "moves", "missing_inputs", "bound", "verdict", "sentence", "clause", "running_text",
                         "table", "keys"]
    assert doc["label"] == "exploratory, post hoc" and "AI agent" in doc["written_by"]
    assert "no person has checked" in doc["written_by"]
    assert doc["signals"] == {"registered": ["s1", "s2", "s3"], "h4x": ["s1", "s2"]}
    assert doc["table"]["table"] == "A6.23" and doc["table"]["caption_label"] == "exploratory, post hoc"
    assert len(doc["table"]["rows"]) == 1 and doc["table"]["rows"][0] == cf._py(hs.table_row(res)), "one named row"
    assert doc["running_text"] == {"sentence": doc["sentence"][:-1] + " (exploratory, post hoc).",
                                   "clause": doc["clause"][:-1] + " (exploratory, post hoc)."}
    assert list(doc["keys"]) == list(hs.KEYS) and doc["bound"] == 2.0 and doc["estimand"] == hs.ESTIMAND
    text = json.dumps(doc, allow_nan=False)
    assert "p_one_sided" not in text and "confirmed_unadjusted" not in text


# ------------------------------------------------------------------ the assertions of the gated command
def test_check_passes_when_the_registered_h4_is_reproduced(monkeypatch, standard, res):
    r = registered(standard, NB)
    monkeypatch.setattr(hs, "PRINTED", printed(r))
    out = hs.check(res, entries(r["rr"], r["ci_lo"], r["ci_hi"]))
    assert out["passed"] is True and out["tolerance"] == 0.001 and out["printed"] == printed(r)
    assert out["recomputed"] == {k: r[k] for k in ("rr", "ci_lo", "ci_hi")}
    assert out["registry"] == {"rr": round(r["rr"], 4), "ci_lo": round(r["ci_lo"], 4), "ci_hi": round(r["ci_hi"], 4)}
    assert out["registry_keys"] == {"rr": "h4.rr_mh", "ci": "h4.rr_ci"} and out["printed_text"] == hs.PRINTED_CHECK


def test_check_refuses_numbers_that_are_not_the_printed_ones(monkeypatch, standard, res):
    r = registered(standard, NB)
    reg = entries(r["rr"], r["ci_lo"], r["ci_hi"])
    with pytest.raises(hs.CheckFailed) as e:       # the numbers of the addendum, on a synthetic frame
        hs.check(res, reg)
    assert "addendum in 3.98" in str(e.value) and "2.57" in str(e.value) and "7.28" in str(e.value)
    for k in ("rr", "ci_lo", "ci_hi"):
        monkeypatch.setattr(hs, "PRINTED", printed(r) | {k: printed(r)[k] + 0.01})
        with pytest.raises(hs.CheckFailed):
            hs.check(res, reg)
    assert issubclass(hs.CheckFailed, AssertionError)


def test_check_compares_with_the_registry_to_the_tolerance(monkeypatch, standard, res):
    r = registered(standard, NB)
    monkeypatch.setattr(hs, "PRINTED", printed(r))
    v = {k: r[k] for k in ("rr", "ci_lo", "ci_hi")}
    for k in v:
        for shift, ok in ((0.0009, True), (-0.0009, True), (0.0011, False), (-0.0011, False)):
            w = v | {k: v[k] + shift}
            reg = {"h4.rr_mh": a7.registry_entry(w["rr"], "", source=hs.REGISTERED_SOURCE),
                   "h4.rr_ci": a7.registry_entry([w["ci_lo"], w["ci_hi"]], "", source=hs.REGISTERED_SOURCE)}
            if ok:
                assert hs.check(res, reg)["passed"] is True
            else:
                with pytest.raises(hs.CheckFailed) as e:
                    hs.check(res, reg)
                assert "registry ghi" in str(e.value)
    good = entries(*v.values())
    for bad in ({}, {"h4.rr_mh": good["h4.rr_mh"]}, {"h4.rr_ci": good["h4.rr_ci"]}, entries(*v.values(), source="x.py"),
                good | {"h4.rr_ci": a7.registry_entry("2,57–7,28", "", source=hs.REGISTERED_SOURCE)},
                good | {"h4.rr_mh": a7.registry_entry(None, "", source=hs.REGISTERED_SOURCE)},
                good | {"h4.rr_ci": a7.registry_entry([v["ci_lo"]], "", source=hs.REGISTERED_SOURCE)}, None):
        with pytest.raises(hs.CheckFailed):
            hs.check(res, bad)
    assert hs.check.__defaults__ == (0.001,)


def test_check_refuses_a_group_that_is_not_the_three_signals(monkeypatch, standard):
    f = standard.copy()
    f.loc[served(f, [0], models=["qwen3_8b"], languages=["vi"]), "group_signal"] = "agree"
    r = registered(f, NB)                          # the registered function on the frame as it is
    bad = hs.analyse(f, n_boot=NB)
    monkeypatch.setattr(hs, "PRINTED", printed(bad["registered"]))
    with pytest.raises(hs.CheckFailed) as e:
        hs.check(bad, entries(*(bad["registered"][k] for k in ("rr", "ci_lo", "ci_hi"))))
    assert "ba tín hiệu" in str(e.value) and "agree sang disagree" in str(e.value)
    assert r["n_disagree"] == bad["registered"]["n_disagree"] - 1


def test_check_refuses_inconsistent_counts(monkeypatch, standard, res):
    r = registered(standard, NB)
    monkeypatch.setattr(hs, "PRINTED", printed(r))
    reg = entries(r["rr"], r["ci_lo"], r["ci_hi"])
    assert hs.check(res, reg)["passed"]
    for change in ({"moves": res["moves"] | {"disagree_to_agree": 59}},
                   {"moves": res["moves"] | {"agree_to_disagree": 1}},
                   {"moves": res["moves"] | {"registered_group_differs": 2}},
                   {"moves": res["moves"] | {"n_answers": 359}},
                   {"h4x": res["h4x"] | {"n_responses": 359}},
                   {"h4x": res["h4x"] | {"n_agree": 181}},
                   {"h4x": res["h4x"] | {"n_disagree": 181}},
                   {"registered": res["registered"] | {"rr": float("nan")}},
                   {"registered": res["registered"] | {"ci_hi": None}}):
        with pytest.raises(hs.CheckFailed):
            hs.check(res | change, reg)


# ------------------------------------------------------------------ the gated command
def test_run_needs_the_filing_record(tmp_path, monkeypatch, standard):
    drv = a7.load_driver("h4_signals")
    closed = open_root(tmp_path, monkeypatch, standard, "closed", filed=False)
    before = a7.read_registry(closed)
    with pytest.raises(gate.Refused) as e:
        drv.main(["run"], root=closed)
    assert e.value.gate == "filed"
    assert a7.read_registry(closed) == before and set(before) == {"h4.rr_mh", "h4.rr_ci"}
    assert not (closed / drv.OUT).exists()


def test_run_is_refused_when_the_pinned_code_changed_or_the_frame_is_missing(tmp_path, monkeypatch, standard):
    drv = a7.load_driver("h4_signals")
    root = open_root(tmp_path, monkeypatch, standard, "changed")
    for rel in gate.module_files("h4_signals")[:2] + (gate.GATE,):
        p = root / rel
        kept = p.read_bytes()
        p.write_bytes(kept + b"\n# changed after filing\n")
        with pytest.raises(gate.Refused) as e:
            drv.main(["run"], root=root)
        assert e.value.gate == "hashes", rel
        p.write_bytes(kept)
    (root / gate.HASH_LIST).unlink()
    with pytest.raises(gate.Refused) as e:
        drv.main(["run"], root=root)
    assert e.value.gate == "hashes"
    r = registered(standard)
    empty = a7.make_root(tmp_path / "no_frame", modules=["h4_signals"],
                         registry=entries(r["rr"], r["ci_lo"], r["ci_hi"]))
    a7.temp_registry(monkeypatch, empty)
    with pytest.raises(gate.Refused) as e:
        drv.main(["run"], root=empty)
    assert e.value.gate == "frame"
    for r_ in (root, empty):
        assert not (r_ / drv.OUT).exists() and set(a7.read_registry(r_)) == {"h4.rr_mh", "h4.rr_ci"}


def test_run_writes_the_row_and_the_keys(tmp_path, monkeypatch, capsys, standard):
    f = standard.copy()
    f.loc[served(f, [41, 47], models=["qwen3_8b"], languages=["vi"]), "s1_input_missing"] = 1.0
    f.loc[served(f, [50], languages=["en"]), "s2_input_missing"] = 1.0
    drv = a7.load_driver("h4_signals")
    root = open_root(tmp_path, monkeypatch, f)
    assert drv.main(["run"], root=root) == 0
    doc = json.loads((root / drv.OUT).read_text(encoding="utf-8"))
    assert drv.OUT == "results/tables/h4_signals.json"
    # the gate block, the registered resamples and seed
    assert doc["gate"]["callers"] == ["h4_signals"] and doc["gate"]["addendum_7"]["url"] == a7.URL
    assert set(gate.module_files("h4_signals")[:2]) | {gate.GATE} == set(doc["gate"]["code"])
    for block in ("registered", "h4x"):
        assert (doc[block]["n_boot"], doc[block]["seed"]) == (10_000, 20261001)
        assert (doc[block]["cluster_by"], doc[block]["method"], doc[block]["n_clusters"]) == ("guideline",
                                                                                              "conservative", 22)
    # known by construction
    assert doc["h4x"]["rr"] == pytest.approx(3.0, abs=1e-12)
    assert doc["registered"]["rr"] == pytest.approx(2.5, abs=1e-12)
    assert (doc["h4x"]["n_disagree"], doc["h4x"]["n_agree"], doc["h4x"]["n_responses"]) == (180, 180, 360)
    assert doc["moves"]["disagree_to_agree"] == 60 and doc["missing_inputs"] == {
        "s1": {"answers": 2, "served": 2}, "s2": {"answers": 3, "served": 3}}
    # the command is the functions with the registered number of resamples
    want = hs.analyse(f)
    assert same(doc["h4x"], want["h4x"]) and same(doc["registered"], want["registered"])
    assert same(doc["registered"], hs.without_p(registered(f)))
    assert doc["check"]["passed"] is True and doc["check"]["recomputed"]["rr"] == pytest.approx(2.5)
    assert doc["verdict"] == hs.verdict(doc["h4x"]["ci_lo"], doc["h4x"]["ci_hi"])
    assert doc["sentence"] == hs.SENTENCES[doc["verdict"]] and doc["clause"] == hs.CLAUSES[doc["verdict"]]
    assert doc["label"] == "exploratory, post hoc" and doc["table"]["rows"][0]["interval_rule"] == hs.INTERVAL_RULE
    raw = (root / drv.OUT).read_bytes()
    assert b"p_one_sided" not in raw and b"confirmed_unadjusted" not in raw and b"\r" not in raw
    # the keys
    reg = a7.read_registry(root)
    assert set(reg) == set(hs.KEYS) | {"h4.rr_mh", "h4.rr_ci"}
    assert {reg[k]["source"] for k in hs.KEYS} == {"scripts/analysis/h4_signals.py"}
    for k, (value, display, note) in hs.keys(want).items():
        assert (reg[k]["value"], reg[k]["display"], reg[k]["note"]) == (cf._py(value), display, note), k
        assert doc["keys"][k] == [cf._py(value), display, note]
    assert reg["h4x.rr_mh"]["display"] == "3,00" and reg["h4x.n_moved"]["value"] == 60
    assert reg["h4x.n_s1_input_missing"]["value"] == 2 and reg["h4x.n_s2_input_missing"]["value"] == 3
    assert reg["h4x.sentence_text"]["display"] == hs.SENTENCES[doc["verdict"]][:-1] + " (exploratory, post hoc)."
    assert reg["h4x.clause_text"]["display"] == hs.CLAUSES[doc["verdict"]][:-1] + " (exploratory, post hoc)."
    # the printed fields
    out = capsys.readouterr().out
    assert "khi bỏ s3: 60 câu của ước lượng" in out and "disagree" in out and "agree" in out
    assert "s1: 2 câu của ước lượng, 2 trong mọi câu phục vụ" in out
    assert "s2: 3 câu của ước lượng, 3 trong mọi câu phục vụ" in out
    assert "KHÁM PHÁ, hậu nghiệm: exploratory, post hoc" in out and hs.INTERVAL_RULE in out
    assert hs.running_text(doc["sentence"]) in out and hs.running_text(doc["clause"]) in out
    assert "p_one_sided" not in out and not re.search(r"\bP\s*[=<]", out)
    # a second run gives the same file and the same keys
    assert drv.main(["run"], root=root) == 0
    assert (root / drv.OUT).read_bytes() == raw and a7.read_registry(root) == reg


def test_run_asserts_the_registered_h4_before_it_writes(tmp_path, monkeypatch, standard):
    drv = a7.load_driver("h4_signals")
    r = registered(standard)
    good = entries(r["rr"], r["ci_lo"], r["ci_hi"])
    # the numbers the addendum prints are checked: a synthetic frame does not show them
    root = open_root(tmp_path, monkeypatch, standard, "printed", patch=False)
    assert hs.PRINTED == {"rr": 3.98, "ci_lo": 2.57, "ci_hi": 7.28}
    with pytest.raises(hs.CheckFailed):
        drv.main(["run"], root=root)
    assert not (root / drv.OUT).exists() and a7.read_registry(root) == good
    # the registry keys of the registered H4 are checked
    cases = {"none": {}, "far": entries(r["rr"] + 0.002, r["ci_lo"], r["ci_hi"]),
             "source": entries(r["rr"], r["ci_lo"], r["ci_hi"], source="scripts/analysis/other.py")}
    for name, reg in cases.items():
        root = open_root(tmp_path, monkeypatch, standard, name, reg=reg)
        with pytest.raises(hs.CheckFailed):
            drv.main(["run"], root=root)
        assert not (root / drv.OUT).exists() and a7.read_registry(root) == reg, name
    # a registered group that is not the three signals
    f = standard.copy()
    f.loc[served(f, [0], models=["qwen3_8b"], languages=["vi"]), "group_signal"] = "agree"
    three = hs.risk_ratio(f, citation_check=True)
    monkeypatch.setattr(hs, "PRINTED", printed(three))
    reg = entries(three["rr"], three["ci_lo"], three["ci_hi"])
    root = a7.make_root(tmp_path / "group", modules=["h4_signals"], main=f, registry=reg)
    a7.temp_registry(monkeypatch, root)
    with pytest.raises(hs.CheckFailed):
        drv.main(["run"], root=root)
    assert not (root / drv.OUT).exists() and a7.read_registry(root) == reg


def test_the_command_offers_no_option(tmp_path, monkeypatch, standard, capsys):
    drv = a7.load_driver("h4_signals")
    root = open_root(tmp_path, monkeypatch, standard, "options", filed=False)
    for argv in (["run", "--n-boot", "10"], ["run", "--seed", "1"], ["run", "--no-gate"], ["run", "--out", "x.json"],
                 ["run", "--dry-run"], ["main"], []):
        with pytest.raises(SystemExit) as e:
            drv.main(argv, root=root)
        assert e.value.code == 2, argv
    capsys.readouterr()
    assert not (root / drv.OUT).exists()


# ------------------------------------------------------------------ the source: gate first, no other door
def _function(tree: ast.AST, name: str) -> ast.FunctionDef:
    return next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)


def test_the_gate_is_the_first_line_and_the_only_door_to_frame_and_registry():
    src = DRIVER.read_text(encoding="utf-8")
    tree = ast.parse(src)
    cmd = _function(tree, "cmd_run")
    first = cmd.body[0]
    assert isinstance(first, ast.Assign) and ast.unparse(first) == "g = gate.require_filed(root)"
    inside = {id(n) for n in ast.walk(cmd)}
    seen = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = ast.unparse(node.func)
            if name in ("numbers.put", "gate.read_frame", "hs.analyse", "hs.check", "gate.require_filed"):
                seen.append(name)
                assert id(node) in inside, f"{name} outside the gated command"
                assert name == "gate.require_filed" or node.lineno > first.lineno
            assert not any(k.arg == "caller" for k in node.keywords)
    assert sorted(seen) == ["gate.read_frame", "gate.require_filed", "hs.analyse", "hs.check", "numbers.put"]
    order = [ast.unparse(n.func) for n in sorted((n for n in ast.walk(cmd) if isinstance(n, ast.Call)),
                                                 key=lambda n: (n.lineno, n.col_offset))]
    pos = {name: order.index(name) for name in seen}
    assert pos["gate.require_filed"] < pos["gate.read_frame"] < pos["hs.analyse"] < pos["hs.check"] < pos["numbers.put"]
    put = next(n for n in ast.walk(cmd) if isinstance(n, ast.Call) and ast.unparse(n.func) == "numbers.put")
    assert {k.arg: ast.unparse(k.value) for k in put.keywords}["root"] == "g.root"
    assert "n_boot=cf.N_BOOT, seed=cf.BOOT_SEED" in src
    for word in ("read_parquet", "add_argument(", "environ", "data/runs/extension", "from vnsoc.numbers import"):
        assert word not in src, word
    assert 'hs.FRAME, columns=list(hs.COLUMNS)' in src


def test_the_module_reads_no_file_and_writes_no_key():
    src = MODULE.read_text(encoding="utf-8")
    tree = ast.parse(src)
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported |= {f"{node.module}.{a.name}" for a in node.names}
    assert imported == {"__future__.annotations", "math", "collections.abc.Iterable", "collections.abc.Mapping",
                        "numpy", "pandas", "vnsoc.analysis.build_frame", "vnsoc.analysis.confirmatory",
                        "vnsoc.analysis.results_main"}
    for word in ("read_parquet", "open(", "numbers.put", "Path(", "require_filed("):
        assert word not in src, word
    assert "AI agent" in src and "no person has checked" in src
    for path in (MODULE, DRIVER):
        assert b"\r" not in path.read_bytes()
    assert math.isfinite(hs.TOLERANCE)
