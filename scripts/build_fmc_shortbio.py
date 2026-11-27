"""Short Bio of the presenting author on the official FMC 2026 CV template (e-mail of the Topic 1 secretariat, 23/11/2026:
"Short Bio, không quá 01 trang, theo mẫu FMC 2026_CV template", file name "P5_Ngo Binh Minh_ShortBio.docx").

Input  a_mau_hoi_nghi/FMC 2026_CV template.docx   (downloaded from the organisers' Drive folder "0. Biểu mẫu chính thức")
       configs/project.yaml (corresponding author), manuscript/fmc/abstract_fmc_final.md (titles)
       manuscript/fmc/assets/photo_presenter.(jpg|png)  optional 3x4 portrait; without it the photo cell keeps the
                                                        template's prompt and the build says so
Output manuscript/build/fmc/shortbio/P5_Ngo Binh Minh_ShortBio.docx + .pdf (Word)
Only facts recorded in the project are written (role, unit, research topic of this study, its OSF preregistration);
nothing about the author is invented. Checks: bio <= 200 words, one page.

  $PY scripts/build_fmc_shortbio.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

TEMPLATE = ROOT / "a_mau_hoi_nghi" / "FMC 2026_CV template.docx"
OUT = ROOT / "manuscript" / "build" / "fmc" / "shortbio" / "P5_Ngo Binh Minh_ShortBio.docx"
PHOTO = [ROOT / "manuscript" / "fmc" / "assets" / f"photo_presenter.{e}" for e in ("jpg", "jpeg", "png")]
ABSTRACT_ID = "P5"
MAX_BIO_WORDS = 200

BIO_VI = ("Ngô Bình Minh là sinh viên Khoa Công nghệ thông tin, Trường Đại học Tôn Đức Thắng (TP. Hồ Chí Minh). "
          "Hướng nghiên cứu: đánh giá mô hình ngôn ngữ lớn (LLM) trong y khoa, cụ thể là mức phù hợp của câu trả lời "
          "với hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế Việt Nam, và phương pháp đánh giá có đăng ký "
          "trước, có thể tái lập. Là tác giả chính của nghiên cứu được báo cáo (thí điểm và thiết kế nghiên cứu chính "
          "đã đăng ký trước trên Open Science Framework), cùng hai đồng tác giả là sinh viên Khoa Y và Khoa "
          "Răng Hàm Mặt, Trường Đại học Phan Châu Trinh.")
BIO_EN = ("Binh Minh Ngo is a student at the Faculty of Information Technology, Ton Duc Thang University (Ho Chi Minh "
          "City). Research interests: evaluation of large language models (LLMs) in medicine, in particular whether "
          "their answers follow current Vietnamese Ministry of Health guidelines, and preregistered, reproducible "
          "evaluation methods. First author of the presented study (a pilot and a main-study design preregistered on "
          "the Open Science Framework), with two co-authors, students of medicine and of odonto-stomatology at Phan "
          "Chau Trinh University.")


def words(s: str) -> int:
    return len(re.findall(r"\S+", s))


def titles() -> tuple[str, str]:
    t = (ROOT / "manuscript" / "fmc" / "abstract_fmc_final.md").read_text(encoding="utf-8")
    vi = t.split("### TIÊU ĐỀ", 1)[1].split("###", 1)[0].strip()
    en = t.split("### TITLE", 1)[1].split("###", 1)[0].strip()
    return vi, en


def set_cell(cell, parts: list[tuple[str, float, bool, bool]]) -> None:
    """Replace a cell's text by paragraphs of (text, size pt, bold, italic), keeping the cell's first paragraph format."""
    from docx.shared import Pt

    first = cell.paragraphs[0]
    for p in cell.paragraphs[1:]:
        p._element.getparent().remove(p._element)
    for r in list(first.runs):
        r._element.getparent().remove(r._element)
    para = first
    for i, (text, size, bold, italic) in enumerate(parts):
        if i:
            para = cell.add_paragraph()
            para.alignment = first.alignment
        run = para.add_run(text)
        run.font.size, run.font.bold, run.font.italic = Pt(size), bold, italic


def main() -> int:
    from docx import Document
    from docx.shared import Cm

    cfg = yaml.safe_load((ROOT / "configs" / "project.yaml").read_text(encoding="utf-8"))
    a = next(x for x in cfg["authors"] if x.get("corresponding"))
    nb = words(BIO_VI) + words(BIO_EN)
    if nb > MAX_BIO_WORDS:
        print(f"LỖI: tiểu sử {nb} từ > {MAX_BIO_WORDS} (Việt + Anh)")
        return 1
    tvi, _ = titles()
    d = Document(str(TEMPLATE))
    t = d.tables[1]
    set_cell(t.cell(1, 1), [(a["name_vi"], 14, True, False), (a["name"], 10, False, True)])
    set_cell(t.cell(2, 1), [(ABSTRACT_ID, 11, True, False)])
    set_cell(t.cell(3, 1), [(tvi.upper(), 11, True, False)])            # the registered (Vietnamese) title
    set_cell(t.cell(4, 1), [("Sinh viên", 11, False, False), ("Student", 10, False, True)])
    set_cell(t.cell(5, 1), [(a["affiliation"].rsplit(", Việt Nam", 1)[0], 11, False, False),
                            (a["affiliation_en"].split(", Ho Chi Minh")[0], 10, False, True)])
    set_cell(t.cell(6, 1), [("Việt Nam", 11, False, False), ("Vietnam", 10, False, True)])
    set_cell(t.cell(7, 1), [(BIO_VI, 10, False, False), (BIO_EN, 9.5, False, True)])
    for para in list(d.paragraphs):          # the template's instructions to authors are not part of the CV
        if para.text.strip().startswith(("Note:", "Lưu ý:")):
            para._element.getparent().remove(para._element)
    photo = next((p for p in PHOTO if p.exists()), None)
    if photo:
        c = t.cell(1, 0)
        set_cell(c, [("", 10, False, False)])
        c.paragraphs[0].add_run().add_picture(str(photo), width=Cm(3), height=Cm(4))
    cp = d.core_properties
    cp.author = cp.last_modified_by = a["name_vi"]
    cp.title, cp.subject = f"{ABSTRACT_ID} — {a['name_vi']} — Short Bio", "FMC 2026 — Short Bio của báo cáo viên"
    cp.comments = ""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d.save(str(OUT))
    import build_fmc_fulltext as b

    pdf = b.to_pdf(OUT)
    n = b.page_count(pdf)
    print(f"{OUT.relative_to(ROOT)} + PDF: {n} trang; tiểu sử {words(BIO_VI)} + {words(BIO_EN)} = {nb} từ")
    if not photo:
        print("CHÚ Ý: chưa có ảnh 3x4 — đặt ảnh vào manuscript/fmc/assets/photo_presenter.jpg rồi chạy lại")
    if n != 1:
        print("LỖI: CV phải 1 trang")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
