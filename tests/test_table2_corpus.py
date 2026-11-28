"""Table 2 (guideline corpus): labels of MoH documents, markdown totals and notes, and the build step that inserts
generated tables at marker lines (scripts/build_manuscript.insert_tables)."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("table2_corpus", ROOT / "scripts" / "analysis" / "table2_corpus.py")
T2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T2)
sys.path.insert(0, str(ROOT / "scripts"))
import build_manuscript as BM  # noqa: E402


def test_labels():
    assert T2.label("1740/2026") == "Decision 1740/QĐ-BYT"
    assert T2.label("TT51/2017") == "Circular 51/2017/TT-BYT"
    assert T2.ref("3310/2019") == "Decision 3310/QĐ-BYT (2019)"
    assert T2.ref("TT08/1999") == "Circular 08/1999/TT-BYT"


def _row(k, atoms, conf, sup, amended=""):
    return {"doc_key": k, "guideline": T2.label(k), "year": T2.year_of(k), "topic": "x", "text_layer_or_ocr": "OCR",
            "superseded_predecessors": "None stated", "atoms": atoms, "conflict_atoms": conf,
            "atoms_with_superseded_value": sup, "amended_in_part_by": amended}


def test_markdown_totals_and_amendment_note():
    md = T2.markdown([_row("1/2020", 1200, 3, 1), _row("2/2021", 5, 0, 0, "Decision 9/QĐ-BYT (2022)")])
    assert "| Total | | | | | 1,205 | 3 | 1 |" in md
    assert "Decision 2/QĐ-BYT was amended in part by Decision 9/QĐ-BYT (2022)" in md


def test_every_corpus_document_has_an_english_topic():
    import json

    man = [json.loads(x) for x in (ROOT / "data" / "frozen" / "manifest_v1.jsonl").read_text(encoding="utf-8")
           .splitlines() if x.strip()]
    assert {m["doc_key"] for m in man if m.get("in_corpus")} == set(T2.TOPIC_EN)


def test_insert_tables(tmp_path):
    (tmp_path / "results" / "tables").mkdir(parents=True)
    (tmp_path / "results" / "tables" / "t.md").write_text("| a |\n| --- |\n| 1 |\n", encoding="utf-8")
    text = "Before\n<!-- table: results/tables/t.md (built by x) -->\nAfter\n<!-- table: results/tables/none.md -->\n"
    out, missing = BM.insert_tables(text, tmp_path)
    assert "| 1 |" in out and "<!-- table" not in out
    assert missing == ["results/tables/none.md"] and "[Table not generated yet: results/tables/none.md]" in out


def test_insert_tables_refuses_paths_outside_results_tables(tmp_path):
    (tmp_path / "results" / "tables").mkdir(parents=True)
    with pytest.raises(SystemExit):
        BM.insert_tables("<!-- table: ../secret.md -->\n", tmp_path)


def test_main_text_table2_uses_the_marker():
    t = (ROOT / "manuscript" / "main.md").read_text(encoding="utf-8")
    assert "<!-- table: results/tables/table2_corpus.md" in t
    assert "| [generated] | | | | | | |" not in t


def test_docx_names_include_the_checklist_as_appendix_2():
    assert BM.docx_name("main.md") == "main.docx"
    assert BM.docx_name("tripod_llm_checklist.md") == "multimedia_appendix_2.docx"
    assert BM.docx_name("appendix_3_corpus_atoms_questions.md") == "multimedia_appendix_3.docx"


def test_insert_figures_keeps_blank_line(tmp_path):
    (tmp_path / "results" / "figures").mkdir(parents=True)
    (tmp_path / "results" / "figures" / "f.png").write_bytes(b"png")
    text = "<!-- figure: results/figures/f.png (x) -->\n\n**Figure 1.** Caption\n<!-- figure: results/figures/g.png -->\n"
    out, missing = BM.insert_tables(text, tmp_path)
    assert out.startswith("![](results/figures/f.png){width=100%}\n\n**Figure 1.**")
    assert missing == ["results/figures/g.png"]
    with pytest.raises(SystemExit):
        BM.insert_tables("<!-- figure: data/raw/x.png -->\n", tmp_path)
