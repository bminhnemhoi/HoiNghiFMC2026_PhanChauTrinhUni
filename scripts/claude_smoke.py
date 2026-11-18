"""T5.6C priced smoke test of the Claude arm (before the main batch): N requests per model drawn with a fixed seed from
the questions of the 120 grader-validation atoms (excluded from every analysis, D58), stratified over the cells
A0/A1/A2/A3 short and A1 MCQ, VI and EN. Writes a request file with stage "smoke" (not gated) and the batch entries.

  $PY scripts/claude_smoke.py --n 25          # -> data/runs/claude/smoke/{requests,prompts}.jsonl + batches/*.jsonl
  $PY -m vnsoc.run.api_batch submit --model-key claude_haiku_5_5 --batch data/runs/claude/smoke/batches/claude_haiku_5_5.jsonl --task T5.6C
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc.run.api_batch import anthropic_build  # noqa: E402
from vnsoc.run.prompts import parse_request_id  # noqa: E402

MODELS = ("claude_sonnet_5_5", "claude_haiku_5_5")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=25)
    ap.add_argument("--seed", type=int, default=20261118)
    a = ap.parse_args(argv)
    src = ROOT / "data" / "runs" / "claude" / "requests"
    gv = set()
    for f in sorted((ROOT / "data" / "interim").glob("grader_validation_atoms*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        d = d.get("strata", d)
        gv |= {i for v in (d.values() if isinstance(d, dict) else [d]) for i in v}
    reqs = [json.loads(x) for x in (src / "requests.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    by_q: dict[str, dict[str, dict]] = {}
    for r in reqs:
        qid, cond, mk, _ = parse_request_id(r["request_id"])
        if qid.split("|")[0] in gv:
            by_q.setdefault(f"{qid}|{cond}", {})[mk] = r
    keys = sorted(k for k, d in by_q.items() if all(m in d for m in MODELS))
    cells: dict[str, list[str]] = {}
    for k in keys:
        qid_cond = k.split("|")
        cells.setdefault(f"{qid_cond[-1]}|{qid_cond[1]}|{qid_cond[2]}", []).append(k)
    rng, pick = random.Random(a.seed), []
    order = sorted(cells)
    while len(pick) < a.n and any(cells[c] for c in order):          # round-robin over cells: A0..A3 x fmt x lang
        for c in order:
            if cells[c] and len(pick) < a.n:
                pick.append(cells[c].pop(rng.randrange(len(cells[c]))))
    out = ROOT / "data" / "runs" / "claude" / "smoke"
    out.mkdir(parents=True, exist_ok=True)
    sel = [dict(by_q[k][m], stage="smoke") for m in MODELS for k in pick]
    hashes = {r["prompt_hash"] for r in sel}
    prompts = [x for x in (src / "prompts.jsonl").read_text(encoding="utf-8").splitlines()
               if x.strip() and json.loads(x)["prompt_hash"] in hashes]
    (out / "prompts.jsonl").write_text("\n".join(prompts) + "\n", encoding="utf-8")
    (out / "requests.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in sel), encoding="utf-8")
    for m in MODELS:
        print(json.dumps(anthropic_build(str(out / "requests.jsonl"), m, str(out / "batches" / f"{m}.jsonl")),
                         ensure_ascii=False))
    print(f"{len(pick)} câu × {len(MODELS)} mô hình; ô: {sorted({k.split('|')[-1] + '|' + k.split('|')[1] + '|' + k.split('|')[2] for k in pick})}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
