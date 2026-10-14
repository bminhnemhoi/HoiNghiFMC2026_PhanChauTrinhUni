"""D52 (b) strictness fix (scripts/workflows/fix_cmp_strictness.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "workflows"))
import fix_cmp_strictness as fc  # noqa: E402


def test_fix_only_strictness_of_single_values():
    it = {"lo": 126, "hi": 126, "unit": "mg/dL", "cmp": ">=", "text": "≥ 126 mg/dL"}
    new = fc.fix_item(it, "Glucose huyết tương lúc đói > 126 mg/dL")
    assert new["cmp"] == ">" and new["text"] == "> 126 mg/dL"
    assert fc.fix_item(new, "Glucose huyết tương lúc đói > 126 mg/dL") is None          # re-run is a no-op
    assert fc.fix_item(dict(it, cmp="<="), "> 126") is None                             # other direction: untouched
    assert fc.fix_item({"lo": 2.5, "hi": 2.5, "cmp": "<", "text": "< 2,5"}, "≤ 2,5 lần") == \
        {"lo": 2.5, "hi": 2.5, "cmp": "<=", "text": "≤ 2,5"}
    assert fc.fix_item({"lo": 1, "hi": 2, "cmp": ">="}, "> 1") is None                  # ranges: untouched
