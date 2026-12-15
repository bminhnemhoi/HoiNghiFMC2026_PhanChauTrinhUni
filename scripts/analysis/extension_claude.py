"""MD cell for the two Claude models of the exploratory arm (Addendum 6 §5, item 6). Exploratory, no decision.

The main study already holds their A0, A1 and PC answers; the named-MoH-document cue (MD) is the missing half of the E3
contrast. The 242 MD prompts are taken unchanged from extension/inputs/requests_v1.jsonl; model, decoding and token
limit are those of the exploratory arm (provider's default decoding, up to 1,024 new tokens). Reported per model,
never pooled with each other or with the open models.

  build    data/runs/claude/md/{requests,prompts,index}.jsonl, plan.json (hashes in configs/registered_inputs.yaml)
  send     the paid batches of one model through vnsoc.run.claude_arm (hard cap of vnsoc.budget); refused until
           Addendum 6 is on OSF, like the runner of the open models
  results  grades the MD answers (refused until then as well) and writes keys ext.claude.<haiku|sonnet>.*;
           --dry-run prints them only. A0 and A1 come from the main graded frame, PC from the raw answers of the
           exploratory arm graded with the same grader (1.4.0) and the extraction files of the main study

  $PY scripts/analysis/extension_claude.py send --model claude_haiku_5_5
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import extension as ax  # noqa: E402
from vnsoc.analysis.results_main import Keys  # noqa: E402
from vnsoc.run import extension as rx  # noqa: E402
from vnsoc.run import filing  # noqa: E402

MODELS = {"claude_haiku_5_5": "haiku", "claude_sonnet_5_5": "sonnet"}
REQ = ROOT / "extension" / "inputs" / "requests_v1.jsonl"
IN = ROOT / "data" / "runs" / "claude" / "md"
RAW = ROOT / "data" / "runs" / "extension" / "claude" / "raw"
WORK = ROOT / "data" / "processed" / "analysis_extension"
MAIN = ROOT / "data" / "processed" / "analysis_main_dr9" / "frame.parquet"
PC_EXTRACTED = ROOT / "review" / "extraction_main" / "extracted_pc.jsonl"
TASK = "T5.6M"
OUT = ROOT / "results" / "extension"
NOTE = "KHÁM PHÁ (Addendum 6 §5.6, nhánh Claude); "


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def md_rows(rows: list[dict]) -> list[dict]:
    """The registered MD requests with the exploratory arm's request settings (as data/runs/claude/posctl)."""
    s = {"temperature": 0.0, "max_tokens": 128, "seed": 0}          # claude_arm nâng trần lên 1.024 theo configs/models.yaml
    return [dict(r, sampling=s) for r in rows if r["condition"] == ax.MD and r["language"] == "vi"]


def build(out: Path = IN) -> dict:
    rows = md_rows(_jsonl(REQ))
    if len(rows) != 242 or len({r["prompt_hash"] for r in rows}) != 242:
        raise SystemExit(f"cần 242 câu MD khác nhau, có {len(rows)}")
    reqs, index = [], []
    for m in MODELS:
        for rid, x in rx.index_for(rows, m).items():
            reqs.append({"request_id": rid, "model_key": m, "prompt_hash": x["prompt_hash"],
                         "sampling": rows[0]["sampling"], "num_ctx": x["num_ctx"], "stage": "main"})
            index.append(x)
    prompts = [{"prompt_hash": r["prompt_hash"], "messages": r["messages"]}
               for r in sorted(rows, key=lambda r: r["prompt_hash"])]
    out.mkdir(parents=True, exist_ok=True)
    for name, data in (("requests", reqs), ("prompts", prompts), ("index", index)):
        (out / f"{name}.jsonl").write_bytes("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in data).encode("utf-8"))
    plan = {f"{m}|{ax.MD}|vi|short": len(rows) for m in MODELS}
    (out / "plan.json").write_bytes(json.dumps(plan, indent=1).encode("utf-8"))
    return plan


def contrasts(d, model: str, n_boot: int) -> dict:
    """MoH concordance at A0, A1, MD; cued foreign value at A0, PC; the two shifts and their difference (one model)."""
    kw, one = dict(n_boot=n_boot, primary="bca"), {model: 1.0}
    c = {k: ax.cell(d, k, "vi", [model]) for k in ("A0", "A1", ax.MD, "PC")}
    c = {k: v[v["graded"]] for k, v in c.items()}
    p = ax._pull_frame(d, [model])
    return {"n_md": int(len(c[ax.MD])), "n_pairs": int(len(p)),
            "moh": {k: float(v["moh"].mean()) for k, v in c.items()},
            "cued": {k: float(v["cued"].mean()) for k, v in c.items()},
            "pull_moh": ax.balanced(p, p["pull_m"], one, **kw),
            "pull_foreign": ax.balanced(p, p["pull_f"], one, **kw),
            "asymmetry": ax.balanced(p, p["pull_f"] - p["pull_m"], one, **kw)}


def keys_from(R: dict) -> Keys:
    K = Keys()
    for m, r in R.items():
        b, n = f"ext.claude.{MODELS[m]}", NOTE + f"{m}: "
        K.count(f"{b}.n_md", r["n_md"], n + "số câu MD chấm được")
        K.pct(f"{b}.md_moh", r["moh"][ax.MD], n + "theo Bộ Y tế khi nêu đích danh văn bản (MD)")
        for k in ("pull_moh", "pull_foreign", "asymmetry"):
            K.rate(f"{b}.{k}", r[k]["estimate"], n + k)
            K.ci(f"{b}.{k}_ci", r[k]["lo"], r[k]["hi"], n + f"{k}, BCa 95%")
    return K


def send(a) -> int:
    from vnsoc.run import claude_arm
    from vnsoc.run.engine import verify_registered

    filing.require_filed(ROOT)
    verify_registered("runs", ROOT, only=[(IN / n).relative_to(ROOT).as_posix()
                                          for n in ("requests.jsonl", "prompts.jsonl", "index.jsonl", "plan.json")])
    return claude_arm.main(["--model-key", a.model, "--requests", str(IN / "requests.jsonl"),
                            "--out", str(RAW / f"md_{a.model}.jsonl"), "--task", TASK])


def pc_frame(fz):
    """PC answers of the two Claude models (Addendum 5 A5.6), graded with the grader in use."""
    from vnsoc.analysis import posctl as pcx

    spec = importlib.util.spec_from_file_location("posctl_driver", ROOT / "scripts" / "analysis" / "posctl.py")
    drv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(drv)
    recs, info = drv.collect(ROOT / "data" / "runs", list(MODELS), "claude")
    recs = [r for r in recs if r["condition"] == "PC"]
    if len(recs) != 242 * len(MODELS):
        raise SystemExit(f"cần {242 * len(MODELS)} câu PC của Claude, có {len(recs)}: {info}")
    got = {r["run_id"]: r.get("extracted") or "" for r in _jsonl(PC_EXTRACTED)}
    return pcx.grade_frame(recs, fz, got)


def results(a) -> dict:
    import pandas as pd

    from vnsoc.analysis.build_frame import load_frozen
    from vnsoc.run.engine import verify_registered

    ax.require_filed()
    verify_registered("analysis", ROOT)
    os.environ["VNSOC_GRADER"] = "dr9"
    rows = md_rows(_jsonl(REQ))
    recs = []
    for m in MODELS:
        p = RAW / f"md_{m}.jsonl"
        raw = ax.load_rows(p)
        recs += ax.records(rx.index_for(rows, m), raw, m, dt.date.fromtimestamp(p.stat().st_mtime).isoformat())
    ext = ax.extractions([ROOT / p for p in a.extracted or []], recs)
    fz = load_frozen()
    md = ax.grade(recs, fz, ext)
    todo = ax.worklist(md, fz)
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "needs_llm_worklist_claude_md.jsonl").write_text(
        "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in todo), encoding="utf-8")
    f = pd.read_parquet(MAIN)
    f = f[f["format"].eq("short") & f["sample_idx"].eq(0) & f["in_h1"] & f["language"].eq("vi")
          & f["condition"].isin(["A0", "A1"]) & f["model"].isin(list(MODELS))]
    keys = {r["atom_id"]: r["cue_source_key"] for r in _jsonl(REQ) if r["condition"] == "PC"}
    d = ax.outcomes(pd.concat([f, pc_frame(fz), md], ignore_index=True), fz, keys)
    R = {m: contrasts(d, m, a.n_boot) for m in MODELS}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / ("claude_md_dry_run.json" if a.dry_run else "claude_md.json")).write_text(
        json.dumps({"exploratory": True, "n_pending": len(todo), "per_model": R}, ensure_ascii=False, indent=1,
                   default=lambda x: x.item() if hasattr(x, "item") else str(x)), encoding="utf-8")
    for k, (v, disp, note) in keys_from(R).rows.items():
        print(f"  {k} = {disp}")
        if not a.dry_run:
            numbers.put(k, v, disp, note=note)
    print(f"{len(todo)} câu MD chờ tách đáp án bằng LLM")
    return R


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="extension_claude")
    ap.add_argument("cmd", choices=("build", "send", "results"))
    ap.add_argument("--model", choices=sorted(MODELS), help="mô hình cần gửi (send)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--extracted", nargs="*")
    ap.add_argument("--n-boot", type=int, default=rx.config()["n_boot"])
    a = ap.parse_args(argv)
    if a.cmd == "build":
        print(json.dumps(build()))
    elif a.cmd == "send":
        if not a.model:
            ap.error("send cần --model")
        return send(a)
    else:
        results(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
