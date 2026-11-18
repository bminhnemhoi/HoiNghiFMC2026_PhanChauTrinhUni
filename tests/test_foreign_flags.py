"""Currency/source-type flags of foreign records and the partial-pair concept audit (scripts/workflows/foreign_flags.py,
M2 review rev-clinician#2 and #3): conflicting-record detection, exclusion classes, recomputed conflict status on the
filtered value set, rule R2 (same-question successor in the store), sampling and agreement helpers. Atoms below are
TEST FIXTURES (made-up numbers), not data."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("foreign_flags", ROOT / "scripts" / "workflows" / "foreign_flags.py")
ff = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ff)

U_OLD, U_NEW, U_COMP, U_NG = "https://x.test/old", "https://x.test/new", "https://x.test/companion", "https://x.test/ng"


def rec(rid, url, vals, date="2024", pm="full"):
    return {"record_id": rid, "url": url, "version_date": date, "system": "WHO_global", "source": rid,
            "population_match": pm, "locator": "p.1",
            "values": [{"lo": v, "hi": v, "unit": "g/day", "cmp": "<="} for v in vals]}


def atom(*records, vn=5.0, decoy=None):
    return {"atom_id": "T-1", "value_kind": "num", "unit": "g/day", "vn": [{"lo": vn, "hi": vn, "unit": "g/day",
            "cmp": "<"}], "foreign": list(records), "superseded": [], "decoy": decoy or [], "conflict_status": "conflict"}


def flag(cur, stype="guideline", sub="guideline"):
    return {"current_within_system": cur, "source_type": stype, "source_subtype": sub}


SRC = {
    U_OLD: dict(org="O", title="old", status="partial", source_type="guideline", subtype="guideline", basis="b",
                evidence="e", lineage=("X",), superseded_by="new", default="unclear", note="", checked="2026-11-18"),
    U_NEW: dict(org="O", title="new", status="current", source_type="guideline", subtype="guideline", basis="b",
                evidence="e", lineage=("X",), superseded_by="", default=None, note="", checked="2026-11-18"),
    U_COMP: dict(org="O", title="companion", status="partial", source_type="guideline", subtype="guideline", basis="b",
                 evidence="e", lineage=("X",), superseded_by="", default="yes", note="", checked="2026-11-18"),
    U_NG: dict(org="O", title="slides", status="current", source_type="non_guideline", subtype="slide", basis="b",
               evidence="e", lineage=(), superseded_by="", default=None, note="", checked="2026-11-18"),
}


# ---------------------------------------------------------------------------------------------- conflict logic
def test_conflicting_records_uses_value_set_gap():
    a = atom(rec("R-old", U_OLD, [6]), rec("R-new", U_NEW, [5]))
    assert [f["record_id"] for f in ff.conflicting_records(a)] == ["R-old"]


def test_recompute_on_filtered_records():
    a = atom(rec("R-old", U_OLD, [6]), rec("R-new", U_NEW, [5]))
    assert ff.recompute(a, lambda f: True) == "conflict"
    assert ff.recompute(a, lambda f: f["record_id"] != "R-old") == "concordant"
    assert ff.recompute(a, lambda f: False) == "no_counterpart"


def test_recompute_ignores_stored_tolerance():
    # a stale stored tolerance must not be used: the decoy at 7 is 1 away from the remaining foreign value 8
    a = atom(rec("R-a", U_NEW, [8]), rec("R-b", U_NEW, [5.5]), decoy=[{"lo": 7, "hi": 7, "unit": "g/day"}])
    a["tolerance"] = 0.0
    assert ff.recompute(a, lambda f: f["record_id"] == "R-a") == "indistinguishable"


def test_classify_exclusion_sets():
    conf = [{"record_id": "a"}, {"record_id": "b"}]
    c = ff.classify(conf, {"a": flag("no"), "b": flag("yes", "non_guideline", "slide")})
    assert not c["only_superseded"] and not c["only_non_guideline"]
    assert c["only_superseded_or_non_guideline"] and not c["only_superseded_and_non_guideline"]
    c = ff.classify(conf, {"a": flag("unclear"), "b": flag("no")})
    assert not c["only_superseded_or_non_guideline"] and c["only_not_confirmed_current_or_non_guideline"]
    c = ff.classify(conf, {"a": flag("yes", "non_guideline", "formulary"), "b": flag("yes", "non_guideline", "slide")})
    assert c["only_non_guideline"] and not c["only_non_guideline_excluding_formulary"]
    assert ff.classify([], {}) == {}


def test_filters_lenient_and_strict():
    keep_l = ff.FILTERS["drop_superseded_and_non_guideline"]
    keep_s = ff.FILTERS["current_confirmed_and_guideline_only"]
    assert keep_l(flag("unclear")) and not keep_s(flag("unclear"))
    assert not keep_l(flag("no")) and not keep_l(flag("yes", "non_guideline"))
    assert keep_s(flag("yes"))


# ---------------------------------------------------------------------------------------------- rule R2, flags
def test_successor_link_needs_same_lineage_later_whole_edition():
    old = {"record_id": "R-old", "url": U_OLD, "version_date": "2015-03"}
    new = {"record_id": "R-new", "url": U_NEW, "version_date": "2024-03"}
    comp = {"record_id": "R-comp", "url": U_COMP, "version_date": "2020"}
    links = ff.successor_links([[old, comp], [old, new]], SRC)
    assert links["R-old"]["record_id"] == "R-new"
    assert "R-comp" not in links                      # a newer edition of the series does not exist on its atom
    assert ff.successor_links([[old, comp]], SRC) == {}   # a partly valid companion is not a successor


def test_successor_after_freeze_is_ignored():
    old = {"record_id": "R-old", "url": U_OLD, "version_date": "2015"}
    late = {"record_id": "R-late", "url": U_NEW, "version_date": "2026-11"}
    assert ff.successor_links([[old, late]], SRC) == {}


def test_record_flag_statuses():
    r_old = {"record_id": "R-old", "url": U_OLD, "version_date": "2015", "fetched_at": "2026-10-02"}
    r_comp = {"record_id": "R-comp", "url": U_COMP, "version_date": "2020", "fetched_at": "2026-10-02"}
    assert ff.record_flag(r_old, {}, SRC, {})["current_within_system"] == "unclear"
    assert ff.record_flag(r_comp, {}, SRC, {})["current_within_system"] == "yes"
    f = ff.record_flag(r_old, {"R-old": {"record_id": "R-new", "url": U_NEW, "version_date": "2024"}}, SRC, {})
    assert f["current_within_system"] == "no" and f["basis"] == "store_pair" and "R-new" in f["superseded_by"]
    ov = {"R-old": dict(current="no", superseded_by="S", evidence="E", note="n")}
    f = ff.record_flag(r_old, {}, SRC, ov)
    assert (f["current_within_system"], f["basis"], f["evidence_url"]) == ("no", "record_override", "E")
    with pytest.raises(KeyError):
        ff.record_flag({"record_id": "R-x", "url": "https://x.test/unknown"}, {}, SRC, {})


def test_source_table_is_well_formed():
    for url, s in ff.SOURCES.items():
        assert s["status"] in ("current", "superseded", "partial", "unclear"), url
        assert s["source_type"] in ("guideline", "non_guideline"), url
        if s["status"] == "superseded":
            assert s["superseded_by"] and s["evidence"] and s["basis"] != "not_checked", url
        if s["status"] == "partial":
            assert s["default"] in ("yes", "unclear"), url
        if s["basis"] == "not_checked":     # nothing unverified may count as current or superseded
            assert s["status"] == "unclear" or (s["status"] == "partial" and s["default"] == "unclear"), url
    with pytest.raises(AssertionError):
        ff._s("https://x.test/bad", "o", "t", "partial", "guideline", "g", "b", "e")


@pytest.mark.skipif(not ff.ATOMS.exists(), reason="frozen atoms not present")
def test_every_conflict_source_is_mapped():
    urls = set()
    with open(ff.ATOMS, encoding="utf-8") as fh:
        for line in fh:
            if '"conflict_status": "conflict"' in line:
                urls |= {f["url"] for f in json.loads(line).get("foreign") or []}
    assert urls and not (urls - set(ff.SOURCES))


# ---------------------------------------------------------------------------------------------- sampling, agreement
def test_allocate_proportional_largest_remainder():
    a = ff.allocate({"first_line": 162, "threshold": 143, "schedule": 2}, 60)
    assert sum(a.values()) == 60 and a["schedule"] == 0 and a["first_line"] >= a["threshold"]
    assert ff.allocate({"a": 1, "b": 1}, 2) == {"a": 1, "b": 1}


def test_stratified_sample_is_deterministic():
    frame = [{"atom_id": f"A-{i:03d}", "record_id": f"F-{i}", "s": "x" if i % 3 else "y"} for i in range(90)]
    s1 = ff.stratified_sample(frame, "s", 30, seed=20261121)
    s2 = ff.stratified_sample(list(reversed(frame)), "s", 30, seed=20261121)
    assert [x["atom_id"] for x in s1] == [x["atom_id"] for x in s2] and len(s1) == 30
    assert sum(x["s"] == "y" for x in s1) == 10


def test_cohen_kappa_and_clopper_pearson():
    assert ff.cohen_kappa(["s", "s", "d", "d"], ["s", "s", "d", "s"]) == pytest.approx(0.5)
    assert ff.cohen_kappa([], []) is None
    lo, hi = ff.clopper_pearson(0, 10)
    assert lo == 0.0 and hi == pytest.approx(0.3085, abs=1e-4)
    lo, hi = ff.clopper_pearson(5, 10)
    assert lo == pytest.approx(0.1871, abs=1e-4) and hi == pytest.approx(0.8129, abs=1e-4)


def test_final_verdicts_routing():
    packet = {"PP-001": {}, "PP-002": {}, "PP-003": {}}
    A = {"PP-001": {"verdict": "same_concept"}, "PP-002": {"verdict": "same_concept"}, "PP-003": {"verdict": "unsure"}}
    B = {"PP-001": {"verdict": "same_concept"}, "PP-002": {"verdict": "different_concept"},
         "PP-003": {"verdict": "unsure"}}
    R = {"PP-002": {"verdict": "different_concept"}, "PP-003": {"verdict": "same_concept"}}
    assert ff.final_verdicts(packet, A, B, R) == {"PP-001": ("same_concept", "A=B"),
                                                   "PP-002": ("different_concept", "referee"),
                                                   "PP-003": ("same_concept", "referee")}
    with pytest.raises(SystemExit):
        ff.final_verdicts(packet, A, B, {})
