"""Chunking and stop rule of the exploratory Claude arm (Addendum 4 §6; vnsoc.run.claude_arm)."""
from vnsoc.run.claude_arm import MAX_CHUNK, atom_of, atom_order, next_chunk


def _todo(sizes: dict[str, int]) -> dict[str, list[dict]]:
    return {a: [{"request_id": f"{a}|short|vi|A{i % 4}|m|0"} for i in range(n)] for a, n in sizes.items()}


def test_atom_order_fixed_and_complete():
    ids = [f"A-{i}" for i in range(50)] * 3
    o1, o2 = atom_order(ids), atom_order(reversed(ids))
    assert o1 == o2 and sorted(o1) == sorted(set(ids)) and o1 != sorted(set(ids))


def test_grader_validation_atoms_last():
    ids = [f"A-{i}" for i in range(20)]
    last = frozenset({"A-3", "A-7", "A-11"})
    o = atom_order(ids, last=last)
    assert set(o[-3:]) == last and sorted(o) == sorted(ids)
    assert o[:-3] == [a for a in atom_order([a for a in ids if a not in last]) if a not in last]


def test_atom_of():
    assert atom_of("A-1840_2025-038|short|en|A3|claude_haiku_5_5|0") == "A-1840_2025-038"


def test_chunk_respects_budget_as_prefix():
    order = ["a", "b", "c", "d"]
    todo = _todo({"a": 8, "b": 8, "c": 8, "d": 8})
    ubs = {"a": 1.0, "b": 1.0, "c": 5.0, "d": 1.0}
    atoms, ub = next_chunk(order, todo, ubs, avail=4.0)
    assert atoms == ["a", "b"] and ub == 2.0          # stops at c (does not jump to d): a random-order prefix


def test_chunk_respects_size():
    order = [f"x{i}" for i in range(400)]
    todo = _todo({a: 8 for a in order})
    ubs = {a: 0.01 for a in order}
    atoms, _ = next_chunk(order, todo, ubs, avail=1e6)
    assert sum(len(todo[a]) for a in atoms) <= MAX_CHUNK and len(atoms) == MAX_CHUNK // 8


def test_stop_rule_when_nothing_fits():
    atoms, ub = next_chunk(["a"], _todo({"a": 4}), {"a": 3.0}, avail=2.5)
    assert atoms == [] and ub == 0.0


def test_done_atoms_skipped():
    todo = _todo({"b": 2})
    atoms, _ = next_chunk(["a", "b"], todo, {"a": 9.0, "b": 0.5}, avail=1.0)
    assert atoms == ["b"]


def test_oversized_single_atom_still_sent_alone():
    order = ["big", "small"]
    todo = _todo({"big": MAX_CHUNK + 10, "small": 2})
    atoms, _ = next_chunk(order, todo, {"big": 1.0, "small": 0.1}, avail=10.0)
    assert atoms == ["big"]
