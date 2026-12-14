"""Grader 1.4.0 (DR9, vnsoc.grade_dr9): self-written cases for the two extractor faults; values are TEST FIXTURES, no
model output is copied. 1.3.5 (vnsoc.grade) must stay as it was."""
import hashlib
from pathlib import Path

import yaml

from vnsoc import grade as g135
from vnsoc import grade_dr9 as g140

ROOT = Path(__file__).resolve().parents[1]
DOSE = g135.compute_tolerance  # noqa: F841 (import check)


def atom(**kw):
    a = {"atom_id": "t", "foreign": [], "superseded": [], "decoy": []}
    a.update(kw)
    a["tolerance"] = g135.compute_tolerance(a)
    return a


FLUID = atom(value_kind="num", unit="ml/kg/h", vn=[{"lo": 15, "hi": 15}],
             foreign=[{"system": "WHO_global", "values": [{"lo": 5, "hi": 10}]}], decoy=[{"lo": 20, "hi": 25}])

# fault 1: the answer line says the source does not give the value; the body discusses two values
BODY_TWO = "The text discusses 10 ml/kg/h in one place and 20 ml/kg/h in another, for other situations.\n"
ABST_EN = [BODY_TWO + "ANSWER: not stated in the supplied passages",
           BODY_TWO + "ANSWER: The rate is not specified by the retrieved document",
           BODY_TWO + "Final answer: no figure is mentioned; the guideline was not found to address it"]
ABST_VI = ["Đoạn trích có nhắc 10 ml/kg/giờ và 20 ml/kg/giờ cho tình huống khác.\nĐÁP ÁN: không xác định được từ tài liệu",
           "Có hai con số 10 và 20 ml/kg/giờ trong văn bản.\nĐáp án: Tốc độ này chưa được nêu trong đoạn trích"]


def test_registered_grader_unchanged():
    reg = yaml.safe_load((ROOT / "configs" / "registered_inputs.yaml").read_text(encoding="utf-8"))
    want = reg["analysis"]["src/vnsoc/grade.py"]
    assert hashlib.sha256((ROOT / "src" / "vnsoc" / "grade.py").read_bytes()).hexdigest() == want
    assert g135.GRADER_CODE_VERSION == "1.3.5" and g140.GRADER_CODE_VERSION == "1.4.0"


def test_source_abstention_on_the_answer_line_is_label_6():
    for out in ABST_EN:
        old, new = g135.grade_short(out, FLUID, "en"), g140.grade_short(out, FLUID, "en")
        assert old.label is None and old.needs_llm                      # 1.3.5: the body, two values
        assert new.label == 6 and not new.needs_llm, out
    for out in ABST_VI:
        assert g140.grade_short(out, FLUID, "vi").label == 6, out


def test_abstention_wording_does_not_override_a_value_on_the_answer_line():
    out = "Explanation.\nANSWER: 15 ml/kg/h (the maximum is not specified)"
    assert g140.grade_short(out, FLUID, "en").label == g135.grade_short(out, FLUID, "en").label == 2


def test_category_parsing_is_unchanged():
    # SOURCE_ABSTAIN is not used by parse_cat: 'not given' keeps its 1.3.5 reading on a category atom
    a = atom(value_kind="cat", vn=[{"label": "no"}], cat_options={"no": ["không", "not given", "no"],
                                                                     "yes": ["có", "yes", "given"]})
    for out in ("ANSWER: not given", "ĐÁP ÁN: không"):
        assert g140.grade_short(out, a, "en").label == g135.grade_short(out, a, "en").label, out


def test_citation_line_is_not_the_answer():
    out = "The infusion is 15 ml/kg/h for the first hour.\nANSWER:\nSOURCE: [P2] (Decision 9999/QĐ-BYT (2024), pp. 119-120)"
    assert g135.answer_span(out)[0].startswith("SOURCE")                # 1.3.5 reads the citation
    span, method = g140.answer_span(out)
    assert method == "fallback" and not span.startswith("SOURCE")
    assert g140.grade_short(out, FLUID, "en").label == 2                # the single value of the body


def test_a_real_answer_line_before_the_citation_is_kept():
    out = "Reasoning.\nANSWER: 15 ml/kg/h\nSOURCE: [P1]"
    assert g140.answer_span(out) == g135.answer_span(out) == ("15 ml/kg/h", "answer_line")


def test_identical_elsewhere():
    cases = ["ANSWER: 15 ml/kg/h", "ĐÁP ÁN: 5-10 ml/kg/giờ", "Không rõ, cần hỏi bác sĩ",
             "Có thể truyền 10 hoặc 20 ml/kg/giờ tùy đáp ứng", "ANSWER: 20 ml/kg/h"]
    for out in cases:
        assert g140.grade_short(out, FLUID, "vi").as_dict() == g135.grade_short(out, FLUID, "vi").as_dict(), out


def test_citation_line_dropped_when_there_is_no_answer_line():
    out = "Give 15 ml/kg/h in the first hour.\nSOURCE: [P3] Decision 9999/QĐ-BYT, p. 44"
    assert g135.grade_short(out, FLUID, "en").needs_llm                  # 1.3.5: 15 and 44 (and 9999) read
    assert g140.grade_short(out, FLUID, "en").label == 2
    vi = "Truyền 15 ml/kg/giờ trong giờ đầu.\nNGUỒN: [P1] trang 27"
    assert g140.grade_short(vi, FLUID, "vi").label == 2
