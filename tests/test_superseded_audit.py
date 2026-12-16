"""scripts/analysis/superseded_audit.py on hand-made rows."""
import importlib.util
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("superseded_audit", ROOT / "scripts/analysis/superseded_audit.py")
SA = importlib.util.module_from_spec(spec)
spec.loader.exec_module(SA)


def test_counts_superseded_labels_on_unconfirmed_atoms(monkeypatch):
    monkeypatch.setattr(SA.bf, "confirmatory_frame", lambda d: d)
    row = lambda a, st, g, lab: {"atom_id": a, "conflict_status": st, "runset_group": g, "condition": "A1", "label": lab}  # noqa: E731
    f = pd.DataFrame([row("c1", "conflict", "conflict", 3), row("c1", "conflict", "conflict", 2),
                      row("c2", "conflict", "conflict", 3), row("d1", "concordant", "drift", 3),
                      row("d2", "concordant", "drift", 2), row("z", "conflict", "conflict", 3)])
    r = SA.summarize(f, {"c1": "misread", "c2": "ok", "d1": "ok", "d2": "population_differs", "e": "cannot_confirm"})
    assert (r["n"], r["n_ok"], r["n_not_ok"], r["n_asked"], r["n_asked_not_ok"]) == (5, 2, 3, 4, 2)
    assert (r["n_conflict_not_ok"], r["n_l3_conflict_not_ok"]) == (1, 1)
    assert r["drift_all"] == 0.5 and r["drift_n_ok"] == 1 and r["drift_ok"] == 1.0


def test_design_effect_finds_atoms_hidden_by_a_superseded_value():
    num = lambda x: {"lo": x, "hi": x}  # noqa: E731
    base = {"value_kind": "num", "unit": "", "vn": [num(10.0)], "decoy": [num(16.0)],
            "foreign": [{"system": "US", "values": [num(5.0)]}], "superseded": [{"guideline": "x", "values": [num(5.0)]}]}
    base["tolerance"] = SA.compute_tolerance(base)
    base["conflict_status"] = SA.conflict_status(base)
    assert base["conflict_status"] == "indistinguishable"
    r = SA.design_effect({"a": base, "b": base}, {"a", "b"}, {"b"})
    assert r == {"n_flip": 2, "n_flip_not_asked": 1, "n_flip_not_asked_decoy": 1}
    assert base["superseded"], "the frozen atom is not modified"
