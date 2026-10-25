"""Regeneration of implausible decoys (vnsoc.match.decoy_regen, D53)."""
from vnsoc.match import decoy_regen as R


def _atom(decoy, **kw):
    a = {"atom_id": "A-1", "value_kind": "num", "unit": "mg", "slot_type": "dose", "conflict_status": "conflict",
         "vn": [{"lo": 10, "hi": 10, "unit": "mg"}],
         "foreign": [{"system": "US", "record_id": "F-1", "values": [{"lo": 20, "hi": 20, "unit": "mg"}]}],
         "superseded": [], "decoy": decoy, "tolerance": 0.0, "extraction": {}}
    a.update(kw)
    return a


def test_apply_only_while_the_rated_decoy_is_current(monkeypatch):
    import vnsoc.match.decoys as D

    monkeypatch.setattr(D, "check_decoy", lambda a: [])
    old, new = [{"lo": 0.3, "hi": 0.3, "unit": "mg"}], [{"lo": 30, "hi": 30, "unit": "mg"}]
    regen = {"A-1": {"atom_id": "A-1", "from_decoy": old, "decoy": new, "rule": "rounded", "round": 1}}
    out = R.apply(_atom(old, decoy_plausible=False), regen)
    assert out["decoy"] == new and out["decoy_rule"] == "rounded" and out["decoy_plausible"] is None
    other = [{"lo": 5, "hi": 5, "unit": "mg"}]
    assert R.apply(_atom(other), regen)["decoy"] == other                      # stale row: not used
    failed = {"A-1": dict(regen["A-1"], decoy=[], rule="không tạo lại được")}
    out2 = R.apply(_atom(old), failed)
    assert out2["decoy"] == [] and out2["extraction"]["decoy_rule"].startswith("none")


def test_second_implausible_rating_gives_no_decoy(monkeypatch):
    import vnsoc.match.atom_flags as AF

    monkeypatch.setattr(AF, "regenerate_decoy", lambda a, pool: ({"lo": 30, "hi": 30, "unit": "mg"}, "rounded"))
    d1, d2 = [{"lo": 0.3, "hi": 0.3, "unit": "mg"}], [{"lo": 30, "hi": 30, "unit": "mg"}]
    rows = R.run([_atom(d1, decoy_plausible=False), _atom(d1, atom_id="A-2", decoy_plausible=True)], {})
    assert [r["atom_id"] for r in rows] == ["A-1"] and rows[0]["decoy"] == d2 and rows[0]["round"] == 1
    again = R.run([_atom(d2, decoy_plausible=False)], {"A-1": rows[0]})
    assert again[0]["decoy"] == [] and again[0]["round"] == 2



def test_rounds_are_applied_in_order(monkeypatch):
    """Round 2 starts from the decoy round 1 produced: a second implausible rating removes the decoy (D53)."""
    import vnsoc.match.decoys as D

    monkeypatch.setattr(D, "check_decoy", lambda a: [])
    d0, d1 = [{"lo": 0.3, "hi": 0.3, "unit": "mg"}], [{"lo": 30, "hi": 30, "unit": "mg"}]
    rows = [{"atom_id": "A-1", "from_decoy": d0, "decoy": d1, "rule": "rounded", "round": 1},
            {"atom_id": "A-1", "from_decoy": d1, "decoy": [], "rule": "không tạo lại lần nữa", "round": 2}]
    assert R.apply(_atom(d0), {"A-1": rows[:1]})["decoy"] == d1
    out = R.apply(_atom(d0), {"A-1": rows})
    assert out["decoy"] == [] and out["extraction"]["decoy_rule"].startswith("none")
