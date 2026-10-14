"""Decoys for schedule / drugs / cat conflict atoms (proposal §4.2; prereg §6.4): a real-looking alternative proposed by
an agent — never by the rule of the numeric kinds, never chosen after seeing model outputs (none exist before the
freeze) — and kept only if `vnsoc.match.decoys.check_decoy` accepts it on the attached atom.

Proposals live in data/interim/decoy_proposals/<batch>.jsonl (one file per agent batch, so parallel agents never
write the same file), one row per atom: {atom_id, decoy: [ValueItem], rationale, proposed_by, date}. `apply` sets them at attach time (after the numeric rule, before finalize); a proposal that fails
check_decoy is not used (the atom keeps decoy [] and is excluded from H1/H2 like a num atom without a valid decoy).

An atom for which the agent found no candidate meeting the four conditions of the decoy prompt gets a "no decoy"
row {atom_id, decoy: [], no_decoy: true, rationale, proposed_by, date} in data/interim/decoy_proposals/<batch>_none.jsonl
(written by the `none` command from the agent's report review/decoys/<batch>.md): `apply` leaves it decoy-less with the
reason in extraction.decoy_rule, and `batches` no longer lists it (prereg §4.2: decoy-less conflict atoms are excluded
from H1/H2 and counted in the freeze addendum).

  $PY -m vnsoc.match.decoy_proposals batches --size 15   # non-numeric conflict atoms without a decoy -> logs/wf/decoys/
  $PY -m vnsoc.match.decoy_proposals check A-… '{"key_drugs": ["efavirenz"], "text": "TDF + 3TC + EFV"}'
  $PY -m vnsoc.match.decoy_proposals none decoy__01 A-… --reason "…"   # no candidate met the four conditions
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
    ex = dict(atom.get("extraction") or {})
    if p.get("no_decoy"):
        ex["decoy_rule"] = "none — không có mồi hợp lệ: " + (p.get("rationale") or "")[:600]
        return dict(atom, decoy=[], decoy_rule=None, extraction=ex)
    a = dict(atom, decoy=list(p["decoy"]))
    probs = check_decoy(a)
    if probs:
        ex["decoy_rule"] = "agent_proposed bị loại: " + "; ".join(probs)[:300]
        return dict(atom, decoy=[], decoy_rule=None, extraction=ex)
    ex["decoy_rule"] = "agent_proposed: " + (p.get("rationale") or "")[:600]
    return dict(a, decoy_rule="agent_proposed", extraction=ex)


def needing(atoms: list[dict]) -> list[dict]:
    return sorted((a for a in atoms if a.get("conflict_status") == "conflict" and a.get("value_kind") in KINDS
                   and not a.get("decoy")), key=lambda a: a["atom_id"])


def mark_none(batch: str, atom_ids: list[str], reason: str, atoms: list[dict], root=None,
              by: str = "người điều phối (AI), theo báo cáo agent", date: str | None = None) -> list[str]:
    """Write "no decoy" rows for atoms of a decoy batch the agent left without a proposal. Returns the problems
    (nothing is written if any): the atom must be in the batch input, still need a decoy and have no proposal."""
    import datetime as dt

    root_p = paths(root).root
    inp = root_p / "logs" / "wf" / "decoys" / f"{batch}.jsonl"
    probs: list[str] = []
    if not reason.strip():
        probs.append("thiếu lý do")
    if not inp.exists():
        return probs + [f"không có lô {inp.name}"]
    in_batch = {json.loads(x)["atom_id"] for x in inp.read_text(encoding="utf-8").splitlines() if x.strip()}
    need = {a["atom_id"] for a in needing(atoms)}
    props = load(root)
    for aid in atom_ids:
        if aid not in in_batch:
            probs.append(f"{aid}: không thuộc lô {batch}")
        elif aid not in need:
            probs.append(f"{aid}: không còn là mẩu xung đột {KINDS} thiếu mồi")
        elif aid in props and not props[aid].get("no_decoy"):
            probs.append(f"{aid}: đã có đề xuất mồi")
    if probs:
        return probs
    out = proposals_dir(root) / f"{batch}_none.jsonl"
    rows = {}
    if out.exists():
        rows = {r["atom_id"]: r for r in (json.loads(x) for x in out.read_text(encoding="utf-8").splitlines() if x.strip())}
    for aid in atom_ids:
        rows[aid] = {"atom_id": aid, "decoy": [], "no_decoy": True, "rationale": reason.strip()[:600],
                     "proposed_by": by, "date": date or dt.date.today().isoformat()}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(rows[k], ensure_ascii=False) + "\n" for k in sorted(rows)), encoding="utf-8")
    return []


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m vnsoc.match.decoy_proposals")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("batches")
    b.add_argument("--size", type=int, default=15)
    c = sub.add_parser("check")
    c.add_argument("atom_id")
    c.add_argument("decoy", help="one ValueItem as JSON, or a JSON list of items")
    n = sub.add_parser("none", help="mark atoms of a batch as having no valid decoy (reason from the agent's report)")
    n.add_argument("batch")
    n.add_argument("atom_ids", nargs="+")
    n.add_argument("--reason", required=True)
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
    if a.cmd == "none":
        probs = mark_none(a.batch, a.atom_ids, a.reason, atoms)
        print("\n".join(probs) if probs else f"đã ghi {len(a.atom_ids)} mẩu 'không có mồi' -> {a.batch}_none.jsonl")
        return 1 if probs else 0
    props = load()
    need = needing(atoms)
    if a.cmd == "status":
        done = [x for x in need if x["atom_id"] in props]
        none = sum(1 for x in done if props[x["atom_id"]].get("no_decoy"))
        print(f"{len(need)} mẩu xung đột {KINDS} chưa có mồi; có đề xuất {len(done) - none}; 'không có mồi' {none}; "
              f"còn {len(need) - len(done)}")
        return 0
    from vnsoc.review_ui import card_data

    out = P.root / "logs" / "wf" / "decoys"
    out.mkdir(parents=True, exist_ok=True)
    todo = [x for x in need if x["atom_id"] not in props]
    start = next_batch_no(out, proposals_dir())
    for i in range(0, len(todo), a.size):
        rows = [dict(card_data(x), cat_options=sorted((x.get("cat_options") or {}).keys()), moh_neighbour=x.get("moh_neighbour"))
                for x in todo[i:i + a.size]]
        (out / f"decoy__{start + i // a.size:02d}.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    n = -(-len(todo) // a.size) if todo else 0
    print(f"{len(todo)} mẩu cần mồi -> {out} ({n} lô" + (f": decoy__{start:02d}–decoy__{start + n - 1:02d})" if n else ")"))
    return 0


def next_batch_no(*dirs: Path) -> int:
    """First batch number after every decoy__NN batch input or proposal file already on disk, so a new round never
    overwrites an earlier batch (an agent appends to data/interim/decoy_proposals/<batch>.jsonl)."""
    import re

    nos = [int(m.group(1)) for d in dirs if d.exists() for f in d.glob("decoy__*.jsonl")
           if (m := re.match(r"decoy__(\d+)", f.name))]
    return max(nos, default=0) + 1


if __name__ == "__main__":
    sys.exit(main())
