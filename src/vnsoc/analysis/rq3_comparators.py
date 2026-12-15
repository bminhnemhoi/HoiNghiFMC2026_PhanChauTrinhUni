"""RQ3 comparators of the preregistration (§5.1.7, "Comparators", descriptive).

1 no abstention; 2 serve only the agreement group; 3 single-group Learn-then-Test (G = 1, level delta) with its
violation rate inside the disagreement group; 4 conformal risk control on the joint loss E*1{answered} at level 0.10
(Angelopoulos et al., arXiv 2208.02814); 5 grouping by guideline specialty, same bounds and Learn-then-Test with
delta/(G_spec*K).

Everything upstream is the registered code and is not refitted: the served answers (confirmatory.rq3_frame), the frozen
split, the score c(x) (confirmatory.rq3_scores) and the bounds (confirmatory._bounds_and_ltt). Policies are judged on
the test split. Re-randomisations redraw the calibration and test halves exactly as confirmatory.rq3_rerandomise.
Comparator 5 uses a specialty map written after the outputs existed (configs/rq3_specialty.yaml, D96): post hoc."""
from __future__ import annotations

from collections.abc import Mapping, Sequence

import numpy as np
import pandas as pd

from vnsoc import ltt
from vnsoc.analysis import confirmatory as cf

CRC_LEVEL = 0.10


def inputs(df: pd.DataFrame, *, model: str, language: str = "vi") -> dict:
    """Arrays of the registered RQ3 analysis of one model: score, error, signal group, atom, guideline, split."""
    smap = dict(zip(df["atom_id"].astype(str), df["split"]))
    d, n_abst = cf.rq3_frame(df, model=model, language=language)
    sp = d["atom_id"].astype(str).map(smap).to_numpy(dtype=object)
    if not np.isin(sp, ["ref", "cal", "test"]).all():
        raise ValueError("RQ3: every served answer needs a frozen split")
    return {"s": cf.rq3_scores(d, sp), "e": d["E"].to_numpy(dtype=int), "g": d["group_signal"].to_numpy(dtype=object),
            "atoms": d["atom_id"].to_numpy(dtype=object), "guideline": d["guideline"].astype(str).to_numpy(),
            "sp": sp, "n_self_abstain": n_abst}


def outcome(e, g, pool, ans) -> dict:
    """Coverage, selective risk, joint loss and the same inside the disagreement group, on the rows of `pool`."""
    def risk(m):
        return float(e[m].mean()) if m.any() else float("nan")
    dis = pool & (g == "disagree")
    return {"n": int(pool.sum()), "answered": int((pool & ans).sum()),
            "coverage": float(ans[pool].mean()), "risk": risk(pool & ans),
            "joint_loss": float((e * ans)[pool].mean()),
            "coverage_disagree": float(ans[dis].mean()) if dis.any() else float("nan"), "risk_disagree": risk(dis & ans)}


def crc_threshold(s_cal, e_cal, level: float = CRC_LEVEL) -> float:
    """Smallest lambda with (sum of E*1{s >= lambda} + 1)/(n + 1) <= level (loss bounded by B = 1); the joint loss does
    not increase with lambda. +inf (answer nothing) when no finite threshold qualifies."""
    s, e = np.asarray(s_cal, float), np.asarray(e_cal, int)
    for lam in np.concatenate([[-np.inf], np.unique(s)]):
        if (int(e[s >= lam].sum()) + 1) / (len(s) + 1) <= level:
            return float(lam)
    return float("inf")


def single_group_ltt(s, e, atoms, sp, *, delta: float = cf.RQ3_DELTA) -> tuple[float, float]:
    """Learn-then-Test with one group at level delta: (lambda_hat, alpha used). DR4 applies to the calibration count."""
    ref, cal = sp == "ref", sp == "cal"
    one = np.full(len(s), "all", dtype=object)
    alpha = cf._alpha_by_group({"all": len(set(atoms[cal]))}, cf.RQ3_ALPHA, cf.RQ3_ALPHA_FALLBACK,
                               cf.RQ3_MIN_CAL_ATOMS)["all"]
    lam = ltt.ltt_thresholds(s[cal], e[cal], one[cal], ltt.make_grids(s[ref], one[ref]), alpha=alpha, delta=delta)["all"]
    return float(lam), alpha


def specialty_of(guideline: Sequence[str], groups: Mapping[str, Sequence[str]]) -> np.ndarray:
    """Specialty of every answer; a guideline listed twice or not at all is an error."""
    inv: dict[str, str] = {}
    for name, docs in groups.items():
        for doc in docs:
            if doc in inv:
                raise ValueError(f"guideline {doc} is in two specialty groups")
            inv[doc] = name
    miss = sorted(set(guideline) - set(inv))
    if miss:
        raise ValueError(f"guidelines without a specialty group: {miss}")
    return np.array([inv[x] for x in guideline], dtype=object)


def specialty(x: dict, groups: Mapping[str, Sequence[str]], sp=None) -> dict:
    """Comparator 5: registered bounds and Learn-then-Test with the specialty as the group (G_spec groups present)."""
    sp = x["sp"] if sp is None else sp
    spec = specialty_of(x["guideline"], groups)
    present = tuple(sorted(set(spec)))
    _, rows, lt, _ = cf._bounds_and_ltt(x["s"], x["e"], spec, x["atoms"], sp, coverages=cf.RQ3_COVERAGES,
                                        delta=cf.RQ3_DELTA, alpha=cf.RQ3_ALPHA, alpha_fallback=cf.RQ3_ALPHA_FALLBACK,
                                        min_cal_atoms=cf.RQ3_MIN_CAL_ATOMS, groups=present)
    lam = np.array([lt[k]["threshold"] for k in spec], dtype=float)
    return {"groups": present, "bounds": rows, "ltt": lt, "answered": x["s"] >= lam,
            "any_bound_violation_pool": any(r["violation_pool"] for r in rows)}


def comparators(x: dict, groups: Mapping[str, Sequence[str]]) -> dict:
    """The five comparators on the frozen split, judged on the test answers."""
    s, e, g, sp = x["s"], x["e"], x["g"], x["sp"]
    cal, test = sp == "cal", sp == "test"
    lam3, a3 = single_group_ltt(s, e, x["atoms"], sp)
    lam4 = crc_threshold(s[cal], e[cal])
    sg = specialty(x, groups)
    out = {
        "1_no_abstention": outcome(e, g, test, np.ones(len(s), bool)),
        "2_agreement_only": outcome(e, g, test, g == "agree"),
        "3_single_group_ltt": {**outcome(e, g, test, s >= lam3), "alpha": a3, "certified": bool(np.isfinite(lam3))},
        "4_conformal_risk_control": {**outcome(e, g, test, s >= lam4), "level": CRC_LEVEL,
                                     "feasible": bool(np.isfinite(lam4))},
        "5_specialty_groups": {**outcome(e, g, test, sg["answered"]), "G": len(sg["groups"]),
                               "certified_groups": [k for k in sg["groups"] if sg["ltt"][k]["certified"]],
                               "groups": {k: {**{f: v for f, v in sg["ltt"][k].items() if f != "threshold"},
                                              "bounds": [{f: r[f] for f in ("coverage_target", "n", "k", "empirical", "U")}
                                                         for r in sg["bounds"] if r["group"] == k]}
                                          for k in sg["groups"]}},
    }
    return out


def rerandomised(x: dict, groups: Mapping[str, Sequence[str]], *, n: int = cf.RQ3_RERANDOMISATIONS,
                 seed: int = cf.SPLIT_SEED) -> dict:
    """Violation frequencies over n redraws of the calibration and test halves (reference split, score fixed).
    Comparator 3: risk of the answered pool above alpha, overall and inside the disagreement group; draws that certify
    nothing answer nothing and cannot violate. Comparator 4: mean test joint loss (its guarantee is in expectation).
    Comparator 5: any specialty bound below the pool risk."""
    s, e, g, atoms = x["s"], x["e"], x["g"], x["atoms"]
    nonref = x["sp"] != "ref"
    dis = nonref & (g == "disagree")
    cert = v_all = v_dis = v5 = 0
    joint, cover = [], []
    for i in range(n):
        sp = x["sp"].copy()
        cal = ltt.split_by_atom(atoms[nonref].astype(str), frac_cal=0.5, seed=[seed, 1, i])
        sp[np.flatnonzero(nonref)] = np.where(cal, "cal", "test")
        lam, alpha = single_group_ltt(s, e, atoms, sp)
        if np.isfinite(lam):
            cert += 1
            a, b = nonref & (s >= lam), dis & (s >= lam)
            v_all += bool(a.any() and e[a].mean() > alpha)
            v_dis += bool(b.any() and e[b].mean() > alpha)
        c, t = sp == "cal", sp == "test"
        ans = s >= crc_threshold(s[c], e[c])
        joint.append(float((e * ans)[t].mean()))
        cover.append(float(ans[t].mean()))
        v5 += specialty(x, groups, sp)["any_bound_violation_pool"]
    return {"n": n, "ltt1_certified_rate": cert / n, "ltt1_violation_rate": v_all / n,
            "ltt1_violation_rate_disagree": v_dis / n, "crc_mean_joint_loss": float(np.mean(joint)),
            "crc_mean_coverage": float(np.mean(cover)), "specialty_bound_violation_rate": v5 / n}


def run(df: pd.DataFrame, groups: Mapping[str, Sequence[str]], *, model: str, language: str = "vi",
        n_rerandomise: int = cf.RQ3_RERANDOMISATIONS) -> dict:
    x = inputs(df, model=model, language=language)
    out = {"model": model, "language": language,
           "n_rows": {k: int((x["sp"] == k).sum()) for k in ("ref", "cal", "test")},
           "policies": comparators(x, groups)}
    if n_rerandomise:
        out["rerandomised"] = rerandomised(x, groups, n=n_rerandomise)
    return out
