"""Tables of Multimedia Appendix 6 §13: source parsing, row layout, refusal of unmapped text."""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))

import appendix6_tables as a6  # noqa: E402


def test_sources_with_semicolons_inside_names():
    t = "ISSHP 2021 (Pregnancy Hypertens 2022;27:148-169)|2021-10-09;WHO MCPC, 2nd ed. 2017|2017;CDC|2024-05"
    assert a6.split_sources(t) == ["ISSHP 2021 (Pregnancy Hypertens 2022;27:148-169)|2021-10-09",
                                   "WHO MCPC, 2nd ed. 2017|2017", "CDC|2024-05"]
    assert a6.split_sources("") == []
    with pytest.raises(ValueError, match="unparsed"):
        a6.split_sources("a source name without a version date")


def test_vietnamese_notes_are_translated_or_refused():
    assert a6.english("ESC/ESH — bộ slide chính thức") == "ESC/ESH — official slide set"
    with pytest.raises(ValueError, match="Vietnamese"):
        a6.english("bản PMC, chưa đọc toàn văn")


def test_markdown_rows_match_the_header():
    assert a6.md(["a", "b"], [[1, "x|y"]]) == "| a | b |\n| --- | --- |\n| 1 | x/y |\n"
    with pytest.raises(ValueError, match="row length"):
        a6.md(["a", "b"], [[1]])


def test_h1_vs_rest_layout():
    t = pd.DataFrame({"variable": ["slot_type", "slot_type", "guideline"], "level": ["dose", "target", "162/2024"],
                      "n_h1": [1, 3, 4], "pct_h1": [25.0, 75.0, 100.0], "n_rest": [2, 2, 4], "pct_rest": [50.0, 50.0, 100.0],
                      "diff_pp": [-25.0, 25.0, 0.0]})
    rows = a6.h1_vs_rest(t).splitlines()[2:]
    assert rows[0] == "| Slot type | Dose | 1 (25.0) | 2 (50.0) | −25.0 |" and rows[1].startswith("|  | Target |")


def test_transitions_refuse_missing_pairs():
    t = {a: {b: 1 for b in [*a6.STATES, "missing"]} for a in [*a6.STATES, "missing"]}
    with pytest.raises(SystemExit, match="missing"):
        a6.transitions(t, t)


def test_appendix_markers_point_to_existing_tables():
    text = (ROOT / "manuscript/appendix/appendix_6_statistical_analysis_plan.md").read_text(encoding="utf-8")
    marks = [x.split("table: ")[1].split(" ")[0] for x in text.splitlines() if x.startswith("<!-- table: ")]
    assert len(marks) == 11 and all((ROOT / m).exists() for m in marks)
