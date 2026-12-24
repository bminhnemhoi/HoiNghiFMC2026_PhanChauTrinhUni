"""Pairing quality on conflict pairs and the excess by AI-audit doubt (Addendum 7, section 4.2; plan
review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md, section S3). Written by an AI agent (Claude) on
24 December 2026; no person has checked this code.

Post hoc, main study only: every row is labelled "exploratory, post hoc" and carries no decision. Functions only;
the commands are in scripts/analysis/conflict_doubt.py. Registered code is imported and never edited.

Part (a), audit files only
  pair_rates          pass rate of the AI pairing check by stratum of `conflict_status` (column of
                      review/qc/pairs_sample.csv; verdicts of review/qc/pairs_final.csv), exact binomial interval
                      (qc_summary.cp, the function behind qc.pairs_lo and qc.pairs_hi); the conflict pairs that sit
                      on the H1 items; the failed conflict pairs and how many failed on `same_question`
Part (b)
  extraction_inputs   the extraction input of the registered bound: errors in the conflict stratum of QC sample 2
  bounds              atom_rules.false_conflict_bound with the conflict-pair rate, beside the registered call
  tipping             the tipping point of H1, recomputed by sensitivity_m2.tipping_points_union (reads answers)
Part (c)
  read_verdicts, doubt_strata, strata_csv, read_strata, stratum_items, strata_counts
                      G1 = items with verdict `unsure` or `fail` in pass A or pass B; G0 = the other H1 items
  stratum_delta       confirmatory.h1_delta on the rows of one stratum (registered Δ: label 4, k-weighted decoy)
  strict_frame        the symmetric strict relabelling of the registered analysis (sensitivity_m2._strict_frame)
  difference          Δ_G0 − Δ_G1 with conflict families resampled jointly (confirmatory.cluster_interval)
  deltas              all rows of part (c), with two checks of the item sets
Reporting
  stated_view, check_stated    the counts that the addendum prints in section 4.2, against what the files give
  verb_key, sentences          the fixed sentences; numbers enter only as registry placeholders {{dbt.*}}
  table_delta, table_bound     table rows (two rows of Table A6.18 with their companions; Table A6.20)
  keys                         registry rows dbt.* (results_main.Keys, as the registered drivers)

Interval rules. Pass rates: exact binomial (Clopper-Pearson, two-sided 95%). Every Δ:
confirmatory.cluster_interval(primary="conservative"), 10,000 resamples, seed 20261001 (the registered interval),
through confirmatory.h1_delta for one stratum and directly for the difference. With fewer than
confirmatory.MIN_CLUSTERS_BCA clusters that function returns the small-sample t interval; each row names the method
it got. Functions take the number of resamples as a parameter; the driver passes the registered number.

Readings taken where section 4.2 leaves a choice open (each is marked at its place and listed in
review/addendum7_build_2026-12-24/conflict_doubt.md):
  1. "strict Δ" is the symmetric strict Δ of the registered analysis (the reported 0.0303; results_main l.399 to
     l.401): a non-strict label 4 becomes label 5 and a decoy match equal to an MoH value elsewhere is withdrawn.
  2. The difference is taken for the registered Δ only; the strict Δ of each stratum is a table entry.
  3. Guideline clusters stand beside the registered Δ of each stratum only (as B.10 stands beside H1).
  4. The verb follows the unrounded limits (lower limit > 0; upper limit < 0), as the registered rule does.
  5. The whole number of plausible false conflicts is round(U x n), as the registered key b20.false_h1_n.
  6. The sentence added after the G0 sentence ends with the tag of section 4.0; section 4.2 gives the longer tag
     to the two G sentences only.
  7. A sampled pair "sits on the 242 items" (4.2 (a)) when its item is in the H1 set, whatever record the item
     has today.
  8. Keys are written for both strata of `conflict_status` in the sample (4.2 (a), "by stratum"); the fixed
     sentence is for the conflict stratum only.
  9. The true Δ of the power line of G0 is printed as the size table gives it; it is not compared with the 0.0500
     that sections 3 and 4.2 print.

Registry keys (every name; <s> is g0 or g1; <p> is conflict or concordant). The same names are written on every run.
  dbt.n_items                        items of the H1 set (the "242 items" of the sentences)
  dbt.pairs.<p>.k / .n / .rate / .lo / .hi   pairs that passed, pairs sampled, pass rate, exact 95% limits
  dbt.pairs.conflict.n_fail          failed conflict pairs (the pair input of the bound)
  dbt.pairs.conflict.n_fail_same_question    of these, failed on `same_question`
  dbt.pairs.conflict_h1.n / .k       conflict pairs of the sample on H1 items, and how many passed
  dbt.b20.k_extract / .n_extract / .k_pair / .n_pair    inputs of the bound with the conflict-pair rate
  dbt.b20.u_pairs / .u_union         pair bound and union bound with the conflict-pair rate
  dbt.b20.false_h1 / .false_h1_n     U x items, and the same as a whole number
  dbt.b20.t_star                     tipping point of H1, recomputed
  dbt.<s>.n_items / .n_families / .n_guidelines         the stratum, from the strata file and the frozen atoms
  dbt.fail_only.g0.n_items / dbt.fail_only.g1.n_items   the strata with `fail` alone (not used; stated only)
  dbt.<s>.delta / .ci / .rule / .n_clusters / .n_answers / .verb     registered Δ, family clusters (governs)
  dbt.<s>.gl.ci / .gl.rule / .gl.n_clusters             the same Δ with guideline clusters (beside)
  dbt.<s>.strict.delta / .strict.ci / .strict.rule      strict Δ, family clusters (table entry)
  dbt.diff.delta / .ci / .rule / .n_clusters            Δ_G0 − Δ_G1, families resampled jointly (table entry)
  dbt.g0.rests                       'yes' | 'no': the added sentence after the G0 sentence applies
  dbt.g0.power / .power_ci / .power_true_delta / .power_replicates   simulated power beside G0 (size table)
"""
from __future__ import annotations

import csv
import hashlib
import io
import math
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

import numpy as np
import pandas as pd

from vnsoc.analysis import atom_rules as ar
from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import qc_summary as qs
from vnsoc.analysis import sensitivity_m2 as sm
from vnsoc.analysis.results_main import Keys, vnum

# ------------------------------------------------------------------ fixed by the addendum (tests compare with it)
LABEL = "exploratory, post hoc"                                   # section 4.0: every row of section 4
TAG = "(exploratory, post hoc)"                                   # section 4.0: end of a fixed sentence in running text
TAG_G = "(exploratory, post hoc; a subset of the H1 answers; not independent evidence)"     # section 4.2, both G
VERBS = {"above": "was above zero", "includes": "was not distinguishable from zero", "below": "was below zero"}
WHO = {"G0": "neither AI audit pass doubted", "G1": "at least one AI audit pass doubted"}
# The fixed sentences of section 4.2. Braces are the places of numbers; a result reaches them only as a registry
# placeholder (function `sentences`). No result digit is typed here: the date is the day the sample was drawn.
SENT_PAIRS = ("Of {n} sampled conflict pairs, {k} passed the AI pairing check ({p}; {lo} to {hi}). The sample was "
              "drawn on 14 October 2026, before the freeze, from all conflict pairs; {n_on} of the {n} sit on the "
              "{n_items} items ({k_on} passed).")
SENT_BOUND = "With the conflict-pair rate, the bound on false conflicts was {u} ({n} of {n_items} items)."
SENT_G = "On the {n} items that {who}, the excess {verb} ({delta}; {interval})."
SENT_G0_ADDED = "The registered result then rests in part on items that an AI audit pass doubted before the freeze."
TABLE_BOUND_NOTE = "t* and the two plausible numbers (registered bound, conflict-pair bound)"      # Table A6.20
DOUBT = ("unsure", "fail")                    # "Verdict `unsure` or `fail` in pass A or pass B"
VERDICTS = ("pass", "unsure", "fail")
STRATA = ("G0", "G1")
PAIR_STRATA = ("conflict", "concordant")      # section 4.2 (a), "by stratum": both get registry keys (reading 8)
N_BOOT = 10_000                               # "10,000 resamples, seed 20261001" (section 2.0)
BOOT_SEED = 20261001
MAIN_FRAME = "data/processed/analysis_main_dr9/frame.parquet"     # grader 1.4.0 (section 4.0)
G0_POWER_CELL = 29                            # section 3, table: "Section 4.2, stratum G0, three main models"
G0_POWER_REPLICATES = 500                     # section 3: 500 replicates per power cell

# The numbers that section 4.2 prints as known at filing. `check_stated` compares them with what the audit files and
# the frozen atoms give; tests/test_conflict_doubt.py compares them with the text of the addendum draft.
STATED = {
    "n_items": 242,
    "pairs.conflict.k": 26, "pairs.conflict.n": 34, "pairs.conflict.p": "0.765",
    "pairs.conflict.lo": "0.588", "pairs.conflict.hi": "0.893",
    "pairs.all.k": 90, "pairs.all.n": 100, "pairs.all.p": "0.900",
    "pairs.conflict_h1.n": 9, "pairs.conflict_h1.k": 7,
    "pairs.conflict.n_fail": 8, "pairs.conflict.n_fail_same_question": 8,
    "bound.conflict_pair.args": (5, 100, 8, 34, 242), "bound.registered.args": (5, 100, 10, 100, 242),
    "bound.conflict_pair.u_pairs": "0.412", "bound.registered.u_pairs": "0.176",
    "bound.conflict_pair.u_union": "0.525", "bound.registered.u_union": "0.289",
    "bound.conflict_pair.n": 127, "bound.registered.n": 70,
    "strata.g0.n_items": 175, "strata.g0.n_families": 144, "strata.g0.n_guidelines": 21,
    "strata.g1.n_items": 67, "strata.g1.n_families": 58, "strata.g1.n_guidelines": 19,
    "strata.fail_only.g0": 210, "strata.fail_only.g1": 32,
    "tipping.registered": 19,
}

# ------------------------------------------------------------------ files
PAIRS_SAMPLE = "review/qc/pairs_sample.csv"
PAIRS_FINAL = "review/qc/pairs_final.csv"
EXTRACTION_SAMPLE = "review/qc/extraction_sample_2.csv"           # QC sample 2 (D52): the source of "5 of 100"
EXTRACTION_FINAL = "review/qc/extraction2_final.csv"
PASS_A = "review/adjudication/A"
PASS_B = "review/adjudication/B"
STRATA_FILE = "data/interim/addendum7/doubt_strata_v1.csv"        # hashed (section 7)
SIZE_TABLE = "results/tables/size_extension.csv"                  # hashed (section 7); written by size_extension
SIZE_COLUMNS = ("cell", "replicates", "count", "true_delta")      # the columns of the size table that S3 reads
NEED = (STRATA_FILE, SIZE_TABLE)              # data files the gated command reads: they must be the filed ones
STRATA_COLUMNS = ("atom_id", "stratum", "verdict_a", "verdict_b")
DELTA_COLUMNS = ("row", "items", "n_items", "n_families", "n_guidelines", "quantity", "clusters", "n_clusters",
                 "n_answers", "estimate", "lo", "hi", "interval_rule", "sentence", "power", "power_true_delta",
                 "label")
BOUND_COLUMNS = ("bound", "extraction_errors", "extraction_checked", "pair_errors", "pairs_checked", "u_pairs",
                 "u_union", "n_items", "plausible", "plausible_n", "t_star", "interval_rule", "label")
EXACT = "exact binomial"
BOUND_RULE = "exact binomial upper limits at 97.5% each, summed (union bound)"     # atom_rules.false_conflict_bound
RULES = {"conservative": "registered interval (conservative)", "t_small": "small-sample t interval",
         "t_degenerate": "t interval (degenerate bootstrap)", "none": "no interval"}
NOTE = ("KHÁM PHÁ, hậu nghiệm (exploratory, post hoc; Addendum 7 mục 4.2, S3; kiểm bằng AI, không phải người kiểm; "
        "không mang quyết định); ")


class Stopped(RuntimeError):
    """The command stops and writes nothing: a count differs from the addendum, or an input is not what the plan
    fixes."""


def read_csv(path) -> list[dict]:
    with Path(path).open(encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


def sha256(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _need(rows: Sequence[Mapping], columns: Iterable[str], where: str) -> None:
    missing = [c for c in columns if rows and c not in rows[0]]
    if not rows or missing:
        raise ValueError(f"{where}: không có dòng nào hoặc thiếu cột {missing}")


# ------------------------------------------------------------------ part (a): pass rate of the pairing check
def pair_rates(sample: Sequence[Mapping], final: Sequence[Mapping], h1_ids: Iterable[str]) -> dict:
    """Pass rate by stratum of `conflict_status` with the exact binomial interval, all pairs (the registered rate),
    the conflict pairs that sit on the H1 items, and the failed conflict pairs. A pair is (atom_id, record_id); the
    two files must hold the same pairs, each once."""
    _need(sample, ("atom_id", "record_id", "conflict_status"), PAIRS_SAMPLE)
    _need(final, ("atom_id", "record_id", "verdict", "same_question"), PAIRS_FINAL)

    def key(r):
        return (r["atom_id"].strip(), r["record_id"].strip())

    S, F = {key(r): r for r in sample}, {key(r): r for r in final}
    if len(S) != len(sample) or len(F) != len(final):
        raise ValueError("một cặp (atom_id, record_id) xuất hiện hai lần trong mẫu hoặc trong kết quả kiểm cặp")
    if set(S) != set(F):
        raise ValueError(f"mẫu cặp và kết quả kiểm cặp không cùng tập cặp ({len(set(S) ^ set(F))} cặp lệch)")
    bad = sorted({r["verdict"] for r in final} - {"pass", "fail"})
    if bad:
        raise ValueError(f"{PAIRS_FINAL}: verdict lạ {bad}")
    status = {k: S[k]["conflict_status"].strip() for k in S}
    strange = sorted(set(status.values()) - set(cf.STATUSES))
    if strange:
        raise ValueError(f"{PAIRS_SAMPLE}: conflict_status lạ {strange}")
    h1 = set(h1_ids)
    strata = {}
    for st in cf.STATUSES:                                         # fixed order: conflict first
        ks = [k for k in S if status[k] == st]
        if ks:
            fails = [k for k in ks if F[k]["verdict"] != "pass"]
            strata[st] = {**qs.precision([F[k] for k in ks]), "n_fail": len(fails),
                          "n_fail_same_question": sum(F[k]["same_question"] == "fail" for k in fails),
                          "interval_rule": EXACT}
    if "conflict" not in strata:
        raise ValueError(f"{PAIRS_SAMPLE}: không có cặp nào thuộc tầng conflict")
    # section 4.2 (a), "sit on the 242 items": by item, whatever record the item has today (reading 7)
    on = [k for k in S if status[k] == "conflict" and k[0] in h1]
    return {"strata": strata, "all": {**qs.precision(list(F.values())), "interval_rule": EXACT},
            "conflict_h1": {"n": len(on), "k": sum(F[k]["verdict"] == "pass" for k in on),
                            "pairs": sorted(f"{a}|{r}" for a, r in on)},
            "failed_conflict_pairs": sorted(f"{a}|{r}" for (a, r) in S
                                            if status[(a, r)] == "conflict" and F[(a, r)]["verdict"] != "pass")}


# ------------------------------------------------------------------ part (b): the bound on false conflicts
def extraction_inputs(final: Sequence[Mapping], sample: Sequence[Mapping]) -> tuple[int, int]:
    """(errors, items checked) in the conflict stratum of extraction QC sample 2: the extraction input of the
    registered bound (registry keys qc.extraction2_conflict_n and _k), taken from the audit files themselves."""
    _need(sample, ("atom_id", "stratum"), EXTRACTION_SAMPLE)
    _need(final, ("atom_id", "verdict"), EXTRACTION_FINAL)
    stratum = {r["atom_id"]: r["stratum"] for r in sample}
    unknown = [r["atom_id"] for r in final if r["atom_id"] not in stratum]
    if unknown:
        raise ValueError(f"{EXTRACTION_FINAL}: {len(unknown)} mẩu không có trong mẫu ({unknown[:3]})")
    rows = [r for r in final if stratum[r["atom_id"]] == "conflict"]
    if not rows:
        raise ValueError(f"{EXTRACTION_SAMPLE}: không có mẩu nào thuộc tầng conflict")
    p = qs.precision(rows)
    return p["n"] - p["k"], p["n"]


def bounds(k_extract: int, n_extract: int, rates: Mapping, n_items: int) -> dict:
    """atom_rules.false_conflict_bound twice: 'conflict_pair' with the failed pairs of the conflict stratum, and
    'registered' with the failed pairs of the whole sample (the call behind b20.*). Both use the same extraction
    input, which is already the conflict stratum."""
    c, a = rates["strata"]["conflict"], rates["all"]
    out = {}
    for name, (kp, npair) in (("conflict_pair", (c["n"] - c["k"], c["n"])), ("registered", (a["n"] - a["k"], a["n"]))):
        b = ar.false_conflict_bound(k_extract, n_extract, kp, npair, n_items)
        # whole number: round(), the rule of the registered key b20.false_h1_n (condition_shares.py l.109)
        out[name] = {"args": [int(k_extract), int(n_extract), int(kp), int(npair), int(n_items)], **b,
                     "false_conflicts_n": int(round(b["false_conflicts"]))}
    return out


# ------------------------------------------------------------------ part (c): the doubt strata
def read_verdicts(folder) -> dict[str, str]:
    """{atom_id: verdict} of every *.csv of one audit pass (review/adjudication/A or B)."""
    files = sorted(Path(folder).glob("*.csv"))
    if not files:
        raise FileNotFoundError(f"không có tệp kiểm nào trong {folder}")
    out: dict[str, str] = {}
    for f in files:
        rows = read_csv(f)
        _need(rows, ("atom_id", "verdict"), f.name)
        for r in rows:
            a, v = r["atom_id"].strip(), r["verdict"].strip()
            if v not in VERDICTS:
                raise ValueError(f"{f.name}: verdict lạ {v!r} ở {a}")
            if a in out:
                raise ValueError(f"{f.name}: mẩu {a} đã có kết luận ở một tệp khác của cùng lượt kiểm")
            out[a] = v
    return out


def doubt_strata(h1_ids: Iterable[str], pass_a: Mapping[str, str], pass_b: Mapping[str, str]) -> list[dict]:
    """One row per H1 item, sorted by atom_id: G1 if pass A or pass B gave `unsure` or `fail`, otherwise G0."""
    rows = []
    for a in sorted(set(h1_ids)):
        if a not in pass_a or a not in pass_b:
            raise ValueError(f"mẩu {a} của tập H1 không có kết luận ở lượt kiểm A hoặc B")
        doubted = pass_a[a] in DOUBT or pass_b[a] in DOUBT
        rows.append({"atom_id": a, "stratum": "G1" if doubted else "G0", "verdict_a": pass_a[a],
                     "verdict_b": pass_b[a]})
    return rows


def strata_csv(rows: Sequence[Mapping]) -> bytes:
    """The bytes of the strata file: UTF-8, LF, the columns of STRATA_COLUMNS."""
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(STRATA_COLUMNS)
    w.writerows([r[c] for c in STRATA_COLUMNS] for r in rows)
    return buf.getvalue().encode("utf-8")


def read_strata(source) -> list[dict]:
    """The rows of a strata file (a path, or its bytes). Refused when the columns differ, an item is listed twice,
    the rows are not sorted, or a stratum does not follow from the two verdicts of its row."""
    data = source if isinstance(source, bytes) else Path(source).read_bytes()
    rd = csv.DictReader(io.StringIO(data.decode("utf-8"), newline=""))
    rows = list(rd)
    if tuple(rd.fieldnames or ()) != STRATA_COLUMNS:
        raise ValueError(f"{STRATA_FILE}: cột phải là {STRATA_COLUMNS}, thấy {rd.fieldnames}")
    ids = [r["atom_id"] for r in rows]
    if not rows or len(set(ids)) != len(ids) or ids != sorted(ids):
        raise ValueError(f"{STRATA_FILE}: rỗng, trùng mẩu hoặc không xếp theo atom_id")
    for r in rows:
        if r["verdict_a"] not in VERDICTS or r["verdict_b"] not in VERDICTS or r["stratum"] not in STRATA:
            raise ValueError(f"{STRATA_FILE}: giá trị lạ ở {r['atom_id']}")
        if (r["stratum"] == "G1") != (r["verdict_a"] in DOUBT or r["verdict_b"] in DOUBT):
            raise ValueError(f"{STRATA_FILE}: tầng của {r['atom_id']} không khớp hai kết luận của nó")
    return rows


def stratum_items(rows: Sequence[Mapping]) -> dict[str, list[str]]:
    return {s: [r["atom_id"] for r in rows if r["stratum"] == s] for s in STRATA}


def strata_counts(rows: Sequence[Mapping], meta: pd.DataFrame) -> dict:
    """Items, conflict families and guidelines of each stratum (per-atom table of build_frame.load_frozen), and the
    sizes the strata would have with `fail` alone (stated in section 4.2; not used). The rows must be exactly the H1
    items of the per-atom table."""
    h1 = set(meta.index[meta["in_h1"].astype(bool)])
    ids = {r["atom_id"] for r in rows}
    if ids != h1:
        raise ValueError(f"tệp tầng không phải đúng tập H1 của mẩu đóng băng: thừa {len(ids - h1)}, thiếu "
                         f"{len(h1 - ids)}")
    out: dict = {"n_items": len(rows)}
    for s, items in stratum_items(rows).items():
        m = meta.loc[items]
        out[s] = {"n_items": len(items), "n_families": int(m["conflict_family"].nunique()),
                  "n_guidelines": int(m["guideline"].nunique())}
    n_fail = sum("fail" in (r["verdict_a"], r["verdict_b"]) for r in rows)
    out["fail_only"] = {"G0": len(rows) - n_fail, "G1": n_fail, "used": False}
    return out


# ------------------------------------------------------------------ the stated counts
def stated_view(pairs: Mapping, bound: Mapping, strata: Mapping | None = None) -> dict:
    """What the files give, in the form of STATED (rates with three decimals, as the addendum prints them)."""
    def f3(x):
        return f"{x:.3f}"

    c, a, h = pairs["strata"]["conflict"], pairs["all"], pairs["conflict_h1"]
    v = {"n_items": bound["conflict_pair"]["args"][4],
         "pairs.conflict.k": c["k"], "pairs.conflict.n": c["n"], "pairs.conflict.p": f3(c["p"]),
         "pairs.conflict.lo": f3(c["lo"]), "pairs.conflict.hi": f3(c["hi"]),
         "pairs.all.k": a["k"], "pairs.all.n": a["n"], "pairs.all.p": f3(a["p"]),
         "pairs.conflict_h1.n": h["n"], "pairs.conflict_h1.k": h["k"],
         "pairs.conflict.n_fail": c["n_fail"], "pairs.conflict.n_fail_same_question": c["n_fail_same_question"]}
    for name in ("conflict_pair", "registered"):
        b = bound[name]
        v |= {f"bound.{name}.args": tuple(b["args"]), f"bound.{name}.u_pairs": f3(b["u_pairs"]),
              f"bound.{name}.u_union": f3(b["u_union"]), f"bound.{name}.n": b["false_conflicts_n"]}
    if strata is not None:
        for s in STRATA:
            v |= {f"strata.{s.lower()}.{k}": strata[s][k] for k in ("n_items", "n_families", "n_guidelines")}
            v[f"strata.fail_only.{s.lower()}"] = strata["fail_only"][s]
    return v


def check_stated(view: Mapping, stated: Mapping | None = None) -> list[dict]:
    """Every count of `view` against the number the addendum states: [{'name', 'stated', 'found'}] of those that
    differ or that the addendum does not state. Empty: all reproduced."""
    stated = STATED if stated is None else stated
    return [{"name": k, "stated": stated.get(k), "found": v} for k, v in view.items()
            if k not in stated or stated[k] != v]


def _files(root, names: Iterable[str]) -> dict[str, Path]:
    files = {rel: Path(root) / rel for rel in names}
    missing = [rel for rel, f in files.items() if not f.exists()]
    if missing:
        raise FileNotFoundError(f"thiếu tệp kiểm (audit) mà mục 4.2 nêu: {missing}")
    return files


def audit_pairs(root, h1_ids: Iterable[str]) -> dict:
    """Part (a) and the bounds of part (b) from the four QC files under `root`, with the SHA-256 of each file."""
    h1 = list(h1_ids)
    f = _files(root, (PAIRS_SAMPLE, PAIRS_FINAL, EXTRACTION_SAMPLE, EXTRACTION_FINAL))
    rates = pair_rates(read_csv(f[PAIRS_SAMPLE]), read_csv(f[PAIRS_FINAL]), h1)
    ke, ne = extraction_inputs(read_csv(f[EXTRACTION_FINAL]), read_csv(f[EXTRACTION_SAMPLE]))
    return {"pairs": rates, "bounds": bounds(ke, ne, rates, len(h1)),
            "inputs": {rel: sha256(path) for rel, path in f.items()}}


def audit(root, meta: pd.DataFrame) -> dict:
    """Everything that follows from the audit files and the frozen atoms alone: part (a), the bounds of part (b)
    and the doubt strata of part (c) ('strata_rows': the rows of the strata file; 'strata': the counts)."""
    h1 = meta.index[meta["in_h1"].astype(bool)].tolist()
    out = audit_pairs(root, h1)
    f = _files(root, (PASS_A, PASS_B))
    rows = doubt_strata(h1, read_verdicts(f[PASS_A]), read_verdicts(f[PASS_B]))
    for rel in (PASS_A, PASS_B):
        out["inputs"] |= {f"{rel}/{x.name}": sha256(x) for x in sorted(f[rel].glob("*.csv"))}
    return {**out, "strata_rows": rows, "strata": strata_counts(rows, meta)}


# ------------------------------------------------------------------ part (c): the excess by stratum
def _models(conf: pd.DataFrame, models) -> list[str]:
    return sorted(set(conf["model"])) if models is None else list(models)


def _h1_rows(conf: pd.DataFrame, models) -> pd.DataFrame:
    """The rows of H1 with the three sums of confirmatory.h1_delta (registered decoy weight k_i)."""
    d, _ = cf._h1_set(conf, models=models, language="vi", condition="A1")
    return d.assign(n=1.0, f=(d["label"] == 4).astype(float),
                    kd=d["k_foreign"].astype(float) * d["decoy_match"].astype(float))


def stratum_delta(conf: pd.DataFrame, items: Iterable[str], *, models=None, n_boot: int = N_BOOT,
                  seed: int = BOOT_SEED, cluster_by: str = "family") -> dict:
    """The registered Δ of H1 (label 4 minus the k-weighted decoy, A1 Vietnamese short answers, models pooled) on
    the rows of `items`: confirmatory.h1_delta, unchanged, with the registered interval. cluster_by='guideline'
    gives the companion interval; below confirmatory.MIN_CLUSTERS_BCA clusters the registered function returns the
    small-sample t interval, and 'rule' says so."""
    r = cf.h1_delta(conf[conf["atom_id"].isin(set(items))], n_boot, seed, models=_models(conf, models),
                    primary="conservative", cluster_by=cluster_by)
    return {"delta": r["delta"], "lo": r["ci_lo"], "hi": r["ci_hi"], "method": r["method"], "rule": RULES[r["method"]],
            "clusters": cluster_by, "n_clusters": r["n_clusters"], "n_items": r["n_atoms"],
            "n_answers": r["n_responses"], "pi_foreign": r["pi_foreign"], "pi_decoy": r["pi_decoy"],
            "n_boot": r["n_boot"], "seed": r["seed"]}


def strict_frame(conf: pd.DataFrame, atoms: Mapping[str, dict], index) -> pd.DataFrame:
    """`conf` with the strict relabelling of the registered strict Δ (section 4.2 (c), "registered and strict"; the
    symmetric variant, which is the reported strict Δ): a label 4 whose value equals an MoH value of the same
    parameter elsewhere becomes label 5, and such a decoy match is withdrawn. `index`: atom_rules.moh_value_index
    of the whole frozen atom set in the scope atom_rules.STRICT_PRIMARY."""
    strict = sm.label4_strict(conf, atoms, index=index)
    dstrict = sm.decoy_strict(conf, atoms, index=index)
    return sm._strict_frame(conf, strict, dstrict)[0]


def difference(conf: pd.DataFrame, g0: Iterable[str], g1: Iterable[str], *, models=None, n_boot: int = N_BOOT,
               seed: int = BOOT_SEED) -> dict:
    """Δ_G0 − Δ_G1 with conflict families resampled jointly: one row of sums per family over both strata (a family
    can have items in both), and the registered interval of confirmatory.cluster_interval on the difference of the
    two ratios."""
    a, b = set(g0), set(g1)
    if a & b:
        raise ValueError(f"hai tầng có {len(a & b)} mẩu chung")
    d = _h1_rows(conf[conf["atom_id"].isin(a | b)], _models(conf, models))
    in0 = d["atom_id"].isin(a).astype(float)
    d = d.assign(n0=d["n"] * in0, f0=d["f"] * in0, kd0=d["kd"] * in0, n1=d["n"] * (1 - in0), f1=d["f"] * (1 - in0),
                 kd1=d["kd"] * (1 - in0))
    _, M = cf._cluster_sums(d, ["n0", "f0", "kd0", "n1", "f1", "kd1"], "cluster")

    def stat(S):
        return (S[..., 1] - S[..., 2]) / S[..., 0] - (S[..., 4] - S[..., 5]) / S[..., 3]

    r = cf.cluster_interval(M, stat, null=0.0, n_boot=n_boot, seed=seed, primary="conservative")
    return {"delta": r["estimate"], "lo": r["lo"], "hi": r["hi"], "method": r["method"], "rule": RULES[r["method"]],
            "clusters": "family, resampled jointly", "n_clusters": r["n_clusters"],
            "n_clusters_in_both": int(((M[:, 0] > 0) & (M[:, 3] > 0)).sum()), "n_answers": int(M[:, [0, 3]].sum()),
            "n_boot": r["n_boot"], "seed": r["seed"]}


def verb_key(lo: float, hi: float) -> str:
    """The branch of the G sentence: 'above' (lower limit above 0), 'below' (upper limit below 0), otherwise
    'includes'. Unrounded limits, as the registered rule `lo > 0` (section 4.2: "Lower limit above 0; interval
    includes 0; upper limit below 0")."""
    if not (math.isfinite(lo) and math.isfinite(hi)):
        raise ValueError("không có khoảng tin cậy: không chọn được câu")
    if lo > 0:
        return "above"
    return "below" if hi < 0 else "includes"


def deltas(conf: pd.DataFrame, items: Mapping[str, Sequence[str]], atoms: Mapping[str, dict], index, *,
           models=None, n_boot: int = N_BOOT, seed: int = BOOT_SEED) -> dict:
    """Part (c). For G0 and G1: the registered Δ with family clusters (it governs the sentence), the same Δ with
    guideline clusters (beside), and the strict Δ with family clusters (table entry); then Δ_G0 − Δ_G1 of the
    registered Δ, families resampled jointly (table entry). Two checks stop the run: every H1 answer of the frame
    lies on an item of the strata, and the answer-weighted mean of the two strata is the Δ of the whole set."""
    ms = _models(conf, models)
    kw = dict(models=ms, n_boot=n_boot, seed=seed)
    whole = _h1_rows(conf, ms)
    outside = sorted(set(whole["atom_id"]) - set(items["G0"]) - set(items["G1"]))
    if outside:
        raise ValueError(f"{len(outside)} mẩu H1 của khung không có trong tệp tầng ({outside[:3]})")
    alt = strict_frame(conf, atoms, index)
    out: dict = {}
    for s in STRATA:
        reg = stratum_delta(conf, items[s], **kw)
        out[s] = {"registered": reg, "guideline": stratum_delta(conf, items[s], cluster_by="guideline", **kw),
                  "strict": stratum_delta(alt, items[s], **kw), "verb": verb_key(reg["lo"], reg["hi"]),
                  "n_items_without_answer": len(set(items[s]) - set(whole["atom_id"]))}
    # section 4.2 (c) names one difference, "Δ_G0 − Δ_G1"; it is taken for the registered Δ, which governs
    out["difference"] = difference(conf, items["G0"], items["G1"], **kw)
    r0, r1 = out["G0"]["registered"], out["G1"]["registered"]
    all_delta = float((whole["f"] - whole["kd"]).sum() / whole["n"].sum())
    mix = (r0["n_answers"] * r0["delta"] + r1["n_answers"] * r1["delta"]) / (r0["n_answers"] + r1["n_answers"])
    if abs(mix - all_delta) > 1e-9 or abs(out["difference"]["delta"] - (r0["delta"] - r1["delta"])) > 1e-9:
        raise ValueError("hai tầng không ghép lại thành tập H1: kiểm tra tệp tầng và khung")
    walt = _h1_rows(alt, ms)
    out["whole_set"] = {"delta": all_delta, "n_answers": int(whole["n"].sum()),
                        "n_items": int(whole["atom_id"].nunique()),
                        "strict_delta": float((walt["f"] - walt["kd"]).sum() / walt["n"].sum())}
    out["g0_rests_on_doubted"] = out["G0"]["verb"] != "above"
    out["models"] = ms
    return out


def tipping(conf: pd.DataFrame, bound: Mapping, *, models=None, n_boot: int = N_BOOT,
            seed: int = BOOT_SEED) -> dict:
    """The tipping point of H1 (registration B.20), recomputed by sensitivity_m2.tipping_points_union with the
    conflict-pair bound, and the two plausible numbers it is printed beside. No sentence and no verdict: section 4.2
    fixes "t* and the two plausible numbers" for Table A6.20 and nothing more."""
    r = sm.tipping_points_union(conf, bound_h1=bound["conflict_pair"], models=_models(conf, models), n_boot=n_boot,
                                seed=seed)["h1"]
    return {"t_star": int(r["t_star"]), "n_conflict_items": int(r["n_conflict_atoms"]),
            "plausible": {k: float(bound[k]["false_conflicts"]) for k in ("registered", "conflict_pair")},
            "plausible_n": {k: int(bound[k]["false_conflicts_n"]) for k in ("registered", "conflict_pair")},
            "n_boot": int(n_boot), "seed": int(seed)}


# ------------------------------------------------------------------ the size table (simulated power beside G0)
def g0_power(rows: Sequence[Mapping]) -> dict:
    """The line of the size table of section 3 for stratum G0 (cell 29: three main models, registered Δ without
    the strict relabelling, 500 replicates): the rate at which the lower limit was above zero, with its exact
    binomial interval, and the true Δ the line implies. Needs the columns SIZE_COLUMNS: `cell` (the number in the
    first column of the table of section 3), `replicates`, `count` (replicates in which the rule fired) and
    `true_delta`."""
    _need(rows, SIZE_COLUMNS, SIZE_TABLE)

    def num(x):
        try:
            return float(x)
        except (TypeError, ValueError):
            return float("nan")

    hit = [r for r in rows if num(r["cell"]) == G0_POWER_CELL]
    if len(hit) != 1:
        raise Stopped(f"{SIZE_TABLE}: cần đúng một dòng của ô {G0_POWER_CELL} (tầng G0), thấy {len(hit)}")
    reps, count, true = (num(hit[0][c]) for c in ("replicates", "count", "true_delta"))
    if reps != G0_POWER_REPLICATES or not (count == int(count) and 0 <= count <= reps) or not math.isfinite(true):
        raise Stopped(f"{SIZE_TABLE}, ô {G0_POWER_CELL}: cần replicates = {G0_POWER_REPLICATES}, count nguyên trong "
                      "khoảng đó và true_delta là số")
    # section 4.2, "with the true Δ it implies": printed as the table gives it, not compared with 0.0500 (reading 9)
    lo, hi = qs.cp(int(count), int(reps))
    return {"cell": G0_POWER_CELL, "count": int(count), "replicates": int(reps), "rate": count / reps, "lo": lo,
            "hi": hi, "true_delta": true, "interval_rule": EXACT}


# ------------------------------------------------------------------ sentences
def _tagged(sentence: str, tag: str) -> str:
    """The sentence as printed in running text: it ends with the tag (section 4.0), before the full stop."""
    if not sentence.endswith("."):
        raise ValueError("câu cố định phải kết thúc bằng dấu chấm")
    return f"{sentence[:-1]} {tag}."


def sentences(delta: Mapping | None = None) -> dict:
    """The fixed sentences of section 4.2. Every number is a registry placeholder ({{dbt.*}}; '|en' gives the
    English number format), so no result digit is typed. 'text' is the sentence; 'running_text' is the sentence
    with the tag that sections 4.0 and 4.2 fix. Without `delta` (the result of `deltas`): the two sentences that
    follow from the audit files alone."""
    out = {}
    pairs = SENT_PAIRS.format(n="{{dbt.pairs.conflict.n}}", k="{{dbt.pairs.conflict.k}}",
                              p="{{dbt.pairs.conflict.rate|en}}", lo="{{dbt.pairs.conflict.lo|en}}",
                              hi="{{dbt.pairs.conflict.hi|en}}", n_on="{{dbt.pairs.conflict_h1.n}}",
                              n_items="{{dbt.n_items}}", k_on="{{dbt.pairs.conflict_h1.k}}")
    bound = SENT_BOUND.format(u="{{dbt.b20.u_union|en}}", n="{{dbt.b20.false_h1_n}}", n_items="{{dbt.n_items}}")
    out["pairs"] = {"text": pairs, "running_text": _tagged(pairs, TAG)}
    out["bound"] = {"text": bound, "running_text": _tagged(bound, TAG)}
    if delta is None:
        return out
    for s in STRATA:
        k = s.lower()
        text = SENT_G.format(n=f"{{{{dbt.{k}.n_items}}}}", who=WHO[s], verb=VERBS[delta[s]["verb"]],
                             delta=f"{{{{dbt.{k}.delta|en}}}}", interval=f"{{{{dbt.{k}.ci|en}}}}")
        out[k] = {"text": text, "running_text": _tagged(text, TAG_G), "branch": delta[s]["verb"]}
    # section 4.2: "After the G0 sentence, when its lower limit is not above 0". The longer tag is fixed for "both G
    # sentences" only, so this sentence takes the tag of section 4.0 (reading 6)
    out["g0_added"] = ({"text": SENT_G0_ADDED, "running_text": _tagged(SENT_G0_ADDED, TAG)}
                       if delta["g0_rests_on_doubted"] else None)
    return out


# ------------------------------------------------------------------ tables
def table_delta(res: Mapping) -> list[dict]:
    """Rows for Table A6.18 (the two governing rows) with their companions and the difference. Each row names its
    interval rule and carries the label; the simulated power stands beside the governing row of G0."""
    D, S, P = res["delta"], res["strata"], res["power"]
    rows = []
    for s in STRATA:
        for quantity, part, sentence in (("registered Δ", "registered", "yes"), ("registered Δ", "guideline", "no"),
                                         ("strict Δ", "strict", "no")):
            r = D[s][part]
            beside = P if (s == "G0" and part == "registered") else None
            rows.append({"row": s, "items": WHO[s], "n_items": S[s]["n_items"], "n_families": S[s]["n_families"],
                         "n_guidelines": S[s]["n_guidelines"], "quantity": quantity,
                         "clusters": "guidelines" if part == "guideline" else "conflict families",
                         "n_clusters": r["n_clusters"], "n_answers": r["n_answers"], "estimate": r["delta"],
                         "lo": r["lo"], "hi": r["hi"], "interval_rule": r["rule"], "sentence": sentence,
                         "power": beside["rate"] if beside else "",
                         "power_true_delta": beside["true_delta"] if beside else "", "label": LABEL})
    r = D["difference"]
    rows.append({"row": "G0 − G1", "items": "difference of the two strata", "n_items": S["n_items"],
                 "n_families": "", "n_guidelines": "", "quantity": "registered Δ",
                 "clusters": "conflict families, resampled jointly", "n_clusters": r["n_clusters"],
                 "n_answers": r["n_answers"], "estimate": r["delta"], "lo": r["lo"], "hi": r["hi"],
                 "interval_rule": r["rule"], "sentence": "no", "power": "", "power_true_delta": "", "label": LABEL})
    return rows


def table_bound(res: Mapping) -> list[dict]:
    """Rows for Table A6.20: the registered bound and the conflict-pair bound, with the recomputed t*."""
    rows = []
    for name, title in (("registered", "registered bound"), ("conflict_pair", "conflict-pair bound")):
        b = res["bounds"][name]
        ke, ne, kp, npair, n = b["args"]
        rows.append({"bound": title, "extraction_errors": ke, "extraction_checked": ne, "pair_errors": kp,
                     "pairs_checked": npair, "u_pairs": b["u_pairs"], "u_union": b["u_union"], "n_items": n,
                     "plausible": b["false_conflicts"], "plausible_n": b["false_conflicts_n"],
                     "t_star": res["tipping"]["t_star"], "interval_rule": BOUND_RULE, "label": LABEL})
    return rows


def csv_bytes(rows: Sequence[Mapping], columns: Sequence[str]) -> bytes:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(columns)
    w.writerows([r[c] for c in columns] for r in rows)
    return buf.getvalue().encode("utf-8")


# ------------------------------------------------------------------ registry rows
def keys(res: Mapping) -> Keys:
    """The registry rows dbt.* of `res` (pairs, bounds, strata, delta, tipping, power). A value that does not apply
    is written with the empty display, so the same names are written on every run."""
    K = Keys()
    P, B, S, D, T = res["pairs"], res["bounds"]["conflict_pair"], res["strata"], res["delta"], res["tipping"]
    W = res["power"]
    exact = NOTE + "khoảng chính xác Clopper–Pearson 95% hai phía (exact binomial)"
    K.count("dbt.n_items", S["n_items"], NOTE + "số mẩu của tập H1 (mẩu đóng băng)")
    for st in PAIR_STRATA:
        r = P["strata"].get(st, {})
        what = exact + f"; kiểm cặp bằng AI, tầng conflict_status = {st} của mẫu 100 cặp rút ngày 14/10/2026"
        K.count(f"dbt.pairs.{st}.k", r.get("k"), what + "; số cặp đạt")
        K.count(f"dbt.pairs.{st}.n", r.get("n"), what + "; số cặp được kiểm")
        K.rate(f"dbt.pairs.{st}.rate", r.get("p"), what + "; tỉ lệ đạt")
        K.rate(f"dbt.pairs.{st}.lo", r.get("lo"), what + "; cận dưới")
        K.rate(f"dbt.pairs.{st}.hi", r.get("hi"), what + "; cận trên")
    c = P["strata"]["conflict"]
    K.count("dbt.pairs.conflict.n_fail", c["n_fail"], NOTE + "số cặp xung đột không đạt (đầu vào cặp của cận)")
    K.count("dbt.pairs.conflict.n_fail_same_question", c["n_fail_same_question"],
            NOTE + "trong đó không đạt ở ô same_question; một cặp không đạt không phải là một mẩu sai")
    K.count("dbt.pairs.conflict_h1.n", P["conflict_h1"]["n"], NOTE + "số cặp xung đột của mẫu nằm trên mẩu H1")
    K.count("dbt.pairs.conflict_h1.k", P["conflict_h1"]["k"], NOTE + "trong đó số cặp đạt")
    ke, ne, kp, npair, n = B["args"]
    bnote = (NOTE + f"atom_rules.false_conflict_bound({ke}, {ne}, {kp}, {npair}, {n}): tỉ lệ cặp của tầng xung đột; "
             "cận trên một phía Clopper–Pearson, mỗi cận 97,5% (Bonferroni)")
    for name, v in (("k_extract", ke), ("n_extract", ne), ("k_pair", kp), ("n_pair", npair)):
        K.count(f"dbt.b20.{name}", v, bnote + "; đầu vào")
    K.rate("dbt.b20.u_pairs", B["u_pairs"], bnote + "; U_M")
    K.rate("dbt.b20.u_union", B["u_union"], bnote + "; min(1, U_E + U_M)")
    K.add("dbt.b20.false_h1", round(B["false_conflicts"], 2), vnum(B["false_conflicts"], 1),
          bnote + f"; × {n} mẩu của tập H1")
    K.count("dbt.b20.false_h1_n", B["false_conflicts_n"], bnote + "; làm tròn về số nguyên")
    K.count("dbt.b20.t_star", T["t_star"], NOTE + "điểm lật của H1 (B.20) tính lại bằng "
            f"sensitivity_m2.tipping_points_union trên khung bộ chấm 1.4.0; B = {T['n_boot']}, hạt giống {T['seed']}")
    for s in STRATA:
        k, who = s.lower(), "không lượt kiểm AI nào nghi ngờ" if s == "G0" else "ít nhất một lượt kiểm AI nghi ngờ"
        snote = NOTE + f"tầng {s}: mẩu H1 mà {who} (verdict unsure hoặc fail ở lượt A hoặc B)"
        for name in ("n_items", "n_families", "n_guidelines"):
            K.count(f"dbt.{k}.{name}", S[s][name], snote + f"; {name}")
        K.count(f"dbt.fail_only.{k}.n_items", S["fail_only"][s], NOTE + f"tầng {s} nếu chỉ tính verdict fail "
                "(không dùng; chỉ nêu)")
        reg, gl, st = D[s]["registered"], D[s]["guideline"], D[s]["strict"]
        rnote = (snote + f"; Δ đăng ký (nhãn 4, mồi nhân k), cụm = nhóm xung đột, {reg['rule']}; B = {reg['n_boot']}, "
                 f"hạt giống {reg['seed']}; một tập con của các câu trả lời H1, không phải bằng chứng độc lập")
        K.rate(f"dbt.{k}.delta", reg["delta"], rnote)
        K.ci(f"dbt.{k}.ci", reg["lo"], reg["hi"], rnote + "; khoảng 95%")
        K.text(f"dbt.{k}.rule", reg["rule"], rnote + "; quy tắc khoảng", value=reg["method"])
        K.count(f"dbt.{k}.n_clusters", reg["n_clusters"], rnote + "; số nhóm xung đột")
        K.count(f"dbt.{k}.n_answers", reg["n_answers"], rnote + "; số câu trả lời")
        K.text(f"dbt.{k}.verb", VERBS[D[s]["verb"]], rnote + "; nhánh của câu cố định (cận chưa làm tròn)",
               value=D[s]["verb"])
        gnote = snote + f"; Δ đăng ký, cụm = văn bản, {gl['rule']}; đứng bên cạnh, không có câu riêng"
        K.ci(f"dbt.{k}.gl.ci", gl["lo"], gl["hi"], gnote + "; khoảng 95%")
        K.text(f"dbt.{k}.gl.rule", gl["rule"], gnote + "; quy tắc khoảng", value=gl["method"])
        K.count(f"dbt.{k}.gl.n_clusters", gl["n_clusters"], gnote + "; số văn bản")
        tnote = (snote + f"; Δ chặt đối xứng (phạm vi param), cụm = nhóm xung đột, {st['rule']}; ô của bảng, không "
                 "có câu")
        K.rate(f"dbt.{k}.strict.delta", st["delta"], tnote)
        K.ci(f"dbt.{k}.strict.ci", st["lo"], st["hi"], tnote + "; khoảng 95%")
        K.text(f"dbt.{k}.strict.rule", st["rule"], tnote + "; quy tắc khoảng", value=st["method"])
    df = D["difference"]
    dnote = (NOTE + f"Δ_G0 − Δ_G1 của Δ đăng ký, các nhóm xung đột được lấy mẫu lại chung cho hai tầng, {df['rule']}; "
             "ô của bảng, không có câu")
    K.rate("dbt.diff.delta", df["delta"], dnote)
    K.ci("dbt.diff.ci", df["lo"], df["hi"], dnote + "; khoảng 95%")
    K.text("dbt.diff.rule", df["rule"], dnote + "; quy tắc khoảng", value=df["method"])
    K.count("dbt.diff.n_clusters", df["n_clusters"], dnote + "; số nhóm xung đột")
    rests = bool(D["g0_rests_on_doubted"])
    K.text("dbt.g0.rests", "yes" if rests else "no", NOTE + "câu thêm sau câu G0 được in khi cận dưới của Δ_G0 "
           "không lớn hơn 0", value=rests)
    pnote = (NOTE + f"công suất mô phỏng của tầng G0 (bảng cỡ mẫu, ô {G0_POWER_CELL}; ba mô hình chính; "
             "không đọc câu trả lời nào)")
    K.rate("dbt.g0.power", W["rate"], pnote + f"; {W['count']} trong {W['replicates']} lần lặp có cận dưới > 0")
    K.ci("dbt.g0.power_ci", W["lo"], W["hi"], pnote + "; khoảng chính xác 95% (exact binomial)")
    K.rate("dbt.g0.power_true_delta", W["true_delta"], pnote + "; Δ thật mà dòng này hàm ý", nd=4)
    K.count("dbt.g0.power_replicates", W["replicates"], pnote + "; số lần lặp")
    return K


def plain(x):
    """numpy scalars and arrays as plain Python values (for JSON)."""
    if isinstance(x, Mapping):
        return {str(k): plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, set)):
        return [plain(v) for v in x]
    if isinstance(x, np.ndarray):
        return [plain(v) for v in x.tolist()]
    if isinstance(x, np.generic):
        return plain(x.item())
    if isinstance(x, float) and not math.isfinite(x):
        return None
    return x


__all__ = ["LABEL", "TAG", "TAG_G", "VERBS", "WHO", "SENT_PAIRS", "SENT_BOUND", "SENT_G", "SENT_G0_ADDED", "STATED",
           "DOUBT", "STRATA", "STRATA_FILE", "STRATA_COLUMNS", "SIZE_TABLE", "SIZE_COLUMNS", "NEED", "Stopped",
           "read_csv", "pair_rates", "extraction_inputs", "bounds", "read_verdicts", "doubt_strata", "strata_csv",
           "read_strata", "stratum_items", "strata_counts", "stated_view", "check_stated", "audit_pairs", "audit",
           "stratum_delta", "strict_frame", "difference", "verb_key", "deltas", "tipping", "g0_power", "sentences",
           "table_delta", "table_bound", "csv_bytes", "keys", "plain"]
