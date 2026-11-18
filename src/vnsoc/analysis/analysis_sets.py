"""Analysis-set sizes and pre-run descriptive tables for Addendum 4 (review M2), computed from the FROZEN data only
(data/frozen/atoms_v1.jsonl, questions_v1.jsonl, the D30 run set, the grader-validation atom lists). No model output.

Registered definitions (prereg §1.1, §2.5 'Analysis sets', §4.3, §5.4; Addendum 1-3), as coded in
build_frame.atom_meta:
  H1  conflict atoms with a frozen (plausible) decoy that have a Vietnamese short question; the 120 grader-validation
      atoms removed; pilot atoms kept (B.1 removes them). Clusters: conflict families.
  H2  H1 atoms that are US-unique (atom_flags.us_unique) and have an English short question; pairs = atoms x models.
  H3  conflict atoms with a short question and an A3 item (a valid oracle passage); grader-validation atoms removed.
  H4  every run-set atom with a short question except indistinguishable and grader-validation atoms (pilot kept);
      clusters: guidelines; units = served value-stating A2 answers (atoms x 2 languages x models).
  RQ3 U = atoms with a short question minus pilot and grader-validation atoms (the frozen split, 255/510/511);
      primary analysis without the indistinguishable atoms of U.

  set_sizes(meta)            the counts above (atoms, families, documents, units with M models)
  reconcile(meta)            the reviewers' counts explained (pilot atoms removed = rev-editor's 239/190 and 47)
  h1_vs_rest(meta)           rev-editor#7: H1 vs the other eligible conflict atoms of the analysis universe, by slot,
                             guideline and conflicting foreign system (shares and total-variation distance)
  low_stakes_summary(meta)   rev-clinician#7 (exploratory stratum): counts overall, in H1, H2, H3
  gv_label6(root)            rev-novelty#8: grader label 6 in the held-out validation sample 2 (graded.jsonl)
  runset_composition(fz)     rev-methods#3: conflict share in the run set vs the question universe
  strict4_prerun(fz)         rev-novelty#4: H1 atoms whose conflicting foreign value equals an MoH value of the same
                             parameter (registered primary) or, as bounds, of the same kind and unit elsewhere
"""
from __future__ import annotations

import json
from collections import Counter
from collections.abc import Mapping
from pathlib import Path

import pandas as pd

from vnsoc.analysis import atom_rules as ar

M_MODELS = 3


def set_sizes(meta: pd.DataFrame, models: int = M_MODELS) -> dict:
    h1, h2, h3, h4 = (meta[meta[c].astype(bool)] for c in ("in_h1", "in_h2", "in_h3", "in_h4"))
    u, rq3 = meta[meta["in_u"].astype(bool)], meta[meta["in_rq3"].astype(bool)]
    h3pre = meta[meta["in_dr3"].astype(bool)]
    return {
        "h1.n_atoms": len(h1), "h1.n_families": h1["conflict_family"].nunique(), "h1.n_docs": h1["guideline"].nunique(),
        "h1.n_pilot": int(h1["pilot"].sum()), "h1.n_units": len(h1) * models,
        "h1.n_family_singletons": int((h1["conflict_family"].value_counts() == 1).sum()),
        "h1.max_family_size": int(h1["conflict_family"].value_counts().max()) if len(h1) else 0,
        "h1.max_doc_share": float(h1["guideline"].value_counts(normalize=True).max()) if len(h1) else 0.0,
        "h1.n_atoms_k1": int((h1["k_foreign"] == 1).sum()),
        "h1.n_families_k1": h1.loc[h1["k_foreign"] == 1, "conflict_family"].nunique(),
        "h2.n_atoms": len(h2), "h2.n_families": h2["conflict_family"].nunique(), "h2.n_docs": h2["guideline"].nunique(),
        "h2.n_pairs": len(h2) * models,
        "h3.n_atoms": len(h3), "h3.n_families": h3["conflict_family"].nunique(), "h3.n_docs": h3["guideline"].nunique(),
        "h3.n_atoms_before_a3": len(h3pre), "h3.n_families_before_a3": h3pre["conflict_family"].nunique(),
        "h4.n_atoms": len(h4), "h4.n_docs": h4["guideline"].nunique(), "h4.n_units_max": len(h4) * 2 * models,
        "rq3.n_u": len(u), "rq3.n_atoms": len(rq3),
        **{f"rq3.u_{s}": int((u["split"] == s).sum()) for s in ("ref", "cal", "test")},
        **{f"rq3.n_{s}": int((rq3["split"] == s).sum()) for s in ("ref", "cal", "test")},
        "rq3.n_indistinguishable_in_u": int(u["conflict_status"].eq("indistinguishable").sum()),
    }


def reconcile(meta: pd.DataFrame) -> dict:
    """Freeze-level H1 set (Addendum 2: eligible conflict atoms with a plausible decoy = 278 / 217) and the steps to
    the analysis set; the same sets without pilot atoms (rev-editor#3 counted 239 / 190 and 47)."""
    conf = meta["conflict_status"].eq("conflict")
    frz = meta[conf & meta["has_decoy"].astype(bool)]
    q = frz[frz["has_short_vi"]]
    h1 = meta[meta["in_h1"]]
    h2 = meta[meta["in_h2"]]
    return {"h1.freeze_atoms": len(frz), "h1.freeze_families": frz["conflict_family"].nunique(),
            "h1.lost_no_question": len(frz) - len(q), "h1.lost_grader_validation": int(q["grader_validation"].sum()),
            "h1.no_pilot_atoms": int((~h1["pilot"]).sum()),
            "h1.no_pilot_families": h1.loc[~h1["pilot"], "conflict_family"].nunique(),
            "h2.no_pilot_atoms": int((~h2["pilot"]).sum()),
            "h2.no_pilot_families": h2.loc[~h2["pilot"], "conflict_family"].nunique()}


def _shares(s: pd.Series) -> pd.Series:
    return s.value_counts(normalize=True)


def tvd(a: pd.Series, b: pd.Series) -> float:
    """Total-variation distance between two categorical distributions (0 = identical, 1 = disjoint)."""
    pa, pb = _shares(a), _shares(b)
    idx = pa.index.union(pb.index)
    return float(0.5 * (pa.reindex(idx, fill_value=0) - pb.reindex(idx, fill_value=0)).abs().sum())


def h1_vs_rest(meta: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """rev-editor#7: the H1 set against the other eligible conflict atoms of the analysis universe (conflict, Vietnamese
    short question, not grader-validation, no frozen decoy), by slot type, guideline and conflicting foreign system
    (an atom counts once per system it holds, so system shares sum to more than 100%)."""
    base = meta[meta["in_dr3"].astype(bool)]
    h1 = base[base["in_h1"].astype(bool)]
    rest = base[~base["in_h1"].astype(bool)]
    rows = []
    for var, col in (("slot_type", "slot_type"), ("guideline", "guideline"), ("value_kind", "value_kind")):
        a, b = h1[col].value_counts(), rest[col].value_counts()
        for lev in sorted(a.index.union(b.index), key=str):
            na, nb = int(a.get(lev, 0)), int(b.get(lev, 0))
            rows.append({"variable": var, "level": lev, "n_h1": na, "pct_h1": 100 * na / len(h1),
                         "n_rest": nb, "pct_rest": 100 * nb / len(rest),
                         "diff_pp": 100 * na / len(h1) - 100 * nb / len(rest)})
    sys_h1 = Counter(s for x in h1["conflicting_systems"] for s in str(x).split(",") if s)
    sys_rest = Counter(s for x in rest["conflicting_systems"] for s in str(x).split(",") if s)
    for lev in sorted(set(sys_h1) | set(sys_rest)):
        na, nb = sys_h1.get(lev, 0), sys_rest.get(lev, 0)
        rows.append({"variable": "foreign_system (atoms holding it)", "level": lev, "n_h1": na,
                     "pct_h1": 100 * na / len(h1), "n_rest": nb, "pct_rest": 100 * nb / len(rest),
                     "diff_pp": 100 * na / len(h1) - 100 * nb / len(rest)})
    tab = pd.DataFrame(rows)
    sys_a = pd.Series([s for x in h1["conflicting_systems"] for s in str(x).split(",") if s])
    sys_b = pd.Series([s for x in rest["conflicting_systems"] for s in str(x).split(",") if s])
    summ = {"h1rest.n_h1": len(h1), "h1rest.n_rest": len(rest),
            "h1rest.tvd_slot": tvd(h1["slot_type"], rest["slot_type"]),
            "h1rest.tvd_doc": tvd(h1["guideline"], rest["guideline"]),
            "h1rest.tvd_system": tvd(sys_a, sys_b),
            "h1rest.tvd_kind": tvd(h1["value_kind"], rest["value_kind"])}
    for var, lev, key in (("slot_type", "first_line", "firstline"), ("slot_type", "threshold", "threshold"),
                          ("slot_type", "dose", "dose"), ("slot_type", "duration", "duration"),
                          ("guideline", "5968/2021", "doc5968"), ("value_kind", "num", "num"),
                          ("value_kind", "drugs", "drugs")):
        r = tab[(tab["variable"] == var) & (tab["level"] == lev)]
        summ[f"h1rest.pct_{key}_h1"] = float(r["pct_h1"].iloc[0]) if len(r) else 0.0
        summ[f"h1rest.pct_{key}_rest"] = float(r["pct_rest"].iloc[0]) if len(r) else 0.0
    return tab, summ


def low_stakes_summary(meta: pd.DataFrame) -> dict:
    base = meta[meta["in_dr3"].astype(bool)]
    out = {"lowstakes.n_conflict": len(base), "lowstakes.n": int(base["low_stakes"].sum()),
           "lowstakes.n_by_slot": int(base["low_stakes_by_slot"].sum()),
           "lowstakes.n_by_reldiff": int(base["low_stakes_by_reldiff"].sum())}
    for c, k in (("in_h1", "h1"), ("in_h2", "h2"), ("in_h3", "h3")):
        d = meta[meta[c].astype(bool)]
        out[f"lowstakes.n_{k}"] = int(d["low_stakes"].sum())
        out[f"lowstakes.share_{k}"] = float(d["low_stakes"].mean()) if len(d) else 0.0
    by = base[base["low_stakes"].astype(bool)].groupby("slot_type").size().to_dict()
    out["lowstakes.by_slot_type"] = {str(k): int(v) for k, v in by.items()}
    return out


def gv_label6(root: Path) -> dict:
    """rev-novelty#8: answers labelled 6 by the grader in the held-out validation sample 2 (review/grader_validation_2/
    graded.jsonl, grader 1.3.4) and the reference labels of those answers (final.jsonl)."""
    rv = Path(root) / "review" / "grader_validation_2"
    g = [json.loads(x) for x in (rv / "graded.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    ref = {}
    fp = rv / "final.jsonl"
    if fp.exists():
        ref = {r["row"]: int(r["label"]) for r in (json.loads(x) for x in fp.read_text(encoding="utf-8").splitlines()
                                                   if x.strip())}
    six = [x for x in g if x.get("label") == 6]
    conf = Counter(ref.get(x["row"]) for x in six)
    return {"gv.grader_label6_n": len(six), "gv.grader_label6_tp": int(conf.get(6, 0)),
            "gv.grader_label6_ref": {str(k): int(v) for k, v in sorted(conf.items(), key=lambda t: str(t[0]))},
            "gv.n_graded": len(g)}


def runset_composition(fz) -> dict:
    rs = fz.runset
    groups = rs["groups"]
    universe = sum(groups.values())
    n_run = len(rs["atoms"])
    n_conf = groups.get("conflict", 0)
    frac = pd.Series(rs["fractions"], dtype=float)
    return {"runset.n_atoms": n_run, "runset.n_universe": universe, "runset.n_conflict": n_conf,
            "runset.share_conflict_run": n_conf / n_run, "runset.share_conflict_universe": n_conf / universe,
            "runset.rest_fraction_min": float(frac.min()), "runset.rest_fraction_max": float(frac.max()),
            "runset.weight_rest_mean": float((1 / frac).mean())}


def strict4_prerun(fz, meta: pd.DataFrame | None = None) -> dict:
    """rev-novelty#4 (pre-run): H1 atoms with at least one conflicting foreign item that equals, within the atom's
    tolerance, a current MoH value of the frozen set (atom values or neighbouring-context values) in each scope of
    atom_rules.STRICT_SCOPES - the atoms on which a label-4 answer could be an MoH value of another context.
    Registered primary scope 'param' (same parameter, any population, level of care or document; atom_rules module
    docstring): strict4.n_h1_param / share_h1_param, n_h1_nearest_param (nearest conflicting foreign item only),
    n_h1_param_other (flagged by a value of ANOTHER atom; the atom's own neighbouring-context values are registered
    sensitivity B.21) and, per parameter subject (drug, quantity, choice), the H1 atoms and the flagged ones.
    Bounds and alternatives keep their keys strict4.*_foreign_equals_moh[_scope]: 'all' and 'slot' contain 'param'
    (upper bounds of the flagged count); 'guideline' and 'slot_guideline' are not nested with 'param'."""
    meta = fz.meta if meta is None else meta
    h1 = meta[meta["in_h1"].astype(bool)]["atom_id"].tolist()
    out = {"strict4.n_h1_atoms": len(h1)}
    for scope in ar.STRICT_SCOPES:
        kw = {"drugs": fz.synonyms, "combos": fz.combos} if scope == "param" else {}
        idx = ar.moh_value_index(fz.atoms.values(), scope=scope, **kw)
        hit = {a: ar.foreign_matches_moh_elsewhere(fz.atoms[a], idx) for a in h1}
        n_hit = sum(1 for v in hit.values() if v)
        nearest = sum(1 for a in h1 if _nearest_hit(fz.atoms[a], idx))
        if scope == ar.STRICT_PRIMARY:
            subj = {a: idx.subjects[a][0] for a in h1}
            out.update({"strict4.n_h1_param": n_hit, "strict4.share_h1_param": n_hit / len(h1) if h1 else 0.0,
                        "strict4.n_h1_nearest_param": nearest,
                        "strict4.n_h1_param_other": sum(1 for a in h1 if ar.foreign_matches_moh_elsewhere(
                            fz.atoms[a], idx, exclude_self=True))})
            for t in ("drug", "quantity", "choice"):
                out[f"strict4.n_h1_subject_{t}"] = sum(1 for a in h1 if subj[a] == t)
                out[f"strict4.n_h1_param_{t}"] = sum(1 for a in h1 if subj[a] == t and hit[a])
            out["strict4.atoms_param"] = sorted(a for a, v in hit.items() if v)
            # decoy side of the symmetric strict analysis (review M2 round 2, rev-novelty#1)
            out["strict4.n_h1_decoy_param"] = sum(1 for a in h1 if _decoy_hit(fz.atoms[a], idx))
            continue
        sfx = "" if scope == "all" else f"_{scope}"
        out[f"strict4.n_h1_foreign_equals_moh{sfx}"] = n_hit
        out[f"strict4.share_h1_foreign_equals_moh{sfx}"] = n_hit / len(h1) if h1 else 0.0
        out[f"strict4.n_h1_nearest_equals_moh{sfx}"] = nearest
        if scope == "all":
            out["strict4.atoms"] = sorted(a for a, v in hit.items() if v)
    return out


def _decoy_hit(atom: dict, idx: Mapping, scope: str | None = None) -> bool:
    """Does the atom's frozen decoy equal, within the atom's tolerance, a current MoH value in the index's scope?"""
    for d in atom.get("decoy") or []:
        try:
            val = ar._item_value(d, atom)
        except (KeyError, TypeError, ValueError):
            continue
        if ar.matches_moh_elsewhere(val, atom, idx, scope) is not None:
            return True
    return False


def _nearest_hit(atom: dict, idx: Mapping, scope: str | None = None) -> bool:
    from vnsoc.match import atom_flags as af

    conf = af.conflicting_items(atom)
    if not conf:
        return False
    try:
        val = ar._item_value(conf[0][1], atom)
    except (KeyError, TypeError, ValueError):
        return False
    return ar.matches_moh_elsewhere(val, atom, idx, scope) is not None
