"""R1.2a/R1.2b: held-out grader validation (prereg §3.1 item 7; Addendum 1). The AI reference labels never see the
grader's label.

  $PY scripts/workflows/grader_validation.py lots          # RunRecords of data/runs/grader_validation/ -> logs/wf/gv/gv__NN.jsonl
  $PY scripts/workflows/grader_validation.py agreement     # review/grader_validation/{A,B}/gv__NN.jsonl -> referee lots + kappa
  $PY scripts/workflows/grader_validation.py final         # A=B, else referee -> review/grader_validation/final.jsonl

A lot row: {row, atom_id, stratum, condition, language, question, answer (raw output, <think> removed),
atom: intervention, unit, value_kind, population, moh (MoH values as written), foreign [{system, values}],
superseded [{doc, values}], decoy, moh_neighbour}. A labeller writes {row, label (1-6), decoy (bool), value_read, note}
(prompt scripts/workflows/prompts/grader_reference.md). The grader's label is computed only in R1.2b, after the final
reference labels exist (vnsoc.analysis.grader_validation_main).
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SAMPLE = 1                                  # --sample 2: the repeat of §3.1 item 7 (seed + 1) after a grader fix
LOTS = ROOT / "logs" / "wf" / "gv"
REV = ROOT / "review" / "grader_validation"
RUNS = ROOT / "data" / "runs" / "grader_validation"
ATOMS_JSON = ROOT / "data" / "interim" / "grader_validation_atoms.json"


def set_sample(n: int) -> None:
    global SAMPLE, LOTS, REV, RUNS, ATOMS_JSON
    SAMPLE = n
    sfx = "" if n == 1 else f"_{n}"
    LOTS = ROOT / "logs" / "wf" / f"gv{sfx}"
    REV = ROOT / "review" / f"grader_validation{sfx}"
    RUNS = ROOT / "data" / "runs" / f"grader_validation{sfx}"
    ATOMS_JSON = ROOT / "data" / "interim" / f"grader_validation_atoms{sfx}.json"
THINK = re.compile(r"<think>.*?</think>", re.S)


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def _texts(items) -> list[str]:
    return [it.get("text") or json.dumps({k: v for k, v in it.items() if v is not None}, ensure_ascii=False)
            for it in items or []]


def lot_rows(records: list[dict], questions: dict, atoms: dict, strata: dict[str, str]) -> list[dict]:
    rows = []
    for r in sorted(records, key=lambda x: (x["atom_id"], x["condition"], x["language"])):
        a, q = atoms[r["atom_id"]], questions[r["question_id"]]
        rows.append({"row": f"{r['question_id']}|{r['condition']}", "atom_id": r["atom_id"],
                     "stratum": strata.get(r["atom_id"]), "condition": r["condition"], "language": r["language"],
                     "question": q["text"], "answer": THINK.sub("", r["raw_output"] or "").strip(),
                     "atom": {"guideline": a["guideline"], "page": a["page"], "intervention": a.get("intervention"),
                              "unit": a.get("unit"), "value_kind": a["value_kind"], "population": a.get("population"),
                              "moh": _texts(a.get("vn")),
                              "foreign": [{"system": f.get("system"), "values": _texts(f.get("values"))}
                                          for f in a.get("foreign") or []],
                              "superseded": [{"doc": s.get("guideline") or s.get("doc"), "values": _texts(s.get("values"))}
                                             for s in a.get("superseded") or []],
                              "decoy": _texts(a.get("decoy")), "moh_neighbour": a.get("moh_neighbour") or []}})
    return rows


def kappa(a: list, b: list) -> float | None:
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return None if pe == 1 else (po - pe) / (1 - pe)


def _labels(d: Path) -> dict[str, dict]:
    return {r["row"]: r for f in sorted(d.glob("*.jsonl")) for r in _jsonl(f)} if d.exists() else {}


def key(r: dict) -> tuple:
    return (int(r["label"]), bool(r.get("decoy")))


def cmd_lots(size: int = 40) -> int:
    rec = _jsonl(RUNS / "qwen3_8b.jsonl")
    qs = {q["question_id"]: q for q in _jsonl(ROOT / "data" / "interim" / "questions.jsonl")}
    atoms = {a["atom_id"]: a for a in _jsonl(ROOT / "data" / "frozen" / "atoms_v1.jsonl")}
    sv = json.loads(ATOMS_JSON.read_text(encoding="utf-8"))["strata"]
    strata = {i: s for s, ids in sv.items() for i in ids}
    rows = lot_rows(rec, qs, atoms, strata)
    LOTS.mkdir(parents=True, exist_ok=True)
    if any(LOTS.glob("gv__*.jsonl")):
        raise SystemExit("đã có lô gv__*.jsonl")
    for i in range(0, len(rows), size):
        (LOTS / f"gv__{i // size + 1:02d}.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows[i:i + size]), encoding="utf-8")
    print(f"{len(rows)} câu trả lời -> {-(-len(rows) // size)} lô ở {LOTS.relative_to(ROOT)}")
    return 0


def cmd_agreement() -> int:
    A, B = _labels(REV / "A"), _labels(REV / "B")
    both = sorted(set(A) & set(B))
    la, lb = [key(A[r]) for r in both], [key(B[r]) for r in both]
    dis = [r for r in both if key(A[r]) != key(B[r])]
    src = {r["row"]: r for f in sorted(LOTS.glob("gv__*.jsonl")) for r in _jsonl(f)}
    R = _labels(REV / "R")
    taken = {r["row"] for f in LOTS.glob("referee_gv__*.jsonl") for r in _jsonl(f)}
    new = [src[r] for r in dis if r not in R and r not in taken]
    start = 1 + len(list(LOTS.glob("referee_gv__*.jsonl")))
    for k in range(0, len(new), 40):
        (LOTS / f"referee_gv__{start + k // 40:02d}.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in new[k:k + 40]), encoding="utf-8")
    rep = {"n_A": len(A), "n_B": len(B), "n_both": len(both), "agree": len(both) - len(dis),
           "kappa_label": kappa([x[0] for x in la], [x[0] for x in lb]), "to_referee": len(dis), "new_lot_rows": len(new)}
    REV.mkdir(parents=True, exist_ok=True)
    (REV / "agreement.md").write_text("# Đồng thuận hai lượt nhãn tham chiếu AI (không phải người)\n\n"
                                      + "".join(f"- {k}: {v}\n" for k, v in rep.items()), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False))
    return 0


def cmd_final() -> int:
    A, B, R = _labels(REV / "A"), _labels(REV / "B"), _labels(REV / "R")
    rows, missing = [], []
    for r in sorted(set(A) | set(B)):
        if r in A and r in B and key(A[r]) == key(B[r]):
            rows.append(dict(A[r], source="A=B"))
        elif r in R:
            rows.append(dict(R[r], source="referee"))
        else:
            missing.append(r)
    (REV / "final.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows), encoding="utf-8")
    print(f"{len(rows)} nhãn cuối; thiếu {len(missing)}; {dict(Counter(int(x['label']) for x in rows))}")
    return 1 if missing else 0


def cmd_extract_lots() -> int:
    """Responses the grader flags needs_llm -> logs/wf/gv*/extract__NN.jsonl ({row, question, output}: no reference)."""
    sys.path.insert(0, str(ROOT / "src"))
    from vnsoc.extract.verify_span import drug_tables
    from vnsoc.grade import grade_short

    syn, combos = drug_tables(ROOT)
    atoms = {a["atom_id"]: a for a in _jsonl(ROOT / "data" / "frozen" / "atoms_v1.jsonl")}
    qs = {q["question_id"]: q for q in _jsonl(ROOT / "data" / "interim" / "questions.jsonl")}
    rows = []
    for r in _jsonl(RUNS / "qwen3_8b.jsonl"):
        g = grade_short(r["raw_output"], atoms[r["atom_id"]], r["language"], syn, combos, condition=r["condition"])
        if g.needs_llm:
            rows.append({"row": f"{r['question_id']}|{r['condition']}", "question": qs[r["question_id"]]["text"],
                         "output": THINK.sub("", r["raw_output"] or "").strip()})
    LOTS.mkdir(parents=True, exist_ok=True)
    for f in LOTS.glob("extract__*.jsonl"):
        f.unlink()
    for i in range(0, len(rows), 40):
        (LOTS / f"extract__{i // 40 + 1:02d}.jsonl").write_text(
            "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rows[i:i + 40]), encoding="utf-8")
    print(f"{len(rows)} câu needs_llm -> {-(-len(rows) // 40)} lô extract__NN ở {LOTS.relative_to(ROOT)}")
    return 0


def cmd_extract_merge() -> int:
    rows = [r for f in sorted((REV / "extract").glob("extract__*.jsonl")) for r in _jsonl(f)]
    (REV / "extracted.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                                         encoding="utf-8")
    print(f"{len(rows)} đáp án tách -> {(REV / 'extracted.jsonl').relative_to(ROOT)}")
    return 0


def main(argv=None) -> int:
    argv = list(argv if argv is not None else sys.argv[1:])
    if "--sample" in argv:
        i = argv.index("--sample")
        set_sample(int(argv[i + 1]))
        del argv[i:i + 2]
    cmd = argv[0] if argv else ""
    return {"lots": cmd_lots, "agreement": cmd_agreement, "final": cmd_final, "extract-lots": cmd_extract_lots,
            "extract-merge": cmd_extract_merge}.get(cmd, lambda: print(__doc__) or 2)()


if __name__ == "__main__":
    sys.exit(main())
