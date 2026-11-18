"""EXPLORATORY branch: commercial API models (e.g. Claude Sonnet 5.5 / Haiku 5.5) run at A0-A3 and MCQ (A1), Vietnamese
and English, one answer per question, no sampled A2 answers (Addendum 4). Their RunRecords enter the same analysis
frame (vnsoc.analysis.build_frame) but are NEVER pooled with the registered open models: build_frame.confirmatory_frame
and rq3_frame_frozen keep only MAIN_MODELS, and every number from this module is labelled exploratory (prereg §5.6 C.9
'any analysis not listed in this registration'; the registration's scope excludes commercial models, §1.1).

describe_api(frame) gives, per model x condition x language (short answers) and per model x language (MCQ at A1,
both option orders averaged per atom as in prereg §4.3 'Multiple-choice analogue'):
  pi_f = sum F / N,  pi_d = sum k_i D / N,  Delta = pi_f - pi_d
on the conflict atoms with a frozen decoy (the H1 atom set; grader-validation atoms removed), with family-clustered
bootstrap intervals (confirmatory.cluster_interval, B = 10,000, the registered interval machinery; < 20 families ->
cluster jackknife-t). No test, no multiplicity adjustment.
"""
from __future__ import annotations

from collections.abc import Iterable

import numpy as np
import pandas as pd

from vnsoc.analysis import confirmatory as cf

LABEL = "exploratory (Addendum 4): API model, not pooled with H1-H4/RQ3, no test"


def _intervals(M: np.ndarray, n_boot: int, seed: int) -> dict:
    out = {}
    for name, fn in (("pi_f", lambda S: S[..., 1] / S[..., 0]), ("pi_d", lambda S: S[..., 2] / S[..., 0]),
                     ("delta", lambda S: (S[..., 1] - S[..., 2]) / S[..., 0])):
        r = cf.cluster_interval(M, fn, null=0.0, n_boot=n_boot, seed=seed)
        out[name], out[f"{name}_lo"], out[f"{name}_hi"] = r["estimate"], r["lo"], r["hi"]
        out["method"] = r["method"]
    return out


def describe_api(frame: pd.DataFrame, models: Iterable[str] | None = None, *, n_boot: int = cf.N_BOOT,
                 seed: int = cf.BOOT_SEED, conditions: Iterable[str] = ("A0", "A1", "A2", "A3"),
                 languages: Iterable[str] = ("vi", "en")) -> pd.DataFrame:
    """Descriptive pi_f, pi_d and Delta of the exploratory (non-registered) models; see the module docstring."""
    from vnsoc.analysis.build_frame import MAIN_MODELS, exploratory_frame

    ex = exploratory_frame(frame)
    ms = sorted(set(models) if models is not None else set(ex["model"]))
    bad = sorted(set(ms) & set(MAIN_MODELS))
    if bad:
        raise ValueError(f"mô hình đăng ký không thuộc nhánh khám phá: {bad}")
    ex = ex[ex["model"].isin(ms) & ex["label"].notna() & ex["conflict_status"].eq("conflict")
            & ex["has_decoy"].astype(bool)]
    ex = ex.assign(cluster=cf.cluster_key(ex, "family"), F=ex["label"].eq(4).astype(float),
                   D=ex["decoy_match"].astype(bool).astype(float))
    rows = []
    for m in ms:
        for c in conditions:
            for lg in languages:
                d = ex[(ex["model"] == m) & (ex["condition"] == c) & (ex["language"] == lg) & (ex["format"] == "short")]
                if d.empty:
                    continue
                d = d.assign(n=1.0, kd=d["k_foreign"].astype(float) * d["D"])
                g = d.groupby("cluster")[["n", "F", "kd"]].sum()
                rows.append({"model": m, "format": "short", "condition": c, "language": lg, "n": int(len(d)),
                             "n_atoms": int(d["atom_id"].nunique()), "n_clusters": int(len(g)),
                             **_intervals(g.to_numpy(dtype=float), n_boot, seed), "label": LABEL})
        for lg in languages:
            d = ex[(ex["model"] == m) & (ex["condition"] == "A1") & (ex["language"] == lg) & (ex["format"] == "mcq")]
            if d.empty:
                continue
            a = d.groupby(["atom_id", "cluster"]).agg(F=("F", "mean"), D=("D", "mean"), k=("k_mcq", "max"),
                                                      orders=("F", "size")).reset_index()
            a = a.assign(n=1.0, kd=a["k"].astype(float) * a["D"])
            g = a.groupby("cluster")[["n", "F", "kd"]].sum()
            rows.append({"model": m, "format": "mcq", "condition": "A1", "language": lg, "n": int(len(d)),
                         "n_atoms": int(len(a)), "n_clusters": int(len(g)),
                         **_intervals(g.to_numpy(dtype=float), n_boot, seed), "label": LABEL})
    return pd.DataFrame(rows)
