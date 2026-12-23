import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("errata_who_dates", ROOT / "scripts/analysis/errata_who_dates.py")
ew = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ew)


def test_us_date():
    assert ew.us_date("2020-03-22") == "March 22, 2020"
    assert ew.us_date("2024-09-09") == "September 9, 2024"


def test_check_accepts_date_only_shift():
    ew.check({"F-tb-179": "2020-03-23", "F-tb-083": "2024-08-23"},
             {"F-tb-179": "2020-03-22", "F-tb-083": "2024-09-09"})


def test_check_refuses_year_change_or_order():
    with pytest.raises(SystemExit):
        ew.check({"F-tb-179": "2020-03-23", "F-tb-083": "2024-08-23"},
                 {"F-tb-179": "2019-12-30", "F-tb-083": "2024-09-09"})
    with pytest.raises(SystemExit):
        ew.check({"F-tb-179": "2024-01-01", "F-tb-083": "2024-08-23"},
                 {"F-tb-179": "2024-12-01", "F-tb-083": "2024-09-09"})


def test_store_dates_refuses_two_dates(tmp_path):
    p = tmp_path / "atoms.jsonl"
    rows = [{"foreign": [{"record_id": "F-tb-179", "version_date": "2020-03-23"},
                         {"record_id": "F-tb-083", "version_date": "2024-08-23"}]},
            {"foreign": [{"record_id": "F-tb-179", "version_date": "2020-03-24"}]}]
    p.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    with pytest.raises(SystemExit):
        ew.store_dates(p)
    p.write_text(json.dumps(rows[0]), encoding="utf-8")
    assert ew.store_dates(p) == {"F-tb-179": "2020-03-23", "F-tb-083": "2024-08-23"}


def test_check_refuses_boundary_between_dates():
    store = {"F-tb-179": "2020-03-23", "F-tb-083": "2024-08-23"}
    page = {"F-tb-179": "2020-03-22", "F-tb-083": "2024-09-09"}
    ew.check(store, page, ["2024-08-22", "2024-09-10", "2020-03-21"])
    with pytest.raises(SystemExit):
        ew.check(store, page, ["2024-09-01"])
    with pytest.raises(SystemExit):
        ew.check(store, page, ["2020-03-22"])


def test_boundaries_include_cutoffs_and_issue_dates():
    b = ew.boundaries()
    assert "2025-04-29" in b                     # a cutoff_used of configs/models.yaml
    assert all(len(x) == 10 for x in b)
