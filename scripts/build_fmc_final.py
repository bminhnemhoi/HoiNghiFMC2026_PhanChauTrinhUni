"""Final FMC 2026 submission folder for the full text and the E-poster (poster P5; organisers' deadline for both:
30/11/2026, as told by the first author on 27/11/2026). Build the two documents first:

  $PY scripts/build_fmc_fulltext.py      # manuscript/build/fmc/fulltext/FMC2026_P5_ToanVan.docx + .pdf
  $PY scripts/build_fmc_poster.py        # manuscript/build/fmc/poster/FMC2026_P5_Poster.pptx + .pdf + preview.png
  $PY scripts/build_fmc_final.py         # -> manuscript/build/fmc/NOP_FMC_FINAL/

Output folder:
  01_FMC2026_P5_ToanVan.docx / .pdf     full text (FMC full-text template)
  02_FMC2026_P5_Poster.pptx / .pdf      E-poster (A0, FMC poster template), and 02_preview.png
  03_EMAIL_GUI_BTC.txt                  the e-mail to send (reply to the organisers' e-mail of 17/10/2026)
  00_HUONG_DAN_NOP.md                   steps, file list with size and SHA-256, checks that were run, what to report
The checks refuse to build the folder when a document is missing, older than its sources, not one A0 page (poster),
or when the full text's abstract differs from the submitted abstract.
"""
from __future__ import annotations

import hashlib
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

FT = ROOT / "manuscript" / "build" / "fmc" / "fulltext"
PO = ROOT / "manuscript" / "build" / "fmc" / "poster"
OUT = ROOT / "manuscript" / "build" / "fmc" / "NOP_FMC_FINAL"
FILES = {"01_FMC2026_P5_ToanVan.docx": FT / "FMC2026_P5_ToanVan.docx",
         "01_FMC2026_P5_ToanVan.pdf": FT / "FMC2026_P5_ToanVan.pdf",
         "02_FMC2026_P5_Poster.pptx": PO / "FMC2026_P5_Poster.pptx",
         "02_FMC2026_P5_Poster.pdf": PO / "FMC2026_P5_Poster.pdf",
         "02_preview.png": PO / "preview.png"}
SOURCES = {"full text": [ROOT / "manuscript" / "fmc" / "fulltext_fmc.md", ROOT / "scripts" / "build_fmc_fulltext.py"],
           "poster": [ROOT / "manuscript" / "fmc" / "poster_fmc.md", ROOT / "scripts" / "build_fmc_poster.py",
                      ROOT / "manuscript" / "fmc" / "assets" / "logo_tdtu.png"]}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def checks() -> list[str]:
    import pymupdf

    probs = [f"thiếu {src.relative_to(ROOT)}" for src in FILES.values() if not src.exists()]
    if probs:
        return probs
    for what, srcs in SOURCES.items():
        built = FILES["01_FMC2026_P5_ToanVan.docx" if what == "full text" else "02_FMC2026_P5_Poster.pptx"]
        stale = [s.relative_to(ROOT).as_posix() for s in srcs if s.exists() and s.stat().st_mtime > built.stat().st_mtime]
        if stale:
            probs.append(f"{what}: dựng lại, nguồn mới hơn bản dựng ({', '.join(stale)})")
    with pymupdf.open(FILES["02_FMC2026_P5_Poster.pdf"]) as d:
        r = d[0].rect
        if d.page_count != 1 or abs(r.width / 72 * 2.54 - 84.1) > 0.3 or abs(r.height / 72 * 2.54 - 118.9) > 0.3:
            probs.append("poster PDF không phải 1 trang A0")
    import build_fmc_fulltext as b                     # the full text's abstract = the submitted abstract (T1.12)

    reg = b.load_registry(None)
    doc = b.fmc.parse_fulltext(b.render(b.SRC.read_text(encoding="utf-8"), reg, b.SRC.name))
    probs += [f"tóm tắt: {x}" for x in b.abstract_mismatch(doc, reg)]
    return probs


def email(cfg: dict, title: str) -> str:
    corr = next(a for a in cfg["authors"] if a.get("corresponding"))
    return "\n".join([
        "CÁCH GỬI: mở email của Ban tổ chức ngày 17/10/2026 (conference@pctu.edu.vn) → Trả lời (Reply) → đính kèm 4 tệp "
        "01_FMC2026_P5_ToanVan.docx, 01_FMC2026_P5_ToanVan.pdf, 02_FMC2026_P5_Poster.pptx, 02_FMC2026_P5_Poster.pdf → "
        "dán phần thư dưới đây → Gửi trước 17h00 ngày 30/11/2026.",
        "",
        "TIÊU ĐỀ (giữ tiêu đề Reply, thêm vào cuối): [FMC 2026 – P5] Toàn văn và E-poster",
        "",
        "--------------------------------------------------------------------------------",
        "",
        "Kính gửi Ban Tổ chức Hội nghị Khoa học Quốc tế FMC 2026,",
        "",
        f"Nhóm tác giả đề tài \"{title}\" (mã đề tài P5, hình thức báo cáo Poster) xin gửi kèm:",
        "1. Bản thảo toàn văn theo mẫu toàn văn của Hội nghị (01_FMC2026_P5_ToanVan.docx, kèm bản PDF);",
        "2. E-poster khổ A0 theo mẫu poster của Hội nghị (02_FMC2026_P5_Poster.pptx, kèm bản PDF để trình chiếu).",
        "",
        "Phần tóm tắt trong bản toàn văn giữ nguyên như bản tóm tắt nhóm đã gửi. Nội dung gồm kết quả nghiên cứu thí điểm "
        "và thiết kế nghiên cứu chính đã đăng ký trước.",
        "",
        "Kính mong Ban Tổ chức xác nhận đã nhận đủ tệp. Nếu cần chỉnh định dạng, nhóm tác giả sẽ gửi lại ngay.",
        "",
        "Trân trọng cảm ơn Ban Tổ chức.",
        "",
        corr.get("name_vi") or corr["name"],
        "Báo cáo viên, đại diện nhóm tác giả",
        corr["affiliation"].split(", TP.")[0],
        f"Email: {corr['email']}",
        ""])


def guide(rows: list[tuple[str, int, str]]) -> str:
    lines = [
        "# Nộp toàn văn và E-poster FMC 2026 (đề tài P5) — hạn 17h00 ngày 30/11/2026",
        "",
        "## Các bước",
        "1. Mở `02_preview.png` (hoặc PDF) xem lại poster lần cuối; mở `01_FMC2026_P5_ToanVan.pdf` đọc lại toàn văn.",
        "2. Báo hai đồng tác giả (Ngô Bình Thống, Trần Đoàn Mai Hương) xem bản cuối trước khi gửi.",
        "3. Gửi email theo `03_EMAIL_GUI_BTC.txt` (trả lời email Ban tổ chức ngày 17/10/2026, conference@pctu.edu.vn), "
        "đính kèm 4 tệp 01_* và 02_* (không cần gửi 02_preview.png).",
        "4. Đăng ký tham dự và đóng phí theo hướng dẫn của Ban tổ chức trước 30/11/2026 (HG5.9).",
        "5. Báo lại trong chat: `XONG HG7.2P <ngày giờ gửi>`, `XONG HG1.13 <ngày giờ gửi>`, `XONG HG5.9 đã đăng ký`, "
        "và `XONG HG1.12 <ngày gửi abstract>` nếu chưa báo.",
        "",
        "## Tệp (kích thước, SHA-256)",
        "| Tệp | KB | SHA-256 |",
        "| --- | --- | --- |"]
    lines += [f"| {n} | {kb} | `{h}` |" for n, kb, h in rows]
    lines += [
        "",
        "## Đã kiểm khi dựng",
        "- Mọi số liệu lấy từ registry (results/numbers.json) hoặc hằng số thiết kế; kiểm lại ngày dựng.",
        "- Tóm tắt/Abstract trong toàn văn giống từng chữ bản tóm tắt đã gửi.",
        "- Poster: 1 trang A0, cỡ chữ theo quy định FMC, ≤ 5 tài liệu tham khảo, logo hội nghị, PCTU, bệnh viện và "
        "logo Trường Đại học Tôn Đức Thắng (đơn vị tác giả chính).",
        "- Tài liệu tham khảo chỉ gồm mục đã kiểm qua Crossref/arXiv.",
        "- Trung thực: kết quả thí điểm, sơ bộ; AI kiểm, chưa có bác sĩ duyệt; các tác giả là sinh viên.",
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
    OUT.mkdir(parents=True)
    rows = []
    for name, src in FILES.items():
        shutil.copy2(src, OUT / name)
        rows.append((name, (OUT / name).stat().st_size // 1024, sha(OUT / name)))
    (OUT / "03_EMAIL_GUI_BTC.txt").write_text(email(cfg, doc["title_vi"].upper()), encoding="utf-8")
    (OUT / "00_HUONG_DAN_NOP.md").write_text(guide(rows), encoding="utf-8")
    total = sum(kb for n, kb, _ in rows if not n.endswith(".png"))
    print(f"OK: {OUT.relative_to(ROOT)} ({len(rows)} tệp + email + hướng dẫn; đính kèm {total} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
