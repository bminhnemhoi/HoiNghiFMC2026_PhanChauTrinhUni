"""Run quality check and model-version record (T5.8).

Reads the main-study RunRecords (data/runs/open/records/*.jsonl.gz: open models and the Claude arm) and writes
  results/tables/run_qa.csv     one row per model x condition x language x format (A2 replicas as 'short_sampled'):
                                planned, received, error rows, share without an answer line, share cut at max_tokens
  results/model_versions.json   per model: model_version / engine / backend strings seen, run dates, quantization and
                                cutoff from configs/models.yaml, GPU wall hours and USD from the Modal and API ledgers
Only counts and the answer-line flag are computed; no output text is copied. The answer-line test is the frozen
grader's own regex (vnsoc.grade.ANS_LINE), so 'no answer line' means the same thing as in grading.

  $PY -m vnsoc.run.qa                 # write both files
  $PY -m vnsoc.run.qa --dry-run       # print the table only
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path

from vnsoc.grade import ANS_LINE

COLUMNS = ["model", "condition", "language", "format", "planned", "received", "received_pct", "errors", "error_pct",
           "no_answer_line", "no_answer_line_pct", "truncated", "truncated_pct"]


def cell_key(r: dict) -> tuple[str, str, str, str]:
    fmt = "short_sampled" if r["format"] == "short" and int(r.get("sample_idx") or 0) > 0 else r["format"]
    return r["model"], r["condition"], r["language"], fmt


def qa_rows(records, plan: dict[str, int]) -> list[dict]:
    """Aggregate RunRecords into QA rows. `plan` maps 'model|condition|language|format' to the planned count; cells
    that were planned but never received appear with received = 0, and received cells absent from the plan get
    planned = None."""
    agg: dict[tuple, dict] = defaultdict(lambda: dict(received=0, errors=0, no_answer_line=0, truncated=0))
    for r in records:
        a = agg[cell_key(r)]
        a["received"] += 1
        if r.get("error"):
            a["errors"] += 1
            continue
        out = r.get("raw_output") or ""
        if r["format"] != "mcq" and not ANS_LINE.search(out):
            a["no_answer_line"] += 1
        if r.get("finish_reason") in ("length", "max_tokens"):
            a["truncated"] += 1
    keys = set(agg) | {tuple(k.split("|")) for k in plan}
    rows = []
    for k in sorted(keys):
        a = agg.get(k, dict(received=0, errors=0, no_answer_line=0, truncated=0))
        planned = plan.get("|".join(k))
        n, ok = a["received"], a["received"] - a["errors"]
        rows.append(dict(
            model=k[0], condition=k[1], language=k[2], format=k[3], planned=planned, received=n,
            received_pct=round(100 * n / planned, 2) if planned else None,
            errors=a["errors"], error_pct=round(100 * a["errors"] / n, 3) if n else None,
            no_answer_line=a["no_answer_line"], no_answer_line_pct=round(100 * a["no_answer_line"] / ok, 2) if ok else None,
            truncated=a["truncated"], truncated_pct=round(100 * a["truncated"] / ok, 2) if ok else None))
    return rows


def versions(records, model_cfg: dict[str, dict]) -> dict[str, dict]:
    """Per model: the distinct version/engine/backend strings and the run-date range, plus the configured
    quantization and knowledge-cutoff fields."""
    seen: dict[str, dict] = {}
    for r in records:
        m = seen.setdefault(r["model"], dict(model_version=set(), engine=set(), backend=set(), dates=set(), n=0))
        m["n"] += 1
        for f in ("model_version", "engine", "backend"):
            if r.get(f):
                m[f].add(str(r[f]))
        if r.get("date"):
            m["dates"].add(str(r["date"]))
    out = {}
    for k, m in sorted(seen.items()):
        cfg = model_cfg.get(k, {})
        out[k] = dict(
            n_records=m["n"], model_version=sorted(m["model_version"]), engine=sorted(m["engine"]),
            backend=sorted(m["backend"]), first_run=min(m["dates"]) if m["dates"] else None,
            last_run=max(m["dates"]) if m["dates"] else None,
            **{f: cfg.get(f) for f in ("name", "model", "base_hf_id", "ollama_tag", "quantization", "release_date",
                                      "knowledge_cutoff", "cutoff_used", "cutoff_basis") if cfg.get(f) is not None})
    return out


def modal_costs(path: Path, job_prefix: str = "T5.2") -> dict[str, dict]:
    """GPU wall hours and USD per model from the Modal ledger rows whose job starts with `job_prefix` (main runs and
    positive controls). wall_s is the chunk's wall time on the GPU container, so the hours are an upper bound on GPU
    busy time."""
    out: dict[str, dict] = defaultdict(lambda: dict(gpu_wall_hours=0.0, modal_usd=0.0, chunks=0))
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if not (row.get("job") or "").startswith(job_prefix):
                continue
            o = out[row["model_key"]]
            o["gpu_wall_hours"] += float(row.get("wall_s") or 0) / 3600
            o["modal_usd"] += float(row.get("est_usd") or 0)
            o["chunks"] += 1
    return {k: dict(gpu_wall_hours=round(v["gpu_wall_hours"], 2), modal_usd=round(v["modal_usd"], 2),
                    chunks=v["chunks"]) for k, v in out.items()}


def api_costs(path: Path) -> dict[str, float]:
    """Settled API USD per model key (job_id '<model_key>-<hash>') from the budget ledger."""
    out: dict[str, float] = defaultdict(float)
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("kind") == "settle" and row.get("actual_usd"):
                out[row["job_id"].rsplit("-", 1)[0]] += float(row["actual_usd"])
    return {k: round(v, 4) for k, v in out.items()}


def _records(d: Path):
    for f in sorted(d.glob("*.jsonl.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    yield json.loads(line)


def main(argv=None) -> int:
    import yaml

    from vnsoc.paths import paths

    P = paths()
    root = P.root
    ap = argparse.ArgumentParser(prog="vnsoc.run.qa")
    ap.add_argument("--records", default=str(root / "data/runs/open/records"))
    ap.add_argument("--plans", nargs="*", default=[str(root / "results/run_plan.json")],
                    help="run plans whose 'model|condition|language|format' counts are the targets")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)

    plan: dict[str, int] = {}
    for p in a.plans:
        plan.update(json.loads(Path(p).read_text(encoding="utf-8")))
    cfg_all = yaml.safe_load((P.configs / "models.yaml").read_text(encoding="utf-8"))
    model_cfg = {m["key"]: m for group in cfg_all.values() if isinstance(group, list)
                 for m in group if isinstance(m, dict) and "key" in m}

    recs = list(_records(Path(a.records)))
    rows = qa_rows(recs, plan)
    for r in rows:
        print(" ".join(f"{c}={r[c]}" for c in COLUMNS))
    if a.dry_run:
        return 0
    vers = versions(recs, model_cfg)
    gpu, usd = modal_costs(root / "state/modal_ledger.csv"), api_costs(root / "state/budget_ledger.csv")
    for k, v in vers.items():
        v.update(gpu.get(k, {}))
        if k in usd:
            v["api_usd_settled_all_jobs"] = usd[k]
    vers["_totals"] = dict(
        gpu_wall_hours=round(sum(g["gpu_wall_hours"] for g in gpu.values()), 2),
        modal_usd_main_and_pc=round(sum(g["modal_usd"] for g in gpu.values()), 2),
        api_usd_settled=round(sum(usd.values()), 4),
        note="GPU hours = sum of Modal chunk wall time (jobs T5.2*); API USD = all settled batches in "
             "state/budget_ledger.csv for that model (smoke, main and positive control)")

    out_csv = root / "results/tables/run_qa.csv"
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    (root / "results/model_versions.json").write_text(json.dumps(vers, ensure_ascii=False, indent=1) + "\n",
                                                      encoding="utf-8")
    print(f"wrote {out_csv.relative_to(root)} ({len(rows)} rows) and results/model_versions.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
