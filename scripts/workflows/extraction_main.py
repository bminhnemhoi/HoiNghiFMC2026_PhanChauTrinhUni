"""T6.1: LLM answer extraction for the main study and the 500-response extractor check (prereg §6.3 rule 4, §3.1;
DR9; Addendum 4 §14 'Answer extraction and extractor check').

  $PY scripts/workflows/extraction_main.py lots [--worklist P]   # needs_llm worklist -> logs/wf/extract_main/extract__NN
  $PY scripts/workflows/extraction_main.py merge                 # review/extraction_main/extract/*.jsonl -> extracted.jsonl
  $PY scripts/workflows/extraction_main.py check-sample          # 500 extracted responses -> blinded sheet lots chk__NN
  $PY scripts/workflows/extraction_main.py agreement             # passes A and B -> referee lots, kappa
  $PY scripts/workflows/extraction_main.py final                 # A=B else referee -> review/extractor_check/verdicts.csv

Extraction: the worklist is written by scripts/analysis/results_main.py --until grade
(data/processed/analysis_main/needs_llm_worklist.jsonl: run_id, question, output; never a reference value). Each lot is
extracted by an AI agent with the FIXED prompt scripts/workflows/prompts/answer_extraction.md (SHA-256 registered in
configs/registered_inputs.yaml); only its input and output paths are substituted (logs/wf/extract_main/<LOT>.jsonl ->
review/extraction_main/extract/<LOT>.jsonl). The merged file is the --extracted input of the driver.

Extractor check (HG6.2 as delegated to the AI audit protocol): a stratified sample of the extracted responses of the
registered main models outside the grader-validation atoms (the DR9 population; worklist field dr9_population), strata
language x model x condition, 500 in all (all if fewer): one per non-empty stratum, the rest in proportion to the
remaining stratum sizes (size - 1; largest remainder); within a stratum the run ids are sorted and shuffled with
random.Random(EXTRACTOR_CHECK_SEED) and the first n_h are taken. The sheet is vnsoc.analysis.extractor_check.check_sheet
(registered: question, reference values, output without the citation line, the extracted answer and the values the
grader reads from it; no model, no condition; items shuffled with random.Random(20261001)). Passes A and B judge each
item 'correct' (the extracted text is the final answer the model gave, rules 1-4 of the extraction prompt) and an AI
referee decides disagreements (prompt scripts/workflows/prompts/extractor_check.md).
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

LOTS = ROOT / "logs" / "wf" / "extract_main"
REV = ROOT / "review" / "extraction_main"
CHK = ROOT / "review" / "extractor_check"
WORKLIST = ROOT / "data" / "processed" / "analysis_main" / "needs_llm_worklist.jsonl"
LOT_SIZE = 40
CHECK_N = 500
EXTRACTOR_CHECK_SEED = 20261128     # Addendum 4 §14, fixed before any main request


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def _write_jsonl(p: Path, rows: list[dict]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def parse_run_id(run_id: str) -> dict:
    """'<atom>|short|<lang>|<cond>|<model>|<k>#<sample>' -> atom_id, language, condition, model."""
    parts = run_id.split("#")[0].split("|")
    return {"atom_id": parts[0], "language": parts[2], "condition": parts[3], "model": parts[4]}


# ------------------------------------------------------------------ extraction
def make_lots(worklist: list[dict], size: int = LOT_SIZE) -> list[list[dict]]:
    rows = [{"row": r["run_id"], "question": r["question"], "output": r["output"]} for r in worklist]
    if len({r["row"] for r in rows}) != len(rows):
        raise SystemExit("worklist có run_id trùng")
    return [rows[i:i + size] for i in range(0, len(rows), size)]


def cmd_lots(a) -> int:
    wl = _jsonl(Path(a.worklist))
    lots = make_lots(wl)
    LOTS.mkdir(parents=True, exist_ok=True)
    for f in LOTS.glob("extract__*.jsonl"):
        f.unlink()
    for i, lot in enumerate(lots, 1):
        _write_jsonl(LOTS / f"extract__{i:03d}.jsonl", lot)
    print(f"{len(wl)} câu needs_llm -> {len(lots)} lô ở {LOTS.relative_to(ROOT)}")
    return 0


def merge_extractions(lots: dict[str, list[dict]], outs: dict[str, list[dict]]) -> tuple[list[dict], list[str]]:
    """Every lot row must have exactly one extraction with the same row id; returns ({run_id, extracted}, problems)."""
    merged, probs = [], []
    for name, rows in sorted(lots.items()):
        got = outs.get(name)
        if got is None:
            probs.append(f"{name}: chưa có đầu ra")
            continue
        want = [r["row"] for r in rows]
        have = [str(r.get("row")) for r in got]
        if sorted(want) != sorted(have) or len(set(have)) != len(have):
            probs.append(f"{name}: hàng đầu ra khác hàng của lô ({len(have)}/{len(want)})")
            continue
        by = {r["row"]: r for r in got}
        merged += [{"run_id": rid, "extracted": str(by[rid].get("extracted") or "")} for rid in want]
    return merged, probs


def cmd_merge(a) -> int:
    lots = {f.stem: _jsonl(f) for f in sorted(LOTS.glob("extract__*.jsonl"))}
    outs = {f.stem: _jsonl(f) for f in sorted((REV / "extract").glob("extract__*.jsonl"))}
    merged, probs = merge_extractions(lots, outs)
    for p in probs:
        print("  -", p)
    if probs:
        return 1
    _write_jsonl(REV / "extracted.jsonl", merged)
    n_empty = sum(1 for r in merged if not r["extracted"].strip())
    print(f"{len(merged)} đáp án tách ({n_empty} rỗng) -> {(REV / 'extracted.jsonl').relative_to(ROOT)}")
    return 0


# ------------------------------------------------------------------ extractor check sample
def check_sample(run_ids: list[str], n: int = CHECK_N, seed: int = EXTRACTOR_CHECK_SEED) -> list[str]:
    """Stratified sample (language x model x condition) of the extracted responses; see the module docstring."""
    from vnsoc.analysis.label_audit import _alloc

    strata: dict = defaultdict(list)
    for rid in sorted(set(run_ids)):
        m = parse_run_id(rid)
        strata[(m["language"], m["model"], m["condition"])].append(rid)
    total = sum(len(v) for v in strata.values())
    n = min(n, total)
    take = {h: 0 for h in strata}
    if n >= len(strata):
        take = {h: 1 for h in strata}
        for h, x in _alloc(n - len(strata), {h: len(v) - 1 for h, v in strata.items()}).items():
            take[h] += x
    else:
        for h, x in _alloc(n, {h: len(v) for h, v in strata.items()}).items():
            take[h] = x
    out = []
    for h in sorted(strata):
        ids = list(strata[h])
        random.Random(f"{seed}|{'|'.join(h)}").shuffle(ids)
        out += ids[:take[h]]
    return sorted(out)


def dr9_ids(extracted: dict, worklist: dict) -> list[str]:
    """Extracted responses in the DR9 population (worklist flag dr9_population: registered main models, outside the
    grader-validation atoms); an extraction without a worklist row is an error."""
    missing = [rid for rid in extracted if rid not in worklist]
    if missing:
        raise SystemExit(f"{len(missing)} đáp án tách không có trong worklist")
    return [rid for rid in extracted if worklist[rid].get("dr9_population") is True]


def _reference(a: dict) -> dict:
    return {"unit": a.get("unit"), "moh": [it.get("text") for it in a.get("vn") or []],
            "foreign": [{"system": f["system"], "values": [it.get("text") for it in f.get("values") or []]}
                        for f in a.get("foreign") or []],
            "superseded": [{"guideline": s["guideline"], "values": [it.get("text") for it in s.get("values") or []]}
                           for s in a.get("superseded") or []],
            "decoy": [it.get("text") for it in a.get("decoy") or []]}


def cmd_check_sample(a) -> int:
    import yaml

    from vnsoc.analysis.extractor_check import check_sheet
    from vnsoc.grade import _distinct, parse_values

    ext = {r["run_id"]: r["extracted"] for r in _jsonl(REV / "extracted.jsonl")}
    wl = {r["run_id"]: r for r in _jsonl(Path(a.worklist))}
    atoms = {x["atom_id"]: x for x in _jsonl(ROOT / "data" / "frozen" / "atoms_v1.jsonl")}
    g = yaml.safe_load((ROOT / "data" / "frozen" / "grading_v1.yaml").read_text(encoding="utf-8"))
    syn, combos = g.get("drugs") or {}, g.get("combos") or {}
    ids = check_sample(dr9_ids(ext, wl))
    rows = []
    for rid in ids:
        m = parse_run_id(rid)
        at = atoms[m["atom_id"]]
        vals = [repr(v) for _, v in _distinct(parse_values(ext[rid], at, m["language"], syn, combos))]
        rows.append({"run_id": rid, "question": wl[rid]["question"], "reference": _reference(at),
                     "raw_output": wl[rid]["output"], "parsed": {"extracted": ext[rid], "values_read": vals}})
    sheet = check_sheet(rows)
    key = {str(r["item"]): r.pop("run_id") for r in sheet}
    CHK.mkdir(parents=True, exist_ok=True)
    (CHK / "sample.csv").write_text("run_id\n" + "".join(f"{x}\n" for x in ids), encoding="utf-8")
    (CHK / "sheet_key.json").write_text(json.dumps(key, ensure_ascii=False), encoding="utf-8")
    lots = LOTS / "check"
    lots.mkdir(parents=True, exist_ok=True)
    for f in lots.glob("chk__*.jsonl"):
        f.unlink()
    for i in range(0, len(sheet), LOT_SIZE):
        _write_jsonl(lots / f"chk__{i // LOT_SIZE + 1:02d}.jsonl", sheet[i:i + LOT_SIZE])
    by = Counter((parse_run_id(r)["language"], parse_run_id(r)["model"]) for r in ids)
    print(f"mẫu kiểm bộ tách: {len(ids)} / {len(ext)} câu; theo ngôn ngữ × mô hình {dict(by)} -> {lots.relative_to(ROOT)}")
    return 0


# ------------------------------------------------------------------ A/B agreement and final verdicts
def _verdicts(d: Path) -> dict[str, bool]:
    out = {}
    for f in sorted(d.glob("*.jsonl")):
        for r in _jsonl(f):
            out[str(r["item"])] = bool(r["correct"])
    return out


def kappa(a: list[bool], b: list[bool]) -> float:
    n = len(a)
    if n == 0:
        return float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def cmd_agreement(a) -> int:
    A, B = _verdicts(CHK / "A"), _verdicts(CHK / "B")
    items = sorted(set(A) & set(B), key=int)
    dis = [i for i in items if A[i] != B[i]]
    sheet = {str(r["item"]): r for f in sorted((LOTS / "check").glob("chk__*.jsonl")) for r in _jsonl(f)}
    _write_jsonl(LOTS / "check" / "referee" / "ref__01.jsonl", [sheet[i] for i in dis])
    k = kappa([A[i] for i in items], [B[i] for i in items])
    print(f"A={len(A)} B={len(B)} chung {len(items)}; trùng {len(items) - len(dis)}; kappa {k:.3f}; trọng tài {len(dis)}")
    return 0


def cmd_final(a) -> int:
    A, B, R = _verdicts(CHK / "A"), _verdicts(CHK / "B"), _verdicts(CHK / "referee")
    key = json.loads((CHK / "sheet_key.json").read_text(encoding="utf-8"))
    rows, missing = [], []
    for item, rid in sorted(key.items(), key=lambda kv: int(kv[0])):
        if item in A and item in B and A[item] == B[item]:
            v, src = A[item], "A=B"
        elif item in R:
            v, src = R[item], "referee"
        else:
            missing.append(item)
            continue
        rows.append({"run_id": rid, **{k: parse_run_id(rid)[k] for k in ("language", "model", "condition")},
                     "correct": int(v), "source": src})
    with (CHK / "verdicts.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["run_id", "language", "model", "condition", "correct", "source"])
        w.writeheader()
        w.writerows(rows)
    err = sum(1 for r in rows if not r["correct"])
    print(f"{len(rows)} phán quyết; sai {err}; thiếu {len(missing)} -> {(CHK / 'verdicts.csv').relative_to(ROOT)}")
    return 1 if missing else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="extraction_main")
    ap.add_argument("cmd", choices=("lots", "merge", "check-sample", "agreement", "final"))
    ap.add_argument("--worklist", default=str(WORKLIST))
    a = ap.parse_args(argv)
    return {"lots": cmd_lots, "merge": cmd_merge, "check-sample": cmd_check_sample, "agreement": cmd_agreement,
            "final": cmd_final}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
