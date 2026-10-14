"""T3.3 close-out: the matched atom set and its conflict summary.

  $PY -m vnsoc.match.summary      # data/interim/atoms_matched_parts.jsonl -> data/interim/atoms_matched.jsonl
                                  #   + results/tables/conflict_summary.csv (+ DR2 line on stdout)

atoms_matched.jsonl is the attach output re-finalized (tolerance and conflict_status recomputed with vnsoc.grade, never
hand-set) with the derived fields the analysis reads: conflict_family (the mechanical family_id, prereg §1.1), k_foreign,
us_unique, and `confirmatory_eligible` (False for extraction.restates and extraction.internal_conflict atoms, D38 and
protocol §5.8). The summary counts atoms by guideline, disease group and slot type, and conflict families; DR2 asks for
≥ 400 conflict atoms and ≥ 25 families before the corpus freeze.
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict

from vnsoc.paths import paths

DR2_ATOMS, DR2_FAMILIES = 400, 25


def eligible(a: dict) -> bool:
    ex = a.get("extraction") or {}
    return not ex.get("restates") and not ex.get("internal_conflict")


def valid_from_bounds(root=None) -> dict[str, dict]:
    """configs/valid_from_bounds.yaml: {guideline: {valid_from, basis}} for documents whose official PDF carries no
    signing date (an evidenced upper bound, D50)."""
    import yaml

    f = paths(root).root / "configs" / "valid_from_bounds.yaml"
    return (yaml.safe_load(f.read_text(encoding="utf-8")) or {}) if f.exists() else {}


def finalize_all(atoms: list[dict], bounds: dict[str, dict] | None = None) -> list[dict]:
    from vnsoc.match.atom_flags import family_id, k_foreign, us_unique
    from vnsoc.match.decoys import finalize

    out = []
    for a in atoms:
        bd = (bounds or {}).get(a.get("guideline"))
        if bd and not a.get("valid_from"):              # never overrides a date read from the document
            a = dict(a, valid_from=bd["valid_from"],
                     extraction=dict(a.get("extraction") or {}, valid_from_basis=" ".join(bd["basis"].split())))
        b = finalize(a)
        conflict = b["conflict_status"] == "conflict"
        b["conflict_family"] = family_id(b) if conflict else None
        b["k_foreign"] = k_foreign(b) if conflict else 0
        b["us_unique"] = bool(us_unique(b)) if conflict else False
        b["confirmatory_eligible"] = eligible(b)
        out.append(b)
    return out


def summary_rows(atoms: list[dict], groups: dict[str, str]) -> list[dict]:
    by: dict[tuple, Counter] = defaultdict(Counter)
    fams: dict[tuple, set] = defaultdict(set)
    for a in atoms:
        for key in (("guideline", a["guideline"]), ("group", groups.get(a["guideline"], "?")),
                    ("slot_type", a.get("slot_type") or "?"), ("all", "all")):
            by[key][a["conflict_status"]] += 1
            if a["conflict_status"] == "conflict" and eligible(a):
                by[key]["conflict_eligible"] += 1
                if a.get("conflict_family"):
                    fams[key].add(a["conflict_family"])
    rows = []
    for (dim, val), c in sorted(by.items()):
        rows.append({"dimension": dim, "value": val, "atoms": sum(v for k, v in c.items() if k != "conflict_eligible"),
                     "conflict": c["conflict"], "conflict_eligible": c["conflict_eligible"],
                     "concordant": c["concordant"], "indistinguishable": c["indistinguishable"],
                     "no_counterpart": c["no_counterpart"], "families": len(fams[(dim, val)])})
    return rows


def main(argv=None) -> int:
    from vnsoc.match.candidates import group_of

    P = paths()
    src = P.root / "data" / "interim" / "atoms_matched_parts.jsonl"
    atoms = finalize_all([json.loads(x) for x in src.read_text(encoding="utf-8").splitlines() if x.strip()],
                         valid_from_bounds(P.root))
    out = P.root / "data" / "interim" / "atoms_matched.jsonl"
    out.write_text("".join(json.dumps(a, ensure_ascii=False) + "\n" for a in atoms), encoding="utf-8")
    rows = summary_rows(atoms, group_of())
    tab = P.root / "results" / "tables" / "conflict_summary.csv"
    tab.parent.mkdir(parents=True, exist_ok=True)
    with tab.open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    allr = next(r for r in rows if r["dimension"] == "all")
    ok = allr["conflict_eligible"] >= DR2_ATOMS and allr["families"] >= DR2_FAMILIES
    print(f"{len(atoms)} mẩu -> {out.name}; xung đột {allr['conflict']} (đủ điều kiện xác nhận {allr['conflict_eligible']}), "
          f"{allr['families']} nhóm; DR2 (≥ {DR2_ATOMS} mẩu, ≥ {DR2_FAMILIES} nhóm): {'ĐẠT' if ok else 'CHƯA ĐẠT'} -> {tab}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
