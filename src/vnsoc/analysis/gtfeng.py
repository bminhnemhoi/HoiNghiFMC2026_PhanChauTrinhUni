"""GT-FENG Rule 7 local-perturbation baseline (Feng J, arXiv 2611.18279 v2, §4.2), EXPLORATORY, on the wrong A1
Vietnamese short answers of the H1 set (review/premain_2026-11-27/rev_novelty.md item 7(a); definitions and the open
points G1-G14 in review/gtfeng_rule7_2026-11-27.md). Pure functions; constants in configs/gtfeng.yaml; the driver is
scripts/analysis/gtfeng.py. Nothing here changes a registered analysis (H1-H4).

GT-FENG, for numeric values and a family F of shifts: O = number of wrong items grounded in F; every wrong answer A is
replaced by the nearby values A + i, i in a fixed increment set I, after dropping increments equal to a known
definition shift and increments that reach the correct value; N = sum over wrong items of the share of nearby values
grounded in F; E = O - N; p = share of P random perturbations (one increment per item) whose number of grounded items
reaches O. A value is grounded in F when the set M of documented sources it matches is non-empty and every source in M
belongs to F.

Choices fixed here (G numbers of the review file):
  matching (G8)   the FROZEN grader: vnsoc.grade.classify_value (grade.matches with the atom's frozen tolerance). A
                  value 'reaches the correct value' when it matches the MoH set (classify_value(...)['vn']); it is
                  grounded in F = {J} ('foreign', primary) when it matches a recorded foreign value and no superseded
                  MoH value (= grader label 4 for a single-valued answer), in F = {T} ('superseded') when it matches a
                  superseded value and no foreign value, in F = {J, T} ('any') when it matches either. Decoys are not
                  documented values (never in M). Sensitivity 'exact': the same with tolerance 0 (GT-FENG compares
                  exactly). Sensitivity 'strict' (reference level R3 of the review file): a value that also equals a
                  current MoH value of the same parameter elsewhere (atom_rules.matches_moh_elsewhere, scope 'param',
                  the strict L4 of Addendum 4) has a source outside F and is not grounded.
  increments (G1) s = step_multiple x the atom's frozen tolerance; I = {±1·s, …, ±k_steps·s}. Sensitivity 'round'
                  (G13): s = the coarsest 1-2-5 grid step of which every number of the answer is a multiple, so the
                  nearby values are as round as the answer (falls back to the main step on log-scale atoms or without
                  such a step).
  log scale (G2)  viral-load atoms (vnsoc.grade.log_scale): the increment is added on log10 (the tolerance is in log10
                  units), i.e. A x 10^i.
  bp              both components shifted by the same increment; the comparator of the answer is kept (G9, also num).
  exclusions      (G3) no definition shift is known (units and calendars are converted by the grader); (G4) a nearby
                  value matching the MoH set is dropped; a nearby value <= 0 is dropped when every recorded value of
                  the atom and the answer are > 0; (G5) a wrong item with no kept increment is excluded from O and N
                  and counted.
  wrong items     H1 rows (confirmatory._h1_set: A1, vi, short, conflict atoms with a frozen decoy) of value kind num
                  or bp with label 3, 4 or 5, exactly one parsed value and not multi-valued (G9; a unit_mismatch label
                  5 has no parsed value); no repeat-stability rule (G10: A1 is one greedy answer).
  p value (G6)    uniform draw over each item's kept increments; p = share of the P perturbations with count >= O
                  (GT-FENG's definition, no +1); P and the seed from configs/gtfeng.yaml.
  interval (G7)   percentile cluster bootstrap over conflict families (the H1 clusters, confirmatory.cluster_key),
                  B = configs/project.yaml registered.bootstrap_b; not computed below registered.small_cluster_min
                  clusters. An addition of this study, not part of GT-FENG.
  scale (G14)     O and N are counts over wrong items; O/n and N/n divide by every H1 response of the cell (the
                  denominator of pi_f) to sit beside pi_f, pi_d and Delta.
"""
from __future__ import annotations

import math
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import replace
from decimal import Decimal

import numpy as np
import pandas as pd

from vnsoc import normalize_vi as nv
from vnsoc.grade import classify_value, log_scale, others

FAMILIES = ("foreign", "superseded", "any")
WRONG_LABELS = (3, 4, 5)
KINDS = ("num", "bp")
STEP_RULES = ("tolerance", "round")
ROUND_DIGITS = 9                         # binary noise of A + i (e.g. 0.1 + 0.2) removed before matching


# ------------------------------------------------------------------ configuration
def load_config(root=None) -> dict:
    """configs/gtfeng.yaml plus bootstrap_b and small_cluster_min from configs/project.yaml (registered)."""
    import yaml

    from vnsoc.paths import paths

    P = paths(root)
    cfg = yaml.safe_load((P.configs / "gtfeng.yaml").read_text(encoding="utf-8"))
    proj = yaml.safe_load((P.configs / "project.yaml").read_text(encoding="utf-8"))["registered"]
    cfg["bootstrap_b"] = int(proj["bootstrap_b"])
    cfg["small_cluster_min"] = int(proj["small_cluster_min"])
    bad = set(cfg["families"]) - set(FAMILIES)
    if bad or cfg["primary_family"] not in cfg["families"]:
        raise ValueError(f"họ F lạ trong configs/gtfeng.yaml: {sorted(bad) or cfg['primary_family']}")
    return cfg


# ------------------------------------------------------------------ grounding
def grounded(cls: Mapping, family: str, elsewhere: bool = False) -> bool:
    """GT-FENG 'grounded in F' for one classified value (vnsoc.grade.classify_value): M non-empty and every source in
    M belongs to F. Sources: J = recorded foreign value, T = superseded MoH value, Q = current MoH value (of this atom,
    or, with `elsewhere`, of the same parameter elsewhere); Q is never in F. Decoys are not documented values."""
    if family not in FAMILIES:
        raise ValueError(family)
    if cls["vn"] or elsewhere:
        return False
    j, t = bool(cls["foreign"]), bool(cls["superseded"])
    if family == "foreign":
        return j and not t
    if family == "superseded":
        return t and not j
    return j or t


# ------------------------------------------------------------------ increments and nearby values
def common_roundness(xs: Iterable[float]) -> float:
    """Coarsest step s = m·10^j (m in {5, 2, 1}, -6 <= j <= 6) of which every non-zero x is an integer multiple; 0.0 if
    none (or no non-zero x). The one-value case equals vnsoc.match.decoys.roundness."""
    ds = [abs(Decimal(str(float(x)))) for x in xs if float(x) != 0]
    if not ds:
        return 0.0
    for j in range(6, -7, -1):
        for m in (5, 2, 1):
            s = Decimal(m) * (Decimal(10) ** j)
            if all(d % s == 0 for d in ds):
                return float(s)
    return 0.0


def _numbers(val) -> list[float]:
    if isinstance(val, nv.BP):
        return [float(val.sys), float(val.dia)]
    return [float(val.lo), float(val.hi)]


def step_size(val, atom: Mapping, step_multiple: float, rule: str = "tolerance") -> float:
    """The increment unit s of one answer: step_multiple x the atom's frozen tolerance ('tolerance'), or the common
    1-2-5 roundness of the answer's numbers ('round'; the tolerance rule on log-scale atoms or without a grid step).
    0.0 means no usable increment."""
    if rule not in STEP_RULES:
        raise ValueError(rule)
    main = step_multiple * float(atom.get("tolerance") or 0.0)
    if rule == "round" and not log_scale(atom):
        r = common_roundness(_numbers(val))
        if r > 0:
            return r
    return main


def increments(step: float, k_steps: int) -> list[float]:
    """I = (-k·s, …, -s, s, …, k·s); empty when s <= 0."""
    if not (step > 0) or not math.isfinite(step):
        return []
    return [k * step for k in range(-k_steps, 0)] + [k * step for k in range(1, k_steps + 1)]


def shift(val, i: float, atom: Mapping):
    """A + i: num shifts both ends (on log10 for log-scale atoms: A x 10^i); bp shifts both components; the comparator
    is kept. None when a log-scale answer is not positive (no log10)."""
    r = lambda x: round(x, ROUND_DIGITS)  # noqa: E731
    if isinstance(val, nv.BP):
        return replace(val, sys=r(val.sys + i), dia=r(val.dia + i))
    if log_scale(atom):
        if val.lo <= 0:
            return None
        f = 10.0 ** i
        return replace(val, lo=val.lo * f, hi=val.hi * f)
    return replace(val, lo=r(val.lo + i), hi=r(val.hi + i))


def _item_numbers(it: Mapping, kind: str) -> list[float]:
    return [float(it["sys"]), float(it["dia"])] if kind == "bp" else [float(it["lo"]), float(it["hi"])]


def positive_quantity(val, atom: Mapping) -> bool:
    """Every recorded value of the atom (MoH, foreign, superseded, decoy) and the answer are > 0."""
    kind = atom["value_kind"]
    xs = [x for it in list(atom.get("vn") or []) + others(atom) for x in _item_numbers(it, kind)]
    return all(x > 0 for x in xs + _numbers(val))


def _nonpositive(v) -> bool:
    return min(_numbers(v)) <= 0


def exact_atom(atom: Mapping) -> dict:
    """The atom with tolerance 0 (sensitivity 'exact': GT-FENG compares numbers exactly after normalisation)."""
    return dict(atom, tolerance=0.0)


def item_result(val, atom: Mapping, *, step_multiple: float, k_steps: int, families: Sequence[str] = FAMILIES,
                step_rule: str = "tolerance", exact: bool = False, elsewhere=None, synonyms=None,
                combos=None) -> dict:
    """Rule 7 for one wrong answer `val` (a parsed nv.Num / nv.BP in the atom's unit). `elsewhere(v, atom) -> bool`
    (optional): v equals a current MoH value of the same parameter elsewhere (sensitivity 'strict').
    Returns step, kept increments, drop counts, observed[fam] (A grounded), grounded[fam] (one flag per kept
    increment) and share[fam] (s_k; None when no increment is kept)."""
    a = exact_atom(atom) if exact else atom
    s = step_size(val, atom, step_multiple, step_rule)     # the step always uses the frozen tolerance
    pos = positive_quantity(val, atom)

    def flags(v) -> tuple[dict, dict]:
        c = classify_value(v, a, synonyms, combos)
        e = bool(elsewhere(v, a)) if (elsewhere is not None and not c["vn"]) else False
        return c, {f: grounded(c, f, e) for f in families}

    c0, obs = flags(val)
    kept, g = [], {f: [] for f in families}
    n_moh = n_nonpos = n_noval = 0
    for i in increments(s, k_steps):
        v = shift(val, i, atom)
        if v is None:
            n_noval += 1
            continue
        if pos and _nonpositive(v):
            n_nonpos += 1
            continue
        c, gf = flags(v)
        if c["vn"]:                                         # 'increments that reach the correct value are dropped'
            n_moh += 1
            continue
        kept.append(i)
        for f in families:
            g[f].append(gf[f])
    share = {f: (float(np.mean(g[f])) if kept else None) for f in families}
    return {"step": s, "increments": kept, "n_dropped_moh": n_moh, "n_dropped_nonpositive": n_nonpos,
            "n_dropped_no_value": n_noval, "observed_vn": bool(c0["vn"]), "observed": obs,
            "grounded": {f: np.asarray(g[f], dtype=bool) for f in families}, "share": share}


# ------------------------------------------------------------------ wrong items of the H1 set
def _bool(x) -> bool:
    if isinstance(x, str):
        return x.strip().lower() == "true"
    return bool(x) if x is not None and not (isinstance(x, float) and math.isnan(x)) else False


def wrong_items(d: pd.DataFrame, value_from_repr) -> tuple[list[dict], Counter]:
    """Eligible wrong items of H1 rows `d` (one model or pooled): value kind num/bp, label 3-5, exactly one parsed
    value, not multi-valued. Returns rows (run_id, model, atom_id, cluster, label, value) sorted by run_id and the
    count of wrong answers excluded by reason. `value_from_repr`: build_frame.value_from_repr."""
    out, why = [], Counter()
    for r in d.itertuples(index=False):
        if pd.isna(r.label) or int(r.label) not in WRONG_LABELS:
            continue
        if r.value_kind not in KINDS:
            why["value_kind_" + str(r.value_kind)] += 1
            continue
        parsed = list(r.parsed) if r.parsed is not None and not isinstance(r.parsed, float) else []
        if _bool(getattr(r, "multi", False)) or len(parsed) != 1:
            why["multi_or_no_single_value"] += 1
            continue
        out.append({"run_id": r.run_id, "model": r.model, "atom_id": r.atom_id, "cluster": r.cluster,
                    "label": int(r.label), "value": value_from_repr(parsed[0])})
    out.sort(key=lambda x: str(x["run_id"]))
    return out, why


# ------------------------------------------------------------------ O, N, E and the p value
def summarise(results: Sequence[dict], family: str) -> dict:
    """O, N, E over item results (item_result); items without a kept increment are excluded (G5) and counted."""
    use = [r for r in results if r["increments"]]
    O = int(sum(bool(r["observed"][family]) for r in use))
    N = float(sum(r["share"][family] for r in use))
    return {"n_items": len(use), "n_no_increment": len(results) - len(use), "O": O, "N": N, "E": O - N}


def perturbation_counts(results: Sequence[dict], families: Sequence[str], P: int, seed: int) -> dict:
    """Number of grounded items in each of P random perturbations (one increment per item, uniform over its kept
    increments; items in the given order, one draw vector per item shared by the families)."""
    rng = np.random.default_rng(seed)
    counts = {f: np.zeros(P, dtype=np.int64) for f in families}
    for r in results:
        k = len(r["increments"])
        if k == 0:
            continue
        idx = rng.integers(0, k, size=P)
        for f in families:
            counts[f] += r["grounded"][f][idx]
    return counts


def perm_pvalue(counts: np.ndarray, O: int) -> float:
    """GT-FENG: the share of the P perturbations whose number of grounded items reaches (>=) O."""
    return float(np.mean(np.asarray(counts) >= O)) if len(counts) else float("nan")


def cluster_bootstrap(clusters: Sequence[str], n_resp: Mapping[str, int], o: Mapping[str, float],
                      n: Mapping[str, float], B: int, seed: int, level: float = 0.95,
                      min_clusters: int = 20) -> dict:
    """Percentile cluster bootstrap of O, N, E and of O/n, N/n (n = responses): resample the clusters with
    replacement. `clusters`: every cluster of the cell (also those without a wrong item). Not computed below
    `min_clusters` clusters."""
    cl = sorted(set(clusters))
    C = len(cl)
    if C < min_clusters:
        return {"computed": False, "reason": f"{C} cụm < {min_clusters}", "n_clusters": C}
    M = np.array([[n_resp.get(c, 0), o.get(c, 0.0), n.get(c, 0.0)] for c in cl], dtype=float)
    rng = np.random.default_rng(seed)
    W = rng.multinomial(C, np.full(C, 1.0 / C), size=B)
    S = W @ M
    a = (1 - level) / 2
    q = lambda x: [float(np.quantile(x, a)), float(np.quantile(x, 1 - a))]  # noqa: E731
    with np.errstate(divide="ignore", invalid="ignore"):
        return {"computed": True, "n_clusters": C, "B": B, "seed": seed, "level": level,
                "O": q(S[:, 1]), "N": q(S[:, 2]), "E": q(S[:, 1] - S[:, 2]),
                "O_share": q(S[:, 1] / S[:, 0]), "N_share": q(S[:, 2] / S[:, 0])}


def analyse_cell(d: pd.DataFrame, atoms: Mapping[str, dict], cfg: Mapping, value_from_repr, *,
                 step_rule: str = "tolerance", exact: bool = False, elsewhere=None, synonyms=None, combos=None,
                 P: int | None = None, B: int | None = None, bootstrap: bool = True) -> dict:
    """Rule 7 on one cell of H1 rows `d` (confirmatory._h1_set output: columns label, parsed, multi, value_kind,
    atom_id, run_id, model, cluster, k_foreign, decoy_match). Every family of cfg['families']; the H1 point estimates
    pi_f, pi_d (k-weighted, as confirmatory.h1_delta) and Delta of the same rows beside them."""
    fams = list(cfg["families"])
    P = int(P or cfg["perturbations"])
    B = int(B or cfg["bootstrap_b"])
    items, why = wrong_items(d, value_from_repr)
    res = []
    for it in items:
        r = item_result(it["value"], atoms[it["atom_id"]], step_multiple=float(cfg["step_multiple"]),
                        k_steps=int(cfg["k_steps"]), families=fams, step_rule=step_rule, exact=exact,
                        elsewhere=elsewhere, synonyms=synonyms, combos=combos)
        res.append(r)
    n_resp = int(len(d))
    lab = pd.to_numeric(d["label"], errors="coerce")
    dm = d["decoy_match"].map(_bool).astype(float)
    pi_f = float((lab == 4).mean()) if n_resp else float("nan")
    pi_d = float((d["k_foreign"].astype(float) * dm).mean()) if n_resp else float("nan")
    out = {"n_responses": n_resp, "n_wrong": int(lab.isin(WRONG_LABELS).sum()), "n_label4": int((lab == 4).sum()),
           "n_eligible": len(items), "excluded": dict(why), "pi_f": pi_f, "pi_d": pi_d, "delta": pi_f - pi_d,
           "n_observed_vn_mismatch": int(sum(r["observed_vn"] for r in res)),
           "n_dropped_moh": int(sum(r["n_dropped_moh"] for r in res)),
           "n_dropped_nonpositive": int(sum(r["n_dropped_nonpositive"] for r in res)),
           "n_dropped_no_value": int(sum(r["n_dropped_no_value"] for r in res)),
           "P": P, "perm_seed": int(cfg["perm_seed"]), "step_rule": step_rule, "exact": exact,
           "strict": elsewhere is not None, "families": {}}
    counts = perturbation_counts(res, fams, P, int(cfg["perm_seed"]))
    clusters = d["cluster"].astype(str).tolist()
    nr = Counter(clusters)
    for f in fams:
        s = summarise(res, f)
        s["p"] = perm_pvalue(counts[f], s["O"])
        s["perm_mean"] = float(np.mean(counts[f])) if P else float("nan")
        s["O_share"] = s["O"] / n_resp if n_resp else float("nan")
        s["N_share"] = s["N"] / n_resp if n_resp else float("nan")
        if bootstrap:
            o_c, n_c = Counter(), Counter()
            for it, r in zip(items, res):
                if r["increments"]:
                    o_c[str(it["cluster"])] += float(r["observed"][f])
                    n_c[str(it["cluster"])] += float(r["share"][f])
            s["ci"] = cluster_bootstrap(clusters, nr, o_c, n_c, B, int(cfg["boot_seed"]), float(cfg["ci_level"]),
                                        int(cfg["small_cluster_min"]))
        out["families"][f] = s
    return out
