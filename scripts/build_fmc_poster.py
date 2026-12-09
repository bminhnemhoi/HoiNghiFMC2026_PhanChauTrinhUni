"""Build the FMC 2026 E-poster (abstract ID P5, task T7.2P) on the conference PPTX template.

Inputs
  manuscript/fmc/poster_fmc.md        poster text; every number is a {{registry key}} or a {{=design constant}}
  results/numbers.json                number registry (pilot.*, qc.*, gv.*, design.*); figures read it too
  manuscript/references.yaml          references, cited by key; only keys whose status is ok in
  manuscript/citations_verified.json  (scripts/verify_citations.py) are accepted, at most five (FMC rule)
  configs/project.yaml                authors, affiliations, corresponding e-mail (+ optional phone/address), freeze date
  a_mau_hoi_nghi/*Poster*Template*.pptx   conference template; its Vietnamese slide is kept with its logos, colours,
                                      header/body boxes and footer; the English and the instruction slides are removed
Outputs
  results/figures/fmc_poster_flow.{png,pdf}    Figure 1, workflow (frozen design counts)
  results/figures/fmc_poster_pilot.{png,pdf}   Figure 2, pilot label attribution (pilot counts, Clopper–Pearson CIs)
  manuscript/build/fmc/poster/FMC2026_P5_Poster.pptx / .pdf / preview.png

Layout. The poster is A0 portrait (84.1 x 118.9 cm, the template's own page). Sizes follow the FMC rules: title 60 pt
upper-case bold, section headings 44 pt, body 24-36 pt, captions 18 pt, sans-serif (Calibri, as in the template),
line spacing 1.25. Two passes: pass 1 writes every text box and asks PowerPoint (COM) for the height of its text;
pass 2 stacks the boxes column by column, lets each column's figure absorb the remaining height (within limits),
then the section gaps, so that both columns end on the template's footer line. The final file is measured again and
the build fails on any text overflow, a font size outside the FMC rules, a placeholder without a registry value, a
reference that is not verified, or wording the project forbids (independent checks, A4-A6/RQ4).
PDF export uses PowerPoint (COM) so the PDF looks exactly like the PPTX; preview.png is rendered with PyMuPDF.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/build_fmc_poster.py
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vnsoc.numbers import EN, PH, en_format  # noqa: E402

SRC = ROOT / "manuscript" / "fmc" / "poster_fmc.md"
# logo of the first author's institution (template header rule 1: "Logo đơn vị đang công tác"); PNG with transparency
AUTHOR_LOGO = ROOT / "manuscript" / "fmc" / "assets" / "logo_tdtu.png"
OUT = ROOT / "manuscript" / "build" / "fmc" / "poster"
FIG = ROOT / "results" / "figures"
STEM = "FMC2026_P5_Poster"
TEMPLATE_GLOB = "*Poster*Template*.pptx"

# --- style (template colours; FMC poster rules) -------------------------------------------------------------------
NAVY, RED, HEAD_FILL, BODY_FILL, INK = "243571", "AF1F26", "DDEAF6", "F2F2F2", "1A1A1A"
FONT = "Calibri"
PT = {"title": 60, "author": 36, "affil": 30, "head": 44, "body": 30, "ref": 24, "caption": 18, "footer": 24,
      "note": 18}
ALLOWED_PT = {60, 44, 36, 34, 32, 30, 28, 26, 24, 18}
LINE = 1.25                     # line spacing multiple (FMC: 1.25-1.5)
BULLET_GAP_PT = 9               # space before a bullet paragraph

# --- geometry, cm (template's Vietnamese slide) -------------------------------------------------------------------
COL_X = {"left": 2.49, "right": 42.36}
COL_W = 39.37
TITLE_X, TITLE_W, TITLE_Y = 2.49, 79.24, 14.06
Y_END = 116.90                  # bottom of the template footer box (113.57 + 3.33)
GAP_HEAD = 0.32                 # heading -> body (template)
GAP_SEC_MIN, GAP_SEC_MAX = 0.9, 1.8
TITLE_GAP = 0.9
INSET_BODY = (0.55, 0.35, 0.55, 0.40)      # left, top, right, bottom
INSET_HEAD = (0.30, 0.13, 0.30, 0.13)
FIG_PAD_X, FIG_PAD_Y = 0.40, 0.35
FIGS = {  # figure key -> (min height, max height) in cm, at the printed size (width = column - 2 * FIG_PAD_X)
    "flow": (15.0, 18.0),
    "pilot": (20.0, 27.0),
}

# --- template shapes (Vietnamese slide; ids from the template) -------------------------------------------------------
SECTIONS = [  # heading in poster_fmc.md, column, template heading shape id, template body shape id
    ("ĐẶT VẤN ĐỀ VÀ MỤC TIÊU NGHIÊN CỨU", "left", 110, 112),
    ("ĐỐI TƯỢNG VÀ PHƯƠNG PHÁP NGHIÊN CỨU", "left", 113, 114),
    ("KẾT QUẢ", "left", 126, 116),
    ("KẾT QUẢ (TIẾP)", "right", 111, 117),
    ("BÀN LUẬN", "right", 118, 119),
    ("KẾT LUẬN VÀ KIẾN NGHỊ", "right", 120, 121),
    ("TÀI LIỆU THAM KHẢO", "right", 122, 123),
]
TITLE_ID, FOOTER_ID, LOGO_BOX_ID, DUP_HEAD_ID = 109, 124, 129, 115
FIG_FILES = {"fmc_poster_flow": "flow", "fmc_poster_pilot": "pilot"}
MAX_REFS = 5
FORBIDDEN = [r"\bđộc lập\b", r"\bindependent\b", r"\bA[4-6]\b", r"\bRQ4\b"]
REQUIRED = ["chỉ do AI thực hiện, chưa có người duyệt"]   # góp ý BTC FMC 23/11/2026

PS_COM = r"""param([string]$src, [string]$json, [string]$tmp, [string]$pdf = "")
$ErrorActionPreference = "Stop"
$started = $false
if (-not (Get-Process POWERPNT -ErrorAction SilentlyContinue)) {
  # start our own instance with its temp folder next to the outputs (PowerPoint cannot open files if the
  # volume of the user's temp folder is full); COM then attaches to this single instance
  $env:TEMP = $tmp; $env:TMP = $tmp
  $exe = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\powerpnt.exe').'(default)'
  Start-Process -FilePath $exe -ArgumentList "/automation", "-Embedding" | Out-Null
  Start-Sleep -Seconds 8
  $started = $true
}
$app = New-Object -ComObject PowerPoint.Application
$before = $app.Presentations.Count
try {
  $p = $app.Presentations.Open($src, -1, 0, 0)
  try {
    $rows = @()
    foreach ($sh in $p.Slides.Item(1).Shapes) {
      if ($sh.HasTextFrame -eq -1) {
        $tf = $sh.TextFrame2
        $rows += [pscustomobject]@{ name = $sh.Name; left = $sh.Left; top = $sh.Top; width = $sh.Width;
          height = $sh.Height; bound_h = $tf.TextRange.BoundHeight; bound_w = $tf.TextRange.BoundWidth;
          mt = $tf.MarginTop; mb = $tf.MarginBottom; ml = $tf.MarginLeft; mr = $tf.MarginRight;
          chars = $tf.TextRange.Length }
      }
    }
    ConvertTo-Json -InputObject $rows -Depth 3 | Set-Content -Path $json -Encoding UTF8
    if ($pdf) { $p.SaveAs($pdf, 32) }
  } finally { $p.Close() }
} finally {
  if ($started -or $before -eq 0) { $app.Quit() }
  for ($i = 0; $started -and $i -lt 40 -and (Get-Process POWERPNT -ErrorAction SilentlyContinue); $i++) {
    Start-Sleep -Milliseconds 500 }
}
"""


def emu(cm: float) -> int:
    return int(round(cm * 360000))


def pt_cm(pt: float) -> float:
    return pt * 2.54 / 72


# --- poster text ------------------------------------------------------------------------------------------------
def render(text: str, reg: dict) -> str:
    """Fill {{key}} / {{key|en}} / {{=constant}} exactly as `vnsoc.numbers render` does; a missing key is an error."""
    missing = []

    def sub(m):
        k = m.group(1)
        if k.startswith("="):
            return k[1:]
        base = k.removesuffix(EN)
        if base not in reg:
            missing.append(k)
            return m.group(0)
        d = str(reg[base]["display"])
        return en_format(d) if k.endswith(EN) else d

    out = PH.sub(sub, text)
    if missing:
        raise SystemExit(f"{SRC.name}: khóa chưa có trong registry: {sorted(set(missing))}")
    return out


def parse(md: str) -> dict[str, list[tuple]]:
    """'## heading' -> blocks: ('bullet', level, text) | ('para', 0, text) | ('figure', path, caption)."""
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    secs: dict[str, list[tuple]] = {}
    cur = None
    for line in md.splitlines():
        if line.startswith("## "):
            cur = line[3:].strip()
            secs[cur] = []
            continue
        if cur is None or not line.strip():
            continue
        m = re.fullmatch(r"\s*!\[(.+)\]\((.+)\)\s*", line)
        if m:
            secs[cur].append(("figure", m.group(2).strip(), m.group(1).strip()))
            continue
        m = re.fullmatch(r"( *)- (.+)", line.rstrip())
        if m:
            secs[cur].append(("bullet", len(m.group(1)) // 2, m.group(2).strip()))
            continue
        secs[cur].append(("para", 0, line.strip()))
    return secs


def runs_of(text: str, **fmt) -> list[tuple[str, dict]]:
    parts = text.split("**")
    if len(parts) % 2 == 0:
        raise SystemExit(f"'**' không đóng: {text[:60]}")
    return [(p, dict(fmt, b=fmt.get("b", False) or i % 2 == 1)) for i, p in enumerate(parts) if p]


# --- references ---------------------------------------------------------------------------------------------------
def references(keys: list[str]) -> list[str]:
    refs = {r["key"]: r for r in yaml.safe_load((ROOT / "manuscript" / "references.yaml").read_text(encoding="utf-8"))}
    status = {r["key"]: r["status"] for r in
              json.loads((ROOT / "manuscript" / "citations_verified.json").read_text(encoding="utf-8"))}
    if len(keys) > MAX_REFS:
        raise SystemExit(f"{len(keys)} tài liệu > {MAX_REFS} (quy định FMC)")
    bad = [k for k in keys if status.get(k) != "ok" or k not in refs]
    if bad:
        raise SystemExit(f"tài liệu chưa kiểm (status khác ok trong citations_verified.json): {bad}")
    return [vancouver(refs[k]) for k in keys]


def _pages(pp: str) -> str:
    a, _, b = pp.partition("-")
    return a if not b or a == b else f"{a}-{b}"


def vancouver(e: dict) -> str:
    names = [x.strip() for x in e["authors"].rstrip(".").split(",") if x.strip()]
    if len(names) > 6 and names[-1].lower() not in ("et al", "et al."):     # full list in yaml -> 3 + et al
        names = names[:3] + ["et al"]
    authors, title, venue, year = ", ".join(names), e["title"].rstrip("."), str(e["venue"]), e["year"]
    if venue.lower().startswith("arxiv"):
        tail = f"arXiv [Preprint]. {year}. arXiv:{e['arxiv']}"
    elif venue.startswith(("Findings", "Proceedings")):
        m = re.fullmatch(r"(?P<v>.*):(?P<pp>[\w-]+)", venue)
        tail = f"In: {m['v']}. p. {_pages(m['pp'])}" if m else venue
    else:
        m = re.fullmatch(r"(?P<j>.*?)\s+(?P<vol>\d+)(?:\((?P<iss>[^)]+)\))?:(?P<pp>[\w-]+)", venue)
        tail = (f"{m['j']}. {year};{m['vol']}" + (f"({m['iss']})" if m["iss"] else "") + f":{_pages(m['pp'])}"
                if m else f"{venue}. {year}")
    return f"{authors}. {title}. {tail}."


# --- DrawingML helpers ----------------------------------------------------------------------------------------------
def _qn(tag):
    from pptx.oxml.ns import qn

    return qn(tag)


def _sub(parent, tag, **attrs):
    from lxml import etree

    el = etree.SubElement(parent, _qn(tag))
    for k, v in attrs.items():
        el.set(k, str(v))
    return el


def make_p(runs: list[tuple[str, dict]], *, size: float, align: str = "l", bullet: str | None = None, level: int = 0,
           autonum: bool = False, space_before: float = 0.0, color: str = INK):
    from lxml import etree

    p = etree.Element(_qn("a:p"))
    ppr = _sub(p, "a:pPr", algn=align)
    if bullet or autonum:
        hang = pt_cm(size) * (1.55 if autonum else 1.0)
        ppr.set("marL", str(emu(hang * (level + 1))))
        ppr.set("indent", str(-emu(hang)))
    else:
        ppr.set("marL", "0")
        ppr.set("indent", "0")
    _sub(_sub(ppr, "a:lnSpc"), "a:spcPct", val=int(LINE * 100000))
    _sub(_sub(ppr, "a:spcBef"), "a:spcPts", val=int(round(space_before * 100)))
    _sub(_sub(ppr, "a:spcAft"), "a:spcPts", val=0)
    if bullet or autonum:
        _sub(_sub(ppr, "a:buClr"), "a:srgbClr", val=NAVY)
        if autonum:
            _sub(ppr, "a:buFont", typeface=FONT)
            _sub(ppr, "a:buAutoNum", type="arabicPeriod")
        else:
            _sub(ppr, "a:buFont", typeface="Arial")
            _sub(ppr, "a:buChar", char=bullet)
    else:
        _sub(ppr, "a:buNone")
    for text, f in runs:
        for j, part in enumerate(text.split("<br>")):     # '<br>' = line break inside the paragraph
            r = _sub(p, "a:br" if j else "a:r")
            if j:
                _sub(r, "a:rPr", lang="vi-VN", sz=int(f.get("sz", size) * 100))
                r = _sub(p, "a:r")
            rpr = _sub(r, "a:rPr", lang="vi-VN", sz=int(f.get("sz", size) * 100), b=int(bool(f.get("b"))),
                       i=int(bool(f.get("i"))), u="none", dirty="0")
            if f.get("sup"):
                rpr.set("baseline", "30000")
            _sub(_sub(rpr, "a:solidFill"), "a:srgbClr", val=f.get("color", color))
            for t in ("a:latin", "a:ea", "a:cs"):
                _sub(rpr, t, typeface=FONT)
            _sub(r, "a:t").text = part
    end = _sub(p, "a:endParaRPr", lang="vi-VN", sz=int(size * 100), dirty="0")
    _sub(end, "a:latin", typeface=FONT)
    return p


def fill_text(shape, paras: list, inset=INSET_BODY, anchor: str = "t") -> None:
    """Replace the text of a template text box (keeps its fill and outline); fixed size, no autofit."""
    tx = shape._element.txBody
    body = tx.find(_qn("a:bodyPr"))
    for c in list(body):
        body.remove(c)
    _sub(body, "a:noAutofit")
    for k, v in zip(("lIns", "tIns", "rIns", "bIns"), inset):
        body.set(k, str(emu(v)))
    body.set("anchor", anchor)
    body.set("wrap", "square")
    for p in tx.findall(_qn("a:p")):
        tx.remove(p)
    for p in paras:
        tx.append(p)


def blocks_to_paras(blocks: list[tuple], size: float) -> list:
    out = []
    for i, (kind, level, text) in enumerate(blocks):
        gap = 0 if i == 0 else BULLET_GAP_PT * (0.6 if level else 1)
        if kind == "bullet":
            out.append(make_p(runs_of(text), size=size, bullet="–" if level else "•", level=level, space_before=gap))
        else:
            out.append(make_p(runs_of(text), size=size, space_before=gap))
    return out


# --- figures --------------------------------------------------------------------------------------------------------
def _plt():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.family": FONT, "pdf.fonttype": 42, "font.size": 20, "hatch.linewidth": 2.0})
    return plt


def _canvas(w: float, h: float):
    plt = _plt()
    fig = plt.figure(figsize=(w / 2.54, h / 2.54), dpi=300)
    fig.patch.set_facecolor("#" + BODY_FILL)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_axis_off()
    return plt, fig, ax


def _save(fig, plt, stem: str) -> Path:
    FIG.mkdir(parents=True, exist_ok=True)
    png = FIG / f"{stem}.png"
    fig.savefig(png, dpi=300, facecolor=fig.get_facecolor())
    fig.savefig(FIG / f"{stem}.pdf", facecolor=fig.get_facecolor())
    plt.close(fig)
    return png


def fig_flow(w: float, h: float, reg: dict, cfg: dict) -> Path:
    """Figure 1: workflow; counts are frozen design numbers from the registry."""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

    plt, fig, ax = _canvas(w, h)
    g = lambda k: _reg(reg, k)  # noqa: E731
    fz = cfg["dates"]["corpus_freeze"]
    fz = fz if isinstance(fz, dt.date) else dt.date.fromisoformat(str(fz))
    steps = [
        ("Kho hướng dẫn BYT", f"bản hiện hành,\nđóng băng {fz.day}/{fz.month}/{fz.year}",
         f"{g('design.frozen_n_guidelines')} văn bản"),
        ("Khuyến cáo", "liều, ngưỡng, thuốc, lịch…\ntrích nguyên văn + số trang", f"{g('qc.n_atoms')} khuyến cáo"),
        ("Giá trị đối chiếu", "chuẩn nước ngoài có tên\n(WHO, Mỹ, châu Âu…),\nbản BYT cũ, mồi",
         f"{g('qc.n_conflict')} khuyến cáo xung đột"),
        ("Hỏi mô hình", "tiếng Việt, tiếng Anh ×\nA0 không nêu quốc gia\nA1 nêu BYT · A2 truy xuất đoạn\nA3 kèm đúng đoạn BYT",
         "Qwen3-8B · Sailor2-8B · Vistral-7B"),
        ("Chấm theo quy tắc", "so giá trị trong câu trả lời\nvới mọi giá trị đã ghi;\nkhông dùng LLM gán nhãn", ""),
        ("Truy nguồn sai lệch", "", ""),               # colour chips = the labels of Figure 2
    ]
    m, gx, gy, pad = 0.25, 1.35, 1.45, 0.4
    bw, bh = (w - 2 * m - 2 * gx) / 3, (h - 2 * m - gy) / 2
    pos = [(m + i * (bw + gx), m + bh + gy) for i in range(3)] + [(m + (2 - i) * (bw + gx), m) for i in range(3)]
    for k, ((x, y), (title, body, count)) in enumerate(zip(pos, steps)):
        last = k == len(steps) - 1
        ax.add_patch(FancyBboxPatch((x, y), bw, bh, boxstyle="round,pad=0,rounding_size=0.45", lw=3.2,
                                    ec="#" + (RED if last else NAVY), fc="#" + (HEAD_FILL if last else "FFFFFF")))
        _fit(fig, ax, ax.text(x + bw / 2, y + bh - pad, title, ha="center", va="top", fontsize=27,
                              fontweight="bold", color="#" + NAVY), bw - 2 * pad)
        top = y + bh - pad - pt_cm(27) * 1.3                  # below the title
        bottom = y + pad + (pt_cm(25) * 1.35 if count else 0.0)
        if body:
            _fit(fig, ax, ax.text(x + bw / 2, (top + bottom) / 2, body, ha="center", va="center", fontsize=21,
                                  color="#333333", linespacing=1.15), bw - 2 * pad)
        if count:
            _fit(fig, ax, ax.text(x + bw / 2, y + pad, count, ha="center", va="bottom", fontsize=25,
                                  fontweight="bold", color="#" + RED), bw - 2 * pad)
        if last:
            size, chip, gap = 20, 0.72, 0.3
            line = pt_cm(size) * 1.38
            probe = [ax.text(0, 0, s, fontsize=size) for s in FLOW_CHIPS]
            lab_w = max(_text_w(fig, ax, t) for t in probe)
            for t in probe:
                t.remove()
            xc = x + (bw - chip - gap - lab_w) / 2
            yc = (top + bottom) / 2 + (len(FLOW_CHIPS) - 1) * line / 2
            for label, (_, _, fc, _) in zip(FLOW_CHIPS, CATS):
                ax.add_patch(Rectangle((xc, yc - chip / 2), chip, chip, fc=fc, ec="none"))
                ax.text(xc + chip + gap, yc, label, ha="left", va="center", fontsize=size, color="#" + INK)
                yc -= line
    arrow = dict(arrowstyle="-|>", mutation_scale=34, lw=3.6, color="#" + NAVY, shrinkA=6, shrinkB=6)
    for a, b in ((0, 1), (1, 2)):
        ya = pos[a][1] + bh / 2
        ax.add_patch(FancyArrowPatch((pos[a][0] + bw, ya), (pos[b][0], ya), **arrow))
    ax.add_patch(FancyArrowPatch((pos[2][0] + bw / 2, pos[2][1]), (pos[3][0] + bw / 2, pos[3][1] + bh), **arrow))
    for a, b in ((3, 4), (4, 5)):
        ya = pos[a][1] + bh / 2
        ax.add_patch(FancyArrowPatch((pos[a][0], ya), (pos[b][0] + bw, ya), **arrow))
    return _save(fig, plt, "fmc_poster_flow")


CATS = [  # registry metric, legend label, fill, text colour
    ("correct", "Đúng theo BYT", "#0072B2", "white"),
    ("foreign", "Trùng chuẩn nước ngoài", "#" + RED, "white"),
    ("stale", "Trùng bản BYT cũ", "#E69F00", "black"),
    ("unattributed", "Không khớp nguồn đã ghi", "#8F8F8F", "black"),   # ΔE ≥ 15 vs blue (dataviz validate_palette)
    ("abstain", "Bộ chấm không trích được giá trị", "#D0D0D0", "black"),
]
CONDS = [("A0", "không nêu\nquốc gia"), ("A1", "nêu BYT"), ("A3", "kèm đúng\nđoạn BYT")]
FLOW_CHIPS = ["đúng theo BYT", "trùng chuẩn nước ngoài", "trùng bản BYT cũ", "không khớp nguồn đã ghi",
              "không trích được giá trị"]                 # same order and colours as CATS (Figure 2)


def pilot_cells(reg: dict, group: str) -> dict:
    out = {}
    for c, _ in CONDS:
        for lang in ("vi", "en"):
            key = f"pilot.{c.lower()}_{lang}_{group}"
            cell = {m: int(reg[f"{key}_{m}"]["value"]) for m, *_ in CATS}
            cell["n"] = int(reg[f"{key}_n"]["value"])
            cell["decoy"] = int(reg[f"{key}_decoy"]["value"])
            if sum(cell[m] for m, *_ in CATS) != cell["n"]:
                raise SystemExit(f"{key}: các nhãn không cộng đủ n")
            if cell["decoy"] > cell["unattributed"]:
                raise SystemExit(f"{key}: trùng mồi > không khớp nguồn")
            cell["ci"] = reg.get(f"{key}_correct_ci", {}).get("display")
            cell["pct"] = reg.get(f"{key}_correct_pct", {}).get("display")
            cell["stale_d"] = str(reg[f"{key}_stale"]["display"])
            cell["n_d"] = str(reg[f"{key}_n"]["display"])
            out[(c, lang)] = cell
    return out


def fig_pilot(w: float, h: float, reg: dict) -> Path:
    """Figure 2: label attribution of the pilot answers (registry counts; CI only where the registry has one)."""
    from matplotlib.patches import Rectangle

    plt, fig, ax = _canvas(w, h)
    lab_w, right_w = 7.3, 8.6
    x0, x1 = lab_w, w - right_w
    # legend (two rows)
    ly, sw = h - 0.55, 0.85
    rows = [CATS[:3], CATS[3:]]
    for r, cats in enumerate(rows):
        x, y = 0.3, ly - r * 1.25
        for m, label, fc, _ in cats:
            ax.add_patch(Rectangle((x, y - sw), sw, sw, fc=fc, ec="none"))
            t = ax.text(x + sw + 0.3, y - sw / 2, label, va="center", ha="left", fontsize=20, color="#" + INK)
            x += sw + 0.3 + _text_w(fig, ax, t) + 1.0
            if m == "unattributed":
                ax.add_patch(Rectangle((x, y - sw), sw, sw, fc=fc, ec="white", hatch="//", lw=0))
                t = ax.text(x + sw + 0.3, y - sw / 2, "trong đó trùng mồi", va="center", ha="left", fontsize=20,
                            color="#" + INK)
                x += sw + 0.3 + _text_w(fig, ax, t) + 1.0
    top = ly - 2 * 1.25 - 0.35
    panels = [("conflict", f"(a) {reg['pilot.n_conflict_atoms']['display']} khuyến cáo khác chuẩn nước ngoài có tên",
               f"Đúng, % (KTC {reg['pilot.ci_level']['display']})"),
              ("drift", f"(b) {reg['pilot.n_drift_atoms']['display']} khuyến cáo khác bản BYT cũ", "Trùng bản cũ")]
    title_h, gap_p = 1.15, 0.7
    block = (top - 0.25 - gap_p - 2 * title_h) / 2
    units = 6 * (1 + 2 * 0.11) + 2 * 0.55    # six bars with 0.11 bar above and below each + two condition gaps
    bar = block / units
    y = top
    for group, title, right_head in panels:
        cells = pilot_cells(reg, group)
        ax.text(0.3, y - title_h / 2, title, ha="left", va="center", fontsize=23, fontweight="bold", color="#" + NAVY)
        ax.text(w - 0.3, y - title_h / 2, right_head, ha="right", va="center", fontsize=20, fontweight="bold",
                color="#" + NAVY)
        y -= title_h
        for gi, (cond, desc) in enumerate(CONDS):
            if gi:
                y -= 0.55 * bar
            yg = y
            for lang in ("vi", "en"):
                c = cells[(cond, lang)]
                y -= 0.11 * bar
                yb = y - bar
                unit = (x1 - x0) / c["n"]
                x = x0
                for m, _, fc, tc in CATS:
                    k = c[m]
                    if not k:
                        continue
                    ax.add_patch(Rectangle((x, yb), k * unit, bar, fc=fc, ec="#" + BODY_FILL, lw=1.5))  # surface gap
                    if m == "unattributed" and c["decoy"]:
                        ax.add_patch(Rectangle((x, yb), c["decoy"] * unit, bar, fc="none", ec="white", hatch="//",
                                               lw=0))
                    ax.text(x + k * unit / 2, yb + bar / 2, str(k), ha="center", va="center", fontsize=21,
                            fontweight="bold", color=tc)
                    x += k * unit
                ax.text(x0 - 0.3, yb + bar / 2, lang.upper(), ha="right", va="center", fontsize=21, color="#" + INK)
                if group == "conflict":
                    txt = f"{c['pct']} ({c['ci']})" if c["ci"] else ""
                else:
                    txt = f"{c['stale_d']}/{c['n_d']}"
                ax.text(w - 0.3, yb + bar / 2, txt, ha="right", va="center", fontsize=21, color="#" + INK)
                y = yb - 0.11 * bar
            ym = (yg + y) / 2
            ax.text(0.3, ym + 0.05, cond, ha="left", va="bottom", fontsize=23, fontweight="bold", color="#" + NAVY)
            ax.text(0.3, ym - 0.05, desc, ha="left", va="top", fontsize=18, color="#333333", linespacing=1.1)
        y -= gap_p
    return _save(fig, plt, "fmc_poster_pilot")


def _reg(reg: dict, key: str) -> str:
    if key not in reg:
        raise SystemExit(f"hình cần khóa registry chưa có: {key}")
    return str(reg[key]["display"])


def _fit(fig, ax, t, max_w: float, min_size: float = 18.0):
    """Shrink a text artist until it is at most max_w cm wide (never below min_size pt, the FMC caption size)."""
    while _text_w(fig, ax, t) > max_w and t.get_fontsize() > min_size:
        t.set_fontsize(t.get_fontsize() - 0.5)
    return t


def _text_w(fig, ax, t) -> float:
    """Width of a text artist in data units (cm)."""
    r = fig.canvas.get_renderer()
    bb = t.get_window_extent(renderer=r)
    (xa, _), (xb, _) = ax.transData.inverted().transform([(bb.x0, 0), (bb.x1, 0)])
    return xb - xa


# --- PowerPoint COM -------------------------------------------------------------------------------------------------
@contextmanager
def workdir():
    """Temporary folder next to the outputs (the system temp volume may be full). PowerPoint keeps writing its
    diagnostics into its temp folder for a few seconds after Quit, so removal is retried before giving up."""
    t = Path(tempfile.mkdtemp(prefix="_work_", dir=OUT))
    try:
        yield t
    finally:
        for _ in range(30):
            shutil.rmtree(t, ignore_errors=True)
            if not t.exists():
                break
            time.sleep(1)
        else:
            print(f"CHÚ Ý: chưa xóa được thư mục tạm {t} (PowerPoint còn giữ tệp) — xóa tay")


def com(pptx: Path, pdf: Path | None = None) -> dict[str, dict]:
    with workdir() as t:
        ps, js, tmp = Path(t) / "com.ps1", Path(t) / "m.json", Path(t) / "pptemp"
        tmp.mkdir()
        ps.write_text(PS_COM, encoding="utf-8")
        args = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps), "-src", str(pptx),
                "-json", str(js), "-tmp", str(tmp)] + (["-pdf", str(pdf)] if pdf else [])
        r = subprocess.run(args, capture_output=True, text=True, timeout=600)
        if r.returncode != 0 or not js.exists():
            raise SystemExit(f"PowerPoint COM lỗi: {r.stdout[-800:]} {r.stderr[-800:]}")
        rows = json.loads(js.read_text(encoding="utf-8-sig"))
    rows = rows if isinstance(rows, list) else [rows]
    return {x["name"]: x for x in rows}


def need_cm(m: dict) -> float:
    return pt_cm(m["bound_h"] + m["mt"] + m["mb"]) + 0.05


# --- poster ---------------------------------------------------------------------------------------------------------
@dataclass
class Item:
    name: str
    kind: str                    # head | text | figure | caption | footer
    fig: str | None = None
    height: float = 0.0


@dataclass
class Poster:
    prs: object
    slide: object
    shapes: dict = field(default_factory=dict)       # name -> shape
    columns: dict = field(default_factory=lambda: {"left": [], "right": []})   # col -> list of sections (Items)
    title_name: str = "poster:title"
    footer_name: str = "poster:footer"
    captions: dict = field(default_factory=dict)     # figure key -> caption (alt text of the picture)


def _template() -> Path:
    found = sorted((ROOT / "a_mau_hoi_nghi").glob(TEMPLATE_GLOB))
    if not found:
        raise SystemExit(f"không thấy mẫu poster a_mau_hoi_nghi/{TEMPLATE_GLOB}")
    return found[0]


def _by_id(slide, sid: int):
    for s in slide.shapes:
        if s.shape_id == sid:
            return s
    raise SystemExit(f"mẫu poster thiếu shape id {sid}")


def _clone(slide, shape, name: str):
    el = copy.deepcopy(shape._element)
    new_id = max(s.shape_id for s in slide.shapes) + 1
    el.nvSpPr.cNvPr.set("id", str(new_id))
    el.nvSpPr.cNvPr.set("name", name)
    slide.shapes._spTree.insert_element_before(el, "p:extLst")
    return next(s for s in slide.shapes if s.shape_id == new_id)


def open_template():
    from pptx import Presentation

    prs = Presentation(str(_template()))
    ids = prs.slides._sldIdLst
    keep = None
    for i, s in enumerate(prs.slides):
        texts = " ".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame)
        if "TÊN BÁO CÁO" in texts:
            keep = i
    if keep is None:
        raise SystemExit("mẫu poster không có trang tiếng Việt ('TÊN BÁO CÁO')")
    for i in reversed(range(len(ids))):
        if i != keep:
            sid = ids[i]
            ids.remove(sid)
            prs.part.drop_rel(sid.rId)
    return prs, prs.slides[0]


def build_content(secs: dict, cfg: dict) -> Poster:
    prs, slide = open_template()
    P = Poster(prs, slide)
    authors = cfg["authors"]
    # title block: title, authors (corresponding author marked *), affiliations
    title = _by_id(slide, TITLE_ID)
    title.name = P.title_name
    aff: list[str] = []
    for a in authors:
        if a["affiliation"] not in aff:
            aff.append(a["affiliation"])
    ttl = "<br>".join(x.upper() for x in " ".join(t for _, _, t in secs["TIÊU ĐỀ"]).split("<br>"))
    paras = [make_p([(ttl, {"b": True, "color": RED})], size=PT["title"], align="ctr")]
    au = []
    for i, a in enumerate(authors):
        sup = str(aff.index(a["affiliation"]) + 1) + (",*" if a.get("corresponding") else "")
        au += [(a.get("name_vi") or a["name"], {"b": True, "color": NAVY}),
               (sup, {"b": True, "color": NAVY, "sup": True})]
        if i < len(authors) - 1:
            au.append((", ", {"b": True, "color": NAVY}))
    paras.append(make_p(au, size=PT["author"], align="ctr", space_before=10))
    insts: dict[str, list[tuple[int, str]]] = {}     # "Khoa Y, Trường …" -> one line per institution
    for i, x in enumerate(aff):
        dept, _, inst = x.partition(", ")
        insts.setdefault(inst, []).append((i + 1, dept))
    for j, (inst, depts) in enumerate(insts.items()):
        line = []
        for k, dept in depts:
            line += [(str(k), {"sup": True}), (f"{dept}, ", {})]
        paras.append(make_p(line + [(inst, {})], size=PT["affil"], align="ctr", space_before=4 if j else 8))
    fill_text(title, paras, inset=(0.3, 0.1, 0.3, 0.1))
    P.shapes[P.title_name] = title
    # the template's "insert the logo of your affiliated institution here" box: the first author's institution logo
    # (AUTHOR_LOGO) is fitted inside the box, centred, and the placeholder frame is removed; without the file the
    # frame is left empty and the build says so
    logo = _by_id(slide, LOGO_BOX_ID)
    logo.name = "poster:logo-frame"
    if AUTHOR_LOGO.exists():
        from PIL import Image

        with Image.open(AUTHOR_LOGO) as im:
            iw, ih = im.size
        bx, by, bw, bh = logo.left, logo.top, logo.width, logo.height
        pad = int(min(bw, bh) * 0.04)
        sc = min((bw - 2 * pad) / iw, (bh - 2 * pad) / ih)
        w, h = int(iw * sc), int(ih * sc)
        slide.shapes.add_picture(str(AUTHOR_LOGO), bx + (bw - w) // 2, by + (bh - h) // 2, w, h).name = "poster:author-logo"
        logo._element.getparent().remove(logo._element)
    else:
        fill_text(logo, [make_p([], size=PT["body"], align="ctr")], inset=INSET_HEAD, anchor="ctr")
    # duplicate empty heading box of the template
    dup = _by_id(slide, DUP_HEAD_ID)
    dup._element.getparent().remove(dup._element)
    # sections
    missing = [h for h, *_ in SECTIONS if h not in secs]
    if missing:
        raise SystemExit(f"{SRC.name} thiếu mục: {missing}")
    for si, (heading, col, hid, bid) in enumerate(SECTIONS):
        items: list[Item] = []
        head = _by_id(slide, hid)
        head.name = f"poster:head:{si}"
        fill_text(head, [make_p([(heading, {"b": True, "color": NAVY})], size=PT["head"])], inset=INSET_HEAD)
        P.shapes[head.name] = head
        items.append(Item(head.name, "head"))
        body = _by_id(slide, bid)
        text_blocks: list[tuple] = []
        used_body = False
        blocks = secs[heading]
        if heading == "TÀI LIỆU THAM KHẢO":
            keys = [t for k, _, t in blocks if k == "bullet"]
            paras = [make_p([(r, {})], size=PT["ref"], autonum=True, space_before=0 if i == 0 else 5)
                     for i, r in enumerate(references(keys))]
            body.name = f"poster:text:{si}:0"
            fill_text(body, paras)
            P.shapes[body.name] = body
            items.append(Item(body.name, "text"))
            P.columns[col].append(items)
            continue

        def flush(n):
            nonlocal used_body
            if not text_blocks:
                return
            shp = body if not used_body else _clone(slide, body, f"poster:text:{si}:{n}")
            used_body = True
            shp.name = f"poster:text:{si}:{n}"
            fill_text(shp, blocks_to_paras(text_blocks, PT["body"]))
            P.shapes[shp.name] = shp
            items.append(Item(shp.name, "text"))
            text_blocks.clear()

        for n, blk in enumerate(blocks):
            if blk[0] == "figure":
                flush(n)
                stem = Path(blk[1]).stem
                if stem not in FIG_FILES:
                    raise SystemExit(f"hình không biết cách vẽ: {blk[1]}")
                key = FIG_FILES[stem]
                P.captions[key] = blk[2]
                bg = _clone(slide, body, f"poster:figbg:{key}")
                fill_text(bg, [make_p([], size=PT["caption"])])
                P.shapes[bg.name] = bg
                items.append(Item(bg.name, "figure", fig=key))
                cap = _clone(slide, body, f"poster:cap:{key}")
                fill_text(cap, [make_p(runs_of(blk[2], i=True), size=PT["caption"], color="333333")],
                          inset=(INSET_BODY[0], 0.05, INSET_BODY[2], 0.30))
                P.shapes[cap.name] = cap
                items.append(Item(cap.name, "caption"))
            else:
                text_blocks.append(blk)
        flush(len(blocks))
        if not used_body:
            body._element.getparent().remove(body._element)
        P.columns[col].append(items)
    # footer: corresponding author (*), links, AI-use disclosure
    corr = next(a for a in authors if a.get("corresponding"))
    who = f"{corr.get('name_vi') or corr['name']}. {corr['affiliation']}."
    if corr.get("address"):
        who += f" {corr['address']}."
    who += f" Email: {corr['email']}."
    if corr.get("phone"):
        who += f" Điện thoại: {corr['phone']}."
    foot = _by_id(slide, FOOTER_ID)
    foot.name = P.footer_name
    paras = [make_p([("*Tác giả chính liên hệ: ", {"b": True, "i": True, "color": NAVY}),
                     (who, {"i": True, "color": NAVY})], size=PT["footer"])]
    for _, _, t in secs.get("LIÊN HỆ", []):
        paras.append(make_p(runs_of(t, color=NAVY), size=PT["footer"], space_before=4))
    for _, _, t in secs.get("CÔNG BỐ DÙNG AI", []):
        paras.append(make_p(runs_of(t, i=True), size=PT["note"], space_before=6, color="333333"))
    fill_text(foot, paras, inset=(0.45, 0.25, 0.45, 0.30))
    P.shapes[foot.name] = foot
    P.columns["right"].append([Item(foot.name, "footer")])
    return P


def place_all(P: Poster, x: dict[str, float], w: float, y: float = 0.0, h: float = 8.0) -> None:
    for name, s in P.shapes.items():
        if name == P.title_name:
            s.left, s.top, s.width, s.height = emu(TITLE_X), emu(TITLE_Y), emu(TITLE_W), emu(h)
    for col, secs in P.columns.items():
        for items in secs:
            for it in items:
                s = P.shapes[it.name]
                s.left, s.top, s.width, s.height = emu(x[col]), emu(y), emu(w), emu(h)


def layout(P: Poster, meas: dict[str, dict]) -> tuple[dict, dict, float]:
    """Positions (cm) of every column item and the height of each figure. Returns ({name: (x, y, h)}, {fig: h}, y0)."""
    title_h = need_cm(meas[P.title_name])
    y0 = TITLE_Y + title_h + TITLE_GAP
    pos, fig_h = {P.title_name: (TITLE_X, TITLE_Y, title_h)}, {}
    for col, secs in P.columns.items():
        for items in secs:
            for it in items:
                it.height = need_cm(meas[it.name]) if it.kind != "figure" else 0.0
        figs = [it for items in secs for it in items if it.kind == "figure"]
        n_gaps = len(secs) - 1
        n_head = sum(1 for items in secs for it in items if it.kind == "head")
        fixed = sum(it.height for items in secs for it in items) + n_head * GAP_HEAD
        fmin = sum(FIGS[f.fig][0] + 2 * FIG_PAD_Y for f in figs)
        slack = (Y_END - y0) - fixed - fmin - n_gaps * GAP_SEC_MIN
        if slack < -0.01:
            raise SystemExit(f"cột {col}: tràn {-slack:.1f} cm — rút gọn chữ trong {SRC.name}")
        span = sum(FIGS[f.fig][1] - FIGS[f.fig][0] for f in figs)
        grow = min(slack, span)                           # figures share the slack in proportion to their range
        for f in figs:
            lo, hi = FIGS[f.fig]
            fig_h[f.fig] = lo + grow * (hi - lo) / span
            f.height = fig_h[f.fig] + 2 * FIG_PAD_Y
        slack -= grow
        gap = GAP_SEC_MIN + (min(slack / n_gaps, GAP_SEC_MAX - GAP_SEC_MIN) if n_gaps else 0.0)
        slack -= (gap - GAP_SEC_MIN) * n_gaps
        texts = [it for items in secs for it in items if it.kind == "text"]
        for it in texts:                                  # what is left: bottom padding of the text boxes
            it.height += max(slack, 0.0) / len(texts)
        y = y0
        for si, items in enumerate(secs):
            if si:
                y += gap
            for it in items:
                pos[it.name] = (COL_X[col], y, it.height)
                y += it.height + (GAP_HEAD if it.kind == "head" else 0.0)
        if abs(y - Y_END) > 0.05:
            raise SystemExit(f"cột {col}: kết thúc ở {y:.2f} cm, khác {Y_END} cm")
    return pos, fig_h, y0


def apply_layout(P: Poster, pos: dict, figs: dict[str, Path]) -> None:
    for name, (x, y, h) in pos.items():
        s = P.shapes[name]
        w = TITLE_W if name == P.title_name else COL_W
        s.left, s.top, s.width, s.height = emu(x), emu(y), emu(w), emu(h)
    for name, s in P.shapes.items():
        if name.startswith("poster:figbg:"):
            key = name.split(":")[-1]
            x, y, h = pos[name]
            pic = P.slide.shapes.add_picture(str(figs[key]), emu(x + FIG_PAD_X), emu(y + FIG_PAD_Y),
                                             emu(COL_W - 2 * FIG_PAD_X), emu(h - 2 * FIG_PAD_Y))
            pic.name = f"poster:figure:{key}"
            pic._element.nvPicPr.cNvPr.set("descr", P.captions.get(key, ""))


# --- checks ---------------------------------------------------------------------------------------------------------
def check(P: Poster, meas: dict[str, dict]) -> list[str]:
    probs = []
    for name in P.shapes:
        m = meas.get(name)
        if m is None:
            probs.append(f"{name}: không đo được")
            continue
        if m["chars"] and m["bound_h"] + m["mt"] + m["mb"] > m["height"] + 0.5:
            probs.append(f"{name}: tràn chữ dọc ({m['bound_h'] + m['mt'] + m['mb']:.1f} > {m['height']:.1f} pt)")
        if m["chars"] and m["bound_w"] > m["width"] - m["ml"] - m["mr"] + 0.5:
            probs.append(f"{name}: tràn chữ ngang")
    xml = P.slide._element.xml
    sizes = {int(s) // 100 for s in re.findall(r'<a:rPr[^>]*\bsz="(\d+)"', xml)}
    if sizes - ALLOWED_PT:
        probs.append(f"cỡ chữ ngoài quy định FMC: {sorted(sizes - ALLOWED_PT)}")
    fonts = set(re.findall(r'<a:latin typeface="([^"]+)"', xml))
    if fonts - {FONT}:
        probs.append(f"font khác {FONT}: {sorted(fonts - {FONT})}")
    for name, s in P.shapes.items():
        for p in s._element.txBody.findall(_qn("a:p")):
            if p.find(_qn("a:r")) is None:
                continue
            sp = p.find(f"{_qn('a:pPr')}/{_qn('a:lnSpc')}/{_qn('a:spcPct')}")
            if sp is None or not 125000 <= int(sp.get("val")) <= 150000:
                probs.append(f"{name}: giãn dòng ngoài 1,25–1,5")
    text = " ".join(s.text_frame.text for s in P.shapes.values())
    if "{{" in text or "}}" in text:
        probs.append("còn placeholder chưa điền")
    for pat in FORBIDDEN:
        if re.search(pat, text, flags=re.I):
            probs.append(f"chữ bị cấm trong poster: {pat}")
    for req in REQUIRED:
        if req not in text:
            probs.append(f"thiếu câu bắt buộc: '{req}'")
    cites = {int(n) for grp in re.findall(r"\[(\d+(?:,\s*\d+)*)\]", text) for n in grp.split(",")}
    n_refs = len(P.shapes["poster:text:6:0"].text_frame.paragraphs)
    if cites != set(range(1, n_refs + 1)):
        probs.append(f"trích dẫn trong bài {sorted(cites)} không khớp {n_refs} tài liệu")
    return probs


def preview(pdf: Path, png: Path, dpi: int = 48) -> None:
    import pymupdf

    with pymupdf.open(pdf) as d:
        if d.page_count != 1:
            raise SystemExit(f"{pdf.name}: {d.page_count} trang (cần 1)")
        r = d[0].rect
        if abs(r.width / 72 * 2.54 - 84.1) > 0.3 or abs(r.height / 72 * 2.54 - 118.9) > 0.3:
            raise SystemExit(f"{pdf.name}: khổ {r.width / 72 * 2.54:.1f} x {r.height / 72 * 2.54:.1f} cm, không phải A0")
        d[0].get_pixmap(dpi=dpi).save(png)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="build_fmc_poster")
    ap.add_argument("--registry", default=str(ROOT / "results" / "numbers.json"))
    a = ap.parse_args(argv)
    reg = json.loads(Path(a.registry).read_text(encoding="utf-8"))
    cfg = yaml.safe_load((ROOT / "configs" / "project.yaml").read_text(encoding="utf-8"))
    secs = parse(render(SRC.read_text(encoding="utf-8"), reg))
    OUT.mkdir(parents=True, exist_ok=True)
    pptx, pdf = OUT / f"{STEM}.pptx", OUT / f"{STEM}.pdf"
    with workdir() as t:
        P = build_content(secs, cfg)                          # pass 1: text only, measured by PowerPoint
        place_all(P, COL_X, COL_W)
        p1 = Path(t) / "pass1.pptx"
        P.prs.save(p1)
        pos, fig_h, y0 = layout(P, com(p1))
    fw = COL_W - 2 * FIG_PAD_X
    figs = {"flow": fig_flow(fw, fig_h["flow"], reg, cfg), "pilot": fig_pilot(fw, fig_h["pilot"], reg)}
    P = build_content(secs, cfg)                              # pass 2: same text, final positions + figures
    if set(pos) - set(P.shapes):
        raise SystemExit("pass 2 khác pass 1")
    apply_layout(P, pos, figs)
    P.prs.core_properties.title = " ".join(t for _, _, t in secs["TIÊU ĐỀ"]).replace("<br>", " ")
    P.prs.core_properties.author = next(x.get("name_vi") or x["name"] for x in cfg["authors"] if x.get("corresponding"))
    P.prs.core_properties.subject = "FMC 2026 — E-Poster, mã đề tài P5"
    P.prs.save(pptx)
    meas = com(pptx, pdf)
    probs = check(P, meas)
    preview(pdf, OUT / "preview.png")
    print(f"OK: {pptx.relative_to(ROOT)}  {pptx.stat().st_size // 1024} KB")
    print(f"    {pdf.relative_to(ROOT)}  {pdf.stat().st_size // 1024} KB;  preview.png")
    print(f"    hình: {', '.join(str(p.relative_to(ROOT)) for p in figs.values())} (+ .pdf)")
    print(f"    cột bắt đầu {y0:.1f} cm; hình 1 cao {fig_h['flow']:.1f} cm; hình 2 cao {fig_h['pilot']:.1f} cm")
    corr = next(x for x in cfg["authors"] if x.get("corresponding"))
    for k, what in (("phone", "số điện thoại"), ("address", "địa chỉ")):
        if not corr.get(k):
            print(f"    CHÚ Ý: footer thiếu {what} của tác giả liên hệ (thêm authors[].{k} trong configs/project.yaml)")
    if not AUTHOR_LOGO.exists():
        print(f"    CHÚ Ý: khung logo đơn vị tác giả để trống (thiếu {AUTHOR_LOGO.relative_to(ROOT)})")
    if probs:
        print("LỖI:\n  " + "\n  ".join(probs))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
