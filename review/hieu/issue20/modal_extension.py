"""Step 1 of issue #20 on Modal (the user's own workspace) instead of Kaggle: run `extension/run_extension.py --check`
for each model on 2 x T4 (the registered "free hardware" class), inside a container with the registered Ollama version.

  modal run review/hieu/issue20/modal_extension.py --models gemma3_12b,phi4_14b [--dry-run]

--check downloads the model, verifies manifest and weights against configs/extension.yaml, times ONE general-knowledge
prompt and sends NO study question. The runner refuses to send study questions before prereg/addenda/addendum_6_filed.json
exists, so this wrapper cannot start step 2. Models are removed after each check (no volume, nothing kept).
It does not change any file of the repository; it only reads extension/, configs/ and src/vnsoc.
"""
import subprocess
import time
from pathlib import Path

import modal

_P = Path(__file__).resolve().parents
ROOT = _P[3] if len(_P) > 3 else Path('/repo')   # in the container the file sits at /root; the image has no local dirs to add there
OLLAMA_VERSION = "0.40.21"            # registered (configs/extension.yaml ollama_version); the runner re-checks it
GPU = "T4:2"
GPU_USD_PER_H = 2 * 0.59 * 1.35       # two T4 at the 18/11/2026 Modal rate, with the CPU/RAM overhead used in the repo
MAX_H = 2.0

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
app = modal.App("issue20-extension-check", image=image)


@app.function(gpu=GPU, timeout=int(MAX_H * 3600))
def check(models: list[str]) -> str:
    import os
    import requests

    log = []

    def say(s: str):
        print(s, flush=True)
        log.append(s)

    say(subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader", shell=True,
                       capture_output=True, text=True).stdout.strip())
    env = dict(os.environ, OLLAMA_MODELS="/tmp/ollama", OLLAMA_KEEP_ALIVE="30m")
    srv = subprocess.Popen(["ollama", "serve"], stdout=open("/tmp/ollama.log", "w"), stderr=subprocess.STDOUT, env=env)
    for _ in range(90):
        try:
            say("ollama " + str(requests.get("http://127.0.0.1:11434/api/version", timeout=2).json()))
            break
        except requests.RequestException:
            time.sleep(1)
    t0 = time.time()
    for m in models:
        say(f"=== {m} (t={time.time() - t0:.0f}s)")
        r = subprocess.run(["python", "/repo/extension/run_extension.py", "--model", m, "--out", "/tmp/out", "--pull",
                            "--check"], capture_output=True, text=True)
        say((r.stdout + r.stderr).strip()[-3000:])
        say(f"exit={r.returncode}")
        subprocess.run('for t in $(ollama list | tail -n +2 | cut -d" " -f1); do ollama rm $t; done', shell=True)
    srv.terminate()
    say(f"total {time.time() - t0:.0f}s")
    return "\n".join(log)


@app.local_entrypoint()
def main(models: str, dry_run: bool = False):
    ms = [x for x in models.split(",") if x]
    print(f"{len(ms)} models on {GPU}; cap {MAX_H} h = at most about USD {MAX_H * GPU_USD_PER_H:.2f}")
    if dry_run:
        return
    out = check.remote(ms)
    p = Path(__file__).with_name("check_output.txt")
    p.write_text(out, encoding="utf-8")
    print(f"saved {p}")
