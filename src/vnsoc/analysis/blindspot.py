"""S5, the blind-spot test of Addendum 7: the extension rows (addendum draft, section 2.3) and the main-model rows
(section 4.5). Plan: review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md, section S5; addendum draft:
review/method_upgrade_2026-12-23/addendum7_draft_stored.md. Where the two differ the addendum governs.
Written by an AI agent (Claude) on 24 December 2026; no person has checked this code.

Functions only. The commands are in scripts/analysis/blindspot.py, which alone calls the gate
(vnsoc.analysis.addendum7_gate) and vnsoc.numbers.put. Nothing here reads a file of answers.

Estimands (section 2.3). Pairs (model, item) of the H1 items at A1; rho_g = share of pairs whose English value set is
identical to the Vietnamese one, by the group g of the Vietnamese answer.
  C_u = rho_doc - rho_undoc       the contrast that Addendum 5 registered as A5.7 for the three main models
  C_d = rho_strict - rho_decoy    the control for parsing noise; estimated only with at least DECOY_MIN decoy pairs
  J   = rho_moh - rho_doc
Pairs: addendum5.persistence_pairs and persistence_status, unchanged, with the block a57 of configs/addendum5.yaml;
only pairs with status 'analysed' enter. Groups by the Vietnamese answer: doc = label 3 or 4; undoc = label 5;
moh = label 1 or 2; strict = label 4 and sensitivity_m2.label4_strict True; decoy = label 5 with decoy_match and
sensitivity_m2.decoy_strict True. A decoy match with label 3 or 4 is left out of the decoy group and counted.
Interval: one call of addendum5.paired_diff_ci per contrast (BCa of Addendum 5 on cluster sums, NOT the conservative
rule), clusters from confirmatory.cluster_key on ALL analysed pairs: conflict families (governing row) and
guidelines (companion row).

Supplementary table, nine rows in the order of the addendum: SUPPLEMENTARY. Fixed sentences, verbs and labels are
constants copied from the addendum draft; tests/test_blindspot.py checks each against the draft file. A result enters
a sentence only as a word chosen by a rule (a verb, the number of models as a word), never as a typed digit.

  status_frame, pair_frame      the pairs with status, groups and strict flags
  contrast, contrasts           C_u, C_d, J with the Addendum 5 interval
  by_developer, excluded, no_value_as_changed, by_value_kind, confidence, cooccurrence   rows 1 to 9
  sentences                     the fixed sentences of section 2.3 (extension rows only)
  analysis                      everything above for one frame
  reproduce_a57, require_a57    C_u on the frozen frame against the registry keys a5.lang.* (section 4.5)
  build_keys                    the registry keys ext.bs.* (extension) and bs.* (main models)
"""
from __future__ import annotations

import copy
import math
import re
from collections.abc import Iterable, Mapping

import numpy as np
import pandas as pd

from vnsoc.analysis import addendum5 as a5
from vnsoc.analysis import atom_rules as ar
from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import results_main as rm
from vnsoc.analysis import sensitivity_m2 as sm

# ------------------------------------------------------------------ fixed text, copied from the addendum draft
LABEL_EXT = "pre-specified, not independent of the main results"                  # section 2.0
LABEL_MAIN = "exploratory, post hoc"                                              # section 4.0
LABEL_A57 = "registered A5.7 value"                                               # section 4.5 (frozen-frame row)
TAG_EXT = "(pre-specified in Addendum 7; not independent of the main results)"    # section 2.3, end of each sentence
VERBS = {"above": "was above zero", "zero": "was not distinguishable from zero", "below": "was below zero"}
S_BOTH = ("In nine further models, a documented foreign value recurred across languages more often than an "
          "unattributed value and more often than a decoy match.")
S_ONE_ZERO = "… more often than [X]; against [Y] the difference was not distinguishable from zero."
S_ONE_BELOW = "… more often than [X]; against [Y] the difference was below zero."
S_NOT_ESTIMATED = ("In nine further models, a documented foreign value [recurred | did not recur] across languages "
                   "more often than an unattributed value; the decoy contrast could not be estimated.")
S_NEITHER = ("In nine further models, documented foreign values did not recur across languages more often than "
             "other wrong values.")
S_J = ("For MoH values against documented foreign values there was [at most a weak signal (upper limit below 0.10) "
       "| a signal].")
CLAUSE_GUIDELINE = "With guideline clusters, the interval included zero."
CLAUSE_DEVELOPERS = "The difference varied between developers."
CLAUSE_E1 = "E1 was not supported; this result does not change that."
BARRED = ("replicated", "confirmed", "first")                                     # and any link to the RQ3 result
NOT_ESTIMATED_N = "not estimated (n pairs)"                                       # C_d below the minimum
NOT_ESTIMATED = "not estimated"                                                   # row 7, a level with an empty group
NOT_APPLICABLE = "not applicable"                                                 # row 8, no recorded log-probability
DECISION = "No decision."
TABLE = "Table A6.22"
TABLE_NOTE = ("The intervals of this section are 95% intervals, one per row, not adjusted for the eight rows and "
              "seven companion intervals. No row carries a decision.")           # section 2.0, under Table A6.22
RULE_BCA = "The Addendum 5 BCa interval on cluster sums, with the same resamples and seed."
RULE_NOT_CONSERVATIVE = "these rows do not use the conservative rule of section 2.0"
RULE_DEVELOPERS = "Mean and t interval on developers minus 1 degrees of freedom (pooled pairs are not developer-balanced)"
RULE_NONE = "no interval"
ROLE = {"family": "Governing row", "guideline": "Companion row"}
DEFINITION = {"c_u": "C_u = ρ_doc − ρ_undoc", "c_d": "C_d = ρ_strict − ρ_decoy", "j": "J = ρ_moh − ρ_doc"}
FRAME = {"extension": "graded extension tables of the registered grading step",
         "main": "main frame of section 4.0 (grader 1.4.0)", "frozen": "frozen frame (grader 1.3.5)"}
STATUS_A57 = "the registered A5.7 value is the one on the frozen frame"           # section 4.5
J_KNOWN = "the point value of J for these models was knowable before this plan"   # section 4.5
J_REGISTRY = ("For the three main models the registry gives J on the frozen frame as `a5.lang.rho_moh` minus "
              "`a5.lang.rho_doc`.")
AGAINST_NEITHER = "If neither contrast is above zero, the A5.7 pattern belongs to three models."
AGAINST_J = "If J shows a signal, the article's explanation of the weak abstention result is wrong."
MINIMUM_NOTE = ("With 10 decoy pairs the exact 95% interval of ρ_decoy alone is 0.31 wide at best (10 of 10: 0.69 to "
                "1.00) and 0.63 wide at 5 of 10 (0.19 to 0.81).")
# the nine rows of the supplementary table, in the order of section 2.3 (each title is a phrase of the draft)
SUPPLEMENTARY = (
    ("by_developer", "C_u and C_d by developer"),
    ("excluded", "Pairs excluded, by reason and group"),
    ("decoy_l34", "Decoy matches with label 3 or 4 left out (count)"),
    ("no_value", "C_u, C_d and J with an English answer without a value counted as changed"),
    ("en_vi", "English to Vietnamese"),
    ("a0_a1", "A0 to A1"),
    ("by_value_kind", "C_u and C_d by value kind"),
    ("a54", "`addendum5.a54` on a config copy with `set: in_h1`"),
    ("a58", "`addendum5.a58` on a config copy"),
)

# ------------------------------------------------------------------ fixed numbers and sets of sections 2.3 and 4.5
DECOY_MIN = 10                  # "C_d is estimated only with at least 10 decoy pairs" (borrowed from a54.decoy_min)
MINIMUM_STATED = ((10, 10, 0.69, 1.00, 0.31), (5, 10, 0.19, 0.81, 0.63))    # (kept, pairs, lower, upper, width)
J_WEAK_UPPER = 0.10             # "at most a weak signal" only with an upper limit below this
A57_TOL = 0.001                 # the frozen-frame C_u "reproduces the a5.lang.* keys to 0.001"
B_STATED, SEED_STATED, MIN_CLUSTERS_STATED, LEVEL_STATED = 10_000, 20261001, 20, 0.95
UNIT_SET = "in_h1"
A57_BLOCK = {"value_labels": [1, 2, 3, 4, 5], "doc_labels": [3, 4], "undoc_labels": [5], "condition": "A1",
             "from_language": "vi", "to_language": "en", "unit_set": UNIT_SET}
MOH_LABELS, DOC_LABELS, UNDOC_LABELS, STRICT_LABEL, DECOY_LABEL = (1, 2), (3, 4), (5,), 4, 5
# the arguments of addendum5.persistence_pairs: the governing rows, row 5 and row 6 of the supplementary table
STEPS = {"vi_en": {"from_condition": "A1", "to_condition": "A1", "language": "vi", "to_language": "en"},
         "en_vi": {"from_condition": "A1", "to_condition": "A1", "language": "en", "to_language": "vi"},
         "a0_a1": {"from_condition": "A0", "to_condition": "A1", "language": "vi", "to_language": None}}
GROUPS = ("moh", "doc", "undoc", "strict", "decoy")
CONTRASTS = {"c_u": ("doc", "undoc"), "c_d": ("strict", "decoy"), "j": ("moh", "doc")}
REASONS = ("missing", "no_value", "no_parsed")              # the statuses of persistence_status other than analysed
KINDS = ("num", "bp", "schedule", "drugs", "cat")           # levels of the atom field value_kind, order of row 7
PREFIX = {"extension": "ext.bs", "main": "bs"}
LABEL = {"extension": LABEL_EXT, "main": LABEL_MAIN}
SECTION = {"extension": "2.3", "main": "4.5"}
WORDS = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven")
A57_KEYS = ("a5.lang.n_pairs", "a5.lang.n_analysed", "a5.lang.n_doc", "a5.lang.n_undoc", "a5.lang.rho_doc",
            "a5.lang.rho_doc_ci", "a5.lang.rho_undoc", "a5.lang.rho_undoc_ci", "a5.lang.rho_moh", "a5.lang.diff",
            "a5.lang.diff_ci")                              # plus rho_doc, rho_undoc and diff of each main model


class NotReproduced(RuntimeError):
    """C_u on the frozen frame does not reproduce the registry keys a5.lang.* (section 4.5)."""


class Mismatch(RuntimeError):
    """The inputs are not the ones the addendum fixes (config block, models, strict flags of the graded tables)."""


# ------------------------------------------------------------------ configuration
def config(root=None) -> dict:
    """configs/addendum5.yaml through the registered loader, with the values that section 2.3 states checked."""
    cfg = a5.load_config(root)
    check_config(cfg)
    return cfg


def check_config(cfg: Mapping) -> None:
    """The block a57 and the bootstrap constants are those the addendum states (section 2.3, "Functions")."""
    got = {k: cfg["a57"].get(k) for k in A57_BLOCK}
    if got != A57_BLOCK:
        raise Mismatch(f"khối a57 của configs/addendum5.yaml khác khối mà Addendum 7 mục 2.3 nêu: {got}")
    stated = (int(cfg["bootstrap_b"]), int(cfg["boot_seed"]), int(cfg["small_cluster_min"]), float(cfg["ci_level"]))
    if stated != (B_STATED, SEED_STATED, MIN_CLUSTERS_STATED, LEVEL_STATED):
        raise Mismatch(f"B, seed, số cụm tối thiểu hoặc mức tin cậy khác Addendum 7 mục 2.3: {stated}")
    if int(cfg["a54"]["decoy_min"]) != DECOY_MIN:
        raise Mismatch("a54.decoy_min khác mức tối thiểu 10 cặp mồi mà Addendum 7 mục 2.3 mượn")


def resamples(cfg: Mapping) -> dict:
    """B, seed, the minimum number of clusters and the level of configs/addendum5.yaml, as paired_diff_ci takes them."""
    return {"B": int(cfg["bootstrap_b"]), "seed": int(cfg["boot_seed"]),
            "min_clusters": int(cfg["small_cluster_min"]), "level": float(cfg["ci_level"])}


def strict_index(fz):
    """The index of the registered strict rule (atom_rules.STRICT_PRIMARY), built once and passed to label4_strict and
    decoy_strict; it is the index these two functions build themselves when none is passed."""
    return ar.moh_value_index(fz.atoms.values(), scope=ar.STRICT_PRIMARY, drugs=fz.synonyms, combos=fz.combos)


def main_developers(models: Iterable[str]) -> dict[str, str]:
    """Row 1 for the main models. configs/models.yaml names no developer; each of the three main models stands for
    itself (section 4.5: "the three main models in the place of the core models")."""
    return {m: m for m in models}


def extension_frame(frame: pd.DataFrame, models: Iterable[str]) -> pd.DataFrame:
    """The rows of the models that E1 used (section 2.0). A model of E1 without a row is an error, not a silent drop."""
    models = list(models)
    missing = sorted(set(models) - set(frame["model"].unique()))
    if not models or missing:
        raise Mismatch(f"mô hình của E1 không có trong bảng mở rộng đã chấm: {missing or 'danh sách rỗng'}")
    return frame[frame["model"].isin(models)].reset_index(drop=True)


# ------------------------------------------------------------------ small helpers
def _bool(s: pd.Series) -> pd.Series:
    return s.astype("boolean").fillna(False).astype(bool)


def _as_list(x) -> list:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return []
    return list(x)


def _finite(x) -> bool:
    return x is not None and isinstance(x, (int, float, np.floating, np.integer)) and math.isfinite(float(x))


def _rate(k: float, n: float) -> float:
    return float(k) / float(n) if n else float("nan")


def state(lo, hi) -> str:
    """'above' (lower limit above 0), 'below' (upper limit below 0), 'zero' (the interval includes 0), or 'none'
    (no interval)."""
    if not (_finite(lo) and _finite(hi)):
        return "none"
    return "above" if lo > 0 else "below" if hi < 0 else "zero"


def exact_interval(k: int, n: int, level: float = LEVEL_STATED) -> tuple[float, float]:
    """Exact binomial (Clopper-Pearson) interval of the share k/n: the rule behind the widths that section 2.3 states
    for the minimum of 10 decoy pairs."""
    from scipy import stats

    if not 0 <= k <= n or n < 1:
        raise ValueError("cần 0 <= k <= n và n >= 1")
    a = (1 - level) / 2
    lo = 0.0 if k == 0 else float(stats.beta.ppf(a, k, n - k + 1))
    hi = 1.0 if k == n else float(stats.beta.ppf(1 - a, k + 1, n - k))
    return lo, hi


def minimum_statement() -> dict:
    """The minimum for C_d with the exact interval widths of the addendum, recomputed (no answer is used)."""
    rows = []
    for k, n, lo_s, hi_s, w_s in MINIMUM_STATED:
        lo, hi = exact_interval(k, n)
        rows.append({"kept": k, "pairs": n, "lo": lo, "hi": hi, "width": hi - lo, "stated": [lo_s, hi_s, w_s],
                     "agrees": bool(round(lo, 2) == lo_s and round(hi, 2) == hi_s and round(hi - lo, 2) == w_s)})
    return {"decoy_min": DECOY_MIN, "rule": "exact binomial", "note": MINIMUM_NOTE, "rows": rows}


def not_estimated_n(n: int) -> str:
    """'not estimated (n pairs)' with the number of decoy pairs in the place of n."""
    return NOT_ESTIMATED_N.replace("(n ", f"({int(n)} ")


def jsonable(x):
    """A structure that json.dumps writes as strict JSON: numpy scalars as numbers, NaN and infinity as null."""
    if isinstance(x, Mapping):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, set, frozenset, np.ndarray)):
        return [jsonable(v) for v in x]
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return float(x) if math.isfinite(float(x)) else None
    return x


# ------------------------------------------------------------------ pairs, groups and strict flags
def status_frame(conf: pd.DataFrame, cfg: Mapping, models: Iterable[str], step: str = "vi_en") -> pd.DataFrame:
    """addendum5.persistence_pairs and persistence_status, unchanged: one row per (model, item) with both greedy short
    answers, with status, group and kept. `step`: 'vi_en' (the governing rows), 'en_vi' (row 5), 'a0_a1' (row 6)."""
    st = STEPS[step]
    p = a5.persistence_pairs(conf, from_condition=st["from_condition"], to_condition=st["to_condition"],
                             language=st["language"], to_language=st["to_language"], models=list(models),
                             unit_set=UNIT_SET)
    if p.duplicated(["model", "atom_id"]).any():
        raise Mismatch(f"bước {step}: một cặp (mô hình, mẩu) có hơn một câu trả lời; mỗi cặp chỉ được đếm một lần")
    return a5.persistence_status(p, cfg["a57"])


def strict_flags(conf: pd.DataFrame, fz, models: Iterable[str], *, condition: str, language: str,
                 index=None) -> pd.DataFrame:
    """Per greedy short answer of one cell on the H1 items: decoy_match, l4_strict (label 4 and label4_strict True)
    and d_strict (a decoy match and decoy_strict True). The pairs frame of persistence_pairs carries no decoy_match
    or format column, so the flags are computed on these rows and merged on (model, atom_id)."""
    rows = a5.greedy(conf, condition, language, list(models))
    rows = rows[_bool(rows[UNIT_SET])].reset_index(drop=True)
    rows = rows.assign(label=pd.to_numeric(rows["label"], errors="coerce"),
                       parsed=[_as_list(x) for x in rows["parsed"]])
    index = index if index is not None else strict_index(fz)
    s = sm.label4_strict(rows, fz.atoms, index=index)
    d = sm.decoy_strict(rows, fz.atoms, index=index)
    return pd.DataFrame({"model": rows["model"].to_numpy(), "atom_id": rows["atom_id"].to_numpy(),
                         "decoy_match": _bool(rows["decoy_match"]).to_numpy(),
                         "l4_strict": s.eq(True).to_numpy(dtype=bool), "d_strict": d.eq(True).to_numpy(dtype=bool)})


def with_groups(s: pd.DataFrame, flags: pd.DataFrame | None = None) -> pd.DataFrame:
    """The pairs with one column per group of the answer the pair starts from: in_moh, in_doc, in_undoc and, with
    `flags`, in_strict, in_decoy and decoy_l34 (a decoy match with label 3 or 4: left out of the decoy group and
    counted). Groups are read from the label, for every pair; on analysed pairs they must be the groups of
    persistence_status."""
    d = s.reset_index(drop=True).copy()
    lab = pd.to_numeric(d["label_from"], errors="coerce")
    d["in_moh"], d["in_doc"], d["in_undoc"] = lab.isin(MOH_LABELS), lab.isin(DOC_LABELS), lab.isin(UNDOC_LABELS)
    an = d["status"].eq("analysed")
    for g in ("moh", "doc", "undoc"):
        if not d.loc[an, f"in_{g}"].eq(d.loc[an, "group"].eq(g)).all():
            raise Mismatch(f"nhóm {g} của persistence_status khác nhóm theo nhãn mà Addendum 7 mục 2.3 nêu")
    if flags is None:
        return d
    n = len(d)
    d = d.merge(flags, on=["model", "atom_id"], how="left", validate="one_to_one")
    if len(d) != n or d[["decoy_match", "l4_strict", "d_strict"]].isna().any().any():
        raise Mismatch("một cặp không có cờ chặt của câu trả lời xuất phát")
    lab = pd.to_numeric(d["label_from"], errors="coerce")
    dm = d["decoy_match"].astype(bool)
    d["in_strict"] = lab.eq(STRICT_LABEL) & d["l4_strict"].astype(bool)
    d["in_decoy"] = lab.eq(DECOY_LABEL) & dm & d["d_strict"].astype(bool)
    d["decoy_l34"] = dm & lab.isin(DOC_LABELS)
    if (d["in_strict"] & d["in_decoy"]).any() or (d["in_doc"] & d["in_undoc"]).any() or \
            (d["in_moh"] & d["in_doc"]).any():
        raise Mismatch("một câu trả lời nằm trong hai nhóm của cùng một đối chiếu")
    return d


def pair_frame(conf: pd.DataFrame, fz, cfg: Mapping, models: Iterable[str], step: str = "vi_en",
               index=None) -> pd.DataFrame:
    """status_frame with the groups, the strict flags of the answer the pair starts from, and the atom field
    value_kind."""
    models, st = list(models), STEPS[step]
    s = status_frame(conf, cfg, models, step)
    fl = strict_flags(conf, fz, models, condition=st["from_condition"], language=st["language"], index=index)
    d = with_groups(s, fl)
    d["value_kind"] = [fz.atoms[a]["value_kind"] for a in d["atom_id"]]
    return d


def analysed(s: pd.DataFrame) -> pd.DataFrame:
    return s[s["status"].eq("analysed")].reset_index(drop=True)


def shares(an: pd.DataFrame) -> dict:
    """n, kept and rho of each group on analysed pairs."""
    kept = an["kept"].to_numpy(dtype=float)
    out = {}
    for g in GROUPS:
        if f"in_{g}" not in an.columns:
            continue
        m = an[f"in_{g}"].to_numpy(dtype=float)
        out[g] = {"n": int(m.sum()), "kept": int((kept * m).sum()), "rho": _rate((kept * m).sum(), m.sum())}
    return out


# ------------------------------------------------------------------ contrasts
def contrast(an: pd.DataFrame, name: str, *, B: int, seed: int, min_clusters: int = MIN_CLUSTERS_STATED,
             level: float = LEVEL_STATED, by: str = "family") -> dict:
    """One contrast of CONTRASTS on analysed pairs: one call of addendum5.paired_diff_ci(cl, kept x g1, g1,
    kept x g0, g0). `an` holds ALL analysed pairs, as in addendum5.persistence_cell, not only those of the two
    groups: otherwise the number of clusters, and below 20 clusters the method, would differ (section 2.3,
    "Interval rule"). by='family' is the governing row, by='guideline' the companion row."""
    g1, g0 = CONTRASTS[name]
    kept = an["kept"].to_numpy(dtype=float)
    a, b = an[f"in_{g1}"].to_numpy(dtype=float), an[f"in_{g0}"].to_numpy(dtype=float)
    cl = cf.cluster_key(an, by) if len(an) else np.array([], dtype=object)
    r = a5.paired_diff_ci(cl, kept * a, a, kept * b, b, B=B, seed=seed, min_clusters=min_clusters, level=level)
    n1, n0, k1, k0 = int(a.sum()), int(b.sum()), int((kept * a).sum()), int((kept * b).sum())
    ok = bool(n1 and n0)
    return {"contrast": name, "groups": [g1, g0], "clusters": by, "estimated": ok,
            "reason": None if ok else "an empty group", "display": None if ok else NOT_ESTIMATED,
            "n1": n1, "k1": k1, "rho1": _rate(k1, n1), "n0": n0, "k0": k0, "rho0": _rate(k0, n0),
            "estimate": r["estimate"], "lo": r["lo"], "hi": r["hi"], "method": r["method"],
            "n_clusters": int(r["n_clusters"]), "state": state(r["lo"], r["hi"]) if ok else "none"}


def contrasts(an: pd.DataFrame, *, B: int, seed: int, min_clusters: int = MIN_CLUSTERS_STATED,
              level: float = LEVEL_STATED, by: str = "family", decoy_min: int = DECOY_MIN) -> dict:
    """C_u, C_d and J. C_d is estimated only with at least `decoy_min` decoy pairs; below it the row is
    'not estimated (n pairs)' and paired_diff_ci is not called for it."""
    kw = dict(B=B, seed=seed, min_clusters=min_clusters, level=level, by=by)
    out = {"c_u": contrast(an, "c_u", **kw), "j": contrast(an, "j", **kw)}
    n_decoy, n_strict = int(an["in_decoy"].sum()), int(an["in_strict"].sum())
    if n_decoy < decoy_min:
        out["c_d"] = {"contrast": "c_d", "groups": list(CONTRASTS["c_d"]), "clusters": by, "estimated": False,
                      "reason": f"fewer than {decoy_min} decoy pairs", "display": not_estimated_n(n_decoy),
                      "n1": n_strict, "n0": n_decoy, "estimate": float("nan"), "lo": float("nan"),
                      "hi": float("nan"), "method": "none", "n_clusters": 0, "state": "none"}
    else:
        out["c_d"] = contrast(an, "c_d", **kw)
        if not out["c_d"]["estimated"]:            # the addendum fixes no display for this case: no strict pair
            out["c_d"]["display"] = NOT_ESTIMATED + " (no strict pair)"
    return {k: out[k] for k in CONTRASTS}


# ------------------------------------------------------------------ supplementary table
def t_on_developers(values: Mapping[str, float], level: float = LEVEL_STATED) -> dict:
    """Mean of the developer values with a t interval on developers minus 1 degrees of freedom (the formula of the
    registered extension.between_developers); no interval with fewer than two developers."""
    from scipy import stats

    v = np.asarray(list(values.values()), dtype=float)
    n = len(v)
    est = float(v.mean()) if n else float("nan")
    se = float(v.std(ddof=1) / np.sqrt(n)) if n > 1 else float("nan")
    h = float(stats.t.ppf(0.5 + level / 2, n - 1) * se) if n > 1 else float("nan")
    return {"estimate": est, "lo": est - h, "hi": est + h, "n_developers": n, "df": max(n - 1, 0),
            "by_developer": {k: float(x) for k, x in values.items()}}


def by_developer(an: pd.DataFrame, developer: Mapping[str, str], models: Iterable[str], *,
                 level: float = LEVEL_STATED, cd_estimated: bool = True) -> dict:
    """Row 1. Developer value: the contrast on the POOLED pairs of that developer's models. A developer with an empty
    group is left out and named. C_d is not estimated here when it is not estimated on all pairs (the minimum of
    section 2.3 is counted on all pairs)."""
    models = list(models)
    unknown = [m for m in models if m not in developer]
    if unknown:
        raise Mismatch(f"mô hình không có nhà phát triển trong cấu hình: {unknown}")
    devs = sorted({developer[m] for m in models})
    dv = an["model"].map(dict(developer))
    kept = an["kept"].to_numpy(dtype=float)
    out = {"developers": devs, "models": {d: [m for m in models if developer[m] == d] for d in devs}}
    for name in ("c_u", "c_d"):
        g1, g0 = CONTRASTS[name]
        if name == "c_d" and not cd_estimated:
            out[name] = {"estimated": False, "display": NOT_ESTIMATED, "left_out": [], "by_developer": {},
                         "estimate": float("nan"), "lo": float("nan"), "hi": float("nan"), "n_developers": 0,
                         "df": 0, "state": "none"}
            continue
        vals, left = {}, []
        for d in devs:
            m = dv.eq(d).to_numpy(dtype=float)
            a, b = m * an[f"in_{g1}"].to_numpy(dtype=float), m * an[f"in_{g0}"].to_numpy(dtype=float)
            if not a.sum() or not b.sum():
                left.append(d)
                continue
            vals[d] = _rate((kept * a).sum(), a.sum()) - _rate((kept * b).sum(), b.sum())
        r = t_on_developers(vals, level)
        out[name] = r | {"estimated": bool(vals), "display": None if vals else NOT_ESTIMATED, "left_out": left,
                         "state": state(r["lo"], r["hi"])}
    return out


def excluded(s: pd.DataFrame) -> dict:
    """Row 2. Pairs that are not analysed, by reason (the status of persistence_status) and by the group of the
    answer the pair starts from; 'none' = no group (label 6 or no label). strict is part of doc and decoy part of
    undoc."""
    out = {}
    for reason in REASONS:
        sub = s[s["status"].eq(reason)]
        row = {"n": int(len(sub))} | {g: int(sub[f"in_{g}"].sum()) for g in GROUPS}
        row["none"] = int((~(sub["in_moh"] | sub["in_doc"] | sub["in_undoc"])).sum())
        out[reason] = row
    return out


def no_value_as_changed(s: pd.DataFrame, cfg: Mapping) -> tuple[pd.DataFrame, int]:
    """Row 4. The analysed pairs plus the pairs with status 'no_value' in which the Vietnamese label is one of
    value_labels, the Vietnamese answer has a parsed value and the English label is not one of value_labels; these
    are added with kept = False. Returns (pairs, number added)."""
    vl = [int(v) for v in cfg["a57"]["value_labels"]]
    lf, lt = pd.to_numeric(s["label_from"], errors="coerce"), pd.to_numeric(s["label_to"], errors="coerce")
    has_value = pd.Series([bool(_as_list(p)) for p in s["parsed_from"]], index=s.index, dtype=bool)
    add = s["status"].eq("no_value") & lf.isin(vl) & has_value & lt.notna() & ~lt.isin(vl)
    d = s.copy()
    d.loc[add, "kept"] = False
    d.loc[add, "status"] = "analysed"
    d["added"] = add
    return analysed(d), int(add.sum())


def by_value_kind(an: pd.DataFrame, *, cd_estimated: bool = True) -> dict:
    """Row 7. One line per level of the atom field value_kind: the group sizes, the two shares and the contrast of
    C_u and of C_d; no interval; a level with an empty group is 'not estimated' (None here)."""
    other = sorted(set(an["value_kind"]) - set(KINDS))
    if other:
        raise Mismatch(f"value_kind ngoài các mức của Addendum 7 mục 2.3: {other}")
    kept = an["kept"].to_numpy(dtype=float)
    out = {}
    for kind in KINDS:
        m = an["value_kind"].eq(kind).to_numpy(dtype=float)
        row: dict = {}
        for g in ("doc", "undoc", "strict", "decoy"):
            x = m * an[f"in_{g}"].to_numpy(dtype=float)
            row[f"n_{g}"], row[f"rho_{g}"] = int(x.sum()), _rate((kept * x).sum(), x.sum())
        for name in ("c_u", "c_d"):
            g1, g0 = CONTRASTS[name]
            ok = bool(row[f"n_{g1}"] and row[f"n_{g0}"]) and (name != "c_d" or cd_estimated)
            row[name] = row[f"rho_{g1}"] - row[f"rho_{g0}"] if ok else None
        out[kind] = row
    return out


def config_copy(cfg: Mapping, models: Iterable[str]) -> dict:
    """A copy of the Addendum 5 config with `models` = the models analysed and a54.set = in_h1 (rows 8 and 9)."""
    c = copy.deepcopy(dict(cfg))
    c["models"] = list(models)
    c["a54"]["set"] = UNIT_SET
    return c


def confidence(conf: pd.DataFrame, cfg: Mapping, models: Iterable[str], *, B: int, seed: int) -> dict:
    """Row 8. addendum5.a54 on the config copy; 'not_applicable' names the models without a recorded
    log-probability (for them the table prints 'not applicable')."""
    models = list(models)
    r = a5.a54(conf, config_copy(cfg, models), B=B, seed=seed)
    r["set"] = UNIT_SET
    r["not_applicable"] = [m for m in models
                           if sum(v["n"] - v["missing"] for v in r["missing_by_label"][m].values()) == 0]
    return r


def cooccurrence(conf: pd.DataFrame, cfg: Mapping, models: Iterable[str], *, B: int, seed: int) -> dict:
    """Row 9. addendum5.a58 on the config copy."""
    return a5.a58(conf, config_copy(cfg, models), B=B, seed=seed)


# ------------------------------------------------------------------ fixed sentences (extension rows)
_STEM, _REST = S_BOTH.split(" more often than ", 1)
_X = dict(zip(("c_u", "c_d"), _REST.rstrip(".").split(" and more often than ")))
_OPTION = re.compile(r"\[([^\[\]|]+) \| ([^\[\]|]+)\]")


def number_word(n: int) -> str:
    """The number of models analysed as a word ("Nine" is replaced by the number of models analysed)."""
    if not 1 <= int(n) < len(WORDS):
        raise ValueError(f"số mô hình ngoài phạm vi 1–{len(WORDS) - 1}: {n}")
    return WORDS[int(n)]


def _checked(text: str) -> str:
    low = text.lower()
    bad = [w for w in (*BARRED, "rq3") if re.search(rf"\b{w}\b", low)]
    if bad:
        raise ValueError(f"câu chứa từ bị cấm của Addendum 7 mục 2.3: {bad}")
    return text


def tagged(sentence: str) -> str:
    """The sentence with the tag of section 2.3 at its end, before the full stop."""
    if not sentence.endswith("."):
        raise ValueError("câu cố định phải kết thúc bằng dấu chấm")
    return f"{sentence[:-1]} {TAG_EXT}."


def contrast_sentence(n_models: int, c_u: str, c_d: str) -> tuple[str, str | None]:
    """(branch, sentence without tag) from the states of C_u and C_d ('above', 'zero', 'below', 'none' = not
    estimated). The addendum fixes no sentence when C_u itself cannot be estimated: None."""
    if c_u == "none":
        return "c_u_not_estimated", None
    if c_d == "none":
        rec, not_rec = _OPTION.search(S_NOT_ESTIMATED).groups()
        branch = "c_d_not_estimated_" + ("recurred" if c_u == "above" else "did_not_recur")
        text = _OPTION.sub(rec if c_u == "above" else not_rec, S_NOT_ESTIMATED)
    elif c_u == "above" and c_d == "above":
        branch, text = "both", S_BOTH
    elif "above" in (c_u, c_d):
        x, y, other = ("c_u", "c_d", c_d) if c_u == "above" else ("c_d", "c_u", c_u)
        tmpl = S_ONE_ZERO if other == "zero" else S_ONE_BELOW
        branch = f"{x}_above_{y}_{other}"
        text = _STEM + tmpl.lstrip("…").replace("[X]", _X[x]).replace("[Y]", _X[y])
    else:
        branch, text = "neither", S_NEITHER
    return branch, _checked(text.replace(" nine ", f" {number_word(n_models)} ", 1))


def j_sentence(lo, hi) -> tuple[str, str | None]:
    """(branch, sentence without tag) for J: 'at most a weak signal' only if the interval includes 0 and its upper
    limit is below J_WEAK_UPPER; 'a signal' only if the lower limit is above 0; otherwise the interval alone."""
    weak, signal = _OPTION.search(S_J).groups()
    st = state(lo, hi)
    if st == "above":
        return "signal", _checked(_OPTION.sub(signal, S_J))
    if st == "zero" and hi < J_WEAK_UPPER:
        return "weak", _checked(_OPTION.sub(weak, S_J))
    return "interval_only", None


def sentences(n_models: int, governing: Mapping, companion: Mapping, developers: Mapping,
              e1_supported: bool) -> dict:
    """The fixed sentences of section 2.3 with their conditional clauses, in this order: the sentence with its tag;
    "With guideline clusters, the interval included zero." when a family interval is above zero and the guideline
    interval of the same contrast is not; "The difference varied between developers." when the t interval over
    developers of a contrast whose pooled lower limit is above zero is not above zero; and, if E1 is not supported,
    "E1 was not supported; this result does not change that." """
    if not isinstance(e1_supported, bool):
        raise Mismatch("kết luận E1 (summary.json, confirmatory.E1.supported) phải là true hoặc false")
    st = {k: governing[k]["state"] for k in CONTRASTS}
    branch, text = contrast_sentence(n_models, st["c_u"], st["c_d"])
    above = [k for k in ("c_u", "c_d") if st[k] == "above"]
    gl = [k for k in above if companion[k]["state"] in ("zero", "below")]
    dev = [k for k in above if developers[k]["state"] in ("zero", "below")]
    parts = [] if text is None else [tagged(text)] + [CLAUSE_GUIDELINE] * bool(gl) + [CLAUSE_DEVELOPERS] * bool(dev)
    jb, jt = j_sentence(governing["j"]["lo"], governing["j"]["hi"])
    j_gl = jb == "signal" and companion["j"]["state"] in ("zero", "below")
    j_parts = [] if jt is None else [tagged(jt)] + [CLAUSE_GUIDELINE] * bool(j_gl)
    if not e1_supported:
        parts += [CLAUSE_E1] * bool(parts)
        j_parts += [CLAUSE_E1] * bool(j_parts)
    against = [AGAINST_NEITHER] * (branch == "neither") + [AGAINST_J] * (jb == "signal")
    return {"n_models": int(n_models), "branch": branch, "sentence": text, "tag": TAG_EXT,
            "clause_guideline_for": gl, "clause_developers_for": dev, "e1_supported": e1_supported,
            "clause_e1": not e1_supported, "text": _checked(" ".join(parts)),
            "j_branch": jb, "j_sentence": jt, "j_clause_guideline": bool(j_gl), "j_text": _checked(" ".join(j_parts)),
            "limit_long_version_clause_to_main_models": branch == "neither", "counts_against_the_article": against,
            "barred": list(BARRED), "decision": DECISION}


# ------------------------------------------------------------------ the whole analysis of one frame
def _rule(by: str, r: Mapping) -> dict:
    return {"name": RULE_BCA, "note": RULE_NOT_CONSERVATIVE, "role": ROLE[by], "clusters": by,
            "method": r.get("method"), "n_clusters": r.get("n_clusters")}


def _variant(conf, fz, cfg, models, step, index, kw) -> dict:
    s = pair_frame(conf, fz, cfg, models, step, index)
    an = analysed(s)
    return {"step": dict(STEPS[step]), "n_pairs": int(len(s)), "n_analysed": int(len(an)), "groups": shares(an),
            "contrasts": contrasts(an, **kw)}


def analysis(conf: pd.DataFrame, fz, cfg: Mapping, *, models: Iterable[str], developer: Mapping[str, str], kind: str,
             B: int, seed: int, index=None, e1_supported: bool | None = None) -> dict:
    """Every row of section 2.3 (kind='extension', with the fixed sentences) or of section 4.5 (kind='main', no
    sentence) for the answers of `models` in `conf`: the governing rows (family clusters), the companion rows
    (guideline clusters) and the nine rows of the supplementary table. `conf` holds the rows of the models analysed
    with the columns of the analysis frame; `fz` the frozen atoms (strict rule, value kind)."""
    if kind not in PREFIX:
        raise ValueError(f"kind phải thuộc {sorted(PREFIX)}")
    check_config(cfg)
    models = list(models)
    index = index if index is not None else strict_index(fz)
    kw = dict(B=B, seed=seed, min_clusters=int(cfg["small_cluster_min"]), level=float(cfg["ci_level"]))
    s = pair_frame(conf, fz, cfg, models, "vi_en", index)
    an = analysed(s)
    gov, comp = contrasts(an, by="family", **kw), contrasts(an, by="guideline", **kw)
    for by, rows in (("family", gov), ("guideline", comp)):
        for r in rows.values():
            r["rule"], r["label"] = _rule(by, r), LABEL[kind]
    cd_ok = bool(gov["c_d"]["estimated"])
    dev = by_developer(an, developer, models, level=kw["level"], cd_estimated=cd_ok)
    nv, n_added = no_value_as_changed(s, cfg)
    res = {
        "kind": kind, "label": LABEL[kind], "section": SECTION[kind], "frame": FRAME[kind], "table": TABLE,
        "table_note": TABLE_NOTE, "decision": DECISION, "models": models, "n_models": len(models),
        "resamples": {"B": int(B), "seed": int(seed), "min_clusters": kw["min_clusters"], "level": kw["level"]},
        "pairs": {"n_pairs": int(len(s)), "n_analysed": int(len(an)), "groups": shares(an),
                  "n_families": int(len(set(cf.cluster_key(an, "family")))) if len(an) else 0,
                  "n_guidelines": int(len(set(cf.cluster_key(an, "guideline")))) if len(an) else 0},
        "governing": gov, "companion": comp, "minimum_c_d": minimum_statement() | {"n_decoy": gov["c_d"]["n0"],
                                                                                 "estimated": cd_ok},
        "supplementary": {
            "by_developer": dev | {"rule": RULE_DEVELOPERS},
            "excluded": excluded(s),
            "decoy_l34": int(an["decoy_l34"].sum()),
            "no_value": {"n_added": n_added, "n_analysed": int(len(nv)), "groups": shares(nv),
                         "contrasts": contrasts(nv, **kw)},
            "en_vi": _variant(conf, fz, cfg, models, "en_vi", index, kw),
            "a0_a1": _variant(conf, fz, cfg, models, "a0_a1", index, kw),
            "by_value_kind": by_value_kind(an, cd_estimated=cd_ok) | {"rule": RULE_NONE},
            "a54": confidence(conf, cfg, models, B=B, seed=seed),
            "a58": cooccurrence(conf, cfg, models, B=B, seed=seed),
        },
        "supplementary_rows": [{"row": i, "id": k, "title": t} for i, (k, t) in enumerate(SUPPLEMENTARY, 1)],
    }
    if kind == "extension":
        res["sentences"] = sentences(len(models), gov, comp, dev, e1_supported)
    return res


# ------------------------------------------------------------------ the A5.7 reproduction on the frozen frame
def a57_keys(models: Iterable[str]) -> list[str]:
    """The registry keys a5.lang.* that scripts/analysis/addendum5.py wrote for A5.7."""
    return [*A57_KEYS, *(f"a5.lang.{a5.SHORT[m]}.{k}" for m in models for k in ("rho_doc", "rho_undoc", "diff"))]


def reproduce_a57(conf: pd.DataFrame, cfg: Mapping, registry: Mapping[str, Mapping], *, B: int, seed: int,
                  tol: float = A57_TOL) -> dict:
    """C_u on the frozen frame (grader 1.3.5), computed with the group indicators of this module, against the registry
    keys a5.lang.* of the registered A5.7 run: every key must exist and agree to `tol`. Also the point value of J on
    that frame (rho_moh - rho_doc), which the registry already gave. No strict flag is needed for C_u."""
    check_config(cfg)
    models = list(cfg["models"])
    kw = dict(B=B, seed=seed, min_clusters=int(cfg["small_cluster_min"]), level=float(cfg["ci_level"]))
    s = with_groups(status_frame(conf, cfg, models, "vi_en"))
    an = analysed(s)
    cu = contrast(an, "c_u", by="family", **kw)
    kept = an["kept"].to_numpy(dtype=float)
    doc, und = an["in_doc"].to_numpy(dtype=float), an["in_undoc"].to_numpy(dtype=float)
    cl = cf.cluster_key(an, "family") if len(an) else np.array([], dtype=object)
    sh = shares(an)
    ci = {g: a5.share_ci(cl, kept * m, m, **kw) for g, m in (("doc", doc), ("undoc", und))}
    got: dict = {"a5.lang.n_pairs": len(s), "a5.lang.n_analysed": len(an), "a5.lang.n_doc": sh["doc"]["n"],
                 "a5.lang.n_undoc": sh["undoc"]["n"], "a5.lang.rho_doc": sh["doc"]["rho"],
                 "a5.lang.rho_doc_ci": [ci["doc"]["lo"], ci["doc"]["hi"]], "a5.lang.rho_undoc": sh["undoc"]["rho"],
                 "a5.lang.rho_undoc_ci": [ci["undoc"]["lo"], ci["undoc"]["hi"]], "a5.lang.rho_moh": sh["moh"]["rho"],
                 "a5.lang.diff": cu["estimate"], "a5.lang.diff_ci": [cu["lo"], cu["hi"]]}
    for m in models:
        pm = shares(an[an["model"].eq(m)])
        base = f"a5.lang.{a5.SHORT[m]}"
        got |= {f"{base}.rho_doc": pm["doc"]["rho"], f"{base}.rho_undoc": pm["undoc"]["rho"],
                f"{base}.diff": pm["doc"]["rho"] - pm["undoc"]["rho"]}
    rows = []
    for key in a57_keys(models):
        entry = registry.get(key)
        reg = entry.get("value") if isinstance(entry, Mapping) else None
        rows.append({"key": key, "computed": got[key], "registry": reg, "in_registry": isinstance(entry, Mapping),
                     "agrees": isinstance(entry, Mapping) and _agree(got[key], reg, tol)})
    reg_j = None
    if all(isinstance(registry.get(k), Mapping) and _finite(registry[k].get("value"))
           for k in ("a5.lang.rho_moh", "a5.lang.rho_doc")):
        reg_j = float(registry["a5.lang.rho_moh"]["value"]) - float(registry["a5.lang.rho_doc"]["value"])
    return {"frame": FRAME["frozen"], "label": LABEL_A57, "status": STATUS_A57, "tolerance": tol,
            "reproduced": all(r["agrees"] for r in rows), "rows": rows, "c_u": cu | {"rule": _rule("family", cu)},
            "groups": sh, "n_pairs": int(len(s)), "n_analysed": int(len(an)),
            "j": {"estimate": sh["moh"]["rho"] - sh["doc"]["rho"], "from_registry": reg_j, "label": LABEL_MAIN,
                  "note": [J_REGISTRY, J_KNOWN], "rule": "point value only"}}


def _agree(a, b, tol: float) -> bool:
    if isinstance(a, (list, tuple)) or isinstance(b, (list, tuple)):
        return (isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)) and len(a) == len(b)
                and all(_agree(x, y, tol) for x, y in zip(a, b)))
    if not _finite(a) or not _finite(b):
        return not _finite(a) and not _finite(b) and not isinstance(b, str)
    return abs(float(a) - float(b)) <= tol


def require_a57(rep: Mapping) -> None:
    """Raise NotReproduced unless every a5.lang.* key is in the registry and reproduced to the tolerance."""
    bad = [r for r in rep["rows"] if not r["agrees"]]
    if bad:
        lines = "; ".join(f"{r['key']}: " + ("không có trong registry" if not r["in_registry"]
                                             else f"tính được {r['computed']}, registry {r['registry']}")
                          for r in bad)
        raise NotReproduced(f"C_u trên khung đóng băng không tái lập các khóa a5.lang.* (sai số cho phép "
                            f"{rep['tolerance']}): {lines}")


def check_outcomes(conf: pd.DataFrame, outcomes: pd.DataFrame, fz, models: Iterable[str], index=None) -> dict:
    """The strict flags computed here are those of the registered grading step: on the cells the rows start from
    (A1 Vietnamese, A1 English, A0 Vietnamese), l4_strict equals outcomes.foreign_s and d_strict equals
    outcomes.decoy_ks > 0 for every answer. A difference means other atoms or another rule than the primary grader's."""
    models, n = list(models), 0
    index = index if index is not None else strict_index(fz)
    for cond, lang in sorted({(st["from_condition"], st["language"]) for st in STEPS.values()}):
        fl = strict_flags(conf, fz, models, condition=cond, language=lang, index=index)
        o = outcomes[outcomes["condition"].eq(cond) & outcomes["language"].eq(lang) & outcomes["model"].isin(models)]
        m = fl.merge(o[["model", "atom_id", "foreign_s", "decoy_ks"]], on=["model", "atom_id"], how="left",
                     validate="one_to_one")
        fs, dk = pd.to_numeric(m["foreign_s"], errors="coerce"), pd.to_numeric(m["decoy_ks"], errors="coerce")
        bad = fs.isna() | dk.isna() | fs.gt(0).ne(m["l4_strict"]) | dk.gt(0).ne(m["d_strict"])
        if bad.any():
            raise Mismatch(f"cờ chặt ở ô ({cond}, {lang}) khác bảng outcomes của bước chấm đã đăng ký ở "
                           f"{int(bad.sum())} câu trả lời")
        n += len(m)
    return {"checked_answers": int(n), "agrees": True}


# ------------------------------------------------------------------ registry keys
def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(name).lower()).strip("_")


def _contrast_keys(K: rm.Keys, base: str, r: Mapping, note: str, *, point: bool = True, verb: bool = True) -> None:
    ok = bool(r["estimated"])
    if point:
        if ok:
            K.rate(base, r["estimate"], note)
        else:
            K.text(base, r["display"], note + f"; {r['reason']}")
    if ok:
        K.ci(f"{base}_ci", r["lo"], r["hi"], note + f"; 95% interval, {r.get('method')}, {r.get('n_clusters')} clusters")
    else:
        K.text(f"{base}_ci", "—", note + "; no interval")
    if verb:
        K.text(f"{base}_verb", VERBS.get(r["state"], NOT_ESTIMATED), note + "; verb fixed by section 2.0")


def build_keys(res: Mapping, reproduction: Mapping | None = None) -> rm.Keys:
    """The registry keys of one result of `analysis`: ext.bs.* (extension) or bs.* (main models). The set of key
    names depends only on the models and their developers, never on a result. `reproduction` (main models): the
    point value of J on the frozen frame, bs.frozen.j."""
    kind = res["kind"]
    p, K = PREFIX[kind], rm.Keys()
    tag = f"{LABEL[kind]} (Addendum 7, section {SECTION[kind]}); {FRAME[kind]}"
    if kind == "main":
        tag = "KHÁM PHÁ; " + tag
    bca = f"{tag}; Addendum 5 BCa on conflict-family cluster sums, not the conservative rule"
    K.text(f"{p}.label", LABEL[kind], tag + "; label of every row")
    K.count(f"{p}.n_models", res["n_models"], tag + "; models analysed")
    K.count(f"{p}.n_pairs", res["pairs"]["n_pairs"], tag + "; pairs (model, item) with both A1 answers")
    K.count(f"{p}.n_analysed", res["pairs"]["n_analysed"], tag + "; pairs with status analysed")
    K.count(f"{p}.n_clusters", res["pairs"]["n_families"], tag + "; conflict-family clusters of the analysed pairs")
    K.count(f"{p}.gl.n_clusters", res["pairs"]["n_guidelines"], tag + "; guideline clusters of the analysed pairs")
    for g in GROUPS:
        K.count(f"{p}.n_{g}", res["pairs"]["groups"][g]["n"], tag + f"; pairs in group {g}")
        K.pct(f"{p}.rho_{g}", res["pairs"]["groups"][g]["rho"], tag + f"; ρ_{g}: share with the same value set")
    for c in CONTRASTS:
        _contrast_keys(K, f"{p}.{c}", res["governing"][c], f"{bca}; {DEFINITION[c]}; governing row")
        _contrast_keys(K, f"{p}.gl.{c}", res["companion"][c],
                       f"{tag}; Addendum 5 BCa on guideline cluster sums; {DEFINITION[c]}; companion row",
                       point=False, verb=False)
    S = res["supplementary"]
    dev = S["by_developer"]                                                         # row 1
    for c in ("c_u", "c_d"):
        r, note = dev[c], f"{tag}; row 1, {DEFINITION[c]} by developer; t on developers"
        if r["estimated"]:
            K.rate(f"{p}.dev.{c}", r["estimate"], note + "; mean of the developer values")
            K.ci(f"{p}.dev.{c}_ci", r["lo"], r["hi"], note + f"; {r['df']} degrees of freedom")
        else:
            K.text(f"{p}.dev.{c}", NOT_ESTIMATED, note)
            K.text(f"{p}.dev.{c}_ci", "—", note)
        K.count(f"{p}.dev.{c}_n", r["n_developers"], note + "; developers with both groups")
        K.text(f"{p}.dev.{c}_left_out", ", ".join(r["left_out"]) or "none", note + "; left out: an empty group")
        for d in dev["developers"]:
            if d in r["by_developer"]:
                K.rate(f"{p}.dev.{slug(d)}.{c}", r["by_developer"][d], note + f"; {d}, pooled pairs of its models")
            else:
                K.text(f"{p}.dev.{slug(d)}.{c}", NOT_ESTIMATED, note + f"; {d}")
    for reason, row in S["excluded"].items():                                       # row 2
        for g, n in row.items():
            K.count(f"{p}.excl.{reason}.{g}", n, f"{tag}; row 2, pairs excluded: {reason}, group {g}")
    K.count(f"{p}.n_decoy_l34", S["decoy_l34"], tag + "; row 3, decoy matches with label 3 or 4 left out")
    for key, name in (("no_value", "noval"), ("en_vi", "envi"), ("a0_a1", "a0a1")):  # rows 4 to 6
        v, title = S[key], dict(SUPPLEMENTARY)[key]
        note = f"{bca}; row {[k for k, _ in SUPPLEMENTARY].index(key) + 1}, {title}"
        if key == "no_value":
            K.count(f"{p}.{name}.n_added", v["n_added"], note + "; pairs added with kept = false")
        K.count(f"{p}.{name}.n_analysed", v["n_analysed"], note + "; pairs analysed")
        for c in CONTRASTS:
            _contrast_keys(K, f"{p}.{name}.{c}", v["contrasts"][c], f"{note}; {DEFINITION[c]}", verb=False)
    for kind_, row in S["by_value_kind"].items():                                   # row 7
        if kind_ == "rule":
            continue
        note = f"{tag}; row 7, value kind {kind_}; no interval"
        for g in ("doc", "undoc", "strict", "decoy"):
            K.count(f"{p}.kind.{kind_}.n_{g}", row[f"n_{g}"], note + f"; pairs in group {g}")
            K.pct(f"{p}.kind.{kind_}.rho_{g}", row[f"rho_{g}"], note + f"; ρ_{g}")
        for c in ("c_u", "c_d"):
            if row[c] is None:
                K.text(f"{p}.kind.{kind_}.{c}", NOT_ESTIMATED, note + f"; {DEFINITION[c]}")
            else:
                K.rate(f"{p}.kind.{kind_}.{c}", row[c], note + f"; {DEFINITION[c]}")
    r8 = S["a54"]                                                                   # row 8
    note = f"{tag}; row 8, addendum5.a54 with set in_h1 and the models analysed"
    K.count(f"{p}.conf.n_rows", r8["n_rows"], note + "; answers with label 1 to 5")
    K.count(f"{p}.conf.n_with_logprob", r8["n_with_logprob"], note + "; answers with a log-probability")
    for k in range(1, 6):
        mm = r8["missing_by_label"]["pooled"][str(k)]
        K.pct(f"{p}.conf.missing_l{k}", _rate(mm["missing"], mm["n"]), note + f"; no log-probability, label {k}")
    for name in ("auroc_f", "auroc_u", "auroc_d"):
        r = r8[name]
        none = r.get("computed") is False or not r.get("models_used")
        every = len(r8["not_applicable"]) == res["n_models"]
        if none:
            K.text(f"{p}.conf.{name}", NOT_APPLICABLE if every else NOT_ESTIMATED,
                   note + f"; {name}: {r.get('reason') or 'no pair'}")
            K.text(f"{p}.conf.{name}_ci", "—", note + f"; {name}")
        else:
            ci = r.get("ci") or {}
            K.rate(f"{p}.conf.{name}", r["pooled"], note + f"; {name}, unweighted mean over models with a pair")
            K.ci(f"{p}.conf.{name}_ci", ci.get("lo"), ci.get("hi"),
                 note + f"; {name}; percentile family-cluster bootstrap ({ci.get('reason') or ci.get('B')})")
        for m in res["models"]:
            pm = (r.get("per_model") or {}).get(m)
            if m in r8["not_applicable"]:
                K.text(f"{p}.conf.{m}.{name}", NOT_APPLICABLE, note + f"; {m}: no recorded log-probability")
            elif pm is None or not pm["pairs"]:
                K.text(f"{p}.conf.{m}.{name}", NOT_ESTIMATED, note + f"; {m}: no pair")
            else:
                K.rate(f"{p}.conf.{m}.{name}", pm["auroc"], note + f"; {m}; {name} ({pm['pairs']} pairs)")
    for cell, c in (("primary", ""), ("en", ".en")):                                # row 9
        P = S["a58"][cell]
        note = f"{tag}; row 9, addendum5.a58 with the models analysed, {'English' if c else 'Vietnamese'}"
        for k, src in (("n_pairs", "n_pairs_all"), ("n_c1", "n_ordered_c1"), ("n_c0", "n_ordered_c0"),
                       ("n_foreign", "n_foreign"), ("n_foreign_multi", "n_foreign_multi"), ("n_undoc", "n_undoc"),
                       ("n_superseded_agree", "n_superseded_agree")):
            K.count(f"{p}.xmodel{c}.{k}", P[src], note + f"; {src}")
        for k in ("pi1", "pi0", "alpha_foreign", "alpha_foreign_multi", "chance_multi", "alpha_undoc"):
            K.pct(f"{p}.xmodel{c}.{k}", P[k], note + f"; {k}")
        for k in ("cooc_diff", "excess_multi"):
            K.rate(f"{p}.xmodel{c}.{k}", P[k], note + f"; {k}")
        for k, pct in (("pi1", True), ("pi0", True), ("alpha_foreign_multi", True), ("alpha_undoc", True),
                       ("cooc_diff", False), ("excess_multi", False)):
            ci = P.get(f"{k}_ci") or {}
            K.ci(f"{p}.xmodel{c}.{k}_ci", ci.get("lo"), ci.get("hi"),
                 note + f"; {k}; Addendum 5 BCa ({ci.get('method')}, {ci.get('n_clusters')} clusters)",
                 nd=1 if pct else 3, pct=pct)
    if kind == "extension":
        se = res["sentences"]
        note = f"{tag}; fixed sentence of section 2.3 with its tag and conditional clauses"
        K.text(f"{p}.branch", se["branch"], note + "; which fixed sentence applies")
        K.text(f"{p}.sentence", se["text"], note + "; never in an abstract or a conclusion")
        K.text(f"{p}.j_branch", se["j_branch"], note + "; J: signal, weak, or the interval alone")
        K.text(f"{p}.j_sentence", se["j_text"], note + "; J (empty: the interval alone, without a sentence)")
    elif reproduction is not None:
        K.rate(f"{p}.frozen.j", reproduction["j"]["estimate"],
               f"KHÁM PHÁ; {LABEL_MAIN} (Addendum 7, section 4.5); {FRAME['frozen']}; J = ρ_moh − ρ_doc, point "
               "value only; the registry already gave it as a5.lang.rho_moh minus a5.lang.rho_doc")
    return K


def key_names(kind: str, models: Iterable[str], developer: Mapping[str, str]) -> list[str]:
    """The names of the keys that build_keys writes for these models: fixed before any answer is read."""
    p, models = PREFIX[kind], list(models)
    devs = sorted({developer[m] for m in models})
    names = [f"{p}.label", f"{p}.n_models", f"{p}.n_pairs", f"{p}.n_analysed", f"{p}.n_clusters", f"{p}.gl.n_clusters"]
    names += [f"{p}.{a}_{g}" for g in GROUPS for a in ("n", "rho")]
    for c in CONTRASTS:
        names += [f"{p}.{c}", f"{p}.{c}_ci", f"{p}.{c}_verb", f"{p}.gl.{c}_ci"]
    for c in ("c_u", "c_d"):
        names += [f"{p}.dev.{c}", f"{p}.dev.{c}_ci", f"{p}.dev.{c}_n", f"{p}.dev.{c}_left_out"]
        names += [f"{p}.dev.{slug(d)}.{c}" for d in devs]
    names += [f"{p}.excl.{r}.{g}" for r in REASONS for g in ("n", *GROUPS, "none")]
    names += [f"{p}.n_decoy_l34", f"{p}.noval.n_added"]
    for v in ("noval", "envi", "a0a1"):
        names += [f"{p}.{v}.n_analysed"] + [f"{p}.{v}.{c}{s}" for c in CONTRASTS for s in ("", "_ci")]
    for k in KINDS:
        names += [f"{p}.kind.{k}.{a}_{g}" for g in ("doc", "undoc", "strict", "decoy") for a in ("n", "rho")]
        names += [f"{p}.kind.{k}.c_u", f"{p}.kind.{k}.c_d"]
    names += [f"{p}.conf.n_rows", f"{p}.conf.n_with_logprob"] + [f"{p}.conf.missing_l{k}" for k in range(1, 6)]
    for a in ("auroc_f", "auroc_u", "auroc_d"):
        names += [f"{p}.conf.{a}", f"{p}.conf.{a}_ci"] + [f"{p}.conf.{m}.{a}" for m in models]
    for c in ("", ".en"):
        names += [f"{p}.xmodel{c}.{k}" for k in (
            "n_pairs", "n_c1", "n_c0", "n_foreign", "n_foreign_multi", "n_undoc", "n_superseded_agree", "pi1", "pi0",
            "alpha_foreign", "alpha_foreign_multi", "chance_multi", "alpha_undoc", "cooc_diff", "excess_multi",
            "pi1_ci", "pi0_ci", "alpha_foreign_multi_ci", "alpha_undoc_ci", "cooc_diff_ci", "excess_multi_ci")]
    names += [f"{p}.branch", f"{p}.sentence", f"{p}.j_branch", f"{p}.j_sentence"] if kind == "extension" \
        else [f"{p}.frozen.j"]
    return names


def table_layout(res: Mapping, reproduction: Mapping | None = None) -> list[dict]:
    """The rows of Table A6.22 for one result, in the fixed order, each with its frame, its label, its interval rule
    and the registry keys of its cells (keys, not numbers: a number reaches a text only through the registry)."""
    kind = res["kind"]
    p, lab, frame = PREFIX[kind], LABEL[kind], FRAME[kind]
    rows = []
    for c in CONTRASTS:
        rows.append({"row": DEFINITION[c], "role": ROLE["family"], "frame": frame, "label": lab,
                     "rule": [RULE_BCA, RULE_NOT_CONSERVATIVE], "clusters": "conflict families",
                     "keys": [f"{p}.{c}", f"{p}.{c}_ci", f"{p}.{c}_verb"]})
        rows.append({"row": DEFINITION[c], "role": ROLE["guideline"], "frame": frame, "label": lab,
                     "rule": [RULE_BCA, RULE_NOT_CONSERVATIVE], "clusters": "guidelines",
                     "keys": [f"{p}.gl.{c}_ci"]})
    if kind == "main" and reproduction is not None:
        rows.append({"row": DEFINITION["c_u"], "role": ROLE["family"], "frame": FRAME["frozen"], "label": LABEL_A57,
                     "status": STATUS_A57, "rule": [RULE_BCA], "clusters": "conflict families",
                     "keys": ["a5.lang.diff", "a5.lang.diff_ci"]})
        rows.append({"row": DEFINITION["j"], "role": "point value", "frame": FRAME["frozen"], "label": LABEL_MAIN,
                     "status": J_KNOWN, "rule": [RULE_NONE], "keys": [f"{p}.frozen.j"]})
    names = key_names(kind, res["models"], {m: d for d, ms in res["supplementary"]["by_developer"]["models"].items()
                                            for m in ms})
    stem = {"by_developer": f"{p}.dev.", "excluded": f"{p}.excl.", "decoy_l34": f"{p}.n_decoy_l34",
            "no_value": f"{p}.noval.", "en_vi": f"{p}.envi.", "a0_a1": f"{p}.a0a1.", "by_value_kind": f"{p}.kind.",
            "a54": f"{p}.conf.", "a58": f"{p}.xmodel"}
    rule = {"by_developer": [RULE_DEVELOPERS], "excluded": ["count"], "decoy_l34": ["count"],
            "no_value": [RULE_BCA, RULE_NOT_CONSERVATIVE], "en_vi": [RULE_BCA, RULE_NOT_CONSERVATIVE],
            "a0_a1": [RULE_BCA, RULE_NOT_CONSERVATIVE], "by_value_kind": [RULE_NONE],
            "a54": ["percentile family-cluster bootstrap of addendum5.a54"],
            "a58": ["Addendum 5 BCa on cluster sums (addendum5.a58)"]}
    for i, (k, title) in enumerate(SUPPLEMENTARY, 1):
        rows.append({"row": f"{i}. {title}", "role": "supplementary table", "frame": frame, "label": lab,
                     "rule": rule[k], "keys": [n for n in names if n.startswith(stem[k])]})
    return rows


__all__ = ["LABEL_EXT", "LABEL_MAIN", "TAG_EXT", "VERBS", "DECOY_MIN", "A57_TOL", "SUPPLEMENTARY", "CONTRASTS",
           "GROUPS", "STEPS", "NotReproduced", "Mismatch", "config", "check_config", "resamples", "strict_index",
           "main_developers", "extension_frame", "state", "exact_interval", "minimum_statement", "status_frame",
           "strict_flags", "with_groups", "pair_frame", "analysed", "shares", "contrast", "contrasts",
           "t_on_developers", "by_developer", "excluded", "no_value_as_changed", "by_value_kind", "config_copy",
           "confidence", "cooccurrence", "number_word", "tagged", "contrast_sentence", "j_sentence", "sentences",
           "analysis", "a57_keys", "reproduce_a57", "require_a57", "check_outcomes", "build_keys", "key_names",
           "table_layout", "jsonable"]
