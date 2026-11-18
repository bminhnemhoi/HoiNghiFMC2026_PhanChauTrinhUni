"""Registry keys of the post-freeze errata (Addendum 4 §11; review M2 rev-clinician#1, #4, #5).

Reads the AI-audited errata lists (never the frozen files' contents beyond identifiers):
  data/interim/errata_atoms_v1.csv      atoms confirmed as errata (DR8 across current MoH documents; ranges as points)
  data/interim/errata_questions_v1.csv  multiple-choice questions confirmed as errata
Writes errata.* keys once:  $PY scripts/analysis/errata_counts.py
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402

ATOMS = ROOT / "data" / "interim" / "errata_atoms_v1.csv"
QUESTIONS = ROOT / "data" / "interim" / "errata_questions_v1.csv"


def _rows(p: Path) -> list[dict]:
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def summary(atoms: list[dict], questions: list[dict]) -> dict:
    ids = {r["atom_id"] for r in atoms}
    h1 = {r["atom_id"] for r in atoms if str(r.get("in_h1")).strip().lower() in ("true", "1", "yes")}
    changed = {r["atom_id"] for r in atoms if r.get("status_if_corrected") and
               r.get("status_if_corrected") != r.get("status_frozen")}
    to_conc = {r["atom_id"] for r in atoms if r.get("status_frozen") == "conflict"
               and r.get("status_if_corrected") == "concordant"}
    types = Counter(r["error_type"] for r in atoms)
    return {"n_atoms": len(ids), "n_h1_atoms": len(h1), "n_status_changed": len(changed),
            "n_conflict_to_concordant": len(to_conc), "n_dr8": types.get("dr8_crossdoc", 0),
            "n_range": types.get("range_as_point", 0), "n_questions": len(questions),
            "n_question_items": len({r["atom_id"] for r in questions})}


def main() -> int:
    s = summary(_rows(ATOMS), _rows(QUESTIONS))
    notes = {
        "n_atoms": "mẩu errata sau đóng băng xác nhận bằng kiểm AI A/B/trọng tài (DR8 giữa văn bản + khoảng mã hóa thành điểm)",
        "n_h1_atoms": "mẩu errata thuộc tập H1",
        "n_status_changed": "mẩu errata mà trạng thái tính lại khác trạng thái đóng băng",
        "n_conflict_to_concordant": "mẩu conflict thành concordant nếu áp errata (DR8 hợp tập / khoảng đúng)",
        "n_dr8": "errata loại DR8 giữa các văn bản Bộ Y tế hiện hành",
        "n_range": "errata loại khoảng bị mã hóa thành điểm",
        "n_questions": "câu trắc nghiệm errata (VI/EN × 2 thứ tự) sau kiểm AI A/B/trọng tài",
        "n_question_items": "mục trắc nghiệm (mẩu) errata",
    }
    for k, v in s.items():
        numbers.put(f"errata.{k}", v, f"{v:,}".replace(",", "."), notes[k] + " (scripts/analysis/errata_counts.py)")
    print(s)
    return 0


if __name__ == "__main__":
    sys.exit(main())
