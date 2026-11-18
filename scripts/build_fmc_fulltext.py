"""T1.13 — FMC 2026 full text (toàn văn, tiếng Việt; đề tài P5, poster): bản đầu, chỉ thí điểm và thiết kế đã đóng băng.

Source  manuscript/fmc/fulltext_fmc.md (registry placeholders; structure in src/vnsoc/fmc.py, section "T1.13").
Steps   1. fill placeholders from results/numbers.json in memory (other manuscript files are not re-rendered);
        2. check: the Tóm tắt/Abstract equal the T1.12 abstract (manuscript/fmc/abstract_fmc_final.md) word for word,
           ≤ 250 words each, 3–5 lower-case keywords, sections I–V, Bàn luận without subheadings, ≤ 4 tables/figures,
           10–15 references all 'ok' in manuscript/citations_verified.json, the AI-check and prior-publication
           statements, no forbidden wording;
        3. Figure 1 (workflow, counts from the registry) -> results/figures/fmc_fulltext_workflow.pdf/.png;
        4. DOCX filled into the conference's Full-Text Manuscript template (a_mau_hoi_nghi/, logos kept), A4;
        5. PDF exported by Microsoft Word (COM, so it paginates exactly as Word does) and pages counted (≤ 5);
        6. the cover e-mail for the late submission (configs/project.yaml: corresponding author).
Outputs manuscript/build/fmc/fulltext/: FMC2026_P5_ToanVan.docx, .pdf, fulltext_fmc_rendered.md, email_fulltext.txt

  $PY scripts/build_fmc_fulltext.py                 # exit 1 if a check fails or the PDF has more than 5 pages
  $PY scripts/build_fmc_fulltext.py --no-pdf        # skip Word (no page count)
  $PY scripts/build_fmc_fulltext.py --extra-registry FILE.json   # testing only: values not yet in the registry
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vnsoc import fmc  # noqa: E402

SRC = ROOT / "manuscript" / "fmc" / "fulltext_fmc.md"
ABSTRACT = ROOT / "manuscript" / "fmc" / "abstract_fmc_final.md"
OUT = ROOT / "manuscript" / "build" / "fmc" / "fulltext"
DOCX = OUT / "FMC2026_P5_ToanVan.docx"
FIG = ROOT / "results" / "figures" / "fmc_fulltext_workflow"

PS_EXPORT = r"""param([string]$src, [string]$dst)
$code = 0
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
try { $d = $w.Documents.Open($src, $false, $true); $d.SaveAs2($dst, 17); $d.Close($false) }
catch { Write-Error $_; $code = 1 }
finally { $w.Quit() }
exit $code
"""

# Figure 1: (label template, lane). Every number comes from the registry ({{key}}) or is a design constant ({{=…}}).
TOP = ["Kho hướng dẫn BYT\n{{frozen.n_guidelines}} văn bản còn hiệu lực\nđóng băng {{=15/10/2026}}",
       "Mẩu khuyến cáo\n{{qc.n_atoms}} mẩu\n{{qc.n_conflict}} xung đột, {{qc.n_conflict_eligible}}\nđủ điều kiện ({{qc.n_families}} nhóm)",
       "Giá trị đối chiếu\nchuẩn nước ngoài có tên\nbản BYT cũ\ngiá trị mồi",
       "Câu hỏi, mô hình\n{{frozen.n_questions}} câu (Việt, Anh)\n{{frozen.n_models}} mô hình mở, A0–A3\n{{frozen.n_requests}} yêu cầu",
       "Chấm bằng quy tắc mã\n{{design.n_labels}} nhãn, truy nguồn\nH1–H4, lớp từ chối\ncó chứng nhận"]
BOTTOM = ["{{pilot.n_atoms}} mẩu chọn chủ đích\n→ phân tích {{pilot.n_atoms_analysed}} mẩu\n"
          "({{pilot.n_guidelines_analysed}} văn bản còn hiệu lực)",
          "Qwen3-8B; A0, A1, A3\ntiếng Việt và tiếng Anh\n{{pilot.grader_n}} câu trả lời",
          "Bộ chấm quy tắc {{=1.2.0}}\nAI kiểm đoạn trích và nhãn\n(chưa có bác sĩ duyệt)",
          "Bài học cho thiết kế chính:\nsửa bộ chấm, quy tắc mồi,\ngiới hạn độ dài trắc nghiệm"]


def load_registry(extra: Path | None) -> dict:
    reg = json.loads((ROOT / "results" / "numbers.json").read_text(encoding="utf-8"))
    if extra:
        for k, v in json.loads(extra.read_text(encoding="utf-8")).items():
            reg.setdefault(k, v)
    return reg


def render(text: str, reg: dict, what: str) -> str:
    out, missing = fmc.render_placeholders(text, reg)
    if missing:
        raise SystemExit(f"{what}: placeholder chưa có trong registry: {sorted(missing)}")
    return out


def abstract_mismatch(doc: dict, reg: dict) -> list[str]:
    """The full text's Tóm tắt/Abstract must be the T1.12 abstract word for word (only the section labels follow the
    full-text template: 'Phương pháp' instead of 'PHƯƠNG PHÁP NGHIÊN CỨU')."""
    ref = fmc.parse(render(ABSTRACT.read_text(encoding="utf-8"), reg, ABSTRACT.name))
    probs = []
    for lang, title_key in (("vi", "title_vi"), ("en", "title_en")):
        t12 = list(ref[lang].values())
        if doc[title_key] != t12[0]:
            probs.append(f"{lang}: tiêu đề khác bản T1.12")
        for k, (mine, theirs) in enumerate(zip(doc[lang].values(), t12[1:])):
            if mine != theirs:
                probs.append(f"{lang}: mục {list(doc[lang])[k]!r} khác bản T1.12")
    return probs


def draw_workflow(reg: dict) -> Path:
    """Figure 1, 16 x 3.6 cm (inserted at its natural size): two lanes, main study (frozen design) above the pilot."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    plt.rcParams.update({"font.family": "Times New Roman", "pdf.fonttype": 42})
    W, H = 16.0, 3.6
    fig = plt.figure(figsize=(W / 2.54, H / 2.54))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    navy, grey = "#153D63", "#595959"
    fs = 7.0
    lh = fs * 1.25 / 72 * 2.54                      # line height in cm (data units)
    x0, gap = 0.72, 0.28

    def lane(labels, y0, h, fill, edge):
        n = len(labels)
        w = (W - 0.05 - x0 - gap * (n - 1)) / n
        xs = []
        for i, lab in enumerate(labels):
            x = x0 + i * (w + gap)
            ax.add_patch(FancyBboxPatch((x, y0), w, h, boxstyle="round,pad=0,rounding_size=0.1", fc=fill, ec=edge,
                                        lw=0.7))
            lines = render(lab, reg, "Hình 1").split("\n")
            for k, line in enumerate(lines):                 # first line of each box in bold
                ax.text(x + w / 2, y0 + h / 2 + ((len(lines) - 1) / 2 - k) * lh, line, ha="center", va="center",
                        fontsize=fs, fontweight="bold" if k == 0 else "normal")
            if i:
                ax.add_patch(FancyArrowPatch((x - gap + 0.02, y0 + h / 2), (x - 0.02, y0 + h / 2),
                                             arrowstyle="-|>", mutation_scale=6, lw=0.7, color=edge))
            xs.append((x, w))
        return xs

    top_y, top_h, bot_y, bot_h = 1.97, 1.58, 0.05, 1.32
    lane(TOP, top_y, top_h, "#DCE6F2", navy)
    bottom = lane(BOTTOM, bot_y, bot_h, "#EDEDED", grey)
    ax.text(0.33, top_y + top_h / 2, "Nghiên cứu\nchính", rotation=90, ha="center", va="center", fontsize=6.6,
            fontweight="bold", color=navy, linespacing=1.1)
    ax.text(0.33, bot_y + bot_h / 2, "Thí điểm", rotation=90, ha="center", va="center", fontsize=6.6,
            fontweight="bold", color=grey)
    x, w = bottom[-1]
    ax.add_patch(FancyArrowPatch((x + w / 2, bot_y + bot_h), (x + w / 2, top_y), arrowstyle="-|>", mutation_scale=7,
                                 lw=0.8, ls="--", color=navy))
    ax.text(x + w / 2 - 0.1, (bot_y + bot_h + top_y) / 2, "định hình", fontsize=fs, style="italic", color=navy,
            ha="right", va="center")
    FIG.parent.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(FIG.with_suffix(f".{ext}"), dpi=300)
    plt.close(fig)
    return FIG.with_suffix(".png")


def to_pdf(docx: Path, timeout: int = 600) -> Path:
    """Export with Microsoft Word (COM). The old PDF is removed first, so a failed export can never be counted. Word
    works on a fresh copy in a temporary folder next to the output: a Word instance that was stopped while it had the
    output open can make the next instance wait on a hidden recovery prompt for that very path."""
    import shutil

    pdf = docx.with_suffix(".pdf")
    pdf.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(dir=docx.parent) as t:
        src, dst = Path(t) / "export.docx", Path(t) / "export.pdf"
        shutil.copyfile(docx, src)
        ps = Path(t) / "export.ps1"
        ps.write_text(PS_EXPORT, encoding="utf-8")
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps),
                            "-src", str(src), "-dst", str(dst)], capture_output=True, timeout=timeout)
        if r.returncode or not dst.exists():
            raise SystemExit(f"Word không xuất được PDF (mã {r.returncode}): "
                             f"{r.stderr.decode('utf-8', 'replace')[-500:]}")
        shutil.move(str(dst), str(pdf))
    return pdf


def page_count(pdf: Path) -> int:
    import pymupdf

    with pymupdf.open(str(pdf)) as d:
        return d.page_count


def write_email(doc: dict, authors: list[dict]) -> Path:
    corr = next(a for a in authors if a.get("corresponding"))
    title = doc["title_vi"].upper()
    text = "\n".join([
        "Cách gửi: mở email của Ban tổ chức ngày 17/10/2026 (conference@pctu.edu.vn) → Trả lời (Reply) → đính kèm "
        f"{DOCX.name} → dán nội dung dưới đây → Gửi. Đọc lại bản thảo (và báo hai đồng tác giả) trước khi gửi.",
        "",
        "Tiêu đề (giữ tiêu đề Reply, có thể thêm): [FMC 2026 – P5] Gửi muộn bản thảo toàn văn",
        "",
        "---",
        "",
        "Kính gửi Ban Tổ chức Hội nghị Khoa học Quốc tế FMC 2026,",
        "",
        f"Nhóm tác giả đề tài \"{title}\" (mã đề tài P5, hình thức báo cáo Poster) xin gửi kèm bản thảo toàn văn "
        f"(file {DOCX.name}), trình bày theo mẫu toàn văn của Hội nghị. Bản thảo gồm kết quả thí điểm và thiết kế "
        "nghiên cứu chính; phần tóm tắt thống nhất với bản tóm tắt đã gửi.",
        "",
        "Nhóm tác giả thành thật xin lỗi vì đã gửi bản thảo sau hạn 17h00 ngày 10/11/2026. Kính mong Ban Tổ chức cho "
        "biết Hội nghị còn nhận bản toàn văn này để đưa vào kỷ yếu hay không. Nếu không còn nhận, nhóm tác giả vẫn "
        "tham gia báo cáo poster như đã xác nhận.",
        "",
        "Trân trọng cảm ơn Ban Tổ chức.",
        "",
        corr.get("name_vi") or corr["name"],
        "Báo cáo viên, đại diện nhóm tác giả",
        corr["affiliation"].split(", TP.")[0],
        f"Email: {corr['email']}",
        ""])
    p = OUT / "email_fulltext.txt"
    p.write_text(text, encoding="utf-8")
    return p


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    extra = Path(argv[argv.index("--extra-registry") + 1]) if "--extra-registry" in argv else None
    reg = load_registry(extra)
    text = render(SRC.read_text(encoding="utf-8"), reg, SRC.name)
    doc = fmc.parse_fulltext(text)
    probs = abstract_mismatch(doc, reg)
    cited = fmc.number_citations(doc)
    refs = {r["key"]: r for r in yaml.safe_load((ROOT / "manuscript" / "references.yaml").read_text(encoding="utf-8"))}
    status = {c["key"]: c["status"] for c in
              json.loads((ROOT / "manuscript" / "citations_verified.json").read_text(encoding="utf-8"))}
    ok = {k for k, s in status.items() if s == "ok" and k in refs}
    probs += fmc.fulltext_checks(doc, cited, ok)
    for p in probs:
        print("LỖI", p)
    if probs:
        return 1
    draw_workflow(reg)
    cfg = yaml.safe_load((ROOT / "configs" / "project.yaml").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "fulltext_fmc_rendered.md").write_text(text, encoding="utf-8")
    fmc.build_docx_fulltext(doc, [fmc.vancouver(refs[k]) for k in cited], DOCX, cfg["authors"], fmc.ft_template(ROOT),
                            ROOT)
    email = write_email(doc, cfg["authors"])
    vi, en = fmc.ft_words(doc, "vi"), fmc.ft_words(doc, "en")
    floats = sum(b[0] in ("table", "figure") for _, bl in doc["sections"] for b in bl)
    print(f"Tóm tắt VI {vi} từ, Abstract EN {en} từ (5 mục, kể cả tên mục; tối đa {fmc.FT_WORDS_MAX}); "
          f"{floats} bảng/hình; {len(cited)} tài liệu; -> {DOCX.relative_to(ROOT)} ({DOCX.stat().st_size // 1024} KB); "
          f"{email.relative_to(ROOT)}")
    if "--no-pdf" in argv:
        return 0
    pdf = to_pdf(DOCX)
    n = page_count(pdf)
    print(f"PDF (Word): {pdf.relative_to(ROOT)} — {n} trang (tối đa {fmc.FT_PAGES_MAX})")
    return 0 if n <= fmc.FT_PAGES_MAX else 1


if __name__ == "__main__":
    sys.exit(main())
