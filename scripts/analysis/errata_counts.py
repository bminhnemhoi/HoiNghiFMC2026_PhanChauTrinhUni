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

V1 = ROOT / "data" / "interim" / "errata_atoms_v1.csv"
V2 = ROOT / "data" / "interim" / "errata_atoms_v2.csv"
QUESTIONS = ROOT / "data" / "interim" / "errata_questions_v1.csv"


def _rows(p: Path) -> list[dict]:
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def summary(atoms: list[dict], questions: list[dict], h1: set[str]) -> dict:
    """Counts of the errata list. Membership of the H1 set comes from the analysis frame (build_frame.atom_meta,
    grader-validation atoms excluded), not from the list's own in_h1 column (review M2 round 2, rev-methods#5: the
    column counted a grader-validation atom)."""
    ids = {r["atom_id"] for r in atoms}
    changed = {r["atom_id"] for r in atoms if r.get("status_if_corrected") and
               r.get("status_if_corrected") != r.get("status_frozen")}
    leave = {r["atom_id"] for r in atoms if r.get("status_frozen") == "conflict"
             and r.get("status_if_corrected") not in ("conflict", "", None)}
    to_conc = {r["atom_id"] for r in atoms if r.get("status_frozen") == "conflict"
               and r.get("status_if_corrected") == "concordant"}
    types = Counter(r["error_type"] for r in atoms)
    out = {"n_atoms": len(ids), "n_h1_atoms": len(ids & h1), "n_h1_leave_conflict": len(leave & h1),
           "n_status_changed": len(changed), "n_conflict_to_concordant": len(to_conc), "n_leave_conflict": len(leave),
           "n_dr8": types.get("dr8_crossdoc", 0), "n_range": types.get("range_as_point", 0),
           "n_questions": len(questions), "n_question_items": len({r["atom_id"] for r in questions})}
    for t in ("dr8_samedoc", "foreign_value_wrong", "one_sided_met", "moh_bound_met", "pair_concept", "foreign_encoding"):
        out[f"n_{t}"] = types.get(t, 0)
    return out


def main() -> int:
    from vnsoc.analysis.build_frame import load_frozen

    meta = load_frozen().meta
    h1 = set(meta.index[meta["in_h1"].astype(bool)])
    src = V2 if V2.exists() else V1
    s = summary(_rows(src), _rows(QUESTIONS), h1)
    notes = {
        "n_atoms": f"mẩu errata sau đóng băng ({src.name}; kiểm AI A/B/trọng tài)",
        "n_h1_atoms": "mẩu errata thuộc tập H1 (tính từ khung phân tích, loại mẩu kiểm bộ chấm)",
        "n_h1_leave_conflict": "mẩu errata thuộc tập H1 rời trạng thái conflict nếu áp errata",
        "n_status_changed": "mẩu errata mà trạng thái tính lại khác trạng thái đóng băng",
        "n_conflict_to_concordant": "mẩu conflict thành concordant nếu áp errata",
        "n_leave_conflict": "mẩu conflict rời trạng thái conflict nếu áp errata (concordant, no_counterpart...)",
        "n_dr8": "errata loại DR8 giữa các văn bản Bộ Y tế hiện hành",
        "n_range": "errata loại khoảng bị mã hóa thành điểm",
        "n_questions": "câu trắc nghiệm errata (VI/EN × 2 thứ tự) sau kiểm AI A/B/trọng tài",
        "n_question_items": "mục trắc nghiệm (mẩu) errata",
        "n_dr8_samedoc": "errata: giá trị nước ngoài được chính văn bản Bộ Y tế (trang khác) chấp nhận",
        "n_foreign_value_wrong": "errata: giá trị nước ngoài không phải câu trả lời của nguồn cho câu hỏi này",
        "n_one_sided_met": "errata: giá trị nước ngoài là mức tối thiểu một phía mà giá trị Bộ Y tế đáp ứng",
        "n_pair_concept": "errata: cặp so khác khái niệm lâm sàng (kiểm cặp partial)",
        "n_moh_bound_met": "errata (vòng 2b): giá trị nước ngoài nằm trong giới hạn một phía của Bộ Y tế (liều/thời gian/lịch)",
        "n_foreign_encoding": "errata: bản ghi nước ngoài mã hóa sai chiều (mức trần thành mức sàn); trạng thái không đổi",
    }
    for k, v in s.items():
        numbers.put(f"errata.{k}", v, f"{v:,}".replace(",", "."), notes[k] + " (scripts/analysis/errata_counts.py)")
    print(s)
    return 0


if __name__ == "__main__":
    sys.exit(main())
