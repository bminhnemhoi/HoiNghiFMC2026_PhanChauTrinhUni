"""Companion of the extension analysis (D108 parts D and G; gate Addendum 7): vnsoc.analysis.extension_companion and
scripts/analysis/extension_companion.py. Written by an AI agent and revised by an AI agent after a review by two AI
agents (review/method_upgrade_2026-12-23/extension_companion_verify.md); no person has checked these tests.

Synthetic outcome frames only (the generator of tests/test_extension.py, which is hash-registered and not edited).
No model output is read; every driver test works in a throw-away root, never in the real prereg/ or results/."""
import argparse
import copy
import functools
import hashlib
import importlib.util
import io
import json
import re
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from vnsoc import numbers
from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import extension as ax
from vnsoc.analysis import extension_companion as ac
from vnsoc.run import engine, filing, filing7

ROOT = Path(__file__).resolve().parents[1]
NB = 200
URL = "https://osf.io/abcde/files/osfstorage/0123456789abcdef"
TIME6 = "2026-12-16T08:09:13+00:00"                      # deposit of Addendum 6 in the throw-away roots
TIME = "2026-12-20T08:09:13+00:00"                       # deposit of Addendum 7: after Addendum 6, before these tests
GEN = "2026-12-22T10:00:00+07:00"                        # the registered driver wrote its keys after that deposit
A7 = "2026-12-25_addendum_7_companion.md"
DEV = {"a1": "A", "a2": "A", "a3": "A", "b1": "B", "b2": "B", "b3": "B", "c": "C"}
D = {"core": list(DEV), "all": list(DEV) + ["med"], "developer": DEV | {"med": "B"}, "pairs": {"med": "b1"},
     "ladders": {"a": {"a1": 4.0, "a2": 8.0, "a3": 32.0}, "b": {"b1": 4.0, "b2": 12.0, "b3": 27.0}},
     "margin": 0.10, "alpha": 0.025}
A1VI = "condition == 'A1' and language == 'vi'"
N_KEYS = 42                                             # 8 of part D (two families) and 34 of part G


def _synthetic(seed=0, n=240, foreign=0.15, decoy=0.05, gain=0.0, pull=0.0, slope=0.0):
    rng = np.random.default_rng(seed)
    size = {m: x for lad in D["ladders"].values() for m, x in lad.items()}
    out = []
    for m in D["all"]:
        f = foreign + slope * np.log2(size.get(m, 8.0) / 10.0)
        for cond, lang in (("A0", "vi"), ("A1", "vi"), ("MD", "vi"), ("PC", "vi"), ("A1", "en")):
            u = rng.random(n)
            p_moh = 0.3 + (gain if cond in ("A1", "MD") else 0.0)
            p_for = f + (pull if cond == "PC" else 0.0)
            moh, fo = u < p_moh, (u >= p_moh) & (u < p_moh + p_for)
            de = (u >= p_moh + p_for) & (u < p_moh + p_for + decoy)
            out.append(pd.DataFrame({
                "model": m, "atom_id": [f"x{i}" for i in range(n)], "condition": cond, "language": lang,
                "conflict_family": [f"f{i // 2}" for i in range(n)], "graded": True, "truncated": False,
                "moh": moh.astype(float), "foreign": fo.astype(float), "foreign_s": fo.astype(float),
                "decoy_k": de.astype(float), "decoy_ks": de.astype(float), "net_s": fo.astype(float) - de,
                "k_foreign": 1.0,
                "wrong": (~moh).astype(float), "abstain": 0.0, "cued": fo.astype(float)}))
    return pd.concat(out, ignore_index=True)


def _load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem + "_" + hashlib.sha256(str(path).encode()).hexdigest()[:8],
                                                  path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@functools.lru_cache(maxsize=1)
def _driver():
    return _load(ROOT / "scripts" / "analysis" / "extension_companion.py")


def _as_written(out: dict) -> str:
    """The text of summary.json exactly as the registered driver writes it."""
    return json.dumps(out, ensure_ascii=False, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))


def _summary(C, S, G=None) -> dict:
    out = {"addendum": {}, "rerun": None, "confirmatory": C, "secondary": S}
    if G is not None:
        out["confirmatory_g135"] = G
    return json.loads(_as_written(out))


def _run(d):
    """(confirmatory, secondary) of the registered code, read back from JSON as the companion reads them."""
    s = _summary(ax.confirmatory(d, D, n_boot=NB), ax.secondary(d, D, n_boot=NB))
    return s["confirmatory"], s["secondary"]


def _e4(C, supported: bool):
    """The same block with the stored E4 decision set: the companion reads the decision, it never derives it."""
    C = copy.deepcopy(C)
    C["holm"]["E4"]["reject"] = supported
    return C


def _view(d, C, S):
    fam = ac.per_family_slopes(d, D)
    shares = ac.share_check(fam, S)
    return fam, shares, ac.family_display(fam, C, shares)


@pytest.fixture(scope="module")
def syn():
    d = _synthetic(foreign=0.2, decoy=0.03, gain=0.02, pull=0.2, slope=0.06)
    C, S = _run(d)
    return d, _e4(C, True), S


@pytest.fixture(scope="module")
def syn_missing(syn):
    d = syn[0][syn[0]["model"] != "a2"]                  # family 'a' is incomplete
    return (d, *_run(d))


@pytest.fixture(scope="module")
def syn_undefined(syn):
    d = syn[0].copy()                                    # model b2 has no non-concordant answer: slope of 'b' undefined
    d.loc[d["model"].eq("b2") & d["condition"].eq("A1") & d["language"].eq("vi"), ["wrong", "net_s"]] = 0.0
    return (d, *_run(d))


def _other(kind: str = "full") -> pd.DataFrame:
    """Another data set of the same shape (other seed), with the same manipulation as the named fixture."""
    d = _synthetic(seed=5, foreign=0.2, decoy=0.03, gain=0.02, pull=0.2, slope=0.06)
    if kind == "missing":
        d = d[d["model"] != "a2"]
    if kind == "undefined":
        d.loc[d["model"].eq("b2") & d["condition"].eq("A1") & d["language"].eq("vi"), ["wrong", "net_s"]] = 0.0
    return d


# ------------------------------------------------------------------ D108 part D: one slope per family
def test_family_slopes_average_to_the_registered_e4(syn):
    d, C, S = syn
    fam = ac.per_family_slopes(d, D)
    assert list(fam) == list(D["ladders"]) and all(r["estimate"] is not None for r in fam.values())
    assert np.mean([r["estimate"] for r in fam.values()]) == pytest.approx(C["E4"]["estimate"], abs=1e-12)
    c = ax.cell(d, "A1", "vi", D["core"])
    for name, r in fam.items():
        lad = D["ladders"][name]
        share = {m: c.loc[c.model == m, "net_s"].sum() / c.loc[c.model == m, "wrong"].sum() for m in lad}
        want = np.polyfit(np.log2(list(lad.values())), [share[m] for m in lad], 1)[0]
        assert r["estimate"] == pytest.approx(want, abs=1e-12)
        assert r["n_models"] == 3 and r["models"] == sorted(lad, key=lad.get)
        assert r["shares"] == pytest.approx(share, abs=1e-12)
        assert r["shares"] == pytest.approx({m: C["E4"]["shares"][m] for m in lad}, abs=1e-12)
        assert r["n_wrong"] == {m: C["E4"]["n_wrong"][m] for m in lad}
    chk = ac.consistency(d, D, fam, C, S)
    assert chk["ok"] and chk["problems"] == [] and chk["abs_diff"] <= 1e-12 and chk["max_share_diff"] <= 1e-12
    assert chk["max_cell_diff"] <= 1e-12 and chk["models_in_frame"] == D["all"]


def test_same_cell_and_formula_as_the_registered_call_without_resampling(syn, monkeypatch):
    d, _, _ = syn
    calls, real = [], ax.ladder_slope

    def spy(frame, ladders, **kw):
        calls.append((frame, {k: dict(v) for k, v in ladders.items()}, kw))
        return real(frame, ladders, **kw)

    monkeypatch.setattr(ax, "ladder_slope", spy)
    ax.confirmatory(d, D, n_boot=NB)
    cell, ladders, kw = calls[0]                         # the E4 call of the registered code
    assert ladders == D["ladders"] and kw == {"n_boot": NB, "seed": cf.BOOT_SEED}
    calls.clear()
    ac.per_family_slopes(d, D)
    assert [c[1] for c in calls] == [{k: v} for k, v in D["ladders"].items()]
    for frame, _, kw2 in calls:
        pd.testing.assert_frame_equal(frame, cell)       # the same cell
        assert kw2 == {"n_boot": 0}                      # registered num and den; no resampling, so no interval


def test_no_interval_and_no_p_value_for_a_family(syn, capsys):
    """Review (major): an interval was exported per family, against 'descriptive, no interval' of D108 part D."""
    d, C, S = syn
    fam, shares, view = _view(d, C, S)
    allowed = {"estimate", "n_models", "models", "params_b", "n_rows", "shares", "n_wrong", "reason", "missing"}
    for r in fam.values():
        assert set(r) <= allowed
    for r in view["families"].values():
        assert not {"lo", "hi", "ci", "p", "p_one_sided", "method", "supported", "reject"} & set(r)
    K = ac.keys(view, shares, ac.g135_table(_summary(C, S)))
    leaves = {k.rsplit(".", 1)[1] for k in K.rows if k.startswith("ext.e4.fam.")}
    assert leaves == {"status", "share_check", "est", "n_models"}
    assert not any("ext.e4.fam" in n and n.endswith((".ci", ".p")) for n in ac.KEY_NAMES)
    assert "no interval" in ac.per_family_slopes.__doc__ and "không khoảng" in ac.NOTE_D
    drv = _driver()
    with pytest.raises(SystemExit) as e:                 # the option that changed the exported interval is gone
        drv.main(["results", "--n-boot", "50"])
    assert e.value.code == 2 and "n-boot" in capsys.readouterr().err
    src = (ROOT / drv.SOURCE).read_text(encoding="utf-8")
    assert "n_boot" not in src and "seed" not in src


def test_incomplete_family_gives_none_and_nothing_is_shown(syn, syn_missing):
    d, C, S = syn
    d2, C2, S2 = syn_missing
    fam, shares, view = _view(d2, C2, S2)
    a, b = fam["a"], fam["b"]
    assert a["estimate"] is None and a["reason"] == "incomplete"
    assert a["missing"] == ["a2"] and a["n_models"] == 2 and a["models"] == ["a1", "a3"]
    assert b["estimate"] == pytest.approx(ac.per_family_slopes(d, D)["b"]["estimate"], abs=1e-12)   # in memory only
    assert C2["E4"]["computed"] is False
    assert ac.consistency(d2, D, fam, C2, S2)["ok"]
    assert "e4_state" in ac.consistency(d2, D, fam, C, S)["problems"]              # frame and summary disagree
    assert "e4_state" in ac.consistency(d, D, ac.per_family_slopes(d, D), C2, S2)["problems"]
    # review (major): the complete family was exported although the registered E4 was not computed
    assert not view["shown"] and view["reason"] == "e4_not_computed" and shares["state"] == "unknown"
    assert all(r["estimate"] is None and r["n_models"] is None for r in view["families"].values())
    assert view["families"]["a"]["reason"] == "incomplete" and view["families"]["b"]["reason"] == "e4_not_computed"
    K = ac.keys(view, shares, ac.g135_table(_summary(C2, S2))).rows
    assert K["ext.e4.fam.status"][:2] == ("e4_not_computed", "not shown")
    assert K["ext.e4.fam.a.status"][:2] == ("incomplete", "not shown")
    assert K["ext.e4.fam.b.est"][:2] == (None, "—") and K["ext.e4.fam.b.n_models"][:2] == (None, "—")
    w = ac.family_wording(view)
    assert w == w | {"applies": False, "rising": [], "at_or_below_zero": [], "sentence": "none", "text": None}


def test_family_without_a_non_concordant_answer_is_undefined(syn_undefined):
    d, C, S = syn_undefined
    fam, shares, view = _view(d, _e4(C, True), S)        # even a stored 'supported' shows nothing here
    assert fam["b"]["estimate"] is None and fam["b"]["reason"] == "undefined" and fam["b"]["shares"]["b2"] is None
    assert fam["a"]["estimate"] is not None
    assert not np.isfinite(C["E4"]["estimate"]) and ac.consistency(d, D, fam, C, S)["ok"]
    assert not view["shown"] and view["reason"] == "e4_undefined"
    assert view["families"]["a"]["estimate"] is None and view["families"]["b"]["reason"] == "undefined"
    assert shares["state"] == "unknown"                  # review: an undefined share is not a difference


def test_family_without_a_graded_answer_in_the_cell_is_undefined(syn):
    """Review: the one-family call raised KeyError 'net_s' where the registered call returns an undefined E4."""
    d = syn[0]
    d2 = d[~(d["model"].isin(["a1", "a2", "a3"]) & d["condition"].eq("A1") & d["language"].eq("vi"))]
    C2, S2 = _run(d2)
    assert C2["E4"].get("computed") is not False and not np.isfinite(C2["E4"]["estimate"])
    fam = ac.per_family_slopes(d2, D)
    assert fam["a"]["estimate"] is None and fam["a"]["reason"] == "undefined" and fam["a"]["n_rows"] == 0
    assert fam["a"]["shares"] == {"a1": None, "a2": None, "a3": None} and fam["b"]["estimate"] is not None
    assert ac.consistency(d2, D, fam, C2, S2)["ok"]
    _, _, view = _view(d2, C2, S2)
    assert view["reason"] == "e4_undefined" and not view["shown"]


def test_consistency_catches_another_frame(syn):
    d, C, S = syn
    r = ac.consistency(_other(), D, ac.per_family_slopes(_other(), D), C, S)
    assert not r["ok"] and r["abs_diff"] > 1e-9 and r["max_share_diff"] > 1e-9 and r["max_cell_diff"] > 1e-9
    assert {"cells", "shares", "estimate"} <= set(r["problems"])


def test_consistency_compares_numbers_in_every_branch(syn, syn_missing, syn_undefined):
    """Review (major): with E4 not computed, or with an undefined slope, 'ok' was True without any comparison, so a
    frame of another data set passed."""
    for kind, (d, C, S) in (("missing", syn_missing), ("undefined", syn_undefined)):
        assert ac.consistency(d, D, ac.per_family_slopes(d, D), C, S)["ok"]
        o = _other(kind)
        r = ac.consistency(o, D, ac.per_family_slopes(o, D), C, S)
        assert not r["ok"] and "cells" in r["problems"] and r["max_cell_diff"] > 1e-9, kind
    d, C, S = syn_undefined                              # stored shares are compared although the slope is undefined
    o = _other("undefined")
    assert "shares" in ac.consistency(o, D, ac.per_family_slopes(o, D), C, S)["problems"]
    d, C, S = syn
    fam = ac.per_family_slopes(d, D)
    assert {"no_secondary", "models"} <= set(ac.consistency(d, D, fam, C, {})["problems"])   # nothing to tie it to
    one = d.query(A1VI + " and model == 'c'").index[0]
    d2 = d.copy()
    d2.loc[one, "graded"] = False                        # one answer loses its label: counts differ
    assert "cells" in ac.consistency(d2, D, ac.per_family_slopes(d2, D), C, S)["problems"]
    d3 = d[d["model"] != "med"]                          # a model outside E1-E4 is missing from the frame
    assert ac.consistency(d3, D, ac.per_family_slopes(d3, D), C, S)["problems"] == ["models"]
    d4 = d[d["model"] != "c"]                            # a core model outside the families is missing
    assert {"models", "core_models"} <= set(ac.consistency(d4, D, ac.per_family_slopes(d4, D), C, S)["problems"])
    C5 = copy.deepcopy(C)
    C5["E4"]["n_wrong"]["a1"] += 1
    assert ac.consistency(d, D, fam, C5, S)["problems"] == ["n_wrong"]


def test_share_check_has_three_states(syn, syn_missing, syn_undefined):
    """Review: 'unknown' was reported as a difference; the second reading produced a second slope."""
    d, C, S = syn
    fam = ac.per_family_slopes(d, D)
    r = ac.share_check(fam, S)                           # decoy matches only on non-concordant answers: the same share
    assert r["state"] == "equal" and r["max_abs_diff"] <= 1e-12 and set(r["per_model"]) == set(DEV) - {"c"}
    d2 = d.copy()
    hit = d2.index[d2["model"].eq("a1") & d2["condition"].eq("A1") & d2["language"].eq("vi") & d2["wrong"].eq(0)][:10]
    d2.loc[hit, "decoy_ks"] = 1.0                        # the decoy named beside the MoH value: not a 'wrong' answer
    d2.loc[hit, "net_s"] = d2.loc[hit, "foreign_s"] - 1.0
    r2 = ac.share_check(ac.per_family_slopes(d2, D), S)
    n_wrong = d.loc[d["model"].eq("a1") & d["condition"].eq("A1") & d["language"].eq("vi"), "wrong"].sum()
    assert r2["state"] == "differs" and r2["max_abs_diff"] == pytest.approx(10 / n_wrong)
    assert r2["per_model"]["a1"]["abs_diff"] == pytest.approx(10 / n_wrong)
    assert r2["per_model"]["a2"]["abs_diff"] <= 1e-12
    assert "per_family" not in r and "per_family" not in r2      # no slope under the other reading: no second number
    du, _, Su = syn_undefined
    ru = ac.share_check(ac.per_family_slopes(du, D), Su)
    assert ru["state"] == "unknown" and ru["max_abs_diff"] <= 1e-12 and ru["per_model"]["b2"]["abs_diff"] is None
    dm, _, Sm = syn_missing
    assert ac.share_check(ac.per_family_slopes(dm, D), Sm)["state"] == "unknown"
    assert ac.share_check(fam, {})["state"] == "unknown"


def test_family_slopes_are_shown_only_after_a_supported_e4(syn):
    """Review (major): family slopes were written whatever E4 showed, a route to a one-family claim after a failed
    E4 (D108 part D is about a supported E4; part A forbids describing a direction as a finding)."""
    d, C, S = syn
    fam, shares, view = _view(d, C, S)
    assert view["shown"] and view["reason"] == "shown" and view["e4_supported"] is True
    for name, r in view["families"].items():
        assert r["shown"] and r["estimate"] == fam[name]["estimate"] and r["n_models"] == 3
        assert r["printed"] == round(r["estimate"], 3) and r["shares"] == fam[name]["shares"]
    _, _, off = _view(d, _e4(C, False), S)
    assert not off["shown"] and off["reason"] == "e4_not_supported" and off["e4_supported"] is False
    for r in off["families"].values():
        assert r["estimate"] is None and r["printed"] is None and r["n_models"] is None and "shares" not in r
        assert not r["shown"] and r["reason"] == "e4_not_supported" and r["models"]
    w = ac.family_wording(off)
    assert not w["applies"] and w["rising"] == [] and w["at_or_below_zero"] == [] and w["sentence"] == "none"
    K = ac.keys(off, shares, ac.g135_table(_summary(C, S))).rows
    assert K["ext.e4.fam.status"][:2] == ("e4_not_supported", "not shown")
    assert all(K[f"ext.e4.fam.{f}.{leaf}"][:2] == (None, "—") for f in "ab" for leaf in ("est", "n_models"))
    for bad in (None, "true", 1, "no"):                  # the decision is read as a JSON boolean, never coerced
        with pytest.raises(ValueError, match="true/false"):
            ac.family_display(fam, _e4(C, bad), shares)
    # the two readings of the share differ: nothing is shown until the author has fixed which one governs
    differs = shares | {"state": "differs"}
    held = ac.family_display(fam, C, differs)
    assert not held["shown"] and held["reason"] == "shares_differ"
    assert all(r["estimate"] is None for r in held["families"].values())
    K = ac.keys(held, differs, ac.g135_table(_summary(C, S))).rows
    assert K["ext.e4.fam.share_check"][0] == "differs" and K["ext.e4.fam.a.est"][1] == "—"
    assert ac.family_display(fam, C, shares | {"state": "unknown"})["reason"] == "shares_unknown"


def _shown(a: float, b: float) -> dict:
    row = {"shown": True, "reason": "shown"}
    return {"shown": True, "reason": "shown", "families": {
        "a": row | {"estimate": a, "printed": ac.printed(a)}, "b": row | {"estimate": b, "printed": ac.printed(b)}}}


def test_family_wording_follows_the_printed_slope():
    w = ac.family_wording(_shown(0.04, -0.01))
    assert w["sentence"] == "rise_from_one_family" and w["rising"] == ["a"] and w["at_or_below_zero"] == ["b"]
    assert w["text"] == ac.D_SENTENCE and w["applies"] and w["sign_of"] == "printed slope"
    assert ac.family_wording(_shown(0.04, 0.01)) == w | {
        "rising": ["a", "b"], "at_or_below_zero": [], "sentence": "none", "text": None}
    assert ac.family_wording(_shown(0.04, 0.0))["at_or_below_zero"] == ["b"]
    # review: +0.0004 and -0.0004 both print as 0,000 but got different text; the printed value now decides
    from vnsoc.analysis.results_main import vnum

    assert vnum(0.0004) == vnum(-0.0004) == "0,000" and ac.printed(0.0004) == 0 and ac.printed(-0.0004) == 0
    up, down = ac.family_wording(_shown(0.04, 0.0004)), ac.family_wording(_shown(0.04, -0.0004))
    assert up == down and up["sentence"] == "rise_from_one_family" and up["at_or_below_zero"] == ["b"]
    assert ac.family_wording(_shown(0.04, 0.0006))["sentence"] == "none"           # prints as 0,001
    assert ac.family_wording(_shown(0.04, -0.0006))["sentence"] == "rise_from_one_family"
    both = ac.family_wording(_shown(0.0004, 0.0003))     # part D has no sentence for this: none is made up
    assert both["sentence"] == "no_fixed_sentence" and both["text"] is None and both["rising"] == []
    three = _shown(0.04, -0.01)
    three["families"]["z"] = three["families"]["a"]
    with pytest.raises(ValueError, match="hai họ"):      # the fixed sentence says 'the two model families'
        ac.family_wording(three)
    off = ac.family_wording({"shown": False, "reason": "e4_not_supported", "families": three["families"]})
    assert not off["applies"] and off["rising"] == [] and off["sentence"] == "none"


# ------------------------------------------------------------------ D108 part G: the earlier grader
def _flipped(C, *hyps):
    G = copy.deepcopy(C)
    for k in hyps:
        if k == "E1":
            G["E1"]["supported"] = not C["E1"]["supported"]
        else:
            G["holm"][k]["reject"] = not C["holm"][k]["reject"]
    return G


def test_g135_table_copies_the_stored_decisions_and_flags_a_difference(syn):
    _, C, S = syn
    for G in (_flipped(C, "E1", "E3"), _flipped(C), _flipped(C, "E2", "E4")):
        s = _summary(C, S, G)
        g = ac.g135_table(s)
        assert g["state"] == "computed" and [r["hypothesis"] for r in g["rows"]] == ["E1", "E2", "E3", "E4"]
        for r in g["rows"]:
            k = r["hypothesis"]
            for name, B in (("g140", s["confirmatory"]), ("g135", s["confirmatory_g135"])):
                x = r[name]
                want = B["E1"]["supported"] if k == "E1" else B["holm"][k]["reject"]     # as the registered keys_from
                assert x["supported"] is want and x["computed"]
                assert (x["estimate"], x["lo"], x["hi"], x["p"]) == tuple(B[k][f] for f in
                                                                         ("estimate", "lo", "hi", "p_one_sided"))
                assert x["p_holm"] == (None if k == "E1" else B["holm"][k]["p_holm"])
            assert r["differs"] is (r["g140"]["supported"] != r["g135"]["supported"])
    t = ac.g135_table(_summary(C, S, _flipped(C, "E1", "E3")))["rows"]
    assert [r["hypothesis"] for r in t if r["differs"]] == ["E1", "E3"]
    assert not any(r["differs"] for r in ac.g135_table(_summary(C, S, _flipped(C)))["rows"])
    assert t[1]["g135"]["gain"] == C["E2"]["gain"] and "gain" not in t[0]["g135"]


def test_g135_decision_is_read_not_derived(syn):
    """An interval above zero with a stored 'not supported' stays 'not supported' (D108 part A): no rule of its own."""
    _, C, S = syn
    G = copy.deepcopy(C)
    G["E1"] |= {"lo": 0.05, "hi": 0.20, "p_one_sided": 0.0001, "supported": False}
    G["E2"] |= {"lo": 0.05, "hi": 0.20, "p_one_sided": 0.0001}
    G["holm"]["E2"] |= {"p_holm": 0.9, "reject": False}
    G["E3"] |= {"lo": -0.20, "hi": -0.05, "p_one_sided": 0.99}
    G["holm"]["E3"] |= {"p_holm": 0.99, "reject": True}
    t = {r["hypothesis"]: r["g135"] for r in ac.g135_table(_summary(C, S, G))["rows"]}
    assert t["E1"]["supported"] is False and t["E2"]["supported"] is False and t["E3"]["supported"] is True


@pytest.mark.parametrize("bad", [None, "false", "no", 0, 1, "yes"])
def test_g135_decision_must_be_a_json_boolean(syn, bad):
    """Review: bool() turned a stored null into 'no' and the strings 'false' and 'no' into 'yes'."""
    _, C, S = syn
    for where in ("confirmatory", "confirmatory_g135"):
        for k in ("E1", "E3"):
            s = _summary(C, S, copy.deepcopy(C))
            if k == "E1":
                s[where]["E1"]["supported"] = bad
            else:
                s[where]["holm"]["E3"]["reject"] = bad
            with pytest.raises(ValueError, match="true/false"):
                ac.g135_table(s)


def test_g135_passes_on_other_models_or_answers_are_not_comparable(syn, syn_missing):
    """Review (major): the table copied a second pass computed on another model set, and a 'decision differs'
    sentence could come from the missing model instead of the grader."""
    d, C, S = syn
    for d2, n in ((d[d["model"] != "c"], 6), (syn_missing[0], 6)):        # a core model, then a ladder model, missing
        G = _run(d2)[0]
        assert G["core_models"] != C["core_models"]
        g = ac.g135_table(_summary(C, S, G))
        assert g["state"] == "not comparable" and g["rows"] is None
        assert g["coverage"]["g135"]["n_core"] == n and g["coverage"]["g140"]["n_core"] == 7
        w = ac.wording(g)
        assert w == {"rule": "D108.G", "sentence": "second_pass_not_comparable", "differs": [], "statements": []}
        _, shares, view = _view(d, C, S)
        K = ac.keys(view, shares, g).rows
        assert K["ext.g135.status"][0] == "not comparable" and K["ext.g135.n_core"][:2] == (n, str(n))
        assert K["ext.g135.e1.n"][0] == G["E1"]["n_rows"] and K["ext.g135.e1.n_missing"][0] == 0
        assert K["ext.g135.n_differ"][:2] == (None, "—")
        for e in ("e1", "e2", "e3", "e4"):
            assert K[f"ext.g135.{e}.status"][0] == "not shown"
            assert all(K[f"ext.g135.{e}.{leaf}"][:2] == (None, "—") for leaf in ("est", "ci", "p", "supported",
                                                                                 "differs"))
    drop = d.query(A1VI + " and model == 'c'").index[:4]                  # the same models, four answers fewer
    G = _run(d.drop(index=drop))[0]
    assert G["core_models"] == C["core_models"]
    g = ac.g135_table(_summary(C, S, G))
    assert g["state"] == "not comparable"
    assert g["coverage"]["g135"]["a1_vi_rows"] == g["coverage"]["g140"]["a1_vi_rows"] - 4
    # the same answers, four of them without a label under the earlier grader: comparable, and the count is exported
    d3 = d.copy()
    d3.loc[drop, "graded"] = False
    g = ac.g135_table(_summary(C, S, _run(d3)[0]))
    assert g["state"] == "computed" and g["coverage"]["g135"]["e1_n_missing"] == 4
    _, shares, view = _view(d, C, S)
    K = ac.keys(view, shares, g).rows
    assert K["ext.g135.e1.n_missing"][:2] == (4, "4") and K["ext.g135.e1.n"][0] == C["E1"]["n_rows"] - 4
    assert K["ext.g135.n_core"][:2] == (7, "7")


def test_g135_table_without_second_pass_and_with_e4_not_computed(syn, syn_missing):
    d, C, S = syn
    absent = ac.g135_table(_summary(C, S))
    assert absent == {"state": "not computed", "coverage": None, "rows": None}
    assert ac.g135_table(_summary(C, S) | {"confirmatory_g135": None})["state"] == "not computed"
    assert ac.wording(absent) == {"rule": "D108.G", "sentence": "second_pass_absent", "differs": [],
                                  "statements": []}
    _, shares, view = _view(d, C, S)
    K = ac.keys(view, shares, absent).rows
    assert K["ext.g135.status"][0] == "not computed" and K["ext.g135.n_core"][:2] == (None, "—")
    assert K["ext.g135.e2.gain_ci"][:2] == (None, "—") and K["ext.g135.e1.status"][0] == "not shown"
    dm, Cm, Sm = syn_missing                                # both passes lack the same ladder model: comparable
    g = ac.g135_table(_summary(Cm, Sm, copy.deepcopy(Cm)))
    e4 = g["rows"][3]["g135"]
    assert g["state"] == "computed" and e4["computed"] is False and e4["estimate"] is None and e4["lo"] is None
    assert e4["supported"] is False and e4["p"] == 1.0 and e4["reason"] and g["rows"][3]["differs"] is False
    _, shares, view = _view(dm, Cm, Sm)
    K = ac.keys(view, shares, g).rows
    assert K["ext.g135.e4.status"][0] == "not computed" and K["ext.g135.e4.supported"][0] == "no"
    assert K["ext.g135.e4.est"][:2] == (None, "—") and K["ext.g135.e4.p_holm"][:2] == (None, "—")
    assert K["ext.g135.e3.est"][0] is not None and K["ext.g135.e4.differs"][0] == "no"


def test_wording_of_part_g(syn):
    _, C, S = syn
    w = ac.wording(ac.g135_table(_summary(C, S, _flipped(C, "E1", "E3"))))
    assert w["sentence"] == "decision_differs" and w["differs"] == ["E1", "E3"]
    want = {k: "supported" if s else "not supported" for k, s in
            (("E1", not C["E1"]["supported"]), ("E3", not C["holm"]["E3"]["reject"]))}
    assert [(s["hypothesis"], s["decision"]) for s in w["statements"]] == list(want.items())
    assert w["statements"][1]["text"] == f"Under the earlier grader, E3 was {want['E3']}."
    assert all(s["defined"] for s in w["statements"])
    same = ac.wording(ac.g135_table(_summary(C, S, _flipped(C))))
    assert same == {"rule": "D108.G", "sentence": "no_decision_differs", "differs": [], "statements": []}
    G = _e4(C, False)                                     # E4 not finite under the earlier grader only
    G["E4"]["estimate"] = float("nan")
    w = ac.wording(ac.g135_table(_summary(C, S, G)))
    assert w["differs"] == ["E4"] and w["statements"][0]["decision"] == "not supported"
    assert w["statements"][0]["defined"] is False         # flagged: the author may want another sentence here


def test_fixed_sentences_are_those_of_the_wording_rules():
    p = ROOT / "manuscript" / "jamia" / "interpretation_rules_addendum6.md"
    if not p.exists():
        pytest.skip("cần tệp quy tắc diễn giải")
    rules = p.read_text(encoding="utf-8")
    assert ac.G_SENTENCE.format(hypothesis="[hypothesis]", decision="[supported | not supported]") in rules
    assert ac.D_SENTENCE in rules
    assert "(descriptive, no interval)" in rules          # the words of part D that the companion follows


# ------------------------------------------------------------------ registry keys
def _pattern(name: str) -> re.Pattern:
    return re.compile("^" + re.sub(r"<[a-z]+>", "[A-Za-z0-9_-]+", re.escape(name).replace(r"\<", "<").replace(
        r"\>", ">")) + "$")


def _cases(syn, syn_missing, syn_undefined) -> dict:
    """Every outcome the driver can meet: {name: (confirmatory, secondary, view, shares, part G)}."""
    d, C, S = syn
    out = {}
    for name, (dd, CC, SS, G) in {
            "shown, a decision differs": (d, C, S, _flipped(C, "E2")),
            "shown, no second pass": (d, C, S, None),
            "E4 not supported": (d, _e4(C, False), S, _flipped(C)),
            "second pass not comparable": (d, C, S, syn_missing[1]),
            "family incomplete": (*syn_missing, copy.deepcopy(syn_missing[1])),
            "slope undefined": (*syn_undefined, None)}.items():
        _, shares, view = _view(dd, CC, SS)
        out[name] = (CC, SS, view, shares, ac.g135_table(_summary(CC, SS, G)))
    return out


def test_key_names_are_the_same_whatever_the_result(syn, syn_missing, syn_undefined):
    """Review (major): the key set depended on the outcome, so a second run left the keys of the first beside its
    own (status 'not computed' beside an old estimate)."""
    cases = _cases(syn, syn_missing, syn_undefined)
    sets = {name: list(ac.keys(v, s, g).rows) for name, (_, _, v, s, g) in cases.items()}
    first = sets["shown, a decision differs"]
    assert all(names == first for names in sets.values()), {k: len(v) for k, v in sets.items()}
    want = ["ext.e4.fam.status", "ext.e4.fam.share_check"]
    want += [f"ext.e4.fam.{f}.{leaf}" for f in D["ladders"] for leaf in ("status", "est", "n_models")]
    want += ["ext.g135.status", "ext.g135.n_core", "ext.g135.n_differ", "ext.g135.e1.n", "ext.g135.e1.n_missing"]
    for e in ("e1", "e2", "e3", "e4"):
        leaves = ["status", "est", "ci", "p"] + ([] if e == "e1" else ["p_holm"])
        want += [f"ext.g135.{e}.{leaf}" for leaf in leaves + (["gain", "gain_ci"] if e == "e2" else [])
                 + ["supported", "differs"]]
    assert first == want and len(want) == N_KEYS
    pats = {n: _pattern(n) for n in ac.KEY_NAMES}
    assert all(any(p.match(k) for p in pats.values()) for k in want)
    assert all(any(p.match(k) for k in want) for p in pats.values())            # every listed name is produced
    assert all(n in ac.__doc__ for n in ac.KEY_NAMES)                           # and listed in the module docstring
    vals = {name: {k: v[1] for k, v in ac.keys(v_, s, g).rows.items()} for name, (_, _, v_, s, g) in cases.items()}
    assert vals["shown, a decision differs"]["ext.e4.fam.a.est"] != "—"
    for name in ("E4 not supported", "family incomplete", "slope undefined"):   # no value beside a 'not shown'
        assert vals[name]["ext.e4.fam.status"] == "not shown"
        assert {vals[name][f"ext.e4.fam.{f}.{leaf}"] for f in "ab" for leaf in ("est", "n_models")} == {"—"}, name
    for name in ("shown, no second pass", "second pass not comparable", "slope undefined"):
        assert vals[name]["ext.g135.status"] != "computed"
        assert {vals[name][k] for k in want if re.fullmatch(r"ext\.g135\.e\d\.(?!status|n$|n_missing$).*", k)} == {"—"}


def test_keys_do_not_collide_with_the_registered_driver(syn, syn_missing, syn_undefined):
    reg = _load(ROOT / "scripts" / "analysis" / "extension.py")                 # the registered driver, not edited
    for CC, SS, view, shares, g in _cases(syn, syn_missing, syn_undefined).values():
        registered = set(reg.keys_from(CC, SS).rows)
        K = ac.keys(view, shares, g)
        assert not registered & set(K.rows)
        assert all(k.startswith(ac.PREFIXES) for k in K.rows)
        assert not any(k.startswith(ac.PREFIXES) for k in registered)
        assert all(numbers.PH.fullmatch("{{" + k + "}}") for k in K.rows)        # usable as manuscript placeholders
        assert not any(".share." in k for k in K.rows)   # review: no second share key beside ext.m.<model>.a1_vi.*


def test_key_values_and_formats(syn):
    d, C, S = syn
    fam, shares, view = _view(d, C, S)
    g = ac.g135_table(_summary(C, S, _flipped(C, "E2")))
    K = ac.keys(view, shares, g).rows
    reg = _load(ROOT / "scripts" / "analysis" / "extension.py").keys_from(C, S).rows
    assert K["ext.g135.e1.est"][:2] == reg["ext.e1.est"][:2] and K["ext.g135.e1.ci"][:2] == reg["ext.e1.ci"][:2]
    assert K["ext.g135.e4.p"][:2] == reg["ext.e4.p"][:2] and K["ext.g135.e3.p_holm"][:2] == reg["ext.e3.p_holm"][:2]
    assert K["ext.g135.e2.gain_ci"][:2] == reg["ext.e2.gain_ci"][:2] and "ext.g135.e1.p_holm" not in K
    assert K["ext.g135.e3.supported"][:2] == reg["ext.e3.supported"][:2]
    assert K["ext.g135.e2.supported"][0] != reg["ext.e2.supported"][0] and K["ext.g135.e2.differs"][0] == "yes"
    assert K["ext.g135.e1.differs"][0] == "no" and K["ext.g135.n_differ"][:2] == (1, "1")
    assert K["ext.g135.n_core"][:2] == reg["ext.n_core"][:2] and K["ext.g135.e1.n"][:2] == reg["ext.e1.n"][:2]
    assert K["ext.g135.e1.n_missing"][:2] == reg["ext.e1.n_missing"][:2]
    assert K["ext.g135.status"][:2] == ("computed", "computed") and K["ext.g135.e4.status"][0] == "computed"
    a = fam["a"]
    assert K["ext.e4.fam.a.est"][0] == round(a["estimate"], 4) and K["ext.e4.fam.a.n_models"][:2] == (3, "3")
    assert "," in K["ext.e4.fam.a.est"][1] and len(K["ext.e4.fam.a.est"][1].split(",")[1]) == 3
    assert K["ext.e4.fam.status"][:2] == ("shown", "shown") and K["ext.e4.fam.share_check"][:2] == ("equal", "equal")
    assert all("KHÁM PHÁ" in v[2] for k, v in K.items() if k.startswith("ext.e4.fam."))
    assert not any(k.endswith((".p", ".p_holm", ".supported", ".ci")) for k in K if k.startswith("ext.e4.fam."))
    late = ac.keys(view, shares, g, "nộp SAU; ").rows
    assert all("nộp SAU; " in v[2] for v in late.values()) and {k: v[:2] for k, v in late.items()} == {
        k: v[:2] for k, v in K.items()}
    bad = copy.deepcopy(view)
    bad["families"]["a b"] = bad["families"].pop("a")
    with pytest.raises(ValueError):
        ac.keys(bad, shares, g)


# ------------------------------------------------------------------ the driver, in throw-away roots
def _a6(root: Path) -> None:
    d = root / "prereg" / "addenda"
    d.mkdir(parents=True, exist_ok=True)
    add = d / "2026-12-16_addendum_6_extension.md"
    add.write_text("văn bản Addendum 6", encoding="utf-8")
    rec = {"addendum": add.name, "sha256": filing.sha256(add), "url": "https://osf.io/abcde", "filed_at": TIME6}
    (d / filing.RECORD).write_text(json.dumps(rec), encoding="utf-8")


def _a7_text(root: Path, pin: str = "chưa có") -> Path:
    d = root / "prereg" / "addenda"
    d.mkdir(parents=True, exist_ok=True)
    p = d / A7
    p.write_text(f"văn bản Addendum 7\nSHA-256 của configs/addendum7.yaml: {pin}\n", encoding="utf-8")
    return p


def _copy_code(root: Path) -> None:
    """The pinned companion files and the registered extension files, copied to the same places in the root."""
    drv = _driver()
    for rel in (*drv.PINNED, *drv.REGISTERED):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, root / rel)


def _pin(root: Path, files=None) -> str:
    """configs/addendum7.yaml with the SHA-256 of the pinned files as they are in the root; returns its SHA-256."""
    files = _driver().PINNED if files is None else files
    p = root / "configs" / "addendum7.yaml"
    p.parent.mkdir(exist_ok=True)
    p.write_text("# danh sách băm của Addendum 7 (thư mục thử)\ncompanion:\n"
                 + "".join(f"  {rel}: {filing7.sha256(root / rel)}\n" for rel in files), encoding="utf-8")
    return filing7.sha256(p)


def _registered(root: Path, text: str | None = None) -> None:
    if text is None:
        text = "analysis:\n" + "".join(f'  {rel}: "{engine.file_sha256(root / rel)}"\n' for rel in _driver().REGISTERED)
    (root / "configs").mkdir(exist_ok=True)
    (root / "configs" / "registered_inputs.yaml").write_text(text, encoding="utf-8")


def _write_summary(root: Path, summary: dict) -> Path:
    p = root / "results" / "extension" / "summary.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(_as_written(summary), encoding="utf-8")
    return p


def _write_outcomes(root: Path, d: pd.DataFrame) -> None:
    p = root / "data" / "processed" / "analysis_extension" / "outcomes.parquet"
    p.parent.mkdir(parents=True, exist_ok=True)
    d.to_parquet(p)


def _write_registry(root: Path, C: dict, generated: str = GEN, source: str = "scripts/analysis/extension.py",
                    extra: dict | None = None) -> Path:
    """results/numbers.json as the registered driver leaves it (the two keys the companion looks for)."""
    sup = "yes" if C["E1"]["supported"] else "no"
    n = len(C["core_models"])
    reg = {"ext.n_core": {"value": n, "display": str(n), "source": source, "note": "", "generated": generated},
           "ext.e1.supported": {"value": sup, "display": sup, "source": source, "note": "", "generated": generated}}
    p = root / "results" / "numbers.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(reg | (extra or {})), encoding="utf-8")
    return p


def _full_root(root: Path, d, C, S, G=None, generated: str = GEN, rerun=None) -> Path:
    _a6(root)
    _copy_code(root)
    _a7_text(root, _pin(root))
    filing7.write_record(root, URL, TIME)
    _registered(root)
    _write_outcomes(root, d)
    _write_registry(root, C, generated)
    return _write_summary(root, {"addendum": {}, "rerun": rerun, "confirmatory": C, "secondary": S}
                          | ({"confirmatory_g135": G} if G is not None else {}))


@pytest.fixture
def put(monkeypatch):
    """numbers.put replaced by a recorder: the real results/numbers.json is never written."""
    calls = []
    monkeypatch.setattr(numbers, "put", lambda key, value, display, note="", root=None:
                        calls.append((key, value, display, note, root)))
    return calls


def _go(drv, root: Path, dry_run: bool = False) -> dict:
    return drv.results(argparse.Namespace(dry_run=dry_run), root=root, design=D)


def _gate(drv, root: Path, dry_run: bool = False) -> str:
    with pytest.raises(SystemExit) as e:
        _go(drv, root, dry_run)
    assert isinstance(e.value, drv.Refused) and str(e.value).startswith("TỪ CHỐI")
    return e.value.gate


def _outputs(root: Path) -> list[str]:
    return sorted(p.name for p in (root / "results" / "extension").iterdir())


def test_driver_refuses_in_the_fixed_order(tmp_path, syn, put, capsys):
    """Nothing is in place at first; each step removes one obstacle and the next refusal must be the next check."""
    drv = _driver()
    d, C, S = syn
    assert _gate(drv, tmp_path) == "addendum6"                              # 1. Addendum 6 record
    _write_outcomes(tmp_path, d)                                            # later inputs do not change the order
    assert _gate(drv, tmp_path) == "addendum6"
    _a6(tmp_path)
    assert _gate(drv, tmp_path) == "addendum7"                              # 2. Addendum 7 record
    _a7_text(tmp_path)
    assert _gate(drv, tmp_path) == "addendum7"                              # the text without a deposit record
    filing7.write_record(tmp_path, URL, TIME)
    assert _gate(drv, tmp_path) == "hashes"                                 # 3. the code pin: no hash list at all
    _copy_code(tmp_path)
    sha = _pin(tmp_path)
    assert _gate(drv, tmp_path) == "hashes"                                 # a list that the addendum does not name
    _a7_text(tmp_path, sha)
    assert _gate(drv, tmp_path) == "addendum7"                              # the text changed: the record is void
    filing7.write_record(tmp_path, URL, TIME, overwrite=True)
    assert _gate(drv, tmp_path) == "registered"                             # 4. registered inputs (no list at all)
    _registered(tmp_path, "analysis: {}\n")
    assert _gate(drv, tmp_path) == "registered"                             # a list without the extension code
    (tmp_path / "x.txt").write_text("đã sửa", encoding="utf-8")
    _registered(tmp_path)
    reg = tmp_path / "configs" / "registered_inputs.yaml"
    full = reg.read_text(encoding="utf-8")
    reg.write_text(full + '  x.txt: "' + "f" * 64 + '"\n', encoding="utf-8")
    assert _gate(drv, tmp_path) == "registered"                             # another registered input was changed
    reg.write_text(full, encoding="utf-8")
    (tmp_path / "data" / "processed" / "analysis_extension" / "outcomes.parquet").unlink()
    assert _gate(drv, tmp_path) == "summary"                                # 5. the registered analysis ran first
    assert _gate(drv, tmp_path, dry_run=True) == "summary"                  # a dry run is no way around it
    with pytest.raises(SystemExit, match="summary.json"):
        drv.main(["results", "--dry-run"], root=tmp_path, design=D)
    _write_summary(tmp_path, {"addendum": {}, "rerun": None, "confirmatory": C, "secondary": S})
    assert _gate(drv, tmp_path) == "registry"                               # 6. the keys of the registered driver
    _write_registry(tmp_path, C)
    assert _gate(drv, tmp_path) == "outcomes"                               # 7. the graded outcomes frame
    assert not put and _outputs(tmp_path) == ["summary.json"]
    _write_outcomes(tmp_path, d)
    (tmp_path / "prereg" / "addenda" / filing7.RECORD).unlink()
    assert _gate(drv, tmp_path) == "addendum7"                              # everything else ready, no deposit record
    filing7.write_record(tmp_path, URL, TIME)
    (tmp_path / "prereg" / "addenda" / filing.RECORD).unlink()
    assert _gate(drv, tmp_path) == "addendum6"
    assert not put and _outputs(tmp_path) == ["summary.json"]
    _a6(tmp_path)
    assert drv.main(["results"], root=tmp_path, design=D) == 0
    assert put and _outputs(tmp_path) == ["companion.json", "summary.json"]
    capsys.readouterr()


def test_driver_writes_the_companion_file_and_is_idempotent(tmp_path, syn, put, capsys):
    drv = _driver()
    d, C, S = syn
    summary = _full_root(tmp_path, d, C, S, _flipped(C, "E3"))
    out = tmp_path / "results" / "extension"
    dry = _go(drv, tmp_path, dry_run=True)
    assert not put and _outputs(tmp_path) == ["companion_dry_run.json", "summary.json"]
    assert "CHẠY THỬ" in capsys.readouterr().out
    res = _go(drv, tmp_path)
    text = (out / "companion.json").read_bytes()
    got = json.loads(text.decode("utf-8"), parse_constant=lambda c: pytest.fail(f"không phải JSON chuẩn: {c}"))
    assert got["addendum_7"] == filing7.require_filed(tmp_path) and got["addendum_7"]["url"] == URL
    assert got["summary_sha256"] == hashlib.sha256(summary.read_bytes()).hexdigest()
    assert got["dry_run"] is False and "n_boot" not in got and "seed" not in got
    assert got["driver"] == drv.SOURCE and got["e4_consistency"]["ok"] and got["e4_share_check"]["state"] == "equal"
    assert got["g135_wording"]["differs"] == ["E3"] and got["e4_wording"]["rule"] == "D108.D"
    assert got["g135"]["state"] == "computed" and got["e4_families"]["shown"] is True
    assert {k: v for k, v in dry.items() if k != "dry_run"} == {k: v for k, v in res.items() if k != "dry_run"}
    fam, shares, view = _view(d, C, S)
    assert got["e4_families"]["families"]["a"]["estimate"] == fam["a"]["estimate"]
    assert not any(k in r for r in got["e4_families"]["families"].values() for k in ("lo", "hi", "ci", "p"))
    want = ac.keys(view, shares, ac.g135_table(_summary(C, S, _flipped(C, "E3")))).rows
    assert [c[0] for c in put] == list(want) == list(got["keys"]) and len(want) == N_KEYS
    assert all(c[1:4] == want[c[0]] and c[4] == tmp_path for c in put)
    assert "ext.g135.n_differ = 1" in capsys.readouterr().out
    n = len(put)
    _go(drv, tmp_path)                                                       # again: the same file, the same keys
    assert (out / "companion.json").read_bytes() == text and put[n:] == put[:n]
    assert not (tmp_path / "data" / "runs").exists()                         # no raw model output is needed
    assert not list(out.glob("*.tmp"))
    capsys.readouterr()


def test_driver_records_the_code_it_ran_with(tmp_path, syn, put, capsys):
    drv = _driver()
    d, C, S = syn
    _full_root(tmp_path, d, C, S)
    got = _go(drv, tmp_path)
    assert set(got["code_sha256"]) == set(drv.PINNED) and len(drv.PINNED) == 4
    assert all(got["code_sha256"][rel] == filing7.sha256(ROOT / rel) for rel in drv.PINNED)   # the code under test
    assert got["addendum_7_hash_list"] == {"path": "configs/addendum7.yaml", "sha256": filing7.sha256(
        tmp_path / "configs" / "addendum7.yaml")}
    assert got["addendum_7_hash_list"]["sha256"] in (tmp_path / "prereg" / "addenda" / A7).read_text(encoding="utf-8")
    capsys.readouterr()


def test_driver_refuses_code_that_changed_after_the_deposit(tmp_path, syn, put, capsys):
    """Review (major): nothing fixed the companion code; after the deposit the module could be changed (a P value
    added, for example) and every gate would still pass."""
    drv = _driver()
    d, C, S = syn
    _full_root(tmp_path, d, C, S)
    _go(drv, tmp_path)
    put.clear()
    for rel in drv.PINNED:
        p = tmp_path / rel
        keep = p.read_bytes()
        p.write_bytes(keep + b"\n# changed after the deposit\n")
        assert _gate(drv, tmp_path) == "hashes" and _gate(drv, tmp_path, dry_run=True) == "hashes", rel
        p.write_bytes(keep)
    _go(drv, tmp_path)
    put.clear()
    lst = tmp_path / "configs" / "addendum7.yaml"
    keep = lst.read_bytes()
    lst.write_bytes(keep.replace(b"companion:", b"companion_files:"))        # the list itself was edited
    assert _gate(drv, tmp_path) == "hashes"
    lst.write_text("{ not yaml", encoding="utf-8")
    assert _gate(drv, tmp_path) == "hashes"
    lst.unlink()
    assert _gate(drv, tmp_path) == "hashes"
    for missing in drv.PINNED:                           # a valid list, named by the addendum, without one pinned file
        sha = _pin(tmp_path, [rel for rel in drv.PINNED if rel != missing])
        _a7_text(tmp_path, sha)
        filing7.write_record(tmp_path, URL, TIME, overwrite=True)
        with pytest.raises(SystemExit, match="không liệt kê") as e:
            _go(drv, tmp_path)
        assert e.value.gate == "hashes"
    assert not put
    capsys.readouterr()


def test_driver_needs_the_registered_extension_code_in_the_registered_list(tmp_path, syn, put):
    """Review: with an empty 'analysis' list the check of the registered inputs checked nothing and passed."""
    drv = _driver()
    d, C, S = syn
    _full_root(tmp_path, d, C, S)
    for text in ("analysis: {}\n", "runs: {}\n", "", "analysis: [\n"):
        _registered(tmp_path, text)
        assert _gate(drv, tmp_path) == "registered", text
    for missing in drv.REGISTERED:
        _registered(tmp_path, "analysis:\n" + "".join(f'  {rel}: "{engine.file_sha256(tmp_path / rel)}"\n'
                                                      for rel in drv.REGISTERED if rel != missing))
        assert _gate(drv, tmp_path) == "registered", missing
    _registered(tmp_path)
    (tmp_path / "configs" / "extension.yaml").write_bytes(b"alpha_one_sided: 0.05\n")      # a registered constant
    assert _gate(drv, tmp_path) == "registered" and not put


def test_driver_needs_the_keys_of_the_registered_driver(tmp_path, syn, put, capsys):
    """Review: 'the registered analysis has run' was inferred from the existence of summary.json alone."""
    drv = _driver()
    d, C, S = syn
    _full_root(tmp_path, d, C, S)
    reg = tmp_path / "results" / "numbers.json"
    reg.unlink()
    assert _gate(drv, tmp_path) == "registry" and _gate(drv, tmp_path, dry_run=True) == "registry"
    reg.write_text("{}", encoding="utf-8")
    assert _gate(drv, tmp_path) == "registry"
    _write_registry(tmp_path, C, source="scripts/analysis/other.py")         # the names, from another source
    assert _gate(drv, tmp_path) == "registry"
    C2 = copy.deepcopy(C)
    C2["E1"]["supported"] = not C["E1"]["supported"]
    _write_registry(tmp_path, C2)                                            # keys of a run with another E1 decision
    assert _gate(drv, tmp_path) == "registry"
    C3 = copy.deepcopy(C)
    C3["core_models"] = C["core_models"][:-1]
    _write_registry(tmp_path, C3)                                            # keys of a run on another model set
    assert _gate(drv, tmp_path) == "registry" and not put
    _write_registry(tmp_path, C)
    assert _go(drv, tmp_path)["order"]["filed_before_registered_results"] is True
    capsys.readouterr()


def test_driver_says_when_the_addendum_was_filed_after_the_registered_results(tmp_path, syn, put, capsys):
    """Review: the driver did not record whether Addendum 7 was filed before the registered results (D108 allows
    changes to the wording only until `extension.py results` runs)."""
    drv = _driver()
    d, C, S = syn
    _full_root(tmp_path, d, C, S)
    first = _go(drv, tmp_path)
    assert first["order"] == {"addendum_7_filed_at": TIME, "registered_results_generated": GEN,
                              "registered_rerun": None, "filed_before_registered_results": True}
    assert not any("post hoc" in c[3] or "không xác định" in c[3] for c in put)
    assert "post hoc" not in capsys.readouterr().out
    put.clear()
    _write_registry(tmp_path, C, generated="2026-12-19T23:00:00+07:00")      # the registered keys are older
    late = _go(drv, tmp_path)
    assert late["order"]["filed_before_registered_results"] is False
    assert put and all("nộp SAU" in c[3] and "post hoc" in c[3] for c in put)
    assert "post hoc" in capsys.readouterr().out
    _, shares, view = _view(d, C, S)                     # the values are the same; only the notes say it
    want = ac.keys(view, shares, ac.g135_table(_summary(C, S))).rows
    assert {c[0]: c[1:3] for c in put} == {k: v[:2] for k, v in want.items()}
    put.clear()
    _write_registry(tmp_path, C, generated="hôm qua")                        # a time that cannot be read
    assert _go(drv, tmp_path)["order"]["filed_before_registered_results"] is None
    assert all("không xác định" in c[3] for c in put)
    put.clear()
    _write_registry(tmp_path, C)
    _write_summary(tmp_path, {"addendum": {}, "rerun": "lý do chạy lại", "confirmatory": C, "secondary": S})
    again = _go(drv, tmp_path)                           # a rerun: the time of the first run is not in the registry
    assert again["order"]["filed_before_registered_results"] is None and again["order"]["registered_rerun"]
    capsys.readouterr()


def test_driver_reports_a_missing_second_pass(tmp_path, syn, put, capsys):
    drv = _driver()
    d, C, S = syn
    _full_root(tmp_path, d, C, S)
    res = _go(drv, tmp_path)
    assert res["g135"]["rows"] is None and res["g135_wording"]["sentence"] == "second_pass_absent"
    got = {c[0]: c[2] for c in put}
    assert got["ext.g135.status"] == "not computed" and got["ext.g135.e1.est"] == "—"
    assert got["ext.e4.fam.status"] == "shown" and "confirmatory_g135" in capsys.readouterr().out


def test_driver_shows_no_family_slope_when_e4_is_not_supported(tmp_path, syn, put, capsys):
    drv = _driver()
    d, C, S = syn
    _full_root(tmp_path, d, _e4(C, False), S, _flipped(C))
    res = _go(drv, tmp_path)
    got = {c[0]: c[2] for c in put}
    assert got["ext.e4.fam.status"] == "not shown" and got["ext.e4.fam.a.est"] == got["ext.e4.fam.b.est"] == "—"
    fams = res["e4_families"]
    assert fams["reason"] == "e4_not_supported" and all(r["estimate"] is None for r in fams["families"].values())
    text = (tmp_path / "results" / "extension" / "companion.json").read_text(encoding="utf-8")
    saved = json.loads(text)
    assert saved["e4_wording"]["rising"] == [] and saved["e4_wording"]["sentence"] == "none"
    for r in ac.per_family_slopes(d, D).values():        # the slope of a single family is nowhere in the file
        assert repr(r["estimate"])[:8] not in text
    assert "e4_not_supported" in capsys.readouterr().out


def test_driver_holds_the_family_slopes_when_the_two_shares_differ(tmp_path, syn, put, capsys):
    """Review (major): with decoy matches on answers that are not 'wrong', the slope followed one reading of D108
    part D, the printed shares the other, and the driver only printed a warning and exited 0."""
    drv = _driver()
    d = syn[0].copy()
    hit = d.query(A1VI + " and model == 'a3' and wrong == 0").index[:25]
    d.loc[hit, "decoy_ks"] = 1.0
    d.loc[hit, "net_s"] = d.loc[hit, "foreign_s"] - 1.0
    C, S = _run(d)
    _full_root(tmp_path, d, _e4(C, True), S)
    res = _go(drv, tmp_path)
    got = {c[0]: c[2] for c in put}
    assert got["ext.e4.fam.share_check"] == "differs" and got["ext.e4.fam.status"] == "not shown"
    assert got["ext.e4.fam.a.est"] == "—" and got["ext.e4.fam.b.est"] == "—"
    assert res["e4_families"]["reason"] == "shares_differ" and res["e4_wording"]["sentence"] == "none"
    assert res["e4_share_check"]["per_model"]["a3"]["abs_diff"] > 0.01
    out = capsys.readouterr().out
    assert "CẢNH BÁO" in out and "KHÔNG được ghi" in out


def test_driver_refuses_a_frame_that_is_not_the_registered_one(tmp_path, syn, syn_missing, syn_undefined, put):
    """Review (major): with E4 not computed, or with an undefined slope, a frame of another data set was accepted."""
    drv = _driver()
    for i, (kind, (d, C, S)) in enumerate((("full", syn), ("missing", syn_missing), ("undefined", syn_undefined))):
        root = tmp_path / str(i)
        root.mkdir()
        _full_root(root, d, C, S)
        _write_outcomes(root, _other(kind))
        assert _gate(drv, root) == "consistency" and _gate(drv, root, dry_run=True) == "consistency", kind
        assert not put and _outputs(root) == ["summary.json"]
        _write_outcomes(root, d)                         # the frame of the registered run is accepted
        assert _go(drv, root)["e4_consistency"]["ok"]
        put.clear()


def test_driver_never_overwrites_a_key_of_another_source_and_leaves_no_stale_key(tmp_path, syn, put, capsys):
    drv = _driver()
    d, C, S = syn
    _full_root(tmp_path, d, C, S)
    other = {"ext.g135.n_differ": {"value": 0, "display": "0", "source": "scripts/analysis/x.py"}}
    _write_registry(tmp_path, C, extra=other)
    assert _gate(drv, tmp_path) == "keys" and not put
    _write_registry(tmp_path, C, extra={"ext.g135.n_differ": {"value": 0, "display": "0", "source": drv.SOURCE}})
    _go(drv, tmp_path)                                                       # its own key from an earlier run
    assert put
    put.clear()
    for stale in ("ext.e4.fam.a.ci", "ext.e4.fam.a.share.a3", "ext.g135.e9.est"):   # names this run does not write
        _write_registry(tmp_path, C, extra={stale: {"value": 0, "display": "0", "source": drv.SOURCE}})
        with pytest.raises(SystemExit, match=re.escape(stale)) as e:
            _go(drv, tmp_path)
        assert e.value.gate == "keys" and not put
    capsys.readouterr()


def test_driver_with_the_real_registry_leaves_no_contradictory_keys(tmp_path, syn, monkeypatch, capsys):
    """Review: every driver test replaced numbers.put; and after a second run the registry held 'not computed'
    beside the estimates of the first. Here the driver is a copy inside the throw-away root, so that the real
    numbers.put accepts it as a source under that root; no other test and no real file is touched."""
    d, C, S = syn
    _full_root(tmp_path, d, C, S, _flipped(C, "E3"))
    monkeypatch.setattr(sys, "path", list(sys.path))                         # the copy adds its own src folder
    drv = _load(tmp_path / "scripts" / "analysis" / "extension_companion.py")
    assert drv.ROOT == tmp_path.resolve() and drv is not _driver()
    reg_file = tmp_path / "results" / "numbers.json"
    before = json.loads(reg_file.read_text(encoding="utf-8"))
    first = _go(drv, tmp_path)
    reg = json.loads(reg_file.read_text(encoding="utf-8"))
    own = {k: v for k, v in reg.items() if v["source"] == drv.SOURCE}
    assert list(first["keys"]) and set(own) == set(first["keys"]) and len(own) == N_KEYS
    assert {k: v["display"] for k, v in own.items()} == first["keys"]
    assert all(k.startswith(ac.PREFIXES) for k in own) and {k: reg[k] for k in before} == before
    assert own["ext.e4.fam.a.est"]["display"] != "—" and own["ext.g135.e3.differs"]["display"] == "yes"
    text = (tmp_path / "results" / "extension" / "companion.json").read_bytes()
    _go(drv, tmp_path)                                                       # the second run is accepted
    assert (tmp_path / "results" / "extension" / "companion.json").read_bytes() == text
    # another outcome: E4 no longer supported and no second grader pass in the summary
    _write_summary(tmp_path, {"addendum": {}, "rerun": None, "confirmatory": _e4(C, False), "secondary": S})
    second = _go(drv, tmp_path)
    reg = json.loads(reg_file.read_text(encoding="utf-8"))
    own = {k: v["display"] for k, v in reg.items() if v["source"] == drv.SOURCE}
    assert own == second["keys"] and set(own) == set(first["keys"])          # the same names, all rewritten
    assert own["ext.e4.fam.status"] == "not shown" and own["ext.e4.fam.a.est"] == own["ext.e4.fam.b.est"] == "—"
    assert own["ext.g135.status"] == "not computed"
    assert {v for k, v in own.items() if re.fullmatch(r"ext\.g135\.e\d\.(est|ci|p|supported|differs)", k)} == {"—"}
    assert {k: reg[k] for k in before} == before                             # the registered keys are untouched
    capsys.readouterr()


def test_driver_names_the_check_for_a_malformed_input(tmp_path, syn, put, capsys):
    """Review: malformed inputs ended in a traceback (JSONDecodeError, AttributeError, KeyError, ArrowInvalid)."""
    drv = _driver()
    d, C, S = syn
    summary = _full_root(tmp_path, d, C, S, _flipped(C))
    good = {p: p.read_bytes() for p in (
        tmp_path / "prereg" / "addenda" / filing.RECORD, tmp_path / "prereg" / "addenda" / filing7.RECORD,
        tmp_path / "configs" / "addendum7.yaml", tmp_path / "configs" / "registered_inputs.yaml", summary,
        tmp_path / "results" / "numbers.json", tmp_path / "data" / "processed" / "analysis_extension" /
        "outcomes.parquet")}
    a6, a7, lst, reg_in, summ, reg, frame = good
    G = _summary(C, S, _flipped(C))
    no_holm = copy.deepcopy(G)
    del no_holm["confirmatory_g135"]["holm"]
    no_e3 = copy.deepcopy(G)
    del no_e3["confirmatory_g135"]["E3"]
    no_sup = copy.deepcopy(G)
    del no_sup["confirmatory_g135"]["E1"]["supported"]
    not_bool = copy.deepcopy(G)
    not_bool["confirmatory_g135"]["holm"]["E2"]["reject"] = "false"
    no_e4 = copy.deepcopy(G)
    del no_e4["confirmatory"]["E4"]
    cases = [(a6, b"{", "addendum6"), (a6, b"[]", "addendum6"), (a7, b"{", "addendum7"), (a7, b"\xff", "addendum7"),
             (lst, b"- [", "hashes"), (lst, b"[1, 2]", "hashes"),
             (reg_in, b"", "registered"), (reg_in, b"analysis: [", "registered"), (reg_in, b"[]", "registered"),
             (summ, b"[]", "summary"), (summ, b"{", "summary"), (summ, b"{}", "summary"), (summ, b"\xff", "summary"),
             (summ, json.dumps({"confirmatory": [], "secondary": {}}).encode(), "summary"),
             (summ, json.dumps(no_holm).encode(), "summary"), (summ, json.dumps(no_e3).encode(), "summary"),
             (summ, json.dumps(no_sup).encode(), "summary"), (summ, json.dumps(not_bool).encode(), "summary"),
             (summ, json.dumps(no_e4).encode(), "consistency"),
             (reg, b"{", "registry"), (reg, b"[]", "registry"), (reg, b'{"ext.n_core": 7}', "registry"),
             (frame, b"not a parquet file", "outcomes"), (frame, b"", "outcomes")]
    for path, content, gate in cases:
        path.write_bytes(content)
        assert _gate(drv, tmp_path) == gate, (path.name, content[:20])
        assert _gate(drv, tmp_path, dry_run=True) == gate
        path.write_bytes(good[path])
    d2 = d.drop(columns="net_s")                         # a frame without a column the formula needs
    _write_outcomes(tmp_path, d2)
    assert _gate(drv, tmp_path) == "consistency"
    assert not put and _outputs(tmp_path) == ["summary.json"]
    frame.write_bytes(good[frame])
    assert _go(drv, tmp_path)["g135"]["state"] == "computed"                 # everything restored: it runs
    capsys.readouterr()


def test_driver_stores_the_keys_before_it_writes_the_file(tmp_path, syn, monkeypatch, capsys):
    """Review: companion.json was written before the keys; a failure in the loop left a file that said every key
    was stored while the registry held some or none of them."""
    drv = _driver()
    d, C, S = syn
    _full_root(tmp_path, d, C, S)
    calls, order = [], []
    out = tmp_path / "results" / "extension" / "companion.json"

    def record(key, value, display, note="", root=None):
        order.append(out.exists())
        calls.append(key)

    monkeypatch.setattr(numbers, "put", record)
    _go(drv, tmp_path)
    assert len(calls) == N_KEYS and not any(order) and out.exists()              # all keys first, then the file

    def fail(key, value, display, note="", root=None):
        if len(calls) == N_KEYS + 3:
            raise PermissionError("results/numbers.json bị khóa")
        calls.append(key)

    monkeypatch.setattr(numbers, "put", fail)
    with pytest.raises(SystemExit, match=f"3/{N_KEYS}") as e:
        _go(drv, tmp_path)
    assert e.value.gate == "registry_write" and not out.exists()             # no file claims a complete run
    assert _outputs(tmp_path) == ["summary.json"]
    monkeypatch.setattr(numbers, "put", record)
    _go(drv, tmp_path)                                                       # the documented repair: run it again
    assert out.exists()
    capsys.readouterr()


def test_driver_prints_on_a_console_without_the_characters(tmp_path, syn, put, monkeypatch):
    """Review: without PYTHONUTF8 the first '−' raised UnicodeEncodeError on a cp1252 console, after the file was
    written and with part of the keys stored."""
    drv = _driver()
    d, C, S = syn
    G = copy.deepcopy(C)
    G["E3"] |= {"estimate": -0.012, "lo": -0.06, "hi": 0.033}                # a negative limit prints '−'
    _full_root(tmp_path, d, C, S, G)
    raw = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(raw, encoding="cp1252", errors="strict"))
    res = _go(drv, tmp_path)
    sys.stdout.flush()
    shown = raw.getvalue().decode("cp1252")
    assert "−" in res["keys"]["ext.g135.e3.ci"] and "ext.g135.e3.ci = ?0,060" in shown
    assert len(put) == N_KEYS and (tmp_path / "results" / "extension" / "companion.json").exists()
    assert f"{N_KEYS} kh" in shown                               # the last line was reached


def test_file_command(tmp_path, capsys):
    drv = _driver()
    with pytest.raises(SystemExit) as e:                                     # no addendum text yet
        drv.main(["file", "--url", URL, "--filed-at", TIME], root=tmp_path)
    assert e.value.gate == "file"
    _a7_text(tmp_path)
    with pytest.raises(SystemExit) as e:                                     # the code is not pinned yet
        drv.main(["file", "--url", URL, "--filed-at", TIME], root=tmp_path)
    assert e.value.gate == "hashes" and not (tmp_path / "prereg" / "addenda" / filing7.RECORD).exists()
    _copy_code(tmp_path)
    _a7_text(tmp_path, _pin(tmp_path))
    for url, t in (("https://example.org/x", TIME), (URL, "2026-12-20 08:09"), (URL, "2099-01-01T00:00:00+00:00")):
        with pytest.raises(SystemExit) as e:
            drv.main(["file", "--url", url, "--filed-at", t], root=tmp_path)
        assert e.value.gate == "file"
    assert drv.main(["file", "--url", URL, "--filed-at", TIME], root=tmp_path) == 0
    rec = filing7.require_filed(tmp_path)
    assert json.loads(capsys.readouterr().out) == rec and rec["url"] == URL
    assert drv.main(["file", "--url", URL, "--filed-at", TIME], root=tmp_path) == 0      # idempotent
    assert filing7.require_filed(tmp_path) == rec
    with pytest.raises(SystemExit, match="không ghi đè"):
        drv.main(["file", "--url", URL + "x", "--filed-at", TIME], root=tmp_path)
    assert drv.main(["file", "--url", URL + "x", "--filed-at", TIME, "--overwrite"], root=tmp_path) == 0
    assert filing7.require_filed(tmp_path)["replaced"] == rec


def test_driver_may_write_registry_keys_and_has_one_put_call():
    drv = _driver()
    assert drv.SOURCE.startswith(numbers.ALLOWED_SOURCES) and (ROOT / drv.SOURCE).samefile(drv.__file__)
    src = (ROOT / drv.SOURCE).read_text(encoding="utf-8")
    assert src.count("numbers.put(") == 1 and src.index("g = gates(root)") < src.index("numbers.put(")
    assert src.index("numbers.put(") < src.index("os.replace(tmp, dst)")     # keys first, then the file
    assert set(drv.REGISTERED) <= set(engine.registered_inputs(ROOT)["analysis"])
    assert all((ROOT / rel).is_file() for rel in drv.PINNED)


def test_registered_extension_code_is_unchanged():
    engine.verify_registered("analysis", ROOT, only=[
        "scripts/analysis/extension.py", "src/vnsoc/analysis/extension.py", "src/vnsoc/run/filing.py",
        "src/vnsoc/run/extension.py", "configs/extension.yaml", "tests/test_extension.py"])
