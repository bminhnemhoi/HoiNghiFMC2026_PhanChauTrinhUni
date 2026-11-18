"""Paid-API batch runs (OpenAI Batch, Gemini Batch) with a HARD budget gate.

Every submission: build JSONL -> estimate upper-bound cost -> budget.reserve() (raises if the cap
would be broken) -> submit -> poll -> fetch -> parse to RunRecord JSONL -> budget.settle(actual).

The request-building and parsing functions are pure and unit-tested. The submit/poll/fetch functions
call the vendor SDKs; T0.5 (API smoke test) must confirm the exact model IDs and parameter names
(reasoning/thinking controls change between model generations) and record them in configs/models.yaml.

Build request lines with openai_line()/gemini_line() from the frozen questions and the prompt
templates in configs/prompts.yaml (task T5.5 writes that small builder), then:
  $PY -m vnsoc.run.api_batch submit --model-key cheap_1 --batch runs/x.jsonl --task T5.5
  $PY -m vnsoc.run.api_batch poll   --job <id>
  $PY -m vnsoc.run.api_batch fetch  --job <id> --out data/runs/api/<id>.jsonl
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from vnsoc import budget
from vnsoc.paths import paths


def _cfg(model_key: str) -> dict:
    import yaml

    models = yaml.safe_load((paths().configs / "models.yaml").read_text(encoding="utf-8"))
    for group in ("api_cheap", "api_frontier", "api_claude"):
        for m in models.get(group, []):
            if m["key"] == model_key:
                if not m.get("model") or "FILL" in str(m.get("model")):
                    raise SystemExit(f"{model_key}: chưa điền model id (làm T0.5 trước)")
                return m
    raise SystemExit(f"không có model key {model_key} trong configs/models.yaml")


def prompt_hash(messages: list[dict]) -> str:
    return hashlib.sha256(json.dumps(messages, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def openai_line(custom_id: str, model: str, messages: list[dict], max_tokens: int, extra: dict | None = None,
                endpoint: str = "/v1/chat/completions") -> dict:
    body = {"model": model, "messages": messages, "max_completion_tokens": max_tokens}
    body.update(extra or {})
    return {"custom_id": custom_id, "method": "POST", "url": endpoint, "body": body}


def gemini_line(key: str, messages: list[dict], max_tokens: int, extra_generation: dict | None = None) -> dict:
    sys_txt = "\n".join(m["content"] for m in messages if m["role"] == "system")
    contents = [{"role": "user" if m["role"] == "user" else "model", "parts": [{"text": m["content"]}]}
                for m in messages if m["role"] != "system"]
    gen = {"max_output_tokens": max_tokens}
    gen.update(extra_generation or {})
    req = {"contents": contents, "generation_config": gen}
    if sys_txt:
        req["system_instruction"] = {"parts": [{"text": sys_txt}]}
    return {"key": key, "request": req}


def estimate_batch_cost(lines: list[dict], price_in: float, price_out: float, max_out: int,
                        reasoning_allowance: int = 0, chars_per_token: float = 2.5) -> float:
    """Conservative: Vietnamese ~2.5 chars/token; output = max tokens + reasoning allowance."""
    chars = sum(len(json.dumps(ln, ensure_ascii=False)) for ln in lines)
    tin = chars / chars_per_token / max(len(lines), 1)
    return budget.estimate(len(lines), tin, max_out + reasoning_allowance, price_in, price_out, 0.5)


def parse_openai_output(line: dict) -> tuple[str, str | None, int | None, int | None, str | None]:
    cid = line.get("custom_id")
    if line.get("error"):
        return cid, None, None, None, json.dumps(line["error"])[:500]
    body = (line.get("response") or {}).get("body") or {}
    try:
        text = body["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        return cid, None, None, None, "no content"
    u = body.get("usage") or {}
    return cid, text, u.get("prompt_tokens"), u.get("completion_tokens"), None


def parse_gemini_output(line: dict) -> tuple[str, str | None, int | None, int | None, str | None]:
    key = line.get("key")
    resp = line.get("response") or {}
    if line.get("error") or not resp:
        return key, None, None, None, json.dumps(line.get("error"))[:500]
    try:
        parts = resp["candidates"][0]["content"]["parts"]
        text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
    except (KeyError, IndexError, TypeError):
        return key, None, None, None, "no content"
    u = resp.get("usageMetadata") or resp.get("usage_metadata") or {}

    def g(camel, snake):
        return u.get(camel, u.get(snake)) or 0

    out = g("candidatesTokenCount", "candidates_token_count") + g("thoughtsTokenCount", "thoughts_token_count")
    return key, text, g("promptTokenCount", "prompt_token_count"), out, None


def actual_cost(tokens_in: int, tokens_out: int, price_in: float, price_out: float) -> float:
    return round((tokens_in * price_in + tokens_out * price_out) / 1e6 * 0.5, 4)


# ------------------------------------------------------------------------------ Anthropic (Claude) — exploratory arm
# Message Batches API (50% of standard prices). The model IDs, prices, thinking switch and effort come from
# configs/models.yaml api_claude (checked on platform.claude.com 18/11/2026). No temperature/top_p is sent: the 5.5
# models reject non-default sampling values, so the provider's default decoding is used, one sample per question.
_CID_OK = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def anthropic_custom_id(request_id: str) -> str:
    """Batch custom_id (^[a-zA-Z0-9_-]{1,64}$) for a project request_id (which contains '|'): 'r' + 40 hex of
    SHA-256; the mapping is kept in state/api_jobs.jsonl so results map back."""
    return "r" + hashlib.sha256(request_id.encode("utf-8")).hexdigest()[:40]


def anthropic_request(custom_id: str, cfg: dict, messages: list[dict], max_tokens: int | None = None) -> dict:
    """One batch entry {custom_id, params}: same user message as the open models, the request's max new tokens
    (short answers 128, MCQ 384 as registered; else the model config), thinking off (Sonnet 5.5:
    {'type': 'between_tools'}; Haiku 5.5: {'type': 'disabled'}), lowest effort."""
    if not _CID_OK.match(custom_id):
        raise ValueError(f"custom_id không hợp lệ: {custom_id}")
    sys_txt = "\n".join(m["content"] for m in messages if m["role"] == "system")
    params = {"model": cfg["model"], "max_tokens": int(max_tokens or cfg.get("max_tokens", 128)),
              "messages": [{"role": m["role"], "content": m["content"]} for m in messages if m["role"] != "system"]}
    if sys_txt:
        params["system"] = sys_txt
    if cfg.get("thinking"):
        params["thinking"] = dict(cfg["thinking"])
    if cfg.get("effort"):
        params["output_config"] = {"effort": cfg["effort"]}
    return {"custom_id": custom_id, "params": params}


def parse_anthropic_result(item: dict) -> dict:
    """A batch result (as a dict: custom_id + result{type, message|error}) -> fields of a raw output row. Text is
    read from `text` blocks by type (a response may start with a thinking block); a refusal is an error."""
    cid = item.get("custom_id")
    res = item.get("result") or {}
    typ = res.get("type")
    if typ != "succeeded":
        err = res.get("error") or {}
        if isinstance(err, dict) and isinstance(err.get("error"), dict):
            err = err["error"]
        return {"custom_id": cid, "text": None, "tokens_in": None, "tokens_out": None, "stop_reason": None,
                "model": None, "error": f"{typ}: {json.dumps(err, ensure_ascii=False)[:300]}"}
    msg = res.get("message") or {}
    text = "".join(b.get("text", "") for b in msg.get("content") or [] if b.get("type") == "text")
    u = msg.get("usage") or {}
    tin = (u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)
    why = msg.get("stop_reason")
    err = f"refusal: {json.dumps(msg.get('stop_details'), ensure_ascii=False)[:200]}" if why == "refusal" else None
    return {"custom_id": cid, "text": None if err else text, "tokens_in": tin, "tokens_out": u.get("output_tokens"),
            "stop_reason": why, "model": msg.get("model"), "error": err}


def anthropic_upper_bound_usd(entries: list[dict], cfg: dict, chars_per_token: float = 1.4) -> float:
    """Reservation for budget.reserve(): input at 1.4 characters per token (smoke 18/11: 1.64 on these prompts) and every
    answer at max_tokens, at the batch price."""
    chars = sum(len(json.dumps(e["params"]["messages"], ensure_ascii=False)) for e in entries)
    tin = chars / chars_per_token
    tout = sum(e["params"]["max_tokens"] for e in entries)
    disc = float(cfg.get("batch_discount", 0.5))
    return round((tin * cfg["price_in"] + tout * cfg["price_out"]) / 1e6 * disc, 4)


def anthropic_cost(tokens_in: int, tokens_out: int, cfg: dict) -> float:
    disc = float(cfg.get("batch_discount", 0.5))
    return round((tokens_in * cfg["price_in"] + tokens_out * cfg["price_out"]) / 1e6 * disc, 4)


def _anthropic_client():
    """Anthropic client; the key is read by python-dotenv from the project .env (never printed, CLAUDE.md rule 9)."""
    import anthropic
    from dotenv import load_dotenv

    load_dotenv(paths().root / ".env", override=False)
    return anthropic.Anthropic(max_retries=4)


def anthropic_build(requests_path: str, model_key: str, out: str, limit: int = 0) -> dict:
    """Batch entries for one Claude model from a request file built by `vnsoc.run.plan main` (prompts resolved from
    prompts.jsonl); writes <out> (JSONL of entries) and <out>.map.json (custom_id -> request_id)."""
    from vnsoc.run.plan import load_requests

    cfg = _cfg(model_key)
    reqs = load_requests(requests_path, model_key)
    reqs = reqs[:limit] if limit else reqs
    entries, cmap = [], {}
    for r in reqs:
        cid = anthropic_custom_id(r["request_id"])
        if cid in cmap:
            raise ValueError(f"trùng custom_id {cid}")
        cmap[cid] = r["request_id"]
        entries.append(anthropic_request(cid, cfg, r["messages"], cfg.get("max_tokens_override")
                                         or (r.get("sampling") or {}).get("max_tokens")))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in entries), encoding="utf-8")
    Path(out + ".map.json").write_text(json.dumps(cmap, ensure_ascii=False), encoding="utf-8")
    stages = sorted({r.get("stage") or "" for r in reqs})
    Path(out + ".meta.json").write_text(json.dumps({"stages": stages, "requests": requests_path,
                                                    "model_key": model_key}, ensure_ascii=False), encoding="utf-8")
    ub = anthropic_upper_bound_usd(entries, cfg)
    return {"model_key": model_key, "entries": len(entries), "upper_bound_usd": ub, "out": out, "stages": stages}


def anthropic_ping(model_key: str) -> dict:
    """Free check that the key in .env works and the registered model exists (Models API; no tokens billed)."""
    cfg = _cfg(model_key)
    m = _anthropic_client().models.retrieve(cfg["model"])
    d = m.model_dump(mode="json")
    caps = d.get("capabilities") or {}
    return {"id": d.get("id"), "display_name": d.get("display_name"), "max_input_tokens": d.get("max_input_tokens"),
            "max_tokens": d.get("max_tokens"), "thinking": (caps.get("thinking") or {}).get("types")}


# ------------------------------------------------------------------------------ vendor calls
def submit(model_key: str, batch_path: str, task: str) -> str:
    cfg = _cfg(model_key)
    lines = [json.loads(x) for x in Path(batch_path).read_text(encoding="utf-8").splitlines() if x.strip()]
    if cfg["provider"] == "anthropic":
        meta_f = Path(batch_path + ".meta.json")
        stages = json.loads(meta_f.read_text(encoding="utf-8")).get("stages", []) if meta_f.exists() else ["main"]
        if "main" in stages:
            from vnsoc.run.engine import MAIN_GATE, gate_done

            if not gate_done(MAIN_GATE):
                raise SystemExit(f"chặn: batch chạy chính trước khi cổng {MAIN_GATE} (Addendum 2–4 lên OSF) xong")
        est = anthropic_upper_bound_usd(lines, cfg)
    else:
        est = estimate_batch_cost(lines, cfg["price_in"], cfg["price_out"], cfg.get("max_tokens", 128),
                                  cfg.get("reasoning_allowance", 0))
    job_tmp = f"{model_key}-{hashlib.sha1(batch_path.encode()).hexdigest()[:8]}"
    budget.reserve(cfg["provider"], cfg["model"], job_tmp, task, est, note=batch_path)  # raises if over cap
    if cfg["provider"] == "anthropic":
        job = _anthropic_client().messages.batches.create(requests=lines)
        job_id = job.id
    elif cfg["provider"] == "openai":
        from openai import OpenAI

        client = OpenAI()
        f = client.files.create(file=open(batch_path, "rb"), purpose="batch")
        job = client.batches.create(input_file_id=f.id, endpoint=cfg.get("endpoint", "/v1/chat/completions"),
                                    completion_window="24h", metadata={"task": task, "ledger": job_tmp})
        job_id = job.id
    elif cfg["provider"] == "google":
        from google import genai
        from google.genai import types

        client = genai.Client()
        up = client.files.upload(file=batch_path, config=types.UploadFileConfig(display_name=job_tmp,
                                                                                mime_type="jsonl"))
        job = client.batches.create(model=cfg["model"], src=up.name, config={"display_name": job_tmp})
        job_id = job.name
    else:
        raise SystemExit(f"provider lạ {cfg['provider']}")
    reg = paths().state / "api_jobs.jsonl"
    with reg.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"job_id": job_id, "ledger_id": job_tmp, "model_key": model_key, "task": task,
                             "batch": batch_path, "est_usd": est}) + "\n")
    print(f"ĐÃ GỬI {job_id} (ước tính trần {est:.2f} USD)")
    return job_id


def _job(job_id: str) -> dict:
    reg = paths().state / "api_jobs.jsonl"
    for ln in reg.read_text(encoding="utf-8").splitlines():
        d = json.loads(ln)
        if d["job_id"] == job_id:
            return d
    raise SystemExit(f"không thấy job {job_id} trong state/api_jobs.jsonl")


def poll(job_id: str) -> str:
    cfg = _cfg(_job(job_id)["model_key"])
    if cfg["provider"] == "anthropic":
        b = _anthropic_client().messages.batches.retrieve(job_id)
        c = b.request_counts
        st = (f"{b.processing_status} (processing {c.processing}, succeeded {c.succeeded}, errored {c.errored}, "
              f"canceled {c.canceled}, expired {c.expired})")
    elif cfg["provider"] == "openai":
        from openai import OpenAI

        st = OpenAI().batches.retrieve(job_id).status
    else:
        from google import genai

        st = genai.Client().batches.get(name=job_id).state.name
    print(st)
    return st


def fetch_anthropic(job_id: str, out: str, meta: dict, cfg: dict) -> dict:
    """Results of an ended Claude batch -> raw output rows in the laptop-runner format (one per request_id; the
    custom_id map is <batch>.map.json), then budget.settle with the billed tokens."""
    client = _anthropic_client()
    b = client.messages.batches.retrieve(job_id)
    if b.processing_status != "ended":
        raise SystemExit(f"batch {job_id} chưa xong: {b.processing_status}")
    cmap = json.loads(Path(meta["batch"] + ".map.json").read_text(encoding="utf-8"))
    params = {}
    for x in Path(meta["batch"]).read_text(encoding="utf-8").splitlines():
        if x.strip():
            e = json.loads(x)
            params[e["custom_id"]] = {k: v for k, v in e["params"].items() if k != "messages"}
    rows, tin, tout = [], 0, 0
    for res in client.messages.batches.results(job_id):
        p = parse_anthropic_result(res.model_dump(mode="json"))
        tin += p["tokens_in"] or 0
        tout += p["tokens_out"] or 0
        rows.append({"request_id": cmap[p["custom_id"]], "outputs": [p["text"]], "tokens_in": p["tokens_in"],
                     "tokens_out": [p["tokens_out"]], "cum_logprob": [None], "model_key": meta["model_key"],
                     "error": p["error"], "done_reason": [p["stop_reason"]], "options": params.get(p["custom_id"], {}),
                     "engine": f"anthropic {p['model'] or cfg['model']} message-batch {job_id}", "job_id": job_id})
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with open(out, "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    cost = anthropic_cost(tin, tout, cfg)
    budget.settle(meta["ledger_id"], cost, note=f"{job_id} in={tin} out={tout}")
    print(f"OK {len(rows)} dòng → {out}; chi phí thực {cost:.4f} USD. {budget.status_line()}")
    return {"rows": len(rows), "errors": sum(1 for r in rows if r["error"]), "tokens_in": tin, "tokens_out": tout,
            "usd": cost}


def fetch(job_id: str, out: str) -> None:
    meta = _job(job_id)
    cfg = _cfg(meta["model_key"])
    if cfg["provider"] == "anthropic":
        fetch_anthropic(job_id, out, meta, cfg)
        return
    rows = []
    if cfg["provider"] == "openai":
        from openai import OpenAI

        client = OpenAI()
        job = client.batches.retrieve(job_id)
        if job.status not in ("completed", "expired", "cancelled"):
            raise SystemExit(f"batch {job_id} chưa xong: {job.status}")
        raw = client.files.content(job.output_file_id).text if job.output_file_id else ""
        if job.error_file_id:  # failed requests are reported separately
            raw += "\n" + client.files.content(job.error_file_id).text
        rows = [parse_openai_output(json.loads(x)) for x in raw.splitlines() if x.strip()]
    else:
        from google import genai

        client = genai.Client()
        job = client.batches.get(name=job_id)
        if job.state.name != "JOB_STATE_SUCCEEDED":
            raise SystemExit(f"batch {job_id}: {job.state.name}")
        raw = client.files.download(file=job.dest.file_name).decode("utf-8")
        rows = [parse_gemini_output(json.loads(x)) for x in raw.splitlines() if x.strip()]
    tin = sum(r[2] or 0 for r in rows)
    tout = sum(r[3] or 0 for r in rows)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        for cid, text, a, b, err in rows:
            f.write(json.dumps({"request_id": cid, "raw_output": text, "tokens_in": a, "tokens_out": b,
                                "error": err, "job_id": job_id}, ensure_ascii=False) + "\n")
    cost = actual_cost(tin, tout, cfg["price_in"], cfg["price_out"])
    budget.settle(meta["ledger_id"], cost, note=f"{job_id} in={tin} out={tout}")
    print(f"OK {len(rows)} dòng → {out}; chi phí thực {cost:.4f} USD. {budget.status_line()}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="api_batch")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("submit"); s.add_argument("--model-key", required=True)
    s.add_argument("--batch", required=True); s.add_argument("--task", required=True)
    s = sub.add_parser("build", help="Claude: mục batch từ tệp yêu cầu của vnsoc.run.plan main")
    s.add_argument("--requests", required=True); s.add_argument("--model-key", required=True)
    s.add_argument("--out", required=True); s.add_argument("--limit", type=int, default=0)
    s = sub.add_parser("ping", help="Claude: kiểm khóa + mô hình (miễn phí)"); s.add_argument("--model-key", required=True)
    s = sub.add_parser("poll"); s.add_argument("--job", required=True)
    s = sub.add_parser("fetch"); s.add_argument("--job", required=True); s.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "submit":
        try:
            submit(a.model_key, a.batch, a.task)
        except budget.BudgetExceeded as e:
            print(e, file=sys.stderr)
            return 1
    elif a.cmd == "build":
        print(json.dumps(anthropic_build(a.requests, a.model_key, a.out, a.limit), ensure_ascii=False))
    elif a.cmd == "ping":
        import anthropic

        try:
            print(json.dumps(anthropic_ping(a.model_key), ensure_ascii=False))
        except (anthropic.AuthenticationError, TypeError):    # TypeError: SDK found no credential at all
            print("CHƯA CÓ KHÓA HỢP LỆ: thêm dòng ANTHROPIC_API_KEY=... vào tệp .env ở thư mục dự án", file=sys.stderr)
            return 3
    elif a.cmd == "poll":
        poll(a.job)
    elif a.cmd == "fetch":
        fetch(a.job, a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
