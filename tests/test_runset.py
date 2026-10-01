"""Run-set sampling (prereg §2.5, D30): all conflict/indistinguishable/drift atoms + proportional stratified sample."""
from vnsoc.match import runset as R


def _atoms():
    out = []
    for i in range(40):
        out.append({"atom_id": f"A-1_{i:03d}", "guideline": "1/2020", "conflict_status": "conflict" if i < 5 else "concordant"})
    for i in range(60):
        out.append({"atom_id": f"A-2_{i:03d}", "guideline": "2/2021", "conflict_status": "no_counterpart",
                    "superseded": [{"guideline": "9/2010", "values": [{"lo": 1, "hi": 1}]}] if i < 3 else []})
    out.append({"atom_id": "A-3_000", "guideline": "3/2022", "conflict_status": "indistinguishable"})
    return out


def test_allocation_is_proportional_and_capped():
    assert R.allocate({"a": 35, "b": 57}, 46) == {"a": 18, "b": 28}      # 17.5 / 28.5: equal remainders, tie by name
    assert sum(R.allocate({"a": 3, "b": 1000}, 300).values()) == 300
    assert R.allocate({"a": 2}, 300) == {"a": 2}


def test_runset_rule_and_reproducibility():
    rs = R.runset(_atoms())
    assert rs["n_conflict"] == 5 and set(rs["always"]) == {f"A-1_{i:03d}" for i in range(5)} | {f"A-2_{i:03d}" for i in range(3)} | {"A-3_000"}
    assert rs["sample_size"] == 92                    # max(300, 5) capped at the 92 remaining atoms
    assert rs == R.runset(list(reversed(_atoms())))   # input order does not matter (sorted by atom_id)
    small = R.runset(_atoms() + [{"atom_id": f"A-4_{i:04d}", "guideline": "4/2023", "conflict_status": "concordant"} for i in range(1000)])
    assert small["sample_size"] == 300 and 0 < small["fractions"]["4/2023"] < 1
