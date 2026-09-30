"""Sensitivity of counterpart matching on the pilot atoms' recorded foreign values (prereg §3.1 item 3).

Pilot atoms (data/interim/pilot_atoms.jsonl) carry foreign values recorded and audited during the pilot. Each pilot
atom re-found in the main extraction (review/extraction_audit/pilot_refind.json, `matches`) is compared with its main
counterpart: a pilot foreign value item counts as recovered when the main atom offers an item of the SAME system with
gap 0 (vnsoc.grade._gap, the conflict-status definition). Two stages are measured:
  candidates  records proposed by code for the main atom (data/interim/match_candidates.jsonl) — upper bound
  attached    foreign values attached after AI review and code checks (data/interim/atoms_matched_parts.jsonl)

  $PY -m vnsoc.match.sensitivity           # -> review/matching/pilot_sensitivity.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from vnsoc.paths import paths


def _jsonl(f: Path) -> list[dict]:
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()] if f.exists() else []


def recovered(pilot: dict, offered: list[tuple[str, dict]], main: dict) -> tuple[int, int]:
    """(pilot foreign items recovered, total) — offered = [(system, value item)] available for the main atom."""
    from vnsoc.grade import _gap

    atom = dict(main, value_kind=main["value_kind"])
    items = [(f["system"], it) for f in pilot.get("foreign") or [] for it in f["values"] if not it.get("derived")]
    if pilot.get("value_kind") != main.get("value_kind"):
        return 0, len(items)
    hit = 0
    for sys_, it in items:
        for s2, o in offered:
            try:
                if s2 == sys_ and _gap(it, o, atom) == 0:
                    hit += 1
                    break
            except Exception:  # noqa: BLE001 - unconvertible units: not the same value
                continue
    return hit, len(items)


def measure(pilots: list[dict], mains: dict, matches: dict, offered_by_atom: dict) -> dict:
    tot = hit = atoms = atoms_any = 0
    rows = []
    for p in pilots:
        mid = matches.get(p["atom_id"])
        if not mid or mid not in mains or not p.get("foreign"):
            continue
        h, n = recovered(p, offered_by_atom.get(mid, []), mains[mid])
        atoms += 1
        atoms_any += h > 0
        hit, tot = hit + h, tot + n
        rows.append({"pilot": p["atom_id"], "main": mid, "recovered": h, "items": n})
    return {"pilot_atoms_with_foreign": atoms, "atoms_with_any_recovered": atoms_any, "items": tot,
            "items_recovered": hit, "item_recall": (hit / tot) if tot else None, "rows": rows}


def main(argv=None) -> int:
    from vnsoc.extract.atoms_merge import load_parts

    P = paths()
    root = P.root
    pilots = _jsonl(root / "data" / "interim" / "pilot_atoms.jsonl")
    ref = json.loads((root / "review" / "extraction_audit" / "pilot_refind.json").read_text(encoding="utf-8"))
    mains = {a["atom_id"]: a for a in load_parts(root / "data" / "interim" / "atoms_parts")}
    records = {r["record_id"]: r for f in sorted((root / "data" / "interim" / "foreign_parts").glob("*.jsonl"))
               for r in _jsonl(f)}
    cand = {}
    for c in _jsonl(root / "data" / "interim" / "match_candidates.jsonl"):
        cand[c["atom_id"]] = [(records[x["record_id"]]["system"], it) for x in c["candidates"]
                              if x["record_id"] in records for it in records[x["record_id"]]["values"]]
    att = {a["atom_id"]: [(f["system"], it) for f in a.get("foreign") or [] for it in f["values"]]
           for a in _jsonl(root / "data" / "interim" / "atoms_matched_parts.jsonl")}
    out = {"candidates": measure(pilots, mains, ref.get("matches", {}), cand)}
    if att:
        out["attached"] = measure(pilots, mains, ref.get("matches", {}), att)
    d = root / "review" / "matching"
    d.mkdir(parents=True, exist_ok=True)
    (d / "pilot_sensitivity.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in out.items():
        r = v["item_recall"]
        print(f"{k}: {v['items_recovered']}/{v['items']} giá trị nước ngoài của thí điểm tìm lại"
              f" ({'—' if r is None else f'{r:.1%}'}); mẩu có ít nhất một: {v['atoms_with_any_recovered']}/{v['pilot_atoms_with_foreign']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
