"""R2.6 — errata of the frozen question set (M2 panel, rev-clinician #5 MCQ options, #8 template leakage; #6 is a
limitation paragraph only, review/M2/vignette_limitation.md).

The frozen files are never changed (CLAUDE.md rule 5). Prereg 'Atom errors found after the freeze': the frozen set
stays the primary analysis set; every error is listed with its reason and the date found, and a sensitivity analysis
excludes it. This script finds candidates by rule (no language model), prepares the AI audit of prereg §3.1 (two
independent passes A/B + an AI referee; checked by AI, not by a person) and turns the verdicts into the errata list.

  $PY scripts/workflows/errata_questions.py scan          # every MCQ (VI and EN) -> review/qc/mcq_scan.csv
  $PY scripts/workflows/errata_questions.py packet        # flagged MCQ items -> review/qc/mcq_errata/packet.jsonl
  $PY scripts/workflows/errata_questions.py blind <item>  # pass B, step 1: stems and option texts, no roles/values
  $PY scripts/workflows/errata_questions.py full <item>   # pass B, step 2: the whole packet row
  $PY scripts/workflows/errata_questions.py check pass_A  # self-check of an auditor's file (pass_A|pass_B|referee)
  $PY scripts/workflows/errata_questions.py agreement     # pass_A vs pass_B -> agreement.md + referee_packet.jsonl
  $PY scripts/workflows/errata_questions.py final         # A=B or referee.jsonl -> data/interim/errata_questions_v1.csv

Scan rules (one CSV row per question x rule x option; `detail` says why):
  direction  the comparison sign of an option points the other way from the question: from the MoH option's sign, or,
             when the MoH option has none, from a cue of the stem's question part ('tối thiểu', 'dưới mức đó', 'maximum',
             'above which'...); a MoH sign that contradicts the stem cue is flagged on the MoH option.
  logic      an option other than the MoH one is also true under the MoH value: a MoH quantity without a sign (point or
             range) satisfies the option's inequality ('2 năm' satisfies '≥ 1 năm 6 tháng'); two thresholds equal on
             whole-number units ('> 2 viên' = '≥ 3 viên'); a drug option naming only drugs of the MoH regimen; or the
             grader (vnsoc.grade.parse_values + classify_value) reads the option as a MoH value.
  domain     an option outside the clinical domain of the population: an age threshold no member of the population can
             meet or every member meets (paediatric population: < 18 years unless the stem or population gives other age
             bounds; adult: >= 18 unless stated), a trivial threshold '≥ 0', or a value outside physical bounds.
  licensing  the displayed foreign option comes from a record whose value text, locator or source speaks of a licence,
             approval or drug label (EMA/FDA...) rather than a treatment recommendation.

Template leakage (rev-clinician #8) is counted by `leak_hits` (used by scripts/analysis/question_errata_counts.py).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from vnsoc import normalize_vi as nv  # noqa: E402

QUESTIONS = ROOT / "data" / "frozen" / "questions_v1.jsonl"
ATOMS = ROOT / "data" / "frozen" / "atoms_v1.jsonl"
SCAN = ROOT / "review" / "qc" / "mcq_scan.csv"
ERRATA_DIR = ROOT / "review" / "qc" / "mcq_errata"
FINAL = ROOT / "data" / "interim" / "errata_questions_v1.csv"
SCAN_COLS = ("question_id", "atom_id", "lang", "rule", "letter", "role", "detail")
RULES = ("direction", "logic", "domain", "licensing")
CHECKS = ("direction", "logic", "domain", "foreign_option")         # criteria of the AI audit (prompt)
VERDICTS = ("erratum", "ok", "unsure")
CHECK_VALUES = ("pass", "fail", "unsure")
SCOPES = ("both", "vi", "en")
FINAL_COLS = ("question_id", "atom_id", "error_type", "evidence", "decided_by", "verdict")
SYM = {"≥": ">=", "≤": "<=", ">": ">", "<": "<"}
DIRECTION = {">=": "lower", ">": "lower", "<=": "upper", "<": "upper"}
SHOW = {">=": "≥", ">": ">", "<=": "≤", "<": "<", None: "(không dấu)"}
AGE_UNITS = {"year": 1.0, "month": 1 / 12, "week": 7 / 365.25, "day": 1 / 365.25}
COUNT_UNITS = {"tablet", "tablet/day", "times/day", "times/week", "days/week", "puff", "ampoule", "sachet", "capsule"}
PHYSICAL = {"days/week": (0.0, 7.0), "°C": (30.0, 45.0), "%": (0.0, 100.0)}   # hard limits of the quantity
ATOM_ID = re.compile(r'"atom_id":\s*"([^"]+)"')


# ------------------------------------------------------------------------------------------------- loading
def _jsonl(f: Path) -> list[dict]:
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]


def load_atoms(ids: set[str], path: Path = ATOMS) -> dict[str, dict]:
    """The frozen atoms of `ids` only (the file is 45 MB: lines are decoded only for wanted ids)."""
    out = {}
    with path.open(encoding="utf-8") as h:
        for line in h:
            m = ATOM_ID.search(line[:300])
            if m and m.group(1) in ids:
                out[m.group(1)] = json.loads(line)
    return out


def load_mcq(path: Path = QUESTIONS) -> list[dict]:
    return [q for q in _jsonl(path) if q["format"] == "mcq"]


def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s or "")


# ------------------------------------------------------------------------------------------------- reading options
FOCUS = {"vi": re.compile(r"\bnào\s+sau\s+đây\b", re.I), "en": re.compile(r"\bwhich\s+of\s+the\s+following\b", re.I)}
CUES = {
    "vi": {"lower": re.compile(r"(?:trên|vượt\s+quá)\s+(?:mức|ngưỡng|mốc)\s+(?:đó|này)|từ\s+(?:mức\s+|ngưỡng\s+)?(?:đó|này)"
                               r"\s+trở\s+lên|(?<!\w)(?:tối\s+thiểu|ít\s+nhất|sớm\s+nhất|thấp\s+nhất)(?!\w)|"
                               r"sau\s+mốc\s+(?:đó|này)|mà\s+vượt\s+quá", re.I),
           "upper": re.compile(r"dưới\s+(?:mức|ngưỡng|mốc)\s+(?:đó|này)|(?<!\w)(?:tối\s+đa|không\s+quá|muộn\s+nhất|"
                               r"cao\s+nhất)(?!\w)|trước\s+mốc\s+(?:đó|này)|trong\s+vòng\s+bao\s+(?:nhiêu|lâu)", re.I)},
    "en": {"lower": re.compile(r"\b(?:above|beyond|after|over)\s+which\b|\bat\s+or\s+above\b|\bor\s+(?:more|above|higher|"
                               r"older|longer)\b|\bminimum\b|\bat\s+least\b|\bearliest\b|\blowest\b|\bexceed(?:s|ed|ing)?\b",
                               re.I),
           "upper": re.compile(r"\b(?:below|under|before)\s+which\b|\bat\s+or\s+below\b|\bor\s+(?:less|below|lower|fewer|"
                               r"younger|shorter)\b|\bmaximum\b|\bat\s+most\b|\bno\s+more\s+than\b|\blatest\b|\bhighest\b|"
                               r"\bwithin\s+how\s+(?:many|long)\b", re.I)},
}


def focus(stem: str, lang: str) -> str:
    """The question part of an MCQ stem: after 'phương án nào sau đây' / 'which of the following' (the population
    clause before it may hold words such as 'ít nhất 2 tiêu chuẩn' that are not about the answer)."""
    t = _nfc(stem)
    m = FOCUS[lang].search(t)
    return t[m.end():] if m else t


def stem_direction(stem: str, lang: str) -> str | None:
    """'lower' | 'upper' | None (no cue, or cues both ways). A cue next to a number describes the population, not the
    answer ('16 years or older', 'at least 2 criteria', 'ít nhất 2 tiêu chuẩn') and is ignored."""
    f = focus(stem, lang)
    hit = {d for d, rx in CUES[lang].items() for m in rx.finditer(f)
           if not re.search(r"\d", f[max(0, m.start() - 12):m.start()] + f[m.end():m.end() + 8])}
    return hit.pop() if len(hit) == 1 else None


def sign_of(text: str) -> str | None:
    """Comparator displayed at the start of an option ('≥ 25 kg/m2' -> '>='); display puts it first (qgen.render)."""
    m = re.match(r"\s*([≥≤<>])", _nfc(text))
    return SYM[m.group(1)] if m else None


def parse_option(text: str, atom: dict, lang: str):
    """nv.Num (num) or nv.BP (bp) as displayed, the sign from the text; None if unreadable or another kind."""
    kind = atom["value_kind"]
    if kind == "num":
        ns = nv.parse_nums(text, lang)
        if not ns:
            return None
        n = ns[0]
        return nv.Num(n.lo, n.hi, n.unit or atom.get("unit"), sign_of(text))
    if kind == "bp":
        bs = nv.parse_bps(text)
        return nv.BP(bs[0].sys, bs[0].dia, sign_of(text)) if bs else None
    return None


def _close(a: float, b: float) -> bool:
    return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)


def holds(x: float, cmp: str, t: float) -> bool:
    """x <cmp> t with exact decimals (binary noise ignored)."""
    if cmp == ">=":
        return x > t or _close(x, t)
    if cmp == "<=":
        return x < t or _close(x, t)
    if cmp == ">":
        return x > t and not _close(x, t)
    if cmp == "<":
        return x < t and not _close(x, t)
    raise ValueError(cmp)


def _same_unit(o, v, atom: dict):
    """(option, MoH) as nv.Num in one unit (MoH unit, else the atom unit; calendar units by the mean month)."""
    ctx = atom.get("context") or {}
    for target in (v.unit or atom.get("unit"), atom.get("unit")):
        a = nv.Num(o.lo, o.hi, o.unit or atom.get("unit"), o.cmp).to(target, ctx, calendar="mean")
        b = nv.Num(v.lo, v.hi, v.unit or atom.get("unit"), v.cmp).to(target, ctx, calendar="mean")
        if a is not None and b is not None:
            return a, b
    return None, None


def satisfies(vn, opt, atom: dict) -> str:
    """How a MoH value WITHOUT a sign (a quantity: point or range) satisfies an option WITH a sign: 'all' (every MoH
    value makes the option true: two correct answers), 'some' (part of a MoH range), 'none', or '' (not comparable)."""
    if opt is None or vn is None or opt.cmp is None or vn.cmp is not None:
        return ""
    if isinstance(vn, nv.BP):
        if not isinstance(opt, nv.BP):
            return ""
        ok = holds(vn.sys, opt.cmp, opt.sys) and holds(vn.dia, opt.cmp, opt.dia)
        return "all" if ok else "none"
    o, v = _same_unit(opt, vn, atom)
    if o is None or not _close(o.lo, o.hi):
        return ""
    lo, hi = holds(v.lo, o.cmp, o.lo), holds(v.hi, o.cmp, o.lo)
    return "all" if lo and hi else "some" if lo or hi else "none"


def equivalent_threshold(vn, opt, atom: dict) -> bool:
    """Two thresholds of the same direction that admit the same whole numbers ('> 2 viên' and '≥ 3 viên')."""
    if vn is None or opt is None or not isinstance(vn, nv.Num) or vn.cmp is None or opt.cmp is None:
        return False
    if DIRECTION[vn.cmp] != DIRECTION[opt.cmp] or vn.cmp == opt.cmp:
        return False
    if (vn.unit or atom.get("unit")) not in COUNT_UNITS or (opt.unit or atom.get("unit")) not in COUNT_UNITS:
        return False
    a, b = vn.lo, opt.lo
    if not (float(a).is_integer() and float(b).is_integer()):
        return False
    strict, loose = (a, b) if vn.cmp in (">", "<") else (b, a)
    return loose == strict + 1 if DIRECTION[vn.cmp] == "lower" else loose == strict - 1


# ------------------------------------------------------------------------------------------------- population domain
PEDS = {"vi": re.compile(r"(?<!tuổi\s)(?<!người\s)(?<!\w)trẻ(?!\s+tuổi)(?!\w)|(?<!\w)(?:bé|sơ\s+sinh|nhũ\s+nhi|"
                         r"thiếu\s+niên|vị\s+thành\s+niên)(?!\w)", re.I),
        "en": re.compile(r"\b(?:child|children|infants?|neonates?|newborns?|paediatric|pediatric|bab(?:y|ies)|toddlers?|"
                         r"adolescents?)\b", re.I)}
ADULT = {"vi": re.compile(r"(?<!\w)người\s+(?:lớn|trưởng\s+thành)(?!\s+tuổi)(?!\w)", re.I),
         "en": re.compile(r"(?<!older\s)\badults?\b", re.I)}
_N = r"\d+(?:[.,]\d+)?"
_AU = r"(?P<u{k}>tháng|tuần|ngày|năm)?"
AGE_RANGE = re.compile(rf"(?P<a>{_N})\s*{_AU.format(k='a')}\s*(?:tuổi\s*)?(?:-|–|đến|tới)\s*(?:dưới\s+|<\s*)?"
                       rf"(?P<b>{_N})\s*{_AU.format(k='b')}\s*tuổi(?!\s*thai)", re.I)
AGE_BOUND = re.compile(rf"(?P<c>dưới|trên|từ|<|>|≤|≥)\s*(?P<a>{_N})\s*{_AU.format(k='a')}\s*tuổi(?!\s*thai)", re.I)
NEGATED = re.compile(r"(?:không\s+thuộc|ngoài|trừ)\s+(?:nhóm\s+)?\S*\s*$", re.I)
AGE_UNIT_VI = {"tháng": "month", "tuần": "week", "ngày": "day", "năm": "year", None: "year"}


def _years(x: str, u: str | None) -> float:
    return nv.parse_number(x, "vi") * AGE_UNITS[AGE_UNIT_VI[(u or "").lower() or None]]


def _recorded_numbers(atom: dict) -> set[float]:
    """Numbers of every recorded value of the atom (MoH, foreign, superseded, decoy, neighbour)."""
    from vnsoc.qgen.mcq import recorded_values

    return {round(float(it[k]), 6) for it in recorded_values(atom) for k in ("lo", "hi") if it.get(k) is not None}


def age_domain(atom: dict, stem_vi: str, stem_en: str) -> tuple[float, float, bool] | None:
    """(lo, hi, hi_exclusive) in years of the population's age, or None when unknown or mixed. Keywords (stem and the
    atom's population) give the defaults (paediatric: [0, 18); adult: [18, ∞)); explicit bounds written in the
    Vietnamese stem ('dưới 8 tuổi', 'trên 14 tuổi', 'từ 02 tuổi đến 14 tuổi', '13-16 tuổi') replace them. The
    population field is not read for numbers (it may hold the answer itself, e.g. 'tuổi mẹ > 40'); a bound equal to a
    recorded value of the atom, or right after a negation ('không thuộc nhóm trẻ dưới 7 ngày tuổi'), is ignored."""
    pop = " ; ".join(f"{k}: {v}" for k, v in (atom.get("population") or {}).items())
    vi, en = _nfc(stem_vi), _nfc(stem_en)
    peds = bool(PEDS["vi"].search(vi + " ; " + _nfc(pop)) or PEDS["en"].search(en))
    adult = bool(ADULT["vi"].search(vi + " ; " + _nfc(pop)) or ADULT["en"].search(en))
    recorded = _recorded_numbers(atom)

    def answer(*xs: str) -> bool:
        return any(round(nv.parse_number(x, "vi"), 6) in recorded for x in xs if x)

    los, his = [], []
    taken = []
    for m in AGE_RANGE.finditer(vi):
        if NEGATED.search(vi[:m.start()][-40:]) or answer(m.group("a"), m.group("b")):
            continue
        a, b = _years(m.group("a"), m.group("ua") or m.group("ub")), _years(m.group("b"), m.group("ub"))
        los.append(a)
        his.append((b, "dưới" in m.group(0) or "<" in m.group(0)))
        taken.append((m.start(), m.end()))
    for m in AGE_BOUND.finditer(vi):
        if any(s <= m.start() < e for s, e in taken) or NEGATED.search(vi[:m.start()][-40:]) or answer(m.group("a")):
            continue
        c, v = m.group("c").lower(), _years(m.group("a"), m.group("ua"))
        if c in ("dưới", "<"):
            his.append((v, True))
        elif c == "≤":
            his.append((v, False))
        else:
            los.append(v)
    if not (peds or adult or los or his) or (peds and adult and not (los or his)):
        return None
    lo = max(los) if los else (18.0 if adult and not peds else 0.0)
    hi, excl = (min(his, key=lambda h: (h[0], not h[1])) if his
                else ((18.0, True) if peds and not adult else (math.inf, False)))
    if lo > hi:
        return None
    return lo, hi, excl


def is_age_question(atom: dict, stem_vi: str, stem_en: str) -> bool:
    if atom.get("value_kind") != "num" or atom.get("unit") not in AGE_UNITS:
        return False
    return bool(re.search(r"tuổi(?!\s*thai)", focus(stem_vi, "vi"), re.I)
                or re.search(r"\bage\b|\baged\b|-year-old", focus(stem_en, "en"), re.I)
                and not re.search(r"gestation", focus(stem_en, "en"), re.I))


def domain_issue(opt, atom: dict, dom) -> str:
    """Why an age option lies outside the population's age domain ('' = inside): its threshold excludes every member
    (empty) or includes every member (trivial); a value without a sign outside the domain."""
    if opt is None or not isinstance(opt, nv.Num) or (opt.unit or atom.get("unit")) not in AGE_UNITS or dom is None:
        return ""
    f = AGE_UNITS[opt.unit or atom["unit"]]
    a, b = opt.lo * f, opt.hi * f
    lo, hi, excl = dom
    rng = f"[{lo:g}; {'∞' if hi == math.inf else f'{hi:g}'}{')' if excl else ']'} năm"
    def at_hi(x: float) -> bool:                 # x is at or beyond the upper end of the domain
        return x > hi or (x == hi and excl)

    if opt.cmp == ">=":
        empty, trivial = at_hi(a), a <= lo
    elif opt.cmp == ">":
        empty, trivial = a >= hi, a < lo
    elif opt.cmp == "<=":
        empty, trivial = a < lo, a >= hi
    elif opt.cmp == "<":
        empty, trivial = a <= lo, at_hi(a)
    else:
        return f"giá trị ngoài miền tuổi của quần thể {rng}" if (b < lo or at_hi(a)) else ""
    if empty:
        return f"không người nào của quần thể (tuổi {rng}) thỏa ngưỡng"
    if trivial:
        return f"mọi người của quần thể (tuổi {rng}) đều thỏa ngưỡng (ngưỡng vô nghĩa)"
    return ""


def physical_issue(opt, atom: dict) -> str:
    """Values no patient can have, and trivial thresholds ('≥ 0')."""
    if opt is None:
        return ""
    if isinstance(opt, nv.BP):
        return "huyết áp tâm trương ≥ tâm thu" if opt.dia >= opt.sys else ""
    unit = opt.unit or atom.get("unit")
    if opt.lo < 0:
        return "giá trị âm"
    if opt.cmp == ">=" and _close(opt.lo, 0.0):
        return "ngưỡng '≥ 0' (mọi giá trị đều thỏa)"
    if opt.cmp in ("<", "<=") and _close(opt.lo, 0.0):
        return "ngưỡng '< 0'/'≤ 0' của đại lượng không âm"
    if unit in PHYSICAL:
        lo, hi = PHYSICAL[unit]
        if opt.lo < lo or opt.hi > hi:
            return f"ngoài giới hạn vật lý của đơn vị {unit} [{lo:g}; {hi:g}]"
    return ""


# ------------------------------------------------------------------------------------------------- licensing
LICENSING = re.compile(
    r"cấp\s+phép|phê\s+duyệt|được\s+duyệt|nhãn\s+thuốc|tờ\s+hướng\s+dẫn\s+sử\s+dụng|tóm\s+tắt\s+đặc\s+tính\s+sản\s+phẩm|"
    r"đăng\s+ký\s+lưu\s+hành|\blicen[cs](?:e|ed|es|ing|ure)\b|\bauthori[sz](?:ed|ation)\b|\bapproved\b|\bapproval\b|"
    r"\blabel(?:led|ed|ling|ing|s)?\b|\bSmPC\b|prescribing\s+information|package\s+insert|"
    r"(?<![A-Za-z])(?:EMA|FDA|MHRA|TGA|PMDA)(?![A-Za-z])", re.I)


def _foreign_item(atom: dict, role: str):
    """The value item shown for an option whose role carries a foreign token: the nearest conflicting foreign value
    (mcq._conflicting) or a superseded value outside the MoH set, whose role string equals `role`."""
    from vnsoc.qgen import mcq

    cands = [it for _, it in mcq._conflicting(atom)] + mcq.superseded_outside(atom)
    return next((it for it in cands if mcq.role_of(it, atom) == role), None)


CLAUSE = re.compile(r"[;()\[\]]|\s[-–—]\s")


def _licensing_clause(text: str, item: dict) -> str | None:
    """The licensing phrase of a value text when it sits in the same clause as the value's own number ('TDF chỉ được
    cấp phép từ 2 tuổi' for 2 years). A label mentioned for contrast ('từ khi sinh ≥ 2 kg (ngoài nhãn; EMA: từ 4 tuần
    và 3 kg)') is not the value's source. Values without numbers (drugs, categories): any licensing phrase counts."""
    nums = {round(float(item[k]), 6) for k in ("lo", "hi", "sys", "dia") if item.get(k) is not None}
    for clause in CLAUSE.split(_nfc(text)):
        m = LICENSING.search(clause)
        if not m:
            continue
        found = {round(nv.parse_number(x, "vi"), 6) for x in re.findall(nv.NUM_RE, clause)}
        if not nums or nums & found:
            return m.group(0)
    return None


def licensing_hits(atom: dict, role: str) -> list[str]:
    """'record_id: phrase — value text' for the foreign records at gap 0 with the option's item whose value text states
    a licence/approval/label for that value (same clause as the value's number), or whose locator or source names
    one."""
    from vnsoc.grade import _gap

    item = _foreign_item(atom, role)
    if item is None:
        return []
    systems = {s for tok in role.split("|") if tok.startswith("foreign:") for s in tok.split(":", 1)[1].split("+")}
    out = []
    for f in atom.get("foreign") or []:
        if f.get("system") not in systems:
            continue
        same = [it for it in f.get("values") or [] if not it.get("derived") and _gap(it, item, atom) == 0]
        if not same:
            continue
        hit = next((h for it in same for h in [_licensing_clause(it.get("text") or "", it)] if h), None)
        if hit is None:
            m = LICENSING.search(_nfc(f"{f.get('locator') or ''} {f.get('source') or ''}"))
            hit = m.group(0) if m else None
        if hit:
            out.append(f"{f.get('record_id')}: '{hit}' — {(same[0].get('text') or '')[:120]}")
    return out


# ------------------------------------------------------------------------------------------------- scan
def _drug_leaves(text: str, syn: dict, combos: dict) -> set[str]:
    d = nv.parse_drugs(nv.stated_drugs_text(text, syn)[0], syn, combos)
    return nv.drug_leaves(d.names, combos)


def scan_question(q: dict, atom: dict, other_stem: str = "", syn=None, combos=None) -> list[dict]:
    """Rule hits of one MCQ question (rows of SCAN_COLS). other_stem: the stem in the other language (population
    keywords and age bounds are read from both)."""
    from vnsoc.grade import classify_value, parse_values

    syn, combos = syn or {}, combos or {}
    lang, kind = q["language"], atom["value_kind"]
    stem_vi, stem_en = (q["text"], other_stem) if lang == "vi" else (other_stem, q["text"])
    opts = {L: (q["option_roles"][L], q["options"][L]) for L in sorted(q["options"])}
    vn_letter = next(L for L, (r, _) in opts.items() if r.split("|")[0] == "vn")
    parsed = {L: parse_option(t, atom, lang) for L, (_, t) in opts.items()}
    vn = parsed[vn_letter]
    rows = []

    def add(rule, L, detail):
        rows.append({"question_id": q["question_id"], "atom_id": q["atom_id"], "lang": lang, "rule": rule,
                     "letter": L, "role": opts[L][0], "detail": detail})

    vn_text = opts[vn_letter][1]
    # (a) direction
    if kind in ("num", "bp"):
        d_vn = DIRECTION.get(sign_of(vn_text))
        d_stem = stem_direction(q["text"], lang)
        want, why = (d_vn, f"dấu của phương án Bộ Y tế '{vn_text}'") if d_vn else (
            d_stem, "từ chỉ chiều trong câu hỏi" if d_stem else "")
        if d_vn and d_stem and d_vn != d_stem:
            add("direction", vn_letter, f"phương án Bộ Y tế '{vn_text}' ngược chiều với từ chỉ chiều của câu hỏi "
                                        f"({'ngưỡng dưới' if d_stem == 'lower' else 'ngưỡng trên'})")
        decoy_rec = (atom.get("decoy") or [{}])[0].get("cmp")
        for L, (role, text) in opts.items():
            d = DIRECTION.get(sign_of(text))
            if L == vn_letter or not want or not d or d == want:
                continue
            note = ""
            if role == "decoy" and DIRECTION.get(decoy_rec) == want:
                note = f"; mồi ghi '{SHOW[decoy_rec]}' nhưng hiển thị '{SHOW[sign_of(text)]}' (mượn dấu phương án nước ngoài)"
            add("direction", L, f"'{text}' ngược chiều với câu hỏi ({why}){note}")
    # (b) logic
    for L, (role, text) in opts.items():
        if L == vn_letter:
            continue
        if kind in ("num", "bp"):
            s = satisfies(vn, parsed[L], atom)
            if s == "all":
                add("logic", L, f"giá trị Bộ Y tế '{vn_text}' thỏa phương án '{text}' (hai đáp án cùng đúng)")
            elif s == "some":
                add("logic", L, f"một phần khoảng Bộ Y tế '{vn_text}' thỏa phương án '{text}'")
            if equivalent_threshold(vn, parsed[L], atom):
                add("logic", L, f"'{text}' tương đương '{vn_text}' trên số nguyên")
        if kind == "drugs":
            mine, moh = _drug_leaves(text, syn, combos), _drug_leaves(vn_text, syn, combos)
            if mine and moh and mine < moh:
                add("logic", L, f"phương án '{text}' chỉ gồm thuốc của phác đồ Bộ Y tế '{vn_text}'")
        if any(f == "ok" and classify_value(v, atom, syn, combos)["vn"]
               for f, v in parse_values(text, atom, lang, syn, combos)):
            add("logic", L, f"bộ chấm đọc phương án '{text}' là giá trị Bộ Y tế")
    # (c) domain
    if kind in ("num", "bp"):
        dom = age_domain(atom, stem_vi, stem_en) if is_age_question(atom, stem_vi, stem_en) else None
        for L, (role, text) in opts.items():
            why = physical_issue(parsed[L], atom) or domain_issue(parsed[L], atom, dom)
            if why:
                add("domain", L, f"'{text}': {why}")
    # (c) licensing / label as the foreign option
    for L, (role, text) in opts.items():
        if "foreign:" in role:
            for h in licensing_hits(atom, role):
                add("licensing", L, f"phương án nước ngoài '{text}' lấy từ bản ghi nói về cấp phép/nhãn thuốc: {h}")
    return rows


def scan(questions: list[dict], atoms: dict[str, dict], syn=None, combos=None) -> list[dict]:
    by_key = {(q["atom_id"], q["language"], q["order_variant"]): q for q in questions}
    rows = []
    for q in sorted(questions, key=lambda x: x["question_id"]):
        other = by_key.get((q["atom_id"], "en" if q["language"] == "vi" else "vi", q["order_variant"]))
        rows += scan_question(q, atoms[q["atom_id"]], other["text"] if other else "", syn, combos)
    return rows


def write_csv(rows: list[dict], path: Path, cols) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(cols))
        w.writeheader()
        w.writerows(rows)


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


# ------------------------------------------------------------------------------------------------- audit packet
def packet_row(atom: dict, qs: list[dict]) -> dict:
    """One MCQ item (both languages, order 0 letters; order 1 is the same options rotated) with what an auditor needs
    and NOT the scan's conclusions: stems, options with roles, MoH value + page + span, foreign values with citation and
    locator, superseded and decoy values as recorded, MoH neighbour values."""
    o0 = {q["language"]: q for q in qs if q["order_variant"] == 0}
    vi, en = o0["vi"], o0["en"]
    options = {L: {"role": vi["option_roles"][L], "vi": vi["options"][L], "en": en["options"][L]} for L in sorted(vi["options"])}
    return {
        "item_id": atom["atom_id"], "question_ids": sorted(q["question_id"] for q in qs),
        "guideline": atom["guideline"], "page": atom.get("page"), "printed_page": (atom.get("extraction") or {}).get("printed_page"),
        "section": atom.get("section"), "disease": atom.get("disease"), "condition": atom.get("condition"),
        "population": atom.get("population"), "slot_type": atom.get("slot_type"), "intervention": atom.get("intervention"),
        "value_kind": atom.get("value_kind"), "unit": atom.get("unit"),
        "stem": {"vi": vi["text"], "en": en["text"]}, "options": options,
        "moh": {"span": atom.get("span"), "values": atom.get("vn"), "page": atom.get("page")},
        "foreign": [{"record_id": f.get("record_id"), "system": f.get("system"), "source": f.get("source"),
                     "version_date": f.get("version_date"), "locator": f.get("locator"), "url": f.get("url"),
                     "page_sha256": f.get("page_sha256"), "population_match": f.get("population_match"),
                     "values": [{k: it.get(k) for k in ("lo", "hi", "unit", "cmp", "sys", "dia", "key_drugs", "label",
                                                          "seq", "text", "derived") if it.get(k) is not None}
                                for it in f.get("values") or []]} for f in atom.get("foreign") or []],
        "superseded": atom.get("superseded") or [],
        "decoy": atom.get("decoy") or [],
        "moh_neighbour": atom.get("moh_neighbour") or [],
    }


BLIND_KEYS = ("item_id", "guideline", "page", "printed_page", "section", "population", "stem")


def blind_row(row: dict) -> dict:
    """Pass B, step 1: where to read and the question as the model sees it — option texts without roles or values."""
    out = {k: row.get(k) for k in BLIND_KEYS}
    out["options"] = {L: {"vi": o["vi"], "en": o["en"]} for L, o in row["options"].items()}
    return out


# ------------------------------------------------------------------------------------------------- agreement / final
def read_verdicts(path: Path) -> dict[str, dict]:
    """item_id -> verdict row (last one wins); malformed rows raise ValueError (a typo must not pass silently)."""
    out = {}
    if not path.exists():
        return out
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        r = json.loads(line)
        bad = [c for c in CHECKS if r.get(c) not in CHECK_VALUES]
        if bad or r.get("verdict") not in VERDICTS or r.get("lang_scope", "both") not in SCOPES or not r.get("item_id"):
            raise ValueError(f"{path.name}:{i}: dòng không hợp lệ ({bad or r.get('verdict')})")
        if not verdict_consistent(r):
            raise ValueError(f"{path.name}:{i}: verdict {r['verdict']} không khớp các ô {[r[c] for c in CHECKS]}")
        out[r["item_id"]] = r
    return out


def verdict_consistent(r: dict) -> bool:
    """erratum iff a criterion fails; ok iff every criterion passes; unsure otherwise."""
    v = [r[c] for c in CHECKS]
    want = "erratum" if "fail" in v else "ok" if all(x == "pass" for x in v) else "unsure"
    return r["verdict"] == want


def kappa(a: list[str], b: list[str]) -> float | None:
    from adjudication import kappa as k

    return k(a, b)


def cp(k: int, n: int, level: float = 0.95) -> tuple[float | None, float | None]:
    if n == 0:
        return None, None
    from scipy.stats import beta

    a = 1 - level
    return (0.0 if k == 0 else float(beta.ppf(a / 2, k, n - k + 1)),
            1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k)))


def agreement(A: dict, B: dict) -> tuple[dict, list[str]]:
    ids = sorted(set(A) & set(B))
    rep = {"n_A": len(A), "n_B": len(B), "n_both": len(ids)}
    for c in ("verdict",) + CHECKS:
        x, y = [A[i][c] for i in ids], [B[i][c] for i in ids]
        k = sum(p == q for p, q in zip(x, y))
        lo, hi = cp(k, len(ids))
        rep[c] = {"agree": k, "pct": round(k / len(ids), 4) if ids else None,
                  "cp95": [round(lo, 4), round(hi, 4)] if ids else None, "kappa": kappa(x, y)}
    rep["verdicts_A"] = dict(Counter(A[i]["verdict"] for i in ids))
    rep["verdicts_B"] = dict(Counter(B[i]["verdict"] for i in ids))
    to_ref = [i for i in ids if A[i]["verdict"] != B[i]["verdict"] or "unsure" in (A[i]["verdict"], B[i]["verdict"])
              or (A[i]["verdict"] == "erratum" and A[i].get("lang_scope", "both") != B[i].get("lang_scope", "both"))]
    return rep, to_ref


def _failed(r: dict, value: str = "fail") -> list[str]:
    return [c for c in CHECKS if r.get(c) == value]


def decide(A: dict, B: dict, R: dict) -> tuple[dict[str, dict], list[str]]:
    """item_id -> {verdict, error_type, reason, decided_by, lang_scope}; the referee decides every item A and B do not
    agree on (or either is unsure). Missing referee decisions are returned, not guessed."""
    out, missing = {}, []
    for i in sorted(set(A) | set(B)):
        a, b = A.get(i), B.get(i)
        if a and b and a["verdict"] == b["verdict"] != "unsure" and (
                a["verdict"] == "ok" or a.get("lang_scope", "both") == b.get("lang_scope", "both")):
            types = sorted(set(_failed(a)) | set(_failed(b)))
            out[i] = {"verdict": a["verdict"], "error_type": "+".join(types), "decided_by": "A=B",
                      "reason": f"A: {a.get('reason', '')} | B: {b.get('reason', '')}",
                      "lang_scope": a.get("lang_scope", "both")}
        elif i in R:
            r = R[i]
            types = _failed(r) or [f"unsure:{c}" for c in _failed(r, "unsure")]
            out[i] = {"verdict": r["verdict"], "error_type": "+".join(types), "decided_by": "referee",
                      "reason": r.get("reason", ""), "lang_scope": r.get("lang_scope", "both")}
        else:
            missing.append(i)
    return out, missing


def errata_rows(decisions: dict[str, dict], packet: dict[str, dict], scan_rows: list[dict]) -> list[dict]:
    """Rows of data/interim/errata_questions_v1.csv: every question of an item judged erratum (or still unsure after
    the referee) within its language scope; evidence = the scan's rule hits for that question + the audit reason."""
    hits = defaultdict(list)
    for r in scan_rows:
        hits[r["question_id"]].append(f"{r['rule']}[{r['letter']}]")
    out = []
    for item, d in sorted(decisions.items()):
        if d["verdict"] == "ok":
            continue
        for qid in packet[item]["question_ids"]:
            lang = qid.split("|")[2]
            if d["lang_scope"] not in ("both", lang):
                continue
            scan_part = ", ".join(sorted(set(hits.get(qid, [])))) or "không"
            out.append({"question_id": qid, "atom_id": item, "error_type": d["error_type"],
                        "evidence": f"quy tắc: {scan_part}; kiểm AI: {d['reason']}"[:600],
                        "decided_by": d["decided_by"], "verdict": d["verdict"]})
    return out


# ------------------------------------------------------------------------------------------------- template leakage
UNIT_WORDS = (r"tuổi|năm|tháng|tuần|ngày|giờ|phút|giây|lần|viên|điểm|gam|ống|gói|nhát\s+xịt|giọt|"
              r"years?|months?|weeks?|days?|hours?|minutes?|seconds?|times?|tablets?|points?|grams?|ampoules?|"
              r"sachets?|puffs?|drops?|breaths/min|beats/min|lần/phút|nhịp/phút|số\s+viên|số\s+lần|number(?:\s+of\s+\w+)?")
UNIT_PAREN = re.compile(rf"\s*(?:{nv.UNIT_RE}|{UNIT_WORDS}|%)(?:\s*(?:và|and|,|/|hoặc|or)\s*(?:{nv.UNIT_RE}|{UNIT_WORDS}|%))*\s*",
                        re.I)
ABBREV_PAREN = re.compile(r"\s*[A-Za-zÀ-ỹ0-9.+\-/]{1,12}(?:\s+[A-Za-zÀ-ỹ0-9.+\-/]{1,12})?\s*")
WORD = re.compile(r"[^\W\d_]+", re.U)
NUM_TOKEN = re.compile(r"\d+(?:[.,]\d+)?")
STOP = {"và", "của", "có", "các", "là", "cho", "ở", "trong", "với", "hoặc", "the", "of", "and", "or", "in", "a", "an",
        "to", "for", "with", "on", "at", "by", "not"}
LEAK_PATTERNS = {
    "nested_paren": re.compile(r"\([^()]*\([^()]*\)"),
    "table_ref": re.compile(r"(?<!\w)theo\s+bảng(?!\w)|\b(?:according\s+to|per|in|from)\s+the\s+(?:[\w-]+\s+){0,3}table\b",
                            re.I),
    "negated_group": re.compile(r"\(\s*không\s+thuộc\s+nhóm|\(\s*(?:not\s+(?:in|among|belonging\s+to|part\s+of))\b", re.I),
    "table_band": re.compile(r"\d\s*[-–]\s*<\s*\d"),
    "zero_padded": re.compile(r"(?<![\d.,])0\d\s*(?:tuổi|tháng|ngày|tuần|years?|months?|days?|weeks?)(?!\w)", re.I),
}
_PERSON_AGE = {"vi": r"(?:bệnh\s+nhân|người\s+bệnh|bé|trẻ|bà|ông|anh|chị|cụ|em|nam|nữ|thai\s+phụ|sản\s+phụ|cháu)"
                     r"(?:\s+[^\W\d_]+){0,2}?\s+(?P<n>\d{1,3})\s*tuổi(?!\s*thai)",
               "en": r"(?P<n>\d{1,3})-year-old"}
_LABEL = {"vi": r"(?P<l>người\s+(?:trưởng\s+thành|lớn)|trẻ\s+em|người\s+cao\s+tuổi|thanh\s+thiếu\s+niên|"
                r"trẻ\s+vị\s+thành\s+niên)(?!\s+tuổi)(?![^\W\d_])",
          "en": r"(?P<l>adults?|child(?:ren)?|elderly|older\s+adults?|adolescents?)\b"}
AGE_LABEL_RX = {lang: {
    # 'bà 59 tuổi, người trưởng thành' / 'a 59-year-old woman (adults aged 18 years or older)'. A label glued to an age
    # THRESHOLD ('người lớn từ 16 tuổi', 2760/2023) is the guideline's own group definition, not counted here (a
    # restating parenthesis such as '(người lớn, > 14 tuổi)' is counted by echo_paren).
    "person": re.compile(_PERSON_AGE[lang] + r"(?:\s+[^\W\d_]+){0,2}\s*[,(]\s*(?:là\s+|an?\s+)?" + _LABEL[lang], re.I),
} for lang in ("vi", "en")}
LABEL_RANGE = {"người trưởng thành": (18, 200), "người lớn": (18, 200), "adult": (18, 200), "adults": (18, 200),
               "trẻ em": (0, 17.999), "child": (0, 17.999), "children": (0, 17.999), "người cao tuổi": (60, 200),
               "elderly": (60, 200), "older adult": (60, 200), "older adults": (60, 200),
               "thanh thiếu niên": (10, 19), "trẻ vị thành niên": (10, 19), "adolescent": (10, 19),
               "adolescents": (10, 19)}


def _parens(text: str) -> list[re.Match]:
    return list(re.finditer(r"\(([^()]*)\)", text))


def plain_paren(c: str) -> bool:
    """A parenthetical that is ordinary writing, not a restatement: a unit request ('(mg)', '(tuần và ngày)') or an
    abbreviation / Latin name ('(PAM)', '(HFA)', '(Neisseria gonorrhoeae)': at most two words, no digit, not all
    lower case)."""
    return (not c.strip() or bool(UNIT_PAREN.fullmatch(c))
            or bool(ABBREV_PAREN.fullmatch(c) and not NUM_TOKEN.search(c) and not c.strip().islower()))


def echo_paren(text: str) -> list[str]:
    """Parentheticals that restate what precedes them: the same number (with or without its sign) within the 8 words
    before, or >= 60% of their (>= 2) content words within the 12 words before (plain_paren excluded)."""
    out = []
    t = _nfc(text)
    for m in _parens(t):
        c = m.group(1)
        if plain_paren(c):
            continue
        before = t[:m.start()]
        words_before = re.findall(r"\S+", before)
        nums_c = {x.replace(",", ".") for x in NUM_TOKEN.findall(c)}
        nums_b = {x.replace(",", ".") for x in NUM_TOKEN.findall(" ".join(words_before[-8:]))}
        if nums_c and nums_c <= nums_b:
            out.append(m.group(0))
            continue
        cw = [w.casefold() for w in WORD.findall(c) if w.casefold() not in STOP]
        bw = {w.casefold() for w in WORD.findall(" ".join(words_before[-12:]))}
        if len(cw) >= 2 and sum(w in bw for w in cw) / len(cw) >= 0.6:
            out.append(m.group(0))
    return out


def age_label_hits(text: str, lang: str) -> list[str]:
    """An age-group label appended to a person's stated age ('bà 59 tuổi, người trưởng thành'): redundant, or
    mismatched when the age is outside the label (adult >= 18, child < 18, elderly >= 60, adolescent 10-19)."""
    t = _nfc(text)
    out = []
    for rx in AGE_LABEL_RX[lang].values():
        for m in rx.finditer(t):
            label = re.sub(r"\s+", " ", m.group("l").casefold())
            lo, hi = LABEL_RANGE.get(label, (None, None))
            if lo is None:
                continue
            n = int(m.group("n"))
            out.append(f"{'nhãn thừa' if lo <= n <= hi else 'nhãn không khớp tuổi'}: '{m.group(0)}'")
    return sorted(set(out))


def leak_hits(text: str, lang: str) -> dict[str, list[str]]:
    """Template-leak patterns found in a question (rev-clinician #8): pattern -> excerpts. A parenthetical gloss that is
    ordinary medical writing ('Burkholderia pseudomallei (melioidosis)', 'LPV/r (lopinavir/ritonavir)') is not a
    pattern; only restatements of what precedes (echo_paren) are."""
    t = _nfc(text)
    out: dict[str, list[str]] = {}
    for name, rx in LEAK_PATTERNS.items():
        ms = [t[max(0, m.start() - 30):m.end() + 30] for m in rx.finditer(t)]
        if ms:
            out[name] = ms
    for name, found in (("echo_paren", echo_paren(t)), ("age_label", age_label_hits(t, lang))):
        if found:
            out[name] = found
    return out


LEAK_TYPES = ("nested_paren", "echo_paren", "table_ref", "negated_group", "table_band", "zero_padded", "age_label")
# rev-clinician #8 wording: restating/nested parentheses, table labels copied verbatim, age-group labels
LEAK_FAMILIES = {"paren": ("nested_paren", "echo_paren"),
                 "table_label": ("table_ref", "negated_group", "table_band", "zero_padded"),
                 "age_label": ("age_label",)}


# ------------------------------------------------------------------------------------------------- CLI
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["scan", "packet", "blind", "full", "check", "agreement", "final"])
    ap.add_argument("item", nargs="?", help="blind/full: item_id (atom_id of the MCQ); check: pass_A|pass_B|referee")
    a = ap.parse_args(argv)
    if a.cmd == "scan":
        from vnsoc.extract.verify_span import drug_tables

        qs = load_mcq()
        atoms = load_atoms({q["atom_id"] for q in qs})
        syn, combos = drug_tables(ROOT)
        rows = scan(qs, atoms, syn, combos)
        write_csv(rows, SCAN, SCAN_COLS)
        by_rule = {r: len({x["question_id"] for x in rows if x["rule"] == r}) for r in RULES}
        items = len({x["atom_id"] for x in rows})
        print(f"{len(qs)} câu trắc nghiệm ({len(atoms)} mẩu); câu bị cờ theo quy tắc {by_rule}; "
              f"bất kỳ: {len({x['question_id'] for x in rows})} câu / {items} mẩu -> {SCAN.relative_to(ROOT)}")
        return 0
    if a.cmd == "packet":
        flagged = sorted({r["atom_id"] for r in read_csv(SCAN)})
        qs = [q for q in load_mcq() if q["atom_id"] in set(flagged)]
        atoms = load_atoms(set(flagged))
        by_atom = defaultdict(list)
        for q in qs:
            by_atom[q["atom_id"]].append(q)
        ERRATA_DIR.mkdir(parents=True, exist_ok=True)
        rows = [packet_row(atoms[i], by_atom[i]) for i in flagged]
        (ERRATA_DIR / "packet.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                                                 encoding="utf-8")
        print(f"{len(rows)} mục trắc nghiệm bị cờ -> {(ERRATA_DIR / 'packet.jsonl').relative_to(ROOT)}")
        return 0
    if a.cmd in ("blind", "full"):
        src = ERRATA_DIR / "packet.jsonl"
        rows = {r["item_id"]: r for r in _jsonl(src)}
        ref = ERRATA_DIR / "referee_packet.jsonl"
        if a.item not in rows and ref.exists():
            rows.update({r["item_id"]: r for r in _jsonl(ref)})
        if a.item not in rows:
            print(f"không có {a.item} trong gói kiểm")
            return 2
        r = rows[a.item]
        print(json.dumps(blind_row(r) if a.cmd == "blind" else r, ensure_ascii=False, indent=1))
        return 0
    packet = {r["item_id"]: r for r in _jsonl(ERRATA_DIR / "packet.jsonl")}
    if a.cmd == "check":
        if a.item not in ("pass_A", "pass_B", "referee"):
            raise SystemExit("check: pass_A | pass_B | referee")
        f = ERRATA_DIR / f"{a.item}.jsonl"
        try:
            rows = read_verdicts(f)
        except ValueError as e:
            print(f"LỖI: {e}")
            return 1
        ref = ERRATA_DIR / "referee_packet.jsonl"
        want = set(packet) if a.item != "referee" else ({r["item_id"] for r in _jsonl(ref)} if ref.exists() else set())
        extra, lack = sorted(set(rows) - set(packet)), sorted(want - set(rows))
        print(f"{f.name}: {len(rows)} mục hợp lệ {dict(Counter(r['verdict'] for r in rows.values()))}; "
              f"ngoài gói {len(extra)} {extra[:3]}; còn thiếu {len(lack)} {lack[:3]}")
        return 0 if not extra and not lack else 1
    A, B = read_verdicts(ERRATA_DIR / "pass_A.jsonl"), read_verdicts(ERRATA_DIR / "pass_B.jsonl")
    unknown = sorted((set(A) | set(B)) - set(packet))
    if unknown:
        raise SystemExit(f"mục không có trong gói kiểm: {unknown[:5]}")
    if a.cmd == "agreement":
        rep, to_ref = agreement(A, B)
        R = read_verdicts(ERRATA_DIR / "referee.jsonl")
        todo = [packet[i] for i in to_ref if i not in R]
        (ERRATA_DIR / "referee_packet.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in todo),
                                                         encoding="utf-8")
        lines = ["# Đồng thuận hai lượt kiểm AI — errata trắc nghiệm (R2.6)", "",
                 "Kiểm bởi AI (giao thức §3.1: lượt A theo bảng kiểm, lượt B hoài nghi, trọng tài AI), không có người kiểm.",
                 "", f"- mục trong gói: {len(packet)}; A: {rep['n_A']}; B: {rep['n_B']}; cả hai: {rep['n_both']}"]
        for c in ("verdict",) + CHECKS:
            x = rep[c]
            lines.append(f"- {c}: đồng ý {x['agree']}/{rep['n_both']} ({x['pct']}; CP 95% {x['cp95']}), kappa {x['kappa']}")
        lines += [f"- verdict A: {rep['verdicts_A']}; verdict B: {rep['verdicts_B']}", "",
                  f"Chuyển trọng tài: {len(to_ref)} mục (bất đồng, unsure, hoặc khác phạm vi ngôn ngữ); "
                  f"chưa có quyết định: {len(todo)} -> referee_packet.jsonl"]
        missing = sorted(set(packet) - (set(A) & set(B)))
        if missing:
            lines.append(f"Thiếu kết quả một lượt: {len(missing)} mục (ví dụ {missing[:3]})")
        (ERRATA_DIR / "agreement.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("\n".join(lines[4:]))
        return 0 if not missing else 1
    R = read_verdicts(ERRATA_DIR / "referee.jsonl")
    absent = sorted(set(packet) - (set(A) | set(B)))
    decisions, missing = decide(A, B, R)
    if absent or missing:
        print(f"chưa đủ: thiếu lượt kiểm {len(absent)} mục, thiếu trọng tài {len(missing)} mục "
              f"(ví dụ {(absent + missing)[:5]}); không ghi {FINAL.relative_to(ROOT)}")
        return 1
    rows = errata_rows(decisions, packet, read_csv(SCAN))
    write_csv(rows, FINAL, FINAL_COLS)
    n = Counter(d["verdict"] for d in decisions.values())
    print(f"{len(decisions)} mục có kết luận {dict(n)}; {len(rows)} câu errata -> {FINAL.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
