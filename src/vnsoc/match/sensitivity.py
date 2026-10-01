"""Sensitivity of counterpart matching on the pilot atoms' recorded foreign values (prereg §3.1 item 3).

Pilot atoms (data/interim/pilot_atoms.jsonl) carry foreign values recorded and audited during the pilot. Each pilot
atom re-found in the main extraction (review/extraction_audit/pilot_refind.json, `matches`) is compared with its main
counterpart: a pilot foreign value item counts as recovered when the main atom offers an item of the SAME system with
gap 0 (vnsoc.grade._gap, the conflict-status definition). Items are first split by what the stages can reach:
  other_kind   the main atom has another value kind than the pilot atom (the same recommendation represented
               differently by the main extraction): no record of the pilot's kind can be its counterpart
  reachable    a record of the atom's disease group passing the hard filters (vnsoc.match.candidates.compatible)
               carries the value — anything else is a store gap
and two stages are measured, overall and over reachable items:
  candidates  records proposed by code for the main atom (data/interim/match_candidates.jsonl)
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


def measure(pilots: list[dict], mains: dict, matches: dict, offered_by_atom: dict,
            reachable_by_atom: dict | None = None) -> dict:
    """Recovery of the pilot's foreign items; with `reachable_by_atom` (all compatible store values of each main
    atom) items are split into other_kind / store gap / reachable, and recall is also given over reachable items.
    An item counts as recovered only if reachable (a recovered item is always reachable)."""
    tot = hit = atoms = atoms_any = other_kind = reach = 0
    rows = []
    for p in pilots:
        mid = matches.get(p["atom_id"])
        if not mid or mid not in mains or not p.get("foreign"):
            continue
        h, n = recovered(p, offered_by_atom.get(mid, []), mains[mid])
        row = {"pilot": p["atom_id"], "main": mid, "recovered": h, "items": n}
        if p.get("value_kind") != mains[mid].get("value_kind"):
            row["other_kind"] = f"{p.get('value_kind')} -> {mains[mid].get('value_kind')}"
            other_kind += n
        elif reachable_by_atom is not None:
            row["reachable"] = recovered(p, reachable_by_atom.get(mid, []), mains[mid])[0]
            reach += row["reachable"]
        atoms += 1
        atoms_any += h > 0
        hit, tot = hit + h, tot + n
        rows.append(row)
    out = {"pilot_atoms_with_foreign": atoms, "atoms_with_any_recovered": atoms_any, "items": tot,
           "items_recovered": hit, "item_recall": (hit / tot) if tot else None, "items_other_kind": other_kind}
    if reachable_by_atom is not None:
        out.update({"items_store_gap": tot - other_kind - reach, "items_reachable": reach,
                    "recall_reachable": (hit / reach) if reach else None})
    return out | {"rows": rows}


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
    from vnsoc.match.candidates import compatible, disease_keywords, group_of, groups_for

    groups, matches = group_of(root), ref.get("matches", {})
    pools: dict[str, list[dict]] = {}
    for f in sorted((root / "data" / "interim" / "foreign_parts").glob("*.jsonl")):   # pilot__<group>: pilot import
        pools.setdefault(f.stem.split("__", 1)[1] if f.stem.startswith("pilot__") else f.stem, []).extend(_jsonl(f))
    kw = disease_keywords(root)
    reach = {mid: [(r["system"], it) for g in groups_for(mains[mid], groups, kw) for r in pools.get(g, [])
                   if compatible(mains[mid], r) for it in r["values"]] for mid in set(matches.values()) & set(mains)}
    out = {"candidates": measure(pilots, mains, matches, cand, reach)}
    if att:
        out["attached"] = measure(pilots, mains, matches, att, reach)
    d = root / "review" / "matching"
    d.mkdir(parents=True, exist_ok=True)
    (d / "pilot_sensitivity.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in out.items():
        r = v["recall_reachable"]
        print(f"{k}: {v['items_recovered']}/{v['items']} giá trị nước ngoài của thí điểm tìm lại; trong số với tới được"
              f" (cùng kiểu, có trong kho, qua bộ lọc): {v['items_recovered']}/{v['items_reachable']}"
              f" ({'—' if r is None else f'{r:.1%}'}); khác kiểu: {v['items_other_kind']}; kho thiếu: {v['items_store_gap']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
