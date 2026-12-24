"""Kaggle T4 x2 smoke test for the vn-soc-audit follow-up runs. NON-STUDY PROMPTS ONLY.

Part A (Ollama route, the registered engine): install the pinned Ollama, one server per GPU, pull the three
main-study tags, check version / manifest / weights / template against configs/models.yaml, measure speed, repeat
stability, order invariance, the 128-token prefix rule, the rendered prompt and raw mode.
Part B (candidate scoring gate): llama-cpp-python on the same GGUF blob (kaggle/smoke_partb.py, one subprocess per
model).

Rules: no study question is sent; no answer text is printed or written under /kaggle/working (only hashes, counts,
timings). Texts needed by Part B stay in /tmp, which Kaggle does not keep. Every blocking call is bounded by the time budget (MAX_MIN; push with
`-t` a little above it as the backstop), and every step is independent: a failed step is written to the report and the next one runs.

Rendered by scripts/kaggle_t4.py (fills the __CONSTANTS__ below); do not push this file directly.
"""
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import threading
import time
import traceback
from pathlib import Path

SUMS_SHA256 = "__SUMS_SHA256__"          # SHA-256 of the SHA256SUMS file inside the bundle
BUNDLE_SHA256 = "__BUNDLE_SHA256__"      # SHA-256 of vnsoc_bundle.tgz (checked when Kaggle keeps the archive)
GIT_COMMIT = "__GIT_COMMIT__"
MAX_MIN = float("__MAX_MIN__")
MODELS_A0 = ["qwen3_8b", "sailor2_8b"]   # server 0 (GPU 0), in this order
MODELS_A1 = ["vistral_7b"]               # server 1 (GPU 1)
PARTB_ORDER = ["vistral_7b", "qwen3_8b", "sailor2_8b"]
LCPP_VERSION = "0.3.37"
STUB = "ĐÁP ÁN:"

T0 = time.time()
OUT = Path("/kaggle/working/out")
PRIV = Path("/tmp/smoke_private")
BUNDLE = Path("/tmp/bundle")
LOCK = threading.Lock()
REPORT = {"kind": "vnsoc-smoke-t4", "git_commit": GIT_COMMIT, "max_min": MAX_MIN, "steps": {}, "models": {},
          "partb": {}, "errors": []}
ANS = re.compile(r"(?:ĐÁP\s*ÁN|Đáp\s*án)\s*\**\s*[:：]", re.I)


def minutes() -> float:
    return (time.time() - T0) / 60


def left() -> float:
    return MAX_MIN - minutes()


def budget(cap: int, reserve_min: float = 2.0) -> int:
    """Seconds a blocking call may take: its own cap, but never past MAX_MIN minus a reserve."""
    return int(max(30, min(cap, (left() - reserve_min) * 60)))


def tick(what: str) -> None:
    if left() < 3:
        raise TimeoutError(f"time budget: {left():.1f} min left at {what}")


def save() -> None:
    with LOCK:
        OUT.mkdir(parents=True, exist_ok=True)
        REPORT["minutes"] = round(minutes(), 2)
        for _ in range(20):
            try:
                txt = json.dumps(REPORT, ensure_ascii=False, indent=1)
                break
            except RuntimeError:          # another thread added a key while the report was being serialised
                time.sleep(0.02)
        else:
            return
        tmp = OUT / "smoke_report.json.tmp"
        tmp.write_text(txt, encoding="utf-8")
        tmp.replace(OUT / "smoke_report.json")


def note(msg: str) -> None:
    print(f"[{minutes():6.2f} min] {msg}", flush=True)


def step(name: str, fn, store=None):
    """Run one independent step; record ok/error and seconds; never raise."""
    t = time.time()
    rec = {"ok": False}
    try:
        val = fn()
        rec["ok"] = True
        if val is not None:
            rec["value"] = val
    except Exception as e:  # noqa: BLE001
        rec["error"] = f"{type(e).__name__}: {e}"[:600]
        rec["trace"] = traceback.format_exc()[-900:]
        with LOCK:
            REPORT["errors"].append(name)
    rec["seconds"] = round(time.time() - t, 2)
    with LOCK:
        (store if store is not None else REPORT["steps"])[name] = rec
    note(f"{name}: {'ok' if rec['ok'] else 'FAILED ' + rec.get('error', '')} ({rec['seconds']} s)")
    save()
    return rec.get("value") if rec["ok"] else None


def sh(cmd: str, timeout: int = 600) -> str:
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    return (r.stdout + r.stderr).strip()


def sha256_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def h16(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


# ------------------------------------------------------------------------------------------------ environment
def env_info() -> dict:
    d = {"python": sys.version.split()[0],
         "gpus": sh("nvidia-smi --query-gpu=index,name,driver_version,memory.total --format=csv,noheader"),
         "nvidia_smi_cuda": (re.search(r"CUDA Version:\s*([\d.]+)", sh("nvidia-smi")) or [None, None])[1],
         "nvcc": sh("nvcc --version 2>&1 | tail -n 2")[:300],
         "cuda_libs": sh("ldconfig -p | grep -E 'libcudart|libcublas\\.so' | head -n 12")[:1200],
         "cuda_dirs": sh("ls -d /usr/local/cuda* 2>/dev/null")[:300],
         "df": sh("df -h /tmp /kaggle/working | tail -n +2")[:400],
         "ram": sh("free -g | sed -n 2p")[:200], "nproc": sh("nproc"),
         "cpu": sh("grep -m1 'model name' /proc/cpuinfo")[:120],
         "cpu_avx512": "avx512f" in sh("grep -m1 flags /proc/cpuinfo"),
         "os": sh("grep -E '^(NAME|VERSION)=' /etc/os-release")[:200],
         "glibc": sh("ldd --version | head -n 1")[:120],
         "image": {k: os.environ.get(k) for k in ("KAGGLE_DOCKER_IMAGE", "KAGGLE_KERNEL_RUN_TYPE",
                                                   "KAGGLE_CONTAINER_NAME", "BUILD_DATE", "GIT_COMMIT")}}
    names = [ln.split(",")[1].strip() for ln in d["gpus"].splitlines() if "," in ln]
    d["all_t4"] = bool(names) and all(n == "Tesla T4" for n in names)
    d["n_gpu"] = len(names)
    return d


def short(path) -> str:
    """The last two parts of the path of a FILE under /kaggle/input: the dataset or kernel folder and the file. The
    folders above them carry the name of the Kaggle account, which is not written to the report."""
    return "/".join(str(path).replace("\\", "/").rstrip("/").split("/")[-2:])


def find_bundle() -> dict:
    """The private dataset holds vnsoc_bundle.tgz; Kaggle may keep the archive, re-pack it or unpack it. Every form is
    accepted, and in every form the inner SHA256SUMS must equal the value fixed in this script, every listed file must
    have its listed hash, and no other file may be present. Input files are named by `short` (no account name)."""
    root = "/kaggle/input"
    listing = sorted(short(p) for p in glob.glob(root + "/**", recursive=True) if os.path.isfile(p))
    info = {"inputs": listing[:6], "n_inputs": len(listing)}
    if BUNDLE.exists():
        shutil.rmtree(BUNDLE)
    arch = [p for p in sorted(glob.glob(root + "/**/vnsoc_bundle*", recursive=True))
            if os.path.isfile(p) and tarfile.is_tarfile(p)]
    if arch:
        info["form"] = "archive"
        info["archive_name"] = os.path.basename(arch[0])
        info["archive_sha256_ok"] = sha256_file(arch[0]) == BUNDLE_SHA256      # informative: Kaggle may re-pack
        with tarfile.open(arch[0]) as t:
            t.extractall(BUNDLE)
    else:
        hit = glob.glob(root + "/**/src/vnsoc/run/engine.py", recursive=True)
        if not hit:
            raise RuntimeError(f"bundle not found under /kaggle/input ({len(listing)} files): {listing[:30]}")
        info["form"] = "unpacked"
        shutil.copytree(Path(hit[0]).parents[3], BUNDLE)
    sums = BUNDLE / "SHA256SUMS"
    if not sums.exists():
        raise RuntimeError(f"no SHA256SUMS in the bundle: {info}")
    info["sums_ok"] = sha256_file(sums) == SUMS_SHA256
    listed, bad = set(), []
    for ln in sums.read_text(encoding="utf-8").splitlines():
        want, rel = ln.split("  ", 1)
        listed.add(rel)
        if not (BUNDLE / rel).is_file() or sha256_file(BUNDLE / rel) != want:
            bad.append(rel)
    have = {p.relative_to(BUNDLE).as_posix() for p in BUNDLE.rglob("*") if p.is_file()}
    info["files"] = len(listed)
    info["changed"] = bad[:10]
    info["extra"] = sorted(have - listed - {"SHA256SUMS"})[:10]
    if not info["sums_ok"] or bad or info["extra"]:
        raise RuntimeError(f"bundle hash mismatch: sums_ok={info['sums_ok']} changed={bad[:6]} extra={info['extra'][:6]} "
                           f"form={info['form']} inputs={listing[:6]}")
    sys.path.insert(0, str(BUNDLE / "src"))
    os.environ["VNSOC_ROOT"] = str(BUNDLE)
    return info


def ensure_zstd() -> dict:
    """Ollama 0.40.16 for Linux ships as .tar.zst and install.sh stops without a zstd tool."""
    apt = ""
    if not shutil.which("zstd"):
        try:
            apt = sh("(apt-get update -qq --allow-releaseinfo-change; DEBIAN_FRONTEND=noninteractive "
                     "apt-get install -y -qq zstd curl) 2>&1 | tail -n 3", timeout=300)
        except subprocess.TimeoutExpired:
            apt = "apt-get timed out after 300 s"
    how = "tool"
    if not shutil.which("zstd"):          # apt failed: a stdin-to-stdout decompressor is all install.sh needs
        import zstandard  # noqa: F401
        shim = Path("/usr/local/bin/zstd")
        shim.write_text(f"#!{sys.executable}\nimport sys\nimport zstandard\n"
                        "zstandard.ZstdDecompressor().copy_stream(sys.stdin.buffer, sys.stdout.buffer)\n")
        shim.chmod(0o755)
        how = "python shim"
    return {"zstd": shutil.which("zstd"), "how": how, "apt_tail": apt[-200:]}


def install_ollama(version: str) -> dict:
    z = ensure_zstd()
    log = sh(f"curl -fsSL https://ollama.com/install.sh | OLLAMA_VERSION={version} sh", timeout=600)
    exe = shutil.which("ollama")
    if not exe:
        raise RuntimeError(f"ollama binary not found after install: zstd={z} log={log[-300:]!r}")
    return {"binary": exe, "binary_sha256": sha256_file(os.path.realpath(exe)), "zstd": z,
            "cli_version": sh("ollama --version 2>&1 | tail -n 1")[:120]}


class Server:
    def __init__(self, idx: int):
        self.idx, self.port = idx, 11434 + idx
        self.url = f"http://127.0.0.1:{self.port}"
        self.models_dir = f"/tmp/ollama{idx}"
        self.proc = None

    def start(self) -> dict:
        import requests
        env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(self.idx), OLLAMA_HOST=f"127.0.0.1:{self.port}",
                   OLLAMA_MODELS=self.models_dir, OLLAMA_NUM_PARALLEL="1", OLLAMA_MAX_LOADED_MODELS="1",
                   OLLAMA_KEEP_ALIVE="30m")
        self.proc = subprocess.Popen(["ollama", "serve"], env=env, stdout=open(f"/tmp/ollama{self.idx}.log", "w"),
                                     stderr=subprocess.STDOUT)
        for _ in range(90):
            try:
                return {"version": requests.get(self.url + "/api/version", timeout=2).json().get("version")}
            except Exception:  # noqa: BLE001
                time.sleep(1)
        raise RuntimeError("server did not start: " + sh(f"tail -n 5 /tmp/ollama{self.idx}.log"))

    def stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                self.proc.kill()

    def post(self, path: str, body: dict, timeout: int = 900) -> dict:
        import requests
        r = requests.post(self.url + path, json=body, timeout=timeout)
        if r.status_code >= 400:
            why = ""
            if path in ("/api/pull", "/api/create", "/api/show"):      # no prompt travels on these routes
                try:
                    why = str(r.json().get("error"))[:300]
                except Exception:  # noqa: BLE001
                    why = r.text[:300]
            raise RuntimeError(f"HTTP {r.status_code} on {path}: {why}")
        return r.json()

    def get(self, path: str) -> dict:
        import requests
        return requests.get(self.url + path, timeout=60).json()


# ------------------------------------------------------------------------------------------------ Part A
def manifest_file(models_dir: str, tag: str) -> Path:
    """Ollama 0.40.16 keeps the named manifest under manifests-v2/ollama.com/...; the file under manifests/ is a
    re-serialised anchor with another hash (and is absent for a tag made by /api/create)."""
    from vnsoc.run import engine
    legacy = engine.manifest_path(models_dir, tag)
    host, *rest = legacy.relative_to(Path(models_dir) / "manifests").parts
    v2 = Path(models_dir, "manifests-v2", "ollama.com" if host == "registry.ollama.ai" else host, *rest)
    return v2 if v2.exists() else legacy


def prepare_model(srv: Server, key: str, eng: dict) -> dict:
    """Pull (or create) the registered tag and compare version, manifest, weights and template with the pins."""
    from vnsoc.run import engine
    pin = eng["pins"][key]
    tag = pin["tag"]
    t = time.time()
    if pin.get("create_from"):
        srv.post("/api/pull", {"model": pin["base_tag"], "stream": False}, timeout=budget(2400))
        spec = json.loads((BUNDLE / pin["create_from"]).read_text(encoding="utf-8"))
        srv.post("/api/create", spec, timeout=budget(1800))
    else:
        srv.post("/api/pull", {"model": tag, "stream": False}, timeout=budget(2400))
        spec = None
    pull_s = time.time() - t
    tags = srv.get("/api/tags").get("models", [])
    m = next(x for x in tags if x.get("name") in (tag, f"{tag}:latest"))
    show = srv.post("/api/show", {"model": tag}, timeout=60)
    version = srv.get("/api/version").get("version")
    weights = engine.weights_from_modelfile(show.get("modelfile", ""))
    manifest = m.get("digest")
    info = {"tag": tag, "pull_seconds": round(pull_s, 1), "version": version, "manifest": manifest,
            "weights": weights, "version_ok": version == eng["ollama_version"], "weights_ok": weights == pin["weights"],
            "manifest_ok": manifest == pin["manifest"], "manifest_alt_ok": manifest in (pin.get("manifest_alt") or []),
            "quantization": (m.get("details") or {}).get("quantization_level"), "size_bytes": m.get("size"),
            "template_sha": h16(show.get("template") or ""),
            "has_system_layer": bool(show.get("system"))}
    if spec is not None:
        info["template_ok"] = show.get("template") == spec.get("template")
    info["template_source"] = show.get("template_source")
    info["renderer"], info["parser"] = show.get("renderer"), show.get("parser")
    try:
        mpath = manifest_file(srv.models_dir, tag)
        raw = mpath.read_bytes()
        doc = json.loads(raw)
        info["manifest_file"] = str(mpath.relative_to(srv.models_dir))
        info["manifest_file_sha256"] = hashlib.sha256(raw).hexdigest()
        info["manifest_file_matches_api"] = info["manifest_file_sha256"] == manifest
        info["manifest_is_list"] = bool(doc.get("manifests"))
        info["layers"] = sorted(lay["mediaType"].rsplit(".", 1)[-1] for lay in doc.get("layers", []))
    except Exception as e:  # noqa: BLE001
        info["manifest_file_error"] = f"{type(e).__name__}: {e}"[:200]
    blob = Path(srv.models_dir) / "blobs" / f"sha256-{weights}"
    info["blob_exists"] = blob.exists()
    info["blob"] = str(blob)
    info["pins_ok"] = bool(info["version_ok"] and info["weights_ok"] and (info["manifest_ok"] or info["manifest_alt_ok"])
                           and info.get("template_ok", True))
    return info


def chat(srv: Server, tag: str, think, content: str, max_tokens: int, extra: dict | None = None):
    from vnsoc.run import engine
    req = {"messages": [{"role": "user", "content": content}], "sampling": {"temperature": 0.0, "max_tokens": max_tokens}}
    body = engine.chat_body(req, tag, 4096, think)
    if extra:
        body.update(extra)
    t = time.time()
    js = srv.post("/api/chat", body, timeout=budget(900))
    return js, time.time() - t


def tok_bytes(x: dict) -> bytes:
    b = x.get("bytes")
    return bytes(b) if isinstance(b, list) else (x.get("token") or "").encode("utf-8")


def summarise(js: dict, seconds: float) -> dict:
    text = (js.get("message") or {}).get("content") or js.get("response") or ""
    lp = js.get("logprobs") or []
    return {"sha": h16(text), "chars": len(text), "eval_count": js.get("eval_count"),
            "prompt_eval_count": js.get("prompt_eval_count"), "done_reason": js.get("done_reason"),
            "answer_line": bool(ANS.search(text)), "n_logprobs": len(lp), "has_bytes": bool(lp and "bytes" in lp[0]),
            "has_thinking": bool((js.get("message") or {}).get("thinking")), "seconds": round(seconds, 3),
            "eval_s": (js.get("eval_duration") or 0) / 1e9, "prompt_eval_s": (js.get("prompt_eval_duration") or 0) / 1e9,
            "load_s": (js.get("load_duration") or 0) / 1e9, "prompt_cached": js.get("prompt_eval_cached_count") or 0}


def med(xs):
    xs = sorted(x for x in xs if x is not None)
    return None if not xs else xs[len(xs) // 2] if len(xs) % 2 else (xs[len(xs) // 2 - 1] + xs[len(xs) // 2]) / 2


def speed(rows: list[dict]) -> dict:
    out_tok = sum(r["eval_count"] or 0 for r in rows)
    in_tok = sum(r["prompt_eval_count"] or 0 for r in rows)
    ev, pev = sum(r["eval_s"] for r in rows), sum(r["prompt_eval_s"] for r in rows)
    in_new = sum(max(0, (r["prompt_eval_count"] or 0) - (r.get("prompt_cached") or 0)) for r in rows)
    return {"n": len(rows), "seconds_per_request_median": med([r["seconds"] for r in rows]),
            "seconds_per_request_mean": round(sum(r["seconds"] for r in rows) / max(1, len(rows)), 3),
            "tokens_out_mean": round(out_tok / max(1, len(rows)), 1), "tokens_in_mean": round(in_tok / max(1, len(rows)), 1),
            "tokens_per_s_out": round(out_tok / ev, 1) if ev else None,
            "tokens_per_s_in": round(in_new / pev, 1) if pev else None, "tokens_in_cached": in_tok - in_new,
            "done_reasons": {k: sum(1 for r in rows if r["done_reason"] == k) for k in {r["done_reason"] for r in rows}},
            "answer_line": sum(r["answer_line"] for r in rows)}


def rendered_of(js: dict):
    """The rendered prompt of a `_debug_render_only` response, wherever this Ollama version puts it."""
    for k in ("_debug_info", "debug_info", "DebugInfo"):
        d = js.get(k)
        if isinstance(d, dict):
            for kk in ("rendered_template", "RenderedTemplate"):
                if isinstance(d.get(kk), str):
                    return d[kk], f"{k}.{kk}"
    return None, None


def part_a(srv: Server, key: str, eng: dict, smoke: list[str], cal: list[dict], longs: list[str]) -> None:
    rec = REPORT["models"].setdefault(key, {})
    pin = eng["pins"][key]
    tag, think = pin["tag"], pin.get("think")
    priv = {"key": key, "smoke": [], "cal": [], "stub": STUB}

    info = step("pins", lambda: prepare_model(srv, key, eng), rec)
    if not info or not info.get("weights_ok") or not info.get("version_ok"):
        note(f"{key}: pins not met, generation skipped")
        return
    priv["blob"], priv["weights"] = info["blob"], info["weights"]

    def first_load():
        js, dt = chat(srv, tag, think, "Xin chào.", 8)
        ps = srv.get("/api/ps").get("models", [])
        p = next((x for x in ps if x.get("name") in (tag, f"{tag}:latest")), {})
        size, vram = p.get("size") or 0, p.get("size_vram") or 0
        return {"load_seconds": round(dt, 1), "size": size, "size_vram": vram,
                "full_vram": bool(size) and size == vram, "context_length": p.get("context_length"),
                "gpu_mem": sh("nvidia-smi --query-gpu=index,memory.used --format=csv,noheader")}
    step("load", first_load, rec)

    # pass 1: the 20 questions in order; the first five are sent twice in a row (immediate repeat)
    p1, p1_text, p1_lp = [], [], []

    def pass1():
        same = 0
        for i, q in enumerate(smoke):
            tick("pass1")
            js, dt = chat(srv, tag, think, q, 128)
            s = summarise(js, dt)
            p1.append(s)
            p1_text.append((js.get("message") or {}).get("content") or "")
            p1_lp.append([(tok_bytes(x).hex(), float(x["logprob"])) for x in (js.get("logprobs") or [])])
            if i < 5:
                js2, dt2 = chat(srv, tag, think, q, 128)
                same += summarise(js2, dt2)["sha"] == s["sha"]
        d = speed(p1)
        d["immediate_repeat_identical"] = f"{same}/5"
        d["logprobs_returned"] = sum(1 for r in p1 if r["n_logprobs"])
        d["bytes_field"] = sum(1 for r in p1 if r["has_bytes"])
        d["thinking_text"] = sum(1 for r in p1 if r["has_thinking"])
        return d
    step("pass1", pass1, rec)
    if len(p1) < len(smoke):
        return

    def pass2():        # reversed order, same server process: order invariance and the engine's own noise floor
        same, diffs = 0, []
        for i in reversed(range(len(smoke))):
            tick("pass2")
            js, dt = chat(srv, tag, think, smoke[i], 128)
            s = summarise(js, dt)
            if s["sha"] == p1[i]["sha"]:
                same += 1
                lp = [float(x["logprob"]) for x in (js.get("logprobs") or [])]
                diffs += [abs(a - b[1]) for a, b in zip(lp, p1_lp[i])]
        diffs.sort()
        return {"reordered_identical": f"{same}/{len(smoke)}", "n_token_pairs": len(diffs),
                "logprob_absdiff_median": med(diffs), "logprob_absdiff_p90": diffs[int(0.9 * (len(diffs) - 1))] if diffs else None,
                "logprob_absdiff_max": diffs[-1] if diffs else None}
    step("pass2", pass2, rec)

    def prefix_rule():   # is the 128-token answer the first 128 tokens of a longer answer to the same prompt?
        n_long, equal, cut128, rows = 0, 0, 0, []
        for q in longs:
            if left() < 6:
                break
            a, dta = chat(srv, tag, think, q, 128)
            b, dtb = chat(srv, tag, think, q, 256)
            sa, sb = summarise(a, dta), summarise(b, dtb)
            rows += [sa, sb]
            ta = (a.get("message") or {}).get("content") or ""
            tb = (b.get("message") or {}).get("content") or ""
            ka = [x.get("token") or "" for x in (a.get("logprobs") or [])]
            kb = [x.get("token") or "" for x in (b.get("logprobs") or [])]
            if (sb["eval_count"] or 0) > 128:      # a log-probability entry is a streamed chunk, not always one token
                n_long += 1
                equal += bool(sa["done_reason"] == "length" and ta and tb.startswith(ta) and kb[:len(ka)] == ka)
            cut128 += sa["done_reason"] == "length"
        return {"prompts": len(rows) // 2, "longer_than_128": n_long, "prefix_equal": equal, "cut_at_128": cut128,
                "speed": speed(rows)}
    step("prefix_rule", prefix_rule, rec)

    def render():
        keys, where, n = None, None, 0
        for i, q in enumerate(smoke):
            tick("render")
            js, _ = chat(srv, tag, think, q, 128, {"_debug_render_only": True})
            r, w = rendered_of(js)
            keys = keys or sorted(js.keys())
            where = where or w
            n += r is not None
            priv["smoke"].append({"content": q, "rendered": r, "text": p1_text[i], "tokens": p1_lp[i],
                                  "prompt_eval_count": p1[i]["prompt_eval_count"], "eval_count": p1[i]["eval_count"]})
        for c in cal:
            tick("render")
            js, _ = chat(srv, tag, think, c["content"], 128, {"_debug_render_only": True})
            r, _w = rendered_of(js)
            priv["cal"].append({"cal_id": c["cal_id"], "content": c["content"], "rendered": r, "truth": c["truth"],
                                "neighbours": c["neighbours"]})
        r0 = priv["smoke"][0]["rendered"]
        return {"response_keys": keys, "field": where, "rendered": f"{n}/{len(smoke)}",
                "rendered_chars_first": len(r0) if r0 else None, "rendered_sha_first": h16(r0) if r0 else None,
                "ends_with": repr(r0[-40:]) if r0 else None, "starts_with": repr(r0[:24]) if r0 else None}
    step("render", render, rec)

    def raw_mode():      # raw generate on the rendered prompt must reproduce the chat answer; then one forced step
        same, n, d0 = 0, 0, []
        opts = {"temperature": 0.0, "num_predict": 128, "seed": 0, "num_ctx": 4096, "top_p": 1.0}
        for i in range(5):
            r = priv["smoke"][i]["rendered"]
            if not r:
                continue
            body = {"model": tag, "prompt": r, "raw": True, "stream": False, "options": opts, "logprobs": True}
            if think is not None:
                body["think"] = think
            tick("raw_mode")
            js = srv.post("/api/generate", body, timeout=budget(900))
            n += 1
            same += h16(js.get("response") or "") == p1[i]["sha"]
            lp = js.get("logprobs") or []
            if lp and p1_lp[i]:
                d0.append(abs(float(lp[0]["logprob"]) - p1_lp[i][0][1]))
        top_n, n_stub = [], 0
        for c in priv["cal"][:10]:
            if not c["rendered"]:
                continue
            body = {"model": tag, "prompt": c["rendered"] + STUB, "raw": True, "stream": False, "logprobs": True,
                    "top_logprobs": 20, "options": dict(opts, num_predict=1)}
            if think is not None:
                body["think"] = think
            tick("raw_mode")
            js = srv.post("/api/generate", body, timeout=budget(900))
            lp = js.get("logprobs") or []
            alts = (lp[0].get("top_logprobs") or []) if lp else []
            c["ollama_top"] = [(tok_bytes(x).hex(), float(x["logprob"])) for x in alts]
            top_n.append(len(alts))
            n_stub += 1
        return {"raw_equals_chat": f"{same}/{n}", "first_token_logprob_absdiff_max": max(d0) if d0 else None,
                "stub_calls": n_stub, "top_logprobs_returned": sorted(set(top_n))}
    step("raw_mode", raw_mode, rec)

    PRIV.mkdir(parents=True, exist_ok=True)
    (PRIV / f"{key}.json").write_text(json.dumps(priv, ensure_ascii=False), encoding="utf-8")
    try:
        srv.post("/api/generate", {"model": tag, "keep_alive": 0}, timeout=120)     # unload: frees the GPU
    except Exception:  # noqa: BLE001
        pass
    rec["part_a_done"] = True
    save()


# ------------------------------------------------------------------------------------------------ Part B
def install_lcpp(cuda_libs: str) -> dict:
    majors = sorted({int(x) for x in re.findall(r"libcudart\.so\.(\d+)", cuda_libs)}, reverse=True)
    # cu122, cu121 and cu132 of 0.3.37 are plain AVX2 builds; cu123, cu124, cu125 and cu130 were compiled with AVX-512
    # instructions that the CPUs of T4 machines may lack (review of 23 December 2026), so they come last.
    order = {13: ["cu132", "cu130"], 12: ["cu122", "cu121", "cu124", "cu125", "cu123"]}
    tries = [i for m in majors for i in order.get(m, [])] or ["cu132", "cu122", "cu121"]
    tried = []
    for idx in tries:
        if left() < 6:
            break
        log = sh(f"{sys.executable} -m pip install -q --no-cache-dir llama-cpp-python=={LCPP_VERSION} --only-binary=:all: "
                 f"--extra-index-url https://abetlen.github.io/llama-cpp-python/whl/{idx} "
                 f"--report /tmp/pip_lcpp_{idx}.json 2>&1 | tail -n 4", timeout=budget(900))
        probe = sh(f"{sys.executable} -c \"import llama_cpp; print('LCPP', llama_cpp.__version__, "
                   f"llama_cpp.llama_supports_gpu_offload())\" 2>&1 | tail -n 3", timeout=120)
        wheel = None
        try:
            rep = json.loads(Path(f"/tmp/pip_lcpp_{idx}.json").read_text())
            for it in rep.get("install", []):
                if it.get("metadata", {}).get("name", "").replace("_", "-") == "llama-cpp-python":
                    di = it.get("download_info", {})
                    wheel = {"url": di.get("url"), "hashes": (di.get("archive_info") or {}).get("hashes")}
        except Exception:  # noqa: BLE001
            pass
        tried.append({"index": idx, "pip_tail": log[-300:], "probe": probe[-300:], "wheel": wheel})
        with LOCK:
            REPORT["lcpp_tried"] = list(tried)
        if re.search(rf"LCPP {re.escape(LCPP_VERSION)} True", probe):
            return {"ok": True, "index": idx, "wheel": wheel, "tried": tried, "cuda_majors": majors}
        sh(f"{sys.executable} -m pip uninstall -y -q llama-cpp-python", timeout=120)
    raise RuntimeError(f"no working CUDA wheel in {[t['index'] for t in tried]} of {tries} (CUDA majors {majors}); see lcpp_tried")


def crash_summary(stderr: str) -> str:
    """Where a Python traceback ended, WITHOUT its message: a message can quote the text that was being tokenised
    (llama_cpp/_internals.py: 'Failed to tokenize: text=...')."""
    frames = re.findall(r'File "[^"]*?([^"/]+)", line (\d+), in (\S+)', stderr)[-4:]
    last = (stderr.strip().splitlines() or [""])[-1]
    kind = re.match(r"[A-Za-z_][\w.]*", last)
    return " < ".join(f"{f}:{ln}:{fn}" for f, ln, fn in reversed(frames)) + " | " + (kind.group(0) if kind else "")[:60]


def part_b(key: str, gpu: int) -> dict:
    out = Path(f"/tmp/partb_{key}.json")
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(gpu), PYTHONUTF8="1")
    cmd = [sys.executable, str(BUNDLE / "kaggle" / "smoke_partb.py"), str(PRIV / f"{key}.json"), str(out)]
    if out.exists():
        out.unlink()
    try:
        r = subprocess.run(cmd, env=env, capture_output=True, text=True, errors="replace",
                           timeout=max(120, int(left() * 60) - 60))
        code, err = r.returncode, r.stderr or ""
    except subprocess.TimeoutExpired as e:
        code, err = "timeout", (e.stderr.decode("utf-8", "replace") if isinstance(e.stderr, bytes) else e.stderr or "")
    Path(f"/tmp/partb_{key}.log").write_text(err[-40000:], encoding="utf-8")
    if not out.exists():
        raise RuntimeError(f"exit {code}: {crash_summary(err)}")
    d = json.loads(out.read_text(encoding="utf-8"))
    d["exit"] = code
    if code != 0:
        d["crash"] = crash_summary(err)
    d["offload_lines"] = [ln[:200] for ln in err.splitlines() if "offload" in ln.lower()][:4]
    return d


# ------------------------------------------------------------------------------------------------ main
def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    env = step("env", env_info) or {}
    bundle = step("bundle", find_bundle)
    if not bundle:
        save()
        return 0
    import yaml
    eng = yaml.safe_load((BUNDLE / "configs" / "models.yaml").read_text(encoding="utf-8"))["local_engine"]
    rows = [json.loads(ln) for ln in (BUNDLE / "data/kaggle_requests/smoke.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    smoke = [r["messages"][0]["content"] for r in rows]
    cal = [json.loads(ln) for ln in (BUNDLE / "data/kaggle_requests/cal_v1.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    longs = [json.loads(ln)["content"] for ln in (BUNDLE / "data/kaggle_requests/long_v1.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
    REPORT["inputs"] = {"smoke": len(smoke), "cal": len(cal), "long": len(longs), "ollama_pin": eng["ollama_version"]}

    if not step("ollama_install", lambda: install_ollama(eng["ollama_version"])):
        save()
        return 0
    s0, s1 = Server(0), Server(1)
    v0 = step("server0", s0.start)
    n_gpu = env.get("n_gpu", 0)
    v1 = step("server1", s1.start) if n_gpu >= 2 else None
    if not v1:
        s1.stop()                # a server that did not answer may still hold GPU 1
    lcpp = {}
    t_inst = threading.Thread(target=lambda: lcpp.update(step("lcpp_install", lambda: install_lcpp(env.get("cuda_libs", ""))) or {}))
    t_inst.start()

    def lane(srv, keys):
        for k in keys:
            if left() < 8:
                note(f"{k}: skipped, {left():.1f} min left")
                REPORT["models"].setdefault(k, {})["skipped"] = "time"
                continue
            try:
                part_a(srv, k, eng, smoke, cal, longs)
            except Exception as e:  # noqa: BLE001
                REPORT["models"].setdefault(k, {})["crash"] = f"{type(e).__name__}: {e}"[:400]
            save()

    lanes = []
    if v0:
        lanes.append(threading.Thread(target=lane, args=(s0, MODELS_A0 if v1 else MODELS_A0 + MODELS_A1)))
    if v1:
        lanes.append(threading.Thread(target=lane, args=(s1, MODELS_A1 if v0 else MODELS_A1 + MODELS_A0)))
    for t in lanes:
        t.start()
    gpu_b = 1 if n_gpu >= 2 else 0
    if v1:                       # GPU 1 is free for Part B as soon as its lane has ended and its server is stopped
        lanes[-1].join()
        s1.stop()
    elif gpu_b == 0:             # one GPU: Part B must not share it with a model that Ollama is serving
        for t in lanes:
            t.join()
        s0.stop()
    t_inst.join()
    done = set()
    while lcpp.get("ok") and left() > 4 and len(done) < len(PARTB_ORDER):
        alive = any(t.is_alive() for t in lanes)          # read BEFORE the files: a lane writes its file, then ends
        ready = [k for k in PARTB_ORDER if k not in done and (PRIV / f"{k}.json").exists()]
        if not ready:
            if not alive:
                break
            time.sleep(5)
            continue
        k = ready[0]
        done.add(k)
        step(k, lambda k=k: part_b(k, gpu_b), REPORT["partb"])
    for t in lanes:
        t.join()
    s0.stop()
    s1.stop()
    with LOCK:
        for k in MODELS_A0 + MODELS_A1:
            REPORT["models"].setdefault(k, {"skipped": "no Ollama server started"})
        for k in PARTB_ORDER:
            if k not in done:
                REPORT["partb"][k] = {"ok": False, "skipped": "llama-cpp-python not installed" if not lcpp.get("ok")
                                      else "no Part A output" if not (PRIV / f"{k}.json").exists()
                                      else f"time: {left():.1f} min left"}
    REPORT["logs"] = {f"ollama{i}": [ln[:300] for ln in sh(f"grep -iE 'inference compute|offload|library=|level=ERROR' /tmp/ollama{i}.log | head -n 12").splitlines()]
                      for i in (0, 1)}
    REPORT["end"] = {"minutes": round(minutes(), 2), "df": sh("df -h /tmp /kaggle/working | tail -n +2")[:300],
                     "working_files": sorted(p.name for p in OUT.iterdir())}
    (OUT / "env.json").write_text(json.dumps({"env": env, "ollama": REPORT["steps"].get("ollama_install"),
                                               "lcpp": REPORT["steps"].get("lcpp_install"), "git_commit": GIT_COMMIT,
                                               "bundle": bundle}, ensure_ascii=False, indent=1), encoding="utf-8")
    save()
    note("done")
    return 0


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        REPORT["fatal"] = f"{type(e).__name__}: {e}"[:600]
        REPORT["fatal_trace"] = traceback.format_exc()[-1500:]
        save()
