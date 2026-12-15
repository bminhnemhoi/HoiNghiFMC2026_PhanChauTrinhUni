"""Run one model of the extension study (Addendum 6) on a local Ollama server and write its raw outputs.

Needs only this repository, Python >= 3.10 with `requests` and `pyyaml`, and an Ollama server of the registered version
(configs/extension.yaml `ollama_version`). Works on Kaggle, Colab or a laptop; a stopped run continues where it ended.

  python extension/run_extension.py --model gemma3_12b --pull --check            # download, verify, time one general prompt
  python extension/run_extension.py --model gemma3_12b --out out --pull
  python extension/run_extension.py --model gemma3_27b --out out --max-minutes 480   # stop cleanly before a time limit
  python extension/run_extension.py --list

The script refuses to run when the request file, the Ollama version, the model manifest or the weights differ from the
registered SHA-256 values, and sends no study question before the OSF deposit of Addendum 6 is recorded in the repository
(prereg/addenda/addendum_6_filed.json; update the clone with `git pull`). It never prints a model answer.
Output: <out>/<model>.jsonl (one row per request), <out>/<model>.stats.json and, when complete, <out>/<model>.sha256.
"""
from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc.run import engine, filing  # noqa: E402

INPUTS = ROOT / "extension" / "inputs"


def load_config() -> dict:
    import yaml

    return yaml.safe_load((ROOT / "configs" / "extension.yaml").read_text(encoding="utf-8"))


def check_inputs(folder: Path = INPUTS) -> Path:
    want, name = (folder / "SHA256SUMS").read_text(encoding="utf-8").split()
    p = folder / name
    got = engine.file_sha256(p)
    if got != want:
        raise SystemExit(f"STOP: {name} has SHA-256 {got[:12]}, registered {want[:12]} (re-clone the repository)")
    return p


def requests_for(rows: list[dict], model_key: str) -> list[dict]:
    """The request list of one model: the shared rows plus model key and request id."""
    return [dict(r, model_key=model_key, request_id=f"{r['question_id']}|{r['condition']}|{model_key}|0")
            for r in rows]


def body(req: dict, model: dict, cfg: dict) -> dict:
    """Ollama /api/chat body: the main study's body (engine.chat_body) with every repetition penalty switched off."""
    b = engine.chat_body(req, model["tag"], int(cfg["num_ctx"]), model.get("think"))
    b["options"].update(cfg["penalties"])
    return b


class Server:
    def __init__(self, url: str):
        import requests

        self.url, self.http = url.rstrip("/"), requests

    def version(self) -> str:
        return self.http.get(self.url + "/api/version", timeout=30).json()["version"]

    def pull(self, tag: str) -> None:
        with self.http.post(self.url + "/api/pull", json={"model": tag}, stream=True, timeout=7200) as r:
            last = ""
            for line in r.iter_lines():
                d = json.loads(line) if line else {}
                if d.get("error"):
                    raise SystemExit(f"STOP: pull {tag}: {d['error']}")
                if d.get("status") and d["status"] != last:
                    last = d["status"]
                    print(f"  {last}", flush=True)

    def info(self, tag: str) -> dict:
        tags = self.http.get(self.url + "/api/tags", timeout=30).json().get("models", [])
        m = next((x for x in tags if x.get("name") == tag), None)
        if m is None:
            raise SystemExit(f"STOP: the server has no model {tag}; add --pull")
        show = self.http.post(self.url + "/api/show", json={"model": tag}, timeout=60).json()
        return {"manifest": m["digest"], "weights": engine.weights_from_modelfile(show.get("modelfile", "")),
                "details": m.get("details")}

    def share(self, tag: str) -> float | None:
        for m in self.http.get(self.url + "/api/ps", timeout=10).json().get("models", []):
            if m.get("name") == tag and m.get("size"):
                return round((m.get("size_vram") or 0) / m["size"], 4)
        return None

    def chat(self, b: dict) -> dict:
        r = self.http.post(self.url + "/api/chat", json=b, timeout=1800)
        if r.status_code >= 400:
            return {"error": r.text[:300]}
        return r.json()


def check_model(model: dict, cfg: dict, version: str, info: dict) -> None:
    bad = []
    if version != cfg["ollama_version"]:
        bad.append(f"Ollama {version}, registered {cfg['ollama_version']}")
    for k in ("manifest", "weights"):
        if info[k] != model[k]:
            bad.append(f"{k} {str(info[k])[:12]}, registered {model[k][:12]}")
    if bad:
        raise SystemExit(f"STOP: {model['key']}: " + "; ".join(bad))


PROBE = "Hãy viết một đoạn văn khoảng 100 từ giới thiệu thủ đô Hà Nội."       # general knowledge, not a study question


def probe(server, model: dict, cfg: dict) -> dict:
    """Load the model and measure its speed on one fixed general-knowledge prompt; the answer is dropped."""
    req = {"messages": [{"role": "user", "content": PROBE}], "sampling": cfg["sampling"] | {"max_tokens": 128},
           "num_ctx": cfg["num_ctx"]}
    res = server.chat(body(req, model, cfg))
    if res.get("error"):
        raise SystemExit(f"STOP: {model['key']} does not load: {res['error'][:200]}")
    speed = (res.get("eval_count") or 0) / max(1e-9, (res.get("eval_duration") or 0) / 1e9)
    return {"model_key": model["key"], "tokens_per_s": round(speed, 1), "vram_share": server.share(model["tag"]),
            "load_s": round((res.get("load_duration") or 0) / 1e9, 1), "gpu": gpu_name(),
            "hours_at_100_tokens": round(1210 * 100 / speed / 3600, 1) if speed else None}


def gpu_name() -> str | None:
    import subprocess

    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"],
                             capture_output=True, text=True, timeout=20)
        return "; ".join(out.stdout.split("\n")).strip("; ") or None
    except (OSError, subprocess.SubprocessError):
        return None


def run(server, model: dict, cfg: dict, rows: list[dict], out: Path, limit: int | None = None,
        max_attempts: int = 3, max_minutes: float | None = None) -> dict:
    reqs = requests_for(rows, model["key"])
    out.mkdir(parents=True, exist_ok=True)
    p = out / f"{model['key']}.jsonl"
    engine.repair_tail(p)
    done, _ = engine.read_rows(p)
    todo, st = engine.pending(reqs, done, max_attempts)
    print(f"[{model['key']}] {st['done']} done, {len(todo)} to run", flush=True)
    todo = todo[:limit] if limit else todo
    label = f"ollama {cfg['ollama_version']} {model['tag']} {model['manifest'][:12]}"
    t0, share, sent, n_err, n_tok, n_len = time.time(), None, 0, 0, 0, 0
    with p.open("a", encoding="utf-8", newline="\n") as f:
        for i, r in enumerate(todo, 1):
            if max_minutes and time.time() - t0 > max_minutes * 60:
                print(f"[{model['key']}] time limit reached after {sent} requests; start again to continue", flush=True)
                break
            sent = i
            b, t1 = body(r, model, cfg), time.time()
            try:
                res = server.chat(b)
            except Exception as e:  # noqa: BLE001  (network or time-out: recorded, sent again by the next start)
                res = {"error": f"{type(e).__name__}: {str(e)[:300]}"}
            err = res.get("error")
            text = None if err else (res.get("message") or {}).get("content", "")
            lp = None if err else engine.token_logprobs(res)
            if share is None and not err:
                share = server.share(model["tag"])
            n_err += bool(err)
            n_tok += res.get("eval_count") or 0
            n_len += res.get("done_reason") == "length"
            f.write(json.dumps({"request_id": r["request_id"], "outputs": [text],
                                "tokens_in": res.get("prompt_eval_count"), "tokens_out": [res.get("eval_count")],
                                "model_key": model["key"], "prompt_hash": r["prompt_hash"], "error": err,
                                "token_logprobs": [lp], "done_reason": [res.get("done_reason")],
                                "options": b["options"], "seconds": round(time.time() - t1, 3), "engine": label},
                               ensure_ascii=False) + "\n")
            f.flush()
            if i % 25 == 0 or i == len(todo):
                s = (time.time() - t0) / i
                print(f"[{model['key']}] {i}/{len(todo)} · {s:.2f} s/request · {n_err} errors · "
                      f"about {s * (len(todo) - i) / 60:.0f} min left", flush=True)
    rows_all, _ = engine.read_rows(p)
    left, st = engine.pending(reqs, rows_all, max_attempts)
    stats = {"model_key": model["key"], "tag": model["tag"], "manifest": model["manifest"],
             "ollama": cfg["ollama_version"], "requests": len(reqs), "ok": st["done"], "left": len(left),
             "gave_up": st["gave_up"], "this_session": {"sent": sent, "errors": n_err, "tokens_out": n_tok,
                                                        "stopped_at_max_tokens": n_len, "vram_share": share,
                                                        "seconds": round(time.time() - t0, 1)},
             "gpu": gpu_name(), "platform": platform.platform()}
    sp = out / f"{model['key']}.stats.json"
    prev = json.loads(sp.read_text(encoding="utf-8")).get("sessions", []) if sp.exists() else []
    stats["sessions"] = prev + [stats.pop("this_session") | {"gpu": stats["gpu"]}]
    sp.write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf-8")
    if not left:
        h = engine.file_sha256(p)
        (out / f"{model['key']}.sha256").write_text(f"{h}  {p.name}\n", encoding="utf-8")
        print(f"[{model['key']}] COMPLETE · {st['done']}/{len(reqs)} answers\nSHA-256 {h}", flush=True)
    return stats


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="run_extension")
    ap.add_argument("--model", help="model key (see --list)")
    ap.add_argument("--out", default="out")
    ap.add_argument("--url", default="http://127.0.0.1:11434")
    ap.add_argument("--pull", action="store_true", help="download the model first")
    ap.add_argument("--check", action="store_true", help="verify server, model and inputs, time one general prompt; no study question")
    ap.add_argument("--limit", type=int, help="send at most N requests now")
    ap.add_argument("--max-minutes", type=float, help="stop cleanly after this many minutes")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    cfg = load_config()
    if a.list or not a.model:
        for m in cfg["models"]:
            print(f"{m['key']:16s} {m['tag']:18s} {m['params_b']:5.1f}B  {m['set']}")
        return 0
    model = next((m for m in cfg["models"] if m["key"] == a.model), None)
    if model is None:
        raise SystemExit(f"STOP: unknown model {a.model}; see --list")
    rows = [json.loads(x) for x in check_inputs().read_text(encoding="utf-8").splitlines()]
    srv = Server(a.url)
    if a.pull:
        print(f"pull {model['tag']}", flush=True)
        srv.pull(model["tag"])
    check_model(model, cfg, srv.version(), srv.info(model["tag"]))
    if a.check:
        print(f"[{model['key']}] OK: Ollama {cfg['ollama_version']}, manifest and weights as registered")
        r = probe(srv, model, cfg)
        Path(a.out).mkdir(parents=True, exist_ok=True)
        (Path(a.out) / f"{model['key']}.check.json").write_text(json.dumps(r, indent=1), encoding="utf-8")
        print(f"[{model['key']}] {json.dumps(r)}", flush=True)
        return 0
    try:
        filing.require_filed(ROOT)
    except filing.NotFiled as e:
        raise SystemExit(f"STOP: {e}") from e
    st = run(srv, model, cfg, rows, Path(a.out), a.limit, max_minutes=a.max_minutes)
    return 0 if not st["left"] else 1


if __name__ == "__main__":
    sys.exit(main())
