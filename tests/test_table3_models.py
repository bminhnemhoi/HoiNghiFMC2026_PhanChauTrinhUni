"""Table 3 (models): date and condition texts, API model names, and the table built from configs/models.yaml and the
request plans (request sets only, no model output)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("table3_models", ROOT / "scripts" / "analysis" / "table3_models.py")
T3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T3)


def test_month_text():
    assert T3.month_text("2023-12") == "December 2023"
    assert T3.month_text("2025-04-29") == "29 April 2025"


def test_cutoff_text_basis():
    assert T3.cutoff_text({"cutoff_used": "2026-06-01", "cutoff_basis": "stated"}) == "June 2026 (stated by the developer)"
    assert T3.cutoff_text({"cutoff_used": "2024-12-03", "cutoff_basis": "release_upper_bound"}) == \
        "3 December 2024 (weights release date; upper bound)"


def test_api_name():
    assert T3.api_name("claude-sonnet-5-5") == "Claude Sonnet 5.5"


def test_conditions_text():
    keys = ["m|A0|vi|short", "m|A1|vi|short", "m|A2|vi|short", "m|A3|vi|short", "m|A1|vi|mcq", "m|A2|vi|short_sampled",
            "m|A0|en|short", "x|A0|vi|short"]
    assert T3.conditions_text(keys, "m") == "A0–A3; A2 samples; A1 multiple choice; Vietnamese and English"
    assert T3.conditions_text(["m|A0|vi|short", "m|A2|vi|short"], "m") == "A0, A2; no A2 samples; vi"


@pytest.mark.skipif(not (ROOT / "data/runs/main/requests/plan.json").exists(),
                    reason="the request plans in data/runs are not part of the public repository")
def test_table_from_configs_and_plans():
    rows = T3.build()
    T3.check(rows)
    conf = [r for r in rows if r["role"] == "Confirmatory"]
    assert {r["key"] for r in conf} == {"qwen3_8b", "sailor2_8b", "vistral_7b"}
    assert all("manifest" in r["serving_and_pin"] and "weights" in r["serving_and_pin"] for r in conf)
    assert "| Total" not in T3.markdown(rows)
