"""Expected cost of the exploratory Claude arm (Addendum 4 §6; integrity audit 18/11/2026 D3–D4).

Inputs: the priced smoke test at 1,024 tokens (data/runs/claude/smoke2/batches/<model>.jsonl + .map.json and
data/runs/claude/raw/smoke2_<model>.jsonl: 25 requests per model) and the registered Claude request set
(data/runs/claude/requests/requests.jsonl, 12,030 requests per model).
  characters per token  by language x condition, from the smoke test (input characters of the messages / billed
                        input tokens); cells the smoke test lacks take the language's pooled ratio
  output tokens         by condition (A0..A3 short, mcq), from the smoke test
Point estimate at the means; uncertainty: bootstrap of the smoke-test requests within each cell (4,000 replicates,
seed 20261118); 90th percentile. Also the reservation that vnsoc.run.api_batch makes for the whole batch (upper bound:
1.4 characters per token, every answer at 1,024 tokens) — larger than the cap for Sonnet, hence the chunked sending.
Writes results/claude_cost_forecast.json.   $PY scripts/analysis/claude_cost_forecast.py
"""
from __future__ import annotations

import json
import random
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc.run.api_batch import _cfg, anthropic_request, anthropic_upper_bound_usd  # noqa: E402
from vnsoc.run.plan import load_requests  # noqa: E402
from vnsoc.run.prompts import parse_request_id  # noqa: E402

MODELS = ("claude_haiku_5_5", "claude_sonnet_5_5")
SEED, N_BOOT = 20261118, 4000


def key(rid: str) -> tuple[str, str]:
    qid, cond = parse_request_id(rid)[:2]
    parts = qid.split("|")
    lang = next(p for p in parts if p in ("vi", "en"))
    return lang, (cond if parts[1] == "short" else "mcq")


def smoke(model: str):
    d = ROOT / "data" / "runs" / "claude"
    ents = [json.loads(x) for x in (d / "smoke2" / "batches" / f"{model}.jsonl").read_text(encoding="utf-8").splitlines()]
    cmap = json.loads((d / "smoke2" / "batches" / f"{model}.jsonl.map.json").read_text(encoding="utf-8"))
    rows = {}
    for x in (d / "raw" / f"smoke2_{model}.jsonl").read_text(encoding="utf-8").splitlines():
        if x.strip():
            r = json.loads(x)
            rows[r["request_id"]] = r
    ratio, tout = defaultdict(list), defaultdict(list)
    for e in ents:
        rid = cmap[e["custom_id"]]
        r = rows[rid]
        k = key(rid)
        ratio[k].append(sum(len(m["content"]) for m in e["params"]["messages"]) / r["tokens_in"])
        tout[k[1]].append(r["tokens_out"][0])
    return ratio, tout


def main() -> int:
    ratio_all: dict = defaultdict(list)
    touts = {}
    for m in MODELS:
        ratio, tout = smoke(m)
        for k, v in ratio.items():
            ratio_all[k] += v
        touts[m] = tout
    reqs = load_requests(str(ROOT / "data" / "runs" / "claude" / "requests" / "requests.jsonl"), MODELS[0])
    cnt, chars = Counter(), defaultdict(int)
    for r in reqs:
        k = key(r["request_id"])
        cnt[k] += 1
        chars[k] += sum(len(m["content"]) for m in r["messages"])
    pooled = {lg: st.fmean([x for (l2, _), v in ratio_all.items() if l2 == lg for x in v]) for lg in ("vi", "en")}
    rng = random.Random(SEED)
    out = {"requests_per_model": sum(cnt.values()), "cells": {f"{a}|{b}": n for (a, b), n in sorted(cnt.items())},
           "chars_per_token": {f"{a}|{b}": round(st.fmean(v), 3) for (a, b), v in sorted(ratio_all.items())},
           "models": {}}
    for m in MODELS:
        cfg = _cfg(m)
        disc = float(cfg.get("batch_discount", 0.5))

        def cost(boot: bool) -> float:
            tin = 0.0
            for k, ch in chars.items():
                xs = ratio_all.get(k)
                r = st.fmean(rng.choices(xs, k=len(xs)) if boot else xs) if xs else pooled[k[0]]
                tin += ch / r
            tot = 0.0
            for (_, c), n in cnt.items():
                xs = touts[m][c]
                tot += n * st.fmean(rng.choices(xs, k=len(xs)) if boot else xs)
            return (tin * cfg["price_in"] + tot * cfg["price_out"]) / 1e6 * disc

        point = cost(False)
        sims = sorted(cost(True) for _ in range(N_BOOT))
        entries = [anthropic_request("r0", cfg, r["messages"], cfg.get("max_tokens_override")) for r in reqs]
        out["models"][m] = {"usd_mean": round(point, 2), "usd_p90": round(sims[int(0.9 * N_BOOT)], 2),
                            "reservation_whole_batch_usd": round(anthropic_upper_bound_usd(entries, cfg), 2),
                            "price_in_standard": cfg["price_in"], "price_out_standard": cfg["price_out"],
                            "batch_discount": disc}
    out["total_usd_mean"] = round(sum(v["usd_mean"] for v in out["models"].values()), 2)
    out["total_usd_p90_sum"] = round(sum(v["usd_p90"] for v in out["models"].values()), 2)
    p = ROOT / "results" / "claude_cost_forecast.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["models"], ensure_ascii=False), out["total_usd_mean"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
