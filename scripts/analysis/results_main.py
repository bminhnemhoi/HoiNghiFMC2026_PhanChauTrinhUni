"""T6 driver: main-study outputs -> RunRecords -> graded analysis frame -> every registered and Addendum-4 analysis ->
the reporting-rule decision -> every registry key the manuscript placeholders need. Written so that the real outputs
(Modal runs from 1 December 2026, Claude batches) produce the final numbers and figures with no new code; rehearsed on
SYNTHETIC outputs (scripts/rehearsal/make_synthetic_runs.py).

Stages (each timed; grading throughput reported):
  collect     raw runner rows (<root-runs>/open/raw/<model>.jsonl, <root-runs>/claude/raw/main_<model>.jsonl) ->
              RunRecords (vnsoc.run.collect.records with the registered index files) -> <root-runs>/open/records/
  frame       load_frozen (registered inputs verified) + build_frame with the FROZEN grader; needs_llm answers stay
              pending (label missing) unless --extracted gives the LLM extraction (fixed prompt, prereg §6.3); the
              pending list is written for that step
  audit-draw  label-audit sample (label_audit.draw_label_audit, seed 20261122, Addendum 4 §7) and its blinded sheet,
              drawn after grading and BEFORE any result is computed (--until audit stops here)
  registered  build_frame.run_main: H1 (+ per model, B.7a, B.10, S1-S3/N1), H2 (+B.19), H3 (+B.22), H4 (+ secondary),
              Holm, DR3, missing-data bounds, RQ3 (regime a + re-randomisations, cluster split, EN, regime b), h1_k1
  sensitivity Addendum 4 §10: symmetric strict L4 + ladder, errata corrected / excluded, small numeric differences,
              full population, current sources (a, b), decoy origin; B.1, B.11, B.26, B.20; H4/RQ3 without
              vistral_7b; weighted RR and RQ3 pool risk (exploratory); label-audit corrections when --audit-reference
  describe    RQ1/RQ2 descriptives, MCQ replication, H4 companions, drift (exploratory), runs, Claude arm (exploratory)
  keys        reporting rules (Addendum 4 §7, §16) and the registry keys; coverage of manuscript/main.md

Modes
  --dry-run   writes <out>/keys.json, <out>/coverage.md, <out>/results.json, tables; NEVER results/numbers.json
              (default out: results/rehearsal for a rehearsal root, results/main_dry_run for the real root)
  --write     real data only (root data/runs, unlock recorded, registered bootstrap sizes, no collision with pre-run
              keys): every computation first, then vnsoc.numbers.put once per key at the very end

  # rehearsal (small, fast):
  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/results_main.py \
      --root-runs data/rehearsal/runs --dry-run --n-boot 2000 --rq3-splits 50 --rerandomisations 50
  # real, three passes (Addendum 4 §7 order: grading, LLM extraction, audit draw, AI audit, results):
  ... results_main.py --until grade --dry-run                 # RunRecords, frame, needs_llm worklist
  ... results_main.py --until audit --dry-run --extracted review/extraction_main/extracted.jsonl
  ... results_main.py --write --extracted ... --audit-reference review/label_audit/reference.csv \
      [--extractor-check review/extractor_check/verdicts.csv]
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import json
import math
import os
import sys
import time
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import yaml  # noqa: E402

from vnsoc.analysis import build_frame as bf  # noqa: E402
from vnsoc.analysis import confirmatory as cf  # noqa: E402
from vnsoc.analysis import results_main as rm  # noqa: E402

OPEN = bf.MAIN_MODELS
CLAUDE = ("claude_haiku_5_5", "claude_sonnet_5_5")
REAL_RUNS = ROOT / "data" / "runs"
MAIN_INDEX = REAL_RUNS / "main" / "requests" / "index.jsonl"
CLAUDE_INDEX = REAL_RUNS / "claude" / "requests" / "index.jsonl"
PLAN = ROOT / "results" / "run_plan.json"
MANUSCRIPT = ROOT / "manuscript" / "main.md"
REGISTRY = ROOT / "results" / "numbers.json"
A10G_USD_H, OVERHEAD = 1.10, 1.35            # scripts/modal_ollama.py GPU_RATES['A10G'], OVERHEAD


# ------------------------------------------------------------------ utilities
class Timer:
    def __init__(self):
        self.t: dict[str, float] = {}

    @contextmanager
    def stage(self, name: str):
        t0 = time.time()
        print(f"[{dt.datetime.now():%H:%M:%S}] {name} …", flush=True)
        yield
        self.t[name] = round(time.time() - t0, 1)
        print(f"[{dt.datetime.now():%H:%M:%S}] {name}: {self.t[name]} s", flush=True)


def _jsonl(p: Path) -> list[dict]:
    with (gzip.open if str(p).endswith(".gz") else open)(p, "rt", encoding="utf-8") as h:
        return [json.loads(x) for x in h if x.strip()]


def _write_jsonl(p: Path, rows, gz: bool = False) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with (gzip.open if gz else open)(p, "wt", encoding="utf-8") as h:
        for r in rows:
            h.write(json.dumps(r, ensure_ascii=False) + "\n")


def _csv(p: Path) -> list[dict]:
    with open(p, encoding="utf-8-sig", newline="") as h:
        return list(csv.DictReader(h))


def _safe(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as e:
        return {"computed": False, "reason": str(e)}


def _jsonable(x):
    if isinstance(x, pd.DataFrame):
        return cf._py(x.to_dict(orient="records"))
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    return cf._py(x)


def _cfg_models() -> dict:
    return yaml.safe_load((ROOT / "configs" / "models.yaml").read_text(encoding="utf-8"))


# ------------------------------------------------------------------ stage: collect
def collect(root_runs: Path, real: bool, run_date: str | None) -> tuple[list[dict], dict]:
    from vnsoc.run.collect import records
    from vnsoc.run.engine import read_rows

    if real:          # vnsoc.run.collect itself does not check the unlock event (reported); the driver does
        from vnsoc.analysis import unlock

        unlock.require_unlocked()
    pins = _cfg_models()["local_engine"]["pins"]
    out, info = [], {"files": {}, "seconds_open": 0.0}
    for group, models, index_p, backend in (("open", OPEN, MAIN_INDEX, "ollama"),
                                            ("claude", CLAUDE, CLAUDE_INDEX, "anthropic_batch")):
        index = {d["request_id"]: d for d in _jsonl(index_p)}
        for m in models:
            raw = root_runs / group / "raw" / (f"{m}.jsonl" if group == "open" else f"main_{m}.jsonl")
            if not raw.exists():
                info["files"][m] = {"missing": str(raw)}
                continue
            rows, bad = read_rows(raw)
            if group == "open":
                info["seconds_open"] += sum(float(r.get("seconds") or 0) for r in rows)
            version = (f"{pins[m]['tag']} weights {pins[m]['weights'][:12]}" if group == "open" else "api")
            date = run_date or dt.date.fromtimestamp(raw.stat().st_mtime).isoformat()
            recs = records(index, rows, version, backend, date)
            dest = root_runs / "open" / "records" / f"{m}.jsonl.gz"
            _write_jsonl(dest, recs, gz=True)
            info["files"][m] = {"raw": raw.relative_to(ROOT).as_posix(), "rows": len(rows), "unreadable": bad,
                                "records": len(recs), "errors": sum(1 for r in recs if r["error"]),
                                "records_file": dest.relative_to(ROOT).as_posix()}
            out += recs
    return out, info


def read_records(root_runs: Path) -> list[dict]:
    files = sorted((root_runs / "open" / "records").glob("*.jsonl.gz"))
    return bf.read_run_records(files)          # refuses main-study outputs before the unlock event


# ------------------------------------------------------------------ stage: frame
def load_extracted(p: str | None) -> dict:
    if not p:
        return {}
    rows = _jsonl(Path(p))
    return {r["run_id"]: r.get("extracted") or "" for r in rows}


def crash_safe_grader(fz, extracted: dict, policy: str, crashes: list):
    """The frozen grader (build_frame.make_grader) with a defensive guard, applied only when the grader itself fails.
    Grader 1.3.4 recursed without end on an answer keyword at the end of a line ('Answer:' then 'SOURCE: [P1]'); code
    1.3.5 fixed it (D68, Addendum 4 §14), so the guard should never fire. policy 'fail' (default for real runs)
    re-raises; 'pending' (rehearsals) routes the answer to the LLM extractor like a needs_llm answer, counted and
    reported."""
    grade_short = bf.grader_module().grade_short

    base = bf.make_grader(fz, extracted)

    def grade(rec, atom, q):
        try:
            return base(rec, atom, q)
        except RecursionError:
            if policy == "fail":
                raise
            crashes.append(rec["run_id"])
            if rec["run_id"] in extracted:
                e = extracted[rec["run_id"]] or ""
                g = grade_short(rec.get("raw_output") or "", atom, rec["language"], fz.synonyms, fz.combos,
                                extracted=e, condition=rec["condition"])
                return {"label": g.label, "label_name": g.label_name, "vn_match": bool(g.vn_match),
                        "decoy_match": bool(g.decoy_match), "foreign_systems": ",".join(g.foreign_systems),
                        "foreign_sources": ";".join(g.foreign_sources), "superseded": ";".join(g.superseded),
                        "parse_method": "llm_after_grader_recursion", "multi": bool(g.multi),
                        "partial": bool(g.partial), "unit_assumed": bool(g.unit_assumed),
                        "underspecified": bool(g.underspecified), "needs_llm_pending": False,
                        "llm_extraction": "used" if e.strip() else "empty", "parsed": tuple(g.parsed)}
            return {k: None for k in bf._GRADE_KEYS} | {"llm_extraction": "none", "needs_llm_pending": True,
                                                        "parsed": (), "parse_method": "grader_recursion"}
    return grade


_W: dict = {}


class _LiteFrozen:
    """What the frozen grader reads (make_grader): the atoms answered, the questions and the drug tables of
    data/frozen/grading_v1.yaml — loaded from the SAME frozen files the parent verified (load_frozen), without the
    15,625-atom tables a worker does not need (memory: one laptop)."""

    def __init__(self, atom_ids: set):
        fzd = ROOT / "data" / "frozen"
        self.atoms = {}
        with open(fzd / "atoms_v1.jsonl", encoding="utf-8") as h:
            for line in h:
                i = line.find('"atom_id": "')
                aid = line[i + 12:line.find('"', i + 12)] if i >= 0 else None
                if aid in atom_ids:
                    a = json.loads(line)
                    self.atoms[a["atom_id"]] = a
        self.questions = {q["question_id"]: q for q in _jsonl(fzd / "questions_v1.jsonl")}
        g = yaml.safe_load((fzd / "grading_v1.yaml").read_text(encoding="utf-8"))
        self.synonyms, self.combos = g.get("drugs") or {}, g.get("combos") or {}


def _worker_init(extracted: dict, policy: str, atom_ids: set) -> None:
    fz = _LiteFrozen(atom_ids)                 # the parent verified the frozen and registered inputs
    _W["fz"], _W["crashes"] = fz, []
    _W["grade"] = crash_safe_grader(fz, extracted, policy, _W["crashes"])


def _worker_grade(recs: list[dict]) -> tuple[list, list]:
    fz, g = _W["fz"], _W["grade"]
    n0 = len(_W["crashes"])
    out = [(r["run_id"], g(r, fz.atoms[r["atom_id"]], fz.questions[r["question_id"]])) for r in recs]
    return out, _W["crashes"][n0:]


def pregrade(records: list[dict], extracted: dict, policy: str, jobs: int) -> tuple[dict, list]:
    """The same frozen grader (crash_safe_grader) run in `jobs` processes; grades are deterministic, so the result
    equals the serial one (checked in the rehearsal)."""
    from concurrent.futures import ProcessPoolExecutor

    chunks = [records[i:i + 1500] for i in range(0, len(records), 1500)]
    cache, crashes = {}, []
    ids = {r["atom_id"] for r in records}
    with ProcessPoolExecutor(max_workers=jobs, initializer=_worker_init, initargs=(extracted, policy, ids)) as ex:
        for out, cr in ex.map(_worker_grade, chunks):
            cache.update(out)
            crashes += cr
    return cache, sorted(crashes)


def cached_cited_fn(fz, chunk_texts):
    """build_frame.make_cited_fn with the per-chunk parse cached by (chunk id, atom id): the parse of a chunk does not
    depend on the answer, and the five models answer the same retrieved excerpts (identical values to the default)."""
    from vnsoc.grade import _distinct, parse_values

    cache: dict = {}

    def cited(rec, atom):
        ids = bf.cite_chunk_ids(rec.get("raw_output") or "", rec.get("retrieved_ids") or [])
        if not ids:
            return None
        vals = []
        for c in ids:
            k = (c, atom["atom_id"])
            if k not in cache:
                t = chunk_texts.get(c)
                if t is None:
                    raise KeyError(f"không có văn bản của đoạn {c} (data/processed/rag/chunks.jsonl)")
                cache[k] = [v for _, v in _distinct(parse_values(t, atom, "vi", fz.synonyms, fz.combos))]
            vals += cache[k]
        return vals
    return cited


def build(records: list[dict], fz, extracted: dict, crash_policy: str = "fail", jobs: int = 1) -> "bf.Built":
    """build_frame with the frozen grader. Claude records carry temperature None (provider default decoding); the
    frame keeps them with temperature NaN and decoding 'provider_default' (build_frame._temperature)."""
    crashes: list = []
    if jobs > 1:
        cache, crashes = pregrade([dict(r) for r in records], extracted, crash_policy, jobs)
        grade_fn = lambda rec, atom, q: cache[rec["run_id"]]  # noqa: E731
    else:
        grade_fn = crash_safe_grader(fz, extracted, crash_policy, crashes)
    texts = bf.load_chunk_texts(fz.root)
    b = bf.build_frame(records, fz, grade_fn=grade_fn, cited_fn=cached_cited_fn(fz, texts), chunk_texts=texts)
    b.report["n_provider_default_decoding"] = int(b.frame["decoding"].eq("provider_default").sum())
    b.report["n_grader_recursion"] = len(crashes)
    b.report["grader_recursion_run_ids"] = sorted(crashes)[:50]
    return b


def save_frame(b, work: Path) -> None:
    work.mkdir(parents=True, exist_ok=True)
    for name, df in (("frame", b.frame), ("samples", b.samples)):
        x = df.copy()
        for c in ("parsed", "retrieved_ids"):
            if c in x.columns:
                x[c] = x[c].map(lambda v: list(v) if isinstance(v, (tuple, list)) else [])
        for c in x.columns:
            if x[c].dtype == object:
                nn = x[c].dropna()
                if len(nn) and nn.map(lambda v: isinstance(v, (bool, np.bool_))).all():
                    x[c] = x[c].astype("boolean")    # keep flags boolean: 'False' as a string reads back as True
                    continue
                x[c] = x[c].map(lambda v: v if v is None or isinstance(v, (str, list)) else
                                (None if isinstance(v, float) and math.isnan(v) else str(v)))
        try:
            x.to_parquet(work / f"{name}.parquet", index=False)
        except Exception as e:  # noqa: BLE001
            print(f"  (parquet thất bại: {e}; ghi pickle)")
            x.to_pickle(work / f"{name}.pkl")


def needs_llm_worklist(b, fz, path: Path) -> int:
    """Answers the frozen grader could not read (no answer line, several candidate values): the input of the fixed
    LLM extraction prompt (prereg §6.3: question and output only, never a reference value)."""
    from vnsoc.grade import THINK

    d = b.frame[b.frame["needs_llm_pending"].fillna(False).astype(bool)]
    s = b.samples[b.samples["needs_llm_pending"].fillna(False).astype(bool)] if len(b.samples) else b.samples
    gv = fz.meta["grader_validation"].astype(bool).to_dict()
    # dr9_population: answers of the registered main models outside the grader-validation atoms — the population of
    # the extractor check and of DR9 (prereg §6.3); every flagged answer is extracted, Claude and GV ones included.
    rows = [{"run_id": r.run_id, "question_id": r.question_id, "language": r.language, "model": r.model,
             "dr9_population": bool(r.model in bf.MAIN_MODELS and not gv.get(r.atom_id, False)),
             "question": fz.questions[r.question_id]["text"], "output": THINK.sub(" ", r.raw_output or "").strip()}
            for r in pd.concat([d, s]).itertuples()]
    _write_jsonl(path, rows)
    return len(rows)


# ------------------------------------------------------------------ stage: audit draw
def audit_draw(conf: pd.DataFrame, fz, work: Path, claude: pd.DataFrame | None = None) -> tuple:
    """Open-model audit sample (seed 20261122) and the Claude stratum (40 per Claude model, seed 20261127; Addendum 4
    §7), one blinded sheet for both (items shuffled together, so the sheet does not tell a Claude answer). A sample
    already drawn is never overwritten by a different one."""
    from vnsoc.analysis import label_audit as la

    sample, design = la.draw_label_audit(conf, seed=rm.AUDIT_SEED)
    csample, cdesign = (la.draw_claude_audit(claude) if claude is not None and len(claude)
                        else (pd.DataFrame(columns=["run_id"]), pd.DataFrame()))
    work.mkdir(parents=True, exist_ok=True)
    for name, s in (("sample.csv", sample), ("claude_sample.csv", csample)):
        sp = work / name
        if sp.exists():
            old = pd.read_csv(sp, dtype=str)
            if old["run_id"].tolist() != s["run_id"].astype(str).tolist():
                raise SystemExit(f"mẫu kiểm nhãn khác mẫu đã rút ở {sp} (khung chấm đã đổi?): dừng, không ghi đè")
        s.to_csv(sp, index=False, encoding="utf-8")
    design.to_csv(work / "design.csv", index=False, encoding="utf-8")
    if len(cdesign):
        cdesign.to_csv(work / "claude_design.csv", index=False, encoding="utf-8")
    both = pd.concat([sample[["run_id"]], csample[["run_id"]]], ignore_index=True)
    frame = pd.concat([conf, claude], ignore_index=True) if claude is not None and len(claude) else conf
    items, key = la.audit_sheet(both, frame, fz.atoms, fz.questions)
    _write_jsonl(work / "sheet.jsonl", items)
    (work / "sheet_key.json").write_text(json.dumps(key, ensure_ascii=False), encoding="utf-8")
    return sample, design, csample


# ------------------------------------------------------------------ stage: sensitivity analyses
def _h123(d: pd.DataFrame, ms, kw) -> dict:
    return {"h1": _safe(cf.h1_delta, d, models=ms, **kw), "h2": _safe(cf.h2_mcnemar_clustered, d, models=ms, **kw),
            "h3": _safe(cf.h3_per_model, d, models=ms), "n_atoms_conflict": int(
                d.loc[d["conflict_status"].eq("conflict"), "atom_id"].nunique())}


def cutoffs() -> dict:
    return {m["key"]: str(m["cutoff_used"]) for m in _cfg_models()["local_main"] if m.get("cutoff_used")}


def check_current_sources(fz, flags: dict) -> dict:
    """Self-check of the §10.2 recomputation against results/tables/conflict_by_foreign_currency.csv (pre-run)."""
    qa = {q["atom_id"] for q in fz.questions.values()}
    conf_q = [a for a in fz.atoms.values() if a.get("conflict_status") == "conflict" and a["atom_id"] in qa]
    got = {v: len(rm.current_source_atoms(fz.atoms, [a["atom_id"] for a in conf_q], flags, v)) for v in ("a", "b")}
    tab = {r["measure"]: int(r["n"]) for r in _csv(ROOT / "results" / "tables" / "conflict_by_foreign_currency.csv")
           if r["scope"] == "conflict_with_questions"}
    exp = {"a": tab.get("recomputed_drop_superseded_and_non_guideline__conflict"),
           "b": tab.get("recomputed_current_confirmed_and_guideline_only__conflict")}
    if got != exp:
        raise SystemExit(f"§10.2 tính lại khác bảng trước chạy: {got} vs {exp}")
    return {"n_conflict_with_question": len(conf_q), **{f"remain_{k}": v for k, v in got.items()}}


def sensitivity(frame, b, conf, fz, R, a) -> None:
    from vnsoc.analysis import atom_rules as ar
    from vnsoc.analysis import sensitivity_m2 as sm
    from vnsoc.analysis import weighted as wt

    ms = sorted(set(conf["model"]))
    kw = dict(n_boot=a.n_boot, seed=cf.BOOT_SEED)
    strict = sm.label4_strict(conf, fz.atoms, drugs=fz.synonyms, combos=fz.combos)
    dstrict = sm.decoy_strict(conf, fz.atoms, drugs=fz.synonyms, combos=fz.combos)
    R["strict"] = sm.h1_strict(conf, strict, dstrict=dstrict, models=ms, **kw)
    R["_strict_series"] = strict
    R["ladder"] = sm.h1_ladder(conf, fz.atoms, drugs=fz.synonyms, combos=fz.combos, models=ms, **kw)
    lad = {r["rung"]: r for r in R["ladder"]}
    if abs((lad["param"]["delta"] or 0) - (R["strict"]["strict_symmetric"]["delta"] or 0)) > 1e-12:
        R.setdefault("warnings", []).append("ladder rung 'param' differs from h1_strict strict_symmetric")
    es = rm.errata_sets(_csv(ROOT / "data" / "interim" / "errata_atoms_v2.csv"))
    R["errata_sets"] = {k: len(v) for k, v in es.items()} | {
        "leaving_in_h1": int(fz.meta.loc[fz.meta.index.isin(es["leaving"]), "in_h1"].sum())}
    R["errata_corrected"] = _h123(conf[~conf["atom_id"].isin(es["leaving"])], ms, kw)
    R["errata_excluded"] = _h123(conf[~conf["atom_id"].isin(es["atoms"])], ms, kw)
    # Addendum 4 §10.4: in both errata analyses the multiple-choice replication also drops the flagged questions
    for name, keep in (("errata_corrected", ~conf["atom_id"].isin(es["leaving"])),
                       ("errata_excluded", ~conf["atom_id"].isin(es["atoms"]))):
        R[name]["mcq"] = _safe(rm.mcq_replication, conf[keep], exclude_questions=fz.errata_questions, **kw)
        # Addendum 4 §10.4: the attributable share is recomputed with the errata as well (H1 set, descriptive)
        R[name]["attrib"] = _safe(rm.h1_descriptives, conf[keep], **kw)
    R["lowstakes"] = sm.without_low_stakes(conf, models=ms, **kw)
    conf_ids = sorted(conf.loc[conf["conflict_status"].eq("conflict"), "atom_id"].unique())
    fp = rm.fullpop_atoms(fz.atoms, conf_ids)
    R["fullpop"] = _h123(conf[conf["atom_id"].isin(fp)], ms, kw)
    flags = {r["record_id"]: r for r in _csv(ROOT / "data" / "interim" / "foreign_record_flags_v1.csv")}
    R["current_check"] = check_current_sources(fz, flags)
    for v in ("a", "b"):
        keep = rm.current_source_atoms(fz.atoms, conf_ids, flags, v)
        R[f"current_{v}"] = _h123(conf[conf["atom_id"].isin(keep)], ms, kw)
    orig = conf["decoy_rule"].map(rm.decoy_origin)
    R["decoy_origin"] = {o: _safe(cf.h1_delta, conf[orig.eq(o)], models=ms, **kw) for o in ("rule", "borrowed", "agent")}
    seed_row = conf["seed_row"].astype(object).where(conf["seed_row"].notna(), "").astype(str).str.strip()
    b1 = conf[~conf["pilot"].astype(bool) & seed_row.isin(["", "None", "nan"])]
    R["b1"] = {"h1": _safe(cf.h1_delta, b1, models=ms, **kw), "h3": _safe(cf.h3_per_model, b1, models=ms)}
    R["b11"] = {"h1": _safe(cf.h1_delta, conf[conf["decoy_plausible"].eq(True)], models=ms, **kw)}
    kn, l4_nk, n_withdrawn = rm.knowable_frame(conf, fz.atoms, cutoffs())
    R["b26"] = {"h1": _safe(cf.h1_delta, kn, models=ms, **kw), "h3": _safe(cf.h3_per_model, kn, models=ms),
                "l4_not_knowable": l4_nk, "n_l4_withdrawn": n_withdrawn}
    reg = json.loads(REGISTRY.read_text(encoding="utf-8"))
    ke = int(reg["qc.extraction2_conflict_n"]["value"] - reg["qc.extraction2_conflict_k"]["value"])
    ne = int(reg["qc.extraction2_conflict_n"]["value"])
    km, nm = int(reg["qc.pairs_n"]["value"] - reg["qc.pairs_k"]["value"]), int(reg["qc.pairs_n"]["value"])
    n_h1 = int(fz.meta["in_h1"].sum())
    n_h3 = int(fz.meta["in_h3"].sum())
    main = R["main"]
    R["b20"] = sm.tipping_points_union(conf, bound_h1=ar.false_conflict_bound(ke, ne, km, nm, n_h1),
                                       bound_h3=ar.false_conflict_bound(ke, ne, km, nm, n_h3),
                                       p_h2=main["h2"]["p_one_sided"], p_h4=main["h4"]["p_one_sided"], models=ms, **kw)
    R["without_vistral"] = bf.run_h4_rq3_without(frame, "vistral_7b", n_boot=a.n_boot, regime_b_splits=a.rq3_splits,
                                                 rerandomisations=a.rerandomisations)
    R["fallback_gpu"] = bf.run_h4_rq3_without_fallback_gpu(
        frame, str(_cfg_models()["local_engine"]["modal_gpu"]), n_boot=a.n_boot, regime_b_splits=a.rq3_splits,
        rerandomisations=a.rerandomisations)
    R["weighted"] = {"rr": _safe(wt.rr_mh_weighted, conf, models=ms, **kw), "rq3": {}}
    rq = bf.rq3_frame_frozen(conf)
    for m in ms:
        dm, _ = bf._rq3_rows(rq, m)
        R["weighted"]["rq3"][m] = _safe(wt.rq3_weighted_pool, dm, model=m)
    _ = b


def label_audit_stage(conf, sample, ref_path: str, R, a, csample: pd.DataFrame | None = None) -> None:
    from vnsoc.analysis import label_audit as la

    ref = pd.read_csv(ref_path, dtype={"run_id": str})
    ref["ref_decoy"] = ref["ref_decoy"].astype(str).str.lower().isin(["true", "1", "yes"])
    ref["ref_label"] = ref["ref_label"].astype(int)
    corr = la.corrected_estimates(conf, sample, ref, n_boot=a.n_boot, seed=cf.BOOT_SEED)
    ppv = la.ppv_sensitivity(conf, sample, ref, ppv_min=rm.GV_LCL_MIN)
    a2t = la.a2_signal_error_table(conf, sample, ref)
    pool = la.audit_pool(conf)
    aud = la.prepare_audit(sample, ref, pool)
    x = aud[(aud["cell"] == "A1vi_conflict") & (aud["sub"] == "h1") & (aud["cls"] != "D")]
    miss = la.cp_weighted(x["ref_decoy"].astype(float), x["w"], x["atom_id"])
    l1 = {m: la.cp_weighted(g["ref_label"].eq(1).astype(float), g["w"], g["atom_id"])["est"]
          for m, g in aud[aud["cls"] == "L1"].groupby("model")}
    l6p = aud[aud["cls"] == "L6"]
    l6r = aud[aud["ref_label"] == 6]
    gch = {"l1_min": min(l1.values()) if l1 else float("nan"), "l1_max": max(l1.values()) if l1 else float("nan"),
           "l1_by_model": l1,
           "l6_precision": la.cp_weighted(l6p["ref_label"].eq(6).astype(float), l6p["w"], l6p["atom_id"])["est"]
           if len(l6p) else float("nan"),
           "l6_recall": la.cp_weighted(l6r["cls"].eq("L6").astype(float), l6r["w"], l6r["atom_id"])["est"]
           if len(l6r) else float("nan")}
    # rev-methods#4: RR_MH on the reference labels of the audited A2 answers (unweighted audited subsample)
    a2 = aud[aud["cell"] == "A2"][["run_id", "ref_label"]].merge(conf, on="run_id")
    h4_ref = _safe(cf.h4_risk_ratio, a2.assign(label=a2["ref_label"]), n_boot=a.n_boot, seed=cf.BOOT_SEED)

    def row(scope, flag, where, measure):
        r = ppv[(ppv["scope"] == scope) & (ppv["flag"] == flag) & (ppv["where"] == where) & (ppv["measure"] == measure)]
        return r.iloc[0].to_dict() if len(r) else {}

    rule = rm.label_audit_rule(row("pooled", "label4", "H1 set", "PPV").get("lo"),
                               row("pooled", "decoy", "H1 set", "sensitivity").get("lo"),
                               corr["h1"]["pooled"].get("tipping"), miss["hi"])
    R["label_audit"] = {"n_audited": corr["n_audited"], "corrected": corr, "ppv": ppv, "a2_table": a2t,
                        "miss": miss, "grader_checks": gch, "h4_reference_labels": h4_ref, "rule": rule}
    if csample is not None and len(csample):          # Claude stratum: descriptive, reported separately (§7)
        R["label_audit"]["claude"] = _safe(la.claude_audit_summary, csample, ref)


# ------------------------------------------------------------------ stage: descriptives
def drift(conf: pd.DataFrame, fz) -> dict:
    """EXPLORATORY version drift (registration §5.2): L3 at A1 on the run-set drift atoms; P(L3) against months from
    the current guideline's issue date to the model's cutoff (natural-spline logistic regression, 3 df, per model; atoms
    with a superseded MoH value)."""
    import patsy
    import statsmodels.api as smx

    a1 = conf[conf["condition"].eq("A1") & conf["format"].eq("short") & conf["label"].notna()]
    dr = a1[a1["runset_group"].eq("drift")]
    out = {"n_atoms": int(dr["atom_id"].nunique()),
           "l3_a1": float(dr["label"].eq(3).mean()) if len(dr) else float("nan"), "models": {}}
    cuts = cutoffs()
    d = a1[a1["has_superseded"].astype(bool)].copy()
    iss = d["guideline"].map(fz.issued)
    d = d[iss.notna()]
    d["months"] = [(pd.Timestamp(cuts[m][:10] if len(cuts[m]) >= 10 else cuts[m] + "-01") - pd.Timestamp(i)).days
                   / 30.4375 for m, i in zip(d["model"], iss[iss.notna()])]
    d["y"] = d["label"].eq(3).astype(float)
    texts = []
    for m, g in d.groupby("model", sort=True):
        r = {"n": int(len(g)), "events": int(g["y"].sum())}
        if g["y"].sum() >= 5 and g["months"].nunique() >= 4:
            try:
                X = patsy.dmatrix("cr(months, df=3, constraints='center')", g, return_type="dataframe")
                fit = smx.GLM(g["y"], X, family=smx.families.Binomial()).fit()
                null = smx.GLM(g["y"], np.ones((len(g), 1)), family=smx.families.Binomial()).fit()
                lr = 2 * (fit.llf - null.llf)
                from scipy import stats

                r["lr_p"] = float(stats.chi2.sf(lr, X.shape[1] - 1))
                grid = pd.DataFrame({"months": np.linspace(g["months"].min(), g["months"].max(), 40)})
                Xg = patsy.build_design_matrices([X.design_info], grid, return_type="dataframe")[0]
                r["curve"] = {"months": grid["months"].tolist(), "p": fit.predict(Xg).tolist()}
                texts.append(f"{rm.MODEL_NAMES.get(m, m)} likelihood-ratio P = {rm.en_num(r['lr_p'], 2)}")
            except Exception as e:  # noqa: BLE001  (exploratory; a failed fit is reported, not hidden)
                r["error"] = str(e)[:200]
                texts.append(f"{rm.MODEL_NAMES.get(m, m)} not estimable")
        else:
            texts.append(f"{rm.MODEL_NAMES.get(m, m)} too few L3 answers to fit ({r['events']})")
        r["points"] = {"months": g["months"].round(2).tolist(), "y": g["y"].tolist()}
        out["models"][m] = r
    out["model_text"] = "natural-spline logistic regression (3 df) of L3 on months, per model; " + "; ".join(texts)
    return out


# ------------------------------------------------------------------ stage: descriptive GLMMs (R)
def glmm(conf: pd.DataFrame, fz, out: Path, work: Path) -> dict:
    """Descriptive GLMMs exactly as registered (prereg §5.1.8; analysis_R/glmm_descriptive.R; no decision depends on
    them): greedy answers of the main models, grader-validation atoms removed (the confirmatory frame), conflict atoms
    at A1-A3 (the R script selects them). Outputs: <out>/glmm/*.csv and glmm_meta.json."""
    import shutil
    import subprocess

    from vnsoc.analysis import glmm_prep as gp

    atoms = list(fz.atoms.values())
    d = conf.assign(group=np.where(conf["conflict_status"].eq("conflict"), "conflict",
                                   conf["conflict_status"].astype(str)))
    inp = gp.prepare(d, atoms)
    ref = gp.reference_slot(atoms)
    gdir = out / "glmm"
    if gdir.exists():
        shutil.rmtree(gdir)
    gdir.mkdir(parents=True)
    work.mkdir(parents=True, exist_ok=True)
    path = work / "glmm_input.parquet"
    inp.to_parquet(path, index=False)
    if not Path(gp.RSCRIPT).exists():
        return {"computed": False, "reason": f"không có Rscript ({gp.RSCRIPT})", "n_rows": int(len(inp)), "ref_slot": ref}
    r = subprocess.run([gp.RSCRIPT, str(ROOT / "analysis_R" / "glmm_descriptive.R"), str(path), ref, str(gdir)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    meta_p = gdir / "glmm_meta.json"
    meta = json.loads(meta_p.read_text(encoding="utf-8")) if meta_p.exists() else {}
    res = {"computed": r.returncode == 0, "returncode": r.returncode, "n_rows": int(len(inp)), "ref_slot": ref,
           "files": sorted(x.name for x in gdir.glob("*")), "meta": meta}
    if r.returncode != 0:
        res["stderr_tail"] = r.stderr[-1500:]
    return res


def planned_cells(real: bool, atoms: set) -> dict:
    """Planned requests per run-plan cell: the registered plan (real data); in a rehearsal on a fraction of the atoms,
    the same cells counted from the registered index restricted to those atoms."""
    if real:
        return json.loads(PLAN.read_text(encoding="utf-8"))
    plan = Counter()
    for d in _jsonl(MAIN_INDEX):
        if d["atom_id"] in atoms:
            fmt = "short_sampled" if int(d["sample_idx"]) > 0 else d["format"]
            plan[f"{d['model_key']}|{d['condition']}|{d['language']}|{fmt}"] += 1
    return dict(plan)


def runs_summary(records, b, conf, info, real: bool) -> dict:
    plan = planned_cells(real, {r["atom_id"] for r in records})
    open_recs = [r for r in records if r["model"] in OPEN]
    eng = Counter(str(r.get("engine")) for r in open_recs if r.get("engine"))
    gpus = sorted({e.split()[-1] for e in eng})
    tags = sorted({" ".join(e.split()[2:4]) for e in eng})
    vers = sorted({e.split()[1] for e in eng})
    engine_text = (f"Ollama {', '.join(vers)} on {', '.join(g.replace('modal-', 'Modal NVIDIA ') for g in gpus)}, one "
                   f"request in flight; {'; '.join(tags)}") if eng else "no engine recorded"
    if real:
        led = _csv(ROOT / "state" / "modal_ledger.csv")
        rows = [r for r in led if str(r["job"]).startswith("T5.2-")]
        hours = sum(float(r["wall_s"] or 0) for r in rows) / 3600
        usd = sum(float(r["est_usd"] or 0) for r in rows)
        basis = "state/modal_ledger.csv jobs T5.2-*, wall time incl. starts and idle windows; check against the bill"
    else:
        hours = info["seconds_open"] / 3600
        usd = hours * A10G_USD_H * OVERHEAD
        basis = "SYNTHETIC: sum of the synthetic 'seconds' × A10G rate × 1.35"
    missing = [m for m in OPEN if not any(r["model"] == m for r in open_recs)]
    return {"n_records": len(open_recs), "cloud_hours": hours, "cloud_usd": usd, "cloud_basis": basis,
            "engine_text": engine_text, "engines": dict(eng), "valid": rm.valid_by_cell(open_recs, plan, OPEN),
            "compliance": rm.runs_compliance(conf, OPEN),
            "dr10_text": "none" if not missing else f"models without records: {', '.join(missing)}"}


def claude_arm_cost(ledger: list[dict]) -> float:
    """Settled USD of the main Claude-arm chunks (task T5.6C) in the budget ledger. Smoke batches and the
    positive-control chunk (task T5.6P) are excluded, matching the records counted in api.n_records. Notes are
    compared with forward slashes, because chunks reserved on Windows were logged with backslash paths (D92)."""
    ids = {r["job_id"] for r in ledger
           if r.get("kind") == "reserve" and r.get("task") == "T5.6C"
           and "claude/chunks/batches" in (r.get("note") or "").replace("\\", "/")}
    return sum(float(r.get("actual_usd") or 0) for r in ledger if r.get("kind") == "settle" and r["job_id"] in ids)


def api_summary(records, frame, conf, a, real: bool) -> dict:
    from vnsoc.run import api_batch

    ex = bf.exploratory_frame(frame)
    cl = [r for r in records if r["model"] in CLAUDE]
    if real:
        cost = claude_arm_cost(_csv(ROOT / "state" / "budget_ledger.csv"))
        basis = "state/budget_ledger.csv settled chunks of vnsoc.run.claude_arm (task T5.6C)"
    else:
        cost = 0.0
        for m in CLAUDE:
            ti = sum(int(r.get("tokens_in") or 0) for r in cl if r["model"] == m)
            to = sum(int(r.get("tokens_out") or 0) for r in cl if r["model"] == m)
            cost += api_batch.anthropic_cost(ti, to, api_batch._cfg(m))
        basis = "SYNTHETIC tokens × batch prices of configs/models.yaml"
    kw = dict(n_boot=a.n_boot, seed=cf.BOOT_SEED)
    out = {"n_records": len(cl), "cost_usd": cost, "cost_basis": basis, "models": {}}
    for m in CLAUDE:
        if not ex["model"].eq(m).any():
            continue
        h1 = _safe(cf.h1_delta, ex, models=[m], **kw)
        h3 = _safe(cf.h3_per_model, ex, models=[m])
        rows = rm.h1_rows(ex, [m])
        common = sorted(set(rows["atom_id"]))
        open_common = _safe(cf.h1_delta, conf[conf["atom_id"].isin(common)], models=sorted(set(conf["model"])), **kw)
        out["models"][m] = {"h1": h1, "a3_vi_l34": (h3.get("per_model") or {}).get(m, {}).get("rate")
                            if h3.get("computed") is not False else None,
                            "mcq": rm.mcq_replication(ex, models=[m], **kw), "n_common_atoms": len(common),
                            "open_models_on_common_atoms": open_common,
                            "label_shares_a1_vi": rm.label_shares(rows)}
    return out


def grader_summary(conf, a) -> dict:
    from scipy import stats

    nl = rm.needs_llm_rates(conf)
    out = {"needs_llm": nl}
    ext = None
    if a.extractor_check:
        rows = _csv(Path(a.extractor_check))
        ok = [str(r.get("correct", "")).strip().lower() in ("1", "true", "yes", "đúng") for r in rows]
        n, k = len(ok), sum(1 for x in ok if not x)
        lo = 0.0 if k == 0 else float(stats.beta.ppf(0.025, k, n - k + 1))
        hi = 1.0 if k == n else float(stats.beta.ppf(0.975, k + 1, n - k))
        ext = {"n": n, "k_errors": k, "rate": k / n if n else float("nan"), "lo": lo, "hi": hi}
        # prereg §6.3: DR9 is evaluated overall and separately per language
        by_lang: dict = {}
        for r, good in zip(rows, ok):
            lang = r.get("language") or r["run_id"].split("|")[2]
            by_lang.setdefault(lang, []).append(good)
        ext["by_language"] = {lg: {"n": len(v), "k_errors": sum(1 for x in v if not x),
                                   "rate": sum(1 for x in v if not x) / len(v)} for lg, v in sorted(by_lang.items())}
        out["extractor"] = ext
    trig_n = bool(nl["max"] > rm.DR9_MAX)
    if ext is not None:
        trig_e = bool(ext["rate"] > rm.DR9_MAX) or any(v["rate"] > rm.DR9_MAX for v in ext["by_language"].values())
        out["dr9_triggered"] = trig_n or trig_e
        out["dr9_text"] = ("triggered" if out["dr9_triggered"] else "not triggered") + \
            f" (extractor error {rm.en_pct(ext['rate'])}; highest needs_llm rate {rm.en_pct(nl['max'])}; threshold 5%)"
    else:
        out["dr9_triggered"] = True if trig_n else None
        out["dr9_text"] = (f"triggered by the needs_llm rate (highest {rm.en_pct(nl['max'])} > 5%)" if trig_n else
                           f"not triggered by the needs_llm rate (highest {rm.en_pct(nl['max'])}); extractor check "
                           "pending")
    return out


def describe(records, b, conf, fz, R, info, a, real: bool) -> None:
    kw = dict(n_boot=a.n_boot, seed=cf.BOOT_SEED)
    R["h1_desc"] = rm.h1_descriptives(conf, R.get("_strict_series"), **kw)
    R["rq1"] = rm.rq1_descriptives(conf)
    R["fig2a"] = rm.figure2a_table(conf)
    R["mcq"] = {"main": rm.mcq_replication(conf, **kw),
                "no_errata_questions": rm.mcq_replication(conf, exclude_questions=fz.errata_questions, **kw),
                "order": rm.mcq_order_agreement(conf)}
    R["rq2"] = {"ladder": rm.context_ladder(conf), "stubborn": rm.stubbornness(conf),
                "retrieval": rm.retrieval_decomposition(conf, fz.questions)}
    s = b.samples
    s = s[s["model"].isin(OPEN) & ~s["atom_id"].map(fz.meta["grader_validation"]).fillna(False).astype(bool)] \
        if len(s) else s
    R["h4_desc"] = rm.h4_descriptives(conf, s)
    R["crosstab"] = rm.signal_crosstab(conf)
    R["rq3_summary"] = rm.rq3_summary(R["main"].get("rq3") or {})
    R["drift"] = drift(conf, fz)
    R["drift"]["latest_bias"] = _safe(rm.latest_version_bias, conf, fz.atoms, n_boot=a.n_boot)
    R["runs"] = runs_summary(records, b, conf, info, real)
    R["api"] = api_summary(records, b.frame, conf, a, real)
    R["grader"] = grader_summary(conf, a)


# ------------------------------------------------------------------ coverage report
def coverage_md(cov: dict, K: rm.Keys, timings: dict, report: dict, meta: dict) -> str:
    L = [f"# Coverage of manuscript/main.md placeholders ({meta['mode']})", "",
         f"- root: `{meta['root_runs']}`; synthetic: {meta['synthetic']}; bootstrap B = {meta['n_boot']}, RQ3 "
         f"regime (b) splits = {meta['rq3_splits']}, re-randomisations = {meta['rerandomisations']}",
         f"- placeholders: {cov['n_placeholders']}; pending (no registry value): {cov['n_pending']}; filled by this "
         f"driver: {len(cov['filled'])}; still missing: {len(cov['missing'])}",
         f"- keys produced: {len(K)}; produced but unused by main.md: {len(cov['unused'])}; collisions with pre-run "
         f"registry keys: {len(cov['collisions'])}", "", "## Stage timings (s)", ""]
    L += [f"| {k} | {v} |" for k, v in timings.items()]
    L += ["", f"Grading: {report.get('n_graded', 0)} records in {timings.get('frame', 0)} s "
              f"(≈ {report.get('grading_per_s', 0)} records/s, including load_frozen and the A2 signals)", "",
          "## Pending placeholders not produced", "", "| key | reason |", "| --- | --- |"]
    L += [f"| `{k}` | {v} |" for k, v in sorted(cov["missing"].items())]
    L += ["", "## Keys produced but not used by main.md", ""] + [f"- `{k}`" for k in cov["unused"]]
    L += ["", "## Collisions (pre-run keys the driver would overwrite; --write refuses)", ""] + \
         [f"- `{k}`" for k in cov["collisions"]]
    L += ["", "## Filled placeholders", ""] + [f"- `{k}` = {K.rows[k][1]}" for k in cov["filled"]]
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ main
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="results_main")
    ap.add_argument("--root-runs", default=str(REAL_RUNS))
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--write", action="store_true")
    ap.add_argument("--until", choices=("grade", "audit", "all"), default="all")
    ap.add_argument("--skip-collect", action="store_true", help="đọc RunRecord đã thu (records/*.jsonl.gz)")
    ap.add_argument("--extracted")
    ap.add_argument("--audit-reference")
    ap.add_argument("--extractor-check")
    ap.add_argument("--run-date")
    ap.add_argument("--on-grader-crash", choices=("fail", "pending"),
                    help="bộ chấm 1.3.4 đệ quy vô hạn (xem crash_safe_grader): 'fail' (mặc định với dữ liệu thật) "
                         "hoặc 'pending' (chuyển sang trích LLM; mặc định khi tập dượt); quyết định của người dùng")
    ap.add_argument("--out")
    ap.add_argument("--grader", choices=("frozen", "dr9"), default="frozen",
                    help="frozen = code 1.3.5 (registered); dr9 = code 1.4.0, the DR9 correction (D90): separate work "
                         "and output folders; the label-audit sample drawn on 1.3.5 is reused, never redrawn")
    ap.add_argument("--jobs", type=int, default=1, help="số tiến trình chấm song song (cùng kết quả)")
    ap.add_argument("--skip-glmm", action="store_true", help="bỏ qua GLMM mô tả trong R (prereg §5.1.8)")
    ap.add_argument("--n-boot", type=int, default=cf.N_BOOT)
    ap.add_argument("--rq3-splits", type=int, default=cf.RQ3_REGIME_B_SPLITS)
    ap.add_argument("--rerandomisations", type=int, default=cf.RQ3_RERANDOMISATIONS)
    a = ap.parse_args(argv)
    root_runs = Path(a.root_runs)
    root_runs = (root_runs if root_runs.is_absolute() else ROOT / root_runs).resolve()
    real = root_runs == REAL_RUNS.resolve()
    synthetic = (root_runs / "_synthetic" / "manifest.json").exists()
    if real and synthetic:
        raise SystemExit("data/runs chứa dấu dữ liệu tổng hợp: dừng")
    if a.write:
        if not real or synthetic:
            raise SystemExit("--write chỉ cho dữ liệu thật (--root-runs data/runs), sau sự kiện mở khóa")
        if (a.n_boot, a.rq3_splits, a.rerandomisations) != (cf.N_BOOT, cf.RQ3_REGIME_B_SPLITS,
                                                            cf.RQ3_RERANDOMISATIONS):
            raise SystemExit("--write cần đúng hằng số đăng ký (B = 10.000, 500 lần chia, 500 lần chia lại)")
        if a.until != "all":
            raise SystemExit("--write chỉ với --until all")
    os.environ["VNSOC_GRADER"] = a.grader          # read by build_frame.grader_module (also in the worker processes)
    sfx = "_dr9" if a.grader == "dr9" else ""
    out = Path(a.out) if a.out else (ROOT / "results" / (("rehearsal" if not real else
                                                          ("main_dry_run" if a.dry_run else "main")) + sfx))
    out = (out if out.is_absolute() else ROOT / out)
    work = (ROOT / "data" / "processed" / f"analysis_main{sfx}") if real else (root_runs.parent /
                                                                                f"{root_runs.name}_analysis{sfx}")
    frozen_work = (ROOT / "data" / "processed" / "analysis_main") if real else (root_runs.parent /
                                                                               f"{root_runs.name}_analysis")
    audit_dir = (ROOT / "review" / "label_audit") if real else (root_runs.parent / f"{root_runs.name}_label_audit")
    out.mkdir(parents=True, exist_ok=True)
    proj = yaml.safe_load((ROOT / "configs" / "project.yaml").read_text(encoding="utf-8"))
    if float(proj["registered"]["gv_lcl_min"]) != rm.GV_LCL_MIN:
        raise SystemExit("gv_lcl_min trong configs/project.yaml khác hằng số của results_main")
    T = Timer()
    R: dict = {"meta": {"mode": "write" if a.write else "dry-run", "root_runs": root_runs.relative_to(ROOT).as_posix(),
                        "synthetic": synthetic, "n_boot": a.n_boot, "rq3_splits": a.rq3_splits,
                        "rerandomisations": a.rerandomisations, "generated": dt.datetime.now().isoformat(timespec="seconds")}}

    with T.stage("collect"):
        if a.skip_collect:
            records, info = read_records(root_runs), {"seconds_open": 0.0, "files": "skip-collect"}
            if not real:
                info["seconds_open"] = sum(float(r.get("seconds") or 0) for m in OPEN for r in
                                           _jsonl(root_runs / "open" / "raw" / f"{m}.jsonl")
                                           if (root_runs / "open" / "raw" / f"{m}.jsonl").exists())
        else:
            records, info = collect(root_runs, real, a.run_date)
            records = read_records(root_runs)          # through the unlock gate, as the analysis reads them
    R["collect"] = info
    print(f"  {len(records)} RunRecord")
    with T.stage("load_frozen"):
        fz = bf.load_frozen()
    with T.stage("frame"):
        policy = a.on_grader_crash or ("fail" if real else "pending")
        b = build(records, fz, load_extracted(a.extracted), policy, a.jobs)
    rep = dict(b.report)
    rep["n_graded"] = len(records)
    rep["grading_per_s"] = round(len(records) / max(T.t["frame"], 1e-9), 1)
    R["frame_report"] = rep
    print(f"  khung: {rep['n_greedy']} câu tham lam, {rep['n_samples']} mẫu A2; chờ trích LLM "
          f"{rep['n_needs_llm_pending']}; lỗi {rep['n_errors']}; bộ chấm đệ quy {rep['n_grader_recursion']}; "
          f"{rep['grading_per_s']} bản ghi/s")
    with T.stage("save_frame"):
        save_frame(b, work)
        n_wl = needs_llm_worklist(b, fz, work / "needs_llm_worklist.jsonl")
    R["needs_llm_worklist"] = {"n": n_wl, "path": (work / "needs_llm_worklist.jsonl").relative_to(ROOT).as_posix()}
    conf = bf.confirmatory_frame(b.frame)
    if a.until == "grade":
        print(f"dừng sau chấm: danh sách trích LLM {n_wl} câu → {R['needs_llm_worklist']['path']}")
        return 0
    claude = b.frame[b.frame["model"].isin(CLAUDE) & ~b.frame["grader_validation"].astype(bool)]
    with T.stage("audit_draw"):
        if a.grader == "dr9":
            # D90: the audit sample is the one drawn on the frozen grader's labels (Addendum 4 §7); it is redrawn from
            # the frozen frame, so audit_draw checks it is the same sample and never writes a different one
            ff = pd.read_parquet(frozen_work / "frame.parquet")
            fconf = bf.confirmatory_frame(ff)
            fcl = ff[ff["model"].isin(CLAUDE) & ~ff["grader_validation"].astype(bool)]
            sample, design, csample = audit_draw(fconf, fz, audit_dir, fcl)
        else:
            sample, design, csample = audit_draw(conf, fz, audit_dir, claude)
    R["audit_draw"] = {"n_sample": int(len(sample)), "dir": audit_dir.relative_to(ROOT).as_posix(),
                       "by_cell": sample.groupby("cell").size().to_dict(), "n_claude": int(len(csample))}
    print(f"  mẫu kiểm nhãn: {len(sample)} câu → {audit_dir.relative_to(ROOT)}")
    if a.until == "audit":
        return 0
    with T.stage("registered"):
        R["main"] = bf.run_main(b.frame, n_boot=a.n_boot, regime_b_splits=a.rq3_splits,
                                rerandomisations=a.rerandomisations)
    with T.stage("sensitivity"):
        sensitivity(b.frame, b, conf, fz, R, a)
    if a.audit_reference:
        with T.stage("label_audit"):
            label_audit_stage(conf, sample, a.audit_reference, R, a, csample)
    with T.stage("describe"):
        describe(records, b, conf, fz, R, info, a, real)
    if not a.skip_glmm:
        with T.stage("glmm"):
            R["glmm"] = glmm(conf, fz, out, work)
        print(f"  GLMM: {'xong' if R['glmm'].get('computed') else 'KHÔNG chạy được'} ({R['glmm'].get('n_rows')} dòng; "
              f"slot tham chiếu {R['glmm'].get('ref_slot')})")
    with T.stage("keys"):
        R["rule_h1"] = rm.reporting_rule_h1(R["main"]["h1"], {
            "b10": R["main"].get("h1_guideline_clusters"),
            "strict_sym": (R.get("strict") or {}).get("strict_symmetric"),
            "errata": (R.get("errata_corrected") or {}).get("h1"), "k1": (R["main"].get("h1_k1") or {}).get("h1")})
        R.pop("_strict_series", None)
        RJ = _jsonable(R)
        K = rm.build_keys(RJ)
        reg = json.loads(REGISTRY.read_text(encoding="utf-8"))
        cov = rm.coverage(K.rows.keys(), MANUSCRIPT.read_text(encoding="utf-8"), reg)
    R["timings"] = T.t
    RJ["timings"] = T.t
    (out / "results.json").write_text(json.dumps(RJ, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    (out / "keys.json").write_text(json.dumps({k: {"value": v, "display": d, "note": n}
                                               for k, (v, d, n) in K.rows.items()}, ensure_ascii=False, indent=1),
                                   encoding="utf-8")
    tables = out / "tables"
    tables.mkdir(exist_ok=True)
    R["crosstab"].to_csv(tables / "rq3_signal_crosstab.csv", index=False, encoding="utf-8")
    if R.get("label_audit"):
        R["label_audit"]["ppv"].to_csv(tables / "label_audit_ppv.csv", index=False, encoding="utf-8")
        R["label_audit"]["corrected"]["calibration"].to_csv(tables / "label_audit_calibration.csv", index=False,
                                                             encoding="utf-8")
    (out / "coverage.md").write_text(coverage_md(cov, K, T.t, rep, R["meta"]), encoding="utf-8")
    print(f"khóa: {len(K)}; placeholder chờ: {cov['n_pending']}, điền được {len(cov['filled'])}, còn thiếu "
          f"{len(cov['missing'])}; không dùng {len(cov['unused'])}; trùng khóa trước chạy {len(cov['collisions'])}")
    print(f"quy tắc báo cáo H1: {R['rule_h1']['option']} — {R['rule_h1']['text']}")
    print(f"→ {out.relative_to(ROOT)}/keys.json, coverage.md, results.json")
    if a.write:
        if cov["collisions"]:
            raise SystemExit(f"từ chối ghi: khóa trùng khóa trước chạy {cov['collisions']}")
        from vnsoc.numbers import put

        # D90 (DR9): grader 1.4.0 is primary and writes the plain keys; the frozen grader 1.3.5, reported alongside,
        # writes the same keys under the prefix 'g135.'
        pre = "g135." if a.grader == "frozen" else ""
        for k, (v, d, n) in K.rows.items():          # every value computed above; the puts run back to back
            put(pre + k, v, d, n)
        print(f"đã ghi {len(K)} khóa{(' (tiền tố ' + pre + ')') if pre else ''} vào results/numbers.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
