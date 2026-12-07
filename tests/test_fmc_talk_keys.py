"""FMC talk example keys: values come from the pilot atom and are checked against its verbatim span."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fmc_talk_keys", ROOT / "scripts" / "analysis" / "fmc_talk_keys.py")
K = importlib.util.module_from_spec(spec)
spec.loader.exec_module(K)


def _atom(span="a) Người trưởng thành ... (BMI ≥ 23 kg/m2)", vn=23):
    return {K.ATOM: {"guideline": "5481/2020", "page": 11, "span": span, "conflict_status": "conflict",
                     "vn": [{"lo": vn, "hi": vn}],
                     "foreign": [{"system": "WHO_WPRO", "values": [{"lo": 23, "hi": 23}]},
                                 {"system": "WHO_global", "values": [{"lo": 25, "hi": 25}]}]}}


def test_keys_from_atom():
    keys = K.example_keys(_atom())
    assert keys == {"example.bmi_vn": (23, "23"), "example.bmi_who": (25, "25"), "example.bmi_page": (11, "11")}


def test_value_must_be_in_span():
    with pytest.raises(SystemExit):
        K.example_keys(_atom(vn=24))
