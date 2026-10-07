"""Check that an agent's match_parts output covers EXACTLY the pairs of its batch file (logs/wf/review/<batch>.md):
no pair missing, none extra, none twice — except pairs of atoms/records removed since the batch was built (allowed to be
left out). Guards against agents that mix up batches (e.g. a helper script overwritten in a shared temp folder).

  $PY scripts/workflows/batch_pairs_match.py foreign__r5_acute_infect_tox__03 [more batches...]
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))


def batch_pairs(md: Path) -> list[tuple[str, str]]:
    out, atom = [], None
    for line in md.read_text(encoding="utf-8").splitlines():
        if line.startswith("### "):
            atom = line[4:].split(" ", 1)[0]
        elif line.startswith("- ") and atom:
            out.append((atom, line[2:].split(":", 1)[0].strip()))
    return out


def main(argv: list[str]) -> int:
    from vnsoc.extract.atoms_merge import load_parts
    from vnsoc.match.candidates import checked_records

    atoms = {a["atom_id"] for a in load_parts(ROOT / "data" / "interim" / "atoms_parts")}
    records = {r["record_id"] for rs in checked_records().values() for r in rs}
    bad = 0
    for b in argv:
        want = batch_pairs(ROOT / "logs" / "wf" / "review" / f"{b}.md")
        rows = [json.loads(x) for x in (ROOT / "data" / "interim" / "match_parts" / f"{b}.jsonl")
                .read_text(encoding="utf-8").splitlines() if x.strip()]
        got = Counter((r["atom_id"], r["record_id"]) for r in rows)
        live = {p for p in want if p[0] in atoms and p[1] in records}
        missing = live - set(got)
        extra = set(got) - set(want)
        dup = [p for p, n in got.items() if n > 1]
        ok = not (missing or extra or dup)
        bad += not ok
        print(f"{b}: lô {len(want)} cặp (còn hiệu lực {len(live)}), đầu ra {len(rows)} — "
              f"{'KHỚP' if ok else f'THIẾU {len(missing)}, THỪA {len(extra)}, TRÙNG {len(dup)}'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
