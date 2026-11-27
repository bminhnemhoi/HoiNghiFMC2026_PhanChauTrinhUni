"""scripts/analysis/appendix3_keys.py: counts of the supersession audit are parsed from its summary rows and must add
up; run-set exclusions follow vnsoc.match.runset.excluded_reason (restates before internal_conflict)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("appendix3_keys", ROOT / "scripts" / "analysis" / "appendix3_keys.py")
K = importlib.util.module_from_spec(spec)
spec.loader.exec_module(K)

ROWS = ("| Văn bản đã kiểm | 54 văn bản: 26 trong kho, 27 văn bản bị thay |\n"
        "| Quan hệ đã kiểm | 39 quan hệ: **36 xác nhận** (3 quan hệ ngoài repo), **0 sai**, **3 không xác minh được** (x) |\n")


def test_audit_counts_parsed():
    d = K.audit_counts(ROWS)
    assert d == {"supaudit.n_docs": 54, "supaudit.n_relations": 39, "supaudit.n_confirmed": 36,
                 "supaudit.n_wrong": 0, "supaudit.n_unverifiable": 3}


def test_audit_counts_must_add_up():
    with pytest.raises(SystemExit):
        K.audit_counts(ROWS.replace("**36 xác nhận**", "**35 xác nhận**"))


def test_audit_counts_format_change_stops():
    with pytest.raises(SystemExit):
        K.audit_counts("| Quan hệ | 39 |")


def test_excluded_counts_restates_first():
    atoms = [{"extraction": {"restates": {"atom_id": "A-1"}}},
             {"extraction": {"restates": {"atom_id": "A-2"}, "internal_conflict": {"pages": [3]}}},
             {"extraction": {"internal_conflict": {"pages": [4]}}}, {"extraction": {}}, {}]
    assert dict(K.excluded_counts(atoms)) == {"restates": 2, "internal_conflict": 1}


def test_vi_int():
    assert K.vi_int(15141) == "15.141" and K.vi_int(0) == "0"
