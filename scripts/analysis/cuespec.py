"""Driver of the cue session analysis (experiment id `cue`; fixed design:
review/method_upgrade_2026-12-23/cue_session_spec.md; constants: configs/cuespec.yaml).
Analysis code: vnsoc.analysis.cuespec. Requests: vnsoc.run.cuespec (experiments/cue/inputs/). Plan record:
vnsoc.run.cuegate, the reader of the runner (experiments/cue/run_cue.py).

What one run does, in this order:
  0. in the real folders (the defaults): the author's approval of GI, EX and EN (configs/cuespec.yaml
     sentences_approved), the fixed number of resamples, no hand-typed time of the first request.
  1. plan record (experiments/cue/plan_filed.json, or --plan-record). No record: the run is refused, unless
     --exploratory is passed; then every output is labelled exploratory and nothing is decided. The time of the first
     study request is the earliest `first_request_at` of the three <model>.stats.json of the runner. The fixed
     sequence is read only when the time of the record (`filed_at` of an OSF deposit, `committed_at` of a commit) is
     earlier than that time; the label 'pre-specified' also needs an OSF record. A stats file without the time, or
     with `first_request_at_note`, means that the run cannot be dated: exploratory, estimates only.
     The record is tied to the files that are analysed: the input hashes and the config hash it lists, and the plan
     record hash and input hashes that every stats file stored (for the file and for each of its sessions).
     In the real folders the record must pass the gate of the runner (vnsoc.run.cuegate.require_plan) and must carry
     every binding, whatever its kind: the plan text under experiments/cue/ with its SHA-256, the SHA-256 of the
     request file and of the PX assignment, the SHA-256 of configs/cuespec.yaml. A record that lacks one is refused.
  2. refuses a second run unless --rerun "reason" (the analysis runs once; the reason is kept in the results file).
  3. session outputs data/runs/cue/raw/<model>.jsonl: the SHA-256 of each file is checked against <model>.sha256
     (in the real folders that file must exist); every registered request must have an answer with its registered
     prompt hash. Answers that the server cut off without a stop reason (D104) are counted per model and cell.
  4. grading by the frozen grader through build_frame, exactly as the main analysis: code 1.4.0 (VNSOC_GRADER=dr9,
     primary) and code 1.3.5 beside it. Answers that need the registered extraction prompt go to
     data/runs/cue/work/needs_llm_worklist.jsonl under ids that show neither model nor cell. While one waits, the run
     stops (exit 2) BEFORE any estimate is computed and before any outcome frame is written. Extract, then run again
     with --extracted.
  5. bridge: the stored main-study answers (A0, A1, PC) are regraded in the same run and compared label by label.
  6. vnsoc.analysis.cuespec.analyse -> results/cue/results.json; with --put also the registry keys cue.*.
--dry-run rehearses steps 0 to 4 and stops there: it computes no estimate and writes no file.
Nothing printed or written to results/ holds answer text.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/cuespec.py \
      --extracted review/cue/extracted.jsonl --stored-extracted review/extraction_main/<file>.jsonl --put
  # one run: prints the keys, writes results/cue/results.json and the keys cue.*; a second run needs --rerun "reason"

AUTHOR ONLY, after the plan text is deposited (writes experiments/cue/plan_filed.json once, never over a record):
  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/cuespec.py file \
      --url https://osf.io/<address> --filed-at <ISO-8601 time with zone> [--plan experiments/cue/plan_v1.md]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import cuespec as cs  # noqa: E402
from vnsoc.analysis.results_main import Keys  # noqa: E402
from vnsoc.run import cuegate  # noqa: E402

RAW = ROOT / "data" / "runs" / "cue" / "raw"
WORK = ROOT / "data" / "runs" / "cue" / "work"            # git-ignored: frames and the extraction worklist
OUT = ROOT / "results" / "cue"
INPUTS = ROOT / "experiments" / "cue" / "inputs"
STORED = ROOT / "data" / "runs" / "open" / "raw"          # main-study answers (A10G), read for the bridge only
MAIN_INDEX = ROOT / "data" / "runs" / "main" / "requests" / "index.jsonl"
PC_INDEX = ROOT / "data" / "runs" / "main" / "posctl" / "index.jsonl"
GRADERS = (("dr9", "1.4.0"), ("frozen", "1.3.5"))         # (VNSOC_GRADER value, code version); the first is primary
SHARE_COLUMNS = cs.OUTCOMES + ("cut",)
CONFIG = ("configs", "cuespec.yaml")
PLAN_TEXT = "experiments/cue/plan_v1.md"                  # default plan text of the sub-command `file`
PLAN_FOLDER = ("experiments", "cue")                      # the Kaggle bundle refuses review/ and manuscript/


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


def _plain(x):
    if hasattr(x, "item"):
        return x.item()
    if hasattr(x, "tolist"):
        return x.tolist()
    if isinstance(x, (set, frozenset, tuple)):
        return list(x)
    return str(x)


def _rel(p: Path) -> str:
    p = Path(p)
    return p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else str(p)


def _lvl(level) -> str:
    """Level of an interval as text for a note, from the value in use (never typed here)."""
    return f"{100 * float(cs.cf.CI_LEVEL if level is None else level):g}%"


def _version(m: str) -> str:
    import yaml

    pins = yaml.safe_load((ROOT / "configs" / "models.yaml").read_text(encoding="utf-8"))["local_engine"]["pins"]
    return f"{pins[m]['tag']} weights {pins[m]['weights'][:12]}"


# ------------------------------------------------------------------ session outputs
def check_sha(p: Path, need: bool = False) -> dict:
    """SHA-256 of an output file against the <name>.sha256 file of the runner. `need` (the real folders): a missing
    .sha256 file stops the run; spec step 0 asks that the output SHA-256 values match."""
    from vnsoc.run.engine import file_sha256

    got = file_sha256(p)
    s = p.with_suffix(".sha256")
    if not s.exists():
        if need:
            raise cs.NotReady(f"{p.name}: no {s.name} (the runner writes it when nothing is left to send)")
        return {"sha256": got, "sha256_file": "absent"}
    if s.read_text(encoding="utf-8").split()[0] != got:
        raise cs.NotReady(f"{p.name}: SHA-256 differs from {s.name}")
    return {"sha256": got, "sha256_file": "match"}


def complete_rows(raw: list[dict], index: dict, model_key: str) -> None:
    """Every registered request of the model has an answer with its registered prompt; nothing else is in the file.

    Cut-off answers (D104: no error and no `done_reason`). The runner sends such a request again, at most three tries
    that got an HTTP reply (a try without a reply is stored as a row whose error starts with "no reply:" and is not
    counted); if the last try is still cut off, that row is the answer in use (engine.dedupe keeps the last row without
    an error). It counts as an answer here (engine.is_ok) and is graded like every other answer. This is the
    treatment of the registered extension analysis: vnsoc.analysis.extension.outcomes keeps every answer that has a
    label, and its column `truncated` (build_frame.truncated: finish reason 'length', or no finish reason and the
    token limit reached) neither marks such a reply nor removes a row; D104 keeps the cut-off answer after three
    tries and reports the count. The count is printed per model and cell (cs.cut_off_counts, keys cue.cutoff.*);
    no decision reads it."""
    from vnsoc.run.engine import is_ok

    want = {rid: m["prompt_hash"] for rid, m in index.items()}
    if any(r.get("prompt_hash") != want.get(r.get("request_id")) for r in raw):
        raise cs.NotReady(f"{model_key}: a row is not a request of the registered request file")
    miss = set(want) - {r["request_id"] for r in raw if is_ok(r)}
    if miss:
        raise cs.NotReady(f"{model_key}: {len(miss)} of {len(want)} requests have no answer")


def read_stats(raw_dir: Path, model_key: str) -> dict | None:
    """The runner's <model>.stats.json (experiments/cue/run_cue.py), or None when the file is absent."""
    p = Path(raw_dir) / f"{model_key}.stats.json"
    if not p.exists():
        return None
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except ValueError as e:
        raise cs.NotReady(f"{p.name}: not readable as JSON") from e
    if not isinstance(d, dict) or d.get("model_key", model_key) != model_key \
            or d.get("experiment", cs.EXPERIMENT) != cs.EXPERIMENT:
        raise cs.NotReady(f"{p.name}: not the stats file of {model_key} in the cue session")
    return d


def first_request(raw_dir: Path, models) -> str | None:
    """Earliest `first_request_at` of the runner's <model>.stats.json. None when a file is absent, when a value is
    missing or is not an ISO-8601 time with a zone, or when a file carries `first_request_at_note` (the runner found
    answers it could not date): the session can then not be shown to come after the plan record, and no run is
    labelled pre-specified."""
    seen = []
    for m in models:
        st = read_stats(raw_dir, m)
        v = None if st is None or st.get("first_request_at_note") else st.get("first_request_at")
        t = cs._time(v)
        if t is None:
            return None
        seen.append((t, v))
    return min(seen)[1] if seen else None


def run_date(stats: dict | None, p: Path) -> str:
    """Date of the run for the RunRecords: the day of the first study request (stats `first_request_at`), else the day
    the first session of the runner started. Without a stats file (never in the real folders) the day the output file
    was last written, which is not a run date."""
    st = stats or {}
    for v in (st.get("first_request_at"), ((st.get("sessions") or [{}])[0] or {}).get("started_at")):
        t = cs._time(v)
        if t is not None:
            return t.date().isoformat()
    if stats is not None:
        raise cs.NotReady(f"{p.with_suffix('.stats.json').name}: no time of the first request and no session start")
    return dt.date.fromtimestamp(p.stat().st_mtime).isoformat()


def input_sums(inputs: Path, cfg: dict) -> dict[str, str]:
    """{file name: SHA-256} as listed in SHA256SUMS of the input folder (the mapping the runner stores in its stats)."""
    p = Path(inputs) / cfg["outputs"]["sums"]
    return {name: h for h, name in (ln.split() for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip())}


def record_gaps(plan: dict, cfg: dict) -> list[str]:
    """What a plan record lacks of the bindings that BOTH kinds of record carry (an OSF deposit as the sub-command
    `file` writes it, and a commit record written by hand; the gate of the runner asks for the same before a study
    request): the plan text with its SHA-256, the SHA-256 of the request file and of the PX assignment, the SHA-256
    of configs/cuespec.yaml. An empty list: nothing lacks. Presence only; `check_binding` compares the values."""
    o = cfg["outputs"]
    listed = plan.get("inputs") if isinstance(plan.get("inputs"), dict) else {}
    have = {o["requests"]: listed.get(o["requests"]) or plan.get("requests_sha256"),
            o["px_cues"]: listed.get(o["px_cues"])}
    gaps = [] if plan.get("plan") and plan.get("sha256") else ["the plan text with its SHA-256 (plan, sha256)"]
    gaps += [f"the SHA-256 of {n} (inputs)" for n, h in have.items() if not h]
    if not plan.get("config_sha256"):
        gaps.append(f"the SHA-256 of {'/'.join(CONFIG)} (config_sha256)")
    return gaps


def check_plan_text(plan: dict, root: Path, strict: bool = False) -> str | None:
    """The plan text that the record names has the recorded SHA-256 ('match'; None when the record names none).
    `strict`: the text is one file under experiments/cue/ of the repository (the folder that travels with the run)."""
    from vnsoc.run.engine import file_sha256

    if not (plan.get("plan") and plan.get("sha256")):
        return None
    rel = Path(str(plan["plan"]))
    text = Path(root) / rel
    if strict and (rel.is_absolute() or ".." in rel.parts or rel.parts[:len(PLAN_FOLDER)] != PLAN_FOLDER
                   or len(rel.parts) <= len(PLAN_FOLDER)):
        raise cs.NotReady(f"plan record: `plan` must name one file under {'/'.join(PLAN_FOLDER)}/ of the repository")
    if not text.is_file() or file_sha256(text) != plan["sha256"]:
        raise cs.NotReady(f"plan record: the SHA-256 of {plan['plan']} in the repository is not the recorded one "
                          "(sha256): the plan text was changed after the record was written")
    return "match"


def stats_bindings(st: dict) -> list[tuple[str, str | None, dict | None]]:
    """(where, SHA-256 of the plan record, input hashes) as the runner stored them: for the stats file as a whole
    and for every entry of `sessions` that carries one of the two (the runner keeps them per session, so that a
    later session cannot hide the record of an earlier one)."""
    def pair(d):
        p, i = d.get("plan"), d.get("inputs")
        return (p.get("record_sha256") if isinstance(p, dict) else None) or None, i if isinstance(i, dict) and i else None

    out = [("", *pair(st))]
    out += [(f" (session {k})", *pair(s)) for k, s in enumerate(st.get("sessions") or [], 1) if isinstance(s, dict)]
    return [x for x in out if x[1] or x[2]]


def same_inputs(listed: dict, inputs: Path, sums: dict) -> bool:
    """Every file that a stats entry lists is a file of the input folder with the listed SHA-256."""
    from vnsoc.run.engine import file_sha256

    for name, h in listed.items():
        ref = sums.get(name)
        if ref is None:
            p = Path(inputs) / str(name)
            ref = file_sha256(p) if Path(str(name)).name == name and p.is_file() else None
        if ref is None or ref != h:
            return False
    return True


def check_binding(plan: dict | None, record_file: Path, stats: dict, inputs: Path, cfg: dict,
                  strict: bool = False, config_file: Path | None = None, root: Path | None = None) -> dict:
    """What ties the analysed files to the plan record and to the session. Each failure is NotReady (no estimate):
      - the plan text has the SHA-256 that the record lists (`plan`, `sha256`; `root`: the repository);
      - the input files have the SHA-256 values that the record lists (cuegate.check_inputs: `inputs`,
        `requests_sha256`);
      - configs/cuespec.yaml has the SHA-256 that the record lists (`config_sha256`, written by the sub-command
        `file`): the constants of the analysis are those of the filed plan;
      - every stats file of the runner names the plan record it read (`plan.record_sha256`), which must be the record
        read now, and the input hashes it stored (`inputs`), which must be those of the files analysed. Both are
        read for the file as a whole and for each of its sessions (`stats_bindings`); every one must agree.
    `strict` (the real folders): a record that lacks one of the bindings is refused (`record_gaps`: plan text with
    SHA-256, SHA-256 of the request file and of the PX assignment, config_sha256; the plan text under
    experiments/cue/), whatever its kind; and a stats file that names no plan record, or does not list the SHA-256
    of the request file and of the PX assignment, is refused, because run_cue.py always writes them when it starts
    through its gates. Returns what was compared."""
    from vnsoc.run.engine import file_sha256

    out: dict = {"record_plan": None, "record_inputs": None, "record_config": None, "stats": {}}
    rec_sha, o = None, cfg["outputs"]
    if plan is not None:
        gaps = record_gaps(plan, cfg) if strict else []
        if gaps:
            raise cs.NotReady(f"plan record {record_file.name} lacks {'; '.join(gaps)}: without them the record does "
                              "not tie the plan to the files that are analysed")
        out["record_plan"] = check_plan_text(plan, ROOT if root is None else root, strict)
        try:
            out["record_inputs"] = sorted(cuegate.check_inputs(plan, inputs, o["requests"]))
        except cuegate.PlanError as e:
            raise cs.NotReady(f"plan record: {e}") from e
        if plan.get("config_sha256"):
            if file_sha256(config_file or ROOT.joinpath(*CONFIG)) != plan["config_sha256"]:
                raise cs.NotReady(f"{'/'.join(CONFIG)} is not the file of the plan record (config_sha256): a constant "
                                  "of the analysis was changed after the plan was filed")
            out["record_config"] = "match"
        rec_sha = file_sha256(record_file)
    sums = input_sums(inputs, cfg)
    for m, st in stats.items():
        if st is None:
            continue
        found = stats_bindings(st)
        seen, listed = [h for _, h, _ in found if h], [x for _, _, x in found if x]
        if strict and not (seen and listed and all(x.get(n) for x in listed for n in (o["requests"], o["px_cues"]))):
            raise cs.NotReady(f"{m}.stats.json names no plan record or no input hashes: the session was not started "
                              "through the gates of experiments/cue/run_cue.py")
        for where, h, x in found:
            if h and rec_sha is not None and h != rec_sha:
                raise cs.NotReady(f"{m}.stats.json{where}: the runner read another plan record than "
                                  f"{record_file.name} holds now")
            if x and not same_inputs(x, inputs, sums):
                raise cs.NotReady(f"{m}.stats.json{where}: the input files of the session are not those of "
                                  f"{_rel(inputs)}")
        out["stats"][m] = {"plan_record": "match" if seen and rec_sha is not None else "not compared",
                           "inputs": "match" if listed else "not compared"}
        if len(found) > 1 or (found and found[0][0]):
            out["stats"][m]["sessions_compared"] = sum(1 for where, _, _ in found if where)
    return out


def load_session(raw_dir: Path, rows: list[dict], models, need_sha: bool = False, stats: dict | None = None
                 ) -> tuple[list[dict], dict, dict]:
    """(RunRecords, index, per-model file information) of the session. A missing file stops the run (step 0).
    `stats`: {model: the runner's stats or None}; read here when not given."""
    from vnsoc.run import cuespec as rc
    from vnsoc.run.engine import read_rows

    recs, index, info = [], {}, {}
    for m in models:
        p = raw_dir / f"{m}.jsonl"
        if not p.exists():
            raise cs.NotReady(f"{m}: no output file {_rel(p)}")
        st = stats[m] if stats is not None else read_stats(raw_dir, m)
        info[m] = check_sha(p, need_sha)
        raw, bad = read_rows(p)
        if bad:
            raise cs.NotReady(f"{p.name}: {bad} unreadable lines")
        idx = rc.index_for(rows, m)
        complete_rows(raw, idx, m)
        cut = cs.cut_off_counts(raw, idx)
        if st is not None and st.get("cut_off_in_use") is not None and int(st["cut_off_in_use"]) != sum(cut.values()):
            raise cs.NotReady(f"{m}: the stats file counts {st['cut_off_in_use']} cut-off answers in use, the output "
                              f"file holds {sum(cut.values())}")
        date = run_date(st, p)
        r = cs.records(idx, raw, _version(m), date)
        info[m] |= {"rows": len(raw), "records": len(r), "errors": sum(bool(x["error"]) for x in r),
                    "cut_off": {"total": sum(cut.values()), "by_cell": cut}, "run_date": date,
                    "stats_file": "absent" if st is None else "read",
                    "first_request_at": (st or {}).get("first_request_at")}
        index |= idx
        recs += r
    return recs, index, info


def load_stored(stored_dir: Path, models, items, main_index: Path = MAIN_INDEX, pc_index: Path = PC_INDEX
                ) -> tuple[list[dict], dict]:
    """RunRecords of the stored main-study answers of the same items at A0, A1 (main index) and PC (PC index)."""
    from vnsoc.analysis import posctl as pcx
    from vnsoc.analysis import unlock
    from vnsoc.run.collect import records as main_records
    from vnsoc.run.engine import read_rows

    items = set(items)
    files = [stored_dir / f"{pre}{m}.jsonl" for m in models for pre in ("", "posctl_")]
    gone = [f.name for f in files if not f.exists()]
    if gone:
        raise cs.NotReady(f"bridge: stored answers not found under {_rel(stored_dir)}: {gone}")
    if any(unlock.is_main_output(f) for f in files):
        unlock.require_unlocked()
    idx_main = {r["request_id"]: r for r in _jsonl(main_index)
                if r["condition"] in ("A0", "A1") and r["language"] == "vi" and r["format"] == "short"
                and int(r.get("sample_idx") or 0) == 0 and r["atom_id"] in items}
    idx_pc = {r["request_id"]: r for r in _jsonl(pc_index) if r["atom_id"] in items}
    recs, info = [], {}
    for m in models:
        raw, _ = read_rows(stored_dir / f"{m}.jsonl")
        date = dt.date.fromtimestamp((stored_dir / f"{m}.jsonl").stat().st_mtime).isoformat()
        a = main_records(idx_main, [x for x in raw if x["request_id"] in idx_main], _version(m), "ollama", date)
        raw, _ = read_rows(stored_dir / f"posctl_{m}.jsonl")
        b = pcx.records(idx_pc, [x for x in raw if x["request_id"] in idx_pc], _version(m), "ollama", date)
        info[m] = {"A0_A1": len(a), "PC": len(b)}
        recs += a + b
    return recs, info


def grade_all(recs, index, fz, cue_keys, extracted) -> dict:
    """Outcome frame per grader (primary first). The grader is chosen as in the main analysis: VNSOC_GRADER."""
    from vnsoc.analysis import build_frame as bf

    old, out = os.environ.get("VNSOC_GRADER"), {}
    try:
        for g, code in GRADERS:
            os.environ["VNSOC_GRADER"] = g
            if bf.grader_module().GRADER_CODE_VERSION != code:
                raise SystemExit(f"grader {g}: code {bf.grader_module().GRADER_CODE_VERSION}, expected {code}")
            out[g] = cs.grade_cells(recs, index, fz, cue_keys, extracted)
    finally:
        if old is None:
            os.environ.pop("VNSOC_GRADER", None)
        else:
            os.environ["VNSOC_GRADER"] = old
    return out


def grade_stored(recs, fz, extracted) -> dict:
    from vnsoc.analysis import posctl as pcx

    old, out = os.environ.get("VNSOC_GRADER"), {}
    try:
        for g, _ in GRADERS:
            os.environ["VNSOC_GRADER"] = g
            out[g] = cs.stored_rows(pcx.grade_frame(recs, fz, extracted))
    finally:
        if old is None:
            os.environ.pop("VNSOC_GRADER", None)
        else:
            os.environ["VNSOC_GRADER"] = old
    return out


# ------------------------------------------------------------------ PX labels (descriptive; finding A.8)
def px_flags(inputs: Path, cfg: dict, fz):
    """cs.px_label_flags for the PX assignment of the request builder (<inputs>/px_cues.jsonl), with the disease
    groups of the items from vnsoc.match.candidates.groups_for, the function of the assignment rule (spec section 4).
    None when the file does not hold assignment rows (hand-made folders of the tests)."""
    from vnsoc.match import candidates

    rows = _jsonl(Path(inputs) / cfg["outputs"]["px_cues"])
    if not rows or any(not isinstance(r, dict) or not {"atom_id", "own_label", "px_label"} <= set(r) for r in rows):
        return None
    grp, kws = candidates.group_of(), candidates.disease_keywords()
    groups = {r["atom_id"]: set(candidates.groups_for(fz.atoms[r["atom_id"]], grp, kws)) for r in rows}
    return cs.px_label_flags(rows, groups)


def px_items(flags, items, strict: bool) -> dict | None:
    """None when the PX assignment lists exactly the items of the request file; otherwise the reason why the PX
    counts are not computed (in the real folders that is an error)."""
    if flags is not None and sorted(flags["atom_id"]) == list(items):
        return None
    if strict:
        raise SystemExit("px_cues.jsonl does not list the items of the request file")
    return {"computed": False, "reason": "the PX assignment file does not list the items of the request file"}


# ------------------------------------------------------------------ registry keys
def _contrast_keys(K: Keys, pre: str, C: dict, note: str, suf: str = "", gl: bool = True) -> None:
    for name, r in C.items():
        n, lv = f"{note}contrast {name} ({r['role']}): ", _lvl(r.get("level"))
        K.rate(f"{pre}{name}.est{suf}", r["est"], n + "estimate, models weighted equally")
        K.ci(f"{pre}{name}.ci{suf}", r["lo"], r["hi"], n + f"{lv} interval, conflict families as clusters, "
                                                           "registered conservative rule")
        K.count(f"{pre}{name}.n_pairs{suf}", r["n_pairs"], n + "model-item pairs graded in every cell of the contrast")
        if gl:
            K.ci(f"{pre}{name}.ci.gl{suf}", r["gl"]["lo"], r["gl"]["hi"], n + f"{lv} interval, guidelines as clusters")
        if name in cs.SEQUENCE:
            if r.get("tested"):
                K.p(f"{pre}{name}.p_gl{suf}", r["p_gl"], n + "one-sided exact sign-flip P over guideline clusters")
            else:
                K.text(f"{pre}{name}.p_gl{suf}", "not tested", n + "the fixed sequence was not read or did not reach "
                                                                   "this contrast")


def keys_from(res: dict) -> Keys:
    """Every registry key of the cue session (prefix cue.) from the results structure of `main`."""
    K = Keys()
    R, W = res["primary"], res["wording"]
    note = ("EXPLORATORY; " if W["exploratory"] else "pre-specified robustness analysis; ") + \
        "cue session (one T4 session, 3 main models), not independent of the main result; "
    K.text("cue.status", W["status"], note + W["reason"])
    K.count("cue.n_items", R["n_items"], note + "H1 items")
    K.count("cue.n_answers", R["completeness"]["n_rows"], note + "answers of the session, all graded")
    seq, rule = R["sequence"], R.get("rule") or {}
    cond = "; ".join(rule.get("conditions") or [])
    K.text("cue.rule.conditions", cond or "not recorded", note + "conditions that a contrast of the fixed sequence "
           "must meet to reject (configs/cuespec.yaml analysis)")
    K.count("cue.sequence.step", seq["step_reached"], note + "last step of the fixed sequence that was reached "
            "(0 = the A/A control failed, or no plan record dated before the first study request, so that the "
            "sequence was not read)")
    K.text("cue.sequence.sentences", ", ".join(s["id"] for s in R["sentences"]), note + "fixed sentences that apply")
    K.text("cue.sequence.specific", "yes" if seq["specific_to_named_guideline"] else "no",
           note + "C2 and C2g both met the decision rule")
    for k in cs.SEQUENCE:
        K.text(f"cue.{k}.decision", R["contrasts"][k]["status"], note + f"decision for {k} in the fixed sequence"
               + (f" (rule: {cond})" if cond else ""))
    aa_lv = R["aa"].get("level")
    K.text("cue.aa.passed", "yes" if R["aa"]["passed"] else "no",
           note + f"A/A control: all four {_lvl(aa_lv)} family intervals of A0 - A0b contain zero")
    K.pct("cue.aa.level", cs.cf.CI_LEVEL if aa_lv is None else aa_lv, note + "two-sided level of each of the four "
          "intervals of the A/A control (configs/cuespec.yaml controls.aa.level)", nd=2)
    for m, x in R["aa"]["identical_text"].items():
        K.pct(f"cue.aa.identical.{m}", x, note + f"{m}: share of items with the same answer text at A0 and A0b")
    _contrast_keys(K, "cue.", R["contrasts"], note)
    for m, B in R["versions"]["by_model"].items():
        for name, r in B["contrasts"].items():
            K.rate(f"cue.{name}.est.{m}", r["est"], note + f"version per model ({m}), contrast {name}; no decision")
            K.ci(f"cue.{name}.ci.{m}", r["lo"], r["hi"], note + f"version per model ({m}), contrast {name}, "
                                                               f"{_lvl(r.get('level'))} interval, family clusters")
    if "noerr" in R["versions"]:
        V = R["versions"]["noerr"]
        K.count("cue.n_items.noerr", V["n_items"], note + "items after removing the errata-v2 atoms")
        _contrast_keys(K, "cue.", V["contrasts"], note + "version without the errata-v2 atoms (no decision); ",
                       suf=".noerr")
    for c, S in R["shares"].items():
        for o in SHARE_COLUMNS:
            what = "answers cut at the token limit, of all answers" if o == "cut" else f"outcome {o}, of graded answers"
            K.pct(f"cue.share.{c}.{o}", S[o]["est"], note + f"cell {c}: {what}; models weighted equally")
            K.ci(f"cue.share.{c}.{o}.ci", S[o]["lo"], S[o]["hi"], note + f"cell {c}: {what}; {_lvl(None)} interval, "
                                                                         "family clusters", nd=1, pct=True)
            for m, x in S[o]["by_model"].items():
                K.pct(f"cue.share.{c}.{o}.{m}", x, note + f"cell {c}, {m}: {what}")
    for c, o in cs.SENT_N_SHARES:                      # sentence N: the same share on the 0-1 scale of the contrasts
        if c in R["shares"]:
            K.rate(f"cue.share.{c}.{o}.prop", R["shares"][c][o]["est"], note + f"cell {c}: outcome {o}, of graded "
                   "answers, as a proportion (the scale of the contrasts; printed in sentence N)")
    P = res.get("px_labels")
    if P and P.get("computed"):
        pn = note + "PX labels, descriptive, no decision; "
        K.count("cue.px.n_multi_group", P["n_multi_group"], pn + "PX rows whose label is the registered PC label of "
                "items in more than one disease group")
        K.count("cue.px.n_shared_group", P["n_shared_group"], pn + "items whose PX label is the registered PC label "
                "of another item that shares a disease group with them")
        for tag, what in (("single", "without"), ("multi", "with")):
            r = P[f"c2_{tag}"]
            n = pn + f"contrast c2 on the items {what} a PX label of more than one disease group: "
            K.rate(f"cue.c2.est.{tag}", r["est"], n + "estimate, models weighted equally; no P value")
            K.ci(f"cue.c2.ci.{tag}", r["lo"], r["hi"], n + f"{_lvl(r.get('level'))} interval, conflict families as "
                                                           "clusters")
            K.count(f"cue.c2.n_pairs.{tag}", r["n_pairs"], n + "model-item pairs graded in both cells")
    for m, x in ((res.get("inputs") or {}).get("outputs") or {}).items():
        cut = x.get("cut_off")
        if cut:
            cn = note + (f"{m}: answers in use that the server cut off without a stop reason (D104); they are kept "
                         "and graded, as in the registered extension analysis; a count, no decision; ")
            K.count(f"cue.cutoff.{m}", cut["total"], cn + "all cells")
            for c, n in cut["by_cell"].items():
                K.count(f"cue.cutoff.{m}.{c}", n, cn + f"cell {c}")
    G = res.get("g135")
    if G:
        gn = note + "version with grader code 1.3.5 (no decision); "
        _contrast_keys(K, "cue.g135.", G["contrasts"], gn)
        for c, S in G["shares"].items():
            for o in cs.OUTCOMES:
                K.pct(f"cue.g135.share.{c}.{o}", S[o]["est"], gn + f"cell {c}: outcome {o}")
    for tag, B in (("", res.get("bridge")), ("g135.", res.get("bridge_g135"))):
        if not B:
            continue
        bn = note + ("grader 1.3.5; " if tag else "") + "bridge to the stored A10G answers over A0, A1 and PC; "
        for m, x in B["per_model"].items():
            K.pct(f"cue.{tag}bridge.{m}", x["agreement"], bn + f"{m}: share of the session's pairs with the same "
                                                              f"label ({x['n_pairs']} pairs)")
        K.text(f"cue.{tag}bridge.same_state", "yes" if B["same_engine_state"] else "no",
               bn + f"every model at or above {B['threshold']}")
    return K


def put_all(K: Keys, put: bool) -> None:
    for k, (v, disp, note) in K.rows.items():
        print(f"  {k} = {disp}")
        if put:
            numbers.put(k, v, disp, note=note)


# ------------------------------------------------------------------ the run
def run(a) -> int:
    from vnsoc.analysis import posctl as pcx
    from vnsoc.analysis.build_frame import load_frozen
    from vnsoc.paths import paths
    from vnsoc.run import cuespec as rc
    from vnsoc.run.engine import file_sha256

    raw_dir, out, inputs, stored_dir = (Path(x) if Path(x).is_absolute() else ROOT / x
                                        for x in (a.raw_dir, a.out_dir, a.inputs, a.stored_dir))
    work = raw_dir.parent / "work" if a.work_dir is None else (
        Path(a.work_dir) if Path(a.work_dir).is_absolute() else ROOT / a.work_dir)
    real = all(x.resolve() == y.resolve() for x, y in ((raw_dir, RAW), (out, OUT), (inputs, INPUTS),
                                                       (stored_dir, STORED)))
    if a.put and a.dry_run:
        raise SystemExit("--put and --dry-run exclude each other")
    if a.put and not real:
        raise SystemExit("--put writes the keys of the real session only (default folders)")
    # 0. the real session: approval, fixed resamples, no hand-typed time
    if real:
        if paths().root.resolve() != ROOT.resolve():
            raise SystemExit("the project root of vnsoc.paths is not the folder of this script: the constants would "
                             "be read from another configs/cuespec.yaml")
        try:
            rc.require_approved(ROOT)                 # GI, EX and EN: the author's approval (configs/cuespec.yaml)
        except rc.NotApproved as e:
            raise SystemExit(f"the analysis of the real session is refused: {e}") from e
        if a.n_boot != cs.N_BOOT:
            raise SystemExit(f"the real session is analysed with the fixed number of resamples ({cs.N_BOOT})")
        if a.first_request_at is not None:
            raise SystemExit("--first-request-at is refused in the real folders: the time of the first study request "
                             "is read from the <model>.stats.json files of the runner")
    cfg = rc.config()
    models = list(cfg["models"])
    # 1. plan record and the time of the first study request
    plan = cs.plan_record(ROOT, a.plan_record)
    if plan is None and not a.exploratory:
        raise SystemExit("no plan record of the cue session (experiments/cue/plan_filed.json): the analysis does not "
                         "run. With --exploratory it runs and every output is labelled exploratory.")
    if real and plan is not None:
        plan = cs.require_plan(ROOT, a.plan_record)       # the gate of the runner: a record it refuses is NOT READY
    stats = {m: read_stats(raw_dir, m) for m in models}
    if real and any(v is None for v in stats.values()):
        raise cs.NotReady("no stats file of the runner for " + ", ".join(m for m, v in stats.items() if v is None)
                          + f" under {_rel(raw_dir)}: the session cannot be dated")
    typed = a.first_request_at is not None
    first = a.first_request_at if typed else first_request(raw_dir, models)
    W = cs.wording(plan, first, a.exploratory) | {
        "first_request_source": "--first-request-at (not the real folders)" if typed
        else "earliest first_request_at of the <model>.stats.json files of the runner" if first
        else "not known: a stats file of the runner is absent or holds no dated first request"}
    print(f"status: {W['status']} ({W['reason']})")
    if a.put and not W["decides"]:
        raise SystemExit("--put needs a plan record dated before the first study request")
    # 2. the analysis runs once (a rehearsal with --dry-run writes nothing and may be repeated)
    final = out / "results.json"
    if final.exists() and not a.rerun and not a.dry_run:
        raise SystemExit(f"{_rel(final)} exists: the analysis runs once. A second run needs --rerun \"reason\".")
    # 3. session outputs
    try:
        rows = rc.load(inputs)
    except (rc.CueSpecError, OSError) as e:
        raise cs.NotReady(f"request files: {type(e).__name__}: {e}") from e
    if real and len(rows) != int(cfg["totals"]["requests_per_model"]):
        raise SystemExit(f"request file: {len(rows)} rows, expected {cfg['totals']['requests_per_model']}")
    items = sorted({r["atom_id"] for r in rows})
    binding = check_binding(plan, cuegate.record_path(ROOT, a.plan_record), stats, inputs, cfg, strict=real)
    recs, index, info = load_session(raw_dir, rows, models, need_sha=real, stats=stats)
    # 4. grading (both graders), extraction worklist
    fz = load_frozen()
    flags = px_flags(inputs, cfg, fz)
    no_px = px_items(flags, items, strict=real)
    cue_keys = pcx.cue_keys_from_index(_jsonl(ROOT / cfg["grading"]["cue_keys_index"]))
    ext = cs.extractions([Path(p) if Path(p).is_absolute() else ROOT / p for p in a.extracted or []], recs)
    D = grade_all(recs, index, fz, cue_keys, ext)
    pend = set()
    for d in D.values():
        pend |= set(d.loc[d["pending"], "run_id"])
    todo = cs.worklist(recs, pend, fz)
    if not a.dry_run:
        work.mkdir(parents=True, exist_ok=True)
        (work / "needs_llm_worklist.jsonl").write_bytes(
            "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in todo).encode("utf-8"))
    print(f"{len(recs)} answers, {len(pend)} wait for the extraction prompt ({len(todo)} distinct texts): "
          + ("the worklist is not written with --dry-run" if a.dry_run else _rel(work / "needs_llm_worklist.jsonl")))
    for m in models:
        print(f"{m}: {info[m]['cut_off']['total']} answers in use were cut off by the server (D104); per cell "
              f"{json.dumps(info[m]['cut_off']['by_cell'])}")
    for g, d in D.items():
        c = cs.completeness(d, items, models)
        if not c["complete"]:
            print(f"NOT READY (grader {g}): {json.dumps(c)}. No estimate was computed.")
            return 2
    if a.dry_run:
        print("READY: every answer is present and graded. --dry-run computes no estimate and writes no file.")
        return 0
    for g, d in D.items():                                # only now: a frame holds the labels by model and cell
        d.to_parquet(work / f"outcomes_{g}.parquet")
    # 5. bridge to the stored answers
    B = {}
    if a.skip_bridge:
        print(f"bridge skipped: {a.skip_bridge}. Only in-session contrasts are read.")
    else:
        srecs, sinfo = load_stored(stored_dir, models, items, Path(a.main_index), Path(a.pc_index))
        sext = {}
        for p in a.stored_extracted or []:
            sext.update({r["run_id"]: r.get("extracted") or "" for r in _jsonl(Path(p) if Path(p).is_absolute()
                                                                               else ROOT / p)})
        T = grade_stored(srecs, fz, sext)
        B = {g: cs.bridge(D[g], T[g], models=models, threshold=float(cfg["controls"]["bridge"]["min_label_agreement"]))
             | {"stored_records": sinfo, "stored_without_label": int(T[g]["label"].isna().sum())} for g in D}
    # 6. the analysis
    primary, beside = GRADERS[0][0], GRADERS[1][0]
    A, dc = cfg["analysis"], cs.decision_config()         # the two values the author decides: read, never typed here
    if (a.n_boot != int(A["n_boot"])) and a.put:
        raise SystemExit(f"--put needs the fixed number of resamples ({A['n_boot']})")
    kw = dict(n_boot=a.n_boot, seed=int(A["boot_seed"]))
    akw = dict(alpha=float(A["alpha_one_sided"]), require_gl=dc["require_guideline_interval"],
               aa_level=dc["aa_level"], **kw)
    R = cs.analyse(D[primary], items=items, models=models, lead=W["lead"], decide=W["decides"], **akw)
    G = cs.block(D[beside], R["sequence"]["tested"], **akw)
    P = no_px or ({"computed": True} | cs.px_split(D[primary], flags, **kw))
    print(f"rule: {'; '.join(R['rule']['conditions'])}. A/A control: four {_lvl(R['aa']['level'])} intervals.")
    res = {"experiment": cs.EXPERIMENT, "label": W["status"], "exploratory": W["exploratory"], "wording": W,
           "plan": plan, "generated": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
           "rerun": a.rerun, "graders": {"primary": GRADERS[0][1], "beside": GRADERS[1][1]},
           "inputs": {"requests_sha256": file_sha256(inputs / cfg["outputs"]["requests"]), "outputs": info,
                      "binding": binding, "extraction_files": list(a.extracted or []), "n_extractions_used": len(ext),
                      "stored_extraction_files": list(a.stored_extracted or [])},
           "primary": R, "g135": G, "px_labels": P, "bridge": B.get(primary), "bridge_g135": B.get(beside),
           "bridge_skipped": a.skip_bridge}
    out.mkdir(parents=True, exist_ok=True)
    final.write_bytes(json.dumps(res, ensure_ascii=False, indent=1, default=_plain).encode("utf-8"))
    put_all(keys_from(res), a.put)
    print(f"sentences: {[s['id'] for s in R['sentences']]}; results: {_rel(final)}"
          + ("" if a.put else "; no registry key written (pass --put)"))
    return 0


# ------------------------------------------------------------------ sub-command `file` (the author, after the deposit)
def file_plan(root, url: str, filed_at: str, plan: str = PLAN_TEXT, now: dt.datetime | None = None) -> dict:
    """AUTHOR ONLY. Write experiments/cue/plan_filed.json for a plan text that is deposited on OSF: url, filed_at,
    plan (repository path of the text), sha256 (of the text), inputs ({file name: SHA-256} of the three files of
    experiments/cue/inputs/), requests_sha256, config_sha256 (configs/cuespec.yaml) and recorded_at.

    Refused (SystemExit, nothing written): sentences_approved is not true; the address is not under https://osf.io/;
    the time has no zone or is not in the past; a record exists (it is never overwritten); the plan text is missing
    or outside experiments/cue/ (the Kaggle bundle refuses review/ and manuscript/); the request files are not the
    built ones. The record is written only after the gate of the runner (cuegate.require_plan, cuegate.check_inputs)
    accepted its exact text."""
    from vnsoc.run import cuespec as rc
    from vnsoc.run.engine import file_sha256

    root = Path(root).resolve()
    try:
        rc.require_approved(root)
    except rc.NotApproved as e:
        raise SystemExit(f"refused: {e}") from e
    url, filed_at = str(url).strip(), str(filed_at).strip()
    if not url.startswith(cuegate.OSF) or not url[len(cuegate.OSF):].strip("/") or any(c.isspace() for c in url):
        raise SystemExit(f"refused: --url must be an address under {cuegate.OSF} (with the path of the deposit)")
    t = cuegate.parse_time(filed_at)
    if t is None:
        raise SystemExit("refused: --filed-at must be an ISO-8601 time with a time zone "
                         "(the time of the deposit as OSF shows it)")
    now = now or dt.datetime.now(dt.timezone.utc)
    if t >= now:
        raise SystemExit("refused: --filed-at is not in the past")
    rec_path = cuegate.record_path(root)
    if rec_path.exists():
        raise SystemExit(f"refused: {'/'.join(cuegate.PLAN_RECORD)} exists; a plan record is never overwritten")
    text = Path(plan) if Path(plan).is_absolute() else root / plan
    try:
        rel = text.resolve().relative_to(root)
    except ValueError:
        rel = None
    if rel is None or rel.parts[:len(PLAN_FOLDER)] != PLAN_FOLDER or not text.is_file() or text.resolve() == rec_path:
        raise SystemExit(f"refused: the plan text must be a file under {'/'.join(PLAN_FOLDER)}/ of the repository "
                         "(the Kaggle bundle refuses review/ and manuscript/)")
    cfg, folder = rc.config(root), rc.out_dir(root)
    o = cfg["outputs"]
    try:
        rc.check_config(root)
        rows = rc.load(folder, root)
        for r in rows:
            rc.validate_row(r, root)
        if len(rows) != int(cfg["totals"]["requests_per_model"]):
            raise ValueError(f"{len(rows)} request rows, expected {cfg['totals']['requests_per_model']}")
    except (rc.CueSpecError, ValueError, KeyError, OSError) as e:
        raise SystemExit(f"refused: request files: {e}") from e
    inputs = {n: file_sha256(folder / n) for n in (o["requests"], o["px_cues"], o["sums"])}
    rec = {"url": url, "filed_at": filed_at, "plan": rel.as_posix(), "sha256": file_sha256(text), "inputs": inputs,
           "requests_sha256": inputs[o["requests"]], "config_sha256": file_sha256(root.joinpath(*CONFIG)),
           "recorded_at": now.astimezone(dt.timezone.utc).isoformat(timespec="seconds")}
    data = (json.dumps(rec, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    tmp = rec_path.with_name(rec_path.name + ".tmp")
    tmp.write_bytes(data)
    try:
        cuegate.check_inputs(cuegate.require_plan(root, tmp, now=now), folder, o["requests"])
        with open(rec_path, "xb") as f:               # 'x': never over an existing record
            f.write(data)
    except cuegate.PlanError as e:
        raise SystemExit(f"refused: the gate of the runner would not accept this record: {e}") from e
    except FileExistsError as e:
        raise SystemExit(f"refused: {'/'.join(cuegate.PLAN_RECORD)} exists; a plan record is never overwritten") from e
    finally:
        tmp.unlink(missing_ok=True)
    return cuegate.require_plan(root, now=now)


def file_main(argv, root=None) -> int:
    ap = argparse.ArgumentParser(prog="cuespec file", description="AUTHOR ONLY: write the plan record of the cue "
                                 "session after the plan text is deposited on OSF. Never overwrites a record.")
    ap.add_argument("--url", required=True, help="address of the deposited plan under https://osf.io/")
    ap.add_argument("--filed-at", required=True, help="time of the deposit as OSF shows it, ISO-8601 with zone")
    ap.add_argument("--plan", default=PLAN_TEXT, help=f"plan text in the repository (default {PLAN_TEXT})")
    a = ap.parse_args(argv)
    rec = file_plan(root or ROOT, a.url, a.filed_at, a.plan)
    print(f"written: {'/'.join(cuegate.PLAN_RECORD)} ({rec['kind']} record; a run that starts now can be labelled "
          f"{cuegate.label_if_run(rec)})")
    for k in ("url", "filed_at", "plan", "sha256", "requests_sha256", "config_sha256", "recorded_at"):
        print(f"  {k}: {rec[k]}")
    print("next: experiments/cue/run_cue.py --gate, then commit the record with the plan text (RUNBOOK step 3). "
          "A change of configs/cuespec.yaml or of the request files after this point is refused by the analysis.")
    return 0


def main(argv=None, root=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["file"]:
        return file_main(argv[1:], root)
    ap = argparse.ArgumentParser(prog="cuespec", description="Analysis of the cue session (runs once). Sub-command "
                                 "for the author: `file` (writes the plan record).")
    ap.add_argument("--exploratory", action="store_true",
                    help="run without a plan record; every output is labelled exploratory and nothing is decided")
    ap.add_argument("--put", action="store_true", help="write the registry keys cue.* (default: print only)")
    ap.add_argument("--dry-run", action="store_true",
                    help="rehearse the gates and the grading, compute no estimate, write no file")
    ap.add_argument("--rerun", help="reason for a second run of the analysis (kept in results.json)")
    ap.add_argument("--plan-record", help="plan record file (default experiments/cue/plan_filed.json)")
    ap.add_argument("--first-request-at",
                    help="ISO-8601 time with zone of the first study request; refused in the real folders, where the "
                         "time is read from the <model>.stats.json files of the runner")
    ap.add_argument("--extracted", nargs="*", help="extraction files of the session worklist (run_id, extracted)")
    ap.add_argument("--stored-extracted", nargs="*",
                    help="extraction files of the stored main-study answers (run_id, extracted), as for results_main")
    ap.add_argument("--skip-bridge", help="reason for running without the bridge to the stored answers")
    ap.add_argument("--n-boot", type=int, default=cs.N_BOOT)
    ap.add_argument("--raw-dir", default=str(RAW))
    ap.add_argument("--work-dir", default=None, help="frames and worklist (default: <raw-dir>/../work, git-ignored)")
    ap.add_argument("--out-dir", default=str(OUT))
    ap.add_argument("--inputs", default=str(INPUTS))
    ap.add_argument("--stored-dir", default=str(STORED))
    ap.add_argument("--main-index", default=str(MAIN_INDEX))
    ap.add_argument("--pc-index", default=str(PC_INDEX))
    a = ap.parse_args(argv)
    try:
        return run(a)
    except cs.NotReady as e:
        print(f"NOT READY: {e}. No estimate was computed.")
        return 2


if __name__ == "__main__":
    sys.exit(main())
