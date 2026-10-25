"""R1.2a tooling (scripts/workflows/grader_validation.py): lot rows hide the grader; kappa; label key."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "workflows"))
import grader_validation as gv  # noqa: E402


def test_lot_rows_strip_think_and_carry_no_grade():
    rec = [{"atom_id": "A-1", "question_id": "A-1|short|vi", "condition": "A1", "language": "vi",
            "raw_output": "<think>x</think>\nĐÁP ÁN: 5 mg", "label": 2}]
    atoms = {"A-1": {"guideline": "g", "page": 1, "value_kind": "num", "unit": "mg", "vn": [{"lo": 5, "hi": 5, "text": "5 mg"}],
                     "foreign": [{"system": "US", "values": [{"text": "10 mg"}]}], "decoy": [{"text": "7 mg"}]}}
    rows = gv.lot_rows(rec, {"A-1|short|vi": {"text": "Liều?"}}, atoms, {"A-1": "conflict"})
    assert rows[0]["answer"] == "ĐÁP ÁN: 5 mg" and rows[0]["row"] == "A-1|short|vi|A1"
    assert "label" not in rows[0] and rows[0]["atom"]["moh"] == ["5 mg"] and rows[0]["stratum"] == "conflict"


def test_kappa_and_key():
    assert gv.kappa([1, 2, 2], [1, 2, 2]) == 1.0
    assert gv.key({"label": "5", "decoy": True}) == (5, True)
