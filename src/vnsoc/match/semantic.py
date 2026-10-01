"""Semantic similarity for the candidate floor of T3.3 step 1 (decision D34; vnsoc.match.candidates).

Cosine of bge-m3 embeddings (the project's Ollama server, the same model as the A2 index; vnsoc.run.rag.embed returns
L2-normalised vectors) between an atom's description (vnsoc.match.candidates.atom_text) and a foreign record's topic.
Vectors are cached by the SHA-1 of the text in data/cache/match_embeddings.npz (not committed); the candidate list
written from them (data/interim/match_candidates.jsonl, with each pair's cosine) is the record of what was reviewed.

Sweep on the pilot pairs (1/10/2026), ranking by cosine instead of word overlap: K=5 cos>=0.55 18,196 pairs, K=8
cos>=0.5 33,964 pairs, the same pilot values recovered as word overlap at K=8 (32,499 pairs) — the ranking was not the
bottleneck, so word overlap stays the ranking and cosine only removes pairs weak on both measures.
"""
from __future__ import annotations

import hashlib
from pathlib import Path


def text_key(text: str) -> str:
    return hashlib.sha1((text or "").encode("utf-8")).hexdigest()


def embed_all(texts: list[str], cache: Path, batch: int = 64, embedder=None) -> dict:
    """{text: unit vector} for every text, embedding only those missing from the cache (which is then rewritten)."""
    import numpy as np

    if embedder is None:
        from vnsoc.run.rag import embed as embedder

    store: dict = {}
    if cache.exists():
        with np.load(cache) as z:
            store = {k: z[k] for k in z.files}
    todo = sorted({t for t in texts if text_key(t) not in store})
    for i in range(0, len(todo), batch):
        part = todo[i:i + batch]
        vecs, _ = embedder(part)
        for t, v in zip(part, vecs):
            store[text_key(t)] = np.asarray(v, dtype="float32")
    if todo:
        cache.parent.mkdir(parents=True, exist_ok=True)
        np.savez(cache, **store)
    return {t: store[text_key(t)] for t in texts}


def cosine_fn(vec: dict):
    """cos(atom, record) over precomputed unit vectors (keys: atom_text(atom), record topic)."""
    import numpy as np

    from vnsoc.match.candidates import atom_text

    def cos(atom: dict, rec: dict) -> float:
        return float(np.dot(vec[atom_text(atom)], vec[rec.get("topic") or ""]))

    return cos
