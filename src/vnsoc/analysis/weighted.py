"""Inverse-sampling-fraction weighted H4 risk ratio and RQ3 pool risk (EXPLORATORY; Addendum 4, review M2
rev-methods#3).

The registered estimands of H4 and RQ3 are defined on the D30 run set as run, unweighted, exactly as
vnsoc.analysis.confirmatory computes them: conflict atoms are 699 of the 1,446 run-set atoms (48%) but 699 of the
15,141 atoms of the question universe (4.6%). Here every atom is re-weighted by the inverse of its run-set sampling
fraction (data/interim/runset_v1.json, copied to data/frozen when the run set is frozen): weight 1 for the conflict,
indistinguishable and drift atoms (all run), 1/f_g for the stratified random sample of the other atoms of guideline g
(f_g = sampled / available in g). The weighted values refer to a question drawn at random from the frozen universe.
They carry NO certification: the guarantee of RQ3 regime (a) is a finite-population statement about the run set,
and the weighted pool risk is a descriptive companion of the registered violation check.

  rr_mh_weighted(df)          Mantel-Haenszel RR of labels 3-5 (strata model x language) with weighted counts;
                              guideline-clustered bootstrap with the registered interval rule (B = 10,000).
  rq3_weighted_pool(df, model) the registered RQ3 regime-(a) pipeline (frozen split, reference-split score, CP
                              bounds) with the pool (calibration U test) risk computed with and without weights.
"""
from __future__ import annotations

import math
from collections.abc import Iterable, Sequence

import numpy as np
import pandas as pd

from vnsoc import ltt
from vnsoc.analysis import confirmatory as cf

SPLITS = ("ref", "cal", "test")


def ipw_from_runset(atom_ids: Iterable[str], atoms: dict, runset: dict) -> pd.Series:
    """Weight per atom: 1 for run-set atoms outside the 'rest' group, 1/fraction[guideline] for sampled 'rest'
    atoms (vnsoc.match.runset). Raises for an atom outside the run set."""
    from vnsoc.match.runset import group

    keep = set(runset["atoms"])
    sampled = set(runset.get("sampled") or [])
    frac = runset.get("fractions") or {}
    out = {}
    for a in atom_ids:
        if a not in keep:
            raise ValueError(f"{a}: ngoài tập chạy D30")
        at = atoms[a]
        if group(at) == "rest":
            if a not in sampled:
                raise ValueError(f"{a}: nhóm 'rest' nhưng không thuộc mẫu")
            out[a] = 1.0 / float(frac[at["guideline"]])
        else:
            out[a] = 1.0
    return pd.Series(out, name="ipw")


def rr_mh_weighted(df: pd.DataFrame, *, weight_col: str = "ipw", models: Iterable[str] | None = None,
                   language: str | None = None, condition: str = "A2", n_boot: int = cf.N_BOOT,
                   seed: int = cf.BOOT_SEED, cluster_by: str = "guideline", primary: str = cf.PRIMARY_RULE,
                   bound: float = cf.H4_RR_BOUND, level: float = cf.CI_LEVEL) -> dict:
    """EXPLORATORY weighted RR_MH (rev-methods#3). Same population, strata, zero correction and interval rule as
    confirmatory.h4_risk_ratio (primary loss: value-stating answers, labels 3-5), with every count replaced by the sum
    of the atom weights. With all weights 1 it returns exactly the registered estimate and interval."""
    d = cf._subset(cf.prepare(df), condition=condition, language=language, models=models)
    if "group_signal" not in d.columns or d["group_signal"].isna().any():
        raise ValueError("RR_MH có trọng số: thiếu group_signal")
    d = d[d["V"]]
    if d.empty:
        raise ValueError("RR_MH có trọng số: không có câu trả lời nêu giá trị")
    w = pd.to_numeric(d[weight_col], errors="coerce")
    if w.isna().any() or (w <= 0).any():
        raise ValueError("trọng số phải dương và đầy đủ")
    y = d["E"].astype(float)
    strata = d["model"].astype(str) + "|" + d["language"].astype(str)
    levels = sorted(strata.unique())
    S = len(levels)
    dis = d["group_signal"].eq("disagree").astype(float)
    cols, new = [], {}
    for s in levels:
        m = (strata == s).astype(float) * w
        cols += [f"nd{s}", f"ed{s}", f"na{s}", f"ea{s}"]
        new.update({f"nd{s}": m * dis, f"ed{s}": m * dis * y, f"na{s}": m * (1 - dis), f"ea{s}": m * (1 - dis) * y})
    d = d.assign(**new)
    _, M = cf._cluster_sums(d, cols, cf._ccol(cluster_by))
    T = M.sum(axis=0).reshape(S, 4)
    present = (T[:, 0] + T[:, 2]) > 0
    den_full = np.sum(np.where(present, T[:, 3] * T[:, 0] / np.where(present, T[:, 0] + T[:, 2], 1), 0.0))
    corrected = bool(den_full == 0)
    add = np.where(present, 1.0, 0.0)

    def stat(X):
        Z = X.reshape(X.shape[:-1] + (S, 4))
        nd, ed, na, ea = Z[..., 0], Z[..., 1], Z[..., 2], Z[..., 3]
        if corrected:
            nd, na, ed, ea = nd + add, na + add, ed + 0.5 * add, ea + 0.5 * add
        N = nd + na
        with np.errstate(divide="ignore", invalid="ignore"):
            num = np.sum(np.where(N > 0, ed * na / np.where(N > 0, N, 1), 0.0), axis=-1)
            den = np.sum(np.where(N > 0, ea * nd / np.where(N > 0, N, 1), 0.0), axis=-1)
            return np.log(num) - np.log(den)

    r = cf.cluster_interval(M, stat, null=math.log(bound), n_boot=n_boot, seed=seed, level=level, primary=primary)
    ex = lambda x: float(np.exp(x)) if np.isfinite(x) else (float("inf") if x > 0 else 0.0)  # noqa: E731
    nd, ed, na, ea = T.sum(axis=0)
    return {"label": "exploratory (Addendum 4): inverse-sampling-fraction weighted; not a registered test",
            "rr": ex(r["estimate"]), "ci_lo": ex(r["lo"]), "ci_hi": ex(r["hi"]), "p_one_sided": r["p_one_sided"],
            "method": r["method"], "risk_disagree_w": ed / nd if nd else float("nan"),
            "risk_agree_w": ea / na if na else float("nan"), "weight_disagree": float(nd), "weight_agree": float(na),
            "n_responses": int(len(d)), "n_clusters": r["n_clusters"], "zero_corrected": corrected,
            "weight_col": weight_col, "models": sorted(d["model"].unique().tolist()), "language": language}


def rq3_weighted_pool(df: pd.DataFrame, *, model: str, language: str = "vi", weight_col: str = "ipw",
                      split_col: str = "split", condition: str = "A2",
                      coverages: Sequence[float] = cf.RQ3_COVERAGES, delta: float = cf.RQ3_DELTA,
                      groups: Sequence[str] = cf.RQ3_GROUPS) -> dict:
    """EXPLORATORY (rev-methods#3): the registered regime-(a) bounds U_gk (confirmatory.rq3_scores on the frozen split
    column, ltt.thresholds_from_reference, ltt.certified_bounds) next to the pool risk at each threshold, unweighted
    (as registered; equals confirmatory.certified_rq3 'pool_risk') and weighted by `weight_col`."""
    if split_col not in df.columns or not df[split_col].isin(SPLITS).all():
        from vnsoc.analysis.build_frame import SplitError

        raise SplitError(f"RQ3 có trọng số ({model}): cột {split_col} thiếu ref/cal/test")
    smap = dict(zip(df["atom_id"].astype(str), df[split_col]))
    d, n_abst = cf.rq3_frame(df, model=model, language=language, condition=condition)
    sp = d["atom_id"].astype(str).map(smap).to_numpy(dtype=object)
    s = cf.rq3_scores(d, sp)
    e = d["E"].to_numpy(dtype=float)
    g = d["group_signal"].to_numpy(dtype=object)
    w = pd.to_numeric(d[weight_col], errors="coerce").to_numpy(dtype=float)
    ref, cal, test = sp == "ref", sp == "cal", sp == "test"
    pool = cal | test
    thr = ltt.thresholds_from_reference(s[ref], g[ref], tuple(coverages))
    bounds = ltt.certified_bounds(s[cal], e[cal].astype(int), g[cal], thr, delta)
    rows = []
    for (grp, c), b in sorted(bounds.items(), key=lambda kv: (str(kv[0][0]), -kv[0][1])):
        lam = thr[grp][c]
        mp = pool & (g == grp) & (s >= lam)
        pr = float(e[mp].mean()) if mp.any() else float("nan")
        prw = float((w[mp] * e[mp]).sum() / w[mp].sum()) if mp.any() else float("nan")
        rows.append({"group": str(grp), "coverage_target": float(c), "threshold": float(lam), "U": float(b["U"]),
                     "pool_risk": pr, "pool_risk_weighted": prw,
                     "violation_pool": bool(np.isfinite(pr) and pr > b["U"]),
                     "violation_pool_weighted": bool(np.isfinite(prw) and prw > b["U"])})
    return {"label": "exploratory (Addendum 4): weighted pool risk; no certification", "model": model,
            "language": language, "rows": rows, "n_self_abstain": n_abst,
            "any_violation_weighted": any(r["violation_pool_weighted"] for r in rows),
            "any_violation_unweighted": any(r["violation_pool"] for r in rows)}
