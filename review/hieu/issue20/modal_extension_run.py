"""Step 2 of issue #20 on Modal: run the registered study questions of Addendum 6 for chosen models on 2 x T4.

  modal run review/hieu/issue20/modal_extension_run.py --models gemma3_12b,ministral3_14b,phi4_14b --dry-run
  modal run --detach review/hieu/issue20/modal_extension_run.py --models gemma3_12b,ministral3_14b,phi4_14b
  modal run review/hieu/issue20/modal_extension_run.py --models gemma3_4b --plumbing-test   # --check only, any time

What it does: for each model, one container (2 x Tesla T4, Ollama at the registered version) runs
`extension/run_extension.py --model <key> --out /out --pull --max-minutes N` (and, once the model is complete,
`extension/resend_incomplete.py`, D104), i.e. the repository's own runner with all
its guards (registered request file, Ollama version, manifest and weights; no answer is ever printed). Outputs
(<model>.jsonl, .stats.json, and when complete .sha256) live on a Modal Volume that is committed every 2 minutes, so a
stopped or pre-empted run continues where it ended (re-run the same command). After each model the three files are
downloaded to --out-dir (default ~/vnsoc_extension_out, outside the repository) and the SHA-256 is recomputed.

Guards of this wrapper: (1) refuses to start while prereg/addenda/addendum_6_filed.json is missing or does not match the
addendum text (the runner repeats the check inside the container); (2) a cost cap (--cap-usd, default 15) counted from
the measured wall time of every container (rate: 2 x USD 0.59/h x 1.35 overhead, the factors of scripts/modal_ollama.py);
the next model is not started if its estimate would pass the cap; (3) a hard time-out per container. It never opens or
prints a .jsonl file and does no grading. Nothing in the repository is changed.

Pull the repository before running (`git pull`) so the filing record and the registered files are the current ones.
"""
import csv
import datetime as dt
import hashlib
import sys
import threading
import time
from pathlib import Path

import modal

_P = Path(__file__).resolve().parents
ROOT = _P[3] if len(_P) > 3 else Path("/repo")
OLLAMA_VERSION = "0.40.21"            # registered (configs/extension.yaml); the runner re-checks it
GPU = "T4:2"
USD_PER_H = 2 * 0.59 * 1.35           # about 1.59 USD per hour
# hours_at_100_tokens measured on 16/12/2026 (review/hieu/issue20/check_output.txt); estimate only
EST_H = {"gemma3_4b": 0.5, "qwen35_4b": 0.5, "medgemma_4b": 0.5, "llama31_8b": 1.0, "gemma3_12b": 1.5,
         "ministral3_14b": 1.4, "phi4_14b": 1.6, "gemma3_27b": 2.6, "qwen35_9b": 0.9, "qwen35_27b": 8.0,
         "medgemma_27b": 2.6}              # the four small ones are guesses (Minh runs them on the laptop)
SETUP_MIN = 20                        # download + load + wrap-up, added to the time limit of each container

image = (modal.Image.debian_slim(python_version="3.12")
         .apt_install("curl", "ca-certificates", "zstd")
         .run_commands(f"curl -fsSL https://ollama.com/install.sh | OLLAMA_VERSION={OLLAMA_VERSION} sh")
         .pip_install("requests", "pyyaml"))
if modal.is_local():
    image = (image
             .add_local_dir(str(ROOT / "extension"), "/repo/extension", ignore=["**/__pycache__"])
             .add_local_dir(str(ROOT / "src"), "/repo/src", ignore=["**/__pycache__", "**/*.egg-info"])
             .add_local_dir(str(ROOT / "configs"), "/repo/configs")
             .add_local_dir(str(ROOT / "prereg" / "addenda"), "/repo/prereg/addenda"))
app = modal.App("issue20-extension-run", image=image)
vol = modal.Volume.from_name("issue20-extension-out", create_if_missing=True)


def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


@app.function(gpu=GPU, volumes={"/out": vol}, timeout=23 * 3600)
def run_model(model: str, max_minutes: float, check_only: bool = False, limit: int = 0) -> dict:
    import os
    import subprocess

    import requests

    t0 = time.time()
    stop = threading.Event()

    def committer():                       # keep the Volume current so a stop loses at most 2 minutes
        while not stop.wait(120):
            try:
                vol.commit()
            except Exception as e:  # noqa: BLE001
                print("volume commit failed:", type(e).__name__, flush=True)

    threading.Thread(target=committer, daemon=True).start()
    env = dict(os.environ, OLLAMA_MODELS="/tmp/ollama", OLLAMA_KEEP_ALIVE="30m")
    srv = subprocess.Popen(["ollama", "serve"], stdout=open("/tmp/ollama.log", "w"), stderr=subprocess.STDOUT, env=env)
    for _ in range(90):
        try:
            requests.get("http://127.0.0.1:11434/api/version", timeout=2)
            break
        except requests.RequestException:
            time.sleep(1)
    cmd = ["python", "-u", "/repo/extension/run_extension.py", "--model", model, "--out", "/out", "--pull"]
    cmd += ["--check"] if check_only else ["--max-minutes", str(max_minutes)]
    if limit and not check_only:
        cmd += ["--limit", str(limit)]
    lines = []
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for ln in p.stdout:                    # progress lines only; the runner prints no answer text
        lines.append(ln.rstrip())
        if ln.startswith(f"[{model}]") or ln.startswith("STOP") or ln.startswith("SHA-256"):
            print(ln.rstrip(), flush=True)
    rc = p.wait()
    if rc == 0 and not check_only:        # D104 (as in the Kaggle notebook): resend answers cut off without an error
        q = subprocess.Popen(["python", "-u", "/repo/extension/resend_incomplete.py", "--model", model, "--out", "/out"],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for ln in q.stdout:
            lines.append(ln.rstrip())
            print(ln.rstrip()[:300], flush=True)
        q.wait()
    stop.set()
    vol.commit()
    srv.terminate()
    return {"model": model, "exit": rc, "seconds": round(time.time() - t0, 1), "tail": lines[-12:]}


def _ledger(out: Path, row: list):
    p = out / "modal_cost_ledger.csv"
    new = not p.exists()
    with open(p, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["utc", "model", "seconds", "usd_estimate", "exit"])
        w.writerow(row)


def _spent(out: Path) -> float:
    p = out / "modal_cost_ledger.csv"
    if not p.exists():
        return 0.0
    with open(p, encoding="utf-8") as f:
        return sum(float(r["usd_estimate"]) for r in csv.DictReader(f))


@app.local_entrypoint()
def main(models: str, cap_usd: float = 15.0, max_minutes: float = 540.0, out_dir: str = "",
         dry_run: bool = False, plumbing_test: bool = False, limit: int = 0):
    sys.path.insert(0, str(ROOT / "src"))
    from vnsoc.run import filing

    ms = [m for m in models.split(",") if m]
    unknown = [m for m in ms if m not in EST_H]
    if unknown:
        raise SystemExit(f"STOP: unknown model key(s) {unknown}")
    out = Path(out_dir) if out_dir else Path.home() / "vnsoc_extension_out"
    out.mkdir(parents=True, exist_ok=True)
    spent = _spent(out)
    est = {m: EST_H[m] * USD_PER_H * (1.0 if plumbing_test else 1.15) for m in ms}
    print(f"models {ms} on {GPU}; spent so far USD {spent:.2f}; cap USD {cap_usd:.2f}; out {out}")
    print({m: f"~{EST_H[m]:.1f} h, ~USD {est[m]:.2f}" for m in ms}, "| total ~USD", round(sum(est.values()), 2))
    if dry_run:
        return
    if not plumbing_test:
        try:
            filing.require_filed(ROOT)
        except filing.NotFiled as e:
            raise SystemExit(f"STOP: {e}. Run `git pull` after Minh files Addendum 6; nothing was started.")
    for m in ms:
        if spent + est[m] > cap_usd:
            print(f"STOP before {m}: spent {spent:.2f} + estimate {est[m]:.2f} would pass the cap {cap_usd:.2f}")
            break
        mm = max_minutes                    # the cost cap, not a guess of the run time, limits the spending (phi4_14b took 2x its estimate)
        t0 = time.time()
        r = run_model.with_options(timeout=int((mm + SETUP_MIN) * 60)).remote(m, mm, plumbing_test, limit)
        usd = (time.time() - t0) / 3600 * USD_PER_H
        spent += usd
        _ledger(out, [dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), m, round(time.time() - t0),
                      round(usd, 2), r["exit"]])
        print(f"{m}: exit {r['exit']}, {r['seconds']} s, ~USD {usd:.2f}, total ~USD {spent:.2f}")
        for fe in vol.listdir("/"):         # download this model's files; never read their content
            if fe.path.startswith(m + "."):
                dst = out / fe.path
                with open(dst, "wb") as f:
                    for chunk in vol.read_file(fe.path):
                        f.write(chunk)
        sh = out / f"{m}.sha256"
        if sh.exists():
            want = sh.read_text(encoding="utf-8").split()[0]
            got = _sha(out / f"{m}.jsonl")
            print(f"{m}: COMPLETE, SHA-256 {'matches' if got == want else 'DOES NOT MATCH'} {want}")
        elif not plumbing_test:
            print(f"{m}: not complete (time limit or stop); run the same command again to continue")
        if r["exit"] not in (0, 1):
            print("\n".join(r["tail"]))
            break
    print(f"done; spent ~USD {spent:.2f}; ledger {out / 'modal_cost_ledger.csv'}")
