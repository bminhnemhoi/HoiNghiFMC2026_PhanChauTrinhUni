"""Plan record of the cue session (standard library only: the Kaggle runner imports this module).

experiments/cue/plan_filed.json is written by the author after the plan of the cue session is on record. Nobody else
writes it. The runner (experiments/cue/run_cue.py) sends no study question before the record exists, is valid and
names the files it was written for. This module is the ONE reader of the record, for the runner and for the analysis
(vnsoc.analysis.cuespec calls `plan_record` and `require_plan` and maps PlanError to its own error class).

A record is one JSON object:
  OSF deposit     url               https://osf.io/ followed by a non-empty path
                  filed_at          ISO-8601 time with a zone, earlier than the current time
  public commit   commit            40 hex digits                 (the analysis then labels the run exploratory)
                  committed_at      ISO-8601 time with a zone, earlier than the current time
  both kinds      plan              repository path of one file under experiments/cue/ (the plan text)
                  sha256            SHA-256 of that text
                  inputs            {file name in experiments/cue/inputs/: SHA-256}; lists at least
                                    requests_v1.jsonl and px_cues.jsonl
                  requests_sha256   SHA-256 of the request file; equal to its entry in `inputs`
                  config_sha256     SHA-256 of configs/cuespec.yaml (the constants and the three new sentences)
                  recorded_at       when the record was written (not read here)
The OSF record is written by the author's command `scripts/analysis/cuespec.py file`; a commit record is written by
hand by the author.

`plan_record` only reads: it says which kind of record the file is and, when `plan` and `sha256` are both there,
refuses a plan text with another SHA-256. `require_plan` is the gate before a study request, which cannot be taken
back: every key above (except requests_sha256 and recorded_at) must be present and well formed, for both kinds, and the
time must be shown to be earlier than now. `check_bindings` compares the files with the values the record lists.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path

PLAN_RECORD = ("experiments", "cue", "plan_filed.json")
PLAN_FOLDER = ("experiments", "cue")                 # the plan text is one file under this folder
INPUTS = ("experiments", "cue", "inputs")
CONFIG = ("configs", "cuespec.yaml")
OSF = "https://osf.io/"
REQUESTS = "requests_v1.jsonl"
PX_CUES = "px_cues.jsonl"
HEX = "0123456789abcdef"


class PlanError(RuntimeError):
    """No plan record, or a record that the runner must refuse."""


def record_path(root, path=None) -> Path:
    root = Path(root)
    p = Path(path) if path else root.joinpath(*PLAN_RECORD)
    return p if p.is_absolute() else root / p


def _sha256(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def is_hex(s, n: int, any_case: bool = False) -> bool:
    """`s` is a string of exactly `n` hex digits (lower case, as hashlib and git print them, unless `any_case`)."""
    return isinstance(s, str) and len(s) == n and all(c in HEX for c in (s.lower() if any_case else s))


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


def plan_text(rec: dict, root) -> Path:
    """The plan text a record names, for the gate: `plan` must be the repository path (forward slashes, no '..') of
    one existing file under experiments/cue/, and never the record itself."""
    name, rel = rec.get("record"), rec.get("plan")
    parts = rel.split("/") if isinstance(rel, str) else []
    inside = (len(parts) > len(PLAN_FOLDER) and tuple(parts[:len(PLAN_FOLDER)]) == PLAN_FOLDER
              and tuple(parts) != PLAN_RECORD
              and all(x and x not in (".", "..") and "\\" not in x and ":" not in x for x in parts))
    if not inside:
        raise PlanError(f"{name}: `plan` {str(rel)[:80]!r} must be the repository path of one file under "
                        f"{'/'.join(PLAN_FOLDER)}/ (the plan text)")
    p = Path(root).joinpath(*parts)
    if not p.is_file():
        raise PlanError(f"{name}: the plan text {rel} is not a file of the repository")
    return p


def require_plan(root, path=None, now: dt.datetime | None = None, requests_name: str = REQUESTS,
                 px_name: str = PX_CUES) -> dict:
    """The plan record a runner needs before the first study request (the same dict as `plan_record`). Raises
    PlanError when there is no record, when it is not valid, or when it is not complete. For both kinds:
      - an OSF deposit has a path after https://osf.io/; a commit record has a commit id of 40 hex digits;
      - its time (filed_at, committed_at) is ISO-8601 with a zone and earlier than `now` (default: the current time);
        without that the analysis (vnsoc.analysis.cuespec.wording) could never say the plan came first;
      - `plan` names one file under experiments/cue/ and `sha256` is its SHA-256;
      - the SHA-256 of the request file and of the PX assignment are listed (`inputs`; `requests_sha256` must agree);
      - `config_sha256` is there.
    The files themselves are compared by `check_bindings` (the plan text already here, by `plan_record`)."""
    rec = plan_record(root, path)
    if rec is None:
        raise PlanError(f"no plan record ({'/'.join(PLAN_RECORD)}): no study question is sent before the plan of "
                        "the cue session is on record; only the author files the plan and writes this file")
    name = rec["record"]
    if rec["kind"] == "osf":
        url = str(rec.get("url"))
        if len(url) <= len(OSF) or any(c.isspace() for c in url):
            raise PlanError(f"{name}: url {url[:80]!r} names no deposit: a path must follow {OSF}")
        key, what = "filed_at", "deposit"
    else:
        if not is_hex(rec.get("commit"), 40, any_case=True):
            raise PlanError(f"{name}: commit {str(rec.get('commit'))[:50]!r} is not a commit id of 40 hex digits")
        key, what = "committed_at", "commit"
    t = parse_time(rec.get(key))
    if t is None:
        raise PlanError(f"{name}: {key} {rec.get(key)!r} is not an ISO-8601 time with a time zone (for example "
                        "2027-01-04T10:00:00+07:00)")
    if t >= (now or dt.datetime.now(dt.timezone.utc)):
        raise PlanError(f"{name}: {key} {rec[key]} is not earlier than the current time, so the {what} cannot be "
                        "shown to come before the first study request")
    if not rec.get("plan") or not rec.get("sha256"):
        raise PlanError(f"{name}: `plan` (repository path of the plan text) and `sha256` (its SHA-256) are both "
                        "required")
    plan_text(rec, root)                                # plan_record has compared the SHA-256 of that text
    listed = input_hashes(rec, requests_name)
    gone = [n for n in (requests_name, px_name) if n not in listed]
    if gone:
        raise PlanError(f"{name}: lists no SHA-256 for {', '.join(gone)} (`inputs` must list the request file and "
                        f"the PX assignment of {'/'.join(INPUTS)}/)")
    bad = sorted(n for n, h in listed.items() if not is_hex(h, 64))
    if bad:
        raise PlanError(f"{name}: the value listed for {', '.join(bad)} is not a SHA-256 (64 lower-case hex digits)")
    if not is_hex(rec.get("config_sha256"), 64):
        raise PlanError(f"{name}: no `config_sha256` (SHA-256 of {'/'.join(CONFIG)}: the constants and the "
                        "sentences the plan was written for)")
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
    """Raise PlanError unless every input file listed in the record has its listed SHA-256 in `folder`. A record that
    lists nothing passes here with an empty result: `require_plan` and `check_bindings` are the checks that refuse
    it."""
    want = input_hashes(rec, requests_name)
    for name, h in want.items():
        p = Path(folder) / name
        if Path(name).name != name or not p.is_file():
            raise PlanError(f"{rec.get('record')}: listed input {name!r} is not a file of {Path(folder).name}/")
        got = _sha256(p)
        if got != h:
            raise PlanError(f"{name}: SHA-256 {got[:12]} is not the value in the plan record ({str(h)[:12]})")
    return want


def not_listed(rec: dict, requests_name: str = REQUESTS, px_name: str = PX_CUES) -> list[str]:
    """What the record does not bind: names of the two input files without a listed SHA-256, and 'config_sha256'."""
    listed = input_hashes(rec, requests_name)
    return [n for n in (requests_name, px_name) if n not in listed] + ([] if rec.get("config_sha256") else
                                                                       ["config_sha256"])


def check_config(rec: dict, root) -> str:
    """Raise PlanError unless configs/cuespec.yaml has the SHA-256 the record lists (`config_sha256`)."""
    want = rec.get("config_sha256")
    if not want:
        raise PlanError(f"{rec.get('record')}: lists no config_sha256")
    got = _sha256(Path(root).joinpath(*CONFIG))
    if got != want:
        raise PlanError(f"{'/'.join(CONFIG)}: SHA-256 {got[:12]} is not the value in the plan record "
                        f"({str(want)[:12]}): a constant or a sentence was changed after the plan was recorded")
    return got


def check_bindings(rec: dict, root, folder=None, requests_name: str = REQUESTS, px_name: str = PX_CUES) -> dict:
    """Raise PlanError unless the record LISTS the SHA-256 of the request file, of the PX assignment and of
    configs/cuespec.yaml and the files have those values (and every other input the record lists has its value).
    Returns what was compared."""
    folder = Path(folder) if folder is not None else Path(root).joinpath(*INPUTS)
    listed = check_inputs(rec, folder, requests_name)
    gone = [n for n in (requests_name, px_name) if n not in listed]
    if gone:
        raise PlanError(f"{rec.get('record')}: lists no SHA-256 for {', '.join(gone)}")
    return {"inputs": listed, "config_sha256": check_config(rec, root)}
