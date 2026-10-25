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
    assert out[0]["tolerance"] == 5.0 and out[0]["k_foreign"] == 1 and out[0]["conflict_family"]
    assert out[1]["conflict_family"] is None and out[1]["k_foreign"] == 0
    assert "family_id" not in out[0]                     # the schema field is conflict_family (vnsoc.schemas.Atom)



def test_valid_from_upper_bound_fills_only_missing_dates():
    """A document whose PDF carries no signing date gets the evidenced upper bound of configs/valid_from_bounds.yaml,
    with its basis; a date read from the document is never overridden (D50)."""
    bounds = {"1/2026": {"valid_from": "2026-01-22", "basis": "cận trên:  ngày đăng"}}
    out = finalize_all([_atom("A-1", 10, [20]), _atom("A-2", 10, [20], valid_from="2026-01-05")], bounds)
    assert out[0]["valid_from"] == "2026-01-22" and out[0]["extraction"]["valid_from_basis"] == "cận trên: ngày đăng"
    assert out[1]["valid_from"] == "2026-01-05" and "valid_from_basis" not in (out[1].get("extraction") or {})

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
            assert a.get("conflict_family") and a.get("k_foreign", 0) >= 1, a["atom_id"]


def test_sensitivity_flags_pilot_refound_as_another_recommendation():
    """The registered split (reachable / store gap / other kind) is unchanged; a pilot atom re-found as a main atom of
    the same kind with no MoH value in common (P-dm-08: 5,1 mmol/L in pregnancy vs the non-pregnant 126 mg/dL atom) is
    flagged refind_mismatch, and recall over reachable items is also reported without such rows (D47)."""
    from vnsoc.match.sensitivity import measure

    f = [{"system": "US", "values": [{"lo": 5.1, "hi": 5.1, "unit": "mmol/L", "cmp": ">="}]}]
    pilot_ok = {"atom_id": "P-1", "value_kind": "num", "vn": [{"lo": 5.1, "hi": 5.1, "unit": "mmol/L", "cmp": ">="}],
                "foreign": f}
    pilot_bad = dict(pilot_ok, atom_id="P-2")
    mains = {"A-1": {"atom_id": "A-1", "value_kind": "num", "vn": [{"lo": 5.1, "hi": 5.1, "unit": "mmol/L", "cmp": ">="}]},
             "A-2": {"atom_id": "A-2", "value_kind": "num", "vn": [{"lo": 7.0, "hi": 7.0, "unit": "mmol/L", "cmp": ">="}]}}
    reach = {"A-1": [("US", {"lo": 5.1, "hi": 5.1, "unit": "mmol/L", "cmp": ">="})],
             "A-2": [("US", {"lo": 5.1, "hi": 5.1, "unit": "mmol/L", "cmp": ">="})]}
    offered = {"A-1": reach["A-1"], "A-2": []}                         # the reviewer rightly refused the A-2 pair
    out = measure([pilot_ok, pilot_bad], mains, {"P-1": "A-1", "P-2": "A-2"}, offered, reach)
    assert out["items_reachable"] == 2 and out["items_recovered"] == 1 and out["recall_reachable"] == 0.5   # registered
    assert out["items_refind_mismatch"] == 1 and out["items_reachable_refind_mismatch"] == 1
    assert out["recall_reachable_excl_refind_mismatch"] == 1.0
    assert [r.get("refind_mismatch", False) for r in out["rows"]] == [False, True]


def test_audit_removes_atoms_and_rates_only_the_rated_decoy():
    """After the AI context check: removed atoms leave the set; passed atoms get context_checked = pass and the decoy
    rating only when the current decoy is the rated one (D51)."""
    from vnsoc.match.summary import apply_audit

    d1, d2 = [{"lo": 30, "hi": 30, "unit": "mg"}], [{"lo": 40, "hi": 40, "unit": "mg"}]
    atoms = [_atom("A-1", 10, [20], decoy=d1), _atom("A-2", 10, [20], decoy=d2), _atom("A-3", 10, [20])]
    cpass = {"A-1": {"decoy_plausible": "false", "decoy_reason": "TC2", "rated_decoy": d1},
             "A-2": {"decoy_plausible": "true", "rated_decoy": d1}}             # A-2's decoy changed since rating
    kept, gone = apply_audit(atoms, {"A-3"}, cpass)
    assert [a["atom_id"] for a in gone] == ["A-3"] and [a["atom_id"] for a in kept] == ["A-1", "A-2"]
    assert kept[0]["context_checked"] == "pass" and kept[0]["decoy_plausible"] is False
    assert kept[1]["context_checked"] == "pass" and kept[1]["decoy_plausible"] is None
    rerated, _ = apply_audit(atoms, {"A-3"}, cpass, [{"atom_id": "A-2", "decoy": d2, "plausible": "true", "reason": "ok"}])
    assert rerated[1]["decoy_plausible"] is True and rerated[1]["decoy_plausible_reason"] == "ok"


def test_span_verified_set_by_code_only_when_missing():
    """summary sets span_verified from the code check for atoms whose parts did not record it; a recorded True stays."""
    calls = []

    def verify(a):
        calls.append(a["atom_id"])
        return {"ok": a["atom_id"] == "A-1"}

    out = finalize_all([_atom("A-1", 10, [20]), _atom("A-2", 10, [20]), _atom("A-3", 10, [20], span_verified=True)],
                       verify=verify)
    assert [a["span_verified"] for a in out] == [True, False, True] and calls == ["A-1", "A-2"]
    assert out[0]["extraction"]["span_verified_by"] == "summary"


def test_mark_pilot_flags_refound_main_atoms():
    from vnsoc.match.summary import mark_pilot

    atoms = [{"atom_id": "A-1"}, {"atom_id": "A-2", "extraction": {"x": 1}}]
    pilots = [{"atom_id": "P-a", "seed_row": 6}, {"atom_id": "P-b", "seed_row": 1}, {"atom_id": "P-c"}]
    out = mark_pilot(atoms, {"P-a": "A-2", "P-b": "A-2", "P-c": "A-9"}, pilots)
    assert out[0] == {"atom_id": "A-1"}
    assert out[1]["pilot"] is True and out[1]["seed_row"] == 1
    assert out[1]["extraction"] == {"x": 1, "pilot_ids": ["P-a", "P-b"], "seed_rows": [1, 6]}
