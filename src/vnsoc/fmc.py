"""FMC 2026 abstract: check the conference limits and build the DOCX in the official template's format (T1.6/T1.7).

Source = the RENDERED markdown (manuscript/build/fmc/<name>.md, numbers already filled), structured as
"## Ô TÓM TẮT" (Vietnamese web-form box), "## ABSTRACT BOX" (English box), "## VI" and "## EN" (each with
"### <SECTION>" blocks, the first being the title), "## GHI CHÚ" (Vietnamese note) and "## NOTE" (English note).
Limits: web-form box ≤ 500 characters (the form's maxlength=500); title ≤ 150 characters; abstract ≤ 500 words
per language — the organisers' answer to HG1.0 (26/9/2026): 500 words is the limit, 250 only recommended (warning,
counted on the five sections with their headings); 3–5 lower-case keywords separated by ";". ONE LANGUAGE PER FILE
(organisers' answer): a Vietnamese and an English DOCX are built separately, each by filling the conference's own
template (manuscript/fmc/template/, logos and layout kept; plain python-docx layout only if the template is missing).
Format: Times New Roman, title upper-case 13 pt, body 12 pt, line spacing 1.5.

  $PY -m vnsoc.fmc manuscript/build/fmc/abstract_fmc.md   # -> _vi.docx, _en.docx, _box_vi.txt, _box_en.txt
"""
from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

import yaml

from vnsoc.paths import paths

BOX_MAX, TITLE_MAX, WORDS_MAX, WORDS_REC = 500, 150, 500, 250


def parse(md: str) -> dict:
    doc, lang, sec = {"box": "", "box_en": "", "vi": {}, "en": {}, "note": "", "note_en": ""}, None, None
    for line in md.splitlines():
        if line.startswith("## "):
            head = line[3:].strip()
            lang = {"VI": "vi", "EN": "en"}.get(head, "box" if head.startswith("Ô TÓM TẮT") else
                                                 "box_en" if head.upper().startswith("ABSTRACT BOX") else
                                                 "note" if head.startswith("GHI CHÚ") else
                                                 "note_en" if head.upper().startswith("NOTE") else None)
            sec = None
            continue
        if line.startswith("### ") and lang in ("vi", "en"):
            sec = line[4:].strip()
            doc[lang][sec] = ""
            continue
        if not line.strip():
            continue
        if lang in ("vi", "en") and sec:
            doc[lang][sec] = (doc[lang][sec] + " " + line.strip()).strip()
        elif lang in ("box", "box_en"):
            doc[lang] = (doc[lang] + " " + line.strip()).strip()
        elif lang in ("note", "note_en"):             # one line per note item ("LABEL: text")
            doc[lang] = (doc[lang] + "\n" + line.strip()).strip()
    return doc


def words(s: str) -> int:
    return len(re.findall(r"\S+", s))


def body_words(doc: dict, lang: str, headings: bool = True) -> int:
    """Words of the five sections (title and keywords excluded), counted like MS Word (whitespace tokens), with the
    section headings by default — the template's 250-word recommendation applies to the abstract as printed."""
    secs = list(doc[lang].items())[1:-1]
    return sum(words(t) + (words(n + ":") if headings else 0) for n, t in secs)


def warnings(doc: dict) -> list[str]:
    """Over the recommended 250 words (allowed up to 500)."""
    out = []
    for lang in ("vi", "en"):
        n = body_words(doc, lang)
        if n > WORDS_REC:
            out.append(f"{lang}: {n} từ > {WORDS_REC} (khuyến khích; giới hạn {WORDS_MAX})")
    return out


def checks(doc: dict) -> list[str]:
    probs = []
    for key, name in (("box", "ô tóm tắt"), ("box_en", "ô tóm tắt tiếng Anh")):
        box = unicodedata.normalize("NFC", doc.get(key) or "")
        if key == "box_en" and not box:
            continue
        if not box or len(box) > BOX_MAX:
            probs.append(f"{name} {len(box)} ký tự (tối đa {BOX_MAX})")
    for lang in ("vi", "en"):
        secs = list(doc[lang].items())
        if len(secs) < 7:
            probs.append(f"{lang}: thiếu mục (có {len(secs)}, cần tiêu đề + 5 mục + từ khóa)")
            continue
        title, body, kw = secs[0][1], secs[1:-1], secs[-1][1]
        if len(title) > TITLE_MAX:
            probs.append(f"{lang}: tiêu đề {len(title)} ký tự > {TITLE_MAX}")
        n = sum(words(t) for _, t in body)
        if n > WORDS_MAX:
            probs.append(f"{lang}: {n} từ > {WORDS_MAX}")
        kws = [k.strip() for k in kw.split(";") if k.strip()]
        if not 3 <= len(kws) <= 5 or any(k != k.lower() for k in kws):
            probs.append(f"{lang}: từ khóa phải 3–5, viết thường, cách nhau ';' (có {kws})")
        if "{{" in title + kw + "".join(t for _, t in body):
            probs.append(f"{lang}: còn placeholder chưa điền")
    return probs


def build_docx(doc: dict, out: Path, authors: list[dict], lang: str = "vi") -> None:
    """One-language DOCX (the organisers accept one language per file)."""
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt

    d = Document()
    for s in d.sections:
        s.top_margin = s.bottom_margin = Cm(2)
        s.left_margin = s.right_margin = Cm(2.5)
    st = d.styles["Normal"]
    st.font.name, st.font.size = "Times New Roman", Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    st.paragraph_format.line_spacing = 1.5
    st.paragraph_format.space_after = Pt(0)

    def para(text="", bold=False, size=12, align=None, italic=False, label=None):
        p = d.add_paragraph()
        if align:
            p.alignment = align
        if label:
            r = p.add_run(label + ": ")
            r.bold, r.font.size = True, Pt(size)
        r = p.add_run(text)
        r.bold, r.italic, r.font.size = bold, italic, Pt(size)
        return p

    def nm(a):                                      # Vietnamese file: Vietnamese name with diacritics when given
        return a.get("name_vi") or a["name"] if lang == "vi" else a["name"]

    def affil(a):                                   # one language per file: English affiliation in the EN file
        return a.get("affiliation_en") or a["affiliation"] if lang == "en" else a["affiliation"]

    aff = []
    for a in authors:
        if affil(a) not in aff:
            aff.append(affil(a))
    secs = list(doc[lang].items())
    para(secs[0][1].upper(), bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER)
    para(", ".join(f"{nm(a)}{'¹²³⁴⁵'[aff.index(affil(a))]}" for a in authors),
         align=WD_ALIGN_PARAGRAPH.CENTER)
    for k, af in enumerate(aff):
        para(f"{'¹²³⁴⁵'[k]}{af}", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    corr = [a for a in authors if a.get("corresponding") and a.get("email")]
    for a in corr:                                  # corresponding author line (name + e-mail), language of the file
        para(f"{'Tác giả liên hệ' if lang == 'vi' else 'Corresponding author'}: {nm(a)}, {a['email']}",
             align=WD_ALIGN_PARAGRAPH.CENTER, size=11)
    for name, text in secs[1:]:
        para(text, label=name.upper(), align=WD_ALIGN_PARAGRAPH.JUSTIFY)
    note = doc["note"] if lang == "vi" else (doc.get("note_en") or "")
    if note:
        para("")
        para(note, italic=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    d.save(out)


TEMPLATE = Path("manuscript") / "fmc" / "template" / "FMC2026_Huong-dan-viet-Abstract.docx"
# Header lines of the official template, per file language (the template itself is Vietnamese-only; "MẪU" = "form",
# dropped once the form is filled).
HEADER = {"vi": ("HỘI NGHỊ KHOA HỌC FMC - 2026", "TÓM TẮT BÁO CÁO KHOA HỌC"),
          "en": ("FMC 2026 SCIENTIFIC CONFERENCE", "ABSTRACT")}
CORR = {"vi": "Tác giả liên hệ", "en": "Corresponding author"}
SLOTS = ("ĐẶT VẤN ĐỀ", "MỤC TIÊU", "PHƯƠNG PHÁP NGHIÊN CỨU", "KẾT QUẢ", "KẾT LUẬN", "TỪ KHÓA")


def nbsp(text: str) -> str:
    """Keep short units on one line in print: "Bộ Y tế" and "p = 0,15" never break across lines."""
    for w in ("Bộ Y tế", "BỘ Y TẾ"):
        text = text.replace(w, w.replace(" ", " "))
    return text.replace("p = ", "p = ")


def build_docx_template(doc: dict, out: Path, authors: list[dict], lang: str, template: Path) -> None:
    """Fill the conference's own template DOCX (logos in the page header, colours, fonts and layout kept): title,
    authors with superscript affiliation numbers, affiliations, corresponding author, the five sections, keywords and
    the closing note lines ("LABEL: text"); the template's instruction lines (hints, HÌNH THỨC, HẠN NỘP, the topic list
    on page 2) are removed. Body paragraphs get the 1.5 line spacing the template's instructions require."""
    from copy import deepcopy

    from docx import Document
    from docx.shared import Pt, RGBColor
    from docx.text.paragraph import Paragraph

    d = Document(str(template))
    paras = d.paragraphs

    def find(prefix: str, start: int = 0) -> int:
        for i in range(start, len(paras)):
            if paras[i].text.strip().startswith(prefix):
                return i
        raise ValueError(f"mẫu không có đoạn bắt đầu bằng {prefix!r}")

    def fill(p, parts):
        """Replace p's runs by parts [(text, overrides)], each run copying the formatting of p's first run."""
        base = deepcopy(p.runs[0]._element.rPr) if p.runs and p.runs[0]._element.rPr is not None else None
        for r in list(p.runs):
            r._element.getparent().remove(r._element)
        for text, fmt in parts:
            r = p.add_run(text)
            if base is not None:
                r._element.insert(0, deepcopy(base))
            for k, v in fmt.items():
                if k == "color":
                    r.font.color.rgb = RGBColor.from_string(v)
                elif k == "size":
                    r.font.size = Pt(v)
                else:
                    setattr(r.font, k, v)

    def clone_after(p):
        e = deepcopy(p._element)
        p._element.addnext(e)
        return Paragraph(e, p._parent)

    def drop(p):
        p._element.getparent().remove(p._element)

    plain = {"bold": False, "italic": False, "color": "000000"}
    label = {"bold": True, "italic": False, "color": "153D63"}      # the template's heading colour
    nm = (lambda a: a.get("name_vi") or a["name"]) if lang == "vi" else (lambda a: a["name"])
    affil = (lambda a: a.get("affiliation_en") or a["affiliation"]) if lang == "en" else (lambda a: a["affiliation"])
    aff: list[str] = []
    for a in authors:
        if affil(a) not in aff:
            aff.append(affil(a))

    i_conf, i_form = find("HỘI NGHỊ KHOA HỌC"), find("MẪU")
    fill(paras[i_conf], [(HEADER[lang][0], {})])
    fill(paras[i_form], [(HEADER[lang][1], {})])
    secs = list(doc[lang].items())
    i_title = find("TIÊU ĐỀ")
    fill(paras[i_title], [(nbsp(secs[0][1].upper()), {})])
    i_au = find("Tên đầy đủ tác giả")
    parts = []
    for k, a in enumerate(authors):
        parts += [((", " if k else "") + nm(a), {"superscript": False}),
                  (str(aff.index(affil(a)) + 1), {"superscript": True})]
    fill(paras[i_au], parts)
    paras[i_au].paragraph_format.first_line_indent = 0  # the template indents these centred lines (bad wrapping)
    aff_slots = [p for p in paras[i_au + 1:find("[Tên của")] if "Khoa/" in p.text]
    while len(aff_slots) < len(aff):
        aff_slots.append(clone_after(aff_slots[-1]))
    for k, p in enumerate(aff_slots):
        if k >= len(aff):
            drop(p)
            continue
        fill(p, [(str(k + 1), {"superscript": True}),
                 (aff[k] + (";" if k < len(aff) - 1 else ""), {"superscript": False})])
        p.paragraph_format.first_line_indent = 0
    corr = [a for a in authors if a.get("corresponding") and a.get("email")]
    paras = d.paragraphs
    hint_au = paras[find("[Tên của")]
    if corr:
        fill(hint_au, [(f"{CORR[lang]}: {nm(corr[0])}, {corr[0]['email']}", dict(plain, size=11))])
    else:
        drop(hint_au)
    drop(paras[find("[Tiêu đề")])
    paras = d.paragraphs

    slots = [next(i for i, p in enumerate(paras) if p.text.strip().startswith(s)) for s in SLOTS]
    if len(secs) != len(SLOTS) + 1:
        raise ValueError(f"{lang}: cần tiêu đề + {len(SLOTS)} mục, có {len(secs)}")
    for k, (i, (name, text)) in enumerate(zip(slots, secs[1:])):   # as in the template: no-break space after a
        sep = ": " if k == len(SLOTS) - 1 else ": "             # section heading, plain space after TỪ KHÓA
        fill(paras[i], [(f"{name.upper()}{sep}", label), (nbsp(text), plain)])
    for p in paras[slots[0]:slots[-1] + 1]:
        p.paragraph_format.line_spacing = 1.5

    i_form_note, i_deadline = find("HÌNH THỨC:"), find("HẠN NỘP")
    note_p = paras[i_form_note]
    lines = [x for x in (doc["note"] if lang == "vi" else doc.get("note_en") or "").split("\n") if x.strip()]
    tail = [note_p]
    for _ in lines[1:]:
        tail.append(clone_after(tail[-1]))
    for p, line in zip(tail, lines):
        head, sep, rest = line.partition(": ")
        fill(p, [(f"{head.upper()}: ", label), (rest, plain)] if sep and head.isupper() else [(line, plain)])
        p.paragraph_format.line_spacing = 1.5
    if not lines:
        drop(note_p)
    for p in paras[i_deadline:]:                    # deadline line and the topic list page
        drop(p)
    out.parent.mkdir(parents=True, exist_ok=True)
    d.save(str(out))


# T1.12 — the re-submission after acceptance (FMC email 17/10/2026, poster P5): the new guideline template holds the
# Vietnamese and the English abstract in ONE file, each at most 250 words (a hard limit now, no longer a recommendation).
TEMPLATE_V2 = Path("manuscript") / "fmc" / "template" / "FMC2026_Abstract-guidelines_v2.docx"
WORDS_FINAL = 250
SLOTS_EN = ("BACKGROUND", "OBJECTIVES", "METHODS", "RESULTS", "CONCLUSION")


def final_checks(doc: dict) -> list[str]:
    """Hard limits of the new guideline: title + 5 sections + keywords per language, at most 250 words per language
    (the five sections with their headings, as printed), 3–5 lower-case keywords separated by ';', no placeholder."""
    probs = []
    for lang in ("vi", "en"):
        secs = list(doc[lang].items())
        if len(secs) != 7:
            probs.append(f"{lang}: cần tiêu đề + 5 mục + từ khóa, có {len(secs)}")
            continue
        n = body_words(doc, lang)
        if n > WORDS_FINAL:
            probs.append(f"{lang}: {n} từ > {WORDS_FINAL}")
        kws = [k.strip() for k in secs[-1][1].split(";") if k.strip()]
        if not 3 <= len(kws) <= 5 or any(k != k.lower() for k in kws):
            probs.append(f"{lang}: từ khóa phải 3–5, viết thường, cách nhau ';' (có {kws})")
        if any("{{" in t for _, t in secs):
            probs.append(f"{lang}: còn placeholder chưa điền")
    if [s.upper() for s in list(doc["en"])[1:6]] != list(SLOTS_EN):
        probs.append(f"en: tên mục phải là {SLOTS_EN} như mẫu")
    return probs



def _set_props(d, authors: list[dict], title: str, subject: str) -> None:
    """Document properties of a submitted file: the corresponding author, the paper title and what the file is (the
    conference templates otherwise carry their own authors, e.g. the organisers' staff)."""
    import datetime as _dt

    corr = next((a for a in authors if a.get("corresponding")), authors[0])
    name = corr.get("name_vi") or corr["name"]
    cp = d.core_properties
    cp.author, cp.last_modified_by = name, name
    cp.title, cp.subject = title, subject
    cp.keywords, cp.comments = "FMC 2026; P5", ""
    now = _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0, tzinfo=None)
    cp.created, cp.modified = now, now


def build_docx_final(doc: dict, out: Path, authors: list[dict], template: Path) -> None:
    """Fill the new two-language template (logos in the page header kept): Vietnamese part (title, authors with
    superscript numbers, one affiliation per line, the five sections, keywords), then the English part (same, the
    affiliations on one line as in the template, a KEYWORDS line added since the template has none). The template's
    hint lines, HƯỚNG DẪN and GUIDELINES are removed; body line spacing 1.15 as in the Vietnamese part."""
    from copy import deepcopy

    from docx import Document
    from docx.shared import Pt, RGBColor
    from docx.text.paragraph import Paragraph

    d = Document(str(template))

    def find(prefix: str, start: int = 0) -> int:
        ps = d.paragraphs
        for i in range(start, len(ps)):
            if ps[i].text.strip().startswith(prefix):
                return i
        raise ValueError(f"mẫu không có đoạn bắt đầu bằng {prefix!r}")

    def fill(p, parts):
        base = deepcopy(p.runs[0]._element.rPr) if p.runs and p.runs[0]._element.rPr is not None else None
        for r in list(p.runs):
            r._element.getparent().remove(r._element)
        for text, fmt in parts:
            r = p.add_run(text)
            if base is not None:
                r._element.insert(0, deepcopy(base))
            for k, v in fmt.items():
                if k == "color":
                    r.font.color.rgb = RGBColor.from_string(v)
                elif k == "size":
                    r.font.size = Pt(v)
                else:
                    setattr(r.font, k, v)

    def clone_after(p):
        e = deepcopy(p._element)
        p._element.addnext(e)
        return Paragraph(e, p._parent)

    def drop(p):
        p._element.getparent().remove(p._element)

    plain = {"bold": False, "italic": False, "superscript": False, "color": "000000", "size": 12}
    label = {"bold": True, "italic": False, "superscript": False, "color": "153D63", "size": 12}
    sup = dict(plain, superscript=True)

    def byline(lang):
        nm = (lambda a: a.get("name_vi") or a["name"]) if lang == "vi" else (lambda a: a["name"])
        affil = (lambda a: a["affiliation"]) if lang == "vi" else (lambda a: a.get("affiliation_en") or a["affiliation"])
        aff: list[str] = []
        for a in authors:
            if affil(a) not in aff:
                aff.append(affil(a))
        parts = []
        for k, a in enumerate(authors):
            parts += [((", " if k else "") + nm(a), plain), (str(aff.index(affil(a)) + 1), sup)]
        return parts, aff

    def sections(lang, first: int, last: int):
        """Fill the five section slots between paragraph indices [first, last) and append the keywords line."""
        secs = list(doc[lang].items())
        names = SLOTS[:5] if lang == "vi" else SLOTS_EN
        ps = d.paragraphs
        slots = [next(i for i in range(first, last) if ps[i].text.strip().upper().startswith(s)) for s in names]
        for i, (name, text) in zip(slots, secs[1:6]):
            fill(ps[i], [(f"{name.upper()}: ", label), (nbsp(text), plain)])
            ps[i].paragraph_format.line_spacing = 1.15
        return ps[slots[-1]], secs[-1]

    # Vietnamese part
    fill(d.paragraphs[find("TIÊU ĐỀ")], [(nbsp(doc["vi"]["TIÊU ĐỀ"].upper()), {"size": 13})])
    drop(d.paragraphs[find("[Tiêu đề")])
    parts, aff = byline("vi")
    i_au = find("Tên đầy đủ tác giả")
    fill(d.paragraphs[i_au], parts)
    slots = [p for p in d.paragraphs[i_au + 1:find("[Tên của")] if "Khoa/" in p.text]
    while len(slots) < len(aff):
        slots.append(clone_after(slots[-1]))
    for k, p in enumerate(slots):
        if k >= len(aff):
            drop(p)
            continue
        fill(p, [(str(k + 1), sup), (aff[k] + (";" if k < len(aff) - 1 else ""), plain)])
        p.paragraph_format.first_line_indent = 0
    drop(d.paragraphs[find("[Tên của")])
    i_vi_end = find("HƯỚNG DẪN")
    _, (kname, kw) = sections("vi", find("ĐẶT VẤN ĐỀ"), i_vi_end)
    fill(d.paragraphs[find("TỪ KHÓA")], [(f"{kname.upper()}: ", label), (kw, plain)])
    drop(d.paragraphs[find("HƯỚNG DẪN")])

    # English part on its own page: the template's empty paragraphs between the parts (they push it to a third
    # page) are removed, except any holding a section break
    i_kw, i_title = find("TỪ KHÓA"), find("TITLE OF ARTICLE")
    for p in d.paragraphs[i_kw + 1:i_title]:
        if not p.text.strip() and not p._element.xpath(".//w:sectPr"):
            drop(p)
    d.paragraphs[find("TITLE OF ARTICLE")].paragraph_format.page_break_before = True
    fill(d.paragraphs[find("TITLE OF ARTICLE")], [(doc["en"]["TITLE"].upper(), {"size": 13})])
    drop(d.paragraphs[find("[upper case")])
    parts, aff = byline("en")
    i_au = find("Author name")
    fill(d.paragraphs[i_au], parts)
    aff_parts = []
    for k, a in enumerate(aff):
        aff_parts += [(str(k + 1), sup), (a + ("; " if k < len(aff) - 1 else ""), plain)]
    fill(d.paragraphs[i_au + 1], aff_parts)
    i_en_end = find("GUIDELINES")
    last, (kname, kw) = sections("en", find("BACKGROUND"), i_en_end)
    kp = clone_after(last)
    fill(kp, [(f"{kname.upper()}: ", label), (kw, plain)])
    drop(d.paragraphs[find("GUIDELINES")])
    _set_props(d, authors, " ".join(str(next(iter(doc["vi"].values()))).split()),
               "FMC 2026 — Abstract hoàn thiện (tiếng Việt và tiếng Anh), mã đề tài P5")
    out.parent.mkdir(parents=True, exist_ok=True)
    d.save(str(out))


def main_final(src: Path) -> int:
    """Build manuscript/build/fmc/final/FMC2026_P5_Abstract_VI-EN.docx from the rendered final markdown."""
    doc = parse(src.read_text(encoding="utf-8"))
    probs = final_checks(doc)
    for p in probs:
        print("LỖI", p)
    if probs:
        return 1
    cfg = yaml.safe_load((paths().configs / "project.yaml").read_text(encoding="utf-8"))
    out = src.parent / "final" / "FMC2026_P5_Abstract_VI-EN.docx"
    build_docx_final(doc, out, cfg["authors"], paths().root / TEMPLATE_V2)
    print(f"VI {body_words(doc, 'vi')} từ; EN {body_words(doc, 'en')} từ (5 mục, kể cả tên mục; tối đa {WORDS_FINAL}) "
          f"-> {out} ({out.stat().st_size} bytes)")
    return 0


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    src = Path(argv[0])
    if "--final" in argv:
        return main_final(src)
    doc = parse(src.read_text(encoding="utf-8"))
    probs = checks(doc)
    for p in probs:
        print("LỖI", p)
    for w in warnings(doc):
        print("CẢNH BÁO", w)
    cfg = yaml.safe_load((paths().configs / "project.yaml").read_text(encoding="utf-8"))
    sizes = {}
    template = paths().root / TEMPLATE
    for lang in ("vi", "en"):
        out = src.with_name(f"{src.stem}_{lang}.docx")
        if template.exists():                       # the conference's own template (logos, layout)
            build_docx_template(doc, out, cfg["authors"], lang, template)
        else:
            build_docx(doc, out, cfg["authors"], lang)
        sizes[lang] = out.stat().st_size
        if lang == "vi":                            # <stem>.docx = the Vietnamese file (plan checks this name)
            import shutil

            shutil.copyfile(out, src.with_suffix(".docx"))
        box = doc["box"] if lang == "vi" else (doc.get("box_en") or "")
        if box:
            src.with_name(f"{src.stem}_box_{lang}.txt").write_text(unicodedata.normalize("NFC", box) + "\n",
                                                                  encoding="utf-8")
    vi, en = body_words(doc, "vi"), body_words(doc, "en")
    print(f"ô tóm tắt VI {len(unicodedata.normalize('NFC', doc['box']))} ký tự, EN "
          f"{len(unicodedata.normalize('NFC', doc.get('box_en') or ''))} ký tự; VI {vi} từ; EN {en} từ (5 mục, kể cả tên mục); "
          f"DOCX VI {sizes['vi']} bytes, EN {sizes['en']} bytes")
    return 1 if probs else 0


# ---------------------------------------------------------------------------------------------------------------------
# T1.13 — full text (toàn văn) for the FMC 2026 proceedings, in Vietnamese, filled into the conference's Full-Text
# Manuscript template (a_mau_hoi_nghi/, not committed; logos in the page header kept). Source:
# manuscript/fmc/fulltext_fmc.md, structured as
#   "## TIÊU ĐỀ" (Vietnamese title) · "## TÓM TẮT" (### Đặt vấn đề … ### Từ khóa) · "## TITLE" · "## ABSTRACT"
#   (### Background … ### Keywords) · body sections "## I. …" to "## V. …" · "## TÀI LIỆU THAM KHẢO" (generated) ·
#   "## GHI CHÚ CUỐI" (the closing statement on prior publication).
# Body blocks, separated by blank lines: paragraphs ("#### 2.1. Heading" on the line before = run-in heading),
# tables ("**Bảng n.** caption", then pipe rows, optional "*note*" line), figures ("![Hình n. caption](path)").
# Citations: [@key] or [@key1; @key2], numbered in order of first citation (Vancouver). Build:
#   $PY scripts/build_fmc_fulltext.py

FT_TEMPLATE_DIR = Path("a_mau_hoi_nghi")
FT_TEMPLATE_GLOB = "*Full-Text*.docx"          # "FMC2026 - Mẫu toàn văn - Full-Text Manuscript.docx" (NFD file name)
FT_SECTIONS = ("I. ĐẶT VẤN ĐỀ", "II. ĐỐI TƯỢNG VÀ PHƯƠNG PHÁP NGHIÊN CỨU", "III. KẾT QUẢ", "IV. BÀN LUẬN",
               "V. KẾT LUẬN")
FT_ABS_VI = ("Đặt vấn đề", "Mục tiêu", "Phương pháp", "Kết quả", "Kết luận", "Từ khóa")
FT_ABS_EN = ("Background", "Objectives", "Methods", "Results", "Conclusion", "Keywords")
FT_PAGES_MAX, FT_WORDS_MAX, FT_REFS_MIN, FT_REFS_MAX, FT_FLOATS_MAX = 5, 250, 10, 15, 4
FT_UNPUBLISHED = "Bài báo chưa được đăng trên tạp chí khoa học trong nước hoặc quốc tế."
FT_AI_CHECK = "chỉ do AI thực hiện, chưa có người duyệt"   # góp ý BTC FMC 23/11: nói rõ chỉ AI kiểm, chưa có người duyệt
FT_FORBIDDEN = (r"độc lập", r"\bindependent", r"bác sĩ đã duyệt", r"\bA[456]\b", r"\bRQ4\b")
CITE = re.compile(r"\[@([^\]]+)\]")
JOURNAL_ABBREV = {"European Radiology": "Eur Radiol", "Frontiers in Oncology": "Front Oncol",
                  "Liver International": "Liver Int", "Nature Medicine": "Nat Med", "Biometrika": "Biometrika",
                  "JMIR Formative Research": "JMIR Form Res", "BMJ Health & Care Informatics": "BMJ Health Care Inform",
                  "Diabetes Care": "Diabetes Care"}
TITLE_KEEP = {"Vietnam", "Vietnamese", "Kenyan", "Chinese", "German", "Brazilian", "South", "East", "Asia", "Asian",
              "English", "Japanese", "African", "Europe", "European", "American", "Bayesian"}


def render_placeholders(text: str, reg: dict) -> tuple[str, set[str]]:
    """Fill {{key}}, {{key|en}} and {{=constant}} from a registry dict exactly as vnsoc.numbers.render does, for one
    text in memory (the full-text build must not re-render other manuscript files). Returns (text, missing keys)."""
    from vnsoc.numbers import EN, PH, en_format

    missing: set[str] = set()

    def sub(m):
        k = m.group(1)
        if k.startswith("="):
            return k[1:]
        base = k.removesuffix(EN)
        if base not in reg:
            missing.add(k)
            return m.group(0)
        d = str(reg[base]["display"])
        return en_format(d) if k.endswith(EN) else d

    return PH.sub(sub, text), missing


def _strip_comments(md: str) -> str:
    return re.sub(r"<!--.*?-->", "", md, flags=re.S)


def parse_fulltext(md: str) -> dict:
    """Full-text markdown -> {"title_vi", "title_en", "vi": {label: text}, "en": {label: text},
    "sections": [(heading, [block, ...])], "end_note"}. Blocks: ("p", text, run_in_heading | None),
    ("table", caption, rows, note) and ("figure", caption, path). Placeholders are kept as they are."""
    doc: dict = {"title_vi": "", "title_en": "", "vi": {}, "en": {}, "sections": [], "end_note": ""}
    top, sub, chunk, chunks = None, None, [], []

    def flush():
        if chunk:
            chunks.append(list(chunk))
            chunk.clear()

    def close_section():
        flush()
        if top and top not in ("TIÊU ĐỀ", "TÓM TẮT", "TITLE", "ABSTRACT", "TÀI LIỆU THAM KHẢO", "GHI CHÚ CUỐI"):
            doc["sections"].append((top, _blocks(chunks)))
        chunks.clear()

    for line in _strip_comments(md).splitlines():
        if line.startswith("## "):
            close_section()
            top, sub = line[3:].strip(), None
            continue
        if line.startswith("# ") or top is None:
            continue
        if top in ("TÓM TẮT", "ABSTRACT"):
            lang = "vi" if top == "TÓM TẮT" else "en"
            if line.startswith("### "):
                sub = line[4:].strip()
                doc[lang][sub] = ""
            elif line.strip() and sub:
                doc[lang][sub] = (doc[lang][sub] + " " + line.strip()).strip()
            continue
        if top in ("TIÊU ĐỀ", "TITLE", "GHI CHÚ CUỐI"):
            key = {"TIÊU ĐỀ": "title_vi", "TITLE": "title_en", "GHI CHÚ CUỐI": "end_note"}[top]
            if line.strip():
                doc[key] = (doc[key] + " " + line.strip()).strip()
            continue
        if top == "TÀI LIỆU THAM KHẢO":              # generated from the citations
            continue
        if line.strip():
            chunk.append(line.rstrip())
        else:
            flush()
    close_section()
    return doc


def _blocks(chunks: list[list[str]]) -> list[tuple]:
    out: list[tuple] = []
    run_in = None
    for ch in chunks:
        if ch[0].startswith("#### "):
            run_in, ch = ch[0][5:].strip(), ch[1:]
            if not ch:
                continue
        first = ch[0].strip()
        fig = re.match(r"!\[(.*)\]\((.+)\)\s*$", first)
        if fig:
            out.append(("figure", fig.group(1).strip(), fig.group(2).strip()))
        elif first.startswith("**Bảng"):
            rows, note = [], ""
            for ln in ch[1:]:
                s = ln.strip()
                if s.startswith("|"):
                    cells = [c.strip() for c in s.strip("|").split("|")]
                    if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                        rows.append(cells)
                else:
                    note = (note + " " + s).strip()
            out.append(("table", first, rows, note))
        else:
            out.append(("p", " ".join(x.strip() for x in ch), run_in))
            run_in = None
    return out


def _compress(nums: list[int]) -> str:
    """[1, 2, 3, 5] -> '1–3, 5'; two consecutive numbers stay separate ('1, 2')."""
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(f"{nums[i]}–{nums[j]}" if j - i >= 2 else ", ".join(str(n) for n in nums[i:j + 1]))
        i = j + 1
    return ", ".join(out)


def number_citations(doc: dict) -> list[str]:
    """Replace [@key; …] by [n, …] in every body block, numbering keys in order of first citation; returns the keys."""
    order: list[str] = []

    def repl(m):
        nums = []
        for k in (x.strip().lstrip("@") for x in m.group(1).split(";")):
            if k not in order:
                order.append(k)
            nums.append(order.index(k) + 1)
        return "[" + _compress(sorted(set(nums))) + "]"

    for i, (head, blocks) in enumerate(doc["sections"]):
        new = []
        for b in blocks:
            if b[0] == "p":
                new.append(("p", CITE.sub(repl, b[1]), b[2]))
            elif b[0] == "table":
                new.append(("table", CITE.sub(repl, b[1]), [[CITE.sub(repl, c) for c in r] for r in b[2]],
                            CITE.sub(repl, b[3])))
            else:
                new.append(("figure", CITE.sub(repl, b[1]), b[2]))
        doc["sections"][i] = (head, new)
    return order


def sentence_case(title: str) -> str:
    """Vancouver (NLM) article titles: capital only for the first word, the word after '?'/'!', proper nouns
    (TITLE_KEEP) and abbreviations; other plain capitalised words are lower-cased, also after ':'."""
    out, start = [], True
    for tok in title.split(" "):
        parts = re.split(r"([-‐–])", tok)
        new = []
        for p in parts:
            core = p.strip("'’\",.;:?!()")
            if not start and (core == "A" or (re.fullmatch(r"[A-Z][a-z]+", core) and core not in TITLE_KEEP)):
                p = p.replace(core, core.lower(), 1)
            new.append(p)
            if core:
                start = False
        out.append("".join(new))
        if tok.endswith(("?", "!")):
            start = True
    return " ".join(out)


def _pages(p: str) -> str:
    """'7444-7453' -> '7444-53'; 'e95867-e95867' -> 'e95867' (NLM page ranges)."""
    m = re.fullmatch(r"([A-Za-z]*)(\d+)[-–]([A-Za-z]*)(\d+)", p)
    if not m:
        return p
    pre, a, _, b = m.groups()
    if a == b:
        return pre + a
    if len(a) == len(b):
        k = 0
        while k < len(a) - 1 and a[k] == b[k]:
            k += 1
        b = b[k:]
    return f"{pre}{a}-{b}"


def short_authors(s: str) -> str:
    """references.yaml keeps full author lists (from Crossref/DataCite); print all when there are 6 or fewer, otherwise
    the first 3 followed by "et al" (lists already ending in "et al" are kept as they are)."""
    names = [x.strip() for x in str(s or "").strip().rstrip(".").split(",") if x.strip()]
    if not names or names[-1].lower() in ("et al", "et al.") or len(names) <= 6:
        return ", ".join(names)
    return ", ".join(names[:3] + ["et al"])


def vancouver(r: dict) -> str:
    """One references.yaml entry -> a Vancouver (NLM) reference string."""
    import html

    authors = short_authors(html.unescape(r.get("authors") or ""))
    title = sentence_case(" ".join(html.unescape(r.get("title") or "").split()))
    title += "" if title.endswith(("?", "!", ".")) else "."
    venue, year = html.unescape(r.get("venue") or "").strip(), r.get("year")
    if venue.lower().startswith("arxiv"):
        s = f"{authors}. {title[:-1] if title.endswith('.') else title} [Preprint]. arXiv; {year}."
    elif venue.startswith(("Findings of", "Proceedings of")):
        m = re.match(r"^(.*):(\d+[-–]\d+)$", venue)
        name, pages = (m.group(1), _pages(m.group(2))) if m else (venue, "")
        s = f"{authors}. {title} In: {name}; {year}." + (f" p. {pages}." if pages else "")
    else:
        m = re.match(r"^(.*?)\s+(\d+)(?:\(([^)]+)\))?(?::(\S+))?$", venue)
        if m:
            name, vol, iss, pages = m.groups()
            s = (f"{authors}. {title} {JOURNAL_ABBREV.get(name, name)}. {year};{vol}" + (f"({iss})" if iss else "")
                 + (f":{_pages(pages)}" if pages else "") + ".")
        else:
            s = f"{authors}. {title} {venue}. {year}."
    if r.get("doi"):
        s += f" doi:{r['doi']}"
    return s


def ft_words(doc: dict, lang: str) -> int:
    """Words of the five abstract sections with their labels (keywords excluded), counted like MS Word."""
    secs = list(doc[lang].items())[:5]
    return sum(words(t) + words(n + ":") for n, t in secs)


def fulltext_checks(doc: dict, cited: list[str], refs_ok: set[str]) -> list[str]:
    """Hard rules of the full-text template (and of the task) that can be checked on the text."""
    probs = []
    for lang, names in (("vi", FT_ABS_VI), ("en", FT_ABS_EN)):
        if tuple(doc[lang]) != names:
            probs.append(f"{lang}: tóm tắt cần đúng các mục {names}, có {tuple(doc[lang])}")
            continue
        if ft_words(doc, lang) > FT_WORDS_MAX:
            probs.append(f"{lang}: tóm tắt {ft_words(doc, lang)} từ > {FT_WORDS_MAX}")
        kws = [k.strip() for k in doc[lang][names[-1]].split(";") if k.strip()]
        if not 3 <= len(kws) <= 5 or any(k != k.lower() for k in kws):
            probs.append(f"{lang}: từ khóa phải 3–5, viết thường, cách nhau ';' (có {kws})")
    heads = tuple(h for h, _ in doc["sections"])
    if heads[:len(FT_SECTIONS)] != FT_SECTIONS:
        probs.append(f"các phần phải là {FT_SECTIONS}, có {heads}")
    disc = dict(doc["sections"]).get("IV. BÀN LUẬN", [])
    if any(b[0] != "p" or b[2] for b in disc):
        probs.append("Bàn luận phải viết liền: không mục con, bảng hay hình")
    floats = [b for _, bl in doc["sections"] for b in bl if b[0] in ("table", "figure")]
    if len(floats) > FT_FLOATS_MAX:
        probs.append(f"{len(floats)} bảng/hình > {FT_FLOATS_MAX}")
    if not FT_REFS_MIN <= len(cited) <= FT_REFS_MAX:
        probs.append(f"{len(cited)} tài liệu tham khảo (cần {FT_REFS_MIN}–{FT_REFS_MAX})")
    bad = [k for k in cited if k not in refs_ok]
    if bad:
        probs.append(f"tài liệu chưa kiểm (không 'ok' trong citations_verified.json): {bad}")
    body = " ".join(b[1] if b[0] != "table" else b[1] + " " + " ".join(" ".join(r) for r in b[2]) + " " + b[3]
                    for _, bl in doc["sections"] for b in bl)
    allt = " ".join([doc["title_vi"], doc["title_en"], *doc["vi"].values(), *doc["en"].values(), body])
    if "{{" in allt:
        probs.append("còn placeholder chưa điền")
    if FT_AI_CHECK not in body:
        probs.append(f"thiếu câu '{FT_AI_CHECK}'")
    if doc["end_note"] != FT_UNPUBLISHED:
        probs.append(f"ghi chú cuối phải là '{FT_UNPUBLISHED}'")
    for pat in FT_FORBIDDEN:
        if re.search(pat, allt, flags=re.I):
            probs.append(f"có cụm bị cấm: {pat}")
    return probs


def ft_template(root: Path) -> Path:
    found = sorted((root / FT_TEMPLATE_DIR).glob(FT_TEMPLATE_GLOB))
    if not found:
        raise FileNotFoundError(f"không có mẫu toàn văn {FT_TEMPLATE_DIR / FT_TEMPLATE_GLOB}")
    return found[0]


def _md_runs(text: str) -> list[tuple[str, dict]]:
    """'a **b** *c*' -> [(a, {}), (b, bold), (c, italic)] (only ** and * marks)."""
    out = []
    for part in re.split(r"(\*\*.+?\*\*|\*[^*]+?\*)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            out.append((part[2:-2], {"bold": True}))
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            out.append((part[1:-1], {"italic": True}))
        else:
            out.append((part, {}))
    return out


def build_docx_fulltext(doc: dict, refs: list[str], out: Path, authors: list[dict], template: Path,
                        root: Path, fig_width_cm: float = 16.0) -> None:
    """Fill the Full-Text Manuscript template: the template body (English and Vietnamese skeletons, guidance lines) is
    replaced by the paper; the page header with the conference logos is kept. Page A4, margins 2/2/2.5/2 cm, Times
    New Roman, title 13 pt, body 12 pt, line spacing 1.15, justified; tables and references 11 pt; table titles
    above, figure titles below."""
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt

    d = Document(str(template))
    body = d.element.body
    for el in list(body):
        if not el.tag.endswith("}sectPr"):
            body.remove(el)
    s = d.sections[0]
    for hp in list(s.header.paragraphs)[1:]:        # the logo row is kept as it is; the two empty lines under it
        if not hp.text.strip() and not hp._element.xpath(".//w:drawing"):   # only push the text down on every page
            hp._element.getparent().remove(hp._element)
    s.header_distance = Cm(0.9)                     # logos 0.37 cm higher, 8 pt gap below them: body starts where
    s.header.paragraphs[0].paragraph_format.space_after = Pt(8)    # it did with the template header
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.top_margin = s.bottom_margin = Cm(2)
    s.left_margin, s.right_margin = Cm(2.5), Cm(2)
    st = d.styles["Normal"]
    st.font.name, st.font.size = "Times New Roman", Pt(12)
    for att in ("w:eastAsia", "w:cs"):
        st.element.rPr.rFonts.set(qn(att), "Times New Roman")
    st.paragraph_format.line_spacing = 1.15
    st.paragraph_format.space_before = st.paragraph_format.space_after = Pt(0)
    J, C, L = WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT

    def par(parts, align=J, size=12, before=0, after=2, keep=False, line=1.15, hanging=None, container=None):
        p = (container or d).add_paragraph()
        pf = p.paragraph_format
        pf.alignment, pf.space_before, pf.space_after, pf.line_spacing = align, Pt(before), Pt(after), line
        if keep:
            pf.keep_with_next = True
        if hanging:
            pf.left_indent, pf.first_line_indent = Cm(hanging), Cm(-hanging)
        for text, fmt in parts:
            r = p.add_run(nbsp(text))
            r.font.size = Pt(fmt.get("size", size))
            r.bold, r.italic = fmt.get("bold"), fmt.get("italic")
            if fmt.get("sup"):
                r.font.superscript = True
        return p

    def heading(text, before=4):
        return par([(text, {"bold": True})], align=L, before=before, after=2, keep=True)

    # front matter: title, authors with superscript affiliation numbers, one affiliation per line, contact
    par([(doc["title_vi"].upper(), {"bold": True, "size": 13})], align=C, after=6)
    aff: list[str] = []
    for a in authors:
        if a["affiliation"] not in aff:
            aff.append(a["affiliation"])
    parts = []
    for k, a in enumerate(authors):
        parts += [((", " if k else "") + (a.get("name_vi") or a["name"]), {}),
                  (str(aff.index(a["affiliation"]) + 1), {"sup": True})]
    par(parts, align=C, after=0)
    for k, x in enumerate(aff):
        par([(str(k + 1), {"sup": True}), (x, {})], align=C, after=0)
    corr = [a for a in authors if a.get("corresponding") and a.get("email")]
    if corr:
        par([(f"Tác giả liên hệ: {corr[0].get('name_vi') or corr[0]['name']}, {corr[0]['email']}", {"italic": True})],
            align=C, size=11, after=6)

    def abstract(lang, head):
        """The five sections in one paragraph with run-in bold labels (Vietnamese journal style), keywords below."""
        heading(head, before=3)
        names = list(doc[lang])
        parts = []
        for n in names[:-1]:
            parts += [(f"{n}: ", {"bold": True}), (doc[lang][n] + " ", {})]
        par(parts, after=2)
        par([(f"{names[-1]}: ", {"bold": True}), (doc[lang][names[-1]], {})], after=2)

    abstract("vi", "TÓM TẮT")
    par([(doc["title_en"].upper(), {"bold": True})], align=C, before=6, after=3, keep=True)
    abstract("en", "ABSTRACT")

    def shade(cell, fill="E7E6E6"):
        tcpr = cell._element.get_or_add_tcPr()
        sh = OxmlElement("w:shd")
        sh.set(qn("w:val"), "clear"), sh.set(qn("w:color"), "auto"), sh.set(qn("w:fill"), fill)
        tcpr.append(sh)

    def widths(rows, total=16.5):
        """Two columns: a label column and a text column; more columns: a row-label column and equal number columns."""
        ncol = len(rows[0])
        if ncol == 2:
            return [3.4, total - 3.4]
        first = 2.1
        return [first] + [(total - first) / (ncol - 1)] * (ncol - 1)

    for head, blocks in doc["sections"]:
        heading(head)
        for b in blocks:
            if b[0] == "p":
                runs = ([(b[2] + " ", {"bold": True})] if b[2] else []) + _md_runs(b[1])
                par(runs)
            elif b[0] == "table":
                _, cap, rows, note = b
                par(_md_runs(cap), align=C, before=4, after=3, keep=True)
                t = d.add_table(rows=len(rows), cols=len(rows[0]))
                t.style = d.styles["Table Grid"]
                t.alignment = WD_TABLE_ALIGNMENT.CENTER
                ws = widths(rows)
                numeric = len(rows[0]) > 2
                for i, r in enumerate(rows):
                    for j, txt in enumerate(r):
                        cell = t.cell(i, j)
                        cell.width = Cm(ws[j])
                        p = cell.paragraphs[0]
                        pf = p.paragraph_format
                        pf.space_before = pf.space_after = Pt(1)
                        pf.line_spacing = 1.0
                        pf.alignment = C if (numeric and (i == 0 or j > 0)) else L
                        if i == 0:
                            pf.keep_with_next = True
                        for text, fmt in _md_runs(txt):
                            run = p.add_run(nbsp(text))
                            run.font.size = Pt(11)
                            run.bold = True if i == 0 else fmt.get("bold")
                            run.italic = fmt.get("italic")
                        if i == 0:
                            shade(cell)
                tr = t.rows[0]._tr.get_or_add_trPr()
                h = OxmlElement("w:tblHeader")
                h.set(qn("w:val"), "true")
                tr.append(h)
                if note:
                    par(_md_runs(note), size=11, before=2, after=6)
                else:
                    par([("", {})], size=4, after=0)
            else:
                _, cap, rel = b
                p = par([], align=C, before=4, after=0, keep=True)
                p.add_run().add_picture(str(root / rel), width=Cm(fig_width_cm))
                par(_md_runs(cap), align=C, before=2, after=6)
    heading("TÀI LIỆU THAM KHẢO")
    for k, ref in enumerate(refs, 1):
        par([(f"{k}. ", {}), (ref, {})], align=L, size=11, after=1, hanging=0.6)    # justified would stretch
                                                                                    # the line before a long DOI
    par([(doc["end_note"], {"italic": True})], align=J, before=6, after=0)
    _drop_embedded_fonts(d)
    _set_props(d, authors, " ".join(doc["title_vi"].split()), "FMC 2026 — Bản thảo toàn văn, mã đề tài P5")
    out.parent.mkdir(parents=True, exist_ok=True)
    d.save(str(out))


def _drop_embedded_fonts(d) -> None:
    """The template embeds standard Microsoft fonts (Times New Roman, Calibri, Aptos…: ~4.5 MB). Embedding is switched
    off and the font parts are dropped: the file shrinks to a few hundred KB, the look is unchanged on any computer
    with these standard fonts, and Word's PDF export no longer has to process them."""
    from docx.oxml.ns import qn

    for el in d.settings.element.findall(qn("w:embedTrueTypeFonts")) + d.settings.element.findall(
            qn("w:saveSubsetFonts")):
        el.getparent().remove(el)
    for rel in list(d.part.rels.values()):
        if rel.reltype.endswith("/fontTable"):
            ft = rel.target_part
            blob = re.sub(rb"<w:embed(?:Regular|Bold|Italic|BoldItalic)\b[^>]*/>", b"", ft.blob)
            ft._blob = blob
            for rid, r in list(ft.rels.items()):
                if r.reltype.endswith("/font"):
                    del ft.rels[rid]


if __name__ == "__main__":
    sys.exit(main())
