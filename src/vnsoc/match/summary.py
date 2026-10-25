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


def apply_audit(atoms: list[dict], removals: set[str], cpass: dict[str, dict],
                ratings: list[dict] | None = None) -> tuple[list[dict], list[dict]]:
    """(kept atoms, removed atoms) after the AI context check (scripts/workflows/audit_actions.py apply, D51): removed
    atoms leave the set; atoms that passed get context_checked = 'pass' and, when their current decoy is the decoy that
    was rated, decoy_plausible (true/false) — a decoy changed since (e.g. the rule after a vetoed pair) needs a new
    rating and stays None."""
    by: dict[str, list[tuple]] = {}
    for aid, c in cpass.items():
        if c.get("decoy_plausible") in ("true", "false"):
            by.setdefault(aid, []).append((c.get("rated_decoy"), c["decoy_plausible"] == "true", c.get("decoy_reason")))
    for r in ratings or []:                    # later ratings (regenerated decoys, review/adjudication/decoy_ratings.jsonl)
        if r.get("plausible") in ("true", "false"):
            by.setdefault(r["atom_id"], []).append((r.get("decoy"), r["plausible"] == "true", r.get("reason")))
    kept, gone = [], []
    for a in atoms:
        if a["atom_id"] in removals:
            gone.append(a)
            continue
        if a["atom_id"] in cpass:
            a = dict(a, context_checked="pass")
            if a.get("decoy"):
                hit = [x for x in by.get(a["atom_id"], []) if x[0] == a["decoy"]]
                a.update(decoy_plausible=hit[-1][1] if hit else None, decoy_plausible_reason=hit[-1][2] if hit else None)
        kept.append(a)
    return kept, gone


def mark_pilot(atoms: list[dict], matches: dict[str, str], pilots: list[dict]) -> list[dict]:
    """Prereg §1.3 measure 3 and B.1: the main atom that re-finds a pilot atom (review/extraction_audit/pilot_refind.json,
    `matches`) gets pilot = True, the pilot ids (extraction.pilot_ids) and the smallest seed_row of those pilot atoms."""
    seed = {p["atom_id"]: p.get("seed_row") for p in pilots}
    by: dict[str, list[str]] = {}
    for pid, mid in matches.items():
        by.setdefault(mid, []).append(pid)
    out = []
    for a in atoms:
        pids = sorted(by.get(a["atom_id"], []))
        if pids:
            rows = sorted(s for s in (seed.get(p) for p in pids) if s)
            a = dict(a, pilot=True, seed_row=rows[0] if rows else a.get("seed_row"),
                     extraction=dict(a.get("extraction") or {}, pilot_ids=pids, seed_rows=rows))
        out.append(a)
    return out


def finalize_all(atoms: list[dict], bounds: dict[str, dict] | None = None, verify=None) -> list[dict]:
    """Finalize every atom (tolerance and status by vnsoc.grade) and add the derived fields. `bounds`: valid_from upper
    bounds (D50). `verify` (verify_span.verify_atom-like) sets span_verified by code for atoms whose parts did not
    record it (the merge verified them; 3,488 atoms of 9 documents lacked the flag on 25/10)."""
    from vnsoc.match.atom_flags import family_id, k_foreign, roundness_ok, us_unique
    from vnsoc.match.decoys import finalize

    out = []
    for a in atoms:
        if verify is not None and a.get("span_verified") is not True:
            ok = bool(verify(a).get("ok"))
            a = dict(a, span_verified=ok, extraction=dict(a.get("extraction") or {}, span_verified_by="summary"))
        bd = (bounds or {}).get(a.get("guideline"))
        if bd and not a.get("valid_from"):              # never overrides a date read from the document
            a = dict(a, valid_from=bd["valid_from"],
                     extraction=dict(a.get("extraction") or {}, valid_from_basis=" ".join(bd["basis"].split())))
        b = finalize(a)
        conflict = b["conflict_status"] == "conflict"
        b["conflict_family"] = family_id(b) if conflict else None
        b["k_foreign"] = k_foreign(b) if conflict else 0
        b["roundness_ok"] = roundness_ok(b)           # code-derived; regenerated decoys bypass the rule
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
    from vnsoc.extract.verify_span import drug_tables, verify_atom

    syn, combos = drug_tables(P.root)
    atoms = finalize_all([json.loads(x) for x in src.read_text(encoding="utf-8").splitlines() if x.strip()],
                         valid_from_bounds(P.root), verify=lambda a: verify_atom(a, P.root, syn, combos))
    adj = P.root / "review" / "adjudication"
    def _rows(f):
        return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()] if f.exists() else []

    atoms, gone = apply_audit(atoms, {r["atom_id"] for r in _rows(adj / "atom_removals.jsonl")},
                              {r["atom_id"]: r for r in _rows(adj / "context_pass.jsonl")},
                              _rows(adj / "decoy_ratings.jsonl"))
    refind = P.root / "review" / "extraction_audit" / "pilot_refind.json"
    if refind.exists():
        atoms = mark_pilot(atoms, json.loads(refind.read_text(encoding="utf-8"))["matches"],
                           _rows(P.root / "data" / "interim" / "pilot_atoms.jsonl"))
    (P.root / "data" / "interim" / "atoms_removed.jsonl").write_text(
        "".join(json.dumps(a, ensure_ascii=False) + "\n" for a in gone), encoding="utf-8")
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
    print(f"gỡ {len(gone)} mẩu (kiểm ngữ cảnh) -> atoms_removed.jsonl")
    print(f"{len(atoms)} mẩu -> {out.name}; xung đột {allr['conflict']} (đủ điều kiện xác nhận {allr['conflict_eligible']}), "
          f"{allr['families']} nhóm; DR2 (≥ {DR2_ATOMS} mẩu, ≥ {DR2_FAMILIES} nhóm): {'ĐẠT' if ok else 'CHƯA ĐẠT'} -> {tab}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
