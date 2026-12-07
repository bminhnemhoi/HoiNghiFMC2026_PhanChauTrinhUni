"""scripts/build_supplement.py: the supplementary tables of Multimedia Appendices 3-7 are built from frozen pre-run data,
every expected file exists, no table has a passage/quote column, and the appendices no longer hold the placeholders the
build replaces."""
from __future__ import annotations

import csv
import importlib.util
import re
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_supplement as BS  # noqa: E402

EXPECTED_TABLES = {
    3: ["A3_1_corpus_catalogue", "A3_2_supersession_chains", "A3_3_text_dates", "A3_4_atom_schema_fields",
        "A3_5_extraction_instructions", "A3_6_decoy_rules", "A3_7_decoys_conflict_atoms", "A3_8_errata_atoms",
        "A3_9_errata_foreign_records", "A3_10_errata_questions", "A3_11_errata_types", "A3_12_small_numeric_difference",
        "A3_13_runset_universe_exclusions"],
    4: ["A4_1_prompt_templates", "A4_2_a2_excerpt_format", "A4_3_answer_extraction_prompt", "A4_4_model_pins",
        "A4_5_vistral_template", "A4_6_run_cells", "A4_7_commercial_models"],
    5: ["A5_2_grader_settings", "A5_3_labels", "A5_4_grader_rules_in_code", "A5_5_unit_spellings",
        "A5_6_unit_conversions", "A5_7_drug_synonyms", "A5_8_drug_combos_adjuncts", "A5_9_grader_tests",
        "A5_10_audit_prompts"],
    6: ["A6_2_power_size_simulation", "A6_3_simulation_structure"],
    7: ["A7_1_cells_by_condition_language", "A7_2_metrics_vietnamese_english", "A7_3_labels_per_response",
        "A7_4_labels_per_atom"],
}
EXPECTED_TEXTS = ["prompts/extraction_protocol.txt", "prompts/main_atom_extraction_js.txt",
                  "prompts/answer_extraction.txt", "prompts/qc_audit.txt", "prompts/grader_reference.txt",
                  "prompts/errata_atoms_audit.txt", "prompts/errata_r2_audit.txt", "prompts/mcq_errata_audit.txt",
                  "prompts/decoy_rerate.txt", "prompts/foreign_pair_review.txt", "prompts/conflict_adjudication.txt",
                  "prompts/adjudication_rubric.txt", "schema/atom_schema.json", "texts/prompt_templates_rendered.txt",
                  "texts/grading_v1_yaml.txt", "supplement_manifest.csv", "build_checks.csv", BS.MARKER]


def _has_xlsx_engine() -> bool:
    return any(importlib.util.find_spec(m) is not None for m in ("xlsxwriter", "openpyxl"))


@pytest.fixture(scope="module")
def built(tmp_path_factory) -> Path:
    if not _has_xlsx_engine():
        pytest.skip("needs xlsxwriter or openpyxl")
    out = tmp_path_factory.mktemp("supplement") / "supplement_data"
    assert BS.main(["--out", str(out)]) == 0
    return out


def test_supplement_every_expected_file_exists(built):
    for a, names in EXPECTED_TABLES.items():
        for n in names:
            p = built / f"{n}.csv"
            assert p.exists(), p
            with p.open(encoding="utf-8") as h:
                assert sum(1 for _ in h) >= 2, f"{p.name} has no data row"
        wb = built / f"multimedia_appendix_{a}.xlsx"
        assert wb.exists()
        with zipfile.ZipFile(wb) as z:
            assert z.testzip() is None
            sheets = re.findall(r'<sheet name="([^"]+)"', z.read("xl/workbook.xml").decode("utf-8"))
        assert sheets[0] == "contents" and len(sheets) == len(names) + 1
    for t in EXPECTED_TEXTS:
        assert (built / t).exists(), t
    assert not list(built.rglob("*.md")), "no .md under the supplement (numbers verify scans manuscript/**/*.md)"


def test_supplement_no_passage_or_quote_columns(built):
    for p in built.glob("*.csv"):
        with p.open(encoding="utf-8") as h:
            header = next(csv.reader(h))
        bad = [c for c in header if any(w in c.lower() for w in ("passage", "quote", "text_foreign"))]
        assert not bad, f"{p.name}: {bad}"


def test_supplement_hard_checks_pass_and_counts_match_registry(built):
    with (built / "build_checks.csv").open(encoding="utf-8") as h:
        rows = list(csv.DictReader(h))
    assert rows
    assert not [r for r in rows if r["hard"] == "True" and r["ok"] != "True"]
    keys = {r["check"] for r in rows}
    for k in ("registry lowstakes.n", "registry decoy.all_n", "registry errata.n_atoms", "registry corpus.n_catalogued"):
        assert k in keys


def test_supplement_foreign_tables_hold_values_not_text(built):
    with (built / "A3_9_errata_foreign_records.csv").open(encoding="utf-8") as h:
        header = next(csv.reader(h))
    assert {"system", "source", "version_date", "value", "locator"} <= set(header)
    assert "text" not in header and "evidence" not in header


def test_supplement_power_table_keeps_null_scenario(built):
    with (built / "A6_2_power_size_simulation.csv").open(encoding="utf-8") as h:
        rows = list(csv.DictReader(h))
    assert {"null", "alt", "modest"} <= {r["scenario"] for r in rows}
    assert all(r["scenario"] for r in rows)


def test_supplement_refuses_foreign_output_dir(tmp_path):
    d = tmp_path / "other"
    d.mkdir()
    (d / "keep.txt").write_text("x", encoding="utf-8")
    b = BS.Build(d)
    with pytest.raises(SystemExit):
        b.write()
    assert (d / "keep.txt").exists()


def test_supplement_render_item_uses_structured_fields_only():
    assert BS.render_item({"lo": 4.5, "hi": 4.5, "unit": "g", "text": "copied foreign words"}) == "4.5 g"
    assert BS.render_item({"lo": 2, "hi": 6, "unit": "h", "cmp": None}) == "2–6 h"
    assert BS.render_item({"lo": 18, "hi": 18, "unit": "month", "cmp": ">="}) == "≥18 month"
    assert BS.render_item({"sys": 140, "dia": 90}) == "140/90 mmHg"
    assert BS.render_item({"key_drugs": ["tenofovir", "lamivudine"]}) == "tenofovir + lamivudine"
    assert BS.render_item({"label": "indicated"}) == "category 'indicated'"


def test_supplement_quote_guard():
    assert BS.english_quotes('the source states "should be delayed until the start of therapy" here')
    assert not BS.english_quotes("Bộ Y tế 'ít nhất 1 lần/tuần' (tr.11)")


def test_supplement_placeholders_replaced_in_appendices():
    left = []
    for f in sorted((ROOT / "manuscript" / "appendix").glob("*.md")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if "[To be generated" in line:
                left.append((f.name, line[:80]))
    # the only placeholder left is the post-run one of appendix 6 (run cells, missingness, quantization, mixed model)
    assert all(n == "appendix_6_statistical_analysis_plan.md" and "Run cells" in t for n, t in left), left
    assert len(left) == 1

def test_appendix3_has_no_open_todo_or_list_placeholder():
    """§1.3 (who checked the supersession chains) and the run-set exclusions were filled from audit records and frozen
    data on 27 November 2026; nothing in Multimedia Appendix 3 waits for a TODO or a generated list."""
    t = (ROOT / "manuscript" / "appendix" / "appendix_3_corpus_atoms_questions.md").read_text(encoding="utf-8")
    body = re.sub(r"<!--.*?-->", " ", t, flags=re.S)
    assert "[TODO" not in body and "[list to be generated" not in body and "[To be generated" not in body
    assert "{{supaudit.n_relations|en}}" in body and "{{runset.n_excluded|en}}" in body and "Table A3.13" in body
