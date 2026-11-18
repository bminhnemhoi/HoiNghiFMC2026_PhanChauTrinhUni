"""Sensitivity and exploratory analyses registered with Addendum 4 (review M2) that need graded answers. Each result
is labelled; none changes a registered decision (prereg §5.3 item 4).

  label4_strict(frame, atoms)       rev-novelty#4, sensitivity 'strict label 4': a label-4 answer stays a foreign match
                                    only if no answered value equals (within the frozen grader's tolerance of the
                                    answered atom) a current MoH value of the SAME PARAMETER in any population, level
                                    of care or document of the frozen atom set (atom values and neighbouring-context
                                    values). Registered primary scope 'param'; definition in vnsoc.analysis.atom_rules.
                                    The wider scopes 'slot' and 'all' (same kind and unit anywhere) are bounds.
  h1_strict(conf, flags, dstrict)   pi_f and Delta both ways (registered label 4; strict label 4: a non-strict label 4
                                    is counted as label 5) and, with `dstrict` (decoy_strict), the SYMMETRIC variant in
                                    which a decoy match equal to an MoH value in the same scope is withdrawn too.
  h1_ladder(conf, atoms)            EXPLORATORY attribution ladder after Feng (2026): registered, N1, then the
                                    symmetric strict analysis in the scopes param, slot, all.
  h1_k1(conf)                       Addendum 4: H1 by the registered rule on the atoms with k_i = 1 only.
  h1_beside(conf)                   H1 with the two analyses reported beside it because the simulated size of the
                                    registered rule with the real structure exceeds its limit (power_addendum4.csv):
                                    B.10 (guideline clusters, prereg §5.6) and h1_k1. The decision stays H1's.
  without_low_stakes(conf)          rev-clinician#7, EXPLORATORY: H1, H2, H3 without the low-stakes stratum
                                    (atom_rules.low_stakes).
  tipping_points_union(conf, ...)   rev-methods#5: B.20 with the union bound of atom_rules.false_conflict_bound.
"""
from __future__ import annotations

from collections.abc import Mapping

import numpy as np
import pandas as pd

from vnsoc.analysis import atom_rules as ar
from vnsoc.analysis import confirmatory as cf


def label4_strict(frame: pd.DataFrame, atoms: Mapping[str, dict], index: Mapping | None = None,
                  scope: str | None = None, drugs: Mapping | None = None, combos: Mapping | None = None) -> pd.Series:
    """Per row: True = strict label 4, False = label 4 whose value equals a current MoH value in the scope (default:
    the registered primary 'param', which needs the frozen grader's drug table `drugs`/`combos`, Frozen.synonyms and
    Frozen.combos; a prebuilt `index` carries its own scope), NaN = not a short-answer label 4. `atoms` must be the
    whole frozen atom set (the index covers every MoH value of it)."""
    from vnsoc.analysis.build_frame import value_from_repr

    if index is None:
        scope = scope or ar.STRICT_PRIMARY
        index = ar.moh_value_index(atoms.values(), scope=scope, drugs=drugs, combos=combos)
    scope = ar._resolve_scope(index, scope)
    out = pd.Series(np.nan, index=frame.index, dtype=object)
    lab4 = frame["label"].eq(4) & frame["format"].eq("short")
    for i in frame.index[lab4]:
        r = frame.loc[i]
        parsed = r["parsed"] or ()
        if not parsed:
            out.at[i] = True
            continue
        atom = atoms[r["atom_id"]]
        hit = None
        for s in parsed:
            hit = ar.matches_moh_elsewhere(value_from_repr(s), atom, index, scope)
            if hit:
                break
        out.at[i] = hit is None
    return out


def decoy_strict(frame: pd.DataFrame, atoms: Mapping[str, dict], index: Mapping | None = None,
                 scope: str | None = None, drugs: Mapping | None = None, combos: Mapping | None = None) -> pd.Series:
    """The decoy side of the SYMMETRIC strict analysis (review M2 round 2, rev-novelty#1): per row, True = a decoy
    match none of whose answered values equals a current MoH value in the scope, False = a decoy match that does,
    NaN = not a short-answer decoy match. Same test as label4_strict, applied to the decoy baseline."""
    from vnsoc.analysis.build_frame import value_from_repr

    if index is None:
        scope = scope or ar.STRICT_PRIMARY
        index = ar.moh_value_index(atoms.values(), scope=scope, drugs=drugs, combos=combos)
    scope = ar._resolve_scope(index, scope)
    out = pd.Series(np.nan, index=frame.index, dtype=object)
    dm = frame["decoy_match"].astype("boolean").fillna(False).astype(bool) & frame["format"].eq("short")
    for i in frame.index[dm]:
        r = frame.loc[i]
        hit = None
        for x in r["parsed"] or ():
            hit = ar.matches_moh_elsewhere(value_from_repr(x), atoms[r["atom_id"]], index, scope)
            if hit:
                break
        out.at[i] = hit is None
    return out


def _strict_frame(conf: pd.DataFrame, strict: pd.Series, dstrict: pd.Series | None) -> tuple[pd.DataFrame, int, int]:
    alt = conf.copy()
    non_strict = alt["label"].eq(4) & strict.reindex(alt.index).eq(False)
    alt.loc[non_strict, "label"] = 5
    n_d = 0
    if dstrict is not None:
        d_non = alt["decoy_match"].astype("boolean").fillna(False).astype(bool) & dstrict.reindex(alt.index).eq(False)
        alt.loc[d_non, "decoy_match"] = False
        n_d = int(d_non.sum())
    return alt, int(non_strict.sum()), n_d


def h1_strict(conf: pd.DataFrame, strict: pd.Series, *, n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED,
              models=None, dstrict: pd.Series | None = None) -> dict:
    """H1 quantities with the registered label 4 and with the strict label 4 (non-strict label 4 -> label 5; decoy
    flag and k_i unchanged: Addendum 4 §10(c) as first drafted), and, when `dstrict` is given, the SYMMETRIC variant
    (review M2 round 2, rev-novelty#1): a decoy match whose value equals an MoH value in the same scope no longer
    counts as a decoy match either. Sensitivity: reported beside H1, never replacing it."""
    reg = cf.h1_delta(conf, n_boot=n_boot, seed=seed, models=models)
    alt, n4, _ = _strict_frame(conf, strict, None)
    st = cf.h1_delta(alt, n_boot=n_boot, seed=seed, models=models)
    keys = ("delta", "ci_lo", "ci_hi", "pi_foreign", "pi_decoy", "excess", "confirmed", "n_responses")
    out = {"label": "sensitivity (Addendum 4, rev-novelty#4): strict label 4",
           "registered": {k: reg[k] for k in keys}, "strict": {k: st[k] for k in keys},
           "n_label4": int(conf["label"].eq(4).sum()), "n_label4_not_strict": n4}
    if dstrict is not None:
        sym, _, nd = _strict_frame(conf, strict, dstrict)
        ss = cf.h1_delta(sym, n_boot=n_boot, seed=seed, models=models)
        out["strict_symmetric"] = {k: ss[k] for k in keys}
        out["n_decoy_not_strict"] = nd
    return out


LADDER = ("registered", "N1", "param", "slot", "all")


def h1_ladder(conf: pd.DataFrame, atoms: Mapping[str, dict], *, drugs: Mapping | None = None,
              combos: Mapping | None = None, n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED,
              models=None) -> list[dict]:
    """EXPLORATORY attribution ladder after Feng (2026) (review M2 round 2, rev-novelty#1): H1 Delta as the credit for
    a foreign match is withdrawn from answers that could be MoH values of another context, in widening steps —
    registered; N1 (the registered subset without an MoH-neighbour overlap, prereg robustness check); then the
    symmetric strict analysis in the scopes 'param' (registered primary of §10(c)), 'slot' and 'all' (same kind and
    unit anywhere). Each row: rung, Delta, interval, pi_f, pi_d, responses."""
    keys = ("delta", "ci_lo", "ci_hi", "pi_foreign", "pi_decoy", "n_responses")
    rows = []
    reg = cf.h1_delta(conf, n_boot=n_boot, seed=seed, models=models)
    rows.append({"rung": "registered", **{k: reg[k] for k in keys}})
    if "moh_neighbour_overlap" in conf.columns:
        n1 = conf[~conf["moh_neighbour_overlap"].astype("boolean").fillna(False).astype(bool)]
        r = cf.h1_delta(n1, n_boot=n_boot, seed=seed, models=models)
        rows.append({"rung": "N1", **{k: r[k] for k in keys}})
    for scope in ("param", "slot", "all"):
        kw = {"drugs": drugs, "combos": combos} if scope == "param" else {}
        idx = ar.moh_value_index(atoms.values(), scope=scope, **kw)
        st = label4_strict(conf, atoms, index=idx, scope=scope)
        ds = decoy_strict(conf, atoms, index=idx, scope=scope)
        alt, n4, nd = _strict_frame(conf, st, ds)
        r = cf.h1_delta(alt, n_boot=n_boot, seed=seed, models=models)
        rows.append({"rung": scope, **{k: r[k] for k in keys}, "n_label4_withdrawn": n4, "n_decoy_withdrawn": nd})
    return rows


_H1_KEYS = ("delta", "ci_lo", "ci_hi", "p_one_sided", "confirmed", "pi_foreign", "pi_decoy", "n_atoms",
            "n_clusters", "n_responses", "method")


def _h1_rows(conf: pd.DataFrame) -> pd.DataFrame:
    d = conf[conf["condition"].eq("A1") & conf["language"].eq("vi") & conf["conflict_status"].eq("conflict")
             & conf["has_decoy"].astype("boolean").fillna(False).astype(bool)]
    return d[d["format"].eq("short")] if "format" in d.columns else d


def h1_k1(conf: pd.DataFrame, *, n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED, models=None) -> dict:
    """Sensitivity (Addendum 4): H1 by the registered rule (registered estimand, clusters and interval rule) on the
    conflict atoms with k_i = 1 only, where F - k_i D carries no multiplied decoy term. Reason: with the real
    structure the registered rule rejected a true H0 in 0.037 of simulated studies (limit 0.035; scenarios null and
    null_h1x of results/tables/power_addendum4.csv); with every k_i = 1 in 0.019 (null_k1); its size on this subset
    is scenario null_k1sub. Reported beside H1, never replacing it."""
    k = pd.to_numeric(conf["k_foreign"], errors="coerce")
    r = cf.h1_delta(conf[k.eq(1)], n_boot=n_boot, seed=seed, models=models)
    rows = _h1_rows(conf)
    kr = pd.to_numeric(rows["k_foreign"], errors="coerce")
    return {"label": "sensitivity (Addendum 4): H1 on atoms with k_i = 1", "h1": cf._py(r),
            "n_atoms_k1": int(rows.loc[kr.eq(1), "atom_id"].nunique()),
            "n_atoms_removed_k_gt1": int(rows.loc[kr.gt(1), "atom_id"].nunique())}


def h1_beside(conf: pd.DataFrame, *, n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED, models=None) -> dict:
    """H1 (registered; the decision) with B.10 (the same rule with guideline clusters, prereg §5.6; already in
    confirmatory.run_all as h1_guideline_clusters) and h1_k1, side by side for the report. The robustness wording of
    prereg §5.3 applies when B.10 disagrees with H1."""
    reg = cf.h1_delta(conf, n_boot=n_boot, seed=seed, models=models)
    b10 = cf.h1_delta(conf, n_boot=n_boot, seed=seed, models=models, cluster_by="guideline")
    k1 = h1_k1(conf, n_boot=n_boot, seed=seed, models=models)
    pick = lambda r: {k: r.get(k) for k in _H1_KEYS}  # noqa: E731
    return cf._py({"label": "H1 and the analyses reported beside it (Addendum 4); decision = registered H1",
                   "registered": pick(reg), "b10_guideline_clusters": pick(b10), "k1": pick(k1["h1"]),
                   "n_atoms_removed_k_gt1": k1["n_atoms_removed_k_gt1"],
                   "all_confirmed": bool(reg["confirmed"] and b10["confirmed"] and k1["h1"]["confirmed"]),
                   "b10_disagrees": bool(reg["confirmed"] != b10["confirmed"])})


def without_low_stakes(conf: pd.DataFrame, *, n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED, models=None) -> dict:
    """EXPLORATORY (rev-clinician#7): H1, H2 and H3 on the conflict atoms outside the low-stakes stratum."""
    d = conf[~conf["low_stakes"].astype("boolean").fillna(False).astype(bool)]

    def safe(fn, *a, **kw):
        try:
            return fn(*a, **kw)
        except ValueError as e:
            return {"computed": False, "reason": str(e)}

    h1 = safe(cf.h1_delta, d, n_boot=n_boot, seed=seed, models=models)
    h2 = safe(cf.h2_mcnemar_clustered, d, n_boot=n_boot, seed=seed, models=models)
    h3 = safe(cf.h3_per_model, d, models=models)
    n_ls = conf.loc[conf["low_stakes"].astype("boolean").fillna(False).astype(bool), "atom_id"].nunique()
    return {"label": "exploratory (Addendum 4, rev-clinician#7): low-stakes stratum removed",
            "n_low_stakes_atoms_removed": int(n_ls), "h1": cf._py(h1), "h2": cf._py(h2), "h3": cf._py(h3)}


def tipping_points_union(conf: pd.DataFrame, *, bound_h1: dict, bound_h3: dict | None = None, p_h2: float | None = None,
                         p_h4: float | None = None, n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED,
                         models=None) -> dict:
    """B.20 (prereg §5.6) with the plausible number of false conflicts of atom_rules.false_conflict_bound (union of
    extraction and pairing errors, rev-methods#5). t* comes from the registered tipping-point functions (the
    worst-case ordering); the comparison uses the union bound instead of the extraction-only bound."""
    k, n = bound_h1["inputs"]["k_extract"], bound_h1["inputs"]["n_extract"]
    t1 = cf.tipping_point_h1(conf, false_conflicts_found=k, n_checked=n, models=models, n_boot=n_boot, seed=seed)
    out = {"h1": {"t_star": t1["t_star"], "n_conflict_atoms": t1["n_conflict_atoms"],
                  "false_conflicts_union": bound_h1["false_conflicts"],
                  "robust": ar.robust_to_false_conflicts(t1["t_star"], bound_h1),
                  "robust_extraction_only_registered": t1["robust"]}}
    if bound_h3 is not None and p_h2 is not None and p_h4 is not None:
        t3 = cf.tipping_point_h3(conf, p_h2=p_h2, p_h4=p_h4, false_conflicts_found=k, n_checked=n, models=models)
        out["h3"] = {"t_star": t3["t_star"], "n_conflict_atoms": t3["n_conflict_atoms"],
                     "false_conflicts_union": bound_h3["false_conflicts"],
                     "robust": ar.robust_to_false_conflicts(t3["t_star"], bound_h3),
                     "robust_extraction_only_registered": t3["robust"]}
    return out
