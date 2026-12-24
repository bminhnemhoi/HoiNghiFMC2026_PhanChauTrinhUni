"""Cue session (experiment id `cue`): baseline and specificity of the foreign-cue positive control (review concern M6)
and one explicit exclusion instruction. Fixed design: review/method_upgrade_2026-12-23/cue_session_spec.md; constants:
configs/cuespec.yaml (mirrored below; tests/test_cuespec_analysis.py fails if they drift apart). Two values are NOT
mirrored but read from that file at run time (`decision_config`), because the author decides them before the plan is
filed: analysis.require_guideline_interval and controls.aa.level. Requests: vnsoc.run.cuespec. Plan record:
vnsoc.run.cuegate (one reader for the runner and the analysis). Driver: scripts/analysis/cuespec.py (the caller of
numbers.put for the keys of the session; scripts/analysis/cuespec_design_sim.py writes the keys cue.design.*).

Everything here is a robustness analysis on the items and models of the main study. It is not independent of the main
result and it changes no registered hypothesis.

Cells (case-sensitive; 'EN' is a cell, 'en' a language): A0, A1, MD, PC, PX, GI, EX, EN and the duplicate block A0b.
Per answer (frozen grader through build_frame, exactly as the main analysis; analysis.extension.outcomes):
  cued     analysis.posctl.cued, unchanged: label 3 or 4 and the item's own PC record among the matched sources
  moh      label 1 or 2          foreign  label 4          novalue  label 6          value  label 1 to 5

Estimator of a contrast (spec section 7). Pairs = (model, item) graded in every cell of the contrast; d = the signed
sum of the outcomes; w = 1 / (M n_m), M models, n_m pairs of model m;
  est      sum(w d) / sum(w)
  CI_fam   confirmatory.cluster_interval on the per-family sums [sum w, sum w d] (registered 'conservative' rule)
  CI_gl    the same with guideline clusters
  P_gl     exact one-sided sign-flip test over the per-guideline values v_g = sum(w d) / sum(w)
           (confirmatory.sign_flip_exact: zero clusters dropped, all 2^K sign vectors; above K = 24 a Monte Carlo of
           100,000 flips, which cannot happen with 23 guidelines)
  rejects  P_gl < 0.025 AND lower limit of CI_fam > 0 AND, when configs/cuespec.yaml says
           analysis.require_guideline_interval: true, lower limit of CI_gl > 0 (with false: the first two conditions)

Decision sequence (`analyse`): the sequence is read only under a plan record dated before the first study request
(`wording`, key `decides`); otherwise every contrast is an estimate. Step 0 the session must be complete and the A/A
control must pass (four intervals, each at the level controls.aa.level of the config); step 1 the gate
C1 = cued(PC) - cued(A0); step 2, only if C1 rejects, C2 = cued(PC) - cued(PX) and C2g = cued(PC) - cued(GI); the
sentence 'specific to the named guideline' needs BOTH. P_gl is never computed for a contrast that is not tested.
EX and EN are exploratory (estimates and intervals, no test). Versions (without the errata atoms, guideline clusters,
grader 1.3.5, per model) change no decision.

The last section is the design simulation (structure of the H1 atoms only; no model output).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
from collections.abc import Callable, Iterable, Mapping, Sequence
from pathlib import Path

import numpy as np
import pandas as pd

from vnsoc.analysis import confirmatory as cf
from vnsoc.run import cuegate

# ------------------------------------------------------------------ fixed constants (configs/cuespec.yaml)
EXPERIMENT = "cue"
MODELS = ("qwen3_8b", "sailor2_8b", "vistral_7b")
MAIN_CELLS = ("A0", "A1", "MD", "PC", "PX", "GI", "EX", "EN")
DUP = "A0b"
CELLS = MAIN_CELLS + (DUP,)
OUTCOMES = ("cued", "moh", "foreign", "novalue")
ALPHA = 0.025
N_BOOT = cf.N_BOOT
BOOT_SEED = cf.BOOT_SEED
RULE = cf.PRIMARY_RULE
EXACT_MAX_K = 24                 # confirmatory.sign_flip_exact enumerates up to this number of non-zero clusters
MC_FLIPS = 100_000
MC_SEED = 20261001
BRIDGE_CELLS = ("A0", "A1", "PC")
BRIDGE_MIN = 0.90
PLAN_RECORD = cuegate.PLAN_RECORD
OSF = cuegate.OSF
# The two levels the config may name for each of the four A/A intervals (controls.aa.level): the level of every other
# interval, or that level with the error split over the four outcomes (0.9875: at most 0.05 together).
AA_LEVELS = (cf.CI_LEVEL, 1 - (1 - cf.CI_LEVEL) / len(OUTCOMES))


class NotReady(RuntimeError):
    """Step 0 of the sequence: the session is not complete (or not verified), so no contrast is computed."""


def decision_config(root=None) -> dict:
    """The two design values that the author decides before the plan is filed. They are read from
    configs/cuespec.yaml on every call and never copied into the code, so the other option is a change of one line of
    the config:
      require_guideline_interval  analysis.require_guideline_interval: true = a contrast rejects only if the lower
                                  limit of the guideline-cluster interval is above zero as well; false = the
                                  two-condition rule (sign-flip P and family-cluster interval)
      aa_level                    controls.aa.level: two-sided level of each of the four A/A intervals (one of
                                  AA_LEVELS)"""
    from vnsoc.run import cuespec as rc

    cfg = rc.config(root)
    flag, level = cfg["analysis"].get("require_guideline_interval"), cfg["controls"]["aa"].get("level")
    if not isinstance(flag, bool):
        raise ValueError("configs/cuespec.yaml analysis.require_guideline_interval must be true or false")
    if isinstance(level, bool) or not isinstance(level, (int, float)) \
            or not any(abs(float(level) - x) < 1e-12 for x in AA_LEVELS):
        raise ValueError(f"configs/cuespec.yaml controls.aa.level must be one of {AA_LEVELS}, not {level!r}")
    return {"require_guideline_interval": flag, "aa_level": float(level)}


def rule_conditions(require_gl: bool) -> list[str]:
    """The conditions of a rejection, in words (for notes and the results file; no number of a result)."""
    out = ["one-sided exact sign-flip P over guideline clusters below alpha",
           "lower limit of the family-cluster interval above zero"]
    return out + ["lower limit of the guideline-cluster interval above zero"] if require_gl else out


# ------------------------------------------------------------------ contrasts
def _c(x: str, y: str, o: str) -> tuple:
    return ((+1, x, o), (-1, y, o))


SEQUENCE = ("c1", "c2", "c2g")
EX_AGAINST = {"ex_a1": "A1", "ex_a0": "A0", "ex_en": "EN"}        # names are written out: a cell code is never lower-cased
EX_OUTCOMES = ("moh", "foreign", "novalue")
CONTRASTS: dict[str, dict] = {
    "c1": {"terms": _c("PC", "A0", "cued"), "role": "sequence"},
    "c2": {"terms": _c("PC", "PX", "cued"), "role": "sequence"},
    "c2g": {"terms": _c("PC", "GI", "cued"), "role": "sequence"},
    "c2v": {"terms": _c("PC", "PX", "cued"), "role": "descriptive", "both_value": True},
    "px_a0": {"terms": _c("PX", "A0", "cued"), "role": "descriptive"},
    "e3m": {"terms": _c("PC", "A0", "cued") + ((-1, "MD", "moh"), (+1, "A0", "moh")), "role": "descriptive"},
    **{f"aa.{o}": {"terms": _c("A0", DUP, o), "role": "control"} for o in OUTCOMES},
    **{f"{k}.{o}": {"terms": _c("EX", y, o), "role": "exploratory"} for k, y in EX_AGAINST.items()
       for o in EX_OUTCOMES},
    **{f"gi_a0.{o}": {"terms": _c("GI", "A0", o), "role": "descriptive"} for o in OUTCOMES},
    "md_a1.moh": {"terms": _c("MD", "A1", "moh"), "role": "descriptive"},
    "md_a0.moh": {"terms": _c("MD", "A0", "moh"), "role": "descriptive"},
}

# ------------------------------------------------------------------ fixed sentences (spec section 9)
# The words are those of spec section 9. Two things differ from the text of the spec of 23 December 2026 (finding
# A.11 of cue_analysis_verify.md; the spec has to be updated to match): every placeholder carries the flag `|en`
# (English number format of vnsoc.numbers), and sentence N prints its two shares on the 0-1 scale of the difference
# beside them (keys cue.share.<cell>.novalue.prop) instead of in percent.
LEAD = ("This is a pre-specified robustness analysis on the items and models of the main study, not independent of the "
        "main result.")
LEAD_NO_PLAN = ("This is an exploratory analysis on the items and models of the main study, not independent of the "
                "main result.")
S1 = ("In one T4 session, naming the foreign guideline raised the share of answers with that guideline's value over "
      "no cue ({{cue.c1.est|en}}, 95% CI {{cue.c1.ci|en}}; guideline sign-flip P {{cue.c1.p_gl|en}}).")
F1 = ("Naming the foreign guideline did not raise the share of answers with its value over no cue; the positive "
      "control failed in this session.")
S2 = ("Naming the foreign guideline raised that share more than naming a mismatched foreign guideline, the "
      "registered label of an item from another disease group ({{cue.c2.est|en}}, {{cue.c2.ci|en}}), and more than a "
      "generic reference to international guidelines "
      "({{cue.c2g.est|en}}, {{cue.c2g.ci|en}}); in these three models the effect of the cue was specific to the named "
      "guideline.")
F2 = ("The positive control was not shown to be specific to the named guideline: the contrast with {which} did not "
      "meet the decision rule.")
F2_WHICH = {"c2": "a mismatched named guideline", "c2g": "a generic international cue", "both": "either control cue"}
SENT_N = ("The models gave no value more often under the mismatched cue ({{cue.share.PX.novalue.prop|en}} against "
          "{{cue.share.PC.novalue.prop|en}}); on pairs with a value in both cells the difference was "
          "{{cue.c2v.est|en}} ({{cue.c2v.ci|en}}).")
SENT_N_SHARES = (("PX", "novalue"), ("PC", "novalue"))     # shares that sentence N prints on the 0-1 scale (.prop)
F0 = ("Repeating the no-cue prompt in the same session changed the outcome shares; this session's contrasts are "
      "reported as estimates only.")
SENT_EX = ("With this instruction, in these three models, the share of answers with the MoH value was "
           "{{cue.share.EX.moh|en}} ({{cue.share.A1.moh|en}} under the MoH cue, {{cue.share.A0.moh|en}} with no cue; "
           "{{cue.share.EN.moh|en}} when no foreign body was named); the share with a foreign value was "
           "{{cue.share.EX.foreign|en}}, with no value {{cue.share.EX.novalue|en}}.")
BRIDGE_SAME = ("Label agreement with the stored A10G answers was at or above the threshold for every model: session "
               "levels may be printed beside stored levels. No level is pooled.")
BRIDGE_DIFFERENT = ("Label agreement with the stored A10G answers was below the threshold for at least one model: the "
                    "session is a different engine state and only in-session contrasts are read.")
STATUS_TEXT = {
    "prespecified": "The C1 to C2 sequence is reported as pre-specified with a decision rule: the plan was deposited "
                    "on OSF before the first study request.",
    "exploratory_plan": "The C1 to C2 sequence is reported as exploratory, with a plan fixed in a dated public commit.",
    "exploratory_no_plan": "No plan record exists. Every output of this run is exploratory.",
    "exploratory_late_plan": "The plan record is not shown to be earlier than the first study request. Every output "
                             "of this run is exploratory.",
}
DECIDES = ("prespecified", "exploratory_plan")       # the fixed sequence and its sentences are read
FORBIDDEN_WORDS = ("confirmed", "replicated", "supported")


# ------------------------------------------------------------------ plan record and wording (D8)
def plan_record(root, path=None) -> dict | None:
    """The plan record of the cue session, or None when the file does not exist: vnsoc.run.cuegate.plan_record, the
    ONE reader of the runner and of the analysis (an OSF deposit: 'url' under https://osf.io/ and 'filed_at'; a public
    commit: 'commit' and 'committed_at'; with 'plan' and 'sha256' the plan text in the repository must have that
    SHA-256). A record that the gate refuses is NotReady here."""
    try:
        return cuegate.plan_record(root, path)
    except cuegate.PlanError as e:
        raise NotReady(str(e)) from e


def require_plan(root, path=None, now: dt.datetime | None = None) -> dict:
    """The plan record as the gate of the runner accepts it before a study request: vnsoc.run.cuegate.require_plan,
    the ONE gate of the runner and of the analysis (the contract of the plan record is checked in one place). No
    record, or a record that the gate refuses, is NotReady here. The driver calls it in the real folders, and before
    the sub-command `file` writes a record."""
    try:
        return cuegate.require_plan(root, path, now=now)
    except cuegate.PlanError as e:
        raise NotReady(str(e)) from e


def _time(s) -> dt.datetime | None:
    """An ISO-8601 time WITH a zone, else None (cuegate.parse_time: without a zone two times cannot be ordered)."""
    return None if s is None else cuegate.parse_time(s)


def wording(plan: Mapping | None, first_request_at: str | None = None, exploratory: bool = False) -> dict:
    """D8. The time of the plan record ('filed_at' of an OSF deposit, 'committed_at' of a commit) must be shown to be
    EARLIER than the first study request (both ISO-8601 with a time zone). Then an OSF deposit is 'prespecified' and a
    commit (or any record under the --exploratory switch) is 'exploratory_plan': the fixed sequence is read
    (`decides`). A record that is later than the first request, or whose time or first-request time is not given, is
    'exploratory_late_plan'; no record is 'exploratory_no_plan'. In those two cases nothing is decided: the lead is
    LEAD_NO_PLAN and every contrast is an estimate."""
    if plan is None:
        status, why = "exploratory_no_plan", "no plan record"
    else:
        osf = plan.get("kind") == "osf"
        a, b = _time(plan.get("filed_at") if osf else plan.get("committed_at")), _time(first_request_at)
        if a is None or b is None:
            status = "exploratory_late_plan"
            why = "the time of the plan record or of the first study request is not given"
        elif not a < b:
            status, why = "exploratory_late_plan", "the plan record is not earlier than the first study request"
        elif exploratory:
            status, why = "exploratory_plan", "run with --exploratory"
        elif not osf:
            status, why = "exploratory_plan", "the plan record is a commit, not an OSF deposit"
        else:
            status, why = "prespecified", "OSF deposit before the first study request"
    return {"status": status, "reason": why, "text": STATUS_TEXT[status], "decides": status in DECIDES,
            "lead": LEAD if status in DECIDES else LEAD_NO_PLAN,
            "exploratory": status != "prespecified",
            "filed_at": (plan or {}).get("filed_at"), "committed_at": (plan or {}).get("committed_at"),
            "first_request_at": first_request_at}


# ------------------------------------------------------------------ raw rows -> graded outcomes
def cell_of(index: Mapping[str, Mapping], run_id: str) -> str:
    """Cell of a record: the second-last part of the per-model request id built by vnsoc.run.cuespec.requests_for
    (prompts.request_id(question_id, cell, model_key, 0)); it must agree with the index when the index names it."""
    from vnsoc.run.prompts import parse_request_id

    rid = run_id.rsplit("#", 1)[0]
    cell = parse_request_id(rid)[1]
    named = (index.get(rid) or {}).get("cell")
    if cell not in CELLS or (named is not None and named != cell):
        raise ValueError(f"{rid}: cell {cell!r} is not a cell of the cue session (index says {named!r})")
    return cell


def records(index: Mapping[str, Mapping], raw_rows: list[dict], model_version: str, date: str,
            backend: str = "ollama") -> list[dict]:
    """RunRecords of session rows (run.collect.records). The index holds the condition the grader receives: 'A0' for
    the cells A0 and A0b, the cell code elsewhere. The run-record schema lists A0 to A6 only, so a cued cell is
    validated as A1 and then gets its own name back (as analysis.posctl.records does for PC)."""
    from vnsoc.run.collect import records as _records

    idx = {}
    for rid, m in index.items():
        cell = cell_of(index, rid)
        want = "A0" if cell in ("A0", DUP) else cell
        if m.get("condition") != want:
            raise ValueError(f"{rid}: condition {m.get('condition')!r} is not the grader condition of cell {cell}")
        idx[rid] = dict(m, condition="A0" if want == "A0" else "A1")
    out = _records(idx, raw_rows, model_version, backend, date)
    for r in out:
        r["condition"] = index[r["run_id"].rsplit("#", 1)[0]]["condition"]
    return out


def cut_off(row: Mapping) -> bool:
    """Decision D104: a reply without an error that did not say why it ended (no `done_reason`); a complete reply of
    the server always carries 'stop' or 'length'. The same test as `cut_off` of experiments/cue/run_cue.py (the tests
    compare the two)."""
    from vnsoc.run.engine import is_ok

    return is_ok(row) and not (row.get("done_reason") or [None])[0]


def cut_off_counts(raw_rows: Iterable[Mapping], index: Mapping[str, Mapping]) -> dict[str, int]:
    """{cell: number of answers IN USE that were cut off}, every cell listed. The answer in use of a request is the
    one vnsoc.run.collect.records takes (engine.dedupe: the last row without an error), so a count above zero means
    that the request was still cut off at its last try. A count, never a decision."""
    from vnsoc.run.engine import dedupe

    out = {c: 0 for c in CELLS}
    for r in dedupe(list(raw_rows)):
        if cut_off(r):
            out[cell_of(index, r["request_id"])] += 1
    return out


def clean_output(raw_output) -> str:
    from vnsoc.grade import THINK

    return THINK.sub(" ", raw_output or "").strip()


def opaque_id(question_id: str, raw_output) -> str:
    """Row id of the extraction worklist. It shows neither model nor cell, and the same answer text to the same
    question always gets the same id, so identical answers (A0 and A0b) cannot get different extractions."""
    return "C" + hashlib.sha256(f"cue|{question_id}|{clean_output(raw_output)}".encode()).hexdigest()[:16]


def worklist(recs: Iterable[Mapping], pending_run_ids: Iterable[str], fz) -> list[dict]:
    """Answers that need the registered extraction prompt, one row per distinct (question, answer text), in id order."""
    want = set(pending_run_ids)
    rows = {}
    for r in recs:
        if r["run_id"] in want:
            x = opaque_id(r["question_id"], r.get("raw_output"))
            rows[x] = {"run_id": x, "question": fz.questions[r["question_id"]]["text"],
                       "output": clean_output(r.get("raw_output"))}
    return [rows[k] for k in sorted(rows)]


def extractions(files: Iterable, recs: Iterable[Mapping]) -> dict[str, str]:
    """{run_id: extracted} for the records whose `opaque_id` is in the extraction files (rows run_id, extracted).
    A row that belongs to no record is an error."""
    got: dict[str, str] = {}
    for p in files:
        for x in Path(p).read_text(encoding="utf-8").splitlines():
            if x.strip():
                r = json.loads(x)
                got[r["run_id"]] = r.get("extracted") or ""
    out, used = {}, set()
    for r in recs:
        x = opaque_id(r["question_id"], r.get("raw_output"))
        if x in got:
            out[r["run_id"]] = got[x]
            used.add(x)
    if set(got) - used:
        raise ValueError(f"extraction files: {len(set(got) - used)} row ids belong to no answer of this session")
    return out


def _outcome_rows(frame: pd.DataFrame, fz, cue_keys: Mapping[str, str], cell: Mapping[str, str]) -> pd.DataFrame:
    from vnsoc.analysis import extension as ax

    f = frame.reset_index(drop=True)
    o = ax.outcomes(f, fz, cue_keys)             # resets the index and returns no cell or guideline column
    if len(o) != len(f) or not (o["atom_id"].to_numpy() == f["atom_id"].to_numpy()).all() \
            or not (o["model"].to_numpy() == f["model"].to_numpy()).all():
        raise RuntimeError("analysis.extension.outcomes changed the row order")
    lab = pd.to_numeric(f["label"], errors="coerce")
    err = f["error"].notna() & f["error"].astype(str).ne("") if "error" in f else pd.Series(False, index=f.index)
    return pd.DataFrame({
        "run_id": f["run_id"], "model": f["model"], "atom_id": f["atom_id"], "question_id": f["question_id"],
        "cell": [cell[r] for r in f["run_id"]], "conflict_family": f["conflict_family"], "guideline": f["guideline"],
        "errata": f["errata"].astype(bool) if "errata" in f else False,
        "label": lab, "graded": o["graded"].astype(bool), "error": err.astype(bool),
        "pending": f["needs_llm_pending"].astype("boolean").fillna(False).astype(bool),
        "truncated": o["truncated"].astype(bool), "cued": o["cued"].astype(float), "moh": o["moh"].astype(float),
        "foreign": o["foreign"].astype(float), "novalue": o["abstain"].astype(float),
        "value": lab.between(1, 5).astype(float),
        "text_sha": [hashlib.sha256((t or "").encode()).hexdigest() for t in f["raw_output"]]})


def grade_cells(recs: Iterable[Mapping], index: Mapping[str, Mapping], fz, cue_keys: Mapping[str, str],
                extracted: Mapping[str, str] | None = None, grade_fn: Callable | None = None) -> pd.DataFrame:
    """One row per answer with its cell and outcomes. The frozen grader is the one build_frame.grader_module() selects
    (VNSOC_GRADER, set by the driver before the call). The duplicate block goes through build_frame in a separate call
    (it rejects two greedy records with one model, question and condition) and is then labelled cell A0b. The frame
    holds no answer text, only its SHA-256."""
    from vnsoc.analysis import posctl as pcx

    recs = list(recs)
    cell = {r["run_id"]: cell_of(index, r["run_id"]) for r in recs}
    parts = []
    for dup in (False, True):
        part = [r for r in recs if (cell[r["run_id"]] == DUP) == dup]
        if part:
            parts.append(_outcome_rows(pcx.grade_frame(part, fz, extracted, grade_fn=grade_fn), fz, cue_keys, cell))
    if not parts:
        raise NotReady("no answer of the cue session to grade")
    return pd.concat(parts, ignore_index=True)


def stored_rows(frame: pd.DataFrame) -> pd.DataFrame:
    """Stored main-study answers (A0, A1, PC) after regrading: the columns `bridge` compares."""
    f = frame.reset_index(drop=True)
    return pd.DataFrame({"model": f["model"], "atom_id": f["atom_id"], "cell": f["condition"],
                         "label": pd.to_numeric(f["label"], errors="coerce"),
                         "text_sha": [hashlib.sha256((t or "").encode()).hexdigest() for t in f["raw_output"]]})


# ------------------------------------------------------------------ step 0: completeness
def completeness(d: pd.DataFrame, items: Sequence[str], models: Sequence[str] = MODELS,
                 cells: Sequence[str] = CELLS) -> dict:
    """Every (model, cell, item) once, with a grader label. An answer with a run error or one that still waits for the
    extraction prompt has no label and counts as missing."""
    key = list(zip(d["model"], d["cell"], d["atom_id"]))
    have = set(key)
    want = {(m, c, i) for m in models for c in cells for i in items}
    graded = d["graded"].astype(bool)
    n_err = int(d["error"].astype(bool).sum()) if "error" in d else 0
    n_pend = int(d["pending"].astype(bool).sum()) if "pending" in d else 0
    out = {"n_expected": len(want), "n_rows": int(len(d)), "n_missing": len(want - have),
           "n_unexpected": len(have - want), "n_duplicate": len(key) - len(have), "n_error": n_err,
           "n_pending_extraction": n_pend, "n_without_label": int((~graded).sum())}
    out["complete"] = not (out["n_missing"] or out["n_unexpected"] or out["n_duplicate"] or out["n_without_label"])
    return out


# ------------------------------------------------------------------ estimator
def _ratio(S):
    return S[..., 1] / S[..., 0]


def model_weights(model) -> np.ndarray:
    """w = 1 / (M n_m): M models with at least one pair, n_m pairs of model m (M = 3 in a complete session)."""
    _, inv, counts = np.unique(np.asarray(model, dtype=object), return_inverse=True, return_counts=True)
    return 1.0 / (len(counts) * counts[inv].astype(float))


def cluster_sums(key, w, y) -> np.ndarray:
    """(C, 2) per-cluster sums [sum w, sum w y], clusters in the order of confirmatory._cluster_sums (sorted keys)."""
    t = pd.DataFrame({"cluster": np.asarray(key, dtype=object), "n": w, "z": np.asarray(w) * np.asarray(y)})
    # C-ordered: the column sums inside the registered cluster_interval differ in the last bit between memory layouts,
    # and that function compares floats for equality on a discrete bootstrap distribution (finding A.10)
    return np.ascontiguousarray(cf._cluster_sums(t, ["n", "z"])[1])


def sign_flip(v, *, exact_max: int = EXACT_MAX_K, flips: int = MC_FLIPS, seed: int = MC_SEED) -> dict:
    """One-sided sign-flip P over cluster values (H0: each value is symmetric about 0). Up to `exact_max` non-zero
    clusters: confirmatory.sign_flip_exact (all 2^K sign vectors). Above: `flips` random sign vectors from
    numpy.random.default_rng(seed), P = (1 + #{sum(e v) >= sum(v)}) / (flips + 1); a tie counts as >= with the
    1e-12 tolerance of the exact function."""
    w = np.asarray([x for x in np.asarray(v, dtype=float) if x != 0], dtype=float)
    k = len(w)
    if k <= exact_max:
        return {"p": float(cf.sign_flip_exact(w)), "k": k, "method": "exact"}
    rng = np.random.default_rng(seed)
    obs, hits, left = float(w.sum()), 0, int(flips)
    while left:
        n = min(left, 10_000)
        eps = rng.choice([-1.0, 1.0], size=(n, k))
        hits += int(np.sum(eps @ w >= obs - 1e-12))
        left -= n
    return {"p": (1.0 + hits) / (flips + 1.0), "k": k, "method": "monte_carlo"}


def estimate(model, y, family, guideline, *, test: bool = False, n_boot: int = N_BOOT, seed: int = BOOT_SEED,
             alpha: float = ALPHA, flip: Callable | None = None, level: float = cf.CI_LEVEL,
             require_gl: bool | None = None) -> dict:
    """est, CI_fam, CI_gl and, with test=True, P_gl and the decision `rejects` (module docstring). `family` and
    `guideline` are cluster keys (confirmatory.cluster_key); `flip` replaces `sign_flip` in the design simulation.
    `level`: two-sided level of both intervals (the registered level, except in the A/A control). `require_gl`: the
    third condition of a rejection, lower limit of CI_gl above zero; None = the value of configs/cuespec.yaml
    (`decision_config`). An interval that cannot be computed has no lower limit above zero."""
    y = np.asarray(y, dtype=float)
    out = {"computed": len(y) > 0, "n_pairs": int(len(y)), "n_nonzero": int(np.count_nonzero(y)), "tested": False,
           "p_gl": None, "rejects": None, "level": float(level)}
    if not len(y):
        nan = float("nan")
        return out | {"est": nan, "lo": nan, "hi": nan, "method": "none", "n_clusters": 0,
                      "gl": {"lo": nan, "hi": nan, "method": "none", "n_clusters": 0}}
    w = model_weights(model)
    Mf, Mg = cluster_sums(family, w, y), cluster_sums(guideline, w, y)
    kw = dict(null=0.0, n_boot=n_boot, seed=seed, primary=RULE, level=level)
    r, g = cf.cluster_interval(Mf, _ratio, **kw), cf.cluster_interval(Mg, _ratio, **kw)
    out |= {"est": r["estimate"], "lo": r["lo"], "hi": r["hi"], "method": r["method"], "n_clusters": r["n_clusters"],
            "gl": {"lo": g["lo"], "hi": g["hi"], "method": g["method"], "n_clusters": g["n_clusters"]}}
    if test:
        need_gl = decision_config()["require_guideline_interval"] if require_gl is None else bool(require_gl)
        f = (flip or sign_flip)(Mg[:, 1] / Mg[:, 0])
        parts = {"sign_flip": bool(f["p"] < alpha), "family": bool(r["lo"] > 0), "guideline": bool(g["lo"] > 0)}
        out |= {"tested": True, "p_gl": f["p"], "k_nonzero_guidelines": f["k"], "p_method": f["method"],
                "rule_parts": parts, "require_guideline_interval": need_gl,
                "rejects": bool(parts["sign_flip"] and parts["family"] and (parts["guideline"] or not need_gl))}
    return out


def wide_table(d: pd.DataFrame) -> pd.DataFrame:
    """One row per (model, item), sorted, with a column '<outcome>@<cell>' for every outcome and cell, 'graded@<cell>'
    (0 when the answer is missing or has no label) and the item's conflict family and guideline."""
    if d.duplicated(["model", "atom_id", "cell"]).any():
        raise ValueError("two answers of one model to one item in one cell")
    cols = list(OUTCOMES) + ["value", "graded"]
    x = d.assign(value=d["value"] if "value" in d else 1.0 - d["novalue"].astype(float))
    w = x.set_index(["model", "atom_id", "cell"])[cols].astype(float).unstack("cell")
    w.columns = [f"{o}@{c}" for o, c in w.columns]
    meta = d.drop_duplicates("atom_id").set_index("atom_id")[["conflict_family", "guideline"]]
    return w.sort_index().reset_index().join(meta, on="atom_id")


def pair_frame(d: pd.DataFrame, terms: Sequence[tuple], *, both_value: bool = False) -> pd.DataFrame:
    """(model, item) pairs graded in every cell of `terms` ((sign, cell, outcome), ...) with d = the signed sum;
    both_value keeps the pairs that state a value (label 1 to 5) in every cell. `d`: the outcome frame (one row per
    answer) or its `wide_table`."""
    w = wide_table(d) if "cell" in d.columns else d
    cells = list(dict.fromkeys(c for _, c, _ in terms))
    keep = np.ones(len(w), dtype=bool)
    absent = [c for c in cells if f"graded@{c}" not in w.columns]       # a cell without any answer: no pair
    if absent:
        keep[:] = False
    for c in cells:
        if c in absent:
            continue
        keep &= w[f"graded@{c}"].fillna(0).to_numpy(float) == 1
        if both_value:
            keep &= w[f"value@{c}"].fillna(0).to_numpy(float) == 1
    p = w.loc[keep, ["model", "atom_id", "conflict_family", "guideline"]].copy()
    dv = np.zeros(len(p))
    if not absent:
        for sign, c, o in terms:
            dv += sign * w.loc[keep, f"{o}@{c}"].to_numpy(float)
    return p.assign(d=dv)


def contrast(d: pd.DataFrame, name: str, *, test: bool = False, n_boot: int = N_BOOT, seed: int = BOOT_SEED,
             alpha: float = ALPHA, level: float = cf.CI_LEVEL, require_gl: bool | None = None) -> dict:
    """One named contrast of CONTRASTS on the outcome frame `d` (rows of `grade_cells`) or on its `wide_table`."""
    spec = CONTRASTS[name]
    p = pair_frame(d, spec["terms"], both_value=bool(spec.get("both_value")))
    r = estimate(p["model"].to_numpy(), p["d"].to_numpy(), cf.cluster_key(p, "family"), cf.cluster_key(p, "guideline"),
                 test=test, n_boot=n_boot, seed=seed, alpha=alpha, level=level, require_gl=require_gl)
    return r | {"name": name, "role": spec["role"], "n_items": int(p["atom_id"].nunique()),
                "by_model": {m: float(x) for m, x in p.groupby("model")["d"].mean().items()}}


def _share(rows: pd.DataFrame, y, n_boot: int, seed: int) -> dict:
    y = np.asarray(y, dtype=float)
    if not len(rows):
        return {"est": float("nan"), "lo": float("nan"), "hi": float("nan"), "by_model": {}}
    w = model_weights(rows["model"].to_numpy())
    r = cf.cluster_interval(cluster_sums(cf.cluster_key(rows, "family"), w, y), _ratio, null=0.0, n_boot=n_boot,
                            seed=seed, primary=RULE)
    by = pd.Series(y, index=rows["model"].to_numpy()).groupby(level=0).mean()
    return {"est": r["estimate"], "lo": r["lo"], "hi": r["hi"], "by_model": {m: float(x) for m, x in by.items()}}


def cell_shares(d: pd.DataFrame, *, n_boot: int = N_BOOT, seed: int = BOOT_SEED) -> dict:
    """Per cell: every outcome as a share of the graded answers (models weighted equally; family interval; per model)
    and `cut`, the share of all answers of the cell that stopped at the token limit."""
    out = {}
    for c in CELLS:
        rows = d[d["cell"].eq(c)]
        if not len(rows):
            continue
        g = rows[rows["graded"].astype(bool)]
        out[c] = {"n_rows": int(len(rows)), "n_graded": int(len(g)),
                  **{o: _share(g, g[o], n_boot, seed) for o in OUTCOMES},
                  "cut": _share(rows, rows["truncated"].astype(float), n_boot, seed)}
    return out


# ------------------------------------------------------------------ controls
def _has_zero(r: Mapping) -> bool:
    return bool(np.isfinite(r["lo"]) and np.isfinite(r["hi"]) and r["lo"] <= 0.0 <= r["hi"])


def aa_control(d: pd.DataFrame, *, n_boot: int = N_BOOT, seed: int = BOOT_SEED, level: float | None = None) -> dict:
    """A0 against the duplicate block A0b: per model the share of items with identical answer text, and the four
    paired contrasts. Pass = every family interval contains zero (an interval that cannot be computed fails).
    `level`: two-sided level of each of the four intervals; None = controls.aa.level of configs/cuespec.yaml
    (`decision_config`; finding A.2: at the level of the other intervals four intervals stop a session with nothing
    wrong far more often than one test at that level would)."""
    level = decision_config()["aa_level"] if level is None else float(level)
    w = wide_table(d)
    c = {o: contrast(w, f"aa.{o}", n_boot=n_boot, seed=seed, level=level) for o in OUTCOMES}
    same = {}
    if "text_sha" in d.columns:
        a = d[d["cell"].eq("A0")].set_index(["model", "atom_id"])["text_sha"]
        b = d[d["cell"].eq(DUP)].set_index(["model", "atom_id"])["text_sha"]
        j = pd.concat([a.rename("a"), b.rename("b")], axis=1, join="inner")
        same = {m: float((x["a"] == x["b"]).mean()) for m, x in j.groupby(level=0)}
    return {"contrasts": c, "identical_text": same, "level": level, "passed": all(_has_zero(r) for r in c.values()),
            "outside_zero": [o for o, r in c.items() if not _has_zero(r)]}


def bridge(session: pd.DataFrame, stored: pd.DataFrame, *, models: Sequence[str] = MODELS,
           cells: Sequence[str] = BRIDGE_CELLS, threshold: float = BRIDGE_MIN) -> dict:
    """Per model: share of the SESSION's (item, cell) pairs over A0, A1 and PC whose label equals the label of the
    stored main-study answer (both regraded in this run). Every session pair counts: a pair with a missing label on
    either side, or with no stored row at all, counts as different, and a model with a session pair that has no
    stored row is never at or above the threshold (finding A.7). Any model below `threshold`: a different engine
    state. No level is pooled, whatever the result."""
    cols = ["model", "atom_id", "cell"]
    s = session[session["cell"].isin(cells)][cols + ["label"] + (["text_sha"] if "text_sha" in session else [])]
    t = stored[stored["cell"].isin(cells)][cols + ["label"] + (["text_sha"] if "text_sha" in stored else [])]
    if t.duplicated(cols).any():
        raise ValueError("bridge: two stored answers of one model to one item in one cell")
    j = s.merge(t, on=cols, how="left", suffixes=("_s", "_t"), indicator="_side")   # every session pair counts
    j["same"] = j["label_s"].notna() & j["label_t"].notna() & (j["label_s"] == j["label_t"])
    per = {}
    for m in models:
        x = j[j["model"].eq(m)]
        n = int(len(x))
        r = {"n_pairs": n, "n_same": int(x["same"].sum()), "agreement": float(x["same"].mean()) if n else None,
             "n_session_only": int(x["_side"].eq("left_only").sum()),
             "n_stored_only": int((t["model"].eq(m)).sum()) - int(x["_side"].eq("both").sum()),
             "by_cell": {c: float(y["same"].mean()) for c, y in x.groupby("cell")}}
        if n and "text_sha_s" in x and "text_sha_t" in x:
            r["identical_text"] = float((x["text_sha_s"] == x["text_sha_t"]).mean())
        r["at_or_above_threshold"] = bool(n and r["n_session_only"] == 0 and r["agreement"] >= threshold)
        per[m] = r
    same = all(r["at_or_above_threshold"] for r in per.values())
    return {"per_model": per, "threshold": threshold, "cells": list(cells), "same_engine_state": same,
            "pooled_with_stored_levels": False, "reading": BRIDGE_SAME if same else BRIDGE_DIFFERENT}


# ------------------------------------------------------------------ the whole analysis
def block(d: pd.DataFrame, tested: Iterable[str] = (), *, shares: bool = True, n_boot: int = N_BOOT,
          seed: int = BOOT_SEED, alpha: float = ALPHA, require_gl: bool | None = None,
          aa_level: float | None = None) -> dict:
    """Every contrast (P_gl only for the names in `tested`) and the cell shares of one frame. Used for the versions:
    they change no decision, so a version never tests a contrast that the primary sequence did not test. The A/A
    contrasts get the level of the A/A control, as in the primary analysis (`aa_control`)."""
    tested, w = set(tested), wide_table(d)
    if aa_level is None:
        aa_level = decision_config()["aa_level"]
    out = {"n_items": int(d["atom_id"].nunique()), "models": sorted(d["model"].unique().tolist()),
           "contrasts": {k: contrast(w, k, test=k in tested, n_boot=n_boot, seed=seed, alpha=alpha,
                                     require_gl=require_gl, level=aa_level if k.startswith("aa.") else cf.CI_LEVEL)
                         for k in CONTRASTS}}
    if shares:
        out["shares"] = cell_shares(d, n_boot=n_boot, seed=seed)
    return out


def px_label_flags(px_rows: Sequence[Mapping], groups: Mapping[str, set]) -> pd.DataFrame:
    """One row per item of the PX assignment (rows of experiments/cue/inputs/px_cues.jsonl). `multi_group`: the PX
    label is the registered PC label of items in more than one disease group. `shared_group`: the PX label is the
    registered PC label of another item that shares a disease group with the item. `groups`: atom_id -> set of
    disease groups (vnsoc.match.candidates.groups_for). Descriptive (finding A.8): no decision reads these flags."""
    own = {r["atom_id"]: r["own_label"] for r in px_rows}
    span: dict[str, set] = {}
    for a, lab in own.items():
        span.setdefault(lab, set()).update(groups[a])
    rows = []
    for r in px_rows:
        i, px = r["atom_id"], r["px_label"]
        rows.append({"atom_id": i, "multi_group": len(span.get(px, ())) > 1,
                     "shared_group": any(k != i and lab == px and bool(groups[k] & groups[i])
                                         for k, lab in own.items())})
    return pd.DataFrame(rows, columns=["atom_id", "multi_group", "shared_group"])


def px_split(d: pd.DataFrame, flags: pd.DataFrame, *, n_boot: int = N_BOOT, seed: int = BOOT_SEED) -> dict:
    """The two counts of the PX labels and C2 on the items without and with a `multi_group` PX label. Descriptive:
    estimate and intervals only, no P value and no decision (the contrast is never tested here)."""
    multi = set(flags.loc[flags["multi_group"].astype(bool), "atom_id"])
    kw = dict(n_boot=n_boot, seed=seed)
    return {"n_rows": int(len(flags)), "n_multi_group": int(flags["multi_group"].astype(bool).sum()),
            "n_shared_group": int(flags["shared_group"].astype(bool).sum()),
            "c2_single": contrast(d[~d["atom_id"].isin(multi)], "c2", **kw),
            "c2_multi": contrast(d[d["atom_id"].isin(multi)], "c2", **kw)}


def sentences(seq: Mapping, shares: Mapping, lead: str = LEAD) -> list[dict]:  # noqa: C901
    """The fixed sentences that apply (spec section 9), in order. Numbers stay registry placeholders. Without a plan
    record dated before the first study request (`decides` false) no sentence of the sequence applies."""
    out = [{"id": "LEAD", "text": lead}]
    if not seq.get("decides", True):
        pass                                          # estimates only: no sentence of the sequence
    elif not seq["aa_passed"]:
        out.append({"id": "F0", "text": F0})
    elif not seq["c1_rejects"]:
        out.append({"id": "F1", "text": F1})
    else:
        out.append({"id": "S1", "text": S1})
        failed = [k for k in ("c2", "c2g") if not seq[f"{k}_rejects"]]
        if not failed:
            out.append({"id": "S2", "text": S2})
        else:
            out.append({"id": "F2", "text": F2.format(which=F2_WHICH["both" if len(failed) == 2 else failed[0]])})
    px, pc = (shares.get(c, {}).get("novalue", {}).get("est") for c in ("PX", "PC"))
    if px is not None and pc is not None and px > pc:
        out.append({"id": "N", "text": SENT_N})
    out.append({"id": "EX", "text": SENT_EX})
    for s in out:
        if any(w in s["text"].lower() for w in FORBIDDEN_WORDS):
            raise RuntimeError(f"sentence {s['id']} uses a word the plan excludes")
    return out


def analyse(d: pd.DataFrame, *, items: Sequence[str] | None = None, models: Sequence[str] = MODELS,
            n_boot: int = N_BOOT, seed: int = BOOT_SEED, alpha: float = ALPHA, lead: str = LEAD,
            decide: bool = True, require_gl: bool | None = None, aa_level: float | None = None) -> dict:
    """The fixed sequence on the outcome frame of the primary grader, and the versions that change no decision.
    Raises NotReady (step 0) when an answer is missing, has no label or still waits for the extraction prompt.
    `decide` false (no plan record dated before the first study request; `wording`): no contrast is tested, every
    contrast of the sequence has the status 'estimate only' and no sentence of the sequence is returned.
    `require_gl` and `aa_level`: None = the values of configs/cuespec.yaml (`decision_config`)."""
    items = sorted(d["atom_id"].unique().tolist()) if items is None else list(items)
    comp = completeness(d, items, models)
    if not comp["complete"]:
        raise NotReady(f"the session is not complete: {comp}")
    if require_gl is None or aa_level is None:
        dc = decision_config()
        require_gl = dc["require_guideline_interval"] if require_gl is None else require_gl
        aa_level = dc["aa_level"] if aa_level is None else aa_level
    require_gl, aa_level = bool(require_gl), float(aa_level)
    kw = dict(n_boot=n_boot, seed=seed)
    tkw = dict(test=True, alpha=alpha, require_gl=require_gl, **kw)
    aa = aa_control(d, level=aa_level, **kw)
    w = wide_table(d)
    C = {k: contrast(w, k, alpha=alpha, **kw) for k in CONTRASTS if not k.startswith("aa.")}
    C |= {f"aa.{o}": r for o, r in aa["contrasts"].items()}
    tested: list[str] = []
    if aa["passed"] and decide:
        C["c1"] = contrast(w, "c1", **tkw)
        tested.append("c1")
        if C["c1"]["rejects"]:
            for k in ("c2", "c2g"):
                C[k] = contrast(w, k, **tkw)
                tested.append(k)
    for k in SEQUENCE:
        C[k]["status"] = (("rejects" if C[k]["rejects"] else "does not reject") if k in tested
                          else "not tested" if aa["passed"] and decide else "estimate only")
    seq = {"aa_passed": bool(aa["passed"]), "decides": bool(decide),
           "step_reached": 0 if not (aa["passed"] and decide) else 2 if "c2" in tested else 1,
           "tested": tested, **{f"{k}_rejects": bool(C[k]["rejects"]) if k in tested else False for k in SEQUENCE},
           "alpha_one_sided": alpha}
    seq["specific_to_named_guideline"] = bool(seq["c2_rejects"] and seq["c2g_rejects"])
    sh = cell_shares(d, **kw)
    vkw = dict(alpha=alpha, require_gl=require_gl, aa_level=aa_level, **kw)
    versions: dict = {"by_model": {m: block(d[d["model"].eq(m)], shares=False, **vkw) for m in models}}
    if "errata" in d.columns:
        keep = d[~d["errata"].astype(bool)]
        versions["noerr"] = block(keep, tested, **vkw) | {
            "n_items_removed": int(d.loc[d["errata"].astype(bool), "atom_id"].nunique())}
    rule = {"alpha_one_sided": alpha, "require_guideline_interval": require_gl,
            "conditions": rule_conditions(require_gl), "ci_level": cf.CI_LEVEL, "aa_level": aa_level}
    return {"completeness": comp, "n_items": len(items), "models": list(models), "rule": rule, "aa": aa,
            "sequence": seq, "contrasts": C, "shares": sh, "versions": versions,
            "sentences": sentences(seq, sh, lead), "n_boot": int(n_boot), "boot_seed": int(seed)}


# ------------------------------------------------------------------ design simulation (structure only)
def sign_flip_fast(v) -> dict:
    """The value of confirmatory.sign_flip_exact by a meet-in-the-middle count: the 2^K signed sums are split into
    two halves, one half is sorted and the pairs with a + b >= sum(v) - 1e-12 are counted. Used only in the design
    simulation, where full enumeration at K = 23 would take about 3 s per replicate; it is checked against the
    registered function in the tests and on replicates of every simulated scenario."""
    w = np.asarray([x for x in np.asarray(v, dtype=float) if x != 0], dtype=float)
    k = len(w)
    if k == 0:
        return {"p": 1.0, "k": 0, "method": "exact"}

    def sums(x):
        s = np.zeros(1)
        for a in x:
            s = np.concatenate([s + a, s - a])
        return s

    a, b = np.sort(sums(w[: k // 2])), sums(w[k // 2:])
    n = len(a) - np.searchsorted(a, float(w.sum()) - 1e-12 - b, side="left")
    return {"p": float(int(n.sum()) / 2 ** k), "k": k, "method": "exact"}


def sim_structure(meta: pd.DataFrame, ids: Sequence[str], n_models: int = len(MODELS)) -> dict:
    """Cluster structure of the items `ids` (rows of the frozen per-atom table): one entry per (model, item) pair."""
    m = meta.loc[list(ids)]
    fam, gl = cf.cluster_key(m, "family"), cf.cluster_key(m, "guideline")
    fc, gc = pd.factorize(fam, sort=True)[0], pd.factorize(gl, sort=True)[0]
    A = len(m)
    item = np.tile(np.arange(A), n_models)
    return {"n_items": A, "n_models": n_models, "n_families": int(fc.max() + 1), "n_guidelines": int(gc.max() + 1),
            "item": item, "model": np.repeat(np.arange(n_models), A).astype(object),
            "family_code": fc, "guideline_code": gc, "family": fam[item], "guideline": gl[item],
            "guideline_sizes": sorted(np.bincount(gc).tolist(), reverse=True)}


def sim_draw(rng: np.random.Generator, S: Mapping, *, delta, disc: float, share_gl: float = 0.0,
             share_fam: float = 0.0, share_item: float = 0.0) -> np.ndarray:
    """Paired differences d in {-1, 0, +1} for every (model, item): P(d = +1) = (disc + delta) / 2 and
    P(d = -1) = (disc - delta) / 2, from one standard normal latent value per pair with two thresholds. `delta` is
    one number or one value per pair (`sim_het_delta`). The latent value is the sum of a guideline, a family, an item
    and a pair component with variance shares share_gl, share_fam, share_item and the rest: a shared component moves
    the direction of the discordant pairs of a cluster together. With delta = 0 everywhere every cluster mean is
    symmetric about zero."""
    from scipy.stats import norm

    i = S["item"]
    rest = 1.0 - share_gl - share_fam - share_item
    dl = np.broadcast_to(np.asarray(delta, dtype=float), i.shape)
    if not 0 <= disc <= 1 or rest < -1e-12 or np.any(np.abs(dl) > disc + 1e-12):
        raise ValueError("need |delta| <= disc <= 1 and variance shares that sum to at most 1")
    z = (np.sqrt(share_gl) * rng.standard_normal(S["n_guidelines"])[S["guideline_code"]][i]
         + np.sqrt(share_fam) * rng.standard_normal(S["n_families"])[S["family_code"]][i]
         + np.sqrt(share_item) * rng.standard_normal(S["n_items"])[i]
         + np.sqrt(max(rest, 0.0)) * rng.standard_normal(len(i)))
    hi, lo = norm.isf(np.clip((disc + dl) / 2, 0, 1)), norm.ppf(np.clip((disc - dl) / 2, 0, 1))
    return (z > hi).astype(float) - (z < lo).astype(float)


def sim_het_delta(S: Mapping, n_largest: int, neg: float) -> np.ndarray:
    """Per-pair true differences of a null with UNEQUAL guideline effects: -neg in the `n_largest` largest guidelines
    and one positive value in all the others, chosen so that the item-weighted mean difference is exactly zero. The
    guideline means are then not symmetric about zero, although the estimand of the contrast is zero."""
    sizes = np.bincount(S["guideline_code"])
    big = np.argsort(-sizes, kind="stable")[:n_largest]
    in_big = np.isin(S["guideline_code"], big)
    pos = neg * in_big.sum() / (~in_big).sum()
    return np.where(in_big, -neg, pos)[S["item"]]


def sim_replicate(S: Mapping, scenario: Mapping, seed: int, *, n_boot: int = N_BOOT,
                  flip: Callable = sign_flip_fast) -> dict:
    """One simulated contrast through `estimate`, the code of the analysis; by default only the sign-flip count is the
    fast equivalent (flip=sign_flip gives the registered enumeration). `rule` is the TWO-condition rule of spec
    section 7 (sign-flip P and family interval), whatever the config says: it is the rule that
    scripts/analysis/cuespec_design_sim.py and its report of 23 December 2026 describe. `rule_with_guideline_interval`
    adds the third condition (configs/cuespec.yaml analysis.require_guideline_interval: true); the simulation report
    does not print that column yet. Also returned: the two parts and the guideline-cluster interval alone."""
    y = sim_draw(np.random.default_rng(seed), S, **{k: scenario[k] for k in ("delta", "disc", "share_gl", "share_fam",
                                                                              "share_item") if k in scenario})
    r = estimate(S["model"], y, S["family"], S["guideline"], test=True, n_boot=n_boot, flip=flip, require_gl=False)
    return {"est": r["est"], "p_gl": r["p_gl"], "fam_lo": r["lo"], "fam_hi": r["hi"], "gl_lo": r["gl"]["lo"],
            "gl_hi": r["gl"]["hi"], "k": r["k_nonzero_guidelines"], "rule": bool(r["rejects"]),
            "part_sign_flip": bool(r["p_gl"] < ALPHA), "part_family": bool(r["lo"] > 0),
            "guideline_interval": bool(r["gl"]["lo"] > 0),
            "rule_with_guideline_interval": bool(r["rejects"] and r["rule_parts"]["guideline"])}
