"""Descriptive shares by condition and strict H1 quantities by model, asked for by the pre-submission review of the
JAMIA manuscript (review/jamia_2026-12-16/blind_review.md, M4, M5, M10; D101). POST HOC: written after the main results
were known; no test, no decision. Definitions are those of the registered analyses (results_main.context_ladder,
sensitivity_m2); this module only adds the MoH share, intervals and paired differences to them.

Outcomes of a graded answer: moh (labels 1, 2), fs (labels 3, 4: superseded or foreign), other (5), none (6).
Intervals: BCa cluster bootstrap over conflict families, as for every other share of the study.
"""
from __future__ import annotations

from collections.abc import Mapping

import pandas as pd

from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import results_main as rm
from vnsoc.analysis import sensitivity_m2 as sm

OUTCOMES = {"moh": (1, 2), "fs": (3, 4), "other": (5,), "none": (6,)}
PAIRS = (("A1", "A0"), ("A2", "A1"), ("A3", "A1"))


def conflict_rows(conf: pd.DataFrame, condition: str, language: str) -> pd.DataFrame:
    """The rows of results_main.context_ladder: graded greedy short answers on conflict atoms of the DR3 set."""
    d = rm._sel(conf, cond=condition, lang=language)
    return d[d["conflict_status"].eq("conflict") & d["in_dr3"].astype(bool) & d["label"].notna()]


def shares(conf: pd.DataFrame, language: str = "vi", **kw) -> dict:
    out = {}
    for c in ("A0", "A1", "A2", "A3"):
        d = conflict_rows(conf, c, language)
        one = pd.Series(1.0, index=d.index)
        out[c] = {"n": int(len(d)), "n_atoms": int(d["atom_id"].nunique()),
                  **{k: rm.ratio_ci(d, d["label"].isin(v).astype(float), one, **kw) for k, v in OUTCOMES.items()}}
    return out


def differences(conf: pd.DataFrame, language: str = "vi", **kw) -> dict:
    """Paired differences (same model and atom graded in both conditions)."""
    out = {}
    for hi, lo in PAIRS:
        a, b = (conflict_rows(conf, c, language) for c in (hi, lo))
        m = a.merge(b[["model", "atom_id", "label"]], on=["model", "atom_id"], suffixes=("_hi", "_lo"),
                    validate="one_to_one")
        one = pd.Series(1.0, index=m.index)
        out[f"{hi}_{lo}"] = {"n": int(len(m))} | {
            k: rm.ratio_ci(m, m["label_hi"].isin(v).astype(float) - m["label_lo"].isin(v).astype(float), one, **kw)
            for k, v in OUTCOMES.items()}
    return out


def strict_frame(frame: pd.DataFrame, fz) -> pd.DataFrame:
    """The symmetric strict analysis applied to the frame (registered scope: same parameter)."""
    f = frame.assign(parsed=[list(x) if x is not None else [] for x in frame["parsed"]])
    st = sm.label4_strict(f, fz.atoms, drugs=fz.synonyms, combos=fz.combos)
    ds = sm.decoy_strict(f, fz.atoms, drugs=fz.synonyms, combos=fz.combos)
    return sm._strict_frame(f, st, ds)[0]


def h1_by_model(conf: pd.DataFrame, models, **kw) -> dict[str, dict]:
    keep = ("delta", "ci_lo", "ci_hi", "pi_foreign", "pi_decoy", "n_responses")
    out = {}
    for m in models:
        r: Mapping = cf.h1_delta(conf, models=[m], **kw)
        out[m] = {k: r[k] for k in keep}
    return out
