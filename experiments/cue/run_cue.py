"""Run one model of the cue session (experiment id `cue`) on a local Ollama server and write its raw outputs.

Needs only the code bundle (src/vnsoc, five files of configs/, experiments/cue), Python >= 3.10 with `requests` and
`pyyaml`, and an Ollama server of the registered version (configs/models.yaml local_engine). A stopped run continues
where it ended.

  python experiments/cue/run_cue.py --list
  python experiments/cue/run_cue.py --gate                                      # approval, plan record, inputs; no server
  python experiments/cue/run_cue.py --model qwen3_8b --pull --check --out out   # server, pins, inputs, one general prompt
  python experiments/cue/run_cue.py --model qwen3_8b --out out --max-minutes 240

Before the first study request of a run, in this order (any failure ends with "STOP: ..." and nothing is sent):
  (a) the author approved the three new sentences     vnsoc.run.cuespec.require_approved
  (b) the plan record exists, is valid and complete   vnsoc.run.cuegate.require_plan (experiments/cue/plan_filed.json):
                                                      an OSF deposit or a commit shown to be earlier than now, the plan
                                                      text with its SHA-256, and a listed SHA-256 for the request file,
                                                      the PX assignment and configs/cuespec.yaml
  (c) the request file is the built one, is built     cuespec.check_config, cuespec.load (SHA256SUMS), row shape, counts;
      from the approved sentences and is the one of   every GI, EX and EN prompt starts with its sentence of
      the plan record                                 configs/cuespec.yaml and ends with the registered answer line;
                                                      both input files and configs/cuespec.yaml have the SHA-256 values
                                                      of the plan record
  (d) the server is the registered engine and model   Ollama version, manifest (or a registered manifest_alt), weights
                                                      and, for a tag built with /api/create, its template
  (e) the hardware is the one of the fixed design     every GPU is configs/cuespec.yaml engine.gpu; the model, loaded
                                                      with one general-knowledge prompt, is entirely on the GPU
  (f) the output file belongs to this session         no unreadable line; every stored row has the id, prompt hash,
                                                      model, cell, block and decoding options of its request and the
                                                      label of the registered engine, tag and manifest; the plan record
                                                      is the one the first session read
(a) to (e) are `pass_gates`, the only maker of the pass that `run` requires: `run` sends nothing without it.
`--check` runs (c) without the plan record and (d), reports (a), (b), (e) and times the general-knowledge prompt. It
sends no study question and works without approval and without a plan record. `--gate` runs (a), (b), (c) and
contacts no server.

Decoding is engine.chat_body, unchanged: the registered main decoding of every row (temperature 0, seed 0, 128 new
tokens, num_ctx 4096), `think: false` for Qwen3 only, no penalty override.

Tries. A request is tried at most three times. A try is a request that got an HTTP reply: an answer, an error reply,
or an answer that the server cut off without saying why it ended (no error and no `done_reason`; decision D104: the
row is stored as the server gave it and the request is sent again). A failure with NO HTTP reply (the connection was
refused, reset or timed out; `error` starts with "no reply:") is stored too but is not one of the three tries, so a
dead server cannot use up the tries of requests the model never saw; a request with six such failures is given up.
After five failed requests in a row (of any kind) the session ends.

Output: <out>/<model>.jsonl (one row per try: the row of extension/run_extension.py plus `cell` and `block`),
<out>/<model>.stats.json (counts, `first_request_at`, and per session: times, counters, the SHA-256 of the plan
record, the input hashes and the pins found) and, when nothing is left to send, <out>/<model>.sha256.
The script never prints or logs a model answer.
Exit code: 0 every request has a complete answer; 2 nothing is left to send but some requests have no complete answer;
3 the session stopped with requests left (time limit, --limit, failures in a row); 1 with "STOP: ..." a check failed.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import platform
import signal
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc.run import cuegate, cuespec, engine  # noqa: E402
from vnsoc.run.prompts import conditions  # noqa: E402

EXPERIMENT = "cue"
MAX_TRIES = 3
MAX_ERRORS_IN_A_ROW = 5
NO_REPLY = "no reply"                                                     # start of `error` when no HTTP reply came
NO_REPLY_MAX = 6                                                          # such failures before a request is given up
CUT = "incomplete reply: the server gave no done_reason"                  # D104
PROBE = "Hãy viết một đoạn văn khoảng 100 từ giới thiệu thủ đô Hà Nội."       # general knowledge, not a study question
CANNOT_CONTINUE = "this output cannot be continued"                       # end of every (f) refusal
OTHER_RUN = "rows of another request file or another run"                 # (f): the file is not of this session
MARK = "\x00"                                                             # stands for the question in a template


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def platform_name() -> str:
    """One line about the machine, for the stats file; never a reason to stop. On Windows, `platform.platform()` of
    Python 3.12 asks WMI, and on the laptop that call failed in 1 process of 25 (a ValueError; once the process
    crashed with no message), so Windows is named from sys.getwindowsversion() and any other failure is a note."""
    win = getattr(sys, "getwindowsversion", None)
    try:
        if win:
            v = win()
            return f"Windows-{v.major}.{v.minor}.{v.build}"
        return platform.platform()
    except Exception as e:  # noqa: BLE001
        return f"{sys.platform} (no platform line: {type(e).__name__})"


# ------------------------------------------------------------------ checks that need no server: (a), (b), (c)
def gate_approved(root=ROOT) -> None:
    try:
        cuespec.require_approved(root)
    except cuespec.NotApproved as e:
        raise SystemExit(f"STOP: {e}") from e


def _names(root=ROOT) -> tuple[str, str]:
    o = cuespec.config(root)["outputs"]
    return o["requests"], o["px_cues"]


def gate_plan(root=ROOT) -> dict:
    try:
        return cuegate.require_plan(root, None, None, *_names(root))
    except cuegate.PlanError as e:
        raise SystemExit(f"STOP: {e}") from e


def input_sums(root=ROOT) -> dict[str, str]:
    """{file name: SHA-256} as listed in experiments/cue/inputs/SHA256SUMS."""
    p = cuespec.out_dir(root) / cuespec.config(root)["outputs"]["sums"]
    return {name: h for h, name in (ln.split() for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip())}


def sentence_frames(root=ROOT) -> dict[str, tuple[str, str]]:
    """{cell: (text before the question, text after it)} for the cells built from a NEW sentence: the template of
    configs/cuespec.yaml (the text gate (a) approves) with the registered answer line of configs/conditions.yaml."""
    cfg, line = cuespec.config(root), conditions(root)["prompts"]["vi"]["answer_line"]
    out = {}
    for c in cfg["cells"]:
        if c["source"] == "new_sentence":
            head, mark, tail = cfg["new_sentences"][c["code"]]["template_vi"].format(
                question=MARK, answer_line=line).partition(MARK)
            if not (head and mark and tail.endswith(line)):
                raise ValueError(f"new sentence {c['code']}: no text before the question or no answer line after it")
            out[c["code"]] = (head, tail)
    return out


def check_sentences(rows: list[dict], root=ROOT) -> dict[str, int]:
    """Gate (a) approves the three sentences as written in configs/cuespec.yaml; this ties the request file to them.
    Every row of a new-sentence cell must start with the template text before {question} and end with the text after
    it (the registered answer line), and each such cell must have one row per atom. Raises ValueError; returns
    {cell: rows that pass}."""
    frames, n = sentence_frames(root), int(cuespec.config(root)["items"]["n_atoms"])
    ok, total = Counter(), Counter()
    for r in rows:
        f = frames.get(r["cell"])
        if f is not None:
            text = r["messages"][0]["content"]
            total[r["cell"]] += 1
            ok[r["cell"]] += text.startswith(f[0]) and text.endswith(f[1]) and len(text) > len(f[0]) + len(f[1])
    bad = [f"{c}: {ok[c]} of {total[c]} rows (expected {n} of {n})" for c in frames if ok[c] != n or total[c] != n]
    if bad:
        raise ValueError("prompts that are not built from the sentence of configs/cuespec.yaml new_sentences and the "
                         "registered answer line: " + "; ".join(bad) + ". A changed sentence needs a rebuilt request "
                         "file (python -m vnsoc.run.cuespec build) and new SHA-256 values")
    return {c: ok[c] for c in frames}


def check_inputs(root=ROOT, plan: dict | None = None) -> list[dict]:
    """The request rows, after every check that needs no server: configs/cuespec.yaml agrees with the registered
    values, both input files have the SHA-256 of SHA256SUMS, every row has the fixed shape and decoding, the counts
    are those of the design and the GI, EX and EN prompts are built from the sentences of configs/cuespec.yaml. With
    the plan record (a study run, --gate): the record must list the SHA-256 of the request file, of the PX assignment
    and of configs/cuespec.yaml, and the files must have those values."""
    try:
        cfg, folder = cuespec.config(root), cuespec.out_dir(root)
        cuespec.check_config(root)
        rows = cuespec.load(folder, root)
        for r in rows:
            cuespec.validate_row(r, root)
        n = int(cfg["totals"]["requests_per_model"])
        if len(rows) != n or len({r["request_id"] for r in rows}) != n:
            raise ValueError(f"{len(rows)} rows, expected {n} with distinct ids")
        check_sentences(rows, root)
        if plan is not None:
            listed = cuegate.check_inputs(plan, folder, cfg["outputs"]["requests"])
            gone = [x for x in _names(root) if x not in listed]
            if gone:
                raise cuegate.PlanError(f"{plan.get('record')}: lists no SHA-256 for {', '.join(gone)}")
    except (cuespec.CueSpecError, cuegate.PlanError, ValueError, KeyError, OSError) as e:
        raise SystemExit(f"STOP: request file: {e}") from e
    if plan is not None:
        try:
            cuegate.check_config(plan, root)
        except (cuegate.PlanError, OSError) as e:
            raise SystemExit(f"STOP: plan record: {e}") from e
    return rows


def binding_status(rec: dict, root=ROOT) -> str:
    """What the plan record binds, compared with the files: "ok" when the SHA-256 of the request file, of the PX
    assignment and of configs/cuespec.yaml are all listed and equal; "not listed: <names>" when a value is missing
    (nothing was compared for it); "STOP: ..." when a listed value is not the one of the file."""
    try:
        gone = cuegate.not_listed(rec, *_names(root))
        cuegate.check_inputs(rec, cuespec.out_dir(root), _names(root)[0])
    except (cuegate.PlanError, OSError) as e:
        return f"STOP: request file: {e}"
    if rec.get("config_sha256"):
        try:
            cuegate.check_config(rec, root)
        except (cuegate.PlanError, OSError) as e:
            return f"STOP: plan record: {e}"
    return "not listed: " + ", ".join(gone) if gone else "ok"


def gate_status(root=ROOT) -> dict:
    """Where the author's gates stand: "ok" or the STOP a study run would end with (for --check: reported, never a
    reason to stop there). `plan_inputs` is present when a plan record can be read (valid or not): see
    `binding_status`; it never says "ok" for a value that was not compared."""
    out = {}
    try:
        gate_approved(root)
        out["approved"] = "ok"
    except SystemExit as e:
        out["approved"] = str(e)
    try:
        out["plan_label_if_run_now"] = cuegate.label_if_run(gate_plan(root))
        out["plan"] = "ok"
    except SystemExit as e:
        out["plan"] = str(e)
    try:
        rec = cuegate.plan_record(root)
    except cuegate.PlanError:
        rec = None
    if rec is not None:
        out["plan_inputs"] = binding_status(rec, root)
    return {k: out[k] for k in ("approved", "plan", "plan_label_if_run_now", "plan_inputs") if k in out}


def gate(root=ROOT) -> int:
    """--gate: checks (a), (b), (c) in the order of a study run. Contacts no server and sends nothing."""
    gate_approved(root)
    plan = gate_plan(root)
    n = len(check_inputs(root, plan))
    print(f"gates passed: sentences approved; plan record {plan['record']} ({plan['kind']}: a run that starts now can "
          f"be labelled {cuegate.label_if_run(plan)}); {n} request rows verified; request file, PX assignment and "
          "configs/cuespec.yaml are those of the record")
    return 0


# ------------------------------------------------------------------ server, pins, hardware: (d), (e)
def names(tag: str) -> tuple[str, str]:
    return tag, f"{tag}:latest"          # /api/tags lists a tag made by /api/create with ':latest'


class Server:
    def __init__(self, url: str):
        import requests

        self.url, self.http = url.rstrip("/"), requests

    def version(self) -> str:
        return self.http.get(self.url + "/api/version", timeout=30).json()["version"]

    def _post(self, path: str, b: dict, timeout: int) -> dict:
        r = self.http.post(self.url + path, json=b, timeout=timeout)
        try:
            d = r.json()
        except ValueError:
            d = {}
        if r.status_code >= 400 or d.get("error"):
            raise SystemExit(f"STOP: {path}: {str(d.get('error') or r.text)[:300]}")
        return d

    def pull(self, model: dict, root=ROOT) -> None:
        """Download the registered tag. A tag registered with `create_from` is built from its base tag and spec."""
        if model.get("create_from"):
            self._post("/api/pull", {"model": model["base_tag"], "stream": False}, 7200)
            self._post("/api/create", json.loads((Path(root) / model["create_from"]).read_text(encoding="utf-8")), 3600)
        else:
            self._post("/api/pull", {"model": model["tag"], "stream": False}, 7200)

    def info(self, tag: str) -> dict:
        tags = self.http.get(self.url + "/api/tags", timeout=30).json().get("models", [])
        m = next((x for x in tags if x.get("name") in names(tag)), None)
        if m is None:
            raise SystemExit(f"STOP: the server has no model {tag}; add --pull")
        show = self.http.post(self.url + "/api/show", json={"model": tag}, timeout=60).json()
        return {"manifest": m.get("digest"), "weights": engine.weights_from_modelfile(show.get("modelfile", "")),
                "template": show.get("template"), "details": m.get("details")}

    def share(self, tag: str) -> float | None:
        for m in self.http.get(self.url + "/api/ps", timeout=10).json().get("models", []):
            if m.get("name") in names(tag) and m.get("size"):
                return round((m.get("size_vram") or 0) / m["size"], 4)
        return None

    def chat(self, b: dict, timeout: int = 900) -> dict:
        """One /api/chat call. An HTTP reply always comes back as a dict (an error reply as {"error": ...}); only a
        request that got NO HTTP reply raises (connection refused or reset, time-out)."""
        r = self.http.post(self.url + "/api/chat", json=b, timeout=timeout)
        if r.status_code >= 400:
            return {"error": f"HTTP {r.status_code}: {r.text[:300]}"}
        try:
            d = r.json()
        except ValueError:
            return {"error": f"HTTP {r.status_code}: the reply is not JSON"}
        return d if isinstance(d, dict) else {"error": f"HTTP {r.status_code}: the reply is not a JSON object"}


def model_of(key: str, root=ROOT) -> dict:
    """Key, tag, manifest, weights (and think, create_from, manifest_alt) of a model of the cue session."""
    if key not in cuespec.config(root)["models"]:
        raise SystemExit(f"STOP: unknown model {key}; see --list")
    return {"key": key, **engine.pin(key, root)}


def check_model(model: dict, version: str, info: dict, root=ROOT) -> dict:
    """STOP unless the served engine and model equal configs/models.yaml local_engine.pins: Ollama version and
    weights (engine.check_pins), the manifest (the registered value or a registered manifest_alt) and, for a tag
    built with /api/create, the template of its registered spec. Returns the values found."""
    bad, man = [], info.get("manifest")
    try:
        engine.check_pins(model["key"], version, man, info.get("weights"), root, require_manifest=False)
    except engine.EngineMismatch as e:
        bad.append(str(e))
    which = ("registered" if man == model["manifest"]
             else "manifest_alt" if man in (model.get("manifest_alt") or []) else None)
    if which is None:
        bad.append(f"manifest {str(man)[:12]} is neither the registered {model['manifest'][:12]} nor a registered "
                   "manifest_alt")
    template_ok = None
    if model.get("create_from"):
        spec = json.loads((Path(root) / model["create_from"]).read_text(encoding="utf-8"))
        template_ok = info.get("template") == spec.get("template")
        if not template_ok:
            bad.append(f"the template is not the one of {model['create_from']}")
    if bad:
        raise SystemExit(f"STOP: {model['key']}: " + "; ".join(bad))
    return {"ollama": version, "manifest": man, "manifest_is": which, "weights": info.get("weights"),
            "template_ok": template_ok}


def manifest_file_info(models_dir, tag: str, manifest: str | None) -> dict:
    """Informative: the manifest file of the tag on disk and whether its SHA-256 is the digest the server reports.
    Ollama 0.40.16 keeps the named manifest under manifests-v2/ollama.com/...; the file under manifests/ is a
    re-serialised copy with another hash (measured on Kaggle, 23 December 2026)."""
    import hashlib

    legacy = engine.manifest_path(models_dir, tag)
    host, *rest = legacy.relative_to(Path(models_dir) / "manifests").parts
    v2 = Path(models_dir, "manifests-v2", "ollama.com" if host == "registry.ollama.ai" else host, *rest)
    p = v2 if v2.exists() else legacy
    if not p.exists():
        return {"manifest_file": None}
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    return {"manifest_file": p.relative_to(models_dir).as_posix(), "manifest_file_sha256": h,
            "manifest_file_matches_api": h == manifest}


def gpu_names() -> list[str]:
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"], capture_output=True,
                             text=True, timeout=20)
        return [x.strip() for x in out.stdout.splitlines() if x.strip()]
    except (OSError, subprocess.SubprocessError):
        return []


def body(req: dict, model: dict, num_ctx: int) -> dict:
    """Ollama /api/chat body: engine.chat_body, unchanged (the body of the main study; no penalty override).
    `num_ctx` is the registered window (cuespec.num_ctx); every request row carries the same value."""
    return engine.chat_body(req, model["tag"], num_ctx, model.get("think"))


def probe(server, model: dict, root=ROOT) -> dict:
    """Load the model and time one fixed general-knowledge prompt with the decoding of the session. The answer is
    dropped. `hours_if_every_answer_is_cut` is an upper estimate of the generation time of the model's requests."""
    cfg = cuespec.config(root)
    req = {"messages": [{"role": "user", "content": PROBE}], "sampling": dict(cfg["sampling"]),
           "num_ctx": cfg["num_ctx"]}
    t = time.time()
    res = server.chat(body(req, model, cuespec.num_ctx(root)))
    if res.get("error"):
        raise SystemExit(f"STOP: {model['key']} does not load: {str(res['error'])[:200]}")
    speed = (res.get("eval_count") or 0) / max(1e-9, (res.get("eval_duration") or 0) / 1e9)
    n, gpus, share = int(cfg["totals"]["requests_per_model"]), gpu_names(), server.share(model["tag"])
    want = (cfg.get("engine") or {}).get("gpu")
    return {"model_key": model["key"], "tokens_per_s": round(speed, 1), "tokens_out": res.get("eval_count"),
            "done_reason": res.get("done_reason"), "seconds": round(time.time() - t, 1),
            "load_s": round((res.get("load_duration") or 0) / 1e9, 1), "vram_share": share, "gpu": gpus,
            "gpu_ok": bool(gpus) and all(g == want for g in gpus), "on_gpu": share == 1.0, "requests": n,
            "hours_if_every_answer_is_cut": round(n * cfg["sampling"]["max_tokens"] / speed / 3600, 2) if speed else None}


def check_hardware(server, model: dict, root=ROOT) -> dict:
    """STOP unless every GPU is the one of the fixed design (configs/cuespec.yaml engine.gpu) and the model, loaded
    with the general-knowledge prompt, is entirely on the GPU. No study question is sent."""
    want, gpus = (cuespec.config(root).get("engine") or {}).get("gpu"), gpu_names()
    if not gpus or any(g != want for g in gpus):
        raise SystemExit(f"STOP: GPU {gpus or 'not found'}: the cue session runs on {want} only "
                         "(configs/cuespec.yaml engine.gpu)")
    r = probe(server, model, root)
    if not r["on_gpu"]:
        raise SystemExit(f"STOP: {model['key']}: share of the model on the GPU is {r['vram_share']}, must be 1.0")
    return r


# ------------------------------------------------------------------ the gate sequence and its pass
_SEAL = object()


class GatePass:
    """What the gate sequence (a) to (e) found, for one model and one root. Only `pass_gates` makes one, and `run`
    sends nothing without one: a caller that imports this module cannot reach the request loop past the gates."""

    def __init__(self, seal, **found):
        if seal is not _SEAL:
            raise SystemExit("STOP: a gate pass is made only by the gate sequence of this runner (pass_gates)")
        self.__dict__.update(found)

    def covers(self, rows: list[dict]) -> bool:
        """Every row is a row of the request file the gates verified."""
        return all(isinstance(r, dict) and (r.get("request_id"), r.get("prompt_hash")) in self.row_keys for r in rows)


def pass_gates(model: dict, connect, root=ROOT, pull: bool = False, models_dir=None) -> GatePass:
    """The gates of a study run, in order; every line must pass before the first study request (sent only by `run`).
    `connect` returns the server; it is called after (a), (b) and (c), so a refused run contacts no server."""
    root = Path(root)
    gate_approved(root)                                                            # (a)
    plan = gate_plan(root)                                                         # (b)
    rows = check_inputs(root, plan)                                                # (c)
    srv = connect()
    if pull:
        srv.pull(model, root)
    found = check_model(model, srv.version(), srv.info(model["tag"]), root)        # (d)
    hw = check_hardware(srv, model, root)                                          # (e)
    record = {k: plan.get(k) for k in ("record", "kind", "url", "filed_at", "commit", "committed_at", "plan",
                                       "sha256", "config_sha256") if plan.get(k) is not None}
    return GatePass(_SEAL, root=root, model=dict(model), server=srv, rows=rows,
                    row_keys=frozenset((r["request_id"], r["prompt_hash"]) for r in rows), found=found,
                    plan=record | {"record_sha256": engine.file_sha256(cuegate.record_path(root))},
                    inputs=input_sums(root),
                    pins_on_disk=manifest_file_info(models_dir, model["tag"], found["manifest"]) if models_dir else {},
                    probe={k: hw[k] for k in ("tokens_per_s", "vram_share", "gpu", "load_s")})


# ------------------------------------------------------------------ resume rules
def cut_off(row: dict) -> bool:
    """An answer without an error whose reply did not say why it ended (D104)."""
    return engine.is_ok(row) and not (row.get("done_reason") or [None])[0]


def no_reply(row: dict) -> bool:
    """A request that ended without any HTTP reply (the server was not reached, or it never answered)."""
    return str(row.get("error") or "").startswith(NO_REPLY + ":")


def seen(rows: list[dict]) -> list[dict]:
    """The rows as engine.pending must count them. A cut-off answer is a failed try, not an answer. A failure with no
    HTTP reply is not a try, until a request has NO_REPLY_MAX of them: then they count, and the request is given
    up. Nothing is changed on disk; the stored row stays as the server gave it."""
    lost = Counter(r["request_id"] for r in rows if no_reply(r))
    return [dict(r, error=CUT) if cut_off(r) else r for r in rows
            if not (no_reply(r) and lost[r["request_id"]] < NO_REPLY_MAX)]


def engine_labels(model: dict, root=ROOT) -> set[str]:
    """The `engine` labels a row of this session can carry: the registered Ollama version and tag with the registered
    manifest or a registered manifest_alt (the label `run` writes, with the manifest that check_model accepted)."""
    v = engine.engine_config(root)["ollama_version"]
    return {f"ollama {v} {model['tag']} {str(m)[:12]}" for m in (model["manifest"], *(model.get("manifest_alt") or []))}


def foreign_rows(rows: list, reqs: list[dict], model: dict, root=ROOT) -> dict[str, int]:
    """{reason: rows} for the stored rows that are NOT rows of this session. A row belongs only if its id and prompt
    hash are those of a request AND model_key, cell, block and decoding options equal that request's AND its engine
    label is one of `engine_labels`. The ids and prompts of the cells A0, A1 and PC are also those of the stored
    main-study and positive-control runs, so id and prompt hash alone do not tell the runs apart."""
    want = {r["request_id"]: r for r in reqs}
    labels, num_ctx, n = engine_labels(model, root), cuespec.num_ctx(root), Counter()
    for r in rows:
        rid = r.get("request_id") if isinstance(r, dict) else None
        q = want.get(rid) if isinstance(rid, str) else None
        if not isinstance(r, dict):
            n["not a row object"] += 1
        elif q is None:
            n["another request id"] += 1
        elif r.get("prompt_hash") != q["prompt_hash"]:
            n["another prompt"] += 1
        elif r.get("model_key") != model["key"]:
            n["another model"] += 1
        elif r.get("cell") != q["cell"] or r.get("block") != q["block"]:
            n["another cell or block"] += 1
        elif r.get("options") != body(q, model, num_ctx)["options"]:
            n["another decoding"] += 1
        elif r.get("engine") not in labels:
            n["another engine, tag or manifest"] += 1
    return dict(n)


def read_stats(sp: Path) -> dict:
    """The stats file of the earlier sessions ({} when there is none). A file that cannot be read is a STOP: its
    `first_request_at` and its plan record hash are not to be lost by writing over it."""
    if not sp.exists():
        return {}
    try:
        d = json.loads(sp.read_text(encoding="utf-8"))
    except (ValueError, OSError) as e:
        raise SystemExit(f"STOP: {sp.name}: not readable as JSON ({type(e).__name__}); repair or restore it, "
                         f"{CANNOT_CONTINUE}") from e
    if not isinstance(d, dict) or not isinstance(d.get("sessions", []), list) or \
            not all(isinstance(s, dict) for s in d.get("sessions", [])):
        raise SystemExit(f"STOP: {sp.name}: not a stats file of this runner; {CANNOT_CONTINUE}")
    return d


def _write_json(p: Path, d: dict) -> None:
    """Write through a temporary file, so that a reader never sees half a file. On Windows the last step fails while
    another process has the old file open (a report being read, a virus scanner): it is tried again for two seconds."""
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    for _ in range(100):
        try:
            tmp.replace(p)
            return
        except PermissionError:
            time.sleep(0.02)
    tmp.replace(p)


def _record_sha(d) -> str | None:
    plan = d.get("plan") if isinstance(d, dict) else None
    return plan.get("record_sha256") if isinstance(plan, dict) else None


# ------------------------------------------------------------------ the run
def run(gates: GatePass, out: Path, rows: list[dict] | None = None, server=None, limit: int | None = None,
        max_attempts: int = MAX_TRIES, max_minutes: float | None = None, accept_new_record: bool = False) -> dict:
    """Send the pending requests of one model, one at a time, and append one row per try. Returns the stats.
    `gates` is the pass of `pass_gates` (model, root, plan record, verified rows, pins): without it nothing is sent.
    `rows` (default: every row the gates verified) may be a part of those rows, never another row; `server` is the
    server the gates checked unless another one is given."""
    if not isinstance(gates, GatePass):
        raise SystemExit("STOP: run() needs the pass of the gate sequence (pass_gates); no study request is sent "
                         "without the checks (a) to (e)")
    if limit is not None and limit < 1:
        raise SystemExit("STOP: the limit must be at least 1 (leave it out for no limit)")
    if max_minutes is not None and not max_minutes > 0:
        raise SystemExit("STOP: the time limit must be above 0 minutes (leave it out for no limit)")
    root, model, found = gates.root, gates.model, gates.found
    server = gates.server if server is None else server
    rows = gates.rows if rows is None else rows
    if not gates.covers(rows):
        raise SystemExit("STOP: run() was given rows that the gate sequence did not verify")
    key = model["key"]
    reqs = cuespec.requests_for(rows, key, root)             # the only builder of per-model ids (cell, not condition)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    p, sp = out / f"{key}.jsonl", out / f"{key}.stats.json"
    prev = read_stats(sp)                                    # (f); read before anything in the folder is touched
    try:
        engine.repair_tail(p)
        have, bad = engine.read_rows(p)
    except (OSError, UnicodeDecodeError) as e:
        raise SystemExit(f"STOP: {p.name}: not readable ({type(e).__name__}); {CANNOT_CONTINUE}") from e
    foreign = foreign_rows(have, reqs, model, root)
    if bad or foreign:
        why = "; ".join(f"{n} {what}" for what, n in foreign.items())
        raise SystemExit(f"STOP: {p.name}: {bad} unreadable lines, {sum(foreign.values())} {OTHER_RUN}"
                         f"{' (' + why + ')' if why else ''}; {CANNOT_CONTINUE}")
    sessions = [dict(s) for s in prev.get("sessions", [])]
    began_under = next((h for h in map(_record_sha, sessions) if h), None) or _record_sha(prev)
    if began_under and began_under != gates.plan["record_sha256"] and not accept_new_record:
        raise SystemExit(f"STOP: {sp.name}: the plan record now has SHA-256 {gates.plan['record_sha256'][:12]}, the "
                         f"first session read {str(began_under)[:12]}. A session continues under the record it began "
                         "with; if the author changed the record on purpose, add --accept-new-plan-record (both "
                         f"values stay in the stats file); {CANNOT_CONTINUE}")
    if sessions and sessions[-1].get("ended_at") is None:    # that process was killed: its counters are up to 24 old
        sessions[-1]["stopped"] = sessions[-1].get("stopped") or "no end recorded: the process was killed"
        if isinstance(sessions[-1].get("rows_before"), int):
            sessions[-1]["rows_written"] = len(have) - sessions[-1]["rows_before"]
    first = prev.get("first_request_at")
    unknown = first is None and bool(have)                   # earlier rows without a recorded time: never invent one
    label = f"ollama {found['ollama']} {model['tag']} {str(found['manifest'])[:12]}"
    t0, num_ctx, machine = time.time(), cuespec.num_ctx(root), platform_name()     # asked once, before any request
    sess = {"started_at": now_iso(), "ended_at": None, "stopped": None, "rows_before": len(have), "sent": 0,
            "errors": 0, "no_reply": 0, "cut_off": 0, "tokens_out": 0, "stopped_at_max_tokens": 0, "vram_share": None,
            "seconds": 0.0, "gpu": gates.probe["gpu"],
            "plan": {k: gates.plan[k] for k in ("record_sha256", "kind", "record")}, "inputs": dict(gates.inputs),
            "pins": dict(found)}

    def write_stats() -> dict:
        left, st = engine.pending(reqs, seen(have), max_attempts)
        answered = {r["request_id"] for r in have if engine.is_ok(r)}
        sess["seconds"] = round(time.time() - t0, 1)
        d = {"experiment": EXPERIMENT, "model_key": key, "tag": model["tag"], **found, "requests": len(reqs),
             "ok": st["done"], "left": len(left), "gave_up": st["gave_up"],
             "cut_off_in_use": sum(cut_off(r) for r in engine.dedupe(have)),
             "no_answer": len(reqs) - len(answered), "complete": st["done"] == len(reqs),
             "first_request_at": first, "plan": gates.plan, "inputs": gates.inputs,
             "pins_on_disk": gates.pins_on_disk, "probe": gates.probe, "platform": machine,
             "sessions": sessions + [sess]}
        if unknown:
            d["first_request_at_note"] = "unknown: the output file held rows before any time was recorded"
        _write_json(sp, d)
        return d

    todo, st = engine.pending(reqs, seen(have), max_attempts)
    print(f"[{key}] {st['done']} done, {len(todo)} to run", flush=True)
    in_a_row = 0
    try:
        with p.open("a", encoding="utf-8", newline="\n") as f:
            while todo and sess["stopped"] is None:
                for i, r in enumerate(todo, 1):
                    if limit is not None and sess["sent"] >= limit:
                        sess["stopped"] = "limit"
                    elif max_minutes is not None and time.time() - t0 > max_minutes * 60:
                        sess["stopped"] = "time limit"
                    elif in_a_row >= MAX_ERRORS_IN_A_ROW:
                        sess["stopped"] = "errors in a row"
                    if sess["stopped"]:
                        print(f"[{key}] {sess['stopped']} after {sess['sent']} requests; start again to continue",
                              flush=True)
                        break
                    if first is None and not unknown:
                        first = now_iso()
                        write_stats()                        # on disk before the first study request leaves
                    b, t1 = body(r, model, num_ctx), time.time()
                    try:
                        res = server.chat(b)
                        if not isinstance(res, dict):
                            res = {"error": "the reply is not a JSON object"}
                    except Exception as e:  # noqa: BLE001  (no HTTP reply: stored, not one of the three tries)
                        res = {"error": f"{NO_REPLY}: {type(e).__name__}: {str(e)[:300]}"}
                    err = res.get("error")
                    row = {"request_id": r["request_id"],
                           "outputs": [None if err else (res.get("message") or {}).get("content", "")],
                           "tokens_in": res.get("prompt_eval_count"), "tokens_out": [res.get("eval_count")],
                           "model_key": key, "prompt_hash": r["prompt_hash"], "error": err,
                           "token_logprobs": [None if err else engine.token_logprobs(res)],
                           "done_reason": [res.get("done_reason")], "options": b["options"],
                           "seconds": round(time.time() - t1, 3), "engine": label, "cell": r["cell"],
                           "block": r["block"]}
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
                    f.flush()
                    have.append(row)
                    cut = cut_off(row)
                    in_a_row = in_a_row + 1 if err or cut else 0
                    sess["sent"] += 1
                    sess["errors"] += bool(err)
                    sess["no_reply"] += no_reply(row)
                    sess["cut_off"] += cut
                    sess["tokens_out"] += res.get("eval_count") or 0
                    sess["stopped_at_max_tokens"] += res.get("done_reason") == "length"
                    if sess["vram_share"] is None and not err:
                        sess["vram_share"] = server.share(model["tag"])
                    if i % 25 == 0 or i == len(todo):
                        s = (time.time() - t0) / sess["sent"]
                        print(f"[{key}] {i}/{len(todo)} · {s:.2f} s/request · {sess['errors']} errors · "
                              f"{sess['cut_off']} cut off · about {s * (len(todo) - i) / 60:.0f} min left", flush=True)
                        write_stats()
                if sess["stopped"] is None:                  # next pass: the requests that failed in this one
                    todo, _ = engine.pending(reqs, seen(have), max_attempts)
    except BaseException as e:                               # whatever ends the session, its entry is closed
        sess["stopped"] = sess["stopped"] or f"interrupted: {type(e).__name__}"
        raise
    finally:
        sess["ended_at"] = now_iso()
        d = write_stats()
    if not d["left"]:
        h = engine.file_sha256(p)
        (out / f"{key}.sha256").write_text(f"{h}  {p.name}\n", encoding="utf-8")
        print(f"[{key}] " + ("COMPLETE" if d["complete"] else "NOTHING LEFT TO SEND, NOT COMPLETE") +
              f" · {d['ok']}/{len(reqs)} complete answers · {len(d['gave_up'])} requests gave up after {max_attempts} "
              f"tries\nSHA-256 {h}", flush=True)
    return d


def _on_terminate(signum, frame):
    """SIGTERM (the time budget of the Kaggle kernel): leave through the `finally` of `run`, so that the stats file
    is current when the process ends."""
    raise SystemExit("STOP: terminated by a signal; the stats file was written, start again to continue")


def main(argv=None, root=None) -> int:
    ap = argparse.ArgumentParser(prog="run_cue")
    ap.add_argument("--model", help="model key (see --list)")
    ap.add_argument("--out", default="out")
    ap.add_argument("--url", default="http://127.0.0.1:11434")
    ap.add_argument("--pull", action="store_true", help="download (or build) the registered tag first")
    ap.add_argument("--check", action="store_true",
                    help="verify server, pins and inputs, time one general prompt; no study question")
    ap.add_argument("--gate", action="store_true", help="approval, plan record and inputs only; no server")
    ap.add_argument("--limit", type=int, help="send at most N requests now (N at least 1)")
    ap.add_argument("--max-minutes", type=float, help="stop cleanly after this many minutes (above 0)")
    ap.add_argument("--models-dir", help="OLLAMA_MODELS of the server: also record the manifest file on disk")
    ap.add_argument("--accept-new-plan-record", action="store_true",
                    help="AUTHOR'S DECISION: continue an output that began under another plan record")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    if a.limit is not None and a.limit < 1:
        raise SystemExit("STOP: --limit must be at least 1 (leave it out for no limit)")
    if a.max_minutes is not None and not a.max_minutes > 0:
        raise SystemExit("STOP: --max-minutes must be above 0 (leave it out for no limit)")
    root = Path(root or ROOT)
    cfg = cuespec.config(root)
    if a.gate:
        return gate(root)
    if a.list or not a.model:
        for k in cfg["models"]:
            pin = engine.pin(k, root)
            print(f"{k:12s} {pin['tag']:24s} weights {pin['weights'][:12]}  think={pin.get('think')}")
        print(f"{cfg['totals']['requests_per_model']} requests per model, cells {[c['code'] for c in cfg['cells']]}")
        return 0
    model = model_of(a.model, root)
    out = Path(a.out)
    if a.check:                                              # no study question: the request rows are verified, not kept
        n_rows = len(check_inputs(root))
        srv = Server(a.url)
        if a.pull:
            srv.pull(model, root)
        found = check_model(model, srv.version(), srv.info(model["tag"]), root)
        print(f"[{model['key']}] OK: Ollama {found['ollama']}, manifest ({found['manifest_is']}) and weights as "
              f"registered; {n_rows} request rows verified", flush=True)
        on_disk = manifest_file_info(a.models_dir, model["tag"], found["manifest"]) if a.models_dir else {}
        r = probe(srv, model, root) | {"pins": found | on_disk, "inputs": input_sums(root),
                                       "gates": gate_status(root), "checked_at": now_iso()}
        out.mkdir(parents=True, exist_ok=True)
        _write_json(out / f"{model['key']}.check.json", r)
        print(f"[{model['key']}] {json.dumps({k: r[k] for k in ('tokens_per_s', 'vram_share', 'gpu_ok', 'gates')})}",
              flush=True)
        return 0
    # A study run: (a) to (e), then `run` with the pass they return ((f), then the requests).
    gates = pass_gates(model, lambda: Server(a.url), root, a.pull, a.models_dir)
    st = run(gates, out, limit=a.limit, max_minutes=a.max_minutes, accept_new_record=a.accept_new_plan_record)
    return 0 if st["complete"] else 3 if st["left"] else 2


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, _on_terminate)
    sys.exit(main())
