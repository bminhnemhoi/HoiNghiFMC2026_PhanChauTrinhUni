"""Superseded MoH values, step 1 (T3.3, code only): locate each current atom's passage in the direct predecessor
guideline and decide by code whether the value is unchanged; only the rest goes to an agent.

For an atom of a current guideline whose supersession chain (results/tables/supersession.csv, column `supersedes`)
has a predecessor PDF in data/raw, the atom's verbatim span is searched in that predecessor:
  1. candidate pages = the old pages sharing the most word trigrams with the span (fast pre-filter);
  2. best fuzzy alignment of the span on those pages (rapidfuzz partial_ratio_alignment, text normalised as in
     vnsoc.extract.verify_span);
  3. the aligned old passage is checked with the project's own value reader (verify_span.missing_vn_values on a copy
     of the atom whose span is the old passage): every MoH value present -> the predecessor states the same value.
Status per atom (anchor drugs = INNs named in the atom's intervention/condition, read with vnsoc.normalize_vi):
  unchanged      all current MoH values present in the old passage, and either score >= SAME or (score >= NEAR and
                 every anchor drug is named in the passage), or — on any of the TOP_PAGES candidate pages — an
                 alignment with score >= NEAR_SAME whose passage contains every current value (threshold set on the
                 first AI-reviewed batch: 0 of 3 changed values lost; its error rate is re-measured on every reviewed
                 atom) — no drift, nothing to attach
  changed        score >= NEAR otherwise (values or wording differ)          -> agent extracts the old value (verbatim)
  absent         score < NEAR and the recommendation is not in the old text: an anchor drug named on no old page, or
                 (no anchor drug) fewer than MIN_GRAMS word trigrams shared with any old page — new in this version
  not_found      score < NEAR otherwise (restructured)                       -> agent searches the old text
  no_predecessor the chain has no predecessor PDF
The old passage (≤ 400 characters of official MoH text) and its page are kept for the agent; nothing is attached to
the atom here.

  $PY -m vnsoc.match.superseded            # -> data/interim/superseded_candidates.jsonl + summary
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter

from vnsoc.paths import paths

SAME, NEAR = 90.0, 60.0
NEAR_SAME = 80.0   # values read back from a passage this similar on one of the top pages -> unchanged
MIN_GRAMS = 3
TOP_PAGES = 3
PASSAGE_MAX = 400


def chains(root=None) -> dict[str, list[str]]:
    """current doc_key -> predecessors, nearest first (transitively through `supersedes`)."""
    f = paths(root).root / "results" / "tables" / "supersession.csv"
    rows = {r["doc_key"]: r for r in csv.DictReader(f.open(encoding="utf-8"))}

    def walk(k, seen):
        out = []
        for s in [x.strip() for x in re.split(r"[;,]", rows.get(k, {}).get("supersedes") or "") if x.strip()]:
            if s not in seen:
                seen.add(s)
                out += [s] + walk(s, seen)
        return out

    return {k: walk(k, set()) for k, r in rows.items() if r.get("in_corpus") == "True"}


def amendments(root=None) -> dict[str, list[str]]:
    """predecessor doc_key -> documents that partially amended it and were superseded with it (not in the corpus), e.g.
    1314/2020 -> [2760/2021] (2760/2021 replaced pp. 43–53 of 1314/2020, the drug-resistant TB treatment section, before
    162/2024 replaced 1314/2020). For the amended content the amendment is the version in force before the current
    document (D36)."""
    f = paths(root).root / "results" / "tables" / "supersession.csv"
    rows = {r["doc_key"]: r for r in csv.DictReader(f.open(encoding="utf-8"))}
    out = {}
    for k, r in rows.items():
        amd = [x.strip() for x in re.split(r"[;,]", r.get("partially_amended_by") or "") if x.strip()]
        amd = [x for x in amd if rows.get(x, {}).get("in_corpus") != "True"]
        if amd:
            out[k] = amd
    return out


def pick_predecessor(base: tuple[str, float], alts: list[tuple[str, float]], near: float = None) -> str:
    """The predecessor document for one atom (D36): an amendment wins only when the atom's span aligns with it at
    >= NEAR and better than with the amended document; otherwise the amended (nearest) predecessor."""
    near = NEAR if near is None else near
    best = base
    for doc, score in alts:
        if score >= near and score > best[1]:
            best = (doc, score)
    return best[0]


def trigrams(text: str) -> set[tuple[str, ...]]:
    w = text.lower().split()
    return {tuple(w[i:i + 3]) for i in range(max(0, len(w) - 2))}


def locate(span: str, pages: tuple[str, ...], grams: list[set]) -> tuple[float, int, str, int]:
    """(score 0–100, 1-based page, aligned old passage, most trigrams shared with one page) of the best alignment."""
    from rapidfuzz import fuzz

    from vnsoc.extract.verify_span import norm

    s = norm(span)
    if not s:
        return 0.0, 0, "", 0
    g = trigrams(s)
    shared = [len(g & grams[i]) for i in range(len(pages))]
    order = sorted(range(len(pages)), key=lambda i: -shared[i])[:TOP_PAGES]
    best = (0.0, 0, "")
    for i in order:
        t = pages[i]
        if not t:
            continue
        al = fuzz.partial_ratio_alignment(s, t)
        if al.score > best[0]:
            best = (float(al.score), i + 1, t[al.dest_start:al.dest_end])
    return (*best, max(shared, default=0))


def anchors(atom: dict, synonyms: dict, combos: dict) -> frozenset[str]:
    """INNs named in the atom's intervention and condition (empty for non-drug recommendations)."""
    from vnsoc.normalize_vi import parse_drugs

    text = f"{atom.get('intervention') or ''} {atom.get('condition') or ''}"
    return frozenset(n for n in parse_drugs(text, synonyms, combos).names if "|" not in n)


_LETTER = r"[^\W\d_]"
_UNIT = r"(?:ml|mg|mcg|µg|g|kg|l|%|mmHg|mmol|giờ|ngày|tuần|tháng)"
_OCR = [(re.compile(rf"(?<!{_LETTER})[Il|](?=\d)"), "1"),                  # I0 ml -> 10 ml
        (re.compile(r"(?<=\d)[Il|](?=\d)"), "1"),
        (re.compile(rf"(?<=\d)[Oo](?=\d|\s?{_UNIT}\b)"), "0"),             # 1O ml -> 10 ml
        (re.compile(rf"(?<!{_LETTER})[Oo](?=[.,]\d)"), "0"),               # O,5 -> 0,5
        (re.compile(rf"(?<!{_LETTER})S(?=\s?(?:ml|mg|mcg|g|kg)\b)"), "5"),   # Sml -> 5ml
        (re.compile(rf"(?<!{_LETTER})[Il](?=\s?(?:ml|mg|mcg|g|kg)\b)"), "1")]   # Img -> 1mg


def ocr_fix(text: str) -> str:
    """Undo typical OCR digit confusions in numeric contexts (I/l/| for 1, O for 0, S for 5). Used ONLY to classify
    an old passage on an OCR page as unchanged; verification always uses the text as stored."""
    for pat, rep in _OCR:
        text = pat.sub(rep, text)
    return text


def classify(atom: dict, score: float, passage: str, shared: int, old_drugs: frozenset[str],
             synonyms=None, combos=None, ocr: bool = False) -> str:
    """old_drugs = INNs named anywhere in the old guideline; ocr = the old page is OCR text (digit confusions are
    undone before the values are read)."""
    if ocr:
        passage = ocr_fix(passage)
    from vnsoc.extract.verify_span import missing_vn_values
    from vnsoc.normalize_vi import parse_drugs

    anc = anchors(atom, synonyms or {}, combos or {})
    if score < NEAR:
        if anc:
            return "absent" if not (anc & old_drugs) else "not_found"
        return "absent" if shared < MIN_GRAMS else "not_found"
    probe = dict(atom, span=passage, extraction={})
    if not missing_vn_values(probe, synonyms=synonyms, combos=combos):
        if score >= SAME or (anc and anc <= parse_drugs(passage, synonyms or {}, combos).names):
            return "unchanged"
    return "changed"


def values_nearby(atom: dict, pages: tuple[str, ...], grams: list[set], ocr: frozenset[int],
                  synonyms=None, combos=None) -> tuple[int, str] | None:
    """(page, passage) of the first top candidate page whose best alignment (score >= NEAR_SAME) contains every
    current MoH value (OCR digit confusions undone on OCR pages), or None."""
    from rapidfuzz import fuzz

    from vnsoc.extract.verify_span import missing_vn_values, norm

    s = norm(atom.get("span") or "")
    if not s:
        return None
    g = trigrams(s)
    for i in sorted(range(len(pages)), key=lambda i: -len(g & grams[i]))[:TOP_PAGES]:
        t = ocr_fix(pages[i]) if (i + 1) in ocr else pages[i]
        if not t:
            continue
        al = fuzz.partial_ratio_alignment(s, t)
        if al.score >= NEAR_SAME:
            passage = t[al.dest_start:al.dest_end]
            if not missing_vn_values(dict(atom, span=passage, extraction={}), synonyms=synonyms, combos=combos):
                return i + 1, passage
    return None


def run(atoms: list[dict], root=None) -> list[dict]:
    from vnsoc.extract.verify_span import drug_tables, ocr_pages, page_texts, pdf_path

    P = paths(root)
    syn, combos = drug_tables(root)
    ch, amd = chains(root), amendments(root)
    cache: dict[str, tuple] = {}

    def load(k):
        if k not in cache:
            from vnsoc.normalize_vi import parse_drugs

            pages = page_texts(pdf_path(k, root))
            names = frozenset(n for t in pages for n in parse_drugs(t, syn, combos).names if "|" not in n)
            cache[k] = (pages, [trigrams(t) for t in pages], names, ocr_pages(pdf_path(k, root)))
        return cache[k]

    def has_pdf(k):
        return (P.root / "data" / "raw" / f"{k.replace('/', '_')}.pdf").exists()

    out = []
    for a in atoms:
        preds = [k for k in ch.get(a["guideline"], []) if has_pdf(k)]
        if not preds:
            out.append({"atom_id": a["atom_id"], "guideline": a["guideline"], "old_doc": None, "status": "no_predecessor"})
            continue
        found = {preds[0]: locate(a.get("span") or "", *load(preds[0])[:2])}
        for k in (x for x in amd.get(preds[0], []) if has_pdf(x)):
            found[k] = locate(a.get("span") or "", *load(k)[:2])
        old = pick_predecessor((preds[0], found[preds[0]][0]), [(k, v[0]) for k, v in found.items() if k != preds[0]])
        pages, grams, old_drugs, ocr = load(old)
        score, page, passage, shared = found[old]
        status = classify(a, score, passage, shared, old_drugs, syn, combos, ocr=page in ocr)
        rule = "strict"
        if status in ("changed", "not_found"):
            hit = values_nearby(a, pages, grams, ocr, syn, combos)
            if hit:
                status, rule, (page, passage) = "unchanged", "values_nearby", hit
        out.append({"atom_id": a["atom_id"], "guideline": a["guideline"], "old_doc": old, "old_page": page,
                    "score": round(score, 1), "shared_trigrams": shared, "ocr": page in ocr,
                    "status": status, "rule": rule, "old_passage": passage[:PASSAGE_MAX]})
    return out


def main(argv=None) -> int:
    from vnsoc.extract.atoms_merge import load_parts

    P = paths()
    atoms = load_parts(P.root / "data" / "interim" / "atoms_parts")
    rows = run(atoms)
    out = P.root / "data" / "interim" / "superseded_candidates.jsonl"
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    by = Counter((r["guideline"], r["status"]) for r in rows)
    for g in sorted({r["guideline"] for r in rows}):
        c = {s: by[(g, s)] for s in ("unchanged", "changed", "absent", "not_found", "no_predecessor") if by[(g, s)]}
        print(f"  {g:10s} {c}")
    tot = Counter(r["status"] for r in rows)
    print(f"{len(rows)} mẩu: {dict(tot)} -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
