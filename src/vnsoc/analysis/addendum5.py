"""Addendum 5 (EXPLORATORY): A5.1-A5.4 (and A5.7-A5.8, added 10/12/2026) of review/novelty_ceiling_2026-12-08.md §2, fixed on 8/12/2026 after the main
runs started and before the unlock event (no main-study output graded or opened). Pure functions on the analysis frame
of vnsoc.analysis.build_frame; constants in configs/addendum5.yaml; the driver is scripts/analysis/addendum5.py (it
alone calls vnsoc.numbers.put). Nothing here changes H1-H4, RQ3, an analysis set, a decision or reporting rule. Every
analysis names ONE primary contrast; everything else is descriptive; no P value is computed or reported.

Intervals: ratios of conflict-family cluster sums with confirmatory.cluster_interval, primary 'bca' (the rule of
results_main.ratio_ci; jackknife-t below 20 clusters); a difference of two shares uses the same resamples for both
(paired family bootstrap). B and the seed: configs/addendum5.yaml (= configs/project.yaml bootstrap_b and
confirmatory.BOOT_SEED, checked). A5.4: family-cluster percentile bootstrap of the AUROC (one resample matrix shared by
the three models, so the model average is resampled jointly); no interval below small_cluster_min clusters.

A5.1  value persistence along the context ladder. Units: (model, atom) pairs of the H3 set (in_h3), greedy Vietnamese
      short answers of the open models at A1 and A3. A pair is analysed when both answers are graded with a label in
      1-5 and the A1 answer has at least one parsed value; pairs with a missing grade, label 6 at either condition or
      no parsed A1 value are excluded and counted. kept = build_frame.same_values(answer_values(A1), answer_values(A3))
      (identity, no tolerance; the s1 comparison). rho_doc = share kept among pairs with A1 label 3/4; rho_undoc =
      among A1 label 5. PRIMARY: rho_doc - rho_undoc. Also: rho_moh (A1 label 1/2, descriptive), the A1 x A3 table of
      states (moh 1-2, documented 3-4, undocumented 5, no_value 6, missing), per model, English, the A2 analogue
      restricted to A2 questions with a frozen gold chunk among retrieved_ids (same H3 atoms), and the primary contrast
      without flagged passages (B.22: passage_has_alt_value).
A5.2  foreign values under the MoH cue among pairs that state them under a foreign cue. Units: (model, atom) pairs of
      the H1 atoms with a graded PC answer and a graded A1 Vietnamese short answer (any label 1-6). cued = posctl.cued
      (label 3/4 and the cued 'source|version_date' among foreign_sources). phi1 = share of A1 answers cued among pairs
      whose PC answer is cued; phi0 = among the other pairs. PRIMARY: phi1 - phi0. Also per model and the PC x A1 x A3
      table for pairs in the H3 set.
A5.3  composition of unattributed answers. Every label-5 greedy short answer gets the FIRST class that applies:
      T1 decoy_match; T2 the grader's partial flag (partial overlap with the MoH set); T3 a parsed value equals an MoH
      value of the same parameter elsewhere (atom_rules.matches_moh_elsewhere, scope param, the strict-L4 index of
      Addendum 4, the atom's own neighbouring-context values included); T4 a parsed value equals a recorded foreign or
      superseded value (non-derived) of ANOTHER atom with the same value kind, unit (canonical) and slot type (grade.
      matches with the answered atom's tolerance; drugs: the same regimen, atom_rules._same_regimen); T5 numeric only:
      a parsed value x 10^k, k in scale_exponents, matches (frozen tolerance) an MoH or recorded foreign value of the
      same atom; T6 numeric or blood pressure only, atom tolerance > 0: a parsed value matches an MoH value of the atom
      within near_miss_multiple x tolerance; T7 other (including answers without a parsed value, e.g. unit_mismatch,
      counted apart). T3-T6 apply when ANY parsed value satisfies them. Primary cells: A1 and A3, Vietnamese, DR3 set,
      pooled open models (shares with intervals); other cells, per model and the Claude models: shares only. Classes
      describe values, not causes ('consistent with').
A5.4  confidence of foreign-value answers. Greedy Vietnamese A1 short answers of the open models on the DR3 set with
      label 1-5 and a finite answer log-probability (RunRecord.logprob_answer). Per model, within value-kind strata
      (num/bp; schedule; drugs/cat): Mann-Whitney U of correct (label 1-2) over label 4 (ties 1/2); a model's AUROC_F
      = sum of U over strata / sum of pairs (strata weighted by pairs); the pooled AUROC_F = unweighted mean over the
      models with at least one pair. PRIMARY: pooled AUROC_F, read against 0.5. Secondary: the same against label 5
      (AUROC_U) and against decoy matches (labels 3-5, decoy_match; only with at least decoy_min such answers pooled).
      Missing log-probabilities are reported by label and model.
A5.7  value persistence across languages (added 10/12/2026, before the unlock event). A5.1 with language as the step:
      (model, atom) pairs of the H1 set with greedy A1 short answers in Vietnamese and English; rho_doc, rho_undoc
      and the paired difference as in A5.1 (Vietnamese label decides the group). PRIMARY: rho_doc - rho_undoc.
A5.8  co-occurrence of foreign matches across open models (added 10/12/2026, before the unlock event). Per H1 atom,
      every pair of open models with greedy Vietnamese A1 short answers, read both ways, value-stating labels 1-5 only:
      PRIMARY pi1 - pi0, where pi1 = P(the other model's answer is label 4 | this one is label 4) and pi0 = the same
      given another value-stating label (paired family bootstrap). Descriptive: identical values among pairs where both
      are label 4 (on atoms with k_foreign >= 2, against the chance level mean 1/k_foreign) and where both are label 5;
      per model pair and English.
"""
from __future__ import annotations

import math
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import replace

import numpy as np
import pandas as pd

from vnsoc import normalize_vi as nv
from vnsoc.analysis import atom_rules as ar
from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis.build_frame import MISSING, answer_values, same_values
from vnsoc.grade import matches

CLASSES = ("T1_decoy", "T2_partial_moh", "T3_moh_elsewhere", "T4_other_atom_record", "T5_scale", "T6_near_moh",
           "T7_other")
STATES = ("moh", "documented", "undocumented", "no_value", "missing")
SHORT = {"qwen3_8b": "qwen3", "sailor2_8b": "sailor2", "vistral_7b": "vistral",
         "claude_sonnet_5_5": "sonnet", "claude_haiku_5_5": "haiku"}
_SIG = 12                       # significant digits kept after x 10^k (binary noise, e.g. 1500 * 0.001)


# ------------------------------------------------------------------ configuration
def load_config(root=None) -> dict:
    """configs/addendum5.yaml, checked against the registered B (configs/project.yaml) and confirmatory.BOOT_SEED."""
    import yaml

    from vnsoc.paths import paths

    P = paths(root)
    cfg = yaml.safe_load((P.configs / "addendum5.yaml").read_text(encoding="utf-8"))
    proj = yaml.safe_load((P.configs / "project.yaml").read_text(encoding="utf-8"))["registered"]
    if int(cfg["bootstrap_b"]) != int(proj["bootstrap_b"]):
        raise ValueError("addendum5.yaml bootstrap_b khác configs/project.yaml registered.bootstrap_b")
    if int(cfg["small_cluster_min"]) != int(proj["small_cluster_min"]):
        raise ValueError("addendum5.yaml small_cluster_min khác configs/project.yaml")
    if int(cfg["boot_seed"]) != cf.BOOT_SEED:
        raise ValueError("addendum5.yaml boot_seed khác confirmatory.BOOT_SEED")
    if tuple(cfg["a53"]["class_order"]) != CLASSES:
        raise ValueError(f"thứ tự lớp A5.3 phải là {CLASSES}")
    return cfg


# ------------------------------------------------------------------ shared helpers
def _labels(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s, errors="coerce")


def greedy(d: pd.DataFrame, condition: str, language: str | None = None, models: Iterable[str] | None = None,
           fmt: str = "short") -> pd.DataFrame:
    """Greedy rows (temperature 0 or provider default, sample 0) of one condition/format/language."""
    m = d["condition"].eq(condition) & d["format"].eq(fmt)
    if language is not None:
        m &= d["language"].eq(language)
    if models is not None:
        m &= d["model"].isin(list(models))
    if "temperature" in d.columns:
        m &= d["temperature"].fillna(0).astype(float).eq(0)
    if "sample_idx" in d.columns:
        m &= d["sample_idx"].fillna(0).astype(int).eq(0)
    return d[m]


def state_of(label) -> str:
    if label is None or (isinstance(label, float) and math.isnan(label)) or pd.isna(label):
        return "missing"
    lab = int(label)
    return {1: "moh", 2: "moh", 3: "documented", 4: "documented", 5: "undocumented", 6: "no_value"}[lab]


def _parsed(p) -> list:
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return []
    return list(p)


def clusters(d: pd.DataFrame) -> np.ndarray:
    return cf.cluster_key(d, "family")


def _iv(r: Mapping) -> dict:
    """Interval fields of cluster_interval without its one-sided p (no P values in Addendum 5)."""
    return {"estimate": r.get("estimate"), "lo": r.get("lo"), "hi": r.get("hi"), "method": r.get("method"),
            "n_clusters": r.get("n_clusters")}


def share_ci(cl: Sequence, num: Sequence[float], den: Sequence[float], *, B: int, seed: int, level: float = 0.95,
             min_clusters: int = cf.MIN_CLUSTERS_BCA) -> dict:
    """sum(num)/sum(den) over family clusters, BCa cluster bootstrap (results_main.ratio_ci rule) on the rows given."""
    den = np.asarray(den, float)
    num = np.asarray(num, float)
    if len(den) == 0 or den.sum() == 0:
        return {"estimate": float("nan"), "lo": float("nan"), "hi": float("nan"), "n": int(den.sum()),
                "k": float(num.sum()), "method": "none", "n_clusters": 0}
    g = pd.DataFrame({"c": np.asarray(cl, dtype=object), "den": den, "num": num}).groupby("c")[["den", "num"]].sum()
    M = g.to_numpy(float)
    r = cf.cluster_interval(M, lambda S: S[..., 1] / S[..., 0], n_boot=B, seed=seed, level=level,
                            min_clusters=min_clusters, primary="bca")
    return _iv(r) | {"n": int(M[:, 0].sum()), "k": float(M[:, 1].sum())}


def paired_diff_ci(cl: Sequence, num1, den1, num0, den0, *, B: int, seed: int, level: float = 0.95,
                   min_clusters: int = cf.MIN_CLUSTERS_BCA) -> dict:
    """sum(num1)/sum(den1) - sum(num0)/sum(den0) with one family-cluster bootstrap for both shares (paired): BCa on
    the per-cluster sums (confirmatory.cluster_interval, primary 'bca'); replicates with an empty group are dropped."""
    a = [np.asarray(x, float) for x in (den1, num1, den0, num0)]
    if not len(a[0]) or a[0].sum() == 0 or a[2].sum() == 0:
        return {"estimate": float("nan"), "lo": float("nan"), "hi": float("nan"), "method": "none",
                "n_clusters": 0, "n1": int(a[0].sum()), "n0": int(a[2].sum())}
    g = pd.DataFrame({"c": np.asarray(cl, dtype=object), "d1": a[0], "k1": a[1], "d0": a[2], "k0": a[3]})
    M = g.groupby("c")[["d1", "k1", "d0", "k0"]].sum().to_numpy(float)
    r = cf.cluster_interval(M, lambda S: S[..., 1] / S[..., 0] - S[..., 3] / S[..., 2], n_boot=B, seed=seed,
                            level=level, min_clusters=min_clusters, primary="bca")
    return _iv(r) | {"n1": int(M[:, 0].sum()), "n0": int(M[:, 2].sum())}


# ------------------------------------------------------------------ A5.1 value persistence
def persistence_pairs(conf: pd.DataFrame, *, to_condition: str = "A3", from_condition: str = "A1",
                      language: str = "vi", models: Iterable[str], unit_set: str = "in_h3",
                      to_language: str | None = None,
                      questions: Mapping[str, dict] | None = None, gold_only: bool = False) -> pd.DataFrame:
    """One row per (model, atom) with a greedy short answer at both conditions in `unit_set`: labels, parsed values,
    family, passage flag; gold_only (A2 analogue) keeps 'to' answers whose question has a frozen gold chunk among the
    retrieved ids (column gold_hit is added before the filter, so the dropped pairs can be counted)."""
    ms = list(models)
    keep = ["model", "atom_id", "label", "parsed", "conflict_family", "guideline", "passage_has_alt_value",
            "question_id", "retrieved_ids"]
    a = greedy(conf, from_condition, language, ms)
    b = greedy(conf, to_condition, to_language or language, ms)
    a = a[cf._as_bool(a[unit_set])]
    b = b[cf._as_bool(b[unit_set])]
    a = a[[c for c in keep if c in a.columns]]
    b = b[[c for c in keep if c in b.columns]]
    p = a.merge(b[["model", "atom_id", "label", "parsed"] + [c for c in ("question_id", "retrieved_ids")
                                                                 if c in b.columns]],
                on=["model", "atom_id"], suffixes=("_from", "_to"), how="inner")
    if "passage_has_alt_value" not in p.columns:
        p["passage_has_alt_value"] = False
    if gold_only:
        if questions is None:
            raise ValueError("gold_only cần questions (gold_chunk_ids)")
        p["gold_hit"] = [bool(set(questions[q].get("gold_chunk_ids") or []) & set(_parsed(r)))
                         for q, r in zip(p["question_id_to"], p["retrieved_ids_to"])]
    return p.reset_index(drop=True)


def persistence_status(p: pd.DataFrame, cfg: Mapping) -> pd.DataFrame:
    """Adds group (moh / doc / undoc), status (analysed / missing / no_value / no_parsed) and kept (bool)."""
    vl, dl, ul = set(cfg["value_labels"]), set(cfg["doc_labels"]), set(cfg["undoc_labels"])
    st, grp, kept = [], [], []
    for lf, pf, lt, pt in zip(p["label_from"], p["parsed_from"], p["label_to"], p["parsed_to"]):
        vf, vt = answer_values(lf, _parsed(pf)), answer_values(lt, _parsed(pt))
        if vf is MISSING or vt is MISSING:
            st.append("missing"), grp.append(None), kept.append(False)
            continue
        if int(lf) not in vl or int(lt) not in vl:
            st.append("no_value"), grp.append(None), kept.append(False)
            continue
        if not vf:
            st.append("no_parsed"), grp.append(None), kept.append(False)
            continue
        st.append("analysed")
        grp.append("doc" if int(lf) in dl else "undoc" if int(lf) in ul else "moh")
        kept.append(bool(same_values(vf, vt)))
    return p.assign(status=st, group=grp, kept=kept)


def transition_table(p: pd.DataFrame) -> dict:
    """Counts of (A1 state, A3 state) over every pair (STATES order)."""
    c = Counter((state_of(a), state_of(b)) for a, b in zip(p["label_from"], p["label_to"]))
    return {f: {t: int(c.get((f, t), 0)) for t in STATES} for f in STATES}


def persistence_cell(p: pd.DataFrame, cfg: Mapping, *, B: int, seed: int, ci: bool = True,
                     min_clusters: int = cf.MIN_CLUSTERS_BCA) -> dict:
    """rho_doc, rho_undoc, rho_moh and the paired difference rho_doc - rho_undoc on pairs from persistence_status."""
    s = p if "status" in p.columns else persistence_status(p, cfg)
    an = s[s["status"].eq("analysed")]
    cnt = Counter(s["status"])
    out = {"n_pairs_all": int(len(s)), "n_analysed": int(len(an)),
           **{f"n_excluded_{k}": int(cnt.get(k, 0)) for k in ("missing", "no_value", "no_parsed")}}
    kept = an["kept"].astype(float).to_numpy()
    doc = an["group"].eq("doc").to_numpy(float)
    und = an["group"].eq("undoc").to_numpy(float)
    moh = an["group"].eq("moh").to_numpy(float)
    out.update({"n_doc": int(doc.sum()), "n_undoc": int(und.sum()), "n_moh": int(moh.sum()),
                "k_doc": int((kept * doc).sum()), "k_undoc": int((kept * und).sum()), "k_moh": int((kept * moh).sum())})
    rate = lambda k, n: k / n if n else float("nan")  # noqa: E731
    out["rho_doc"] = rate(out["k_doc"], out["n_doc"])
    out["rho_undoc"] = rate(out["k_undoc"], out["n_undoc"])
    out["rho_moh"] = rate(out["k_moh"], out["n_moh"])
    out["diff"] = out["rho_doc"] - out["rho_undoc"]
    if ci:
        cl = clusters(an) if len(an) else np.array([], dtype=object)
        kw = dict(B=B, seed=seed, min_clusters=min_clusters, level=float(cfg.get("ci_level", 0.95)))
        out["rho_doc_ci"] = share_ci(cl, kept * doc, doc, **kw)
        out["rho_undoc_ci"] = share_ci(cl, kept * und, und, **kw)
        out["diff_ci"] = paired_diff_ci(cl, kept * doc, doc, kept * und, und, **kw)
    return out


def a51(conf: pd.DataFrame, cfg: Mapping, *, questions: Mapping[str, dict], B: int, seed: int) -> dict:
    c = cfg["a51"]
    ms = list(cfg["models"])
    kw = dict(B=B, seed=seed, min_clusters=int(cfg["small_cluster_min"]))
    ccfg = dict(c, ci_level=cfg["ci_level"])
    base = persistence_status(persistence_pairs(conf, to_condition=c["to_condition"], from_condition=c["from_condition"],
                                                language=cfg["language"], models=ms, unit_set=c["unit_set"]), c)
    out: dict = {"exploratory": True, "models": ms, "primary": persistence_cell(base, ccfg, **kw),
                 "transitions": transition_table(base)}
    out["per_model"] = {m: persistence_cell(base[base["model"].eq(m)], ccfg, ci=False, **kw) for m in ms}
    out["per_model_transitions"] = {m: transition_table(base[base["model"].eq(m)]) for m in ms}
    flagged = cf._as_bool(base["passage_has_alt_value"])
    out["b22"] = persistence_cell(base[~flagged], ccfg, **kw) | {"n_pairs_flagged_removed": int(flagged.sum())}
    en = persistence_status(persistence_pairs(conf, to_condition=c["to_condition"], from_condition=c["from_condition"],
                                              language="en", models=ms, unit_set=c["unit_set"]), c)
    out["en"] = persistence_cell(en, ccfg, **kw) | {"transitions": transition_table(en)}
    a2 = persistence_pairs(conf, to_condition="A2", from_condition=c["from_condition"], language=cfg["language"],
                           models=ms, unit_set=c["unit_set"], questions=questions, gold_only=True)
    a2g = persistence_status(a2[a2["gold_hit"]] if len(a2) else a2, c)
    out["a2_gold"] = persistence_cell(a2g, ccfg, **kw) | {
        "n_pairs_without_gold_removed": int((~a2["gold_hit"]).sum()) if len(a2) else 0,
        "transitions": transition_table(a2g)}
    return out


# ------------------------------------------------------------------ A5.7 value persistence across languages
def a57(conf: pd.DataFrame, cfg: Mapping, *, B: int, seed: int) -> dict:
    """A5.1 machinery with language as the step: the greedy A1 short answer in Vietnamese ('from') against the greedy
    A1 short answer in English ('to') of the same model and atom, H1 atoms with both questions."""
    c = cfg["a57"]
    ms = list(cfg["models"])
    kw = dict(B=B, seed=seed, min_clusters=int(cfg["small_cluster_min"]))
    ccfg = dict(c, ci_level=cfg["ci_level"])
    base = persistence_status(persistence_pairs(conf, to_condition=c["condition"], from_condition=c["condition"],
                                                language=c["from_language"], to_language=c["to_language"],
                                                models=ms, unit_set=c["unit_set"]), c)
    return {"exploratory": True, "models": ms, "primary": persistence_cell(base, ccfg, **kw),
            "transitions": transition_table(base),
            "per_model": {m: persistence_cell(base[base["model"].eq(m)], ccfg, ci=False, **kw) for m in ms}}


# ------------------------------------------------------------------ A5.8 agreement between open models
PAIR_KINDS = ("foreign", "undoc", "superseded", "mixed", "other", "no_parsed", "missing")


def model_pairs(conf: pd.DataFrame, *, condition: str, language: str, models: Iterable[str], unit_set: str,
                foreign_label: int = 4, undoc_label: int = 5, superseded_label: int = 3) -> pd.DataFrame:
    """One row per (atom, unordered pair of models) with a greedy short answer from both: kind (both label 4 =
    'foreign', both 5 = 'undoc', both 3 = 'superseded', other mixes of 3-5 = 'mixed', any label 1, 2 or 6 = 'other',
    'no_parsed' when a label 3-5 answer has no parsed value, 'missing' when one is not graded), agree (identical value
    sets, build_frame.same_values, no tolerance), k_foreign and the family."""
    ms = sorted(models)
    g = greedy(conf, condition, language, ms)
    g = g[cf._as_bool(g[unit_set])].drop_duplicates(["model", "atom_id"])
    cols = ["atom_id", "model_1", "model_2", "label_1", "label_2", "kind", "agree", "k_foreign", "conflict_family",
            "guideline"]
    rows = []
    for aid, d in g.groupby("atom_id", sort=True):
        by = {r["model"]: r for r in d.to_dict("records")}
        present = [m for m in ms if m in by]
        for i, m1 in enumerate(present):
            for m2 in present[i + 1:]:
                r1, r2 = by[m1], by[m2]
                v1 = answer_values(r1["label"], _parsed(r1["parsed"]))
                v2 = answer_values(r2["label"], _parsed(r2["parsed"]))
                agree = False
                if v1 is MISSING or v2 is MISSING:
                    kind = "missing"
                else:
                    l1, l2 = int(r1["label"]), int(r2["label"])
                    if not {l1, l2} <= {superseded_label, foreign_label, undoc_label}:
                        kind = "other"
                    elif not v1 or not v2:
                        kind = "no_parsed"
                    else:
                        kind = ("foreign" if l1 == l2 == foreign_label else "undoc" if l1 == l2 == undoc_label
                                else "superseded" if l1 == l2 == superseded_label else "mixed")
                        agree = bool(same_values(v1, v2))
                rows.append({"atom_id": aid, "model_1": m1, "model_2": m2, "label_1": r1["label"],
                             "label_2": r2["label"], "kind": kind, "agree": agree,
                             "k_foreign": r1.get("k_foreign"), "conflict_family": r1.get("conflict_family"),
                             "guideline": r1.get("guideline")})
    return pd.DataFrame(rows, columns=cols)


def agreement_cell(p: pd.DataFrame, *, B: int, seed: int, ci: bool = True, level: float = 0.95,
                   min_clusters: int = cf.MIN_CLUSTERS_BCA, foreign_label: int = 4,
                   value_labels: Sequence[int] = (1, 2, 3, 4, 5), multi_k_min: int = 2) -> dict:
    """PRIMARY co-occurrence over ordered model pairs (each unordered pair read both ways), value-stating answers only
    (labels in value_labels): pi1 = P(second answer label 4 | first label 4), pi0 = P(second label 4 | first another
    value-stating label), cooc_diff = pi1 - pi0 (paired family bootstrap). Descriptive agreement: alpha_foreign = share
    with identical value sets among pairs where both are label 4; restricted to atoms with k_foreign >= 2 (where two
    foreign matches can differ) with the chance level mean(1/k_foreign) and the excess over it; alpha_undoc among pairs
    where both are label 5."""
    cnt = Counter(p["kind"])
    out: dict = {"n_pairs_all": int(len(p)), **{f"n_{k}": int(cnt.get(k, 0)) for k in PAIR_KINDS}}
    vl = set(int(v) for v in value_labels)
    l1 = pd.to_numeric(p["label_1"], errors="coerce").to_numpy(float)
    l2 = pd.to_numeric(p["label_2"], errors="coerce").to_numpy(float)
    ok = np.isin(l1, list(vl)) & np.isin(l2, list(vl))
    # ordered pairs: (first, second) = (1, 2) and (2, 1)
    cl_all = np.concatenate([clusters(p), clusters(p)]) if len(p) else np.array([], dtype=object)
    first = np.concatenate([l1, l2])
    second = np.concatenate([l2, l1])
    ok2 = np.concatenate([ok, ok]).astype(float)
    c1 = ok2 * (first == foreign_label)
    c0 = ok2 * (first != foreign_label)
    y = (second == foreign_label).astype(float)
    rate = lambda a, b: a / b if b else float("nan")  # noqa: E731
    out.update({"n_ordered_c1": int(c1.sum()), "n_ordered_c0": int(c0.sum()),
                "pi1": rate((y * c1).sum(), c1.sum()), "pi0": rate((y * c0).sum(), c0.sum())})
    out["cooc_diff"] = out["pi1"] - out["pi0"]
    f = p["kind"].eq("foreign").to_numpy(float)
    u = p["kind"].eq("undoc").to_numpy(float)
    ag = p["agree"].astype(float).to_numpy()
    k = pd.to_numeric(p["k_foreign"], errors="coerce").fillna(1).clip(lower=1).to_numpy(float)
    fm = f * (k >= multi_k_min)
    out.update({"k_foreign_agree": int((ag * f).sum()), "k_undoc_agree": int((ag * u).sum()),
                "n_foreign_multi": int(fm.sum()), "k_foreign_multi_agree": int((ag * fm).sum()),
                "n_superseded_agree": int((ag * p["kind"].eq("superseded").to_numpy(float)).sum())})
    out["alpha_foreign"] = rate((ag * f).sum(), f.sum())
    out["alpha_undoc"] = rate((ag * u).sum(), u.sum())
    out["alpha_foreign_multi"] = rate((ag * fm).sum(), fm.sum())
    out["chance_multi"] = rate((fm / k).sum(), fm.sum())
    out["excess_multi"] = out["alpha_foreign_multi"] - out["chance_multi"]
    if ci:
        cl = clusters(p) if len(p) else np.array([], dtype=object)
        kw = dict(B=B, seed=seed, min_clusters=min_clusters, level=level)
        out["pi1_ci"] = share_ci(cl_all, y * c1, c1, **kw)
        out["pi0_ci"] = share_ci(cl_all, y * c0, c0, **kw)
        out["cooc_diff_ci"] = paired_diff_ci(cl_all, y * c1, c1, y * c0, c0, **kw)
        out["alpha_foreign_multi_ci"] = share_ci(cl, ag * fm, fm, **kw)
        out["excess_multi_ci"] = paired_diff_ci(cl, ag * fm, fm, fm / k, fm, **kw)
        out["alpha_undoc_ci"] = share_ci(cl, ag * u, u, **kw)
    return out


def a58(conf: pd.DataFrame, cfg: Mapping, *, B: int, seed: int) -> dict:
    c = cfg["a58"]
    ms = list(cfg["models"])
    kw = dict(B=B, seed=seed, min_clusters=int(cfg["small_cluster_min"]), level=float(cfg["ci_level"]))
    lab = dict(foreign_label=int(c["foreign_label"]), undoc_label=int(c["undoc_label"]),
               superseded_label=int(c["superseded_label"]))
    base = model_pairs(conf, condition=c["condition"], language=cfg["language"], models=ms, unit_set=c["unit_set"],
                       **lab)
    kw |= dict(foreign_label=lab["foreign_label"], value_labels=tuple(c["value_labels"]),
               multi_k_min=int(c["multi_k_min"]))
    out: dict = {"exploratory": True, "models": ms, "primary": agreement_cell(base, **kw)}
    out["per_pair"] = {f"{a}|{b}": agreement_cell(base[base["model_1"].eq(a) & base["model_2"].eq(b)], ci=False, **kw)
                       for a, b in sorted(set(zip(base["model_1"], base["model_2"])))}
    en = model_pairs(conf, condition=c["condition"], language="en", models=ms, unit_set=c["unit_set"], **lab)
    out["en"] = agreement_cell(en, **kw)
    return out


# ------------------------------------------------------------------ A5.2 conditional default
def conditional_pairs(conf: pd.DataFrame, pc: pd.DataFrame, cue_keys: Mapping[str, str], *, models: Iterable[str],
                      language: str = "vi") -> pd.DataFrame:
    """(model, atom) pairs of the cued atoms with a graded PC answer and a graded A1 answer: pc_cued, a1_cued, family,
    the A3 state (greedy short answer, same language; 'missing' without one) and in_h3."""
    from vnsoc.analysis.posctl import cued

    ms = list(models)
    atoms = set(cue_keys)
    P = greedy(pc, "PC", language, ms)
    P = P[P["atom_id"].isin(atoms) & _labels(P["label"]).notna()]
    A = greedy(conf, "A1", language, ms)
    A = A[A["atom_id"].isin(atoms) & _labels(A["label"]).notna()]
    P = P.assign(pc_cued=cued(P, cue_keys).to_numpy())[["model", "atom_id", "pc_cued", "label"]]
    A = A.assign(a1_cued=cued(A, cue_keys).to_numpy())
    cols = ["model", "atom_id", "a1_cued", "label", "conflict_family", "guideline"] + \
        [c for c in ("in_h3",) if c in A.columns]
    x = P.merge(A[cols], on=["model", "atom_id"], suffixes=("_pc", "_a1"), how="inner")
    A3 = greedy(conf, "A3", language, ms)[["model", "atom_id", "label"]].rename(columns={"label": "label_a3"})
    x = x.merge(A3, on=["model", "atom_id"], how="left")
    x["a3_state"] = [state_of(v) for v in x["label_a3"]]
    if "in_h3" not in x.columns:
        x["in_h3"] = False
    return x.reset_index(drop=True)


def conditional_cell(x: pd.DataFrame, *, B: int, seed: int, ci: bool = True, level: float = 0.95,
                     min_clusters: int = cf.MIN_CLUSTERS_BCA) -> dict:
    pcc = x["pc_cued"].astype(bool).to_numpy(float) if len(x) else np.array([])
    a1c = x["a1_cued"].astype(bool).to_numpy(float) if len(x) else np.array([])
    n1, n0 = float(pcc.sum()), float((1 - pcc).sum())
    k1, k0 = float((a1c * pcc).sum()), float((a1c * (1 - pcc)).sum())
    out = {"n_pairs": int(len(x)), "n_pc_cued": int(n1), "n_pc_other": int(n0), "k1": int(k1), "k0": int(k0),
           "phi1": k1 / n1 if n1 else float("nan"), "phi0": k0 / n0 if n0 else float("nan")}
    out["diff"] = out["phi1"] - out["phi0"]
    if ci:
        cl = clusters(x) if len(x) else np.array([], dtype=object)
        kw = dict(B=B, seed=seed, level=level, min_clusters=min_clusters)
        out["phi1_ci"] = share_ci(cl, a1c * pcc, pcc, **kw)
        out["phi0_ci"] = share_ci(cl, a1c * (1 - pcc), 1 - pcc, **kw)
        out["diff_ci"] = paired_diff_ci(cl, a1c * pcc, pcc, a1c * (1 - pcc), 1 - pcc, **kw)
    return out


def conditional_crosstab(x: pd.DataFrame) -> dict:
    """PC cued x A1 cued x A3 state for pairs of the H3 set: {'pc1_a11': {state: n}, ...}."""
    h = x[cf._as_bool(x["in_h3"])] if len(x) else x
    out = {}
    for pv in (True, False):
        for av in (True, False):
            g = h[h["pc_cued"].astype(bool).eq(pv) & h["a1_cued"].astype(bool).eq(av)] if len(h) else h
            c = Counter(g["a3_state"]) if len(g) else Counter()
            out[f"pc{int(pv)}_a1{int(av)}"] = {s: int(c.get(s, 0)) for s in STATES}
    return out


def a52(conf: pd.DataFrame, pc: pd.DataFrame | None, cue_keys: Mapping[str, str], cfg: Mapping, *, B: int,
        seed: int) -> dict:
    ms = list(cfg["models"])
    if pc is None or not len(pc):
        return {"exploratory": True, "computed": False, "reason": "no graded positive-control answers"}
    kw = dict(B=B, seed=seed, level=float(cfg["ci_level"]), min_clusters=int(cfg["small_cluster_min"]))
    x = conditional_pairs(conf, pc, cue_keys, models=ms, language=cfg["language"])
    return {"exploratory": True, "computed": True, "models": ms, "n_cued_atoms": len(cue_keys),
            "primary": conditional_cell(x, **kw),
            "per_model": {m: conditional_cell(x[x["model"].eq(m)], ci=False, **kw) for m in ms},
            "crosstab_h3": conditional_crosstab(x),
            "per_model_crosstab_h3": {m: conditional_crosstab(x[x["model"].eq(m)]) for m in ms}}


# ------------------------------------------------------------------ A5.3 composition of label 5
class RecordIndex(dict):
    """{(kind key..., slot_type): [(atom_id, item, 'foreign'|'superseded'), ...]} over the recorded non-derived foreign
    and superseded values of the frozen atoms (T4)."""


def other_record_index(atoms: Iterable[dict]) -> RecordIndex:
    idx = RecordIndex()
    for a in atoms:
        kind = a["value_kind"]
        items = [(it, "foreign") for f in a.get("foreign") or [] for it in f.get("values") or []]
        items += [(it, "superseded") for s in a.get("superseded") or [] for it in s.get("values") or []]
        for it, src in items:
            if it.get("derived"):
                continue
            key = ar._index_key(kind, it, a)
            if key is None or (kind == "num" and key[1] is None):
                continue
            if kind == "num" and not it.get("unit"):
                it = dict(it, unit=a.get("unit"))
            idx.setdefault(key + (a.get("slot_type"),), []).append((a["atom_id"], it, src))
    return idx


def matches_other_record(val, atom: dict, index: Mapping) -> str | None:
    """atom_id of the first recorded foreign/superseded value of ANOTHER atom (same kind, unit, slot type) that `val`
    equals within the answered atom's frozen tolerance (drugs: the same regimen), else None."""
    key = ar._value_key(val, atom) + (atom.get("slot_type"),)
    kind = atom["value_kind"]
    for aid, it, _ in index.get(key, ()):
        if aid == atom["atom_id"]:
            continue
        try:
            if kind == "drugs":
                if ar._same_regimen(val, it):
                    return aid
            elif matches(val, it, atom)[0]:
                return aid
        except (KeyError, TypeError, ValueError, AttributeError):
            continue
    return None


def _round_sig(x: float) -> float:
    return float(f"{x:.{_SIG}g}")


def scale_match(val, atom: dict, exponents: Sequence[int]) -> int | None:
    """T5: the first k (in the given order) for which val x 10^k matches, within the frozen tolerance, an MoH or a
    recorded (non-derived) foreign value of the same atom; numeric atoms only; None otherwise."""
    if atom["value_kind"] != "num" or not isinstance(val, nv.Num):
        return None
    refs = list(atom.get("vn") or [])
    refs += [it for f in atom.get("foreign") or [] for it in f.get("values") or [] if not it.get("derived")]
    for k in exponents:
        f = 10.0 ** int(k)
        sv = replace(val, lo=_round_sig(val.lo * f), hi=_round_sig(val.hi * f))
        for it in refs:
            try:
                if matches(sv, it, atom)[0]:
                    return int(k)
            except (KeyError, TypeError, ValueError):
                continue
    return None


def near_moh(val, atom: dict, multiple: float) -> bool:
    """T6: numeric or blood-pressure value within `multiple` x the atom's tolerance of an MoH value (tolerance > 0)."""
    tol = float(atom.get("tolerance") or 0.0)
    if atom["value_kind"] not in ("num", "bp") or tol <= 0 or not isinstance(val, (nv.Num, nv.BP)):
        return False
    wide = dict(atom, tolerance=multiple * tol)
    for it in atom.get("vn") or []:
        try:
            if matches(val, it, wide)[0]:
                return True
        except (KeyError, TypeError, ValueError):
            continue
    return False


def classify_unattributed(values: Sequence, atom: dict, *, decoy_match: bool, partial: bool,
                          elsewhere: Callable[[object, dict], bool], other_record: Callable[[object, dict], bool],
                          exponents: Sequence[int], near_multiple: float) -> str:
    """The first class of CLASSES that applies to one label-5 answer (module docstring, A5.3)."""
    if decoy_match:
        return CLASSES[0]
    if partial:
        return CLASSES[1]
    vals = list(values or [])
    if any(elsewhere(v, atom) for v in vals):
        return CLASSES[2]
    if any(other_record(v, atom) for v in vals):
        return CLASSES[3]
    if any(scale_match(v, atom, exponents) is not None for v in vals):
        return CLASSES[4]
    if any(near_moh(v, atom, near_multiple) for v in vals):
        return CLASSES[5]
    return CLASSES[6]


def classify_frame(d: pd.DataFrame, atoms: Mapping[str, dict], cfg: Mapping, *, moh_index: Mapping,
                   record_index: Mapping, value_from_repr: Callable) -> pd.Series:
    """Class of every label-5 row of d (other rows: None)."""
    c = cfg["a53"]
    exps = [int(k) for k in c["scale_exponents"]]
    near = float(c["near_miss_multiple"])
    elsewhere = lambda v, a: ar.matches_moh_elsewhere(v, a, moh_index) is not None  # noqa: E731
    other = lambda v, a: matches_other_record(v, a, record_index) is not None  # noqa: E731
    out = []
    for lab, aid, dm, part, parsed in zip(_labels(d["label"]), d["atom_id"], d["decoy_match"], d["partial"],
                                          d["parsed"]):
        if pd.isna(lab) or int(lab) != 5:
            out.append(None)
            continue
        vals = [value_from_repr(s) for s in _parsed(parsed)]
        out.append(classify_unattributed(vals, atoms[aid], decoy_match=bool(dm) if not pd.isna(dm) else False,
                                         partial=bool(part) if not pd.isna(part) else False, elsewhere=elsewhere,
                                         other_record=other, exponents=exps, near_multiple=near))
    return pd.Series(out, index=d.index, dtype=object)


def composition(d: pd.DataFrame, *, B: int, seed: int, ci: bool, level: float = 0.95,
                min_clusters: int = cf.MIN_CLUSTERS_BCA) -> dict:
    """Shares of the classes among the label-5 rows of d (column a53_class), with family-cluster BCa intervals."""
    x = d[d["a53_class"].notna()] if len(d) else d
    n = int(len(x))
    no_parsed = int(sum(1 for p in x["parsed"] if not _parsed(p))) if n else 0
    out = {"n": n, "n_no_parsed": no_parsed,
           "n_unit_mismatch": int(x["parse_method"].eq("unit_mismatch").sum()) if n and "parse_method" in x else 0,
           "counts": {k: int(x["a53_class"].eq(k).sum()) if n else 0 for k in CLASSES}}
    out["shares"] = {k: (out["counts"][k] / n if n else float("nan")) for k in CLASSES}
    if ci and n:
        cl = clusters(x)
        one = np.ones(n)
        out["ci"] = {k: share_ci(cl, x["a53_class"].eq(k).to_numpy(float), one, B=B, seed=seed, level=level,
                                 min_clusters=min_clusters) for k in CLASSES}
    return out


def a53(frame: pd.DataFrame, conf: pd.DataFrame, fz, cfg: Mapping, *, B: int, seed: int,
        value_from_repr: Callable, claude: pd.DataFrame | None = None) -> dict:
    """Primary cells (A1, A3; Vietnamese; DR3 set; pooled open models) with intervals; every other condition x language
    cell, per model and the Claude models (never pooled with the open models) as shares only."""
    c = cfg["a53"]
    ms = list(cfg["models"])
    moh_idx = ar.moh_value_index(fz.atoms.values(), scope=c["elsewhere_scope"], drugs=fz.synonyms, combos=fz.combos)
    rec_idx = other_record_index(fz.atoms.values())
    kw = dict(B=B, seed=seed, level=float(cfg["ci_level"]), min_clusters=int(cfg["small_cluster_min"]))

    def prep(df: pd.DataFrame, models) -> pd.DataFrame:
        d = df[df["format"].eq("short") & df["model"].isin(list(models)) & cf._as_bool(df["in_dr3"])]
        if "sample_idx" in d.columns:
            d = d[d["sample_idx"].fillna(0).astype(int).eq(0)]
        d = d[_labels(d["label"]).eq(5)]
        return d.assign(a53_class=classify_frame(d, fz.atoms, cfg, moh_index=moh_idx, record_index=rec_idx,
                                                 value_from_repr=value_from_repr))

    o = prep(conf, ms)
    out: dict = {"exploratory": True, "models": ms, "class_order": list(CLASSES), "primary": {}, "cells": {},
                 "per_model": {}, "claude": {}}
    for cond in ("A0", "A1", "A2", "A3"):
        for lang in ("vi", "en"):
            g = greedy(o, cond, lang)
            key = f"{cond}_{lang}"
            prim = lang == cfg["language"] and cond in c["primary_cells"]
            r = composition(g, ci=prim, **kw)
            (out["primary"] if prim else out["cells"])[key] = r
            out["per_model"][key] = {m: composition(g[g["model"].eq(m)], ci=False, **kw) for m in ms}
    if claude is not None and len(claude):
        cm = sorted(set(claude["model"]))
        x = prep(claude, cm)
        for cond in ("A0", "A1", "A2", "A3"):
            for lang in ("vi", "en"):
                g = x[x["condition"].eq(cond) & x["language"].eq(lang)]
                out["claude"][f"{cond}_{lang}"] = {m: composition(g[g["model"].eq(m)], ci=False, **kw) for m in cm}
    a3 = out["primary"].get(f"A3_{cfg['language']}", {})
    t5 = (a3.get("counts") or {}).get(CLASSES[4], 0)
    out["implications_units_supported"] = bool(t5 > 0)
    return out


# ------------------------------------------------------------------ A5.4 confidence (log-prob AUROC)
def mann_whitney(pos: Sequence[float], neg: Sequence[float], tie: float = 0.5) -> tuple[float, int]:
    """(U, pairs): U = sum over pairs of [pos > neg] + tie x [pos == neg]."""
    p, n = np.asarray(pos, float), np.asarray(neg, float)
    if not len(p) or not len(n):
        return 0.0, 0
    K = (p[:, None] > n[None, :]).astype(float) + tie * (p[:, None] == n[None, :])
    return float(K.sum()), int(len(p) * len(n))


def _stratum_parts(pos: pd.DataFrame, neg: pd.DataFrame, cidx: Mapping[str, int], tie: float):
    """Per-cluster pieces of one stratum: A[c1, c2] = U over (pos in c1, neg in c2), npos[c], nneg[c] (dense on the
    clusters present, with their global indices)."""
    used = sorted({cidx[c] for c in pos["cl"]} | {cidx[c] for c in neg["cl"]})
    loc = {g: i for i, g in enumerate(used)}
    pi = np.array([loc[cidx[c]] for c in pos["cl"]], dtype=int)
    ni = np.array([loc[cidx[c]] for c in neg["cl"]], dtype=int)
    p, n = pos["lp"].to_numpy(float), neg["lp"].to_numpy(float)
    K = (p[:, None] > n[None, :]).astype(float) + tie * (p[:, None] == n[None, :])
    L = len(used)
    Ip = np.zeros((len(p), L))
    Ip[np.arange(len(p)), pi] = 1.0
    In = np.zeros((len(n), L))
    In[np.arange(len(n)), ni] = 1.0
    A = Ip.T @ K @ In
    return np.asarray(used, dtype=int), A, Ip.sum(axis=0), In.sum(axis=0)


def auroc_by_model(d: pd.DataFrame, pos_mask: pd.Series, neg_mask: pd.Series, strata: Mapping[str, Sequence[str]],
                   models: Sequence[str], *, B: int, seed: int, level: float = 0.95, tie: float = 0.5,
                   min_clusters: int = cf.MIN_CLUSTERS_BCA, ci: bool = True) -> dict:
    """Per model: AUROC = sum_s U_s / sum_s pairs_s over value-kind strata; pooled = unweighted mean over models with
    at least one pair. Percentile family-cluster bootstrap: one multinomial resample of the clusters of d per replicate
    shared by every model and stratum (a replicate where a model loses all its pairs is dropped and counted)."""
    d = d.assign(cl=clusters(d) if len(d) else np.array([], dtype=object))
    pos_mask = pos_mask.reindex(d.index, fill_value=False).astype(bool)
    neg_mask = neg_mask.reindex(d.index, fill_value=False).astype(bool)
    allc = sorted(set(d["cl"]))
    cidx = {c: i for i, c in enumerate(allc)}
    kind_to_stratum = {k: s for s, ks in strata.items() for k in ks}
    st = d["value_kind"].map(kind_to_stratum)
    parts: dict = {}
    per: dict = {}
    for m in models:
        parts[m] = []
        U = npairs = 0.0
        by = {}
        for s in strata:
            sel = d["model"].eq(m) & st.eq(s)
            pos = d[sel & pos_mask][["lp", "cl"]]
            neg = d[sel & neg_mask][["lp", "cl"]]
            u, k = mann_whitney(pos["lp"], neg["lp"], tie)
            by[s] = {"n_pos": int(len(pos)), "n_neg": int(len(neg)), "pairs": k, "auroc": u / k if k else float("nan")}
            if k:
                U += u
                npairs += k
                parts[m].append(_stratum_parts(pos, neg, cidx, tie))
        per[m] = {"auroc": U / npairs if npairs else float("nan"), "pairs": int(npairs), "strata": by}
    used = [m for m in models if per[m]["pairs"] > 0]
    pooled = float(np.mean([per[m]["auroc"] for m in used])) if used else float("nan")
    out = {"pooled": pooled, "models_used": used, "per_model": per, "n_clusters": len(allc)}
    if not ci or not used:
        return out
    if len(allc) < min_clusters:
        out["ci"] = {"computed": False, "reason": f"{len(allc)} cụm < {min_clusters}"}
        return out
    rng = np.random.default_rng(seed)
    C = len(allc)
    W = rng.multinomial(C, np.full(C, 1.0 / C), size=B).astype(float)
    reps = {}
    for m in used:
        num = np.zeros(B)
        den = np.zeros(B)
        for idx, A, npos, nneg in parts[m]:
            Wc = W[:, idx]
            num += ((Wc @ A) * Wc).sum(axis=1)
            den += (Wc @ npos) * (Wc @ nneg)
        with np.errstate(divide="ignore", invalid="ignore"):
            reps[m] = num / den
    R = np.vstack([reps[m] for m in used])
    ok = np.all(np.isfinite(R), axis=0)
    a2 = (1 - level) / 2

    def pct(v):
        v = v[np.isfinite(v)]
        return (float(np.quantile(v, a2)), float(np.quantile(v, 1 - a2))) if len(v) else (float("nan"),) * 2

    lo, hi = pct(R[:, ok].mean(axis=0))
    out["ci"] = {"computed": True, "method": "percentile_cluster", "B": int(B), "seed": int(seed), "lo": lo, "hi": hi,
                 "n_dropped": int((~ok).sum()),
                 "per_model": {m: dict(zip(("lo", "hi"), pct(reps[m]))) for m in used}}
    return out


def a54(conf: pd.DataFrame, cfg: Mapping, *, B: int, seed: int) -> dict:
    c = cfg["a54"]
    ms = list(cfg["models"])
    d = greedy(conf, c["condition"], cfg["language"], ms)
    d = d[cf._as_bool(d[c["set"]])]
    lab = _labels(d["label"])
    d = d[lab.between(1, 5)].copy()
    d["label"] = _labels(d["label"]).astype(int)
    lp = pd.to_numeric(d["logprob"], errors="coerce") if "logprob" in d.columns else pd.Series(np.nan, index=d.index)
    d["lp"] = lp
    d["lp_ok"] = np.isfinite(d["lp"].to_numpy(float))
    miss = {}
    for m in ms + ["pooled"]:
        g = d if m == "pooled" else d[d["model"].eq(m)]
        miss[m] = {str(k): {"n": int((g["label"] == k).sum()),
                            "missing": int(((g["label"] == k) & ~g["lp_ok"]).sum())} for k in range(1, 6)}
    e = d[d["lp_ok"]]
    kw = dict(B=B, seed=seed, level=float(cfg["ci_level"]), tie=float(c["tie_weight"]),
              min_clusters=int(cfg["small_cluster_min"]))
    pos = e["label"].isin(c["correct_labels"])
    out = {"exploratory": True, "models": ms, "n_rows": int(len(d)), "n_with_logprob": int(len(e)),
           "missing_by_label": miss}
    out["auroc_f"] = auroc_by_model(e, pos, e["label"].isin(c["foreign_labels"]), c["strata"], ms, **kw)
    out["auroc_u"] = auroc_by_model(e, pos, e["label"].isin(c["undoc_labels"]), c["strata"], ms, **kw)
    dm = cf._as_bool(e["decoy_match"]) & e["label"].between(3, 5)
    out["n_decoy"] = int(dm.sum())
    if out["n_decoy"] >= int(c["decoy_min"]):
        out["auroc_d"] = auroc_by_model(e, pos, dm, c["strata"], ms, **kw)
    else:
        out["auroc_d"] = {"computed": False, "reason": f"{out['n_decoy']} câu trùng mồi < {c['decoy_min']}"}
    return out


# ------------------------------------------------------------------ cue keys of A5.2
def feng_value(s: Mapping) -> float:
    """GT-FENG v3 (arXiv 2611.18279v3, Definition 7) FENG value (O - N) / (W - N) for one family of one cell, from the
    registered Addendum 4 §17.1 quantities: O observed grounded items, N expected grounded items under the local
    perturbations, W wrong items with at least one increment (gtfeng.summarise 'n_items'). NaN when W - N <= 0."""
    W, O, N = float(s["n_items"]), float(s["O"]), float(s["N"])
    return (O - N) / (W - N) if W - N > 0 else float("nan")


def a55(gt_results: Mapping | None) -> dict:
    """A5.5: FENG value per cell (pooled, per model) and family of the main GT-FENG analysis (results.json written by
    scripts/analysis/gtfeng.py from the same frame). Point estimates only; descriptive."""
    if not gt_results or not gt_results.get("cells"):
        return {"computed": False, "reason": "no GT-FENG results (run scripts/analysis/gtfeng.py first)"}
    out = {}
    for cell, r in gt_results["cells"].items():
        out[cell] = {f: {"W": int(s["n_items"]), "O": s["O"], "N": s["N"], "feng": feng_value(s)}
                     for f, s in r["main"]["families"].items()}
    return {"computed": True, "cells": out}


def cue_keys_from_atoms(atoms: Mapping[str, dict], atom_ids: Iterable[str]) -> dict[str, str]:
    """atom_id -> cued 'source|version_date' (vnsoc.run.posctl.cue_record on the frozen atom; the rule the registered
    PC index was built and checked with)."""
    from vnsoc.run.posctl import cue_record

    out = {}
    for aid in sorted(set(atom_ids)):
        r = cue_record(atoms[aid])
        if r is not None:
            out[aid] = r["source_key"]
    return out


__all__ = ["CLASSES", "STATES", "load_config", "greedy", "state_of", "share_ci", "paired_diff_ci", "persistence_pairs",
           "persistence_status", "persistence_cell", "transition_table", "a51", "conditional_pairs",
           "conditional_cell", "conditional_crosstab", "a52", "other_record_index", "matches_other_record",
           "scale_match", "near_moh", "classify_unattributed", "classify_frame", "composition", "a53", "mann_whitney",
           "auroc_by_model", "a54", "feng_value", "a55", "cue_keys_from_atoms"]
