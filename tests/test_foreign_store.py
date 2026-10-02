"""Foreign reference store (T2.6): schema, no passage text (> 200 chars), evidence in the cached source."""
import json
from pathlib import Path

import pytest

from vnsoc.match import foreign_store
from vnsoc.schemas import ForeignRecord

STORE = Path("data/interim/foreign_values.jsonl")


def _rec(**kw):
    r = {"record_id": "F-x-001", "disease": "Sốt xuất huyết Dengue", "topic": "dịch truyền giờ đầu, sốc, người lớn",
         "system": "WHO_global", "source": "WHO 2009 dengue", "version_date": "2009", "url": "https://example.org/x.pdf",
         "locator": "Table 4, p.42", "fetched_at": "2026-09-27", "page_sha256": "0" * 64,
         "values": [{"lo": 5, "hi": 7, "unit": "ml/kg/h"}]}
    r.update(kw)
    return r


def test_long_text_fields_flag_passages():
    assert foreign_store.long_text_fields(_rec()) == []
    assert foreign_store.long_text_fields(_rec(note="x" * 201)) == ["note"]
    assert foreign_store.long_text_fields(_rec(values=[{"lo": 5, "hi": 7, "text": "y" * 300}])) == ["values[0].text"]


def test_check_record_needs_cached_source():
    probs = foreign_store.check_record(_rec(), set())
    assert any("không có bản đệm" in p for p in probs)          # sha not in the cache -> rejected
    assert any("schema" in p for p in foreign_store.check_record(_rec(values=[]), set()))


@pytest.mark.skipif(not STORE.exists(), reason="kho nước ngoài chưa dựng")
def test_store_rows_valid_and_short():
    rows = [json.loads(x) for x in STORE.read_text(encoding="utf-8").splitlines() if x.strip()]
    assert rows
    for r in rows:
        ForeignRecord.model_validate(r)
        assert r["url"] and r["page_sha256"] and r["fetched_at"]
        assert foreign_store.long_text_fields(r) == [], r["record_id"]
    assert len({r["record_id"] for r in rows}) == len(rows)


def test_repair_index_restores_lost_entries_from_file_hashes(tmp_path):
    import hashlib
    import json as _json

    from vnsoc.match import sources

    d = tmp_path / "data" / "cache" / "foreign"
    d.mkdir(parents=True)
    data = b"%PDF-1.4 fake"
    sha = hashlib.sha256(data).hexdigest()
    (d / (sha[:20] + ".pdf")).write_bytes(data)
    (d / "index.json").write_text("{}", encoding="utf-8")
    recs = [{"url": "https://who.int/x.pdf", "page_sha256": sha, "fetched_at": "2026-09-26"},
            {"url": "https://who.int/y.pdf", "page_sha256": "0" * 64}]
    assert sources.repair_index(recs, root=tmp_path) == (1, 1)
    idx = _json.loads((d / "index.json").read_text(encoding="utf-8"))
    assert idx["https://who.int/x.pdf"]["sha256"] == sha and not (d / "index.lock").exists()
    assert sources.repair_index(recs, root=tmp_path) == (0, 1)          # idempotent


def test_noncanonical_units_are_flagged():
    from vnsoc.match.foreign_store import noncanonical_units

    rec = {"values": [{"lo": 1, "hi": 1, "unit": "hour"}, {"lo": 2, "hi": 2, "unit": "mg/24h"}, {"lo": 3, "hi": 3, "unit": "h"},
                      {"key_drugs": ["aspirin"]}]}
    assert noncanonical_units(rec) == ["'hour' (chuẩn: 'h')", "'mg/24h' (chuẩn: 'mg/day')"]
    assert noncanonical_units({"values": [{"lo": 1, "hi": 1, "unit": "mmHg"}]}) == []



def test_first_version_date_cannot_follow_the_version_date():
    from vnsoc.match.foreign_store import first_version_after

    assert first_version_after({"version_date": "2023-05-04", "first_version_date": "2016"}) is None
    assert first_version_after({"version_date": "2012-11-12", "first_version_date": "2012"}) is None   # same year
    assert first_version_after({"version_date": "2021"}) is None
    assert "sau version_date" in first_version_after({"version_date": "2021-05-11", "first_version_date": "2023"})



def test_drug_labels_are_not_guideline_values():
    """D41(1)/D43: FDA and EMA product labels are not values of a named guideline system; WHO publications are."""
    from vnsoc.match.foreign_store import drug_label_source

    assert drug_label_source({"source": "EMA — Januvia (sitagliptin) SmPC, EPAR product information", "url": "x"})
    assert drug_label_source({"source": "FDA-approved prescribing information — ANTIZOL (fomepizole)", "url": "x"})
    assert drug_label_source({"source": "x", "url": "https://www.accessdata.fda.gov/drugsatfda_docs/label/x.pdf"})
    assert drug_label_source({"source": "WHO Model Formulary 2008", "url": "https://iris.who.int/handle/10665/1"}) is None
    assert drug_label_source({"source": "WHO Model Prescribing Information: drugs used in HIV", "url": "x"}) is None
    assert drug_label_source({"source": "CDC STI Treatment Guidelines 2021", "url": "https://www.cdc.gov/std"}) is None
