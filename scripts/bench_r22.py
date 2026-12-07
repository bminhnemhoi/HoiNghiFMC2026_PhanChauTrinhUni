"""R2.2 (review/M2 rev-feasibility#1, #2, #7): laptop throughput of the three registered models at num_ctx 8192 through
the real main-run runner (vnsoc.run.ollama_local with engine pin checks), n questions per cell, on questions of the 120
grader-validation atoms only (excluded from every analysis, D58), drawn with a fixed seed; the same questions for every
model. Cells: A1 (greedy), A2 (greedy), A2 signal sample k = 1 (T 0.7, top_p 0.95), A3 (greedy), MCQ at A1.
Only timings and token counts enter the throughput file; answer texts stay in the raw files under data/runs/bench_*.

  $PY scripts/bench_r22.py --n 30 --seed 20261118            # -> review/runs/throughput_<date>.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc.run import ollama_local  # noqa: E402
from vnsoc.run.plan import load_requests  # noqa: E402
from vnsoc.run.prompts import parse_request_id  # noqa: E402

CELLS = ("A1|short|0", "A2|short|0", "A2|short|1", "A3|short|0", "A1|mcq|0")



def modal_profile() -> str:
    """Modal profile of the project (configs/budget.yaml modal.profile)."""
    import yaml
    return yaml.safe_load((ROOT / "configs" / "budget.yaml").read_text(encoding="utf-8"))["modal"]["profile"]

def _gv_atoms() -> set[str]:
    out = set()
    for f in sorted((ROOT / "data" / "interim").glob("grader_validation_atoms*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        d = d.get("strata", d)
        out |= {i for v in (d.values() if isinstance(d, dict) else [d]) for i in v}
    return out


def select(reqs: list[dict], models: list[str], n: int, seed: int, gv: set[str]) -> list[dict]:
    by_cell: dict[str, dict[str, dict[str, dict]]] = {}
    for r in reqs:
        qid, cond, mk, k = parse_request_id(r["request_id"])
        atom, fmt = qid.split("|")[0], qid.split("|")[1]
        cell = f"{cond}|{fmt}|{k}"
        if atom in gv and cell in CELLS and mk in models:
            by_cell.setdefault(cell, {}).setdefault(qid, {})[mk] = r
    rng, out = random.Random(seed), []
    for cell in CELLS:
        qids = sorted(q for q, d in by_cell.get(cell, {}).items() if all(m in d for m in models))
        for q in rng.sample(qids, min(n, len(qids))):
            for m in models:
                out.append(dict(by_cell[cell][q][m], stage="bench", bench_cell=cell))
    return out


def summarise(rows: list[dict], cell_of: dict[str, str]) -> dict:
    res: dict[str, dict] = {}
    for cell in CELLS:
        xs = [r for r in rows if cell_of.get(r["request_id"]) == cell]
        if not xs:
            continue
        secs = sorted(r["seconds"] for r in xs if r.get("seconds") is not None and not r.get("error"))
        p90 = secs[min(len(secs) - 1, math.ceil(0.9 * len(secs)) - 1)] if secs else None
        res[cell] = {"n": len(xs), "errors": sum(1 for r in xs if r.get("error")),
                     "sec_mean": round(sum(secs) / len(secs), 3) if secs else None,
                     "sec_p50": secs[len(secs) // 2] if secs else None, "sec_p90": p90,
                     "sec_max": secs[-1] if secs else None,
                     "tokens_in_mean": round(sum(r.get("tokens_in") or 0 for r in xs) / len(xs), 1),
                     "tokens_out_mean": round(sum((r.get("tokens_out") or [0])[0] or 0 for r in xs) / len(xs), 1),
                     "hit_length_limit": sum(1 for r in xs if (r.get("done_reason") or [None])[0] == "length")}
    return res


def run_modal(a, sel: list[dict], day: str) -> int:
    """Same questions and cells on a Modal L4 through the registered Modal runner (one container per model, chunks
    written as they finish, ledger + cap). Writes review/runs/throughput_modal_<day>.json."""
    import os
    import subprocess

    work = ROOT / "data" / "runs" / f"bench_modal_{day}"
    (work / "raw").mkdir(parents=True, exist_ok=True)
    reqf = work / "requests.jsonl"
    reqf.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in sel), encoding="utf-8")
    cell_of = {r["request_id"]: r["bench_cell"] for r in sel}
    modal_exe = str(ROOT / ".venv" / "Scripts" / "modal.exe")
    env = dict(os.environ, MODAL_PROFILE=modal_profile(), PYTHONUTF8="1", PYTHONPATH=str(ROOT / "src"))
    result = {"date": day, "n_per_cell": a.n, "seed": a.seed, "hardware": "modal-L4",
              "source": "grader-validation atoms", "runner": "scripts/modal_ollama.py", "models": {}, "wall_s": {}}
    for m in a.models:
        raw = work / "raw" / f"{m}.jsonl"
        cmd = [modal_exe, "run", str(ROOT / "scripts" / "modal_ollama.py"), "--requests", str(reqf), "--model-key", m,
               "--out", str(raw), "--job", "R2.2-modal", "--sec-per-request", "3"]
        if m in a.accept_manifest:
            cmd.append("--accept-manifest")
        t0 = time.time()
        p = subprocess.run(cmd, env=env, cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        print(f"== {m} exit {p.returncode}\n{p.stdout[-2500:]}\n{p.stderr[-1500:]}", flush=True)
        if not raw.exists():
            continue
        rows = [json.loads(x) for x in raw.read_text(encoding="utf-8").splitlines() if x.strip()]
        result["models"][m] = summarise(rows, cell_of)
        result["wall_s"][m] = round(time.time() - t0, 1)
        st = Path(str(raw) + ".stats.json")
        if st.exists():
            result.setdefault("engine", {})[m] = json.loads(st.read_text(encoding="utf-8"))
    out = ROOT / "review" / "runs" / f"throughput_modal_{day}.json"
    if out.exists():                              # merge with models measured in an earlier call the same day
        old = json.loads(out.read_text(encoding="utf-8"))
        for key in ("models", "wall_s", "engine"):
            merged = dict(old.get(key) or {})
            merged.update(result.get(key) or {})
            result[key] = merged
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"-> {out}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--seed", type=int, default=20261118)
    ap.add_argument("--models", nargs="+", default=["qwen3_8b", "sailor2_8b", "vistral_7b"])
    ap.add_argument("--requests", default=str(ROOT / "data" / "runs" / "main" / "requests" / "requests.jsonl"))
    ap.add_argument("--modal", action="store_true", help="đo trên Modal L4 qua scripts/modal_ollama.py (profile vnsoc)")
    ap.add_argument("--accept-manifest", nargs="*", default=[], help="mô hình được chấp nhận manifest khác laptop")
    a = ap.parse_args(argv)
    day = dt.date.today().isoformat()
    sel = select(load_requests(a.requests), a.models, a.n, a.seed, _gv_atoms())
    if a.modal:
        return run_modal(a, sel, day)
    work = ROOT / "data" / "runs" / f"bench_{day}"
    (work / "raw").mkdir(parents=True, exist_ok=True)
    reqf = work / "requests.jsonl"
    reqf.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in sel), encoding="utf-8")
    cell_of = {r["request_id"]: r["bench_cell"] for r in sel}
    result = {"date": day, "n_per_cell": a.n, "seed": a.seed, "num_ctx": 8192, "source": "grader-validation atoms",
              "runner": "vnsoc.run.ollama_local (pin check on)", "models": {}, "wall_s": {}}
    for m in a.models:
        t0 = time.time()
        st = ollama_local.run(str(reqf), m, str(work / "raw" / f"{m}.jsonl"))
        rows = [json.loads(x) for x in (work / "raw" / f"{m}.jsonl").read_text(encoding="utf-8").splitlines() if x]
        result["models"][m] = summarise(rows, cell_of)
        result["wall_s"][m] = round(time.time() - t0, 1)
        result.setdefault("engine", {})[m] = {k: st.get(k) for k in ("ollama", "digest", "weights", "quantization")}
        print(m, json.dumps(result["models"][m], ensure_ascii=False), flush=True)
        try:                          # unload before the next model (the laptop has 16 GB RAM / 6 GB VRAM)
            import requests

            requests.post(ollama_local.URL + "/api/generate", json={"model": st["tag"], "keep_alive": 0}, timeout=60)
        except Exception:  # noqa: BLE001
            pass
    out = ROOT / "review" / "runs" / f"throughput_{day}.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"-> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
