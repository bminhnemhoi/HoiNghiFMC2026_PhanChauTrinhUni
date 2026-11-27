"""Temporary tests for the T1.13 functions added to vnsoc.fmc (tests/ is outside this agent's write scope;
proposed for tests/test_fmc_fulltext.py)."""
from vnsoc import fmc

MD = """<!-- comment line -->
# x

## TIÊU ĐỀ

Tên bài

## TÓM TẮT

### Đặt vấn đề

a b

### Mục tiêu

c

### Phương pháp

d

### Kết quả

e {{k.one}}

### Kết luận

f

### Từ khóa

x; y; z

## TITLE

Title

## ABSTRACT

### Background

a

### Objectives

b

### Methods

c

### Results

d {{k.one|en}}

### Conclusion

e

### Keywords

p; q; r

## I. ĐẶT VẤN ĐỀ

Câu một [@b2020]. Câu hai [@a2019; @b2020; @c2021].

## II. ĐỐI TƯỢNG VÀ PHƯƠNG PHÁP NGHIÊN CỨU

#### 2.1. Đối tượng.
Văn bản [@d2022].

**Bảng 1.** Tên bảng
| A | B |
| --- | --- |
| x | y [@a2019] |
*Ghi chú bảng.*

![**Hình 1.** Tên hình.](results/figures/x.png)

## III. KẾT QUẢ

Kết quả.

## IV. BÀN LUẬN

Bàn luận liền. Việc kiểm tra lại chỉ do AI thực hiện, chưa có người duyệt.

## V. KẾT LUẬN

Kết luận.

## TÀI LIỆU THAM KHẢO

<!-- generated -->

## GHI CHÚ CUỐI

Bài báo chưa được đăng trên tạp chí khoa học trong nước hoặc quốc tế.
"""


def test_render_placeholders():
    out, missing = fmc.render_placeholders("a {{k.one}} b {{k.one|en}} {{=1.2.0}} {{k.none}}",
                                           {"k.one": {"display": "1.234,5"}})
    assert out == "a 1.234,5 b 1,234.5 1.2.0 {{k.none}}" and missing == {"k.none"}


def test_parse_and_number():
    d = fmc.parse_fulltext(MD)
    assert d["title_vi"] == "Tên bài" and d["title_en"] == "Title"
    assert tuple(d["vi"]) == fmc.FT_ABS_VI and tuple(d["en"]) == fmc.FT_ABS_EN and d["vi"]["Kết quả"] == "e {{k.one}}"
    assert [h for h, _ in d["sections"]] == list(fmc.FT_SECTIONS)
    sec2 = d["sections"][1][1]
    assert sec2[0] == ("p", "Văn bản [@d2022].", "2.1. Đối tượng.")
    assert sec2[1][0] == "table" and sec2[1][2] == [["A", "B"], ["x", "y [@a2019]"]] and sec2[1][3] == "*Ghi chú bảng.*"
    assert sec2[2] == ("figure", "**Hình 1.** Tên hình.", "results/figures/x.png")
    order = fmc.number_citations(d)
    assert order == ["b2020", "a2019", "c2021", "d2022"]
    assert d["sections"][0][1][0][1] == "Câu một [1]. Câu hai [1–3]."
    assert d["sections"][1][1][1][2][1][1] == "y [2]"
    assert d["end_note"] == fmc.FT_UNPUBLISHED


def test_checks_flag_problems():
    d = fmc.parse_fulltext(MD)
    cited = fmc.number_citations(d)
    probs = fmc.fulltext_checks(d, cited, set(cited))
    assert any("tài liệu tham khảo" in p for p in probs)          # 4 < 10 references
    assert any("placeholder" in p for p in probs)
    d2 = fmc.parse_fulltext(MD.replace("Bàn luận liền.", "Bàn luận độc lập."))
    assert any("độc lập" in p for p in fmc.fulltext_checks(d2, cited, set(cited)))


def test_compress_and_pages():
    assert fmc._compress([1, 2]) == "1, 2" and fmc._compress([1, 2, 3, 5]) == "1–3, 5"
    assert fmc._pages("7444-7453") == "7444-53" and fmc._pages("e95867-e95867") == "e95867"
    assert fmc._pages("60-69") == "60-9" and fmc._pages("404-413") == "404-13" and fmc._pages("707-730") == "707-30"


def test_sentence_case_and_vancouver():
    assert fmc.sentence_case("Healthy LLMs? Benchmarking LLM Knowledge of UK Government") == \
        "Healthy LLMs? Benchmarking LLM knowledge of UK government"
    assert fmc.sentence_case("Retrieval-Augmented Benchmarking in Kenyan Care: A Methodology Paper") == \
        "Retrieval-augmented benchmarking in Kenyan care: a methodology paper"
    assert fmc.sentence_case("The Impact on LLM‐Based Recommendations for Chronic Hepatitis B") == \
        "The impact on LLM‐based recommendations for chronic hepatitis B"
    r = {"authors": "Bazerbachi N, Bentegeac R, Pistilli G, et al.", "year": 2026,
         "title": "Cultural bias in large language models’ ability to follow neuroradiology guidelines",
         "venue": "European Radiology 36(10):7444-7453", "doi": "10.1007/s00330-026-12634-0"}
    assert fmc.vancouver(r) == ("Bazerbachi N, Bentegeac R, Pistilli G, et al. Cultural bias in large language models’ "
                                "ability to follow neuroradiology guidelines. Eur Radiol. 2026;36(10):7444-53. "
                                "doi:10.1007/s00330-026-12634-0")
    a = {"authors": "Wang Z, Suresh H", "year": 2026, "venue": "arXiv preprint", "doi": "10.48550/arXiv.2606.00333",
         "title": "Which Institutional Frameworks Do Chatbots Assume? Auditing Jurisdictional Defaults"}
    assert fmc.vancouver(a) == ("Wang Z, Suresh H. Which institutional frameworks do chatbots assume? Auditing "
                                "jurisdictional defaults [Preprint]. arXiv; 2026. doi:10.48550/arXiv.2606.00333")
    p = {"authors": "Wu W, Xu X, Gao C, et al.", "year": 2025, "doi": "10.18653/v1/2025.findings-emnlp.38",
         "title": "Assessing and Mitigating Medical Knowledge Drift",
         "venue": "Findings of the Association for Computational Linguistics: EMNLP 2025:707-730"}
    assert fmc.vancouver(p) == ("Wu W, Xu X, Gao C, et al. Assessing and mitigating medical knowledge drift. In: "
                                "Findings of the Association for Computational Linguistics: EMNLP 2025; 2025. "
                                "p. 707-30. doi:10.18653/v1/2025.findings-emnlp.38")
