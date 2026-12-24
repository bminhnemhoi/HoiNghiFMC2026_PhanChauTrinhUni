"""Tests of S2 part A of Addendum 7, the size of the E1 rule simulated before grading (vnsoc.analysis.size_extension
and its driver). Written by an AI agent (Claude) on 24 December 2026; no person has checked these tests.

Nothing here reads an answer of a model, and the frozen atoms are read only by the test that is switched off by
default. The item set, the three input files and the structure are invented (`toy`); replicate results that feed the
table functions are either simulated on that invented structure with few resamples or made up (`fake_reps`). No
number below is a result. No test writes the real registry.

Switched off by default (they take minutes): the tests marked SLOW. Run them with
  VNSOC_A7_SLOW=1 .venv/Scripts/python.exe -B -m pytest tests/test_size_extension.py -p no:cacheprovider -k slow
"""
from __future__ import annotations

import ast
import inspect
import json
import math
import os
import re
import types
from pathlib import Path

import addendum7_frames as a7
import numpy as np
import pandas as pd
import pytest
from scipy import stats

from vnsoc import numbers
from vnsoc.analysis import addendum7_gate as gate
from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import conflict_doubt as cd
from vnsoc.analysis import e1_companions as ec
from vnsoc.analysis import extension as ax
from vnsoc.analysis import power_addendum4 as pa
from vnsoc.analysis import sensitivity_m2 as sm
from vnsoc.analysis import size_extension as se
from vnsoc.analysis import strict_partition as sp

DRAFT = a7.ROOT / "review" / "method_upgrade_2026-12-23" / "addendum7_draft_stored.md"
PLAN = a7.ROOT / "review" / "method_upgrade_2026-12-23" / "stored_upgrades_spec_v2.md"
NAME = "size_extension"
SLOW = pytest.mark.skipif(not os.environ.get("VNSOC_A7_SLOW"),
                          reason="long simulation or frozen-atoms test: set VNSOC_A7_SLOW=1")
SMALL = se.Settings(120, 3, 2)                       # for the driver: three and two replicates per cell, 120 resamples
N_SMALL = 22 * 3 + 8 * 2
STAMP = "2026-12-24T10:00:00+07:00"


# ------------------------------------------------------------------ the two texts
def _text(path: Path) -> str:
    """The file with its line breaks normalised and nothing else changed."""
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def _section(text: str, start: str, stop: str) -> str:
    i = text.index("\n" + start) + 1
    return text[i:text.index("\n" + stop, i)]


@pytest.fixture(scope="module")
def draft() -> str:
    return _section(_text(DRAFT), "## 3. ", "## 4. ")


@pytest.fixture(scope="module")
def plan() -> str:
    return _section(_text(PLAN), "### Part A. ", "### Part B. ")


def _table_of(section: str, first_header: str) -> list[list[str]]:
    """The cells of the markdown table whose header starts with `first_header` (header row first, rule row left
    out)."""
    lines = section.split("\n")
    i = next(k for k, x in enumerate(lines) if x.startswith(f"| {first_header} |"))
    out = []
    for x in lines[i:]:
        if not x.startswith("|"):
            break
        if not set(x) <= set("|- "):
            out.append([c.strip() for c in x.strip().strip("|").split("|")])
    return out


# ------------------------------------------------------------------ an invented item set
def make_toy(tmp: Path, n: int = 90, n_fam: int = 45, n_gl: int = 21, seed: int = 0, extra: int = 10):
    """Invented items T-000 ...: one to three conflicting foreign values, some flagged, some decoys flagged, shared
    conflict families and guidelines, errata and doubt verdicts drawn at random; ten atoms without a conflict and
    three conflict atoms without a decoy in the structure, which the H1 set must leave out. The three input files
    are made and read back with the functions of the modules that own them."""
    rng = np.random.default_rng(seed)
    ids = [f"T-{i:03d}" for i in range(n)]
    k = rng.choice([1, 1, 1, 2, 3], size=n)
    fl = np.array([int(rng.integers(0, ki + 1)) if rng.random() < 0.4 else 0 for ki in k])
    dec = rng.random(n) < 0.15
    fam = [f"fam_t{i % n_fam:03d}" for i in range(n)]
    gl = [f"T-GL-{(i * 5) % n_gl:02d}" for i in range(n)]        # 5 and 21 share no factor: 21 guidelines
    leaves = rng.random(n) < 0.08
    doubt = rng.random(n) < 0.3
    part = pd.DataFrame({"atom_id": ids, "part": [sp.AMBIGUOUS if (f > 0 or d) else sp.CLEAN for f, d in zip(fl, dec)],
                         "k_foreign": k, "n_foreign_flagged": fl, "decoy_flagged": dec, "conflict_family": fam,
                         "guideline": gl, "errata_leaves": leaves}, columns=list(sp.COLUMNS))
    sets = pd.DataFrame({"atom_id": ids, "guideline": gl, "conflict_family": fam, "k_foreign": k,
                         "n_foreign_flagged": fl, "errata": ["leaving" if x else "" for x in leaves],
                         ec.COMPANIONS[0].column: 1, ec.COMPANIONS[1].column: (k == 1).astype(int),
                         ec.COMPANIONS[2].column: (~leaves).astype(int)}, columns=list(ec.SET_COLUMNS))
    strata = [{"atom_id": a, "stratum": "G1" if x else "G0", "verdict_a": "unsure" if x else "pass",
               "verdict_b": "pass"} for a, x in zip(ids, doubt)]
    files = {se.PARTITION: sp.partition_text(part).encode("utf-8"), se.SETS: ec.sets_csv(sets),
             se.STRATA: cd.strata_csv(strata)}
    tmp.mkdir(parents=True, exist_ok=True)
    (tmp / "partition.csv").write_bytes(files[se.PARTITION])
    conflict = pd.DataFrame({"atom_id": ids, "in_h4": True, "conflict_status": "conflict", "conflict_family": fam,
                             "guideline": gl, "k_foreign": k, "has_decoy": True, "us_unique": False,
                             "has_superseded": False, "has_a3": False})
    no_decoy = conflict.head(3).assign(atom_id=[f"T-X-{i}" for i in range(3)], has_decoy=False)
    other = pd.DataFrame({"atom_id": [f"T-N-{i:02d}" for i in range(extra)], "in_h4": True,
                          "conflict_status": "concordant", "conflict_family": None,
                          "guideline": [f"T-GL-{i % n_gl:02d}" for i in range(extra)], "k_foreign": 0,
                          "has_decoy": False, "us_unique": False, "has_superseded": False, "has_a3": False})
    meta = pd.concat([conflict, no_decoy, other], ignore_index=True)
    t = types.SimpleNamespace(ids=ids, k=k, flagged=fl, decoy_flagged=dec, raw=part, files=files, meta=meta,
                              fz=types.SimpleNamespace(meta=meta), struct=pa.structure_from_meta(meta),
                              partition=sp.read_partition(tmp / "partition.csv"), sets=ec.read_sets(files[se.SETS]),
                              strata=cd.read_strata(files[se.STRATA]), D=ax.design())
    t.design = se.design(t.partition, t.sets, t.strata, t.D)
    t.ctx = se.context(t.struct, t.design)
    t.stated = se.stated_view(t.design)
    return t


@pytest.fixture(scope="module")
def toy(tmp_path_factory):
    return make_toy(tmp_path_factory.mktemp("toy"))


def fake_reps(d: se.Design, settings: se.Settings, *, fire=None, above_extra: int = 3, shift=None,
              n_boot: int | None = None, seconds: float = 0.5) -> list[dict]:
    """MADE-UP replicate results, never simulated: estimates that alternate around the expectation of their cell
    (so that their mean is the expectation when the count is even), `fire[cell]` replicates with the event of the
    line, and for the E1 rule `above_extra` more replicates with lo > 0. `shift[cell]` moves every estimate."""
    out = []
    for c in d.cells:
        n = se.replicates_of(c.row.kind, settings)
        k = (fire or {}).get(c.index, 0)
        for rep in range(n):
            f = rep < k
            est = c.row.expected + (0.01 if rep % 2 == 0 else -0.01) + (shift or {}).get(c.index, 0.0)
            out.append({"cell": c.index, "rep": rep, "seed": se.seed_of(c.index, rep),
                        "n_boot": settings.n_boot if n_boot is None else n_boot, "estimate": est, "lo": est - 0.02,
                        "hi": est + 0.02, "p_one_sided": 0.01 if f else 0.5, "fired": f,
                        "above": rep < k + above_extra if c.row.line.event == se.DECISION else f, "below": False,
                        "method": "conservative", "n_clusters": 45, "n_rows": 100, "seconds": seconds,
                        "finished": STAMP})
    return out


def fake_table(d: se.Design, settings: se.Settings = se.REGISTERED, **kw) -> list[dict]:
    return se.summarise(d, fake_reps(d, settings, **kw), settings, fingerprint="f" * 64)


@pytest.fixture(scope="module")
def registered_rows(toy):
    """A table with the registered settings made of invented replicates: its layout is real, its counts are not."""
    return fake_table(toy.design, fire={0: 80, 1: 50, 2: 20, 3: 50, 4: 300, 5: 450, 6: 62, 24: 824, 25: 700, 27: 1200,
                                        29: 301, 23: 420, 26: 333})


# ------------------------------------------------------------------ fixed text against the addendum draft
def test_fixed_text_is_in_the_addendum_draft(draft):
    fixed = [se.TITLE, *se.NULL_TEXT.values(), se.HEAD_BELOW, se.HEAD_POWER, se.SENT_INCLUDES, se.SENT_ABOVE,
             se.SENT_BELOW, se.BESIDE_E1, se.INTERIOR, se.FILL, *se.NOTES, se.WHAT_IT_CAN_DO, se.NOT_RUN,
             se.OPEN_FOREIGN.format(x="0.14588"), "Below the table: " + se.below_table(), se.closing(),
             *(x.label for x in se.LINES), se.SIZE_TABLE, f"registry keys `{se.PREFIX}.*`"]
    one_line = " ".join(draft.split("\n"))
    missing = [x for x in fixed if x not in one_line]
    assert not missing, missing
    assert f'"{se.TITLE}"' in one_line and f'"{se.HEAD_BELOW}"' in one_line and f'"{se.HEAD_POWER}"' in one_line
    for a, b in ((se.SENT_INCLUDES, "Interval includes 0.025"), (se.SENT_ABOVE, "Interval above 0.025"),
                 (se.SENT_BELOW, "Interval below 0.025")):
        assert f'{b}: "{a}"' in one_line                     # each sentence stands with its condition
    assert f'At the boundary: "{se.NULL_TEXT[se.BOUNDARY]}"' in one_line
    assert f'Under N1: "{se.NULL_TEXT[se.N1]}"' in one_line


def test_no_text_of_the_module_says_nominal_level(draft):
    assert 'It never says "at nominal level"' in " ".join(draft.split("\n"))
    texts = [v for v in vars(se).values() if isinstance(v, str)]
    texts += [x for v in vars(se).values() if isinstance(v, (tuple, dict))
              for x in (v.values() if isinstance(v, dict) else v) if isinstance(x, str)]
    assert len(texts) > 30 and not [x for x in texts if "nominal level" in x.lower()]
    assert "nominal level" not in se.addendum_markdown().lower()


def test_design_numbers_in_the_fixed_text_are_the_settings():
    """A number inside a fixed sentence is a design constant; it must be the one the code uses."""
    assert se.REGISTERED == (10_000, 2000, 500) and se.N_BOOT == cf.N_BOOT == 10_000
    assert f"{se.NOMINAL}" in se.SENT_INCLUDES and f"{se.REGISTERED.null:,}" in se.SENT_INCLUDES
    assert f"{se.N1_RATE:.2f} per value" in se.NULL_TEXT[se.N1] and f"{se.N1_RATE:.2f} per value" in se.HEAD_BELOW
    assert (se.DECOY_RATE, se.N1_RATE, se.MODEST_FOREIGN, se.PLANNING_E1) == (0.05, 0.05, 0.10, 0.06)
    assert pa.MODEST["pi_decoy"] == cf.NULL_EFFECT["pi_decoy"] == se.DECOY_RATE
    assert se.NOMINAL == ax.design()["alpha"] == 0.025 and cf.ALPHA_ONE_SIDED == pytest.approx(0.025, abs=1e-15)
    assert se.STATED[("registered", se.BOUNDARY)][1] in se.BESIDE_E1
    cfg = (a7.ROOT / "configs" / "extension.yaml").read_text(encoding="utf-8")
    assert "n_boot: 10000" in cfg and "alpha_one_sided: 0.025" in cfg
    assert se.closing() == se.CLOSING.format(n_null=22, r_null="2,000", n_power=8, r_power="500", total="48,000")
    assert se.N_CELLS == 30 and se.CLOSING.startswith("Thirty cells")


# ------------------------------------------------------------------ the layout of the table of section 3
def test_table_layout_is_the_table_of_section_3(draft):
    table = _table_of(draft, "Cells (family; guideline)")
    assert tuple(table[0]) == se.HEADER and len(se.HEADER) == 10
    mine = se.addendum_rows()
    assert len(table) - 1 == len(mine) == 19
    assert [tuple(r) for r in table[1:]] == mine              # every row, every cell, as the draft prints them
    for line in se.markdown_lines(mine):                      # and the lines byte for byte
        assert line in draft.split("\n")
    assert "**Table (to be filled before filing).** " + se.TITLE + ". " + se.FILL in draft


def test_cells_are_numbered_as_in_the_first_column(draft):
    table = _table_of(draft, "Cells (family; guideline)")[1:]
    seen = []
    for row, (line, kind, cells) in zip(table, se.LAYOUT, strict=True):
        assert [int(x) for x in row[0].split("; ")] == list(cells) and row[1] == line.label
        assert len(cells) == (2 if kind in se.NULL_KINDS else 1)
        assert (row[9] == se.NOT_RUN) == (kind in se.POWER_KINDS)          # power lines: family generator only
        assert row[7] == f"{se.replicates_of(kind, se.REGISTERED):,}"
        seen += cells
    assert seen == list(range(30))
    kinds = [k for _, k, c in se.LAYOUT for _ in c]
    assert sum(k in se.NULL_KINDS for k in kinds) == 22 and sum(k in se.POWER_KINDS for k in kinds) == 8
    order = {se.BOUNDARY: 0, se.N1: 1, se.POWER: 2, se.POWER06: 3}         # boundary before N1 before power
    for line in se.LINES:
        assert [order[k] for k in line.scenarios] == sorted(order[k] for k in line.scenarios)
    assert se.GENERATORS == ("family", "guideline")


def test_plan_table_has_the_same_cells_items_and_replicates(plan):
    """The plan prints a shorter table (six columns, other row labels); where the two can be compared they agree."""
    table = _table_of(plan, "Cells (family; guideline)")[1:]
    assert len(table) == 19
    for row, (line, kind, cells), mine in zip(table, se.LAYOUT, se.addendum_rows(), strict=True):
        assert [int(x) for x in row[0].split("; ")] == list(cells)
        assert (row[2], row[3], row[5]) == (mine[2], mine[3], mine[7])     # models, items, replicates
        if kind == se.BOUNDARY:
            assert row[4].startswith(f"boundary, {mine[5]}")              # the boundary value, in the scenario cell


def test_lines_agree_with_the_modules_that_read_the_table():
    assert [x.label for x in se.LINES[1:4]] == [c.row for c in ec.COMPANIONS]
    cells = {(line.name, kind): c for line, kind, c in se.LAYOUT}
    assert sp.SIZE_CELLS[sp.EXTENSION] == {"power": cells[("clean", se.POWER)][0],
                                           "x": cells[("ambiguous", se.N1)][0],
                                           "x_guideline": cells[("ambiguous", se.N1)][1]}
    assert sp.SIZE_CELLS[sp.MAIN] == {"power": cells[("main_clean", se.POWER)][0],
                                      "x": cells[("main_ambiguous", se.N1)][0],
                                      "x_guideline": cells[("main_ambiguous", se.N1)][1]}
    assert cd.G0_POWER_CELL == cells[("g0", se.POWER)][0] == 29
    assert sp.SIZE_TABLE == cd.SIZE_TABLE == se.SIZE_TABLE
    assert set(sp.SIZE_COLUMNS) | set(cd.SIZE_COLUMNS) <= set(se.COLUMNS)
    assert (se.PARTITION, se.SETS, se.STRATA) == (sp.PARTITION, ec.SETS, cd.STRATA_FILE)


def test_files_are_those_of_section_7_and_the_gate_knows_them():
    listed = gate.listed_files()
    for f in (*gate.module_files(NAME), se.SIZE_TABLE, *se.INPUTS):
        assert f in listed
    assert set(se.REGISTERED_INPUTS) <= set(a7.yaml.safe_load(
        (a7.ROOT / "configs" / "registered_inputs.yaml").read_text(encoding="utf-8"))["analysis"])
    assert all((a7.ROOT / f).is_file() for f in se.SIMULATOR_CODE)


# ------------------------------------------------------------------ items, expectations, boundaries
def _enumerated(t: pd.DataFrame, foreign: float, decoy: float, strict: bool) -> float:
    """Expected Δ per answer by listing the answers an item can get: one of its k foreign values (the nearest with
    probability `foreign`, each of the others with `decoy`), the decoy with `decoy`, or anything else."""
    total = 0.0
    for r in t.itertuples():
        each = [foreign] + [decoy] * (r.k - 1)                # probability of each foreign value
        counted = [j < r.u for j in range(r.k)]               # which of them are unflagged ...
        got = sum(each) * (sum(counted) / r.k) if strict else sum(each)     # ... drawn independently of the value
        total += got - r.k * decoy * (float(r.decoy_ok) if strict else 1.0)
    return total / len(t)


def test_item_table_holds_the_three_files(toy):
    t = toy.design.items
    assert list(t.index) == toy.ids and t["k"].tolist() == toy.k.tolist()
    assert t["u"].tolist() == (toy.k - toy.flagged).tolist() and t["decoy_ok"].tolist() == (~toy.decoy_flagged).tolist()
    assert t["h1"].all() and t["c2"].tolist() == (toy.k == 1).tolist()
    assert t["c3"].tolist() == (~toy.raw["errata_leaves"]).tolist()
    assert (t["clean"] ^ t["ambiguous"]).all() and t["ambiguous"].tolist() == ((toy.flagged > 0) | toy.decoy_flagged).tolist()
    assert t["g0"].tolist() == [r["stratum"] == "G0" for r in toy.strata]
    assert 0 < t["g0"].sum() < len(t) and 0 < t["c3"].sum() < len(t) and 0 < t["clean"].sum() < len(t)


def test_expected_delta_equals_the_enumeration(toy):
    t = toy.design.items
    for sub in (t, t[t["clean"]], t[t["ambiguous"]], t[t["c2"]]):
        for f, p in ((0.05, 0.05), (0.10, 0.05), (0.2, 0.03)):
            assert se.raw_delta(sub, f, p) == pytest.approx(_enumerated(sub, f, p, True), abs=1e-14)
            assert se.raw_delta(sub, f, p, strict=False) == pytest.approx(f - p, abs=1e-14)
            assert se.raw_delta(sub, f, p, strict=False) == pytest.approx(_enumerated(sub, f, p, False), abs=1e-14)
    # under random answers the factor of p is (unflagged foreign values - weighted unflagged decoys) / items
    h = sp.handicap(toy.partition)
    assert se.raw_delta(t, 0.05, 0.05) == pytest.approx(0.05 * h["factor"]["all"], abs=1e-14)
    assert se.raw_delta(t[t["ambiguous"]], 0.05, 0.05) == pytest.approx(0.05 * h["factor"][sp.AMBIGUOUS], abs=1e-14)
    assert se.raw_delta(t[t["clean"]], 0.05, 0.05) == pytest.approx(0.0, abs=1e-15)
    assert h["factor"]["all"] < 0 and h["factor"][sp.AMBIGUOUS] < h["factor"]["all"]


def test_boundary_and_planning_parameter(toy):
    t = toy.design.items
    for sub in (t, t[t["c2"]], t[t["c3"]], t[t["clean"]]):
        f = se.foreign_at(sub)
        assert se.raw_delta(sub, f) == pytest.approx(0.0, abs=1e-15)
        assert se.raw_delta(sub, f + 0.01) > 0 > se.raw_delta(sub, f - 0.01)
    assert se.foreign_at(t[t["clean"]]) == pytest.approx(se.N1_RATE, abs=1e-15)      # clean part: N1 is the boundary
    assert se.foreign_at(t) > se.N1_RATE                                            # the rule has a handicap
    f6 = se.foreign_at(t, 0.06, multiplier=1.09)
    assert 1.09 * se.raw_delta(t, f6) == pytest.approx(0.06, abs=1e-14)
    assert se.foreign_at(t, 0.06, multiplier=1.0) > f6
    gone = t.assign(u=0)
    with pytest.raises(se.Stopped):
        se.foreign_at(gone)


def test_model_multipliers_and_their_weighted_mean(toy):
    core = toy.D["core"]
    assert core == [m["key"] for m in a7.yaml.safe_load((a7.ROOT / "configs" / "extension.yaml").read_text(
        encoding="utf-8"))["models"] if m["set"] == "core"]                       # the order of the file
    assert np.allclose(se.multipliers(core), np.linspace(0.7, 1.3, 9))
    w = ax.weights(core, toy.D["developer"])
    assert se.multiplier(core, w) == pytest.approx(1.09, abs=1e-12)
    assert se.multiplier(core) == pytest.approx(1.0, abs=1e-12)                  # equal weights would give 1.00
    assert se.multiplier(pa.MODELS_M3) == pytest.approx(1.0, abs=1e-12)
    assert se.multiplier(list(reversed(core)), w) != pytest.approx(1.09, abs=1e-6)   # the order matters
    assert se.STATED_MULTIPLIER == {se.EXTENSION: "1.09", se.MAIN: "1.00"}


def test_design_has_the_thirty_cells(toy):
    d, t = toy.design, toy.design.items
    assert [c.index for c in d.cells] == list(range(30)) and len(d.rows) == 19
    assert d.core == tuple(toy.D["core"]) and d.weights == ax.weights(toy.D["core"], toy.D["developer"])
    by = {(r.line.name, r.kind): r for r in d.rows}
    for (name, kind), r in by.items():
        line = se.LINE[name]
        sub = t[t[line.items]]
        assert r.n_items == len(sub) and r.decoy == 0.05
        assert r.models == (d.core if line.study == se.EXTENSION else pa.MODELS_M3)
        assert r.multiplier == pytest.approx(1.09 if line.study == se.EXTENSION else 1.0, abs=1e-12)
        want = {se.BOUNDARY: se.foreign_at(sub, 0.0, 0.05, r.multiplier), se.N1: 0.05, se.POWER: 0.10,
                se.POWER06: se.foreign_at(sub, 0.06, 0.05, r.multiplier)}[kind]
        assert r.foreign == want                                             # unrounded
        assert r.expected == pytest.approx(r.multiplier * _enumerated(sub, r.foreign, 0.05, line.strict), abs=1e-12)
        assert [c.generator for c in d.cells if c.row is r] == list(se.GENERATORS[:len(r.cells)])
    assert by[("registered", se.BOUNDARY)].expected == 0.0 and by[("registered", se.POWER06)].expected == 0.06
    assert by[("c1", se.BOUNDARY)].foreign == by[("registered", se.BOUNDARY)].foreign       # the same items
    assert by[("g0", se.POWER)].expected == pytest.approx(0.05) and not se.LINE["g0"].strict
    assert by[("main_clean", se.POWER)].expected == pytest.approx(0.05)
    assert by[("clean", se.POWER)].expected == pytest.approx(0.0545)
    assert by[("ambiguous", se.N1)].expected == pytest.approx(1.09 * by[("main_ambiguous", se.N1)].expected)
    assert by[("ambiguous", se.N1)].expected < 0
    assert [x.clusters for x in se.LINES] == ["family", "guideline"] + ["family"] * 7
    assert [x.event for x in se.LINES] == [se.DECISION] + [se.ABOVE] * 4 + [se.BELOW, se.ABOVE, se.BELOW, se.ABOVE]


def test_settings_seeds_and_jobs(toy):
    assert se.BASE_SEED == 20261223 and se.SEED_STEP == 100000
    assert se.seed_of(0, 0) == 20261223 and se.seed_of(7, 13) == 20261223 + 700000 + 13
    assert se.seed_of(29, 1999) == 20261223 + 2900000 + 1999
    for bad in ((30, 0), (-1, 0), (0, 100000), (0, -1)):
        with pytest.raises(ValueError):
            se.seed_of(*bad)
    jobs = se.jobs(toy.design)
    assert len(jobs) == 48_000 == len(set(jobs)) and jobs[0] == (0, 0) and jobs[-1] == (29, 499)
    per = pd.Series([c for c, _ in jobs]).value_counts()
    assert {c.index: int(per[c.index]) for c in toy.design.cells} == {
        c.index: (2000 if c.row.kind in se.NULL_KINDS else 500) for c in toy.design.cells}
    assert len({se.seed_of(*j) for j in jobs}) == 48_000                        # no seed is used twice
    assert len(se.jobs(toy.design, SMALL)) == N_SMALL == 82 and se.replicates_of(se.POWER06, SMALL) == 2


def test_stated_numbers_are_compared(toy):
    d = toy.design
    assert se.stated_differences(d, toy.stated) == []
    real = se.stated_differences(d)                              # the invented items do not give the addendum's numbers
    assert any("registered, boundary, foreign parameter" in x for x in real)
    assert any("items" in x for x in real)
    changed = dict(toy.stated)
    changed[("c2", se.POWER)] = (changed[("c2", se.POWER)][0], "0.10", "0.9999")
    assert se.stated_differences(d, changed) == [
        f"c2, power, Δ: tính được {toy.stated[('c2', se.POWER)][2]}, Addendum 7 in 0.9999"]
    assert toy.stated[("registered", se.BOUNDARY)][2] is None and toy.stated[("registered", se.POWER06)][2] == "0.06"
    assert re.fullmatch(r"0\.\d{5}", toy.stated[("registered", se.BOUNDARY)][1])
    assert toy.stated[("clean", se.BOUNDARY)][1] == "0.05000" and toy.stated[("registered", se.N1)][1] == "0.05"
    assert toy.stated[("ambiguous", se.N1)][2].startswith("−")                # the minus sign of the addendum
    assert se.fmt_delta(-0.04709876) == "−0.0471" and se.fmt_delta(-0.00001) == "0.0000" and se.fmt_delta(0.0545) == "0.0545"
    missing = {k: v for k, v in toy.stated.items() if k != ("g0", se.POWER)}
    assert se.stated_differences(d, missing) == ["('g0', 'power'): chỉ có ở mã"]
    assert set(se.STATED) == {(line.name, kind) for line, kind, _ in se.LAYOUT}


def test_inconsistent_inputs_stop(toy, tmp_path):
    other = make_toy(tmp_path / "o", seed=1)
    with pytest.raises(se.Stopped):                              # another partition: other counts per item
        se.item_table(other.partition, toy.sets, toy.strata)
    with pytest.raises(se.Stopped):                              # a strata file that lacks an item
        se.item_table(toy.partition, toy.sets, toy.strata[1:])
    with pytest.raises(se.Stopped):                              # sets of other items
        se.item_table(toy.partition, toy.sets.assign(atom_id=[f"U-{i:03d}" for i in range(len(toy.sets))]), toy.strata)
    with pytest.raises(se.Stopped):                              # the structure has another k for one item
        se.context(toy.struct.assign(k=toy.struct["k"] + (toy.struct["atom_id"] == "T-000")), toy.design)
    with pytest.raises(se.Stopped):                              # the structure lacks an item
        se.context(toy.struct[toy.struct["atom_id"] != "T-001"], toy.design)
    with pytest.raises(se.Stopped):                              # eight core models: the table is fixed for nine
        se.design(toy.partition, toy.sets, toy.strata, toy.D | {"core": toy.D["core"][:8]})
    with pytest.raises(se.Stopped):                              # another level than the registered one
        se.design(toy.partition, toy.sets, toy.strata, toy.D | {"alpha": 0.05})


# ------------------------------------------------------------------ one simulated study, step by step
def _by_hand(toy, cell: dict, seed: int):
    """The fixed code path, written out row by row: the full structure is simulated, one number per row is drawn
    before any row is dropped, and each kept row gets its outcome from the flags of its item."""
    df = pa.simulate_real(seed, toy.struct, {"pi_foreign": cell["foreign"], "pi_decoy": 0.05}, models=cell["models"],
                          gen_cluster=cell["generator"])
    z = np.random.default_rng([seed, 1]).random(len(df))
    t, out = toy.design.items, {}
    u, k, ok = t["u"].to_dict(), t["k"].to_dict(), t["decoy_ok"].to_dict()
    for pos, (ix, cond, lang, a, label, dm) in enumerate(zip(df.index, df["condition"], df["language"], df["atom_id"],
                                                             df["label"], df["decoy_match"])):
        if cond != "A1" or lang != "vi" or a not in cell["items"]:
            continue
        strict = bool(z[pos] < u[a] / k[a])
        y = float(label == 4 and strict) - (float(k[a]) if (dm and ok[a]) else 0.0)
        out[ix] = (y, strict, bool(ok[a]), int(label), bool(dm))
    return df, out


def test_strict_draw_follows_the_fixed_code_path(toy):
    withdrawn = kept = decoys_off = 0
    for index, rep in ((0, 0), (1, 3), (13, 2), (24, 1), (21, 4)):
        cell, seed = toy.ctx["cells"][index], se.seed_of(index, rep)
        df, hand = _by_hand(toy, cell, seed)
        rows, z = se.simulate_cell(toy.ctx, cell, seed)
        assert list(rows.index) == list(hand) and len(z) == len(rows)          # the same rows, in row order
        assert len(rows) == 9 * len(cell["items"]) and set(rows["atom_id"]) == set(cell["items"])
        assert set(rows["condition"]) == {"A1"} and set(rows["language"]) == {"vi"}
        assert rows["model"].drop_duplicates().tolist() == list(toy.D["core"])  # the order of configs/extension.yaml
        assert {"A2", "A3"} & set(df["condition"]) == {"A2"} and len(df) > 4 * len(rows)   # the full structure
        y = se.extension_outcome(toy.ctx, rows, z)
        assert y.tolist() == [hand[i][0] for i in rows.index]
        strict, ok = se.strict_flags(toy.ctx, rows, z)
        assert strict.tolist() == [hand[i][1] for i in rows.index] and ok.tolist() == [hand[i][2] for i in rows.index]
        withdrawn += sum(h[3] == 4 and not h[1] for h in hand.values())
        kept += sum(h[3] == 4 and h[1] for h in hand.values())
        decoys_off += sum(h[4] and not h[2] for h in hand.values())
    assert withdrawn > 5 and kept > 5 and decoys_off > 0        # the comparison saw each kind of answer
    clean = toy.ctx["cells"][21]                                # clean items: nothing is ever withdrawn
    rows, z = se.simulate_cell(toy.ctx, clean, se.seed_of(21, 4))
    strict, ok = se.strict_flags(toy.ctx, rows, z)
    assert strict.all() and ok.all()


def test_generator_gets_the_parameters_of_the_cell(toy, monkeypatch):
    calls = []
    real = pa.simulate_real

    def spy(seed, struct, effect=None, models=None, gen_cluster="family"):
        calls.append({"seed": seed, "effect": dict(effect), "models": tuple(models), "gen_cluster": gen_cluster,
                      "n": len(struct)})
        return real(seed, struct, effect, models=models, gen_cluster=gen_cluster)

    monkeypatch.setattr(pa, "simulate_real", spy)
    by = {(r.line.name, r.kind): r for r in toy.design.rows}
    for index in (0, 3, 5, 27, 29):
        se.simulate_cell(toy.ctx, toy.ctx["cells"][index], se.seed_of(index, 2))
    core, m3 = tuple(toy.D["core"]), tuple(pa.MODELS_M3)
    assert calls == [
        {"seed": 20261225, "effect": {"pi_foreign": by[("registered", se.BOUNDARY)].foreign, "pi_decoy": 0.05},
         "models": core, "gen_cluster": "family", "n": len(toy.struct)},
        {"seed": 20561225, "effect": {"pi_foreign": 0.05, "pi_decoy": 0.05}, "models": core,
         "gen_cluster": "guideline", "n": len(toy.struct)},
        {"seed": 20761225, "effect": {"pi_foreign": by[("registered", se.POWER06)].foreign, "pi_decoy": 0.05},
         "models": core, "gen_cluster": "family", "n": len(toy.struct)},
        {"seed": 22961225, "effect": {"pi_foreign": 0.05, "pi_decoy": 0.05}, "models": m3, "gen_cluster": "family",
         "n": len(toy.struct)},
        {"seed": 23161225, "effect": {"pi_foreign": 0.10, "pi_decoy": 0.05}, "models": m3, "gen_cluster": "family",
         "n": len(toy.struct)}]
    assert m3 == ("qwen3_8b", "sailor2_8b", "vistral_7b")


def test_reading_of_the_effect_does_not_change_the_h1_columns(toy):
    """Reading 1 of the module: the two-key effect against the registered dictionaries MODEST and NULL_EFFECT. On a
    structure with US-only items the label-4 and decoy-match columns of the A1 Vietnamese rows are the same."""
    struct = toy.struct.assign(us_unique=toy.struct["is_conf"] & (np.arange(len(toy.struct)) % 3 == 0))
    differs = False
    for seed in (11, 12, 13):
        for short, full in ((se.effect(0.10), pa.MODEST), (se.effect(0.05), cf.NULL_EFFECT)):
            a = pa.simulate_real(seed, struct, short, models=pa.MODELS_M3)
            b = pa.simulate_real(seed, struct, full, models=pa.MODELS_M3)
            assert len(a) == len(b)                              # so the strict draws line up row by row
            m = (a["condition"].eq("A1") & a["language"].eq("vi")).to_numpy()
            for col in ("model", "atom_id", "decoy_match", "k_foreign"):
                assert a.loc[m, col].tolist() == b.loc[m, col].tolist()
            assert (a.loc[m, "label"].eq(4)).tolist() == (b.loc[m, "label"].eq(4)).tolist()
            differs = differs or not a["label"].equals(b["label"])
    assert differs                                               # elsewhere the frames do differ
    assert se.effect(0.07) == {"pi_foreign": 0.07, "pi_decoy": 0.05}


def test_extension_lines_call_the_registered_estimator(toy, monkeypatch):
    calls = []
    real = ax.balanced

    def spy(d, y, w, **kw):
        calls.append((d, np.asarray(y, dtype=float), dict(w), kw))
        return real(d, y, w, **kw)

    monkeypatch.setattr(ax, "balanced", spy)
    w = ax.weights(toy.D["core"], toy.D["developer"])
    for index, event in ((0, se.DECISION), (6, se.ABOVE), (11, se.ABOVE), (24, se.BELOW)):
        r = se.replicate(toy.ctx, index, 3, 150)
        d, y, got_w, kw = calls[-1]
        seed = se.seed_of(index, 3)
        cell = toy.ctx["cells"][index]
        assert kw == {"n_boot": 150, "seed": seed} and got_w == w and r["seed"] == seed and r["n_boot"] == 150
        rows, z = se.simulate_cell(toy.ctx, cell, seed)
        assert y.tolist() == se.extension_outcome(toy.ctx, rows, z).tolist() and list(d.index) == list(rows.index)
        if index == 6:                                           # companion 1: the guideline is the cluster
            assert d["conflict_family"].tolist() == rows["guideline"].tolist()
            assert r["n_clusters"] == rows["guideline"].nunique() == 21
        else:
            assert d["conflict_family"].tolist() == rows["conflict_family"].tolist()
            assert r["n_clusters"] == rows["conflict_family"].nunique()
        b = real(d, y, w, n_boot=150, seed=seed)
        assert (r["estimate"], r["lo"], r["hi"], r["p_one_sided"]) == (b["estimate"], b["lo"], b["hi"],
                                                                         b["p_one_sided"])
        assert r["above"] == bool(b["lo"] > 0) and r["below"] == bool(b["hi"] < 0)
        assert r["fired"] == se.fired(event, b["lo"], b["hi"], b["p_one_sided"]) and cell["event"] == event
        assert r["method"] == "conservative" and r["n_rows"] == len(rows)
        # the estimate is the developer-balanced mean of the outcome
        per = pd.Series(y, index=rows["model"].to_numpy()).groupby(level=0).mean()
        assert r["estimate"] == pytest.approx(sum(w[m] * per[m] for m in toy.D["core"]), abs=1e-12)


def test_main_study_lines_use_the_registered_relabelling_and_h1(toy, monkeypatch):
    h1_calls, strict_calls = [], []
    real_h1, real_strict = cf.h1_delta, sm._strict_frame

    def spy_h1(df, **kw):
        h1_calls.append((df, kw))
        return real_h1(df, **kw)

    def spy_strict(conf, strict, dstrict):
        strict_calls.append(len(conf))
        return real_strict(conf, strict, dstrict)

    monkeypatch.setattr(cf, "h1_delta", spy_h1)
    monkeypatch.setattr(sm, "_strict_frame", spy_strict)
    t, moved, off = toy.design.items, 0, 0
    for index, rep in ((27, 5), (27, 6), (28, 7), (26, 5)):
        cell, seed = toy.ctx["cells"][index], se.seed_of(index, rep)
        r = se.replicate(toy.ctx, index, rep, 150)
        frame, kw = h1_calls[-1]
        assert kw == {"n_boot": 150, "seed": seed}
        rows, z = se.simulate_cell(toy.ctx, cell, seed)
        assert rows["model"].drop_duplicates().tolist() == list(pa.MODELS_M3) and len(rows) == 3 * len(cell["items"])
        lab, dm = rows["label"].to_numpy().copy(), rows["decoy_match"].to_numpy(bool).copy()
        for j, a in enumerate(rows["atom_id"]):
            i = t.loc[a]
            if lab[j] == 4 and not z[j] < i.u / i.k:
                lab[j], moved = 5, moved + 1                     # a label 4 that is not strict becomes label 5
            if dm[j] and not i.decoy_ok:
                dm[j], off = False, off + 1                      # a decoy match on a flagged decoy becomes false
        assert frame["label"].tolist() == lab.tolist() and frame["decoy_match"].tolist() == dm.tolist()
        h = real_h1(frame, n_boot=150, seed=seed)
        assert (r["estimate"], r["lo"], r["hi"]) == (h["delta"], h["ci_lo"], h["ci_hi"])
        assert r["fired"] == (bool(h["ci_hi"] < 0) if index in (27, 28) else bool(h["ci_lo"] > 0))
        assert r["n_rows"] == h["n_responses"] == len(rows)
    assert moved > 0 and off > 0 and len(strict_calls) == 4      # the registered function did the relabelling
    # stratum G0: the registered labels, without the relabelling
    seed = se.seed_of(29, 5)
    r = se.replicate(toy.ctx, 29, 5, 150)
    frame, _ = h1_calls[-1]
    rows, _ = se.simulate_cell(toy.ctx, toy.ctx["cells"][29], seed)
    assert len(strict_calls) == 4 and frame["label"].tolist() == rows["label"].tolist()
    assert frame["decoy_match"].tolist() == rows["decoy_match"].tolist()
    h = real_h1(rows, n_boot=150, seed=seed)
    assert r["estimate"] == h["delta"] and r["fired"] == bool(h["ci_lo"] > 0)
    assert set(rows["atom_id"]) == set(t.index[t["g0"]])


def test_events_and_the_registered_decision_on_e1(toy):
    nan = float("nan")
    assert se.fired(se.DECISION, 0.01, 0.05, 0.02) and se.fired(se.DECISION, 0.01, 0.05, 0.025)
    assert not se.fired(se.DECISION, 0.01, 0.05, 0.0251)        # an interval above zero alone does not decide E1
    assert not se.fired(se.DECISION, -0.01, 0.05, 0.001) and not se.fired(se.DECISION, 0.0, 0.05, 0.001)
    assert se.fired(se.ABOVE, 0.01, 0.05, 0.9) and not se.fired(se.ABOVE, 0.0, 0.05, 0.0)
    assert se.fired(se.BELOW, -0.05, -0.01, 0.9) and not se.fired(se.BELOW, -0.05, 0.0, 0.9)
    assert not se.fired(se.BELOW, 0.01, 0.05, 0.0) and not se.fired(se.ABOVE, -0.05, -0.01, 0.0)
    assert not any(se.fired(e, nan, nan, nan) for e in (se.DECISION, se.ABOVE, se.BELOW))
    assert not se.fired(se.DECISION, 0.01, 0.05, nan)
    with pytest.raises(ValueError):
        se.fired("other", 0.1, 0.2, 0.0)
    assert se.e1_decision(0.01, 0.02) and not se.e1_decision(0.01, 0.02, alpha=0.01)
    # the expression is the one of the registered code, and gives its verdict on synthetic outcome tables
    assert 'e1["supported"] = bool(e1["lo"] > 0 and e1["p_one_sided"] <= D["alpha"])' in inspect.getsource(
        ax.confirmatory)
    fz, seen = a7.small_frozen(n_items=24, n_families=16, n_guidelines=8), set()
    for foreign, seed in ((0.0, 1), (0.40, 2)):
        _, out = a7.extension_tables(fz=fz, models="core", seed=seed, foreign=foreign, decoy=0.05, error=0, pending=0)
        e1 = ax.confirmatory(out, toy.D, n_boot=60, seed=7)["E1"]
        assert se.e1_decision(e1["lo"], e1["p_one_sided"], toy.D["alpha"]) is e1["supported"]
        seen.add(e1["supported"])
    assert seen == {True, False}
    assert se.EVENTS[se.EXTENSION][se.DECISION] == "lo > 0 and p_one_sided <= 0.025"


def test_replicate_is_a_function_of_cell_and_number(toy, monkeypatch):
    def drop(r):
        return {k: v for k, v in r.items() if k not in ("seconds", "finished")}

    a, b = se.replicate(toy.ctx, 2, 4, 100), se.replicate(toy.ctx, 2, 4, 100)
    assert drop(a) == drop(b) and a["seed"] == 20261223 + 200000 + 4 and a["cell"] == 2 and a["rep"] == 4
    assert set(a) == {"cell", "rep", "seed", "n_boot", "estimate", "lo", "hi", "p_one_sided", "fired", "above",
                      "below", "method", "n_clusters", "n_rows", "seconds", "finished"}
    assert se.replicate(toy.ctx, 2, 5, 100)["estimate"] != a["estimate"]
    assert se.replicate(toy.ctx, 3, 4, 100)["estimate"] != a["estimate"]        # the guideline generator, other seed
    json.dumps(a)                                                # a replicate goes into the checkpoint as JSON
    assert a["seconds"] > 0 and a["finished"][:4] == "2026" or a["finished"][:2] == "20"
    monkeypatch.setattr(se, "_CTX", None)
    with pytest.raises(RuntimeError):
        se.work((2, 4, 100))
    se.init_worker(toy.ctx)
    assert drop(se.work((2, 4, 100))) == drop(a)


# ------------------------------------------------------------------ the generator against known moments
@pytest.fixture(scope="module")
def n1_studies(toy):
    """150 simulated studies of the invented structure under N1 (family generator, nine core models). Per study: the
    developer-balanced mean of the strict outcome on each item set, the label-4 rate of each model and the
    decoy-match rate. No interval is computed."""
    cell, core = toy.ctx["cells"][2], list(toy.D["core"])
    w, t = ax.weights(core, toy.D["developer"]), toy.design.items
    out = []
    for rep in range(150):
        rows, z = se.simulate_cell(toy.ctx, cell, se.seed_of(2, rep))
        f = pd.DataFrame({"model": rows["model"].to_numpy(), "atom_id": rows["atom_id"].to_numpy(),
                          "y": se.extension_outcome(toy.ctx, rows, z), "l4": rows["label"].to_numpy() == 4,
                          "dm": rows["decoy_match"].to_numpy(bool)})
        rec = {"dm": f["dm"].mean()}
        for name in ("h1", "c2", "c3", "clean", "ambiguous"):
            per = f[f["atom_id"].isin(t.index[t[name]])].groupby("model")["y"].mean()
            rec[name] = sum(w[m] * per[m] for m in core)
        rec |= {f"l4_{m}": v for m, v in f.groupby("model")["l4"].mean().items()}
        out.append(rec)
    return pd.DataFrame(out)


def _off(x: pd.Series, want: float) -> float:
    """Distance of the mean from `want` in Monte Carlo standard errors."""
    return abs(float(x.mean()) - want) / (float(x.std(ddof=1)) / math.sqrt(len(x)))


def test_generator_moments_under_random_answers(toy, n1_studies):
    """Addendum, 'Tests of the simulator': the simulated mean equals factor x p x sum of w_m rho_m."""
    t, core = toy.design.items, list(toy.D["core"])
    factor = sp.handicap(toy.partition)["factor"]
    by = {(r.line.name, r.kind): r for r in toy.design.rows}
    for name, f in (("h1", factor["all"]), ("clean", factor[sp.CLEAN]), ("ambiguous", factor[sp.AMBIGUOUS])):
        assert _off(n1_studies[name], f * 0.05 * 1.09) <= 4, name
    for name, row in (("h1", by[("registered", se.N1)]), ("c2", by[("c2", se.N1)]), ("c3", by[("c3", se.N1)]),
                      ("ambiguous", by[("ambiguous", se.N1)])):
        assert _off(n1_studies[name], row.expected) <= 4, name   # the expectation that the table uses
    assert by[("registered", se.N1)].expected == pytest.approx(factor["all"] * 0.05 * 1.09, abs=1e-12)
    # a wrong sign or a missing handicap would be far away
    assert _off(n1_studies["ambiguous"], 0.0) > 6 and _off(n1_studies["ambiguous"], -by[("ambiguous", se.N1)].expected) > 6
    # each model has its multiplier, in the order in which the models are passed
    base = float((0.05 + (t["k"] - 1) * 0.05).mean())
    for m, rho in zip(core, se.multipliers(core)):
        assert _off(n1_studies[f"l4_{m}"], rho * base) <= 4, m
    assert _off(n1_studies[f"l4_{core[0]}"], 1.3 * base) > 6 and _off(n1_studies[f"l4_{core[-1]}"], 0.7 * base) > 6
    assert _off(n1_studies["dm"], 0.05) <= 4                     # decoy matches: 0.05 x the mean multiplier 1.00


def test_generator_moments_of_the_main_study_lines(toy):
    """Three models, N1: the strict Δ of the ambiguous and of the clean items, and the registered Δ (no relabelling)
    of stratum G0, each the pooled mean over the answers."""
    t = toy.design.items
    cell = dict(toy.ctx["cells"][27], items=frozenset(t.index))
    rec = []
    for rep in range(120):
        rows, z = se.simulate_cell(toy.ctx, cell, se.seed_of(27, rep))
        x = {}
        for name, strict in (("ambiguous", True), ("clean", True), ("g0", False)):
            keep = rows["atom_id"].isin(t.index[t[name]]).to_numpy()
            f = se.main_frame(toy.ctx, dict(cell, strict=strict), rows[keep], z[keep])
            x[name] = float((f["label"].eq(4).astype(float) - f["k_foreign"] * f["decoy_match"].astype(float)).mean())
        rec.append(x)
    rec = pd.DataFrame(rec)
    by = {(r.line.name, r.kind): r for r in toy.design.rows}
    assert _off(rec["ambiguous"], by[("main_ambiguous", se.N1)].expected) <= 4
    assert _off(rec["ambiguous"], 0.0) > 6
    assert _off(rec["clean"], 0.0) <= 4 and _off(rec["g0"], 0.0) <= 4


# ------------------------------------------------------------------ a null scenario on a small run
@pytest.fixture(scope="module")
def boundary_runs(toy):
    """240 simulated studies at the boundary of the E1 rule on the invented structure (cell 0), 200 resamples."""
    return [se.replicate(toy.ctx, 0, rep, 200) for rep in range(240)]


def test_null_scenario_rejects_near_the_level(toy, boundary_runs):
    n = len(boundary_runs)
    k, above, below = (sum(r[c] for r in boundary_runs) for c in ("fired", "above", "below"))
    mc = math.sqrt(se.NOMINAL * (1 - se.NOMINAL) / n)            # Monte Carlo standard error of a rate of 0.025
    assert k / n <= se.NOMINAL + 3 * mc and above / n <= se.NOMINAL + 3 * mc and below / n <= se.NOMINAL + 3 * mc
    assert k <= above and above + below > 0                      # the decision needs the interval; intervals do miss
    est = pd.Series([r["estimate"] for r in boundary_runs])
    assert _off(est, 0.0) <= 3                                   # the check the run itself makes at a boundary
    rows = {r["rep"]: r for r in boundary_runs}
    assert sorted(rows) == list(range(n)) and {r["method"] for r in boundary_runs} == {"conservative"}
    lo, hi = se.qs.cp(k, n)
    assert se.verdict(lo, hi) != "above"


def test_power_cell_declares_an_excess_far_more_often(toy, boundary_runs):
    runs = [se.replicate(toy.ctx, 5, rep, 200) for rep in range(30)]
    null = sum(r["fired"] for r in boundary_runs) / len(boundary_runs)
    power = sum(r["fired"] for r in runs) / len(runs)
    assert power > 0.3 and power > 5 * null
    assert sum(r["above"] for r in runs) >= sum(r["fired"] for r in runs)
    assert _off(pd.Series([r["estimate"] for r in runs]), 0.06) <= 4          # the true Δ of the cell is 0.06


# ------------------------------------------------------------------ replicates -> the table (invented replicates)
def _exact(k: int, n: int) -> tuple[float, float]:
    ci = stats.binomtest(k, n).proportion_ci(confidence_level=0.95, method="exact")
    return float(ci.low), float(ci.high)


def test_summarise_counts_rates_and_exact_intervals(toy, registered_rows):
    rows = registered_rows
    assert len(rows) == 30 and all(tuple(r) == se.COLUMNS for r in rows) and [r["cell"] for r in rows] == list(range(30))
    fire = {0: 80, 1: 50, 2: 20, 3: 50, 4: 300, 5: 450, 6: 62, 24: 824, 25: 700, 27: 1200, 29: 301, 23: 420, 26: 333}
    for r in rows:
        n = 2000 if r["kind"] in se.NULL_KINDS else 500
        k = fire.get(r["cell"], 0)
        assert (r["replicates"], r["count"]) == (n, k) and r["rate"] == k / n
        lo, hi = _exact(k, n)                                    # the exact binomial interval, from another library
        assert r["lo"] == pytest.approx(lo, abs=1e-9) and r["hi"] == pytest.approx(hi, abs=1e-9)
        if r["cell"] <= 5:                                       # the E1 rule: the interval-only rate beside the size
            lo2, hi2 = _exact(k + 3, n)
            assert r["count_interval_only"] == k + 3 and r["rate_interval_only"] == (k + 3) / n
            assert (r["lo_interval_only"], r["hi_interval_only"]) == pytest.approx((lo2, hi2), abs=1e-9)
            assert r["event"] == "lo > 0 and p_one_sided <= 0.025"
        else:
            assert [r[c] for c in se.COLUMNS if c.endswith("_interval_only")] == [None] * 4
        assert r["mean_estimate"] == pytest.approx(r["expected_delta"], abs=1e-12) and r["mean_within_3_mcse"]
        assert r["mcse"] == pytest.approx(math.sqrt(1e-4 * n / (n - 1)) / math.sqrt(n), rel=1e-9)
        assert (r["true_delta"] is None) == (r["kind"] in se.NULL_KINDS)
        assert r["run"] == se.RUN_REGISTERED and r["n_boot"] == 10_000 and r["base_seed"] == 20261223
        assert r["machine_seconds"] == pytest.approx(0.5 * n) and r["interval_methods"] == f"conservative={n}"
        assert r["first_finished"] == r["last_finished"] == STAMP and r["fingerprint"] == "f" * 64
    by = {r["cell"]: r for r in rows}
    d = {(x.line.name, x.kind): x for x in toy.design.rows}
    assert by[0]["items"] == by[1]["items"] == 90 and by[11]["items"] == d[("c2", se.BOUNDARY)].n_items
    assert by[5]["true_delta"] == 0.06 and by[5]["foreign_parameter"] == d[("registered", se.POWER06)].foreign
    assert by[24]["event"] == "hi < 0" and by[27]["event"] == "ci_hi < 0" and by[29]["event"] == "ci_lo > 0"
    assert by[6]["event"] == "lo > 0" and (by[0]["generator"], by[1]["generator"]) == ("family", "guideline")
    assert (by[0]["models"], by[26]["models"], by[0]["n_models"], by[26]["n_models"]) == ("nine", "three", 9, 3)


def test_sentences_follow_the_exact_interval_against_the_level(toy, registered_rows):
    by = {r["cell"]: r for r in registered_rows}
    boundary, n1 = se.NULL_TEXT[se.BOUNDARY], se.NULL_TEXT[se.N1]
    assert _exact(80, 2000)[0] > 0.025 and _exact(20, 2000)[1] < 0.025 and _exact(50, 2000)[0] < 0.025 < \
        _exact(50, 2000)[1] and _exact(62, 2000)[0] < 0.025
    assert by[0]["sentence"] == f"the rule declared an excess too often when {boundary}"
    assert by[1]["sentence"] == by[3]["sentence"] == by[6]["sentence"] == se.SENT_INCLUDES
    assert by[2]["sentence"] == f"conservative when {n1}"
    assert by[7]["sentence"] == f"conservative when {boundary}" and by[21]["sentence"] == f"conservative when {boundary}"
    assert "[null]" not in "".join(r["sentence"] or "" for r in registered_rows)
    # printed beside E1: the E1 rule at its boundary only, and only when the interval is above the level
    assert [r["cell"] for r in registered_rows if r["beside_e1"]] == [0]
    too_often = fake_table(toy.design, fire={1: 90, 2: 90, 6: 90, 11: 90, 21: 90})
    assert [r["cell"] for r in too_often if r["beside_e1"]] == [1]
    assert {r["cell"]: r["sentence"] for r in too_often if r["cell"] in (2, 6)} == {
        2: f"the rule declared an excess too often when {n1}", 6: f"the rule declared an excess too often when {boundary}"}
    # the lines for the ambiguous part and the power lines carry no sentence
    silent = [r["cell"] for r in registered_rows if r["sentence"] is None]
    assert silent == [4, 5, 10, 15, 20, 23, 24, 25, 26, 27, 28, 29]
    assert se.verdict(0.0251, 0.04) == "above" and se.verdict(0.01, 0.0249) == "below"
    assert se.verdict(0.025, 0.04) == "includes" and se.verdict(0.01, 0.025) == "includes"
    # a check of the code prints no sentence: the sentences name 2,000 replicates
    check = fake_table(toy.design, se.Settings(10_000, 100, 20), fire={0: 30})
    assert {r["run"] for r in check} == {se.RUN_CHECK} and not any(r["sentence"] or r["beside_e1"] for r in check)
    assert {r["run"] for r in fake_table(toy.design, se.Settings(500, 2000, 500))} == {se.RUN_CHECK}


def test_simulator_check_stops_on_a_null_cell_only(toy):
    rows = fake_table(toy.design, shift={3: 0.5, 5: 0.5})
    assert [r["cell"] for r in rows if not r["mean_within_3_mcse"]] == [3, 5]
    assert [r["cell"] for r in se.failed_checks(rows)] == [3]    # a power cell is compared, it does not stop the run
    assert se.failed_checks(fake_table(toy.design, shift={5: 0.5, 29: -0.5})) == []
    small = fake_table(toy.design, shift={0: 0.0006})            # MCSE = 0.01 / sqrt(1999): 2.7 MCSE is inside
    assert small[0]["mean_within_3_mcse"] and abs(small[0]["mean_estimate"]) > 2.5 * small[0]["mcse"]
    wide = fake_table(toy.design, shift={0: 0.0007})             # 3.1 MCSE is outside
    assert not wide[0]["mean_within_3_mcse"] and [r["cell"] for r in se.failed_checks(wide)] == [0]
    assert se.MCSE_LIMIT == 3.0
    with pytest.raises(se.Stopped):
        se.check_rows(wide, registered=True)                     # such a table gives no registry key
    with pytest.raises(se.Stopped):
        se.keys(wide)


def test_summarise_needs_exactly_the_replicates_of_the_settings(toy):
    s = se.Settings(300, 4, 2)
    reps = fake_reps(toy.design, s)
    assert len(se.summarise(toy.design, reps, s)) == 30
    wrong_seed = [dict(r, seed=r["seed"] + 1) if (r["cell"], r["rep"]) == (7, 1) else r for r in reps]
    nan = [dict(r, estimate=float("nan")) if (r["cell"], r["rep"]) == (7, 1) else r for r in reps]
    for bad in (reps[1:], [r for r in reps if (r["cell"], r["rep"]) != (29, 1)],
                reps + [dict(reps[0], rep=4)], wrong_seed, fake_reps(toy.design, s, n_boot=299), nan,
                fake_reps(toy.design, se.Settings(300, 2, 4))):
        with pytest.raises(se.Stopped):
            se.summarise(toy.design, bad, s)
    with pytest.raises(se.Stopped):                              # one replicate has no Monte Carlo standard error
        se.summarise(toy.design, fake_reps(toy.design, se.Settings(300, 1, 1)), se.Settings(300, 1, 1))


# ------------------------------------------------------------------ the CSV file
def _edit(data: bytes, cell: int, column: str, value: str) -> bytes:
    lines = data.decode("utf-8").split("\n")
    import csv
    import io

    rows = list(csv.reader(io.StringIO(data.decode("utf-8"), newline="")))
    rows[cell + 1][se.COLUMNS.index(column)] = value
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    assert len(lines) == 32
    return buf.getvalue().encode("utf-8")


def test_csv_round_trip_and_checks(toy, registered_rows, tmp_path):
    data = se.table_csv(registered_rows)
    assert b"\r" not in data and data.endswith(b"\n") and data.count(b"\n") == 31
    assert data.split(b"\n")[0].decode() == ",".join(se.COLUMNS) and len(se.COLUMNS) == 40
    back = se.read_table(data)
    assert back == registered_rows and se.table_csv(back) == data          # every number reads back exactly
    assert _edit(data, 3, "count", "50") == data                           # the editing helper changes nothing else
    (tmp_path / "t.csv").write_bytes(data)
    assert se.read_table(tmp_path / "t.csv", registered=True) == registered_rows
    for cell, column, value in ((3, "count", "51"), (3, "rate", "0.5"), (3, "lo", "0.001"), (0, "replicates", "1999"),
                                (0, "count_interval_only", "79"), (6, "count_interval_only", "62"),
                                (0, "sentence", se.SENT_INCLUDES), (1, "sentence", ""), (1, "beside_e1", "yes"),
                                (4, "true_delta", ""), (2, "true_delta", "0.01"), (9, "generator", "family"),
                                (9, "rule", "Companion 1"), (9, "event", "hi < 0"), (12, "items", "17"),
                                (12, "foreign_parameter", "0.07"), (12, "scenario", "N1, interior null"),
                                (5, "heading", "x"), (5, "run", se.RUN_CHECK), (5, "n_boot", "100"),
                                (5, "base_seed", "1"), (8, "mean_within_3_mcse", "no"), (8, "cell", "9"),
                                (8, "count", "x"), (8, "models", "three"), (29, "replicates", "2000")):
        with pytest.raises(se.Stopped):
            se.read_table(_edit(data, cell, column, value))
    lines = data.split(b"\n")
    for bad in (b"\n".join(lines[:-2]) + b"\n", b"\n".join([lines[0], lines[2], lines[1], *lines[3:]]),
                data.replace(b"cell,cells", b"cells,cell", 1), b"\xff\xfe", b"", data + lines[5] + b"\n",
                data.replace(se.RUN_REGISTERED.encode(), se.RUN_CHECK.encode())):
        with pytest.raises(se.Stopped):
            se.read_table(bad)
    # a check of the code reads as a table, and is refused where the registered table is needed
    check = se.table_csv(fake_table(toy.design, se.Settings(10_000, 100, 20), fire={0: 30}))
    assert {r["run"] for r in se.read_table(check)} == {se.RUN_CHECK}
    with pytest.raises(se.Stopped):
        se.read_table(check, registered=True)
    with pytest.raises(se.Stopped):                              # a check cannot be relabelled either
        se.read_table(check.replace(se.RUN_CHECK.encode(), se.RUN_REGISTERED.encode()))


def test_modules_that_read_the_table_find_their_lines(toy, registered_rows, tmp_path):
    p = tmp_path / "size_extension.csv"
    p.write_bytes(se.table_csv(registered_rows))
    ext = sp.size_lines(sp.read_size_table(p), sp.EXTENSION)
    true = ext["power"].pop("true_delta")                        # read with the default float parser of pandas
    assert ext["power"] == {"cell": 23, "count": 420, "replicates": 500, "rate": 0.84}
    assert true == pytest.approx(registered_rows[23]["true_delta"], abs=1e-12)
    assert (ext["x"]["count"], ext["x_guideline"]["count"]) == (824, 700)
    main = sp.size_lines(sp.read_size_table(p), sp.MAIN)
    assert (main["power"]["count"], main["x"]["count"], main["x_guideline"]["count"]) == (333, 1200, 0)
    assert main["power"]["true_delta"] == pytest.approx(registered_rows[26]["true_delta"], abs=1e-12)
    g0 = cd.g0_power(cd.read_csv(p))
    assert (g0["cell"], g0["count"], g0["replicates"]) == (29, 301, 500)
    assert g0["true_delta"] == pytest.approx(registered_rows[29]["true_delta"], abs=1e-12)
    assert (g0["lo"], g0["hi"]) == pytest.approx((registered_rows[29]["lo"], registered_rows[29]["hi"]))
    # a check of the code is not taken for the table by either module: its numbers of replicates are not the fixed ones
    p.write_bytes(se.table_csv(fake_table(toy.design, se.Settings(10_000, 100, 25), fire={23: 20, 29: 20})))
    for study in (sp.EXTENSION, sp.MAIN):
        with pytest.raises(sp.Stopped):
            sp.size_lines(sp.read_size_table(p), study)
    with pytest.raises(cd.Stopped):
        cd.g0_power(cd.read_csv(p))


# ------------------------------------------------------------------ the printed table and the registry keys
def test_filled_table_has_the_layout_of_section_3(toy, registered_rows, draft):
    open_rows, filled = se.addendum_rows(), se.addendum_rows(registered_rows)
    assert len(filled) == len(open_rows) == 19 and {len(r) for r in filled} == {10}
    for a, b in zip(open_rows, filled):                          # cells, rule, models, decoy rate and replicates
        assert (a[0], a[1], a[2], a[6], a[7]) == (b[0], b[1], b[2], b[6], b[7])
    def cell(k, n):
        lo, hi = _exact(k, n)
        return f"{k / n:.3f} ({lo:.3f} to {hi:.3f})"

    assert filled[0][8:] == (f"{cell(80, 2000)}; {cell(83, 2000)}", f"{cell(50, 2000)}; {cell(53, 2000)}")
    assert filled[2][8:] == (f"{cell(300, 500)}; {cell(303, 500)}", "not run")
    assert filled[4][8:] == (cell(62, 2000), cell(0, 2000))
    assert filled[15][8:] == (f"{cell(824, 2000)}; 824 of 2,000", f"{cell(700, 2000)}; 700 of 2,000")
    assert filled[17][8:] == (f"{cell(1200, 2000)}; 1,200 of 2,000", f"{cell(0, 2000)}; 0 of 2,000")
    assert filled[18][8:] == (cell(301, 500), "not run")
    assert [r[9] == "not run" for r in filled] == [len(c) == 1 for _, _, c in se.LAYOUT]
    assert filled[0][3] == "90" and filled[0][4] == "boundary" and filled[1][4] == "N1, interior null"
    assert filled[3][4] == "power, true strict E1 of 0.06" and filled[0][5] == f"{registered_rows[0]['foreign_parameter']:.5f}"
    assert filled[1][5] == "0.05" and filled[2][5] == "0.10"
    assert "[" not in "".join("".join(r) for r in filled)        # no bracket is left open
    text = se.addendum_markdown(registered_rows)
    assert text.startswith(f"{se.TITLE}. {se.FILL}\n") and se.RUN_CHECK.upper() not in text
    assert text.count("\n| ") == 20 and "| " + " | ".join(se.HEADER) + " |" in text
    assert "Below the table: B = 10,000; machine time 6.7 process-hours; date of the run 2026-12-24; " in text
    assert "Thirty cells: 22 null cells with 2,000 replicates and 8 power cells with 500, 48,000 replicates in all." \
        in text
    assert text.count("printed beside E1") == 1 and "- cell 0 (E1 as registered; boundary; generator clusters: " \
        "family): the rule declared an excess too often when the expected strict Δ on the rule's items is zero; " \
        "printed beside E1" in text
    assert text.count("\n- cell ") == 18 and text.rstrip().endswith("of its expectation: every cell.")
    assert "not in cells [3, 5]" in se.addendum_markdown(fake_table(toy.design, shift={3: 0.5, 5: 0.5}))
    # a check of the code says so in its first line, with its own numbers of replicates
    check = se.addendum_markdown(fake_table(toy.design, se.Settings(10_000, 100, 20), fire={0: 30}))
    assert check.startswith("CHECK OF THE CODE: NOT THE TABLE OF ADDENDUM 7 (100 replicates per null cell, 20 per "
                            "power cell, B = 10,000). No number below is a result.\n")
    assert "22 null cells with 100 replicates and 8 power cells with 20, 2,360 replicates in all" in check
    assert "\n- cell " not in check and "machine time 19.7 process-minutes" in check
    assert se.machine_time_text(3599) == "60.0 process-minutes" and se.machine_time_text(3600) == "1.0 process-hours"
    assert se.run_date_text(STAMP, "2026-12-25T01:00:00+07:00") == "2026-12-24 to 2026-12-25"
    assert se.registered_seconds(fake_table(toy.design, se.Settings(10_000, 100, 20), seconds=2.0)) == \
        pytest.approx(2.0 * 48_000)


def test_registry_rows_of_a_registered_table(toy, registered_rows):
    K = se.keys(registered_rows)
    names = se.key_names()
    assert list(K.rows) == names and len(names) == len(set(names)) and all(k.startswith("size.e1.") for k in names)
    n_gen = sum(len(c) for _, _, c in se.LAYOUT)
    assert len(names) == 11 + 4 * 19 + 3 * n_gen + 3 * 6 + 18 + 1
    v = {k: r[0] for k, r in K.rows.items()}
    disp = {k: r[1] for k, r in K.rows.items()}
    assert (v["size.e1.n_cells"], v["size.e1.n_null_cells"], v["size.e1.n_power_cells"]) == (30, 22, 8)
    assert (v["size.e1.n_replicates"], v["size.e1.replicates_null"], v["size.e1.replicates_power"]) == (48_000, 2000,
                                                                                                         500)
    assert v["size.e1.n_boot"] == 10_000 and disp["size.e1.n_boot"] == "10.000"
    assert (disp["size.e1.multiplier_nine"], disp["size.e1.multiplier_three"]) == ("1,09", "1,00")
    assert disp["size.e1.machine_hours"] == "6,7" and v["size.e1.date"] == "2026-12-24"
    b = "size.e1.registered.boundary"
    lo, hi = _exact(80, 2000)
    assert (v[f"{b}.family.count"], v[f"{b}.family.rate"], disp[f"{b}.family.rate"]) == (80, 0.04, "0,040")
    assert v[f"{b}.family.ci"] == [round(lo, 4), round(hi, 4)] and v[f"{b}.family.interval_count"] == 83
    assert v[f"{b}.guideline.count"] == 50 and v[f"{b}.family.sentence"].startswith("the rule declared an excess")
    assert v[f"{b}.n_items"] == 90 and v[f"{b}.replicates"] == 2000 and v[f"{b}.expected_delta"] == 0.0
    assert v["size.e1.registered.power06.true_delta"] == 0.06 and disp["size.e1.registered.power06.true_delta"] == "0,0600"
    assert v["size.e1.ambiguous.n1.family.count"] == 824 and "size.e1.ambiguous.n1.family.sentence" not in v
    assert "size.e1.registered.power.guideline.count" not in v and "size.e1.c1.boundary.family.interval_count" not in v
    assert v["size.e1.g0.power.family.count"] == 301 and v["size.e1.main_ambiguous.n1.guideline.count"] == 0
    assert v[se.TOO_OFTEN_KEY] == "yes"
    assert se.keys(fake_table(toy.design, fire={0: 50, 1: 50})).rows[se.TOO_OFTEN_KEY][0] == "no"
    assert se.keys(fake_table(toy.design, fire={1: 90})).rows[se.TOO_OFTEN_KEY][0] == "yes"       # either generator
    assert all(note.startswith(se.NOTE) for _, _, note in K.rows.values())
    with pytest.raises(se.Stopped):                              # a check of the code gives no registry row
        se.keys(fake_table(toy.design, se.Settings(10_000, 100, 20)))
    with pytest.raises(se.Stopped):
        se.keys(registered_rows[:-1])


# ------------------------------------------------------------------ the driver: `simulate` and `table`
@pytest.fixture()
def drv():
    return a7.load_driver(NAME)


def _plain_root(tmp: Path, toy) -> Path:
    """A folder with the three input files at their places and nothing else (no record, no hash list)."""
    for rel, data in toy.files.items():
        p = tmp / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    return tmp


def _no_put(monkeypatch):
    def refuse(*a, **k):
        raise AssertionError("simulate must not write a registry key")

    monkeypatch.setattr(numbers, "put", refuse)


def test_simulate_writes_a_check_table_and_no_key(toy, drv, tmp_path, monkeypatch, capsys):
    before = a7.real_registry_sha256()
    root, out = _plain_root(tmp_path / "root", toy), tmp_path / "o" / "check.csv"
    _no_put(monkeypatch)
    monkeypatch.setattr(se, "MCSE_LIMIT", 1e9)                   # three replicates per cell: the check cannot be judged
    argv = ["simulate", "--workers", "1", "--out", str(out)]
    assert drv.main(argv, root=root, fz=toy.fz, stated=toy.stated, settings=SMALL) == 0
    said = capsys.readouterr().out
    rows = se.read_table(out)
    assert {r["run"] for r in rows} == {se.RUN_CHECK} and se.settings_of(rows) == SMALL
    assert "CHECK OF THE CODE: NOT THE TABLE OF ADDENDUM 7" in said and "LỆCH" not in said
    assert not (root / se.SIZE_TABLE).exists() and not (root / "results").exists() and a7.read_registry(root) == {}
    assert not (root / drv.CHECKPOINT).exists()
    ck = out.with_name("check.csv.reps.jsonl")
    reps = [json.loads(x) for x in ck.read_text(encoding="utf-8").splitlines()]
    assert len(reps) == N_SMALL and {r["fp"] for r in reps} == {rows[0]["fingerprint"]} and {r["n_boot"] for r in reps} == {120}
    assert sorted((r["cell"], r["rep"]) for r in reps) == se.jobs(toy.design, SMALL)
    for r in reps[:3] + reps[-3:]:                               # each is the replicate of its cell and number
        again = se.replicate(toy.ctx, r["cell"], r["rep"], 120)
        assert (again["estimate"], again["lo"], again["hi"], again["fired"]) == (r["estimate"], r["lo"], r["hi"],
                                                                                 r["fired"])
    by = {(r["cell"], r["rep"]): r for r in reps}
    for x in rows:
        mine = [by[(x["cell"], i)] for i in range(x["replicates"])]
        assert len(mine) == (3 if x["kind"] in se.NULL_KINDS else 2) and x["count"] == sum(r["fired"] for r in mine)
        assert x["mean_estimate"] == pytest.approx(sum(r["estimate"] for r in mine) / len(mine), abs=1e-15)
    # a second run takes every replicate from the checkpoint and writes the same bytes
    first = out.read_bytes()

    def no_run(*a, **k):
        raise AssertionError("a finished replicate was run again")

    monkeypatch.setattr(se, "replicate", no_run)
    assert drv.main(argv, root=root, fz=toy.fz, stated=toy.stated, settings=SMALL) == 0
    assert out.read_bytes() == first and f"đã có {N_SMALL}" in capsys.readouterr().out
    # other settings: another fingerprint, nothing is reused
    with pytest.raises(AssertionError, match="run again"):
        drv.main(argv, root=root, fz=toy.fz, stated=toy.stated, settings=se.Settings(121, 3, 2))
    # --inputs: the three files by name from a folder
    folder = tmp_path / "in"
    folder.mkdir()
    for rel, data in toy.files.items():
        (folder / Path(rel).name).write_bytes(data)
    assert drv.main([*argv, "--inputs", str(folder)], root=tmp_path / "empty", fz=toy.fz, stated=toy.stated,
                    settings=SMALL) == 0
    assert out.read_bytes() == first                             # the same files, so the same fingerprint
    assert capsys.readouterr().out.count("CHECK OF THE CODE") == 1
    assert drv.main(["table", "--table", str(out)]) == 0
    assert capsys.readouterr().out.strip() == se.addendum_markdown(rows).strip()
    assert a7.real_registry_sha256() == before


def test_simulate_stops_without_a_table_when_a_check_fails(toy, drv, tmp_path, monkeypatch, capsys):
    root, out = _plain_root(tmp_path / "root", toy), tmp_path / "check.csv"
    _no_put(monkeypatch)
    monkeypatch.setattr(se, "MCSE_LIMIT", 0.0)                   # no cell can pass
    assert drv.main(["simulate", "--workers", "1", "--out", str(out)], root=root, fz=toy.fz, stated=toy.stated,
                    settings=SMALL) == 1
    said = capsys.readouterr().out
    assert not out.exists() and "KHÔNG GHI BẢNG" in said and "<-- ngoài 3 MCSE" in said
    assert len(out.with_name("check.csv.reps.jsonl").read_text(encoding="utf-8").splitlines()) == N_SMALL


def test_simulate_refusals(toy, drv, tmp_path, monkeypatch, capsys):
    root = _plain_root(tmp_path / "root", toy)
    _no_put(monkeypatch)

    def no_run(*a, **k):
        raise AssertionError("nothing may be simulated here")

    monkeypatch.setattr(se, "replicate", no_run)
    kw = {"root": root, "fz": toy.fz, "stated": toy.stated}
    with pytest.raises(se.Stopped):                              # a check of the code never goes to the official file
        drv.main(["simulate", "--workers", "1"], settings=SMALL, **kw)
    with pytest.raises(se.Stopped):
        drv.main(["simulate", "--check", "0.05"], **kw)
    with pytest.raises(se.Stopped):
        drv.main(["simulate", "--check", "0.05", "--out", se.SIZE_TABLE], **kw)
    with pytest.raises(se.Stopped):                              # nor a run on files from another folder
        drv.main(["simulate", "--inputs", str(root / "data" / "interim" / "addendum7")], **kw)
    for bad in ("0", "1", "1.5", "-0.1"):
        with pytest.raises(se.Stopped):
            drv.main(["simulate", "--check", bad, "--out", str(tmp_path / "x.csv")], **kw)
    # --check keeps B and scales the replicates; --dry-run writes nothing
    assert drv.main(["simulate", "--check", "0.05", "--out", str(tmp_path / "x.csv"), "--dry-run"], **kw) == 0
    said = capsys.readouterr().out
    assert "B = 10,000; 100 lần lặp mỗi ô giả thuyết không, 25 mỗi ô công suất" in said and "--dry-run" in said
    assert "2,400 lần lặp" in said and not (tmp_path / "x.csv").exists()
    assert not (tmp_path / "x.csv.reps.jsonl").exists()
    # the numbers the addendum prints are compared before anything runs: a toy is not the frozen item set
    assert drv.main(["simulate", "--out", str(tmp_path / "y.csv")], root=root, fz=toy.fz, settings=SMALL) == 1
    said = capsys.readouterr().out
    assert "LỆCH so với Addendum 7" in said and "KHÔNG CHẠY" in said and not (tmp_path / "y.csv").exists()
    # a missing input file names the command that writes it
    (root / se.STRATA).unlink()
    with pytest.raises(se.Stopped, match="conflict_doubt.py audit"):
        drv.main(["simulate", "--out", str(tmp_path / "z.csv")], settings=SMALL, **kw)
    assert list(tmp_path.glob("*.csv")) == [] and not (root / "results").exists() and not (root / "logs").exists()


def test_no_option_changes_the_number_of_resamples(drv):
    for argv in (["simulate", "--n-boot", "100"], ["simulate", "--boot", "100"], ["simulate", "-B", "100"],
                 ["simulate", "--replicates", "10"], ["simulate", "--seed", "1"], ["simulate", "--workers", "5"],
                 ["simulate", "--workers", "0"], ["keys", "--table", "x.csv"], ["keys", "--force"]):
        with pytest.raises(SystemExit) as e:
            drv.main(argv)
        assert e.value.code == 2
    tree = ast.parse(inspect.getsource(drv))
    options = {c.args[0].value for c in ast.walk(tree) if isinstance(c, ast.Call)
               and getattr(c.func, "attr", "") == "add_argument"}
    assert options == {"--out", "--inputs", "--workers", "--check", "--dry-run", "--table"}
    commands = {c.args[0].value for c in ast.walk(tree) if isinstance(c, ast.Call)
                and getattr(c.func, "attr", "") == "add_parser"}
    assert commands == {"simulate", "table", "keys"} and drv.MAX_WORKERS == 4 and drv.OUT == se.SIZE_TABLE


def _registered_checkpoint(drv, root: Path, toy, **kw) -> str:
    """A complete checkpoint of INVENTED replicates for the registered settings, so that the path of the official
    table is exercised without 48,000 simulated studies."""
    _, sha = drv._read_inputs(root, None)
    fp, _ = drv._fingerprint(sha, toy.struct, se.REGISTERED)
    ck = root / drv.CHECKPOINT
    ck.parent.mkdir(parents=True, exist_ok=True)
    reps = fake_reps(toy.design, se.REGISTERED, **kw)
    ck.write_bytes(("".join(json.dumps({**r, "fp": fp}) + "\n" for r in reps)).encode("utf-8") + b'{"cell": 0, "re')
    return fp


def test_official_table_is_written_once_and_never_replaced(toy, drv, tmp_path, monkeypatch, capsys):
    root = _plain_root(tmp_path / "root", toy)
    _no_put(monkeypatch)

    def no_run(*a, **k):
        raise AssertionError("every replicate is in the checkpoint")

    monkeypatch.setattr(se, "replicate", no_run)
    fp = _registered_checkpoint(drv, root, toy, fire={0: 80, 24: 824})
    kw = {"root": root, "fz": toy.fz, "stated": toy.stated}
    assert drv.main(["simulate", "--workers", "1"], **kw) == 0
    official = root / se.SIZE_TABLE
    rows = se.read_table(official, registered=True)
    said = capsys.readouterr().out
    assert rows[0]["fingerprint"] == fp and rows[0]["count"] == 80 and "CHECK OF THE CODE" not in said
    assert "bỏ qua 1 dòng" in said                               # the cut-off last line of the checkpoint
    assert a7.read_registry(root) == {} and "Chưa ghi khóa registry nào" in said
    first = official.read_bytes()
    assert drv.main(["simulate", "--workers", "1"], **kw) == 0 and official.read_bytes() == first    # the same bytes
    other = _edit(first, 0, "machine_seconds", "999.0")
    official.write_bytes(other)
    assert drv.main(["simulate", "--workers", "1"], **kw) == 1   # a table with other content is never replaced
    assert official.read_bytes() == other and "KHÔNG GHI" in capsys.readouterr().out


# ------------------------------------------------------------------ the gated command `keys`
def _root(tmp: Path, toy, table: bytes | None, *, filed: bool = True, inputs: bool = True) -> Path:
    files = dict(toy.files) if inputs else {}
    if table is not None:
        files[se.SIZE_TABLE] = table
    return a7.make_root(tmp, modules=[NAME], files=files, filed=filed)


def test_keys_refuses_without_the_filing_record(toy, drv, registered_rows, tmp_path, monkeypatch):
    before = a7.real_registry_sha256()
    table = se.table_csv(registered_rows)
    for name, kw in (("closed", {"table": table}), ("bare", {"table": None, "inputs": False})):
        root = _root(tmp_path / name, toy, filed=False, **kw)
        a7.temp_registry(monkeypatch, root)
        with pytest.raises(gate.Refused) as e:
            drv.main(["keys"], root=root, stated=toy.stated)
        assert e.value.gate == "filed"
        assert a7.read_registry(root) == {} and not (root / drv.RECORD).exists()
    assert a7.real_registry_sha256() == before


def test_keys_writes_the_registry_after_filing(toy, drv, registered_rows, tmp_path, monkeypatch, capsys):
    before = a7.real_registry_sha256()
    table = se.table_csv(registered_rows)
    root = _root(tmp_path / "filed", toy, table)
    a7.temp_registry(monkeypatch, root)
    assert drv.main(["keys"], root=root, stated=toy.stated) == 0
    reg = a7.read_registry(root)
    K = se.keys(registered_rows)
    assert sorted(reg) == sorted(se.key_names()) and list(K.rows) == se.key_names()
    for k, (value, display, note) in K.rows.items():
        assert (reg[k]["value"], reg[k]["display"], reg[k]["note"]) == (value, display, note)
    assert {x["source"] for x in reg.values()} == {"scripts/analysis/size_extension.py"}
    rec = json.loads((root / drv.RECORD).read_text(encoding="utf-8"))
    assert rec["table"]["sha256"] == gate.filing7.sha256(root / se.SIZE_TABLE) and set(rec["inputs"]) == set(se.INPUTS)
    assert sorted(rec["keys"]) == sorted(se.key_names()) and "AI agent" in rec["written_by"]
    assert rec["markdown"] == se.addendum_markdown(registered_rows)
    assert f"{len(reg)} khóa size.e1.*" in capsys.readouterr().out
    assert a7.real_registry_sha256() == before


def test_keys_refuses_a_table_that_is_not_the_filed_registered_one(toy, drv, registered_rows, tmp_path, monkeypatch):
    before = a7.real_registry_sha256()
    table = se.table_csv(registered_rows)

    def refused(root, error, stated=toy.stated):
        a7.temp_registry(monkeypatch, root)
        with pytest.raises(error) as e:
            drv.main(["keys"], root=root, stated=stated)
        assert a7.read_registry(root) == {} and not (root / drv.RECORD).exists()
        return e.value

    # the table or an input file is not in the hash list
    assert refused(_root(tmp_path / "a", toy, None), gate.Refused).gate == "hashes"
    assert refused(_root(tmp_path / "b", toy, table, inputs=False), gate.Refused).gate == "hashes"
    # the table changed after the hash list was written
    c = _root(tmp_path / "c", toy, table)
    (c / se.SIZE_TABLE).write_bytes(_edit(table, 0, "machine_seconds", "999.0"))
    assert refused(c, gate.Refused).gate == "hashes"
    d = _root(tmp_path / "d", toy, table)
    (d / se.PARTITION).write_bytes(toy.files[se.PARTITION] + b"\n")
    assert refused(d, gate.Refused).gate == "hashes"
    # a check of the code, filed by mistake
    check = se.table_csv(fake_table(toy.design, se.Settings(10_000, 100, 20), fire={0: 30}))
    assert "check of the code" in str(refused(_root(tmp_path / "e", toy, check), se.Stopped))
    # a table whose simulator check failed
    refused(_root(tmp_path / "f", toy, se.table_csv(fake_table(toy.design, shift={3: 0.5}))), se.Stopped)
    # a table of other input files than the filed ones
    other = make_toy(tmp_path / "toy2", seed=5)
    assert other.stated != toy.stated
    refused(_root(tmp_path / "g", toy, se.table_csv(fake_table(other.design))), drv.Mismatch)
    # the filed input files do not give the numbers that the addendum prints (here: an invented item set)
    refused(_root(tmp_path / "h", toy, table), drv.Mismatch, stated=None)
    assert a7.real_registry_sha256() == before


def test_keys_command_starts_with_the_gate(drv):
    src = inspect.getsource(drv)
    assert src.count("numbers.put(") == 1 and src.count("gate.require_filed(") == 1
    fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "cmd_keys")
    first = fn.body[0]
    assert isinstance(first, ast.Assign) and ast.unparse(first.value) == "gate.require_filed(root, need=[OUT, *se.INPUTS])"
    for name in ("cmd_simulate", "cmd_table"):                   # the other commands write no key and read no answer
        body = ast.unparse(next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == name))
        assert "numbers.put" not in body and "read_parquet" not in body and "data/runs" not in body
    mod = inspect.getsource(se)
    assert "numbers.put" not in mod and "read_parquet" not in mod and "data/runs" not in mod and "argparse" not in mod
    assert "except (gate.Refused, se.Stopped, Mismatch) as e:" in src and "analysis_extension" not in src + mod


# ------------------------------------------------------------------ switched off by default
@SLOW
def test_slow_design_on_the_frozen_atoms_gives_the_numbers_of_the_addendum(tmp_path):
    """Atoms only. Builds the three input files in a temporary folder with the commands of the modules that own
    them, then compares the design with the numbers that section 3 prints."""
    from vnsoc.analysis import build_frame as bf

    folder = tmp_path / "inputs"
    folder.mkdir()
    assert a7.load_driver("strict_partition").main(["partition", "--out", str(folder / Path(se.PARTITION).name)]) == 0
    assert a7.load_driver("e1_companions").main(["sets", "--out", str(folder / Path(se.SETS).name)]) == 0
    assert a7.load_driver("conflict_doubt").main(["audit", "--out", str(folder)]) == 0
    d = se.design(sp.read_partition(folder / Path(se.PARTITION).name), ec.read_sets(folder / Path(se.SETS).name),
                  cd.read_strata(folder / Path(se.STRATA).name), ax.design())
    assert se.stated_differences(d) == []
    se.check_structure(d.items, pa.structure_from_meta(bf.load_frozen().meta))
    assert [r[:8] for r in se.addendum_rows()] == [
        (se.cells_text(r.cells), r.line.label, se.NUMBER_WORDS[len(r.models)], str(r.n_items),
         se.scenario_text(r.line, r.kind, r.foreign, r.expected),
         se.OPEN_FOREIGN.format(x="0.14588") if r.kind == se.POWER06 else se.foreign_text(r.kind, r.foreign),
         "0.05", f"{se.replicates_of(r.kind, se.REGISTERED):,}") for r in d.rows]


@SLOW
def test_slow_null_cells_of_the_toy_with_more_replicates(toy):
    """600 simulated studies of the invented structure in each of three null cells, 1,000 resamples: the rate of the
    rule within three Monte Carlo standard errors above the level, the mean within three of its expectation."""
    for index in (0, 6, 21):
        runs = [se.replicate(toy.ctx, index, rep, 1000) for rep in range(600)]
        rate = sum(r["fired"] for r in runs) / len(runs)
        assert rate <= se.NOMINAL + 3 * math.sqrt(se.NOMINAL * (1 - se.NOMINAL) / len(runs)), (index, rate)
        assert _off(pd.Series([r["estimate"] for r in runs]), 0.0) <= 3, index


@SLOW
def test_slow_worker_processes_give_the_replicates_of_one_process(toy, drv):
    """Two worker processes (as `simulate --workers 2` starts them) against the same replicates run in this one."""
    todo = [(c, r) for c in (0, 7, 24, 27, 29) for r in range(3)]
    got: list[dict] = []
    drv._run(toy.ctx, todo, 100, 2, got.append)
    assert [(r["cell"], r["rep"]) for r in got] == todo
    for r in got:
        mine = se.replicate(toy.ctx, r["cell"], r["rep"], 100)
        assert {k: v for k, v in r.items() if k not in ("seconds", "finished")} == \
            {k: v for k, v in mine.items() if k not in ("seconds", "finished")}
