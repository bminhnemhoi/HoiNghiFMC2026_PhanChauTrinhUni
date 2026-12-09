"""Unlocking of the main-study outputs (Addendum 4 Annex A §6; review M2 round 2: rev-editor#2, rev-methods#10).

'Unlocking' is the first time any main-study output is read for grading or analysis. It is a recorded event: this
module writes state/gates/unlock.json (time, reason, SHA-256 of the imported co-author files) and
vnsoc.analysis.build_frame.read_run_records refuses main-study output files (data/runs/open/, data/runs/claude/raw/
main_*) until that record exists. Unlocking is allowed only
  (a) once both co-authors' returned files are imported complete (review/coauthor_check/returned/<reviewer>.csv has
      an answer row for every item assigned to that reviewer in review/coauthor_check/assignment.csv), or
  (b) on or after UNLOCK_DEADLINE (11 December 2026) without them — then the fallback statement of Annex A §9 applies
      and the record says so.
The first successful call wins; later calls return the same record (the event cannot be moved).

  $PY -m vnsoc.analysis.unlock status      # what would happen now
  $PY -m vnsoc.analysis.unlock unlock      # record the event (refuses before (a) or (b))
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

UNLOCK_DEADLINE = "2026-12-11"
REVIEWERS = ("thong", "huong")


class Locked(RuntimeError):
    pass


def _root(root=None) -> Path:
    from vnsoc.paths import paths

    return paths(root).root


def unlock_file(root=None) -> Path:
    return _root(root) / "state" / "gates" / "unlock.json"


def _rows(p: Path) -> list[dict]:
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def coauthor_status(root=None) -> dict:
    """Per reviewer: items assigned (assignment.csv), answer rows returned (returned/<reviewer>.csv), complete?"""
    d = _root(root) / "review" / "coauthor_check"
    asg = _rows(d / "assignment.csv") if (d / "assignment.csv").exists() else []
    need = Counter(r.get("reviewer") for r in asg)          # one row per (item, reviewer)
    out = {}
    for rv in REVIEWERS:
        p = d / "returned" / f"{rv}.csv"
        got = len(_rows(p)) if p.exists() else 0
        out[rv] = {"assigned": need[rv], "returned": got, "complete": p.exists() and need[rv] > 0 and got >= need[rv],
                   "sha256": hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None}
    return out


def status(root=None, today: str | None = None) -> dict:
    today = today or dt.date.today().isoformat()
    rec = unlock_file(root)
    if rec.exists():
        return {"unlocked": True, **json.loads(rec.read_text(encoding="utf-8"))}
    co = coauthor_status(root)
    complete = all(v["complete"] for v in co.values())
    if complete:
        return {"unlocked": False, "allowed": True, "reason": "coauthor_check_imported", "coauthor": co}
    if today >= UNLOCK_DEADLINE:
        return {"unlocked": False, "allowed": True, "reason": "fallback_annex_A_9", "coauthor": co}
    return {"unlocked": False, "allowed": False, "reason": f"co-author check incomplete and before {UNLOCK_DEADLINE}",
            "coauthor": co}


def unlock(root=None, today: str | None = None) -> dict:
    st = status(root, today)
    if st.get("unlocked"):
        return st
    if not st["allowed"]:
        raise Locked(f"chưa được mở khóa: {st['reason']}")
    from vnsoc.state import now

    rec = {"time": now(), "date": today or dt.date.today().isoformat(), "reason": st["reason"],
           "deadline": UNLOCK_DEADLINE, "coauthor": st["coauthor"],
           "fallback_applies": st["reason"] == "fallback_annex_A_9"}
    p = unlock_file(root)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"unlocked": True, **rec}


def require_unlocked(root=None) -> dict:
    p = unlock_file(root)
    if not p.exists():
        raise Locked("đầu ra chạy chính còn khóa (Addendum 4 Phụ lục A §6): chạy `$PY -m vnsoc.analysis.unlock unlock` "
                     "khi đủ điều kiện")
    return json.loads(p.read_text(encoding="utf-8"))


# every place a main-study output may be written (launch_main: open/, claude/raw/main_*; ollama_local example: main/raw)
MAIN_OUTPUT_PARTS = ("data/runs/open/", "data/runs/claude/raw/main_", "data/runs/claude/raw/posctl_",  # A5.6
                     "data/runs/main/raw/")


def is_main_output(path, root=None) -> bool:
    try:
        rel = Path(path).resolve().relative_to(_root(root).resolve()).as_posix()
    except ValueError:
        return False
    return any(rel.startswith(x) for x in MAIN_OUTPUT_PARTS)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = argv[0] if argv else "status"
    if cmd == "status":
        print(json.dumps(status(), ensure_ascii=False, indent=1))
        return 0
    if cmd == "unlock":
        try:
            print(json.dumps(unlock(), ensure_ascii=False, indent=1))
        except Locked as e:
            print(e, file=sys.stderr)
            return 1
        return 0
    raise SystemExit(f"lệnh lạ {cmd}")


if __name__ == "__main__":
    sys.exit(main())
