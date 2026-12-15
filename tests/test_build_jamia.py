"""Đếm giới hạn JAMIA: chỉ tính lời văn, không tính bảng, chú thích, tiêu đề, trích dẫn và chú thích HTML."""
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_jamia as bj  # noqa: E402

DOC = """<!-- abstract:start -->
## ABSTRACT

**Objective:** one two three.
<!-- abstract:end -->
<!-- body:start -->
## BACKGROUND AND SIGNIFICANCE

<!-- not counted at all -->
Four words are here [@key2026a; @key2026b]. Value {{ext.e1.est|en}} (0.030 – 0.079).

**Table 1.** Caption is not counted.

| Cell | not counted |
| --- | --- |

<!-- figure: results/figures/x.png (script) -->

**Figure 1.** Caption is not counted.

## CONCLUSION

Two words.
<!-- body:end -->
"""


def test_words_count_prose_only():
    # "Four words are here." 4 + "Value X (0.030 – 0.079)." 4 (dấu gạch không phải từ) + "Two words." 2
    assert bj.words(bj.section(DOC, "body")) == 10
    assert bj.words(bj.section(DOC, "abstract")) == 4


def test_measure_counts_floats_and_sections():
    lim = {"body_words_max": 9, "abstract_words_max": 250, "tables_max": 4, "figures_max": 6}
    m = {n: (x, y) for n, x, y in bj.measure(DOC, lim)}
    assert m["body words"] == (10, 9)
    assert m["tables"][0] == 1 and m["figures"][0] == 1
    assert bj.by_section(DOC) == [("BACKGROUND AND SIGNIFICANCE", 8), ("CONCLUSION", 2)]


def test_missing_marker_is_an_error():
    with pytest.raises(SystemExit):
        bj.section("không có dấu mốc", "body")


def test_draft_within_limits():
    """Bản thảo thật (chưa thay placeholder: mỗi ô tính một từ) nằm trong giới hạn của tạp chí."""
    text = (ROOT / "manuscript" / "jamia" / "main.md").read_text(encoding="utf-8")
    lim = yaml.safe_load(bj.LIMITS.read_text(encoding="utf-8"))
    assert [n for n, x, m in bj.measure(text, lim) if x > m] == []
