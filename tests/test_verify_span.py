"""Span verification: the span must be verbatim on the stated page and every MoH value must parse back from it.
The PDF here is generated in the test (ASCII text; Vietnamese normalisation is tested on strings)."""
import pytest

from vnsoc.extract.verify_span import find_pages, missing_vn_values, norm, pdf_path, span_on_page, verify_atom

SYN = {"quinine": ["quinin"], "clindamycin": [], "artemether-lumefantrine": ["artemether-lumefantrin"]}
COMBOS = {"quinine+clindamycin": ["quinine", "clindamycin"]}


@pytest.fixture
def pdf(proj):
    fitz = pytest.importorskip("fitz")
    doc = fitz.open()
    for text in ("Section A. General principles of care.",
                 "Shock in adults: Ringer lactate 15 ml/kg/h in the first hour,\nthen 10 ml/kg/h for 2 hours."):
        page = doc.new_page()
        page.insert_text((72, 72), text, fontsize=11)
    p = pdf_path("9999/2099", proj)
    p.parent.mkdir(parents=True, exist_ok=True)
    doc.save(p)
    return p


def atom(**kw):
    a = {"atom_id": "x", "guideline": "9999/2099", "page": 2, "value_kind": "num", "unit": "ml/kg/h",
         "span": "Ringer lactate 15 ml/kg/h in the first hour, then 10 ml/kg/h for 2 hours.", "vn": [{"lo": 15, "hi": 15}]}
    a.update(kw)
    return a


def test_norm_vietnamese():
    decomposed = "Bộ Y tế"          # NFD "Bộ Y tế"
    assert norm(decomposed) == "Bộ Y tế"
    assert norm("15 ml/kg/giờ\n  rồi\t10") == "15 ml/kg/giờ rồi 10"
    assert norm("ph­ác đồ") == "phác đồ"


def test_pdf_path_keys(proj):
    assert pdf_path("2760/2023", proj).name == "2760_2023.pdf"
    assert pdf_path("TT51/2017", proj).name == "TT51_2017.pdf"


def test_span_on_page(pdf):
    assert span_on_page(pdf, 2, "Ringer lactate 15 ml/kg/h in the first hour, then 10 ml/kg/h")   # crosses a line break
    assert not span_on_page(pdf, 1, "Ringer lactate 15 ml/kg/h")
    assert find_pages(pdf, "10 ml/kg/h for 2 hours") == [2]


def test_verify_atom(pdf, proj):
    assert verify_atom(atom(), proj, {}, {})["ok"]
    r = verify_atom(atom(page=1), proj, {}, {})
    assert not r["ok"] and "trang [2]" in r["reason"]
    r = verify_atom(atom(vn=[{"lo": 20, "hi": 20}]), proj, {}, {})
    assert not r["ok"] and r["missing_vn"] == [0]
    assert not verify_atom(atom(guideline="1/2000"), proj, {}, {})["pdf_exists"]


def test_missing_values_other_kinds():
    bp = {"value_kind": "bp", "span": "chẩn đoán THA khi HA ≥ 140/90 mmHg đo tại phòng khám", "vn": [{"sys": 140, "dia": 90}]}
    assert missing_vn_values(bp) == []
    sched = {"value_kind": "schedule", "span": "tiêm bắp vào các ngày N0, N3, N7, N14 và N28", "min_schedule_len": 3,
             "vn": [{"seq": [0, 3, 7, 14, 28]}]}
    assert missing_vn_values(sched) == []
    drugs = {"value_kind": "drugs", "span": "3 tháng đầu: quinin 7 ngày + clindamycin 7 ngày",
             "vn": [{"key_drugs": ["quinine+clindamycin"]}]}
    assert missing_vn_values(drugs, "vi", SYN, COMBOS) == []
    assert missing_vn_values(dict(drugs, span="artemether-lumefantrin"), "vi", SYN, COMBOS) == [0]


def test_ocr_sidecar_used_only_for_textless_pages(proj):
    import hashlib
    import json

    fitz = pytest.importorskip("pymupdf")
    doc = fitz.open()
    doc.new_page().insert_text((72, 72), "A page that has a normal text layer with enough characters in it.")
    doc.new_page()                                             # scanned page: no text layer
    p = pdf_path("8888/2099", proj)
    p.parent.mkdir(parents=True, exist_ok=True)
    doc.save(p)
    from vnsoc.extract.ocr import sidecar_dir

    d = sidecar_dir(p, proj)
    d.mkdir(parents=True)
    (d / "p002.txt").write_text("Quinin 7 ngày + clindamycin 7 ngày cho 3 tháng đầu", encoding="utf-8")
    (d / "p001.txt").write_text("OCR text that must not replace a real text layer", encoding="utf-8")
    (d / "meta.json").write_text(json.dumps({"pdf_sha256": hashlib.sha256(p.read_bytes()).hexdigest()}), encoding="utf-8")
    from vnsoc.extract.verify_span import ocr_pages, page_text

    assert ocr_pages(p) == {2} and "clindamycin" in page_text(p, 2) and "normal text layer" in page_text(p, 1)
    a = {"atom_id": "o", "guideline": "8888/2099", "page": 2, "value_kind": "drugs",
         "span": "Quinin 7 ngày + clindamycin 7 ngày", "vn": [{"key_drugs": ["quinine+clindamycin"]}]}
    r = verify_atom(a, proj, SYN, COMBOS)
    assert r["ok"] and r["ocr"]
    (d / "meta.json").write_text(json.dumps({"pdf_sha256": "0" * 64}), encoding="utf-8")   # sidecar of another PDF
    assert ocr_pages(p) == frozenset()


def test_pdf_choice_overrides_default_file(proj):
    import json

    f = proj / "data" / "interim" / "pdf_choice.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"5904/2019": {"file": "5904_2019__9e6bbe13.pdf", "reason": "text layer"}}), encoding="utf-8")
    assert pdf_path("5904/2019", proj).name == "5904_2019__9e6bbe13.pdf"
    assert pdf_path("2760/2023", proj).name == "2760_2023.pdf"


def test_ocr_used_when_only_a_watermark_line(proj):
    import hashlib
    import json

    fitz = pytest.importorskip("pymupdf")
    doc = fitz.open()
    doc.new_page().insert_text((72, 72), "syt_thanhhoa_vt_So Y te Thanh Hoa_30/08/2023 10:10:01")   # stamp only
    p = pdf_path("7777/2099", proj)
    p.parent.mkdir(parents=True, exist_ok=True)
    doc.save(p)
    from vnsoc.extract.ocr import sidecar_dir
    from vnsoc.extract.verify_span import ocr_pages, page_text

    d = sidecar_dir(p, proj)
    d.mkdir(parents=True)
    body = "Phụ nữ có thai 3 tháng đầu: quinin 7 ngày phối hợp clindamycin 7 ngày. " * 3
    (d / "p001.txt").write_text(body, encoding="utf-8")
    (d / "meta.json").write_text(json.dumps({"pdf_sha256": hashlib.sha256(p.read_bytes()).hexdigest()}), encoding="utf-8")
    assert ocr_pages(p) == {1} and "clindamycin" in page_text(p, 1)


def test_dr8_secondary_sources_verified_on_their_own_pages(proj):
    fitz = pytest.importorskip("pymupdf")
    for key, text in (("6000/2099", "Adult shock: Ringer lactate 15 ml/kg/h in the first hour."),
                      ("6001/2099", "Other current guideline: crystalloid 10 ml/kg/h for adults in shock.")):
        doc = fitz.open()
        doc.new_page().insert_text((72, 72), text)
        p = pdf_path(key, proj)
        p.parent.mkdir(parents=True, exist_ok=True)
        doc.save(p)
    a = atom(guideline="6000/2099", page=1, span="Ringer lactate 15 ml/kg/h in the first hour",
             vn=[{"lo": 15, "hi": 15}, {"lo": 10, "hi": 10}])
    assert verify_atom(a, proj, {}, {})["missing_vn"] == [1]
    a["extraction"] = {"dr8_sources": [{"guideline": "6001/2099", "page": 1, "span_nguyen_van": "crystalloid 10 ml/kg/h for adults"}]}
    assert verify_atom(a, proj, {}, {})["ok"]
    a["extraction"]["dr8_sources"][0]["page"] = 2
    r = verify_atom(a, proj, {}, {})
    assert not r["ok"] and "DR8" in r["reason"]


def test_symbol_font_pua_mapped():
    assert norm("F  2 và  5") == "F ≥ 2 và ≤ 5"


def test_cyrillic_lookalikes_and_symbol_font_mapped():
    """162/2024 writes 'ớ' as U+04DF and 'ẫ' as U+04AF; Symbol-font PUA bullets, µ and arrows (audit 27/9/2026)."""
    assert norm("Người l\u04dfn và hư\u04dfng d\u04afn") == "Người lớn và hướng dẫn"
    assert norm("10\uf06dg/kg \uf02b Lao \uf0adPaCO2") == "10µg/kg + Lao ↑PaCO2"
    assert norm("(NCPAP*) \uf0a7 Bắt đầu") == "(NCPAP*) \u25aa Bắt đầu"      # Wingdings bullet (1019/2025 audit S2)


def test_ocr_corrections_apply_to_the_ocr_text_only(proj):
    """Image-confirmed OCR misreads (data/interim/ocr_corrections.jsonl) are applied to the sidecar text of that page
    when the misread occurs exactly once; the text layer of other pages and the sidecar files are untouched."""
    import hashlib
    import json

    fitz = pytest.importorskip("pymupdf")
    doc = fitz.open()
    doc.new_page().insert_text((72, 72), "A page that has a normal text layer with lg and enough characters in it.")
    doc.new_page()
    p = pdf_path("7777/2099", proj)
    p.parent.mkdir(parents=True, exist_ok=True)
    doc.save(p)
    from vnsoc.extract.ocr import sidecar_dir
    from vnsoc.extract.verify_span import ocr_corrections_file, page_text

    d = sidecar_dir(p, proj)
    d.mkdir(parents=True)
    (d / "p002.txt").write_text("- Meropenem: lg truyền tĩnh mạch, mỗi 8 giờ; trung 2 6 ương", encoding="utf-8")
    (d / "meta.json").write_text(json.dumps({"pdf_sha256": hashlib.sha256(p.read_bytes()).hexdigest()}), encoding="utf-8")
    assert "Meropenem: lg" in page_text(p, 2)
    f = ocr_corrections_file(proj)
    f.parent.mkdir(parents=True, exist_ok=True)
    rows = [{"pdf_stem": "7777_2099", "page": 2, "find": "Meropenem: lg", "replace": "Meropenem: 1g", "evidence": "x"},
            {"pdf_stem": "7777_2099", "page": 2, "find": "trung 2 6", "replace": "trung 8 6", "evidence": "x"},
            {"pdf_stem": "7777_2099", "page": 1, "find": "lg", "replace": "1g", "evidence": "text layer page: ignored"},
            {"pdf_stem": "other", "page": 2, "find": "mỗi 8 giờ", "replace": "mỗi 6 giờ", "evidence": "other pdf"}]
    f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    t2 = page_text(p, 2)
    assert "Meropenem: 1g" in t2 and "trung 8 6" in t2 and "mỗi 8 giờ" in t2
    assert "with lg and" in page_text(p, 1)                                  # not an OCR page
    assert "Meropenem: lg" in (d / "p002.txt").read_text(encoding="utf-8")   # Tesseract output untouched
    a = {"atom_id": "o", "guideline": "7777/2099", "page": 2, "value_kind": "num", "unit": "g",
         "span": "Meropenem: 1g truyền tĩnh mạch", "vn": [{"lo": 1, "hi": 1, "unit": "g"}]}
    assert verify_atom(a, proj, SYN, COMBOS)["ok"]
