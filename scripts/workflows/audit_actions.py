"""Turn the AI context check of conflict atoms (review/adjudication/conflicts_final.csv) into checked data changes
(T3.10; review/adjudication_rubric.md step 4: drop the wrong foreign pair, fix or remove the atom; D51).

  collect   atoms whose final verdict is fail or unsure -> logs/wf/actions/actions__NN.jsonl dossiers (atom card,
            final row, the A / B / referee rows) for the action agent (prompt scripts/workflows/prompts/audit_actions.md)
  apply     review/adjudication/actions/*.jsonl -> checked by code, then written as
              review/adjudication/pair_vetoes.jsonl    pairs never attached again (vnsoc.match.review.load_vetoes)
              review/adjudication/atom_removals.jsonl  atoms removed from the set (vnsoc.match.summary)
              review/adjudication/context_pass.jsonl   conflict atoms that passed the context check, with the
                                                       decoy plausibility rating (vnsoc.match.summary sets the fields)

Action rows {atom_id, actions: [{type, record_id?, why}]}, type one of
  veto_pair      the record answers another question (foreign_population fail): never attach the pair
  equivalent     equivalent threshold (rubric 4b/4c): never attach the pair, counted apart
  remove_atom    an atom-level check failed (disease, population, intervention, conditions) and cannot be repaired by
                 a code-checked step before the freeze: the atom leaves the set (counted, reason kept)
An atom passes the context check when its final verdict is pass, or when it failed only foreign_population and every
failing record is vetoed. Everything else must be removed — nothing is passed by default.

  $PY scripts/workflows/audit_actions.py collect
  $PY scripts/workflows/audit_actions.py apply
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

TYPES = ("veto_pair", "equivalent", "remove_atom")
ATOM_CHECKS = ("disease", "population", "intervention", "conditions")


def _jsonl(f: Path) -> list[dict]:
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()] if f.exists() else []


def read_final(f: Path) -> dict[str, dict]:
    with f.open(encoding="utf-8", newline="") as h:
        return {r["atom_id"]: r for r in csv.DictReader(h)}


def validate(rows: list[dict], atoms: dict[str, dict], final: dict[str, dict]) -> tuple[list[dict], list[str]]:
    """Checked action rows and problems: known atom with a fail/unsure verdict, known type, record_id attached to the
    atom for pair actions, a reason for every action, and no remove + veto mix for the same atom."""
    ok, probs = [], []
    for r in rows:
        aid = r.get("atom_id")
        a, f = atoms.get(aid), final.get(aid)
        if a is None or f is None:
            probs.append(f"{aid}: không có mẩu hoặc không có trong conflicts_final")
            continue
        if f.get("verdict") == "pass":
            probs.append(f"{aid}: verdict pass — không cần hành động")
            continue
        recs = {x.get("record_id") for x in a.get("foreign") or []}
        acts, bad = r.get("actions") or [], False
        for x in acts:
            if x.get("type") not in TYPES or not (x.get("why") or "").strip():
                probs.append(f"{aid}: hành động không hợp lệ {x}")
                bad = True
            elif x["type"] != "remove_atom" and x.get("record_id") not in recs:
                probs.append(f"{aid}: {x.get('record_id')} không gắn với mẩu")
                bad = True
        kinds = {x.get("type") for x in acts}
        if not acts:
            probs.append(f"{aid}: không có hành động")
            bad = True
        elif "remove_atom" in kinds and len(kinds) > 1:
            probs.append(f"{aid}: remove_atom không đi cùng hành động khác")
            bad = True
        if not bad:
            ok.append(r)
    return ok, probs


def passes(final_row: dict, actions: list[dict], atom: dict) -> bool:
    """Context check passed after the actions: verdict pass, or only foreign_population failed and every conflicting
    record the referee/auditors named is vetoed (the agent lists them; code checks at least one veto exists and no
    atom-level check failed)."""
    if final_row.get("verdict") == "pass":
        return True
    if any(final_row.get(c) in ("fail", "unsure") for c in ATOM_CHECKS):
        return False
    return any(x["type"] in ("veto_pair", "equivalent") for x in actions)


def main(argv=None) -> int:
    cmd = (sys.argv[1:] if argv is None else argv)[:1]
    adj, logs = ROOT / "review" / "adjudication", ROOT / "logs" / "wf" / "actions"
    atoms = {a["atom_id"]: a for a in _jsonl(ROOT / "data" / "interim" / "atoms_matched.jsonl")}
    final = read_final(adj / "conflicts_final.csv")
    if cmd == ["collect"]:
        from adjudication import read_csvs
        from vnsoc.review_ui import card_data

        A, B, R = read_csvs(adj / "A"), read_csvs(adj / "B"), read_csvs(adj / "R")
        todo = sorted(i for i, f in final.items() if f["verdict"] != "pass" and i in atoms)
        logs.mkdir(parents=True, exist_ok=True)
        # the referee row only when the final verdict IS the referee's: a referee row from an earlier pairing (D49)
        # must not override an A=B agreement
        rows = [dict(card_data(atoms[i]), final=final[i], audit_A=A.get(i), audit_B=B.get(i),
                     referee=R.get(i) if final[i].get("source") == "referee" else None) for i in todo]
        for k in range(0, len(rows), 40):
            (logs / f"actions__{k // 40 + 1:02d}.jsonl").write_text(
                "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows[k:k + 40]), encoding="utf-8")
        print(f"{len(rows)} mẩu fail/unsure -> {logs} ({-(-len(rows) // 40)} lô)")
        return 0
    if cmd == ["apply"]:
        rows = list({r["atom_id"]: r for f in sorted((adj / "actions").glob("*.jsonl"))   # a later file wins
                     for r in _jsonl(f)}.values())
        ok, probs = validate(rows, atoms, final)
        for p in probs:
            print("LỖI", p)
        by = {r["atom_id"]: r["actions"] for r in ok}
        vetoes = [{"atom_id": aid, "record_id": x["record_id"], "reason": f"{x['type']}: {x['why']}"[:300],
                   "source": "audit_actions"} for aid, acts in by.items() for x in acts if x["type"] != "remove_atom"]
        removals = [{"atom_id": aid, "reason": acts[0]["why"][:300], "final": {k: final[aid].get(k) for k in
                     ("disease", "population", "intervention", "conditions", "foreign_population", "verdict", "source")}}
                    for aid, acts in by.items() if acts[0]["type"] == "remove_atom"]
        cpass = [{"atom_id": aid, "decoy_plausible": final[aid].get("decoy_plausible"),
                  "decoy_reason": (final[aid].get("reason") or "")[:200], "source": final[aid].get("source"),
                  "rated_decoy": atoms[aid].get("decoy") or []}        # the rating holds only for this decoy
                 for aid in sorted(final) if aid in atoms and passes(final[aid], by.get(aid, []), atoms[aid])]
        for name, data in (("pair_vetoes.jsonl", vetoes), ("atom_removals.jsonl", removals), ("context_pass.jsonl", cpass)):
            (adj / name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in data), encoding="utf-8")
        todo = [i for i, f in final.items() if f["verdict"] != "pass"]
        unresolved = [i for i in todo if i not in by]
        print(f"hành động hợp lệ {len(ok)}/{len(rows)}; phủ quyết cặp {len(vetoes)} "
              f"({dict(Counter(v['reason'].split(':')[0] for v in vetoes))}); gỡ mẩu {len(removals)}; "
              f"qua kiểm ngữ cảnh {len(cpass)}; mẩu fail/unsure chưa có hành động {len(unresolved)}")
        return 1 if probs or unresolved else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
