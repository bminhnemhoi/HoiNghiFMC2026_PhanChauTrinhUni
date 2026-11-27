"""Final FMC 2026 submission folder (poster P5), arranged as the Topic 1 secretariat asked (e-mail of Phạm Quốc Cường,
23/11/2026): four folders 1. Abstract - Tóm tắt, 2. Fulltext - Toàn văn, 3. Short Bio, 4. PPT - E-Poster; file names
"P5_Ngo Binh Minh_<Loại>"; deadline 30/11/2026; upload to the organisers' Drive folders or reply to that e-mail with the
files attached. Build the documents first:

  $PY -m vnsoc.numbers render && $PY -m vnsoc.fmc manuscript/build/fmc/abstract_fmc_final.md --final   (+ PDF)
  $PY scripts/build_fmc_fulltext.py      # full text DOCX + PDF (its abstract is checked word for word)
  $PY scripts/build_fmc_poster.py        # E-poster PPTX + PDF + preview.png
  $PY scripts/build_fmc_shortbio.py      # Short Bio DOCX + PDF on the official CV template
  $PY scripts/build_fmc_final.py         # -> manuscript/build/fmc/NOP_FMC_FINAL/

Refuses to build when a document is missing or older than its sources, a PDF is older than its DOCX/PPTX, the poster is
not one A0 page, the full text has more than 5 pages, the Short Bio more than 1, or the abstract file and the full text's
abstract differ.
"""
from __future__ import annotations

import hashlib
import shutil
import sys
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

B = ROOT / "manuscript" / "build" / "fmc"
OUT = B / "NOP_FMC_FINAL"
STEM = "P5_Ngo Binh Minh"
# organisers' folder -> {published name: built file}
FOLDERS = {
    "1. Abstract - Tóm tắt": {f"{STEM}_Abstract.docx": B / "final" / "FMC2026_P5_Abstract_VI-EN.docx",
                              f"{STEM}_Abstract.pdf": B / "final" / "FMC2026_P5_Abstract_VI-EN.pdf"},
    "2. Fulltext - Toàn văn": {f"{STEM}_Fulltext.docx": B / "fulltext" / "FMC2026_P5_ToanVan.docx",
                               f"{STEM}_Fulltext.pdf": B / "fulltext" / "FMC2026_P5_ToanVan.pdf"},
    "3. Short Bio": {f"{STEM}_ShortBio.docx": B / "shortbio" / f"{STEM}_ShortBio.docx",
                     f"{STEM}_ShortBio.pdf": B / "shortbio" / f"{STEM}_ShortBio.pdf"},
    "4. PPT - E-Poster": {f"{STEM}_Poster.pptx": B / "poster" / "FMC2026_P5_Poster.pptx",
                          f"{STEM}_Poster.pdf": B / "poster" / "FMC2026_P5_Poster.pdf"},
}
PREVIEW = B / "poster" / "preview.png"
SOURCES = {
    B / "final" / "FMC2026_P5_Abstract_VI-EN.docx": [ROOT / "manuscript" / "fmc" / "abstract_fmc_final.md",
                                                     ROOT / "configs" / "project.yaml"],
    B / "fulltext" / "FMC2026_P5_ToanVan.docx": [ROOT / "manuscript" / "fmc" / "fulltext_fmc.md",
                                                 ROOT / "scripts" / "build_fmc_fulltext.py"],
    B / "poster" / "FMC2026_P5_Poster.pptx": [ROOT / "manuscript" / "fmc" / "poster_fmc.md",
                                              ROOT / "scripts" / "build_fmc_poster.py",
                                              ROOT / "manuscript" / "fmc" / "assets" / "logo_tdtu.png"],
    B / "shortbio" / f"{STEM}_ShortBio.docx": [ROOT / "scripts" / "build_fmc_shortbio.py"],
}
PHOTO = [ROOT / "manuscript" / "fmc" / "assets" / f"photo_presenter.{e}" for e in ("jpg", "jpeg", "png")]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _docx_text(p: Path) -> str:
    from docx import Document

    d = Document(str(p))
    parts = [x.text for x in d.paragraphs] + [c.text for t in d.tables for r in t.rows for c in r.cells]
    return " ".join(" ".join(parts).split())


def _pages(p: Path) -> int:
    import pymupdf

    with pymupdf.open(p) as d:
        return d.page_count


def checks() -> list[str]:
    import pymupdf

    files = [src for f in FOLDERS.values() for src in f.values()] + [PREVIEW]
    probs = [f"thiếu {src.relative_to(ROOT)}" for src in files if not src.exists()]
    if probs:
        return probs
    for built, srcs in SOURCES.items():
        stale = [s.relative_to(ROOT).as_posix() for s in srcs if s.exists() and s.stat().st_mtime > built.stat().st_mtime]
        if stale:
            probs.append(f"{built.name}: dựng lại, nguồn mới hơn bản dựng ({', '.join(stale)})")
        pdf = built.with_suffix(".pdf")
        if pdf.stat().st_mtime + 1 < built.stat().st_mtime:
            probs.append(f"{pdf.name}: PDF cũ hơn bản {built.suffix} (xuất lại PDF)")
    po = B / "poster" / "FMC2026_P5_Poster.pdf"
    with pymupdf.open(po) as d:
        r = d[0].rect
        if d.page_count != 1 or abs(r.width / 72 * 2.54 - 84.1) > 0.3 or abs(r.height / 72 * 2.54 - 118.9) > 0.3:
            probs.append("poster PDF không phải 1 trang A0")
    if _pages(B / "fulltext" / "FMC2026_P5_ToanVan.pdf") > 5:
        probs.append("toàn văn > 5 trang")
    if _pages(B / "shortbio" / f"{STEM}_ShortBio.pdf") != 1:
        probs.append("Short Bio không phải 1 trang")
    import build_fmc_fulltext as b                     # the full text's abstract = the abstract file's text

    reg = b.load_registry(None)
    doc = b.fmc.parse_fulltext(b.render(b.SRC.read_text(encoding="utf-8"), reg, b.SRC.name))
    probs += [f"tóm tắt trong toàn văn: {x}" for x in b.abstract_mismatch(doc, reg)]
    abs_txt = _docx_text(B / "final" / "FMC2026_P5_Abstract_VI-EN.docx")
    for lang in ("vi", "en"):
        for k, body in doc[lang].items():
            if " ".join(body.split())[:60] not in abs_txt:
                probs.append(f"tệp abstract thiếu đoạn {lang}/{k} của toàn văn")
    return probs


def email(cfg: dict, title: str) -> str:
    corr = next(a for a in cfg["authors"] if a.get("corresponding"))
    a3 = cfg["authors"][2]
    return "\n".join([
        "CÁCH GỬI",
        "1. Mở email của anh Phạm Quốc Cường (cuong.pq@pctu.edu.vn) ngày 23/11/2026, tiêu đề \"[FMC 2026] Xác nhận tham dự, "
        "Short Bio, E-Poster và góp ý Abstract/Fulltext – Mã P5\" → bấm Trả lời (Reply).",
        "2. Đính kèm 8 tệp trong 4 thư mục 1–4 (hoặc chỉ tệp P5_Ngo Binh Minh_NopBai.zip). Nếu đã tải tệp lên các thư mục "
        "Google Drive của Ban tổ chức thì vẫn gửi thư này để xác nhận, bỏ câu \"xin gửi kèm\" thành \"đã tải lên\".",
        "3. Dán phần thư dưới đây, kiểm tra tệp đính kèm, rồi Gửi trước 17h00 ngày 30/11/2026.",
        "   Gửi thư này nghĩa là XÁC NHẬN THAM DỰ trực tiếp ngày 12/12/2026 — chỉ gửi khi anh/chị chắc chắn đi được.",
        "",
        "================================================================================",
        "",
        "Kính gửi anh Phạm Quốc Cường và Ban Tổ chức Hội nghị Khoa học FMC 2026,",
        "",
        f"Em là {corr['name_vi']}, báo cáo viên đề tài P5 \"{title}\" (hình thức Poster).",
        "",
        "1. Xác nhận tham dự: em xác nhận sẽ trực tiếp tham dự và trình bày tại Phiên Poster – Bảng điện tử 1, Lượt 1 "
        "(12h00 – 12h35, ngày 12/12/2026) tại Shilla Monogram Quangnam Danang.",
        "",
        "2. Tài liệu gửi kèm (đặt tên theo quy cách của Ban tổ chức, mỗi tệp có kèm bản PDF):",
        f"   - Abstract - Tóm tắt (đã chỉnh sửa theo góp ý): {STEM}_Abstract.docx",
        f"   - Fulltext - Toàn văn (theo mẫu toàn văn FMC 2026): {STEM}_Fulltext.docx",
        f"   - Short Bio (theo mẫu FMC 2026_CV template, 01 trang): {STEM}_ShortBio.docx",
        f"   - E-Poster (theo mẫu poster của Hội nghị, khổ A0): {STEM}_Poster.pptx",
        "",
        "3. Phản hồi góp ý của Ban chuyên môn và Ban Thư ký:",
        "   a) Chữ viết tắt: em đã rà soát toàn bộ Tóm tắt, Toàn văn và Poster; bài của nhóm không có các chữ viết tắt "
        "GLHS, THSS, GST, R4, E15–E22, C0–C4 (có thể góp ý này thuộc một bài khác). Các chữ viết tắt trong bài (LLM, BYT/MoH) "
        "đều được giải nghĩa ở lần xuất hiện đầu tiên; \"KTC/CI\" trong Tóm tắt nay được viết đầy đủ là \"khoảng tin cậy\" / "
        "\"confidence interval\".",
        "   b) Cụm \"Chỉ AI kiểm lại\": đã viết rõ là việc kiểm tra lại đoạn trích và kết quả chấm chỉ do AI thực hiện, chưa "
        "có người duyệt (Tóm tắt tiếng Việt và tiếng Anh, Toàn văn và Poster).",
        f"   c) Tên tác giả 3 trong bản tiếng Anh: đã đổi thành \"{a3['name']}\", cùng quy ước với hai tác giả còn lại.",
        "   Định dạng giữ đúng quy chuẩn: Tóm tắt mỗi bản ≤ 250 từ, đủ 5 mục, 5 từ khóa; Toàn văn 5 trang A4 theo mẫu, "
        "10 tài liệu tham khảo kiểu Vancouver.",
        "",
        "Em xin cảm ơn anh và Ban Tổ chức đã rà soát và hướng dẫn. Nếu cần chỉnh sửa thêm, em sẽ gửi lại ngay.",
        "",
        "Trân trọng,",
        corr["name_vi"],
        "Sinh viên " + corr["affiliation"].split(", TP.")[0],
        f"Email: {corr['email']}",
        ""])


def guide(rows: list[tuple[str, str, int, str]], zip_row: tuple[str, int, str], photo: bool) -> str:
    lines = [
        "# Nộp tài liệu FMC 2026 — đề tài P5 (hạn 17h00 ngày 30/11/2026)",
        "",
        "Theo email của Thư ký Chuyên đề 1 (anh Phạm Quốc Cường, 23/11/2026): xác nhận tham dự, Short Bio, E-Poster, "
        "Abstract/Fulltext chỉnh sửa theo góp ý; quy cách tên tệp `P5_Ngo Binh Minh_<Loại>`.",
        "",
        "## Việc cần làm",
        "1. Xem lại lần cuối các tệp PDF và `02_XEM_TRUOC_POSTER.png`; gửi bản cuối cho hai đồng tác giả xem.",
        "2. Short Bio: " + ("đã có ảnh 3x4." if photo else "**chèn ảnh chân dung 3x4** vào ô Photo (hoặc đặt ảnh tại "
                                                         "`manuscript/fmc/assets/photo_presenter.jpg` để Claude dựng lại)."),
        "3. Tải từng tệp lên đúng thư mục Google Drive của Ban tổ chức (1. Abstract - Tóm tắt, 2. Fulltext - Toàn văn, "
        "3. Short Bio, 4. PPT - E-Poster), **hoặc** trả lời email ngày 23/11 kèm 8 tệp (hoặc tệp zip).",
        "4. Gửi thư `01_EMAIL_TRA_LOI_BTC.txt` (trả lời email ngày 23/11) — thư này cũng là xác nhận tham dự ngày 12/12.",
        "5. Đăng ký và đóng phí tham dự theo hướng dẫn của Ban tổ chức.",
        "6. Báo lại trong chat: `XONG HG1.12 …`, `XONG HG1.13 …`, `XONG HG7.2P …`, `XONG HG5.9 đã đăng ký`.",
        "",
        "## Tệp (thư mục, kích thước, SHA-256)",
        "| Thư mục | Tệp | KB | SHA-256 |",
        "| --- | --- | --- | --- |"]
    lines += [f"| {f} | {n} | {kb} | `{h}` |" for f, n, kb, h in rows]
    lines += [f"| (gốc) | {zip_row[0]} | {zip_row[1]} | `{zip_row[2]}` |",
              "",
              "## Đã kiểm khi dựng",
              "- Góp ý của Ban chuyên môn: (a) các chữ viết tắt GLHS, THSS, GST, R4, E15–E22, C0–C4 không có trong bài "
              "(đã ghi trong thư); KTC/CI viết đầy đủ; (b) \"chỉ do AI thực hiện, chưa có người duyệt\" ở Tóm tắt, Toàn văn, "
              "Poster; (c) tên tác giả 3 bản tiếng Anh cùng quy ước.",
              "- Tóm tắt: VI và EN mỗi bản ≤ 250 từ, đủ 5 mục, 5 từ khóa chữ thường; tiêu đề IN HOA, đậm.",
              "- Toàn văn: 5 trang A4 theo mẫu; tóm tắt trong toàn văn trùng từng chữ với tệp Abstract; 10 tài liệu tham "
              "khảo Vancouver, đều đã đối chiếu Crossref/arXiv; cuối bài ghi tình trạng công bố.",
              "- Short Bio: mẫu FMC 2026_CV template chính thức, 1 trang, tiểu sử 200 từ (Việt + Anh); chỉ ghi thông tin đã "
              "có trong dự án (vai trò, đơn vị, hướng nghiên cứu, đề tài đăng ký trước trên OSF).",
              "- E-Poster: 1 trang A0 theo mẫu, cỡ chữ theo quy định, ≤ 5 tài liệu tham khảo, logo Hội nghị, Trường ĐH Phan "
              "Châu Trinh, Bệnh viện và Trường ĐH Tôn Đức Thắng.",
              "- Mọi số liệu lấy từ registry của dự án; kết quả thí điểm, sơ bộ; các tác giả là sinh viên.",
              ""]
    return "\n".join(lines)


def main() -> int:
    probs = checks()
    if probs:
        print("LỖI:\n  " + "\n  ".join(probs))
        return 1
    cfg = yaml.safe_load((ROOT / "configs" / "project.yaml").read_text(encoding="utf-8"))
    import build_fmc_fulltext as b

    reg = b.load_registry(None)
    doc = b.fmc.parse_fulltext(b.render(b.SRC.read_text(encoding="utf-8"), reg, b.SRC.name))
    if OUT.exists():
        shutil.rmtree(OUT)
    rows = []
    zp = OUT / f"{STEM}_NopBai.zip"
    OUT.mkdir(parents=True)
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for folder, files in FOLDERS.items():
            (OUT / folder).mkdir()
            for name, src in files.items():
                dst = OUT / folder / name
                shutil.copy2(src, dst)
                z.write(dst, f"{folder}/{name}")
                rows.append((folder, name, dst.stat().st_size // 1024, sha(dst)))
    shutil.copy2(PREVIEW, OUT / "02_XEM_TRUOC_POSTER.png")
    (OUT / "01_EMAIL_TRA_LOI_BTC.txt").write_text(email(cfg, doc["title_vi"].upper()), encoding="utf-8")
    photo = any(p.exists() for p in PHOTO)
    (OUT / "00_HUONG_DAN_NOP.md").write_text(guide(rows, (zp.name, zp.stat().st_size // 1024, sha(zp)), photo),
                                             encoding="utf-8")
    print(f"OK: {OUT.relative_to(ROOT)} — 4 thư mục, {len(rows)} tệp, zip {zp.stat().st_size // 1024} KB, email, "
          f"xem trước, hướng dẫn" + ("" if photo else "; CHÚ Ý: Short Bio chưa có ảnh 3x4"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
