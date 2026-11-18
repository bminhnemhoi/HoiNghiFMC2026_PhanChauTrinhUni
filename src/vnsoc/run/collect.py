"""Turn raw outputs (Kaggle vLLM runner or api_batch fetch) into schema-valid RunRecord JSONL.

Kaggle output line: {"request_id", "outputs": [...], "tokens_in", "tokens_out": [...], "cum_logprob": [...],
"model_key", "vllm"}; api_batch fetch line: {"request_id", "raw_output", "tokens_in", "tokens_out", "error"}.
Metadata (question, condition, prompt hash, decoding) comes from the index written by vnsoc.run.plan, so a record
can only exist for a request that was planned.

  $PY -m vnsoc.run.collect --index data/runs/pilot/requests/index.jsonl --raw <file.jsonl> ... \
      --model-version "<hf commit | api model id>" --backend vllm --date 2026-09-28 --out data/runs/pilot/qwen3_8b.jsonl
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from vnsoc.schemas import RunRecord


def _finish(reason, tokens_out, max_tokens) -> str | None:
    """Backend stop reason ('stop' | 'length'); when the backend did not report it (e.g. the pilot run), 'length'
    is inferred from tokens_out reaching max_tokens."""
    if reason:          # provider names normalised (Anthropic: max_tokens -> length, end_turn/stop_sequence -> stop)
        return {"max_tokens": "length", "end_turn": "stop", "stop_sequence": "stop"}.get(str(reason), str(reason))
    if tokens_out is not None and max_tokens and tokens_out >= max_tokens:
        return "length"
    return None


def records(index: dict[str, dict], raw_rows: list[dict], model_version: str, backend: str, date: str) -> list[dict]:
    """One RunRecord per planned request: rows sent again after an error (resume) are de-duplicated first — the last
    successful row wins (vnsoc.run.engine.dedupe)."""
    from vnsoc.run.engine import answer_logprob, dedupe

    out = []
    for r in dedupe(raw_rows):
        meta = index.get(r["request_id"])
        if meta is None:
            raise ValueError(f"request_id không có trong index: {r['request_id']}")
        texts = r.get("outputs") if "outputs" in r else [r.get("raw_output")]
        touts = r.get("tokens_out")
        touts = touts if isinstance(touts, list) else [touts] * len(texts)
        lps = r.get("cum_logprob") or [None] * len(texts)
        tlps = r.get("token_logprobs") or [None] * len(texts)
        whys = r.get("done_reason") or r.get("finish_reason") or [None] * len(texts)
        whys = whys if isinstance(whys, list) else [whys] * len(texts)
        opts = r.get("options") or {}
        api = backend == "anthropic_batch"        # review M2 round 2 (rev-editor#6): the call as actually sent
        temperature = None if api else meta["temperature"]
        max_tokens = int(opts.get("max_tokens") or meta["max_tokens"]) if api else meta["max_tokens"]
        version = (str(r.get("engine") or "").split(" ")[1] if api and r.get("engine") else model_version)
        for k, text in enumerate(texts):
            rec = {"run_id": f"{r['request_id']}#{k}", "model": meta["model_key"], "model_version": version,
                   "date": date, "atom_id": meta["atom_id"], "question_id": meta["question_id"],
                   "format": meta["format"], "language": meta["language"], "condition": meta["condition"],
                   "sample_idx": meta["sample_idx"] + k, "temperature": temperature,
                   "max_tokens": max_tokens, "prompt_hash": meta["prompt_hash"],
                   "retrieved_ids": meta.get("retrieved_ids") or [], "raw_output": text or "",
                   "tokens_in": r.get("tokens_in"), "tokens_out": touts[k] if k < len(touts) else None,
                   "logprob_answer": (answer_logprob(text, tlps[k]) if k < len(tlps) and tlps[k]
                                      else lps[k] if k < len(lps) else None),     # older raw formats: as recorded
                   "backend": backend,
                   "finish_reason": _finish(whys[k] if k < len(whys) else None, touts[k] if k < len(touts) else None,
                                            max_tokens),
                   "options": r.get("options") or {}, "engine": r.get("engine"), "container": r.get("container"),
                   "error": r.get("error") or (None if text is not None else "no output")}
            out.append(RunRecord.model_validate(rec).model_dump())
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="run.collect")
    ap.add_argument("--index", required=True)
    ap.add_argument("--raw", nargs="+", required=True)
    ap.add_argument("--model-version", required=True)
    ap.add_argument("--backend", required=True,
                    choices=["vllm", "hf", "openai_batch", "gemini_batch", "api_sync", "ollama", "anthropic_batch"])
    ap.add_argument("--date", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    index = {}
    for line in Path(a.index).read_text(encoding="utf-8").splitlines():
        if line.strip():
            d = json.loads(line)
            index[d["request_id"]] = d
    from vnsoc.run.engine import read_rows

    raw = [row for f in a.raw for row in read_rows(f)[0]]      # tolerant of a truncated last line
    recs = records(index, raw, a.model_version, a.backend, a.date)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs), encoding="utf-8")
    errs = sum(1 for r in recs if r["error"])
    print(f"{len(recs)} RunRecord → {a.out} ({errs} lỗi)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
