"""S4 of Addendum 7: decoy balance table and wording (plan: review/method_upgrade_2026-12-23/
stored_upgrades_spec_v2.md, section S4; addendum draft: addendum7_draft_stored.md, sections 4.0, 4.3 and 6.4).
Written by an AI agent (Claude) on 24 December 2026; no person has checked this code.

A post hoc analysis of the main study, labelled "exploratory, post hoc". It reads the frozen atoms only: no answer of
a model, no label and no parsed value. It carries no decision and changes no registered decision, title or
contribution.

Estimand (addendum 4.3). On the items of H1 (242 on the frozen atoms):
  s_f   the number of nearest foreign values that equal a recorded value of an item of another conflict family
        (same kind, unit and slot, within the tolerance of the item; drugs: the same regimen);
  s_d   the same number for the decoys.
A census of the items, so no interval. Two versions are printed:
  other family   a new function, matches_other_family: the test of addendum5.matches_other_record, with every indexed
                 atom skipped whose atom_flags.family_id equals that of the item. This version governs the sentence;
  other item     addendum5.matches_other_record, called unchanged (it skips the item itself only). Items of one
                 conflict family share the nearest foreign value by construction, so this version counts them as
                 "recorded elsewhere".
Part b of Table A6.21: counts of the items by level in three blocks (decoy origin, roundness, side of the decoy
relative to the MoH value), two columns ("Level", "Items"), no cross table with part a. No Delta by stratum.

Readings where the texts leave a choice open (each is marked at its line and listed in
review/addendum7_build_2026-12-24/decoy_balance.md):
  - "the 242": the items with in_h1 of the per-atom table (build_frame.atom_meta), the set of the registered H1;
  - "nearest foreign value": the first item of atom_flags.conflicting_items, the one that atom_flags.family_key and
    atom_flags.roundness_ok use;
  - "the decoy": the single decoy item of the atom; an item with no decoy or with several is refused, not guessed;
  - a recorded item becomes a value through atom_rules._item_value, as in the registered strict rule
    (atom_rules.foreign_matches_moh_elsewhere);
  - "another conflict family": every indexed atom whose family id is not that of the item, an atom without a
    conflict family included (4.3, "Functions", defines the skip by equality of atom_flags.family_id; the counts
    that the addendum states are those of this reading);
  - the tag "(exploratory, post hoc)" stands inside the sentence, before its full stop.

Registry keys (written by scripts/analysis/decoy_balance.py keys, behind the gate of Addendum 7; this module makes
no registry call):
  bal.n_items
  bal.family.{s_f,s_d,both,foreign_only,decoy_only,neither}     other family (governs the sentence)
  bal.item.{s_f,s_d,both,foreign_only,decoy_only,neither}       other item (the registered function unchanged)
  bal.origin.{rule,borrowed,agent,other}
  bal.roundness.{true,false,undefined}
  bal.side.{foreign,decoy,undefined}
"""
from __future__ import annotations

import csv
import io
import re
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence

import pandas as pd

from vnsoc.analysis import addendum5 as a5
from vnsoc.analysis import atom_rules as ar
from vnsoc.analysis import results_main as rm
from vnsoc.grade import matches
from vnsoc.match import atom_flags as af

# ------------------------------------------------------------------ fixed text (addendum 4.0, 4.3, 6.4)
# Every constant of this block is a copy of the addendum draft; tests/test_decoy_balance.py checks each against it.
LABEL = "exploratory, post hoc"                       # 4.0: every row of section 4
TAG = "(exploratory, post hoc)"                       # 4.0: end of a fixed sentence in running text; 4.3: no longer tag
INTERVAL_RULE = "A census of 242 items from frozen atoms, so no interval."      # 4.3, Estimand
DECISION = "No decision."                             # 4.3
PLACE = "Appendix 6, Table A6.21"                     # 4.3
TABLE_FILE = "results/tables/decoy_balance.csv"       # 4.3 and section 7; fixed by its SHA-256
KEY_PREFIX = "bal"                                    # 4.3: registry keys bal.*
ITEM_SET = "in_h1"                                    # "the 242": the items of H1 (reading, see the docstring)

VERSION_FAMILY = "Other family (governs the sentence)"
VERSION_ITEM = "Other item (the registered function unchanged)"
VERSIONS = (VERSION_FAMILY, VERSION_ITEM)
PART_A_HEADER = ("Version", "s_f", "s_d", "Both", "Foreign only", "Decoy only", "Neither")
CELLS = ("Both", "Foreign only", "Decoy only", "Neither")
PART_B_HEADER = ("Level", "Items")
BLOCK_ORIGIN = "decoy origin"
BLOCK_ROUNDNESS = "roundness"
BLOCK_SIDE = "side of the decoy relative to the MoH value"
UNDEFINED = "undefined"
BLOCKS = ((BLOCK_ORIGIN, ("rule", "borrowed", "agent", "other")),
          (BLOCK_ROUNDNESS, ("true", "false", UNDEFINED)),
          (BLOCK_SIDE, ("foreign", "decoy", UNDEFINED)))

DECOY_WORDING = "a value that no recorded source gives for that recommendation"
REPLACED_WORDING = ("a comparable undocumented value", "a comparable undocumented one",
                    "undocumented values at a matched distance", "matched undocumented values")      # 6.4
NEVER_WRITTEN = "documented for this recommendation"  # 4.3: "Recorded elsewhere" is never written so
SENTENCE = ("s_d of 242 decoys and s_f of 242 nearest foreign values equalled a value recorded for a recommendation "
            "of another conflict family.")
SENTENCE_FOREIGN_ABOVE = ("Foreign values were recorded elsewhere more often than decoys, so the decoy controls this "
                          "property only in part.")

CSV_COLUMNS = ("Part", "Block", *PART_A_HEADER, *PART_B_HEADER, "Interval rule", "Label")
PER_ITEM_COLUMNS = ("atom_id", "conflict_family", "foreign_family", "decoy_family", "foreign_item", "decoy_item")
_KEY_VERSION = {VERSION_FAMILY: "family", VERSION_ITEM: "item"}
_KEY_BLOCK = {BLOCK_ORIGIN: "origin", BLOCK_ROUNDNESS: "roundness", BLOCK_SIDE: "side"}
_KEY_FIELD = {"s_f": "s_f", "s_d": "s_d", "Both": "both", "Foreign only": "foreign_only",
              "Decoy only": "decoy_only", "Neither": "neither"}
KEY_N = f"{KEY_PREFIX}.n_items"
_SYMBOL = re.compile(r"\bs_d\b|\bs_f\b|\b242\b")


# ------------------------------------------------------------------ items and their two values
def h1_items(fz) -> list[str]:
    """The items of H1 in the order of the per-atom table (242 on the frozen atoms). Addendum 4.3 says "the 242":
    the set of the registered H1 (in_h1 of build_frame.atom_meta), the reading closest to the analysis it mirrors."""
    m = fz.meta
    return m.index[m[ITEM_SET].astype(bool)].tolist()


def nearest_foreign(atom: dict) -> dict:
    """The nearest conflicting foreign item of the atom: the first of atom_flags.conflicting_items (nearest to the
    MoH set first), the item on which atom_flags.family_key and roundness_ok rest."""
    conf = af.conflicting_items(atom)
    if not conf:
        raise ValueError(f"{atom['atom_id']}: mẩu không có giá trị nước ngoài xung đột")
    return conf[0][1]                                 # addendum 4.3: "nearest foreign value" (reading: nearest first)


def decoy_item(atom: dict) -> dict:
    """The decoy of the atom. Addendum 4.3 speaks of "the decoy": an atom with no decoy item or with several is
    refused (each of the 242 items has exactly one; a test shows it on the frozen atoms)."""
    dec = list(atom.get("decoy") or [])
    if len(dec) != 1:
        raise ValueError(f"{atom['atom_id']}: cần đúng một giá trị mồi, có {len(dec)}")
    return dec[0]


def item_value(it: dict, atom: dict):
    """A recorded item as a value in the unit of the atom: atom_rules._item_value, the conversion of the registered
    strict rule (atom_rules.foreign_matches_moh_elsewhere). Neither text names a conversion (reading; see docstring)."""
    return ar._item_value(it, atom)


def family_ids(atoms: Iterable[dict]) -> dict[str, str | None]:
    """{atom_id: atom_flags.family_id(atom)}; None for an atom that is not a conflict atom."""
    return {a["atom_id"]: af.family_id(a) for a in atoms}


# ------------------------------------------------------------------ recorded elsewhere
def matches_other_family(val, atom: dict, index: Mapping, families: Mapping[str, str | None]) -> str | None:
    """atom_id of the first recorded foreign or superseded value of an atom of ANOTHER conflict family (same kind,
    unit, slot type) that `val` equals within the frozen tolerance of `atom` (drugs: the same regimen), else None.
    The test of addendum5.matches_other_record; the only difference is the skip (addendum 4.3, "Functions"): every
    indexed atom whose atom_flags.family_id equals that of the item is skipped, the item itself included.
    `index`: addendum5.other_record_index; `families`: family_ids of the indexed atoms."""
    fam = af.family_id(atom)
    if fam is None:
        raise ValueError(f"{atom['atom_id']}: mẩu không có nhóm xung đột (không phải mẩu xung đột)")
    key = ar._value_key(val, atom) + (atom.get("slot_type"),)
    kind = atom["value_kind"]
    for aid, it, _ in index.get(key, ()):
        # addendum 4.3, "Functions": skipped when the family id equals that of the item. An atom without a conflict
        # family (None) is never equal to it and stays a holder (reading; see the module docstring).
        if aid == atom["atom_id"] or families[aid] == fam:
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


def recorded_elsewhere(atoms: Mapping[str, dict], ids: Sequence[str]) -> pd.DataFrame:
    """One row per item of `ids`, in that order: whether its nearest foreign value and its decoy equal a recorded
    value of another conflict family (foreign_family, decoy_family) and of another item (foreign_item, decoy_item:
    addendum5.matches_other_record, unchanged). The index is addendum5.other_record_index over all `atoms`, as in
    A5.3 of Addendum 5."""
    index = a5.other_record_index(atoms.values())
    families = family_ids(atoms.values())
    rows = []
    for aid in ids:
        a = atoms[aid]
        vf, vd = item_value(nearest_foreign(a), a), item_value(decoy_item(a), a)
        rows.append({"atom_id": aid, "conflict_family": families[aid],
                     "foreign_family": matches_other_family(vf, a, index, families) is not None,
                     "decoy_family": matches_other_family(vd, a, index, families) is not None,
                     "foreign_item": a5.matches_other_record(vf, a, index) is not None,
                     "decoy_item": a5.matches_other_record(vd, a, index) is not None})
    return pd.DataFrame(rows, columns=list(PER_ITEM_COLUMNS))


def cross_table(foreign: Iterable[bool], decoy: Iterable[bool]) -> dict[str, int]:
    """s_f, s_d and the four cells of the cross table of two flags over the same items."""
    pairs = [(bool(f), bool(d)) for f, d in zip(foreign, decoy, strict=True)]
    c = Counter(pairs)
    return {"s_f": sum(f for f, _ in pairs), "s_d": sum(d for _, d in pairs), "Both": c[(True, True)],
            "Foreign only": c[(True, False)], "Decoy only": c[(False, True)], "Neither": c[(False, False)]}


def part_a(per_item: pd.DataFrame) -> list[dict]:
    """The two rows of part a of Table A6.21, in the fixed order: other family, other item."""
    out = []
    for version, f, d in ((VERSION_FAMILY, "foreign_family", "decoy_family"),
                          (VERSION_ITEM, "foreign_item", "decoy_item")):
        out.append({"Version": version, **cross_table(per_item[f], per_item[d])})
    return out


# ------------------------------------------------------------------ part b: three blocks of levels
def origin_level(atom: dict) -> str:
    """results_main.decoy_origin of the item's decoy rule: rule, borrowed, agent or other."""
    return rm.decoy_origin(atom.get("decoy_rule"))


def roundness_level(atom: dict) -> str:
    """atom_flags.roundness_ok: true, false or undefined (None: not a num or bp item, or roundness not comparable)."""
    r = af.roundness_ok(atom)
    return UNDEFINED if r is None else ("true" if r else "false")


def side_level(atom: dict) -> str:
    """atom_flags.answer_side applied to the decoy value: "foreign" (the side of the nearest foreign value), "decoy"
    (the other side of the MoH value) or undefined (None: not a num or bp item, or on neither side)."""
    return af.answer_side(item_value(decoy_item(atom), atom), atom) or UNDEFINED


_LEVEL = {BLOCK_ORIGIN: origin_level, BLOCK_ROUNDNESS: roundness_level, BLOCK_SIDE: side_level}


def part_b(atoms: Mapping[str, dict], ids: Sequence[str]) -> list[dict]:
    """Part b of Table A6.21: the count of the items at each level of each block, in the fixed order, a level
    without item included. A level outside the fixed list is an error, not a new row."""
    out = []
    for block, levels in BLOCKS:
        c = Counter(_LEVEL[block](atoms[aid]) for aid in ids)
        unknown = sorted(set(c) - set(levels))
        if unknown:
            raise ValueError(f"{block}: mức ngoài danh sách cố định {unknown}")
        out += [{"Block": block, "Level": lv, "Items": int(c[lv])} for lv in levels]
    return out


def balance_table(atoms: Mapping[str, dict], ids: Sequence[str]) -> dict:
    """Both parts of Table A6.21 for the items `ids` of `atoms` (all frozen atoms: the index runs over them)."""
    ids = list(ids)
    if len(set(ids)) != len(ids):
        raise ValueError("danh sách mẩu có mẩu lặp")
    return check_table({"n_items": len(ids), "a": part_a(recorded_elsewhere(atoms, ids)), "b": part_b(atoms, ids)})


def check_table(table: Mapping) -> dict:
    """The table with its internal identities checked: fixed rows in the fixed order, s_f = Both + Foreign only,
    s_d = Both + Decoy only, the four cells of each version and the levels of each block add up to the items."""
    n, a, b = table["n_items"], list(table["a"]), list(table["b"])
    if [r["Version"] for r in a] != list(VERSIONS):
        raise ValueError(f"phần a: cần hai dòng {VERSIONS}")
    for r in a:
        if r["s_f"] != r["Both"] + r["Foreign only"] or r["s_d"] != r["Both"] + r["Decoy only"] \
                or sum(r[c] for c in CELLS) != n or min(r[c] for c in CELLS) < 0:
            raise ValueError(f"phần a, {r['Version']}: các ô không khớp với {n} mẩu")
    if [(r["Block"], r["Level"]) for r in b] != [(blk, lv) for blk, levels in BLOCKS for lv in levels]:
        raise ValueError("phần b: các khối hoặc các mức không đúng danh sách cố định")
    for blk, _ in BLOCKS:
        got = [r["Items"] for r in b if r["Block"] == blk]
        if sum(got) != n or min(got) < 0:
            raise ValueError(f"phần b, {blk}: tổng các mức khác {n} mẩu")
    return {"n_items": int(n), "a": a, "b": b}


def governing(table: Mapping) -> dict:
    """The row that governs the sentence: other family."""
    return next(r for r in table["a"] if r["Version"] == VERSION_FAMILY)


# ------------------------------------------------------------------ the file results/tables/decoy_balance.csv
def table_csv(table: Mapping) -> str:
    """The text of results/tables/decoy_balance.csv: the two rows of part a (columns of PART_A_HEADER) and the rows
    of part b (Block, and the two columns of PART_B_HEADER); every row names its interval rule and carries the
    label. Line ends are LF; the same table gives the same bytes."""
    t = check_table(table)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(CSV_COLUMNS), lineterminator="\n")
    w.writeheader()
    for r in t["a"]:
        w.writerow({"Part": "a", "Block": "", **{k: r[k] for k in PART_A_HEADER}, "Level": "", "Items": "",
                    "Interval rule": INTERVAL_RULE, "Label": LABEL})
    for r in t["b"]:
        w.writerow({"Part": "b", "Block": r["Block"], **{k: "" for k in PART_A_HEADER}, "Level": r["Level"],
                    "Items": r["Items"], "Interval rule": INTERVAL_RULE, "Label": LABEL})
    return buf.getvalue()


def read_table(text: str) -> dict:
    """The table of a decoy_balance.csv text. Refuses another header, another label or interval rule, a row of an
    unknown part and a table whose counts do not add up (check_table)."""
    rows = list(csv.DictReader(io.StringIO(text)))
    head = next(csv.reader(io.StringIO(text)), [])
    if tuple(head) != CSV_COLUMNS:
        raise ValueError(f"{TABLE_FILE}: tiêu đề cột khác bố cục cố định")
    a, b = [], []
    for r in rows:
        if r["Interval rule"] != INTERVAL_RULE or r["Label"] != LABEL:
            raise ValueError(f"{TABLE_FILE}: dòng thiếu quy tắc khoảng tin cậy hoặc nhãn cố định")
        if r["Part"] == "a":
            a.append({"Version": r["Version"], **{k: int(r[k]) for k in PART_A_HEADER[1:]}})
        elif r["Part"] == "b":
            b.append({"Block": r["Block"], "Level": r["Level"], "Items": int(r["Items"])})
        else:
            raise ValueError(f"{TABLE_FILE}: phần không rõ {r['Part']!r}")
    if not a:
        raise ValueError(f"{TABLE_FILE}: thiếu phần a")
    return check_table({"n_items": sum(a[0][c] for c in CELLS), "a": a, "b": b})


def part_a_lines(table: Mapping) -> list[str]:
    """Part a in the layout of the addendum table (markdown): header, rule, the two rows."""
    rows = [PART_A_HEADER, *([str(r[k]) for k in PART_A_HEADER] for r in table["a"])]
    lines = ["| " + " | ".join(r) + " |" for r in rows]
    return [lines[0], "|" + "---|" * len(PART_A_HEADER), *lines[1:]]


def part_b_layout(table: Mapping) -> list[tuple[str, tuple[str, str], list[tuple[str, int]]]]:
    """Part b in its fixed layout: for each block its name, the two column heads and the rows (level, items)."""
    return [(blk, PART_B_HEADER, [(r["Level"], r["Items"]) for r in table["b"] if r["Block"] == blk])
            for blk, _ in BLOCKS]


# ------------------------------------------------------------------ registry keys and fixed sentences
def _note(what: str) -> str:
    return (f"KHÁM PHÁ, HẬU KIỂM ({LABEL}); Addendum 7 mục 4.3 (S4), {PLACE}; {what}; đếm từ atoms đóng "
            f"băng, không đọc câu trả lời nào; quy tắc khoảng: {INTERVAL_RULE} {DECISION}")


def keys(table: Mapping) -> dict[str, dict]:
    """{registry key: {"value", "display", "note"}} of the table, in a fixed order. Counts only: a census has no
    interval and the fixed sentence prints counts."""
    t = check_table(table)
    out = {KEY_N: {"value": t["n_items"], "note": _note("số mẩu của tập H1 được đếm")}}
    for r in t["a"]:
        for field, name in _KEY_FIELD.items():
            out[f"{KEY_PREFIX}.{_KEY_VERSION[r['Version']]}.{name}"] = {
                "value": int(r[field]), "note": _note(f"phần a, phiên bản '{r['Version']}', cột '{field}'")}
    for r in t["b"]:
        out[f"{KEY_PREFIX}.{_KEY_BLOCK[r['Block']]}.{r['Level']}"] = {
            "value": int(r["Items"]), "note": _note(f"phần b, khối '{r['Block']}', mức '{r['Level']}'")}
    for e in out.values():
        e["display"] = f"{e['value']:,}".replace(",", ".")       # Vietnamese thousands separator, as in the registry
    return out


def second_sentence_applies(s_f: int, s_d: int) -> bool:
    """Addendum 4.3: the second sentence is printed "If s_f is above s_d" (strictly), in the governing version."""
    return s_f > s_d


def tagged(sentence: str) -> str:
    """A fixed sentence as it is printed in running text: it ends with the tag of section 4.0. The tag stands inside
    the sentence, before its full stop (reading: 4.0 says that the sentence "ends" with the tag)."""
    if not sentence.endswith("."):
        raise ValueError("câu cố định phải kết thúc bằng dấu chấm")
    return f"{sentence[:-1]} {TAG}."                   # addendum 4.0: the sentence "ends" with the tag (reading)


def sentence_templates(table: Mapping, *, running_text: bool = False) -> list[str]:
    """The fixed sentences that the table calls for, with registry placeholders in the place of s_d, s_f and the
    number of items: no result digit is typed. The second sentence follows only when s_f is above s_d in the
    governing version. running_text=True adds the tag to each sentence (tables carry the label in the caption)."""
    place = {"s_d": f"{KEY_PREFIX}.family.s_d", "s_f": f"{KEY_PREFIX}.family.s_f", "242": KEY_N}
    first, n = _SYMBOL.subn(lambda m: "{{" + place[m.group(0)] + "}}", SENTENCE)
    if n != 4 or re.search(r"\d", re.sub(r"\{\{[^{}]*\}\}", "", first)):
        raise ValueError("câu cố định không còn đúng dạng s_d, s_f và hai lần số mẩu")
    g = governing(table)
    out = [first] + ([SENTENCE_FOREIGN_ABOVE] if second_sentence_applies(g["s_f"], g["s_d"]) else [])
    return [tagged(s) for s in out] if running_text else out


def wording_problems(text: str) -> list[str]:
    """The phrases of sections 4.3 and 6.4 that a text may not hold: the four wordings that call the decoy or its
    matches "undocumented" (replaced by DECOY_WORDING) and "documented for this recommendation". One entry per phrase
    found; spaces and case are not compared. The word "undocumented" alone is not reported: the label-5 wording of
    Addendum 5 stays."""
    flat = " ".join(text.split()).lower()
    return [p for p in (*REPLACED_WORDING, NEVER_WRITTEN) if p.lower() in flat]


__all__ = ["LABEL", "TAG", "INTERVAL_RULE", "DECISION", "PLACE", "TABLE_FILE", "KEY_PREFIX", "KEY_N", "ITEM_SET",
           "VERSION_FAMILY", "VERSION_ITEM", "VERSIONS", "PART_A_HEADER", "CELLS", "PART_B_HEADER", "BLOCK_ORIGIN",
           "BLOCK_ROUNDNESS", "BLOCK_SIDE", "UNDEFINED", "BLOCKS", "DECOY_WORDING", "REPLACED_WORDING",
           "NEVER_WRITTEN", "SENTENCE", "SENTENCE_FOREIGN_ABOVE", "CSV_COLUMNS", "PER_ITEM_COLUMNS", "h1_items",
           "nearest_foreign", "decoy_item", "item_value", "family_ids", "matches_other_family", "recorded_elsewhere",
           "cross_table", "part_a", "origin_level", "roundness_level", "side_level", "part_b", "balance_table",
           "check_table", "governing", "table_csv", "read_table", "part_a_lines", "part_b_layout", "keys",
           "second_sentence_applies", "tagged", "sentence_templates", "wording_problems"]
