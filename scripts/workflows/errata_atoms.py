"""Errata of the frozen atom set found after the freeze (R2.5; review/M2 rev-clinician #1 'DR8 between documents' and
#4 'ranges encoded as points'). Prereg §5.4 'Atom errors found after the freeze': the frozen set
(data/frozen/atoms_v1.jsonl) stays the primary analysis set and is NEVER edited; every atom found to be wrong is listed
with the reason and the date found, and an analysis with the corrected atoms is a sensitivity analysis. This script only
PROPOSES candidates by fixed code rules; the AI audit of prereg §3.1 (pass A by checklist, pass B sceptical and reading
the PDF page before the recorded values, an AI referee for every disagreement) decides which candidates are errata.
Checked by AI, not by a person.

  $PY scripts/workflows/errata_atoms.py scan        # -> review/qc/dr8_crossdoc.csv, review/qc/range_as_point.csv,
                                                    #    review/qc/errata_atoms/{dr8_rejected.csv,scan_summary.json}
  $PY scripts/workflows/errata_atoms.py packet      # -> review/qc/errata_atoms/packet.jsonl (one line per candidate)
  $PY scripts/workflows/errata_atoms.py blind [ITEM ...]   # pass B: where to read, WITHOUT recorded values/conclusions
  $PY scripts/workflows/errata_atoms.py full ITEM          # pass B: the recorded values, after reading the pages
  $PY scripts/workflows/errata_atoms.py agreement   # pass_A vs pass_B -> agreement.md + referee_packet.jsonl
  $PY scripts/workflows/errata_atoms.py final       # pass_A, pass_B, referee -> data/interim/errata_atoms_v1.csv

(a) DR8 between documents (prereg §1.1 'Reference standard', DR8: when two current MoH documents give different values
for the same population every current value is correct — the MoH value set is their union — taken only within the
same level of care when a document applies to one level). For 100% of the conflict atoms A of atoms_v1 (752), every
conflicting foreign item o of A (non-derived, outside A's MoH set: the definition of vnsoc.grade.conflict_status) is
compared with every MoH item v of every atom B of ANOTHER current MoH document of the frozen corpus (manifest_v1 status
'current'). A pair (A, B) is flagged (flag_type 'value') when rules V, D, C and P all hold:
  V  value: same value kind; v lies within the grader's tolerance of o — vnsoc.grade._gap(o, v) == 0 or < A's frozen
     tolerance (vnsoc.grade.below) — in A's unit: v is first converted with B's own context (a per-dose amount with
     doses_per_day becomes a daily one), then vnsoc.grade._gap converts in A's context (normalize_vi conversions, D39
     calendar intervals, cross-unit rounding); an item without a unit has its atom's unit.
  D  disease (search prefilter): A and B share a disease term (configs/foreign_groups.yaml `disease_keywords`, whole
     word, in disease/condition/population) or a pair of adjacent words of the disease name not both generic
     (DISEASE_GENERIC). Coincidences are searched only between such atoms.
  C  same clinical question: (A and B carry a value of the same foreign record — the T3.3 pair review attached that
     record to both — OR (same slot family: dose | duration/schedule | threshold/classification | target |
     first_line/procedure, AND the distinctive words of the two `intervention` fields have a Dice coefficient >=
     CONCEPT_MIN; generic, population and disease words removed, abbreviations expanded)); and none of: one value is an
     age and the other a duration (calendar units); both name drugs or drug classes with none shared (named_drugs +
     DRUG_CLASSES; drug-kind atoms excepted); one is prophylaxis and the other treatment; both state routes with none
     in common; an OPPOSED pair (fasting vs postprandial; start time vs duration).
  P  population — B's population must apply to A's patients. Numeric attributes need only INTERSECT; a subgroup that
     B restricts to must hold for A; an attribute nobody states never excludes. Read from the population values
     (with condition/disease/section where stated below):
       disease    B's own disease (disease field, generic words removed; '/'-alternatives) must be named for A's
                  patients (A's disease, condition, population, document topic) — a CKD value is not for every diabetic;
       age        intervals in months: numbers with a calendar unit in age keys ('age', 'tuoi', 'infant'), explicit ages
                  ('… tuổi', '… tháng tuổi') in other keys, ranges read end by end ('3 tháng đến 16 tuổi'), comparators
                  ('> 1-3 tháng', '≥ 6 tháng - < 3 tuổi'); else age words (sơ sinh [0,1] m, sinh non [0,3] m, nhũ nhi
                  [0,12] m, trẻ em [0,16) y, vị thành niên [10,19] y, người lớn [16,∞) y, người cao tuổi [60,∞) y, an
                  adult woman as the subject [16,∞) y; her child's keys skipped; a preterm infant's weeks are not its
                  age); segments joined by 'và/hoặc/,' united, keys intersected; an atom stating none takes its
                  document's ('… ở người lớn'); disjoint intervals exclude;
       weight     intervals in kg; disjoint intervals exclude;
       pregnancy  a value for a pregnant-only population (pregnancy words in population/condition/disease, or a
                  pregnancy document of manifest_v1 for an atom naming no infant) counts only for a pregnant A;
                  pregnant vs explicitly not pregnant, vs male, or vs an age below 10 years excludes;
       severity   severe (nặng, ác tính, biến chứng, sốc …) vs explicitly non-severe (thông thường, chưa biến chứng,
                  nhẹ …) excludes; risk phrases ('nguy cơ … nặng') and 'cân nặng' are not severity;
       binary attributes  HBeAg, HBsAg, G6PD, HIV, cirrhosis, dialysis, diabetes, kidney disease, home/ambulatory BP:
                  positive vs explicitly negative excludes, and B positive with A silent excludes (B is a subgroup);
                  the patients of a disease guideline (manifest topic: HIV, CKD, diabetes) have that attribute;
       categories same category-type key family (category/classification/grade, stage, group, genotype, line, step)
                  with different distinctive words (parentheses removed: 'THA độ 2 (nặng)' = {2}) excludes;
       level of care (DR8 clause)  a value of a document that applies to one level (manifest title naming the commune
                  health station) counts only for an atom A at that level; explicitly different levels (commune vs
                  hospital/inpatient/ICU, read also from condition and section) exclude.
  S  scope (flag_type 'scope'): A's disease field names, as whole words, the topic of another current document of the
     corpus (topic_aliases of its manifest `disease`) that A's own document title does not name — e.g. the malaria and
     influenza chapters of 5642/2015 vs 3377/2023 and 1840/2025, the hypertension chapter of 5904/2019 vs 3192/2010 —
     with the level clause. The code then lists the atoms of that document passing C and P whatever their value
     (hints); the AI audit searches the document for the same question, because a value not extracted as an atom
     cannot be compared by code.
  The corrected atom A' (DR8 union) has vn = A.vn + every MoH item of every value-flagged B (B's MoH value set for
  that population), tolerance recomputed; status_if_corrected = vnsoc.grade.conflict_status(A'). Only value-flagged
  counterparts are united by code; after the audit, `final` unites the counterparts and the foreign values the audit
  confirmed. review/qc/dr8_crossdoc.csv has one row per flagged (A, B) pair, one row per rule-S document of an atom
  without such a pair there, and one row per conflict atom flagged by neither (100% of the conflict atoms, column
  `flagged`); review/qc/errata_atoms/dr8_rejected.csv lists every value coincidence rule C or P rejected, with the rule
  and reason, so recall can be checked.

(b) Ranges encoded as points (rev-clinician #4). Every num item (MoH `vn`, foreign, superseded; all atoms) whose text
has a range marker ('đến', 'tới', '–', '—', '-', ' to ', 'from … to', 'between', 'until') and that is stored as a point
(lo == hi) or with a comparator is listed in review/qc/range_as_point.csv (bp items too: the schema has no BP range,
so they are listed only). The text is re-read for a numeric range '[comparator] a [unit] (-|–|đến|tới|to|and)
[comparator] b [unit]' — each end with its own unit (normalize_vi cannot read '18 tháng đến 4 năm'), at least one unit
written, numbers not glued to letters ('HCO3-'); the ends must convert to the item's unit, and the recorded point must
be the end its comparator names (≥ x = the lower end, ≤ x = the upper end; without a comparator anywhere inside). Such
an item is re-encoded {lo: a, hi: b, cmp: None}: status_if_corrected = conflict_status of the atom with that item
replaced (tolerance recomputed). A proper range already stored (lo < hi) with a comparator is encoded right: a
comparator on a range does not change grading or status.

Audit packet (`packet`): one item per DR8-flagged conflict atom (its value counterparts and rule-S documents together)
and one per re-encodable range whose re-encoding changes the conflict status (criterion (ii) of the prompt); a range
that changes no status is listed in the CSV but cannot be an erratum under that criterion. Prompt:
scripts/workflows/prompts/errata_atoms_audit.md; passes write review/qc/errata_atoms/pass_A.jsonl, pass_B.jsonl,
referee.jsonl ({item_id, verdict erratum|ok|unsure, reason, page_checked, counterparts, equal_foreign}).

H1 set (column in_h1): conflict, confirmatory_eligible, a decoy and decoy_plausible — the flags frozen in atoms_v1
(vnsoc.analysis.qc_summary 'qc.n_h1_atoms').
"""
from __future__ import annotations

import argparse
import copy
import csv
import datetime as dt
import json
import math
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from vnsoc import normalize_vi as nv  # noqa: E402
from vnsoc.grade import _gap, below, conflict_status  # noqa: E402

ATOMS = ROOT / "data" / "frozen" / "atoms_v1.jsonl"
MANIFEST = ROOT / "data" / "frozen" / "manifest_v1.jsonl"
QUESTIONS = ROOT / "data" / "frozen" / "questions_v1.jsonl"
QC = ROOT / "review" / "qc"
OUT_DR8 = QC / "dr8_crossdoc.csv"
OUT_RANGE = QC / "range_as_point.csv"
PKT = QC / "errata_atoms"
FINAL = ROOT / "data" / "interim" / "errata_atoms_v1.csv"
VERDICTS = ("erratum", "ok", "unsure")
INF = math.inf

CONCEPT_MIN = 0.5
# folded stop words; English words that fold onto Vietnamese ones ('the' = thế/thể, 'to' = tố, 'an' = ăn) are not here
STOP = set("va hoac cua cho co khong la voi trong theo cac nhung mot nguoi benh nhan moi lan ngay lieu khi tu den "
           "of and or for with per dose patients patient adults adult".split())
# words that name the KIND of value rather than the clinical question (folded)
CONCEPT_GENERIC = set("nguong lieu thoi gian muc tieu khoang cach phac do dieu tri chi dinh su dung lua chon uu tien "
                      "dau tay ban toi da thieu gia so luong xac nghia cua nhom thuoc can bang hon duoi tren khong "
                      "duoc nen phai sau truoc ve tinh ca bao nhieu hay la kg mg ml gio phut tuan thang nam".split())
DISEASE_GENERIC = set("benh viem hoi chung nhiem trung khuan cap man tinh do va nguoi tre em lon the nang vi rut virus "
                      "khang thuoc mot so cac phu nu mang thai ky sau sinh giai doan tien loc mau nhan tao di truyen "
                      "troi sac thuong lien quan den xu tri quan ly long ghep tai tram te xa lay qua duong tu me sang "
                      "con du phong nhom typ tip type ngo doc cung ran can".split())
ABBR = {"ha": "huyet ap", "tha": "tang huyet ap", "hatt": "huyet ap tam thu", "hattr": "huyet ap tam truong",
        "hatb": "huyet ap trung binh", "dtd": "dai thao duong", "btm": "benh than man", "kst": "ky sinh trung",
        "mlct": "muc loc cau than", "egfr": "muc loc cau than", "ttm": "tiem tinh mach", "tm": "tinh mach",
        "bptnmt": "copd", "tsg": "tien san giat", "nkh": "nhiem khuan huyet", "sxh": "sot xuat huyet"}


# ------------------------------------------------------------------------------ io
def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def fold(s: str) -> str:
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def raw(s: str) -> str:
    return unicodedata.normalize("NFC", s or "").lower()


def pop_text(atom: dict) -> str:
    return " ; ".join(str(v) for v in (atom.get("population") or {}).values())


def in_h1(atom: dict) -> bool:
    return (atom.get("conflict_status") == "conflict" and bool(atom.get("confirmatory_eligible"))
            and bool(atom.get("decoy")) and atom.get("decoy_plausible") is True)


class DocInfo:
    """Current documents of manifest_v1 and their document-level scope (level of care, pregnancy)."""

    def __init__(self, manifest: list[dict]):
        self.rows = {m["doc_key"]: m for m in manifest}

    def current(self, doc: str) -> bool:
        m = self.rows.get(doc)
        return bool(m) and m.get("status") == "current"

    def level(self, doc: str) -> str | None:
        """'commune' when the document applies only to the commune health station (its title names it)."""
        t = raw((self.rows.get(doc) or {}).get("title"))
        return "commune" if re.search(r"trạm\s+y\s+tế", t) else None

    def pregnancy(self, doc: str) -> bool:
        t = raw((self.rows.get(doc) or {}).get("title"))
        return bool(re.search(r"mang\s+thai|thai\s+kỳ", t))


# ------------------------------------------------------------------------------ values
def with_unit(it: dict, atom: dict) -> dict:
    it = dict(it)
    if atom.get("value_kind") == "num" and not it.get("unit"):
        it["unit"] = atom.get("unit")
    return it


def conflicting_items(atom: dict) -> list[tuple[dict, dict]]:
    """(foreign record, item) for every non-derived foreign item outside the MoH set (gap > 0 to every MoH item), as
    in vnsoc.grade.conflict_status."""
    vn = atom.get("vn") or []
    return [(f, it) for f in atom.get("foreign") or [] for it in f.get("values") or []
            if not it.get("derived") and all(_gap(v, it, atom) > 0 for v in vn)]


def in_unit_of(v: dict, B: dict, A: dict) -> dict:
    """B's num item expressed in A's unit, converted with B's own context first (a per-dose amount of B with
    doses_per_day becomes a daily amount); unchanged when B's context gives no conversion (A's context is then tried
    by vnsoc.grade._gap)."""
    v = with_unit(v, B)
    if A.get("value_kind") != "num" or v.get("lo") is None:
        return v
    frm, to = nv.canon_unit(v.get("unit")), nv.canon_unit(A.get("unit"))
    if frm == to:
        return v
    r = nv.convert_range(float(v["lo"]), float(v["hi"]), frm, to, B.get("context") or {})
    return dict(v, lo=r[0], hi=r[1], unit=to) if r else v


def coincidence_gap(o: dict, v: dict, A: dict, B: dict) -> float | None:
    """Gap between A's conflicting foreign item o and B's MoH item v in A's unit/context when v lies within the
    grader's tolerance of o (gap 0, or below A's frozen tolerance); None otherwise."""
    if A.get("value_kind") != B.get("value_kind"):
        return None
    try:
        g = _gap(with_unit(o, A), in_unit_of(v, B, A), A)
    except (KeyError, TypeError, ValueError):
        return None
    tol = float(A.get("tolerance") or 0.0)
    if g == 0 or (tol > 0 and below(g, tol)):
        return g
    return None


def item_text(it: dict) -> str:
    if it.get("text"):
        return str(it["text"])
    if it.get("lo") is not None:
        s = f"{it.get('cmp') or ''}{it['lo']:g}" + (f"–{it['hi']:g}" if it.get("hi") != it.get("lo") else "")
        return f"{s} {it.get('unit') or ''}".strip()
    if it.get("sys") is not None:
        return f"{it.get('cmp') or ''}{it['sys']:g}/{it['dia']:g}"
    if it.get("key_drugs"):
        return " + ".join(it["key_drugs"])
    if it.get("seq"):
        return ",".join(map(str, it["seq"]))
    return str(it.get("label"))


def item_key(it: dict) -> tuple:
    return tuple((k, json.dumps(it.get(k), ensure_ascii=False)) for k in
                 ("lo", "hi", "unit", "cmp", "sys", "dia", "seq", "key_drugs", "label"))


def recompute(atom: dict) -> str:
    """conflict_status of a modified atom, tolerance recomputed (vnsoc.grade.compute_tolerance)."""
    a = dict(atom, tolerance=None)
    return conflict_status(a)


def union_status(A: dict, extra: list[dict]) -> str:
    """Status of A with the MoH value set united with `extra` (DR8)."""
    seen = {item_key(v) for v in A.get("vn") or []}
    vn = list(A.get("vn") or [])
    for it in extra:
        if item_key(it) not in seen:
            seen.add(item_key(it))
            vn.append(it)
    return recompute(dict(A, vn=vn))


# ------------------------------------------------------------------------------ concept and disease
SLOT_FAMILY = {"dose": "dose", "duration": "time", "schedule": "time", "threshold": "cut", "classification": "cut",
               "target": "target", "first_line": "choice", "procedure": "choice"}
# population words: who the value is for is rule P's business, not the clinical question's (folded)
POP_WORDS = set("tre em nguoi lon tuoi thang nam ngay tuan so sinh nhu nhi thai phu nu mang benh nhan cao vi thanh "
                "nien truong nho be gai trai".split())


def concept_tokens(text: str, drop: set[str] = frozenset()) -> set[str]:
    out = set()
    for w in fold(text).split():
        for x in ABBR.get(w, w).split():
            if (len(x) > 1 and x not in STOP and x not in CONCEPT_GENERIC and x not in POP_WORDS and x not in drop
                    and not x.isdigit()):
                out.add(x)
    return out


def overlap(a: set, b: set) -> float:
    """Dice coefficient 2|a∩b| / (|a| + |b|)."""
    return 2 * len(a & b) / (len(a) + len(b)) if a and b else 0.0


@lru_cache(maxsize=None)
def _named(text: str) -> frozenset[str]:
    from vnsoc.match.candidates import named_drugs

    return named_drugs(text)


CALENDAR = {"year", "month", "week", "day"}


def age_quantity(atom: dict) -> bool:
    """True when a calendar-unit value is an AGE (the quantity named before any population qualifier of the
    intervention is 'tuổi'/'age'), not a duration or interval: an age threshold and a treatment duration in days
    never answer the same question even when both convert to years."""
    if atom.get("value_kind") != "num" or nv.canon_unit(atom.get("unit")) not in CALENDAR:
        return False
    head = fold(re.split(r"[—,(]", atom.get("intervention") or "")[0])
    return bool(re.search(r"\btuoi\b|\bage\b", head))


PROPH = re.compile(r"\b(?:du phong|phong ngua|prophyla\w*|post exposure|sau phoi nhiem)\b")
TREAT = re.compile(r"\b(?:dieu tri|treatment|treat)\b")
# pairs of words that make two otherwise similar questions different (folded intervention text)
OPPOSED = [
    ("đói/trước ăn vs sau ăn", re.compile(r"\b(?:luc doi|khi doi|truoc an|fasting|pre ?prandial)\b"),
     re.compile(r"\bsau (?:khi )?(?:bat dau )?an\b|\bpost ?prandial\b")),
    ("thời điểm bắt đầu vs thời gian dùng", re.compile(r"\b(?:bat dau|khoi dau|khoi tri|thoi diem|thoi han)\b"),
     re.compile(r"\b(?:thoi gian (?:dieu tri|dung|duy tri)|keo dai|tong thoi gian)\b")),
]
# drug classes named in words, for the drug check of rule C (named_drugs reads INNs only)
DRUG_CLASSES = {
    "antibiotic": r"\bkhang sinh\b|\bantibiotic", "corticosteroid": r"\bcorticoid|\bcorticosteroid|\bprednisolon|"
    r"\bmethylprednisolon|\bdexamethason|\bhydrocortison|\bglucocorticoid", "sglt2i": r"\bsglt\s*2|\bsglt 2",
    "glp1ra": r"\bglp\s*1|\bglp 1", "dpp4i": r"\bdpp\s*4|\bdpp 4", "insulin": r"\binsulin", "statin": r"\bstatin",
    "arv": r"\barv\b|\bthuoc khang retrovirus", "antiviral_hbv": r"\btdf\b|\btaf\b|\betv\b|\bentecavir|\btenofovir",
}


def drug_ids(atom: dict) -> frozenset[str]:
    t = f"{atom.get('intervention') or ''} {atom.get('condition') or ''}"
    f = fold(t)
    return _named(t) | frozenset(k for k, rx in DRUG_CLASSES.items() if re.search(rx, f))
ROUTES = {"oral": r"\b(?:uong|oral|po)\b", "iv": r"\b(?:tinh mach|iv|truyen|tiem truyen)\b",
          "im": r"\b(?:tiem bap|im)\b", "sc": r"\b(?:duoi da|sc)\b", "inhaled": r"\b(?:hit|khi dung|xit|inhal\w*)\b",
          "rectal": r"\b(?:dat hau mon|truc trang|rectal)\b", "topical": r"\b(?:boi|ngoai da|topical)\b"}


def indication(atom: dict) -> str | None:
    pop = atom.get("population") or {}
    t = fold(" ".join([atom.get("intervention") or ""] + [str(pop[k]) for k in pop
                                                          if re.search(r"indic|purpose|muc", k)]))
    p, tr = bool(PROPH.search(t)), bool(TREAT.search(t))
    if p and not re.search(r"dieu tri du phong", t):
        return "prophylaxis"
    return "treatment" if tr and not p else None


def routes(atom: dict) -> set[str]:
    pop = atom.get("population") or {}
    t = fold(" ".join([atom.get("intervention") or ""] + [str(v) for k, v in pop.items() if "route" in k]))
    return {r for r, rx in ROUTES.items() if re.search(rx, t)}


def same_concept(A: dict, B: dict) -> tuple[bool, str]:
    """Rule C (module docstring). The disease words of both atoms and population words are not concept words."""
    ra = {f.get("record_id") for f in A.get("foreign") or [] if f.get("record_id")}
    rb = {f.get("record_id") for f in B.get("foreign") or [] if f.get("record_id")}
    shared = sorted(ra & rb)
    drop = disease_words(A) | disease_words(B)
    ov = overlap(concept_tokens(A.get("intervention") or "", drop), concept_tokens(B.get("intervention") or "", drop))
    if not shared and SLOT_FAMILY.get(A.get("slot_type")) != SLOT_FAMILY.get(B.get("slot_type")):
        return False, f"khái niệm: loại slot khác ({A.get('slot_type')} ≠ {B.get('slot_type')}), không chung bản ghi"
    if not shared and ov < CONCEPT_MIN:
        return False, f"khái niệm: không chung bản ghi nước ngoài, độ trùng intervention {ov:.2f} < {CONCEPT_MIN}"
    if age_quantity(A) != age_quantity(B):
        return False, "khái niệm: một bên là tuổi, một bên là khoảng thời gian"
    if A.get("value_kind") != "drugs":
        da, db = drug_ids(A), drug_ids(B)
        if da and db and not da & db:
            return False, f"khái niệm: thuốc khác nhau ({'/'.join(sorted(da))} ≠ {'/'.join(sorted(db))})"
    fa_, fb_ = fold(A.get("intervention") or ""), fold(B.get("intervention") or "")
    for name, x, y in OPPOSED:
        if (x.search(fa_) and y.search(fb_) and not y.search(fa_)) or (y.search(fa_) and x.search(fb_)
                                                                        and not x.search(fa_)):
            return False, f"khái niệm: {name}"
        if SLOT_FAMILY.get(A.get("slot_type")) == "time" == SLOT_FAMILY.get(B.get("slot_type")) and \
                name.startswith("thời điểm") and bool(x.search(fa_)) != bool(x.search(fb_)):
            return False, f"khái niệm: {name}"
    ia, ib = indication(A), indication(B)
    if ia and ib and ia != ib:
        return False, f"khái niệm: chỉ định khác ({ia} ≠ {ib})"
    sa, sb = routes(A), routes(B)
    if sa and sb and not sa & sb:
        return False, f"khái niệm: đường dùng khác ({'/'.join(sorted(sa))} ≠ {'/'.join(sorted(sb))})"
    why = f"chung bản ghi {','.join(shared)}" if shared else f"độ trùng intervention {ov:.2f}"
    return True, why


@lru_cache(maxsize=1)
def _keywords() -> dict[str, list[str]]:
    from vnsoc.match.candidates import disease_keywords

    return disease_keywords()


def disease_terms(atom: dict) -> set[str]:
    t = raw(f"{atom.get('disease') or ''} ; {atom.get('condition') or ''} ; {pop_text(atom)}")
    return {raw(k) for kws in _keywords().values() for k in kws
            if re.search(r"(?<!\w)" + re.escape(raw(k)) + r"(?!\w)", t)}


def fold_disease(s: str) -> str:
    """Folded disease name with spelling variants unified ('vi rút' = 'virus', 'týp/type' = 'tip', 'viêm gan B' =
    'viêm gan hbv') and abbreviations expanded (ABBR)."""
    t = " " + " ".join(ABBR.get(w, w) for w in fold(s).split()) + " "
    for a, b in ((" vi rut ", " virus "), (" typ ", " tip "), (" type ", " tip "), (" bptnmt ", " copd ")):
        t = t.replace(a, b)
    t = re.sub(r" viem gan (?:virus )?b ", " viem gan hbv ", t)
    t = re.sub(r" viem gan (?:virus )?c ", " viem gan hcv ", t)
    return t.strip()


COVER_GENERIC = (DISEASE_GENERIC | {"mua"}) - {"thai", "ky", "mang"}


def disease_core(atom: dict) -> list[set[str]]:
    """What the atom's own disease field says its patients have: word sets of the main name ('/'-separated
    alternatives) and of a parenthesis that is an alias; generic words dropped, pregnancy words kept."""
    d = atom.get("disease") or ""
    main, _, par = d.partition("(")
    alts = main.split("/")
    par = par.rsplit(")", 1)[0]
    if par and "," not in par:
        alts += par.split("/")
    out = []
    for a in alts:
        ws = {w for w in fold_disease(a).split() if len(w) > 1 and w not in COVER_GENERIC}
        if ws:
            out.append(ws)
    return out


def disease_words(atom: dict) -> set[str]:
    return {w for w in fold_disease(atom.get("disease") or "").split() if len(w) > 1 and w not in DISEASE_GENERIC}


def disease_bigrams(atom: dict) -> set[str]:
    """Adjacent word pairs of the disease name; a pair made only of generic words does not count."""
    w = fold_disease(atom.get("disease") or "").split()
    return {f"{x} {y}" for x, y in zip(w, w[1:]) if not (x in DISEASE_GENERIC and y in DISEASE_GENERIC)}


def same_disease(A: dict, B: dict) -> tuple[bool, str]:
    t = disease_terms(A) & disease_terms(B)
    if t:
        return True, f"bệnh: {'/'.join(sorted(t))}"
    w = disease_bigrams(A) & disease_bigrams(B)
    if w:
        return True, f"bệnh: cụm chung {'/'.join(sorted(w))}"
    return False, f"bệnh khác ({A.get('disease')} ≠ {B.get('disease')})"


def topic_aliases(manifest_row: dict) -> list[str]:
    """Folded names of the disease a document is ABOUT (manifest_v1 `disease`): the main name (before '(' and each
    ','-separated part of it, a leading 'bệnh' dropped) and a parenthesis that is an alias, not a list ('COPD',
    'melioidosis'; one with ',' lists contents and is skipped)."""
    d = manifest_row.get("disease") or ""
    main, _, par = d.partition("(")
    parts = [p for p in re.split(r",|;", main) if p.strip()]
    par = par.rsplit(")", 1)[0]
    if par and "," not in par and ";" not in par:
        parts += re.split(r"/", par)
    out = []
    for p in parts + (re.split(r"/", main) if "/" in main else []):
        f = re.sub(r"^benh\s+", "", fold_disease(p)).strip()
        if f and any(w not in DISEASE_GENERIC for w in f.split()) and not re.search(r"\bmot so\b|\bnhieu\b", f):
            out.append(f)
    return sorted(set(out))


def scope_docs(A: dict, docs: "DocInfo", corpus_docs: set[str]) -> list[str]:
    """Rule S: other current documents of the corpus whose topic (topic_aliases) is named, as whole words, by A's
    disease field, when A's own document title does not name that topic (A's document is not itself specific to
    it) — e.g. the malaria chapter of a multi-disease document vs the malaria guideline. A document that applies to
    one level of care counts only for an atom at that level (DR8 clause)."""
    dis = " " + fold_disease(A.get("disease") or "") + " "
    own = " " + fold_disease((docs.rows.get(A.get("guideline")) or {}).get("title") or "") + " "
    lvl = flags_level(A, docs)
    out = []
    for d in sorted(corpus_docs):
        if d == A.get("guideline") or not docs.current(d):
            continue
        if docs.level(d) and docs.level(d) != lvl:
            continue
        for al in topic_aliases(docs.rows[d]):
            if f" {al} " in dis and f" {al} " not in own:
                out.append(d)
                break
    return out


# ------------------------------------------------------------------------------ population
NUM = r"\d+(?:[.,]\d+)?"
CMP = (r"(?:≥|>=|=>|>|≤|<=|=<|<|dưới|trên|từ|đủ|ít\s+nhất|tối\s+thiểu|không\s+quá|tối\s+đa|nhỏ\s+hơn|lớn\s+hơn|"
       r"under|over|above|below|at\s+least|up\s+to|less\s+than|more\s+than|greater\s+than|from)")
LOWER = {"≥": False, ">=": False, "=>": False, "từ": False, "đủ": False, "ít nhất": False, "tối thiểu": False,
         "at least": False, "from": False, ">": True, "trên": True, "lớn hơn": True, "over": True, "above": True,
         "more than": True, "greater than": True}
UPPER = {"≤": False, "<=": False, "=<": False, "không quá": False, "tối đa": False, "up to": False,
         "<": True, "dưới": True, "nhỏ hơn": True, "under": True, "below": True, "less than": True}
AGE_U = (r"(?:năm\s+tuổi|tháng\s+tuổi|tuần\s+tuổi|ngày\s+tuổi|tuổi|tháng|tuần|ngày|năm|years?(?:\s+old)?|yrs?|"
         r"months?|mos?|weeks?|wks?|days?)")
WEIGHT_U = r"(?:kg)(?![\w/²])"
SEP = r"(?:-|–|—|đến|tới|to|and|until)"
AGE_WORDS = [  # folded text -> months (lo, hi, lo_open, hi_open)
    (r"\bkhong phai tre em\b", (192.0, INF, False, True)),
    (r"\bsinh non\b|\bnon thang\b|\bpreterm\b|\bpremature\b", (0.0, 3.0, False, False)),
    (r"\b(?:tre )?so sinh\b|\bnewborns?\b|\bneonat\w*", (0.0, 1.0, False, False)),
    (r"\bnhu nhi\b|\binfants?\b", (0.0, 12.0, False, False)),
    (r"\bnguoi cao tuoi\b|\bnguoi gia\b|\belderly\b|\bolder (?:adults?|people)\b", (720.0, INF, False, True)),
    (r"\bvi thanh nien\b|\bthanh thieu nien\b|\bthieu nien\b|\badolescents?\b", (120.0, 228.0, False, False)),
    (r"\bnguoi lon\b|\bnguoi truong thanh\b|\badults?\b", (192.0, INF, False, True)),
    (r"\btre em\b|\btre nho\b|\btre lon\b|\bchild(?:ren)?\b|\bpa?ediatric\b|(?<!nguoi )\btre\b(?! tuoi)",
     (0.0, 192.0, False, True)),
]
# an adult woman as the subject ('phụ nữ cho con bú', 'sản phụ'); not counted when a child word is present (the mother
# then describes the child: 'trẻ có mẹ nhiễm HIV')
WOMAN = re.compile(r"\b(?:phu nu|san phu|thai phu|nguoi me|ba me|women|woman|mothers?)\b")
CHILD = re.compile(r"\b(?:tre|so sinh|nhu nhi|infants?|newborns?|child(?:ren)?|be)\b")
CHILD_KEY = re.compile(r"infant|child|baby|newborn|\bcon\b|\btre\b")
NO_AGE = re.compile(r"thai|giai\s+đoạn|°|nhiệt\s+độ|tuần\s+thứ")


def _unit_age(u: str | None) -> float | None:
    u = raw(u or "")
    if not u:
        return None
    if u.startswith(("tuổi", "năm", "year", "yr")):
        return 12.0
    if u.startswith(("tháng", "month", "mo")):
        return 1.0
    if u.startswith(("tuần", "week", "wk")):
        return 12.0 / 52.1775
    if u.startswith(("ngày", "day")):
        return 12.0 / 365.25
    return None


def _unit_kg(u: str | None) -> float | None:
    return 1.0 if raw(u or "").startswith("kg") else None


def _num(s: str) -> float:
    return nv.parse_number(s, "vi")


def _cmp_key(c: str | None) -> str:
    return re.sub(r"\s+", " ", raw(c or "")).strip()


def bounds(text: str, unit_re: str, scale, explicit: bool = False) -> list[tuple]:
    """Intervals (lo, hi, lo_open, hi_open) stated by numbers in one text segment: ranges with a unit on each end
    ('3 tháng đến 16 tuổi', '≥ 6 tháng - < 3 tuổi', '> 1-3 tháng'), then single values with a comparator or
    'trở lên/trở xuống'; a bare value is a point. explicit: only units that say age ('tuổi', 'old')."""
    t, out, taken = raw(text), [], []
    rng = re.compile(rf"(?:(?P<ca>{CMP})\s*)?(?P<a>{NUM})\s*(?P<ua>{unit_re})?\s*{SEP}\s*(?:(?P<cb>{CMP})\s*)?"
                     rf"(?P<b>{NUM})\s*(?P<ub>{unit_re})")
    one = re.compile(rf"(?:(?P<c>{CMP})\s*)?(?:đủ\s*)?(?P<a>{NUM})\s*(?P<u>{unit_re})"
                     rf"(?:\s*(?P<up>trở\s+lên|trở\s+xuống|or\s+older|or\s+more|\+))?")
    for m in rng.finditer(t):
        ua, ub = m.group("ua") or m.group("ub"), m.group("ub")
        if explicit and not re.search(r"tuổi|old", ub):
            continue
        fa, fb = scale(ua), scale(ub)
        if fa is None or fb is None:
            continue
        lo, hi = _num(m.group("a")) * fa, _num(m.group("b")) * fb
        if hi < lo:
            continue
        out.append((lo, hi, LOWER.get(_cmp_key(m.group("ca")), False), UPPER.get(_cmp_key(m.group("cb")), False)))
        taken.append(m.span())
    for m in one.finditer(t):
        if any(s <= m.start() < e for s, e in taken):
            continue
        u = m.group("u")
        if explicit and not re.search(r"tuổi|old", u):
            continue
        f = scale(u)
        if f is None:
            continue
        x, c, up = _num(m.group("a")) * f, _cmp_key(m.group("c")), raw(m.group("up") or "")
        if c in UPPER:
            out.append((0.0, x, False, UPPER[c]))
        elif c in LOWER or up.startswith(("trở lên", "or", "+")):
            out.append((x, INF, LOWER.get(c, False), True))
        elif up.startswith("trở xuống"):
            out.append((0.0, x, False, False))
        else:
            out.append((x, x, False, False))
    return out


def meet(a: tuple | None, b: tuple | None) -> tuple | None:
    """Intersection of two intervals (None = unknown = everything); () = empty."""
    if a is None:
        return b
    if b is None:
        return a
    if a == () or b == ():
        return ()
    lo, lo_open = (a[0], a[2]) if a[0] > b[0] else (b[0], b[2]) if b[0] > a[0] else (a[0], a[2] or b[2])
    hi, hi_open = (a[1], a[3]) if a[1] < b[1] else (b[1], b[3]) if b[1] < a[1] else (a[1], a[3] or b[3])
    if lo < hi or (lo == hi and not lo_open and not hi_open):
        return (lo, hi, lo_open, hi_open)
    return ()


def hull(xs: list[tuple]) -> tuple | None:
    if not xs:
        return None
    lo = min(x[0] for x in xs)
    hi = max(x[1] for x in xs)
    return (lo, hi, all(x[2] for x in xs if x[0] == lo), all(x[3] for x in xs if x[1] == hi))


SEG = re.compile(r"\s*(?:,|;|\bvà\b|\bhoặc\b|\band\b|\bor\b|/)\s*")


def _segment_interval(seg: str, unit_re: str, scale, explicit: bool, words: bool) -> tuple | None:
    bs = bounds(seg, unit_re, scale, explicit)
    if bs:
        x = None
        for b in bs:
            x = meet(x, b)
        return x if x != () else hull(bs)
    if words:
        f = fold(seg)
        for rx, iv in AGE_WORDS:
            if re.search(rx, f):
                return iv
        if WOMAN.search(f) and not CHILD.search(f):
            return (192.0, INF, False, True)
    return None


def _value_interval(value: str, unit_re: str, scale, explicit: bool, words: bool) -> tuple | None:
    parts = [p for p in SEG.split(value) if p and p.strip()]
    ivs = [_segment_interval(p, unit_re, scale, explicit, words) for p in parts]
    if any(iv is None for iv in ivs) and len(ivs) > 1:
        # a segment without an age ('trẻ em và người lớn mắc …'): unite only what is stated, never narrow
        known = [iv for iv in ivs if iv]
        if not known:
            return None
        if any(re.search(r"mọi|tất cả|bất kỳ|không phân", raw(p)) for p in parts):
            return None
        return hull(known)
    ivs = [iv for iv in ivs if iv]
    return hull(ivs) if ivs else None


def age_interval(atom: dict) -> tuple | None:
    """Age interval in months of the atom's population (None = not stated / unknown). When the subject is an adult
    woman (WOMAN words in a value without child words), keys about her child (infant, child, con …) are skipped."""
    x = None
    pop = atom.get("population") or {}
    woman = any(WOMAN.search(fold(str(v))) and not CHILD.search(fold(str(v))) for v in pop.values())
    preterm = bool(re.search(r"\bsinh non\b|\bnon thang\b|\bpreterm\b", fold(pop_text(atom))))
    for k, v in pop.items():
        v = str(v)
        if woman and CHILD_KEY.search(fold(k)):
            continue
        if preterm and re.search(r"tuần|week", raw(v)):      # postmenstrual age of a preterm infant, not its age
            continue
        if re.search(r"mọi\s+(?:lứa\s+)?tuổi|không\s+phân\s+tuổi|bất\s+kỳ\s+(?:độ\s+)?tuổi|all\s+ages", raw(v)):
            continue
        agekey = bool(re.search(r"age|tuoi|infant", fold(k)))
        if agekey and NO_AGE.search(raw(v)):
            continue
        iv = _value_interval(v, AGE_U, _unit_age, explicit=not agekey, words=True)
        if iv is not None:
            x = meet(x, iv)
    return None if x == () else x


def weight_interval(atom: dict) -> tuple | None:
    x = None
    for k, v in (atom.get("population") or {}).items():
        v = str(v)
        if not re.search(r"\bkg(?![\w/²])", raw(v)):
            continue
        iv = _value_interval(v, WEIGHT_U, _unit_kg, explicit=False, words=False)
        if iv is not None:
            x = meet(x, iv)
    return None if x == () else x


def fmt_iv(iv: tuple | None, unit: str) -> str:
    if iv is None:
        return "?"
    if iv == ():
        return "∅"
    lo, hi, lo_open, hi_open = iv
    return f"{'(' if lo_open else '['}{lo:g},{'∞' if hi == INF else f'{hi:g}'}{')' if hi_open else ']'} {unit}"


PREG = re.compile(r"\b(?:mang thai|co thai|thai phu|thai ky|san phu|tien san giat|san giat|hellp|pregnan\w*)\b")
NONPREG = re.compile(r"\bkhong (?:mang|co) thai\b|\bnon pregnan\w*|\bnot pregnant\b")
INFANT = re.compile(r"\b(?:tre|so sinh|nhu nhi|infant\w*|newborn\w*|be)\b")
MALE = re.compile(r"\b(?:nam gioi|nguoi nam|benh nhan nam|be trai|tre trai|dan ong|male|men)\b")
FEMALE = re.compile(r"\b(?:nu gioi|phu nu|be gai|tre gai|female|women|woman)\b")
SEVERE = re.compile(r"\b(?:nang|ac tinh|bien chung|nguy kich|soc|hoi suc|icu|severe)\b")
MILD = re.compile(r"\b(?:thong thuong|chua bien chung|khong bien chung|khong co bien chung|nhe|khong nang|"
                  r"khong co dau hieu nang|uncomplicated|mild|non severe)\b")
NOT_SEVERITY = re.compile(r"\bcan nang\b|\bnguy co\b[^;]*|\bkhong (?:co )?(?:dau hieu )?nang\b|"
                          r"\b(?:chua|khong|khong co) bien chung\b|\bkhong soc\b|\bnon severe\b")
ATTRS = {   # raw NFC lower text: (positive, explicitly negative)
    "hbeag": (r"hbeag\s*\(?\s*(?:\+|dương|positive)", r"hbeag\s*\(?\s*(?:-|−|–|âm|negative)"),
    "hbsag": (r"hbsag\s*\(?\s*(?:\+|dương|positive)", r"hbsag\s*\(?\s*(?:-|−|–|âm|negative)"),
    "g6pd": (r"thiếu\s*(?:hụt\s*)?(?:men\s*)?g6pd|g6pd\s*deficien", r"(?:không|chưa)\s+thiếu\s*(?:hụt\s*)?(?:men\s*)?g6pd|"
             r"g6pd\s*(?:bình\s+thường|normal)"),
    "hiv": (r"nhiễm\s+hiv|hiv\s*\(?\s*(?:\+|dương)|người\s+(?:sống\s+)?(?:có|với)\s+hiv|living\s+with\s+hiv|hiv[- ]positive",
            r"(?:không|chưa)\s+nhiễm\s+hiv|hiv\s*\(?\s*(?:-|−|âm)|hiv[- ]negative"),
    "cirrhosis": (r"xơ\s+gan|cirrho", r"(?:không|chưa)\s+(?:có\s+)?xơ\s+gan|non-?cirrho|without\s+cirrhosis"),
    "dialysis": (r"lọc\s+máu|thận\s+nhân\s+tạo|dialys", r"(?:chưa|không)\s+lọc\s+máu|non-?dialys|not\s+on\s+dialysis"),
    "diabetes": (r"đái\s+tháo\s+đường|đtđ|diabet", r"(?:không|chưa)\s+(?:có\s+|mắc\s+)?(?:đái\s+tháo\s+đường|đtđ)|non-?diabet"),
    "kidney": (r"bệnh\s+thận|\bbtm\b|suy\s+thận|thận\s+mạn|ghép\s+thận|mlct\s*[<≤]|egfr\s*[<≤]|ckd",
               r"(?:không|chưa)\s+(?:có\s+|mắc\s+)?(?:bệnh\s+thận|btm|suy\s+thận)|chức\s+năng\s+thận\s+bình\s+thường"),
    "home_bp": (r"tại\s+nhà|tự\s+đo|máy\s+đo\s+ha\s+tự\s+động|holter|lưu\s+động|ambulatory|\bhbpm\b|\babpm\b",
                r"tại\s+phòng\s+khám|cán\s+bộ\s+y\s+tế\s+đo|office|clinic"),
}
CATEGORY_KEYS = re.compile(r"^(?:category|grade|stage|class|classification|group|risk_group|genotype|line|step|"
                           r"tb_type|phan_do|giai_doan|nhom)$")
# category-type keys compared with each other (one family per kind of category)
CATEGORY_FAMILY = {"category": "category", "classification": "category", "class": "category", "phan_do": "category",
                   "grade": "category", "stage": "stage", "giai_doan": "stage", "group": "group", "nhom": "group",
                   "risk_group": "group", "genotype": "genotype", "line": "line", "step": "step", "tb_type": "tb_type"}
CODE_GENERIC = set("nhom do phan giai doan muc ha huyet ap the loai benh nguoi tre em lon co va hoac theo bang "
                   "thuoc giai tha tang".split())


def category_code(value: str) -> frozenset[str]:
    """Distinctive words of a category value, parentheses removed ('THA độ 2 (nặng)' -> {2}, 'nhóm B (…)' -> {b})."""
    v = re.sub(r"\([^)]*\)", " ", str(value))
    return frozenset(w for w in fold(v).split() if w not in CODE_GENERIC)
COMMUNE = re.compile(r"\b(?:tram y te|tuyen xa|cap ban dau)\b")
HOSPITAL = re.compile(r"\b(?:benh vien|tuyen tinh|tuyen trung uong|tuyen chuyen sau|cap chuyen sau|hoi suc tich cuc|"
                      r"icu|noi tru|nhap vien|nam vien|inpatients?|hospitali[sz]ed)\b")


def flags_level(atom: dict, docs: DocInfo) -> str | None:
    """Level of care of the atom: its document's single level, else the level its population, condition or section
    names (commune health station / primary level vs hospital, inpatient, ICU)."""
    if docs.level(atom.get("guideline")) == "commune":
        return "commune"
    t = fold(f"{pop_text(atom)} ; {atom.get('condition') or ''} ; {atom.get('section') or ''}")
    return "commune" if COMMUNE.search(t) else "hospital" if HOSPITAL.search(t) else None


def flags(atom: dict, docs: DocInfo) -> dict:
    pop = atom.get("population") or {}
    ptxt = fold(pop_text(atom))
    ctxt = fold(f"{pop_text(atom)} ; {atom.get('condition') or ''} ; {atom.get('disease') or ''}")
    age = age_interval(atom)
    preg = None
    if NONPREG.search(ptxt):
        preg = "N"
    elif PREG.search(ctxt) or (docs.pregnancy(atom.get("guideline")) and not INFANT.search(ptxt)):
        preg = "P"
    sex = "M" if MALE.search(ptxt) and not FEMALE.search(ptxt) else "F" if FEMALE.search(ptxt) and not MALE.search(
        ptxt) else None
    s = NOT_SEVERITY.sub(" ", ctxt)
    sev, mild = bool(SEVERE.search(s)), bool(MILD.search(ctxt))
    severity = "severe" if sev and not mild else "mild" if mild and not sev else None
    rt = raw(f"{pop_text(atom)} ; {atom.get('condition') or ''}")
    attrs = {}
    for k, (pos, neg) in ATTRS.items():
        n = bool(re.search(neg, rt))
        p = bool(re.search(pos, re.sub(neg, " ", rt)))
        if p != n:
            attrs[k] = "+" if p else "-"
    level = flags_level(atom, docs)
    cats: dict[str, frozenset] = {}
    for k, v in pop.items():
        kk = fold(k).replace(" ", "_")
        if CATEGORY_KEYS.match(kk):
            fam = CATEGORY_FAMILY[kk]
            cats[fam] = cats.get(fam, frozenset()) | category_code(v)
    m = docs.rows.get(atom.get("guideline")) or {}
    if age is None:      # an atom stating no age takes its document's age scope ('… ở người lớn')
        age = _value_interval(m.get("disease") or "", AGE_U, _unit_age, explicit=True, words=True)
    topic = raw((m.get("disease") or "").partition("(")[0])
    for k, (pos, _neg) in ATTRS.items():   # the patients of a disease guideline have that disease (HIV, CKD, diabetes)
        if k not in attrs and re.search(pos, topic):
            attrs[k] = "+"
    words = set(fold_disease(" ; ".join([atom.get("disease") or "", atom.get("condition") or "", pop_text(atom),
                                          m.get("disease") or "", m.get("title") or ""])).split())
    return {"age": age, "weight": weight_interval(atom), "preg": preg, "sex": sex, "severity": severity,
            "attrs": attrs, "level": level, "doc_level": docs.level(atom.get("guideline")), "cats": cats,
            "words": words, "core": disease_core(atom)}


def population_overlap(fa: dict, fb: dict) -> tuple[bool, str]:
    """(overlap, reason) for A's population (fa) and the counterpart B's (fb). Numeric attributes (age, weight) and
    stated categories need only intersect; B's subgroup restrictions must hold for A: B's own disease (disease_core)
    must be named for A's patients, a value of a pregnancy-only population counts only for a pregnant population,
    and a value of a one-level document only at that level (DR8 clause)."""
    if fb["doc_level"] and fa["level"] != fb["doc_level"]:
        return False, f"tuyến (DR8): văn bản đối ứng chỉ áp dụng tại {fb['doc_level']}, mẩu không ở tuyến đó"
    if fb["core"] and not any(c <= fa["words"] for c in fb["core"]):
        return False, ("bệnh: quần thể của mẩu không được nêu là có bệnh của mẩu đối ứng ("
                       + " / ".join(" ".join(sorted(c)) for c in fb["core"]) + ")")
    if fb["preg"] == "P" and fa["preg"] != "P":
        return False, "thai: giá trị đối ứng chỉ cho phụ nữ mang thai, mẩu không nêu mang thai"
    if fa["level"] and fb["level"] and fa["level"] != fb["level"]:
        return False, f"tuyến khác ({fa['level']} ≠ {fb['level']})"
    if meet(fa["age"], fb["age"]) == ():
        return False, f"tuổi không giao ({fmt_iv(fa['age'], 'tháng')} vs {fmt_iv(fb['age'], 'tháng')})"
    if meet(fa["weight"], fb["weight"]) == ():
        return False, f"cân nặng không giao ({fmt_iv(fa['weight'], 'kg')} vs {fmt_iv(fb['weight'], 'kg')})"
    pa, pb = fa["preg"], fb["preg"]
    if {pa, pb} == {"P", "N"}:
        return False, "thai: có thai vs không mang thai"
    for p, other in ((pa, fb), (pb, fa)):
        if p == "P" and other["sex"] == "M":
            return False, "thai: có thai vs nam giới"
        if p == "P" and other["age"] and other["age"] != () and other["age"][1] <= 120:
            return False, f"thai: có thai vs trẻ {fmt_iv(other['age'], 'tháng')}"
    if fa["sex"] and fb["sex"] and fa["sex"] != fb["sex"]:
        return False, "giới khác"
    if fa["severity"] and fb["severity"] and fa["severity"] != fb["severity"]:
        return False, f"mức độ nặng khác ({fa['severity']} ≠ {fb['severity']})"
    for k in set(fa["attrs"]) | set(fb["attrs"]):
        a_, b_ = fa["attrs"].get(k), fb["attrs"].get(k)
        if a_ and b_ and a_ != b_:
            return False, f"{k} {a_} vs {b_}"
        if b_ == "+" and not a_:
            return False, f"{k}: giá trị đối ứng chỉ cho nhóm {k}+, mẩu không nêu"
    for k in set(fa["cats"]) & set(fb["cats"]):
        x, y = fa["cats"][k], fb["cats"][k]
        if x and y and x != y:
            return False, f"{k} khác ({' '.join(sorted(x))} ≠ {' '.join(sorted(y))})"
    return True, (f"tuổi {fmt_iv(fa['age'], 'th')} ∩ {fmt_iv(fb['age'], 'th')}; "
                  f"cân {fmt_iv(fa['weight'], 'kg')} ∩ {fmt_iv(fb['weight'], 'kg')}; "
                  f"thai {pa or '?'}/{pb or '?'}; tuyến {fa['level'] or '?'}/{fb['level'] or '?'}")


# ------------------------------------------------------------------------------ (a) DR8 scan
def _vn_summary(atom: dict) -> str:
    return " | ".join(item_text(v) for v in atom.get("vn") or [])


def dr8_scan(atoms: list[dict], docs: DocInfo, only: set[str] | None = None) -> dict:
    """{'pairs', 'rejected', 'union', 'scope'}. pairs: one dict per (A, B) flagged by rules V+D+C+P with the
    coinciding values; rejected: every value coincidence rule C or P rejected (coincidences are searched only between
    atoms of the same disease, rule D); union: atom_id -> MoH items of its flagged counterparts; scope: atom_id ->
    {'docs': documents of rule S, 'hints': atoms of those documents passing rules C and P whatever their value}."""
    pool: dict[str, list[dict]] = defaultdict(list)          # value kind -> atoms of current documents
    for b in atoms:
        if docs.current(b.get("guideline")):
            pool[b["value_kind"]].append(b)
    corpus_docs = {a.get("guideline") for a in atoms if docs.current(a.get("guideline"))}
    fl_cache: dict[str, dict] = {}

    def fl(a):
        if a["atom_id"] not in fl_cache:
            fl_cache[a["atom_id"]] = flags(a, docs)
        return fl_cache[a["atom_id"]]

    dz_cache: dict[str, tuple] = {}

    def dz(a):
        if a["atom_id"] not in dz_cache:
            dz_cache[a["atom_id"]] = (disease_terms(a), disease_bigrams(a))
        return dz_cache[a["atom_id"]]

    unit_ok: dict[tuple, bool] = {}

    def convertible(A, B):
        if A["value_kind"] != "num":
            return True
        key = (B.get("unit"), A.get("unit"), tuple(sorted((A.get("context") or {}).items())),
               tuple(sorted((B.get("context") or {}).items())))
        if key not in unit_ok:
            unit_ok[key] = any(nv.convert_range(1.0, 1.0, B.get("unit"), A.get("unit"), c) is not None
                               for c in (A.get("context") or {}, B.get("context") or {}))
        return unit_ok[key]

    pairs, rejected, union, scope = [], [], defaultdict(list), {}
    for A in atoms:
        if A.get("conflict_status") != "conflict" or (only and A["atom_id"] not in only):
            continue
        sdocs = scope_docs(A, docs, corpus_docs)
        if sdocs:
            hints = []
            for B in pool[A["value_kind"]]:
                if B.get("guideline") in sdocs and same_concept(A, B)[0] and population_overlap(fl(A), fl(B))[0]:
                    hints.append(B)
            scope[A["atom_id"]] = {"docs": sdocs, "hints": hints}
        cf = conflicting_items(A)
        ta, wa = dz(A)
        for B in pool[A["value_kind"]] if cf else []:
            if B.get("guideline") == A.get("guideline"):
                continue
            tb, wb = dz(B)
            if not (ta & tb or wa & wb) or not convertible(A, B):
                continue
            hits = []
            for f, o in cf:
                for v in B.get("vn") or []:
                    if v.get("derived"):
                        continue
                    g = coincidence_gap(o, v, A, B)
                    if g is not None:
                        hits.append((f, o, v, g))
            if not hits:
                continue
            _, why_d = same_disease(A, B)
            rule, why_p = "C", ""
            ok, why_c = same_concept(A, B)
            if ok:
                ok, why_p = population_overlap(fl(A), fl(B))
                rule = "P"
            base = {"atom_id": A["atom_id"], "counterpart_atom_id": B["atom_id"],
                    "counterpart_guideline": B["guideline"],
                    "foreign_value": " | ".join(sorted({item_text(o) for _, o, _, _ in hits})),
                    "counterpart_value": " | ".join(sorted({item_text(v) for _, _, v, _ in hits}))}
            if not ok:
                rejected.append(dict(base, rule=rule, reason=why_c if rule == "C" else why_p))
                continue
            union[A["atom_id"]].extend(in_unit_of(v, B, A) for v in B.get("vn") or [] if not v.get("derived"))
            pairs.append({"A": A, "B": B, "hits": hits, "why": f"{why_d}; {why_c}; {why_p}"})
    return {"pairs": pairs, "rejected": rejected, "union": union, "scope": scope}


DR8_COLS = ("atom_id", "guideline", "page", "slot_type", "value_kind", "unit", "intervention", "population",
            "moh_values", "flagged", "flag_type", "counterpart_atom_id", "counterpart_guideline", "counterpart_page",
            "counterpart_intervention", "counterpart_population", "counterpart_moh_values", "foreign_value",
            "foreign_system", "foreign_source", "foreign_version_date", "foreign_locator", "foreign_record_id",
            "coinciding_moh_value", "gap", "reason", "status_frozen", "status_if_corrected_pair",
            "status_if_corrected", "leaves_conflict", "in_h1", "confirmatory_eligible", "has_questions")


def dr8_rows(atoms: list[dict], res: dict, qatoms: set[str]) -> list[dict]:
    """One row per flagged (A, B) pair (flag_type 'value'), one row per rule-S document of an atom without such a
    pair in that document (flag_type 'scope'), one row per conflict atom flagged by neither (flagged False)."""
    by_a = defaultdict(list)
    for p in res["pairs"]:
        by_a[p["A"]["atom_id"]].append(p)
    rej = defaultdict(Counter)
    for r in res["rejected"]:
        rej[r["atom_id"]][r["reason"].split(":")[0].split(" (")[0]] += 1
    rows = []
    for A in sorted((a for a in atoms if a.get("conflict_status") == "conflict"), key=lambda a: a["atom_id"]):
        aid = A["atom_id"]
        common = {"atom_id": aid, "guideline": A["guideline"], "page": A.get("page"), "slot_type": A.get("slot_type"),
                  "value_kind": A.get("value_kind"), "unit": A.get("unit") or "", "intervention": A.get("intervention"),
                  "population": json.dumps(A.get("population") or {}, ensure_ascii=False),
                  "moh_values": _vn_summary(A), "status_frozen": A.get("conflict_status"),
                  "in_h1": in_h1(A), "confirmatory_eligible": bool(A.get("confirmatory_eligible")),
                  "has_questions": aid in qatoms}
        st_all = union_status(A, res["union"][aid]) if by_a.get(aid) else A.get("conflict_status")
        for p in by_a.get(aid, []):
            B = p["B"]
            f, o, v, g = min(p["hits"], key=lambda h: h[3])
            st_pair = union_status(A, [in_unit_of(x, B, A) for x in B.get("vn") or [] if not x.get("derived")])
            rows.append(dict(
                common, flagged=True, flag_type="value", counterpart_atom_id=B["atom_id"],
                counterpart_guideline=B["guideline"], counterpart_page=B.get("page"),
                counterpart_intervention=B.get("intervention"),
                counterpart_population=json.dumps(B.get("population") or {}, ensure_ascii=False),
                counterpart_moh_values=_vn_summary(B),
                foreign_value=" | ".join(sorted({item_text(h[1]) for h in p["hits"]})),
                foreign_system="/".join(sorted({h[0].get("system") or "" for h in p["hits"]})),
                foreign_source=f.get("source"), foreign_version_date=f.get("version_date"),
                foreign_locator=f.get("locator"),
                foreign_record_id="/".join(sorted({h[0].get("record_id") or "" for h in p["hits"]})),
                coinciding_moh_value=" | ".join(sorted({item_text(h[2]) for h in p["hits"]})), gap=g,
                reason=p["why"], status_if_corrected_pair=st_pair, status_if_corrected=st_all,
                leaves_conflict=st_all != "conflict"))
        sc = res["scope"].get(aid)
        paired = {p["B"]["guideline"] for p in by_a.get(aid, [])}
        for d in (sc or {}).get("docs", []):
            if d in paired:
                continue
            hints = [b for b in sc["hints"] if b["guideline"] == d]
            rows.append(dict(
                common, flagged=True, flag_type="scope", counterpart_guideline=d,
                counterpart_atom_id=" ".join(b["atom_id"] for b in hints),
                counterpart_page=" ".join(str(b.get("page")) for b in hints),
                counterpart_moh_values=" ; ".join(f"{b['atom_id']}: {_vn_summary(b)}" for b in hints),
                reason=(f"quy tắc S: bệnh của mẩu là chủ đề của văn bản hiện hành {d}; mã không thấy giá trị nào của "
                        f"{d} trùng giá trị nước ngoài xung đột"
                        + (f"; mẩu cùng khái niệm và quần thể giao: {len(hints)}" if hints else
                           "; mã không thấy mẩu cùng khái niệm (kiểm AI tìm trong văn bản)")),
                status_if_corrected=st_all, leaves_conflict=st_all != "conflict"))
        if not by_a.get(aid) and not (sc and sc.get("docs")):
            n = sum(rej[aid].values())
            why = ("không có giá trị Bộ Y tế của văn bản hiện hành khác trùng giá trị nước ngoài xung đột" if not n else
                   f"{n} lần trùng giá trị bị loại theo quy tắc: "
                   + "; ".join(f"{k} ×{c}" for k, c in rej[aid].most_common()))
            rows.append(dict(common, flagged=False, flag_type="", reason=why,
                             status_if_corrected=A.get("conflict_status"), leaves_conflict=False))
    return rows


# ------------------------------------------------------------------------------ (b) ranges encoded as points
RANGE_MARK = re.compile(r"đến|tới|–|—|-|\bto\b|\bfrom\b.*\bto\b|\bbetween\b|\buntil\b", re.I)


def _units_for(item: dict, atom: dict) -> str | None:
    return nv.canon_unit(item.get("unit") or atom.get("unit"))


def parse_text_ranges(text: str, unit: str | None, ctx: dict | None = None) -> list[tuple[float, float]]:
    """Numeric ranges '[cmp] a [unit] SEP [cmp] b [unit]' in `text`, each end converted to `unit` (an end without a
    unit takes the other end's unit; with neither, the item's unit)."""
    t = nv.clean(raw(text))
    out = []
    rx = re.compile(rf"(?:(?:{CMP})\s*)?(?<![\w.,/+])(?P<a>{NUM})\s*(?P<ua>{nv.UNIT_RE})?\s*{SEP}\s*(?:(?:{CMP})\s*)?"
                    rf"(?P<b>{NUM})(?![\d.,])\s*(?P<ub>{nv.UNIT_RE})?", re.I)
    for m in rx.finditer(t):
        if not (m.group("ua") or m.group("ub")):        # 'eGFR 30–49', 'ngày 2–5': no unit, another quantity
            continue
        ua = nv.canon_unit(m.group("ua") or m.group("ub")) or unit
        ub = nv.canon_unit(m.group("ub") or m.group("ua")) or unit
        try:
            a, b = _num(m.group("a")), _num(m.group("b"))
        except ValueError:
            continue
        ra = nv.convert_range(a, a, ua, unit, ctx or {}, calendar="none")
        rb = nv.convert_range(b, b, ub, unit, ctx or {}, calendar="none")
        if ra is None or rb is None:
            continue
        lo, hi = ra[0], rb[0]
        if hi > lo:
            out.append((lo, hi))
    return out


def _roles(atom: dict):
    """(role, record index, record, item index, item) for every value item of the atom."""
    for j, it in enumerate(atom.get("vn") or []):
        yield "vn", None, None, j, it
    for i, f in enumerate(atom.get("foreign") or []):
        for j, it in enumerate(f.get("values") or []):
            yield "foreign", i, f, j, it
    for i, s in enumerate(atom.get("superseded") or []):
        for j, it in enumerate(s.get("values") or []):
            yield "superseded", i, s, j, it


def replace_item(atom: dict, role: str, i: int | None, j: int, new: dict) -> dict:
    a = copy.deepcopy(atom)
    if role == "vn":
        a["vn"][j] = new
    else:
        a[role][i]["values"][j] = new
    return a


RANGE_COLS = ("atom_id", "guideline", "page", "conflict_status", "role", "system", "source", "version_date", "locator",
              "record_id", "superseded_guideline", "record_index", "item_index", "text", "recorded", "range_in_text",
              "reencoded", "reencodable", "reason", "status_if_corrected", "status_changes", "in_h1", "has_questions")


def range_scan(atoms: list[dict], qatoms: set[str]) -> list[dict]:
    rows = []
    for a in atoms:
        if a.get("value_kind") not in ("num", "bp"):
            continue
        for role, i, rec, j, it in _roles(a):
            txt = str(it.get("text") or "")
            if not txt or not RANGE_MARK.search(txt):
                continue
            if a["value_kind"] == "num" and not (it.get("lo") == it.get("hi") or it.get("cmp")):
                continue
            row = {"atom_id": a["atom_id"], "guideline": a["guideline"], "page": a.get("page"),
                   "conflict_status": a.get("conflict_status"), "role": role,
                   "system": (rec or {}).get("system", "") if role == "foreign" else "",
                   "source": (rec or {}).get("source", "") if role == "foreign" else "",
                   "version_date": (rec or {}).get("version_date", "") if role == "foreign" else "",
                   "locator": (rec or {}).get("locator", "") if role == "foreign" else "",
                   "record_id": (rec or {}).get("record_id", "") if role == "foreign" else "",
                   "superseded_guideline": (rec or {}).get("guideline", "") if role == "superseded" else "",
                   "record_index": "" if i is None else i, "item_index": j, "text": txt,
                   "recorded": json.dumps({k: it.get(k) for k in ("lo", "hi", "unit", "cmp", "sys", "dia")
                                           if it.get(k) is not None}, ensure_ascii=False),
                   "in_h1": in_h1(a), "has_questions": a["atom_id"] in qatoms,
                   "range_in_text": "", "reencoded": "", "reencodable": False,
                   "status_if_corrected": a.get("conflict_status"), "status_changes": False}
            if a["value_kind"] == "bp":
                rows.append(dict(row, reason="bp: lược đồ không mã hóa được khoảng HA (chỉ liệt kê)"))
                continue
            unit = _units_for(it, a)
            rngs = parse_text_ranges(txt, unit, a.get("context") or {})
            lo, hi, cmp = float(it["lo"]), float(it["hi"]), it.get("cmp")

            def close(p, q):
                return math.isclose(p, q, rel_tol=1e-6, abs_tol=1e-9)
            # the recorded point must be the end its comparator names ('≥ 18 tháng' = lower end of 18 tháng–4 năm,
            # 'tối đa 15' = upper end of 5–15); without a comparator it may lie anywhere in the range
            fit = [r for r in rngs if (close(lo, r[0]) if cmp in (">", ">=") else close(lo, r[1]) if cmp in ("<", "<=")
                                       else r[0] - 1e-9 <= lo <= r[1] + 1e-9)]
            row["range_in_text"] = "; ".join(f"{x:g}–{y:g} {unit or ''}".strip() for x, y in rngs)
            if not rngs:
                rows.append(dict(row, reason="dấu hiệu khoảng không nằm giữa hai số cùng loại đại lượng"))
                continue
            if lo != hi and any(close(lo, r[0]) and close(hi, r[1]) for r in rngs):
                rows.append(dict(row, reason="khoảng đã mã hóa đúng (dấu so sánh trên một khoảng không đổi cách chấm)"))
                continue
            if not fit:
                rows.append(dict(row, reason="khoảng trong văn bản không chứa giá trị đã ghi ở đúng đầu (đại lượng "
                                             "hay nhóm khác?)"))
                continue
            x, y = fit[0]
            new = {k: v for k, v in it.items() if k not in ("lo", "hi", "cmp")}
            new.update({"lo": x, "hi": y, "unit": unit or it.get("unit")})
            st = recompute(replace_item(a, role, i, j, new))
            rows.append(dict(row, reencoded=json.dumps({"lo": x, "hi": y, "unit": new["unit"]}, ensure_ascii=False),
                             reencodable=True, status_if_corrected=st,
                             status_changes=st != a.get("conflict_status"),
                             reason=f"khoảng {x:g}–{y:g} {new['unit'] or ''} lưu thành "
                                    f"{'điểm' if it.get('lo') == it.get('hi') else 'khoảng'}"
                                    f"{' với ' + it['cmp'] if it.get('cmp') else ''}"))
    return rows


# ------------------------------------------------------------------------------ scan command
def _write_csv(path: Path, cols, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(cols), extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})


def scan(root: Path = ROOT, only: set[str] | None = None, write: bool = True) -> dict:
    atoms = load_jsonl(root / "data" / "frozen" / "atoms_v1.jsonl")
    docs = DocInfo(load_jsonl(root / "data" / "frozen" / "manifest_v1.jsonl"))
    qf = root / "data" / "frozen" / "questions_v1.jsonl"
    qatoms = {q["atom_id"] for q in load_jsonl(qf)} if qf.exists() else set()
    res = dr8_scan(atoms, docs, only)
    rejected = res["rejected"]
    rows = dr8_rows([a for a in atoms if not only or a["atom_id"] in only], res, qatoms)
    rrows = range_scan([a for a in atoms if not only or a["atom_id"] in only], qatoms)
    by = {a["atom_id"]: a for a in atoms}
    st = {r["atom_id"]: r["status_if_corrected"] for r in rows if r["flagged"] is True}
    flagged = sorted(st)
    leave = sorted(a for a, s in st.items() if s != "conflict")
    re_ok = [r for r in rrows if r["reencodable"]]
    chg = sorted({r["atom_id"] for r in re_ok if r["status_changes"]})
    conf_leave_rng = sorted({r["atom_id"] for r in re_ok if r["status_changes"] and r["conflict_status"] == "conflict"})
    summary = {
        "date": dt.date.today().isoformat(),
        "n_conflict_atoms": sum(a.get("conflict_status") == "conflict" for a in atoms),
        "dr8_rows": len(rows), "dr8_atoms_covered": len({r["atom_id"] for r in rows}),
        "dr8_flagged_atoms": len(flagged), "dr8_flagged_pairs": sum(r["flagged"] is True for r in rows),
        "dr8_flagged_h1": sum(in_h1(by[a]) for a in flagged),
        "dr8_leave_conflict": len(leave), "dr8_leave_conflict_h1": sum(in_h1(by[a]) for a in leave),
        "dr8_status_if_corrected": dict(Counter(st.values())),
        "dr8_rejected_coincidences": len(rejected),
        "dr8_rejected_by_rule": dict(Counter(r["rule"] for r in rejected)),
        "range_rows": len(rrows), "range_reencodable": len(re_ok),
        "range_reencodable_atoms": len({r["atom_id"] for r in re_ok}),
        "range_status_changes_atoms": len(chg),
        "range_conflict_atoms_leaving_conflict": len(conf_leave_rng),
        "range_leave_conflict_h1": sum(in_h1(by[a]) for a in conf_leave_rng),
        "range_status_changes_by_from_to": dict(Counter(f"{r['conflict_status']}->{r['status_if_corrected']}"
                                                        for r in re_ok if r["status_changes"])),
    }
    if write:
        _write_csv(root / "review" / "qc" / "dr8_crossdoc.csv", DR8_COLS, rows)
        _write_csv(root / "review" / "qc" / "range_as_point.csv", RANGE_COLS, rrows)
        _write_csv(root / "review" / "qc" / "errata_atoms" / "dr8_rejected.csv",
                   ("atom_id", "counterpart_atom_id", "counterpart_guideline", "foreign_value", "counterpart_value",
                    "rule", "reason"), rejected)
        (root / "review" / "qc" / "errata_atoms" / "scan_summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"summary": summary, "dr8": rows, "range": rrows, "rejected": rejected, "res": res, "atoms": atoms,
            "qatoms": qatoms}


# ------------------------------------------------------------------------------ audit packet
BLIND_KEYS = ("atom_id", "guideline", "page", "section", "slot_type", "value_kind", "unit", "intervention", "condition")
TASK_DR8 = ("DR8 giữa văn bản: đọc trang của mẩu và trang (hoặc văn bản) đối ứng TRƯỚC; ghi giá trị Bộ Y tế mỗi trang nêu "
            "cho quần thể nào. Erratum khi một văn bản Bộ Y tế hiện hành KHÁC nêu, cho cùng câu hỏi lâm sàng và quần thể "
            "của mẩu (hoặc quần thể chứa nó), một giá trị trùng giá trị nước ngoài đang tính là xung đột.")
TASK_SCOPE = ("Như trên, nhưng mã chỉ biết văn bản chủ đề (quy tắc S): tìm trong văn bản đó khuyến cáo cùng câu hỏi và "
              "quần thể (verify_span --find), ghi trang; trang gợi ý (nếu có) chỉ là chỗ bắt đầu.")
TASK_RANGE = ("Khoảng mã hóa thành điểm: đọc nguồn (trang PDF Bộ Y tế, hoặc nguồn nước ngoài đã băm) TRƯỚC; ghi nguồn nêu "
              "một khoảng hay một điểm/ngưỡng cho đúng câu hỏi của mẩu. Erratum khi nguồn nêu khoảng mà giá trị đã ghi là "
              "điểm/ngưỡng, VÀ mã hóa lại đúng làm đổi trạng thái xung đột (xem phần full).")


def _item_view(it: dict) -> dict:
    v = {k: it.get(k) for k in ("lo", "hi", "unit", "cmp", "sys", "dia", "seq", "key_drugs", "label")
         if it.get(k) is not None}
    if it.get("text"):
        v["text"] = it["text"]
    return v


def _atom_blind(a: dict) -> dict:
    return {**{k: a.get(k) for k in BLIND_KEYS}, "population": a.get("population") or {}}


def _atom_full(a: dict) -> dict:
    return {**_atom_blind(a), "span": a.get("span"), "moh_values": [_item_view(v) for v in a.get("vn") or []],
            "conflict_status": a.get("conflict_status"), "tolerance": a.get("tolerance"), "in_h1": in_h1(a)}


def _foreign_refs(A: dict) -> list[tuple[str, dict, dict]]:
    """('f0', record, item) for every conflicting foreign item of A, in a fixed order."""
    return [(f"f{k}", f, it) for k, (f, it) in enumerate(conflicting_items(A))]


def _foreign_full(ref: str, f: dict, it: dict) -> dict:
    """Value + citation + location of a foreign record — never a passage of the foreign guideline."""
    return {"ref": ref, "system": f.get("system"), "source": f.get("source"), "version_date": f.get("version_date"),
            "locator": f.get("locator"), "record_id": f.get("record_id"), "population_match": f.get("population_match"),
            "value": _item_view(it)}


def build_packet(sc: dict) -> list[dict]:
    """One item per DR8-flagged conflict atom (its value counterparts and rule-S documents together) and one per
    re-encodable range whose re-encoding changes the conflict status."""
    by = {a["atom_id"]: a for a in sc["atoms"]}
    docs = sc["docs"]
    res = sc["res"]
    pairs = defaultdict(list)
    for p in res["pairs"]:
        pairs[p["A"]["atom_id"]].append(p)
    rows_by = defaultdict(list)
    for r in sc["dr8"]:
        if r["flagged"] is True:
            rows_by[r["atom_id"]].append(r)
    items = []
    for aid in sorted(rows_by):
        A = by[aid]
        refs = _foreign_refs(A)
        key = {id(it): ref for ref, _, it in refs}
        sc_ = res["scope"].get(aid) or {}
        paired_docs = {p["B"]["guideline"] for p in pairs[aid]}
        scope_docs_ = [d for d in sc_.get("docs", []) if d not in paired_docs]
        hints = [b for b in sc_.get("hints", []) if b["guideline"] in scope_docs_]
        cps = [p["B"] for p in pairs[aid]]
        st_all = rows_by[aid][0]["status_if_corrected"]
        items.append({
            "item_id": f"DR8__{aid}", "error_type": "dr8_crossdoc", "atom_id": aid,
            "atom_ids": [aid] + [b["atom_id"] for b in cps + hints],
            "doc_pages": ([{"guideline": A["guideline"], "page": A.get("page"), "role": "atom"}]
                          + [{"guideline": b["guideline"], "page": b.get("page"), "role": "counterpart"} for b in cps]
                          + [{"guideline": d, "page": None, "role": "scope_document"} for d in scope_docs_]),
            "blind": {
                "task": TASK_DR8 + (" " + TASK_SCOPE if scope_docs_ else ""),
                "atom": _atom_blind(A),
                "counterparts": [_atom_blind(b) for b in cps],
                "scope_documents": [{"guideline": d, "title": (docs.rows.get(d) or {}).get("title"),
                                     "hint_pages": sorted({b.get("page") for b in hints if b["guideline"] == d})}
                                    for d in scope_docs_],
            },
            "full": {
                "atom": _atom_full(A),
                "conflicting_foreign": [_foreign_full(ref, f, it) for ref, f, it in refs],
                "counterparts": [{**_atom_full(p["B"]),
                                  "coinciding": [{"foreign_ref": key.get(id(o)), "moh_value": _item_view(v),
                                                  "gap": g} for _, o, v, g in p["hits"]],
                                  "rule_reason": p["why"]} for p in pairs[aid]],
                "scope_hints": [_atom_full(b) for b in hints],
                "status_frozen": A.get("conflict_status"), "status_if_corrected_code": st_all,
                "note": "status_if_corrected_code: hợp tập giá trị Bộ Y tế của mọi mẩu đối ứng do mã đề xuất (DR8).",
            }})
    for r in sc["range"]:
        if not (r["reencodable"] and r["status_changes"]):
            continue
        A = by[r["atom_id"]]
        role, j = r["role"], int(r["item_index"])
        i = None if r["record_index"] in ("", None) else int(r["record_index"])
        rec = (A.get(role) or [])[i] if i is not None else None
        src = ({"role": "foreign", **{k: rec.get(k) for k in ("system", "source", "version_date", "locator", "url",
                                                              "page_sha256", "record_id")}} if role == "foreign" else
               {"role": role, "guideline": (rec or {}).get("guideline"), "page": (rec or {}).get("page")}
               if role == "superseded" else {"role": "vn", "guideline": A["guideline"], "page": A.get("page")})
        items.append({
            "item_id": f"RNG__{A['atom_id']}__{role}__{'' if i is None else i}__{j}", "error_type": "range_as_point",
            "atom_id": A["atom_id"], "atom_ids": [A["atom_id"]],
            "doc_pages": [{"guideline": A["guideline"], "page": A.get("page"), "role": "atom"}],
            "blind": {"task": TASK_RANGE, "atom": _atom_blind(A), "value_source": src},
            "full": {"atom": _atom_full(A), "value_role": role, "recorded": json.loads(r["recorded"]),
                     "value_text": r["text"], "range_in_text": r["range_in_text"],
                     "reencoded": json.loads(r["reencoded"]),
                     "conflicting_foreign": [_foreign_full(ref, f, it) for ref, f, it in _foreign_refs(A)],
                     "status_frozen": A.get("conflict_status"), "status_if_corrected_code": r["status_if_corrected"]}})
    return items


def write_packet(sc: dict, out: Path, force: bool = False) -> Path:
    f = out / "packet.jsonl"
    if f.exists() and not force and any((out / n).exists() for n in ("pass_A.jsonl", "pass_B.jsonl")):
        raise SystemExit(f"{f} đã có và đã có lượt kiểm: không ghi đè (dùng --force nếu thật cần)")
    items = build_packet(sc)
    out.mkdir(parents=True, exist_ok=True)
    f.write_text("".join(json.dumps(x, ensure_ascii=False, default=str) + "\n" for x in items), encoding="utf-8")
    meta = {"date": dt.date.today().isoformat(), "n_items": len(items),
            "by_type": dict(Counter(x["error_type"] for x in items)),
            "prompt": "scripts/workflows/prompts/errata_atoms_audit.md",
            "note": "Kiểm bởi AI (§3.1: lượt A, lượt B hoài nghi đọc trang trước, trọng tài) — không phải người."}
    (out / "packet_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return f


# ------------------------------------------------------------------------------ agreement and final
def read_pass(path: Path) -> dict[str, dict]:
    """{item_id: row} of a pass file; a later line for the same item replaces an earlier one."""
    out: dict[str, dict] = {}
    if path.exists():
        for r in load_jsonl(path):
            if r.get("item_id"):
                out[r["item_id"]] = r
    return out


def pass_problems(rows: dict[str, dict], items: dict[str, dict]) -> list[str]:
    """Format problems of a pass file (prompt 'Tự kiểm')."""
    probs = []
    for i, r in rows.items():
        if i not in items:
            probs.append(f"{i}: không có trong packet")
        elif (items[i]["error_type"] == "dr8_crossdoc" and r.get("verdict") == "erratum"
              and not (r.get("counterparts") or r.get("equal_foreign"))):
            probs.append(f"{i}: erratum DR8 thiếu counterparts/equal_foreign")
        if r.get("verdict") not in VERDICTS:
            probs.append(f"{i}: verdict {r.get('verdict')!r} ∉ {VERDICTS}")
        if not str(r.get("page_checked") or "").strip():
            probs.append(f"{i}: thiếu page_checked")
        if r.get("verdict") in ("erratum", "unsure") and not str(r.get("reason") or "").strip():
            probs.append(f"{i}: thiếu reason")
    return probs


def clopper_pearson(k: int, n: int, level: float = 0.95) -> tuple[float | None, float | None]:
    if n == 0:
        return None, None
    from scipy.stats import beta

    a = 1 - level
    lo = 0.0 if k == 0 else float(beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k))
    return lo, hi


def agreement(A: dict[str, dict], B: dict[str, dict], types: dict[str, str]) -> tuple[dict, list[str]]:
    from adjudication import kappa

    ids = sorted(set(A) & set(B))
    agree = sum(A[i]["verdict"] == B[i]["verdict"] for i in ids)
    lo, hi = clopper_pearson(agree, len(ids))
    rep = {"n_A": len(A), "n_B": len(B), "n_both": len(ids), "agree": agree,
           "agree_pct": agree / len(ids) if ids else None, "agree_cp_lo": lo, "agree_cp_hi": hi,
           "kappa": kappa([A[i]["verdict"] for i in ids], [B[i]["verdict"] for i in ids]),
           "verdicts_A": dict(Counter(A[i]["verdict"] for i in ids)),
           "verdicts_B": dict(Counter(B[i]["verdict"] for i in ids))}
    for t in sorted(set(types.values())):
        sub = [i for i in ids if types.get(i) == t]
        rep[f"kappa_{t}"] = kappa([A[i]["verdict"] for i in sub], [B[i]["verdict"] for i in sub])
        rep[f"agree_{t}"] = f"{sum(A[i]['verdict'] == B[i]['verdict'] for i in sub)}/{len(sub)}"
    to_ref = [i for i in ids if A[i]["verdict"] != B[i]["verdict"] or "unsure" in (A[i]["verdict"], B[i]["verdict"])]
    return rep, to_ref


def _matched(rows: list[dict], field: str) -> list[str]:
    """Counterparts / foreign refs an erratum names: those all deciding passes name, else those any names."""
    sets = [set(r.get(field) or []) for r in rows if r.get(field)]
    if not sets:
        return []
    inter = set.intersection(*sets)
    return sorted(inter or set.union(*sets))


def decide(items: dict[str, dict], A: dict, B: dict, R: dict) -> tuple[list[dict], list[str]]:
    """Final verdict per item: A and B agree on erratum/ok -> that verdict ('A=B'); otherwise the referee's ('R')."""
    out, missing = [], []
    for i in sorted(items):
        a, b = A.get(i), B.get(i)
        if a and b and a["verdict"] == b["verdict"] and a["verdict"] != "unsure":
            out.append({"item_id": i, "verdict": a["verdict"], "decided_by": "A=B", "rows": [a, b]})
        elif i in R:
            out.append({"item_id": i, "verdict": R[i]["verdict"], "decided_by": "R", "rows": [R[i]]})
        else:
            missing.append(i)
    return out, missing


def corrected_status(item: dict, decision: dict, by: dict[str, dict]) -> str:
    """Status of the item's atom with the confirmed correction: DR8 — MoH set united with the counterparts the
    audit confirmed (their whole MoH value sets) and with the foreign values it found equal to a current MoH value
    (`equal_foreign` refs of the packet); range — the item re-encoded as the packet's `reencoded`."""
    A = by[item["atom_id"]]
    if item["error_type"] == "range_as_point":
        _, _, role, i, j = item["item_id"].split("__")
        it = (A["vn"][int(j)] if role == "vn" else A[role][int(i)]["values"][int(j)])
        new = {k: v for k, v in it.items() if k not in ("lo", "hi", "cmp")}
        new.update(item["full"]["reencoded"])
        return recompute(replace_item(A, role, None if i == "" else int(i), int(j), new))
    cps = _matched(decision["rows"], "counterparts")
    refs = set(_matched(decision["rows"], "equal_foreign"))
    if not cps and not refs:          # the audit named nothing: the code's proposal
        cps = [c["atom_id"] for c in item["full"]["counterparts"]]
    extra = [in_unit_of(v, by[c], A) for c in cps if c in by for v in by[c].get("vn") or [] if not v.get("derived")]
    extra += [it for ref, _, it in _foreign_refs(A) if ref in refs]
    return union_status(A, extra) if extra else A.get("conflict_status")


FINAL_COLS = ("atom_id", "error_type", "evidence", "status_if_corrected", "decided_by", "status_frozen", "in_h1",
              "date_found", "item_id")


def final_rows(items: dict[str, dict], decisions: list[dict], by: dict[str, dict], date_found: str) -> list[dict]:
    rows = []
    for d in decisions:
        if d["verdict"] != "erratum":
            continue
        it = items[d["item_id"]]
        ev = " || ".join(f"{r.get('page_checked')}: {r.get('reason')}" for r in d["rows"])
        cps = _matched(d["rows"], "counterparts")
        if cps:
            ev = f"đối ứng {', '.join(cps)} || {ev}"
        rows.append({"atom_id": it["atom_id"], "error_type": it["error_type"], "evidence": ev,
                     "status_if_corrected": corrected_status(it, d, by), "decided_by": d["decided_by"],
                     "status_frozen": by[it["atom_id"]].get("conflict_status"), "in_h1": in_h1(by[it["atom_id"]]),
                     "date_found": date_found, "item_id": d["item_id"]})
    return rows


# ------------------------------------------------------------------------------ main
def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["scan", "packet", "blind", "full", "agreement", "final"])
    ap.add_argument("items", nargs="*", help="scan: atom ids (default all); blind/full: item ids")
    ap.add_argument("--force", action="store_true", help="packet: overwrite even when passes exist")
    a = ap.parse_args(argv)
    if a.cmd == "scan":
        res = scan(only=set(a.items) or None)
        print(json.dumps(res["summary"], ensure_ascii=False, indent=1))
        return 0
    if a.cmd == "packet":
        sc = scan(write=False)
        sc["docs"] = DocInfo(load_jsonl(MANIFEST))
        f = write_packet(sc, PKT, a.force)
        n = sum(1 for _ in load_jsonl(f))
        print(f"{n} mục -> {f.relative_to(ROOT)}")
        return 0
    items = {x["item_id"]: x for x in load_jsonl(PKT / "packet.jsonl")}
    if a.cmd in ("blind", "full"):
        want = a.items or (sorted(items) if a.cmd == "blind" else [])
        if not want:
            ap.error("full cần item_id")
        for i in want:
            if i not in items:
                print(f"không có {i} trong packet")
                return 2
            x = items[i]
            print(json.dumps({"item_id": i, "error_type": x["error_type"], "doc_pages": x["doc_pages"],
                              a.cmd: x[a.cmd]}, ensure_ascii=False, indent=1 if a.cmd == "full" else None))
        return 0
    A, B = read_pass(PKT / "pass_A.jsonl"), read_pass(PKT / "pass_B.jsonl")
    probs = pass_problems(A, items) + pass_problems(B, items)
    if probs:
        print("Lỗi tệp lượt kiểm:\n" + "\n".join(probs[:30]))
        return 1
    if a.cmd == "agreement":
        rep, to_ref = agreement(A, B, {i: x["error_type"] for i, x in items.items()})
        R = read_pass(PKT / "referee.jsonl")
        (PKT / "referee_packet.jsonl").write_text(
            "".join(json.dumps(items[i], ensure_ascii=False) + "\n" for i in to_ref if i not in R), encoding="utf-8")
        (PKT / "agreement.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
        (PKT / "agreement.md").write_text(
            "# Đồng thuận hai lượt kiểm AI — errata mẩu (R2.5)\n\nKiểm bởi AI, không có người kiểm.\n\n"
            + "".join(f"- {k}: {v}\n" for k, v in rep.items())
            + f"\nChuyển trọng tài: {len(to_ref)} (chưa có quyết định: {sum(i not in R for i in to_ref)}).\n",
            encoding="utf-8")
        print(json.dumps(rep, ensure_ascii=False), f"| trọng tài: {len(to_ref)}")
        return 0
    R = read_pass(PKT / "referee.jsonl")
    probs = pass_problems(R, items)
    if probs:
        print("Lỗi referee.jsonl:\n" + "\n".join(probs[:30]))
        return 1
    if set(items) - set(A) or set(items) - set(B):
        print(f"thiếu lượt: A {len(set(items) - set(A))} mục, B {len(set(items) - set(B))} mục")
        return 1
    decisions, missing = decide(items, A, B, R)
    by = {x["atom_id"]: x for x in load_jsonl(ATOMS)}
    meta = PKT / "packet_meta.json"
    found = json.loads(meta.read_text(encoding="utf-8"))["date"] if meta.exists() else dt.date.today().isoformat()
    rows = final_rows(items, decisions, by, found)
    _write_csv(FINAL, FINAL_COLS, rows)
    _write_csv(PKT / "decisions.csv", ("item_id", "verdict", "decided_by"), decisions)
    print(f"{len(decisions)} mục có kết luận ({dict(Counter(d['verdict'] for d in decisions))}); errata {len(rows)} -> "
          f"{FINAL.relative_to(ROOT)}; thiếu trọng tài {len(missing)}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
