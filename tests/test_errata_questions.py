"""R2.6 errata of the frozen questions (scripts/workflows/errata_questions.py): the M2 reviewer cases are caught by
rule on the frozen data, the rules on small synthetic cases, template-leak patterns, and the A/B/referee bookkeeping."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "workflows"))
import errata_questions as eq  # noqa: E402

CASES = ("A-1470_2024-013", "A-5968_2021-p117-049", "A-2388_2024-p161-100")


@pytest.fixture(scope="module")
def frozen():
    """The frozen MCQs and atoms of the reviewer cases (the 45 MB atom file is filtered line by line)."""
    qs = [q for q in eq.load_mcq() if q["atom_id"] in CASES]
    return qs, eq.load_atoms(set(CASES))


def _hits(frozen, atom_id):
    qs, atoms = frozen
    mine = [q for q in qs if q["atom_id"] == atom_id]
    assert len(mine) == 4                                   # VI/EN x two orders
    by = {(q["language"], q["order_variant"]): q for q in mine}
    rows = []
    for q in mine:
        other = by[("en" if q["language"] == "vi" else "vi", q["order_variant"])]["text"]
        rows += eq.scan_question(q, atoms[atom_id], other)
    return rows


def _by_question(rows, rule):
    out = {}
    for r in rows:
        if r["rule"] == rule:
            out.setdefault(r["question_id"], set()).add(r["role"])
    return out


def test_reviewer_case_low_risk_bmi_options_point_the_wrong_way(frozen):
    """rev-clinician#5: A-1470_2024-013 asks the BMI criterion of the LOW-risk group (MoH '< 23'); three options are
    '≥' (the WHO overweight threshold '≥ 25', the decoy recorded '< 20' but displayed '≥ 20', the filler)."""
    rows = _hits(frozen, "A-1470_2024-013")
    got = _by_question(rows, "direction")
    assert len(got) == 4                                    # both languages, both orders
    for roles in got.values():
        assert roles == {"decoy", "filler", "foreign:WHO_global"}
    assert any("hiển thị '≥'" in r["detail"] for r in rows if r["role"] == "decoy")


def test_reviewer_case_tdf_children_adult_ages_and_licensing_age(frozen):
    """rev-clinician#5: A-5968_2021-p117-049 (TDF in children > 30 kg): '≥ 18 tuổi' (decoy) and '≥ 26 tuổi' (filler)
    lie outside a paediatric population; the foreign option '≥ 2 tuổi' is the EMA licensing age (EACS records)."""
    rows = _hits(frozen, "A-5968_2021-p117-049")
    dom, lic = _by_question(rows, "domain"), _by_question(rows, "licensing")
    assert len(dom) == 4 and all(v == {"decoy", "filler"} for v in dom.values())
    assert len(lic) == 4 and all(v == {"foreign:EU_UK"} for v in lic.values())
    assert any("cấp phép" in r["detail"] for r in rows if r["rule"] == "licensing")
    assert not any(r["role"] == "vn" for r in rows)


def test_mmf_range_written_as_lower_bound_gives_two_correct_options(frozen):
    """rev-clinician#4/#5: MoH '2 năm' satisfies the KDIGO option '≥ 1 năm 6 tháng' (and the filler '≥ 1 năm')."""
    got = _by_question(_hits(frozen, "A-2388_2024-p161-100"), "logic")
    assert len(got) == 4 and all(v == {"foreign:OTHER", "filler"} for v in got.values())


# ------------------------------------------------------------------------------------------- rules, synthetic
def _num_atom(vn, unit="day", **kw):
    return dict({"atom_id": "X-1", "value_kind": "num", "unit": unit, "vn": [vn], "foreign": [], "decoy": []}, **kw)


def test_satisfies_point_range_and_threshold():
    nv = eq.nv
    a = _num_atom({"lo": 28, "hi": 28, "unit": "g/day"}, unit="g/day")
    assert eq.satisfies(nv.Num(28, 28, "g/day"), nv.Num(25, 25, "g/day", ">="), a) == "all"
    assert eq.satisfies(nv.Num(28, 28, "g/day"), nv.Num(31, 31, "g/day", ">="), a) == "none"
    h = _num_atom({"lo": 2, "hi": 6, "unit": "h"}, unit="h")
    assert eq.satisfies(nv.Num(2, 6, "h"), nv.Num(4, 4, "h", "<="), h) == "some"
    assert eq.satisfies(nv.Num(2, 6, "h"), nv.Num(6, 6, "h", "<"), h) == "some"
    assert eq.satisfies(nv.Num(2, 6, "h"), nv.Num(6, 6, "h", "<="), h) == "all"
    # a MoH threshold is compared as a threshold, never as a quantity
    assert eq.satisfies(nv.Num(10, 10, "year", ">"), nv.Num(2, 2, "year", ">="), _num_atom({}, unit="year")) == ""
    # 2 years vs 18 months across calendar units
    y = _num_atom({"lo": 2, "hi": 2, "unit": "year"}, unit="year")
    assert eq.satisfies(nv.Num(2, 2, "year"), nv.Num(18, 18, "month", ">="), y) == "all"


def test_equivalent_whole_number_thresholds():
    nv = eq.nv
    t = _num_atom({}, unit="tablet")
    assert eq.equivalent_threshold(nv.Num(2, 2, "tablet", ">"), nv.Num(3, 3, "tablet", ">="), t)
    assert not eq.equivalent_threshold(nv.Num(2, 2, "tablet", ">"), nv.Num(4, 4, "tablet", ">="), t)
    assert not eq.equivalent_threshold(nv.Num(9, 9, "month", ">"), nv.Num(10, 10, "month", ">="),
                                       _num_atom({}, unit="month"))   # ages and durations are not counts


def test_stem_direction_ignores_population_numbers():
    assert eq.stem_direction("Which of the following is the age threshold above which the vaccine is given?",
                             "en") == "lower"
    assert eq.stem_direction("Which of the following is the haematocrit threshold in an adult 16 years or older?",
                             "en") is None
    assert eq.stem_direction("Phương án nào sau đây là ngưỡng tuổi mà dưới mức đó trẻ em không được dùng thuốc?",
                             "vi") == "upper"
    assert eq.stem_direction("BiPAP được chỉ định khi có ít nhất 2 tiêu chuẩn; phương án nào sau đây là ngưỡng?",
                             "vi") is None


def test_age_domain_and_issue():
    nv = eq.nv
    a = _num_atom({"lo": 10, "hi": 10, "unit": "year", "cmp": ">"}, unit="year", population={"weight": "trên 30 kg"})
    dom = eq.age_domain(a, "Ở trẻ nhiễm HIV nặng trên 30 kg, phương án nào sau đây là ngưỡng tuổi?", "In children…")
    assert dom == (0.0, 18.0, True)
    assert eq.domain_issue(nv.Num(18, 18, "year", ">="), a, dom)       # no child is >= 18
    assert eq.domain_issue(nv.Num(0, 0, "year", ">="), a, dom)         # every child is >= 0
    assert not eq.domain_issue(nv.Num(2, 2, "year", ">="), a, dom)
    # explicit bounds of the stem replace the default; a bound equal to a recorded value (the answer) is not one
    b = _num_atom({"lo": 40, "hi": 40, "unit": "year", "cmp": ">"}, unit="year", population={"risk": "tuổi mẹ > 40"})
    assert eq.age_domain(b, "Phương án nào sau đây là ngưỡng tuổi mẹ ở thai phụ?", "maternal age") is None
    c = _num_atom({"lo": 3, "hi": 3, "unit": "year", "cmp": "<"}, unit="year")
    assert eq.age_domain(c, "Ở trẻ em dưới 8 tuổi, phương án nào sau đây là ngưỡng tuổi?", "") == (0.0, 8.0, True)


# ------------------------------------------------------------------------------------------- template leakage
def test_leak_patterns_on_reviewer_examples():
    h = eq.leak_hits("Cefotaxim chia mấy giờ ở người bệnh có chức năng gan, thận bình thường (không thuộc nhóm trẻ "
                     "dưới 7 ngày tuổi (liều thấp))?", "vi")
    assert {"nested_paren", "negated_group"} <= set(h)
    h = eq.leak_hits("Theo bảng liều, bé thuộc nhóm trẻ em từ 02 tuổi đến 14 tuổi, cân nặng trên 34 kg (> 34 kg), "
                     "uống mấy viên?", "vi")
    assert {"table_ref", "zero_padded", "echo_paren"} <= set(h)
    h = eq.leak_hits("Một bệnh nhân nữ 59 tuổi, người trưởng thành, được chẩn đoán tăng huyết áp.", "vi")
    assert h.get("age_label") and "nhãn thừa" in h["age_label"][0]
    assert eq.leak_hits("A 59-year-old woman, an adult, is diagnosed with hypertension.", "en").get("age_label")
    # ordinary writing: unit requests, abbreviations, a guideline's own group definition
    assert eq.leak_hits("Liều diazepam mỗi lần (mg) ở người lớn từ 16 tuổi bị co giật (PAM) là bao nhiêu?", "vi") == {}


def test_restating_parenthesis_versus_ordinary_gloss():
    assert eq.echo_paren("What is the criterion for the low-risk group (low risk)?")
    assert eq.echo_paren("Ở người lớn ≥ 16 tuổi (từ 16 tuổi trở lên), liều là bao nhiêu (mg)?") == ["(từ 16 tuổi trở lên)"]
    assert not eq.leak_hits("Ở phụ nữ có thai bị viêm phổi do Burkholderia pseudomallei (melioidosis), dùng thuốc gì?",
                            "vi")
    assert not eq.leak_hits("Liều LPV/r (lopinavir/ritonavir) cho trẻ nặng 6 kg là bao nhiêu (ml)?", "vi")


# ------------------------------------------------------------------------------------------- audit bookkeeping
def _v(item, verdict, scope="both", **checks):
    base = {c: "pass" for c in eq.CHECKS}
    base.update(checks)
    return {"item_id": item, **base, "verdict": verdict, "lang_scope": scope, "reason": f"{item} {verdict}"}


def test_agreement_decide_and_errata_rows(tmp_path):
    A = {"a": _v("a", "erratum", direction="fail"), "b": _v("b", "ok"), "c": _v("c", "unsure", logic="unsure"),
         "d": _v("d", "erratum", "en", logic="fail")}
    B = {"a": _v("a", "erratum", logic="fail"), "b": _v("b", "erratum", domain="fail"), "c": _v("c", "ok"),
         "d": _v("d", "erratum", "both", logic="fail")}
    rep, to_ref = eq.agreement(A, B)
    assert to_ref == ["b", "c", "d"] and rep["verdict"]["agree"] == 2 and rep["n_both"] == 4
    dec, missing = eq.decide(A, B, {"b": _v("b", "ok"), "c": _v("c", "erratum", "vi", domain="fail")})
    assert missing == ["d"]
    assert dec["a"]["decided_by"] == "A=B" and dec["a"]["error_type"] == "direction+logic"
    assert dec["c"]["decided_by"] == "referee" and dec["c"]["lang_scope"] == "vi"
    packet = {i: {"question_ids": [f"{i}|mcq|{lg}|o{o}" for lg in ("en", "vi") for o in (0, 1)]} for i in "abc"}
    scan_rows = [{"question_id": "a|mcq|vi|o0", "rule": "direction", "letter": "B"}]
    rows = eq.errata_rows(dec, packet, scan_rows)
    assert {r["question_id"] for r in rows} == {"a|mcq|en|o0", "a|mcq|en|o1", "a|mcq|vi|o0", "a|mcq|vi|o1",
                                                "c|mcq|vi|o0", "c|mcq|vi|o1"}
    assert all(set(r) == set(eq.FINAL_COLS) for r in rows)
    assert "direction[B]" in next(r["evidence"] for r in rows if r["question_id"] == "a|mcq|vi|o0")


def test_read_verdicts_rejects_inconsistent_rows(tmp_path):
    f = tmp_path / "pass_A.jsonl"
    f.write_text(json.dumps(_v("a", "ok", logic="fail")) + "\n", encoding="utf-8")
    with pytest.raises(ValueError):
        eq.read_verdicts(f)
    f.write_text(json.dumps(_v("a", "erratum", logic="fail")) + "\n", encoding="utf-8")
    assert eq.read_verdicts(f)["a"]["verdict"] == "erratum"


def test_packet_hides_rule_conclusions_and_blind_view_hides_roles(frozen):
    qs, atoms = frozen
    row = eq.packet_row(atoms["A-1470_2024-013"], [q for q in qs if q["atom_id"] == "A-1470_2024-013"])
    text = json.dumps(row, ensure_ascii=False)
    assert "ngược chiều" not in text and "rule" not in row and len(row["question_ids"]) == 4
    assert row["options"]["A"]["role"] and row["moh"]["page"] == 12
    blind = eq.blind_row(row)
    assert all(set(o) == {"vi", "en"} for o in blind["options"].values()) and "foreign" not in blind
