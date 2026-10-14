"""T5.0 under the solo laptop design (DECISIONS 2026-09-26T20:40): check that every core local model of
configs/models.yaml `local_main` loads on the project's Ollama server and answers 10 general questions (vnsoc.run.smoke
QUESTIONS — NOT study items, so no contamination of pilot or main data). The Kaggle 4-bit preparation of the original
plan (T0.4/HG5.0, both waived) is replaced by the GGUF builds already pulled (DECISIONS 2026-09-27T18:10, D33).

Writes results/smoke/model_load.json: per model the Ollama digest, quantization, parameter size, load time, requests
answered, empty / truncated answers, answers carrying the required 'ĐÁP ÁN:' line, output tokens per second.

  $PY -m vnsoc.run.model_load                 # all core models of local_main
  $PY -m vnsoc.run.model_load --models qwen3_8b --n 3
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time

from vnsoc.paths import paths
from vnsoc.run.smoke import ANSWER_LINE, QUESTIONS

ANSWER_RE = re.compile(r"ĐÁP ÁN\s*:\s*(.+)", re.I)


def core_models(cfg: dict) -> list[dict]:
    return [m for m in cfg.get("local_main") or [] if m.get("role") == "core"]


def same_tag(a: str, b: str) -> bool:
    """Ollama lists a tag without an explicit version as '<name>:latest'."""
    norm = lambda t: t if ":" in t else t + ":latest"  # noqa: E731
    return norm(a) == norm(b)


def summarize(key: str, info: dict, calls: list[dict]) -> dict:
    """One model's row from its /api/tags entry and the raw /api/chat results (or {'error': …})."""
    ok = [c for c in calls if not c.get("error")]
    texts = [(c.get("message") or {}).get("content") or "" for c in ok]
    answers = [m.group(1).strip()[:60] if (m := ANSWER_RE.search(t)) else None for t in texts]
    tok = sum(c.get("eval_count") or 0 for c in ok)
    gen_s = sum((c.get("eval_duration") or 0) for c in ok) / 1e9
    return {"model_key": key, **info, "requests": len(calls), "requests_ok": len(ok),
            "errors": [c["error"] for c in calls if c.get("error")][:3],
            "empty": sum(1 for t in texts if not t.strip()),
            "truncated": sum(1 for c in ok if c.get("done_reason") == "length"),
            "answer_line": sum(a is not None for a in answers), "answers": answers,
            "tokens_out": tok, "tokens_out_per_s": round(tok / gen_s, 1) if gen_s else None,
            "load_s": round((ok[0].get("load_duration") or 0) / 1e9, 2) if ok else None,
            "loaded": bool(ok) and len(ok) == len(calls) and all(t.strip() for t in texts)}


def check_model(m: dict, n: int, post=None, tags=None) -> dict:
    from vnsoc.run import ollama_local as ol

    post = post or ol._post
    tag = m["ollama_tag"]
    if tags is None:
        import requests

        tags = requests.get(ol.URL + "/api/tags", timeout=30).json().get("models", [])
    t = next((x for x in tags if same_tag(x.get("name") or x.get("model") or "", tag)), None)
    if t is None:
        return {"model_key": m["key"], "tag": tag, "loaded": False, "errors": [f"Ollama chưa có {tag}"]}
    d = t.get("details") or {}
    info = {"tag": tag, "digest": t.get("digest"), "quantization": d.get("quantization_level"),
            "parameter_size": d.get("parameter_size"), "format": d.get("format"),
            "config_quantization": m.get("quantization")}
    calls = []
    for q in QUESTIONS[:n]:
        body = {"model": tag, "messages": [{"role": "user", "content": f"{q}\n{ANSWER_LINE}"}], "stream": False,
                "options": {"temperature": 0.0, "num_predict": 128, "seed": 0, "num_ctx": 4096, "top_p": 1.0}}
        if m.get("think") is False:
            body["think"] = False
        try:
            calls.append(post("/api/chat", body))
        except Exception as e:  # noqa: BLE001 — recorded, the model then fails the check
            calls.append({"error": f"{type(e).__name__}: {str(e)[:200]}"})
    return summarize(m["key"], info, calls)


def main(argv=None) -> int:
    import yaml

    ap = argparse.ArgumentParser(prog="python -m vnsoc.run.model_load")
    ap.add_argument("--models", default="", help="comma-separated keys (default: every core model of local_main)")
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--out", default="results/smoke/model_load.json")
    a = ap.parse_args(argv)
    P = paths()
    cfg = yaml.safe_load((P.root / "configs" / "models.yaml").read_text(encoding="utf-8"))
    models = [m for m in core_models(cfg) if not a.models or m["key"] in a.models.split(",")]
    from vnsoc.run import ollama_local as ol
    import requests

    t0 = time.time()
    rows = [check_model(m, a.n) for m in models]
    rep = {"task": "T5.0", "backend": "ollama", "server": ol.URL,
           "ollama": requests.get(ol.URL + "/api/version", timeout=30).json().get("version"),
           "questions": "vnsoc.run.smoke.QUESTIONS[:%d] (câu tổng quát, không phải câu nghiên cứu)" % a.n,
           "decoding": {"temperature": 0.0, "num_predict": 128, "seed": 0, "num_ctx": 4096},
           "date": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "seconds": round(time.time() - t0, 1),
           "all_loaded": all(r.get("loaded") for r in rows), "models": rows}
    out = P.root / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for r in rows:
        print(f"{r['model_key']}: nạp {'OK' if r.get('loaded') else 'HỎNG'} · {r.get('requests_ok')}/{r.get('requests')} "
              f"· ĐÁP ÁN {r.get('answer_line')} · cắt {r.get('truncated')} · {r.get('tokens_out_per_s')} tok/s "
              f"· {r.get('quantization')} {str(r.get('digest'))[:12]}")
    return 0 if rep["all_loaded"] else 1


if __name__ == "__main__":
    sys.exit(main())
