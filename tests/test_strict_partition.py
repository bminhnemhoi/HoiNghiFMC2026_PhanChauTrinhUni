"""Tests of S1 of Addendum 7, the strict rule as a partition (src/vnsoc/analysis/strict_partition.py and its driver
scripts/analysis/strict_partition.py). Written by an AI agent (Claude) on 24 December 2026; no person has checked
this code. Every answer frame here is synthetic (tests/addendum7_frames.py); no number in this file is a result.
The only real inputs are the frozen atoms (the partition uses no answer), entries of the registry that were already
reported, and the text of the addendum draft."""
from __future__ import annotations

import dataclasses
import io
import json
import math
import re
from types import SimpleNamespace

import addendum7_frames as a7
import numpy as np
import pandas as pd
import pytest

from vnsoc import grade as G
from vnsoc.analysis import addendum7_gate as gate
from vnsoc.analysis import build_frame as bf
from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import extension as ax
from vnsoc.analysis import sensitivity_m2 as sm
from vnsoc.analysis import strict_partition as sp
from vnsoc.match import atom_flags as af

DRAFT = a7.ROOT / "review" / "method_upgrade_2026-12-23" / "addendum7_draft_stored.md"
NB, SEED = 300, cf.BOOT_SEED
N_ITEMS, N_FAMILIES, N_GUIDELINES = 120, 80, 44
PART_KEYS = ("n_items", "n_answers", "delta", "ci", "rule", "verdict", "ci_guideline", "rule_guideline",
             "errata.n_items", "errata.delta", "errata.ci", "errata.rule")
MAIN_KEYS = sorted(
    ["sp.atoms.n_items", "sp.atoms.n_families_both", "sp.atoms.n_foreign_flagged", "sp.atoms.n_foreign_unflagged",
     "sp.atoms.decoy_weight_flagged", "sp.atoms.decoy_weight_unflagged", "sp.atoms.n_all_flagged",
     "sp.atoms.n_all_flagged_keep_decoy", "sp.atoms.factor_all", "sp.atoms.factor_clean",
     "sp.atoms.factor_ambiguous", "sp.n_models"]
    + [f"sp.atoms.{p}.{k}" for p in ("clean", "ambiguous")
       for k in ("n_items", "n_families", "n_guidelines", "n_items_errata")]
    + [f"sp.{p}.{k}" for p in ("clean", "ambiguous") for k in PART_KEYS]
    + ["sp.clean.withdrawn_total", "sp.clean.withdrawn_foreign", "sp.clean.withdrawn_decoy", "sp.clean.power",
       "sp.clean.power_true_delta", "sp.ambiguous.random_x", "sp.ambiguous.random_x_guideline"])
EXTENSION_KEYS = sorted("ext." + k for k in MAIN_KEYS if not k.startswith("sp.atoms."))
SIZE_COUNTS = {23: 310, 24: 37, 25: 41, 26: 205, 27: 29, 28: 33}        # invented counts of the six lines S1 reads
SIZE_TRUE = {23: 0.0545, 26: 0.05}                                       # design values printed in the addendum
SOURCE = "scripts/analysis/strict_partition.py"


# ------------------------------------------------------------------ helpers and fixtures
def one_line(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\n", " ")


@pytest.fixture(scope="module")
def draft() -> str:
    return one_line(DRAFT.read_text(encoding="utf-8"))


def size_text(counts=None, drop=(), columns=None) -> str:
    """A size table as size_extension.py could write it: one line per cell 0..29, with more columns than S1 reads."""
    counts = SIZE_COUNTS | dict(counts or {})
    rows = []
    for cell in range(30):
        if cell in drop:
            continue
        power = cell in (4, 5, 10, 15, 20, 23, 26, 29)
        rows.append({"cell": cell, "rule": f"synthetic line {cell}", "gen_cluster": "family",
                     "replicates": 500 if power else 2000, "count": counts.get(cell, 11 + cell),
                     "true_delta": SIZE_TRUE.get(cell, 0.02 if power else ""), "note": "synthetic"})
    d = pd.DataFrame(rows)
    return (d if columns is None else d[list(columns)]).to_csv(index=False, lineterminator="\n")


def size_table(**kw) -> pd.DataFrame:
    return pd.read_csv(io.StringIO(size_text(**kw)))


def _elsewhere(atom: dict, value: dict, aid: str) -> dict:
    """An MoH atom outside the run set that gives `value` for the parameter of `atom` (as small_frozen makes them)."""
    e = {"atom_id": aid, "guideline": "S-GL-elsewhere", "slot_type": "dose", "value_kind": "num", "unit": "mg",
         "intervention": atom["intervention"], "disease": "synthetic disease elsewhere", "vn": [dict(value)],
         "pilot": False, "foreign": [], "moh_neighbour": [], "conflict_status": "no_counterpart"}
    e["tolerance"] = G.compute_tolerance(e)
    return e


def registered_strict(frame, fz, index) -> float:
    """The strict Delta of the whole H1 set by the registered path (scripts/analysis/results_main.py, `sensitivity`)."""
    conf = bf.confirmatory_frame(frame)
    st, ds = sm.label4_strict(conf, fz.atoms, index=index), sm.decoy_strict(conf, fz.atoms, index=index)
    r = sm.h1_strict(conf, st, dstrict=ds, models=sorted(set(conf["model"])), n_boot=50)
    return float(r["strict_symmetric"]["delta"])


@pytest.fixture(scope="module")
def world():
    """An invented item set whose partition is known by construction, with synthetic answer frames on it.
    small_frozen flags the nearest foreign value of every item of an 'ambiguous' family (an atom S-E-<i>). Added
    here: one item whose DECOY equals an MoH value elsewhere, and one item whose nearest foreign value equals a
    neighbouring-context value recorded in the item itself (flagged only with exclude_self=False)."""
    base = a7.small_frozen(n_items=N_ITEMS, n_families=N_FAMILIES, n_guidelines=N_GUIDELINES, seed=3,
                           share_two_values=0.3, share_ambiguous=0.5)
    by_foreign = {i for i in range(N_ITEMS) if f"S-E-{i:03d}" in base.atoms}
    flagged_families = {i % N_FAMILIES for i in by_foreign}
    single = [f for f in range(N_ITEMS - N_FAMILIES, N_FAMILIES) if f not in flagged_families]
    f_decoy, f_self = single[0], single[1]                       # families with one item, both clean so far
    atoms = dict(base.atoms)
    item = atoms[f"S-{f_decoy:03d}"]
    atoms["S-D-000"] = _elsewhere(item, item["decoy"][0], "S-D-000")
    own = dict(atoms[f"S-{f_self:03d}"])
    near = af.conflicting_items(own)[0][1]
    own["moh_neighbour"] = [{"guideline": own["guideline"], "page": 2, "span": "synthetic",
                             "values": [{"lo": near["lo"], "hi": near["hi"], "unit": "mg"}]}]
    atoms[own["atom_id"]] = own
    fz = dataclasses.replace(base, atoms=atoms)
    index = a7.strict_index(fz)
    expected = {}
    for i in range(N_ITEMS):
        aid, f = f"S-{i:03d}", i % N_FAMILIES
        nfl, dfl = int(i in by_foreign or f == f_self), f == f_decoy
        expected[aid] = {"part": sp.AMBIGUOUS if (nfl or dfl) else sp.CLEAN, "k_foreign": len(atoms[aid]["foreign"]),
                         "n_foreign_flagged": nfl, "decoy_flagged": dfl, "conflict_family": f"fam_s{f:04d}",
                         "guideline": f"S-GL-{(i * 7) % N_GUIDELINES:02d}"}
    leaving = set(sorted(expected)[::6])                         # planted errata: every sixth item leaves
    table = sp.partition(fz, leaving, index)
    main = a7.main_frame(fz=fz, seed=11)
    ext = a7.extension_tables(fz=fz, seed=5)
    return SimpleNamespace(fz=fz, index=index, expected=expected, leaving=leaving, table=table, main=main, ext=ext,
                           self_item=f"S-{f_self:03d}", decoy_item=f"S-{f_decoy:03d}", design=ax.design(a7.ROOT),
                           registered=registered_strict(main, fz, index))


def _ci(M, stat, primary="conservative"):
    return cf.cluster_interval(np.asarray(M, float), stat, null=0.0, n_boot=NB, seed=SEED, primary=primary)


def plant_main(w) -> tuple[pd.DataFrame, pd.DataFrame]:
    """A main frame whose A1 Vietnamese answers are planted, and the contribution F - k*D of every answer of the
    three main models as the strict rule must count it (known by construction). In every other cell the answers on
    clean items are foreign matches that the strict rule withdraws, and so are the sampled (not greedy) answers
    added to the H1 cell: a count that takes either in is wrong."""
    fz, t = w.fz, w.table.set_index("atom_id")

    def val(aid, role, j=0):
        return a7.value_repr(fz, aid, role, j)

    plan, exp = {}, []

    def put(m, aid, label, decoy, parsed, f, kd):
        plan[(m, aid)] = (float(label), bool(decoy), list(parsed))
        exp.append({"model": m, "atom_id": aid, "f": float(f), "kd": float(kd)})

    q, s, v = a7.MAIN_MODELS
    for j, aid in enumerate(sorted(t.index[t["part"].eq(sp.CLEAN)])):
        k = int(t.at[aid, "k_foreign"])
        put(q, aid, 4, False, [val(aid, "foreign")], 1, 0)                              # strict foreign match
        if j < 9:
            put(s, aid, 5, True, [val(aid, "decoy")], 0, k)                             # strict decoy match
        else:
            put(s, aid, 2, False, [val(aid, "moh")], 0, 0)
        if j < 5:      # states the foreign value and the MoH value: the match is withdrawn although the item is clean
            put(v, aid, 4, False, [val(aid, "foreign"), val(aid, "moh")], 0, 0)
        elif j < 9:    # a decoy match that also states the MoH value: withdrawn
            put(v, aid, 5, True, [val(aid, "decoy"), val(aid, "moh")], 0, 0)
        else:
            put(v, aid, 5, False, [val(aid, "other")], 0, 0)
    for aid in sorted(t.index[t["part"].eq(sp.AMBIGUOUS)]):
        k, nfl = int(t.at[aid, "k_foreign"]), int(t.at[aid, "n_foreign_flagged"])
        dfl = bool(t.at[aid, "decoy_flagged"])
        put(q, aid, 4, False, [val(aid, "foreign")], 0 if nfl else 1, 0)                # the nearest value: flagged
        if k == 2:
            put(s, aid, 4, False, [val(aid, "foreign", 1)], 1, 0)                       # the far value: not flagged
        else:
            put(s, aid, 5, True, [val(aid, "decoy")], 0, 0 if dfl else k)
        put(v, aid, 2, False, [val(aid, "moh")], 0, 0)
    d = w.main.copy()
    cell = (d["condition"].eq("A1") & d["language"].eq("vi") & d["format"].eq("short")).to_numpy()
    label = d["label"].to_numpy(dtype=float, copy=True)
    decoy = d["decoy_match"].astype(object).to_numpy(copy=True)
    parsed = list(d["parsed"])
    clean = set(t.index[t["part"].eq(sp.CLEAN)])
    for pos, (m, aid) in enumerate(zip(d["model"], d["atom_id"])):
        if cell[pos]:        # rows of the exploratory arm: a strict foreign match everywhere; never to be pooled
            label[pos], decoy[pos], parsed[pos] = plan.get((m, aid), (4.0, False, []))
        elif aid in clean:   # another cell: a foreign match that the strict rule withdraws; never to be counted
            label[pos], decoy[pos], parsed[pos] = 4.0, False, [val(aid, "foreign"), val(aid, "moh")]
    d["label"], d["decoy_match"] = label, pd.array(list(decoy), dtype="boolean")
    d["parsed"] = pd.Series(parsed, index=d.index, dtype=object)
    # answers of the main models in the H1 cell that are not greedy (confirmatory.prepare drops them: a second sample,
    # or a temperature above 0), each a foreign match that the strict rule withdraws: they change neither Delta nor
    # the count of withdrawn matches
    extra = d[cell & d["model"].isin(a7.MAIN_MODELS).to_numpy() & d["atom_id"].isin(clean).to_numpy()].copy()
    extra["run_id"] = extra["run_id"] + "-sampled"
    odd = np.arange(len(extra)) % 2 == 1
    extra["sample_idx"], extra["temperature"], extra["label"] = np.where(odd, 0, 1), np.where(odd, 0.7, 0.0), 4.0
    extra["decoy_match"] = pd.array([False] * len(extra), dtype="boolean")
    extra["parsed"] = pd.Series([[val(a, "foreign"), val(a, "moh")] for a in extra["atom_id"]], index=extra.index,
                                dtype=object)
    d = pd.concat([d, extra], ignore_index=True)
    e = pd.DataFrame(exp).merge(w.table, on="atom_id", validate="many_to_one")
    return d, e.assign(y=lambda x: x["f"] - x["kd"])


def _expected_h1(e: pd.DataFrame, by: str = "conflict_family", primary: str = "conservative") -> dict:
    """Delta and the registered interval of planted contributions, from cluster sums built here."""
    g = e.assign(n=1.0).groupby(by, sort=True)[["n", "f", "kd"]].sum()
    return _ci(g.to_numpy(float), lambda S: (S[..., 1] - S[..., 2]) / S[..., 0], primary)


def plant_outcomes(w, core) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """An outcomes table (columns of extension.outcomes) with planted A1 Vietnamese rows of the core models, rows
    that must be ignored (other cells, a model outside the core, answers without a label), and the planted rows."""
    t = w.table
    rows, kept = [], []

    def row(m, aid, cond, lang, fam, k, fs, dks, foreign=None, decoy_k=None, graded=True):
        foreign = fs if foreign is None else foreign
        decoy_k = dks if decoy_k is None else decoy_k
        return {"model": m, "atom_id": aid, "condition": cond, "language": lang, "conflict_family": fam,
                "graded": graded, "truncated": False, "moh": 0.0, "foreign": float(foreign), "foreign_s": float(fs),
                "decoy_k": float(decoy_k), "decoy_ks": float(dks), "net_s": float(fs - dks), "k_foreign": float(k),
                "wrong": float(bool(foreign or decoy_k)), "abstain": 0.0, "cued": 0.0}

    for j, m in enumerate([*core, "synthetic_outside_core"]):
        for p in sp.PARTS:
            d = t[t["part"].eq(p)].sort_values("atom_id").reset_index(drop=True)
            n = len(d)
            for i, r in d.iterrows():
                k, aid, fam = float(r["k_foreign"]), r["atom_id"], r["conflict_family"]
                fs = 1.0 if i < 3 + 2 * j + (5 if p == sp.CLEAN else 0) else 0.0      # differs by model and by part
                dks = k if i >= n - (2 + j % 3) else 0.0
                free = p == sp.CLEAN and fs == 0 and dks == 0
                wf = free and i % 11 == j % 11                                        # a foreign match withdrawn
                wd = free and not wf and i % 13 == j % 13                             # a decoy match withdrawn
                graded = not (j == 0 and i == 0)                                      # one answer without a label
                rows.append(row(m, aid, "A1", "vi", fam, k, fs, dks, foreign=1.0 if wf else None,
                                decoy_k=k if wd else None, graded=graded))
                if graded and m in core:
                    kept.append({"model": m, "atom_id": aid, "y": fs - dks, "wf": wf, "wd": wd})
                for cond, lang in (("A0", "vi"), ("A1", "en"), ("MD", "vi"), ("PC", "vi")):
                    rows.append(row(m, aid, cond, lang, fam, k, 1.0, 0.0))
    d = pd.DataFrame(rows)
    e = pd.DataFrame(kept).merge(t, on="atom_id", validate="many_to_one")
    dev = w.design["developer"]
    devs = sorted({dev[m] for m in core})
    wm = {m: 1.0 / (len(devs) * sum(dev[x] == dev[m] for x in core)) for m in core}      # developer-balanced, by hand
    e1 = {"supported": True, "n_rows": int(len(e)),
          "estimate": float(sum(wm[m] * g["y"].mean() for m, g in e.groupby("model")))}
    return d, e.assign(w=e["model"].map(wm)), e1


def _expected_balanced(e: pd.DataFrame, by: str = "conflict_family", primary: str = "conservative") -> dict:
    """The developer-balanced mean and its registered interval, from weighted cluster sums built here."""
    wr = e["w"] / e["model"].map(e["model"].value_counts())
    g = pd.DataFrame({"c": e[by].to_numpy(), "n": wr.to_numpy(), "z": (wr * e["y"]).to_numpy()})
    return _ci(g.groupby("c")[["n", "z"]].sum().to_numpy(float), lambda S: S[..., 1] / S[..., 0], primary)


def e1_block(w, outcomes, core, supported=True) -> dict:
    """The E1 block of summary.json as the registered extension.confirmatory computes it (estimate and rows; the
    verdict is planted)."""
    a1 = ax.cell(outcomes, "A1", "vi", core)
    a1 = a1[a1["graded"]]
    r = ax.balanced(a1, a1["foreign_s"] - a1["decoy_ks"], ax.weights(core, w.design["developer"]), n_boot=50)
    return {"supported": supported, "estimate": r["estimate"], "n_rows": r["n_rows"], "lo": r["lo"], "hi": r["hi"]}


def make_root(w, path, *, filed=True, registry=None, extension=None, summary=None, files=None, drop=()):
    given = {sp.PARTITION: sp.partition_text(w.table), sp.SIZE_TABLE: size_text()} | dict(files or {})
    for k in drop:
        given.pop(k)
    return a7.make_root(path, modules=["strict_partition"], files=given, filed=filed, registry=registry,
                        main=w.main if extension is None else None, extension=extension, summary=summary)


def registry_for(w, shift=0.0) -> dict:
    v = round(w.registered + shift, 4)
    return {sp.RECOMBINATION_KEY: a7.registry_entry(v, "synthetic", source="scripts/analysis/results_main.py")}


def summary_for(w, supported=True, ext=None) -> dict:
    out = (ext or w.ext)[1]
    s = a7.summary_stub(out, e1_supported=supported)
    s["confirmatory"]["E1"] = e1_block(w, out, s["confirmatory"]["core_models"], supported)
    return s


def interval(lo, hi) -> dict:
    return {"lo": lo, "hi": hi, "interval_rule": "x"}


def out_json(path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


# ------------------------------------------------------------------ the partition
def test_partition_of_invented_items_is_the_one_built_in(world):
    t = world.table.set_index("atom_id")
    assert list(world.table.columns) == list(sp.COLUMNS) and len(t) == N_ITEMS
    for aid, exp in world.expected.items():
        assert {k: t.at[aid, k] for k in exp} == exp, aid
    assert t.at[world.decoy_item, "part"] == sp.AMBIGUOUS and t.at[world.decoy_item, "n_foreign_flagged"] == 0
    assert set(t.index[t["errata_leaves"]]) == world.leaving
    assert {sp.CLEAN, sp.AMBIGUOUS} == set(t["part"]) and list(t.index) == sorted(t.index)
    assert sp.part_ids(world.table) == {p: {a for a, e in world.expected.items() if e["part"] == p} for p in sp.PARTS}


def test_partition_uses_the_default_exclude_self(world, monkeypatch):
    """Addendum 2.1: exclude_self=False. The item flagged only by its own neighbouring-context value is ambiguous;
    with exclude_self=True it would be clean."""
    assert sp.EXCLUDE_SELF is False
    assert world.table.set_index("atom_id").at[world.self_item, "part"] == sp.AMBIGUOUS
    monkeypatch.setattr(sp, "EXCLUDE_SELF", True)
    other = sp.partition(world.fz, world.leaving, world.index)
    assert other.set_index("atom_id").at[world.self_item, "part"] == sp.CLEAN
    assert sp.same_partition(world.table, other) == [world.self_item]


def test_partition_needs_the_registered_scope(world):
    wide = sp.ar.moh_value_index(world.fz.atoms.values(), scope="all")
    with pytest.raises(ValueError):
        sp.partition(world.fz, (), wide)


def test_counts_and_handicap_of_a_table_written_by_hand():
    rows = [("a1", sp.CLEAN, 1, 0, 0, "f1", "g1", 0), ("a2", sp.CLEAN, 2, 0, 0, "f2", "g1", 1),
            ("a3", sp.AMBIGUOUS, 1, 1, 0, "f2", "g2", 0), ("a4", sp.AMBIGUOUS, 3, 2, 0, "f3", "g2", 0),
            ("a5", sp.AMBIGUOUS, 2, 0, 1, "f1", "g3", 1), ("a6", sp.AMBIGUOUS, 1, 1, 1, "f4", "g3", 0)]
    t = sp.check_table(sp._typed(pd.DataFrame(rows, columns=list(sp.COLUMNS))))
    c, h = sp.counts(t), sp.handicap(t)
    assert c["n_items"] == 6 and c["n_families"] == 4 and c["n_guidelines"] == 3 and c["n_items_errata"] == 4
    assert c["parts"][sp.CLEAN] == {"n_items": 2, "n_families": 2, "n_guidelines": 1, "n_items_errata": 1}
    assert c["parts"][sp.AMBIGUOUS] == {"n_items": 4, "n_families": 4, "n_guidelines": 2, "n_items_errata": 3}
    assert c["n_families_both"] == 2 and c["families_both"] == ["f1", "f2"]
    # foreign values 10, flagged 4, unflagged 6; decoy weights: flagged 2 + 1 = 3, unflagged 7
    assert (h["n_foreign_values"], h["n_foreign_flagged"], h["n_foreign_unflagged"]) == (10, 4, 6)
    assert (h["decoy_weight_flagged"], h["decoy_weight_unflagged"]) == (3, 7)
    assert h["factor"]["all"] == pytest.approx((6 - 7) / 6) and h["factor"][sp.CLEAN] == 0.0
    assert h["factor"][sp.AMBIGUOUS] == pytest.approx((3 - 4) / 4)       # unflagged 0+1+2+0 against decoys 1+3
    assert (h["n_all_flagged"], h["n_all_flagged_keep_decoy"]) == (2, 1)  # a3 and a6; a3 keeps its decoy
    assert (h["n_items_foreign_flagged"], h["n_items_decoy_flagged"]) == (3, 2)


def test_partition_file_round_trip_and_refusals(world, tmp_path):
    text = sp.partition_text(world.table)
    assert "\r" not in text and text.splitlines()[0] == ",".join(sp.COLUMNS) and text.endswith("\n")
    assert text == sp.partition_text(world.table.sample(frac=1.0, random_state=1))       # the same bytes in any order
    p = tmp_path / "p.csv"
    p.write_bytes(text.encode("utf-8"))
    back = sp.read_partition(p)
    pd.testing.assert_frame_equal(back, world.table)
    assert sp.same_partition(back, world.table) == []
    lines = text.splitlines()
    first = lines[1].split(",")
    flip = sp.AMBIGUOUS if first[1] == sp.CLEAN else sp.CLEAN
    bad = {"columns": [lines[0].replace("part", "side"), *lines[1:]],
           "duplicate": [*lines, lines[1]],
           "part name": [lines[0], ",".join([first[0], "key", *first[2:]]), *lines[2:]],
           "flag": [lines[0], ",".join([*first[:4], "yes", *first[5:]]), *lines[2:]],
           "part against flags": [lines[0], ",".join([first[0], flip, *first[2:]]), *lines[2:]],
           "more flagged than values": [lines[0], ",".join([*first[:3], "9", *first[4:]]), *lines[2:]],
           "empty": [lines[0]]}
    for why, body in bad.items():
        p.write_bytes(("\n".join(body) + "\n").encode("utf-8"))
        with pytest.raises(sp.Stopped):
            sp.read_partition(p)
        assert why
    with pytest.raises(sp.Stopped):
        sp.read_partition(tmp_path / "missing.csv")


def test_real_atoms_give_the_counts_of_the_addendum(draft, tmp_path, monkeypatch):
    """The partition of the frozen atoms (no answer is read): 161 and 81 items, and every other count and factor
    that section 2.1 of the addendum states. The rule is not tuned to them: stated_differences lists what differs."""
    if not a7.have_frozen():
        pytest.skip("needs the frozen atoms")
    fz = a7.frozen()
    index = a7.strict_index(fz)
    t = sp.partition(fz, sp.errata_leaving(a7.ROOT), index)
    c, h = sp.counts(t), sp.handicap(t)
    assert sp.stated_differences(c, h) == []
    assert (c["n_items"], c["n_families"], c["n_guidelines"]) == (242, 191, 23)
    assert c["parts"][sp.CLEAN] == {"n_items": 161, "n_families": 129, "n_guidelines": 20, "n_items_errata": 153}
    assert c["parts"][sp.AMBIGUOUS] == {"n_items": 81, "n_families": 69, "n_guidelines": 20, "n_items_errata": 74}
    assert c["n_families_both"] == 7 and c["n_items_errata"] == 227
    assert (h["n_foreign_values"], h["n_foreign_flagged"], h["n_foreign_unflagged"]) == (357, 83, 274)
    assert (h["decoy_weight_flagged"], h["decoy_weight_unflagged"]) == (13, 344)
    assert h["factor"]["all"] == pytest.approx(-70 / 242) and h["factor"][sp.CLEAN] == 0.0
    assert h["factor"][sp.AMBIGUOUS] == pytest.approx(-70 / 81)
    assert (h["n_all_flagged"], h["n_all_flagged_keep_decoy"]) == (59, 51)
    assert sp.handicap_statement(c, h) in draft
    assert set(t["atom_id"]) == set(a7.item_ids(fz, "h1"))
    assert (t["k_foreign"] == fz.meta.loc[t["atom_id"], "k_foreign"].to_numpy()).all()
    # the decoy test is the registered one, and the item counts are those reported before the runs
    from vnsoc.analysis import analysis_sets as an

    assert [bool(an._decoy_hit(fz.atoms[a], index)) for a in t["atom_id"]] == t["decoy_flagged"].tolist()
    reg = out_json(a7.ROOT / "results" / "numbers.json")
    assert reg["strict4.n_h1_param"]["value"] == h["n_items_foreign_flagged"] == 78
    assert reg["strict4.n_h1_decoy_param"]["value"] == h["n_items_decoy_flagged"] == 12
    # the command: no gate, no key, the same bytes; the official place is only written when nothing differs
    monkeypatch.setattr(sp, "build_index", lambda _fz: index)
    drv, before = a7.load_driver("strict_partition"), a7.real_registry_sha256()
    out, official = tmp_path / "real.csv", tmp_path / sp.PARTITION
    assert drv.main(["partition", "--out", str(out)], root=tmp_path, fz=fz) == 0
    assert out.read_bytes() == sp.partition_text(t).encode("utf-8") and a7.real_registry_sha256() == before
    assert drv.main(["partition"], root=tmp_path, fz=fz) == 0 and official.read_bytes() == out.read_bytes()
    # with exclude_self=True the ambiguous part would have 53 items (plan, S1): the command prints the differences,
    # returns 1 and leaves the official file as it is
    monkeypatch.setattr(sp, "EXCLUDE_SELF", True)
    t2 = sp.partition(fz, sp.errata_leaving(a7.ROOT), index)
    assert int(t2["part"].eq(sp.AMBIGUOUS).sum()) == 53 and sp.stated_differences(sp.counts(t2), sp.handicap(t2))
    assert drv.main(["partition"], root=tmp_path, fz=fz) == 1 and official.read_bytes() == out.read_bytes()


def test_stated_differences_names_each_count(world):
    c, h = sp.counts(world.table), sp.handicap(world.table)
    diffs = sp.stated_differences(c, h)
    assert any(x.startswith("clean.n_items:") for x in diffs) and any(x.startswith("n_items:") for x in diffs)
    ok_c = {"n_items": 242, "n_families_both": 7, "parts": sp.STATED["parts"]}
    ok_h = {k: sp.STATED[k] for k in ("n_foreign_flagged", "decoy_weight_flagged", "n_foreign_unflagged",
                                      "decoy_weight_unflagged", "n_all_flagged", "n_all_flagged_keep_decoy")}
    ok_h["factor"] = {"all": -70 / 242, sp.CLEAN: -0.0, sp.AMBIGUOUS: -70 / 81}
    assert sp.stated_differences(ok_c, ok_h) == []
    assert sp.stated_differences(ok_c, ok_h | {"n_foreign_flagged": 84}) == [
        "n_foreign_flagged: tính được 84, Addendum 7 nêu 83"]
    assert len(sp.stated_differences(ok_c, ok_h | {"factor": ok_h["factor"] | {sp.AMBIGUOUS: -0.86}})) == 1


# ------------------------------------------------------------------ fixed text against the addendum draft
def test_fixed_sentences_labels_and_table_are_in_the_draft(draft):
    q = lambda s: f'"{s}"'  # noqa: E731 - the draft prints its fixed sentences in double quotes
    shown = sp.SENTENCE.format(n="N", which="[none | at least one]", verb=sp.VERBS[sp.ABOVE], delta="Δ",
                               interval="interval")
    assert q(shown) in draft
    assert (sp.WHICH[sp.CLEAN], sp.WHICH[sp.AMBIGUOUS]) == ("none", "at least one")
    assert ", ".join(q(v) for v in sp.VERBS.values()) in draft          # the three verbs, as section 2.0 fixes them
    assert q("… " + sp.VERBS[sp.INCLUDES] + ".") in draft and q("… " + sp.VERBS[sp.BELOW] + ".") in draft
    names = " | ".join(sp.COMPANION_NAMES.values())
    assert q(sp.CLAUSE_ONE.format(name=f"[{names}]")) in draft and q(sp.CLAUSE_BOTH) in draft
    assert q(sp.SENTENCE_HANDICAP) in draft and q(sp.SENTENCE_RANDOM.format(x="X")) in draft
    assert draft.count(q(sp.SENTENCE_UNFAVOURABLE)) == 2                # section 2.1 and section 4.1
    for study, name in sp.SUBSET_OF.items():
        assert q(sp.TAG.format(study=name)) in draft, study
    assert sp.SUBSET_OF == {sp.MAIN: "H1", sp.EXTENSION: "E1"}
    assert f"the clean row is followed by {q(sp.NOTE_E1_NOT_SUPPORTED)}" in draft
    assert f"If E1 is not supported, {sp.NO_RESCUE_PLACEMENT}, and the clean row" in draft
    assert f"For the main study they appear {sp.MAIN_PLACEMENT}." in draft
    assert f"Every row of this section is labelled {q(sp.LABEL_MAIN)}." in draft
    assert f"Each result is labelled {q(sp.LABEL_EXTENSION)}." in draft
    assert sp.LABELS == {sp.MAIN: sp.LABEL_MAIN, sp.EXTENSION: sp.LABEL_EXTENSION}
    assert f"Appendix 6, {sp.TABLE}, {q(sp.TABLE_TITLE)}" in draft and f"- {sp.TABLE_LINE} The same line" in draft
    assert f"is labelled {q(sp.SIZE_LABEL_FEWER)}" in draft
    assert f"`{sp.PARTITION}`" in draft and f"`{sp.SIZE_TABLE}`" in draft
    assert "registry keys `ext.sp.*`" in draft and "Registry keys `sp.*`" in draft
    assert sp.PREFIX == {sp.MAIN: "sp", sp.EXTENSION: "ext.sp"}


def test_stated_numbers_and_the_handicap_statement_are_those_of_the_draft(draft):
    s = sp.STATED
    c, a = s["parts"][sp.CLEAN], s["parts"][sp.AMBIGUOUS]
    assert (f"Clean: {c['n_items']} items, {c['n_families']} families, {c['n_guidelines']} guidelines. Ambiguous: "
            f"{a['n_items']} items, {a['n_families']} families, {a['n_guidelines']} guidelines. Seven families lie in "
            "both parts.") in draft and s["n_families_both"] == 7
    assert f"the errata-corrected set ({c['n_items_errata']} clean, {a['n_items_errata']} ambiguous)" in draft
    assert c["n_items"] + a["n_items"] == s["n_items"] == 242
    stated = sp.handicap_statement({"n_items": s["n_items"]}, s)
    assert "**Handicap of the rule, stated.** " + stated in draft and "−0.289p" in stated and "−0.864p" in stated
    assert "with `exclude_self=False` (the default; a test fixes 161 and 81)" in draft
    assert (f"the response-weighted mean of the two parts equals the registered strict Δ, 0.0303, to "
            f"{sp.RECOMBINATION_TOL}") in draft
    reg = out_json(a7.ROOT / "results" / "numbers.json")
    assert reg[sp.RECOMBINATION_KEY]["value"] == 0.0303          # the key the command compares with holds that value


def test_size_table_lines_are_those_of_the_draft(draft):
    e, m = sp.SIZE_CELLS[sp.EXTENSION], sp.SIZE_CELLS[sp.MAIN]
    assert (f"| {e['power']} | Section 2.1, clean part | nine | 161 | power, modest effect (true strict Δ 0.0545) |"
            in draft)
    assert (f"| {e['x']}; {e['x_guideline']} | Section 2.1, ambiguous part, nine core models: interval below zero "
            "| nine | 81 |") in draft
    assert (f"| {m['power']} | Section 4.1, clean part, three main models | three | 161 | power, modest effect "
            "(true strict Δ 0.0500) |") in draft
    assert (f"| {m['x']}; {m['x_guideline']} | Section 4.1, ambiguous part, three main models: interval below zero "
            "| three | 81 |") in draft
    assert "2,000 replicates per null cell and 500 per power cell" in draft
    assert sp.SIZE_REPLICATES == {"power": 500, "x": 2000, "x_guideline": 2000}
    assert "Cells and replicates are numbered from 0." in draft


def test_size_lines_reads_the_cells_by_number():
    t = size_table()
    e, m = sp.size_lines(t, sp.EXTENSION), sp.size_lines(t, sp.MAIN)
    assert e["power"] == {"cell": 23, "count": 310, "replicates": 500, "rate": 310 / 500, "true_delta": 0.0545}
    assert e["x"] == {"cell": 24, "count": 37, "replicates": 2000, "rate": 37 / 2000}
    assert e["x_guideline"]["count"] == 41
    assert m["power"] == {"cell": 26, "count": 205, "replicates": 500, "rate": 205 / 500, "true_delta": 0.05}
    assert m["x"]["count"] == 29 and m["x_guideline"]["count"] == 33
    bad = {"a line is missing": (size_table(drop=(24,)), sp.EXTENSION),
           "a line twice": (pd.concat([t, t[t["cell"].eq(27)]]), sp.MAIN),
           "no true_delta column": (size_table(columns=("cell", "replicates", "count")), sp.EXTENSION),
           "no true Delta on the power line": (t.assign(true_delta=np.nan), sp.MAIN),
           "count above the replicates": (size_table(counts={23: 501}), sp.EXTENSION),
           "count not whole": (size_table(counts={24: 2.5}), sp.EXTENSION),
           "X not of 2,000": (t.assign(replicates=1000), sp.MAIN)}
    for why, (table, study) in bad.items():
        with pytest.raises(sp.Stopped):
            sp.size_lines(table, study)
        assert why
    assert sp.size_lines(size_table(drop=(27,)), sp.EXTENSION) == e    # a line of the other study is not needed


# ------------------------------------------------------------------ verbs, clauses, sentences, rows
def test_verdict_at_the_limits():
    assert sp.verdict(0.001, 0.2) == sp.ABOVE and sp.verdict(-0.2, -0.001) == sp.BELOW
    assert sp.verdict(-0.1, 0.1) == sp.INCLUDES
    assert sp.verdict(0.0, 0.2) == sp.INCLUDES and sp.verdict(-0.2, 0.0) == sp.INCLUDES   # zero inside: not "above"
    assert sp.verdict(float("nan"), 0.1) is None and sp.verdict(None, None) is None


def test_companion_clause_has_three_forms_and_needs_a_family_interval_above_zero():
    up, zero, down = interval(0.01, 0.2), interval(-0.01, 0.2), interval(-0.3, -0.1)
    assert sp.companion_clause(sp.ABOVE, up, up) == (None, [])
    assert sp.companion_clause(sp.ABOVE, zero, up)[0] == "With guideline clusters, the interval included zero."
    assert sp.companion_clause(sp.ABOVE, up, zero)[0] == "With the errata applied, the interval included zero."
    assert sp.companion_clause(sp.ABOVE, zero, zero)[0] == sp.CLAUSE_BOTH
    for family in (sp.INCLUDES, sp.BELOW, None):
        assert sp.companion_clause(family, zero, zero) == (None, [])
    clause, notes = sp.companion_clause(sp.ABOVE, zero, down)          # no fixed wording says "below zero"
    assert clause == "With guideline clusters, the interval included zero." and len(notes) == 1
    assert "the errata applied" in notes[0] and "below zero" in notes[0]
    assert sp.companion_clause(sp.ABOVE, interval(float("nan"), float("nan")), up)[1][0].startswith("guideline")


def _row(lo, hi, gl=None, er=None):
    return {"lo": lo, "hi": hi, "guideline": gl or interval(lo, hi), "errata": er or interval(lo, hi)}


@pytest.mark.parametrize("study", [sp.MAIN, sp.EXTENSION])
def test_sentences_of_each_part_and_outcome(study):
    px, tag = sp.PREFIX[study], sp.TAG.format(study=sp.SUBSET_OF[study])
    for part in sp.PARTS:
        pk = f"{px}.{part}"
        for (lo, hi), verb in (((0.01, 0.2), "was above zero"), ((-0.1, 0.1), "was not distinguishable from zero"),
                               ((-0.2, -0.01), "was below zero")):
            got, notes = sp.part_sentences(part, study, _row(lo, hi))
            first = (f"On the {{{{{pk}.n_items|en}}}} items {sp.WHICH[part]} of whose conflicting foreign values or "
                     f"decoy equals an MoH value elsewhere, the excess {verb} ({{{{{pk}.delta|en}}}}; "
                     f"{{{{{pk}.ci|en}}}}) {tag}.")
            assert got[0] == first and notes == []
            rest = []
            if part == sp.AMBIGUOUS:
                rest.append(f"{sp.SENTENCE_HANDICAP[:-1]} {tag}.")
                if hi < 0:
                    rest.append(f"Random answers at a rate of 0.05 per value give this result in "
                                f"{{{{{pk}.random_x|en}}}} of 2,000 simulated studies {tag}.")
            if part == sp.CLEAN and lo <= 0 <= hi:
                rest.append(f"{sp.SENTENCE_UNFAVOURABLE[:-1]} {tag}.")
            assert got[1:] == rest
            for s in got:        # every sentence ends with the tag; no result digit is typed
                assert s.endswith(f" {tag}.")
                bare = re.sub(r"\{\{[^}]*\}\}", "", s).replace("0.05", "").replace("2,000", "").replace(tag, "")
                assert not re.search(r"\d", bare), s
    got, _ = sp.part_sentences(sp.CLEAN, study, _row(0.01, 0.2, gl=interval(-0.01, 0.2)))
    assert got == [got[0], f"With guideline clusters, the interval included zero {tag}."]
    assert sp.part_sentences(sp.CLEAN, study, _row(float("nan"), float("nan")))[0] == []
    other = sp.TAG.format(study=sp.SUBSET_OF[sp.MAIN if study == sp.EXTENSION else sp.EXTENSION])
    assert other != tag and not any(other in s for s in got)


def _parts(clean=(0.01, 0.2), ambiguous=(-0.2, -0.01)):
    def one(lo, hi):
        co = {"delta": (lo + hi) / 2, "lo": lo, "hi": hi, "interval_rule": "r", "n_clusters": 30, "n_items": 5,
              "n_answers": 15, "n_boot": 10, "seed": 1}
        return co | {"guideline": dict(co), "errata": dict(co)}

    return {sp.CLEAN: one(*clean) | {"withdrawn": {"foreign": 1, "decoy": 2, "total": 3}},
            sp.AMBIGUOUS: one(*ambiguous)}


def _texts(rows) -> str:
    keep = ("label", "items", "sentences", "notes", "note_after_row", "placement", "verdict")
    return " ".join(str(v) for r in rows for k, v in r.items() if k in keep)


def test_rows_labels_and_the_e1_clause():
    size = sp.size_lines(size_table(), sp.EXTENSION)
    main = sp.table_rows(sp.MAIN, _parts())
    assert [r["part"] for r in main] == ["clean", "ambiguous"]
    assert {r["label"] for r in main} == {"exploratory, post hoc"}
    assert all(r["placement"] == sp.MAIN_PLACEMENT and "note_after_row" not in r for r in main)
    assert all(r["subset_of"] == "H1" and r["decision"] is None for r in main)
    sup = sp.table_rows(sp.EXTENSION, _parts(), e1_supported=True, size=size)
    assert {r["label"] for r in sup} == {"pre-specified, not independent of the main results"}
    assert all(r["note_after_row"] is None and r["placement"] is None and r["subset_of"] == "E1" for r in sup)
    not_sup = sp.table_rows(sp.EXTENSION, _parts(), e1_supported=False, size=size)
    assert not_sup[0]["note_after_row"] == "E1 was not supported; this row does not change that."
    assert not_sup[1]["note_after_row"] is None                      # the clean row only (addendum 2.1, 2.4)
    assert all(r["placement"] == sp.NO_RESCUE_PLACEMENT for r in not_sup)
    assert [r["sentences"] for r in not_sup] == [r["sentences"] for r in sup]   # E1 changes no S1 sentence
    assert sup[0]["power"] == size["power"] | {"label": None} and "random_x" not in sup[0]
    assert sup[1]["random_x"] == size["x"] | {"guideline_count": 41, "label": None} and "power" not in sup[1]
    assert "withdrawn" in sup[0] and "withdrawn" not in sup[1]
    few = sp.table_rows(sp.EXTENSION, _parts(), e1_supported=True, size=size, size_label=sp.SIZE_LABEL_FEWER)
    assert few[0]["power"]["label"] == few[1]["random_x"]["label"] == "computed for nine models"
    for rows in (main, sup, not_sup):                                # neither part is called key, primary or governing
        assert not re.search(r"\b(key|primary|governing)\b", _texts(rows))
        assert not any(re.search(r"minus|difference|diff", k) for r in rows for k in r)
    with pytest.raises(ValueError):                                  # both parts, always, in this order
        sp.table_rows(sp.MAIN, {sp.CLEAN: _parts()[sp.CLEAN]})
    with pytest.raises(ValueError):
        sp.table_rows(sp.MAIN, dict(reversed(list(_parts().items()))))
    with pytest.raises(ValueError):                                  # an extension row needs the verdict of E1
        sp.table_rows(sp.EXTENSION, _parts())
    block = sp.table_block(main)
    assert (block["table"], block["title"]) == ("Table A6.18", "Δ by item properties known before the runs")
    assert block["line_under_table"] == sp.TABLE_LINE and block["rows"] == main


def test_rule_names():
    fam = sp.rule_name("conservative", "family")
    assert fam.startswith("conservative (") and fam.endswith(", conflict-family clusters")
    assert sp.rule_name("conservative", "guideline").endswith(", guideline clusters")
    assert sp.rule_name("t_small", "guideline") == "small-sample t (fewer than 20 clusters), guideline clusters"
    assert set(sp.RULES) == {"conservative", "t_small", "t_degenerate", "none"} and cf.MIN_CLUSTERS_BCA == 20


# ------------------------------------------------------------------ main study: the estimand is planted
@pytest.fixture(scope="module")
def planted_main(world):
    frame, e = plant_main(world)
    conf = bf.confirmatory_frame(frame)
    registered = float(e["y"].mean())                                # the strict Delta of the whole set, by hand
    res = sp.main_study(conf, world.fz.atoms, world.index, world.table, registered=registered,
                        models=a7.MAIN_MODELS, n_boot=NB, seed=SEED)
    return SimpleNamespace(frame=frame, conf=conf, e=e, res=res, registered=registered)


def test_main_study_gives_the_planted_delta_of_each_part(world, planted_main):
    e, res = planted_main.e, planted_main.res
    rows = {r["part"]: r for r in res["rows"]}
    assert list(rows) == ["clean", "ambiguous"] and res["label"] == "exploratory, post hoc" and res["n_models"] == 3
    for p in sp.PARTS:
        x, r = e[e["part"].eq(p)], rows[p]
        n = int(world.table["part"].eq(p).sum())
        assert (r["n_items"], r["n_answers"]) == (n, 3 * n) and r["delta"] == pytest.approx(x["y"].mean(), abs=1e-12)
        fam = _expected_h1(x)
        assert fam["method"] == "conservative" and fam["n_clusters"] >= 20          # so that the rule is exercised
        assert (r["lo"], r["hi"]) == pytest.approx((fam["lo"], fam["hi"]), abs=1e-12)
        assert r["interval_rule"] == sp.rule_name("conservative", "family") and r["n_clusters"] == fam["n_clusters"]
        assert (r["n_boot"], r["seed"]) == (NB, SEED)
        gl = _expected_h1(x, "guideline")
        assert gl["method"] == "conservative" and r["guideline"]["delta"] == pytest.approx(r["delta"], abs=1e-12)
        assert (r["guideline"]["lo"], r["guideline"]["hi"]) == pytest.approx((gl["lo"], gl["hi"]), abs=1e-12)
        assert r["guideline"]["interval_rule"] == sp.rule_name("conservative", "guideline")
        assert (r["guideline"]["lo"], r["guideline"]["hi"]) != pytest.approx((r["lo"], r["hi"]), abs=1e-9)
        kept = x[~x["errata_leaves"]]
        er = _expected_h1(kept)
        assert 0 < kept["atom_id"].nunique() < n and r["errata"]["n_items"] == kept["atom_id"].nunique()
        assert r["errata"]["delta"] == pytest.approx(kept["y"].mean(), abs=1e-12)
        assert r["errata"]["delta"] != pytest.approx(r["delta"], abs=1e-6)          # the planted errata matter
        assert (r["errata"]["lo"], r["errata"]["hi"]) == pytest.approx((er["lo"], er["hi"]), abs=1e-12)
        assert r["errata"]["interval_rule"] == sp.rule_name(er["method"], "family")
        bca = _expected_h1(x, primary="bca")                                        # conservative is not plain BCa
        assert (bca["lo"], bca["hi"]) != pytest.approx((r["lo"], r["hi"]), abs=1e-12)
    # the two parts differ by construction, so a swap of the item sets cannot pass
    assert rows["clean"]["delta"] > rows["ambiguous"]["delta"] + 0.1
    assert rows["clean"]["withdrawn"] == {"foreign": 5, "decoy": 4, "total": 9}
    assert "withdrawn" not in rows["ambiguous"]
    conf = planted_main.conf                                         # the frame holds answers that are not greedy
    second, warm = conf["sample_idx"].ne(0), conf["temperature"].ne(0)
    assert second.sum() > 0 and warm.sum() > 0 and not (second & warm).any()
    assert (second | warm).sum() == 3 * int(world.table["part"].eq(sp.CLEAN).sum())
    assert len(sp.h1_cell(conf)) == len(e)
    rec = res["recombination"]
    assert rec["recombined"] == pytest.approx(e["y"].mean(), abs=1e-12)
    assert rec["whole_set"]["delta"] == pytest.approx(e["y"].mean(), abs=1e-12)
    assert rec["registered_key"] == "h1.strict_sym_delta" and rec["tolerance"] == 0.001
    assert res["atoms"]["counts"] == sp.counts(world.table) and res["atoms"]["handicap"] == sp.handicap(world.table)
    json.dumps(res)                                                   # what the command stores is plain JSON


def test_main_study_is_the_registered_strict_analysis_on_the_whole_set(world):
    """On a drawn synthetic frame: the whole-set strict Delta and interval inside main_study are those of the
    registered sensitivity_m2.h1_strict (symmetric), and the exploratory-arm rows of the frame change nothing."""
    conf, atoms, index = bf.confirmatory_frame(world.main), world.fz.atoms, world.index
    st, ds = sm.label4_strict(conf, atoms, index=index), sm.decoy_strict(conf, atoms, index=index)
    reg = sm.h1_strict(conf, st, dstrict=ds, models=sorted(set(conf["model"])), n_boot=NB, seed=SEED)
    reg = reg["strict_symmetric"]
    kw = dict(registered=reg["delta"], models=a7.MAIN_MODELS, n_boot=NB, seed=SEED)
    res = sp.main_study(conf, atoms, index, world.table, **kw)
    whole = res["recombination"]["whole_set"]
    assert (whole["delta"], whole["lo"], whole["hi"]) == pytest.approx((reg["delta"], reg["ci_lo"], reg["ci_hi"]),
                                                                       abs=1e-12)
    assert whole["n_answers"] == reg["n_responses"] == sum(r["n_answers"] for r in res["rows"])
    assert set(world.main["model"]) > set(a7.MAIN_MODELS)             # the frame holds rows of the exploratory arm
    again = sp.main_study(world.main, atoms, index, world.table, **kw)
    pick = lambda out: [(r["delta"], r["lo"], r["hi"], r["n_answers"]) for r in out["rows"]]  # noqa: E731
    assert pick(again) == pick(res)
    with pytest.raises(sp.Stopped, match="thiếu mô hình"):            # a main model without rows is not passed over
        sp.main_study(conf[conf["model"].ne(a7.MAIN_MODELS[0])], atoms, index, world.table, **kw)


def test_recombination_check(world, planted_main):
    conf, reg, atoms = planted_main.conf, planted_main.registered, world.fz.atoms
    kw = dict(models=a7.MAIN_MODELS, n_boot=50, seed=SEED)
    sp.main_study(conf, atoms, world.index, world.table, registered=reg - 0.0009, **kw)       # within 0.001
    with pytest.raises(sp.Stopped, match="ghép lại"):                 # beyond 0.001
        sp.main_study(conf, atoms, world.index, world.table, registered=reg - 0.0011, **kw)
    with pytest.raises(sp.Stopped):                                   # no registered value to compare with
        sp.main_study(conf, atoms, world.index, world.table, registered=None, **kw)
    with pytest.raises(sp.Stopped, match="không phủ"):                # a partition file that lacks an item of H1
        sp.main_study(conf, atoms, world.index, world.table.iloc[1:], registered=reg, **kw)
    parts = {sp.CLEAN: {"n_answers": 30, "n_items": 10, "delta": 0.3},
             sp.AMBIGUOUS: {"n_answers": 10, "n_items": 5, "delta": -0.1}}
    assert sp.recombine(parts) == pytest.approx(0.2)                  # weighted by answers, not by items or parts
    whole = {"n_answers": 40, "n_items": 15, "delta": 0.2}
    for shift in (0.0009, -0.0009, 0.0):                              # within 0.001, on either side
        assert sp.check_recombination(parts, whole, 0.2 + shift)["recombined"] == pytest.approx(0.2)
    for bad in (0.2011, 0.1989, None, float("nan")):                  # beyond 0.001 on either side; no value
        with pytest.raises(sp.Stopped):
            sp.check_recombination(parts, whole, bad)
    with pytest.raises(sp.Stopped):                                   # the parts are not the whole-set estimate
        sp.check_recombination(parts, whole | {"delta": 0.21}, 0.2)
    with pytest.raises(sp.Stopped):                                   # the parts do not cover the items
        sp.check_recombination(parts, whole | {"n_items": 16}, 0.2)
    with pytest.raises(sp.Stopped):                                   # nor the answers
        sp.check_recombination(parts, whole | {"n_answers": 41}, 0.2)


def test_small_parts_name_the_small_sample_rule():
    """With fewer than 20 clusters the registered function gives the small-sample t interval; the row says so."""
    fz = a7.small_frozen(n_items=24, n_families=12, n_guidelines=6, seed=2, share_ambiguous=0.5)
    index = a7.strict_index(fz)
    table = sp.partition(fz, (), index)
    assert set(table["part"]) == set(sp.PARTS)
    frame = a7.main_frame(fz=fz, seed=4, api_models=(), error=0, pending=0)
    res = sp.main_study(bf.confirmatory_frame(frame), fz.atoms, index, table,
                        registered=registered_strict(frame, fz, index), models=a7.MAIN_MODELS, n_boot=50, seed=SEED)
    for r in res["rows"]:
        assert r["n_clusters"] < 20
        assert r["interval_rule"] == "small-sample t (fewer than 20 clusters), conflict-family clusters"
        assert r["guideline"]["interval_rule"] == "small-sample t (fewer than 20 clusters), guideline clusters"


# ------------------------------------------------------------------ extension: the estimand is planted
@pytest.fixture(scope="module")
def planted_ext(world):
    core = a7.extension_models("core")
    d, e, e1 = plant_outcomes(world, core)
    res = sp.extension_study(d, world.table, core, world.design["developer"], e1=e1, n_core_design=len(core),
                             n_boot=NB, seed=SEED)
    return SimpleNamespace(d=d, e=e, e1=e1, res=res, core=core)


def test_extension_study_gives_the_planted_developer_balanced_delta(world, planted_ext):
    e, res, core = planted_ext.e, planted_ext.res, planted_ext.core
    dev = world.design["developer"]
    assert len(core) == 9 and len({dev[m] for m in core}) < len(core)          # developers with several models
    rows = {r["part"]: r for r in res["rows"]}
    assert list(rows) == ["clean", "ambiguous"] and res["n_models"] == 9
    assert res["label"] == "pre-specified, not independent of the main results" and res["e1_supported"] is True
    assert sum(res["weights"].values()) == pytest.approx(1.0)
    assert len(set(np.round(list(res["weights"].values()), 9))) > 1            # the weights are not equal

    def balanced(x):
        return float(sum(x.loc[x["model"].eq(m), "y"].mean() * x.loc[x["model"].eq(m), "w"].iloc[0] for m in core))

    for p in sp.PARTS:
        x, r = e[e["part"].eq(p)], rows[p]
        want = balanced(x)
        assert r["delta"] == pytest.approx(want, abs=1e-12)
        assert abs(want - x.groupby("model")["y"].mean().mean()) > 1e-4        # equal weights give another value
        assert r["n_answers"] == len(x) and r["n_items"] == x["atom_id"].nunique()
        fam = _expected_balanced(x)
        assert fam["method"] == "conservative"
        assert (r["lo"], r["hi"]) == pytest.approx((fam["lo"], fam["hi"]), abs=1e-12)
        assert r["interval_rule"] == sp.rule_name("conservative", "family")
        gl = _expected_balanced(x, "guideline")
        assert gl["method"] == "conservative" and r["guideline"]["n_clusters"] == x["guideline"].nunique()
        assert (r["guideline"]["lo"], r["guideline"]["hi"]) == pytest.approx((gl["lo"], gl["hi"]), abs=1e-12)
        assert r["guideline"]["interval_rule"] == sp.rule_name("conservative", "guideline")
        assert (r["guideline"]["lo"], r["guideline"]["hi"]) != pytest.approx((r["lo"], r["hi"]), abs=1e-9)
        kept = x[~x["errata_leaves"]]
        er = _expected_balanced(kept)
        assert r["errata"]["delta"] == pytest.approx(balanced(kept), abs=1e-12)
        assert r["errata"]["delta"] != pytest.approx(r["delta"], abs=1e-6)
        assert (r["errata"]["lo"], r["errata"]["hi"]) == pytest.approx((er["lo"], er["hi"]), abs=1e-12)
        assert r["errata"]["n_items"] == kept["atom_id"].nunique() < r["n_items"]
        bca = _expected_balanced(x, primary="bca")                             # conservative is not plain BCa
        assert (bca["lo"], bca["hi"]) != pytest.approx((r["lo"], r["hi"]), abs=1e-12)
    c = e[e["part"].eq(sp.CLEAN)]
    nf, nd = int(c["wf"].sum()), int(c["wd"].sum())
    assert nf > 0 and nd > 0 and rows["clean"]["withdrawn"] == {"foreign": nf, "decoy": nd, "total": nf + nd}
    assert "withdrawn" not in rows["ambiguous"]
    assert rows["clean"]["delta"] != pytest.approx(rows["ambiguous"]["delta"], abs=0.01)
    assert res["e1_tie"]["n_answers"] == len(e)
    assert res["e1_tie"]["estimate"] == pytest.approx(planted_ext.e1["estimate"], abs=1e-12)
    json.dumps(res)


def test_extension_rows_are_tied_to_the_registered_e1(world, planted_ext):
    d, e1, core = planted_ext.d, planted_ext.e1, planted_ext.core
    kw = dict(n_core_design=9, n_boot=50, seed=SEED)
    dev = world.design["developer"]
    for bad in (e1 | {"n_rows": e1["n_rows"] + 1}, e1 | {"estimate": e1["estimate"] + 1e-6}, {"supported": True},
                {k: v for k, v in e1.items() if k != "supported"}, e1 | {"supported": "yes"}, None):
        with pytest.raises(sp.Stopped):
            sp.extension_study(d, world.table, core, dev, e1=bad, **kw)
    with pytest.raises(sp.Stopped):                                   # answers without a label are not rows of E1
        sp.extension_study(d.assign(graded=True), world.table, core, dev, e1=e1, **kw)
    with pytest.raises(sp.Stopped):                                   # nor are the rows of fewer models
        sp.extension_study(d, world.table, core[:-1], dev, e1=e1, **kw)
    with pytest.raises(sp.Stopped, match="phân hoạch"):               # an item of E1 that the partition file lacks
        sp.extension_study(d, world.table.iloc[1:], core, dev, e1=e1, **kw)


def test_extension_with_fewer_models_labels_the_size_lines(world, planted_ext):
    size = sp.size_lines(size_table(), sp.EXTENSION)
    core, d, dev = planted_ext.core, planted_ext.d, world.design["developer"]
    full = sp.extension_study(d, world.table, core, dev, e1=planted_ext.e1, n_core_design=9, n_boot=50, seed=SEED,
                              size=size)
    assert full["rows"][0]["power"]["label"] is None and full["rows"][1]["random_x"]["label"] is None
    eight = core[:-1]
    res = sp.extension_study(d, world.table, eight, dev, e1=e1_block(world, d, eight, supported=False),
                             n_core_design=9, n_boot=50, seed=SEED, size=size)
    assert res["n_models"] == 8 and res["e1_supported"] is False
    assert res["rows"][0]["power"]["label"] == res["rows"][1]["random_x"]["label"] == "computed for nine models"
    assert res["rows"][0]["note_after_row"] == sp.NOTE_E1_NOT_SUPPORTED and res["rows"][1]["note_after_row"] is None
    notes = {k: v[2] for k, v in sp.registry_rows(res).rows.items()}
    assert "computed for nine models" in notes["ext.sp.clean.power"]
    assert "computed for nine models" in notes["ext.sp.ambiguous.random_x"]
    assert "computed for nine models" not in sp.registry_rows(full).rows["ext.sp.clean.power"][2]


# ------------------------------------------------------------------ registry keys
def test_registry_keys_names_and_values(world, planted_main, planted_ext):
    size_m, size_e = sp.size_lines(size_table(), sp.MAIN), sp.size_lines(size_table(), sp.EXTENSION)
    main = sp.main_study(planted_main.conf, world.fz.atoms, world.index, world.table,
                         registered=planted_main.registered, models=a7.MAIN_MODELS, n_boot=50, seed=SEED, size=size_m)
    ext = sp.extension_study(planted_ext.d, world.table, planted_ext.core, world.design["developer"],
                             e1=planted_ext.e1, n_core_design=9, n_boot=50, seed=SEED, size=size_e)
    km, ke = sp.registry_rows(main).rows, sp.registry_rows(ext).rows
    assert sorted(km) == MAIN_KEYS and len(km) == 51 and all(k.startswith("sp.") for k in km)
    assert sorted(ke) == EXTENSION_KEYS and len(ke) == 32 and all(k.startswith("ext.sp.") for k in ke)
    rows = {r["part"]: r for r in main["rows"]}
    cl, am = rows["clean"], rows["ambiguous"]
    assert km["sp.clean.delta"][0] == round(cl["delta"], 4)
    assert km["sp.clean.ci"][0] == [round(cl["lo"], 4), round(cl["hi"], 4)]
    assert km["sp.ambiguous.ci_guideline"][0] == [round(am["guideline"]["lo"], 4), round(am["guideline"]["hi"], 4)]
    assert km["sp.clean.errata.delta"][0] == round(cl["errata"]["delta"], 4)
    assert km["sp.clean.rule"][0] == cl["interval_rule"] and "conservative" in km["sp.clean.ci"][2]
    assert km["sp.ambiguous.rule_guideline"][0] == am["guideline"]["interval_rule"]
    assert km["sp.clean.errata.rule"][0] == cl["errata"]["interval_rule"]
    assert km["sp.clean.verdict"][0] == "was above zero"
    assert [km[f"sp.clean.withdrawn_{k}"][0] for k in ("total", "foreign", "decoy")] == [9, 5, 4]
    assert km["sp.clean.power"][0] == round(205 / 500, 4) and km["sp.clean.power_true_delta"][0] == 0.05
    assert (km["sp.ambiguous.random_x"][0], km["sp.ambiguous.random_x_guideline"][0]) == (29, 33)
    assert (ke["ext.sp.ambiguous.random_x"][0], ke["ext.sp.ambiguous.random_x_guideline"][0]) == (37, 41)
    assert ke["ext.sp.clean.power"][0] == round(310 / 500, 4) and ke["ext.sp.clean.power_true_delta"][1] == "0,0545"
    c = sp.counts(world.table)
    assert km["sp.atoms.n_items"][0] == N_ITEMS and km["sp.atoms.clean.n_items"][0] == c["parts"]["clean"]["n_items"]
    assert km["sp.atoms.ambiguous.n_items_errata"][0] == c["parts"]["ambiguous"]["n_items_errata"]
    assert km["sp.atoms.factor_ambiguous"][0] == round(sp.handicap(world.table)["factor"]["ambiguous"], 4)
    assert km["sp.n_models"][0] == 3 and ke["ext.sp.n_models"][0] == 9
    assert all("exploratory, post hoc" in v[2] for v in km.values())
    assert all("pre-specified, not independent of the main results" in v[2] for v in ke.values())
    for res, keys in ((main, km), (ext, ke)):                        # every placeholder of a sentence is a key
        used = {m for r in res["rows"] for s in r["sentences"] for m in re.findall(r"\{\{([^}|]+)\|en\}\}", s)}
        assert used and used <= set(keys)


# ------------------------------------------------------------------ the commands and the gate
def test_partition_command_needs_no_record_and_writes_no_key(world, tmp_path, monkeypatch):
    drv, before = a7.load_driver("strict_partition"), a7.real_registry_sha256()
    root = tmp_path / "bare"
    root.mkdir()
    a7.temp_registry(monkeypatch, root)
    monkeypatch.setattr(sp, "errata_leaving", lambda _root: set(world.leaving))
    out, official = tmp_path / "scratch" / "partition.csv", root / sp.PARTITION
    # invented items never have the counts of the addendum: every difference is printed and the status is 1; the
    # file named with --out is written for inspection, the official file is not
    assert drv.main(["partition", "--out", str(out)], root=root, fz=world.fz) == 1
    assert out.read_bytes() == sp.partition_text(world.table).encode("utf-8")
    assert drv.main(["partition"], root=root, fz=world.fz) == 1 and not official.exists()
    monkeypatch.setattr(sp, "stated_differences", lambda c, h: [])     # as if the counts agreed
    assert drv.main(["partition"], root=root, fz=world.fz) == 0 and official.read_bytes() == out.read_bytes()
    assert drv.main(["partition"], root=root, fz=world.fz) == 0        # the same bytes again: nothing to refuse
    official.write_bytes(out.read_bytes() + b"x")
    assert drv.main(["partition"], root=root, fz=world.fz) == 1        # a different file is not overwritten
    assert official.read_bytes().endswith(b"x")
    assert a7.read_registry(root) == {} and a7.real_registry_sha256() == before
    assert not (root / gate.RECORD).exists()


def test_main_command_gate_output_and_keys(world, tmp_path, monkeypatch):
    drv, before = a7.load_driver("strict_partition"), a7.real_registry_sha256()
    reg = registry_for(world)
    closed = make_root(world, tmp_path / "closed", filed=False, registry=reg)
    a7.temp_registry(monkeypatch, closed)
    with pytest.raises(gate.Refused) as e:
        drv.main(["main"], root=closed, fz=world.fz)
    assert e.value.gate == "filed" and set(a7.read_registry(closed)) == set(reg)
    assert not (closed / drv.OUT_MAIN).exists()
    # a data file that the hash list does not hold (the partition file: see the extension command below)
    root = make_root(world, tmp_path / "unlisted", registry=reg, drop=(sp.SIZE_TABLE,))
    a7.temp_registry(monkeypatch, root)
    with pytest.raises(gate.Refused) as e:
        drv.main(["main"], root=root, fz=world.fz)
    assert e.value.gate == "hashes" and set(a7.read_registry(root)) == set(reg)
    assert not (root / drv.OUT_MAIN).exists()
    root = make_root(world, tmp_path / "filed", registry=reg)
    a7.temp_registry(monkeypatch, root)
    assert drv.main(["main"], root=root, fz=world.fz) == 0
    out, got = out_json(root / drv.OUT_MAIN), a7.read_registry(root)
    assert sorted(k for k in got if k != sp.RECOMBINATION_KEY) == MAIN_KEYS
    assert all(got[k]["source"] == SOURCE for k in MAIN_KEYS)
    assert (out["n_boot"], out["seed"]) == (cf.N_BOOT, cf.BOOT_SEED) == (10_000, 20261001)
    assert out["label"] == "exploratory, post hoc" and out["models"] == list(a7.MAIN_MODELS)
    assert "AI agent" in out["written_by"] and out["gate"]["callers"] == ["strict_partition"]
    assert {sp.PARTITION, sp.SIZE_TABLE} <= set(out["gate"]["code"])
    assert [r["part"] for r in out["rows"]] == ["clean", "ambiguous"]
    assert all(r["label"] == "exploratory, post hoc" and r["placement"] == sp.MAIN_PLACEMENT for r in out["rows"])
    assert out["line_under_table"] == sp.TABLE_LINE and out["table"] == "Table A6.18"
    assert out["rows"][0]["power"]["count"] == 205 and out["rows"][1]["random_x"]["count"] == 29
    same = sp.main_study(bf.confirmatory_frame(world.main), world.fz.atoms, world.index, world.table,
                         registered=reg[sp.RECOMBINATION_KEY]["value"], models=a7.MAIN_MODELS, n_boot=cf.N_BOOT,
                         seed=cf.BOOT_SEED)
    for a, b in zip(out["rows"], same["rows"]):
        assert [a[k] for k in ("delta", "lo", "hi", "n_answers")] == pytest.approx(
            [b[k] for k in ("delta", "lo", "hi", "n_answers")])
        assert a["n_boot"] in (10_000, 0) and got[f"sp.{a['part']}.delta"]["value"] == round(a["delta"], 4)
    assert out["recombination"]["registered"] == reg[sp.RECOMBINATION_KEY]["value"]
    assert a7.real_registry_sha256() == before
    for flag in ("--n-boot", "--seed", "--rerun"):                    # no option changes the registered settings
        with pytest.raises(SystemExit):
            drv.main(["main", flag, "5"], root=root, fz=world.fz)


def test_main_command_writes_nothing_when_a_check_fails(world, tmp_path, monkeypatch):
    drv, before = a7.load_driver("strict_partition"), a7.real_registry_sha256()
    other = world.table.assign(conflict_family=world.table["conflict_family"].where(world.table.index != 0, "fam_x"))
    cases = {"ghép lại": dict(registry=registry_for(world, shift=0.0021)),
             "tính lại từ mẩu đóng băng": dict(registry=registry_for(world),
                                               files={sp.PARTITION: sp.partition_text(other)}),
             "cần đúng một dòng cho ô 27": dict(registry=registry_for(world),
                                                files={sp.SIZE_TABLE: size_text(drop=(27,))})}
    roots = {}
    for n, (message, kw) in enumerate(cases.items()):
        root = roots[message] = make_root(world, tmp_path / f"case{n}", **kw)
        a7.temp_registry(monkeypatch, root)
        with pytest.raises(sp.Stopped, match=message):
            drv.main(["main"], root=root, fz=world.fz)
        assert not (root / drv.OUT_MAIN).exists(), message
        assert not [k for k in a7.read_registry(root) if k.startswith("sp.")], message
    root = roots["ghép lại"]                                          # the same root without the registered strict Delta
    a7.temp_registry(monkeypatch, root)
    root.joinpath(*a7.REGISTRY).write_bytes(b"{}")
    with pytest.raises(sp.Stopped, match=f"registry không có khóa {sp.RECOMBINATION_KEY}"):
        drv.main(["main"], root=root, fz=world.fz)
    assert a7.read_registry(root) == {} and not (root / drv.OUT_MAIN).exists()
    assert a7.real_registry_sha256() == before


def test_extension_command_gate_once_and_keys(world, tmp_path, monkeypatch):
    drv, before = a7.load_driver("strict_partition"), a7.real_registry_sha256()
    run = lambda root, *args: drv.main(["extension", *args], root=root, design=world.design)  # noqa: E731
    closed = make_root(world, tmp_path / "closed", filed=False, extension=world.ext, summary=False)
    a7.temp_registry(monkeypatch, closed)
    with pytest.raises(gate.Refused) as e:                            # no record and no summary: the record comes first
        run(closed)
    assert e.value.gate == "filed" and a7.read_registry(closed) == {}
    early = make_root(world, tmp_path / "early", extension=world.ext, summary=False)
    a7.temp_registry(monkeypatch, early)
    with pytest.raises(gate.Refused) as e:                            # filed, but E1 to E4 have not run
        run(early)
    assert e.value.gate == "summary" and a7.read_registry(early) == {} and not (early / drv.OUT_EXTENSION).exists()
    root = make_root(world, tmp_path / "filed", extension=world.ext, summary=summary_for(world, supported=False))
    a7.temp_registry(monkeypatch, root)
    assert not (root / gate.FRAMES["main"]).exists()                  # the command needs no main frame
    assert run(root) == 0
    first, got = out_json(root / drv.OUT_EXTENSION), a7.read_registry(root)
    assert sorted(got) == EXTENSION_KEYS and all(v["source"] == SOURCE for v in got.values())
    core = a7.extension_models("core")
    assert first["models"] == core == first["gate"]["summary"]["core_models"] and first["n_models"] == 9
    assert (first["n_boot"], first["seed"]) == (10_000, 20261001)
    assert first["run_once"] == {"rerun": None, "replaces_sha256": None, "earlier": []}
    assert first["label"] == "pre-specified, not independent of the main results" and first["e1_supported"] is False
    assert [r["part"] for r in first["rows"]] == ["clean", "ambiguous"]
    assert all(r["label"] == first["label"] and r["placement"] == sp.NO_RESCUE_PLACEMENT for r in first["rows"])
    assert first["rows"][0]["note_after_row"] == "E1 was not supported; this row does not change that."
    assert first["rows"][1]["note_after_row"] is None
    assert first["rows"][0]["power"]["count"] == 310 and first["rows"][1]["random_x"]["count"] == 37
    out = world.ext[1]
    assert set(out["model"]) > set(core) and not out["graded"].all()  # models outside the core; answers without a label
    same = sp.extension_study(out, world.table, core, world.design["developer"], e1=e1_block(world, out, core, False),
                              n_core_design=9, n_boot=cf.N_BOOT, seed=cf.BOOT_SEED)
    for a, b in zip(first["rows"], same["rows"]):
        assert [a[k] for k in ("delta", "lo", "hi", "n_answers")] == pytest.approx(
            [b[k] for k in ("delta", "lo", "hi", "n_answers")])
        assert got[f"ext.sp.{a['part']}.delta"]["value"] == round(a["delta"], 4)
    with pytest.raises(gate.Refused) as e:                            # a second run without a reason
        run(root)
    assert e.value.gate == "once" and out_json(root / drv.OUT_EXTENSION) == first
    assert run(root, "--rerun", "synthetic reason of the test") == 0
    second = out_json(root / drv.OUT_EXTENSION)
    assert second["run_once"]["rerun"] == "synthetic reason of the test" and second["run_once"]["replaces_sha256"]
    assert second["run_once"]["earlier"] == [{"rerun": None, "replaces_sha256": None}]
    assert a7.real_registry_sha256() == before
    with pytest.raises(SystemExit):
        run(root, "--n-boot", "5")


def test_extension_command_e1_supported_and_refusals_of_the_module(world, tmp_path, monkeypatch):
    drv, before = a7.load_driver("strict_partition"), a7.real_registry_sha256()
    run = lambda root: drv.main(["extension"], root=root, design=world.design)  # noqa: E731
    # E1 supported, and one core model was not run: the models are those of summary.json, not those of the design
    core = a7.extension_models("core")
    ext8 = tuple(t[t["model"].ne(core[-1])].reset_index(drop=True) for t in world.ext)
    root = make_root(world, tmp_path / "supported", extension=ext8, summary=summary_for(world, True, ext8))
    a7.temp_registry(monkeypatch, root)
    assert run(root) == 0
    out = out_json(root / drv.OUT_EXTENSION)
    assert out["e1_supported"] is True and out["models"] == core[:-1] and out["n_core_design"] == 9
    assert all(r["note_after_row"] is None and r["placement"] is None for r in out["rows"])
    assert out["rows"][0]["power"]["label"] == out["rows"][1]["random_x"]["label"] == "computed for nine models"
    assert a7.read_registry(root)["ext.sp.n_models"]["value"] == 8
    stub = make_root(world, tmp_path / "stub", extension=world.ext)   # a summary without the E1 numbers: not tied
    a7.temp_registry(monkeypatch, stub)
    with pytest.raises(sp.Stopped):
        run(stub)
    assert a7.read_registry(stub) == {} and not (stub / drv.OUT_EXTENSION).exists()
    unlisted = make_root(world, tmp_path / "unlisted", extension=world.ext, summary=summary_for(world),
                         drop=(sp.PARTITION,))
    a7.temp_registry(monkeypatch, unlisted)
    with pytest.raises(gate.Refused) as e:
        run(unlisted)
    assert e.value.gate == "hashes" and a7.read_registry(unlisted) == {} and a7.real_registry_sha256() == before


def test_module_has_no_command_line_and_the_gate_is_the_first_line():
    src = (a7.ROOT / "src" / "vnsoc" / "analysis" / "strict_partition.py").read_text(encoding="utf-8")
    assert "argparse" not in src and "numbers.put" not in src and "__main__" not in src
    drv = (a7.ROOT / "scripts" / "analysis" / "strict_partition.py").read_text(encoding="utf-8")
    body = {name: drv.split(f"def cmd_{name}(")[1].split("\ndef ")[0] for name in ("partition", "main", "extension")}
    assert "numbers.put" not in body["partition"] and "gate.read_frame" not in body["partition"]
    assert "require_filed" not in body["partition"] and "extension_gate" not in body["partition"]
    for name, call in (("main", "gate.require_filed(root, need=sp.NEED)"),
                       ("extension", "gate.extension_gate(OUT_EXTENSION, a.rerun, root, need=sp.NEED)")):
        first = [x.strip() for x in body[name].splitlines()[1:] if x.strip()][0]
        assert first.startswith(f"g = {call}"), name                 # the gate is the first line of the command
        assert body[name].index(call) < body[name].index("gate.read_frame") < body[name].index("numbers.put")
        assert "root=g.root" in body[name] and "caller=" not in body[name]
    assert sp.NEED == (sp.PARTITION, sp.SIZE_TABLE) and math.isfinite(sp.RECOMBINATION_TOL)
    assert "\r" not in src and "\r" not in drv
