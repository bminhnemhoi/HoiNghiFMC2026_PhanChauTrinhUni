"""S1 of Addendum 7: the strict rule as a partition of the H1 items (MEA-3).

Plan: review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md, sections 0 and S1. Addendum draft, which governs
where the two differ: review/method_upgrade_2026-12-23/addendum7_draft_stored.md, sections 2.0, 2.1, 2.4, 4.0, 4.1.
Written by an AI agent (Claude) on 24 December 2026; no person has checked this code. This module has no command
line and makes no registry call; the commands are in scripts/analysis/strict_partition.py.

Estimand. For each part P in {clean, ambiguous}: Delta_P = mean over items i in P and models m of
[F_im - k_i * D_im], A1 Vietnamese short answers; F a strict foreign match, D a strict decoy match.
  main study   the three open models, pooled: sensitivity_m2._strict_frame, then confirmatory.h1_delta (section 4.1)
  extension    the developer-balanced mean over the core models that E1 used: extension.balanced on the rows of
               outcomes.parquet (foreign_s - decoy_ks), called once per part (section 2.1)

Partition, from frozen atoms only. An item of the H1 set is ambiguous if any of its k_i conflicting foreign values
(atom_flags.conflicting_items) or its decoy equals an MoH value of the same parameter elsewhere (scope
atom_rules.STRICT_PRIMARY; foreign_matches_moh_elsewhere with exclude_self=False); otherwise it is clean. The
partition is on recorded values: an answer on a clean item can still lose its match, and the number of matches
withdrawn on clean items is printed.

Intervals. Each part: conflict-family clusters and the registered interval (confirmatory.cluster_interval with
primary="conservative"; 10,000 resamples and seed 20261001 in the driver). Beside each part, without a sentence of
its own: guideline clusters, and the errata-corrected set. Both parts are always returned together; neither is
called key, primary or governing; no interval is computed for clean minus ambiguous. Every row and every companion
interval names its interval rule.

Labels. Main-study rows: "exploratory, post hoc". Extension rows: "pre-specified, not independent of the main
results". No row carries a decision; no row enters the decision on E1 (section 2.4).

  partition(fz, leaving, index)        the partition table (one row per H1 item)
  partition_text / read_partition      the file data/interim/addendum7/strict_partition_v1.csv
  counts, handicap, stated_differences items, families, guidelines; the handicap of the rule; against the addendum
  main_study(conf, ...)                the two main-study rows, with the recombination check
  extension_study(d, ...)              the two extension rows, tied to the E1 of summary.json
  size_lines(table, study)             the power line and X of the size table of section 3
  registry_rows(result)                the keys sp.* / ext.sp.*
Fixed sentences, verbs and labels are constants copied from the addendum draft; tests/test_strict_partition.py
checks each against the draft. Sentences hold registry placeholders, never a typed result.
"""
from __future__ import annotations

import csv
import io
import json
import math
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

import numpy as np
import pandas as pd

from vnsoc.analysis import atom_rules as ar
from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import extension as ax
from vnsoc.analysis import sensitivity_m2 as sm
from vnsoc.analysis.results_main import Keys, errata_sets
from vnsoc.match import atom_flags as af

# ------------------------------------------------------------------ constants
CLEAN, AMBIGUOUS = "clean", "ambiguous"
PARTS = (CLEAN, AMBIGUOUS)                       # always both, always in this order (addendum 2.1, "Interval rule")
MAIN, EXTENSION = "main study", "extension"
PARTITION = "data/interim/addendum7/strict_partition_v1.csv"        # hashed (addendum, section 7)
SIZE_TABLE = "results/tables/size_extension.csv"                    # hashed; written by size_extension.py simulate
ERRATA = "data/interim/errata_atoms_v2.csv"                         # registered input (configs/registered_inputs.yaml)
NEED = (PARTITION, SIZE_TABLE)                   # data files a gated command reads: they must be the filed ones
COLUMNS = ("atom_id", "part", "k_foreign", "n_foreign_flagged", "decoy_flagged", "conflict_family", "guideline",
           "errata_leaves")
EXCLUDE_SELF = False                             # addendum 2.1, "Functions": the default; True would give 53 items
RECOMBINATION_KEY = "h1.strict_sym_delta"        # the registered strict Delta of the main study, as reported
RECOMBINATION_TOL = 0.001                        # addendum 4.1: "to 0.001"

# What the addendum states (section 2.1), from frozen atoms only. `partition` is never tuned to these numbers:
# stated_differences lists every count that differs.
STATED = {
    "n_items": 242,
    "parts": {CLEAN: {"n_items": 161, "n_families": 129, "n_guidelines": 20, "n_items_errata": 153},
              AMBIGUOUS: {"n_items": 81, "n_families": 69, "n_guidelines": 20, "n_items_errata": 74}},
    "n_families_both": 7,
    "n_foreign_flagged": 83, "decoy_weight_flagged": 13, "n_foreign_unflagged": 274, "decoy_weight_unflagged": 344,
    "factor": {"all": -0.289, CLEAN: 0.0, AMBIGUOUS: -0.864},
    "n_all_flagged": 59, "n_all_flagged_keep_decoy": 51,
}

# ---- labels (addendum 4.0 and 2.0)
LABEL_MAIN = "exploratory, post hoc"
LABEL_EXTENSION = "pre-specified, not independent of the main results"
LABELS = {MAIN: LABEL_MAIN, EXTENSION: LABEL_EXTENSION}
SUBSET_OF = {MAIN: "H1", EXTENSION: "E1"}
TAG = "(a subset of the items of {study}; not independent evidence)"      # ends every sentence (2.1; 4.1)

# ---- fixed sentences (addendum 2.1, "Fixed sentences"; 4.1 takes the same sentences)
SENTENCE = ("On the {n} items {which} of whose conflicting foreign values or decoy equals an MoH value elsewhere, "
            "the excess {verb} ({delta}; {interval}).")
WHICH = {CLEAN: "none", AMBIGUOUS: "at least one"}
ABOVE, INCLUDES, BELOW = "above", "includes", "below"
VERBS = {ABOVE: "was above zero", INCLUDES: "was not distinguishable from zero", BELOW: "was below zero"}
COMPANION_NAMES = {"guideline": "guideline clusters", "errata": "the errata applied"}
CLAUSE_ONE = "With {name}, the interval included zero."
CLAUSE_BOTH = "With guideline clusters and with the errata applied, the interval included zero."
SENTENCE_HANDICAP = "On these items the rule lowers the expected excess of random answers below zero."
SENTENCE_RANDOM = "Random answers at a rate of 0.05 per value give this result in {x} of 2,000 simulated studies."
SENTENCE_UNFAVOURABLE = ("On the clean items the excess was not distinguishable from zero, so the handicap of the "
                         "rule does not account for the weak strict result.")
NOTE_E1_NOT_SUPPORTED = "E1 was not supported; this row does not change that."        # 2.1 "No rescue"; 2.4
NO_RESCUE_PLACEMENT = ("no sentence of this section enters an abstract, a conclusion or the first paragraph of the "
                       "Discussion")
MAIN_PLACEMENT = "in table rows, with one pointer sentence in the long version, and nowhere else"
HANDICAP_STATEMENT = (
    "The rule flags {n_foreign_flagged} foreign values but decoys with a weight sum of only {decoy_weight_flagged}. "
    "Under random answers at rate p per value, the expected strict Δ is {factor_all}p on all {n_items} items "
    "({n_foreign_unflagged} unflagged foreign values against {decoy_weight_unflagged} weighted decoys), "
    "{factor_clean} on clean items and {factor_ambiguous}p on ambiguous items. In {n_all_flagged} items every "
    "foreign value is flagged; {n_all_flagged_keep_decoy} of them keep their decoy and can only contribute zero or "
    "less.")

# ---- table (addendum 2.1 "Place", 2.0 last rule, 4.1 "Place")
TABLE = "Table A6.18"
TABLE_TITLE = "Δ by item properties known before the runs"
TABLE_LINE = ("The intervals of this section are 95% intervals, one per row, not adjusted for the eight rows and "
              "seven companion intervals. No row carries a decision.")
SIZE_LABEL_FEWER = "computed for nine models"    # 2.0: printed with the size table when fewer models are analysed

# ---- interval rules, named in every row (plan, section 0: "Every table row names its interval rule")
RULES = {"conservative": "conservative (outermost limits of BCa, expanded BCa and jackknife-t)",
         "t_small": f"small-sample t (fewer than {cf.MIN_CLUSTERS_BCA} clusters)",
         "t_degenerate": "jackknife t (degenerate bootstrap distribution)", "none": "not computed"}
CLUSTERS = {"family": "conflict-family clusters", "guideline": "guideline clusters"}

# ---- lines of the size table of section 3 that S1 prints: cell numbers of the first column of that table
SIZE_CELLS = {EXTENSION: {"power": 23, "x": 24, "x_guideline": 25},
              MAIN: {"power": 26, "x": 27, "x_guideline": 28}}
SIZE_COLUMNS = ("cell", "replicates", "count", "true_delta")
SIZE_REPLICATES = {"power": 500, "x": 2000, "x_guideline": 2000}
PREFIX = {MAIN: "sp", EXTENSION: "ext.sp"}


class Stopped(RuntimeError):
    """A check of this module failed: nothing is written."""


# ------------------------------------------------------------------ partition (frozen atoms only)
def build_index(fz) -> Mapping:
    """The registered strict index: every current MoH value of the frozen atoms, scope atom_rules.STRICT_PRIMARY."""
    return ar.moh_value_index(fz.atoms.values(), scope=ar.STRICT_PRIMARY, drugs=fz.synonyms, combos=fz.combos)


def item_flags(atom: Mapping, index: Mapping) -> dict:
    """k_i (the conflicting foreign values that H1 counts), how many of them equal an MoH value of the same
    parameter elsewhere, and whether the decoy does (the test of analysis_sets._decoy_hit)."""
    if getattr(index, "scope", None) != ar.STRICT_PRIMARY:
        raise ValueError(f"chỉ mục phải dựng với phạm vi đăng ký {ar.STRICT_PRIMARY!r}")
    k = len(af.conflicting_items(atom))
    hits = ar.foreign_matches_moh_elsewhere(atom, index, exclude_self=EXCLUDE_SELF)
    decoy = False
    for it in atom.get("decoy") or []:
        try:
            val = ar._item_value(it, atom)
        except (KeyError, TypeError, ValueError):
            continue
        if ar.matches_moh_elsewhere(val, atom, index) is not None:
            decoy = True
            break
    return {"k_foreign": int(k), "n_foreign_flagged": len(hits), "decoy_flagged": decoy}


def errata_leaving(root) -> set[str]:
    """Items that leave the conflict-based sets under the errata (Addendum 4 section 10.4): results_main.errata_sets
    on data/interim/errata_atoms_v2.csv, the registered input."""
    with (Path(root) / ERRATA).open(encoding="utf-8", newline="") as h:
        return set(errata_sets(list(csv.DictReader(h)))["leaving"])


def partition(fz, leaving: Iterable[str] = (), index: Mapping | None = None) -> pd.DataFrame:
    """One row per item of the H1 set (fz.meta['in_h1']), in the order of the atom ids, with the columns COLUMNS.
    part = 'ambiguous' if at least one conflicting foreign value or the decoy is flagged, else 'clean'.
    `leaving`: the items that the errata remove (errata_leaving)."""
    index = build_index(fz) if index is None else index
    leaving = set(leaving)
    meta = fz.meta
    rows = []
    for aid in sorted(meta.index[meta["in_h1"].astype(bool)]):
        fl = item_flags(fz.atoms[aid], index)
        flagged = fl["n_foreign_flagged"] > 0 or fl["decoy_flagged"]
        rows.append({"atom_id": aid, "part": AMBIGUOUS if flagged else CLEAN, **fl,
                     "conflict_family": str(meta.at[aid, "conflict_family"]),
                     "guideline": str(meta.at[aid, "guideline"]), "errata_leaves": aid in leaving})
    return _typed(pd.DataFrame(rows, columns=list(COLUMNS)))


def _typed(t: pd.DataFrame) -> pd.DataFrame:
    t = t.copy()
    for c in ("atom_id", "part", "conflict_family", "guideline"):
        t[c] = t[c].astype(object).map(str)
    for c in ("k_foreign", "n_foreign_flagged"):
        t[c] = t[c].astype("int64")
    for c in ("decoy_flagged", "errata_leaves"):
        t[c] = t[c].astype(bool)
    return t.sort_values("atom_id").reset_index(drop=True)


def check_table(t: pd.DataFrame) -> pd.DataFrame:
    """The partition table is well formed: the columns, one row per item, the two part names, counts in range, and
    part = ambiguous exactly where a value is flagged."""
    if list(t.columns) != list(COLUMNS):
        raise Stopped(f"tệp phân hoạch phải có đúng các cột {list(COLUMNS)}, nhận được {list(t.columns)}")
    if t.empty or t["atom_id"].duplicated().any() or (t["atom_id"] == "").any():
        raise Stopped("tệp phân hoạch rỗng, thiếu mã mẩu hoặc có mẩu lặp")
    if not t["part"].isin(PARTS).all():
        raise Stopped(f"cột part phải thuộc {PARTS}")
    if (t["k_foreign"] < 1).any() or (t["n_foreign_flagged"] < 0).any() or \
            (t["n_foreign_flagged"] > t["k_foreign"]).any():
        raise Stopped("k_foreign phải >= 1 và 0 <= n_foreign_flagged <= k_foreign")
    flagged = (t["n_foreign_flagged"] > 0) | t["decoy_flagged"]
    if not (flagged == t["part"].eq(AMBIGUOUS)).all():
        raise Stopped("cột part không khớp các cờ: 'ambiguous' khi và chỉ khi có giá trị bị gắn cờ")
    return t


def partition_text(t: pd.DataFrame) -> str:
    """The partition file: CSV, UTF-8, LF, header COLUMNS, flags written as 0 or 1, rows in the order of the ids."""
    t = check_table(_typed(t))
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(COLUMNS)
    for r in t.itertuples(index=False):
        w.writerow([r.atom_id, r.part, int(r.k_foreign), int(r.n_foreign_flagged), int(r.decoy_flagged),
                    r.conflict_family, r.guideline, int(r.errata_leaves)])
    return buf.getvalue()


def read_partition(path) -> pd.DataFrame:
    """The partition table of a file written by partition_text, checked (check_table)."""
    try:
        raw = pd.read_csv(io.StringIO(Path(path).read_bytes().decode("utf-8")), dtype=str, keep_default_na=False)
    except (OSError, UnicodeDecodeError, pd.errors.ParserError, pd.errors.EmptyDataError) as e:
        raise Stopped(f"không đọc được tệp phân hoạch {Path(path).name}: {type(e).__name__}") from None
    if list(raw.columns) != list(COLUMNS):
        raise Stopped(f"tệp phân hoạch phải có đúng các cột {list(COLUMNS)}, nhận được {list(raw.columns)}")
    t = raw.copy()
    try:
        for c in ("k_foreign", "n_foreign_flagged"):
            t[c] = t[c].map(int)
        for c in ("decoy_flagged", "errata_leaves"):
            if not raw[c].isin(["0", "1"]).all():
                raise ValueError(c)
            t[c] = raw[c].eq("1")
    except ValueError:
        raise Stopped("tệp phân hoạch: k_foreign, n_foreign_flagged phải là số nguyên; hai cột cờ phải là 0 hoặc 1") \
            from None
    return check_table(_typed(t))


def same_partition(a: pd.DataFrame, b: pd.DataFrame) -> list[str]:
    """Item ids on which two partition tables differ in any column (an item missing from one of them included)."""
    x, y = (_typed(t).set_index("atom_id") for t in (a, b))
    ids = sorted(set(x.index) | set(y.index))
    return [i for i in ids if i not in x.index or i not in y.index or not x.loc[i].equals(y.loc[i])]


def part_ids(t: pd.DataFrame) -> dict[str, set]:
    return {p: set(t.loc[t["part"].eq(p), "atom_id"]) for p in PARTS}


def counts(t: pd.DataFrame) -> dict:
    """Items, conflict families and guidelines of the whole set and of each part; the items of each part that stay
    under the errata; the families that lie in both parts."""
    out = {"n_items": int(len(t)), "n_families": int(t["conflict_family"].nunique()),
           "n_guidelines": int(t["guideline"].nunique()), "n_items_errata": int((~t["errata_leaves"]).sum()),
           "parts": {}}
    fams = {}
    for p in PARTS:
        d = t[t["part"].eq(p)]
        fams[p] = set(d["conflict_family"])
        out["parts"][p] = {"n_items": int(len(d)), "n_families": len(fams[p]),
                           "n_guidelines": int(d["guideline"].nunique()),
                           "n_items_errata": int((~d["errata_leaves"]).sum())}
    both = sorted(fams[CLEAN] & fams[AMBIGUOUS])
    return out | {"n_families_both": len(both), "families_both": both}


def handicap(t: pd.DataFrame) -> dict:
    """The handicap of the rule (addendum 2.1). Under random answers at rate p per value an item gives p for each
    unflagged foreign value and -k_i * p for an unflagged decoy, so the expected strict Delta of a set of items is
    p * (unflagged foreign values - weighted unflagged decoys) / items: the `factor` of p."""
    k, fl, dec = t["k_foreign"], t["n_foreign_flagged"], t["decoy_flagged"]
    u = k - fl

    def factor(m) -> float:
        return float((u[m].sum() - k[m & ~dec].sum()) / m.sum()) if m.any() else float("nan")

    everything = pd.Series(True, index=t.index)
    return {"n_foreign_values": int(k.sum()), "n_foreign_flagged": int(fl.sum()), "n_foreign_unflagged": int(u.sum()),
            "decoy_weight": int(k.sum()), "decoy_weight_flagged": int(k[dec].sum()),
            "decoy_weight_unflagged": int(k[~dec].sum()), "n_items_foreign_flagged": int((fl > 0).sum()),
            "n_items_decoy_flagged": int(dec.sum()),
            "factor": {"all": factor(everything), CLEAN: factor(t["part"].eq(CLEAN)),
                       AMBIGUOUS: factor(t["part"].eq(AMBIGUOUS))},
            "n_all_flagged": int((u == 0).sum()), "n_all_flagged_keep_decoy": int(((u == 0) & ~dec).sum())}


def stated_differences(c: Mapping, h: Mapping) -> list[str]:
    """Every count or factor that differs from what the addendum states (STATED); [] when all agree. Factors are
    compared at the three decimals the addendum prints."""
    got = {"n_items": c["n_items"], "n_families_both": c["n_families_both"],
           **{f"{p}.{k}": c["parts"][p][k] for p in PARTS for k in STATED["parts"][p]},
           **{k: h[k] for k in ("n_foreign_flagged", "decoy_weight_flagged", "n_foreign_unflagged",
                                "decoy_weight_unflagged", "n_all_flagged", "n_all_flagged_keep_decoy")},
           **{f"factor.{k}": round(h["factor"][k], 3) + 0.0 for k in STATED["factor"]}}
    want = {"n_items": STATED["n_items"], "n_families_both": STATED["n_families_both"],
            **{f"{p}.{k}": v for p in PARTS for k, v in STATED["parts"][p].items()},
            **{k: STATED[k] for k in ("n_foreign_flagged", "decoy_weight_flagged", "n_foreign_unflagged",
                                      "decoy_weight_unflagged", "n_all_flagged", "n_all_flagged_keep_decoy")},
            **{f"factor.{k}": v for k, v in STATED["factor"].items()}}
    return [f"{k}: tính được {got[k]}, Addendum 7 nêu {want[k]}" for k in want if got[k] != want[k]]


def _minus(x: float, nd: int = 3) -> str:
    s = f"{x:.{nd}f}"
    if float(s) == 0:
        return "0"
    return "−" + s[1:] if s.startswith("-") else s


def handicap_statement(c: Mapping, h: Mapping) -> str:
    """The handicap paragraph of the addendum with the numbers computed from a partition table (for the check of
    the draft against the frozen atoms; the article takes its numbers from the registry keys)."""
    return HANDICAP_STATEMENT.format(
        n_foreign_flagged=h["n_foreign_flagged"], decoy_weight_flagged=h["decoy_weight_flagged"],
        factor_all=_minus(h["factor"]["all"]), n_items=c["n_items"], n_foreign_unflagged=h["n_foreign_unflagged"],
        decoy_weight_unflagged=h["decoy_weight_unflagged"], factor_clean=_minus(h["factor"][CLEAN]),
        factor_ambiguous=_minus(h["factor"][AMBIGUOUS]), n_all_flagged=h["n_all_flagged"],
        n_all_flagged_keep_decoy=h["n_all_flagged_keep_decoy"])


# ------------------------------------------------------------------ verbs, clauses, sentences
def rule_name(method: str, clusters: str) -> str:
    """The interval rule of a row, from the method that the registered function reports and the cluster unit."""
    return f"{RULES[method]}, {CLUSTERS[clusters]}"


def verdict(lo, hi) -> str | None:
    """'above' (lower limit above 0), 'below' (upper limit below 0), 'includes' (the interval includes 0); None when
    the interval was not computed."""
    if lo is None or hi is None or not (math.isfinite(lo) and math.isfinite(hi)):
        return None
    if lo > 0:
        return ABOVE
    if hi < 0:
        return BELOW
    return INCLUDES


def tagged(sentence: str, study: str) -> str:
    """The sentence ending with the subset tag of its study (2.1: E1; 4.1: H1)."""
    if not sentence.endswith("."):
        raise ValueError("câu cố định phải kết thúc bằng dấu chấm")
    return f"{sentence[:-1]} {TAG.format(study=SUBSET_OF[study])}."


def _ph(key: str) -> str:
    return "{{" + key + "|en}}"


def companion_clause(family: str | None, guideline: Mapping, errata: Mapping) -> tuple[str | None, list[str]]:
    """The conditional clause of the two companion intervals: added when the family interval is above zero and a
    companion interval is not. Returns (clause or None, notes). A companion interval that lies wholly below zero or
    was not computed has no fixed wording: no clause is printed for it and a note says so."""
    if family != ABOVE:
        return None, []
    names, notes = [], []
    for key, companion in (("guideline", guideline), ("errata", errata)):
        v = verdict(companion["lo"], companion["hi"])
        if v == INCLUDES:
            names.append(key)
        elif v != ABOVE:
            notes.append(f"{COMPANION_NAMES[key]}: the interval is "
                         f"{'below zero' if v == BELOW else 'not computed'}; the addendum fixes no clause for this")
    if len(names) == 2:
        return CLAUSE_BOTH, notes
    if names:
        return CLAUSE_ONE.format(name=COMPANION_NAMES[names[0]]), notes
    return None, notes


def part_sentences(part: str, study: str, row: Mapping) -> tuple[list[str], list[str]]:
    """The fixed sentences of one part, each ending with the subset tag, with registry placeholders for N, Delta,
    the interval and X. Returns (sentences, notes)."""
    v = verdict(row["lo"], row["hi"])
    if v is None:
        return [], ["the interval was not computed; the addendum fixes no sentence for this"]
    pk = f"{PREFIX[study]}.{part}"
    out = [SENTENCE.format(n=_ph(f"{pk}.n_items"), which=WHICH[part], verb=VERBS[v], delta=_ph(f"{pk}.delta"),
                           interval=_ph(f"{pk}.ci"))]
    clause, notes = companion_clause(v, row["guideline"], row["errata"])
    if clause:
        out.append(clause)
    if part == AMBIGUOUS:
        out.append(SENTENCE_HANDICAP)
        if v == BELOW:
            out.append(SENTENCE_RANDOM.format(x=_ph(f"{pk}.random_x")))
    if part == CLEAN and v == INCLUDES:
        out.append(SENTENCE_UNFAVOURABLE)
    return [tagged(s, study) for s in out], notes


def table_rows(study: str, parts: Mapping[str, Mapping], *, e1_supported: bool | None = None,
               size: Mapping | None = None, size_label: str | None = None) -> list[dict]:
    """The two rows of Table A6.18 for one study, clean then ambiguous, always both. Each row: label, counts,
    Delta, the family interval with its rule, the two companion intervals with theirs, the verdict, the fixed
    sentences and where they may be printed. `size`: the lines of the size table (size_lines)."""
    if tuple(parts) != PARTS:
        raise ValueError(f"hai phần luôn được in cùng nhau, theo thứ tự {PARTS}")
    if study == EXTENSION and not isinstance(e1_supported, bool):
        raise ValueError("hàng mở rộng cần kết luận E1 (đúng/sai) của phân tích đã đăng ký")
    rows = []
    for p in PARTS:
        r = parts[p]
        sentences, notes = part_sentences(p, study, r)
        row = {"study": study, "part": p, "label": LABELS[study], "subset_of": SUBSET_OF[study],
               "items": f"{WHICH[p]} of the conflicting foreign values or the decoy equals an MoH value elsewhere",
               "n_items": r["n_items"], "n_answers": r["n_answers"], "delta": r["delta"], "lo": r["lo"],
               "hi": r["hi"], "interval_rule": r["interval_rule"], "n_clusters": r["n_clusters"],
               "n_boot": r["n_boot"], "seed": r["seed"],
               "verdict": VERBS.get(verdict(r["lo"], r["hi"])), "guideline": dict(r["guideline"]),
               "errata": dict(r["errata"]), "decision": None, "sentences": sentences, "notes": notes}
        if p == CLEAN:
            row["withdrawn"] = dict(r["withdrawn"])
            if size is not None:
                row["power"] = dict(size["power"]) | {"label": size_label}
        elif size is not None:
            row["random_x"] = dict(size["x"]) | {"guideline_count": size["x_guideline"]["count"],
                                                 "label": size_label}
        if study == MAIN:
            row["placement"] = MAIN_PLACEMENT
        else:
            row["placement"] = None if e1_supported else NO_RESCUE_PLACEMENT
            row["note_after_row"] = NOTE_E1_NOT_SUPPORTED if (p == CLEAN and not e1_supported) else None
        rows.append(row)
    return rows


def table_block(rows: Sequence[Mapping]) -> dict:
    return {"table": TABLE, "title": TABLE_TITLE, "line_under_table": TABLE_LINE, "rows": list(rows)}


# ------------------------------------------------------------------ the size table of section 3
def size_lines(table: pd.DataFrame, study: str) -> dict:
    """The lines of results/tables/size_extension.csv that S1 prints beside its rows: the simulated power of the
    clean part at the modest effect with the true strict Delta it implies, and X, the number of the 2,000 simulated
    studies of random answers in which the interval of the ambiguous part lay below zero (family generator; the
    guideline count beside it). Lines are found by the cell number of the first column of the table of section 3.
    Needs the columns SIZE_COLUMNS: cell, replicates, count (replicates in which the rule of the line fired) and
    true_delta (power lines)."""
    missing = [c for c in SIZE_COLUMNS if c not in table.columns]
    if missing:
        raise Stopped(f"{SIZE_TABLE}: thiếu cột {missing}; S1 cần các cột {list(SIZE_COLUMNS)}")
    cell = pd.to_numeric(table["cell"], errors="coerce")
    out = {}
    for name, number in SIZE_CELLS[study].items():
        d = table[cell.eq(number)]
        if len(d) != 1:
            raise Stopped(f"{SIZE_TABLE}: cần đúng một dòng cho ô {number} ({study}, {name}), có {len(d)}")
        r = d.iloc[0]
        reps, count = pd.to_numeric(r["replicates"], errors="coerce"), pd.to_numeric(r["count"], errors="coerce")
        if not (np.isfinite(reps) and np.isfinite(count)) or reps != SIZE_REPLICATES[name] or \
                not 0 <= count <= reps or count != int(count):
            raise Stopped(f"{SIZE_TABLE}, ô {number}: cần count nguyên trong 0..{SIZE_REPLICATES[name]} và "
                          f"replicates = {SIZE_REPLICATES[name]}")
        out[name] = {"cell": int(number), "count": int(count), "replicates": int(reps), "rate": float(count / reps)}
    true = pd.to_numeric(table.loc[cell.eq(SIZE_CELLS[study]["power"]), "true_delta"], errors="coerce").iloc[0]
    if not np.isfinite(true):
        raise Stopped(f"{SIZE_TABLE}, ô {SIZE_CELLS[study]['power']}: thiếu true_delta của dòng công suất")
    out["power"]["true_delta"] = float(true)
    return out


def read_size_table(path) -> pd.DataFrame:
    try:
        return pd.read_csv(io.StringIO(Path(path).read_bytes().decode("utf-8")))
    except (OSError, UnicodeDecodeError, pd.errors.ParserError, pd.errors.EmptyDataError) as e:
        raise Stopped(f"không đọc được {SIZE_TABLE}: {type(e).__name__}") from None


# ------------------------------------------------------------------ main study (addendum 4.1)
def h1_cell(conf: pd.DataFrame) -> pd.DataFrame:
    """The greedy A1 Vietnamese short answers of a frame (the cell of H1), with `parsed` as lists. Greedy as
    confirmatory.prepare keeps the answers (temperature 0 and sample 0; a missing value counts as greedy there), so
    that the matches withdrawn are counted on the rows that confirmatory.h1_delta analyses and on no other."""
    m = conf["condition"].eq("A1") & conf["language"].eq("vi") & conf["format"].eq("short")
    if "temperature" in conf.columns:
        m &= conf["temperature"].fillna(0).astype(float).eq(0)
    if "sample_idx" in conf.columns:
        m &= conf["sample_idx"].fillna(0).astype(int).eq(0)
    f = conf[m].reset_index(drop=True)
    return f.assign(parsed=[list(x) if x is not None else [] for x in f["parsed"]])


def strict_frame(conf: pd.DataFrame, atoms: Mapping[str, dict], index: Mapping) -> tuple[pd.DataFrame, pd.Series,
                                                                                         pd.Series]:
    """The symmetric strict analysis of the main study on the H1 cell, exactly as registered
    (scripts/analysis/results_main.py, `sensitivity`): sensitivity_m2.label4_strict and decoy_strict in the scope of
    `index`, then sensitivity_m2._strict_frame (a label 4 that is not strict becomes label 5; a decoy match that is
    not strict is withdrawn). Returns (frame, foreign matches withdrawn, decoy matches withdrawn), one entry per row."""
    f = h1_cell(conf)
    st = sm.label4_strict(f, atoms, index=index)
    ds = sm.decoy_strict(f, atoms, index=index)
    alt, _, _ = sm._strict_frame(f, st, ds)
    wf = f["label"].eq(4) & st.eq(False)
    wd = f["decoy_match"].astype("boolean").fillna(False).astype(bool) & ds.eq(False)
    return alt, wf, wd


def _h1(d: pd.DataFrame, *, n_boot: int, seed: int, models, cluster_by: str = "family") -> dict:
    r = cf.h1_delta(d, n_boot=n_boot, seed=seed, models=models, primary="conservative", cluster_by=cluster_by)
    return {"delta": float(r["delta"]), "lo": float(r["ci_lo"]), "hi": float(r["ci_hi"]), "method": r["method"],
            "interval_rule": rule_name(r["method"], cluster_by), "n_clusters": int(r["n_clusters"]),
            "n_items": int(r["n_atoms"]), "n_answers": int(r["n_responses"]), "n_boot": int(r["n_boot"]),
            "seed": r["seed"]}


def recombine(parts: Mapping[str, Mapping]) -> float:
    """The response-weighted mean of the two parts."""
    n = sum(parts[p]["n_answers"] for p in PARTS)
    return float(sum(parts[p]["n_answers"] * parts[p]["delta"] for p in PARTS) / n)


def check_recombination(parts: Mapping[str, Mapping], whole: Mapping, registered: float,
                        tol: float = RECOMBINATION_TOL) -> dict:
    """The recombination check of addendum 4.1: the two parts hold every answer and every item of the strict
    analysis of the whole H1 set, and their response-weighted mean equals the registered strict Delta to `tol`.
    Raises Stopped otherwise."""
    for k in ("n_answers", "n_items"):
        got = sum(parts[p][k] for p in PARTS)
        if got != whole[k]:
            raise Stopped(f"hai phần có {got} {k}, tập H1 có {whole[k]}: tệp phân hoạch không phủ đúng tập H1")
    rec = recombine(parts)
    if not math.isfinite(rec) or abs(rec - whole["delta"]) > 1e-9:
        raise Stopped(f"trung bình hai phần {rec!r} khác Δ chặt tính trên cả tập H1 {whole['delta']!r}")
    if registered is None or not math.isfinite(float(registered)) or abs(rec - float(registered)) > tol:
        raise Stopped(f"kiểm tra ghép lại thất bại: trung bình theo số câu trả lời của hai phần là {rec:.4f}, "
                      f"Δ chặt đã đăng ký ({RECOMBINATION_KEY}) là {registered}; lệch quá {tol}")
    return {"recombined": rec, "registered": float(registered), "registered_key": RECOMBINATION_KEY,
            "tolerance": tol, "whole_set": dict(whole)}


def main_study(conf: pd.DataFrame, atoms: Mapping[str, dict], index: Mapping, table: pd.DataFrame, *,
               registered: float, models: Sequence[str], n_boot: int, seed: int,
               size: Mapping | None = None) -> dict:
    """Addendum 4.1: the strict Delta of the clean and of the ambiguous part for the main models, each with the
    family-cluster registered interval and, beside it, guideline clusters and the errata-corrected set; the matches
    withdrawn on clean items; the recombination check. `conf`: the confirmatory frame (main models only).
    `registered`: the registered strict Delta of the whole H1 set (registry key RECOMBINATION_KEY)."""
    table = check_table(_typed(table))
    models = list(models)
    lacking = sorted(set(models) - set(conf["model"]))
    if lacking:
        raise Stopped(f"khung chính thiếu mô hình {lacking}")
    alt, wf, wd = strict_frame(conf[conf["model"].isin(models)], atoms, index)
    ids, leaving = part_ids(table), set(table.loc[table["errata_leaves"], "atom_id"])
    kw = dict(n_boot=n_boot, seed=seed, models=models)
    whole = _h1(alt, **kw)
    parts = {}
    for p in PARTS:
        d = alt[alt["atom_id"].isin(ids[p])]
        parts[p] = _h1(d, **kw) | {"guideline": _h1(d, cluster_by="guideline", **kw),
                                   "errata": _h1(d[~d["atom_id"].isin(leaving)], **kw)}
    clean = alt["atom_id"].isin(ids[CLEAN])
    nf, nd = int((wf & clean).sum()), int((wd & clean).sum())
    parts[CLEAN]["withdrawn"] = {"foreign": nf, "decoy": nd, "total": nf + nd}
    rec = check_recombination(parts, whole, registered)
    return {"study": MAIN, "label": LABEL_MAIN, "models": models, "n_models": len(models), "n_boot": int(n_boot),
            "seed": int(seed), "atoms": {"counts": counts(table), "handicap": handicap(table)},
            "recombination": rec, "size_table": dict(size) if size is not None else None,
            **table_block(table_rows(MAIN, parts, size=size))}


# ------------------------------------------------------------------ extension (addendum 2.1)
def _balanced(d: pd.DataFrame, w: Mapping[str, float], *, n_boot: int, seed: int, clusters: str = "family") -> dict:
    r = ax.balanced(d, d["foreign_s"] - d["decoy_ks"], w, n_boot=n_boot, seed=seed, primary="conservative")
    return {"delta": float(r["estimate"]), "lo": float(r["lo"]), "hi": float(r["hi"]), "method": r["method"],
            "interval_rule": rule_name(r["method"], clusters), "n_clusters": int(r["n_clusters"]),
            "n_items": int(r["n_atoms"]), "n_answers": int(r["n_rows"]), "models": list(r["models"]),
            "n_boot": int(n_boot), "seed": int(seed)}


def e1_rows(d: pd.DataFrame, core: Sequence[str]) -> pd.DataFrame:
    """The rows that E1 uses (extension.confirmatory): graded A1 Vietnamese answers of the core models."""
    a1 = ax.cell(d, "A1", "vi", core)
    return a1[a1["graded"].astype(bool)]


def e1_tie(a1: pd.DataFrame, w: Mapping[str, float], e1: Mapping) -> dict:
    """The rows are those of the registered E1: the same number of answers and the same developer-balanced mean of
    foreign_s - decoy_ks as the E1 block of results/extension/summary.json. Raises Stopped otherwise."""
    if not isinstance(e1, Mapping) or not isinstance(e1.get("supported"), bool) or \
            any(not isinstance(e1.get(k), (int, float)) or isinstance(e1.get(k), bool) for k in ("estimate", "n_rows")):
        raise Stopped("summary.json: khối E1 phải có 'supported' (đúng/sai), 'estimate' và 'n_rows' của phân tích "
                      "đã đăng ký")
    wr = a1["model"].map(w).to_numpy(float) / a1["model"].map(a1["model"].value_counts()).to_numpy(float)
    est = float((wr * (a1["foreign_s"] - a1["decoy_ks"]).to_numpy(float)).sum() / wr.sum()) if len(a1) else math.nan
    if len(a1) != int(e1["n_rows"]) or not math.isfinite(est) or abs(est - float(e1["estimate"])) > 1e-9:
        raise Stopped(f"các câu trả lời đọc được ({len(a1)} câu, trung bình {est!r}) không phải các câu của E1 trong "
                      f"summary.json ({e1['n_rows']} câu, {e1['estimate']!r})")
    return {"n_answers": int(len(a1)), "estimate": est}


def extension_study(d: pd.DataFrame, table: pd.DataFrame, core: Sequence[str], developer: Mapping[str, str], *,
                    e1: Mapping, n_core_design: int, n_boot: int, seed: int, size: Mapping | None = None) -> dict:
    """Addendum 2.1: the strict Delta of the clean and of the ambiguous part as the developer-balanced mean over the
    core models that E1 used (extension.balanced, called once per part on the rows of outcomes.parquet), each with
    the family-cluster registered interval and, beside it, guideline clusters (a copy in which conflict_family holds
    the guideline, as for companion 1 of section 2.2) and the errata-corrected set; the matches withdrawn on clean
    items. `e1`: the E1 block of summary.json. `n_core_design`: the number of core models of configs/extension.yaml;
    with fewer models analysed the lines of the size table carry the label 'computed for nine models'."""
    table = check_table(_typed(table))
    core = list(core)
    w = ax.weights(core, developer)
    a1 = e1_rows(d, core)
    tie = e1_tie(a1, w, e1)
    ids, leaving = part_ids(table), set(table.loc[table["errata_leaves"], "atom_id"])
    outside = sorted(set(a1["atom_id"]) - set(table["atom_id"]))
    if outside:
        raise Stopped(f"{len(outside)} mẩu của E1 không có trong tệp phân hoạch (ví dụ {outside[:3]})")
    guideline = table.set_index("atom_id")["guideline"]
    kw = dict(n_boot=n_boot, seed=seed)
    parts = {}
    for p in PARTS:
        x = a1[a1["atom_id"].isin(ids[p])]
        by_gl = x.assign(conflict_family=x["atom_id"].map(guideline))
        parts[p] = _balanced(x, w, **kw) | {"guideline": _balanced(by_gl, w, clusters="guideline", **kw),
                                            "errata": _balanced(x[~x["atom_id"].isin(leaving)], w, **kw)}
    c = a1[a1["atom_id"].isin(ids[CLEAN])]
    nf = int((c["foreign"].eq(1) & c["foreign_s"].eq(0)).sum())
    nd = int((c["decoy_k"].gt(0) & c["decoy_ks"].eq(0)).sum())
    parts[CLEAN]["withdrawn"] = {"foreign": nf, "decoy": nd, "total": nf + nd}
    supported = bool(e1["supported"])
    fewer = len(core) < int(n_core_design)
    rows = table_rows(EXTENSION, parts, e1_supported=supported, size=size,
                      size_label=SIZE_LABEL_FEWER if fewer else None)
    return {"study": EXTENSION, "label": LABEL_EXTENSION, "models": core, "n_models": len(core),
            "n_core_design": int(n_core_design), "weights": {m: float(v) for m, v in w.items()},
            "e1_supported": supported, "e1_tie": tie, "n_boot": int(n_boot), "seed": int(seed),
            "size_table": dict(size) if size is not None else None, **table_block(rows)}


# ------------------------------------------------------------------ registry keys
def registered_value(registry_path, key: str = RECOMBINATION_KEY) -> float:
    """The value of a registry key that already exists (the registered strict Delta of the main study)."""
    try:
        entry = json.loads(Path(registry_path).read_bytes().decode("utf-8"))[key]
        value = float(entry["value"])
    except (OSError, ValueError, KeyError, TypeError):
        raise Stopped(f"registry không có khóa {key} đọc được: kiểm tra ghép lại cần Δ chặt đã đăng ký") from None
    return value


def registry_rows(result: Mapping) -> Keys:
    """The registry keys of one study: sp.* (main study; the atoms-only counts and factors included, which are
    written only now, after the filing record) or ext.sp.* (extension). The same names on every run."""
    study = result["study"]
    px, K = PREFIX[study], Keys()
    note = f"Addendum 7, S1 (quy tắc chặt như một phân hoạch); {LABELS[study]}; "
    if study == MAIN:
        c, h = result["atoms"]["counts"], result["atoms"]["handicap"]
        an = note + "từ mẩu đóng băng, không dùng câu trả lời; "
        K.count(f"{px}.atoms.n_items", c["n_items"], an + "số mẩu tập H1")
        for p in PARTS:
            for k, what in (("n_items", "số mẩu"), ("n_families", "số nhóm xung đột"),
                            ("n_guidelines", "số hướng dẫn"), ("n_items_errata", "số mẩu còn lại sau errata")):
                K.count(f"{px}.atoms.{p}.{k}", c["parts"][p][k], an + f"phần {p}: {what}")
        K.count(f"{px}.atoms.n_families_both", c["n_families_both"], an + "số nhóm xung đột nằm ở cả hai phần")
        for k, what in (("n_foreign_flagged", "số giá trị nước ngoài bị gắn cờ"),
                        ("n_foreign_unflagged", "số giá trị nước ngoài không bị gắn cờ"),
                        ("decoy_weight_flagged", "tổng trọng số k của mồi bị gắn cờ"),
                        ("decoy_weight_unflagged", "tổng trọng số k của mồi không bị gắn cờ"),
                        ("n_all_flagged", "số mẩu mà mọi giá trị nước ngoài bị gắn cờ"),
                        ("n_all_flagged_keep_decoy", "trong đó số mẩu còn giữ mồi")):
            K.count(f"{px}.atoms.{k}", h[k], an + what)
        for k in ("all", *PARTS):
            K.rate(f"{px}.atoms.factor_{k}", h["factor"][k],
                   an + f"hệ số của p trong Δ chặt kỳ vọng khi trả lời ngẫu nhiên ({k})")
    K.count(f"{px}.n_models", result["n_models"], note + "số mô hình")
    for row in result["rows"]:
        p = row["part"]
        b, pn = f"{px}.{p}", note + f"phần {p}: "
        K.count(f"{b}.n_items", row["n_items"], pn + "số mẩu có câu trả lời")
        K.count(f"{b}.n_answers", row["n_answers"], pn + "số câu trả lời")
        K.rate(f"{b}.delta", row["delta"], pn + "Δ chặt")
        K.ci(f"{b}.ci", row["lo"], row["hi"], pn + "khoảng 95%; " + row["interval_rule"])
        K.text(f"{b}.rule", row["interval_rule"], pn + "quy tắc khoảng của hàng")
        K.text(f"{b}.verdict", row["verdict"] or "not computed", pn + "động từ cố định của Addendum 7")
        g, e = row["guideline"], row["errata"]
        K.ci(f"{b}.ci_guideline", g["lo"], g["hi"], pn + "khoảng 95% đi kèm; " + g["interval_rule"])
        K.text(f"{b}.rule_guideline", g["interval_rule"], pn + "quy tắc khoảng đi kèm, cụm theo hướng dẫn")
        K.count(f"{b}.errata.n_items", e["n_items"], pn + "tập đã sửa errata: số mẩu có câu trả lời")
        K.rate(f"{b}.errata.delta", e["delta"], pn + "tập đã sửa errata: Δ chặt")
        K.ci(f"{b}.errata.ci", e["lo"], e["hi"], pn + "tập đã sửa errata: khoảng 95% đi kèm; " + e["interval_rule"])
        K.text(f"{b}.errata.rule", e["interval_rule"], pn + "tập đã sửa errata: quy tắc khoảng đi kèm")
        if p == CLEAN:
            for k, what in (("total", "số lần khớp bị rút trên mẩu sạch"),
                            ("foreign", "trong đó khớp giá trị nước ngoài"), ("decoy", "trong đó khớp mồi")):
                K.count(f"{b}.withdrawn_{k}", row["withdrawn"][k], pn + what)
        sz = f"từ {SIZE_TABLE}, ô "
        if "power" in row:
            lab = f"; {row['power']['label']}" if row["power"]["label"] else ""
            K.pct(f"{b}.power", row["power"]["rate"],
                  pn + f"công suất mô phỏng ở hiệu ứng vừa, {sz}{row['power']['cell']}{lab}")
            K.rate(f"{b}.power_true_delta", row["power"]["true_delta"],
                   pn + f"Δ chặt thật mà dòng công suất hàm ý, {sz}{row['power']['cell']}{lab}", nd=4)
        if "random_x" in row:
            lab = f"; {row['random_x']['label']}" if row["random_x"]["label"] else ""
            K.count(f"{b}.random_x", row["random_x"]["count"],
                    pn + f"X trong 2.000 nghiên cứu mô phỏng, cụm sinh theo nhóm xung đột, {sz}"
                    f"{row['random_x']['cell']}{lab}")
            K.count(f"{b}.random_x_guideline", row["random_x"]["guideline_count"],
                    pn + f"số tương ứng khi cụm sinh theo hướng dẫn, {sz}{SIZE_CELLS[study]['x_guideline']}{lab}")
    return K
