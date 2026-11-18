"""Laptop backend: a request file served by the project's Ollama server (scripts/ollama_d.ps1, port 11435, models on
D:\\ollama\\models) on the laptop GPU. Same request body and resume rules as the Modal runner (vnsoc.run.engine).

Before the first request (R2.1, review/M2 rev-feasibility#5, #9, #10; rev-editor#5):
* the server's Ollama version, the tag's manifest SHA-256 and its GGUF weights blob must equal the registered pins
  (configs/models.yaml local_engine) — otherwise the runner exits (`--no-pin-check` only for the pilot/benchmarks);
* the machine's default Ollama server (port 11434) must not hold a model in the same 6 GB of VRAM;
* requests built for the main study (`"stage": "main"`) run only after the OSF-addenda gate HG4.14 is done.
Decoding comes from each request (`sampling`: temperature, top_p, max_tokens, per-request seed); thinking is off for
Qwen3 (`think: false`), other models get no `think` field. Resume skips a truncated last line and sends a request
again while all its rows carry an error (at most local_engine.max_attempts tries).
Output lines: {"request_id", "outputs", "tokens_in", "tokens_out", "cum_logprob", "model_key", "engine", ...} for
vnsoc.run.collect. Stats (<out>.stats.json) record the engine pins and the server settings.

  $PY -m vnsoc.run.ollama_local --requests data/runs/main/requests/requests.jsonl --model-key qwen3_8b \
      --out data/runs/main/raw/qwen3_8b.laptop.jsonl
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

from vnsoc.run import engine

URL = os.environ.get("VNSOC_OLLAMA_URL", "http://127.0.0.1:11435")
DEFAULT_URL = "http://127.0.0.1:11434"
SERVER_ENV = ("OLLAMA_NUM_PARALLEL", "OLLAMA_FLASH_ATTENTION", "OLLAMA_KV_CACHE_TYPE", "OLLAMA_KEEP_ALIVE",
              "OLLAMA_MAX_LOADED_MODELS", "OLLAMA_CONTEXT_LENGTH", "OLLAMA_MODELS", "OLLAMA_HOST")


def _post(path: str, body: dict, timeout: int = 600) -> dict:
    import requests

    r = requests.post(URL + path, json=body, timeout=timeout)
    if r.status_code >= 400:
        try:
            return {"error": r.json().get("error") or r.text[:300]}
        except ValueError:
            return {"error": r.text[:300]}
    return r.json()


def model_info(tag: str) -> dict:
    """Version, manifest digest, weights blob and quantisation of a tag on the project server."""
    import requests

    tags = requests.get(URL + "/api/tags", timeout=30).json().get("models", [])
    m = next((x for x in tags if x.get("name") == tag or x.get("model") == tag
              or x.get("name") == f"{tag}:latest"), None)
    ver = requests.get(URL + "/api/version", timeout=30).json().get("version")
    if m is None:
        raise SystemExit(f"Ollama ({URL}) chưa có mô hình {tag}")
    show = requests.post(URL + "/api/show", json={"model": tag}, timeout=60).json()
    d = m.get("details") or {}
    return {"tag": tag, "digest": m.get("digest"), "weights": engine.weights_from_modelfile(show.get("modelfile", "")),
            "template": show.get("template"), "parameters": show.get("parameters"),
            "quantization": d.get("quantization_level"), "parameter_size": d.get("parameter_size"),
            "format": d.get("format"), "ollama": ver}


def gpu_share(tag: str) -> dict | None:
    """Share of the loaded model held in VRAM (/api/ps: size_vram / size). Greedy outputs are not bit-reproducible
    across loads when the GPU/CPU layer split changes (measured 18/11/2026), so every run records it."""
    import requests

    try:
        for m in requests.get(URL + "/api/ps", timeout=10).json().get("models", []):
            if m.get("name") in (tag, f"{tag}:latest") or m.get("model") in (tag, f"{tag}:latest"):
                size, vram = m.get("size") or 0, m.get("size_vram") or 0
                return {"size": size, "size_vram": vram, "vram_share": round(vram / size, 4) if size else None,
                        "context_length": m.get("context_length")}
    except Exception:  # noqa: BLE001
        return None
    return None


def other_server_models(url: str = DEFAULT_URL) -> list[str] | None:
    """Models loaded by the machine's default server (None when it is not running)."""
    import requests

    try:
        return [m.get("name") for m in requests.get(url + "/api/ps", timeout=5).json().get("models", [])]
    except Exception:  # noqa: BLE001
        return None


def run(requests_path: str, model_key: str, out: str, tag: str | None = None, num_ctx: int | None = None,
        limit: int | None = None, pin_check: bool = True, allow_other_server: bool = False,
        max_attempts: int | None = None) -> dict:
    eng = engine.engine_config()
    p = engine.pin(model_key) if model_key in eng["pins"] else {}
    tag = tag or p.get("tag")
    if not tag:
        raise SystemExit(f"{model_key}: cần --tag (không có pin)")
    num_ctx = num_ctx or eng.get("num_ctx", 8192)
    max_attempts = max_attempts or eng.get("max_attempts", 3)
    reqs = [json.loads(x) for x in Path(requests_path).read_text(encoding="utf-8").splitlines() if x.strip()]
    reqs = [r for r in reqs if r["model_key"] == model_key]
    engine.require_gate(reqs)
    if any(r.get("stage") == "main" for r in reqs):          # registered request/prompt files (Addendum 4 §4)
        engine.require_registered_request_file(requests_path)
    info = model_info(tag)
    if pin_check:
        engine.check_pins(model_key, info["ollama"], info["digest"], info["weights"])
    loaded = other_server_models()
    if loaded and not allow_other_server:
        raise SystemExit(f"máy chủ Ollama mặc định (11434) đang giữ {loaded} trong VRAM — tắt trước khi chạy")
    outp = Path(out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    cut = engine.repair_tail(outp)
    rows, bad = engine.read_rows(outp)
    todo, st = engine.pending(reqs, rows, max_attempts)
    todo = todo[:limit] if limit else todo
    think = p.get("think")
    tag_label = f"ollama {info['ollama']} {tag} {info['quantization']} {str(info['digest'])[:12]} laptop"
    t0, n_out, n_err = time.time(), 0, 0
    loads: dict[int, dict | None] = {}            # num_ctx -> GPU share after the first request at that window
    with outp.open("a", encoding="utf-8") as f:
        for i, r in enumerate(todo, 1):
            body = engine.chat_body(r, tag, num_ctx, think)
            t1 = time.time()
            try:
                res = _post("/api/chat", body)
                err = res.get("error")
                text = None if err else (res.get("message") or {}).get("content", "")
                tin, tout, why = res.get("prompt_eval_count"), res.get("eval_count"), res.get("done_reason")
                tlp = None if err else engine.token_logprobs(res)
            except Exception as e:  # noqa: BLE001
                text, err, tin, tout, why = None, f"{type(e).__name__}: {str(e)[:300]}", None, None, None
                tlp = None
            n_out += tout or 0
            n_err += bool(err)
            if body["options"]["num_ctx"] not in loads:
                loads[body["options"]["num_ctx"]] = gpu_share(tag)
            f.write(json.dumps({"request_id": r["request_id"], "outputs": [text], "tokens_in": tin,
                                "tokens_out": [tout], "model_key": model_key, "error": err,
                                "cum_logprob": [sum(x[1] for x in tlp) if tlp else None], "token_logprobs": [tlp],
                                "done_reason": [why], "options": body["options"], "seconds": round(time.time() - t1, 3),
                                "engine": tag_label}, ensure_ascii=False) + "\n")
            f.flush()
            if i % 25 == 0:
                el = time.time() - t0
                print(f"[{model_key}] {i}/{len(todo)} · {el / i:.2f} s/yêu cầu · {n_err} lỗi", flush=True)
    stats = {"model_key": model_key, **{k: info[k] for k in ("tag", "digest", "weights", "quantization", "ollama")},
             "hardware": "laptop", "url": URL, "num_ctx": num_ctx, "requests": len(todo), "tokens_out": n_out,
             "errors": n_err, "seconds": round(time.time() - t0, 1), "resume": {**st, "unreadable_lines": bad,
                                                                               "cut_tail": cut},
             "server_env_seen_by_runner": {k: os.environ.get(k) for k in SERVER_ENV},
             "default_server_models": loaded, "pin_check": pin_check,
             "gpu_share_by_num_ctx": {str(k): v for k, v in loads.items()}}
    Path(str(outp) + ".stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf-8")
    return stats


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="run.ollama_local")
    ap.add_argument("--requests", required=True)
    ap.add_argument("--model-key", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag", help="mặc định: tag đã ghim trong configs/models.yaml local_engine.pins")
    ap.add_argument("--num-ctx", type=int)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--max-attempts", type=int)
    ap.add_argument("--no-pin-check", action="store_true", help="chỉ cho thí điểm/benchmark, không cho chạy chính")
    ap.add_argument("--allow-other-server", action="store_true")
    a = ap.parse_args(argv)
    try:
        st = run(a.requests, a.model_key, a.out, a.tag, a.num_ctx, a.limit, not a.no_pin_check,
                 a.allow_other_server, a.max_attempts)
    except (engine.EngineMismatch, engine.GateNotDone) as e:
        print(f"DỪNG: {e}", file=sys.stderr)
        return 2
    print(json.dumps(st, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
