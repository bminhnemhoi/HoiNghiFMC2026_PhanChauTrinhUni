"""Agent review of counterparts (T3.3, step 2) and code-checked attachment (step 3).

Step 2 — batches for the matching agents (files under logs/wf/review/, not committed):
  foreign    pairs from data/interim/match_candidates.jsonl, one table per disease group and batch; the agent writes
             data/interim/match_parts/<batch>.jsonl rows {atom_id, record_id, decision: match|partial|no, note}
  superseded atoms with status "changed" (or a chosen sample of "not_found") in data/interim/superseded_candidates.jsonl;
             the agent writes data/interim/superseded_parts/<batch>.jsonl rows {atom_id, old_doc, decision:
             same|different|absent, old_page, old_span, values: [ValueItem...], note}
Step 3 — attach (never trusting the agent): a foreign pair is attached only if the record exists in the store and is
compatible with the atom (vnsoc.match.candidates.compatible); a superseded value only if decision == "different", the
old span is verbatim on the stated page of the predecessor PDF, and every value is read back from that span by the
project's value reader. "same" and "absent" attach nothing (drift = an older MoH value outside the current set, as
registered). tolerance and conflict_status are then recomputed by vnsoc.match.decoys.finalize.

  $PY -m vnsoc.match.review batches foreign --pairs 200 --tag r1 --docs 2760/2023,1857/2022
  $PY -m vnsoc.match.review batches superseded --status changed --size 60
  $PY -m vnsoc.match.review attach          # -> data/interim/atoms_matched_parts.jsonl + rejects + summary
  $PY -m vnsoc.match.review check <file>    # agent self-check of a superseded_parts or match_parts file
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from vnsoc.paths import paths

NOT_FOUND_SEED, NOT_FOUND_SAMPLE = 20261001, 150   # prereg §3.1 item 3: sample of not_found atoms, drawn once
                                                  # extraction is complete (atoms sorted by atom_id)
FOREIGN_FIELDS = ("system", "source", "version_date", "url", "locator", "fetched_at", "page_sha256", "values",
                  "first_version_date", "record_id")


def _jsonl(f: Path) -> list[dict]:
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()] if f.exists() else []


def _vals(items) -> str:
    return "; ".join(str(it.get("text") or {k: v for k, v in it.items() if v is not None}) for it in items or [])


def _pop(a: dict) -> str:
    return "; ".join(f"{k}: {v}" for k, v in (a.get("population") or {}).items())


def foreign_batches(cands: list[dict], atoms: dict, records: dict, size: int, docs: set | None = None,
                    done: set | None = None, tag: str = "", max_pairs: int = 0) -> dict[str, str]:
    """{batch label: markdown} — one block per atom (MoH side once, then its candidate records), `size` atoms per
    batch (or, with max_pairs, as many whole atoms as fit in max_pairs pairs), batches per disease group; `docs`
    restricts to atoms of those guidelines (documents whose audit is done); pairs in `done` ((atom_id, record_id)
    already reviewed) are left out, and `tag` names the round in the labels so a later round never overwrites an
    earlier batch's output file."""
    by_group: dict[str, list] = defaultdict(list)
    for c in cands:
        if c["atom_id"] in atoms and (not docs or atoms[c["atom_id"]]["guideline"] in docs):
            todo = [x for x in c["candidates"] if (c["atom_id"], x["record_id"]) not in (done or set())]
            if todo:
                by_group[c["group"]].append(dict(c, candidates=todo))
    out = {}
    for g, rows in sorted(by_group.items()):
        rows.sort(key=lambda c: (atoms[c["atom_id"]]["guideline"], c["atom_id"]))
        chunks, cur, n = [], [], 0
        for c in rows:
            if cur and (len(cur) >= size if not max_pairs else n + len(c["candidates"]) > max_pairs):
                chunks.append(cur)
                cur, n = [], 0
            cur.append(c)
            n += len(c["candidates"])
        chunks += [cur] if cur else []
        for k, chunk in enumerate(chunks):
            lines = []
            for c in chunk:
                a = atoms[c["atom_id"]]
                lines.append(f"### {a['atom_id']} ({a['guideline']} tr.{a['page']})")
                lines.append(f"MoH: {a['slot_type']}/{a['value_kind']} · {a.get('intervention', '')} · {a.get('condition', '')}"
                             f" · quần thể: {_pop(a) or '—'} · giá trị: {_vals(a['vn'])}")
                for x in c["candidates"]:
                    r = records[x["record_id"]]
                    lines.append(f"- {x['record_id']}: {r['topic']} · {_vals(r['values'])} · {r['source']}"
                                 f" ({r['version_date']}; {r.get('population_match', 'full')})"
                                 + (" · [do agent xét cặp đề xuất]" if x.get("suggested") else ""))
                lines.append("")
            out[f"foreign__{tag + '_' if tag else ''}{g}__{k + 1:02d}"] = "\n".join(lines)
    return out


ATOM_ID_RE = re.compile(r"\bA-[0-9A-Za-z_]+-(?:p\d{3}-)?\d{3}(?!\d)")


def targeted_pairs(records: dict, atoms: dict) -> list[dict]:
    """(atom, record) pairs named by a targeted collection (T2.6b, D37): the collector wrote the record for the
    question of these atoms and listed their atom_ids in `note`. The candidate scorer can still rank such a record low
    (other wording), so the pair is batched for review like an agent suggestion — reviewed blind to why it is there,
    and attach applies the same code checks. Unknown atoms are ignored."""
    out = []
    for rid, r in sorted(records.items()):
        for aid in dict.fromkeys(ATOM_ID_RE.findall(r.get("note") or "")):
            if aid in atoms:
                out.append({"atom_id": aid, "record_id": rid})
    return out


def with_suggestions(cands: list[dict], suggest_dir: Path, atoms: dict, groups: dict | None = None,
                     extra: list[dict] | None = None) -> list[dict]:
    """Candidate rows plus the pairs that matching agents proposed because code missed them
    (data/interim/match_suggest/*.jsonl rows {atom_id, record_id, why}) and the `extra` pairs (targeted_pairs): such
    a pair is reviewed like any other (it carries `suggested` or `targeted`), and attach applies the same code checks.
    Unknown atoms are ignored."""
    by = {c["atom_id"]: dict(c, candidates=list(c["candidates"])) for c in cands}
    rows = [(r, "suggested") for f in (sorted(suggest_dir.glob("*.jsonl")) if suggest_dir.exists() else [])
            for r in _jsonl(f)] + [(r, "targeted") for r in extra or []]
    for r, why in rows:
        aid, rid = r.get("atom_id"), r.get("record_id")
        if aid not in atoms or not rid:
            continue
        row = by.setdefault(aid, {"atom_id": aid, "group": (groups or {}).get(atoms[aid]["guideline"], "suggested"),
                                  "candidates": []})
        if all(x["record_id"] != rid for x in row["candidates"]):
            row["candidates"].append({"record_id": rid, why: True})
    return list(by.values())


def batched_pairs(review_dir: Path) -> set[tuple[str, str]]:
    """(atom_id, record_id) of every pair already written into a foreign batch file (logs/wf/review/foreign__*.md):
    a later round never batches them again, even while their batch is still being reviewed."""
    out = set()
    for f in sorted(review_dir.glob("foreign__*.md")):
        atom = None
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.startswith("### "):
                atom = line[4:].split(" ", 1)[0]
            elif line.startswith("- ") and atom:
                out.add((atom, line[2:].split(":", 1)[0].strip()))
    return out


def invalidate(atom_ids: set[str], reason: str, parts_dir: Path, archive: Path, stamp: str) -> int:
    """Move every foreign-pair decision of these atoms out of the batch output files into `archive` (with the reason and
    a timestamp): used when a repair changed an atom's population or question after its pairs were reviewed, so the
    decisions no longer apply. The pairs then count as not reviewed and the next batch round re-asks them."""
    moved = []
    for f in sorted(parts_dir.glob("*.jsonl")):
        rows = _jsonl(f)
        keep = [r for r in rows if r.get("atom_id") not in atom_ids]
        if len(keep) != len(rows):
            moved += [dict(r, invalidated_from=f.name, invalidated_reason=reason, invalidated_at=stamp)
                      for r in rows if r.get("atom_id") in atom_ids]
            f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep), encoding="utf-8")
    if moved:
        archive.parent.mkdir(parents=True, exist_ok=True)
        with archive.open("a", encoding="utf-8") as fh:
            fh.write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in moved))
    return len(moved)


def batched_superseded(review_dir: Path) -> set[tuple[str, str]]:
    """(atom_id, old_doc) of every row already written into a superseded batch file (logs/wf/review/superseded__*.jsonl)."""
    return {(r["atom_id"], r.get("old_doc")) for f in sorted(review_dir.glob("superseded__*.jsonl")) for r in _jsonl(f)}


def superseded_batches(rows: list[dict], atoms: dict, size: int, tag: str = "") -> dict[str, str]:
    rows = sorted(rows, key=lambda r: (r["guideline"], r["atom_id"]))
    out = {}
    for k in range(0, len(rows), size):
        lines = []
        for r in rows[k:k + size]:
            a = atoms[r["atom_id"]]
            lines.append(json.dumps({
                "atom_id": a["atom_id"], "guideline": a["guideline"], "page": a["page"], "section": a["section"],
                "slot": f"{a['slot_type']}/{a['value_kind']}", "unit": a.get("unit"), "intervention": a.get("intervention"),
                "condition": a.get("condition"), "population": a.get("population"), "vn": a["vn"], "span": a["span"],
                "old_doc": r["old_doc"], "old_page_guess": r.get("old_page"), "old_passage_guess": r.get("old_passage"),
                "code_status": r["status"]}, ensure_ascii=False))
        g = rows[k]["guideline"].replace("/", "_")
        out[f"superseded__{tag + '_' if tag else ''}{g}__{k // size + 1:03d}"] = "\n".join(lines) + "\n"
    return out


def check_superseded(atom: dict, row: dict, root=None, synonyms=None, combos=None) -> list[str]:
    """Problems with an agent's 'different' superseded value (empty = attachable)."""
    from vnsoc.extract.verify_span import missing_vn_values, pdf_path, span_on_page
    from vnsoc.schemas import SupersededValue

    probs = []
    try:
        SupersededValue.model_validate({"guideline": row.get("old_doc"), "page": row.get("old_page"),
                                        "values": row.get("values") or []})
    except Exception as e:  # noqa: BLE001
        return [f"schema: {str(e)[:160]}"]
    if not row.get("values"):
        return ["không có giá trị cũ"]
    pdf = pdf_path(row["old_doc"], root)
    if not pdf.exists():
        return [f"thiếu PDF {pdf.name}"]
    if not span_on_page(pdf, int(row["old_page"]), row.get("old_span") or ""):
        probs.append(f"old_span không có nguyên văn ở trang {row['old_page']} của {row['old_doc']}")
    probe = dict(atom, span=row.get("old_span") or "", vn=row["values"], extraction={})
    if missing_vn_values(probe, synonyms=synonyms, combos=combos):
        probs.append("không đọc lại được giá trị cũ từ old_span")
    return probs


def attach(atoms: list[dict], records: dict, pairs: list[dict], sup: list[dict], root=None,
           expected_old: dict | None = None, vetoes: dict | None = None) -> tuple[list, list, Counter]:
    """(atoms with counterparts attached and finalized, rejected rows, counts). With `expected_old` ({atom_id: the
    predecessor the code now assigns}), a superseded review made against another document is stale and not used (D36).
    `vetoes` ({(atom_id, record_id): reason}, load_vetoes) are pairs the AI context check found not to answer the same
    question (or an equivalent threshold, rubric 4b/4c): never attached, whatever the pair decision (D51)."""
    from vnsoc.extract.verify_span import drug_tables
    from vnsoc.match.candidates import compatible
    from vnsoc.match.decoys import finalize

    syn, combos = drug_tables(root)
    by_id = {a["atom_id"]: dict(a) for a in atoms}
    rejects, n = [], Counter()
    for p in pairs:
        a, r = by_id.get(p.get("atom_id")), records.get(p.get("record_id"))
        if p.get("decision") not in ("match", "partial"):
            n["foreign_no"] += 1
            continue
        if vetoes and (p.get("atom_id"), p.get("record_id")) in vetoes:
            n["foreign_vetoed"] += 1
            continue
        if a is None or r is None or not compatible(a, r):
            rejects.append({**p, "problem": "không có mẩu/bản ghi hoặc không tương thích kiểu/đơn vị"})
            continue
        if any(f.get("record_id") == r["record_id"] for f in a.get("foreign") or []):
            continue
        if any(_same_value_record(f, r) for f in a.get("foreign") or []):   # e.g. a pilot import of the same cell
            n["foreign_duplicate"] += 1
            continue
        a.setdefault("foreign", [])
        partial = p["decision"] == "partial" or r.get("population_match") == "partial"
        rec = {k: r.get(k) for k in FOREIGN_FIELDS if r.get(k) is not None}
        if a.get("value_kind") == "num":               # a derived item that does not convert stays in the store only
            from vnsoc.match.candidates import convertible

            rec["values"] = [it for it in rec["values"] if not it.get("derived") or convertible(it, a)]
        a["foreign"] = list(a["foreign"]) + [dict(rec, verified_by="auto", population_match="partial" if partial else "full")]
        n["foreign_attached"] += 1
    for s in sup:
        a = by_id.get(s.get("atom_id"))
        d = s.get("decision")
        if a is None:
            rejects.append({**s, "problem": "không có mẩu"})
            continue
        if expected_old is not None and expected_old.get(a["atom_id"]) != s.get("old_doc"):
            n["superseded_stale"] += 1
            continue
        n[f"superseded_{d}"] += 1
        if d != "different":
            continue
        if s.get("ocr_unreadable"):                     # seen on the page image, unreadable in the OCR text: counted only
            n["superseded_ocr_unverified"] += 1
            continue
        probs = check_superseded(a, s, root, syn, combos)
        if not probs and not drifted(a, s["values"]):   # same definition as conflict_status (grade._gap)
            probs.append("giá trị cũ nằm trong tập giá trị hiện hành (không phải lệch phiên bản)")
        if probs:
            rejects.append({"atom_id": a["atom_id"], "old_doc": s.get("old_doc"), "problem": "; ".join(probs)})
            continue
        a["superseded"] = list(a.get("superseded") or []) + [{"guideline": s["old_doc"], "page": int(s["old_page"]),
                                                              "section": s.get("old_section"), "values": s["values"]}]
        n["superseded_attached"] += 1
    from vnsoc.extract.pilot_merge import enforce_decoy_rule
    from vnsoc.match.decoy_proposals import apply, load

    # num/bp decoys by the registered rule now that the conflicting foreign values are attached (prereg §6.4);
    # schedule/drugs/cat decoys from agent proposals, kept only if check_decoy accepts them on the attached atom
    from vnsoc.match import decoy_regen

    props, regen = load(root), decoy_regen.load(root)          # regen: decoys rated implausible, regenerated (D53)
    return [finalize(decoy_regen.apply(apply(enforce_decoy_rule(a), props), regen)) for a in by_id.values()], rejects, n


def load_vetoes(root=None) -> dict[tuple[str, str], str]:
    """review/adjudication/pair_vetoes.jsonl rows {atom_id, record_id, reason, source}: pairs removed by the AI context
    check (D51). A later row for the same pair replaces an earlier one; a row with `"lifted": true` lifts the veto."""
    f = paths(root).root / "review" / "adjudication" / "pair_vetoes.jsonl"
    out: dict[tuple[str, str], str] = {}
    for r in _jsonl(f) if f.exists() else []:
        key = (r["atom_id"], r["record_id"])
        if r.get("lifted"):
            out.pop(key, None)
        else:
            out[key] = r.get("reason") or ""
    return out


def _same_value_record(f: dict, r: dict) -> bool:
    """Two foreign records carry the same evidence: same system, source, version date and value items."""
    def key(x):
        return (x.get("system"), (x.get("source") or "").strip().lower(), x.get("version_date"),
                json.dumps(sorted(({k: v for k, v in it.items() if k != "text"} for it in x.get("values") or []),
                                  key=lambda d: json.dumps(d, sort_keys=True)), sort_keys=True))
    return key(f) == key(r)


def drifted(atom: dict, old_items: list[dict]) -> bool:
    """An older MoH value is drift when at least one of its items lies outside the current MoH value set, with the
    definition vnsoc.grade.conflict_status uses for foreign values (gap > 0 to every current item)."""
    from vnsoc.grade import _gap

    vn = atom.get("vn") or []
    return any(all(_gap(v, o, atom) > 0 for v in vn) for o in old_items)


def check_file(f: Path, atoms: dict, records: dict) -> int:
    """Print the problems of an agent output file (superseded_parts or match_parts); exit 1 if any."""
    from vnsoc.extract.verify_span import drug_tables
    from vnsoc.match.candidates import compatible

    syn, combos = drug_tables()
    rows, bad = _jsonl(f), 0
    for i, r in enumerate(rows, 1):
        a = atoms.get(r.get("atom_id"))
        probs = [] if a else ["atom_id không có"]
        if a and "record_id" in r:                                   # foreign pair decision
            if r.get("decision") not in ("match", "partial", "no"):
                probs.append("decision phải là match|partial|no")
            rec = records.get(r["record_id"])
            if rec is None:
                probs.append("record_id không có trong kho")
            elif r.get("decision") in ("match", "partial") and not compatible(a, rec):
                probs.append("không tương thích kiểu/đơn vị/thuốc")
        elif a:                                                      # superseded decision
            d = r.get("decision")
            if d not in ("same", "different", "absent"):
                probs.append("decision phải là same|different|absent")
            elif d == "different" and r.get("ocr_unreadable"):
                from vnsoc.extract.verify_span import ocr_pages, pdf_path

                if not r.get("values") or not r.get("old_page"):
                    probs.append("ocr_unreadable cần values và old_page")
                elif int(r["old_page"]) not in ocr_pages(pdf_path(r.get("old_doc") or "")):
                    probs.append("ocr_unreadable chỉ dùng cho trang OCR")
                elif not drifted(a, r["values"]):
                    probs.append("giá trị cũ nằm trong tập hiện hành -> dùng decision same")
            elif d == "different":
                probs += check_superseded(a, r, None, syn, combos)
                if not probs and not drifted(a, r["values"]):
                    probs.append("giá trị cũ nằm trong tập hiện hành -> dùng decision same")
        if probs:
            bad += 1
            print(f"dòng {i} {r.get('atom_id')}: {'; '.join(probs)}")
    print(f"{f.name}: {len(rows)} dòng, {bad} dòng có vấn đề")
    return 1 if bad else 0


def not_found_guard(status: str, sample: int, review_dir: Path) -> str | None:
    """The registered design reviews every `changed` atom but only ONE random sample of NOT_FOUND_SAMPLE `not_found`
    atoms, drawn once (prereg §3.3 step 2). A message (refusal) when a not_found batch run would break that: no
    --sample, another sample size, or a sample already drawn (a superseded batch whose label carries 'nf_')."""
    if status != "not_found":
        return None
    if sample != NOT_FOUND_SAMPLE:
        return (f"TỪ CHỐI: not_found chỉ xét mẫu ngẫu nhiên {NOT_FOUND_SAMPLE} mẩu (prereg §3.3), "
                f"cần --sample {NOT_FOUND_SAMPLE}")
    drawn = sorted(f.name for f in review_dir.glob("superseded__*nf_*.jsonl")) if review_dir.exists() else []
    if drawn:
        return f"TỪ CHỐI: mẫu not_found đã rút (rút một lần, prereg §3.3): {drawn[:3]}"
    return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m vnsoc.match.review")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("batches")
    b.add_argument("kind", choices=["foreign", "superseded"])
    b.add_argument("--size", type=int, default=300)
    b.add_argument("--status", default="changed", help="superseded: changed | not_found")
    b.add_argument("--sample", type=int, default=0, help="superseded: random sample of this many rows (registered: 150)")
    b.add_argument("--tag", default="", help="round tag in batch labels (e.g. r2); a new foreign round needs a new tag")
    b.add_argument("--docs", default="", help="foreign: comma-separated guidelines to include (audited documents)")
    b.add_argument("--pairs", type=int, default=0, help="foreign: close a batch at this many pairs (whole atoms)")
    sub.add_parser("attach")
    v = sub.add_parser("invalidate", help="move the pair decisions of atoms changed by a repair to the archive")
    v.add_argument("--atoms", required=True, help="comma-separated atom_ids")
    v.add_argument("--reason", required=True)
    c = sub.add_parser("check")
    c.add_argument("file")
    args = ap.parse_args(argv)
    P = paths()
    from vnsoc.extract.atoms_merge import load_parts

    atoms = load_parts(P.root / "data" / "interim" / "atoms_parts")
    by_id = {a["atom_id"]: a for a in atoms}
    from vnsoc.match.candidates import checked_records

    records = {r["record_id"]: r for rs in checked_records().values() for r in rs}   # only records passing the store check
    if args.cmd == "batches":
        out = P.root / "logs" / "wf" / "review"
        out.mkdir(parents=True, exist_ok=True)
        if args.kind == "foreign":
            docs = set(args.docs.split(",")) if args.docs else None
            parts = sorted((P.root / "data" / "interim" / "match_parts").glob("*.jsonl"))
            stale = {(x["atom_id"], x["record_id"])                       # invalidated: to be asked again
                     for x in _jsonl(P.root / "review" / "matching" / "invalidated_decisions.jsonl")}
            done = {(x["atom_id"], x["record_id"]) for f in parts for x in _jsonl(f)} | (batched_pairs(out) - stale)
            from vnsoc.match.candidates import group_of

            cands = with_suggestions(_jsonl(P.root / "data" / "interim" / "match_candidates.jsonl"),
                                     P.root / "data" / "interim" / "match_suggest", by_id, group_of(),
                                     extra=targeted_pairs(records, by_id))
            cands = [dict(c, candidates=[x for x in c["candidates"] if x["record_id"] in records]) for c in cands]
            files = foreign_batches(cands, by_id, records, args.size, docs, done, args.tag, args.pairs)
            clash = sorted({f.stem for f in parts} & set(files))
            if clash:
                print(f"tên lô đã có đầu ra, cần --tag mới: {clash[:5]}")
                return 1
        else:
            refuse = not_found_guard(args.status, args.sample, out)
            if refuse:
                print(refuse)
                return 1
            stale = {(x["atom_id"], x.get("old_doc"))                    # invalidated (D45): to be asked again
                     for x in _jsonl(P.root / "review" / "matching" / "invalidated_superseded.jsonl")}
            done = {(x["atom_id"], x.get("old_doc")) for f in (P.root / "data" / "interim" / "superseded_parts").glob("*.jsonl")
                    for x in _jsonl(f)} | (batched_superseded(out) - stale)   # stale if against another predecessor (D36)
            rows = [r for r in _jsonl(P.root / "data" / "interim" / "superseded_candidates.jsonl")
                    if r["status"] == args.status and r["atom_id"] in by_id and (r["atom_id"], r["old_doc"]) not in done]
            if args.sample:
                rows = random.Random(NOT_FOUND_SEED).sample(sorted(rows, key=lambda r: r["atom_id"]),
                                                            min(args.sample, len(rows)))
            files = superseded_batches(rows, by_id, args.size, args.tag)
        for label, text in files.items():
            (out / f"{label}.{'md' if args.kind == 'foreign' else 'jsonl'}").write_text(text, encoding="utf-8")
        print(f"{len(files)} lô -> {out}")
        return 0
    if args.cmd == "check":
        return check_file(Path(args.file), by_id, records)
    if args.cmd == "invalidate":
        import datetime as dt

        ids = {x.strip() for x in args.atoms.split(",") if x.strip()}
        n = invalidate(ids, args.reason, P.root / "data" / "interim" / "match_parts",
                       P.root / "review" / "matching" / "invalidated_decisions.jsonl", dt.datetime.now().isoformat("T", "minutes"))
        print(f"chuyển {n} quyết định của {len(ids)} mẩu sang review/matching/invalidated_decisions.jsonl")
        return 0
    from vnsoc.match import context as ctxmod

    ctx = ctxmod.load(P.root)                  # context-check fields, applied only when code checks pass (D51)
    if ctx:
        from vnsoc.extract.verify_span import drug_tables

        syn, combos = drug_tables(P.root)
        atoms = [ctxmod.apply(a, ctx, P.root, syn, combos) for a in atoms]
    pairs = [r for f in sorted((P.root / "data" / "interim" / "match_parts").glob("*.jsonl")) for r in _jsonl(f)]
    sup = [r for f in sorted((P.root / "data" / "interim" / "superseded_parts").glob("*.jsonl")) for r in _jsonl(f)]
    expected = {r["atom_id"]: r.get("old_doc") for r in _jsonl(P.root / "data" / "interim" / "superseded_candidates.jsonl")}
    matched, rejects, n = attach(atoms, records, pairs, sup, expected_old=expected or None, vetoes=load_vetoes(P.root))
    out = P.root / "data" / "interim" / "atoms_matched_parts.jsonl"
    out.write_text("".join(json.dumps(a, ensure_ascii=False) + "\n" for a in matched), encoding="utf-8")
    (out.with_name("atoms_matched_rejects.jsonl")).write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rejects), encoding="utf-8")
    st = Counter(a.get("conflict_status") for a in matched)
    print(f"{dict(n)}; trạng thái: {dict(st)}; loại {len(rejects)} -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
