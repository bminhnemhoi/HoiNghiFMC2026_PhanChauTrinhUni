"""Run a request file on a Modal cloud GPU with the SAME engine as the laptop: Ollama (pinned version) serving the
registered GGUF tag; refuses to run when the model digest differs from the expected (registered) digest. Same request
body as vnsoc.run.ollama_local (greedy unless the request sets sampling; seed 0; thinking off), same output-line format,
so vnsoc.run.collect works unchanged. User-approved Modal budget: configs/budget.yaml modal.cap_usd (profile vnsoc).

  MODAL_PROFILE=vnsoc .venv/Scripts/modal run scripts/modal_ollama.py --requests <requests.jsonl> --model-key qwen3_8b \
      --tag qwen3:8b --digest 500a1f067a9f --out <raw.jsonl> [--gpu L4] [--limit N] [--dry-run]

--dry-run prints what would be sent and starts no container. Resumes: request ids already in --out are skipped.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import modal

OLLAMA_VERSION = "0.40.8"                      # = laptop (D56: Ollama auto-updated to 0.40.8 before R1.2a)
GPU = "L4"

image = (modal.Image.debian_slim(python_version="3.12")
         .apt_install("curl", "ca-certificates", "zstd")
         .run_commands(f"curl -fsSL https://ollama.com/install.sh | OLLAMA_VERSION={OLLAMA_VERSION} sh")
         .pip_install("requests"))
models_vol = modal.Volume.from_name("vnsoc-ollama-models", create_if_missing=True)
app = modal.App("vnsoc-ollama", image=image)


@app.function(gpu=GPU, volumes={"/root/.ollama": models_vol}, timeout=3 * 3600)
def serve_batch(reqs: list[dict], tag: str, digest: str, model_key: str, num_ctx: int = 8192) -> dict:
    import subprocess

    import requests

    srv = subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = "http://127.0.0.1:11434"
    for _ in range(60):
        try:
            requests.get(url + "/api/version", timeout=2)
            break
        except Exception:  # noqa: BLE001
            time.sleep(1)
    ver = requests.get(url + "/api/version", timeout=10).json().get("version")
    tags = requests.get(url + "/api/tags", timeout=30).json().get("models", [])
    if not any(m.get("name") == tag for m in tags):
        subprocess.run(["ollama", "pull", tag], check=True)
        models_vol.commit()
        tags = requests.get(url + "/api/tags", timeout=30).json().get("models", [])
    m = next(x for x in tags if x.get("name") == tag)
    if not m["digest"].startswith(digest):
        srv.terminate()
        raise RuntimeError(f"digest {m['digest'][:12]} khác digest đã đăng ký {digest}")
    q = (m.get("details") or {}).get("quantization_level")
    out, t0, n_out = [], time.time(), 0
    for r in reqs:
        s = r.get("sampling") or {}
        body = {"model": tag, "messages": r["messages"], "stream": False, "think": False,
                "options": {"temperature": s.get("temperature", 0.0), "num_predict": s.get("max_tokens", 128),
                            "seed": s.get("seed", 0), "num_ctx": num_ctx, "top_p": s.get("top_p", 1.0)}}
        try:
            res = requests.post(url + "/api/chat", json=body, timeout=600).json()
            text, err = (res.get("message") or {}).get("content", ""), res.get("error")
            tin, tout, why = res.get("prompt_eval_count"), res.get("eval_count"), res.get("done_reason")
        except Exception as e:  # noqa: BLE001
            text, err, tin, tout, why = None, f"{type(e).__name__}: {str(e)[:300]}", None, None, None
        n_out += tout or 0
        out.append({"request_id": r["request_id"], "outputs": [text], "tokens_in": tin, "tokens_out": [tout],
                    "cum_logprob": [None], "model_key": model_key, "error": err, "done_reason": [why],
                    "options": body["options"], "engine": f"ollama {ver} {tag} {q} {m['digest'][:12]} modal-{GPU}"})
    srv.terminate()
    return {"rows": out, "seconds": round(time.time() - t0, 1), "tokens_out": n_out, "ollama": ver,
            "digest": m["digest"], "quantization": q}


@app.local_entrypoint()
def main(requests: str, model_key: str, tag: str, digest: str, out: str, limit: int = 0, dry_run: bool = False,
         num_ctx: int = 8192):
    reqs = [json.loads(x) for x in Path(requests).read_text(encoding="utf-8").splitlines() if x.strip()]
    reqs = [r for r in reqs if r["model_key"] == model_key]
    outp = Path(out)
    done = ({json.loads(x)["request_id"] for x in outp.read_text(encoding="utf-8").splitlines() if x.strip()}
            if outp.exists() else set())
    todo = [r for r in reqs if r["request_id"] not in done]
    todo = todo[:limit] if limit else todo
    if dry_run:
        print(f"[dry-run] {len(todo)} yêu cầu → Modal {GPU}, {tag} (digest {digest}), Ollama {OLLAMA_VERSION}")
        return
    t0 = time.time()
    res = serve_batch.remote(todo, tag, digest, model_key, num_ctx)
    outp.parent.mkdir(parents=True, exist_ok=True)
    with outp.open("a", encoding="utf-8") as f:
        for row in res["rows"]:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    stats = {"model_key": model_key, "tag": tag, "digest": res["digest"], "quantization": res["quantization"],
             "ollama": res["ollama"], "gpu": GPU, "requests": len(todo), "tokens_out": res["tokens_out"],
             "seconds_generation": res["seconds"], "seconds_wall": round(time.time() - t0, 1)}
    Path(str(outp) + ".stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False))
