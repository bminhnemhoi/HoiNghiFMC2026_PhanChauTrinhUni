"""Atom-level rules registered with Addendum 4 (review M2). Pure functions of the FROZEN atoms: nothing here reads a
model output, so every rule is fixed before the main runs.

  low_stakes(atom)              rev-clinician#7 (EXPLORATORY stratum, not a clinical judgement): a conflict on a
                                DOSE or DURATION whose nearest conflicting foreign value differs from the MoH value by
                                less than 25% of the MoH value (midpoints in the atom's unit), on an atom not marked
                                high-acuity. The size criterion never applies to thresholds, targets, blood pressure,
                                classifications, schedules, procedures or first-line choices: a cut-off such as 140/90
                                vs 130/80 mmHg reclassifies patients whatever the relative size of the gap. (Review M2
                                round 2, rev-clinician major 3: the slot branch of the first draft — 'procedure' slots
                                and durations in seconds or minutes — was removed: the 'procedure' slot holds
                                categorical indication and strategy decisions, and short durations include infusion
                                times of high-risk drugs.)
  conflicting_systems(atom)     foreign systems that hold a conflicting value item (gap > 0 to every MoH item).
  param_subject(atom, drugs)    what the atom's value is a value OF (the 'same parameter' of strict label 4).
  moh_value_index(atoms, scope) rev-novelty#4: every current MoH value of the frozen atom set (atom `vn` items and,
                                by default, the MoH values of neighbouring contexts `moh_neighbour`), indexed by value
                                kind and unit (num: canonical unit; schedule: unit; cat: the atom's category system)
                                and by the scope of the comparison (STRICT_SCOPES).
  matches_moh_elsewhere(val, atom, index)
                                the 'strict label 4' test: does an answered value equal (within the frozen grader's
                                tolerance of the answered atom, vnsoc.grade.matches) an MoH value of the frozen set in
                                the index's scope? Drug regimens must be the same regimen (each covers the other).
  foreign_matches_moh_elsewhere(atom, index)
                                the same test applied to the atom's own conflicting foreign items (pre-run count of
                                atoms at risk of a non-strict label 4).
  false_conflict_bound(...)     rev-methods#5: the B.20 input (see the docstring for the formula).

Strict label 4, registered primary scope 'param' (STRICT_PRIMARY; Addendum 4): a label-4 answer is NOT a strict
label 4 when an answered value equals, within the tolerance of the answered atom, a current MoH value of the SAME
PARAMETER in any population, level of care or document of the frozen atom set (atom values and `moh_neighbour`
values). Same parameter = same value kind, same canonical unit, same slot type and the same subject (param_subject):
  drug       the atom's `intervention` names a drug (the frozen grader's INN reading, vnsoc.normalize_vi.parse_drugs
             with the frozen drug table, compared as the set of single INNs, drug_leaves): the same INN set;
  quantity   no drug named and the value is a measured or counted quantity (num, bp, schedule): the same quantity
             name, i.e. the same `intervention` text after norm_name (case, parenthetical qualifiers, punctuation);
  choice     the value IS the intervention (value kind drugs or cat: a first-line drug or a category): the same named
             choice for the same disease (`intervention` and `disease` after norm_name). A choice name alone
             ('Kháng sinh ban đầu', initial antibiotic) is not a parameter: it needs its disease.
In every case the population, level of care, document and condition text are free (they are the 'other contexts').
The wider scopes are reported beside it: 'slot' (same kind, unit and slot type, any subject) and 'all' (same kind and
unit, the rule as worded by rev-novelty#4) contain 'param' and bound the flagged share from above; 'guideline' and
'slot_guideline' (the same MoH document, any subject) are alternative scopes, not nested with 'param'.

Thresholds written here before any main-study output exists: LOW_STAKES_REL = 0.25, the slots it applies to
(RELDIFF_SLOTS) and the procedural-time units {s, min} (proposal of rev-clinician#7; Addendum 4).
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections.abc import Iterable, Mapping

from scipy import stats

from vnsoc import normalize_vi as nv
from vnsoc.grade import matches
from vnsoc.match import atom_flags as af
from vnsoc.match.decoys import in_atom_unit

LOW_STAKES_REL = 0.25
RELDIFF_SLOTS = frozenset({"dose", "duration"})          # the only slots where the size criterion applies


# ------------------------------------------------------------------ one-sided foreign minimum met by the MoH value
ONE_SIDED_SLOTS = frozenset({"dose", "duration"})


def one_sided_satisfied(atom: dict) -> bool:
    """Review M2 round 2 (rev-clinician major 2c): a CANDIDATE false conflict — a conflict atom of a dose or duration
    slot whose every conflicting foreign item is a one-sided minimum ('>=' or '>' X; 'at least X') that some MoH
    item satisfies entirely (its lower end >= X, or > X), in the atom's unit. Such a foreign record does not
    contradict the MoH value as a recommendation; whether it is the same clinical question is decided by the AI
    audit, never by this rule alone (errata, Addendum 4 §11)."""
    if atom.get("slot_type") not in ONE_SIDED_SLOTS or atom.get("value_kind") != "num":
        return False
    if af.conflict_status(atom) != "conflict":
        return False
    conf = [it for _, it in af.conflicting_items(atom)]
    if not conf:
        return False
    for f in conf:
        if f.get("cmp") not in (">=", ">"):
            return False
        ff = in_atom_unit(f, atom)
        if ff is None:
            return False
        ok = False
        for v in atom.get("vn") or []:
            vv = in_atom_unit(v, atom) if v.get("lo") is not None else None
            if vv is None:
                continue
            if (vv.lo > ff.lo - 1e-9) if f["cmp"] == ">=" else (vv.lo > ff.lo + 1e-9):
                ok = True
                break
        if not ok:
            return False
    return True


MOH_BOUND_SLOTS = frozenset({"dose", "duration", "schedule"})


def moh_bound_met(atom: dict) -> bool:
    """Mirror of one_sided_satisfied (found by the round-2 referee on A-5904_2019-p035-070): a CANDIDATE false
    conflict — a conflict atom of a dose, duration or schedule slot whose MoH value is a one-sided bound ('not more
    than X', 'at least X') and whose every conflicting foreign item lies inside that bound, in the atom's unit
    (following the foreign value also follows the MoH recommendation). Not applied to thresholds, targets or
    classifications, where a value inside a bound is a different cut-off. Decided by the AI audit, never alone."""
    if atom.get("slot_type") not in MOH_BOUND_SLOTS or atom.get("value_kind") != "num":
        return False
    if af.conflict_status(atom) != "conflict":
        return False
    conf = [it for _, it in af.conflicting_items(atom)]
    bounds = [v for v in atom.get("vn") or [] if v.get("cmp") in ("<=", "<", ">=", ">") and v.get("lo") is not None]
    if not conf or not bounds:
        return False

    def inside(v: dict, f: dict) -> bool:
        vv, ff = in_atom_unit(v, atom), in_atom_unit(f, atom)
        if vv is None or ff is None:
            return False
        c = v["cmp"]
        if c in ("<=", "<"):
            return ff.hi <= vv.hi + 1e-9 if c == "<=" else ff.hi < vv.hi - 1e-9
        return ff.lo >= vv.lo - 1e-9 if c == ">=" else ff.lo > vv.lo + 1e-9

    return all(any(inside(v, f) for v in bounds) for f in conf)


# ------------------------------------------------------------------ conflicting foreign values
def conflicting_systems(atom: dict) -> list[str]:
    """Sorted foreign systems holding a conflicting value item (derived items ignored), as vnsoc.match.atom_flags."""
    return sorted({s for systems, _ in af.conflicting_items(atom) for s in systems})


# ------------------------------------------------------------------ low stakes (rev-clinician#7; exploratory)
def rel_diff(atom: dict) -> float | None:
    """Relative difference between the MoH value and the NEAREST conflicting foreign value (the decoy anchor pair,
    atom_flags._anchor): |f - v| / |v| on midpoints in the atom's unit (num), the larger of the systolic and diastolic
    relative differences (bp); None for other kinds, without a conflicting item, or when the MoH value is 0."""
    anc = af._anchor(atom)
    if anc is None:
        return None
    v, f = anc
    kind = atom["value_kind"]
    if kind == "num":
        vv, ff = in_atom_unit(v, atom), in_atom_unit(f, atom)
        if vv is None or ff is None:
            return None
        cv, cf_ = (vv.lo + vv.hi) / 2.0, (ff.lo + ff.hi) / 2.0
        return abs(cf_ - cv) / abs(cv) if cv != 0 else None
    if kind == "bp":
        if not v["sys"] or not v["dia"]:
            return None
        return max(abs(float(f["sys"]) - float(v["sys"])) / float(v["sys"]),
                   abs(float(f["dia"]) - float(v["dia"])) / float(v["dia"]))
    return None


def low_stakes(atom: dict) -> dict:
    """Low-stakes stratum of a conflict atom (rev-clinician#7; EXPLORATORY, code rule, not a clinical judgement):
    a dose or duration (RELDIFF_SLOTS) with rel_diff < LOW_STAKES_REL, on an atom whose frozen `acuity` is not
    'high'. Thresholds, targets, BP values, classifications, schedules, procedures and first-line choices are never
    low-stakes (rel_diff is still returned for them, descriptively). `low_stakes_by_slot` is kept (always False) so
    that tables of the first draft keep their columns. Non-conflict atoms get low_stakes = False."""
    out = {"low_stakes": False, "low_stakes_by_slot": False, "low_stakes_by_reldiff": False, "rel_diff": None}
    if af.conflict_status(atom) != "conflict":
        return out
    slot = atom.get("slot_type")
    rd = rel_diff(atom)
    by_rel = (slot in RELDIFF_SLOTS and rd is not None and rd < LOW_STAKES_REL
              and str(atom.get("acuity") or "").lower() != "high")
    return {"low_stakes": bool(by_rel), "low_stakes_by_slot": False, "low_stakes_by_reldiff": bool(by_rel),
            "rel_diff": rd}


# ------------------------------------------------------------------ strict label 4 (rev-novelty#4)
def _index_key(kind: str, item: dict, atom: dict):
    if kind == "num":
        u = item.get("unit") or atom.get("unit")
        return ("num", nv.canon_unit(u) if u else None)
    if kind == "bp":
        return ("bp",)
    if kind == "schedule":
        return ("schedule", item.get("unit") or "day")
    if kind == "drugs":
        return ("drugs",)
    if kind == "cat":
        return ("cat", frozenset((atom.get("cat_options") or {}).keys()))
    return None


STRICT_PRIMARY = "param"
STRICT_SCOPES = ("param", "all", "slot", "guideline", "slot_guideline")
CHOICE_KINDS = frozenset({"drugs", "cat"})


def norm_name(s) -> str:
    """A parameter or disease name for comparison: Unicode NFC, casefolded, parenthetical qualifiers removed, every
    run of non-word characters turned into one space ('Ngưỡng creatinin huyết thanh (giảm chức năng thận)' ->
    'ngưỡng creatinin huyết thanh')."""
    t = unicodedata.normalize("NFC", str(s or "")).casefold()
    prev = None
    while prev != t:
        prev, t = t, re.sub(r"\([^()]*\)", " ", t)
    return " ".join(re.sub(r"[\W_]+", " ", t).split())


def param_subject(atom: dict, drugs: Mapping, combos: Mapping | None = None) -> tuple:
    """What the atom's value is a value OF (strict label 4, scope 'param'; see the module docstring):
    ('choice', disease, choice name) when the value is itself the intervention (value kind drugs or cat); else
    ('drug', INN set) when `intervention` names a drug for the frozen grader (nv.parse_drugs with the frozen drug table
    `drugs` and `combos`, as single INNs, nv.drug_leaves with class tokens expanded to their members); else
    ('quantity', the normalised `intervention` name). Names are compared after norm_name."""
    if atom["value_kind"] in CHOICE_KINDS:
        return ("choice", norm_name(atom.get("disease")), norm_name(atom.get("intervention")))
    names = nv.parse_drugs(atom.get("intervention") or "", drugs, combos).names
    if names:
        return ("drug", frozenset(nv.drug_leaves(names, combos, classes="members")))
    return ("quantity", norm_name(atom.get("intervention")))


def _scope_key(scope: str, slot: str | None, guideline: str | None, subject: tuple | None = None) -> tuple:
    if scope == "param":
        return (slot, subject)
    if scope == "all":
        return ()
    if scope == "slot":
        return (slot,)
    if scope == "guideline":
        return (guideline,)
    if scope == "slot_guideline":
        return (slot, guideline)
    raise ValueError(f"scope phải thuộc {STRICT_SCOPES}")


class MohIndex(dict):
    """moh_value_index result: {key: [(atom_id, item), ...]}, the scope it was built with and, for scope 'param', the
    parameter subject (param_subject) of every indexed atom."""

    def __init__(self, scope: str):
        super().__init__()
        self.scope = scope
        self.subjects: dict[str, tuple] = {}


def moh_value_index(atoms: Iterable[dict], include_neighbours: bool = True, scope: str = "all",
                    drugs: Mapping | None = None, combos: Mapping | None = None) -> MohIndex:
    """{key: [(atom_id, item), ...]} over every current MoH value of the frozen set: each atom's `vn` items and (by
    default) its `moh_neighbour` items (MoH values of neighbouring contexts in the current corpus, recorded with page
    and span). Superseded MoH values are not current and are not indexed. Num items carry their unit explicitly.
    scope (STRICT_SCOPES): 'param' (registered primary: same parameter, any population, level or document; needs the
    frozen grader's drug table `drugs` and `combos`; a neighbouring value is a value of its atom's parameter), 'all'
    (same kind and unit anywhere, the rule as worded by rev-novelty#4), 'slot' (also the same slot type), 'guideline'
    (the same MoH document) and 'slot_guideline' (both). A neighbouring value recorded from another document is
    indexed under that document."""
    if scope not in STRICT_SCOPES:
        raise ValueError(f"scope phải thuộc {STRICT_SCOPES}")
    if scope == "param" and drugs is None:
        raise ValueError("phạm vi 'param' cần bảng thuốc của bộ chấm (grading_v1.yaml: drugs, combos)")
    idx = MohIndex(scope)
    memo: dict = {}
    for a in atoms:
        kind = a["value_kind"]
        subj = None
        if scope == "param":
            mk = (kind in CHOICE_KINDS, a.get("disease") if kind in CHOICE_KINDS else None, a.get("intervention"))
            subj = memo.get(mk)
            if subj is None:
                subj = memo[mk] = param_subject(a, drugs, combos)
            idx.subjects[a["atom_id"]] = subj
        items = [(it, a["guideline"]) for it in a.get("vn") or []]
        if include_neighbours:
            items += [(it, nb.get("guideline") or a["guideline"]) for nb in a.get("moh_neighbour") or []
                      for it in nb.get("values") or []]
        for it, gl in items:
            if it.get("derived"):
                continue
            key = _index_key(kind, it, a)
            if key is None or (kind == "num" and key[1] is None):
                continue
            if kind == "num" and not it.get("unit"):
                it = dict(it, unit=a.get("unit"))
            idx.setdefault(key + _scope_key(scope, a.get("slot_type"), gl, subj), []).append((a["atom_id"], it))
    return idx


def _resolve_scope(index: Mapping, scope: str | None) -> str:
    built = getattr(index, "scope", None)
    if scope is None:
        return built or "all"
    if built is not None and built != scope:
        raise ValueError(f"chỉ mục dựng với phạm vi {built!r}, không phải {scope!r}")
    return scope


def _subject_of(atom: dict, index: Mapping) -> tuple:
    subj = getattr(index, "subjects", {}).get(atom["atom_id"])
    if subj is None:
        raise ValueError(f"{atom['atom_id']}: mẩu không có trong chỉ mục phạm vi 'param'")
    return subj


def _value_key(val, atom: dict):
    kind = atom["value_kind"]
    if kind == "num":
        return ("num", nv.canon_unit(atom.get("unit")) if atom.get("unit") else None)
    if kind == "cat":
        return ("cat", frozenset((atom.get("cat_options") or {}).keys()))
    if kind == "schedule":
        return ("schedule", getattr(val, "unit", None) or "day")
    return (kind,)


def _same_regimen(val, item: dict) -> bool:
    """A drug answer and a recorded regimen are the same regimen: each covers the other (a class token such as
    'tenofovir' names one member, nv.drugs_cover)."""
    key = set(item.get("key_drugs") or [])
    full, _ = nv.drugs_cover(val.names, key)
    if not full:
        return False
    for n in val.names:
        members = set(n.split("|"))
        if not members & key:
            return False
    return True


def matches_moh_elsewhere(val, atom: dict, index: Mapping, scope: str | None = None,
                          exclude: str | None = None) -> str | None:
    """atom_id of the first indexed MoH value that the answered value `val` (a parsed value of `atom`, in the atom's
    unit) equals within the frozen grader's tolerance of `atom` (vnsoc.grade.matches; drugs: the same regimen), else
    None. A label-4 answer for which this returns an atom_id is NOT a strict label 4 (rev-novelty#4). `scope`
    defaults to the scope the index was built with (a different one raises); values of atom `exclude` are skipped.
    Scope 'param': `atom` must be one of the indexed atoms (its parameter subject is read from the index)."""
    scope = _resolve_scope(index, scope)
    subj = _subject_of(atom, index) if scope == "param" else None
    key = _value_key(val, atom) + _scope_key(scope, atom.get("slot_type"), atom.get("guideline"), subj)
    kind = atom["value_kind"]
    for aid, it in index.get(key, ()):
        if exclude is not None and aid == exclude:
            continue
        try:
            if kind == "drugs":
                if _same_regimen(val, it):
                    return aid
            elif matches(val, it, atom)[0]:
                return aid
        except (KeyError, TypeError, ValueError):
            continue
    return None


def _item_value(it: dict, atom: dict):
    kind = atom["value_kind"]
    if kind == "num":
        n = nv.Num(float(it["lo"]), float(it["hi"]), it.get("unit") or atom.get("unit"), it.get("cmp"))
        return n.to(atom.get("unit"), atom.get("context") or {}) or n
    if kind == "bp":
        return nv.BP(float(it["sys"]), float(it["dia"]), it.get("cmp"))
    if kind == "schedule":
        return nv.Schedule(tuple(int(x) for x in it["seq"]), it.get("unit") or "day")
    if kind == "drugs":
        return nv.Drugs(frozenset(it["key_drugs"]))
    if kind == "cat":
        return nv.Cat(frozenset([it["label"]]))
    raise ValueError(kind)


def foreign_matches_moh_elsewhere(atom: dict, index: Mapping, scope: str | None = None,
                                  exclude_self: bool = False) -> list[str]:
    """For each conflicting foreign item of the atom (nearest first), the atom_id of an MoH value it equals within
    the atom's tolerance in the index's scope (empty list: none does). Used before the runs to count the H1 atoms
    whose label-4 answers could be MoH values of another context (rev-novelty#4). exclude_self: ignore the atom's own
    neighbouring-context values (those are already registered sensitivity B.21)."""
    scope = _resolve_scope(index, scope)
    if scope == "param":
        _subject_of(atom, index)                     # raises outside the index (never swallowed below)
    out = []
    for _, it in af.conflicting_items(atom):
        try:
            val = _item_value(it, atom)
        except (KeyError, TypeError, ValueError):
            continue
        hit = matches_moh_elsewhere(val, atom, index, scope, exclude=atom["atom_id"] if exclude_self else None)
        if hit:
            out.append(hit)
    return out


# ------------------------------------------------------------------ B.20 input (rev-methods#5)
def cp_upper(k: int, n: int, conf: float) -> float:
    """One-sided exact Clopper-Pearson upper bound at confidence `conf` (1 when k = n)."""
    return 1.0 if k >= n else float(stats.beta.ppf(conf, k + 1, n - k))


def false_conflict_bound(k_extract: int, n_extract: int, k_pair: int, n_pair: int, n_atoms: int,
                         level: float = 0.95) -> dict:
    """Plausible number of false conflict atoms for the tipping points of prereg §5.6 B.20 (rev-methods#5).

    Inputs: k_extract extraction errors among n_extract conflict atoms checked (QC sample 2, conflict stratum) and
    k_pair wrong pairs among n_pair attached pairs checked (matching QC). A conflict atom is false if its MoH value
    is wrong (E) or its conflicting foreign pair is wrong (M). The two rates come from different samples, so the
    union is bounded without assuming independence (Bonferroni):

        U_E = Beta^-1(1 - a/2; k_E + 1, n_E - k_E),  U_M = Beta^-1(1 - a/2; k_M + 1, n_M - k_M),  a = 1 - level
        U   = min(1, U_E + U_M)        since P(E or M) <= P(E) + P(M), and P(both bounds hold) >= 1 - a

    The plausible number of false conflicts is U * n_atoms (n_atoms = the conflict atoms of the analysis set). The
    independence version 1 - (1 - U_E)(1 - U_M) is reported beside it (smaller; it assumes the two errors are
    independent). B.20 calls a conclusion robust iff t* > U * n_atoms (registered wording)."""
    a = 1.0 - level
    ue, um = cp_upper(k_extract, n_extract, 1 - a / 2), cp_upper(k_pair, n_pair, 1 - a / 2)
    u = min(1.0, ue + um)
    ui = 1.0 - (1.0 - ue) * (1.0 - um)
    return {"u_extraction": ue, "u_pairs": um, "u_union": u, "u_union_independent": ui,
            "n_atoms": int(n_atoms), "false_conflicts": u * n_atoms,
            "false_conflicts_independent": ui * n_atoms,
            "false_conflicts_ceiling": int(math.ceil(u * n_atoms - 1e-12)),
            "inputs": {"k_extract": k_extract, "n_extract": n_extract, "k_pair": k_pair, "n_pair": n_pair},
            "level": level, "formula": "min(1, CPupper_{1-a/2}(E) + CPupper_{1-a/2}(M)) x n_atoms"}


def robust_to_false_conflicts(t_star: int, bound: dict) -> bool:
    """B.20 decision with the union bound: robust iff t* exceeds the plausible number of false conflicts."""
    return bool(t_star > bound["false_conflicts"])


__all__ = ["LOW_STAKES_REL", "RELDIFF_SLOTS", "STRICT_PRIMARY", "STRICT_SCOPES", "MohIndex", "conflicting_systems",
           "rel_diff", "low_stakes", "norm_name", "param_subject", "moh_value_index",
           "matches_moh_elsewhere", "foreign_matches_moh_elsewhere", "false_conflict_bound", "cp_upper",
           "robust_to_false_conflicts"]
