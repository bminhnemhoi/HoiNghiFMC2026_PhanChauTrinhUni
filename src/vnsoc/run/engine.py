"""Shared engine helpers for the main runs (R2.1; review/M2 rev-feasibility#3–#6, #9–#11).

Used by the laptop runner (vnsoc.run.ollama_local) and the Modal runner (scripts/modal_ollama.py) so both send the same
request body and keep the same resume rules:

* Pins (configs/models.yaml `local_engine`): Ollama version, manifest SHA-256 (= the `digest` of /api/tags) and the
  SHA-256 of the GGUF weights layer of every registered tag. A runner refuses to start when any of them differs.
* Sampling seeds: the greedy answer (sample 0) keeps the registered seed 0; the k-th RQ3 signal sample at A2 uses
  `sample_seed(question_id, "A2", k)` = int(first 8 hex digits of SHA-256("20261001|<question_id>|A2|<k>")) mod
  (2^31 − 1) (prereg §2.6 "fixed per request and stored in the run records"; **Operationalisation**, Addendum 4).
* Resume: a truncated last line (crash, power loss) is skipped instead of breaking json.loads; a request whose rows
  all carry an error is sent again, at most `max_attempts` times in total.
* Main-run gate: requests built for the main study carry `"stage": "main"`; the runners refuse them until the
  human gate that uploads the addenda to OSF (HG4.14: Addenda 2–4 + Annex A) is done (rev-editor#5).
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

PROJECT_SEED = 20261001
SEED_MOD = 2_147_483_647
MAIN_GATE = "HG4.14"           # OSF upload of Addenda 2–4 (+ Annex A), after milestone M2 (rev-editor#5)
_BLOB = re.compile(r"sha256[-:]([0-9a-f]{64})")


class EngineMismatch(RuntimeError):
    """The serving engine or model differs from the registered pins."""


class GateNotDone(RuntimeError):
    """A main-study request was about to run before the registered human gate was done."""


def _models_yaml(root=None) -> dict:
    import yaml

    from vnsoc.paths import paths

    return yaml.safe_load((paths(root).configs / "models.yaml").read_text(encoding="utf-8"))


def engine_config(root=None) -> dict:
    return _models_yaml(root)["local_engine"]


def pin(model_key: str, root=None) -> dict:
    pins = engine_config(root)["pins"]
    if model_key not in pins:
        raise KeyError(f"{model_key}: không có trong configs/models.yaml local_engine.pins")
    return pins[model_key]


# ----------------------------------------------------------------------------------------------- request bodies
def sample_seed(question_id: str, condition: str, sample_idx: int) -> int:
    """Seed of a request: 0 for the greedy answer, a fixed per-request value for the k-th signal sample."""
    if sample_idx == 0:
        return 0
    h = hashlib.sha256(f"{PROJECT_SEED}|{question_id}|{condition}|{sample_idx}".encode()).hexdigest()
    return int(h[:8], 16) % SEED_MOD or 1


def chat_body(req: dict, tag: str, num_ctx: int, think: bool | None = None) -> dict:
    """Ollama /api/chat body. Decoding comes only from the request (`sampling`: temperature, top_p, max_tokens, seed;
    `num_ctx` of the request, else the runner default); `think` is sent only for models registered with a thinking
    switch (Qwen3: false)."""
    s = req.get("sampling") or {}
    body = {"model": tag, "messages": req["messages"], "stream": False,
            "options": {"temperature": s.get("temperature", 0.0), "num_predict": s.get("max_tokens", 128),
                        "seed": s.get("seed", 0), "num_ctx": int(req.get("num_ctx") or num_ctx),
                        "top_p": s.get("top_p", 1.0)}}
    if think is not None:
        body["think"] = think
    return body


# ----------------------------------------------------------------------------------------------- resume
def read_rows(path) -> tuple[list[dict], int]:
    """Rows of a raw output file and the number of unreadable lines (a truncated last line is skipped)."""
    p = Path(path)
    if not p.exists():
        return [], 0
    rows, bad = [], 0
    for ln in p.read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        try:
            rows.append(json.loads(ln))
        except json.JSONDecodeError:
            bad += 1
    return rows, bad


def repair_tail(path) -> bool:
    """Cut a truncated last line so that appended rows start on a clean line. Returns True when it cut something."""
    p = Path(path)
    if not p.exists() or p.stat().st_size == 0:
        return False
    data = p.read_bytes()
    if data.endswith(b"\n"):
        last = data.rstrip(b"\n").rsplit(b"\n", 1)[-1]
        try:
            json.loads(last.decode("utf-8"))
            return False
        except (json.JSONDecodeError, UnicodeDecodeError):
            keep = data.rstrip(b"\n")[: -len(last)] if last else data
    else:
        cut = data.rfind(b"\n")
        keep = data[: cut + 1] if cut >= 0 else b""
    p.write_bytes(keep)
    return True


def is_ok(row: dict) -> bool:
    outs = row.get("outputs")
    text = outs[0] if isinstance(outs, list) and outs else row.get("raw_output")
    return not row.get("error") and text is not None


def pending(reqs: list[dict], rows: list[dict], max_attempts: int = 3) -> tuple[list[dict], dict]:
    """Requests still to send: never answered successfully and tried fewer than `max_attempts` times."""
    ok = {r["request_id"] for r in rows if is_ok(r)}
    fails = Counter(r["request_id"] for r in rows if not is_ok(r))
    todo = [q for q in reqs if q["request_id"] not in ok and fails[q["request_id"]] < max_attempts]
    gave_up = sorted(rid for rid, n in fails.items() if rid not in ok and n >= max_attempts)
    return todo, {"done": len(ok), "error_rows": sum(fails.values()), "gave_up": gave_up}


def dedupe(rows: list[dict]) -> list[dict]:
    """One row per request_id: the last successful row, else the last row (for vnsoc.run.collect)."""
    best: dict[str, dict] = {}
    for r in rows:
        rid = r["request_id"]
        if rid not in best or is_ok(r) or not is_ok(best[rid]):
            best[rid] = r
    return list(best.values())


# ----------------------------------------------------------------------------------------------- pins
def weights_from_modelfile(modelfile: str) -> str | None:
    """SHA-256 of the weights blob named on the FROM line of `/api/show` (…/blobs/sha256-<hex>)."""
    for line in (modelfile or "").splitlines():
        if line.strip().upper().startswith("FROM"):
            m = _BLOB.search(line)
            if m:
                return m.group(1)
    return None


def manifest_path(models_dir, tag: str) -> Path:
    name, _, ver = tag.partition(":")
    parts = name.split("/")
    if len(parts) == 1:
        host, ns, nm = "registry.ollama.ai", "library", parts[0]
    elif len(parts) == 2:
        host, ns, nm = "registry.ollama.ai", parts[0], parts[1]
    else:
        host, ns, nm = parts[0], "/".join(parts[1:-1]), parts[-1]
    return Path(models_dir) / "manifests" / host / ns / nm / (ver or "latest")


def manifest_info(models_dir, tag: str) -> dict:
    raw = manifest_path(models_dir, tag).read_bytes()
    d = json.loads(raw)
    layers = {lay["mediaType"].rsplit(".", 1)[-1]: lay["digest"].split(":", 1)[-1] for lay in d.get("layers", [])}
    return {"manifest": hashlib.sha256(raw).hexdigest(), "weights": layers.get("model"), "layers": layers}


def check_pins(model_key: str, version: str | None, manifest: str | None, weights: str | None, root=None,
               require_manifest: bool = True) -> dict:
    """Raise EngineMismatch unless the served engine/model equals the registered pins. `manifest` may be a prefix
    (/api/tags gives the full digest; older records keep 12 characters)."""
    eng = engine_config(root)
    p = eng["pins"][model_key]
    bad = []
    if version != eng["ollama_version"]:
        bad.append(f"Ollama {version} ≠ {eng['ollama_version']} đã đăng ký")
    if not weights or weights != p["weights"]:
        bad.append(f"blob trọng số {str(weights)[:12]} ≠ {p['weights'][:12]}")
    if require_manifest and (not manifest or not p["manifest"].startswith(manifest[:12]) or
                             (len(manifest) == 64 and manifest != p["manifest"])):
        bad.append(f"manifest {str(manifest)[:12]} ≠ {p['manifest'][:12]}")
    if bad:
        raise EngineMismatch(f"{model_key}: " + "; ".join(bad))
    return {"model_key": model_key, "tag": p["tag"], "ollama": version, "manifest": p["manifest"],
            "weights": p["weights"]}


# ----------------------------------------------------------------------------------------------- gate
def gate_done(gate: str = MAIN_GATE, root=None) -> bool:
    from vnsoc.paths import paths

    prog = json.loads((paths(root).state / "progress.json").read_text(encoding="utf-8"))
    tasks = prog.get("tasks", prog)
    t = tasks.get(gate) if isinstance(tasks, dict) else next((x for x in tasks if x.get("id") == gate), None)
    return bool(t) and t.get("status") == "done"


def require_gate(reqs: list[dict], root=None, gate: str = MAIN_GATE) -> None:
    if any(r.get("stage") == "main" for r in reqs) and not gate_done(gate, root):
        raise GateNotDone(f"yêu cầu chạy chính bị chặn: cổng {gate} (tải Addendum 2–4 lên OSF) chưa xong")
