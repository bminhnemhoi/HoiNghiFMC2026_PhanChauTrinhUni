"""Figure 1 for JMIR: one file with panel A (study workflow) above panel B (atom anatomy).

JMIR takes one image file per figure, so the two panels drawn by
scripts/analysis/figures_main.py (fig1_workflow) and
scripts/analysis/figure_atom_anatomy.py (fig1b_atom_anatomy) are stacked here.
Run after both panels are rebuilt (HANDOFF section 23, step 7):

    python scripts/analysis/figure1_composite.py

Reads results/figures/fig1_workflow.png and fig1b_atom_anatomy.png and writes
results/figures/fig1_composite.png and .pdf. Figure 2 (A and B above C) is built the same way:

    python scripts/analysis/figure1_composite.py --no-labels --a results/figures/fig2_attribution.png
        --b results/figures/fig2c_two_baselines/fig2c_two_baselines.png --out results/figures/fig2_composite

Pure image assembly: no numbers.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FIG = Path("results/figures")
PANEL_A = FIG / "fig1_workflow.png"
PANEL_B = FIG / "fig1b_atom_anatomy.png"
OUT = FIG / "fig1_composite"
DPI = 300
GAP = 60  # pixels between panels (0.2 inch at 300 dpi)
LABEL_PT = 14


def _font(px: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for name in ("arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"):
        try:
            return ImageFont.truetype(name, px)
        except OSError:
            continue
    return ImageFont.load_default()


def _rgb(im: Image.Image) -> Image.Image:
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, "white")
        bg.paste(im, mask=im.split()[-1])
        return bg
    return im.convert("RGB")


def compose(a: Image.Image, b: Image.Image, gap: int = GAP, dpi: int = DPI, labels: bool = True) -> Image.Image:
    """Stack a above b on white, both at the width of the wider panel, with A/B labels (labels=False when the panels
    carry their own letters, as in Figure 2).

    The narrower panel is centred, never upscaled, so no panel loses resolution.
    """
    a, b = _rgb(a), _rgb(b)
    label_px = round(LABEL_PT / 72 * dpi)
    margin = label_px + gap // 2 if labels else 0  # room for the label above each panel
    width = max(a.width, b.width)
    height = margin + a.height + gap + margin + b.height
    out = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(out)
    font = _font(label_px)
    y = 0
    for tag, panel in (("A", a), ("B", b)):
        if labels:
            draw.text((0, y), tag, fill="black", font=font)
        y += margin
        out.paste(panel, ((width - panel.width) // 2, y))
        y += panel.height + gap
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Stack Figure 1 panels A and B into one file")
    ap.add_argument("--a", type=Path, default=PANEL_A)
    ap.add_argument("--b", type=Path, default=PANEL_B)
    ap.add_argument("--out", type=Path, default=OUT, help="output path without extension")
    ap.add_argument("--no-labels", action="store_true", help="the panels already carry their letters (Figure 2)")
    args = ap.parse_args()
    for p in (args.a, args.b):
        if not p.exists():
            raise SystemExit(f"missing panel: {p} (build it first)")
    im = compose(Image.open(args.a), Image.open(args.b), labels=not args.no_labels)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    im.save(args.out.with_suffix(".png"), dpi=(DPI, DPI))
    im.save(args.out.with_suffix(".pdf"), resolution=DPI)
    print(f"wrote {args.out}.png and .pdf ({im.width}x{im.height} px at {DPI} dpi)")


if __name__ == "__main__":
    main()
