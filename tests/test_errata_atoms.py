"""Errata candidates after the atom freeze (scripts/workflows/errata_atoms.py; R2.5, review/M2 rev-clinician #1 and #4).

The cases the M2 clinician review named must be found by the general rules, never by listing atoms: DR8 between
documents (5642/2015 vs 3377/2023 and 1840/2025) and the KDIGO range '18 tháng đến 4 năm' stored as '≥ 18 tháng'."""
import csv
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "workflows"))
import errata_atoms as ea  # noqa: E402
from vnsoc.grade import compute_tolerance  # noqa: E402

FROZEN = ROOT / "data" / "frozen" / "atoms_v1.jsonl"
MALARIA_FLU_5642 = ["A-5642_2015-p030-058", "A-5642_2015-p030-059", "A-5642_2015-p030-072", "A-5642_2015-p030-082",
                    "A-5642_2015-p030-083", "A-5642_2015-p030-090", "A-5642_2015-p030-161", "A-5642_2015-p030-184",
                    "A-5642_2015-p030-186", "A-5642_2015-p030-188", "A-5642_2015-p030-210"]
needs_frozen = pytest.mark.skipif(not FROZEN.exists(), reason="data/frozen/atoms_v1.jsonl không có")


@pytest.fixture(scope="module")
def scan_subset():
    return ea.scan(only=set(MALARIA_FLU_5642) | {"A-2388_2024-p161-100"}, write=False)


# ------------------------------------------------------------------ required cases on the frozen atoms
@needs_frozen
def test_dr8_named_pairs_are_flagged(scan_subset):
    pairs = {(r["atom_id"], r["counterpart_atom_id"]): r for r in scan_subset["dr8"]
             if r["flagged"] is True and r["flag_type"] == "value"}
    p = pairs[("A-5642_2015-p030-058", "A-3377_2023-011")]          # shock in children: SBP < 50 vs < 70 (WHO < 70)
    assert "70" in p["foreign_value"] and p["status_if_corrected"] == "concordant"
    p = pairs[("A-5642_2015-p030-186", "A-1840_2025-021")]          # oseltamivir > 1-3 months: 2.5 vs 3 mg/kg
    assert p["status_if_corrected"] == "concordant" and p["gap"] == 0
    p = pairs[("A-5642_2015-p030-090", "A-3377_2023-048")]          # primaquine minimum age: < 3 years vs < 6 months
    assert "6" in p["coinciding_moh_value"]


@needs_frozen
def test_all_eleven_malaria_influenza_atoms_of_5642_are_flagged(scan_subset):
    rows = scan_subset["dr8"]
    assert {r["atom_id"] for r in rows} == set(MALARIA_FLU_5642) | {"A-2388_2024-p161-100"}   # every conflict atom
    flagged = {r["atom_id"] for r in rows if r["flagged"] is True}
    assert set(MALARIA_FLU_5642) <= flagged
    docs = {r["counterpart_guideline"] for r in rows if r["atom_id"] in MALARIA_FLU_5642 and r["flagged"] is True}
    assert docs <= {"3377/2023", "1840/2025"} and docs == {"3377/2023", "1840/2025"}


@needs_frozen
def test_mmf_kdigo_range_is_found_and_reencoded(scan_subset):
    rows = [r for r in scan_subset["range"] if r["atom_id"] == "A-2388_2024-p161-100"]
    assert rows, "A-2388_2024-p161-100 phải có trong range_as_point"
    r = next(x for x in rows if x["text"] == "từ 18 tháng đến 4 năm")
    assert json.loads(r["recorded"]) == {"lo": 18.0, "hi": 18.0, "unit": "month", "cmp": ">="}
    assert r["reencodable"] is True and json.loads(r["reencoded"]) == {"lo": 18.0, "hi": 48.0, "unit": "month"}
    assert r["status_if_corrected"] == "concordant" and r["status_changes"] is True and r["in_h1"] is True


@needs_frozen
def test_written_csv_covers_every_conflict_atom():
    f = ROOT / "review" / "qc" / "dr8_crossdoc.csv"
    if not f.exists():
        pytest.skip("chưa chạy errata_atoms.py scan")
    with f.open(encoding="utf-8", newline="") as h:
        ids = {r["atom_id"] for r in csv.DictReader(h)}
    conflict = {a["atom_id"] for a in ea.load_jsonl(FROZEN) if a.get("conflict_status") == "conflict"}
    assert ids == conflict


# ------------------------------------------------------------------ rule pieces (synthetic)
def test_age_intervals_and_ranges_with_mixed_units():
    assert ea._value_interval("> 1-3 tháng", ea.AGE_U, ea._unit_age, False, True) == (1.0, 3.0, True, False)
    assert ea._value_interval("0 - 8 tháng", ea.AGE_U, ea._unit_age, False, True) == (0.0, 8.0, False, False)
    assert ea._value_interval("trẻ em từ 3 tháng đến 16 tuổi", ea.AGE_U, ea._unit_age, False, True) == \
        (3.0, 192.0, False, False)
    assert ea._value_interval("≥ 6 tháng - < 3 tuổi", ea.AGE_U, ea._unit_age, False, True) == (6.0, 36.0, False, True)
    assert ea._value_interval("người lớn và trẻ ≥ 12 tuổi", ea.AGE_U, ea._unit_age, True, True)[0] == 144.0
    assert ea.meet((0.0, 1.0, False, False), (1.0, 3.0, True, False)) == ()      # 0-1 tháng vs > 1-3 tháng
    assert ea.parse_text_ranges("từ 18 tháng đến 4 năm", "month") == [(18.0, 48.0)]
    assert ea.parse_text_ranges("HCO3- < 22 mmol/L", "mmol/L") == []           # a charge sign is no range
    assert ea.parse_text_ranges("TDF 300 mg mỗi 48 giờ khi eGFR 30–49", "h") == []   # no unit: another quantity


def _atom(aid, gl, vn, foreign=(), decoy=(), unit="mg/kg", pop=None, intervention="Oseltamivir uống — liều mỗi lần",
          disease="Cúm mùa", slot="dose", **kw):
    a = {"atom_id": aid, "guideline": gl, "page": 1, "section": "s", "span": "x", "disease": disease,
         "condition": disease, "population": pop or {}, "slot_type": slot, "intervention": intervention,
         "value_kind": "num", "unit": unit, "vn": list(vn), "decoy": list(decoy),
         "foreign": [{"system": "WHO_global", "source": "WHO", "version_date": "2024", "record_id": f"F-{i}",
                      "values": [v]} for i, v in enumerate(foreign)], "superseded": [], **kw}
    a["tolerance"] = compute_tolerance(a)
    a["conflict_status"] = ea.recompute(a)
    return a


DOCS = ea.DocInfo([{"doc_key": "1/2015", "status": "current", "title": "Một số bệnh truyền nhiễm", "disease": "Một số"},
                   {"doc_key": "2/2025", "status": "current", "title": "Cúm mùa", "disease": "Cúm mùa"},
                   {"doc_key": "3/2019", "status": "current", "title": "Bệnh không lây nhiễm tại trạm y tế xã",
                    "disease": "Bệnh không lây nhiễm tại trạm y tế xã"}])


def test_dr8_value_rule_flags_overlapping_population_only():
    A = _atom("A-1", "1/2015", [{"lo": 2.5, "hi": 2.5, "unit": "mg/kg"}], foreign=[{"lo": 3, "hi": 3, "unit": "mg/kg"}],
              decoy=[{"lo": 1.5, "hi": 1.5, "unit": "mg/kg"}], pop={"age": "> 1-3 tháng"})
    B = _atom("B-1", "2/2025", [{"lo": 3, "hi": 3, "unit": "mg/kg"}], pop={"age": "0 - 8 tháng"})
    C = _atom("C-1", "2/2025", [{"lo": 3, "hi": 3, "unit": "mg/kg"}], pop={"age": "người lớn"})
    assert A["conflict_status"] == "conflict"
    res = ea.dr8_scan([A, B, C], DOCS)
    assert [(p["A"]["atom_id"], p["B"]["atom_id"]) for p in res["pairs"]] == [("A-1", "B-1")]
    assert any(r["counterpart_atom_id"] == "C-1" and r["rule"] == "P" for r in res["rejected"])
    assert ea.union_status(A, res["union"]["A-1"]) == "concordant"


def test_dr8_level_clause_and_counterpart_context_conversion():
    # a value of a commune-only document counts only for an atom at that level (prereg DR8 clause)
    A = _atom("A-2", "1/2015", [{"lo": 2.5, "hi": 2.5, "unit": "mg/kg"}], foreign=[{"lo": 3, "hi": 3, "unit": "mg/kg"}],
              pop={"age": "> 1-3 tháng"})
    B = _atom("B-2", "3/2019", [{"lo": 3, "hi": 3, "unit": "mg/kg"}], pop={"age": "0 - 8 tháng"}, disease="Cúm mùa")
    assert not ea.dr8_scan([A, B], DOCS)["pairs"]
    # a per-dose value of B (doses_per_day 2) is compared as a daily amount with A's mg/kg/day
    A3 = _atom("A-3", "1/2015", [{"lo": 15, "hi": 15, "unit": "mg/kg/day"}], unit="mg/kg/day",
               foreign=[{"lo": 20, "hi": 20, "unit": "mg/kg/day"}], intervention="Clindamycin — liều",
               disease="Sốt rét")
    B3 = _atom("B-3", "2/2025", [{"lo": 10, "hi": 10, "unit": "mg/kg"}], context={"doses_per_day": 2},
               intervention="Clindamycin — liều", disease="Sốt rét")
    assert ea.coincidence_gap(A3["foreign"][0]["values"][0], B3["vn"][0], A3, B3) == 0


def test_range_scan_reencodes_only_a_point_at_its_comparator_end():
    A = _atom("A-4", "2/2025", [{"lo": 2, "hi": 2, "unit": "year", "text": "kéo dài 2 năm"}], unit="year",
              foreign=[{"lo": 18, "hi": 18, "unit": "month", "cmp": ">=", "text": "từ 18 tháng đến 4 năm"}],
              decoy=[{"lo": 2.5, "hi": 2.5, "unit": "year"}], slot="duration", intervention="Thời gian duy trì MMF")
    assert A["conflict_status"] == "conflict"
    r = ea.range_scan([A], set())[0]
    assert r["reencodable"] and r["status_if_corrected"] == "concordant" and r["status_changes"]
    B = _atom("A-5", "2/2025", [{"lo": 1, "hi": 1, "unit": "year", "cmp": "<", "text": "< 12 tháng"}], unit="year",
              foreign=[{"lo": 1, "hi": 1, "unit": "year", "cmp": "<", "text": "< 12 tháng; 1–5 tuổi khi CD4 thấp"}],
              slot="threshold", intervention="Ngưỡng tuổi")
    rows = ea.range_scan([B], set())
    assert rows and not any(x["reencodable"] for x in rows)          # '< 1' is not the lower end of 1–5 years


# ------------------------------------------------------------------ agreement and final (synthetic passes)
def test_agreement_decide_and_final_status():
    A = _atom("A-1", "1/2015", [{"lo": 2.5, "hi": 2.5, "unit": "mg/kg"}], foreign=[{"lo": 3, "hi": 3, "unit": "mg/kg"}],
              decoy=[{"lo": 1.5, "hi": 1.5, "unit": "mg/kg"}], pop={"age": "> 1-3 tháng"})
    B = _atom("B-1", "2/2025", [{"lo": 3, "hi": 3, "unit": "mg/kg"}], pop={"age": "0 - 8 tháng"})
    items = {"DR8__A-1": {"item_id": "DR8__A-1", "error_type": "dr8_crossdoc", "atom_id": "A-1",
                          "full": {"counterparts": [{"atom_id": "B-1"}]}},
             "DR8__A-9": {"item_id": "DR8__A-9", "error_type": "dr8_crossdoc", "atom_id": "A-1",
                          "full": {"counterparts": []}}}
    pa = {"DR8__A-1": {"item_id": "DR8__A-1", "verdict": "erratum", "reason": "r", "page_checked": "1/2015 tr.1",
                       "counterparts": ["B-1"], "equal_foreign": ["f0"]},
          "DR8__A-9": {"item_id": "DR8__A-9", "verdict": "ok", "reason": "", "page_checked": "1/2015 tr.1"}}
    pb = {"DR8__A-1": dict(pa["DR8__A-1"]),
          "DR8__A-9": {"item_id": "DR8__A-9", "verdict": "unsure", "reason": "?", "page_checked": "1/2015 tr.1"}}
    assert not ea.pass_problems(pa, items) and not ea.pass_problems(pb, items)
    assert ea.pass_problems({"DR8__A-1": {"item_id": "DR8__A-1", "verdict": "erratum", "reason": "r",
                                          "page_checked": "x"}}, items)          # DR8 erratum must name its match
    rep, to_ref = ea.agreement(pa, pb, {i: x["error_type"] for i, x in items.items()})
    assert to_ref == ["DR8__A-9"] and rep["agree"] == 1
    decisions, missing = ea.decide(items, pa, pb, {})
    assert missing == ["DR8__A-9"] and decisions[0]["decided_by"] == "A=B"
    rows = ea.final_rows(items, decisions, {"A-1": A, "B-1": B}, "2026-11-18")
    assert rows[0]["status_if_corrected"] == "concordant" and rows[0]["decided_by"] == "A=B"
    ref = {"DR8__A-9": {"item_id": "DR8__A-9", "verdict": "ok", "reason": "", "page_checked": "1/2015 tr.1"}}
    decisions, missing = ea.decide(items, pa, pb, ref)
    assert not missing and {d["item_id"]: d["decided_by"] for d in decisions} == {"DR8__A-1": "A=B", "DR8__A-9": "R"}
