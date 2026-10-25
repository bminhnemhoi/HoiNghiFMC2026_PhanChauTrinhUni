"""Regeneration of decoys rated implausible by the AI audit (prereg §3.1 'Decoy plausibility' and §6.4): round to the
source granularity, else borrow the foreign value of another atom of the same kind (`atom_flags.regenerate_decoy`),
then rate again, blind to outputs. A decoy rated implausible a second time is not regenerated again: the atom is
decoy-less (excluded from H1/H2 and counted, like any decoy-less conflict atom) (D53).

  data/interim/decoy_regenerated.jsonl   {atom_id, from_decoy, decoy, rule, round}  (decoy [] = regeneration failed)

`apply` runs at attach time after the numeric rule and the agent proposals: a row is used only while the atom's
current decoy is still `from_decoy` (otherwise the rated decoy no longer exists, e.g. after a vetoed pair changed the
mirror) and only if check_decoy accepts the new decoy.

  $PY -m vnsoc.match.decoy_regen run      # atoms_matched.jsonl: decoy_plausible == False -> new rows (round = n + 1)
  $PY -m vnsoc.match.decoy_regen status
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from vnsoc.paths import paths


def regen_file(root=None) -> Path:
    return paths(root).root / "data" / "interim" / "decoy_regenerated.jsonl"


def load(root=None) -> dict[str, list[dict]]:
    """{atom_id: [rows in file order]} — the rounds of an atom are applied in order (round 2 starts from the decoy
    round 1 produced)."""
    f = regen_file(root)
    out: dict[str, list[dict]] = {}
    for x in f.read_text(encoding="utf-8").splitlines() if f.exists() else []:
        if x.strip():
            r = json.loads(x)
            out.setdefault(r["atom_id"], []).append(r)
    return out


def _rows(regen: dict, aid) -> list[dict]:
    v = regen.get(aid)
    return [] if not v else [v] if isinstance(v, dict) else list(v)


def apply(atom: dict, regen: dict[str, list[dict]]) -> dict:
    """Apply the atom's regeneration rounds in order; each round is used only if it starts from the current decoy."""
    for r in _rows(regen, atom.get("atom_id")):
        atom = _apply_one(atom, r)
    return atom


def _apply_one(atom: dict, r: dict) -> dict:
    from vnsoc.match.decoys import check_decoy

    if (atom.get("decoy") or []) != r.get("from_decoy"):
        return atom
    ex = dict(atom.get("extraction") or {})
    if not r.get("decoy"):
        ex["decoy_rule"] = f"none — mồi bị chấm không hợp lý, tạo lại không được: {r.get('rule')}"[:300]
        return dict(atom, decoy=[], decoy_rule=None, extraction=ex)
    cand = dict(atom, decoy=list(r["decoy"]))
    if check_decoy(cand):
        ex["decoy_rule"] = f"none — mồi tạo lại bị check_decoy loại ({r.get('rule')})"[:300]
        return dict(atom, decoy=[], decoy_rule=None, extraction=ex)
    ex["decoy_regenerated"] = {"round": r.get("round", 1), "rule": r.get("rule"), "from": r.get("from_decoy")}
    return dict(cand, decoy_rule=r.get("rule"), extraction=ex, decoy_plausible=None, decoy_plausible_reason=None)


def run(atoms: list[dict], regen: dict[str, dict]) -> list[dict]:
    """New rows for conflict atoms whose current decoy is rated implausible. An atom whose regenerated decoy is rated
    implausible again (its decoy is the one of its last regeneration row) gets a 'no decoy' row instead (D53)."""
    from vnsoc.match.atom_flags import regenerate_decoy

    pool = [a for a in atoms if a.get("foreign")]
    rows = []
    for a in sorted(atoms, key=lambda x: x["atom_id"]):
        if a.get("conflict_status") != "conflict" or not a.get("decoy") or a.get("decoy_plausible") is not False:
            continue
        prev = (_rows(regen, a["atom_id"]) or [None])[-1]
        rnd = (prev or {}).get("round", 0) + 1
        if prev and prev.get("decoy") == a["decoy"]:
            rows.append({"atom_id": a["atom_id"], "from_decoy": a["decoy"], "decoy": [], "round": rnd,
                         "rule": "mồi tạo lại vẫn bị chấm không hợp lý — không tạo lại lần nữa"})
            continue
        item, rule = regenerate_decoy(a, pool)
        rows.append({"atom_id": a["atom_id"], "from_decoy": a["decoy"], "decoy": [item] if item else [],
                     "rule": rule, "round": rnd})
    return rows


def main(argv=None) -> int:
    from collections import Counter

    args = list(sys.argv[1:] if argv is None else argv)
    P = paths()
    regen = load(P.root)
    if args[:1] == ["status"]:
        c = Counter("thất bại" if not r.get("decoy") else r["rule"].split(":")[0] for r in regen.values())
        print(f"{len(regen)} mẩu có mồi tạo lại: {dict(c)}")
        return 0
    if args[:1] == ["run"]:
        src = P.root / "data" / "interim" / "atoms_matched.jsonl"
        atoms = [json.loads(x) for x in src.read_text(encoding="utf-8").splitlines() if x.strip()]
        rows = run(atoms, regen)
        f = regen_file(P.root)
        with f.open("a", encoding="utf-8") as h:
            for r in rows:
                h.write(json.dumps(r, ensure_ascii=False) + "\n")
        c = Counter("thất bại" if not r["decoy"] else r["rule"].split(":")[0] for r in rows)
        print(f"{len(rows)} mẩu mồi không hợp lý -> {f.name}: {dict(c)}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
