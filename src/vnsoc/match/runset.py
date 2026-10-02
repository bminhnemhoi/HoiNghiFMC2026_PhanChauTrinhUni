"""Run set of the main study (prereg §2.5, decision D30; registered 27 September 2026, outcome-blind).

Every model is run on (i) all atoms whose conflict status is conflict or indistinguishable, (ii) all atoms with a
superseded value outside the MoH set (version drift — vnsoc.match.review attaches only such values), and (iii) a simple
random sample, stratified by guideline in proportion to its share, of the remaining concordant and no-counterpart
atoms, of size max(300, number of conflict atoms), drawn by numpy.random.default_rng(20261015) from the frozen atom
list sorted by atom_id. Descriptive rates over all atoms are weighted by the inverse sampling fraction of the stratum.
Proportional allocation: each guideline gets round(size x share) atoms by the largest-remainder method (shares of the
remaining atoms), capped at its stratum size. Atoms that only restate another atom (extraction.restates, D38) or carry
an internal MoH contradiction (extraction.internal_conflict, protocol §5.8) are outside the universe (D40) and counted
in `excluded`.

  $PY -m vnsoc.match.runset data/frozen/atoms_v1.jsonl     # -> data/interim/runset_v1.json (list + fractions)
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from vnsoc.paths import paths

SEED = 20261015
MIN_SAMPLE = 300


def excluded_reason(atom: dict) -> str | None:
    """Why an atom is not part of the question/run universe (D40, decided before the atom freeze): it only restates
    another atom's value for the same population (extraction.restates, D38: one recommendation counted once), or its
    own guideline gives two irreconcilable values for the same population (extraction.internal_conflict, protocol §5.8:
    no single MoH answer)."""
    ex = atom.get("extraction") or {}
    if ex.get("restates"):
        return "restates"
    if ex.get("internal_conflict"):
        return "internal_conflict"
    return None


def group(atom: dict) -> str:
    st = atom.get("conflict_status")
    if st in ("conflict", "indistinguishable"):
        return st
    if atom.get("superseded"):
        return "drift"
    return "rest"


def allocate(counts: dict[str, int], size: int) -> dict[str, int]:
    """Largest-remainder proportional allocation of `size` over strata, capped at each stratum's count."""
    total = sum(counts.values())
    if total == 0 or size <= 0:
        return {k: 0 for k in counts}
    size = min(size, total)
    raw = {k: size * c / total for k, c in counts.items()}
    alloc = {k: min(counts[k], int(v)) for k, v in raw.items()}
    rest = size - sum(alloc.values())
    for k in sorted(counts, key=lambda k: (-(raw[k] - int(raw[k])), k)):
        if rest <= 0:
            break
        if alloc[k] < counts[k]:
            alloc[k] += 1
            rest -= 1
    while rest > 0:                                    # caps left a remainder: give it to strata with room
        for k in sorted(counts, key=lambda k: -(counts[k] - alloc[k])):
            if rest > 0 and alloc[k] < counts[k]:
                alloc[k] += 1
                rest -= 1
    return alloc


def runset(atoms: list[dict], seed: int = SEED) -> dict:
    import numpy as np

    excluded = Counter(r for r in (excluded_reason(a) for a in atoms) if r)
    atoms = sorted((a for a in atoms if not excluded_reason(a)), key=lambda a: a["atom_id"])
    g = {a["atom_id"]: group(a) for a in atoms}
    n_conflict = sum(1 for a in atoms if g[a["atom_id"]] == "conflict")
    always = [a["atom_id"] for a in atoms if g[a["atom_id"]] != "rest"]
    rest = defaultdict(list)
    for a in atoms:
        if g[a["atom_id"]] == "rest":
            rest[a["guideline"]].append(a["atom_id"])
    size = max(MIN_SAMPLE, n_conflict)
    alloc = allocate({k: len(v) for k, v in rest.items()}, size)
    rng = np.random.default_rng(seed)
    sampled, fractions = [], {}
    for doc in sorted(rest):                          # fixed order: guideline, then atom_id
        ids = rest[doc]
        k = alloc[doc]
        pick = sorted(rng.choice(len(ids), size=k, replace=False).tolist()) if k else []
        sampled += [ids[i] for i in pick]
        fractions[doc] = (k / len(ids)) if ids else 0.0
    return {"seed": seed, "size_rule": f"max({MIN_SAMPLE}, n_conflict)", "n_conflict": n_conflict,
            "excluded": dict(excluded),
            "groups": dict(Counter(g.values())), "always": always, "sampled": sampled,
            "sample_size": len(sampled), "fractions": fractions, "atoms": sorted(always + sampled)}


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) != 1:
        print(__doc__)
        return 2
    atoms = [json.loads(x) for x in Path(argv[0]).read_text(encoding="utf-8").splitlines() if x.strip()]
    rs = runset(atoms)
    out = paths().root / "data" / "interim" / "runset_v1.json"
    out.write_text(json.dumps(rs, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"tập chạy {len(rs['atoms'])} mẩu: luôn chạy {len(rs['always'])} {rs['groups']}, mẫu {rs['sample_size']} -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
