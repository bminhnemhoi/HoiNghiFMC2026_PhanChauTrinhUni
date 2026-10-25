from vnsoc.qgen.splits import assign, stratum, validation_sample


def _atoms():
    out = []
    for i in range(30):
        out.append({"atom_id": f"A-c{i:02d}", "conflict_status": "conflict", "pilot": i == 0})
        out.append({"atom_id": f"A-o{i:02d}", "conflict_status": "no_counterpart"})
    out.append({"atom_id": "A-d00", "conflict_status": "concordant", "superseded": [{"values": []}]})
    out.append({"atom_id": "A-i00", "conflict_status": "indistinguishable"})
    return out


def test_validation_sample_strata_excludes_pilot_and_is_deterministic():
    atoms = _atoms()
    short = {a["atom_id"] for a in atoms}
    v = validation_sample(atoms, short)
    assert len(v["conflict"]) == 20 and "A-c00" not in v["conflict"]
    assert v["drift"] == ["A-d00"] and len(v["other"]) == 20
    assert v == validation_sample(atoms, short)
    assert stratum({"conflict_status": "indistinguishable"}) is None


def test_assign_splits_by_atom_without_pilot_or_validation():
    atoms = _atoms()
    qs = [{"atom_id": a["atom_id"], "format": f, "language": "vi"} for a in atoms for f in ("short", "mcq")]
    out = assign(qs, atoms, {"A-c01"})
    side = {}
    for q in out:
        side.setdefault(q["atom_id"], set()).add(q["split"])
    assert all(len(s) == 1 for s in side.values())
    assert side["A-c00"] == {"unassigned"} and side["A-c01"] == {"unassigned"}
    assert {"ref", "cal", "test"} <= set().union(*side.values())


def test_repeat_sample_excludes_first_sample_atoms():
    atoms = _atoms()
    short = {a["atom_id"] for a in atoms}
    v1 = validation_sample(atoms, short)
    v2 = validation_sample(atoms, short, 20261004, exclude={i for v in v1.values() for i in v})
    assert not (set(v1["conflict"]) & set(v2["conflict"])) and len(v2["conflict"]) == 9   # 29 non-pilot - 20
