"""T4.1: batches of frozen run-set atoms for the question-writer agents, a per-batch code check, and the merge.

  $PY scripts/workflows/question_batches.py batches [--size 40]   # data/interim/runset_v1.json + data/frozen/atoms_v1.jsonl
                                                                  #   -> review/qgen/batches/q__NN.jsonl (atom view + needs)
  $PY scripts/workflows/question_batches.py check q__NN           # data/interim/question_drafts/q__NN.jsonl -> QC lines
  $PY scripts/workflows/question_batches.py status                # drafted / clean per batch
  $PY scripts/workflows/question_batches.py merge                 # -> data/interim/question_drafts.jsonl
  $PY scripts/workflows/question_batches.py finalize              # merge + build + splits + review/qc/vignettes_sample.csv
  $PY scripts/workflows/question_batches.py apply-audit           # review/qc/{ambiguity,passage,vignette}_final.csv -> questions

Batches never mix guidelines (the writer reads one PDF) and are numbered after the batches already present, so a
batch is never rewritten. The atom view is the frozen atom without extraction bookkeeping; `needs` says what the
writer must supply: mcq stems (or why the MCQ is skipped on purpose), option_text (cat atoms), and an A6 vignette
(conflict atoms). `check` runs the same code as vnsoc.qgen.build (vignettes required) on the batch's atoms only.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc.qgen import mcq  # noqa: E402
from vnsoc.qgen.build import build_all, needs_vignette  # noqa: E402

BATCHES = ROOT / "review" / "qgen" / "batches"
DRAFTS = ROOT / "data" / "interim" / "question_drafts"
KEEP_EXTRACTION = ("notes", "restates", "internal_conflict", "moh_scope_basis")


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def frozen_atoms() -> dict[str, dict]:
    return {a["atom_id"]: a for a in _jsonl(ROOT / "data" / "frozen" / "atoms_v1.jsonl")}


def run_atoms() -> list[dict]:
    rs = json.loads((ROOT / "data" / "interim" / "runset_v1.json").read_text(encoding="utf-8"))
    by = frozen_atoms()
    return [by[i] for i in rs["atoms"]]


def needs(a: dict) -> dict:
    why = mcq.skip_reasons(a)
    return {"mcq": not why, "mcq_skip": why, "option_text": (not why) and a["value_kind"] == "cat",
            "vignette": needs_vignette(a)}


def view(a: dict) -> dict:
    v = {k: x for k, x in a.items() if k != "extraction"}
    v["extraction"] = {k: x for k, x in (a.get("extraction") or {}).items() if k in KEEP_EXTRACTION}
    v["needs"] = needs(a)
    return v


def split(atoms: list[dict], size: int) -> list[list[dict]]:
    by: dict[str, list[dict]] = {}
    for a in sorted(atoms, key=lambda x: (x["guideline"], x["atom_id"])):
        by.setdefault(a["guideline"], []).append(a)
    out = []
    for rows in by.values():
        n = -(-len(rows) // size)
        k = -(-len(rows) // n)
        out += [rows[i:i + k] for i in range(0, len(rows), k)]
    return out


def batched_ids() -> set[str]:
    return {r["atom_id"] for f in BATCHES.glob("q__*.jsonl") for r in _jsonl(f)}


def cmd_batches(size: int) -> int:
    BATCHES.mkdir(parents=True, exist_ok=True)
    done = batched_ids()
    todo = [a for a in run_atoms() if a["atom_id"] not in done]
    start = max((int(f.stem.split("__")[1]) for f in BATCHES.glob("q__*.jsonl")), default=0) + 1
    for i, rows in enumerate(split(todo, size), start):
        f = BATCHES / f"q__{i:02d}.jsonl"
        f.write_text("".join(json.dumps(view(a), ensure_ascii=False) + "\n" for a in rows), encoding="utf-8")
        print(f"{f.name}: {len(rows)} mẩu ({rows[0]['guideline']}); trắc nghiệm {sum(needs(a)['mcq'] for a in rows)}, "
              f"A6 {sum(needs(a)['vignette'] for a in rows)}")
    return 0


def check(name: str, quiet: bool = False) -> tuple[int, int, list[dict]]:
    import yaml

    by = frozen_atoms()
    atoms = [by[r["atom_id"]] for r in _jsonl(BATCHES / f"{name}.jsonl")]
    drafts = {d["atom_id"]: d for d in _jsonl(DRAFTS / f"{name}.jsonl")}
    cfg = yaml.safe_load((ROOT / "configs" / "project.yaml").read_text(encoding="utf-8"))
    cond = yaml.safe_load((ROOT / "configs" / "conditions.yaml").read_text(encoding="utf-8"))
    qs, _, qc = build_all(atoms, drafts, int(cfg["qgen"]["mcq_order_seed"]), tuple(cond["a3_passage_words"]),
                          ROOT, vignettes=True)
    bad = [r for r in qc if not r["ok"]]
    if not quiet:
        c = Counter((q["format"], q["language"]) for q in qs)
        print(f"{name}: {len(atoms)} mẩu, {len(drafts)} bản nháp; {len(qs)} câu đạt "
              f"({', '.join(f'{k[0]}/{k[1]}={v}' for k, v in sorted(c.items()))}); {len(bad)} mục QC không đạt")
        for r in bad:
            print(f"  QC LỖI {r['question_id']}: {r['issues']}")
    return len(atoms), len(drafts), bad


def cmd_status() -> int:
    for f in sorted(BATCHES.glob("q__*.jsonl")):
        n, d, bad = check(f.stem, quiet=True)
        print(f"{f.stem}: {d}/{n} bản nháp, {len(bad)} lỗi QC")
    return 0


def cmd_merge() -> int:
    rows, seen = [], set()
    for f in sorted(DRAFTS.glob("q__*.jsonl")):
        for d in _jsonl(f):
            if d["atom_id"] in seen:
                raise SystemExit(f"bản nháp trùng {d['atom_id']} ({f.name})")
            seen.add(d["atom_id"])
            rows.append(d)
    out = ROOT / "data" / "interim" / "question_drafts.jsonl"
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    missing = batched_ids() - seen
    print(f"{len(rows)} bản nháp -> {out.relative_to(ROOT)}; thiếu {len(missing)}")
    return 0


def cmd_finalize() -> int:
    """merge -> vnsoc.qgen.build (run-set atoms, vignettes required, gold chunks) -> vnsoc.qgen.splits -> 100 A6
    vignettes (VI, random.Random(20261001) over the sorted atom ids) for the AI check of HG4.2."""
    import csv
    import random
    import subprocess

    cmd_merge()
    atoms = ROOT / "data" / "interim" / "runset_atoms_v1.jsonl"
    atoms.write_text("".join(json.dumps(a, ensure_ascii=False) + "\n" for a in run_atoms()), encoding="utf-8")
    py = sys.executable
    rc = subprocess.run([py, "-m", "vnsoc.qgen.build", "--atoms", str(atoms),
                         "--drafts", str(ROOT / "data" / "interim" / "question_drafts.jsonl"),
                         "--out", str(ROOT / "data" / "interim" / "questions.jsonl"),
                         "--passages", str(ROOT / "data" / "interim" / "passages.jsonl"),
                         "--qc", str(ROOT / "results" / "tables" / "question_qc.csv"), "--vignettes",
                         "--chunks", str(ROOT / "data" / "processed" / "rag" / "chunks.jsonl")], cwd=ROOT).returncode
    subprocess.run([py, "-m", "vnsoc.qgen.splits", str(ROOT / "data" / "interim" / "questions.jsonl")], cwd=ROOT,
                   check=True)
    qs = _jsonl(ROOT / "data" / "interim" / "questions.jsonl")
    vig = sorted((q for q in qs if q["format"] == "vignette" and q["language"] == "vi"), key=lambda q: q["atom_id"])
    pick = sorted(random.Random(20261001).sample(vig, min(100, len(vig))), key=lambda q: q["atom_id"])
    by = frozen_atoms()
    out = ROOT / "review" / "qc" / "vignettes_sample.csv"
    with out.open("w", encoding="utf-8", newline="") as h:
        w = csv.writer(h)
        w.writerow(("question_id", "atom_id", "guideline", "page", "vignette_vi", "verdict", "issues", "note"))
        for q in pick:
            a = by[q["atom_id"]]
            w.writerow((q["question_id"], q["atom_id"], a["guideline"], a["page"], q["text"], "", "", ""))
    print(f"{len(pick)} tình huống A6 -> {out.relative_to(ROOT)}; build rc={rc}")
    return rc


def apply_audit(qs: list[dict], amb: dict[str, dict], pas: dict[str, dict], vig: dict[str, dict]) -> tuple[list, list]:
    """(kept questions, removed rows) after the AI question audits (prereg 'Questions': ambiguity rule, 100% of conflict
    atoms; A3 passages flagged by code; >= 100 A6 vignettes). ambiguity: short_unambiguous governs the short and MCQ
    questions of the atom, vignette_unambiguous its vignettes; a pass sets ambiguity_check = pass, a fail or unsure
    removes them (ambiguity_check fail is listed, never served). passage: text_ok/privacy_ok fail -> the atom has no A3
    item. vignette: a failed vignette is removed."""
    kept, gone = [], []
    for q in qs:
        a = amb.get(q["atom_id"])
        if a is not None and q["format"] in ("short", "mcq", "vignette"):
            col = "vignette_unambiguous" if q["format"] == "vignette" else "short_unambiguous"
            ok = a.get(col) == "pass" and a.get("population") == "pass"
            if not ok:
                gone.append({"question_id": q["question_id"], "reason": f"ambiguity: {a.get('reason') or col}"})
                continue
            q = dict(q, ambiguity_check="pass")
        v = vig.get(q["question_id"].replace("|en", "|vi"))      # the vignette was checked in VI; EN follows it
        if v is not None and v.get("verdict") != "pass":
            gone.append({"question_id": q["question_id"], "reason": f"vignette: {v.get('reason')}"})
            continue
        p = pas.get(f"{q['atom_id']}#A3")
        if p is not None and p.get("verdict") != "pass" and q.get("oracle_passage_id"):
            q = dict(q, oracle_passage_id=None)
        kept.append(q)
    return kept, gone


def cmd_apply_audit() -> int:
    import csv

    def fin(name, key):
        f = ROOT / "review" / "qc" / f"{name}_final.csv"
        if not f.exists():
            raise SystemExit(f"thiếu {f.relative_to(ROOT)}")
        with f.open(encoding="utf-8", newline="") as h:
            return {r[key]: r for r in csv.DictReader(h)}

    qf = ROOT / "data" / "interim" / "questions.jsonl"
    kept, gone = apply_audit(_jsonl(qf), fin("ambiguity", "atom_id"), fin("passage", "passage_id"),
                             fin("vignette", "question_id"))
    qf.write_text("".join(json.dumps(q, ensure_ascii=False) + "\n" for q in kept), encoding="utf-8")
    out = ROOT / "results" / "tables" / "question_audit_removed.csv"
    with out.open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=["question_id", "reason"])
        w.writeheader()
        w.writerows(gone)
    left = sum(q.get("ambiguity_check") == "pending" for q in kept)
    print(f"{len(kept)} câu giữ, {len(gone)} câu gỡ -> {out.relative_to(ROOT)}; ambiguity pending còn {left}")
    return 1 if left else 0


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if argv[:1] == ["batches"]:
        return cmd_batches(int(argv[argv.index("--size") + 1]) if "--size" in argv else 40)
    if argv[:1] == ["check"] and len(argv) == 2:
        return 1 if check(argv[1])[2] else 0
    if argv[:1] == ["status"]:
        return cmd_status()
    if argv[:1] == ["merge"]:
        return cmd_merge()
    if argv[:1] == ["finalize"]:
        return cmd_finalize()
    if argv[:1] == ["apply-audit"]:
        return cmd_apply_audit()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
