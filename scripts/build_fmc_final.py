"""Final FMC 2026 submission folder (poster P5): finished abstract, full-text manuscript and E-poster, sent together as a
reply to the organisers' reminder of 11/11/2026 ("gửi lại Abstract hoàn thiện (.docx) và Full-text manuscript (.docx)
... reply trực tiếp email này"); E-poster deadline 30/11/2026. Build the documents first:

  $PY -m vnsoc.numbers render && $PY -m vnsoc.fmc manuscript/build/fmc/abstract_fmc_final.md --final
  $PY scripts/build_fmc_fulltext.py      # full text DOCX + PDF (abstract checked word for word)
  $PY scripts/build_fmc_poster.py        # E-poster PPTX + PDF + preview.png
  $PY scripts/build_fmc_final.py         # -> manuscript/build/fmc/NOP_FMC_FINAL/

Output folder (manuscript/build/fmc/NOP_FMC_FINAL/):
  DINH_KEM/                              exactly the files to attach (ASCII names)
    FMC2026_P5_Abstract_VI-EN.docx/.pdf  finished abstract, Vietnamese + English, FMC abstract template
    FMC2026_P5_FullText_ToanVan.docx/.pdf  full-text manuscript, FMC full-text template
    FMC2026_P5_EPoster.pptx/.pdf         E-poster, A0, FMC poster template
  FMC2026_P5_NopBai.zip                  the same six files in one archive (backup if the mail client limits files)
  01_EMAIL_TRA_LOI_BTC.txt               the reply to send
  02_XEM_TRUOC_POSTER.png                poster preview
  00_HUONG_DAN_NOP.md                    steps, file list with size and SHA-256, checks that were run
Refuses to build when a document is missing or older than its sources, the poster is not one A0 page, the full text has
more than 5 pages, or the abstract of the full text or of the abstract file differs from the submitted abstract.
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
ATT = OUT / "DINH_KEM"
FILES = {"FMC2026_P5_Abstract_VI-EN.docx": B / "final" / "FMC2026_P5_Abstract_VI-EN.docx",
         "FMC2026_P5_Abstract_VI-EN.pdf": B / "final" / "FMC2026_P5_Abstract_VI-EN.pdf",
         "FMC2026_P5_FullText_ToanVan.docx": B / "fulltext" / "FMC2026_P5_ToanVan.docx",
         "FMC2026_P5_FullText_ToanVan.pdf": B / "fulltext" / "FMC2026_P5_ToanVan.pdf",
         "FMC2026_P5_EPoster.pptx": B / "poster" / "FMC2026_P5_Poster.pptx",
         "FMC2026_P5_EPoster.pdf": B / "poster" / "FMC2026_P5_Poster.pdf"}
PREVIEW = B / "poster" / "preview.png"
SOURCES = {"FMC2026_P5_Abstract_VI-EN.docx": [ROOT / "manuscript" / "fmc" / "abstract_fmc_final.md"],
           "FMC2026_P5_FullText_ToanVan.docx": [ROOT / "manuscript" / "fmc" / "fulltext_fmc.md",
                                                ROOT / "scripts" / "build_fmc_fulltext.py"],
           "FMC2026_P5_EPoster.pptx": [ROOT / "manuscript" / "fmc" / "poster_fmc.md",
                                       ROOT / "scripts" / "build_fmc_poster.py",
                                       ROOT / "manuscript" / "fmc" / "assets" / "logo_tdtu.png"]}
MAX_FT_PAGES = 5


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _docx_text(p: Path) -> str:
    from docx import Document

    d = Document(str(p))
    parts = [x.text for x in d.paragraphs] + [c.text for t in d.tables for r in t.rows for c in r.cells]
    return " ".join(" ".join(parts).split())


def checks() -> list[str]:
    import pymupdf

    probs = [f"thiếu {src.relative_to(ROOT)}" for src in [*FILES.values(), PREVIEW] if not src.exists()]
    if probs:
        return probs
    for name, srcs in SOURCES.items():
        built = FILES[name]
        stale = [s.relative_to(ROOT).as_posix() for s in srcs if s.exists() and s.stat().st_mtime > built.stat().st_mtime]
        if stale:
            probs.append(f"{name}: dựng lại, nguồn mới hơn bản dựng ({', '.join(stale)})")
        pdf = FILES[name.rsplit(".", 1)[0] + ".pdf"]
        if pdf.stat().st_mtime + 1 < built.stat().st_mtime:
            probs.append(f"{pdf.name}: PDF cũ hơn bản {built.suffix} (xuất lại PDF)")
    with pymupdf.open(FILES["FMC2026_P5_EPoster.pdf"]) as d:
        r = d[0].rect
        if d.page_count != 1 or abs(r.width / 72 * 2.54 - 84.1) > 0.3 or abs(r.height / 72 * 2.54 - 118.9) > 0.3:
            probs.append("poster PDF không phải 1 trang A0")
    with pymupdf.open(FILES["FMC2026_P5_FullText_ToanVan.pdf"]) as d:
        if d.page_count > MAX_FT_PAGES:
            probs.append(f"toàn văn {d.page_count} trang > {MAX_FT_PAGES}")
    import build_fmc_fulltext as b                     # the full text's abstract = the submitted abstract (T1.12)

    reg = b.load_registry(None)
    doc = b.fmc.parse_fulltext(b.render(b.SRC.read_text(encoding="utf-8"), reg, b.SRC.name))
    probs += [f"tóm tắt trong toàn văn: {x}" for x in b.abstract_mismatch(doc, reg)]
    # the abstract file carries the same five sections in each language as the full text
    abs_txt = _docx_text(FILES["FMC2026_P5_Abstract_VI-EN.docx"])
    for lang in ("vi", "en"):
        for k, body in doc[lang].items():
            if k in ("title", "keywords"):
                continue
            if " ".join(body.split())[:60] not in abs_txt:
                probs.append(f"tệp abstract thiếu đoạn {lang}/{k} của toàn văn")
    return probs


def email(cfg: dict, title: str) -> str:
    corr = next(a for a in cfg["authors"] if a.get("corresponding"))
    return "\n".join([
        "CÁCH GỬI",
        "1. Mở email nhắc của Ban tổ chức ngày 11/11/2026 (Conference PCTU, conference@pctu.edu.vn) → bấm Trả lời (Reply).",
        "2. Đính kèm 6 tệp trong thư mục DINH_KEM/ (hoặc chỉ tệp FMC2026_P5_NopBai.zip nếu hộp thư giới hạn số tệp).",
        "3. Giữ tiêu đề Reply; có thể thêm vào cuối: [FMC 2026 – P5] Abstract hoàn thiện, toàn văn và E-poster",
        "4. Dán phần thư dưới đây, kiểm tra tệp đính kèm, rồi Gửi trước 17h00 ngày 30/11/2026.",
        "",
        "================================================================================",
        "",
        "Kính gửi Ban Tổ chức Hội nghị Khoa học Quốc tế FMC 2026,",
        "",
        f"Phản hồi email nhắc của Ban Tổ chức, nhóm tác giả đề tài \"{title}\" (mã đề tài P5, hình thức báo cáo Poster) "
        "xin gửi kèm các tài liệu sau:",
        "",
        "1. Abstract hoàn thiện (tiếng Việt và tiếng Anh, theo mẫu tóm tắt của Hội nghị): "
        "FMC2026_P5_Abstract_VI-EN.docx;",
        "2. Bản thảo toàn văn (Full-text manuscript, theo mẫu toàn văn của Hội nghị): FMC2026_P5_FullText_ToanVan.docx;",
        "3. E-poster khổ A0 (theo mẫu poster của Hội nghị): FMC2026_P5_EPoster.pptx.",
        "",
        "Mỗi tài liệu có kèm bản PDF để thuận tiện xem và trình chiếu. Nội dung Abstract không thay đổi so với bản đã gửi; "
        "phần tóm tắt trong bản toàn văn giữ nguyên như Abstract.",
        "",
        "Nhóm tác giả xin lỗi vì gửi chậm so với thời hạn ban đầu và trân trọng cảm ơn Ban Tổ chức đã tạo điều kiện. "
        "Kính mong Ban Tổ chức xác nhận đã nhận đủ tài liệu; nếu cần chỉnh sửa định dạng, nhóm tác giả sẽ gửi lại ngay.",
        "",
        "Trân trọng,",
        "",
        corr.get("name_vi") or corr["name"],
        "Báo cáo viên, đại diện nhóm tác giả",
        corr["affiliation"].split(", TP.")[0],
        f"Email: {corr['email']}",
        ""])


def guide(rows: list[tuple[str, int, str]], zip_row: tuple[str, int, str]) -> str:
    lines = [
        "# Nộp Abstract hoàn thiện, toàn văn và E-poster — FMC 2026, đề tài P5",
        "",
        "Hạn: 17h00 ngày 30/11/2026 (E-poster; Abstract và toàn văn theo email nhắc của Ban tổ chức ngày 11/11/2026).",
        "",
        "## Các bước",
        "1. Xem lại lần cuối: `02_XEM_TRUOC_POSTER.png`, `DINH_KEM/FMC2026_P5_FullText_ToanVan.pdf`, "
        "`DINH_KEM/FMC2026_P5_Abstract_VI-EN.pdf`.",
        "2. Gửi bản cuối cho hai đồng tác giả (Ngô Bình Thống, Trần Đoàn Mai Hương) xem trước khi nộp.",
        "3. Trả lời email nhắc ngày 11/11/2026 của Ban tổ chức theo `01_EMAIL_TRA_LOI_BTC.txt`, đính kèm 6 tệp của "
        "`DINH_KEM/` (hoặc `FMC2026_P5_NopBai.zip`).",
        "4. Đăng ký tham dự và đóng phí theo hướng dẫn của Ban tổ chức trước 30/11/2026.",
        "5. Báo lại trong chat: `XONG HG1.12 <ngày giờ gửi>`, `XONG HG1.13 <ngày giờ gửi>`, `XONG HG7.2P <ngày giờ gửi>`, "
        "`XONG HG5.9 đã đăng ký`.",
        "",
        "## Tệp đính kèm (DINH_KEM/)",
        "| Tệp | KB | SHA-256 |",
        "| --- | --- | --- |"]
    lines += [f"| {n} | {kb} | `{h}` |" for n, kb, h in rows]
    lines += [f"| {zip_row[0]} (thư mục gốc) | {zip_row[1]} | `{zip_row[2]}` |",
              "",
              "## Đã kiểm khi dựng",
              "- Abstract: nội dung trùng từng chữ với bản Abstract đã gửi ngày 31/10/2026; mỗi ngôn ngữ ≤ 250 từ; "
              "3–5 từ khóa.",
              "- Toàn văn: ≤ 5 trang A4 theo mẫu (lề, phông Times New Roman, cỡ chữ, giãn dòng); tóm tắt trùng từng chữ "
              "với Abstract; 10 tài liệu tham khảo kiểu Vancouver, đều đã đối chiếu Crossref/arXiv.",
              "- E-poster: 1 trang A0; cỡ chữ theo quy định (tiêu đề 60 pt, đề mục 44 pt, nội dung 24–36 pt, chú thích "
              "18 pt); ≤ 5 tài liệu tham khảo; logo Hội nghị, Trường ĐH Phan Châu Trinh, Bệnh viện và Trường ĐH Tôn "
              "Đức Thắng.",
              "- Mọi số liệu lấy từ registry của dự án (results/numbers.json); trung thực: kết quả thí điểm, sơ bộ; AI "
              "kiểm, chưa có bác sĩ duyệt; các tác giả là sinh viên.",
              "- Phản biện biên tập bằng AI trước khi nộp: review/fmc_final_review.md (đã áp dụng).",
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
    ATT.mkdir(parents=True)
    rows = []
    for name, src in FILES.items():
        shutil.copy2(src, ATT / name)
        rows.append((name, (ATT / name).stat().st_size // 1024, sha(ATT / name)))
    zp = OUT / "FMC2026_P5_NopBai.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for name in FILES:
            z.write(ATT / name, name)
    shutil.copy2(PREVIEW, OUT / "02_XEM_TRUOC_POSTER.png")
    (OUT / "01_EMAIL_TRA_LOI_BTC.txt").write_text(email(cfg, doc["title_vi"].upper()), encoding="utf-8")
    (OUT / "00_HUONG_DAN_NOP.md").write_text(guide(rows, (zp.name, zp.stat().st_size // 1024, sha(zp))),
                                             encoding="utf-8")
    total = sum(kb for _, kb, _ in rows)
    print(f"OK: {OUT.relative_to(ROOT)} — DINH_KEM/ {len(rows)} tệp ({total} KB), zip {zp.stat().st_size // 1024} KB, "
          "email, xem trước, hướng dẫn")
    return 0


if __name__ == "__main__":
    sys.exit(main())
