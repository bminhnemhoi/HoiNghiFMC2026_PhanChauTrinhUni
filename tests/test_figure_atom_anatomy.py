"""Figure 1B atom rule (D76): fixed before unlock; frozen values only."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fig1b", ROOT / "scripts" / "analysis" / "figure_atom_anatomy.py")
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)


def _atom(aid, systems=("US", "WHO_global"), sup=True, decoy=True, kind="num", vn=(2.0, 2.0), elig=True):
    return {"atom_id": aid, "confirmatory_eligible": elig, "conflict_status": "conflict", "value_kind": kind,
            "vn": [{"lo": vn[0], "hi": vn[1], "cmp": ">="}], "guideline": "162/2024", "tolerance": 1.0,
            "decoy": [{"lo": 4.0, "hi": 4.0}] if decoy else [],
            "superseded": [{"guideline": "1314/2020", "values": [{"lo": 12.0, "hi": 12.0, "cmp": ">"}]}] if sup else [],
            "foreign": [{"system": s, "version_date": "2020-01", "source": "x", "values": [{"lo": 0.0 if i else 2.0,
                         "hi": 0.0 if i else 2.0, "cmp": ">="}]} for i, s in enumerate(systems)]}


def test_rule_needs_us_who_superseded_decoy_single_numeric():
    assert F.eligible(_atom("a"))
    assert not F.eligible(_atom("a", systems=("US", "EU_UK")))
    assert not F.eligible(_atom("a", sup=False))
    assert not F.eligible(_atom("a", decoy=False))
    assert not F.eligible(_atom("a", kind="schedule"))
    assert not F.eligible(_atom("a", vn=(1.0, 2.0)))
    assert not F.eligible(_atom("a", elig=False))
    assert F.eligible(_atom("a", systems=("US", "WHO_WPRO")))


def test_smallest_atom_id_wins_and_roles():
    a = F.select_atom([_atom("b"), _atom("a"), _atom("0", sup=False)])
    assert a["atom_id"] == "a"
    roles = [r["role"] for r in F.rows(a)]
    assert roles == ["moh", "superseded", "foreign_same", "foreign_conflict", "decoy"]
    with pytest.raises(SystemExit):
        F.select_atom([_atom("x", decoy=False)])


def test_frozen_store_gives_one_atom():
    import json

    atoms = [json.loads(x) for x in (ROOT / "data" / "frozen" / "atoms_v1.jsonl").read_text(encoding="utf-8")
             .splitlines() if x.strip()]
    assert F.select_atom(atoms)["atom_id"] == "A-162_2024-p109-063"


def test_caption_keys_from_atom():
    k = F.anatomy_keys(dict(F.select_atom([_atom("a")]), page=116))
    assert k == {"anatomy.page": 116, "anatomy.vn": 2, "anatomy.tol": 1, "anatomy.superseded": 12, "anatomy.decoy": 4,
                 "anatomy.foreign_conflict": 0}
