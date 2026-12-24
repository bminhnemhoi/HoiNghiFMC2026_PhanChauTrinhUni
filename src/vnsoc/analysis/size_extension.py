"""S2 part A of Addendum 7: the size of the E1 rule, simulated before grading, and the power lines of S1 and S3.

Plan: review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md, section "S2, Part A". Addendum draft (it governs):
review/method_upgrade_2026-12-23/addendum7_draft_stored.md, section 3. Driver: scripts/analysis/size_extension.py.
Written by an AI agent (Claude) on 24 December 2026; no person has checked this code.

No model answer is read. Inputs: the frozen structure (power_addendum4.structure_from_meta of the per-atom table of
build_frame.load_frozen), configs/extension.yaml through extension.design (the nine core models in the order of the
file, their developers, the level of E1), and three files computed from frozen atoms and audit files: the partition
file of S1 (strict_partition), the companion sets file of S2 part B (e1_companions) and the doubt strata file of S3
(conflict_doubt). Each is read with the reader of the module that writes it.

What is simulated (addendum, section 3, "Simulator, fixed" and "Code path, fixed"):
  df = power_addendum4.simulate_real(seed, struct, {"pi_foreign": f, "pi_decoy": 0.05}, models=..., gen_cluster=g)
  z  = numpy.random.default_rng([seed, 1]).random(len(df))   one number per row, drawn before any row is dropped
  the A1 Vietnamese rows of the line's items are kept
  extension lines   foreign_s = label 4 and z < u_i/k_i;  decoy_ks = k_i when decoy_match and the decoy of item i is
                    unflagged;  r = extension.balanced(rows, foreign_s - decoy_ks, extension.weights(core, developer),
                    n_boot, seed);  companion 1: on a copy in which conflict_family holds the guideline
                    E1: r["lo"] > 0 and r["p_one_sided"] <= 0.025 (the expression of extension.confirmatory), and
                    beside it r["lo"] > 0;  companions and clean part: r["lo"] > 0;  ambiguous part: r["hi"] < 0
  main-study lines  the relabelling of sensitivity_m2._strict_frame (a label 4 that is not strict becomes label 5; a
                    decoy match on an item with a flagged decoy becomes false), then h = confirmatory.h1_delta(rows,
                    n_boot, seed);  clean part: h["ci_lo"] > 0;  ambiguous part: h["ci_hi"] < 0;  stratum G0: the
                    registered labels without the relabelling, h["ci_lo"] > 0
The generator, the estimators and the intervals are the registered functions, imported and not copied. One answer has
one value; answers with several values and missing labels are not simulated.

Cells and seeds: thirty cells, numbered from 0 as in the first column of the table of section 3; replicate seed =
20261223 + 100000 x cell + replicate, also the bootstrap seed. Registered settings: 2,000 replicates per null cell,
500 per power cell, B = 10,000. Functions take the settings as a parameter (tests are fast); the driver uses the
registered settings for the table of the addendum.

Output: results/tables/size_extension.csv, one row per cell (COLUMNS). strict_partition and conflict_doubt read the
columns cell, replicates, count and true_delta. `addendum_markdown` prints the table of section 3 (19 rows, 10
columns) from it. Registry keys size.e1.* (`key_names`) are written by the gated command `keys` of the driver only.

Checks of the simulator, made on the replicates of the run before the table is written (addendum, "Tests of the
simulator, run before the table"): in every null cell the mean of the simulated estimates lies within 3 Monte Carlo
standard errors of its expectation (0 at a boundary; factor x 0.05 x sum of w_m rho_m under N1). A failed check stops
the run and no table is written (`failed_checks`).

READINGS (points the addendum leaves open; listed in review/addendum7_build_2026-12-24/size_extension.md):
  1. The effect passed to the generator is {"pi_foreign": f, "pi_decoy": 0.05} for every cell, the main-study lines
     included. The A1 rows are the same as with power_addendum4.MODEST or confirmatory.NULL_EFFECT (a test shows it).
  2. The checks of the simulator use the replicates of the run itself and stop the run on the 22 null cells; the 8
     power cells print the same comparison without a stop rule.
  3. For the E1 rule the sentence of a null cell follows the size (the registered decision), not the interval-only
     rate. The ambiguous lines and the power lines have no sentence.
  4. "Machine time" is the sum over the replicates of the seconds each took in its process.
  5. The CSV has one row per cell (30 rows) and more columns than the printed table, which is derived from it.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import time
from collections.abc import Iterable, Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pandas as pd

from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import conflict_doubt as cd
from vnsoc.analysis import e1_companions as ec
from vnsoc.analysis import extension as ax
from vnsoc.analysis import power_addendum4 as pa
from vnsoc.analysis import qc_summary as qs
from vnsoc.analysis import sensitivity_m2 as sm
from vnsoc.analysis import strict_partition as sp
from vnsoc.analysis.results_main import Keys, vnum

# ------------------------------------------------------------------ files
SIZE_TABLE = "results/tables/size_extension.csv"            # hashed (addendum, section 7)
PARTITION, SETS, STRATA = sp.PARTITION, ec.SETS, cd.STRATA_FILE
INPUTS = (PARTITION, SETS, STRATA)
REGISTERED_INPUTS = ("configs/extension.yaml", "src/vnsoc/analysis/extension.py")    # fixed by registered_inputs.yaml
# code that decides a replicate; its SHA-256 goes into the fingerprint of a run (driver)
SIMULATOR_CODE = ("src/vnsoc/analysis/size_extension.py", "src/vnsoc/analysis/power_addendum4.py",
                  "src/vnsoc/analysis/extension.py", "src/vnsoc/analysis/confirmatory.py",
                  "src/vnsoc/analysis/sensitivity_m2.py")
PREFIX = "size.e1"

# ------------------------------------------------------------------ settings (addendum, section 3, "Settings")
BASE_SEED = 20261223
SEED_STEP = 100000
N_BOOT = 10_000                                   # B; equal to confirmatory.N_BOOT (checked in `design`)
NOMINAL = 0.025                                   # the level of E1 (alpha_one_sided of configs/extension.yaml)
DECOY_RATE = pa.MODEST["pi_decoy"]                # 0.05 in every cell
N1_RATE = cf.NULL_EFFECT["pi_foreign"]            # N1: both rates 0.05
MODEST_FOREIGN = pa.MODEST["pi_foreign"]          # 0.10
PLANNING_E1 = 0.06                                # the lower planning value of Addendum 6, section 4
MCSE_LIMIT = 3.0                                  # "within 3 MCSE"
EXTENSION, MAIN = "extension", "main study"
N_MODELS = {EXTENSION: 9, MAIN: 3}
NUMBER_WORDS = {9: "nine", 3: "three"}
GENERATORS = ("family", "guideline")              # family before guideline
BOUNDARY, N1, POWER, POWER06 = "boundary", "n1", "power", "power06"
NULL_KINDS, POWER_KINDS = (BOUNDARY, N1), (POWER, POWER06)
DECISION, ABOVE, BELOW = "decision", "above", "below"
EVENTS = {EXTENSION: {DECISION: "lo > 0 and p_one_sided <= 0.025", ABOVE: "lo > 0", BELOW: "hi < 0"},
          MAIN: {ABOVE: "ci_lo > 0", BELOW: "ci_hi < 0"}}


class Settings(NamedTuple):
    n_boot: int
    null: int          # replicates per null cell
    power: int         # replicates per power cell


REGISTERED = Settings(N_BOOT, 2000, 500)
RUN_REGISTERED = "registered settings"
RUN_CHECK = "check of the code: not the table of Addendum 7"
RUNS = (RUN_REGISTERED, RUN_CHECK)

# ------------------------------------------------------------------ fixed text, copied from the addendum draft
# tests/test_size_extension.py checks that the draft holds each of these (line breaks normalised, nothing else)
TITLE = "Rate at which the rule declares an excess when [null]"
NULL_TEXT = {BOUNDARY: "the expected strict Δ on the rule's items is zero",
             N1: "answers are random at a rate of 0.05 per value"}
HEAD_BELOW = "Rate at which the interval lies below zero when answers are random at a rate of 0.05 per value"
HEAD_POWER = "Rate at which the lower limit is above zero when the true Δ is [value]"
SENT_INCLUDES = "not distinguishable from 0.025 with 2,000 replicates"
SENT_ABOVE = "the rule declared an excess too often when [null]"
SENT_BELOW = "conservative when [null]"
BESIDE_E1 = "This sentence is printed beside E1 only for the E1 rule at 0.06995."
INTERIOR = "interior null"
FILL = ("Each bracket is a rate with its exact binomial interval; for the E1 rule each cell holds the size and, "
        "beside it, the interval-only rate.")
NOTES = ("Which foreign value an answer states was drawn independently per answer.",
         "Answers with several values and missing labels were not simulated.",
         "Power lines were run with the family generator only.")
BELOW_TABLE = "B = {b}; machine time {time}; date of the run {date}; " + "; ".join(f'"{n}"' for n in NOTES)
BELOW_TABLE_OPEN = {"time": "[to be filled]", "date": "[date]"}
CLOSING = ("Thirty cells: {n_null} null cells with {r_null} replicates and {n_power} power cells with {r_power}, "
           "{total} replicates in all. In the lines for the ambiguous part, X is the count with the family "
           "generator.")
WHAT_IT_CAN_DO = ("A size above 0.025 qualifies a favourable E1. Under N1 the rule is conservative by construction; "
                  "the simulated power is printed. E1 itself is not changed.")
NOT_RUN = "not run"
HEADER = ("Cells (family; guideline)", "Rule", "Models", "Items", "Scenario", "Foreign parameter", "Decoy rate",
          "Replicates", "Generator clusters: family", "Generator clusters: guideline")
OPEN_FOREIGN = "[computed from the atoms; {x} by the verification of the plan]"       # cell 5, before the run
NOTE = ("Addendum 7 mục 3 (S2 phần A): mô phỏng trước khi chấm trên cấu trúc đóng băng, không đọc câu trả lời nào của "
        "mô hình; ")


class Line(NamedTuple):
    name: str            # segment of the registry keys
    label: str           # column "Rule" of the table of section 3
    study: str           # EXTENSION (nine core models, extension.balanced) | MAIN (three models, h1_delta)
    items: str           # column of the item table: the item set of the line
    clusters: str        # clusters of the interval: "family" | "guideline"
    strict: bool         # the strict rule is applied (False: stratum G0, registered labels)
    event: str           # DECISION | ABOVE | BELOW
    scenarios: tuple     # boundary before N1 before power


LINES = (
    Line("registered", "E1 as registered", EXTENSION, "h1", "family", True, DECISION, (BOUNDARY, N1, POWER, POWER06)),
    Line("c1", "Companion 1, guideline clusters", EXTENSION, "h1", "guideline", True, ABOVE, (BOUNDARY, N1, POWER)),
    Line("c2", "Companion 2, one foreign value", EXTENSION, "c2", "family", True, ABOVE, (BOUNDARY, N1, POWER)),
    Line("c3", "Companion 3, errata-corrected", EXTENSION, "c3", "family", True, ABOVE, (BOUNDARY, N1, POWER)),
    Line("clean", "Section 2.1, clean part", EXTENSION, "clean", "family", True, ABOVE, (BOUNDARY, POWER)),
    Line("ambiguous", "Section 2.1, ambiguous part, nine core models: interval below zero", EXTENSION, "ambiguous",
         "family", True, BELOW, (N1,)),
    Line("main_clean", "Section 4.1, clean part, three main models", MAIN, "clean", "family", True, ABOVE, (POWER,)),
    Line("main_ambiguous", "Section 4.1, ambiguous part, three main models: interval below zero", MAIN, "ambiguous",
         "family", True, BELOW, (N1,)),
    Line("g0", "Section 4.2, stratum G0, three main models", MAIN, "g0", "family", False, ABOVE, (POWER,)),
)
LINE = {x.name: x for x in LINES}


def _layout() -> tuple:
    """((line, kind, cell numbers), ...): rules in the order of LINES, boundary before N1 before power, family before
    guideline; a power scenario has the family cell only."""
    out, n = [], 0
    for line in LINES:
        for kind in line.scenarios:
            m = len(GENERATORS) if kind in NULL_KINDS else 1
            out.append((line, kind, tuple(range(n, n + m))))
            n += m
    return tuple(out)


LAYOUT = _layout()
N_CELLS = sum(len(c) for _, _, c in LAYOUT)

# What the addendum prints (section 3), from frozen atoms only: (items, foreign parameter, Δ) per row of the table.
# `design` is never tuned to these numbers; `stated_differences` compares and the driver refuses to run on a difference.
STATED = {
    ("registered", BOUNDARY): (242, "0.06995", None),
    ("registered", N1): (242, "0.05", "−0.0158"),
    ("registered", POWER): (242, "0.10", "0.0237"),
    ("registered", POWER06): (242, "0.14588", "0.06"),
    ("c1", BOUNDARY): (242, "0.06995", None),
    ("c1", N1): (242, "0.05", None),
    ("c1", POWER): (242, "0.10", "0.0237"),
    ("c2", BOUNDARY): (180, "0.06870", None),
    ("c2", N1): (180, "0.05", None),
    ("c2", POWER): (180, "0.10", "0.0233"),
    ("c3", BOUNDARY): (227, "0.06941", None),
    ("c3", N1): (227, "0.05", None),
    ("c3", POWER): (227, "0.10", "0.0246"),
    ("clean", BOUNDARY): (161, "0.05000", None),
    ("clean", POWER): (161, "0.10", "0.0545"),
    ("ambiguous", N1): (81, "0.05", "−0.0471"),
    ("main_clean", POWER): (161, "0.10", "0.0500"),
    ("main_ambiguous", N1): (81, "0.05", "−0.0432"),
    ("g0", POWER): (175, "0.10", "0.0500"),
}
STATED_MULTIPLIER = {EXTENSION: "1.09", MAIN: "1.00"}

COLUMNS = ("cell", "cells", "line", "rule", "study", "models", "n_models", "items", "scenario", "kind", "generator",
           "foreign_parameter", "decoy_rate", "replicates", "event", "count", "rate", "lo", "hi",
           "count_interval_only", "rate_interval_only", "lo_interval_only", "hi_interval_only", "multiplier",
           "expected_delta", "true_delta", "mean_estimate", "mcse", "mean_within_3_mcse", "heading", "sentence",
           "beside_e1", "interval_methods", "n_boot", "base_seed", "machine_seconds", "first_finished",
           "last_finished", "run", "fingerprint")
_INT = ("cell", "n_models", "items", "replicates", "count", "count_interval_only", "n_boot", "base_seed")
_FLOAT = ("foreign_parameter", "decoy_rate", "rate", "lo", "hi", "rate_interval_only", "lo_interval_only",
          "hi_interval_only", "multiplier", "expected_delta", "true_delta", "mean_estimate", "mcse",
          "machine_seconds")
_OPTIONAL = ("count_interval_only", "rate_interval_only", "lo_interval_only", "hi_interval_only", "true_delta",
             "sentence")


class Stopped(RuntimeError):
    """The command stops and writes no table: an input does not fit, a check of the simulator failed, or a table is
    not what the addendum fixes."""


# ------------------------------------------------------------------ items and expectations
def item_table(partition: pd.DataFrame, sets: pd.DataFrame, strata: Sequence[Mapping]) -> pd.DataFrame:
    """One row per item of the H1 set (index atom_id), from the three input files as their readers return them
    (strict_partition.read_partition, e1_companions.read_sets, conflict_doubt.read_strata):
      k          conflicting foreign values;  u  those of them that are unflagged;  decoy_ok  the decoy is unflagged
      family, guideline
      h1, c2, c3, clean, ambiguous, g0   membership of the item sets of the lines
    The three files must hold the same items with the same counts."""
    p = sp.check_table(partition)
    s = ec.validate_sets(sets)
    ids = [str(x) for x in p["atom_id"]]
    if [str(x) for x in s["atom_id"]] != ids:
        raise Stopped("tệp tập đồng hành và tệp phân hoạch không chứa cùng các mẩu theo cùng thứ tự")
    for a, b in (("k_foreign", "k_foreign"), ("n_foreign_flagged", "n_foreign_flagged"), ("guideline", "guideline"),
                 ("conflict_family", "conflict_family")):
        if [str(x) for x in p[a]] != [str(x) for x in s[b]]:
            raise Stopped(f"tệp tập đồng hành và tệp phân hoạch khác nhau ở cột {a}")
    st = {str(r["atom_id"]): str(r["stratum"]) for r in strata}
    if len(st) != len(strata) or set(st) != set(ids) or not set(st.values()) <= set(cd.STRATA):
        raise Stopped("tệp tầng nghi ngờ không chứa đúng các mẩu của tệp phân hoạch, mỗi mẩu một dòng")
    k = p["k_foreign"].to_numpy(int)
    part = [str(x) for x in p["part"]]
    return pd.DataFrame({
        "k": k, "u": k - p["n_foreign_flagged"].to_numpy(int), "decoy_ok": ~p["decoy_flagged"].to_numpy(bool),
        "family": [str(x) for x in p["conflict_family"]], "guideline": [str(x) for x in p["guideline"]],
        "h1": True, "c2": s[ec.COMPANIONS[1].column].astype(int).eq(1).to_numpy(bool),
        "c3": s[ec.COMPANIONS[2].column].astype(int).eq(1).to_numpy(bool),
        "clean": [x == sp.CLEAN for x in part], "ambiguous": [x == sp.AMBIGUOUS for x in part],
        "g0": [st[a] == cd.STRATA[0] for a in ids]}, index=pd.Index(ids, name="atom_id"))


def check_structure(items: pd.DataFrame, struct: pd.DataFrame) -> None:
    """The items of the three files are the H1 items of the frozen structure (conflict items with a decoy), with the
    same k, conflict family and guideline. Raises Stopped."""
    h1 = struct[struct["is_conf"].astype(bool) & struct["has_decoy"].astype(bool)].set_index("atom_id")
    if set(h1.index) != set(items.index) or h1.index.duplicated().any():
        raise Stopped(f"các mẩu của tệp phân hoạch ({len(items)}) không phải tập H1 của cấu trúc đóng băng ({len(h1)})")
    h = h1.reindex(items.index)
    for col, own in (("k", "k"), ("family", "family"), ("guideline", "guideline")):
        if [str(x) for x in h[col]] != [str(x) for x in items[own]]:
            raise Stopped(f"tệp phân hoạch và cấu trúc đóng băng khác nhau ở {own}")


def raw_delta(t: pd.DataFrame, foreign: float, decoy: float = DECOY_RATE, strict: bool = True) -> float:
    """Expected Δ of the items `t` for a model with multiplier 1. The generator gives label 4 with probability
    foreign + (k_i - 1) x decoy and a decoy match with probability decoy. Strict: a label 4 counts with probability
    u_i/k_i and the decoy match (weight k_i) only when the decoy is unflagged. Not strict: label 4 minus k_i x decoy
    match, that is foreign - decoy."""
    k = t["k"].to_numpy(float)
    share = t["u"].to_numpy(float) / k if strict else np.ones(len(t))
    ok = t["decoy_ok"].to_numpy(float) if strict else np.ones(len(t))
    return float(((foreign + (k - 1.0) * decoy) * share - k * decoy * ok).mean())


def foreign_at(t: pd.DataFrame, target: float = 0.0, decoy: float = DECOY_RATE, multiplier: float = 1.0) -> float:
    """The foreign parameter at which multiplier x raw_delta(strict) equals `target` (target 0: the boundary of the
    rule on these items). The expectation is linear in the parameter."""
    slope = float((t["u"].to_numpy(float) / t["k"].to_numpy(float)).mean())
    if not slope > 0:
        raise Stopped("mọi giá trị nước ngoài của tập mẩu đều bị gắn cờ: không có tham số biên")
    return float((target / multiplier - raw_delta(t, 0.0, decoy)) / slope)


def multipliers(models: Sequence[str]) -> np.ndarray:
    """The model multipliers of the generator, in the order in which the models are passed
    (power_addendum4.simulate_real: linspace(1 - model_spread, 1 + model_spread, M))."""
    s, m = float(cf.DEFAULT_EFFECT["model_spread"]), len(models)
    return np.linspace(1 - s, 1 + s, m) if m > 1 else np.ones(1)


def multiplier(models: Sequence[str], weights: Mapping[str, float] | None = None) -> float:
    """Sum of w_m rho_m. `weights`: the developer-balanced weights of extension.weights; None: every model the same
    weight (the pooled mean of confirmatory.h1_delta when every model answers every item)."""
    rho = multipliers(models)
    w = np.ones(len(models)) if weights is None else np.array([float(weights[m]) for m in models])
    return float((w * rho).sum() / w.sum())


# ------------------------------------------------------------------ the thirty cells
class Row(NamedTuple):
    """One row of the table of section 3."""
    line: Line
    kind: str            # BOUNDARY | N1 | POWER | POWER06
    cells: tuple         # cell numbers: (family, guideline) for a null row, (family,) for a power row
    models: tuple        # in the order in which they are passed to the generator
    n_items: int
    foreign: float       # the foreign parameter, unrounded
    decoy: float
    multiplier: float    # sum of w_m rho_m
    expected: float      # expected Δ of the line: 0 at a boundary; the true Δ of a power row


class Cell(NamedTuple):
    index: int
    row: Row
    generator: str


class Design(NamedTuple):
    items: pd.DataFrame
    rows: tuple
    cells: tuple
    core: tuple
    developer: dict      # {model: developer} of extension.design
    weights: dict        # developer-balanced weights of the core models (extension.weights)
    alpha: float


def design(partition: pd.DataFrame, sets: pd.DataFrame, strata: Sequence[Mapping], D: Mapping,
           main_models: Sequence[str] = pa.MODELS_M3) -> Design:
    """The thirty cells from the three input files and extension.design(). Every boundary and the parameter of the
    cell at a true strict E1 of 0.06 are computed here and used unrounded."""
    items = item_table(partition, sets, strata)
    core = tuple(D["core"])
    models = {EXTENSION: core, MAIN: tuple(main_models)}
    for study, m in models.items():
        if len(m) != N_MODELS[study] or len(set(m)) != len(m):
            raise Stopped(f"bảng của mục 3 cố định cho {N_MODELS[study]} mô hình ({study}); nhận được {len(m)}")
    if not math.isclose(float(D["alpha"]), NOMINAL, rel_tol=0, abs_tol=1e-12) or N_BOOT != cf.N_BOOT:
        raise Stopped("mức của E1 hoặc số lần lấy mẫu lại khác giá trị đã đăng ký (0.025; 10.000)")
    weights = ax.weights(core, D["developer"])
    mult = {EXTENSION: multiplier(core, weights), MAIN: multiplier(models[MAIN])}
    rows, cells = [], []
    for line, kind, idx in LAYOUT:
        t = items[items[line.items].astype(bool)]
        if t.empty:
            raise Stopped(f"tập mẩu của dòng {line.label!r} rỗng")
        m = mult[line.study]
        if kind == BOUNDARY:
            f = foreign_at(t, 0.0, DECOY_RATE, m)
        elif kind == POWER06:
            f = foreign_at(t, PLANNING_E1, DECOY_RATE, m)
        else:
            f = N1_RATE if kind == N1 else MODEST_FOREIGN
        expected = float(m * raw_delta(t, f, DECOY_RATE, strict=line.strict))
        if kind in (BOUNDARY, POWER06):          # by construction: 0 at the boundary, the planning value at 0.06
            target = 0.0 if kind == BOUNDARY else PLANNING_E1
            if not math.isclose(expected, target, rel_tol=0, abs_tol=1e-12):
                raise Stopped(f"dòng {line.label!r}, {kind}: Δ kỳ vọng {expected!r} khác đích {target}")
            expected = target
        row = Row(line, kind, idx, models[line.study], int(len(t)), float(f), float(DECOY_RATE), float(m), expected)
        rows.append(row)
        cells += [Cell(i, row, g) for i, g in zip(idx, GENERATORS)]
    return Design(items, tuple(rows), tuple(cells), core, {m: str(D["developer"][m]) for m in core}, dict(weights),
                  float(D["alpha"]))


def fmt_delta(x: float, nd: int = 4) -> str:
    """A Δ as the addendum prints it: `nd` decimals, the minus sign '−'."""
    s = f"{float(x):.{nd}f}"
    if s.startswith("-"):
        s = s[1:] if float(s) == 0 else "−" + s[1:]
    return s


def stated_view(d: Design) -> dict:
    """What `d` gives, in the form of STATED: {(line, kind): (items, foreign parameter, Δ)} as the addendum prints
    them (a boundary and the 0.06 cell with five decimals; a Δ with four; the planning value with two)."""
    out = {}
    for r in d.rows:
        delta = None if r.kind == BOUNDARY else fmt_delta(r.expected, 2 if r.kind == POWER06 else 4)
        out[(r.line.name, r.kind)] = (r.n_items, foreign_text(r.kind, r.foreign), delta)
    return out


def stated_differences(d: Design, stated: Mapping | None = None) -> list[str]:
    """One line per number of the addendum (STATED, STATED_MULTIPLIER) that `d` does not give. A Δ that the addendum
    does not print (None) is not compared."""
    stated = STATED if stated is None else stated
    got, out = stated_view(d), []
    for key in sorted(set(stated) | set(got), key=str):
        if key not in got or key not in stated:
            out.append(f"{key}: chỉ có ở {'Addendum 7' if key in stated else 'mã'}")
            continue
        for name, a, b in zip(("items", "foreign parameter", "Δ"), got[key], stated[key]):
            if b is not None and a != b:
                out.append(f"{key[0]}, {key[1]}, {name}: tính được {a}, Addendum 7 in {b}")
    if stated is STATED:
        for study, text in STATED_MULTIPLIER.items():
            m = next(r.multiplier for r in d.rows if r.line.study == study)
            if f"{m:.2f}" != text:
                out.append(f"hệ số mô hình ({study}): tính được {m:.4f}, Addendum 7 in {text}")
    return out


# ------------------------------------------------------------------ one replicate
def effect(foreign: float, decoy: float = DECOY_RATE) -> dict:
    return {"pi_foreign": float(foreign), "pi_decoy": float(decoy)}


def seed_of(cell: int, rep: int) -> int:
    """Replicate seed = 20261223 + 100000 x cell index + replicate number; also the bootstrap seed."""
    if not (0 <= int(cell) < N_CELLS and 0 <= int(rep) < SEED_STEP):
        raise ValueError(f"ô {cell} hoặc lần lặp {rep} ngoài khoảng")
    return BASE_SEED + SEED_STEP * int(cell) + int(rep)


def replicates_of(kind: str, settings: Settings) -> int:
    return int(settings.null if kind in NULL_KINDS else settings.power)


def jobs(d: Design, settings: Settings = REGISTERED) -> list[tuple[int, int]]:
    """(cell, replicate) of every replicate, cell by cell."""
    return [(c.index, r) for c in d.cells for r in range(replicates_of(c.row.kind, settings))]


def context(struct: pd.DataFrame, d: Design) -> dict:
    """What a worker process needs to run any replicate: the frozen structure, u_i/k_i and the decoy flag per item,
    the developers and the level of E1, and the cells. Plain objects only (it is pickled once per worker)."""
    check_structure(d.items, struct)
    t = d.items
    cells = {}
    for c in d.cells:
        r = c.row
        cells[c.index] = {"index": c.index, "line": r.line.name, "study": r.line.study, "models": tuple(r.models),
                          "generator": c.generator, "foreign": r.foreign, "decoy": r.decoy,
                          "items": frozenset(t.index[t[r.line.items].astype(bool)]), "clusters": r.line.clusters,
                          "strict": r.line.strict, "event": r.line.event}
    return {"struct": struct.reset_index(drop=True),
            "ratio": {a: float(u) / float(k) for a, u, k in zip(t.index, t["u"], t["k"])},
            "decoy_ok": {a: bool(x) for a, x in zip(t.index, t["decoy_ok"])},
            "developer": dict(d.developer), "alpha": float(d.alpha), "cells": cells}


def simulate_cell(ctx: Mapping, cell: Mapping, seed: int) -> tuple[pd.DataFrame, np.ndarray]:
    """One simulated study of the cell: the A1 Vietnamese rows of the line's items and their strict draws. The full
    structure is simulated and one number per row is drawn, in row order, before any row is dropped."""
    df = pa.simulate_real(seed, ctx["struct"], effect(cell["foreign"], cell["decoy"]), models=cell["models"],
                          gen_cluster=cell["generator"])
    z = np.random.default_rng([seed, 1]).random(len(df))
    keep = (df["condition"].eq("A1") & df["language"].eq("vi") & df["atom_id"].isin(cell["items"])).to_numpy(bool)
    return df[keep], z[keep]


def strict_flags(ctx: Mapping, rows: pd.DataFrame, z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Per row: (the stated foreign value is an unflagged one: z < u_i/k_i; the decoy of the item is unflagged)."""
    ratio = rows["atom_id"].map(ctx["ratio"]).to_numpy(float)
    ok = rows["atom_id"].map(ctx["decoy_ok"]).to_numpy(bool)
    return np.asarray(z, dtype=float) < ratio, ok


def extension_outcome(ctx: Mapping, rows: pd.DataFrame, z: np.ndarray) -> np.ndarray:
    """foreign_s - decoy_ks per row, from the outcome columns (extension.outcomes is not called)."""
    strict, ok = strict_flags(ctx, rows, z)
    foreign_s = (rows["label"].to_numpy() == 4) & strict
    decoy_ks = rows["k_foreign"].to_numpy(float) * (rows["decoy_match"].to_numpy(bool) & ok)
    return foreign_s.astype(float) - decoy_ks


def main_frame(ctx: Mapping, cell: Mapping, rows: pd.DataFrame, z: np.ndarray) -> pd.DataFrame:
    """The frame that confirmatory.h1_delta gets for a main-study line: the relabelling of
    sensitivity_m2._strict_frame; for stratum G0 the registered labels unchanged."""
    if not cell["strict"]:
        return rows
    strict, ok = strict_flags(ctx, rows, z)
    alt, _, _ = sm._strict_frame(rows, pd.Series(strict, index=rows.index), pd.Series(ok, index=rows.index))
    return alt


def e1_decision(lo: float, p_one_sided: float, alpha: float = NOMINAL) -> bool:
    """The registered decision on E1 (extension.confirmatory: e1["lo"] > 0 and e1["p_one_sided"] <= D["alpha"])."""
    return bool(lo > 0 and p_one_sided <= alpha)


def fired(event: str, lo: float, hi: float, p_one_sided: float, alpha: float = NOMINAL) -> bool:
    if event == DECISION:
        return e1_decision(lo, p_one_sided, alpha)
    if event == ABOVE:
        return bool(lo > 0)
    if event == BELOW:
        return bool(hi < 0)
    raise ValueError(f"sự kiện lạ: {event}")


def evaluate(ctx: Mapping, cell: Mapping, rows: pd.DataFrame, z: np.ndarray, *, n_boot: int, seed: int) -> dict:
    """The registered estimator of the line on one simulated study."""
    if cell["study"] == EXTENSION:
        y = extension_outcome(ctx, rows, z)
        d = rows.assign(conflict_family=rows["guideline"]) if cell["clusters"] == "guideline" else rows
        r = ax.balanced(d, y, ax.weights(cell["models"], ctx["developer"]), n_boot=n_boot, seed=seed)
        est, lo, hi, p, n = r["estimate"], r["lo"], r["hi"], r["p_one_sided"], r["n_rows"]
    else:
        r = cf.h1_delta(main_frame(ctx, cell, rows, z), n_boot=n_boot, seed=seed)
        est, lo, hi, p, n = r["delta"], r["ci_lo"], r["ci_hi"], r["p_one_sided"], r["n_responses"]
    return {"estimate": float(est), "lo": float(lo), "hi": float(hi), "p_one_sided": float(p),
            "fired": fired(cell["event"], lo, hi, p, ctx["alpha"]), "above": bool(lo > 0), "below": bool(hi < 0),
            "method": str(r["method"]), "n_clusters": int(r["n_clusters"]), "n_rows": int(n)}


_CTX: dict | None = None


def init_worker(ctx: Mapping) -> None:
    """Initializer of a worker process: keeps the context, so that it is pickled once and not with every job."""
    global _CTX
    _CTX = dict(ctx)


def work(job: tuple) -> dict:
    """Worker: (cell, replicate, n_boot) -> `replicate` with the context of `init_worker`."""
    if _CTX is None:
        raise RuntimeError("init_worker chưa chạy trong tiến trình này")
    cell, rep, n_boot = job
    return replicate(_CTX, cell, rep, n_boot)


def replicate(ctx: Mapping, index: int, rep: int, n_boot: int) -> dict:
    """Replicate `rep` of cell `index`: simulate, apply the strict draw, run the registered estimator."""
    t0 = time.perf_counter()
    cell = ctx["cells"][int(index)]
    seed = seed_of(index, rep)
    rows, z = simulate_cell(ctx, cell, seed)
    out = {"cell": int(index), "rep": int(rep), "seed": seed, "n_boot": int(n_boot),
           **evaluate(ctx, cell, rows, z, n_boot=n_boot, seed=seed)}
    out["seconds"] = round(time.perf_counter() - t0, 4)
    out["finished"] = datetime.now().astimezone().isoformat(timespec="seconds")
    return out


# ------------------------------------------------------------------ texts of the table of section 3
def cells_text(cells: Sequence[int]) -> str:
    return "; ".join(str(int(i)) for i in cells)


def foreign_text(kind: str, foreign: float) -> str:
    """A boundary and the parameter of the 0.06 cell are printed with five decimals; 0.05 and 0.10 with two."""
    return f"{float(foreign):.5f}" if kind in (BOUNDARY, POWER06) else f"{float(foreign):.2f}"


def scenario_text(line: Line, kind: str, foreign: float, expected: float | None) -> str:
    """Column "Scenario" of the table of section 3."""
    if kind == BOUNDARY:
        same = math.isclose(float(foreign), N1_RATE, rel_tol=0, abs_tol=1e-9)
        return "boundary" + (" (equal to N1)" if same else "")
    if kind == N1:
        return f"N1 (expected strict Δ {fmt_delta(expected)})" if line.event == BELOW else f"N1, {INTERIOR}"
    if kind == POWER:
        return f"power, modest effect (true {'strict ' if line.strict else ''}Δ {fmt_delta(expected)})"
    return f"power, true strict E1 of {PLANNING_E1:.2f}"


def heading(line: Line, kind: str, expected: float) -> str:
    """What the rate of a cell is, in the fixed words of the addendum."""
    if kind in POWER_KINDS:
        return HEAD_POWER.replace("[value]", fmt_delta(expected))
    if line.event == BELOW:
        return HEAD_BELOW
    return TITLE.replace("[null]", NULL_TEXT[kind])


def verdict(lo: float, hi: float, nominal: float = NOMINAL) -> str:
    """Where the exact binomial interval of a rate lies against the level: 'above', 'below' or 'includes'."""
    return "above" if lo > nominal else "below" if hi < nominal else "includes"


def sentence(v: str, kind: str) -> str:
    """The fixed sentence of a null cell of a rule that declares an excess."""
    if v == "includes":
        return SENT_INCLUDES
    return {"above": SENT_ABOVE, "below": SENT_BELOW}[v].replace("[null]", NULL_TEXT[kind])


def rate_text(count: int, n: int) -> str:
    """A rate with its exact binomial interval (qc_summary.cp), as the table prints it."""
    lo, hi = qs.cp(int(count), int(n))
    return f"{count / n:.3f} ({lo:.3f} to {hi:.3f})"


def result_text(r: Mapping) -> str:
    """The cell of a generator column: size and interval-only rate for the E1 rule; rate and count for an ambiguous
    line; the rate otherwise."""
    line = LINE[r["line"]]
    main = rate_text(r["count"], r["replicates"])
    if line.event == DECISION:
        return f"{main}; {rate_text(r['count_interval_only'], r['replicates'])}"
    if line.event == BELOW:
        return f"{main}; {r['count']:,} of {r['replicates']:,}"
    return main


def open_text(line: Line, kind: str, generator: str, n: int) -> str:
    """The same cell before the run: the bracket of the addendum draft."""
    if line.event == DECISION:
        return "[size; interval-only rate]" if kind in NULL_KINDS else "[power; interval-only rate]"
    if line.event == BELOW:
        return f"[rate; {'X' if generator == GENERATORS[0] else 'count'} of {n:,}]"
    return "[rate]"


# ------------------------------------------------------------------ replicates -> the table
def _stamps(stamps: Iterable[str]) -> tuple[str, str]:
    t = sorted(datetime.fromisoformat(s) for s in stamps)
    return t[0].isoformat(timespec="seconds"), t[-1].isoformat(timespec="seconds")


def summarise(d: Design, reps: Iterable[Mapping], settings: Settings = REGISTERED, *,
              fingerprint: str = "") -> list[dict]:
    """One row per cell (COLUMNS) from the replicates (`replicate`). Every cell must hold exactly its replicates
    0..n-1 with the seeds of `seed_of` and the number of resamples of `settings`. The fixed sentences are written
    for the registered settings only: they name 2,000 replicates."""
    registered = tuple(settings) == tuple(REGISTERED)
    by: dict[int, dict[int, Mapping]] = {}
    for r in reps:
        by.setdefault(int(r["cell"]), {})[int(r["rep"])] = r
    out, stamps = [], []
    for c in d.cells:
        row, line = c.row, c.row.line
        n = replicates_of(row.kind, settings)
        got = by.get(c.index, {})
        if sorted(got) != list(range(n)):
            raise Stopped(f"ô {c.index}: cần đúng {n} lần lặp (0..{n - 1}), có {len(got)}")
        rs = [got[i] for i in range(n)]
        if any(int(r["seed"]) != seed_of(c.index, i) or int(r["n_boot"]) != int(settings.n_boot)
               for i, r in enumerate(rs)):
            raise Stopped(f"ô {c.index}: hạt giống hoặc số lần lấy mẫu lại của một lần lặp không đúng thiết lập")
        est = np.array([float(r["estimate"]) for r in rs], dtype=float)
        if n < 2 or not np.isfinite(est).all():
            raise Stopped(f"ô {c.index}: cần ít nhất hai lần lặp và mọi ước lượng hữu hạn")
        count = int(sum(bool(r["fired"]) for r in rs))
        lo, hi = qs.cp(count, n)
        mean, mcse = float(est.mean()), float(est.std(ddof=1) / math.sqrt(n))
        x = {"cell": c.index, "cells": cells_text(row.cells), "line": line.name, "rule": line.label,
             "study": line.study, "models": NUMBER_WORDS[len(row.models)], "n_models": len(row.models),
             "items": row.n_items, "scenario": scenario_text(line, row.kind, row.foreign, row.expected),
             "kind": row.kind, "generator": c.generator, "foreign_parameter": row.foreign, "decoy_rate": row.decoy,
             "replicates": n, "event": EVENTS[line.study][line.event], "count": count, "rate": count / n, "lo": lo,
             "hi": hi, "count_interval_only": None, "rate_interval_only": None, "lo_interval_only": None,
             "hi_interval_only": None}
        if line.event == DECISION:
            k = int(sum(bool(r["above"]) for r in rs))
            lo2, hi2 = qs.cp(k, n)
            x |= {"count_interval_only": k, "rate_interval_only": k / n, "lo_interval_only": lo2,
                  "hi_interval_only": hi2}
        x |= {"multiplier": row.multiplier, "expected_delta": row.expected,
              "true_delta": row.expected if row.kind in POWER_KINDS else None, "mean_estimate": mean, "mcse": mcse,
              "mean_within_3_mcse": bool(abs(mean - row.expected) <= MCSE_LIMIT * mcse),
              "heading": heading(line, row.kind, row.expected), "sentence": None, "beside_e1": False}
        if registered and row.kind in NULL_KINDS and line.event != BELOW:
            v = verdict(lo, hi)
            x["sentence"] = sentence(v, row.kind)
            x["beside_e1"] = bool(line.event == DECISION and row.kind == BOUNDARY and v == "above")
        methods: dict[str, int] = {}
        for r in rs:
            methods[str(r["method"])] = methods.get(str(r["method"]), 0) + 1
        x |= {"interval_methods": "; ".join(f"{m}={k}" for m, k in sorted(methods.items())),
              "n_boot": int(settings.n_boot), "base_seed": BASE_SEED,
              "machine_seconds": round(sum(float(r["seconds"]) for r in rs), 3)}
        stamps += [str(r["finished"]) for r in rs]
        out.append(x)
    first, last = _stamps(stamps)
    for x in out:
        x |= {"first_finished": first, "last_finished": last, "run": RUN_REGISTERED if registered else RUN_CHECK,
              "fingerprint": str(fingerprint)}
    return check_rows([{c: x[c] for c in COLUMNS} for x in out])


def failed_checks(rows: Sequence[Mapping]) -> list[dict]:
    """The null cells in which the mean of the simulated estimates is not within 3 Monte Carlo standard errors of
    its expectation. Any such cell stops the run: no table is written."""
    return [dict(r) for r in rows if r["kind"] in NULL_KINDS and not r["mean_within_3_mcse"]]


def _close(a, b) -> bool:
    return a is not None and b is not None and math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-12)


def _rate_ok(r: Mapping, count: str, rate: str, lo: str, hi: str) -> bool:
    k, n = r[count], r["replicates"]
    if isinstance(k, bool) or not isinstance(k, int) or not 0 <= k <= n:
        return False
    a, b = qs.cp(k, n)
    return _close(r[rate], k / n) and _close(r[lo], a) and _close(r[hi], b)


def check_rows(rows: Sequence[Mapping], *, registered: bool = False) -> list[dict]:
    """The table is the thirty cells of the layout, in order, each consistent in itself: the fixed columns of its
    line, a count within its replicates, the rate and the exact interval of that count, the scenario text and the
    heading that follow from its numbers, the sentence that follows from its interval. A table says "registered
    settings" exactly when it has B = 10,000, 2,000 replicates per null cell and 500 per power cell.
    registered=True (the command `keys`): the table must be the one with the registered settings, and the checks of
    the simulator must have passed. Raises Stopped."""
    rows = [dict(r) for r in rows]
    if len(rows) != N_CELLS or any(tuple(r) != COLUMNS for r in rows):
        raise Stopped(f"{SIZE_TABLE}: cần đúng {N_CELLS} dòng với các cột {list(COLUMNS)}")
    common = {(r["run"], r["n_boot"], r["base_seed"], r["fingerprint"], r["first_finished"], r["last_finished"])
              for r in rows}
    if len(common) != 1 or rows[0]["run"] not in RUNS or rows[0]["base_seed"] != BASE_SEED:
        raise Stopped(f"{SIZE_TABLE}: các cột chung của lần chạy (run, n_boot, base_seed, ...) không đồng nhất")
    is_registered = rows[0]["run"] == RUN_REGISTERED
    reps: dict[bool, set] = {True: set(), False: set()}
    for line, kind, cells in LAYOUT:
        for i, g in zip(cells, GENERATORS):
            r = rows[i]
            want = {"cell": i, "cells": cells_text(cells), "line": line.name, "rule": line.label,
                    "study": line.study, "models": NUMBER_WORDS[N_MODELS[line.study]],
                    "n_models": N_MODELS[line.study], "kind": kind, "generator": g,
                    "event": EVENTS[line.study][line.event]}
            bad = [k for k, v in want.items() if r[k] != v]
            n = r["replicates"]
            if bad or isinstance(n, bool) or not isinstance(n, int) or n < 2:
                raise Stopped(f"{SIZE_TABLE}, ô {i}: sai ở {bad or ['replicates']}")
            reps[kind in NULL_KINDS].add(n)
            ok = _rate_ok(r, "count", "rate", "lo", "hi")
            extra = ("count_interval_only", "rate_interval_only", "lo_interval_only", "hi_interval_only")
            if line.event == DECISION:
                ok = ok and _rate_ok(r, *extra) and r["count_interval_only"] >= r["count"]
            else:
                ok = ok and all(r[c] is None for c in extra)
            ok = ok and (r["true_delta"] is None) == (kind in NULL_KINDS)
            ok = ok and (kind in NULL_KINDS or _close(r["true_delta"], r["expected_delta"]))
            ok = ok and r["scenario"] == scenario_text(line, kind, r["foreign_parameter"], r["expected_delta"])
            ok = ok and r["heading"] == heading(line, kind, r["expected_delta"])
            ok = ok and isinstance(r["mean_within_3_mcse"], bool) and isinstance(r["beside_e1"], bool)
            ok = ok and r["mean_within_3_mcse"] == bool(
                abs(r["mean_estimate"] - r["expected_delta"]) <= MCSE_LIMIT * r["mcse"])
            if is_registered and kind in NULL_KINDS and line.event != BELOW:
                v = verdict(r["lo"], r["hi"])
                ok = ok and r["sentence"] == sentence(v, kind)
                ok = ok and r["beside_e1"] == (line.event == DECISION and kind == BOUNDARY and v == "above")
            else:
                ok = ok and r["sentence"] is None and r["beside_e1"] is False
            if not ok:
                raise Stopped(f"{SIZE_TABLE}, ô {i}: các cột không khớp nhau (số đếm, tỉ lệ, khoảng, câu hoặc nhãn)")
        a = rows[cells[0]]
        for i in cells[1:]:
            if any(not (_close(a[c], rows[i][c]) if c in _FLOAT else a[c] == rows[i][c])
                   for c in ("items", "foreign_parameter", "decoy_rate", "multiplier", "expected_delta",
                             "replicates", "scenario")):
                raise Stopped(f"{SIZE_TABLE}: hai ô {cells} của cùng một dòng có cột cố định khác nhau")
    if len(reps[True]) != 1 or len(reps[False]) != 1:
        raise Stopped(f"{SIZE_TABLE}: số lần lặp không đồng nhất giữa các ô cùng loại")
    used = Settings(int(rows[0]["n_boot"]), next(iter(reps[True])), next(iter(reps[False])))
    if is_registered != (tuple(used) == tuple(REGISTERED)):
        raise Stopped(f"{SIZE_TABLE}: nhãn lần chạy {rows[0]['run']!r} không khớp thiết lập {tuple(used)}")
    if registered:
        if not is_registered:
            raise Stopped(f"{SIZE_TABLE}: đây là bản kiểm tra mã ({RUN_CHECK}), không phải bảng của Addendum 7")
        bad = failed_checks(rows)
        if bad:
            raise Stopped(f"{SIZE_TABLE}: kiểm tra bộ mô phỏng không đạt ở ô {[r['cell'] for r in bad]}")
    return rows


def settings_of(rows: Sequence[Mapping]) -> Settings:
    null = next(r["replicates"] for r in rows if r["kind"] in NULL_KINDS)
    power = next(r["replicates"] for r in rows if r["kind"] in POWER_KINDS)
    return Settings(int(rows[0]["n_boot"]), int(null), int(power))


def differs_from_design(rows: Sequence[Mapping], d: Design) -> list[str]:
    """One line per fixed number of the table that the design computed from the input files does not give."""
    out = []
    for c in d.cells:
        r, row = rows[c.index], c.row
        for name, a, b in (("items", r["items"], row.n_items), ("foreign_parameter", r["foreign_parameter"],
                                                                 row.foreign),
                           ("decoy_rate", r["decoy_rate"], row.decoy), ("multiplier", r["multiplier"],
                                                                        row.multiplier),
                           ("expected_delta", r["expected_delta"], row.expected)):
            if not _close(a, b):
                out.append(f"ô {c.index}, {name}: bảng ghi {a!r}, thiết kế tính từ các tệp đầu vào cho {b!r}")
    return out


# ------------------------------------------------------------------ the CSV file
_BOOL = ("mean_within_3_mcse", "beside_e1")


def _text(v) -> str:
    if v is None:
        return ""
    if isinstance(v, (bool, np.bool_)):
        return "yes" if v else "no"
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        return repr(float(v))
    return str(v)


def table_csv(rows: Sequence[Mapping]) -> bytes:
    """The bytes of the table file: CSV, UTF-8, LF, the columns COLUMNS, one row per cell in the order of the cells;
    numbers written so that they read back exactly."""
    rows = check_rows(rows)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(COLUMNS)
    w.writerows([_text(r[c]) for c in COLUMNS] for r in rows)
    return buf.getvalue().encode("utf-8")


def read_table(source, *, registered: bool = False) -> list[dict]:
    """The rows of a table file (a path, or its bytes), typed and checked (`check_rows`)."""
    data = source if isinstance(source, bytes) else Path(source).read_bytes()
    try:
        rd = csv.DictReader(io.StringIO(data.decode("utf-8"), newline=""))
        raw = list(rd)
        if tuple(rd.fieldnames or ()) != COLUMNS or any(None in r or None in r.values() for r in raw):
            raise ValueError("columns")
        rows = []
        for r in raw:
            x: dict = {}
            for c in COLUMNS:
                v = r[c]
                if v == "" and c in _OPTIONAL:
                    x[c] = None
                elif c in _INT:
                    x[c] = int(v)
                elif c in _FLOAT:
                    x[c] = float(v)
                elif c in _BOOL:
                    x[c] = {"yes": True, "no": False}[v]
                else:
                    x[c] = v
            rows.append(x)
    except (UnicodeDecodeError, csv.Error, ValueError, KeyError):
        raise Stopped(f"{SIZE_TABLE}: không đọc được như bảng do `simulate` ghi (cột hoặc kiểu giá trị sai)") from None
    return check_rows(rows, registered=registered)


# ------------------------------------------------------------------ the table of section 3, printed
def addendum_rows(rows: Sequence[Mapping] | None = None) -> list[tuple]:
    """The 19 rows and 10 columns of the table of section 3 (HEADER). With a table: filled. Without one: the rows as
    the addendum draft prints them before the run, from STATED, with its open brackets."""
    rows = None if rows is None else check_rows(rows)
    out = []
    for line, kind, cells in LAYOUT:
        if rows is None:
            items, ftxt, dtxt = STATED[(line.name, kind)]
            foreign, expected = float(ftxt), None if dtxt is None else float(dtxt.replace("−", "-"))
            n, n_models, decoy = replicates_of(kind, REGISTERED), N_MODELS[line.study], DECOY_RATE
            ftext = OPEN_FOREIGN.format(x=ftxt) if kind == POWER06 else foreign_text(kind, foreign)
            res = [open_text(line, kind, g, n) for _, g in zip(cells, GENERATORS)]
        else:
            rs = [rows[i] for i in cells]
            r = rs[0]
            items, foreign, expected = r["items"], r["foreign_parameter"], r["expected_delta"]
            n, n_models, decoy = r["replicates"], r["n_models"], r["decoy_rate"]
            ftext, res = foreign_text(kind, foreign), [result_text(x) for x in rs]
        res += [NOT_RUN] * (len(GENERATORS) - len(res))
        out.append((cells_text(cells), line.label, NUMBER_WORDS[n_models], str(items),
                    scenario_text(line, kind, foreign, expected), ftext, f"{decoy:.2f}", f"{n:,}", *res))
    return out


def markdown_lines(table: Sequence[Sequence[str]]) -> list[str]:
    return ["| " + " | ".join(HEADER) + " |", "|" + "---|" * len(HEADER)] + \
        ["| " + " | ".join(r) + " |" for r in table]


def machine_time_text(seconds: float) -> str:
    """Sum over the replicates of the seconds each took in its process."""
    return f"{seconds / 3600:.1f} process-hours" if seconds >= 3600 else f"{seconds / 60:.1f} process-minutes"


def run_date_text(first: str, last: str) -> str:
    a, b = datetime.fromisoformat(first).date().isoformat(), datetime.fromisoformat(last).date().isoformat()
    return a if a == b else f"{a} to {b}"


def below_table(rows: Sequence[Mapping] | None = None) -> str:
    """The line below the table: B, machine time, date of the run and the three notes."""
    if rows is None:
        return BELOW_TABLE.format(b=f"{N_BOOT:,}", **BELOW_TABLE_OPEN)
    return BELOW_TABLE.format(b=f"{rows[0]['n_boot']:,}",
                              time=machine_time_text(sum(float(r["machine_seconds"]) for r in rows)),
                              date=run_date_text(rows[0]["first_finished"], rows[0]["last_finished"]))


def closing(rows: Sequence[Mapping] | None = None) -> str:
    s = REGISTERED if rows is None else settings_of(rows)
    n_null = sum(len(c) for _, k, c in LAYOUT if k in NULL_KINDS)
    n_power = sum(len(c) for _, k, c in LAYOUT if k in POWER_KINDS)
    return CLOSING.format(n_null=n_null, r_null=f"{s.null:,}", n_power=n_power, r_power=f"{s.power:,}",
                          total=f"{n_null * s.null + n_power * s.power:,}")


def addendum_markdown(rows: Sequence[Mapping] | None = None) -> str:
    """The table of section 3 as text: title, the 19 rows, the line below the table, the closing count, and for a
    filled table the sentence of each null cell. A table that was not run with the registered settings is marked in
    its first line."""
    rows = None if rows is None else check_rows(rows)
    out = []
    if rows is not None and rows[0]["run"] != RUN_REGISTERED:
        s = settings_of(rows)
        out += [f"{RUN_CHECK.upper()} ({s.null:,} replicates per null cell, {s.power:,} per power cell, "
                f"B = {s.n_boot:,}). No number below is a result.", ""]
    out += [f"{TITLE}. {FILL}", ""] + markdown_lines(addendum_rows(rows))
    out += ["", "Below the table: " + below_table(rows), "", closing(rows)]
    if rows is not None:
        out += ["", f'[null] at a boundary: "{NULL_TEXT[BOUNDARY]}"; under N1: "{NULL_TEXT[N1]}". The lines for the '
                f'ambiguous part: "{HEAD_BELOW}". The power lines: "{HEAD_POWER}".']
        said = [r for r in rows if r["sentence"] is not None]
        if said:
            out += ["", "Sentence of each null cell (exact binomial interval of the rate against 0.025):"]
            out += [f"- cell {r['cell']} ({r['rule']}; {r['scenario']}; generator clusters: {r['generator']}): "
                    f"{r['sentence']}" + ("; printed beside E1" if r["beside_e1"] else "") for r in said]
        bad = [r["cell"] for r in rows if not r["mean_within_3_mcse"]]
        out += ["", "Mean of the simulated estimates within 3 Monte Carlo standard errors of its expectation: "
                + ("every cell." if not bad else f"not in cells {bad}.")]
    return "\n".join(out) + "\n"


def registered_seconds(rows: Sequence[Mapping]) -> float:
    """Process-seconds that the registered settings would take, from the mean seconds per replicate of each cell."""
    return float(sum(r["machine_seconds"] / r["replicates"] * replicates_of(r["kind"], REGISTERED) for r in rows))


# ------------------------------------------------------------------ fingerprint of a run
def struct_digest(struct: pd.DataFrame) -> str:
    return hashlib.sha256(struct.to_csv(index=False, lineterminator="\n").encode("utf-8")).hexdigest()


def fingerprint(parts: Mapping[str, str]) -> str:
    """SHA-256 over what decides a replicate: the SHA-256 of the three input files, of the frozen structure, of
    configs/extension.yaml and of the code files SIMULATOR_CODE, and the settings. Replicates stored under another
    fingerprint are never reused."""
    return hashlib.sha256(json.dumps(dict(parts), ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


# ------------------------------------------------------------------ registry keys (written by the gated command)
GLOBAL_KEYS = ("n_cells", "n_null_cells", "n_power_cells", "n_replicates", "replicates_null", "replicates_power",
               "n_boot", "multiplier_nine", "multiplier_three", "machine_hours", "date")
TOO_OFTEN_KEY = f"{PREFIX}.registered.boundary.too_often"


def key_names() -> list[str]:
    """Every registry key of this module, in the order in which the driver writes them:
      size.e1.<GLOBAL_KEYS>
      size.e1.<line>.<kind>.n_items / .foreign_parameter / .expected_delta (null rows) or .true_delta (power rows) /
                            .replicates
      size.e1.<line>.<kind>.<generator>.count / .rate / .ci        the rate of the rule of the line
                                       .interval_count / .interval_rate / .interval_ci   E1 rule: the rate of lo > 0
                                       .sentence                    null cells of a rule that declares an excess
      size.e1.registered.boundary.too_often    yes when the sentence "declared an excess too often" is printed
                                               beside E1 (the E1 rule at its boundary, either generator)
    <line>: registered, c1, c2, c3, clean, ambiguous, main_clean, main_ambiguous, g0. <kind>: boundary, n1, power,
    power06. <generator>: family, guideline."""
    out = [f"{PREFIX}.{k}" for k in GLOBAL_KEYS]
    for line, kind, cells in LAYOUT:
        b = f"{PREFIX}.{line.name}.{kind}"
        out += [f"{b}.n_items", f"{b}.foreign_parameter",
                f"{b}.{'true_delta' if kind in POWER_KINDS else 'expected_delta'}", f"{b}.replicates"]
        for _, g in zip(cells, GENERATORS):
            out += [f"{b}.{g}.count", f"{b}.{g}.rate", f"{b}.{g}.ci"]
            if line.event == DECISION:
                out += [f"{b}.{g}.interval_count", f"{b}.{g}.interval_rate", f"{b}.{g}.interval_ci"]
            if kind in NULL_KINDS and line.event != BELOW:
                out.append(f"{b}.{g}.sentence")
    return out + [TOO_OFTEN_KEY]


def keys(rows: Sequence[Mapping]) -> Keys:
    """The registry rows of a table with the registered settings (`check_rows(registered=True)`)."""
    rows = check_rows(rows, registered=True)
    s = settings_of(rows)
    K = Keys()
    n_null = sum(r["kind"] in NULL_KINDS for r in rows)
    K.count(f"{PREFIX}.n_cells", len(rows), NOTE + "số ô mô phỏng")
    K.count(f"{PREFIX}.n_null_cells", n_null, NOTE + "số ô giả thuyết không")
    K.count(f"{PREFIX}.n_power_cells", len(rows) - n_null, NOTE + "số ô công suất")
    K.count(f"{PREFIX}.n_replicates", sum(r["replicates"] for r in rows), NOTE + "tổng số lần lặp")
    K.count(f"{PREFIX}.replicates_null", s.null, NOTE + "số lần lặp mỗi ô giả thuyết không")
    K.count(f"{PREFIX}.replicates_power", s.power, NOTE + "số lần lặp mỗi ô công suất")
    K.count(f"{PREFIX}.n_boot", s.n_boot, NOTE + "B, số lần lấy mẫu lại mỗi lần lặp")
    for name, study in (("nine", EXTENSION), ("three", MAIN)):
        m = next(r["multiplier"] for r in rows if r["study"] == study)
        K.add(f"{PREFIX}.multiplier_{name}", round(m, 4), vnum(m, 2),
              NOTE + f"tổng w_m ρ_m của bộ sinh ({study})")
    hours = sum(float(r["machine_seconds"]) for r in rows) / 3600
    K.add(f"{PREFIX}.machine_hours", round(hours, 1), vnum(hours, 1),
          NOTE + "thời gian máy: tổng số giờ của các lần lặp trong tiến trình của chúng")
    K.text(f"{PREFIX}.date", run_date_text(rows[0]["first_finished"], rows[0]["last_finished"]),
           NOTE + "ngày chạy mô phỏng")
    for line, kind, cells in LAYOUT:
        b, r0 = f"{PREFIX}.{line.name}.{kind}", rows[cells[0]]
        note = NOTE + f"{line.label}; {r0['scenario']}; "
        K.count(f"{b}.n_items", r0["items"], note + "số mẩu của dòng")
        f = r0["foreign_parameter"]
        K.add(f"{b}.foreign_parameter", round(f, 5), vnum(f, 5 if kind in (BOUNDARY, POWER06) else 2),
              note + "tham số nước ngoài của bộ sinh")
        if kind in POWER_KINDS:
            K.add(f"{b}.true_delta", round(r0["true_delta"], 4), vnum(r0["true_delta"], 4), note + "Δ thật của dòng")
        else:
            K.add(f"{b}.expected_delta", round(r0["expected_delta"], 4), vnum(r0["expected_delta"], 4),
                  note + "Δ kỳ vọng của dòng")
        K.count(f"{b}.replicates", r0["replicates"], note + "số lần lặp")
        for i, g in zip(cells, GENERATORS):
            r, c = rows[i], f"{b}.{g}"
            cn = note + f"ô {i}, cụm sinh dữ liệu: {g}; {r['heading']}; sự kiện {r['event']}; "
            K.count(f"{c}.count", r["count"], cn + "số lần lặp có sự kiện")
            K.rate(f"{c}.rate", r["rate"], cn + "tỉ lệ")
            K.ci(f"{c}.ci", r["lo"], r["hi"], cn + "khoảng nhị thức chính xác 95%")
            if line.event == DECISION:
                K.count(f"{c}.interval_count", r["count_interval_only"], cn + "số lần lặp có lo > 0")
                K.rate(f"{c}.interval_rate", r["rate_interval_only"], cn + "tỉ lệ chỉ theo khoảng (lo > 0)")
                K.ci(f"{c}.interval_ci", r["lo_interval_only"], r["hi_interval_only"],
                     cn + "khoảng nhị thức chính xác 95% của tỉ lệ chỉ theo khoảng")
            if r["sentence"] is not None:
                K.text(f"{c}.sentence", r["sentence"], cn + "câu cố định của ô")
    K.text(TOO_OFTEN_KEY, "yes" if any(r["beside_e1"] for r in rows) else "no",
           NOTE + "câu 'declared an excess too often' có được in cạnh E1 không (quy tắc E1 ở biên của nó)")
    if list(K.rows) != key_names():
        raise Stopped("danh sách khóa size.e1.* khác key_names()")
    return K
