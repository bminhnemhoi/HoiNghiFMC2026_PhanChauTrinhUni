"""Tests for the post-run label audit and the misclassification-corrected sensitivity analyses (Addendum 4; review M2
rev-methods#1, rev-editor#2, rev-novelty#1, rev-methods#4, rev-methods#9): src/vnsoc/analysis/label_audit.py.
Simulated answers with KNOWN label noise: the corrected estimates must recover the true (reference-label) values
within 2 standard errors, while the naive grader-label values do not."""
import numpy as np
import pandas as pd
import pytest

from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import label_audit as la


def _noisy(seed: int = 7):
    """(true frame, grader frame): simulate_study answers are the reference labels; the grader mislabels them by a
    known process that depends on the signal group at A2 (correlated misclassification, rev-methods#4)."""
    t = cf.simulate_study(seed, n_families=60, atoms_per_family=5, models=3)
    t = t[t["condition"].isin(["A1", "A2", "A3"])].reset_index(drop=True)
    t["run_id"] = [f"r{i:06d}" for i in range(len(t))]
    t["question_id"] = t["run_id"]
    rng = np.random.default_rng(seed + 1)
    lab = t["label"].to_numpy().copy()
    dec = t["decoy_match"].to_numpy().copy()
    u = rng.random(len(t))
    agree = t["group_signal"].eq("agree").to_numpy() & t["condition"].eq("A2").to_numpy()
    g_lab, g_dec = lab.copy(), dec.copy()
    r4 = lab == 4
    g_lab[r4 & (u < 0.25)] = 5
    g_lab[r4 & (u >= 0.25) & (u < 0.35)] = 2
    r5 = (lab == 5) & ~dec
    p52 = np.where(agree, 0.18, 0.06)
    g_lab[r5 & (u < p52)] = 2
    g_lab[r5 & (u >= p52) & (u < p52 + 0.08)] = 6
    g_lab[r5 & (u >= p52 + 0.08) & (u < p52 + 0.14)] = 4
    rd = (lab == 5) & dec
    g_dec[rd & (u < 0.2)] = False
    g_lab[rd & (u >= 0.2) & (u < 0.25)] = 2
    g_dec[rd & (u >= 0.2) & (u < 0.25)] = False
    r2 = lab == 2
    g_lab[r2 & (u < 0.03)] = 5
    g_lab[r2 & (u >= 0.03) & (u < 0.05)] = 4
    g_lab[r2 & (u >= 0.05) & (u < 0.07)] = 6
    r3 = lab == 3
    g_lab[r3 & (u < 0.1)] = 5
    g = t.copy()
    g["label"], g["decoy_match"] = g_lab, g_dec
    return t, g


def _truth(t: pd.DataFrame) -> dict:
    h1 = cf.h1_delta(t, n_boot=99)
    h3 = cf.h3_per_model(t)
    h4 = cf.h4_risk_ratio(t, n_boot=99)
    return {"delta": h1["delta"], "pi_f": h1["pi_foreign"], "pi_d": h1["pi_decoy"],
            "r": {m: r["rate"] for m, r in h3["per_model"].items()}, "rr": h4["rr"]}


@pytest.fixture(scope="module")
def sim():
    t, g = _noisy()
    sample, design = la.draw_label_audit(g, seed=20261201)
    ref = t.set_index("run_id").loc[sample["run_id"], ["label", "decoy_match"]].reset_index()
    ref = ref.rename(columns={"label": "ref_label", "decoy_match": "ref_decoy"})
    return t, g, sample, design, ref


def test_design_meets_registered_minima(sim):
    _, g, sample, design, _ = sim
    pool = la.audit_pool(g)
    n = sample.groupby(["model", "cls"]).size()
    N = pool.groupby(["model", "cls"]).size()
    for m in sorted(pool["model"].unique()):
        for c, k in la.PER_MODEL_MIN:
            assert n.get((m, c), 0) >= min(k, N.get((m, c), 0)), (m, c)
        for cell in la.CELLS:
            cn = int((sample["model"].eq(m) & sample["cell"].eq(cell)).sum())
            assert cn >= min(la.CELL_MIN, int((pool["model"].eq(m) & pool["cell"].eq(cell)).sum()))
    for c, k in la.OVERALL_MIN:
        assert int((sample["cls"] == c).sum()) >= min(k, int((pool["cls"] == c).sum()))
    h1t = pool[(pool["cell"] == "A1vi_conflict") & (pool["sub"] == "h1") & pool["cls"].isin(["L4", "D"])]
    got = sample[(sample["cell"] == "A1vi_conflict") & (sample["sub"] == "h1") & sample["cls"].isin(["L4", "D"])]
    if len(h1t) <= la.H1_TARGET_MAX:
        assert set(got["run_id"]) == set(h1t["run_id"])                 # census of label 4 and decoy on H1
    else:
        assert len(got) >= la.H1_TARGET_MAX
    cs = sample.groupby(["model", "cell", "cls"]).size()
    cN = pool.groupby(["model", "cell", "cls"]).size()
    assert all(cs.get(k, 0) >= min(la.STRATUM_MIN, v) for k, v in cN.items())
    assert (design["n_h"] <= design["N_h"]).all()
    assert sample["run_id"].is_unique


def test_design_is_seeded():
    _, g = _noisy(3)
    a, _ = la.draw_label_audit(g, seed=11)
    b, _ = la.draw_label_audit(g, seed=11)
    c, _ = la.draw_label_audit(g, seed=12)
    assert a["run_id"].tolist() == b["run_id"].tolist()
    assert set(a["run_id"]) != set(c["run_id"])
    with pytest.raises(TypeError):
        la.draw_label_audit(g)                                         # the seed must be given


def test_large_h1_target_is_capped():
    _, g = _noisy(5)
    pool = la.audit_pool(g)
    d = la.audit_design(pool, h1_target_max=20, h1_target_decoy_max=5)
    t = d[(d["cell"] == "A1vi_conflict") & (d["sub"] == "h1") & d["cls"].isin(["L4", "D"])]
    assert t.loc[t["cls"] == "D", "reasons"].str.contains("h1_target").any()
    assert int(t.loc[t["cls"] == "D", "n_h"].sum()) >= 5


def test_corrected_estimates_recover_truth(sim):
    t, g, sample, _, ref = sim
    true, naive = _truth(t), _truth(g)
    res = la.corrected_estimates(g, sample, ref, n_boot=600, seed=1)
    se_a = la.audit_only_se(g, sample, ref, n_boot=600, seed=2)
    c = res["h1"]["pooled"]["corrected"]
    assert se_a["delta"] == pytest.approx(c["delta"]["estimate"])
    # naive machinery reproduces the registered estimator on the grader labels
    assert res["h1"]["pooled"]["naive"]["delta"]["estimate"] == pytest.approx(naive["delta"])
    assert abs(c["delta"]["estimate"] - true["delta"]) <= 2 * se_a["se"]
    assert abs(naive["delta"] - true["delta"]) > 2 * se_a["se"]        # the noise is large enough to matter
    assert abs(c["pi_f"]["estimate"] - true["pi_f"]) <= 2 * c["pi_f"]["se"]
    assert abs(c["delta"]["estimate"] - true["delta"]) <= 2 * c["delta"]["se"]
    assert c["delta"]["ci_lo"] <= true["delta"] <= c["delta"]["ci_hi"]
    for m, r in res["h3"].items():
        assert abs(r["corrected"]["estimate"] - true["r"][m]) <= 2 * r["corrected"]["se"]
    h4 = res["h4"]["corrected"]
    assert abs(h4["log_rr"] - np.log(true["rr"])) <= 2 * h4["se_log"]
    # worst case lies on the unfavourable side of the corrected value
    assert res["h1"]["pooled"]["worst_case"]["delta"] <= c["delta"]["estimate"]
    assert res["h4"]["worst_case"]["rr"] <= h4["rr"]
    assert res["n_strata_identity"] == 0


def test_ppv_sensitivity_and_cp_weighted(sim):
    t, g, sample, _, ref = sim
    tab = la.ppv_sensitivity(g, sample, ref, ppv_min=0.85)
    row = tab[(tab["scope"] == "pooled") & (tab["flag"] == "label4") & (tab["measure"] == "PPV")
              & (tab["where"] == "all cells")].iloc[0]
    pool = la.audit_pool(g)
    tr = t.set_index("run_id").loc[pool["run_id"]]
    true_ppv = float((tr["label"].to_numpy() == 4)[pool["cls"].to_numpy() == "L4"].mean())
    assert row["lo"] <= true_ppv <= row["hi"]
    h1 = tab[(tab["flag"] == "label4") & (tab["where"] == "H1 set") & (tab["measure"] == "PPV")]
    assert h1["below_threshold"].dtype == bool
    sens = tab[(tab["scope"] == "pooled") & (tab["flag"] == "label4") & (tab["measure"] == "sensitivity")
               & (tab["where"] == "all cells")].iloc[0]
    true_sens = float((pool["cls"].to_numpy() == "L4")[tr["label"].to_numpy() == 4].mean())
    assert sens["lo"] <= true_sens <= sens["hi"]
    # equal weights: exactly the registered design-effect Clopper-Pearson interval
    y = np.array([1, 0, 1, 1, 0, 1, 1, 1])
    cl = np.array(["a", "a", "b", "b", "c", "c", "d", "d"])
    r = la.cp_weighted(y, np.ones(8), cl)
    k = pd.Series(y).groupby(cl).sum().to_numpy()
    ref_cp = cf.cp_design_effect(k, np.full(4, 2.0))
    assert (r["lo"], r["hi"]) == pytest.approx((ref_cp["lo"], ref_cp["hi"]))
    rw = la.cp_weighted(y, np.array([1, 1, 2, 2, 1, 1, 3, 3.0]), cl)
    assert 0 <= rw["lo"] <= rw["est"] <= rw["hi"] <= 1


def test_a2_table_and_sheet(sim):
    _, g, sample, _, ref = sim
    tab = la.a2_signal_error_table(g, sample, ref)
    assert set(tab["group"]) <= {"agree", "disagree"} and (tab["weighted_n"] > 0).all()
    g2 = g.assign(raw_output="Đoạn trả lời.\nNGUỒN: [P1]\nĐÁP ÁN: 5 ngày", atom_id=g["atom_id"])
    atoms = {a: {"vn": [{"text": "5 ngày"}], "foreign": [], "superseded": [], "decoy": [], "unit": "day"}
             for a in g2["atom_id"].unique()}
    qs = {q: {"text": "câu hỏi"} for q in g2["question_id"]}
    items, key = la.audit_sheet(sample.head(20), g2, atoms, qs)
    assert len(items) == 20 and sorted(key) == list(range(1, 21))
    for it in items:
        assert not ({"model", "condition", "label", "cls", "decoy_match"} & set(it))
        assert "NGUỒN" not in it["output"]


def test_missing_reference_label_is_an_error(sim):
    _, g, sample, _, ref = sim
    with pytest.raises(ValueError):
        la.corrected_estimates(g, sample, ref.iloc[1:], n_boot=10)


def test_ppv_threshold_defaults_to_registered_gv_lcl_min(sim):
    import yaml

    from vnsoc.paths import paths

    _, g, sample, _, ref = sim
    cfg = yaml.safe_load((paths().configs / "project.yaml").read_text(encoding="utf-8"))
    tab = la.ppv_sensitivity(g, sample, ref)
    assert set(tab["threshold"].dropna()) == {float(cfg["registered"]["gv_lcl_min"])}


def test_tipping_points_are_consistent(sim):
    # review M2 round 2 (rev-methods#2): the tipping points replace the worst-case bound in reporting
    t, g, sample, _, ref = sim
    res = la.corrected_estimates(g, sample, ref, n_boot=400, seed=3)
    tp = res["h1"]["pooled"]["tipping"]
    c = res["h1"]["pooled"]["corrected"]["delta"]
    p, q = tp["ppv_l4"], tp["decoy_miss"]
    assert 0.0 <= p["audit"] <= 1.0 and 0.0 <= q["audit"] <= 1.0
    if c["estimate"] > 0:                       # Delta > 0 at the audit's own calibration
        assert p["p_point"] is None or p["p_point"] <= p["audit"] + 1e-9
        assert q["q_point"] is None or q["q_point"] >= q["audit"] - 1e-9
    if c["ci_lo"] > 0:                          # the lower limit is positive: the tipping values bracket the audit
        assert p["p_lower"] is None or p["p_lower"] <= p["audit"] + 0.02
        assert q["q_lower"] is None or q["q_lower"] >= q["audit"] - 0.02
    # the lower limit needs a higher PPV / lower miss rate than the point estimate
    if p["p_point"] is not None and p["p_lower"] is not None:
        assert p["p_lower"] >= p["p_point"] - 1e-6
    if q["q_point"] is not None and q["q_lower"] is not None:
        assert q["q_lower"] <= q["q_point"] + 1e-6


def test_tipping_points_closed_form():
    # one H1 cell, two strata: L4 (A=10 answers) and L5 (A=10); K = A (k = 1); no bootstrap spread
    A0 = np.array([10.0, 10.0])
    K0 = A0.copy()
    mu = np.array([[0.8, 0.0, 0, 0, 1], [0.0, 0.1, 0, 0, 1]])      # E[F|L4] 0.8, E[D|L5] 0.1
    TA, TK = A0[None, :].repeat(5, 0), K0[None, :].repeat(5, 0)
    tp = la.tipping_points(A0, K0, TA, TK, mu, mu[None].repeat(5, 0), np.ones(2), np.array([1.0, 0.0]),
                           np.array([0.0, 0.0]))
    # Delta(p) = (10 p - 10*0.1)/20 = 0 at p = 0.1 ; Delta(q) = (10*0.8 - 20 q)/20 = 0 at q = 0.4
    assert tp["ppv_l4"]["p_point"] == pytest.approx(0.1) and tp["ppv_l4"]["p_lower"] == pytest.approx(0.1, abs=1e-3)
    assert tp["decoy_miss"]["q_point"] == pytest.approx(0.4) and tp["decoy_miss"]["q_lower"] == pytest.approx(0.4, abs=1e-3)
    assert tp["ppv_l4"]["audit"] == pytest.approx(0.8)


# ------------------------------------------------------------------ Claude stratum (Addendum 4 §7)
def _claude_frame(seed: int = 3):
    t, g = _noisy(seed)
    names = {m: c for m, c in zip(sorted(g["model"].unique()), ("claude_haiku_5_5", "claude_sonnet_5_5", None))}
    g = g[g["model"].map(names).notna()].copy()
    t = t.loc[g.index].copy()
    g["model"] = g["model"].map(names)
    t["model"] = g["model"]
    g["temperature"] = np.nan                       # provider default decoding
    return t, g


def test_claude_audit_design_sizes_and_minimums():
    _, g = _claude_frame()
    pool = la.audit_pool(g)
    sample, design = la.draw_claude_audit(g)
    for m, d in design.groupby("model"):
        assert d["n_h"].sum() == min(la.CLAUDE_PER_MODEL, d["N_h"].sum())
        assert (d["n_h"] >= np.minimum(la.CLAUDE_CLASS_MIN, d["N_h"])).all() and (d["n_h"] <= d["N_h"]).all()
    assert len(sample) == design["n_h"].sum() and sample["run_id"].is_unique
    assert set(sample["run_id"]) <= set(pool["run_id"])
    assert np.isclose(sample.groupby("model")["weight"].sum().to_numpy(),
                      design.groupby("model")["N_h"].sum().to_numpy()).all()       # weights add up to the pool
    again, _ = la.draw_claude_audit(g)
    other, _ = la.draw_claude_audit(g, seed=la.CLAUDE_AUDIT_SEED + 1)
    assert again["run_id"].tolist() == sample["run_id"].tolist() and other["run_id"].tolist() != sample["run_id"].tolist()


def test_claude_audit_census_when_small():
    _, g = _claude_frame()
    small = la.audit_pool(g).groupby("model").head(12)
    sample, design = la.draw_claude_audit(g[g["run_id"].isin(small["run_id"])])
    assert (design["n_h"] == design["N_h"]).all() and len(sample) == len(small)


def test_claude_audit_summary_recovers_agreement():
    t, g = _claude_frame()
    sample, _ = la.draw_claude_audit(g)
    ref = t.set_index("run_id").loc[sample["run_id"], ["label", "decoy_match"]].reset_index()
    ref = ref.rename(columns={"label": "ref_label", "decoy_match": "ref_decoy"})
    s = la.claude_audit_summary(sample, ref)
    assert set(s["measure"]) == {"agreement", "PPV_label4", "PPV_decoy"}
    perfect = la.claude_audit_summary(sample, sample.assign(
        ref_label=np.where(sample["cls"].eq("D"), 5, sample["cls"].str[1:].replace({"": "5"})).astype(int),
        ref_decoy=sample["cls"].eq("D"))[["run_id", "ref_label", "ref_decoy"]])
    assert (perfect.loc[perfect["measure"] == "agreement", "estimate"] == 1).all()
    with pytest.raises(ValueError):
        la.claude_audit_summary(sample, ref.iloc[1:])
