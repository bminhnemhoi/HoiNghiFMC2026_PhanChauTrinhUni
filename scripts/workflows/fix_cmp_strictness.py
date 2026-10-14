"""D52 (b): a single-value MoH item whose comparison sign differs in STRICTNESS from its own verbatim span ('> 126' in the
span, cmp '>=' in the item) gets the span's sign — in `cmp` and in the item text. The grader reads '≥ p' and '> p' as
the same value (grade._gap = 0), so no conflict status changes; the fix makes rendered values (MCQ options, value
display) match the guideline wording. The span, the value and atom_ids are not touched; a re-run is a no-op.

  $PY scripts/workflows/fix_cmp_strictness.py --dry-run
  $PY scripts/workflows/fix_cmp_strictness.py          # edits data/interim/atoms_parts/*.jsonl, logs every change
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SIGN = {">": ">", "<": "<", "≥": ">=", "≤": "<=", ">=": ">=", "<=": "<="}
SHOW = {">": ">", "<": "<", ">=": "≥", "<=": "≤"}


def span_sign(span: str, value: float) -> str | None:
    """The sign written right before `value` in the span ('> 126', '≥ 2,0'), normalised; None if absent."""
    for s in {f"{value:g}", f"{value:g}".replace(".", ",")}:
        m = re.search(r"(≥|≤|>=|<=|>|<)\s*" + re.escape(s) + r"(?![\d,.])", span or "")
        if m:
            return SIGN[m.group(1)]
    return None


def fix_item(item: dict, span: str) -> dict | None:
    """The corrected item, or None when nothing changes (only strictness, same direction, single value)."""
    c = item.get("cmp")
    if c not in (">", ">=", "<", "<=") or item.get("lo") is None or item.get("lo") != item.get("hi"):
        return None
    s = span_sign(span, float(item["lo"]))
    if s is None or s == c or s[0] != c[0]:
        return None
    text = item.get("text") or ""
    new_text = text.replace(SHOW[c], SHOW[s], 1) if SHOW[c] in text else text
    return dict(item, cmp=s, text=new_text)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    log, n = [], 0
    for f in sorted((ROOT / "data" / "interim" / "atoms_parts").glob("*.jsonl")):
        rows = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
        changed = False
        for r in rows:
            for i, it in enumerate(r.get("vn") or []):
                new = fix_item(it, r.get("span") or "")
                if new is not None:
                    log.append({"atom_id": r["atom_id"], "item": i, "from": {k: it.get(k) for k in ("cmp", "text")},
                                "to": {k: new.get(k) for k in ("cmp", "text")}, "file": f.name})
                    r["vn"][i] = new
                    changed, n = True, n + 1
        if changed and not a.dry_run:
            f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    out = ROOT / "review" / "atoms" / "cmp_strictness_fixes.jsonl"
    if not a.dry_run:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in log), encoding="utf-8")
    print(f"{'(thử) ' if a.dry_run else ''}{n} mục sửa dấu so sánh theo span"
          + ("" if a.dry_run else f" -> {out.relative_to(ROOT)}"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
