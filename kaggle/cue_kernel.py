"""Kaggle T4 x2 kernel of the cue session (experiment id `cue`): one Ollama server per GPU, the bundle's runner per model.

MODE "check": install the pinned Ollama, pull the three registered tags and call `experiments/cue/run_cue.py --check`
for each (version, manifest, weights, template, request-file hashes, one general-knowledge prompt). No study question
can be sent in this mode: the only runner command this script can build is the `--check` one.
MODE "run": the same check, then the runner itself. The runner refuses unless the author approved the new sentences,
the plan record is in the bundle and valid, and inputs, pins and hardware are the fixed ones; a refusal is written to
the session report and the kernel goes on to the next model.

Server 0 (GPU 0): qwen3_8b, then sailor2_8b. Server 1 (GPU 1): vistral_7b. One request at a time per server.
Output, all under /kaggle/working/out/: <model>.jsonl, <model>.stats.json, <model>.sha256 (MODE "run") and session.json
(environment, pins found, bundle commit and hashes, start and end times, counts per model, written again after every
model). No answer text is printed or written to the session report, and no path that carries the name of the Kaggle
account: files under /kaggle/input are named by their last two parts. Resume: an earlier <model>.jsonl with its
.stats.json found under /kaggle/input (an earlier output attached as a source) is copied to the output folder first
and the runner continues from it; if the runner refuses that file as not of this session, the next one is tried.

Every blocking call is bounded by the time budget (MAX_MIN; push with `-t` a little above it as the backstop), and
every step is independent: a failed step is written to the report and the next one runs.

Exit code, after session.json is saved: 1 when the report has a fatal error or a failed step, when a check kernel did
not check every model, or when a run kernel ends with a model that is not complete for a reason other than the time
limit (a refusal of the runner, failures in a row, requests given up); else 0. A session that only ran out of time
exits 0: the next session continues. NOT VERIFIED on Kaggle: whether the files of a kernel that exits 1 can still be
fetched. The log names every failed step and the exit reason in any case.

Rendered by scripts/kaggle_t4.py render-cue (fills the __CONSTANTS__ below); do not push this file directly.
"""
import datetime as dt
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
MODE = "__MODE__"                        # "check" or "run"
MODELS_0 = ["qwen3_8b", "sailor2_8b"]    # server 0 (GPU 0), in this order
MODELS_1 = ["vistral_7b"]                # server 1 (GPU 1)
RUNNER = "experiments/cue/run_cue.py"
RESERVE_MIN = 8.0                        # kept for unloading, the report and the end of the kernel
MIN_RUN_MIN = 5.0                        # a study run is not started with less than this left after the reserve
MIN_KILL_S = 60.0                        # a runner is never ended sooner than this after its start
GRACE_S = 20.0                           # between asking a runner to end (SIGTERM: it writes its stats) and killing it
OTHER_RUN = "rows of another request file or another run"     # the runner's refusal of a file that is not its own

T0 = time.time()
OUT = Path("/kaggle/working/out")
TMP = Path("/tmp/cue_private")           # runner logs and check files; Kaggle does not keep /tmp
BUNDLE = Path("/tmp/bundle")
INPUT = "/kaggle/input"
LOCK = threading.Lock()
REPORT = {"kind": "vnsoc-cue-t4", "mode": MODE, "git_commit": GIT_COMMIT, "sums_sha256": SUMS_SHA256,
          "bundle_sha256": BUNDLE_SHA256, "max_min": MAX_MIN, "steps": {}, "models": {}, "errors": []}
PROGRESS = re.compile(r"^\[[a-z0-9_]+\] ")           # the runner's own progress lines (counts and times only)
PRIVATE_PATH = re.compile(r"/kaggle/input/[^\s\"'\\,;)\]}]+")      # carries the name of the Kaggle account
CANDIDATES: dict = {}                    # model -> earlier output files under INPUT, best first (set by `restore`)


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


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


def scrub(text: str) -> str:
    """Second line of defence for the report: a path under /kaggle/input that reached a message (an exception text)
    keeps its file name only, and only when it lies deep enough to be a file inside a dataset or kernel folder."""
    def cut(m):
        parts = m.group(0)[len("/kaggle/input/"):].split("/")
        return "/kaggle/input/.../" + parts[-1] if len(parts) >= 4 else "/kaggle/input/..."
    return PRIVATE_PATH.sub(cut, text)


def save() -> None:
    with LOCK:
        OUT.mkdir(parents=True, exist_ok=True)
        REPORT["minutes"] = round(minutes(), 2)
        for _ in range(20):
            try:
                txt = scrub(json.dumps(REPORT, ensure_ascii=False, indent=1))
                break
            except RuntimeError:          # another thread added a key while the report was being serialised
                time.sleep(0.02)
        else:
            return
        tmp = OUT / "session.json.tmp"
        tmp.write_text(txt, encoding="utf-8")
        tmp.replace(OUT / "session.json")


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


# ------------------------------------------------------------------------------------------------ the runner
def crash_summary(stderr: str) -> str:
    """Where a Python traceback ended, WITHOUT its message: a message can quote the text that was being tokenised
    (llama_cpp/_internals.py: 'Failed to tokenize: text=...')."""
    frames = re.findall(r'File "[^"]*?([^"/]+)", line (\d+), in (\S+)', stderr)[-4:]
    last = (stderr.strip().splitlines() or [""])[-1]
    kind = re.match(r"[A-Za-z_][\w.]*", last)
    return " < ".join(f"{f}:{ln}:{fn}" for f, ln, fn in reversed(frames)) + " | " + (kind.group(0) if kind else "")[:60]


def runner_cmd(what: str, key: str, srv, out, max_minutes: float | None = None) -> list[str]:
    """Command line of the bundle's runner for one model. `what` "check" builds the `--check` form: the runner then
    verifies and times one general-knowledge prompt and never enters its request loop. The study form exists only in
    MODE "run"; in MODE "check" asking for it is an error, so this kernel cannot send a study question."""
    cmd = [sys.executable, str(BUNDLE / RUNNER), "--model", key, "--url", srv.url, "--out", str(out),
           "--models-dir", srv.models_dir]
    if what == "check":
        return cmd + ["--pull", "--check"]
    if what == "run" and MODE == "run" and max_minutes is not None:
        return cmd + ["--max-minutes", f"{max_minutes:.1f}"]
    raise RuntimeError(f"no study run can be started in mode {MODE!r} (asked: {what!r})")


def call(cmd: list[str], tag: str, timeout: float) -> dict:
    """Run the runner; echo its progress lines (counts and times); keep its exit code and, from stderr, only a
    'STOP: ...' line or a traceback summary without the message. A runner that outlives `timeout` seconds (never
    less than MIN_KILL_S) is asked to end, then killed after GRACE_S: its `exit` is then "timeout"."""
    TMP.mkdir(parents=True, exist_ok=True)
    errp, hit, last = TMP / f"{tag}.err", [], ""
    env = dict(os.environ, PYTHONUTF8="1", VNSOC_ROOT=str(BUNDLE))
    with open(errp, "w", encoding="utf-8") as ef:
        proc = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=ef, text=True, encoding="utf-8",
                                errors="replace")

        def end() -> None:
            hit.append(1)
            proc.terminate()              # SIGTERM: run_cue.py leaves through its `finally` and writes its stats
            try:
                proc.wait(timeout=GRACE_S)
            except subprocess.TimeoutExpired:
                proc.kill()

        killer = threading.Timer(max(MIN_KILL_S, timeout), end)
        killer.start()
        try:
            for line in proc.stdout:
                if PROGRESS.match(line):
                    last = line.strip()[:200]
                    note(last)
            code = proc.wait()
        finally:
            killer.cancel()
    err = errp.read_text(encoding="utf-8", errors="replace")
    stop = next((ln.strip()[:400] for ln in reversed(err.splitlines()) if ln.startswith("STOP:")), None)
    res = {"exit": "timeout" if hit else code, "last_progress": last}
    if stop:
        res["stop"] = stop
    elif res["exit"] not in (0, 2, 3, "timeout"):
        res["crash"] = crash_summary(err)
    return res


def n_lines(p) -> int:
    with open(p, "rb") as f:
        return sum(1 for _ in f)


def of_runner(path, key: str) -> bool:
    """An output file of the cue runner for this model: the stats file beside it names the experiment and the model,
    and the first stored line carries `cell` and `block` (searched as bytes; no row is parsed)."""
    try:
        d = json.loads(Path(path).with_name(f"{key}.stats.json").read_text(encoding="utf-8"))
        with open(path, "rb") as f:
            line = f.readline()
    except (OSError, ValueError):
        return False
    return (isinstance(d, dict) and d.get("experiment") == "cue" and d.get("model_key") == key
            and b'"cell": "' in line and b'"block": "' in line)


def candidates(key: str, root: str) -> list[str]:
    """Earlier <model>.jsonl files under `root`, best first: files of this runner (`of_runner`) before any other,
    then the file with the most lines."""
    found = [p for p in glob.glob(f"{root}/**/{key}.jsonl", recursive=True) if os.path.isfile(p)]
    return sorted(found, key=lambda p: (not of_runner(p, key), -n_lines(p), p))


def take(key: str, path: str, out: Path) -> dict:
    """Copy one earlier output file, and the stats file beside it, into the output folder (in place of what is
    there: a stats file or hash file of another candidate never stays beside the rows)."""
    stats = Path(path).with_name(f"{key}.stats.json")
    for name in (f"{key}.stats.json", f"{key}.sha256"):
        (out / name).unlink(missing_ok=True)
    shutil.copyfile(path, out / f"{key}.jsonl")
    if stats.is_file():
        shutil.copyfile(stats, out / f"{key}.stats.json")
    return {"from": short(path), "rows": n_lines(path), "sha256": sha256_file(path), "stats_file": stats.is_file(),
            "of_this_runner": of_runner(path, key)}


def restore(keys: list[str], root: str | None = None, out: Path | None = None) -> dict:
    """Resume: for every model whose output is not yet in `out` (default OUT), copy the best earlier <model>.jsonl
    found under `root` (default INPUT; see `candidates`) and the <model>.stats.json beside it. The runner checks the
    rows and continues from them; if it refuses the file as not of this session, `run_model` takes the next one."""
    root, out = root or INPUT, out or OUT
    out.mkdir(parents=True, exist_ok=True)
    info = {}
    for k in keys:
        if (out / f"{k}.jsonl").exists():
            info[k] = {"kept": "already in the output folder"}
            continue
        found = candidates(k, root)
        if not found:
            continue
        CANDIDATES[k] = found
        info[k] = take(k, found[0], out) | {"candidates": len(found)}
    return info


STALE = ("ok", "left", "cut_off_in_use", "no_answer")     # counters that are old when the runner was killed


def counts_of(key: str, out: Path | None = None) -> dict | None:
    """Counts of one model from the runner's stats file (no answer text is in that file) and the number of lines of
    its row file. When the last session has no end time the runner was killed and its counters are up to 24 requests
    old: they move to `stale_stats`, `complete` is false, and the rows are counted from the file (lines only)."""
    out = out or OUT
    sp, rows = out / f"{key}.stats.json", out / f"{key}.jsonl"
    if not sp.exists():
        return None
    try:
        d = json.loads(sp.read_text(encoding="utf-8"))
        if not isinstance(d, dict):
            raise ValueError("not an object")
    except (OSError, ValueError) as e:
        return {"error": f"{sp.name}: not readable ({type(e).__name__})", "complete": False}
    c = {k: d.get(k) for k in ("requests", "ok", "left", "cut_off_in_use", "no_answer", "complete",
                               "first_request_at", "first_request_at_note", "manifest", "manifest_is", "weights",
                               "ollama")}
    c["gave_up"] = len(d.get("gave_up") or [])
    c["sessions"] = len(d.get("sessions") or [])
    last = c["last_session"] = (d.get("sessions") or [None])[-1]
    c["rows_in_file"] = n_lines(rows) if rows.exists() else 0
    if isinstance(last, dict) and last.get("ended_at") is None:
        c["stale_stats"] = {k: c[k] for k in STALE}
        c.update(dict.fromkeys(STALE), complete=False)
        if isinstance(last.get("rows_before"), int):
            c["rows_written_by_last_session"] = c["rows_in_file"] - last["rows_before"]
    sha = out / f"{key}.sha256"
    c["sha256"] = sha.read_text(encoding="utf-8").split()[0] if sha.exists() else None
    return c


def check_model(srv, key: str) -> dict:
    """Pull (or build) the tag and run the runner's --check: pins, inputs, one general-knowledge prompt."""
    tick(f"check {key}")
    d = TMP / "check"
    r = call(runner_cmd("check", key, srv, d), f"{key}_check", budget(3000))
    if r["exit"] != 0:
        raise RuntimeError(r.get("stop") or f"exit {r['exit']}: {r.get('crash')}")
    return json.loads((d / f"{key}.check.json").read_text(encoding="utf-8"))


def run_model(srv, key: str) -> dict:
    """The study requests of one model, through the runner. Exit 2 or 3 (not complete) and a runner ended by the time
    budget ("timeout") are results, not failures. When the runner refuses a restored output file as not of this
    session, the next candidate of `restore` is copied and the runner is called again (it had sent nothing)."""
    tick(f"run {key}")
    tried = []
    while True:
        mins = left() - RESERVE_MIN
        if mins < MIN_RUN_MIN:
            raise TimeoutError(f"{left():.1f} min left: not started; the next session continues")
        r = call(runner_cmd("run", key, srv, OUT, mins), f"{key}_run", (left() - 3) * 60)
        rest = CANDIDATES.get(key) or []
        if not (OTHER_RUN in (r.get("stop") or "") and len(rest) > 1):
            break
        tried.append({"refused": short(rest[0]), "stop": r["stop"][:200]})
        CANDIDATES[key] = rest[1:]
        tried.append({"taken": take(key, rest[1], OUT)})
        note(f"{key}: restored file refused by the runner, taking the next of {len(rest)}")
    if tried:
        r["restore_again"] = tried
    r["counts"] = counts_of(key)
    if r["exit"] not in (0, 2, 3, "timeout"):
        raise RuntimeError(r.get("stop") or f"exit {r['exit']}: {r.get('crash')}")
    return r


def summarise() -> None:
    """Counts per model, the first study request and `complete`, from the runner's stats files. Called after every
    model, so that a kernel Kaggle stops at its own time limit leaves them in the last saved session.json."""
    counts = {k: counts_of(k) for k in MODELS_0 + MODELS_1}
    firsts = [c["first_request_at"] for c in counts.values() if c and c.get("first_request_at")]
    with LOCK:
        REPORT["counts"] = counts
        REPORT["first_request_at"] = min(firsts, key=dt.datetime.fromisoformat) if firsts else None
        REPORT["complete"] = all(c and c.get("complete") for c in counts.values())


def lane(srv, keys: list[str], tags: dict) -> None:
    for k in keys:
        rec = REPORT["models"].setdefault(k, {})
        if left() < 3:                    # `tick` would raise: a model the time did not reach is not a failed step
            rec["time_limit"] = f"not checked: {left():.1f} min left"
            save()
            continue
        ok = step("check", lambda k=k: check_model(srv, k), rec)
        if MODE == "run":
            if not ok:
                rec["run"] = {"ok": False, "skipped": "the check failed"}
            elif left() - RESERVE_MIN < MIN_RUN_MIN:
                rec["run"] = {"ok": False, "skipped": "time limit"}
                rec["time_limit"] = f"not run: {left():.1f} min left; the next session continues"
            else:
                step("run", lambda k=k: run_model(srv, k), rec)
            summarise()
        try:
            srv.post("/api/generate", {"model": tags[k], "keep_alive": 0}, timeout=120)     # unload: frees the GPU
        except Exception:  # noqa: BLE001
            pass
        save()


# ------------------------------------------------------------------------------------------------ main
def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    REPORT["started_at"] = now_iso()
    if MODE not in ("check", "run"):
        raise RuntimeError(f"unknown mode {MODE!r}")
    env = step("env", env_info) or {}
    bundle = step("bundle", find_bundle)
    if not bundle:
        return 0
    import yaml
    eng = yaml.safe_load((BUNDLE / "configs" / "models.yaml").read_text(encoding="utf-8"))["local_engine"]
    tags = {k: eng["pins"][k]["tag"] for k in MODELS_0 + MODELS_1}
    REPORT["ollama_pin"] = eng["ollama_version"]
    if not step("ollama_install", lambda: install_ollama(eng["ollama_version"])):
        return 0
    if MODE == "run":
        step("resume", lambda: restore(MODELS_0 + MODELS_1))
    s0, s1 = Server(0), Server(1)
    v0 = step("server0", s0.start)
    v1 = step("server1", s1.start) if env.get("n_gpu", 0) >= 2 else None
    if not v1:
        s1.stop()                # a server that did not answer may still hold GPU 1
    lanes = []
    if v0:
        lanes.append(threading.Thread(target=lane, args=(s0, MODELS_0 if v1 else MODELS_0 + MODELS_1, tags)))
    if v1:
        lanes.append(threading.Thread(target=lane, args=(s1, MODELS_1 if v0 else MODELS_1 + MODELS_0, tags)))
    for t in lanes:
        t.start()
    for t in lanes:
        t.join()
    s0.stop()
    s1.stop()
    with LOCK:
        for k in MODELS_0 + MODELS_1:
            REPORT["models"].setdefault(k, {"skipped": "no Ollama server started"})
    if MODE == "run":
        summarise()
    REPORT["logs"] = {f"ollama{i}": [ln[:300] for ln in sh(f"grep -iE 'inference compute|offload|library=|level=ERROR' /tmp/ollama{i}.log | head -n 12").splitlines()]
                      for i in (0, 1)}
    REPORT["end"] = {"df": sh("df -h /tmp /kaggle/working | tail -n +2")[:300],
                     "working_files": {p.name: p.stat().st_size for p in sorted(OUT.iterdir())}}
    return 0


def ended_by_time(key: str) -> bool:
    """The model is not complete only because the time ran out: the kernel did not reach it, or its runner stopped at
    its own time limit or was ended by the time budget."""
    rec, c = (REPORT.get("models") or {}).get(key) or {}, (REPORT.get("counts") or {}).get(key) or {}
    v = (rec.get("run") or {}).get("value") or {}
    return bool(rec.get("time_limit")) or v.get("exit") == "timeout" or (
        v.get("exit") == 3 and (c.get("last_session") or {}).get("stopped") == "time limit")


def exit_code() -> tuple[int, str]:
    """(0, "") or (1, reason): a fatal error; a failed step; a check kernel that did not check every model; a run
    kernel with a model that is not complete for a reason other than the time limit."""
    keys, models = MODELS_0 + MODELS_1, REPORT.get("models") or {}
    if REPORT.get("fatal"):
        return 1, "fatal error"
    if REPORT.get("errors"):
        return 1, "failed steps: " + ", ".join(sorted(set(REPORT["errors"])))
    if MODE == "check":
        bad = [k for k in keys if not ((models.get(k) or {}).get("check") or {}).get("ok")]
        return (1, "not checked: " + ", ".join(bad)) if bad else (0, "")
    counts = REPORT.get("counts") or {}
    bad = [k for k in keys if not (counts.get(k) or {}).get("complete") and not ended_by_time(k)]
    return (1, "not complete for a reason other than the time limit: " + ", ".join(bad)) if bad else (0, "")


def entry() -> int:
    """The whole kernel: whatever happens, session.json is written with the end time, the exit code and its reason;
    then the code is returned (see `exit_code`)."""
    try:
        main()
    except Exception as e:  # noqa: BLE001
        REPORT["fatal"] = f"{type(e).__name__}: {e}"[:600]
        REPORT["fatal_trace"] = traceback.format_exc()[-1500:]
        if MODE == "run":
            try:
                summarise()
            except Exception:  # noqa: BLE001
                pass
    REPORT["ended_at"] = now_iso()
    REPORT["exit_code"], REPORT["exit_reason"] = exit_code()
    save()
    note("done" if not REPORT["exit_code"] else f"done; exit code {REPORT['exit_code']}: {REPORT['exit_reason']}")
    return REPORT["exit_code"]


if __name__ == "__main__":
    sys.exit(entry())
