"""Plan record of the cue session (standard library only: the Kaggle runner imports this module).

experiments/cue/plan_filed.json is written by the author after the plan of the cue session is on record. Nobody else
writes it. The runner (experiments/cue/run_cue.py) sends no study question before the record exists and is valid.

A record is one JSON object, read with the rules of vnsoc.analysis.cuespec.plan_record (tests/test_cue_runner.py
compares the two readers on the same files):
  OSF deposit     "url" under https://osf.io/ and "filed_at"
  public commit   "commit" and "committed_at"              (the analysis then labels the run exploratory)
  optional        "plan" (repository path of the plan text) with "sha256" (its SHA-256): the text must match
Keys that only this module reads (the analysis reader ignores them):
  optional        "inputs": {file name in experiments/cue/inputs/: SHA-256}
                  "requests_sha256": SHA-256 of the request file (the key of the Addendum 6 record)

`require_plan` is stricter than the reader on one point, because a sent request cannot be taken back: the time of an
OSF deposit must be ISO-8601 with a time zone and earlier than the current time. Without that the analysis
(vnsoc.analysis.cuespec.wording) could never call the run pre-specified.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path

PLAN_RECORD = ("experiments", "cue", "plan_filed.json")
OSF = "https://osf.io/"
REQUESTS = "requests_v1.jsonl"


class PlanError(RuntimeError):
    """No plan record, or a record that the runner must refuse."""


def record_path(root, path=None) -> Path:
    root = Path(root)
    p = Path(path) if path else root.joinpath(*PLAN_RECORD)
    return p if p.is_absolute() else root / p


def _sha256(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def plan_record(root, path=None) -> dict | None:
    """The plan record with its `kind` ('osf' | 'commit') and file name, or None when the file does not exist."""
    root, p = Path(root), record_path(root, path)
    if not p.exists():
        return None
    try:
        rec = json.loads(p.read_text(encoding="utf-8"))
    except (ValueError, OSError) as e:
        raise PlanError(f"{p.name}: not readable as JSON ({type(e).__name__})") from e
    if not isinstance(rec, dict):
        raise PlanError(f"{p.name}: must be one JSON object")
    if str(rec.get("url") or "").startswith(OSF) and rec.get("filed_at"):
        kind = "osf"
    elif rec.get("commit") and rec.get("committed_at"):
        kind = "commit"
    else:
        raise PlanError(f"{p.name}: neither an OSF deposit (url, filed_at) nor a commit record (commit, committed_at)")
    if rec.get("plan") and rec.get("sha256"):
        text = root / str(rec["plan"])
        if not text.is_file() or _sha256(text) != rec["sha256"]:
            raise PlanError(f"{p.name}: the SHA-256 of {rec['plan']} in the repository is not the recorded one")
    return dict(rec, kind=kind, record=p.name)


def parse_time(s) -> dt.datetime | None:
    """An ISO-8601 time WITH a zone, else None (a time without a zone cannot be ordered against another one)."""
    try:
        t = dt.datetime.fromisoformat(str(s))
    except ValueError:
        return None
    return t if t.tzinfo else None


def require_plan(root, path=None, now: dt.datetime | None = None) -> dict:
    """The plan record a runner needs before the first study request. Raises PlanError when there is none, when it
    is not valid, or when an OSF deposit is not shown to be earlier than `now` (default: the current time)."""
    rec = plan_record(root, path)
    if rec is None:
        raise PlanError(f"no plan record ({'/'.join(PLAN_RECORD)}): no study question is sent before the plan of "
                        "the cue session is on record; only the author files the plan and writes this file")
    if rec["kind"] == "osf":
        t = parse_time(rec.get("filed_at"))
        if t is None:
            raise PlanError(f"{rec['record']}: filed_at {rec.get('filed_at')!r} is not an ISO-8601 time with a time "
                            "zone (for example 2027-01-04T10:00:00+07:00)")
        if t >= (now or dt.datetime.now(dt.timezone.utc)):
            raise PlanError(f"{rec['record']}: filed_at {rec['filed_at']} is not earlier than the current time, so "
                            "the deposit cannot be shown to come before the first study request")
    return rec


def label_if_run(rec: dict) -> str:
    """The label vnsoc.analysis.cuespec.wording can give a run that starts under this record."""
    return "prespecified" if rec.get("kind") == "osf" else "exploratory_plan"


def input_hashes(rec: dict, requests_name: str = REQUESTS) -> dict[str, str]:
    """{file name: SHA-256} of the input files that the record lists (empty when it lists none)."""
    listed = rec.get("inputs") or {}
    if not isinstance(listed, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in listed.items()):
        raise PlanError(f"{rec.get('record')}: `inputs` must map file names to SHA-256 values")
    out = dict(listed)
    one = rec.get("requests_sha256")
    if one:
        if out.get(requests_name, one) != one:
            raise PlanError(f"{rec.get('record')}: `inputs` and `requests_sha256` name two values for {requests_name}")
        out[requests_name] = str(one)
    return out


def check_inputs(rec: dict, folder, requests_name: str = REQUESTS) -> dict[str, str]:
    """Raise PlanError unless every input file listed in the record has its listed SHA-256 in `folder`."""
    want = input_hashes(rec, requests_name)
    for name, h in want.items():
        p = Path(folder) / name
        if Path(name).name != name or not p.is_file():
            raise PlanError(f"{rec.get('record')}: listed input {name!r} is not a file of {Path(folder).name}/")
        got = _sha256(p)
        if got != h:
            raise PlanError(f"{name}: SHA-256 {got[:12]} is not the value in the plan record ({str(h)[:12]})")
    return want
