"""T1.13 — design counts of the frozen main study for the FMC 2026 full text: registry keys frozen.*.

Reads only frozen or pre-run plan files (no model output exists for the main study):
  data/frozen/manifest_v1.jsonl   documents in the corpus (in_corpus), OCR documents
  data/frozen/atoms_v1.jsonl      atoms carrying a superseded MoH value, and the superseded documents supplying them
  data/frozen/questions_v1.jsonl  frozen questions by format and language; the vignettes were written and frozen but are
                                  not run (DR6 cut, docs/DECISIONS.md D60)
  results/run_plan.json           main run matrix after DR6 (D60): models and planned requests
Atom counts are NOT recomputed here: qc.* (src/vnsoc/analysis/qc_summary.py) already holds them and equals the frozen
atoms_v1 (D55: 15.625 atoms, 752 conflict, 699 eligible, 524 families; rechecked for T1.13).

The registry is shared by several agents: run ONCE.
  $PY scripts/analysis/fmc_fulltext_design.py             # writes frozen.* into results/numbers.json
  $PY scripts/analysis/fmc_fulltext_design.py --dry-run   # prints the values as JSON, writes nothing
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

NOTE = "thiết kế đóng băng (T1.13, FMC toàn văn); không phải kết quả chạy mô hình"


def vn_int(n: int) -> str:
    """Vietnamese thousands separator: 5038 -> '5.038'."""
    return f"{n:,}".replace(",", ".")


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def compute(root: Path = ROOT) -> dict[str, tuple[int, str, str]]:
    """key -> (value, display, note)."""
    man = _jsonl(root / "data" / "frozen" / "manifest_v1.jsonl")
    corpus = [r for r in man if r.get("in_corpus")]
    sup_atoms, sup_docs = 0, set()
    with (root / "data" / "frozen" / "atoms_v1.jsonl").open(encoding="utf-8") as h:
        for line in h:
            if line.strip():
                sup = json.loads(line).get("superseded") or []
                sup_atoms += bool(sup)
                sup_docs |= {s.get("guideline") for s in sup if s.get("guideline")}
    q = _jsonl(root / "data" / "frozen" / "questions_v1.jsonl")
    fmt = Counter((x["format"], x["language"]) for x in q)
    if fmt[("short", "vi")] != fmt[("short", "en")] or fmt[("mcq", "vi")] != fmt[("mcq", "en")]:
        raise SystemExit(f"số câu VI/EN lệch nhau: {dict(fmt)}")
    mcq_atoms = len({x["atom_id"] for x in q if x["format"] == "mcq"})
    plan = json.loads((root / "results" / "run_plan.json").read_text(encoding="utf-8"))
    models = sorted({k.split("|")[0] for k in plan})
    conds = sorted({k.split("|")[1] for k in plan})
    vals = {
        "frozen.n_guidelines": (len(corpus), "văn bản BYT còn hiệu lực trong kho đóng băng 15/10/2026 (in_corpus)"),
        "frozen.n_guidelines_ocr": (sum(1 for r in corpus if r.get("ocr")), "văn bản trong kho cần OCR"),
        "frozen.n_atoms_superseded": (sup_atoms, "mẩu mang ít nhất một giá trị của bản BYT cũ (atoms_v1)"),
        "frozen.n_superseded_docs": (len(sup_docs), "văn bản BYT cũ cung cấp giá trị phiên bản cho mẩu (atoms_v1)"),
        "frozen.n_questions": (len(q), "câu hỏi đóng băng, mọi dạng và ngôn ngữ (questions_v1)"),
        "frozen.n_short_per_lang": (fmt[("short", "vi")], "câu trả lời ngắn mỗi ngôn ngữ"),
        "frozen.n_mcq_per_lang": (mcq_atoms, "mẩu có câu trắc nghiệm (mỗi ngôn ngữ, hai thứ tự phương án)"),
        "frozen.n_vignettes": (sum(v for (f, _), v in fmt.items() if f == "vignette"),
                               "câu tình huống đã soạn và đóng băng nhưng không chạy (DR6, D60)"),
        "frozen.n_models": (len(models), "mô hình trong ma trận chạy chính sau DR6 (results/run_plan.json): "
                            + ", ".join(models)),
        "frozen.n_conditions": (len(conds), "điều kiện ngữ cảnh trong ma trận chạy chính: " + ", ".join(conds)),
        "frozen.n_requests": (sum(plan.values()), "số yêu cầu theo kế hoạch chạy chính (results/run_plan.json, D60)"),
    }
    return {k: (v, vn_int(v), f"{why}; {NOTE}") for k, (v, why) in vals.items()}


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    vals = compute()
    if "--dry-run" in argv:
        print(json.dumps({k: {"value": v, "display": d, "note": n} for k, (v, d, n) in vals.items()},
                         ensure_ascii=False, indent=1))
        return 0
    from vnsoc.numbers import put

    for k, (v, d, n) in vals.items():
        put(k, v, d, n)
    print(f"OK: {len(vals)} khóa frozen.* -> results/numbers.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
