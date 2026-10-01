"""Atoms changed by a repair that already carry review decisions (T3.3): run BEFORE committing a repaired atoms part.

Compares each part in the working tree with HEAD and lists the atoms whose question-defining fields changed
(population, value_kind, unit, vn, slot_type, intervention, condition, required_terms; or removed) and that have a
foreign-pair decision `match`/`partial` (data/interim/match_parts) or a superseded decision
(data/interim/superseded_parts). Population/question changes make such decisions stale: move the pair decisions with
`$PY -m vnsoc.match.review invalidate --atoms ... --reason ...` so the next batch round re-asks them.

  $PY scripts/workflows/changed_decided.py 1154_2024 678_2025
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KEYS = ("population", "value_kind", "unit", "vn", "slot_type", "intervention", "condition", "required_terms")


def _load(text: str) -> dict[str, dict]:
    rows = [json.loads(x) for x in text.splitlines() if x.strip()]
    return {r["atom_id"]: r for r in rows}


def _decisions(d: Path) -> dict[str, list[tuple]]:
    out: dict[str, list[tuple]] = {}
    for f in sorted(d.glob("*.jsonl")) if d.exists() else []:
        for x in f.read_text(encoding="utf-8").splitlines():
            if x.strip():
                r = json.loads(x)
                out.setdefault(r["atom_id"], []).append((f.stem, r.get("record_id") or r.get("old_doc"), r.get("decision")))
    return out


def changed(part: str, root: Path = ROOT) -> list[tuple[str, list[str]]]:
    rel = f"data/interim/atoms_parts/{part}.jsonl"
    head = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=root, capture_output=True, text=True, encoding="utf-8")
    old, new = _load(head.stdout), _load((root / rel).read_text(encoding="utf-8"))
    out = []
    for aid in sorted(set(old) | set(new)):
        a, b = old.get(aid), new.get(aid)
        ch = ["added" if a is None else "removed"] if a is None or b is None else [k for k in KEYS if a.get(k) != b.get(k)]
        if ch:
            out.append((aid, ch))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("parts", nargs="+", help="atoms part stems, e.g. 1154_2024 or 2147_2026__p032-062")
    args = ap.parse_args(argv)
    pairs = _decisions(ROOT / "data" / "interim" / "match_parts")
    sup = _decisions(ROOT / "data" / "interim" / "superseded_parts")
    stale = []
    for part in args.parts:
        for aid, ch in changed(part):
            dp = [d for d in pairs.get(aid, []) if d[2] in ("match", "partial")]
            if dp or sup.get(aid):
                stale.append(aid)
                print(f"{aid} {ch} | cặp match/partial: {dp[:4]} | bản cũ: {sup.get(aid, [])[:2]}")
    print(f"{len(stale)} mẩu đổi có quyết định cũ" + (f": {','.join(stale)}" if stale else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
