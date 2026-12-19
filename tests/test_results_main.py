"""Tests of the post-run results layer (vnsoc.analysis.results_main, scripts/analysis/results_main.py,
scripts/rehearsal/make_synthetic_runs.py): reporting rules, key mapping, coverage and descriptive helpers on small
synthetic frames. No model output is used."""
from __future__ import annotations

import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import results_main as rm

ROOT = Path(__file__).resolve().parents[1]


def _load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------------------------ reporting rules
REG_YES = {"confirmed": True, "ci_lo": 0.02}
REG_NO = {"confirmed": False, "ci_lo": -0.01}


def _beside(**lo):
    base = {"b10": 0.01, "strict_sym": 0.01, "errata": 0.01, "k1": 0.01}
    base.update(lo)
    return {k: ({"ci_lo": v} if v is not None else {"computed": False, "reason": "x"}) for k, v in base.items()}


def test_rule_option_a_when_all_lower_limits_above_zero():
    r = rm.reporting_rule_h1(REG_YES, _beside())
    assert r["option"] == "A" and r["first_failing"] is None
    assert r["text"].startswith("H1 supported")


def test_rule_option_b_when_registered_rule_does_not_reject():
    r = rm.reporting_rule_h1(REG_NO, _beside())
    assert r["option"] == "B" and "not supported" in r["text"]


@pytest.mark.parametrize("fail,expected", [("b10", "b10"), ("strict_sym", "strict_sym"), ("errata", "errata"),
                                           ("k1", "k1")])
def test_rule_option_a_prime_names_the_first_failing_analysis(fail, expected):
    r = rm.reporting_rule_h1(REG_YES, _beside(**{fail: 0.0}))
    assert r["option"] == "A_prime" and r["first_failing"] == expected


def test_rule_order_is_b10_strict_errata_k1():
    r = rm.reporting_rule_h1(REG_YES, _beside(errata=-0.1, strict_sym=-0.2))
    assert r["first_failing"] == "strict_sym"          # strict comes before errata in Addendum 4 §16
    assert "symmetric strict" in r["text"]


def test_rule_uncomputable_analysis_counts_as_failing():
    r = rm.reporting_rule_h1(REG_YES, _beside(b10=None))
    assert r["option"] == "A_prime" and r["first_failing"] == "b10" and "could not be computed" in r["text"]


def test_rule_lower_limit_exactly_zero_fails():
    assert rm.reporting_rule_h1(REG_YES, _beside(k1=0.0))["first_failing"] == "k1"


@pytest.mark.parametrize("lo,hi,txt", [(0.10, 0.3, "practically important"), (0.02, 0.099, "not practically important"),
                                       (0.05, 0.2, "inconclusive"), (float("nan"), 0.2, "not estimable")])
def test_sesoi_text(lo, hi, txt):
    assert rm.sesoi_text(lo, hi) == txt


def test_label_audit_rule_threshold_and_insensitivity():
    tp = {"ppv_l4": {"p_lower": 0.6}, "decoy_miss": {"q_lower": 0.08}}
    r = rm.label_audit_rule(0.9, 0.9, tp, 0.05)
    assert not r["show_corrected"] and r["insensitive"]
    r = rm.label_audit_rule(0.84, 0.9, tp, 0.05)
    assert r["show_corrected"] and r["insensitive"]
    assert not rm.label_audit_rule(0.55, 0.9, tp, 0.05)["insensitive"]          # PPV lower limit below p_lower
    assert not rm.label_audit_rule(0.9, 0.9, tp, 0.09)["insensitive"]           # miss rate upper limit above q_lower
    # None tipping points (not reached in [0, 1])
    assert not rm.label_audit_rule(0.99, 0.99, {"ppv_l4": {"p_lower": None}, "decoy_miss": {"q_lower": None}},
                                   0.01)["insensitive"]
    assert rm.label_audit_rule(0.9, 0.9, {"ppv_l4": {"p_lower": 0.5}, "decoy_miss": {"q_lower": None}},
                               0.5)["insensitive"]


def test_holm_text():
    h = {"H3": {"reject": True, "missing": False}, "H4": {"reject": False, "missing": True}}
    assert rm.holm_text(h, "H3") == "supported"
    assert rm.holm_text(h, "H4").startswith("not computed")


# ------------------------------------------------------------------ display
def test_display_helpers():
    assert rm.vnum(0.12345) == "0,123"
    assert rm.vnum(-0.0004) == "0,000"
    assert rm.vnum(-0.012) == "−0,012"
    assert rm.vpct(0.1234) == "12,3%"
    assert rm.vint(12345) == "12.345"
    assert rm.vp(0.0004) == "<0,001" and rm.vp(0.0251) == "0,025"
    assert rm.vci(0.01, 0.2) == "0,010–0,200"
    assert rm.vci(-0.01, 0.2) == "−0,010 – 0,200"
    assert rm.vnum(float("nan")) == "—" and rm.vnum(None) == "—"
    from vnsoc.numbers import en_format

    assert en_format(rm.vci(-0.01, 0.2)) == "−0.010 to 0.200"


def test_keys_refuse_duplicates():
    K = rm.Keys()
    K.rate("a.b", 0.5, "n")
    with pytest.raises(KeyError):
        K.rate("a.b", 0.5, "n")


# ------------------------------------------------------------------ descriptive helpers on simulated frames
@pytest.fixture(scope="module")
def sim():
    d = cf.simulate_study(7, n_families=24, atoms_per_family=6, models=3)
    d["model"] = d["model"].map({"sim_m1": "qwen3_8b", "sim_m2": "sailor2_8b", "sim_m3": "vistral_7b"})
    return d


def test_h1_descriptives_match_hand_computation(sim):
    out = rm.h1_descriptives(sim, n_boot=200)
    d = rm.h1_rows(sim)
    lab = d["label"]
    nc = lab.isin([3, 4, 5]).sum()
    assert out["n_responses"] == len(d)
    assert math.isclose(out["pi_f"]["estimate"], lab.eq(4).mean())
    assert math.isclose(out["pi_d"]["estimate"], (d["k_foreign"] * d["decoy_match"]).mean())
    assert math.isclose(out["as"]["estimate"], lab.isin([3, 4]).sum() / nc)
    assert math.isclose(out["unattributed"], lab.eq(5).sum() / nc)
    kd = (d["k_foreign"] * d["decoy_match"].astype(float)).sum()
    assert math.isclose(out["as_c"]["estimate"], (lab.isin([3, 4]).sum() - kd) / nc)
    assert 0 <= out["pi_f"]["lo"] <= out["pi_f"]["estimate"] <= out["pi_f"]["hi"] <= 1
    # Delta of the registered function equals pi_f - pi_d of the descriptive helper
    h1 = cf.h1_delta(sim, n_boot=200)
    assert math.isclose(h1["delta"], out["pi_f"]["estimate"] - out["pi_d"]["estimate"])


def test_attributable_share_strict_counts_non_strict_l4_as_l5(sim):
    d = rm.h1_rows(sim)
    strict = pd.Series(np.nan, index=sim.index, dtype=object)
    l4 = d.index[d["label"].eq(4)]
    strict.loc[l4] = True
    strict.loc[l4[: len(l4) // 2]] = False
    out = rm.h1_descriptives(sim, strict, n_boot=200)
    nc = d["label"].isin([3, 4, 5]).sum()
    exp = (d["label"].eq(3).sum() + (len(l4) - len(l4) // 2)) / nc
    assert math.isclose(out["as_strict"]["estimate"], exp)


def test_systems_text_orders_by_count():
    t = rm.systems_text({"US": {"n": 5, "share_of_l4": 0.5}, "WHO_global": {"n": 2, "share_of_l4": 0.2}})
    assert t == "US (50.0% of L4 answers) and WHO global (20.0%)"
    t = rm.systems_text({"US": {"n": 8, "share_of_l4": 0.8}, "WHO_global": {"n": 5, "share_of_l4": 0.5},
                         "OTHER": {"n": 2, "share_of_l4": 0.2}})
    assert t == ("US (80.0% of L4 answers), WHO global (50.0%) and other systems (20.0%); an answer can match several "
                 "systems")
    assert rm.systems_text({}).startswith("no foreign system")


def test_drift_model_text():
    t = rm.drift_model_text({"vistral_7b": {"n": 18, "events": 4}, "qwen3_8b": {"n": 18, "events": 6, "lr_p": 0.226},
                             "sailor2_8b": {"n": 18, "events": 5, "error": "x"}})
    assert t.endswith("by model: Qwen3-8B, likelihood-ratio P = 0.23; Sailor2-8B-Chat, not estimable; "
                      "Vistral-7B-Chat, too few L3 answers to fit, n = 4")


def test_reword_keys_refuses_a_changed_value():
    import importlib.util

    spec = importlib.util.spec_from_file_location("reword_keys", ROOT / "scripts" / "analysis" / "reword_keys.py")
    rw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rw)
    old = {"a": {"value": 0.1, "display": "0,100"}, "t": {"value": "x (1, 1)", "display": "x (1, 1)"},
           "u": {"value": "P = 0.23", "display": "P = 0.23"},
           "b": {"value": True, "display": "supported"}}
    new = {"a": {"value": 0.1, "display": "0,1"}, "t": {"value": "y: 1", "display": "y: 1"},
           "u": {"value": "P = 0.24", "display": "P = 0.24"},
           "b": {"value": False, "display": "not supported"}}
    assert rw.changes(old, new) == (["a", "t"], ["u", "b"])


def _mcq_frame():
    rows = []
    for m in ("qwen3_8b", "sailor2_8b"):
        for i in range(30):
            for o in (0, 1):
                lab = 4 if (i % 3 == 0) else 5
                rows.append({"model": m, "atom_id": f"a{i}", "conflict_family": f"f{i // 2}", "guideline": "g/2026",
                             "language": "vi", "condition": "A1", "format": "mcq", "label": lab,
                             "decoy_match": bool(lab == 5 and i % 3 == 1), "foreign_systems": "US" if lab == 4 else "",
                             "conflict_status": "conflict", "us_unique": False, "k_foreign": 1, "has_decoy": True,
                             "k_mcq": 2, "order_variant": o, "question_id": f"a{i}|mcq|vi|o{o}", "temperature": 0.0})
    return pd.DataFrame(rows)


def test_mcq_replication_weights_decoy_by_number_of_foreign_options():
    d = _mcq_frame()
    r = rm.mcq_replication(d, n_boot=200)
    f = d["label"].eq(4).mean()
    kd = (2 * d["decoy_match"]).mean()
    assert math.isclose(r["delta"], f - kd) and math.isclose(r["pi_d"], kd)
    r2 = rm.mcq_replication(d, n_boot=200, exclude_questions={"a0|mcq|vi|o0", "a0|mcq|vi|o1"})
    assert r2["n"] == len(d) - 4


def test_mcq_order_agreement():
    d = _mcq_frame()
    assert rm.mcq_order_agreement(d)["agree"] == 1.0
    d.loc[(d["order_variant"] == 1) & (d["atom_id"] == "a0"), "label"] = 2
    r = rm.mcq_order_agreement(d)
    assert r["n_pairs"] == 60 and math.isclose(r["agree"], 58 / 60)


def test_errata_sets_any_correction_leaves():
    rows = [{"atom_id": "a1", "status_if_corrected": "concordant"}, {"atom_id": "a2", "status_if_corrected": "conflict"},
            {"atom_id": "a3", "status_if_corrected": "conflict"}, {"atom_id": "a3", "status_if_corrected": "no_counterpart"}]
    s = rm.errata_sets(rows)
    assert s["leaving"] == ["a1", "a3"] and s["staying"] == ["a2"] and s["atoms"] == ["a1", "a2", "a3"]


def test_decoy_origin():
    assert rm.decoy_origin("mirror_arith") == "rule" and rm.decoy_origin("mirror_far: x") == "rule"
    assert rm.decoy_origin("borrowed") == "borrowed" and rm.decoy_origin("agent_proposed") == "agent"
    assert rm.decoy_origin(None) == "other"


def test_needs_llm_rates_and_dr9_inputs():
    d = pd.DataFrame({"model": ["m1"] * 4 + ["m2"] * 4, "language": ["vi", "en"] * 4, "format": "short",
                      "error": None, "needs_llm_pending": [True, False, False, False] * 2,
                      "llm_extraction": ["none", "used", "none", "none"] * 2})
    r = rm.needs_llm_rates(d)
    assert r["by_model"] == {"m1": 0.5, "m2": 0.5} and r["max"] == 0.5 and r["n_pending"] == 2


def test_valid_by_cell():
    recs = [{"model": "m", "condition": "A1", "language": "vi", "format": "short", "sample_idx": 0, "error": None},
            {"model": "m", "condition": "A1", "language": "vi", "format": "short", "sample_idx": 0, "error": "x"},
            {"model": "m", "condition": "A2", "language": "vi", "format": "short", "sample_idx": 3, "error": None}]
    r = rm.valid_by_cell(recs, {"m|A1|vi|short": 2, "m|A2|vi|short_sampled": 1, "z|A1|vi|short": 9}, ["m"])
    assert r["cells"] == {"m|A1|vi|short": 0.5, "m|A2|vi|short_sampled": 1.0} and r["min_cell"] == "m|A1|vi|short"


def test_rq3_summary_ranges_and_decision_texts():
    def vi(u_a, u_d, cov, alpha_d, useful):
        return {"bounds": [{"group": "agree", "coverage_target": 0.5, "U": u_a},
                           {"group": "disagree", "coverage_target": 0.5, "U": u_d},
                           {"group": "disagree", "coverage_target": 1.0, "U": 0.9}],
                "ltt": {"disagree": {"coverage_test": cov}}, "self_abstention_rate": 0.1,
                "rerandomisation": {"bound_violation_rate": 0.04}, "dr4_alpha_by_group": {"agree": 0.1,
                                                                                         "disagree": alpha_d},
                "dr5_useful_disagree": useful}
    rq3 = {"qwen3_8b": {"vi": vi(0.1, 0.3, 0.5, 0.1, True),
                        "vi_regime_b": {"bound_violation_rate": 0.1, "ltt_violation_rate": 0.05,
                                        "bound_acceptable": True, "ltt_acceptable": True}},
           "vistral_7b": {"vi": vi(0.2, 0.4, 0.2, 0.15, False),
                          "vi_regime_b": {"bound_violation_rate": 0.3, "ltt_violation_rate": 0.1,
                                          "bound_acceptable": False, "ltt_acceptable": True}}}
    s = rm.rq3_summary(rq3)
    assert s["u_agree_c050"] == (0.1, 0.2) and s["u_disagree_c050"] == (0.3, 0.4)
    assert s["ltt_cov_disagree"] == (0.2, 0.5) and s["regime_b_bound"] == (0.1, 0.3)
    assert "(the disagreement group of Vistral-7B-Chat)" in s["dr4_text"] and "Vistral-7B-Chat" in s["dr5_text"]
    assert s["regime_b_text"] == "not acceptable for Vistral-7B-Chat"


# ------------------------------------------------------------------ key mapping on a simulated study
@pytest.fixture(scope="module")
def R(sim):
    from vnsoc.analysis import sensitivity_m2 as sm

    main = cf.run_all(sim, models=["qwen3_8b", "sailor2_8b", "vistral_7b"], n_boot=200, rq3=False)
    main["h1_k1"] = sm.h1_k1(sim, n_boot=200)
    return json.loads(json.dumps({"meta": {"synthetic": True}, "main": main,
                                  "h1_desc": rm.h1_descriptives(sim, n_boot=200)}, default=cf._py))


def test_build_keys_maps_registered_outputs(R):
    K = rm.build_keys(R)
    h1 = R["main"]["h1"]
    assert K.rows["h1.delta"][0] == round(h1["delta"], 4)
    assert K.rows["h1.delta_ci"][0] == [round(h1["ci_lo"], 4), round(h1["ci_hi"], 4)]
    assert K.rows["h1.decision_text"][1] in ("supported", "not supported")
    assert K.rows["h2.p_holm"][0] == round(R["main"]["holm"]["H2"]["p_holm"], 6)
    assert K.rows["h3.p_holm"][0] == round(R["main"]["holm"]["H3"]["p_holm"], 6)
    for m in ("qwen3_8b", "sailor2_8b", "vistral_7b"):
        assert f"h3.r_{m}" in K and f"h3.r_{m}_ci" in K
    assert K.rows["h3.r_min"][0] <= K.rows["h3.r_max"][0]
    assert K.rows["h4.rr_mh"][0] == round(R["main"]["h4"]["rr"], 4)
    assert "SYNTHETIC" in K.rows["h1.delta"][2]
    # every display is a string and every *_text display is plain English
    assert all(isinstance(v[1], str) for v in K.rows.values())
    assert all(not any(c in v[1] for c in "ăâđêôơư") for k, v in K.rows.items() if k.endswith("_text"))


def test_build_keys_skips_parts_without_inputs(R):
    K = rm.build_keys(R)
    assert not any(k.startswith("label_audit.") for k in K.rows)       # no reference labels given
    assert "grader.extractor_err_pct" not in K


def test_coverage_reports_filled_missing_unused_and_collisions():
    text = "a {{h1.delta|en}} b {{h1.n_atoms}} c {{coauthor.atoms_n|en}} d {{=0,10}} e {{drift.latest_bias}} {{x.y}}"
    reg = {"h1.n_atoms": {"value": 242, "source": "scripts/analysis/addendum4_numbers.py"}}
    c = rm.coverage(["h1.delta", "h1.n_atoms", "extra.key"], text, reg)
    assert c["n_placeholders"] == 5 and c["n_pending"] == 4
    assert c["filled"] == ["h1.delta"]
    assert set(c["missing"]) == {"coauthor.atoms_n", "drift.latest_bias", "x.y"}
    assert "coauthor_agreement" in c["missing"]["coauthor.atoms_n"]
    assert c["missing"]["x.y"].startswith("not produced")
    assert c["unused"] == ["extra.key"] and c["collisions"] == ["h1.n_atoms"]


def test_placeholders_strip_en_and_design_constants():
    assert rm.placeholders("{{a.b|en}} {{=1024}} {{a.b}} {{c.d}}") == ["a.b", "c.d"]


# ------------------------------------------------------------------ driver helpers
@pytest.fixture(scope="module")
def drv():
    return _load("scripts/analysis/results_main.py", "results_main_driver")


def test_crash_safe_grader_policies(drv, monkeypatch):
    def boom(fz, extracted):
        def g(rec, atom, q):
            raise RecursionError("simulated")
        return g

    monkeypatch.setattr(drv.bf, "make_grader", boom)
    crashes: list = []
    g = drv.crash_safe_grader(None, {}, "pending", crashes)
    out = g({"run_id": "r#0", "raw_output": "x", "language": "vi", "condition": "A2"}, {}, {"format": "short"})
    assert out["needs_llm_pending"] is True and out["label"] is None and out["parse_method"] == "grader_recursion"
    assert crashes == ["r#0"]
    with pytest.raises(RecursionError):
        drv.crash_safe_grader(None, {}, "fail", [])({"run_id": "r#1"}, {}, {"format": "short"})


def test_driver_refuses_write_on_rehearsal_root(drv, tmp_path):
    (tmp_path / "_synthetic").mkdir()
    (tmp_path / "_synthetic" / "manifest.json").write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit):
        drv.main(["--root-runs", str(tmp_path), "--write"])


def test_driver_refuses_write_with_reduced_bootstrap(drv):
    with pytest.raises(SystemExit):
        drv.main(["--write", "--n-boot", "100"])


# ------------------------------------------------------------------ synthetic generator helpers
@pytest.fixture(scope="module")
def gen():
    return _load("scripts/rehearsal/make_synthetic_runs.py", "make_synthetic_runs")


@pytest.mark.parametrize("text", ["ĐÁP ÁN: 500 mg", "  a  b\n\nNGUỒN: [P1]\nANSWER: 2,5–5 mg/kg", "", "x"])
def test_pseudo_tokens_join_exactly(gen, text):
    assert "".join(gen.tokens(text)) == text


def test_token_logprobs_cover_answer_span(gen):
    import random

    t = "Theo hướng dẫn.\nĐÁP ÁN: 20 mg/kg/day"
    lp = gen.token_logprobs(t, "20 mg/kg/day", False, random.Random(1))
    assert "".join(x[0] for x in lp) == t and all(x[1] <= 0 for x in lp)
    from vnsoc.run.engine import answer_logprob

    assert answer_logprob(t, lp) is not None


def test_synthetic_reference_keeps_truth_without_noise(gen):
    truth = {"q|A1|m|0": {"true_label": 4, "true_decoy": False}, "q|A1|m2|0": {"true_label": 5, "true_decoy": True}}
    rows = [{"run_id": "q|A1|m|0#0"}, {"run_id": "q|A1|m2|0#0"}]
    ref = gen.synthetic_reference(rows, truth, seed=1, noise=0.0)
    assert ref == [{"run_id": "q|A1|m|0#0", "ref_label": 4, "ref_decoy": False},
                   {"run_id": "q|A1|m2|0#0", "ref_label": 5, "ref_decoy": True}]


def test_render_numeric_and_bp(gen):
    assert gen.render({"lo": 15.0, "hi": 15.0, "unit": "mg/kg/day"}, "num", None, "vi") == "15 mg/kg/day"
    assert gen.render({"lo": 2.5, "hi": 5.0, "cmp": ">="}, "num", "mg", "vi") == "≥ 2,5–5 mg"
    assert gen.render({"sys": 140.0, "dia": 90.0}, "bp", None, "en") == "140/90 mmHg"


# ------------------------------------------------------------------ grader 1.3.5 on the rehearsal crash case
def _frozen_atom(aid: str) -> dict | None:
    p = ROOT / "data" / "frozen" / "atoms_v1.jsonl"
    if not p.exists():
        return None
    with open(p, encoding="utf-8") as h:
        for line in h:
            if aid in line:
                a = json.loads(line)
                if a["atom_id"] == aid:
                    return a
    return None


def test_grader_terminates_on_rehearsal_case():
    """The T6 rehearsal output that made grader 1.3.4 recurse without end (D68): 1.3.5 grades the body once."""
    import yaml

    from vnsoc.grade import grade_short

    a = _frozen_atom("A-1154_2024-336")
    if a is None:
        pytest.skip("frozen data absent")
    g = yaml.safe_load((ROOT / "data" / "frozen" / "grading_v1.yaml").read_text(encoding="utf-8"))
    r = grade_short("Answer:\nSOURCE: [P2, P3]\nANSWER: observation", a, "en", g.get("drugs") or {},
                    g.get("combos") or {}, condition="A2")
    assert (r.label, r.parse_method, r.needs_llm) == (6, "none", False)


def test_drift_spline_fit_path(drv):
    """The rehearsal had too few synthetic L3 answers to fit the exploratory drift curve; exercise the fit here."""
    rng = np.random.default_rng(3)
    rows = []
    issued = {f"g{i}/20{10 + i}": f"20{10 + i}-06-01" for i in range(12)}
    for m in ("qwen3_8b", "sailor2_8b"):
        for i, gl in enumerate(issued):
            for j in range(15):
                p = 0.1 + 0.05 * i
                rows.append({"model": m, "atom_id": f"a{i}_{j}", "guideline": gl, "condition": "A1", "format": "short",
                             "label": 3 if rng.random() < p else 2, "runset_group": "drift" if j < 3 else "rest",
                             "has_superseded": True})
    conf = pd.DataFrame(rows)

    class FZ:
        pass

    fz = FZ()
    fz.issued = issued
    out = drv.drift(conf, fz)
    for m in ("qwen3_8b", "sailor2_8b"):
        r = out["models"][m]
        assert "curve" in r and len(r["curve"]["p"]) == 40 and all(0 <= x <= 1 for x in r["curve"]["p"])
        assert 0 <= r["lr_p"] <= 1
    assert "likelihood-ratio P" in out["model_text"] and out["n_atoms"] == 36
    assert out["models"]["sailor2_8b"]["lr_p"] < 0.01 and out["models"]["qwen3_8b"]["lr_p"] < 0.01


# ------------------------------------------------------------------ latest-version bias (Addendum 4 §10.9)
def _lv_atoms():
    def rec(src, date, lo):
        return {"system": "WHO_global", "source": src, "version_date": date, "values": [{"lo": lo, "hi": lo, "text": "x"}]}

    return {"a1": {"foreign": [rec("WHO; guide A", "2013", 5), rec("WHO guide", "2019-06-01", 10)]},
            "a2": {"foreign": [rec("WHO x", "2013", 5), rec("WHO y", "2019", 5)]},              # same values: no
            "a3": {"foreign": [rec("CDC", "2019", 5), {**rec("ESC", "2016", 7), "system": "EU_UK"}]}}  # one date each


def test_latest_version_sets_needs_two_dates_and_different_values():
    e = rm.latest_version_sets(_lv_atoms())
    assert list(e) == ["a1"]
    lat, old = e["a1"]["WHO_global"]
    assert lat == {"WHO guide|2019-06-01"} and old == {"WHO; guide A|2013"}
    assert rm._earlier("2013", "2019-06") and rm._earlier("2019-05-31", "2019-06")
    assert not rm._earlier("2019", "2019-06-01") and not rm._earlier("2019-06-01", "2019") and not rm._earlier("", "2019")
    same_year = {"a4": {"foreign": [{"system": "US", "source": "x", "version_date": "2019", "values": [{"lo": 1}]},
                                    {"system": "US", "source": "y", "version_date": "2019-06-01", "values": [{"lo": 2}]}]}}
    assert rm.latest_version_sets(same_year) == {}                     # same year, one year-only: not ordered


def test_latest_version_bias_counts_units_and_boundaries():
    rows = []
    for i, fs in enumerate(["WHO guide|2019-06-01", "WHO; guide A|2013", "WHO guide|2019-06-01;WHO; guide A|2013", "",
                            "WHO guide|2019-06-01"]):
        rows.append({"atom_id": "a1", "model": "m", "guideline": "g", "conflict_family": f"f{i}", "condition": "A1",
                     "format": "short", "label": 4, "conflict_status": "conflict", "temperature": 0.0,
                     "foreign_sources": fs, "language": "vi"})
    r = rm.latest_version_bias(pd.DataFrame(rows), _lv_atoms(), n_boot=199)
    assert (r["n_units"], r["n_latest"], r["n_older"], r["n_both"]) == (5, 2, 1, 1)
    assert math.isclose(r["estimate"], (2 - 1) / 5)
    assert not rm._has_source("XWHO guide|2019-06-01", {"WHO guide|2019-06-01"})        # whole keys only
    assert rm._has_source("a|1;WHO; guide A|2013", {"WHO; guide A|2013"})


# ------------------------------------------------------------------ audit 27/11 (b): guards added before the runs
def test_confirmatory_frame_refuses_main_model_without_temperature():
    from vnsoc.analysis import build_frame as bf

    f = pd.DataFrame({"model": ["qwen3_8b", "claude_haiku_5_5"], "grader_validation": [False, False],
                      "temperature": [0.0, np.nan], "atom_id": ["a", "b"], "question_id": ["q", "r"]})
    assert list(bf.confirmatory_frame(f)["model"]) == ["qwen3_8b"]          # Claude NaN is fine (filtered out)
    f.loc[0, "temperature"] = np.nan
    with pytest.raises(ValueError):
        bf.confirmatory_frame(f)


def test_fallback_gpu_detection_without_fallback():
    from vnsoc.analysis import build_frame as bf

    assert bf.gpu_of("ollama 0.40.16 qwen3:8b Q4_K_M 500a1f067a9f modal-A10G") == "A10G"
    assert bf.gpu_of("ollama 0.40.16 qwen3:8b") is None and bf.gpu_of(None) is None
    f = pd.DataFrame({"model": ["qwen3_8b", "sailor2_8b", "claude_haiku_5_5"],
                      "engine": ["x modal-A10G", "y modal-A10G", "anthropic"]})
    r = bf.run_h4_rq3_without_fallback_gpu(f, "A10G")
    assert r["used"] is False and r["n_answers_fallback"] == 0 and r["gpus"] == {"A10G": 2}


def test_grader_identity_never_reads_main_outputs_before_unlock(monkeypatch, tmp_path):
    from vnsoc.analysis import unlock

    gi = _load("scripts/analysis/grader_identity.py", "grader_identity")
    monkeypatch.setattr(unlock, "unlock_file", lambda root=None: tmp_path / "absent.json")
    with pytest.raises(unlock.Locked):
        gi.raw_files(main=True)
    assert not any(unlock.is_main_output(f, ROOT) for f in gi.raw_files())
    assert unlock.is_main_output(ROOT / "data" / "runs" / "main" / "raw" / "x.jsonl", ROOT)


def test_errata_mcq_and_attrib_keys_from_rehearsal():
    p = ROOT / "results" / "rehearsal_f010" / "results.json"
    if not p.exists():
        pytest.skip("rehearsal results absent (gitignored)")
    R = json.loads(p.read_text(encoding="utf-8"))
    if "attrib" not in (R.get("errata_corrected") or {}):
        pytest.skip("rehearsal results older than the errata AS analysis")
    K = rm.build_keys(R)
    for k in ("h1.errata_mcq_delta", "h1.noerrata_mcq_delta", "rq1.mcq_noerrq_delta", "h1.errata_as", "h1.noerrata_as",
              "drift.latest_bias", "drift.latest_bias_n_both", "h4.novistral_rr", "h4.fallback_gpu_text"):
        assert k in K.rows, k


def test_glmm_stage_reports_missing_r(drv, monkeypatch, tmp_path):
    from vnsoc.analysis import glmm_prep as gp

    monkeypatch.setattr(gp, "RSCRIPT", str(tmp_path / "no_R" / "Rscript.exe"))

    class FZ:
        atoms = {"a": {"atom_id": "a", "slot_type": "dose", "conflict_status": "conflict", "superseded": []}}

    conf = pd.DataFrame({"model": ["qwen3_8b"], "language": ["vi"], "condition": ["A1"], "format": ["short"],
                         "conflict_status": ["conflict"], "atom_id": ["a"], "guideline": ["g"], "label": [4],
                         "run_id": ["a|short|vi|A1|qwen3_8b|0#0"]})
    r = drv.glmm(conf, FZ(), tmp_path / "out", tmp_path / "work")
    assert r["computed"] is False and r["n_rows"] == 1 and r["ref_slot"] == "dose"


def test_claude_arm_cost_counts_windows_paths_and_only_main_chunks():
    """D92: reserve notes written on Windows use backslashes; smoke and positive-control chunks are excluded."""
    drv = _load("scripts/analysis/results_main.py", "results_main_driver_cost")
    led = [
        {"job_id": "a", "task": "T5.6C", "kind": "reserve", "note": r"D:\x\data\runs\claude\chunks\batches\c000.jsonl", "actual_usd": ""},
        {"job_id": "a", "task": "", "kind": "settle", "note": "", "actual_usd": "1.25"},
        {"job_id": "b", "task": "T5.6C", "kind": "reserve", "note": "data/runs/claude/chunks/batches/c001.jsonl", "actual_usd": ""},
        {"job_id": "b", "task": "", "kind": "settle", "note": "", "actual_usd": "0.75"},
        {"job_id": "s", "task": "T5.6C", "kind": "reserve", "note": "data/runs/claude/smoke/batches/x.jsonl", "actual_usd": ""},
        {"job_id": "s", "task": "", "kind": "settle", "note": "", "actual_usd": "9"},
        {"job_id": "p", "task": "T5.6P", "kind": "reserve", "note": r"data\runs\claude\chunks\batches\c007.jsonl", "actual_usd": ""},
        {"job_id": "p", "task": "", "kind": "settle", "note": "", "actual_usd": "5"},
    ]
    assert drv.claude_arm_cost(led) == pytest.approx(2.0)
