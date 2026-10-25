"""T4.1 tooling (scripts/workflows/question_batches.py): batch split never mixes guidelines; AI audit application."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "workflows"))
import question_batches as qb  # noqa: E402


def test_split_keeps_guidelines_apart_and_balances():
    atoms = [{"atom_id": f"A-{g}-{i:03d}", "guideline": g} for g in ("x", "y") for i in range(45 if g == "x" else 10)]
    parts = qb.split(atoms, 40)
    assert [len(p) for p in parts] == [23, 22, 10]
    assert all(len({a["guideline"] for a in p}) == 1 for p in parts)


def test_apply_audit_marks_pass_removes_fail_and_drops_failed_passage():
    qs = [{"question_id": f"A-1|{f}|vi", "atom_id": "A-1", "format": f, "ambiguity_check": "pending",
           "oracle_passage_id": "A-1#A3" if f == "short" else None} for f in ("short", "vignette")]
    qs += [{"question_id": "A-2|short|vi", "atom_id": "A-2", "format": "short", "ambiguity_check": "n/a",
            "oracle_passage_id": "A-2#A3"}]
    amb = {"A-1": {"short_unambiguous": "pass", "vignette_unambiguous": "fail", "population": "pass", "reason": "x"}}
    pas = {"A-2#A3": {"verdict": "fail"}}
    kept, gone = qb.apply_audit(qs, amb, pas, {})
    assert [q["question_id"] for q in kept] == ["A-1|short|vi", "A-2|short|vi"]
    assert kept[0]["ambiguity_check"] == "pass" and kept[1]["oracle_passage_id"] is None
    assert gone == [{"question_id": "A-1|vignette|vi", "reason": "ambiguity: x"}]


def test_apply_audit_removes_both_languages_of_a_failed_vignette():
    qs = [{"question_id": f"A-1|vignette|{lg}", "atom_id": "A-1", "format": "vignette", "ambiguity_check": "n/a",
           "oracle_passage_id": None} for lg in ("vi", "en")]
    kept, gone = qb.apply_audit(qs, {}, {}, {"A-1|vignette|vi": {"verdict": "fail", "reason": "r"}})
    assert kept == [] and len(gone) == 2
