"""Audit actions (scripts/workflows/audit_actions.py): validation and the context-pass rule."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "workflows"))
import audit_actions as aa  # noqa: E402


def _final(v="fail", fp="fail", pop="pass"):
    return {"verdict": v, "disease": "pass", "population": pop, "intervention": "pass", "conditions": "pass",
            "foreign_population": fp}


def test_validate_and_pass_rule():
    atoms = {"A-1": {"atom_id": "A-1", "foreign": [{"record_id": "F-1"}, {"record_id": "F-2"}]},
             "A-2": {"atom_id": "A-2", "foreign": [{"record_id": "F-3"}]}}
    final = {"A-1": _final(), "A-2": _final(pop="fail"), "A-3": _final(v="pass", fp="pass")}
    rows = [{"atom_id": "A-1", "actions": [{"type": "veto_pair", "record_id": "F-1", "why": "khác bước"}]},
            {"atom_id": "A-2", "actions": [{"type": "remove_atom", "why": "thiếu điều kiện mục cha"},
                                            {"type": "veto_pair", "record_id": "F-3", "why": "x"}]},
            {"atom_id": "A-1", "actions": [{"type": "veto_pair", "record_id": "F-9", "why": "x"}]},
            {"atom_id": "A-3", "actions": [{"type": "veto_pair", "record_id": "F-1", "why": "x"}]},
            {"atom_id": "A-1", "actions": [{"type": "drop", "record_id": "F-1", "why": "x"}]}]
    ok, probs = aa.validate(rows, atoms, final)
    assert [r["atom_id"] for r in ok] == ["A-1"] and len(probs) == 4
    acts = ok[0]["actions"]
    assert aa.passes(final["A-1"], acts, atoms["A-1"])                       # only foreign_population failed, vetoed
    assert not aa.passes(final["A-1"], [], atoms["A-1"])                     # nothing vetoed: not passed
    assert not aa.passes(final["A-2"], acts, atoms["A-2"])                   # an atom-level check failed
    assert aa.passes(final["A-3"], [], {})
