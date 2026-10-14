"""AI double adjudication helpers (scripts/workflows/adjudication.py): kappa, referee routing, final verdicts."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("adjudication", ROOT / "scripts" / "workflows" / "adjudication.py")
adj = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adj)


def _row(aid, verdict, **checks):
    r = {"atom_id": aid, "verdict": verdict, "reason": "", "decoy_plausible": checks.pop("decoy", "true")}
    r.update({c: checks.get(c, "pass" if verdict == "pass" else "fail") for c in adj.CHECKS})
    return r


def test_kappa_matches_hand_computation():
    assert adj.kappa(["pass", "pass", "fail", "fail"], ["pass", "pass", "fail", "fail"]) == 1.0
    # po = 0.5, pe = 0.5 -> 0
    assert adj.kappa(["pass", "pass", "fail", "fail"], ["pass", "fail", "pass", "fail"]) == 0.0
    assert adj.kappa(["pass", "pass"], ["pass", "pass"]) is None          # pe = 1: undefined
    assert adj.kappa([], []) is None


def test_disagreements_and_unsure_go_to_the_referee():
    A = {"a1": _row("a1", "pass"), "a2": _row("a2", "fail"), "a3": _row("a3", "unsure"), "a4": _row("a4", "pass")}
    B = {"a1": _row("a1", "pass"), "a2": _row("a2", "pass"), "a3": _row("a3", "unsure"), "a4": _row("a4", "pass")}
    rep, to_ref = adj.agreement(A, B)
    assert to_ref == ["a2", "a3"] and rep["agree_verdict"] == 3 and rep["n_both"] == 4
    rows, missing = adj.final(A, B, {"a2": _row("a2", "fail")})
    assert missing == ["a3"]
    got = {r["atom_id"]: (r["verdict"], r["source"]) for r in rows}
    assert got == {"a1": ("pass", "A=B"), "a2": ("fail", "referee"), "a4": ("pass", "A=B")}


def test_batches_hold_only_conflict_atoms(tmp_path):
    atoms = [{"atom_id": f"A-{i}", "conflict_status": "conflict" if i % 2 else "concordant", "vn": [], "foreign": []}
             for i in range(10)]
    files = adj.write_batches(atoms, tmp_path, size=2)
    assert len(files) == 3 and files[0].name == "conf__01.jsonl"
    ids = [l.split('"atom_id": "')[1].split('"')[0] for f in files for l in f.read_text(encoding="utf-8").splitlines()]
    assert ids == ["A-1", "A-3", "A-5", "A-7", "A-9"]



def test_batches_by_value_kind_wave_and_no_overwrite(tmp_path):
    """A wave of num/bp atoms (decoys final by rule) gets its own prefix; a second run with the same prefix is refused."""
    import pytest

    atoms = [{"atom_id": f"A-{i}", "conflict_status": "conflict", "value_kind": k, "vn": [], "foreign": []}
             for i, k in enumerate(["num", "drugs", "bp", "cat", "num"])]
    files = adj.write_batches(atoms, tmp_path, size=10, prefix="confnum", kinds={"num", "bp"})
    assert [f.name for f in files] == ["confnum__01.jsonl"] and len(files[0].read_text(encoding="utf-8").splitlines()) == 3
    with pytest.raises(SystemExit):
        adj.write_batches(atoms, tmp_path, size=10, prefix="confnum", kinds={"num", "bp"})
    assert adj.write_batches(atoms, tmp_path, size=10, prefix="confcat", kinds={"drugs", "cat"})[0].name == "confcat__01.jsonl"

def test_decoy_plausibility_disagreement_goes_to_the_referee():
    A = {"a1": _row("a1", "pass", decoy="true"), "a2": _row("a2", "pass", decoy="na")}
    B = {"a1": _row("a1", "pass", decoy="false"), "a2": _row("a2", "pass", decoy="na")}
    rep, to_ref = adj.agreement(A, B)
    assert to_ref == ["a1"] and rep["kappa_decoy_plausible"] == 0.3333     # po 0.5, pe 0.25
    rows, missing = adj.final(A, B, {})
    assert missing == ["a1"] and [r["atom_id"] for r in rows] == ["a2"]


def test_referee_batches_per_wave_never_rewrite_started_batches(tmp_path):
    """Referee batches are named per wave and never deleted or rewritten; a re-run adds only atoms in no batch yet and
    not decided by the referee."""
    import json

    (tmp_path / "confnum__01.jsonl").write_text("".join(json.dumps({"atom_id": f"a{i}"}) + "\n" for i in range(3)),
                                                encoding="utf-8")
    (tmp_path / "confcat__01.jsonl").write_text(json.dumps({"atom_id": "c0"}) + "\n", encoding="utf-8")
    f1 = adj.referee_batches(["a0", "a1", "c0"], tmp_path, "confnum", set(), size=1)
    assert [f.name for f in f1] == ["referee_confnum__01.jsonl", "referee_confnum__02.jsonl"]   # c0 is another wave
    before = (tmp_path / "referee_confnum__02.jsonl").read_text(encoding="utf-8")
    f2 = adj.referee_batches(["a0", "a1", "a2"], tmp_path, "confnum", {"a0"}, size=1)
    assert [f.name for f in f2] == ["referee_confnum__03.jsonl"]
    assert (tmp_path / "referee_confnum__02.jsonl").read_text(encoding="utf-8") == before
    assert "a2" in (tmp_path / "referee_confnum__03.jsonl").read_text(encoding="utf-8")
    assert adj.referee_batches(["a0", "a1", "a2"], tmp_path, "confnum", {"a0"}, size=1) == []
