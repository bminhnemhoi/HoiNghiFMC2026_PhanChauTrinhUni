"""Tests of S4 of Addendum 7, the decoy balance table and wording (vnsoc.analysis.decoy_balance and its driver).
Written by an AI agent (Claude) on 24 December 2026; no person has checked these tests.

The analysis reads frozen atoms only. Every known answer below is built by hand on invented atoms; the frozen atoms
are read for the counts that the plan fixes (196 and 119; 204 and 119; both cross tables). No answer frame and no
model output is read, and no test writes the real registry.
"""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import addendum7_frames as a7
import pandas as pd
import pytest

from vnsoc import numbers
from vnsoc.analysis import addendum5 as a5
from vnsoc.analysis import addendum7_gate as gate
from vnsoc.analysis import atom_rules as ar
from vnsoc.analysis import decoy_balance as db
from vnsoc.grade import compute_tolerance, conflict_status, matches
from vnsoc.match import atom_flags as af

DRAFT = a7.ROOT / "review" / "method_upgrade_2026-12-23" / "addendum7_draft_stored.md"
PLAN = a7.ROOT / "review" / "method_upgrade_2026-12-23" / "stored_upgrades_spec_v2.md"
NAME = "decoy_balance"
RECORD = "results/tables/decoy_balance_keys.json"


# ------------------------------------------------------------------ the two texts
def _text(path: Path) -> str:
    """The file with its line breaks normalised and nothing else changed."""
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def _section(text: str, start: str, stop: str) -> str:
    """The lines from the heading `start` up to the heading `stop`, joined by spaces."""
    i = text.index("\n" + start) + 1
    return " ".join(text[i:text.index("\n" + stop, i)].split("\n"))


@pytest.fixture(scope="module")
def draft() -> dict:
    t = _text(DRAFT)
    return {"4.0": _section(t, "### 4.0 ", "### 4.1 "), "4.3": _section(t, "### 4.3 ", "### 4.4 "),
            "6.4": _section(t, "### 6.4 ", "### 6.5 "), "1.3": _section(t, "### 1.3 ", "### 1.4 "),
            "7": _section(t, "## 7. ", "## 8. ")}


@pytest.fixture(scope="module")
def plan() -> str:
    return _section(_text(PLAN), "## S4. ", "## S5. ")


# ------------------------------------------------------------------ invented atoms with a known answer
def _finish(a: dict) -> dict:
    a["tolerance"] = compute_tolerance(a)
    return a


def _num(aid, moh, foreign, decoy, *, unit="mg", slot="dose", rule="mirror_arith", superseded=(), derived=()):
    vals = [{"lo": x, "hi": x, "unit": unit} for x in foreign]
    vals += [{"lo": x, "hi": x, "unit": unit, "derived": True} for x in derived]
    return _finish({
        "atom_id": aid, "guideline": f"g-{aid}", "value_kind": "num", "unit": unit, "slot_type": slot,
        "intervention": f"synthetic parameter {aid}", "vn": [{"lo": moh, "hi": moh, "unit": unit}],
        "foreign": [{"system": "US", "source": f"synthetic source {aid}", "version_date": "2020", "values": vals}]
        if vals else [],
        "superseded": [{"guideline": "old", "values": [{"lo": x, "hi": x, "unit": unit} for x in superseded]}]
        if superseded else [],
        "decoy": [{"lo": decoy, "hi": decoy, "unit": unit}] if decoy is not None else [], "decoy_rule": rule})


def _drugs(aid, moh, foreign, decoy, rule="agent_proposed"):
    return _finish({
        "atom_id": aid, "guideline": f"g-{aid}", "value_kind": "drugs", "unit": None, "slot_type": "first_line",
        "intervention": f"synthetic regimen {aid}", "vn": [{"key_drugs": sorted(moh)}],
        "foreign": [{"system": "US", "source": f"synthetic source {aid}", "version_date": "2020",
                     "values": [{"key_drugs": sorted(f)} for f in foreign]}],
        "decoy": [{"key_drugs": sorted(decoy)}] if decoy else [], "decoy_rule": rule})


def _bp(aid, moh, foreign, decoy, rule="mirror_arith"):
    return _finish({
        "atom_id": aid, "guideline": f"g-{aid}", "value_kind": "bp", "unit": "mmHg", "slot_type": "threshold",
        "intervention": f"synthetic pressure {aid}", "vn": [{"sys": moh[0], "dia": moh[1]}],
        "foreign": [{"system": "US", "source": f"synthetic source {aid}", "version_date": "2020",
                     "values": [{"sys": s, "dia": d} for s, d in foreign]}],
        "decoy": [{"sys": decoy[0], "dia": decoy[1]}] if decoy else [], "decoy_rule": rule})


def _known() -> dict:
    """Invented atoms. Families: A1 and A2 share one (MoH 100 mg, nearest foreign 150 mg), P and P2 share one; every
    other atom is alone. Tolerance = half the smallest gap to the MoH value (A1, A2, E, G: 25; B: 250; C: 245)."""
    atoms = [
        _num("A1", 100, [150, 220], 50),                      # foreign 150: only A2 holds it (same family)
        _num("A2", 100, [150], 220, rule="agent_proposed"),   # decoy 220: only A1 holds it (same family)
        _num("B", 1000, [1500], 500, rule="borrowed:X"),      # foreign 1500: C holds 1510, inside the tolerance of B
        _num("C", 2000, [1510], 2490, rule="mirror_far"),     # foreign 1510: B holds 1500
        _num("D", 70, [], None, superseded=[50]),             # not an item: a superseded 50 mg (the decoy of A1)
        _num("E", 100, [150], 50, slot="threshold", rule="mirror_geom"),   # another slot type: nothing counts
        _num("G", 100, [150], 45, unit="g", rule="rounded"),  # another unit: nothing counts
        _num("H", 30, [], None, derived=[500]),               # not an item: a derived 500 mg is not a record
        _drugs("P", {"syna", "synb"}, [{"sync", "synd"}], {"syne"}),       # decoy {syne}: Q holds it
        _drugs("P2", {"syna", "synb"}, [{"sync", "synd"}], {"synq"}, rule="borrowed:Q"),
        _drugs("Q", {"synx"}, [{"syne"}], {"sync", "synd", "synz"}),       # decoy: a larger regimen than P's record
        _bp("S", (140, 90), [(130, 80)], (150, 100)),         # decoy 150/100: T2 holds it
        _bp("T2", (120, 70), [(150, 100)], None),             # not an item (no decoy)
    ]
    return {a["atom_id"]: a for a in atoms}


KNOWN_IDS = ["A1", "A2", "B", "C", "E", "G", "P", "P2", "Q", "S"]
# item: (foreign, other family; decoy, other family; foreign, other item; decoy, other item) - derived by hand
EXPECT = {"A1": (False, True, True, True), "A2": (False, False, True, True), "B": (True, False, True, False),
          "C": (True, False, True, False), "E": (False, False, False, False), "G": (False, False, False, False),
          "P": (False, True, True, True), "P2": (False, False, True, False), "Q": (False, False, False, False),
          "S": (False, True, False, True)}
KNOWN_A = [
    {"Version": "Other family (governs the sentence)", "s_f": 2, "s_d": 3, "Both": 0, "Foreign only": 2,
     "Decoy only": 3, "Neither": 5},
    {"Version": "Other item (the registered function unchanged)", "s_f": 6, "s_d": 4, "Both": 3, "Foreign only": 3,
     "Decoy only": 1, "Neither": 3}]
KNOWN_B = [("decoy origin", "rule", 4), ("decoy origin", "borrowed", 2), ("decoy origin", "agent", 3),
           ("decoy origin", "other", 1), ("roundness", "true", 5), ("roundness", "false", 2),
           ("roundness", "undefined", 3), ("side of the decoy relative to the MoH value", "foreign", 1),
           ("side of the decoy relative to the MoH value", "decoy", 6),
           ("side of the decoy relative to the MoH value", "undefined", 3)]
KEYS = ["bal.n_items",
        "bal.family.s_f", "bal.family.s_d", "bal.family.both", "bal.family.foreign_only", "bal.family.decoy_only",
        "bal.family.neither",
        "bal.item.s_f", "bal.item.s_d", "bal.item.both", "bal.item.foreign_only", "bal.item.decoy_only",
        "bal.item.neither",
        "bal.origin.rule", "bal.origin.borrowed", "bal.origin.agent", "bal.origin.other",
        "bal.roundness.true", "bal.roundness.false", "bal.roundness.undefined",
        "bal.side.foreign", "bal.side.decoy", "bal.side.undefined"]


@pytest.fixture(scope="module")
def known() -> dict:
    return _known()


@pytest.fixture(scope="module")
def known_table(known) -> dict:
    return db.balance_table(known, KNOWN_IDS)


class _Fz:
    """What a command needs of build_frame.Frozen: the atoms and the per-atom table with in_h1."""

    def __init__(self, atoms: dict, ids: list[str]):
        self.atoms = atoms
        self.meta = pd.DataFrame({"atom_id": list(atoms), "in_h1": [a in ids for a in atoms]}).set_index(
            "atom_id", drop=False)


@pytest.fixture(scope="module")
def known_fz(known) -> _Fz:
    return _Fz(known, KNOWN_IDS)


def _render(sentence: str, entries: dict) -> str:
    """A sentence with its registry placeholders filled, as vnsoc.numbers renders it."""
    return numbers.PH.sub(lambda m: entries[m.group(1)]["display"], sentence)


# ------------------------------------------------------------------ the estimand on invented atoms
def test_invented_atoms_are_conflict_items_with_the_families_stated(known):
    assert all(conflict_status(known[i]) == "conflict" for i in KNOWN_IDS)
    fam = db.family_ids(known.values())
    assert fam["A1"] == fam["A2"] and fam["P"] == fam["P2"]
    assert len({fam[i] for i in KNOWN_IDS}) == 8 and fam["D"] is None and fam["H"] is None and fam["T2"] is not None
    assert [known[i]["tolerance"] for i in ("A1", "A2", "B", "C", "E", "G")] == [25.0, 25.0, 250.0, 245.0, 25.0, 25.0]


def test_recorded_elsewhere_item_by_item_on_invented_atoms(known):
    per = db.recorded_elsewhere(known, KNOWN_IDS)
    assert list(per.columns) == list(db.PER_ITEM_COLUMNS) and per["atom_id"].tolist() == KNOWN_IDS
    got = {r.atom_id: (r.foreign_family, r.decoy_family, r.foreign_item, r.decoy_item) for r in per.itertuples()}
    assert got == EXPECT
    assert per["conflict_family"].tolist() == [af.family_id(known[i]) for i in KNOWN_IDS]


def test_other_family_skips_the_family_and_other_item_skips_the_item_only(known):
    idx, fam = a5.other_record_index(known.values()), db.family_ids(known.values())
    v = db.item_value(db.nearest_foreign(known["A1"]), known["A1"])
    assert a5.matches_other_record(v, known["A1"], idx) == "A2"            # the registered function: another item
    assert db.matches_other_family(v, known["A1"], idx, fam) is None       # the new function: A2 is the same family
    v = db.item_value(db.nearest_foreign(known["B"]), known["B"])
    assert db.matches_other_family(v, known["B"], idx, fam) == "C" == a5.matches_other_record(v, known["B"], idx)
    d = db.item_value(db.decoy_item(known["A1"]), known["A1"])
    assert db.matches_other_family(d, known["A1"], idx, fam) == "D"        # a superseded value is a record
    d = db.item_value(db.decoy_item(known["B"]), known["B"])
    assert db.matches_other_family(d, known["B"], idx, fam) is None        # the derived 500 mg of H is no record
    d = db.item_value(db.decoy_item(known["Q"]), known["Q"])
    assert db.matches_other_family(d, known["Q"], idx, fam) is None        # drugs: the same regimen, not a part
    d = db.item_value(db.decoy_item(known["P"]), known["P"])
    assert db.matches_other_family(d, known["P"], idx, fam) == "Q"


def test_matches_other_family_needs_a_conflict_item_and_a_family_for_every_indexed_atom(known):
    idx, fam = a5.other_record_index(known.values()), db.family_ids(known.values())
    v = db.item_value(known["D"]["superseded"][0]["values"][0], known["D"])
    with pytest.raises(ValueError):
        db.matches_other_family(v, known["D"], idx, fam)                   # D is not a conflict atom: no family
    v = db.item_value(db.nearest_foreign(known["B"]), known["B"])
    with pytest.raises(KeyError):
        db.matches_other_family(v, known["B"], idx, {"B": fam["B"]})       # a map that does not cover the index


def test_nearest_foreign_and_decoy_are_single_items(known):
    assert db.nearest_foreign(known["A1"]) == {"lo": 150, "hi": 150, "unit": "mg"}       # 150, not the farther 220
    assert db.nearest_foreign(_num("N", 100, [400, 130], 50)) == {"lo": 130, "hi": 130, "unit": "mg"}
    assert db.decoy_item(known["A1"]) == {"lo": 50, "hi": 50, "unit": "mg"}
    with pytest.raises(ValueError):
        db.nearest_foreign(known["D"])
    with pytest.raises(ValueError):
        db.decoy_item(known["D"])                                          # no decoy
    two = dict(known["A1"], decoy=[{"lo": 50, "hi": 50, "unit": "mg"}, {"lo": 40, "hi": 40, "unit": "mg"}])
    with pytest.raises(ValueError):
        db.decoy_item(two)                                                 # several decoys: refused, not guessed


def test_a_recorded_item_is_compared_in_the_unit_of_the_atom():
    """The nearest foreign value of K is recorded in grams; the atom is in milligrams, and L (another family) holds
    the same value in milligrams."""
    k = _num("K", 100, [], 50)
    k["foreign"] = [{"system": "US", "source": "synthetic source K", "version_date": "2020",
                     "values": [{"lo": 0.15, "hi": 0.15, "unit": "g"}]}]
    atoms = {"K": _finish(k), "L": _num("L", 70, [], None, superseded=[150])}
    assert conflict_status(atoms["K"]) == "conflict" and atoms["K"]["tolerance"] == 25.0
    v = db.item_value(db.nearest_foreign(atoms["K"]), atoms["K"])
    assert (v.lo, v.hi, v.unit) == (150.0, 150.0, "mg")
    per = db.recorded_elsewhere(atoms, ["K"]).iloc[0]
    assert (per["foreign_family"], per["decoy_family"], per["foreign_item"], per["decoy_item"]) == (
        True, False, True, False)


def test_a_level_outside_the_fixed_list_is_an_error(known, monkeypatch):
    monkeypatch.setattr(db.rm, "decoy_origin", lambda rule: "mirror")
    with pytest.raises(ValueError):
        db.part_b(known, KNOWN_IDS)


def test_cross_table_cells():
    f = [True, True, True, False, False, False, False]
    d = [True, False, False, True, True, True, False]
    assert db.cross_table(f, d) == {"s_f": 3, "s_d": 4, "Both": 1, "Foreign only": 2, "Decoy only": 3, "Neither": 1}
    assert db.cross_table([], []) == {"s_f": 0, "s_d": 0, "Both": 0, "Foreign only": 0, "Decoy only": 0, "Neither": 0}
    with pytest.raises(ValueError):
        db.cross_table([True], [True, False])


def test_part_a_and_part_b_on_invented_atoms(known, known_table):
    assert known_table["n_items"] == 10 and known_table["a"] == KNOWN_A
    assert [(r["Block"], r["Level"], r["Items"]) for r in known_table["b"]] == KNOWN_B
    assert db.governing(known_table) == KNOWN_A[0]
    assert {i: db.origin_level(known[i]) for i in ("A1", "A2", "B", "C", "E", "G")} == {
        "A1": "rule", "A2": "agent", "B": "borrowed", "C": "rule", "E": "rule", "G": "other"}
    assert {i: db.roundness_level(known[i]) for i in ("A1", "A2", "G", "P", "S")} == {
        "A1": "true", "A2": "false", "G": "false", "P": "undefined", "S": "true"}
    assert {i: db.side_level(known[i]) for i in ("A1", "A2", "C", "P", "S")} == {
        "A1": "decoy", "A2": "foreign", "C": "decoy", "P": "undefined", "S": "decoy"}
    assert db.origin_level(dict(known["A1"], decoy_rule=None)) == "other"


def test_a_level_without_item_stays_a_row_and_a_repeated_item_is_refused(known):
    t = db.balance_table(known, ["A1", "B"])
    assert [(r["Level"], r["Items"]) for r in t["b"] if r["Block"] == "decoy origin"] == [
        ("rule", 1), ("borrowed", 1), ("agent", 0), ("other", 0)]
    assert len(t["b"]) == 10 and t["n_items"] == 2
    with pytest.raises(ValueError):
        db.balance_table(known, ["A1", "A1"])


def test_check_table_refuses_counts_that_do_not_add_up(known_table):
    def changed(part, i, **kw):
        t = {"n_items": known_table["n_items"], "a": [dict(r) for r in known_table["a"]],
             "b": [dict(r) for r in known_table["b"]]}
        t[part][i].update(kw)
        return t

    assert db.check_table(known_table) == known_table
    for bad in (changed("a", 0, s_f=3), changed("a", 1, s_d=5), changed("a", 0, Neither=6),
                changed("b", 0, Items=5), changed("b", 4, Level="yes"),
                changed("a", 0, Version="Other item (the registered function unchanged)"),
                dict(known_table, a=known_table["a"][::-1]), dict(known_table, b=known_table["b"][:-1])):
        with pytest.raises(ValueError):
            db.check_table(bad)


# ------------------------------------------------------------------ an invented set, against a search without index
def _reference(fz, ids) -> dict:
    """Recorded elsewhere without the index and without atom_flags.family_id: every recorded foreign or superseded
    value of every other atom of the same kind, unit and slot type, compared with grade.matches; the family is the
    one that the factory wrote into the atom."""
    out = {}
    for aid in ids:
        a = fz.atoms[aid]
        vals = (ar._item_value(af.conflicting_items(a)[0][1], a), ar._item_value(a["decoy"][0], a))
        row = []
        for other_family in (True, False):
            for v in vals:
                hit = False
                for b in fz.atoms.values():
                    if b["atom_id"] == aid or (other_family and b.get("conflict_family") == a["conflict_family"]):
                        continue
                    if (b["value_kind"], b.get("unit"), b.get("slot_type")) != ("num", "mg", "dose"):
                        continue
                    recs = [it for f in b.get("foreign") or [] for it in f["values"] if not it.get("derived")]
                    recs += [it for s in b.get("superseded") or [] for it in s["values"] if not it.get("derived")]
                    hit = hit or any(matches(v, it, a)[0] for it in recs)
                row.append(hit)
        out[aid] = tuple(row)
    return out


def test_invented_set_equals_a_search_without_index_item_by_item():
    # 57 families for 60 items: families 0 to 2 have two items each, the others one. Family f has the MoH value
    # 100(f+1), the nearest foreign value 150(f+1), the decoy 50(f+1) and the tolerance 25(f+1); some items also
    # hold 250(f+1). So, whatever the seed: the foreign values of families 0 and 1 are held by their own family
    # only (the two versions differ on these four items), that of family 3 by no other atom, and the decoys of
    # families 0 and 1 by nobody, while large families find a neighbour within their tolerance.
    fz = a7.small_frozen(n_items=60, n_families=57, seed=3)
    ids = db.h1_items(fz)
    assert ids == a7.item_ids(fz, "h1") and len(ids) == 60
    by_factory, by_code = {}, {}
    for i in ids:                                             # atom_flags.family_id gives the families of the factory
        by_factory.setdefault(fz.atoms[i]["conflict_family"], set()).add(i)
        by_code.setdefault(af.family_id(fz.atoms[i]), set()).add(i)
    assert sorted(map(sorted, by_factory.values())) == sorted(map(sorted, by_code.values())) and len(by_code) == 57
    per = db.recorded_elsewhere(fz.atoms, ids)
    got = {r.atom_id: (r.foreign_family, r.decoy_family, r.foreign_item, r.decoy_item) for r in per.itertuples()}
    ref = _reference(fz, ids)
    assert got == ref
    # the set separates the two versions and every flag takes both values, so the comparison is not empty
    for i in ("S-000", "S-001", "S-057", "S-058"):
        assert ref[i] == (False, False, True, False), i
    assert ref["S-003"][2] is False and sum(r[0] != r[2] for r in ref.values()) >= 4
    assert all(0 < sum(r[j] for r in ref.values()) < 60 for j in range(4))
    index = a5.other_record_index(fz.atoms.values())          # the second version is the registered function
    for i in ids:
        a = fz.atoms[i]
        assert got[i][2] == (a5.matches_other_record(db.item_value(db.nearest_foreign(a), a), a, index) is not None)
        assert got[i][3] == (a5.matches_other_record(db.item_value(db.decoy_item(a), a), a, index) is not None)


def test_h1_items_are_the_items_with_in_h1_in_table_order():
    fz = a7.small_frozen(n_items=12, n_families=8, seed=1)
    meta = fz.meta.copy()
    meta.loc[["S-003", "S-007"], "in_h1"] = False             # in_h3 stays True for them: the set is in_h1
    assert bool(meta.loc["S-003", "in_h3"])
    fz2 = _Fz.__new__(_Fz)
    fz2.atoms, fz2.meta = fz.atoms, meta
    assert db.h1_items(fz2) == [i for i in fz.meta.index if i not in ("S-003", "S-007")]
    assert db.ITEM_SET == "in_h1"


# ------------------------------------------------------------------ the frozen atoms: the counts the plan fixes
needs_frozen = pytest.mark.skipif(not a7.have_frozen(), reason="cần dữ liệu đóng băng")


@pytest.fixture(scope="module")
def real() -> dict:
    fz = a7.frozen()
    ids = db.h1_items(fz)
    per = db.recorded_elsewhere(fz.atoms, ids)                # once: the index runs over the 15,625 frozen atoms
    table = db.check_table({"n_items": len(ids), "a": db.part_a(per), "b": db.part_b(fz.atoms, ids)})
    return {"fz": fz, "ids": ids, "per": per, "table": table, "index": a5.other_record_index(fz.atoms.values())}


@needs_frozen
def test_frozen_atoms_give_both_pairs_of_counts_and_both_cross_tables(real, draft, plan):
    assert len(real["ids"]) == 242 and real["ids"] == a7.item_ids(real["fz"], "h1")
    assert all(len(real["fz"].atoms[i]["decoy"]) == 1 for i in real["ids"])
    fam, item = real["table"]["a"]
    assert [fam[k] for k in db.PART_A_HEADER] == ["Other family (governs the sentence)", 196, 119, 108, 88, 11, 35]
    assert [item[k] for k in db.PART_A_HEADER] == ["Other item (the registered function unchanged)", 204, 119, 110,
                                                   94, 9, 29]
    assert real["table"]["n_items"] == 242
    for line in db.part_a_lines(real["table"]):               # header, rule and both rows as the two texts print them
        assert line in draft["4.3"] and line in plan
    assert "With the counts above (196 against 119), the second sentence applies." in draft["4.3"]
    assert db.sentence_templates(real["table"])[1:] == [db.SENTENCE_FOREIGN_ABOVE]


@needs_frozen
def test_frozen_atoms_second_version_equals_the_registered_function_item_by_item(real):
    fz, per, index = real["fz"], real["per"].set_index("atom_id"), real["index"]
    for i in real["ids"]:
        a = fz.atoms[i]
        vf = ar._item_value(af.conflicting_items(a)[0][1], a)
        vd = ar._item_value(a["decoy"][0], a)
        assert bool(per.at[i, "foreign_item"]) == (a5.matches_other_record(vf, a, index) is not None), i
        assert bool(per.at[i, "decoy_item"]) == (a5.matches_other_record(vd, a, index) is not None), i


@needs_frozen
def test_frozen_atoms_first_version_equals_a_search_with_the_stored_families(real):
    """The family of the frozen atom (field conflict_family, written at the freeze) instead of a new call of
    atom_flags.family_id, and a walk over the index without the new function."""
    fz, per, index = real["fz"], real["per"].set_index("atom_id"), real["index"]
    assert per["conflict_family"].tolist() == real["fz"].meta.loc[real["ids"], "conflict_family"].tolist()
    assert per["conflict_family"].nunique() == 191
    for i in real["ids"]:
        a = fz.atoms[i]
        for col, it in (("foreign_family", af.conflicting_items(a)[0][1]), ("decoy_family", a["decoy"][0])):
            v = ar._item_value(it, a)
            hit = False
            for aid, rec, _ in index.get(ar._value_key(v, a) + (a.get("slot_type"),), ()):
                if fz.atoms[aid].get("conflict_family") == a["conflict_family"]:
                    continue
                try:
                    hit = ar._same_regimen(v, rec) if a["value_kind"] == "drugs" else matches(v, rec, a)[0]
                except (KeyError, TypeError, ValueError, AttributeError):
                    hit = False
                if hit:
                    break
            assert bool(per.at[i, col]) == hit, (i, col)
    # a version can only lose matches when the family is skipped as well
    assert not (per["foreign_family"] & ~per["foreign_item"]).any()
    assert not (per["decoy_family"] & ~per["decoy_item"]).any()


@needs_frozen
def test_frozen_atoms_part_b_adds_up_and_agrees_with_the_per_atom_table(real):
    fz, ids, b = real["fz"], real["ids"], real["table"]["b"]
    for block, levels in db.BLOCKS:
        rows = [r for r in b if r["Block"] == block]
        assert [r["Level"] for r in rows] == list(levels) and sum(r["Items"] for r in rows) == 242
    count = {(r["Block"], r["Level"]): r["Items"] for r in b}
    stored = fz.meta.loc[ids, "roundness_ok"]                 # the column of the per-atom table (atom_covariates)
    assert count[("roundness", "true")] == int(stored.eq(True).sum())
    assert count[("roundness", "false")] == int(stored.eq(False).sum())
    assert count[("roundness", "undefined")] == int(stored.isna().sum())
    kinds = fz.meta.loc[ids, "value_kind"]
    assert count[(db.BLOCK_SIDE, "undefined")] >= int((~kinds.isin(["num", "bp"])).sum())
    reg = json.loads((a7.ROOT / "results" / "numbers.json").read_text(encoding="utf-8"))
    for level, key in (("agent", "decoy.h1_agent_n"), ("borrowed", "decoy.h1_borrowed_n")):
        if key in reg:                                        # counts of the H1 set that the main study reported
            assert count[("decoy origin", level)] == reg[key]["value"]


# ------------------------------------------------------------------ fixed text against the addendum draft
def test_fixed_sentences_and_wording_are_those_of_the_draft(draft, plan):
    s43 = draft["4.3"]
    assert f'Fixed sentence: "{db.SENTENCE}"' in s43
    assert f'If s_f is above s_d: "{db.SENTENCE_FOREIGN_ABOVE}"' in s43
    assert f'The decoy is "{db.DECOY_WORDING}"' in s43
    assert f'"Recorded elsewhere" is never written as "{db.NEVER_WRITTEN}"' in s43
    assert f'by "{db.DECOY_WORDING}"' in draft["6.4"]
    places = ("short l.22", "short l.224", "long l.407", "Appendix 1 l.35")
    assert len(db.REPLACED_WORDING) == 4
    for phrase, place in zip(db.REPLACED_WORDING, places, strict=True):
        assert f'"{phrase}", {place}' in draft["6.4"]
    assert db.SENTENCE == ("s_d of 242 decoys and s_f of 242 nearest foreign values equalled a value recorded for a "
                           "recommendation of another conflict family.")
    assert db.SENTENCE_FOREIGN_ABOVE == ("Foreign values were recorded elsewhere more often than decoys, so the "
                                         "decoy controls this property only in part.")
    assert db.DECOY_WORDING == "a value that no recorded source gives for that recommendation"
    # the plan fixes the same text (a difference between the two files would have to be reported)
    for text in (db.SENTENCE, db.SENTENCE_FOREIGN_ABOVE, db.DECOY_WORDING, db.NEVER_WRITTEN, *db.REPLACED_WORDING):
        assert text in plan


def test_label_interval_rule_decision_and_place_are_those_of_the_draft(draft):
    assert db.LABEL == "exploratory, post hoc" and db.TAG == "(exploratory, post hoc)"
    assert f'Every row of this section is labelled "{db.LABEL}"' in draft["4.0"]
    assert f'when printed in running text, ends "{db.TAG}" or with the longer tag' in draft["4.0"]
    assert "tables carry the label in the caption" in draft["4.0"]
    assert "tag" not in draft["4.3"]                          # section 4.3 fixes no longer tag
    assert db.INTERVAL_RULE in draft["4.3"] and db.INTERVAL_RULE.endswith("so no interval.")
    assert f"**Decision.** {db.DECISION}" in draft["4.3"]
    assert f"**Place.** {db.PLACE}." in draft["4.3"]
    assert f"output `{db.TABLE_FILE}`, fixed by its SHA-256; registry keys `{db.KEY_PREFIX}.*`" in draft["4.3"]
    assert f"| `{db.TABLE_FILE}` | 4.3 |" in draft["7"]
    assert "| `decoy_balance.py table` (S4) | frozen atoms | yes |" in draft["1.3"]
    assert db.TABLE_FILE in gate.listed_files() and set(gate.module_files(NAME)) <= set(gate.listed_files())


def test_table_layout_is_that_of_the_draft(draft, known_table):
    s43 = draft["4.3"]
    assert "| " + " | ".join(db.PART_A_HEADER) + " |" in s43
    for v in db.VERSIONS:
        assert f"| {v} |" in s43
    assert db.VERSIONS == ("Other family (governs the sentence)", "Other item (the registered function unchanged)")
    assert 'in two columns ("' + '", "'.join(db.PART_B_HEADER) + '")' in s43
    (origin, lo), (rnd, lr), (side, ls) = db.BLOCKS
    assert f"Three blocks: {origin} (" in s43 and f"of the item's decoy rule: {', '.join(lo)});" in s43
    assert f"; {rnd} (`atom_flags.roundness_ok`: {', '.join(lr)});" in s43
    assert f'; {side} (`atom_flags.answer_side` applied to the decoy value: "{ls[0]}", "{ls[1]}", {ls[2]}).' in s43
    assert db.part_a_lines(known_table) == [
        "| Version | s_f | s_d | Both | Foreign only | Decoy only | Neither |", "|---|---|---|---|---|---|---|",
        "| Other family (governs the sentence) | 2 | 3 | 0 | 2 | 3 | 5 |",
        "| Other item (the registered function unchanged) | 6 | 4 | 3 | 3 | 1 | 3 |"]
    layout = db.part_b_layout(known_table)
    assert [blk for blk, _, _ in layout] == [origin, rnd, side] and all(h == ("Level", "Items") for _, h, _ in layout)
    assert layout[0][2] == [("rule", 4), ("borrowed", 2), ("agent", 3), ("other", 1)]
    assert layout[2][2] == [("foreign", 1), ("decoy", 6), ("undefined", 3)]


# ------------------------------------------------------------------ the file
def test_csv_layout_label_and_interval_rule_on_every_row(known_table):
    text = db.table_csv(known_table)
    assert "\r" not in text and text.endswith("\n") and text == db.table_csv(db.read_table(text))
    lines = text.split("\n")
    assert lines[0] == "Part,Block,Version,s_f,s_d,Both,Foreign only,Decoy only,Neither,Level,Items,Interval rule,Label"
    d = pd.read_csv(pd.io.common.StringIO(text), keep_default_na=False, dtype=str)
    assert list(d.columns) == list(db.CSV_COLUMNS) and d["Part"].tolist() == ["a"] * 2 + ["b"] * 10
    assert d["Label"].eq("exploratory, post hoc").all()       # main-study rows: post hoc and exploratory
    assert d["Interval rule"].eq("A census of 242 items from frozen atoms, so no interval.").all()
    assert not d.apply(lambda c: c.str.contains("pre-specified")).any().any()     # no extension row in S4
    a = d[d["Part"].eq("a")]
    assert a["Version"].tolist() == list(db.VERSIONS) and a[["Level", "Items", "Block"]].eq("").all().all()
    assert a[list(db.PART_A_HEADER[1:])].astype(int).values.tolist() == [[2, 3, 0, 2, 3, 5], [6, 4, 3, 3, 1, 3]]
    b = d[d["Part"].eq("b")]
    assert list(zip(b["Block"], b["Level"], b["Items"].astype(int), strict=True)) == KNOWN_B
    assert b[list(db.PART_A_HEADER)].eq("").all().all()       # part b: two columns, no cross table with part a
    assert db.read_table(text) == known_table


def test_read_table_refuses_another_layout(known_table):
    text = db.table_csv(known_table)
    for bad in (text.replace("exploratory, post hoc", "pre-specified, not independent of the main results"),
                text.replace("so no interval.", "BCa interval."), text.replace("Part,Block", "Part,Group", 1),
                text.replace("(governs the sentence),2,3", "(governs the sentence),3,3"),
                text.replace("\na,,", "\nc,,", 1), text.replace(",rule,4,", ",rule,5,"),
                "\n".join(ln for ln in text.split("\n") if not ln.startswith("a,"))):
        assert bad != text
        with pytest.raises(ValueError):
            db.read_table(bad)


# ------------------------------------------------------------------ keys and sentences
def test_key_names_values_and_notes(known_table):
    entries = db.keys(known_table)
    assert list(entries) == KEYS and len(entries) == 23
    values = {k: e["value"] for k, e in entries.items()}
    assert values == {"bal.n_items": 10, "bal.family.s_f": 2, "bal.family.s_d": 3, "bal.family.both": 0,
                      "bal.family.foreign_only": 2, "bal.family.decoy_only": 3, "bal.family.neither": 5,
                      "bal.item.s_f": 6, "bal.item.s_d": 4, "bal.item.both": 3, "bal.item.foreign_only": 3,
                      "bal.item.decoy_only": 1, "bal.item.neither": 3, "bal.origin.rule": 4,
                      "bal.origin.borrowed": 2, "bal.origin.agent": 3, "bal.origin.other": 1,
                      "bal.roundness.true": 5, "bal.roundness.false": 2, "bal.roundness.undefined": 3,
                      "bal.side.foreign": 1, "bal.side.decoy": 6, "bal.side.undefined": 3}
    for k, e in entries.items():
        assert k.startswith("bal.") and numbers.PH.fullmatch("{{" + k + "}}")
        assert isinstance(e["value"], int) and e["display"] == str(e["value"])
        assert "exploratory, post hoc" in e["note"] and "so no interval." in e["note"] and "No decision." in e["note"]
        assert "pre-specified" not in e["note"]
    big = {"n_items": 1500, "a": [dict(r, Neither=r["Neither"] + 1490) for r in known_table["a"]],
           "b": [dict(r, Items=r["Items"] + (1490 if r["Level"] in ("rule", "true", "decoy") else 0))
                 for r in known_table["b"]]}
    assert db.keys(big)["bal.n_items"]["display"] == "1.500"   # the thousands separator of the registry


def test_sentences_take_their_numbers_from_registry_keys_only(known_table):
    one = db.sentence_templates(known_table)
    assert one == ["{{bal.family.s_d}} of {{bal.n_items}} decoys and {{bal.family.s_f}} of {{bal.n_items}} nearest "
                   "foreign values equalled a value recorded for a recommendation of another conflict family."]
    assert not re.search(r"\d", numbers.PH.sub("", one[0]))   # no digit is typed in the sentence
    assert set(numbers.PH.findall(one[0])) <= set(db.keys(known_table))
    assert _render(one[0], db.keys(known_table)) == (
        "3 of 10 decoys and 2 of 10 nearest foreign values equalled a value recorded for a recommendation of "
        "another conflict family.")
    assert _render(one[0], db.keys(known_table)) == db.SENTENCE.replace("s_d", "3").replace("s_f", "2").replace(
        "242", "10")


def test_second_sentence_only_when_foreign_is_above_decoy_in_the_governing_version(known, known_table):
    assert db.second_sentence_applies(3, 2) and not db.second_sentence_applies(2, 2)
    assert not db.second_sentence_applies(2, 3)
    assert len(db.sentence_templates(known_table)) == 1       # other family 2 against 3; other item 6 against 4
    assert known_table["a"][1]["s_f"] > known_table["a"][1]["s_d"]
    above = db.balance_table(known, ["B", "C", "E"])           # other family: 2 against 0
    assert db.governing(above)["s_f"] == 2 and db.governing(above)["s_d"] == 0
    assert db.sentence_templates(above)[1:] == [db.SENTENCE_FOREIGN_ABOVE]
    equal = db.balance_table(known, ["A1", "B"])               # other family: 1 against 1; other item 2 against 1
    assert (db.governing(equal)["s_f"], db.governing(equal)["s_d"]) == (1, 1) and equal["a"][1]["s_f"] == 2
    assert len(db.sentence_templates(equal)) == 1


def test_running_text_ends_with_the_tag_and_tables_do_not(known):
    above = db.balance_table(known, ["B", "C", "E"])
    plain, tagged = db.sentence_templates(above), db.sentence_templates(above, running_text=True)
    assert len(plain) == len(tagged) == 2
    for p, t in zip(plain, tagged, strict=True):
        assert t == p[:-1] + " (exploratory, post hoc)." and "post hoc" not in p
    assert db.tagged("A sentence.") == "A sentence (exploratory, post hoc)."
    with pytest.raises(ValueError):
        db.tagged("No full stop")


def test_wording_problems_finds_the_replaced_phrases_and_nothing_else():
    assert db.wording_problems(f"The decoy is {db.DECOY_WORDING}. Label 5 stays: undocumented values.") == []
    text = "matched with a comparable\nundocumented   value, or Matched Undocumented Values"
    assert db.wording_problems(text) == ["a comparable undocumented value", "matched undocumented values"]
    assert db.wording_problems("it was documented for this recommendation") == [db.NEVER_WRITTEN]
    assert db.wording_problems(" ".join(db.REPLACED_WORDING)) == list(db.REPLACED_WORDING)
    assert db.wording_problems(db.SENTENCE + " " + db.SENTENCE_FOREIGN_ABOVE) == []


# ------------------------------------------------------------------ the commands
def _csv(fz) -> str:
    return db.table_csv(db.balance_table(fz.atoms, db.h1_items(fz)))


def _forbid_frames(monkeypatch):
    def no(*_a, **_k):
        raise AssertionError("an atoms-only command read a frame or called the gate")

    monkeypatch.setattr(pd, "read_parquet", no)
    monkeypatch.setattr(gate, "read_frame", no)
    monkeypatch.setattr(gate, "require_filed", no)
    monkeypatch.setattr(gate, "extension_gate", no)


def test_table_command_needs_no_record_reads_no_frame_and_writes_no_key(tmp_path, monkeypatch, known_fz, capsys):
    drv, before = a7.load_driver(NAME), a7.real_registry_sha256()
    root = tmp_path / "bare"                                  # no record, no hash list, no frame
    root.mkdir()
    a7.temp_registry(monkeypatch, root)
    _forbid_frames(monkeypatch)
    assert drv.main(["table"], root=root, fz=known_fz) == 0
    out = root / "results" / "tables" / "decoy_balance.csv"
    assert out.read_bytes() == _csv(known_fz).encode("utf-8") and b"\r" not in out.read_bytes()
    assert drv.main(["table", "--out", "scratch/other.csv"], root=root, fz=known_fz) == 0
    assert (root / "scratch" / "other.csv").read_bytes() == out.read_bytes()
    far = tmp_path / "elsewhere" / "t.csv"
    assert drv.main(["table", "--out", str(far)], root=root, fz=known_fz) == 0 and far.read_bytes() == out.read_bytes()
    assert a7.read_registry(root) == {} and not (root / RECORD).exists()
    assert sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()) == [
        "results/tables/decoy_balance.csv", "scratch/other.csv"]
    printed = capsys.readouterr().out
    assert "| Other family (governs the sentence) | 2 | 3 | 0 | 2 | 3 | 5 |" in printed
    assert "exploratory, post hoc" in printed and "so no interval." in printed
    assert a7.real_registry_sha256() == before


def test_keys_command_needs_the_filing_record(tmp_path, monkeypatch, known_fz):
    drv, before = a7.load_driver(NAME), a7.real_registry_sha256()
    closed = a7.make_root(tmp_path / "closed", modules=[NAME], files={db.TABLE_FILE: _csv(known_fz)}, filed=False)
    a7.temp_registry(monkeypatch, closed)
    with pytest.raises(gate.Refused) as e:
        drv.main(["keys"], root=closed, fz=known_fz)
    assert e.value.gate == "filed" and a7.read_registry(closed) == {} and not (closed / RECORD).exists()
    filed = a7.make_root(tmp_path / "filed", modules=[NAME], files={db.TABLE_FILE: _csv(known_fz)})
    a7.temp_registry(monkeypatch, filed)
    assert drv.main(["keys"], root=filed, fz=known_fz) == 0
    reg, want = a7.read_registry(filed), db.keys(db.read_table(_csv(known_fz)))
    assert list(reg) == sorted(KEYS)
    assert {k: e["value"] for k, e in reg.items()} == {k: e["value"] for k, e in want.items()}
    assert (reg["bal.family.s_f"]["value"], reg["bal.family.s_d"]["value"], reg["bal.n_items"]["value"]) == (2, 3, 10)
    assert all(e["source"] == "scripts/analysis/decoy_balance.py" and "exploratory, post hoc" in e["note"]
               for e in reg.values())
    rec = json.loads((filed / RECORD).read_text(encoding="utf-8"))
    assert rec["label"] == "exploratory, post hoc" and rec["second_sentence"] is False
    assert rec["gate"]["addendum_7"]["url"] == a7.URL and rec["gate"]["callers"] == [NAME]
    assert set(rec["gate"]["code"]) == {gate.GATE, *gate.module_files(NAME)[:2], db.TABLE_FILE}
    assert rec["keys"] == {k: {"value": e["value"], "display": e["display"]} for k, e in want.items()}
    assert rec["sentences"]["table"] == db.sentence_templates(db.read_table(_csv(known_fz)))
    assert rec["sentences"]["running_text"][0].endswith("(exploratory, post hoc).")
    assert a7.real_registry_sha256() == before                # the real registry was not written


def test_keys_command_needs_the_filed_table(tmp_path, monkeypatch, known, known_fz):
    drv, before = a7.load_driver(NAME), a7.real_registry_sha256()
    # the table lies in the root but the hash list does not hold it
    unlisted = a7.make_root(tmp_path / "unlisted", modules=[NAME])
    a7.temp_registry(monkeypatch, unlisted)
    (unlisted / "results" / "tables").mkdir(parents=True)
    (unlisted / db.TABLE_FILE).write_bytes(_csv(known_fz).encode("utf-8"))
    with pytest.raises(gate.Refused) as e:
        drv.main(["keys"], root=unlisted, fz=known_fz)
    assert e.value.gate == "hashes" and a7.read_registry(unlisted) == {}
    # the table changed after the hash list was written
    changed = a7.make_root(tmp_path / "changed", modules=[NAME], files={db.TABLE_FILE: _csv(known_fz)})
    a7.temp_registry(monkeypatch, changed)
    (changed / db.TABLE_FILE).write_bytes(_csv(_Fz(known, ["B", "C", "E"])).encode("utf-8"))
    with pytest.raises(gate.Refused) as e:
        drv.main(["keys"], root=changed, fz=known_fz)
    assert e.value.gate == "hashes" and a7.read_registry(changed) == {}
    # the filed table is not the table of the frozen atoms: no key is written
    other = a7.make_root(tmp_path / "other", modules=[NAME], files={db.TABLE_FILE: _csv(_Fz(known, ["B", "C", "E"]))})
    a7.temp_registry(monkeypatch, other)
    with pytest.raises(drv.Mismatch):
        drv.main(["keys"], root=other, fz=known_fz)
    assert a7.read_registry(other) == {} and not (other / RECORD).exists()
    assert a7.real_registry_sha256() == before


def test_keys_command_refuses_code_that_is_not_the_filed_code(tmp_path, monkeypatch, known_fz):
    drv = a7.load_driver(NAME)
    root = a7.make_root(tmp_path / "code", modules=[NAME], files={db.TABLE_FILE: _csv(known_fz)})
    a7.temp_registry(monkeypatch, root)
    mod = root / gate.module_files(NAME)[0]
    mod.write_bytes(mod.read_bytes() + b"\n# changed after filing\n")
    with pytest.raises(gate.Refused) as e:
        drv.main(["keys"], root=root, fz=known_fz)
    assert e.value.gate == "hashes" and a7.read_registry(root) == {}


def _functions(path: Path) -> dict:
    return {n.name: n for n in ast.walk(ast.parse(path.read_text(encoding="utf-8"))) if isinstance(n, ast.FunctionDef)}


def _calls(node) -> list[str]:
    return [ast.unparse(c.func) for c in ast.walk(node) if isinstance(c, ast.Call)]


def test_every_command_that_writes_a_key_calls_the_gate_in_its_first_line():
    drv = a7.load_driver(NAME)
    src = Path(drv.__file__)
    fns = _functions(src)
    putters = [n for n, f in fns.items() if "numbers.put" in _calls(f)]
    assert putters == ["cmd_keys"]
    first = fns["cmd_keys"].body[0]
    assert isinstance(first, ast.Assign) and ast.unparse(first.value.func) == "gate.require_filed"
    assert ast.unparse(first.value.args[0]) == "root" and "OUT" in ast.unparse(first.value)   # the table is needed
    assert drv.OUT == db.TABLE_FILE == "results/tables/decoy_balance.csv"
    puts = [c for c in ast.walk(fns["cmd_keys"]) if isinstance(c, ast.Call) and ast.unparse(c.func) == "numbers.put"]
    assert len(puts) == 1 and {k.arg: ast.unparse(k.value) for k in puts[0].keywords}["root"] == "g.root"
    assert fns["cmd_keys"].body.index(first) == 0 and first.lineno < puts[0].lineno      # the gate, then the keys
    table = _calls(fns["cmd_table"]) + _calls(fns["_table"]) + _calls(fns["_show"])
    assert not [c for c in table if c.startswith("numbers.") or c in ("gate.require_filed", "gate.read_frame",
                                                                      "gate.extension_gate")]
    text = src.read_text(encoding="utf-8")
    assert "caller=" not in text and "read_parquet" not in text and "import put" not in text
    assert set(drv.main.__code__.co_varnames[:3]) == {"argv", "root", "fz"}
    # the analysis module makes no registry call, opens no frame and has no command line
    mod = Path(db.__file__).read_text(encoding="utf-8")
    assert "numbers" not in [a.name.split(".")[-1] for n in ast.walk(ast.parse(mod))
                             if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names]
    assert "read_parquet" not in mod and "read_frame" not in mod and "argparse" not in mod and "__main__" not in mod


def test_the_driver_offers_no_way_around_the_gate(tmp_path, monkeypatch, known_fz):
    drv = a7.load_driver(NAME)
    closed = a7.make_root(tmp_path / "closed", modules=[NAME], files={db.TABLE_FILE: _csv(known_fz)}, filed=False)
    a7.temp_registry(monkeypatch, closed)
    for extra in (["--force"], ["--dry-run"], ["--no-gate"], ["--out", "x.csv"]):
        with pytest.raises(SystemExit):
            drv.main(["keys", *extra], root=closed, fz=known_fz)      # no such option
    with pytest.raises(SystemExit):
        drv.main(["extension"], root=closed, fz=known_fz)             # S4 has no extension command
    assert a7.read_registry(closed) == {}
