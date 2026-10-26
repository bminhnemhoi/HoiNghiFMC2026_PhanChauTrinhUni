"""T4.4: the Zenodo v1 package holds values + citations + locations only (CLAUDE.md legal rule 7)."""
import csv
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REL = ROOT / "release" / "zenodo_v1"
sys.path.insert(0, str(ROOT / "scripts"))
import build_release as br  # noqa: E402


def test_clean_items_drops_free_text():
    items = [{"lo": 5, "hi": 10, "unit": "mg", "cmp": ">=", "text": "nguyên văn"}, {"key_drugs": ["x"], "text": "t"}]
    assert br.clean_items(items) == [{"lo": 5, "hi": 10, "unit": "mg", "cmp": ">="}, {"key_drugs": ["x"]}]


def test_zenodo_name_family_first():
    assert br.zenodo_name({"name_vi": "Ngô Bình Minh"}) == "Ngô, Bình Minh"


def _rows(name):
    with (REL / name).open(encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


@pytest.mark.skipif(not (REL / "conflicts_v1.csv").exists(), reason="release not built")
def test_release_has_no_text_and_full_citations():
    atoms, foreign = _rows("conflicts_v1.csv"), _rows("foreign_values_v1.csv")
    assert atoms and foreign
    assert "span" not in atoms[0] and "passage" not in atoms[0] and "text" not in atoms[0]
    for r in atoms:
        for col in ("moh_values", "superseded_values", "decoy"):
            assert '"text"' not in r[col], (r["atom_id"], col)
    for r in foreign:
        assert '"text"' not in r["values"], r["atom_id"]
        assert r["source"] and r["url"] and r["locator"], r["record_id"]
    meta = json.loads((REL / ".zenodo.json").read_text(encoding="utf-8"))
    assert meta["license"] == "cc-by-4.0" and all(c["name"] for c in meta["creators"])
    assert "CC BY 4.0" in (REL / "LICENSE-DATA.txt").read_text(encoding="utf-8")
    assert "MIT License" in (REL / "LICENSE-CODE.txt").read_text(encoding="utf-8")
    readme = (REL / "README.md").read_text(encoding="utf-8")
    assert "No clinician" in readme and "CC BY 4.0" in readme and "MIT" in readme
