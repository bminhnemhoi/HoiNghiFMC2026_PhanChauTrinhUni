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
    # registration §2.5 'Record per call': the mean token log-probability of the answer span (open models), an RQ3
    # score feature; Ollama returns per-token log-probabilities when asked (top-level `logprobs`, docs.ollama.com/api/
    # chat). Addendum 1 required this check before the runs; it was found missing on 18/11/2026 (review M2 round 2).
    body["logprobs"] = True
    return body


def token_logprobs(js: dict) -> list[list] | None:
    """[[token, logprob], ...] of an Ollama /api/chat response (None when the runtime returned none)."""
    lp = js.get("logprobs")
    if not lp:
        return None
    return [[x.get("token", ""), float(x["logprob"])] for x in lp if x.get("logprob") is not None]


def answer_logprob(text: str | None, toklp: list[list] | None) -> float | None:
    """Mean token log-probability of the ANSWER SPAN (registration §2.5): the tokens overlapping the span that the
    frozen grader reads (vnsoc.grade.answer_span: the value after the last answer line, else the whole output).
    Character offsets come from the concatenated token strings; None when the span cannot be located (the registered
    missing-value rule of §5.1.7 then applies)."""
    if not text or not toklp:
        return None
    from vnsoc.grade import answer_span

    span, method = answer_span(text)
    joined = "".join(t for t, _ in toklp)
    if not span:
        return None
    start = joined.rfind(span) if method == "answer_line" else joined.find(span[: max(1, min(len(span), 40))])
    if start < 0:
        return None
    end = start + len(span) if method == "answer_line" else len(joined)
    pos, vals = 0, []
    for tok, lp in toklp:
        a, b = pos, pos + len(tok)
        if b > start and a < end:
            vals.append(lp)
        pos = b
    return sum(vals) / len(vals) if vals else None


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


# ----------------------------------------------------------------------------------------------- registered inputs
class InputChanged(RuntimeError):
    pass


def file_sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def registered_inputs(root=None) -> dict:
    import yaml

    from vnsoc.paths import paths

    return yaml.safe_load((paths(root).configs / "registered_inputs.yaml").read_text(encoding="utf-8"))


def verify_registered(group: str, root=None, only=None) -> dict:
    """SHA-256 of the files of `group` ('analysis' | 'runs') of configs/registered_inputs.yaml (optionally `only`
    those paths, repo-relative) against the registered values; raises InputChanged on a missing or changed file
    (review M2 round 2: rev-editor#3, rev-methods#8). Returns {path: sha256}."""
    from vnsoc.paths import paths

    P = paths(root)
    reg = registered_inputs(root).get(group) or {}
    want = {k: v for k, v in reg.items() if only is None or k in set(only)}
    if only is not None:
        missing_keys = set(only) - set(reg)
        if missing_keys:
            raise InputChanged(f"không có trong configs/registered_inputs.yaml [{group}]: {sorted(missing_keys)}")
    out = {}
    for rel, h in want.items():
        p = P.root / rel
        if not p.exists():
            raise InputChanged(f"thiếu tệp đã đăng ký: {rel}")
        got = file_sha256(p)
        if got != h:
            raise InputChanged(f"{rel}: SHA-256 {got[:12]} khác giá trị đăng ký {h[:12]} (configs/registered_inputs.yaml)")
        out[rel] = got
    return out


def require_registered_request_file(requests_path, root=None) -> None:
    """A stage=main request file must be one of the registered request files, unchanged, with its prompts/index
    siblings and the inputs they were built from (retrieved excerpts, run plan)."""
    from vnsoc.paths import paths

    P = paths(root)
    try:
        rel = Path(requests_path).resolve().relative_to(P.root.resolve()).as_posix()
    except ValueError as e:
        raise InputChanged(f"tệp yêu cầu chạy chính {requests_path} nằm ngoài dự án") from e
    reg = registered_inputs(root).get("runs") or {}
    if rel not in reg:
        raise InputChanged(f"tệp yêu cầu chạy chính {rel} không phải tệp đã đăng ký")
    folder = rel.rsplit("/", 1)[0]
    only = [k for k in reg if k.startswith(folder + "/")] + [k for k in reg if not k.startswith("data/runs/")]
    verify_registered("runs", root, only=only)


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
