"""Pairs a matching agent judged to answer the same clinical question but that code cannot compare (value kind, unit or
drug set incompatible with the atom), so they never count as counterparts — a coverage limit to report and, before
the atom freeze, a list of candidate re-typings. Two sources:

- decisions written as `no` because `vnsoc.match.review check` refused match/partial (note says so);
- pairs left as match/partial that `attach` rejected (data/interim/atoms_matched_rejects.jsonl).

  $PY scripts/workflows/incompatible_pairs.py     # -> review/matching/code_incompatible_pairs.csv + counts
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

NOTE = re.compile(r"kiểu/đơn vị|không so được bằng mã|compatible|không tương thích", re.I)


def _jsonl(f: Path) -> list[dict]:
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()] if f.exists() else []


def item_kind(items: list[dict] | None) -> str:
    """Value kind of a foreign record, read from its items (records carry no value_kind field)."""
    keys = {k for i in items or [] for k in i}
    for k, kind in (("sys", "bp"), ("seq", "schedule"), ("key_drugs", "drugs"), ("label", "cat"), ("lo", "num")):
        if k in keys:
            return kind
    return ""


def collect(root: Path = ROOT) -> list[dict]:
    from vnsoc.extract.atoms_merge import load_parts
    from vnsoc.match.candidates import checked_records

    atoms = {a["atom_id"]: a for a in load_parts(root / "data" / "interim" / "atoms_parts")}
    recs = {r["record_id"]: r for rs in checked_records().values() for r in rs}
    rows = []
    for f in sorted((root / "data" / "interim" / "match_parts").glob("*.jsonl")):
        for r in _jsonl(f):
            if r.get("decision") == "no" and NOTE.search(r.get("note") or ""):
                rows.append(dict(r, source="agent_no", batch=f.stem))
    for r in _jsonl(root / "data" / "interim" / "atoms_matched_rejects.jsonl"):
        if r.get("record_id") and "tương thích" in (r.get("problem") or ""):
            rows.append(dict(r, source="attach_reject", batch=r.get("batch") or ""))
    out = []
    for r in rows:
        a, f = atoms.get(r["atom_id"]) or {}, recs.get(r["record_id"]) or {}
        units = lambda items: ",".join(sorted({str(i.get("unit")) for i in items or [] if i.get("unit")}))  # noqa: E731
        out.append({"source": r["source"], "batch": r["batch"], "atom_id": r["atom_id"], "record_id": r["record_id"],
                    "decision": r.get("decision"), "atom_slot": a.get("slot_type"), "atom_kind": a.get("value_kind"),
                    "atom_unit": units(a.get("vn")), "record_kind": item_kind(f.get("values")),
                    "record_unit": units(f.get("values")), "note": (r.get("note") or r.get("problem") or "")[:160]})
    return out


def main() -> int:
    rows = collect()
    dest = ROOT / "review" / "matching" / "code_incompatible_pairs.csv"
    dest.parent.mkdir(parents=True, exist_ok=True)
    cols = ["source", "batch", "atom_id", "record_id", "decision", "atom_slot", "atom_kind", "atom_unit", "record_kind",
            "record_unit", "note"]
    with dest.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} cặp ({dict(Counter(r['source'] for r in rows))}); "
          f"{len({r['atom_id'] for r in rows})} mẩu -> {dest.relative_to(ROOT)}")
    print("kiểu mẩu → kiểu bản ghi:", dict(Counter(f"{r['atom_kind']}→{r['record_kind']}" for r in rows).most_common(8)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
