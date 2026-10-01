"""Queue of agent review batches (T3.3 step 2): which batch files under logs/wf/review/ still have no output.

A foreign batch `foreign__<tag>_<group>__NN.md` is done when data/interim/match_parts/<label>.jsonl has one row per
pair line of the batch; a superseded batch `superseded__<tag>_<doc>__NNN.jsonl` when
data/interim/superseded_parts/<label>.jsonl has one row per input row. Partial outputs (an agent stopped midway) are
listed as such: re-run the batch with the same label — the agent's prompt asks it to append, so check the rows first.

  $PY scripts/workflows/review_queue.py              # summary + the next labels to launch
  $PY scripts/workflows/review_queue.py --all        # every pending label
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _rows(f: Path) -> int:
    return sum(1 for x in f.read_text(encoding="utf-8").splitlines() if x.strip()) if f.exists() else 0


def _current_atoms(root: Path) -> set[str] | None:
    """atom_ids now in data/interim/atoms_parts (None if unreadable): rows of atoms a repair removed after their batch
    was written are not expected any more (an agent cannot review an atom that is gone)."""
    try:
        sys.path.insert(0, str(root / "src"))
        from vnsoc.extract.atoms_merge import load_parts

        return {a["atom_id"] for a in load_parts(root / "data" / "interim" / "atoms_parts")}
    except Exception:                                    # noqa: BLE001 — the queue still works without the filter
        return None


def queue(root: Path = ROOT) -> dict[str, list[tuple[str, int, int]]]:
    """{kind: [(label, expected rows, rows written)]} for every batch file."""
    import json
    from collections import Counter

    atoms = _current_atoms(root)
    rev = root / "logs" / "wf" / "review"
    arch = root / "review" / "matching" / "invalidated_decisions.jsonl"
    moved = Counter(json.loads(x).get("invalidated_from", "")[:-6] for x in arch.read_text(encoding="utf-8").splitlines()
                    if x.strip()) if arch.exists() else Counter()       # decisions moved out by `review invalidate`
    out: dict[str, list] = {"foreign": [], "superseded": []}
    for f in sorted(rev.glob("foreign__*.md")):
        want, keep = 0, True
        for x in f.read_text(encoding="utf-8").splitlines():
            if x.startswith("### "):
                keep = atoms is None or x[4:].split(" ", 1)[0] in atoms
            elif x.startswith("- ") and keep:
                want += 1
        have = _rows(root / "data" / "interim" / "match_parts" / f"{f.stem}.jsonl")
        out["foreign"].append((f.stem, want, have + moved.get(f.stem, 0) if have else 0))
    for f in sorted(rev.glob("superseded__*.jsonl")):
        rows = [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
        want = sum(1 for r in rows if atoms is None or r.get("atom_id") in atoms)
        out["superseded"].append((f.stem, want, _rows(root / "data" / "interim" / "superseded_parts" / f"{f.stem}.jsonl")))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args(argv)
    for kind, rows in queue().items():
        done = [r for r in rows if r[2] >= r[1] > 0]
        part = [r for r in rows if 0 < r[2] < r[1]]
        todo = [r for r in rows if r[2] == 0]
        print(f"{kind}: {len(rows)} lô ({sum(r[1] for r in rows)} dòng) · xong {len(done)} · dở {len(part)} · chưa {len(todo)} "
              f"({sum(r[1] for r in todo)} dòng)")
        for label, want, have in part:
            print(f"  DỞ {label}: {have}/{want}")
        for label, want, _ in (todo if args.all else todo[:8]):
            print(f"  chờ {label} ({want})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
