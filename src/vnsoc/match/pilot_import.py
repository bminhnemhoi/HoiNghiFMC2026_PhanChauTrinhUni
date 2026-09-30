"""Import the pilot atoms' audited foreign values into the versioned foreign store (T2.6/T3.3).

The pilot recorded 152 foreign values with URL, locator, fetch date and page SHA-256 (independent check R1.1:
values found in the cached sources). Each value whose cached source passes the same evidence check as the store
(vnsoc.extract.pilot_merge.source_warnings) becomes a ForeignRecord in data/interim/foreign_parts/pilot__<group>.jsonl
(group = disease group of the pilot atom's guideline, configs/foreign_groups.yaml), unless the store already holds
the same system + source + values for that group. topic = the pilot atom's slot, intervention and population (≤ 200
characters, no source text). vnsoc.match.foreign_store then re-checks every record as usual.

  $PY -m vnsoc.match.pilot_import
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from vnsoc.paths import paths

MAX = 200


def _jsonl(f: Path) -> list[dict]:
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()] if f.exists() else []


def _key(system: str, source: str, values: list[dict]) -> tuple:
    return system, source.strip().lower(), json.dumps(sorted(json.dumps(v, sort_keys=True) for v in values))


def topic(atom: dict) -> str:
    pop = "; ".join(str(v) for v in (atom.get("population") or {}).values())
    t = f"{atom['slot_type']} — {atom.get('intervention', '')} — {pop}".strip(" —")
    return t[:MAX]


def records(pilots: list[dict], groups: dict[str, str], existing: dict[str, list[dict]], blocks: set) -> dict:
    """{group: [ForeignRecord dict]} for the pilot foreign values that pass the source-evidence check."""
    from vnsoc.extract.pilot_merge import source_warnings

    seen = {g: {_key(r["system"], r["source"], r["values"]) for r in rs} for g, rs in existing.items()}
    out: dict[str, list[dict]] = {}
    for a in pilots:
        g = groups.get(a.get("guideline"))
        if not g:
            continue
        for k, f in enumerate(a.get("foreign") or [], 1):
            if not all(f.get(x) for x in ("url", "locator", "fetched_at", "page_sha256")) or not f.get("values"):
                continue
            if source_warnings({"atom_id": a["atom_id"], "foreign": [f]}, blocks):
                continue
            key = _key(f["system"], f["source"], f["values"])
            if key in seen.setdefault(g, set()):
                continue
            seen[g].add(key)
            rec = {"record_id": f"F-pilot-{a['atom_id'].removeprefix('P-')}-{k}", "disease": (a.get("disease") or "")[:MAX],
                   "topic": topic(a), "system": f["system"], "source": f["source"][:MAX],
                   "version_date": f["version_date"], "url": f["url"], "locator": (f.get("locator") or "")[:MAX],
                   "fetched_at": f["fetched_at"], "page_sha256": f["page_sha256"],
                   "values": [{k2: v for k2, v in it.items() if k2 != "derived" or v} for it in f["values"]],
                   "population_match": "full", "note": f"từ mẩu thí điểm {a['atom_id']} (kiểm độc lập R1.1)"[:MAX]}
            if f.get("first_version_date"):
                rec["first_version_date"] = f["first_version_date"]
            out.setdefault(g, []).append(rec)
    return out


def main(argv=None) -> int:
    from vnsoc.match.candidates import group_of
    from vnsoc.match.sources import block_hashes

    P = paths()
    parts = P.root / "data" / "interim" / "foreign_parts"
    existing = {f.stem: _jsonl(f) for f in parts.glob("*.jsonl") if not f.stem.startswith("pilot__")}
    pilots = _jsonl(P.root / "data" / "interim" / "pilot_atoms.jsonl")
    out = records(pilots, group_of(), existing, block_hashes())
    for g, rs in out.items():
        (parts / f"pilot__{g}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rs),
                                                 encoding="utf-8")
    n = Counter({g: len(rs) for g, rs in out.items()})
    print(f"{sum(n.values())} bản ghi từ thí điểm -> {dict(n)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
