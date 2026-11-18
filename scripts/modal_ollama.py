"""Run a request file on a Modal cloud GPU with the SAME engine as the laptop (R2.1; review/M2 rev-feasibility#4–#6,
#10, #11): Ollama at the registered version (configs/models.yaml local_engine.ollama_version) serving the registered
tag, the same request body (vnsoc.run.engine.chat_body) and the same resume rules.

* Model set-up: library tags are pulled; a locally created tag (vistral-7b-chat-vnsoc, D33) is re-created with
  POST /api/create from its registered spec (configs/ollama/vistral-7b-chat-vnsoc.json) after pulling the base GGUF.
  The container refuses to serve unless the GGUF weights blob equals the registered SHA-256; the manifest digest,
  template and parameters are compared with the laptop pins and reported (a different manifest is refused unless
  --accept-manifest, because a newer Ollama can write a different config layer for the same weights).
* Chunks: at most --chunk requests (default 500) and about --max-chunk-minutes of work per remote call; rows are
  appended after every chunk, a failed/preempted chunk is retried (3 tries), a resume sends only what is missing.
* Money: before every chunk the cost is estimated (measured wall seconds per request × GPU rate × overhead) and
  added to state/modal_ledger.csv; the run stops before the cap configs/budget.yaml modal.cap_usd would be passed.
* Main-study requests (`"stage": "main"`) are refused until the OSF-addenda gate HG4.14 is done.

  MODAL_PROFILE=vnsoc .venv/Scripts/modal run scripts/modal_ollama.py --requests <requests.jsonl> \
      --model-key vistral_7b --out <raw.jsonl> [--limit N] [--dry-run] [--check-only] [--job R2.10]
--dry-run starts no container (prints counts, pins and the cost estimate); --check-only starts one container, sets the
model up and prints the served version/manifest/weights/template without sending a request.
"""
# No `from __future__ import annotations`: Modal reads the class-parameter annotation (`spec: str`) as a real type.
import csv
import datetime as dt
import json
import time
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
import os as _os

# Rates from `modal billing rates` on 18/11/2026 (USD per hour, GPU only).
GPU_RATES = {"T4": 0.59, "L4": 0.80, "A10G": 1.10, "L40S": 1.95, "A100-40GB": 2.10, "A100-80GB": 2.50, "H100": 3.95}
OVERHEAD = 1.35                      # CPU + memory: 26/10 billing L4 0.1013 + CPU 0.030 + RAM 0.0029 USD (≈ 1.33×)
SCALEDOWN_S = 240                    # idle seconds billed after the last chunk before the container stops


def _engine_cfg() -> dict:
    import yaml

    return yaml.safe_load((ROOT / "configs" / "models.yaml").read_text(encoding="utf-8"))["local_engine"]


def _registered_gpu() -> str:
    try:
        return str(_engine_cfg()["modal_gpu"])
    except Exception:  # noqa: BLE001  (inside the container configs/ is not shipped; the image env carries the GPU)
        return _os.environ.get("VNSOC_MODAL_GPU", "A10G")


# GPU type (D65, Addendum 4 §5): configs/models.yaml local_engine.modal_gpu; VNSOC_MODAL_GPU overrides it for
# benchmarks only (main-stage requests refuse any other GPU, see main()).
GPU = _os.environ.get("VNSOC_MODAL_GPU") or _registered_gpu()
GPU_USD_PER_S = GPU_RATES[GPU] / 3600


try:                                 # local process (modal run): read the pinned version; the container gets it baked
    OLLAMA_VERSION = _engine_cfg()["ollama_version"]
except Exception:  # noqa: BLE001
    import os

    OLLAMA_VERSION = os.environ.get("VNSOC_OLLAMA_VERSION", "0.40.16")

image = (modal.Image.debian_slim(python_version="3.12")
         .apt_install("curl", "ca-certificates", "zstd")
         .run_commands(f"curl -fsSL https://ollama.com/install.sh | OLLAMA_VERSION={OLLAMA_VERSION} sh")
         .pip_install("requests", "pyyaml")
         .env({"VNSOC_OLLAMA_VERSION": OLLAMA_VERSION, "VNSOC_MODAL_GPU": GPU})
         .add_local_python_source("vnsoc"))
models_vol = modal.Volume.from_name("vnsoc-ollama-models", create_if_missing=True)
app = modal.App("vnsoc-ollama", image=image)


@app.cls(gpu=GPU, volumes={"/root/.ollama": models_vol}, timeout=45 * 60, scaledown_window=240)
class Server:
    spec: str = modal.parameter()     # JSON: model_key, pin (tag, weights, manifest, create_from spec, base_tag), think

    @modal.enter()
    def start(self):
        import subprocess

        import requests

        from vnsoc.run.engine import weights_from_modelfile

        import os

        self.s = json.loads(self.spec)
        self.url = "http://127.0.0.1:11434"
        self.par = int(self.s.get("parallel", 1) or 1)
        env = dict(os.environ, OLLAMA_NUM_PARALLEL=str(self.par), OLLAMA_MAX_LOADED_MODELS="1")
        self.log = open("/tmp/ollama.log", "w")          # noqa: SIM115  (kept open for the server's lifetime)
        self.srv = subprocess.Popen(["ollama", "serve"], stdout=self.log, stderr=subprocess.STDOUT, env=env)
        for _ in range(90):
            try:
                requests.get(self.url + "/api/version", timeout=2)
                break
            except Exception:  # noqa: BLE001
                time.sleep(1)
        pin, tag = self.s["pin"], self.s["pin"]["tag"]
        names = {m.get("name") for m in requests.get(self.url + "/api/tags", timeout=30).json().get("models", [])}
        if tag not in names and f"{tag}:latest" not in names:
            if pin.get("create"):     # locally created tag (D33): pull the GGUF, then create with the registered spec
                if pin["base_tag"] not in names:
                    subprocess.run(["ollama", "pull", pin["base_tag"]], check=True)
                r = requests.post(self.url + "/api/create", json=pin["create"], timeout=1800)
                r.raise_for_status()
            else:
                subprocess.run(["ollama", "pull", tag], check=True)
            models_vol.commit()
        tags = requests.get(self.url + "/api/tags", timeout=30).json().get("models", [])
        m = next(x for x in tags if x.get("name") in (tag, f"{tag}:latest"))
        show = requests.post(self.url + "/api/show", json={"model": tag}, timeout=60).json()
        self.info = {"ollama": requests.get(self.url + "/api/version", timeout=10).json().get("version"),
                     "manifest": m.get("digest"), "weights": weights_from_modelfile(show.get("modelfile", "")),
                     "template": show.get("template"), "parameters": show.get("parameters"),
                     "quantization": (m.get("details") or {}).get("quantization_level")}
        self.ok = (self.info["weights"] == pin["weights"] and self.info["ollama"] == self.s["ollama_version"])
        # host provenance (review M2 round 2): outputs of two of three models differed between some containers, so the
        # GPU, driver and the compute library Ollama selected are recorded with every container
        try:
            q = subprocess.run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total,vbios_version",
                                "--format=csv,noheader"], capture_output=True, text=True, timeout=30).stdout.strip()
        except Exception as e:  # noqa: BLE001
            q = f"nvidia-smi failed: {e}"
        self.info["gpu_host"] = q
        self.info["cuda_env"] = {k: os.environ.get(k) for k in ("CUDA_VERSION", "NVIDIA_DRIVER_CAPABILITIES")}
        self.info["container"] = os.environ.get("MODAL_TASK_ID")

    def _compute_lines(self) -> list[str]:
        try:
            with open("/tmp/ollama.log", encoding="utf-8", errors="replace") as f:
                return [ln.strip()[:400] for ln in f if "inference compute" in ln or "library=" in ln][:6]
        except OSError:
            return []

    @modal.method()
    def describe(self) -> dict:
        return {**self.info, "ok": self.ok, "ollama_compute": self._compute_lines()}

    @modal.method()
    def run_chunk(self, reqs: list[dict]) -> dict:
        import requests

        from vnsoc.run.engine import chat_body, token_logprobs

        if not self.ok:
            raise RuntimeError(f"engine/blob khác pin: {self.info}")
        tag = self.s["pin"]["tag"]
        label = (f"ollama {self.info['ollama']} {tag} {self.info['quantization']} {self.info['manifest'][:12]} "
                 f"modal-{GPU}" + (f" par{self.par}" if self.par > 1 else ""))

        def one(r: dict) -> dict:
            body = chat_body(r, tag, self.s["num_ctx"], self.s.get("think"))
            t1 = time.time()
            try:
                res = requests.post(self.url + "/api/chat", json=body, timeout=900)
                js = res.json() if res.content else {}
                err = js.get("error") or (None if res.ok else f"HTTP {res.status_code}")
                text = None if err else (js.get("message") or {}).get("content", "")
                tin, tout, why = js.get("prompt_eval_count"), js.get("eval_count"), js.get("done_reason")
                tlp = None if err else token_logprobs(js)
            except Exception as e:  # noqa: BLE001
                text, err, tin, tout, why = None, f"{type(e).__name__}: {str(e)[:300]}", None, None, None
                tlp = None
            # `container`: Modal task id. Ollama reuses the cached prompt prefix of the previous request in the same
            # container, so an exact replay needs the same request order and the same container boundaries (D65).
            return {"request_id": r["request_id"], "outputs": [text], "tokens_in": tin, "tokens_out": [tout],
                    "cum_logprob": [sum(x[1] for x in tlp) if tlp else None], "token_logprobs": [tlp],
                    "model_key": self.s["model_key"], "error": err, "done_reason": [why],
                    "options": body["options"], "seconds": round(time.time() - t1, 3), "engine": label,
                    "parallel": self.par, "container": _os.environ.get("MODAL_TASK_ID")}

        t0 = time.time()
        if self.par > 1:                 # N requests in flight; Ollama batches them (OLLAMA_NUM_PARALLEL = N)
            from concurrent.futures import ThreadPoolExecutor

            with ThreadPoolExecutor(max_workers=self.par) as ex:
                out = list(ex.map(one, reqs))
        else:
            out = [one(r) for r in reqs]
        return {"rows": out, "seconds": round(time.time() - t0, 1)}


# ------------------------------------------------------------------------------------------------ ledger
LEDGER = ROOT / "state" / "modal_ledger.csv"
FIELDS = ["time", "job", "model_key", "chunk", "n_requests", "wall_s", "est_usd", "cum_usd", "note"]


def ledger_total() -> float:
    if not LEDGER.exists():
        return 0.0
    with LEDGER.open(encoding="utf-8") as f:
        return round(sum(float(r["est_usd"] or 0) for r in csv.DictReader(f)), 4)


def ledger_add(**row) -> None:
    new = not LEDGER.exists()
    with LEDGER.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow({k: row.get(k, "") for k in FIELDS})


def _modal_cfg() -> dict:
    import yaml

    return yaml.safe_load((ROOT / "configs" / "budget.yaml").read_text(encoding="utf-8"))["modal"]


def cap_usd() -> float:
    return float(_modal_cfg()["cap_usd"])


def job_total(job: str) -> float:
    if not LEDGER.exists() or not job:
        return 0.0
    with LEDGER.open(encoding="utf-8") as f:
        return round(sum(float(r["est_usd"] or 0) for r in csv.DictReader(f) if r["job"] == job), 4)


def _spec(model_key: str, parallel: int = 1) -> dict:
    eng = _engine_cfg()
    p = dict(eng["pins"][model_key])
    if p.get("create_from"):
        p["create"] = json.loads((ROOT / p["create_from"]).read_text(encoding="utf-8"))
    return {"model_key": model_key, "pin": p, "think": p.get("think"), "num_ctx": eng.get("num_ctx", 8192),
            "ollama_version": eng["ollama_version"], "parallel": int(parallel)}


@app.local_entrypoint()
def main(requests: str, model_key: str, out: str, limit: int = 0, dry_run: bool = False, check_only: bool = False,
         chunk: int = 500, max_chunk_minutes: int = 30, sec_per_request: float = 3.0, job: str = "",
         accept_manifest: bool = False, parallel: int = 1, max_usd: float = 0.0):
    from vnsoc.run import engine
    from vnsoc.run.plan import load_requests

    spec = _spec(model_key, parallel)
    pin = spec["pin"]
    eng = _engine_cfg()
    reqs = load_requests(requests, model_key)
    engine.require_gate(reqs)
    if any(r.get("stage") == "main" for r in reqs):   # D65 / Addendum 4 §5
        nb = _modal_cfg().get("not_before")
        if nb and dt.date.today().isoformat() < str(nb):
            raise SystemExit(f"chặn: yêu cầu chạy chính trước ngày {nb} (configs/budget.yaml modal.not_before)")
        if GPU != _registered_gpu():
            raise SystemExit(f"chặn: chạy chính phải dùng GPU {_registered_gpu()} (đang {GPU})")
        if parallel != 1:
            raise SystemExit("chặn: chạy chính tuần tự (parallel = 1), Addendum 4 §5")
        if accept_manifest:
            raise SystemExit("chặn: --accept-manifest chỉ dùng cho phép đo thử; manifest Modal hợp lệ ghim ở manifest_alt")
        if not max_usd:
            raise SystemExit("chặn: chạy chính cần --max-usd (trần con của job, tổng các job <= modal.cap_usd)")
        engine.require_registered_request_file(requests)      # registered request/prompt files (Addendum 4 §4)
    outp = Path(out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    engine.repair_tail(outp)
    rows, bad = engine.read_rows(outp)
    todo, st = engine.pending(reqs, rows, eng.get("max_attempts", 3))
    todo = todo[:limit] if limit else todo
    spent, cap = ledger_total(), cap_usd()
    est_all = len(todo) * sec_per_request * GPU_USD_PER_S * OVERHEAD
    print(f"{model_key}: {len(todo)} yêu cầu cần chạy ({st['done']} đã xong, {len(st['gave_up'])} bỏ sau "
          f"{eng.get('max_attempts', 3)} lần) · Modal {GPU} · Ollama {spec['ollama_version']} · tag {pin['tag']}\n"
          f"  pin manifest {pin['manifest'][:12]} · pin trọng số {pin['weights'][:12]}"
          + (f" · base {pin.get('base_tag')} ({str(pin.get('base_manifest'))[:12]})" if pin.get("create") else "")
          + f"\n  ước tính {est_all:.2f} USD ở {sec_per_request} s/yêu cầu · sổ chi {spent:.2f}/{cap:.2f} USD")
    if dry_run:
        return
    srv = Server(spec=json.dumps(spec))
    t_start = time.time()
    d = srv.describe.remote()          # first call: container start + model pull/create + load (billed)
    start_s = time.time() - t_start
    ledger_add(time=dt.datetime.now().isoformat(timespec="seconds"), job=job, model_key=model_key, chunk="start",
               n_requests=0, wall_s=round(start_s, 1), est_usd=round(start_s * GPU_USD_PER_S * OVERHEAD, 4),
               cum_usd="", note=f"container start ({GPU}; {str(d.get('gpu_host'))[:80]}; {d.get('container')})")
    print(f"  phục vụ: Ollama {d['ollama']} · manifest {str(d['manifest'])[:12]} · trọng số {str(d['weights'])[:12]}"
          f" · khớp pin: {d['ok']} · khởi động {start_s:.0f} s")
    print(f"  máy: {d.get('gpu_host')} · {d.get('container')}")
    for x in (d.get("ollama_compute") or [])[:2]:
        print(f"  ollama: {x}")
    alt = pin.get("manifest_alt") or []
    manifest_ok = d["manifest"] == pin["manifest"] or d["manifest"] in alt
    template_ok = (not pin.get("create")) or d.get("template") == pin["create"].get("template")
    if not template_ok:
        raise SystemExit("dừng: template phục vụ khác spec đăng ký (configs/ollama/*.json)")
    if not manifest_ok:
        print(f"  CẢNH BÁO: manifest {str(d['manifest'])[:12]} không thuộc pin {[x[:12] for x in [pin['manifest'], *alt]]}")
        if not accept_manifest and not check_only:
            raise SystemExit("dừng: manifest khác pin (đo thử: --accept-manifest khi trọng số + template giống)")
    if check_only or not d["ok"]:
        ledger_add(time=dt.datetime.now().isoformat(timespec="seconds"), job=job, model_key=model_key, chunk="idle",
                   n_requests=0, wall_s=SCALEDOWN_S, est_usd=round(SCALEDOWN_S * GPU_USD_PER_S * OVERHEAD, 4),
                   cum_usd="", note="scaledown window (billed)")
        if not d["ok"]:
            raise SystemExit("dừng: phiên bản Ollama hoặc blob trọng số khác pin")
        return
    per_req = sec_per_request
    size = max(1, min(chunk, int(max_chunk_minutes * 60 / max(per_req, 0.05))))
    i, n_chunk = 0, 0
    while i < len(todo):
        part = todo[i:i + size]
        est = len(part) * per_req * GPU_USD_PER_S * OVERHEAD
        idle = SCALEDOWN_S * GPU_USD_PER_S * OVERHEAD
        if ledger_total() + est + idle > cap:
            print(f"DỪNG trước trần: sổ chi {ledger_total():.2f} + khúc {est:.2f} + chờ tắt {idle:.2f} > {cap:.2f} USD")
            break
        if max_usd and job_total(job) + est + idle > max_usd:
            print(f"DỪNG trước trần con của job {job}: {job_total(job):.2f} + {est:.2f} + {idle:.2f} > {max_usd:.2f} USD")
            break
        res, t0 = None, time.time()
        for attempt in range(1, 4):
            t0 = time.time()
            try:
                res = srv.run_chunk.remote(part)
                break
            except Exception as e:  # noqa: BLE001  (preemption, timeout, transient)
                wall = time.time() - t0
                ledger_add(time=dt.datetime.now().isoformat(timespec="seconds"), job=job, model_key=model_key,
                           chunk=f"{n_chunk}#fail{attempt}", n_requests=0, wall_s=round(wall, 1),
                           est_usd=round(wall * GPU_USD_PER_S * OVERHEAD, 4), cum_usd="", note=str(e)[:120])
                print(f"  khúc {n_chunk} lỗi lần {attempt}: {e}")
        if res is None:
            print("DỪNG: khúc thất bại 3 lần")
            break
        wall = time.time() - t0
        with outp.open("a", encoding="utf-8") as f:
            for row in res["rows"]:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        usd = wall * GPU_USD_PER_S * OVERHEAD
        ledger_add(time=dt.datetime.now().isoformat(timespec="seconds"), job=job, model_key=model_key,
                   chunk=n_chunk, n_requests=len(part), wall_s=round(wall, 1), est_usd=round(usd, 4),
                   cum_usd=round(ledger_total() + usd, 4), note=Path(requests).name)
        per_req = max(wall / len(part), 0.05)
        size = max(1, min(chunk, int(max_chunk_minutes * 60 / per_req)))
        n_err = sum(1 for r in res["rows"] if r.get("error"))
        print(f"  khúc {n_chunk}: {len(part)} yêu cầu, {wall:.0f} s wall ({per_req:.2f} s/yêu cầu), {n_err} lỗi, "
              f"~{usd:.3f} USD · sổ chi {ledger_total():.2f}/{cap:.2f}")
        i += len(part)
        n_chunk += 1
    ledger_add(time=dt.datetime.now().isoformat(timespec="seconds"), job=job, model_key=model_key, chunk="idle",
               n_requests=0, wall_s=SCALEDOWN_S, est_usd=round(SCALEDOWN_S * GPU_USD_PER_S * OVERHEAD, 4), cum_usd="",
               note="scaledown window after the last chunk (billed)")
    stats = {"model_key": model_key, **{k: d[k] for k in ("ollama", "manifest", "weights", "quantization")},
             "gpu_host": d.get("gpu_host"), "ollama_compute": d.get("ollama_compute"), "container": d.get("container"),
             "hardware": f"modal-{GPU}", "parallel": parallel, "requests_sent": i, "resume": {**st, "unreadable_lines": bad},
             "ledger_usd": ledger_total(), "cap_usd": cap, "job": job}
    Path(str(outp) + ".stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False))
