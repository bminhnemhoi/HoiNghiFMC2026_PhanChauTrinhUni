"""Driver of the 8-bit quantization check T5.4 (vnsoc.analysis.quant_check; configs/quant_check.yaml). Exploratory.

  build                      -> data/runs/quant/requests.jsonl (300 requests with their registered prompts)
  run --arm q8|q4 [--pull]   laptop Ollama server; stops unless version, manifest and weights equal the pins; resumes
  grade [--extracted F ...]  -> results/quant_check/summary.json when no answer waits for extraction, else the worklist
                             data/processed/quant_check/needs_llm_worklist.jsonl (opaque ids, neither arm nor condition)
  grade ... --put            also writes the keys quant.*
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "extension"))

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import quant_check as qc  # noqa: E402
from vnsoc.run import engine  # noqa: E402

CFG = yaml.safe_load((ROOT / "configs" / "quant_check.yaml").read_text(encoding="utf-8"))
MAIN = ROOT / "data" / "runs" / "main" / "requests"
RAW = ROOT / "data" / "runs" / "quant"
WORK = ROOT / "data" / "processed" / "quant_check"
OUT = ROOT / "results" / "quant_check"
FRAME = ROOT / "data" / "processed" / "analysis_main_dr9" / "frame.parquet"
NOTE = "KHÁM PHÁ (kiểm lượng tử 8 bit T5.4; qwen3_8b, 300 câu A1 và A3); "


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def build() -> dict:
    from vnsoc.analysis.build_frame import load_frozen

    engine.verify_registered("runs", ROOT, only=[(MAIN / f"{n}.jsonl").relative_to(ROOT).as_posix()
                                                 for n in ("requests", "prompts", "index")])
    ids = qc.sample(_jsonl(MAIN / "index.jsonl"), load_frozen().gv, model_key=CFG["model_key"], conditions=CFG["conditions"],
                    per_condition=CFG["per_condition"], seed=CFG["seed"])
    prompts = {p["prompt_hash"]: p["messages"] for p in _jsonl(MAIN / "prompts.jsonl")}
    reqs = {r["request_id"]: r for r in _jsonl(MAIN / "requests.jsonl")}
    RAW.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(reqs[i] | {"stage": "quant", "messages": prompts[reqs[i]["prompt_hash"]]},
                              ensure_ascii=False) + "\n" for i in ids)
    (RAW / "requests.jsonl").write_bytes(text.encode("utf-8"))
    return {"n": len(ids), "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()}


def run(arm: str, url: str, pull: bool) -> dict:
    from resend_incomplete import Strict, cut_off
    from run_extension import Server

    a, srv = CFG["arms"][arm], Strict(Server(url))                  # a reply cut off by the server counts as an error (D104)
    if pull:
        srv.pull(a["tag"])
    info = srv.info(a["tag"]) | {"version": srv.version()}
    want = {"version": CFG["ollama_version"], "manifest": a["manifest"], "weights": a["weights"]}
    if any(info[k] != v for k, v in want.items()):
        raise SystemExit(f"STOP: {arm}: {info} khác giá trị đã ghim {want}")
    out = RAW / f"{arm}.jsonl"
    engine.repair_tail(out)
    reqs = _jsonl(RAW / "requests.jsonl")
    def rows() -> list[dict]:
        return [r for r in engine.read_rows(out)[0] if not cut_off(r)]

    todo, _ = engine.pending(reqs, rows())
    t0 = time.time()
    with out.open("a", encoding="utf-8", newline="\n") as f:
        for i, r in enumerate(todo, 1):
            b = engine.chat_body(r, a["tag"], 4096, False)           # the main study's body; qwen3_8b: think off
            try:
                res = srv.chat(b)
            except Exception as e:  # noqa: BLE001
                res = {"error": f"{type(e).__name__}: {str(e)[:300]}"}
            err = res.get("error")
            f.write(json.dumps({"request_id": r["request_id"], "error": err, "options": b["options"],
                                "outputs": [None if err else (res.get("message") or {}).get("content", "")],
                                "tokens_in": res.get("prompt_eval_count"), "tokens_out": [res.get("eval_count")],
                                "done_reason": [res.get("done_reason")],
                                "engine": f"ollama {info['version']} {a['tag']} {a['manifest'][:12]} laptop"},
                               ensure_ascii=False) + "\n")
            f.flush()
            if i % 25 == 0:
                print(f"[{arm}] {i}/{len(todo)} · {(time.time() - t0) / i:.2f} s/câu", flush=True)
    left, st = engine.pending(reqs, rows())
    stats = {"arm": arm, "done": st["done"], "left": len(left), "seconds": round(time.time() - t0, 1),
             "vram_share": srv.share(a["tag"]), **info}
    (RAW / f"{arm}.stats.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")
    return {k: stats[k] for k in ("arm", "done", "left", "seconds", "vram_share")}


def _opaque(arm: str, run_id: str) -> str:
    return "Q" + hashlib.sha256(f"quant|{arm}|{run_id}".encode()).hexdigest()[:16]


def grade(files: list[str], put: bool) -> None:
    import os

    import pandas as pd

    from resend_incomplete import cut_off
    from vnsoc.analysis import build_frame as bf
    from vnsoc.grade import THINK
    from vnsoc.run.collect import records

    os.environ["VNSOC_GRADER"] = "dr9"
    fz = bf.load_frozen()
    reqs = {r["request_id"] for r in _jsonl(RAW / "requests.jsonl")}
    index = {r["request_id"]: r for r in _jsonl(MAIN / "index.jsonl") if r["request_id"] in reqs}
    got = {r["run_id"]: r.get("extracted") or "" for p in files for r in _jsonl(Path(p))}
    frames, todo = {}, []
    for arm, a in CFG["arms"].items():
        raw = [r for r in engine.read_rows(RAW / f"{arm}.jsonl")[0] if not cut_off(r)]
        recs = records(index, raw, f"{a['tag']}@{a['manifest'][:12]}", "ollama",
                       dt.date.fromtimestamp((RAW / f"{arm}.jsonl").stat().st_mtime).isoformat())
        if len(recs) != len(reqs) or any(r["error"] for r in recs):
            raise SystemExit(f"{arm}: chưa đủ {len(reqs)} câu")
        ext = {r["run_id"]: got[_opaque(arm, r["run_id"])] for r in recs if _opaque(arm, r["run_id"]) in got}
        f = bf.build_frame(recs, fz, extracted=ext, validate=False, cited_fn=lambda rec, atom: None).frame
        todo += [{"run_id": _opaque(arm, r.run_id), "question": fz.questions[r.question_id]["text"],
                  "output": THINK.sub(" ", r.raw_output or "").strip()}
                 for r in f[f["needs_llm_pending"].fillna(False).astype(bool)].itertuples()]
        frames[arm] = f
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "needs_llm_worklist.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in sorted(
        todo, key=lambda x: x["run_id"])), encoding="utf-8")
    if todo:
        raise SystemExit(f"còn {len(todo)} câu chờ tách đáp án: {WORK / 'needs_llm_worklist.jsonl'}")
    main = pd.read_parquet(FRAME)
    frames["registered"] = main[main["run_id"].isin(frames["q4"]["run_id"])]
    if len(frames["registered"]) != len(reqs):
        raise SystemExit("thiếu câu trả lời đã đăng ký")
    for k, f in frames.items():
        frames[k] = f.assign(label=pd.to_numeric(f["label"], errors="coerce"),
                             conflict=f["conflict_status"].eq("conflict"))
    R = qc.results(frames)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(R, indent=1, default=float), encoding="utf-8")
    from vnsoc.analysis.results_main import Keys

    K = Keys()
    for name, r in R.items():
        n = NOTE + name + ": "
        K.count(f"quant.{name}.n", r["n"], n + "số câu có nhãn ở cả hai")
        K.count(f"quant.{name}.n_conflict", r["n_conflict"], n + "trong đó trên mẩu xung đột")
        K.count(f"quant.{name}.n_differ", r["n"] - r["n_same"], n + "số câu khác nhãn")
        K.pct(f"quant.{name}.agree", r["agree"]["estimate"], n + "tỉ lệ cùng nhãn")
        K.ci(f"quant.{name}.agree_ci", r["agree"]["lo"], r["agree"]["hi"], n + "tỉ lệ cùng nhãn, BCa 95%", nd=1, pct=True)
        K.rate(f"quant.{name}.pi_f_a", r["pi_f_a"], n + "π_f của vế thứ nhất")
        K.rate(f"quant.{name}.pi_f_b", r["pi_f_b"], n + "π_f của vế thứ hai")
        K.rate(f"quant.{name}.diff", r["diff"]["estimate"], n + "hiệu π_f")
        K.ci(f"quant.{name}.diff_ci", r["diff"]["lo"], r["diff"]["hi"], n + "hiệu π_f, BCa 95%")
    for k, (v, disp, note) in K.rows.items():
        print(f"  {k} = {disp}")
        if put:
            numbers.put(k, v, disp, note=note)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="quant_check")
    ap.add_argument("cmd", choices=("build", "run", "grade"))
    ap.add_argument("--arm", choices=tuple(CFG["arms"]))
    ap.add_argument("--url", default="http://127.0.0.1:11435")
    ap.add_argument("--pull", action="store_true")
    ap.add_argument("--extracted", nargs="*", default=[])
    ap.add_argument("--put", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        print(json.dumps(build()))
    elif a.cmd == "run":
        if not a.arm:
            ap.error("run cần --arm")
        print(json.dumps(run(a.arm, a.url, a.pull)))
    else:
        grade(a.extracted, a.put)
    return 0


if __name__ == "__main__":
    sys.exit(main())
