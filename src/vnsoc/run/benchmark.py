"""Laptop throughput of the main-study models by prompt type (input to the run-hour forecast and DR6; prereg §2.5:
"the laptop-hour forecast and any DR6 cuts are registered in the freeze addendum before any main run").

Prompts: N pilot short questions per language, rendered with the registered templates (configs/conditions.yaml):
A1 (question only), A2 (the top-5 chunks of vnsoc.run.rag for the question) and A3 (one ~380-token passage: the top
chunk). Decoding exactly as the runner (vnsoc.run.ollama_local): greedy, seed 0, num_predict 128 (384 for a separate
MCQ-length probe), num_ctx 4096, thinking off. ONLY timing and token counts are kept — answer texts are neither stored
nor read (outputs must not be looked at before the grader and the question set are frozen).

  $PY -m vnsoc.run.benchmark --n 6        # -> review/runs/throughput_<date>.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import statistics
import sys
import time

import yaml

from vnsoc.paths import paths

MODELS = {"qwen3_8b": "qwen3:8b", "llama31_8b": "llama3.1:8b", "sailor2_8b": "sailor2:8b",
          "vistral_7b": "vistral-7b-chat-vnsoc"}   # D33: documented chat template


def prompts(n: int, lang: str = "vi") -> dict[str, list[str]]:
    from vnsoc.run.rag import Index

    P = paths()
    cfg = yaml.safe_load((P.configs / "conditions.yaml").read_text(encoding="utf-8"))["prompts"][lang]
    qs = [json.loads(x) for x in (P.root / "data" / "interim" / "pilot_questions.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    qs = [q for q in qs if q["format"] == "short" and q["language"] == lang][:n]
    idx = Index.load()
    out = {"A1": [], "A2": [], "A3": []}
    for q in qs:
        out["A1"].append(cfg["A1"].format(question=q["text"], answer_line=cfg["answer_line"]))
        hits = idx.search(q["text"], 5)
        passages = "\n".join(f"[P{i}] ({h['doc']}, tr.{h['page_first']}) {h['text']}" for i, h in enumerate(hits, 1))
        out["A2"].append(cfg["A2"].format(passages=passages, question=q["text"], answer_line=cfg["answer_line"]))
        out["A3"].append(cfg["A3"].format(doc=hits[0]["doc"], section="—", passage=hits[0]["text"], question=q["text"],
                                          answer_line=cfg["answer_line"]))
    return out


def call(tag: str, prompt: str, num_predict: int) -> dict:
    from vnsoc.run.ollama_local import _post

    body = {"model": tag, "messages": [{"role": "user", "content": prompt}], "stream": False, "think": False,
            "options": {"temperature": 0.0, "num_predict": num_predict, "seed": 0, "num_ctx": 4096, "top_p": 1.0}}
    t0 = time.time()
    try:
        res = _post("/api/chat", body)
    except Exception as e:  # noqa: BLE001
        return {"seconds": round(time.time() - t0, 2), "error": f"{type(e).__name__}: {str(e)[:200]}"}
    if "think" in str(res.get("error", "")).lower():
        body.pop("think")
        res = _post("/api/chat", body)
    return {"seconds": round(time.time() - t0, 2), "tokens_in": res.get("prompt_eval_count"),
            "tokens_out": res.get("eval_count"), "done_reason": res.get("done_reason")}     # content deliberately dropped


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m vnsoc.run.benchmark")
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--models", default=",".join(MODELS))
    args = ap.parse_args(argv)
    ps = prompts(args.n)
    result = {"date": dt.date.today().isoformat(), "n_prompts": args.n, "num_ctx": 4096, "models": {}}
    for key in args.models.split(","):
        tag = MODELS[key]
        call(tag, ps["A1"][0], 8)                                   # load the model before timing
        res = {}
        for cond, items in ps.items():
            runs = [call(tag, p, 128) for p in items]
            ok = [r for r in runs if "error" not in r]
            res[cond] = {"n": len(ok), "errors": len(runs) - len(ok),
                         "sec_mean": round(statistics.mean(r["seconds"] for r in ok), 2) if ok else None,
                         "sec_max": max((r["seconds"] for r in ok), default=None),
                         "tokens_in_mean": round(statistics.mean(r["tokens_in"] or 0 for r in ok)) if ok else None,
                         "tokens_out_mean": round(statistics.mean(r["tokens_out"] or 0 for r in ok)) if ok else None,
                         "hit_length_limit": sum(1 for r in ok if r.get("done_reason") == "length")}
        mcq = [call(tag, p, 384) for p in ps["A1"][:2]]
        res["A1_max384"] = {"sec_mean": round(statistics.mean(r["seconds"] for r in mcq if "error" not in r), 2)}
        result["models"][key] = res
        print(key, {c: v.get("sec_mean") for c, v in res.items()}, flush=True)
    out = paths().root / "review" / "runs" / f"throughput_{result['date']}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"-> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
