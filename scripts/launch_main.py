"""Launch and monitor the main runs (Addendum 4 §5–§6, D65/D66). Dry run by default: prints the checks and commands.

  $PY scripts/launch_main.py check                 # gates, date, registered inputs, caps — no network, no cost
  $PY scripts/launch_main.py modal [--go]          # three Modal jobs (one per model, A10G, sequential, per-job caps);
                                                   # each followed by its exploratory positive-control job (PC,
                                                   # data/runs/main/posctl, cap configs/posctl.yaml max_usd_per_job)
  $PY scripts/launch_main.py claude [--go]         # Claude arm: Haiku then Sonnet (vnsoc.run.claude_arm, chunked)
  $PY scripts/launch_main.py monitor               # overrun trigger: projected cost per model vs its cap

The monitor reads only the `seconds` and `request_id` fields of the raw output rows and the Modal ledger — never an
answer text (Addendum 4 §5 'Overrun plan': only timings are read). Every launch refuses unless the run gate (HG4.14),
the Modal cap gate (HG4.16, for Modal) and the registered inputs check pass; the runners repeat those checks themselves.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc.run import engine  # noqa: E402

MODELS = ("qwen3_8b", "sailor2_8b", "vistral_7b")
CLAUDE = ("claude_haiku_5_5", "claude_sonnet_5_5")
CLAUDE_WITHDRAWN = True   # Addendum 4 §6: the exploratory Claude arm was withdrawn before any main-study request
REQUESTS = ROOT / "data" / "runs" / "main" / "requests" / "requests.jsonl"
CLAUDE_REQUESTS = ROOT / "data" / "runs" / "claude" / "requests" / "requests.jsonl"
# exploratory foreign-cue positive control (rev-novelty premain #7b; vnsoc.run.posctl): one job per model after its main
# job, same registered GPU/engine/gates, own small cap
POSCTL_REQUESTS = ROOT / "data" / "runs" / "main" / "posctl" / "requests.jsonl"
OUT_OPEN = ROOT / "data" / "runs" / "open" / "raw"
OUT_CLAUDE = ROOT / "data" / "runs" / "claude" / "raw"
LOGS = ROOT / "logs" / "main_runs"
# per-job limits of Addendum 4 §5 (forecast x 1.15 + USD 0.3 for starts and idle windows)
JOB_CAP_USD = {"qwen3_8b": 9.7, "sailor2_8b": 16.4, "vistral_7b": 7.7}
# benchmark mean seconds per request on the A10G (first-chunk estimate only; the runner re-estimates per chunk)
SEC_PER_REQUEST = {"qwen3_8b": 1.0, "sailor2_8b": 1.4, "vistral_7b": 0.8}
TRIGGER_SAMPLE_SHARE = 0.10
BENCH = ROOT / "data" / "runs" / "bench_modal_2026-11-18" / "raw"
SAMPLE_FACTOR = {"qwen3_8b": 0.48, "sailor2_8b": 0.75, "vistral_7b": 0.59}     # Addendum 4 §5 (prompt reuse)



def modal_profile() -> str:
    """Modal profile of the project (configs/budget.yaml modal.profile)."""
    import yaml
    return yaml.safe_load((ROOT / "configs" / "budget.yaml").read_text(encoding="utf-8"))["modal"]["profile"]

def posctl_cap_usd() -> float:
    return float(_yaml(ROOT / "configs" / "posctl.yaml")["max_usd_per_job"])


def prior_seconds(m: str) -> dict:
    """Prior seconds per (num_ctx, is_sample) block from the A10G benchmark (cell means as in the forecast)."""
    from vnsoc.run.forecast import raw_seconds

    s = raw_seconds(BENCH / f"{m}.a10g_seq.jsonl")
    mean = {c: sum(v) / len(v) for c, v in s.items() if v}
    w = {"A1|short|0": 2 * 2818, "A3|short|0": 2656, "A1|mcq|0": 920}     # A0 takes the A1 time (registered plan)
    g4096 = sum(w[c] * mean[c] for c in w if c in mean) / sum(w[c] for c in w if c in mean)
    return {(4096, False): g4096, (8192, False): mean.get("A2|short|0", 1.5),
            (8192, True): mean.get("A2|short|1", 1.5) * SAMPLE_FACTOR[m]}


def _yaml(p: Path) -> dict:
    import yaml

    return yaml.safe_load(p.read_text(encoding="utf-8"))


def checks(modal: bool = True) -> list[str]:
    problems = []
    if not engine.gate_done("HG4.14"):
        problems.append("cổng HG4.14 (Addendum 2–4 trên OSF) chưa xong")
    if modal:
        if not engine.gate_done("HG4.16"):
            problems.append("cổng HG4.16 (trần Modal) chưa xong")
        b = _yaml(ROOT / "configs" / "budget.yaml")["modal"]
        nb = str(b.get("not_before") or "")
        if nb and dt.date.today().isoformat() < nb:
            problems.append(f"trước ngày {nb} (configs/budget.yaml modal.not_before)")
        ledger = 0.0
        p = ROOT / "state" / "modal_ledger.csv"
        if p.exists():
            with p.open(encoding="utf-8") as f:
                ledger = sum(float(r["est_usd"] or 0) for r in csv.DictReader(f))
        caps = sum(JOB_CAP_USD.values()) + len(MODELS) * posctl_cap_usd()
        need = ledger + caps
        if float(b["cap_usd"]) + 1e-9 < need:
            problems.append(f"trần Modal {b['cap_usd']} < sổ {ledger:.2f} + trần con {caps:.1f} (gồm PC)")
    try:
        engine.require_registered_request_file(REQUESTS)
        if not CLAUDE_WITHDRAWN:
            engine.require_registered_request_file(CLAUDE_REQUESTS)
        if modal:
            engine.require_registered_request_file(POSCTL_REQUESTS)
    except engine.InputChanged as e:
        problems.append(str(e))
    return problems


def modal_commands() -> list[list[str]]:
    exe = str(ROOT / ".venv" / "Scripts" / "modal.exe")
    cmds = []
    for m in MODELS:
        cmds.append([exe, "run", str(ROOT / "scripts" / "modal_ollama.py"), "--requests", str(REQUESTS),
                     "--model-key", m, "--out", str(OUT_OPEN / f"{m}.jsonl"), "--job", f"T5.2-{m}",
                     "--max-usd", str(JOB_CAP_USD[m]), "--sec-per-request", str(SEC_PER_REQUEST[m])])
    return cmds


def posctl_commands() -> list[list[str]]:
    """Positive-control job of each model (job 'T5.2-PC-<model>', not counted by `monitor`)."""
    exe = str(ROOT / ".venv" / "Scripts" / "modal.exe")
    return [[exe, "run", str(ROOT / "scripts" / "modal_ollama.py"), "--requests", str(POSCTL_REQUESTS),
             "--model-key", m, "--out", str(OUT_OPEN / f"posctl_{m}.jsonl"), "--job", f"T5.2-PC-{m}",
             "--max-usd", str(posctl_cap_usd()), "--sec-per-request", str(SEC_PER_REQUEST[m])] for m in MODELS]


def claude_commands() -> list[list[str]]:
    py = sys.executable
    return [[py, "-m", "vnsoc.run.claude_arm", "--model-key", m, "--requests", str(CLAUDE_REQUESTS),
             "--out", str(OUT_CLAUDE / f"main_{m}.jsonl")] for m in CLAUDE]


def _launch(cmds: list[list[str]], names: list[str], sequential: bool,
            then: list[list[str]] | None = None) -> None:
    """`then[i]` (optional) runs after cmds[i] succeeds, in the same background shell (main job, then its PC job)."""
    LOGS.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, MODAL_PROFILE=modal_profile(), PYTHONUTF8="1", PYTHONPATH=str(ROOT / "src"))
    env.pop("VNSOC_MODAL_GPU", None)              # main runs: the registered GPU from configs only
    if then:
        for c, t, n in zip(cmds, then, names):
            log = LOGS / f"{n}.log"
            script = subprocess.list2cmdline(c) + " && " + subprocess.list2cmdline(t)
            subprocess.Popen(script, shell=True, cwd=ROOT, env=env, stdout=log.open("a"), stderr=subprocess.STDOUT)
            print(f"đã chạy nền {n} (+ PC sau đó): {log}")
        return
    if sequential:                                # Claude: Haiku first, then Sonnet, in one background shell
        script = " && ".join(subprocess.list2cmdline(c) for c in cmds)
        log = LOGS / f"{names[0]}_then_{names[-1]}.log"
        subprocess.Popen(script, shell=True, cwd=ROOT, env=env, stdout=log.open("a"), stderr=subprocess.STDOUT)
        print(f"đã chạy nền: {log}")
        return
    for c, n in zip(cmds, names):
        log = LOGS / f"{n}.log"
        subprocess.Popen(c, cwd=ROOT, env=env, stdout=log.open("a"), stderr=subprocess.STDOUT)
        print(f"đã chạy nền {n}: {log}")


def monitor() -> dict:
    """Projected cost per model = spent (ledger, this job) + requests left x measured seconds of each cell x rate."""
    sys.path.insert(0, str(ROOT / "scripts"))
    from vnsoc.run.plan import load_requests

    rate = 1.10 / 3600 * 1.35
    plan_by_model: dict[str, Counter] = {m: Counter() for m in MODELS}
    for r in load_requests(str(REQUESTS)):
        k = int(r["request_id"].rsplit("|", 1)[1])
        plan_by_model[r["model_key"]][(r["num_ctx"], k > 0)] += 1
    spent: dict[str, float] = {m: 0.0 for m in MODELS}
    p = ROOT / "state" / "modal_ledger.csv"
    if p.exists():
        with p.open(encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row["job"].startswith("T5.2-") and row["job"][5:] in spent:
                    spent[row["job"][5:]] += float(row["est_usd"] or 0)
    out = {}
    for m in MODELS:
        f = OUT_OPEN / f"{m}.jsonl"
        done: Counter = Counter()
        secs: dict = {}
        if f.exists():
            for ln in f.read_text(encoding="utf-8").splitlines():
                try:
                    r = json.loads(ln)
                except json.JSONDecodeError:
                    continue
                if r.get("error") or r.get("seconds") is None:
                    continue
                key = (int((r.get("options") or {}).get("num_ctx") or 0), int(r["request_id"].rsplit("|", 1)[1]) > 0)
                done[key] += 1
                if r["seconds"] < 30:
                    secs.setdefault(key, []).append(float(r["seconds"]))
        left = {k: n - done.get(k, 0) for k, n in plan_by_model[m].items()}
        proj = spent[m]
        prior = prior_seconds(m)
        for k, n in left.items():
            xs = secs.get(k)
            sec = (sum(xs) / len(xs)) if xs else prior.get(k, SEC_PER_REQUEST[m])
            proj += max(n, 0) * sec * rate
        n_samp = sum(n for (ctx, s), n in plan_by_model[m].items() if s)
        d_samp = sum(n for (ctx, s), n in done.items() if s)
        out[m] = {"spent_usd": round(spent[m], 2), "projected_usd": round(proj, 2), "cap_usd": JOB_CAP_USD[m],
                  "samples_done_share": round(d_samp / n_samp, 3) if n_samp else 0.0,
                  "trigger_active": d_samp / n_samp >= TRIGGER_SAMPLE_SHARE if n_samp else False,
                  "over_cap": proj > JOB_CAP_USD[m]}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("check", "modal", "claude", "monitor"))
    ap.add_argument("--go", action="store_true", help="khởi chạy thật (mặc định chỉ in)")
    a = ap.parse_args(argv)
    if a.cmd == "monitor":
        print(json.dumps(monitor(), ensure_ascii=False, indent=1))
        return 0
    if a.cmd == "claude" and CLAUDE_WITHDRAWN:
        print("Nhánh Claude đã rút (Addendum 4 §6): không gửi yêu cầu nào.")
        return 2
    probs = checks(modal=a.cmd != "claude")
    if a.cmd == "check" or probs:
        print("KIỂM TRA:", "đủ điều kiện" if not probs else "CHƯA đủ điều kiện")
        for x in probs:
            print("  -", x)
        if a.cmd == "check":
            for c in modal_commands() + posctl_commands() + ([] if CLAUDE_WITHDRAWN else claude_commands()):
                print("  $", subprocess.list2cmdline(c))
        return 0 if not probs else 2
    cmds = modal_commands() if a.cmd == "modal" else claude_commands()
    names = list(MODELS) if a.cmd == "modal" else list(CLAUDE)
    then = posctl_commands() if a.cmd == "modal" else None
    if not a.go:
        for i, c in enumerate(cmds):
            print("  $", subprocess.list2cmdline(c))
            if then:
                print("    rồi $", subprocess.list2cmdline(then[i]))
        print("(chạy khô — thêm --go để khởi chạy)")
        return 0
    _launch(cmds, names, sequential=a.cmd == "claude", then=then)
    return 0


if __name__ == "__main__":
    sys.exit(main())
