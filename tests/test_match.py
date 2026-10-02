"""T3.3 invariants of the matched atom set (unit fixtures + checks on data/interim/atoms_matched.jsonl when it exists):
tolerance and conflict_status always come from vnsoc.grade; a decoy never makes an atom indistinguishable or equals a
recorded value; every attached foreign value passed the compatibility filter; restates / internal-conflict atoms are
not confirmatory."""
import json
from pathlib import Path

import pytest

from vnsoc.match.summary import eligible, finalize_all, summary_rows

ROOT = Path(__file__).resolve().parents[1]
MATCHED = ROOT / "data" / "interim" / "atoms_matched.jsonl"


def _atom(aid, vn, foreign, decoy=None, **kw):
    a = {"atom_id": aid, "guideline": "1/2026", "slot_type": "dose", "value_kind": "num", "unit": "mg",
         "vn": [{"lo": vn, "hi": vn, "unit": "mg"}],
         "foreign": [{"system": "US", "record_id": "F-x", "values": [{"lo": f, "hi": f, "unit": "mg"}]} for f in foreign],
         "superseded": [], "decoy": decoy or [], "tolerance": 999, "conflict_status": "hand-set"}
    a.update(kw)
    return a


def test_status_and_tolerance_are_recomputed_never_hand_set():
    out = finalize_all([_atom("A-1", 10, [20]), _atom("A-2", 10, [10]), _atom("A-3", 10, [])])
    assert [a["conflict_status"] for a in out] == ["conflict", "concordant", "no_counterpart"]
    assert out[0]["tolerance"] == 5.0 and out[0]["k_foreign"] == 1 and out[0]["family_id"]
    assert out[1]["family_id"] is None and out[1]["k_foreign"] == 0


def test_restates_and_internal_conflict_are_not_confirmatory():
    assert eligible(_atom("A", 1, []))
    assert not eligible(_atom("A", 1, [], extraction={"restates": {"atom_id": "A-0"}}))
    assert not eligible(_atom("A", 1, [], extraction={"internal_conflict": {"pages": [1, 2]}}))


def test_summary_counts_families_of_eligible_conflicts():
    atoms = finalize_all([_atom("A-1", 10, [20]), _atom("A-2", 10, [20]), _atom("A-3", 30, [50]),
                          _atom("A-4", 10, [20], extraction={"restates": {"atom_id": "A-1"}}), _atom("A-5", 10, [10])])
    allr = next(r for r in summary_rows(atoms, {"1/2026": "g"}) if r["dimension"] == "all")
    assert (allr["conflict"], allr["conflict_eligible"], allr["families"], allr["concordant"]) == (4, 3, 2, 1)


@pytest.mark.skipif(not MATCHED.exists(), reason="atoms_matched.jsonl not built yet (T3.3 close-out)")
def test_matched_file_invariants():
    from vnsoc.grade import compute_tolerance, conflict_status
    from vnsoc.match.decoys import check_decoy

    atoms = [json.loads(x) for x in MATCHED.read_text(encoding="utf-8").splitlines() if x.strip()]
    assert len(atoms) >= 500
    for a in atoms:
        assert a["conflict_status"] == conflict_status(a), a["atom_id"]
        assert abs(float(a["tolerance"]) - compute_tolerance(a)) < 1e-9, a["atom_id"]
        if a.get("decoy"):
            assert check_decoy(a) == [], a["atom_id"]
            b = dict(a, decoy=[])
            b["tolerance"] = compute_tolerance(b)
            if conflict_status(b) == "conflict":                 # the decoy never turns a conflict indistinguishable
                assert a["conflict_status"] == "conflict", a["atom_id"]
        if a["conflict_status"] == "conflict":
            assert a.get("family_id") and a.get("k_foreign", 0) >= 1, a["atom_id"]
