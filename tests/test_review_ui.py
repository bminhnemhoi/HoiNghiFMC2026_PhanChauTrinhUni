"""T3.4 review tools: conflict adjudication page and seeded QC samples (fixtures, not data)."""
import json

from vnsoc.review_ui import CHECKS, build_conflicts, card_data, qc_samples


def _atom(i: int, status: str = "concordant", foreign: int = 1) -> dict:
    return {"atom_id": f"A-1_2026-{i:03d}", "guideline": "1/2026", "page": 3, "section": "Mục 1", "slot_type": "dose",
            "value_kind": "num", "unit": "mg", "intervention": "liều X", "condition": "bệnh Y",
            "population": {"age": "người lớn"}, "span": f"liều X {i} mg", "conflict_status": status,
            "vn": [{"lo": i, "hi": i, "unit": "mg", "text": f"{i} mg"}],
            "foreign": [{"record_id": f"F-g-{i:03d}-{k}", "system": "US", "source": "Guideline 2025", "version_date": "2025",
                         "locator": "Table 2", "values": [{"lo": i + 1, "hi": i + 1, "unit": "mg", "text": "do not show"}]}
                        for k in range(foreign)],
            "superseded": [{"guideline": "9/2010", "page": 5, "values": [{"lo": 1, "hi": 2, "unit": "mg"}]}],
            "decoy": [{"lo": i + 9, "hi": i + 9, "unit": "mg"}]}


def test_card_shows_values_and_citations_only():
    c = card_data(_atom(5, "conflict"))
    assert c["vn"] == "5 mg" and c["foreign"][0]["values"] == "6 mg" and c["superseded"][0]["values"] == "1–2 mg"
    assert "do not show" not in json.dumps(c, ensure_ascii=False)          # no foreign text, only values + citation
    assert c["foreign"][0]["population_match"] == "full" and c["decoy"] == "14 mg"


def test_conflict_page_lists_only_conflicts(tmp_path):
    atoms = [_atom(1, "conflict"), _atom(2), _atom(3, "conflict")]
    out = tmp_path / "ui" / "conflicts.html"
    assert build_conflicts(atoms, out) == 2
    page = out.read_text(encoding="utf-8")
    assert "A-1_2026-001" in page and "A-1_2026-003" in page and "A-1_2026-002" not in page
    assert all(k in page for k, _ in CHECKS) and "exportCsv" in page and "</script>" in page


def test_qc_samples_are_seeded_stratified_and_disjoint():
    atoms = [_atom(i, "conflict" if i % 3 == 0 else "concordant") for i in range(1, 400)]
    ext, pairs = qc_samples(atoms, seed=7)
    again, pairs2 = qc_samples(list(reversed(atoms)), seed=7)              # input order does not matter
    assert ext == again and pairs == pairs2
    ids = [r["atom_id"] for r in ext]
    assert len(ids) == len(set(ids)) == 200
    assert sum(r["stratum"] == "conflict" for r in ext) == 100
    assert all(r["stratum"] == "random" or int(r["atom_id"][-3:]) % 3 == 0 for r in ext)
    assert len(pairs) == 100 and qc_samples(atoms, seed=8)[0] != ext
