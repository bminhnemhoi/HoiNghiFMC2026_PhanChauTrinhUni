"""D43(4): the value-evidence gate reads pptx/docx text, ignores the reader's page marks, flags scanned PDFs without an
OCR sidecar and anti-bot pages (vnsoc.match.sources, vnsoc.extract.pilot_merge.source_warnings)."""
import io
import zipfile

from vnsoc.match import sources as S


def _pptx(slides: list[str]) -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        for i, text in enumerate(slides, 1):
            z.writestr(f"ppt/slides/slide{i}.xml",
                       f'<p:sld><a:p><a:r><a:t>{text}</a:t></a:r></a:p><a:p><a:r><a:t>x</a:t></a:r></a:p></p:sld>')
    return b.getvalue()


def test_pptx_text_in_slide_order_with_page_marks():
    t = S.ooxml_text(_pptx(["HbA1c &lt; 7%", "LDL-C 70 mg/dL"]))
    assert "[[page 1]]" in t and "[[page 2]]" in t
    assert t.index("HbA1c < 7%") < t.index("LDL-C 70 mg/dL")
    assert S.ooxml_text(b"not a zip") is None
    assert "LDL-C 70" in S._to_text(_pptx(["LDL-C 70 mg/dL"]), "text/html")


def test_scanned_pdf_pages_use_ocr_sidecar(tmp_path, monkeypatch):
    import pymupdf as fitz

    doc = fitz.open()
    doc.new_page()                                     # a page with no text layer (like a scan)
    data = doc.tobytes()
    monkeypatch.setattr(S, "ocr_dir", lambda sha, root=None: tmp_path)
    assert S.pdf_to_text(data, "ab" * 32).strip() == "[[page 1]]"
    (tmp_path / "p001.txt").write_text("BMI 23 kg/m2 overweight", encoding="utf-8")
    assert "BMI 23" in S.pdf_to_text(data, "ab" * 32)


def test_page_marks_are_not_evidence(monkeypatch):
    from vnsoc.extract import pilot_merge as PM

    rec = {"foreign": [{"source": "s", "page_sha256": "f" * 64, "values": [{"lo": 23, "hi": 23}]}]}
    monkeypatch.setattr(S, "source_kind", lambda sha, root=None: "pdf")
    monkeypatch.setattr(S, "folded_text", lambda sha, root=None: "[[page 23]] chỉ có chữ, không có giá trị")
    assert PM.source_warnings(rec, set(), None)                       # 23 only in the page mark -> missing
    monkeypatch.setattr(S, "folded_text", lambda sha, root=None: "[[page 2]] bmi ≥ 23 kg/m2")
    assert PM.source_warnings(rec, set(), None) == []
    monkeypatch.setattr(S, "source_kind", lambda sha, root=None: "scanned")
    assert "PDF quét" in PM.source_warnings(rec, set(), None)[0]


def test_block_page_pattern():
    assert S.BLOCK_RE.search("Just a moment... Checking your browser")
    assert not S.BLOCK_RE.search("WHO guidelines for malaria")



def test_drug_aliases_count_as_evidence(monkeypatch):
    """A key drug is evidenced by its key or any registered alias (acetaminophen = paracetamol)."""
    from vnsoc.extract import pilot_merge as PM

    rec = {"foreign": [{"source": "s", "page_sha256": "f" * 64, "values": [{"key_drugs": ["paracetamol"]}]}]}
    monkeypatch.setattr(S, "source_kind", lambda sha, root=None: "pdf")
    monkeypatch.setattr(S, "folded_text", lambda sha, root=None: "give acetaminophen 15 mg/kg")
    assert PM.source_warnings(rec, set(), None) == []
    monkeypatch.setattr(S, "folded_text", lambda sha, root=None: "give ibuprofen")
    assert PM.source_warnings(rec, set(), None)
    rec2 = {"foreign": [{"source": "s", "page_sha256": "f" * 64, "values": [{"key_drugs": ["tenofovir-disoproxil"]}]}]}
    monkeypatch.setattr(S, "folded_text", lambda sha, root=None: "tenofovir disoproxil fumarate")
    assert PM.source_warnings(rec2, set(), None) == []



def test_large_and_small_numbers_are_searched_as_printed():
    """'1e+06' never occurs in a source: numbers are searched as '1000000' (and its grouped forms)."""
    from vnsoc.extract import pilot_merge as PM

    assert PM._num_text(1000000.0) == "1000000" and PM._num_text(0.5) == "0.5" and PM._num_text(2e-05) == "0.00002"
