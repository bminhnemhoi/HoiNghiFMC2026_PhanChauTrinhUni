"""Registry keys for Multimedia Appendix 3 that frozen pre-run data and pre-run audit records give (27 November 2026).
NO model output is read.

Inputs (read only)
  data/frozen/atoms_v1.jsonl           frozen atoms (via build_frame.load_frozen, which checks SHA256SUMS)
  data/interim/runset_v1.json          run set of the main study (vnsoc.match.runset; registered 27 September 2026)
  review/supersession_audit.md         independent AI audit of the supersession chains (integrity-auditor, task T2.5,
                                       27 September 2026); its summary table gives the counts of documents and relations

Keys
  runset.n_excluded, runset.n_excluded_restates, runset.n_excluded_internal_conflict
      atoms outside the question/run universe (vnsoc.match.runset.excluded_reason, D40): an atom that only restates
      another atom (extraction.restates, D38) or carries an internal MoH contradiction (extraction.internal_conflict,
      protocol §5.8). Checked against the `excluded` counts of the run set and against runset.n_universe.
  supaudit.n_docs, supaudit.n_relations, supaudit.n_confirmed, supaudit.n_wrong, supaudit.n_unverifiable
      the second check of the supersession chains (AI audit, not a person). Parsed from the audit's summary rows;
      the script stops unless confirmed + wrong + unverifiable = relations.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/appendix3_keys.py --dry-run   # print only
  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/appendix3_keys.py             # writes
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

AUDIT = ROOT / "review" / "supersession_audit.md"
DOCS_ROW = re.compile(r"^\|\s*Văn bản đã kiểm\s*\|\s*(\d+)\s+văn bản", re.M)
REL_ROW = re.compile(r"^\|\s*Quan hệ đã kiểm\s*\|\s*(\d+)\s+quan hệ:\s*\*\*(\d+)\s+xác nhận\*\*.*?\*\*(\d+)\s+sai\*\*.*?"
                     r"\*\*(\d+)\s+không xác minh được\*\*", re.M)


def vi_int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def excluded_counts(atoms: list[dict]) -> Counter:
    from vnsoc.match.runset import excluded_reason

    return Counter(r for r in (excluded_reason(a) for a in atoms) if r)


def audit_counts(text: str) -> dict[str, int]:
    d, r = DOCS_ROW.search(text), REL_ROW.search(text)
    if not d or not r:
        raise SystemExit("review/supersession_audit.md: summary rows not found (format changed?)")
    rel, ok, wrong, unv = (int(x) for x in r.groups())
    if ok + wrong + unv != rel:
        raise SystemExit(f"supersession audit: {ok} + {wrong} + {unv} != {rel}")
    return {"supaudit.n_docs": int(d[1]), "supaudit.n_relations": rel, "supaudit.n_confirmed": ok,
            "supaudit.n_wrong": wrong, "supaudit.n_unverifiable": unv}


def compute(root: Path = ROOT) -> dict[str, int]:
    from vnsoc.analysis.build_frame import load_frozen

    fz = load_frozen(root)
    atoms = list(fz.atoms.values()) if isinstance(fz.atoms, dict) else list(fz.atoms)
    ex = excluded_counts(atoms)
    rs = json.loads((root / "data" / "interim" / "runset_v1.json").read_text(encoding="utf-8"))
    if dict(rs["excluded"]) != dict(ex):
        raise SystemExit(f"run set excluded {rs['excluded']} != recomputed {dict(ex)}")
    universe = sum(rs["groups"].values())
    if len(atoms) - sum(ex.values()) != universe:
        raise SystemExit(f"atoms {len(atoms)} - excluded {sum(ex.values())} != universe {universe}")
    out = {"runset.n_excluded": sum(ex.values()), "runset.n_excluded_restates": ex.get("restates", 0),
           "runset.n_excluded_internal_conflict": ex.get("internal_conflict", 0)}
    out.update(audit_counts(AUDIT.read_text(encoding="utf-8")))
    return out


NOTES = {
    "runset.n_excluded": "frozen atoms outside the question/run universe (vnsoc.match.runset.excluded_reason, D40)",
    "runset.n_excluded_restates": "atoms that only restate another atom for the same population (extraction.restates, D38)",
    "runset.n_excluded_internal_conflict": "atoms whose own guideline gives two irreconcilable values "
                                           "(extraction.internal_conflict, protocol §5.8)",
    "supaudit.n_docs": "documents re-read in the independent AI audit of the supersession chains (T2.5, 27/9/2026)",
    "supaudit.n_relations": "supersession relations re-checked in that audit",
    "supaudit.n_confirmed": "relations confirmed from the documents' own clauses",
    "supaudit.n_wrong": "relations found wrong",
    "supaudit.n_unverifiable": "relations that no document states (inferred; kept and flagged)",
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    vals = compute()
    for k, v in vals.items():
        print(f"{k:40s} {vi_int(v)}")
    if a.dry_run:
        return 0
    from vnsoc import numbers

    for k, v in vals.items():
        numbers.put(k, v, vi_int(v), NOTES[k])
    print(f"ghi {len(vals)} khóa")
    return 0


if __name__ == "__main__":
    sys.exit(main())
