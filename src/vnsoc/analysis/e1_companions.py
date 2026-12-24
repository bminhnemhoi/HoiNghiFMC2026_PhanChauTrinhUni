"""Companions of E1 (Addendum 7, section 2.2; plan: review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md,
S2 part B). Written by an AI agent (Claude) on 24 December 2026; no person has checked this code.

E1 of Addendum 6 is the developer-balanced mean of (strict foreign match - k x strict decoy match) over the graded
Vietnamese A1 answers of the core models, with conflict families as clusters (extension.confirmatory, registered).
A companion repeats it with one thing changed:

  1  guideline   the same rows; the guidelines are the clusters (a copy of the rows in which `conflict_family` holds
                 the item's guideline, because extension.balanced has no cluster argument)
  2  one_value   the items with one conflicting foreign value
  3  errata      the errata-corrected set: the items that leave the conflict sets are removed (results_main.errata_sets
                 on data/interim/errata_atoms_v2.csv); the staying items keep their frozen grades

All three are secondary and carry no decision. E1 is decided by the registered driver and by nothing else; a companion
can qualify a supported E1 with one fixed clause and can never rescue an unsupported one (addendum, section 2.4).
Reporting: 95% interval, no P value; the P values that extension.balanced returns are dropped here.

Interval: extension.balanced, that is confirmatory.cluster_interval(primary="conservative") with the number of
resamples and the seed the caller passes (the driver passes confirmatory.N_BOOT and BOOT_SEED and has no option).

Functions of this module read no file except `read_sets`, call no gate and write no registry key: the commands are in
scripts/analysis/e1_companions.py. Registry keys (prefix ext.c): `key_names()`.

Readings taken where the text leaves a choice (each is marked `READING` below and listed in the build report
review/addendum7_build_2026-12-24/e1_companions.md):
  - the layout of the sets file, the name of the output file, the key names and the columns of the table are not
    fixed by the addendum;
  - the clause for two companions that the addendum gives no example of follows the stated joining rule;
  - a companion without a finite interval stops the command (no row is then called "included zero");
  - the fixed verb of each row is stored beside its interval.
"""
from __future__ import annotations

import io
import math
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import NamedTuple

import pandas as pd

from vnsoc.analysis import atom_rules as ar
from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import extension as ax
from vnsoc.analysis import results_main as rm

# ------------------------------------------------------------------ files and registry keys
SETS = "data/interim/addendum7/companion_sets_v1.csv"        # addendum, sections 2.2 and 7 (hashed)
ERRATA = "data/interim/errata_atoms_v2.csv"                  # fixed by its hash in configs/registered_inputs.yaml
OUT = "results/extension/e1_companions.json"                 # READING: the addendum names no output file
REGISTERED = ("configs/extension.yaml", "src/vnsoc/analysis/extension.py")   # registered inputs of Addendum 6 used here
REGISTERED_DRIVER = "scripts/analysis/extension.py"          # the only code that decides E1
E1_KEY = "ext.e1.supported"                                  # addendum, section 2.2: "If E1 is supported (`ext.e1.supported`)"
B10_KEY, B10_CI_KEY = "h1.b10_delta", "h1.b10_delta_ci"      # H1 with guideline clusters, already reported
B10_TOL = 0.001                                              # "reproduces h1.b10_delta ... to 0.001"
PREFIX = "ext.c"
PRIMARY = "conservative"                                     # the registered interval (confirmatory.PRIMARY_RULE)

# ------------------------------------------------------------------ fixed text, copied from the addendum draft
# tests/test_e1_companions.py checks that the draft holds each of these (line breaks normalised, nothing else)
LABEL = "pre-specified, not independent of the main results"                       # section 2.0
VERBS = ("was above zero", "was not distinguishable from zero", "was below zero")  # section 2.0
CLAUSE_FORM = ("With [guideline clusters | one foreign value per item | the errata applied], the interval included "
               "zero.")                                                            # section 2.2
CLAUSE_EXAMPLES = (
    "With guideline clusters and with the errata applied, the interval included zero.",
    "With guideline clusters, with one foreign value per item and with the errata applied, the interval included "
    "zero.")
NOT_SUPPORTED = "E1 was not supported; this row does not change that."             # sections 2.2 and 2.4
QUALIFY = "Companions can qualify E1. They can never rescue it."                   # section 2.2
UNADJUSTED = ("The intervals of this section are 95% intervals, one per row, not adjusted for the eight rows and "
              "seven companion intervals. No row carries a decision.")             # section 2.0; under Table A6.19
SIZE_LABEL = "computed for nine models"                                            # section 2.0
INTERVAL_RULE = "The registered interval (conservative rule)."                     # section 2.2
PLACE = ("Appendix 6, Table A6.19, part b, with the line of section 2.0 on unadjusted intervals under the table; "
         "Table 4 of the short version.")                                          # section 2.2
CHECK_NOTE = "That number was already reported; the run showed no new one."        # section 2.2, the check on the main frame
# sentences that print counts of the frozen atoms: the counts are filled from ADDENDUM_COUNTS in the test against the
# draft, and from registry keys in a manuscript (`statements`)
ESTIMANDS = ("E1 with (1) the {n_guidelines} guidelines as clusters; (2) the {n_one_value} items with one foreign "
             "value; (3) the errata-corrected set of {n_errata} items.")
ERRATA_RULE = ("The {n_leaving} leaving items are removed. The {n_staying} staying items keep their frozen grades "
               "(Addendum 4 §10.4).")
HANDICAP = ("Companion 2 keeps the handicap of the rule: {n_only_flagged} of its {n_one_value} items have their only "
            "foreign value flagged.")
SAME_ITEMS = "the items are the same {n_h1} items of the H1 set"                   # section 1.1
# the counts that the addendum prints; `sets` refuses to write the file when the frozen atoms give other counts
ADDENDUM_COUNTS = {"n_h1": 242, "n_guidelines": 23, "n_one_value": 180, "n_errata": 227, "n_leaving": 15,
                   "n_staying": 4, "n_only_flagged": 57}

_CLAUSE = re.fullmatch(r"(With )\[(.+)\](, the interval included zero\.)", CLAUSE_FORM)
PHRASES = tuple(_CLAUSE.group(2).split(" | "))               # the names, in the order in which they are joined


class Companion(NamedTuple):
    number: int
    name: str            # segment of the registry keys
    row: str             # row label: the one of the size table in section 3 of the addendum
    phrase: str          # its name in the clause
    column: str          # its column in the sets file
    clusters: str        # "guideline" or "family"


COMPANIONS = (
    Companion(1, "guideline", "Companion 1, guideline clusters", PHRASES[0], "c1_guideline_clusters", "guideline"),
    Companion(2, "one_value", "Companion 2, one foreign value", PHRASES[1], "c2_one_foreign_value", "family"),
    Companion(3, "errata", "Companion 3, errata-corrected", PHRASES[2], "c3_errata_corrected", "family"),
)
CLUSTERS = {"guideline": "guidelines", "family": "conflict families"}
# every row names its interval rule (section 2.0). "conservative" is the registered rule; the two other names are the
# fall-backs of the registered function confirmatory.cluster_interval, named as that function names them.
# READING: the addendum gives no name for a fall-back
RULES = {"conservative": "conservative",
         "t_small": f"jackknife-t (fewer than {cf.MIN_CLUSTERS_BCA} clusters)",
         "t_degenerate": "jackknife-t (resamples all equal)"}

# READING: the addendum does not fix the layout of the sets file. One row per item of the H1 set, sorted by atom_id
SET_COLUMNS = ("atom_id", "guideline", "conflict_family", "k_foreign", "n_foreign_flagged", "errata",
               *(c.column for c in COMPANIONS))
ERRATA_STATES = ("", "leaving", "staying")
MAIN_COLUMNS = (*cf.REQUIRED, "temperature", "sample_idx", "grader_validation")   # read from the main frame
OUTCOME_COLUMNS = ("model", "atom_id", "condition", "language", "conflict_family", "graded", "foreign_s", "decoy_ks")
NOTE = f"Addendum 7 §2.2 (đồng hành của E1; thứ cấp, không mang quyết định; {LABEL}); "


class CheckFailed(AssertionError):
    """The wrapper does not reproduce h1.b10_delta on the main frame: the command stops before any extension table
    is read."""


class Inconsistent(ValueError):
    """An input does not fit the registered analysis it belongs to (summary, registry, sets file, outcomes)."""


# ------------------------------------------------------------------ item sets (frozen atoms and errata file only)
def companion_sets(fz, errata_rows: Sequence[Mapping], index=None) -> pd.DataFrame:
    """The item sets of the three companions, one row per item of the H1 set (`in_h1` of the per-atom table), from the
    frozen atoms and the rows of the errata file; no answer is read.

      guideline, conflict_family   of the atom (the guideline is the cluster of companion 1)
      k_foreign                    number of conflicting foreign values, as H1 counts them
      n_foreign_flagged            how many of them equal an MoH value of the same parameter elsewhere
                                   (atom_rules.foreign_matches_moh_elsewhere, scope STRICT_PRIMARY, exclude_self=False)
      errata                       'leaving' | 'staying' | '' (results_main.errata_sets)
      c1_guideline_clusters        1 for every item: companion 1 keeps the item set of E1
      c2_one_foreign_value         1 when k_foreign == 1
      c3_errata_corrected          0 for a leaving item, else 1

    `index`: the strict index when the caller has built it already (about 15 seconds on the frozen atoms)."""
    meta = fz.meta
    ids = sorted(meta.index[meta["in_h1"].astype(bool)].tolist())
    es = rm.errata_sets(errata_rows)
    leaving, staying = set(es["leaving"]), set(es["staying"])
    if index is None:
        index = ar.moh_value_index(fz.atoms.values(), scope=ar.STRICT_PRIMARY, drugs=fz.synonyms, combos=fz.combos)
    rows = []
    for aid in ids:
        atom = fz.atoms[aid]
        k = int(meta.at[aid, "k_foreign"])
        fam = meta.at[aid, "conflict_family"]
        state = "leaving" if aid in leaving else "staying" if aid in staying else ""
        rows.append({
            "atom_id": aid, "guideline": str(atom["guideline"]), "conflict_family": "" if pd.isna(fam) else str(fam),
            "k_foreign": k, "n_foreign_flagged": len(ar.foreign_matches_moh_elsewhere(atom, index)), "errata": state,
            COMPANIONS[0].column: 1, COMPANIONS[1].column: int(k == 1), COMPANIONS[2].column: int(state != "leaving")})
    return validate_sets(pd.DataFrame(rows, columns=list(SET_COLUMNS)))


def validate_sets(sets: pd.DataFrame) -> pd.DataFrame:
    """The sets table as `companion_sets` makes it; an Inconsistent names the first rule it breaks."""
    if list(sets.columns) != list(SET_COLUMNS):
        raise Inconsistent(f"{SETS}: cột phải là {list(SET_COLUMNS)}, nhận được {list(sets.columns)}")
    s = sets.copy()
    try:
        for c in ("k_foreign", "n_foreign_flagged", *(x.column for x in COMPANIONS)):
            s[c] = s[c].astype(int)
    except (TypeError, ValueError):
        raise Inconsistent(f"{SETS}: cột số có giá trị không phải số nguyên") from None
    for c in ("atom_id", "guideline", "conflict_family", "errata"):
        s[c] = s[c].astype(object).where(s[c].notna(), "").astype(str)
    c1, c2, c3 = (s[x.column] for x in COMPANIONS)
    rules = (
        (len(s) > 0, "không có mẩu nào"),
        (s["atom_id"].is_unique and s["atom_id"].ne("").all(), "atom_id trống hoặc trùng"),
        (s["atom_id"].tolist() == sorted(s["atom_id"]), "không xếp theo atom_id"),
        (s["guideline"].ne("").all(), "thiếu guideline"),
        (s["errata"].isin(ERRATA_STATES).all(), f"errata phải thuộc {ERRATA_STATES}"),
        (bool(((s["k_foreign"] >= 1) & s["n_foreign_flagged"].between(0, s["k_foreign"])).all()),
         "k_foreign < 1 hoặc n_foreign_flagged ngoài [0, k_foreign]"),
        (c1.eq(1).all(), f"{COMPANIONS[0].column} phải bằng 1 ở mọi mẩu"),
        (c2.eq(s["k_foreign"].eq(1).astype(int)).all(), f"{COMPANIONS[1].column} khác (k_foreign == 1)"),
        (c3.eq(s["errata"].ne("leaving").astype(int)).all(), f"{COMPANIONS[2].column} khác (errata != leaving)"),
    )
    for ok, why in rules:
        if not ok:
            raise Inconsistent(f"{SETS}: {why}")
    return s.reset_index(drop=True)


def sets_csv(sets: pd.DataFrame) -> bytes:
    """The bytes of the sets file: UTF-8, LF, the same bytes for the same table."""
    return validate_sets(sets).to_csv(index=False, lineterminator="\n").encode("utf-8")


def read_sets(source) -> pd.DataFrame:
    """The sets file (a path, or its bytes), validated."""
    data = source if isinstance(source, bytes) else Path(source).read_bytes()
    return validate_sets(pd.read_csv(io.BytesIO(data), dtype=str, keep_default_na=False, encoding="utf-8"))


def set_ids(sets: pd.DataFrame, companion: Companion) -> set:
    return set(sets.loc[sets[companion.column].astype(int).eq(1), "atom_id"])


def guideline_map(sets: pd.DataFrame) -> dict:
    """{atom_id: guideline}, as the sets file took it from the frozen atoms."""
    return dict(zip(sets["atom_id"], sets["guideline"], strict=True))


def counts(sets: pd.DataFrame) -> dict:
    """The counts that the addendum prints (keys of ADDENDUM_COUNTS), and the family counts of the three sets."""
    c1, c2, c3 = (sets[x.column].astype(int).eq(1) for x in COMPANIONS)
    return {"n_h1": int(len(sets)), "n_guidelines": int(sets["guideline"].nunique()),
            "n_one_value": int(c2.sum()), "n_errata": int(c3.sum()),
            "n_leaving": int(sets["errata"].eq("leaving").sum()), "n_staying": int(sets["errata"].eq("staying").sum()),
            "n_only_flagged": int((c2 & sets["n_foreign_flagged"].astype(int).eq(1)).sum()),
            "n_families": int(sets.loc[c1, "conflict_family"].nunique()),
            "n_families_one_value": int(sets.loc[c2, "conflict_family"].nunique()),
            "n_families_errata": int(sets.loc[c3, "conflict_family"].nunique())}


def check_counts(got: Mapping, expected: Mapping) -> list[str]:
    """One line per count of `expected` that `got` does not give."""
    return [f"{k}: tính được {got.get(k)}, Addendum 7 in {v}" for k, v in expected.items() if got.get(k) != v]


# ------------------------------------------------------------------ estimate and interval
def e1_rows(d: pd.DataFrame, core: Sequence[str]) -> pd.DataFrame:
    """The rows of outcomes.parquet that E1 uses: graded Vietnamese A1 answers of the models of E1
    (extension.confirmatory: `cell(d, "A1", "vi", core)`, then the graded rows)."""
    a1 = ax.cell(d, "A1", "vi", core)
    return a1[a1["graded"].astype(bool)]


def outcome(rows: pd.DataFrame) -> pd.Series:
    """The outcome of E1: strict foreign match minus k x strict decoy match (extension.confirmatory)."""
    return rows["foreign_s"] - rows["decoy_ks"]


def with_guideline_clusters(rows: pd.DataFrame, guideline: Mapping[str, str]) -> pd.DataFrame:
    """The wrapper of companion 1: a copy of `rows` in which `conflict_family` holds the item's guideline, so that
    extension.balanced, which clusters on that column, resamples guidelines."""
    gl = rows["atom_id"].map(guideline)
    if gl.isna().any() or gl.astype(str).eq("").any():
        miss = sorted(rows.loc[gl.isna() | gl.astype(str).eq(""), "atom_id"].unique())
        raise Inconsistent(f"{len(miss)} mẩu không có guideline trong {SETS} (ví dụ {miss[:3]})")
    return rows.assign(conflict_family=gl.astype(str).to_numpy())


def estimate(rows: pd.DataFrame, y, w_model: Mapping[str, float], *, clusters: str = "family",
             guideline: Mapping[str, str] | None = None, n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED) -> dict:
    """extension.balanced on `rows` with the registered interval; clusters='guideline' passes the copy of
    `with_guideline_clusters`. `y` is aligned with `rows`."""
    if clusters == "guideline":
        if guideline is None:
            raise ValueError("clusters='guideline' cần bảng guideline của các mẩu")
        rows = with_guideline_clusters(rows, guideline)
    elif clusters != "family":
        raise ValueError("clusters phải là 'family' hoặc 'guideline'")
    return ax.balanced(rows, y, w_model, n_boot=n_boot, seed=seed, primary=PRIMARY)


def reading(lo: float, hi: float) -> str:
    """The fixed verb for an interval (addendum, section 2.0)."""
    if lo > 0:
        return VERBS[0]
    return VERBS[2] if hi < 0 else VERBS[1]


def _row(c: Companion, b: Mapping, n_set: int, e1_supported: bool) -> dict:
    est, lo, hi = float(b["estimate"]), float(b["lo"]), float(b["hi"])
    if not all(math.isfinite(x) for x in (est, lo, hi)) or b["method"] not in RULES:
        # READING: a row without a finite interval has no lower limit above zero, but "the interval included zero"
        # would not be true of it either, so nothing is written
        raise Inconsistent(f"{c.row}: không tính được khoảng (method={b['method']!r}, {b['n_clusters']} cụm)")
    return {"companion": c.number, "name": c.name, "row": c.row, "estimate": est, "lo": lo, "hi": hi,
            "interval_rule": RULES[b["method"]], "method": b["method"], "clusters": CLUSTERS[c.clusters],
            "n_clusters": int(b["n_clusters"]), "n_rows": int(b["n_rows"]), "n_items": int(b["n_atoms"]),
            "n_set": int(n_set), "models": list(b["models"]), "lower_above_zero": bool(lo > 0),
            "reading": reading(lo, hi), "label": LABEL, "note": "" if e1_supported else NOT_SUPPORTED}


def clause_text(names: Sequence[str]) -> str:
    """The clause for the companions named (phrases of PHRASES), joined in the fixed order: one name "With A, ...",
    two "With A and with B, ...", three "With A, with B and with C, ..."; '' without a name.
    READING: the addendum prints the pair (1, 3) and the triple; the pairs (1, 2) and (2, 3) follow the same rule."""
    unknown = [n for n in names if n not in PHRASES]
    if unknown:
        raise ValueError(f"tên đồng hành lạ: {unknown}")
    order = [p for p in PHRASES if p in names]
    if not order:
        return ""
    body = order[0] if len(order) == 1 else ", with ".join(order[:-1]) + " and with " + order[-1]
    return _CLAUSE.group(1) + body + _CLAUSE.group(3)


def companion_clause(rows: Sequence[Mapping], e1_supported: bool) -> tuple[str, list[str]]:
    """The clause that follows the E1 sentence, and the names in it. E1 not supported: no clause, whatever the
    intervals are (section 2.4). E1 supported: the companions whose lower limit is not above 0; none: no clause."""
    if not e1_supported:
        return "", []
    by = {c.name: c.phrase for c in COMPANIONS}
    names = [by[r["name"]] for r in rows if not r["lower_above_zero"]]
    return clause_text(names), names


def companions(d: pd.DataFrame, sets: pd.DataFrame, core: Sequence[str], design: Mapping, *, e1_supported: bool,
               n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED) -> dict:
    """The three companion rows on the outcomes table `d`. `core`: the models that E1 used (`core_models` of the
    registered summary); `design`: extension.design() (developer of each model, the core models of the design);
    `e1_supported`: the registered verdict. Weights: extension.weights(core, developer), as E1."""
    if not isinstance(e1_supported, bool):
        raise Inconsistent("kết luận E1 phải là True hoặc False của phân tích đã đăng ký")
    core = list(core)
    rows = e1_rows(d, core)
    stray = sorted(set(rows["atom_id"]) - set(sets["atom_id"]))
    if stray:
        raise Inconsistent(f"{len(stray)} mẩu của E1 không có trong {SETS} (ví dụ {stray[:3]})")
    w = ax.weights(core, design["developer"])
    gl = guideline_map(sets)
    out = []
    for c in COMPANIONS:
        ids = set_ids(sets, c)
        r = rows[rows["atom_id"].isin(ids)]
        b = estimate(r, outcome(r), w, clusters=c.clusters, guideline=gl, n_boot=n_boot, seed=seed)
        out.append(_row(c, b, len(ids), e1_supported))
    text, names = companion_clause(out, e1_supported)
    n_design = len(design["core"])
    return {"label": LABEL, "e1_supported": e1_supported, "models": core, "n_models": len(core),
            "n_models_design": n_design, "size_table_label": SIZE_LABEL if len(core) < n_design else None,
            "weights": {m: float(v) for m, v in w.items()}, "interval": INTERVAL_RULE, "n_boot": int(n_boot),
            "seed": int(seed), "rows": out, "clause": text, "clause_names": names,
            # the clause says "included zero" of every companion whose lower limit is not above 0; a companion whose
            # whole interval lies below zero is named here, so that the wording can be checked by a reader
            "below_zero": [r["row"] for r in out if r["hi"] < 0],
            "row_note": "" if e1_supported else NOT_SUPPORTED}


# ------------------------------------------------------------------ ties to the registered results
def e1_verdict(summary: Mapping, registry: Mapping) -> dict:
    """The registered verdict on E1: `supported` of the E1 block of results/extension/summary.json, which must agree
    with the registry key ext.e1.supported written by the registered driver. Nothing here decides E1."""
    try:
        s = summary["confirmatory"]["E1"]["supported"]
    except (KeyError, TypeError):
        raise Inconsistent("summary.json không có kết luận E1 (confirmatory.E1.supported)") from None
    if not isinstance(s, bool):
        raise Inconsistent("confirmatory.E1.supported của summary.json không phải true/false")
    e = registry.get(E1_KEY)
    if not isinstance(e, Mapping) or e.get("source") != REGISTERED_DRIVER or e.get("value") not in ("yes", "no"):
        raise Inconsistent(f"registry chưa có {E1_KEY} do {REGISTERED_DRIVER} ghi: phân tích đã đăng ký phải chạy xong")
    if (e["value"] == "yes") != s:
        raise Inconsistent(f"{E1_KEY} = {e['value']!r} trong registry khác summary.json (supported = {s})")
    return {"supported": s, "key": E1_KEY, "registry_value": e["value"], "source": e["source"]}


def tie_to_e1(d: pd.DataFrame, core: Sequence[str], design: Mapping, e1: Mapping, *, n_boot: int = cf.N_BOOT,
              seed: int = cf.BOOT_SEED) -> dict:
    """The rows used here are the rows that E1 used: the registered call on them gives the estimate, the number of
    graded answers, of items and of clusters that summary.json holds for E1. An Inconsistent otherwise."""
    rows = e1_rows(d, list(core))
    b = ax.balanced(rows, outcome(rows), ax.weights(list(core), design["developer"]), n_boot=n_boot, seed=seed,
                    primary=PRIMARY)
    got = {"estimate": float(b["estimate"]), "n_rows": int(b["n_rows"]), "n_atoms": int(b["n_atoms"]),
           "n_clusters": int(b["n_clusters"])}
    try:
        want = {"estimate": float(e1["estimate"]), "n_rows": int(e1["n_rows"]), "n_atoms": int(e1["n_atoms"]),
                "n_clusters": int(e1["n_clusters"])}
    except (KeyError, TypeError, ValueError):
        raise Inconsistent("khối E1 của summary.json thiếu estimate, n_rows, n_atoms hoặc n_clusters") from None
    bad = [k for k in got if (abs(got[k] - want[k]) > 1e-9 if k == "estimate" else got[k] != want[k])]
    if bad:
        raise Inconsistent(f"outcomes.parquet không cho lại E1 của summary.json ở {bad}: bảng đã đổi sau khi phân tích "
                           "đã đăng ký chạy, hoặc danh sách mô hình khác")
    return {"reproduced": True, **got}


def h1_guideline_wrapper(conf: pd.DataFrame, guideline: Mapping[str, str], *, n_boot: int = cf.N_BOOT,
                         seed: int = cf.BOOT_SEED) -> dict:
    """H1 of the main study through the wrapper of companion 1. `conf`: the confirmatory frame
    (build_frame.confirmatory_frame). Rows: the registered H1 set (confirmatory._h1_set, imported, not copied);
    outcome: label 4 minus k x decoy match; every answer has the same weight (the pooled mean of H1), which
    extension.balanced gives when each model's weight is its number of rows. With the guidelines of the frame as
    `guideline` this equals confirmatory.h1_delta(cluster_by="guideline")."""
    models = sorted(set(conf["model"]))
    rows, _ = cf._h1_set(conf, models=models, language="vi", condition="A1")
    if rows.empty:
        raise CheckFailed("khung chính không có câu trả lời nào của tập H1 (A1, tiếng Việt)")
    y = (rows["label"] == 4).astype(float) - rows["k_foreign"].astype(float) * rows["decoy_match"].astype(float)
    w = {m: float(n) for m, n in rows["model"].value_counts().items()}
    b = estimate(rows, y, w, clusters="guideline", guideline=guideline, n_boot=n_boot, seed=seed)
    return {"delta": float(b["estimate"]), "ci_lo": float(b["lo"]), "ci_hi": float(b["hi"]), "method": b["method"],
            "n_clusters": int(b["n_clusters"]), "n_responses": int(b["n_rows"]), "n_atoms": int(b["n_atoms"]),
            "models": list(b["models"])}


def check_b10(wrapper: Mapping, registry: Mapping, tol: float = B10_TOL) -> dict:
    """The assertion of section 2.2: the wrapper reproduces the registry key h1.b10_delta and its interval
    (h1.b10_delta_ci) to `tol` on the main frame. Returns the block stored in the output; raises CheckFailed."""
    try:
        stored = {"delta": float(registry[B10_KEY]["value"]), "ci_lo": float(registry[B10_CI_KEY]["value"][0]),
                  "ci_hi": float(registry[B10_CI_KEY]["value"][1])}
    except (KeyError, TypeError, ValueError, IndexError):
        raise CheckFailed(f"registry không có {B10_KEY} và {B10_CI_KEY} đọc được") from None
    got = {k: float(wrapper[k]) for k in stored}
    diff = {k: abs(got[k] - stored[k]) for k in stored}
    if not all(math.isfinite(v) and v <= tol for v in diff.values()):
        raise CheckFailed(f"wrapper không cho lại {B10_KEY} trên khung chính trong sai số {tol}: wrapper {got}, "
                          f"registry {stored}; không bảng mở rộng nào được đọc")
    return {"keys": [B10_KEY, B10_CI_KEY], "stored": stored, "wrapper": got, "tolerance": tol,
            "n_clusters": int(wrapper["n_clusters"]), "n_responses": int(wrapper["n_responses"]),
            "n_atoms": int(wrapper["n_atoms"]), "models": list(wrapper["models"]), "reproduced": True,
            "note": CHECK_NOTE}


# ------------------------------------------------------------------ registry keys, table, statements
def key_names() -> list[str]:
    """Every registry key of this module, in the order in which the driver writes them."""
    out = []
    for c in COMPANIONS:
        out += [f"{PREFIX}.{c.name}.{k}" for k in ("est", "ci", "n", "n_items", "n_set", "n_clusters", "rule",
                                                   "reading")]
    return out + [f"{PREFIX}.errata.n_leaving", f"{PREFIX}.errata.n_staying", f"{PREFIX}.one_value.n_only_flagged",
                  f"{PREFIX}.clause", f"{PREFIX}.row_note"]


def keys(res: Mapping, set_counts: Mapping) -> rm.Keys:
    """The registry rows of a result of `companions` and of the counts of the sets file. No P value is written."""
    K = rm.Keys()
    for r in res["rows"]:
        b, n = f"{PREFIX}.{r['name']}", f"{NOTE}{r['row']}: "
        K.rate(f"{b}.est", r["estimate"], n + "Δ chặt, trung bình cân bằng theo nhà phát triển (A1, tiếng Việt)")
        K.ci(f"{b}.ci", r["lo"], r["hi"], n + f"khoảng 95%, quy tắc {r['interval_rule']}, cụm = {r['clusters']}")
        K.count(f"{b}.n", r["n_rows"], n + "số câu chấm được")
        K.count(f"{b}.n_items", r["n_items"], n + "số mẩu có câu chấm được")
        K.count(f"{b}.n_set", r["n_set"], n + f"số mẩu của tập ({SETS})")
        K.count(f"{b}.n_clusters", r["n_clusters"], n + f"số cụm ({r['clusters']})")
        K.text(f"{b}.rule", r["interval_rule"], n + "quy tắc khoảng của dòng")
        K.text(f"{b}.reading", r["reading"], n + "động từ cố định theo khoảng (mục 2.0)")
    src = f"{NOTE}đếm từ mẩu đóng băng ({SETS}): "
    K.count(f"{PREFIX}.errata.n_leaving", set_counts["n_leaving"], src + "mẩu H1 rời tập xung đột sau errata")
    K.count(f"{PREFIX}.errata.n_staying", set_counts["n_staying"], src + "mẩu H1 có errata nhưng vẫn là xung đột")
    K.count(f"{PREFIX}.one_value.n_only_flagged", set_counts["n_only_flagged"],
            src + "mẩu một giá trị nước ngoài mà giá trị đó trùng giá trị Bộ Y tế ở nơi khác")
    K.text(f"{PREFIX}.clause", res["clause"], NOTE + "mệnh đề đi sau câu E1 (rỗng khi không có)")
    K.text(f"{PREFIX}.row_note", res["row_note"], NOTE + "câu đi sau mỗi dòng đồng hành khi E1 không được ủng hộ (rỗng "
           "khi E1 được ủng hộ)")
    return K


# READING: the addendum fixes no columns for Table A6.19, part b; these are the printed fields of a row
TABLE_COLUMNS = ("Row", "Items", "Clusters", "Graded answers", "Δ", "{{design.ci_pct|en}} interval", "Interval rule",
                 "Reading", "Status", "Note")


def _ph(key: str, en: bool = True) -> str:
    return "{{" + key + ("|en" if en else "") + "}}"


def table() -> dict:
    """Table A6.19, part b, for a manuscript: one row per companion; every result is a registry placeholder."""
    rows = []
    for c in COMPANIONS:
        b = f"{PREFIX}.{c.name}"
        rows.append([c.row, _ph(f"{b}.n_items"), f"{_ph(f'{b}.n_clusters')} {CLUSTERS[c.clusters]}", _ph(f"{b}.n"),
                     _ph(f"{b}.est"), _ph(f"{b}.ci"), _ph(f"{b}.rule", False), _ph(f"{b}.reading", False), LABEL,
                     _ph(f"{PREFIX}.row_note", False)])
    return {"place": PLACE, "columns": list(TABLE_COLUMNS), "rows": rows, "under_the_table": UNADJUSTED,
            "after_the_e1_sentence": _ph(f"{PREFIX}.clause", False)}


def statements() -> dict:
    """The sentences of section 2.2 that print counts of the frozen atoms, with registry placeholders for the counts
    that this module writes; the fixed rule on what a companion can do."""
    ph = {"n_one_value": _ph(f"{PREFIX}.one_value.n_set"), "n_errata": _ph(f"{PREFIX}.errata.n_set"),
          "n_guidelines": _ph(f"{PREFIX}.guideline.n_clusters"), "n_leaving": _ph(f"{PREFIX}.errata.n_leaving"),
          "n_staying": _ph(f"{PREFIX}.errata.n_staying"), "n_only_flagged": _ph(f"{PREFIX}.one_value.n_only_flagged")}
    return {"estimands": ESTIMANDS.format(**ph), "errata": ERRATA_RULE.format(**ph), "handicap": HANDICAP.format(**ph),
            "qualify": QUALIFY}
