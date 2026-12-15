import importlib.util
from pathlib import Path

from PIL import Image

spec = importlib.util.spec_from_file_location(
    "figure1_composite", Path(__file__).resolve().parents[1] / "scripts/analysis/figure1_composite.py")
assert spec is not None and spec.loader is not None
fc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fc)


def test_compose_stacks_without_upscaling():
    a = Image.new("RGB", (400, 300), "red")
    b = Image.new("RGBA", (300, 100), (0, 0, 255, 255))
    out = fc.compose(a, b, gap=20, dpi=100)
    assert out.width == 400  # wider panel sets the width; b is centred, not stretched
    label = round(fc.LABEL_PT / 72 * 100)
    margin = label + 10
    assert out.height == margin + 300 + 20 + margin + 100
    # panel A pixels at full width, panel B centred
    assert out.getpixel((200, margin + 150)) == (255, 0, 0)
    yb = margin + 300 + 20 + margin + 50
    assert out.getpixel((200, yb)) == (0, 0, 255)
    assert out.getpixel((10, yb)) == (255, 255, 255)


def test_labels_drawn_in_margins():
    a = Image.new("RGB", (200, 50), "white")
    b = Image.new("RGB", (200, 50), "white")
    out = fc.compose(a, b, gap=20, dpi=100)
    label = round(fc.LABEL_PT / 72 * 100)
    top = out.crop((0, 0, label, label))
    assert top.convert("L").getextrema()[0] < 128  # an "A" glyph is there
