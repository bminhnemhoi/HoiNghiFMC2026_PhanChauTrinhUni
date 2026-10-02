"""Decoys for schedule / drugs / cat conflict atoms (proposal §4.2; prereg §6.4): a real-looking alternative proposed by
an agent — never by the rule of the numeric kinds, never chosen after seeing model outputs (none exist before the
freeze) — and kept only if `vnsoc.match.decoys.check_decoy` accepts it on the attached atom.

Proposals live in data/interim/decoy_proposals/<batch>.jsonl (one file per agent batch, so parallel agents never
write the same file), one row per atom: {atom_id, decoy: [ValueItem], rationale, proposed_by, date}. `apply` sets them at attach time (after the numeric rule, before finalize); a proposal that fails
check_decoy is not used (the atom keeps decoy [] and is excluded from H1/H2 like a num atom without a valid decoy).

  $PY -m vnsoc.match.decoy_proposals batches --size 15   # non-numeric conflict atoms without a decoy -> logs/wf/decoys/
  $PY -m vnsoc.match.decoy_proposals check A-… '{"key_drugs": ["efavirenz"], "text": "TDF + 3TC + EFV"}'
  $PY -m vnsoc.match.decoy_proposals status
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from vnsoc.paths import paths

KINDS = ("schedule", "drugs", "cat")


def proposals_dir(root=None) -> Path:
    return paths(root).root / "data" / "interim" / "decoy_proposals"


def load(root=None) -> dict[str, dict]:
    """{atom_id: proposal}; a later file (sorted by name) overrides an earlier one for the same atom."""
    d = proposals_dir(root)
    out: dict[str, dict] = {}
    for f in sorted(d.glob("*.jsonl")) if d.exists() else []:
        for x in f.read_text(encoding="utf-8").splitlines():
            if x.strip():
                r = json.loads(x)
                out[r["atom_id"]] = r
    return out


def apply(atom: dict, props: dict[str, dict]) -> dict:
    """The atom with its proposed decoy when the kind takes proposals and check_decoy accepts it."""
    from vnsoc.match.decoys import check_decoy

    p = props.get(atom.get("atom_id"))
    if atom.get("value_kind") not in KINDS or not p:
        return atom
    a = dict(atom, decoy=list(p["decoy"]))
    probs = check_decoy(a)
    ex = dict(atom.get("extraction") or {})
    if probs:
        ex["decoy_rule"] = "agent_proposed bị loại: " + "; ".join(probs)[:300]
        return dict(atom, decoy=[], decoy_rule=None, extraction=ex)
    ex["decoy_rule"] = "agent_proposed: " + (p.get("rationale") or "")[:600]
    return dict(a, decoy_rule="agent_proposed", extraction=ex)


def needing(atoms: list[dict]) -> list[dict]:
    return sorted((a for a in atoms if a.get("conflict_status") == "conflict" and a.get("value_kind") in KINDS
                   and not a.get("decoy")), key=lambda a: a["atom_id"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m vnsoc.match.decoy_proposals")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("batches")
    b.add_argument("--size", type=int, default=15)
    c = sub.add_parser("check")
    c.add_argument("atom_id")
    c.add_argument("decoy", help="one ValueItem as JSON, or a JSON list of items")
    sub.add_parser("status")
    a = ap.parse_args(argv)
    P = paths()
    src = P.root / "data" / "interim" / "atoms_matched_parts.jsonl"
    atoms = [json.loads(x) for x in src.read_text(encoding="utf-8").splitlines() if x.strip()]
    if a.cmd == "check":
        from vnsoc.match.decoys import check_decoy

        atom = next((x for x in atoms if x["atom_id"] == a.atom_id), None)
        if atom is None:
            print(f"không có {a.atom_id} trong {src.name}")
            return 2
        d = json.loads(a.decoy)
        probs = check_decoy(dict(atom, decoy=d if isinstance(d, list) else [d]))
        print("OK — check_decoy == []" if not probs else "LOẠI: " + "; ".join(probs))
        return 1 if probs else 0
    props = load()
    need = needing(atoms)
    if a.cmd == "status":
        done = [x for x in need if x["atom_id"] in props]
        print(f"{len(need)} mẩu xung đột {KINDS} chưa có mồi; có đề xuất {len(done)}; còn {len(need) - len(done)}")
        return 0
    from vnsoc.review_ui import card_data

    out = P.root / "logs" / "wf" / "decoys"
    out.mkdir(parents=True, exist_ok=True)
    todo = [x for x in need if x["atom_id"] not in props]
    for i in range(0, len(todo), a.size):
        rows = [dict(card_data(x), cat_options=sorted((x.get("cat_options") or {}).keys()), moh_neighbour=x.get("moh_neighbour"))
                for x in todo[i:i + a.size]]
        (out / f"decoy__{i // a.size + 1:02d}.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"{len(todo)} mẩu cần mồi -> {out} ({-(-len(todo) // a.size) if todo else 0} lô)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
