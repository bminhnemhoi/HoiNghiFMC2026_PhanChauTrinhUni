"""T4.1 close-out: the held-out grader-validation atoms and the RQ3 split labels written into the question file
(prereg §2.6 'Grader-validation sample' and 'RQ3 splits'; Addendum 1).

Grader-validation sample (§3.1 item 7, §2.6): three strata of frozen non-pilot atoms that have a short-answer question
- conflict (conflict_status conflict), drift (any other status with a superseded value; vnsoc.match.review attaches
only distinguishable ones), other (concordant or no_counterpart) - each sorted by atom_id, shuffled with
random.Random(20261003), first 20 taken (all if fewer).
RQ3 splits: U = atoms with a short-answer question minus pilot atoms and grader-validation atoms;
confirmatory.assign_rq3_split over the sorted ids (ref 0.2 / cal 0.4 / test 0.4, seed 20261001). Every question of an
atom in U gets its atom's label; the rest stay 'unassigned'.

  $PY -m vnsoc.qgen.splits data/interim/questions.jsonl   # rewrites Question.split; -> data/interim/grader_validation_atoms.json
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter
from pathlib import Path

from vnsoc.paths import paths

VALIDATION_SEED, PER_STRATUM = 20261003, 20


def stratum(atom: dict) -> str | None:
    st = atom.get("conflict_status")
    if st == "conflict":
        return "conflict"
    if atom.get("superseded"):
        return "drift"
    if st in ("concordant", "no_counterpart"):
        return "other"
    return None


def validation_sample(atoms: list[dict], with_short: set[str], seed: int = VALIDATION_SEED,
                      n: int = PER_STRATUM, exclude: set[str] = frozenset()) -> dict[str, list[str]]:
    """`exclude`: atoms of an earlier sample (the repeat after a grader fix, seed + 1, never re-uses atoms seen while
    the grader was corrected)."""
    out = {}
    for s in ("conflict", "drift", "other"):
        ids = sorted(a["atom_id"] for a in atoms if a["atom_id"] in with_short and not a.get("pilot")
                     and a["atom_id"] not in exclude and stratum(a) == s)
        random.Random(seed).shuffle(ids)
        out[s] = sorted(ids[:n])
    return out


def assign(questions: list[dict], atoms: list[dict], validation: set[str]) -> list[dict]:
    from vnsoc.analysis.confirmatory import assign_rq3_split

    pilot = {a["atom_id"] for a in atoms if a.get("pilot")}
    u = sorted({q["atom_id"] for q in questions if q["format"] == "short"} - pilot - validation)
    side = dict(zip(u, assign_rq3_split(u))) if u else {}
    return [dict(q, split=str(side.get(q["atom_id"], "unassigned"))) for q in questions]


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    P = paths()
    pos = [x for x in argv if not x.startswith("--")]
    qf = Path(pos[0]) if pos else P.root / "data" / "interim" / "questions.jsonl"
    qs = [json.loads(x) for x in qf.read_text(encoding="utf-8").splitlines() if x.strip()]
    atoms = [json.loads(x) for x in (P.root / "data" / "frozen" / "atoms_v1.jsonl").read_text(encoding="utf-8")
             .splitlines() if x.strip()]
    with_short = {q["atom_id"] for q in qs if q["format"] == "short"}
    f1 = P.root / "data" / "interim" / "grader_validation_atoms.json"
    f2 = P.root / "data" / "interim" / "grader_validation_atoms_2.json"
    if "--repeat" in argv:            # §3.1 item 7: the grader failed sample 1 -> sample 2, seed + 1, sample 1 kept
        s1 = json.loads(f1.read_text(encoding="utf-8"))["strata"]
        seen = {i for v in s1.values() for i in v}
        val2 = validation_sample(atoms, with_short, VALIDATION_SEED + 1, exclude=seen)
        f2.write_text(json.dumps({"seed": VALIDATION_SEED + 1, "per_stratum": PER_STRATUM, "excludes": "sample 1",
                                  "strata": val2}, ensure_ascii=False, indent=1), encoding="utf-8")
        val = {k: s1[k] + val2[k] for k in s1}
    elif f2.exists():
        s1, s2 = (json.loads(f.read_text(encoding="utf-8"))["strata"] for f in (f1, f2))
        val = {k: s1[k] + s2[k] for k in s1}
    else:
        val = validation_sample(atoms, with_short)
        f1.write_text(json.dumps({"seed": VALIDATION_SEED, "per_stratum": PER_STRATUM, "strata": val},
                                 ensure_ascii=False, indent=1), encoding="utf-8")
    out = assign(qs, atoms, {i for v in val.values() for i in v})
    qf.write_text("".join(json.dumps(q, ensure_ascii=False) + "\n" for q in out), encoding="utf-8")
    c = Counter((q["split"]) for q in out if q["format"] == "short" and q["language"] == "vi")
    print(f"mẫu kiểm bộ chấm: {', '.join(f'{k} {len(v)}' for k, v in val.items())}; split (mẩu có câu ngắn): {dict(c)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
