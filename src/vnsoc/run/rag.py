"""Retrieval over the current MoH corpus for condition A2 (T5.1; prereg §2.5, protocol §4.4: bge-m3 hybrid dense +
sparse, chunks of at most 500 tokens, k = 5, the model must cite the excerpt IDs it used).

Chunks: the page texts of every in-corpus guideline (vnsoc.extract.verify_span.page_texts, OCR sidecars applied) are
cut into windows of at most CHUNK_WORDS words with OVERLAP words of overlap, never across documents; each chunk keeps
its document, first and last page. The token count of every chunk is read back from the embedding call
(prompt_eval_count of bge-m3) and a chunk over MAX_TOKENS is split again.
Dense: bge-m3 embeddings from the project's Ollama server (VNSOC_OLLAMA_URL, /api/embed), L2-normalised, cosine.
Sparse: Okapi BM25 (k1 = 1.5, b = 0.75) over lower-cased word tokens (Vietnamese syllables).
Hybrid: reciprocal rank fusion of the two rankings, score = Σ 1 / (RRF_K + rank), RRF_K = 60; top K.
Files (data/processed/rag/; chunk texts and embeddings are NOT committed — they reproduce the guideline text):
  chunks.jsonl, embeddings.npy, index_meta.json (corpus document hashes, model digest, parameters, counts).

  $PY -m vnsoc.run.rag build                 # needs the project's Ollama server (scripts/ollama_d.ps1)
  $PY -m vnsoc.run.rag query "câu hỏi" --k 5
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
from collections import Counter

from vnsoc.paths import paths

CHUNK_WORDS, OVERLAP, MAX_TOKENS = 280, 40, 500
K, RRF_K = 5, 60
BM25_K1, BM25_B = 1.5, 0.75
MODEL = "bge-m3"
URL = os.environ.get("VNSOC_OLLAMA_URL", "http://127.0.0.1:11435")
_TOK = re.compile(r"\w+", re.U)


def tokens(text: str) -> list[str]:
    return _TOK.findall((text or "").lower())


def chunk_pages(doc: str, pages: tuple[str, ...], words: int = CHUNK_WORDS, overlap: int = OVERLAP) -> list[dict]:
    """Windows of at most `words` words over the document's pages (page numbers kept per word)."""
    seq = [(w, p) for p, t in enumerate(pages, 1) for w in (t or "").split()]
    out, i, step = [], 0, max(1, words - overlap)
    while i < len(seq):
        win = seq[i:i + words]
        out.append({"doc": doc, "page_first": win[0][1], "page_last": win[-1][1], "text": " ".join(w for w, _ in win)})
        if i + words >= len(seq):
            break
        i += step
    return out


class BM25:
    def __init__(self, docs: list[list[str]], k1: float = BM25_K1, b: float = BM25_B):
        self.k1, self.b = k1, b
        self.tf = [Counter(d) for d in docs]
        self.len = [len(d) for d in docs]
        self.avg = (sum(self.len) / len(docs)) if docs else 0.0
        df = Counter(t for d in self.tf for t in d)
        n = len(docs)
        self.idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}

    def scores(self, query: list[str]) -> list[float]:
        out = []
        for tf, ln in zip(self.tf, self.len):
            s = 0.0
            for q in query:
                f = tf.get(q)
                if f:
                    s += self.idf.get(q, 0.0) * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * ln / (self.avg or 1)))
            out.append(s)
        return out


def rrf(rankings: list[list[int]], k: int = RRF_K) -> list[tuple[int, float]]:
    """Reciprocal rank fusion of rankings (lists of item indices, best first) -> [(item, score)] best first."""
    score: dict[int, float] = {}
    for r in rankings:
        for rank, item in enumerate(r, 1):
            score[item] = score.get(item, 0.0) + 1.0 / (k + rank)
    return sorted(score.items(), key=lambda x: (-x[1], x[0]))


def embed(texts: list[str], url: str = URL, model: str = MODEL) -> tuple[list[list[float]], int]:
    """(L2-normalised embeddings, prompt tokens) from the Ollama /api/embed endpoint."""
    import requests

    r = requests.post(f"{url}/api/embed", json={"model": model, "input": texts}, timeout=600)
    r.raise_for_status()
    js = r.json()
    vecs = []
    for v in js["embeddings"]:
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        vecs.append([x / n for x in v])
    return vecs, int(js.get("prompt_eval_count") or 0)


class Index:
    def __init__(self, chunks: list[dict], emb, embedder=embed):
        import numpy as np

        self.chunks, self.emb = chunks, np.asarray(emb, dtype="float32")
        self.bm25 = BM25([tokens(c["text"]) for c in chunks])
        self.embedder = embedder

    def search(self, query: str, k: int = K) -> list[dict]:
        import numpy as np

        qv, _ = self.embedder([query])
        dense = (self.emb @ np.asarray(qv[0], dtype="float32")).tolist()
        sparse = self.bm25.scores(tokens(query))
        rd = sorted(range(len(dense)), key=lambda i: -dense[i])[:200]
        rs = [i for i in sorted(range(len(sparse)), key=lambda i: -sparse[i])[:200] if sparse[i] > 0]
        fused = rrf([rd, rs])[:k]
        return [dict(self.chunks[i], chunk_id=self.chunks[i]["chunk_id"], score=round(s, 6)) for i, s in fused]

    @classmethod
    def load(cls, root=None, embedder=embed) -> "Index":
        import numpy as np

        d = paths(root).root / "data" / "processed" / "rag"
        chunks = [json.loads(x) for x in (d / "chunks.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        return cls(chunks, np.load(d / "embeddings.npy"), embedder)


def build(root=None, docs: list[str] | None = None) -> dict:
    import numpy as np

    from vnsoc.extract.atoms_merge import corpus_keys
    from vnsoc.extract.verify_span import page_texts, pdf_path

    P = paths(root)
    out = P.root / "data" / "processed" / "rag"
    out.mkdir(parents=True, exist_ok=True)
    keys = sorted(docs or corpus_keys(root))
    chunks, vecs, ntok, doc_sha = [], [], [], {}
    for key in keys:
        pdf = pdf_path(key, root)
        doc_sha[key] = hashlib.sha256(pdf.read_bytes()).hexdigest()
        for c in chunk_pages(key, page_texts(pdf)):
            pending = [c]
            while pending:
                x = pending.pop(0)
                v, n = embed([x["text"]])
                if n > MAX_TOKENS and len(x["text"].split()) > 20:         # split a too-long chunk in two halves
                    w = x["text"].split()
                    h = len(w) // 2
                    pending[:0] = [dict(x, text=" ".join(w[:h])), dict(x, text=" ".join(w[h:]))]
                    continue
                x["chunk_id"] = f"C{len(chunks):05d}"
                x["tokens"] = n
                chunks.append(x)
                vecs.append(v[0])
                ntok.append(n)
    (out / "chunks.jsonl").write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in chunks), encoding="utf-8")
    np.save(out / "embeddings.npy", np.asarray(vecs, dtype="float32"))
    meta = {"model": MODEL, "ollama_url": URL, "chunk_words": CHUNK_WORDS, "overlap": OVERLAP, "max_tokens": MAX_TOKENS,
            "k": K, "rrf_k": RRF_K, "bm25": {"k1": BM25_K1, "b": BM25_B}, "documents": doc_sha, "n_chunks": len(chunks),
            "tokens_max": max(ntok) if ntok else 0, "tokens_mean": round(sum(ntok) / len(ntok), 1) if ntok else 0,
            "model_digest": _digest()}
    (out / "index_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return meta


def _digest() -> str | None:
    try:
        import requests

        tags = requests.get(f"{URL}/api/tags", timeout=10).json().get("models", [])
        return next((m["digest"] for m in tags if m["name"].split(":")[0] == MODEL), None)
    except Exception:  # noqa: BLE001
        return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m vnsoc.run.rag")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--docs", default="", help="comma-separated doc keys (default: every in-corpus guideline)")
    q = sub.add_parser("query")
    q.add_argument("text")
    q.add_argument("--k", type=int, default=K)
    args = ap.parse_args(argv)
    if args.cmd == "build":
        meta = build(docs=[d for d in args.docs.split(",") if d] or None)
        print(f"{meta['n_chunks']} đoạn, token tối đa {meta['tokens_max']} (trung bình {meta['tokens_mean']})")
        return 0
    for h in Index.load().search(args.text, args.k):
        print(f"[{h['chunk_id']}] {h['doc']} tr.{h['page_first']}–{h['page_last']} ({h['score']}): {h['text'][:160]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
