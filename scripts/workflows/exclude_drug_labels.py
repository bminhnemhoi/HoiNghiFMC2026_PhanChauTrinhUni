"""D43: move records whose source is a drug label (FDA prescribing information/package insert, DailyMed, EMA SmPC/EPAR
product information) out of the foreign store into data/interim/foreign_excluded/<group>_drug_labels.jsonl — kept for
transparency, never matched (a label is not a value of a named foreign guideline system; DECISIONS D41(1), D43).
Pair decisions that point to a moved record stop attaching (attach requires the record in the store).

Run only for groups that no agent is writing at the moment:
  $PY scripts/workflows/exclude_drug_labels.py diabetes_obesity acute_infect_tox
  $PY scripts/workflows/exclude_drug_labels.py --dry-run diabetes_obesity
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))


def split_labels(lines: list[str]) -> tuple[list[str], list[str]]:
    """(kept lines, label lines) — lines are kept verbatim."""
    from vnsoc.match.foreign_store import drug_label_source

    keep, moved = [], []
    for line in lines:
        (moved if drug_label_source(json.loads(line)) else keep).append(line)
    return keep, moved


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("groups", nargs="+")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    parts, out = ROOT / "data" / "interim" / "foreign_parts", ROOT / "data" / "interim" / "foreign_excluded"
    for g in args.groups:
        f = parts / f"{g}.jsonl"
        lines = [x for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
        keep, moved = split_labels(lines)
        print(f"{g}: {len(lines)} -> {len(keep)} (nhãn thuốc: {len(moved)})")
        if args.dry_run or not moved:
            continue
        dst = out / f"{g}_drug_labels.jsonl"
        prev = [x for x in dst.read_text(encoding="utf-8").splitlines() if x.strip()] if dst.exists() else []
        seen = {json.loads(x)["record_id"] for x in prev}
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text("".join(x + "\n" for x in prev + [m for m in moved if json.loads(m)["record_id"] not in seen]),
                       encoding="utf-8")
        f.write_text("".join(x + "\n" for x in keep), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
