"""Retrieval quality of the A2 index (T5.1): recall@k of the chunk that contains the answer.

Gold chunk of an atom = a chunk of the same guideline whose page range covers the atom's page and that contains at
least GOLD_OVERLAP of the distinct words of the atom's verbatim span (or the whole normalised span). A query is
answered when a gold chunk is among the top k of vnsoc.run.rag.Index.search.
Modes:
  --dev N     query = the atom's intervention + condition + population (no questions exist yet); prints only.
  (default)   query = the frozen A2 question text of each atom and language (data/frozen/questions_v1.jsonl); writes
              results/tables/retrieval_eval.csv and registry keys rag.recall5_vi / rag.recall5_en / rag.n_questions.

  $PY -m vnsoc.analysis.retrieval_eval --dev 300
  $PY -m vnsoc.analysis.retrieval_eval
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys

from vnsoc.paths import paths

GOLD_OVERLAP = 0.6


def _words(s: str) -> set[str]:
    from vnsoc.extract.verify_span import norm

    return set(norm(s or "").lower().split())


def gold_ids(atom: dict, chunks: list[dict]) -> set[str]:
    sw = _words(atom.get("span") or "")
    out = set()
    for c in chunks:
        if c["doc"] != atom["guideline"] or not (c["page_first"] <= int(atom["page"]) <= c["page_last"]):
            continue
        cw = _words(c["text"])
        if sw and len(sw & cw) / len(sw) >= GOLD_OVERLAP:
            out.add(c["chunk_id"])
    return out


def proxy_query(atom: dict) -> str:
    pop = " ".join(str(v) for v in (atom.get("population") or {}).values())
    return f"{atom.get('intervention') or ''} {atom.get('condition') or ''} {pop}".strip()


def evaluate(pairs: list[tuple[str, dict, str]], index, k: int) -> list[dict]:
    """pairs = [(question_id, atom, query)] -> rows with hit@k and the rank of the first gold chunk."""
    rows = []
    for qid, atom, query in pairs:
        gold = gold_ids(atom, index.chunks)
        hits = [h["chunk_id"] for h in index.search(query, k)] if gold else []
        rank = next((i for i, cid in enumerate(hits, 1) if cid in gold), None)
        rows.append({"question_id": qid, "atom_id": atom["atom_id"], "guideline": atom["guideline"],
                     "n_gold": len(gold), "hit": rank is not None, "rank": rank, "retrieved": ";".join(hits)})
    return rows


def main(argv=None) -> int:
    from vnsoc.run.rag import K, Index

    ap = argparse.ArgumentParser(prog="python -m vnsoc.analysis.retrieval_eval")
    ap.add_argument("--dev", type=int, default=0, help="N random atoms, proxy queries, no registry")
    ap.add_argument("--k", type=int, default=K)
    args = ap.parse_args(argv)
    P = paths()
    index = Index.load()
    if args.dev:
        from vnsoc.extract.atoms_merge import corpus_keys, load_parts

        corpus = corpus_keys()
        atoms = [a for a in load_parts(P.root / "data" / "interim" / "atoms_parts") if a["guideline"] in corpus]
        sample = random.Random(20261001).sample(atoms, min(args.dev, len(atoms)))
        rows = evaluate([(a["atom_id"], a, proxy_query(a)) for a in sample], index, args.k)
        ev = [r for r in rows if r["n_gold"]]
        rec = sum(r["hit"] for r in ev) / len(ev) if ev else float("nan")
        print(f"[dev] {len(rows)} mẩu, {len(ev)} có đoạn đúng; recall@{args.k} = {rec:.1%} (truy vấn thay thế, không ghi registry)")
        return 0
    qf = P.root / "data" / "frozen" / "questions_v1.jsonl"
    af = P.root / "data" / "frozen" / "atoms_v1.jsonl"
    if not qf.exists() or not af.exists():
        print("chưa có data/frozen/questions_v1.jsonl và atoms_v1.jsonl (đóng băng trước)")
        return 1
    atoms = {a["atom_id"]: a for a in (json.loads(x) for x in af.read_text(encoding="utf-8").splitlines() if x.strip())}
    qs = [json.loads(x) for x in qf.read_text(encoding="utf-8").splitlines() if x.strip()]
    pairs = [(q["question_id"], atoms[q["atom_id"]], q["text"]) for q in qs
             if q.get("format") == "short" and q["atom_id"] in atoms]
    rows = evaluate(pairs, index, args.k)
    out = P.root / "results" / "tables" / "retrieval_eval.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    from vnsoc import numbers

    lang = {q["question_id"]: q.get("lang") for q in qs}
    for lg in ("vi", "en"):
        ev = [r for r in rows if r["n_gold"] and lang.get(r["question_id"]) == lg]
        if ev:
            r5 = sum(r["hit"] for r in ev) / len(ev)
            numbers.put(f"rag.recall5_{lg}", r5, f"{r5:.1%}".replace(".", ","),
                        f"recall@{args.k} đoạn chứa đáp án, {len(ev)} câu {lg} có đoạn đúng (vnsoc.analysis.retrieval_eval)")
    numbers.put("rag.n_questions", len(rows), str(len(rows)), "câu A2 trả lời ngắn được đánh giá truy xuất")
    print(f"{len(rows)} câu -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
