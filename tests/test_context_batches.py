"""Merge of the two context-enrichment passes (scripts/workflows/context_batches.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "workflows"))
import context_batches as cb  # noqa: E402


def _nb(page, v):
    return {"context": "c", "page": page, "span": "s", "values": [{"lo": v, "hi": v, "unit": "mg"}]}


def test_merge_union_and_referee():
    atom = {"atom_id": "A-1", "value_kind": "num"}
    ok = lambda atom, row: [] if all(nb["page"] != 99 for nb in row.get("moh_neighbour") or []) else ["span"]  # noqa: E731
    a = {"moh_neighbour": [_nb(3, 5)], "required_terms": {"age": {"vi": ["trẻ"], "en": ["child"]}}, "acuity": "high"}
    b = {"moh_neighbour": [_nb(3, 5), _nb(4, 7), _nb(99, 1)], "required_terms": {"age": {"vi": ["trẻ em"], "en": []}},
         "acuity": "high"}
    m, notes = cb.merge_row(atom, a, b, None, ok)
    assert [nb["page"] for nb in m["moh_neighbour"]] == [3, 4] and notes          # B's unverified neighbour dropped
    assert m["required_terms"]["age"]["vi"] == ["trẻ", "trẻ em"] and m["acuity"] == "high"
    m2, n2 = cb.merge_row(atom, a, dict(b, acuity="not_high"), None, ok)
    assert m2 is None and "trọng tài" in n2[-1]
    m3, _ = cb.merge_row(atom, a, dict(b, acuity="not_high"), {"acuity": "not_high"}, ok)
    assert m3["acuity"] == "not_high"
