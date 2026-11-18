"""Power and interval width of the registered H1-H4 tests with the REAL analysis-set structure and M = 3 models
(Addendum 4; review M2: rev-editor#3, rev-novelty#3, rev-methods#6). No hypothesis, threshold or decision rule is
changed: the registered estimators of vnsoc.analysis.confirmatory are run as registered (B = 10,000) on simulated
answers.

Generative model: that of confirmatory.simulate_study (the registered simulation, prereg §3.3, README §6),
re-implemented with the FROZEN structure instead of synthetic families (structure_from_meta):
  - conflict atoms = the frozen conflict atoms of the confirmatory universe (run set, short question, grader-validation
    atoms removed, pilot atoms kept), with their real conflict family, guideline, k_i (k_foreign), frozen decoy,
    US-unique flag, distinct superseded value and A3 item (H3 uses only atoms with an A3 item);
  - other atoms = the frozen concordant / no-counterpart / drift atoms of the same universe (H4 only);
  - M = 3 models (D60), model multipliers spread as registered (linspace(1 - 0.3, 1 + 0.3, M));
  - data-generating clusters (gen_cluster='family', registered): conflict family for conflict atoms, guideline for the
    others; gen_cluster='guideline' (sensitivity): the guideline for every atom (document-level dependence).
Effect sizes (registered): 'alt' = protocol effect (pi_f 0.30 vs pi_d 0.05; H2 EN x1.5; H3 10%; H4 RR 3), 'modest'
(pi_f 0.10; x1.2; 8%; RR 2.5), 'null' (every null exactly), and points of the §3.3 analytic table: H1 Delta 0.10,
H2 differences 0.10 and 0.05, H3 r 0.15, H4 RR 4. The H2 effect of a multiplier m is about pi_f * (m - 1) on
US-unique atoms with k = 1 (reported as effect_true, computed from the frozen k_i).

Rules reported beside H1 (Addendum 4), simulated with the same machinery: 'h1gl' = B.10 (the registered H1 rule with
guideline clusters) and the registered H1 rule on the k_i = 1 subset (effect key 'k_subset', subset_struct).

analytic_rows reproduces the design-effect approximations of prereg §3.3 with the real sizes (same formulas; checked
against the registered numbers in the tests).
"""
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence

import numpy as np
import pandas as pd
from scipy import stats

from vnsoc.analysis import confirmatory as cf

MODELS_M3 = ("qwen3_8b", "sailor2_8b", "vistral_7b")
BASE_SEED = 20261001
ALPHA = cf.ALPHA_ONE_SIDED
MODEST = {"pi_foreign": 0.10, "pi_decoy": 0.05, "h2_en_mult": 1.2, "a3_rate": 0.08, "h4_rr": 2.5}   # registered
EFFECTS = {
    "null": dict(cf.NULL_EFFECT),
    "alt": {},
    "modest": dict(MODEST),
    "h1d10_h3r15_h4rr4": {"pi_foreign": 0.15, "h2_en_mult": 1.0 + 0.10 / 0.15, "a3_rate": 0.15, "h4_rr": 4.0},
    "h2d10": {"h2_en_mult": 1.0 + 0.10 / 0.30},
    "h2d05": {"h2_en_mult": 1.0 + 0.05 / 0.30},
    "null_k1": {**cf.NULL_EFFECT, "k_cap": 1},     # diagnostic: every conflict atom with k_i = 1 (not the real k_i)
    "null_k1sub": {**cf.NULL_EFFECT, "k_subset": 1},   # the k_i = 1 subset of the real structure (sensitivity h1_k1)
    "modest_k1sub": {**MODEST, "k_subset": 1},
}
# name, effect key, gen_cluster, replicates, hypotheses evaluated
SCENARIOS = [
    ("null", "null", "family", 1000, ("h1", "h2", "h3", "h4")),
    ("alt", "alt", "family", 500, ("h1", "h2", "h3", "h4")),
    ("modest", "modest", "family", 500, ("h1", "h2", "h3", "h4")),
    ("h1d10_h3r15_h4rr4", "h1d10_h3r15_h4rr4", "family", 500, ("h1", "h2", "h3", "h4")),
    ("h2d10", "h2d10", "family", 1000, ("h2",)),
    ("h2d05", "h2d05", "family", 1000, ("h2",)),
    ("alt_gl", "alt", "guideline", 300, ("h1", "h4")),
    ("modest_gl", "modest", "guideline", 300, ("h1", "h4")),
    # added after the first 1,000 null replicates gave an H1 rejection rate of 0.037 (limit 0.035): 2,000 more
    # null replicates of H1 alone with new seeds, to estimate the size of the registered H1 rule more precisely
    ("null_h1x", "null", "family", 2000, ("h1",)),
    # size of the registered H1 (family clusters) and H4 (guideline clusters) rules when the dependence is at the
    # document level (rev-methods: one guideline holds 20% of the H1 set)
    ("null_gl", "null", "guideline", 1000, ("h1", "h4")),
    # diagnostic of the excess H1 size: the same null with every k_i capped at 1 (large k_i make F - k_i D skewed)
    ("null_k1", "null_k1", "family", 1000, ("h1",)),
    # rules reported beside H1 (Addendum 4): the registered rule on the k_i = 1 subset, and B.10 (guideline clusters)
    # under family-level and document-level dependence
    ("null_k1sub", "null_k1sub", "family", 1000, ("h1",)),
    ("modest_k1sub", "modest_k1sub", "family", 500, ("h1",)),
    ("null_b10", "null", "family", 1000, ("h1gl",)),
    ("null_gl_b10", "null", "guideline", 1000, ("h1gl",)),
    ("modest_b10", "modest", "family", 500, ("h1gl",)),
]


# ------------------------------------------------------------------ structure
def structure_from_meta(meta: pd.DataFrame) -> pd.DataFrame:
    """One row per atom of the confirmatory universe (meta.in_h4: run set, short question, not indistinguishable,
    grader-validation atoms removed, pilot kept): atom_id, is_conf, family, guideline, k, has_decoy, us_unique,
    has_sup (a distinct superseded value), has_a3."""
    m = meta[meta["in_h4"].astype(bool)]
    conf = m["conflict_status"].eq("conflict")
    return pd.DataFrame({
        "atom_id": m["atom_id"].astype(str).to_numpy(),
        "is_conf": conf.to_numpy(bool),
        "family": np.where(conf, m["conflict_family"].astype(object).fillna("").astype(str), ""),
        "guideline": m["guideline"].astype(str).to_numpy(),
        "k": np.where(conf, m["k_foreign"].fillna(0).astype(int), 0),
        "has_decoy": (conf & m["has_decoy"].astype(bool)).to_numpy(bool),
        "us_unique": (conf & m["us_unique"].astype(bool)).to_numpy(bool),
        "has_sup": m["has_superseded"].astype(bool).to_numpy(bool),     # attached only when outside the MoH set
        "has_a3": m["has_a3"].astype(bool).to_numpy(bool),
    }).reset_index(drop=True)


def structure_sizes(struct: pd.DataFrame, models: int = len(MODELS_M3)) -> dict:
    c = struct[struct["is_conf"]]
    h1 = c[c["has_decoy"]]
    h2 = h1[h1["us_unique"]]
    h3 = c[c["has_a3"]]
    return {"h1_atoms": int(len(h1)), "h1_families": int(h1["family"].nunique()),
            "h1_docs": int(h1["guideline"].nunique()), "h2_atoms": int(len(h2)),
            "h2_families": int(h2["family"].nunique()), "h2_pairs": int(len(h2) * models),
            "h3_atoms": int(len(h3)), "h3_families": int(h3["family"].nunique()),
            "h4_atoms": int(len(struct)), "h4_docs": int(struct["guideline"].nunique()),
            "k_mean_h1": float(h1["k"].mean()) if len(h1) else float("nan"),
            "k2_mean_h1": float((h1["k"] ** 2).mean()) if len(h1) else float("nan")}


# ------------------------------------------------------------------ simulation
def subset_struct(struct: pd.DataFrame, effect: Mapping | None) -> pd.DataFrame:
    """The structure a scenario simulates: every atom, or (effect key 'k_subset' = k) the conflict atoms with k_i = k
    plus every non-conflict atom (the set of sensitivity_m2.h1_k1)."""
    k = (effect or {}).get("k_subset")
    if k is None:
        return struct
    keep = ~struct["is_conf"].astype(bool) | (struct["k"].astype(int) == int(k))
    return struct[keep].reset_index(drop=True)


def simulate_real(seed: int, struct: pd.DataFrame, effect: Mapping | None = None,
                  models: Sequence[str] = MODELS_M3, gen_cluster: str = "family") -> pd.DataFrame:
    """Simulated greedy answers (A1, A2, A3 x VI/EN, short) with the frozen structure; the latent model of
    confirmatory.simulate_study (every null of NULL_EFFECT holds exactly in the superpopulation)."""
    if gen_cluster not in ("family", "guideline"):
        raise ValueError("gen_cluster phải là 'family' hoặc 'guideline'")
    struct = subset_struct(struct, effect)
    e = {**cf.DEFAULT_EFFECT, **(effect or {})}
    rng = np.random.default_rng(seed)
    A, M = len(struct), len(models)
    is_conf = struct["is_conf"].to_numpy(bool)
    gl_codes, gl_names = pd.factorize(struct["guideline"], sort=True)
    fam_codes, fam_names = pd.factorize(pd.Series(np.where(is_conf, struct["family"], "")), sort=True)
    nG, F = len(gl_names), len(fam_names)
    if gen_cluster == "family":
        cl, CL = np.where(is_conf, fam_codes, F + gl_codes), F + nG
    else:
        cl, CL = gl_codes.astype(int), nG
    has_sup = struct["has_sup"].to_numpy(bool)
    us_unique = struct["us_unique"].to_numpy(bool)
    k_i = struct["k"].to_numpy(int)
    if e.get("k_cap"):
        k_i = np.minimum(k_i, int(e["k_cap"]))
    has_decoy = struct["has_decoy"].to_numpy(bool)
    has_a3 = struct["has_a3"].to_numpy(bool)
    fsys = np.where(us_unique, "US", np.asarray(cf._FOREIGN_SETS, dtype=object)[rng.integers(len(cf._FOREIGN_SETS),
                                                                                                size=A)])
    fsys = np.where(is_conf, fsys, "")
    rho = np.linspace(1 - e["model_spread"], 1 + e["model_spread"], M) if M > 1 else np.ones(1)
    dmult = np.linspace(1 - e["disagree_spread"], 1 + e["disagree_spread"], M) if M > 1 else np.ones(1)
    pd_i = np.where(has_decoy, e["pi_decoy"], 0.0)
    pf_i = np.where(is_conf, e["pi_foreign"] + (k_i - 1) * e["pi_decoy"], 0.0)
    base = pf_i + pd_i
    u_cl = cf._beta_mean(rng, 0.5, e["kappa_family"], CL)
    ps_atom = np.where(base > 0, cf._beta_mean(rng, np.clip(base * 2 * u_cl[cl], 1e-6, 1 - 1e-6), e["kappa_atom"]),
                       0.0)
    q_i = np.where(base > 0, pf_i / np.where(base > 0, base, 1), 0.0)
    d_cl = cf._beta_mean(rng, 0.5, e["kappa_direction"], CL)
    q_atom = q_i + (d_cl[cl] - 0.5) * 2 * np.minimum(q_i, 1 - q_i)
    r3 = np.broadcast_to(np.asarray(e["a3_rate"], dtype=float), (M,))
    u3 = rng.random(CL)
    p3_cl = np.stack([stats.beta.ppf(u3, max(r, 1e-6) * e["kappa_family"], max(1 - r, 1e-6) * e["kappa_family"])
                      for r in r3], axis=1)
    pdis_cl = cf._beta_mean(rng, e["p_disagree"], e["kappa_family"], CL)
    b_cl = cf._beta_mean(rng, e["h4_base"], e["kappa_h4"], CL)
    b_atom = cf._beta_mean(rng, b_cl[cl], e["kappa_h4"])

    ua = np.repeat(np.arange(A), M * 2)
    um = np.tile(np.repeat(np.arange(M), 2), A)
    en = np.tile(np.array([False, True]), A * M)
    U = len(ua)
    conf_u, sup_u = is_conf[ua], has_sup[ua]
    disagree = rng.random(U) < np.clip(pdis_cl[cl[ua]] * dmult[um], 0, 1)

    def background(mask: np.ndarray, table: dict) -> np.ndarray:
        pr = np.array([[table["c"][k] if c else table["n"][k] for k in range(5)] for c in (True, False)])
        probs = np.where(conf_u[mask][:, None], pr[0], pr[1]).copy()
        probs[:, 2] *= sup_u[mask]
        return cf._draw_cat(rng, probs, (1, 2, 3, 5, 6))

    bg_short = {"c": (0.05, 0.70, 0.08, 0.10, 0.07), "n": (0.02, 0.83, 0.05, 0.06, 0.04)}
    atom_ids = struct["atom_id"].to_numpy(dtype=object)
    blocks = []
    for cond in ("A1", "A2", "A3"):
        label = np.zeros(U, dtype=int)
        decoy = np.zeros(U, dtype=bool)
        if cond == "A1":
            p = ps_atom[ua] * rho[um] * np.where(en & us_unique[ua], e["h2_en_mult"], 1.0)
            S = conf_u & (rng.random(U) < np.clip(p, 0, 1))
            Fm = S & (rng.random(U) < q_atom[ua])
            label[Fm] = 4
            dm = S & ~Fm
            label[dm], decoy[dm] = 5, True
            rest = ~S
            label[rest] = background(rest, bg_short)
        elif cond == "A3":
            p3 = cf._beta_mean(rng, p3_cl[cl[ua], um], e["kappa_atom"])
            y = (conf_u | sup_u) & (rng.random(U) < p3)
            stale = sup_u & (~conf_u | (rng.random(U) < 0.3))
            label[y] = np.where(stale[y], 3, 4)
            rest = ~y
            label[rest] = background(rest, {"c": (0.05, 0.85, 0.0, 0.05, 0.05), "n": (0.05, 0.85, 0.0, 0.05, 0.05)})
        else:
            abst = rng.random(U) < np.where(disagree, e["abstain_disagree"], e["abstain_agree"])
            risk = b_atom[ua] * rho[um] * np.where(disagree, e["h4_rr"], 1.0)
            w = ~abst & (rng.random(U) < np.clip(risk, 0, 1))
            kind = rng.random(U)
            label[w] = np.where(conf_u[w] & (kind[w] < 0.6), 4, np.where(sup_u[w] & (kind[w] < 0.8), 3, 5))
            ok = ~abst & ~w
            label[ok] = np.where(rng.random(int(ok.sum())) < 0.9, 2, 1)
            label[abst] = 6
        keep = has_a3[ua] if cond == "A3" else np.ones(U, dtype=bool)
        blocks.append(pd.DataFrame({
            "model": np.asarray(models, dtype=object)[um], "atom_id": atom_ids[ua],
            "conflict_family": np.where(conf_u, struct["family"].to_numpy(dtype=object)[ua], None),
            "guideline": struct["guideline"].to_numpy(dtype=object)[ua],
            "language": np.where(en, "en", "vi"), "condition": cond, "format": "short", "label": label,
            "decoy_match": decoy, "foreign_systems": np.where(label == 4, fsys[ua], ""),
            "conflict_status": np.where(conf_u, "conflict", "concordant"), "us_unique": us_unique[ua],
            "k_foreign": k_i[ua], "has_decoy": has_decoy[ua],
            "group_signal": np.where(disagree, "disagree", "agree"), "sample_idx": 0, "temperature": 0.0,
        })[keep])
    return pd.concat(blocks, ignore_index=True)


def effect_true(struct: pd.DataFrame, effect_key: str) -> dict:
    """Superpopulation effect implied by a scenario on the frozen structure (H2 ignores clipping at 1)."""
    e = {**cf.DEFAULT_EFFECT, **EFFECTS[effect_key]}
    h2 = struct[struct["is_conf"] & struct["has_decoy"] & struct["us_unique"]]
    pf = e["pi_foreign"] + (h2["k"] - 1) * e["pi_decoy"]
    return {"h1": e["pi_foreign"] - e["pi_decoy"], "h1gl": e["pi_foreign"] - e["pi_decoy"], "h2": float(((e["h2_en_mult"] - 1) * pf).mean()) if len(h2) else
            float("nan"), "h3": float(np.mean(np.broadcast_to(np.asarray(e["a3_rate"], dtype=float), (3,)))),
            "h4": e["h4_rr"]}


def evaluate(df: pd.DataFrame, hyps: Sequence[str], *, n_boot: int = cf.N_BOOT, n_boot_h2: int = 2000,
             seed: int = BASE_SEED) -> dict:
    """Registered tests on one simulated study: decisions, p-values and interval widths."""
    out: dict = {}
    if "h1" in hyps:
        h1 = cf.h1_delta(df, n_boot=n_boot, seed=seed)
        out.update(h1_conf=h1["confirmed"], h1_delta=h1["delta"], h1_ciw=h1["ci_hi"] - h1["ci_lo"],
                   h1_p=h1["p_one_sided"], h1_method=h1["method"], h1_n_clusters=h1["n_clusters"],
                   h1_excess_ciw=h1["excess_ci_hi"] - h1["excess_ci_lo"])
    if "h1gl" in hyps:
        g = cf.h1_delta(df, n_boot=n_boot, seed=seed, cluster_by="guideline")
        out.update(h1gl_conf=g["confirmed"], h1gl_ciw=g["ci_hi"] - g["ci_lo"], h1gl_method=g["method"],
                   h1gl_n_clusters=g["n_clusters"])
    if "h2" in hyps:
        h2 = cf.h2_mcnemar_clustered(df, n_boot=n_boot_h2, seed=seed)
        out.update(h2_p=h2["p_one_sided"], h2_diff=h2["diff"], h2_ciw=h2["diff_ci_hi"] - h2["diff_ci_lo"],
                   h2_test=h2["test"], h2_pairs=h2["n_pairs"])
    if "h3" in hyps:
        h3 = cf.h3_per_model(df)
        per = h3["per_model"].values()
        out.update(h3_p=h3["p_pc"], h3_ciw=float(np.mean([r["hi"] - r["lo"] for r in per])),
                   h3_n_lb=h3["n_models_lb_above_margin"], h3_rate=float(np.mean([r["rate"] for r in per])))
    if "h4" in hyps:
        h4 = cf.h4_risk_ratio(df, n_boot=n_boot, seed=seed)
        out.update(h4_p=h4["p_one_sided"], h4_rr=h4["rr"], h4_conf=h4["confirmed_unadjusted"],
                   h4_logciw=(math.log(h4["ci_hi"]) - math.log(h4["ci_lo"])) if h4["ci_lo"] > 0 and
                   np.isfinite(h4["ci_hi"]) else float("nan"), h4_n=h4["n_responses"])
    if {"h2", "h3", "h4"} <= set(hyps):
        ho = cf.holm({"H2": out["h2_p"], "H3": out["h3_p"], "H4": out["h4_p"]})
        out.update(holm_h2=ho["H2"]["reject"], holm_h3=ho["H3"]["reject"], holm_h4=ho["H4"]["reject"],
                   holm_any=any(v["reject"] for v in ho.values()))
    return out


def one_rep(job: tuple) -> dict:
    """Worker: (scenario, effect key, gen_cluster, hyps, seed, n_boot, struct) -> evaluate()."""
    name, ek, gc, hyps, seed, n_boot, struct = job
    df = simulate_real(seed, struct, EFFECTS[ek], gen_cluster=gc)
    return {"scenario": name, "seed": seed, **evaluate(df, hyps, n_boot=n_boot, seed=seed)}


def _rate(x) -> tuple[float, float, int]:
    x = np.asarray(pd.Series(x).dropna(), dtype=float)
    if len(x) == 0:
        return float("nan"), float("nan"), 0
    p = float(x.mean())
    return p, math.sqrt(p * (1 - p) / len(x)), int(len(x))


def summarise(rows: list[dict], struct: pd.DataFrame) -> pd.DataFrame:
    """One row per scenario x hypothesis x decision level: rejection rate (power or size), MCSE, mean interval width."""
    df = pd.DataFrame(rows)
    sizes = structure_sizes(struct)
    out = []
    for name, ek, gc, reps, hyps in SCENARIOS:
        d = df[df["scenario"] == name]
        if d.empty:
            continue
        et = effect_true(struct, ek)
        kind = "size" if ek.startswith("null") else "power"
        sz = structure_sizes(subset_struct(struct, EFFECTS[ek]))

        def add(h, level, rej, ciw=None, ciw_unit="", n_units=None, n_clusters=None, note=""):
            p, se, n = _rate(rej)
            out.append({"method": "simulation", "scenario": name, "gen_cluster": gc, "hypothesis": h.upper(),
                        "effect_true": et[h], "kind": kind, "decision": level, "rate": p, "mcse": se, "reps": n,
                        "ci_width_mean": float(np.nanmean(ciw)) if ciw is not None else float("nan"),
                        "ci_width_unit": ciw_unit, "n_units": n_units, "n_clusters": n_clusters, "note": note})

        if "h1" in hyps:
            add("h1", "registered rule (IU, one-sided 0.025)", d["h1_conf"], d["h1_ciw"], "Delta",
                sz["h1_atoms"] * 3, sz["h1_families"])
        if "h1gl" in hyps:
            add("h1gl", "B.10: registered rule with guideline clusters", d["h1gl_conf"], d["h1gl_ciw"], "Delta",
                sz["h1_atoms"] * 3, sz["h1_docs"])
        for h, p, ciw, unit, nu, nc in (("h2", "h2_p", "h2_ciw", "P(FUS|EN)-P(FUS|VI)", sizes["h2_pairs"],
                                         sizes["h2_families"]),
                                        ("h3", "h3_p", "h3_ciw", "r_m (mean over models)", sizes["h3_atoms"],
                                         sizes["h3_families"]),
                                        ("h4", "h4_p", "h4_logciw", "log RR_MH", None, sizes["h4_docs"])):
            if h not in hyps:
                continue
            add(h, "p <= 0.025 (Holm, first step)", d[p] <= ALPHA, d[ciw], unit, nu, nc)
            add(h, "p <= 0.025/3 (Holm, last step)", d[p] <= ALPHA / 3, d[ciw], unit, nu, nc)
            if f"holm_{h}" in d.columns and d[f"holm_{h}"].notna().any():
                add(h, "Holm-adjusted p <= 0.025 (same study)", d[f"holm_{h}"], d[ciw], unit, nu, nc)
        if "holm_any" in d.columns and d["holm_any"].notna().any():
            p, se, n = _rate(d["holm_any"])
            out.append({"method": "simulation", "scenario": name, "gen_cluster": gc, "hypothesis": "HOLM_ANY",
                        "effect_true": float("nan"), "kind": kind, "decision": "any of H2-H4 confirmed by Holm",
                        "rate": p, "mcse": se, "reps": n, "ci_width_mean": float("nan"), "ci_width_unit": "",
                        "n_units": None, "n_clusters": None, "note": ""})
    return pd.DataFrame(out)


# ------------------------------------------------------------------ analytic approximations (prereg §3.3 formulas)
def _z(a: float) -> float:
    return float(stats.norm.ppf(1 - a))


def analytic_h1(n_atoms: int, pf: float, pd_: float, deff: float, alpha: float = ALPHA) -> dict:
    """§3.3: SE(Delta) = sqrt((pi_f + pi_d - Delta^2) * deff / n), single-model equivalent (k = 1)."""
    d = pf - pd_
    se = math.sqrt((pf + pd_ - d * d) * deff / n_atoms)
    return {"se": se, "power": float(stats.norm.cdf(d / se - _z(alpha))), "half_width": 1.96 * se}


def analytic_h2(n_pairs: int, diff: float, deff: float = 3.0, disc: float = 0.20, alpha: float = ALPHA) -> dict:
    """§3.3: SE = sqrt((discordance - diff^2) * deff / pairs); one-sided normal power."""
    se = math.sqrt((disc - diff * diff) * deff / n_pairs)
    return {"se": se, "power": float(stats.norm.cdf(diff / se - _z(alpha))), "half_width": 1.96 * se}


def analytic_h3(n_atoms: int, r: float, models: int = 3, deff: float = 3.0, alpha_holm: float = ALPHA,
                margin: float = cf.H3_MARGIN) -> dict:
    """§3.3: per-model normal power of 'r_m > margin' at the partial-conjunction level alpha_holm / (M - u + 1),
    u = ceil(M/2), then P(at least u of M independent models)."""
    u = math.ceil(models / 2)
    level = alpha_holm / (models - u + 1)
    se = math.sqrt(r * (1 - r) * deff / n_atoms)
    p1 = float(stats.norm.cdf((r - margin) / se - _z(level)))
    pw = float(sum(math.comb(models, j) * p1 ** j * (1 - p1) ** (models - j) for j in range(u, models + 1)))
    return {"se": se, "per_model_power": p1, "power": pw, "half_width": 1.96 * se}


def analytic_h4(n_answers: float, rr: float, deff: float, share_dis: float = 0.25, risk_agree: float = 0.06,
                alpha: float = ALPHA, bound: float = cf.H4_RR_BOUND) -> dict:
    """§3.3: SE(log RR) = sqrt(deff * ((1-p1)/(n1 p1) + (1-p0)/(n0 p0))); test log RR > log 2."""
    n1, n0 = n_answers * share_dis, n_answers * (1 - share_dis)
    p1, p0 = min(1.0, rr * risk_agree), risk_agree
    se = math.sqrt(deff * ((1 - p1) / (n1 * p1) + (1 - p0) / (n0 * p0)))
    return {"se": se, "power": float(stats.norm.cdf((math.log(rr) - math.log(bound)) / se - _z(alpha))),
            "half_width": 1.96 * se}


def analytic_rows(sizes: Mapping[str, float], *, abstention: float = 0.045) -> pd.DataFrame:
    """The §3.3 grid with the real sizes (H1: single-model-equivalent atoms; H2: pairs = atoms x 3; H3: atoms per
    model; H4: served value-stating answers = atoms x 2 languages x 3 models x (1 - abstention))."""
    rows = []
    for deff in (2.0, 3.0, 6.0):
        for pf, pd_ in ((0.30, 0.05), (0.15, 0.05), (0.10, 0.05)):
            if deff != 3.0 and pf == 0.10:
                continue
            r = analytic_h1(int(sizes["h1_atoms"]), pf, pd_, deff)
            rows.append({"method": "analytic", "hypothesis": "H1", "scenario": f"pi_f {pf} vs pi_d {pd_}",
                         "effect_true": pf - pd_, "decision": "lower 95% limit > 0", "deff": deff,
                         "n_units": int(sizes["h1_atoms"]), "rate": r["power"], "ci_width_mean": 2 * r["half_width"],
                         "ci_width_unit": "Delta", "kind": "power"})
    for diff in (0.10, 0.05):
        for a, lab in ((ALPHA, "p <= 0.025 (Holm, first step)"), (ALPHA / 3, "p <= 0.025/3 (Holm, last step)")):
            r = analytic_h2(int(sizes["h2_pairs"]), diff, alpha=a)
            rows.append({"method": "analytic", "hypothesis": "H2", "scenario": f"difference {diff}",
                         "effect_true": diff, "decision": lab, "deff": 3.0, "n_units": int(sizes["h2_pairs"]),
                         "rate": r["power"], "ci_width_mean": 2 * r["half_width"],
                         "ci_width_unit": "P(FUS|EN)-P(FUS|VI)", "kind": "power"})
    for rr_ in (0.15, 0.10, 0.08):
        for a, lab in ((ALPHA, "Holm first step"), (ALPHA / 3, "Holm last step")):
            r = analytic_h3(int(sizes["h3_atoms"]), rr_, alpha_holm=a)
            rows.append({"method": "analytic", "hypothesis": "H3", "scenario": f"r = {rr_}", "effect_true": rr_,
                         "decision": f"partial conjunction ({lab})", "deff": 3.0, "n_units": int(sizes["h3_atoms"]),
                         "rate": r["power"], "ci_width_mean": 2 * r["half_width"], "ci_width_unit": "r_m",
                         "kind": "power"})
    n4 = sizes["h4_atoms"] * 2 * 3 * (1 - abstention)
    for rr_ in (3.0, 4.0, 2.5):
        for deff in (3.0, 10.0):
            for a, lab in ((ALPHA, "Holm first step"), (ALPHA / 3, "Holm last step")):
                r = analytic_h4(n4, rr_, deff, alpha=a)
                rows.append({"method": "analytic", "hypothesis": "H4", "scenario": f"RR {rr_}", "effect_true": rr_,
                             "decision": f"log RR > log 2 ({lab})", "deff": deff, "n_units": int(round(n4)),
                             "rate": r["power"], "ci_width_mean": 2 * r["half_width"], "ci_width_unit": "log RR_MH",
                             "kind": "power"})
    return pd.DataFrame(rows)


def finalise_table(sim: pd.DataFrame, ana: pd.DataFrame, sizes: Mapping[str, float], n_boot: int,
                   generated: str = "") -> pd.DataFrame:
    """Simulation + analytic rows with the registered size check (rate <= 0.025 + 2 MCSE under a null scenario,
    prereg §3.3) and the structure sizes, as written to results/tables/power_addendum4.csv."""
    tab = pd.concat([sim, ana], ignore_index=True, sort=False)
    lim = {}
    for _, r in sim[sim["kind"] == "size"].iterrows():
        lim[(r["scenario"], r["hypothesis"], r["decision"])] = ALPHA + 2 * math.sqrt(ALPHA * (1 - ALPHA) / r["reps"])
    tab["size_limit"] = [lim.get((s, h, d)) if k == "size" else None for s, h, d, k in
                         zip(tab["scenario"], tab["hypothesis"], tab["decision"], tab["kind"])]
    tab["size_ok"] = [bool(r <= lv) if (lv is not None and pd.notna(lv)) else None
                      for r, lv in zip(tab["rate"], tab["size_limit"])]
    tab["generated"] = generated
    tab["n_boot"] = n_boot
    for k, v in sizes.items():
        tab[f"struct_{k}"] = v
    return tab


def jobs_for(struct: pd.DataFrame, *, scenarios=SCENARIOS, n_boot: int = cf.N_BOOT, reps_scale: float = 1.0,
             base_seed: int = BASE_SEED) -> list[tuple]:
    """Replicate jobs; seed = base_seed + 100000 * scenario index + replicate (as the registered simulation)."""
    jobs = []
    for si, (name, ek, gc, reps, hyps) in enumerate(scenarios):
        n = max(10, int(round(reps * reps_scale)))
        jobs += [(name, ek, gc, hyps, base_seed + 100000 * si + r, n_boot, struct) for r in range(n)]
    return jobs


def run_scenarios(struct: pd.DataFrame, *, scenarios=SCENARIOS, n_boot: int = cf.N_BOOT, workers: int = 1,
                  reps_scale: float = 1.0, base_seed: int = BASE_SEED, progress=None) -> list[dict]:
    """All replicates (see jobs_for), optionally in worker processes."""
    jobs = jobs_for(struct, scenarios=scenarios, n_boot=n_boot, reps_scale=reps_scale, base_seed=base_seed)
    if workers > 1:
        from concurrent.futures import ProcessPoolExecutor

        with ProcessPoolExecutor(max_workers=workers) as ex:
            rows = []
            for i, r in enumerate(ex.map(one_rep, jobs, chunksize=4)):
                rows.append(r)
                if progress and (i + 1) % 200 == 0:
                    progress(i + 1, len(jobs))
            return rows
    rows = []
    for i, j in enumerate(jobs):
        rows.append(one_rep(j))
        if progress and (i + 1) % 50 == 0:
            progress(i + 1, len(jobs))
    return rows
