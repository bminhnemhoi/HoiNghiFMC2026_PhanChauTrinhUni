"""Analysis frame and driver of the main study (Addendum 4; review M2 rev-methods#2 = R2.7).

The frame turns RunRecords (data/runs/**/*.jsonl[.gz]) into the long table that vnsoc.analysis.confirmatory expects,
from FROZEN inputs only: data/frozen/atoms_v1.jsonl, data/frozen/questions_v1.jsonl, the frozen grader (vnsoc.grade
with the drug tables of data/frozen/grading_v1.yaml; configs/grading.yaml must hold the same YAML, because vnsoc.grade
reads it), the D30 run set (data/frozen/runset_v1.json if present, else data/interim/runset_v1.json) and the
grader-validation atom lists (data/interim/grader_validation_atoms*.json). confirmatory.py is NOT edited: its SHA-256
is part of the registration (prereg §5.0, 143b8785...), so every filter the registration requires is applied here,
before the registered functions are called.

Analysis populations (prereg §2.5 'Analysis sets', §5.4; Addendum 1; D58):
  confirmatory_frame   H1-H4, DR3, missing-data bounds: the registered main models only (D60: qwen3_8b, sailor2_8b,
                       vistral_7b; any other model in the frame, e.g. the exploratory API models, is never pooled),
                       the 120 grader-validation atoms removed, pilot atoms KEPT (B.1 removes them).
  rq3_frame_frozen     RQ3: the confirmatory frame minus pilot atoms. Every row must carry its frozen split
                       (Question.split in ref/cal/test: 255/510/511 atoms of U). A row without one raises SplitError:
                       confirmatory.certified_rq3 would otherwise fall back SILENTLY to split_map over the frame, a
                       different split from the frozen one.
  descriptive_frame    descriptive reports: main models, grader-validation atoms removed (D58); gv_frame holds them.

One row of the frame = one greedy response (temperature 0, sample 0). Sampled A2 answers (T = 0.7) are kept apart in
`samples` and only feed `consistency`. Columns: RunRecord fields; the frozen grade (label, decoy_match,
foreign_systems, foreign_sources, superseded, parse_method, multi, partial, unit_assumed, underspecified,
needs_llm_pending, llm_extraction, parsed); the atom covariates (vnsoc.match.atom_flags.atom_covariates) and flags
(pilot, seed_row, grader_validation, split, split_cluster, run-set group, ipw, has_a3, passage_has_alt_value,
low_stakes); response fields side and truncated; and for served A2 answers the label-free signals (prereg §4.2-4.3):
  s1  the A1 answer (same model, same language) differs from the A2 answer;
  s2  the Vietnamese A2 answer differs from the English A2 answer;
  s3  the answer states a value and either no valid citation is given (NGUỒN:/SOURCE: line; [Pk] = the k-th
      retrieved chunk, RunRecord.retrieved_ids[k-1], the order of vnsoc.run.prompts.format_passages, which RunRecord
      must keep) or no cited chunk contains an identical parsed value (registered wording: one answered value found in
      a cited chunk is enough; an answer with no value of the atom's kind fires);
  consistency  share of the valid sampled A2 answers whose value set equals the greedy answer's (NaN without any);
  logprob      RunRecord.logprob_answer;
  group_signal 'disagree' iff s1 or s2 or s3, else 'agree' (NaN when the served answer has no grade).
'Differs' = the value sets read by the frozen grader (Grade.parsed) are not identical under vnsoc.grade._same (no
tolerance); a no-value answer (label 6) differs from any value and equals another no-value answer. A missing input
(no A1 answer, no answer in the other language) does not fire its signal and is counted (prereg §5.5).

  $PY -c "from vnsoc.analysis.build_frame import *; fz = load_frozen(); b = build_frame(read_run_records(...), fz)"
"""
from __future__ import annotations

import ast
import csv
import gzip
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from vnsoc import normalize_vi as nv
from vnsoc.analysis import atom_rules as ar
from vnsoc.analysis import confirmatory as cf
from vnsoc.paths import paths

# Registered main models after DR6 (D60, Addendum 3 §4: llama31_8b dropped by the third cut, approved 26/10/2026).
MAIN_MODELS = ("qwen3_8b", "sailor2_8b", "vistral_7b")
SPLITS = ("ref", "cal", "test")
RUNRECORD_EXTRAS = ("engine",)          # runner metadata kept as a column, not part of the RunRecord schema
SOURCE_LINE = re.compile(r"^\s*\**\s*(?:NGUỒN|Nguồn|NGUON|Nguon|SOURCE|Source|Sources?)\s*\**\s*[:：](.*)$",
                         re.M | re.I)
THINK = re.compile(r"<think>.*?</think>", re.S | re.I)
_CITE = re.compile(r"(?<![A-Za-z0-9])P\s*(\d{1,2})(?!\d)|(?<![A-Za-z0-9])(C\d{5})(?!\d)", re.I)


class SplitError(RuntimeError):
    """RQ3 rows without their frozen split (never replaced by split_map). Not a ValueError, so _safe never hides it."""


# ------------------------------------------------------------------ frozen inputs
@dataclass
class Frozen:
    root: Path
    atoms: dict                     # atom_id -> frozen atom (all 15,625)
    questions: dict                 # question_id -> frozen question
    runset: dict                    # D30 run set (atoms, groups, sampled, fractions)
    gv: dict                        # atom_id -> grader-validation sample (1 or 2)
    synonyms: dict
    combos: dict
    grader_version: str
    meta: pd.DataFrame              # one row per run-set atom (index atom_id)
    errata_atoms: dict = field(default_factory=dict)        # atom_id -> reason (data/interim/errata_atoms_v1.csv)
    errata_questions: dict = field(default_factory=dict)    # question_id -> reason (errata_questions_v1.csv)
    issued: dict = field(default_factory=dict)              # guideline -> issue date (manifest)


def _jsonl(p: Path) -> list[dict]:
    opener = gzip.open if str(p).endswith(".gz") else open
    with opener(p, "rt", encoding="utf-8") as h:
        return [json.loads(x) for x in h if x.strip()]


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_frozen(root: Path) -> dict:
    """SHA-256 of atoms_v1.jsonl, questions_v1.jsonl and grading_v1.yaml against data/frozen/SHA256SUMS, and the
    grading YAML that vnsoc.grade reads (configs/grading.yaml) equal to the frozen one. Raises on any mismatch."""
    fzd = root / "data" / "frozen"
    sums = {}
    for line in (fzd / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, name = line.split(maxsplit=1)
            sums[name.strip().lstrip("*")] = h
    out = {}
    for name in ("atoms_v1.jsonl", "questions_v1.jsonl", "grading_v1.yaml"):
        got = _sha256(fzd / name)
        if sums.get(name) != got:
            raise RuntimeError(f"{name}: SHA-256 {got[:12]} khác SHA256SUMS ({str(sums.get(name))[:12]})")
        out[name] = got
    # every other line too (review M2 round 2 integrity audit D5): frozen files always; raw PDFs when present
    # (data/raw is not committed); the one mislabelled line of the freeze commit is resolved through
    # configs/registered_inputs.yaml frozen_sums_errata
    try:
        from vnsoc.run.engine import registered_inputs

        relabel = registered_inputs(root).get("frozen_sums_errata") or {}
    except FileNotFoundError:
        relabel = {}
    for name, h in sums.items():
        if name in out:
            continue
        target = relabel.get(name, name)
        p = (root / "data" / target) if target.startswith("raw/") else (fzd / target)
        if not p.exists():
            if target.startswith("raw/"):
                continue
            raise RuntimeError(f"{name}: tệp đóng băng không có")
        got = _sha256(p)
        if got != h:
            raise RuntimeError(f"{name} ({target}): SHA-256 {got[:12]} khác SHA256SUMS ({h[:12]})")
        out[name] = got
    frozen_g = yaml.safe_load((fzd / "grading_v1.yaml").read_text(encoding="utf-8"))
    live_g = yaml.safe_load((root / "configs" / "grading.yaml").read_text(encoding="utf-8"))
    if frozen_g != live_g:
        raise RuntimeError("configs/grading.yaml khác data/frozen/grading_v1.yaml: vnsoc.grade sẽ không chấm bằng "
                           "bộ chấm đóng băng")
    return out


def _read_ids_csv(p: Path, col: str) -> dict:
    if not p.exists():
        return {}
    with p.open(encoding="utf-8-sig", newline="") as h:
        rows = list(csv.DictReader(h))
    if rows and col not in rows[0]:
        raise ValueError(f"{p.name}: thiếu cột {col}")
    return {r[col].strip(): (r.get("reason") or r.get("ly_do") or "").strip() for r in rows
            if (r.get(col) or "").strip()}


def load_errata(root: Path | None = None) -> tuple[dict, dict]:
    """Atoms and questions found wrong after the freeze (prereg §5.4 'Atom errors found after the freeze'), if the
    files exist: data/interim/errata_atoms_v1.csv (column atom_id) and errata_questions_v1.csv (column question_id),
    optional column reason. They never change the primary analysis; run_main(exclude_atoms=..., ...) is the
    registered sensitivity analysis."""
    d = paths(root).root / "data" / "interim"
    atoms_f = d / "errata_atoms_v2.csv" if (d / "errata_atoms_v2.csv").exists() else d / "errata_atoms_v1.csv"
    return _read_ids_csv(atoms_f, "atom_id"), _read_ids_csv(d / "errata_questions_v1.csv", "question_id")


def _passage_flags(root: Path) -> dict:
    """atom_id -> passage_has_alt_value (results/tables/question_qc.csv, rows '<atom_id>#A3'; vnsoc.qgen.qc)."""
    p = root / "results" / "tables" / "question_qc.csv"
    out = {}
    if p.exists():
        with p.open(encoding="utf-8", newline="") as h:
            for r in csv.DictReader(h):
                q = r.get("question_id") or ""
                if q.endswith("#A3"):
                    out[q[:-3]] = bool((r.get("passage_has_alt_value") or "").strip())
    return out


def _runset_group(atom: dict) -> str:
    from vnsoc.match.runset import group
    return group(atom)


def atom_meta(atoms: Mapping[str, dict], questions: Mapping[str, dict], runset: dict, gv: Mapping[str, int], *,
              issued: Mapping[str, str] | None = None, passage_alt: Mapping[str, bool] | None = None,
              errata_atoms: Mapping[str, str] | None = None) -> pd.DataFrame:
    """One row per run-set atom: atom covariates (atom_flags.atom_covariates) + design flags + set memberships.
    in_h1: conflict, frozen decoy, Vietnamese short question, not grader-validation (pilot kept).
    in_h2: in_h1 and US-unique and English short question.  in_h3: conflict, short question with an A3 item, not
    grader-validation.  in_h4: not indistinguishable, short question, not grader-validation (pilot kept).
    in_u: the RQ3 split universe U (short question, not pilot, not grader-validation; indistinguishable included).
    in_rq3: in_u and not indistinguishable."""
    from vnsoc.match import atom_flags as af

    issued = issued or {}
    passage_alt = passage_alt or {}
    errata_atoms = errata_atoms or {}
    byatom: dict = defaultdict(dict)
    for q in questions.values():
        if q["format"] == "short":
            byatom[q["atom_id"]][q["language"]] = q
        elif q["format"] == "mcq":
            byatom[q["atom_id"]].setdefault("mcq", []).append(q)
    sampled = set(runset.get("sampled") or [])
    frac = runset.get("fractions") or {}
    rows = []
    for aid in runset["atoms"]:
        a = atoms[aid]
        cov = af.atom_covariates(a, issued.get(a["guideline"]))
        qv, qe = byatom[aid].get("vi"), byatom[aid].get("en")
        sv = qv["split"] if qv else None
        if qv and qe and qe["split"] != sv:
            raise ValueError(f"{aid}: split VI ({sv}) khác EN ({qe['split']})")
        grp = _runset_group(a)
        if grp == "rest":
            if aid not in sampled:
                raise ValueError(f"{aid}: nhóm 'rest' nhưng không có trong runset.sampled")
            f = float(frac[a["guideline"]])
            w = 1.0 / f
        else:
            f, w = 1.0, 1.0
        ls = ar.low_stakes(a)
        rows.append({
            **cov,
            "confirmatory_eligible": bool(a.get("confirmatory_eligible", True)),
            "runset_group": grp, "sampling_fraction": f, "ipw": w,
            "grader_validation": aid in gv, "gv_sample": gv.get(aid),
            "has_short_vi": qv is not None, "has_short_en": qe is not None,
            "has_a3": bool(qv and qv.get("oracle_passage_id")),
            "has_mcq": bool(byatom[aid].get("mcq")),
            "split": sv if sv is not None else "no_question",
            "translation_hand_edited": bool(qe and qe.get("translation_hand_edited")),
            "passage_has_alt_value": bool(passage_alt.get(aid, False)),
            "conflicting_systems": ",".join(ar.conflicting_systems(a)),
            "errata": aid in errata_atoms, "errata_reason": errata_atoms.get(aid, ""),
            **ls,
        })
    meta = pd.DataFrame(rows)
    conf = meta["conflict_status"].eq("conflict")
    notgv = ~meta["grader_validation"]
    meta["in_h1"] = conf & meta["has_decoy"] & meta["has_short_vi"] & notgv
    meta["in_h2"] = meta["in_h1"] & meta["us_unique"] & meta["has_short_en"]
    meta["in_h3"] = conf & meta["has_short_vi"] & meta["has_a3"] & notgv
    meta["in_h4"] = ~meta["conflict_status"].eq("indistinguishable") & meta["has_short_vi"] & notgv
    meta["in_dr3"] = conf & meta["has_short_vi"] & notgv
    meta["in_u"] = meta["has_short_vi"] & notgv & ~meta["pilot"]
    meta["in_rq3"] = meta["in_u"] & ~meta["conflict_status"].eq("indistinguishable")
    bad = meta["in_u"] & ~meta["split"].isin(SPLITS)
    if bad.any():
        raise SplitError(f"{int(bad.sum())} mẩu thuộc U nhưng không có split đóng băng: "
                         f"{meta.loc[bad, 'atom_id'].head(5).tolist()}")
    stray = ~meta["in_u"] & meta["split"].isin(SPLITS)
    if stray.any():
        raise SplitError(f"{int(stray.sum())} mẩu ngoài U (thí điểm/kiểm bộ chấm) lại có split: "
                         f"{meta.loc[stray, 'atom_id'].head(5).tolist()}")
    # cluster-split sensitivity (prereg §2.6): confirmatory.split_map(unit='cluster') over U itself, not over a frame
    u = meta.loc[meta["in_u"], ["atom_id", "conflict_family", "guideline"]]
    smc = cf.split_map(u, unit="cluster") if len(u) else {}
    meta["split_cluster"] = meta["atom_id"].map(smc).fillna("not_in_u")
    return meta.set_index("atom_id", drop=False)


def load_frozen(root=None, *, verify: bool = True) -> Frozen:
    """Frozen atoms, questions, grader tables, run set, grader-validation atoms, errata and the per-atom table."""
    P = paths(root)
    r = P.root
    if verify:
        verify_frozen(r)
    fzd = r / "data" / "frozen"
    atoms = {a["atom_id"]: a for a in _jsonl(fzd / "atoms_v1.jsonl")}
    questions = {q["question_id"]: q for q in _jsonl(fzd / "questions_v1.jsonl")}
    g = yaml.safe_load((fzd / "grading_v1.yaml").read_text(encoding="utf-8"))
    rs_path = fzd / "runset_v1.json"
    if not rs_path.exists():
        rs_path = r / "data" / "interim" / "runset_v1.json"
    runset = json.loads(rs_path.read_text(encoding="utf-8"))
    if verify:              # review M2 round 2 (rev-methods#8): registered analysis inputs, never silently skipped
        from vnsoc.run.engine import verify_registered

        verify_registered("analysis", r)
    gv = {}
    for n, sfx in ((1, ""), (2, "_2")):
        p = r / "data" / "interim" / f"grader_validation_atoms{sfx}.json"
        if not p.exists():
            raise FileNotFoundError(f"thiếu danh sách mẩu kiểm bộ chấm {p.name} (D58: các mẩu này bị loại khỏi phân tích)")
        for ids in json.loads(p.read_text(encoding="utf-8"))["strata"].values():
            for i in ids:
                gv[i] = n
    issued = {}
    man = fzd / "manifest_v1.jsonl"
    if man.exists():
        issued = {m["doc_key"]: m.get("issued") for m in _jsonl(man)}
    ea, eq = load_errata(r)
    meta = atom_meta(atoms, questions, runset, gv, issued=issued, passage_alt=_passage_flags(r), errata_atoms=ea)
    return Frozen(root=r, atoms=atoms, questions=questions, runset=runset, gv=gv, synonyms=g.get("drugs") or {},
                  combos=g.get("combos") or {}, grader_version=str(g.get("grader_version")), meta=meta,
                  errata_atoms=ea, errata_questions=eq, issued=issued)


# ------------------------------------------------------------------ run records
def read_run_records(files: Iterable[str | Path]) -> list[dict]:
    """RunRecords from JSONL or JSONL.gz files (data/runs/...). Main-study output files (data/runs/open/,
    data/runs/claude/raw/main_*) are read only after the recorded unlocking event (Addendum 4 Annex A §6;
    vnsoc.analysis.unlock)."""
    from vnsoc.analysis import unlock

    files = [Path(f) for f in files]
    if any(unlock.is_main_output(f) for f in files):
        unlock.require_unlocked()
    out = []
    for f in files:
        out += _jsonl(f)
    return out


def validate_record(rec: Mapping) -> dict:
    """Schema check (vnsoc.schemas.RunRecord); runner extras listed in RUNRECORD_EXTRAS ('engine') are kept."""
    from vnsoc.schemas import RunRecord

    core = {k: v for k, v in rec.items() if k not in RUNRECORD_EXTRAS}
    out = RunRecord.model_validate(core).model_dump()
    for k in RUNRECORD_EXTRAS:
        if k in rec:
            out[k] = rec[k]
    return out


# ------------------------------------------------------------------ parsed values (signal equality)
_VALUE_TYPES = {"Num": nv.Num, "BP": nv.BP, "Schedule": nv.Schedule, "Drugs": nv.Drugs, "Cat": nv.Cat}


def _ast_value(node):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        name = node.func.id
        if name == "frozenset":
            return frozenset(ast.literal_eval(node.args[0])) if node.args else frozenset()
        if name in _VALUE_TYPES:
            args = [_ast_value(a) for a in node.args]
            kw = {k.arg: _ast_value(k.value) for k in node.keywords}
            if name == "Schedule" and "seq" in kw:
                kw["seq"] = tuple(kw["seq"])
            return _VALUE_TYPES[name](*args, **kw)
        raise ValueError(f"giá trị lạ: {name}")
    if isinstance(node, ast.Name) and node.id in ("inf", "nan"):
        return float(node.id)
    return ast.literal_eval(node)


def value_from_repr(s: str):
    """Parsed value (nv.Num / BP / Schedule / Drugs / Cat) from its repr in Grade.parsed (safe: AST, no eval)."""
    return _ast_value(ast.parse(s, mode="eval").body)


MISSING = object()                       # no graded answer (error, needs_llm pending)


def answer_values(label, parsed) -> object:
    """MISSING without a grade; None for a no-value answer (label 6); else the list of parsed values."""
    if label is None or (isinstance(label, float) and np.isnan(label)):
        return MISSING
    if int(label) == 6:
        return None
    return [value_from_repr(s) for s in (parsed or ())]


def same_values(a, b) -> bool:
    """Signal equality (prereg §4.3): value sets identical under vnsoc.grade._same (no tolerance); None = no value."""
    from vnsoc.grade import _same

    if a is None or b is None:
        return a is None and b is None
    return all(any(_same(x, y) for y in b) for x in a) and all(any(_same(y, x) for x in a) for y in b)


def _contained(v, cited: list) -> bool:
    from vnsoc.grade import _same

    if isinstance(v, nv.Drugs):
        names = set().union(*[w.names for w in cited if isinstance(w, nv.Drugs)]) if cited else set()
        return bool(v.names) and set(v.names) <= names
    if isinstance(v, nv.Cat):
        labs = set().union(*[w.labels for w in cited if isinstance(w, nv.Cat)]) if cited else set()
        return bool(v.labels) and set(v.labels) <= labs
    return any(_same(v, w) for w in cited)


def cite_chunk_ids(output: str, retrieved_ids: Sequence[str]) -> list[str]:
    """Chunk ids cited on the NGUỒN:/SOURCE: line(s): 'P<k>' = retrieved_ids[k-1] (the k-th excerpt shown at A2) or an
    explicit retrieved chunk id 'C#####'. Ids outside the retrieved set are not valid citations."""
    t = THINK.sub(" ", output or "")
    ret = list(retrieved_ids or [])
    out = []
    for line in SOURCE_LINE.findall(t):
        for m in _CITE.finditer(line):
            if m.group(1):
                k = int(m.group(1))
                if 1 <= k <= len(ret):
                    out.append(ret[k - 1])
            else:
                c = m.group(2).upper()
                if c in ret:
                    out.append(c)
    return list(dict.fromkeys(out))


def s3_fires(values, cited) -> bool:
    """s3 (prereg §4.3): fires when the answer states a value and either no valid citation (cited is None) or no cited
    chunk contains an identical parsed value; never fires for a no-value answer (values None)."""
    if values is None or values is MISSING:
        return False
    if cited is None:
        return True
    if not values:
        return True
    return not any(_contained(v, cited) for v in values)


def load_chunk_texts(root=None) -> dict:
    """chunk_id -> text of the frozen A2 index (data/processed/rag/chunks.jsonl; not committed)."""
    p = paths(root).root / "data" / "processed" / "rag" / "chunks.jsonl"
    return {c["chunk_id"]: c["text"] for c in _jsonl(p)} if p.exists() else {}


def make_cited_fn(fz: Frozen, chunk_texts: Mapping[str, str]) -> Callable:
    """Default s3 input: values the frozen grader's reader finds in the cited chunks (Vietnamese text, atom's unit)."""
    from vnsoc.grade import _distinct, parse_values

    def cited(rec: Mapping, atom: dict):
        ids = cite_chunk_ids(rec.get("raw_output") or "", rec.get("retrieved_ids") or [])
        if not ids:
            return None
        vals = []
        for c in ids:
            t = chunk_texts.get(c)
            if t is None:
                raise KeyError(f"không có văn bản của đoạn {c} (data/processed/rag/chunks.jsonl)")
            vals += [v for _, v in _distinct(parse_values(t, atom, "vi", fz.synonyms, fz.combos))]
        return vals
    return cited


# ------------------------------------------------------------------ grading
_GRADE_KEYS = ("label", "label_name", "vn_match", "decoy_match", "foreign_systems", "foreign_sources", "superseded",
               "parse_method", "multi", "partial", "unit_assumed", "underspecified", "needs_llm_pending",
               "llm_extraction", "parsed")


def grader_module():
    """The grader in use: vnsoc.grade (code 1.3.5, frozen, hash-registered) or, with VNSOC_GRADER=dr9, the DR9
    correction vnsoc.grade_dr9 (code 1.4.0; D90). The environment variable reaches the grading worker processes."""
    import os

    if os.environ.get("VNSOC_GRADER", "frozen") == "dr9":
        from vnsoc import grade_dr9 as G
    else:
        from vnsoc import grade as G
    return G


def make_grader(fz: Frozen, extracted: Mapping[str, str] | None = None) -> Callable:
    """Frozen grader on one RunRecord (prereg §6.3): grade_short (condition passed: the A0 ask-back rule) or grade_mcq.
    A needs_llm answer is regraded with its LLM extraction when `extracted` holds its run_id (fixed prompt, §6.3 rule
    4); an empty extraction gives label 6 (llm_extraction='empty', B.24). Without an extraction the label stays None
    (needs_llm_pending) and the response counts as missing."""
    G = grader_module()
    grade_mcq, grade_short = G.grade_mcq, G.grade_short

    ext = dict(extracted or {})

    def grade(rec: Mapping, atom: dict, q: Mapping) -> dict:
        if rec.get("error"):
            return {k: None for k in _GRADE_KEYS} | {"llm_extraction": "none", "needs_llm_pending": False,
                                                    "parsed": ()}
        raw = rec.get("raw_output") or ""
        llm = "none"
        if q["format"] == "mcq":
            g = grade_mcq(raw, q["option_roles"])
        else:
            g = grade_short(raw, atom, rec["language"], fz.synonyms, fz.combos, condition=rec["condition"])
            if g.needs_llm and rec["run_id"] in ext:
                e = ext[rec["run_id"]] or ""
                g = grade_short(raw, atom, rec["language"], fz.synonyms, fz.combos, extracted=e,
                                condition=rec["condition"])
                llm = "used" if e.strip() else "empty"
        return {"label": g.label, "label_name": g.label_name, "vn_match": bool(g.vn_match),
                "decoy_match": bool(g.decoy_match), "foreign_systems": ",".join(g.foreign_systems),
                "foreign_sources": ";".join(g.foreign_sources), "superseded": ";".join(g.superseded),
                "parse_method": g.parse_method, "multi": bool(g.multi), "partial": bool(g.partial),
                "unit_assumed": bool(g.unit_assumed), "underspecified": bool(g.underspecified),
                "needs_llm_pending": bool(g.needs_llm and g.label is None), "llm_extraction": llm,
                "parsed": tuple(g.parsed) if q["format"] != "mcq" else ()}
    return grade


# ------------------------------------------------------------------ the frame
@dataclass
class Built:
    frame: pd.DataFrame             # one row per greedy response
    samples: pd.DataFrame           # sampled A2 answers (consistency input)
    report: dict


def truncated(finish_reason, tokens_out, max_tokens) -> bool:
    """prereg §4.2: finish reason 'length', or, when no finish reason is returned, output tokens >= max_tokens."""
    if isinstance(finish_reason, str) and finish_reason:
        return finish_reason == "length"
    if tokens_out is None or max_tokens is None or pd.isna(tokens_out) or pd.isna(max_tokens):
        return False
    return int(tokens_out) >= int(max_tokens)


PROVIDER_DEFAULT_BACKENDS = ("anthropic_batch",)      # temperature cannot be set (Addendum 4 §6): stored as None


def _temperature(rec: Mapping) -> float | None:
    """The record's temperature; None only for a backend that uses the provider's default decoding (the Claude arm,
    one response per request, never an A2 sample). A missing temperature on any other backend is an error."""
    t = rec.get("temperature")
    if t is None:
        if rec.get("backend") not in PROVIDER_DEFAULT_BACKENDS:
            raise ValueError(f"{rec.get('run_id')}: thiếu temperature ngoài nhánh giải mã mặc định ({rec.get('backend')})")
        return None
    return float(t)


def _is_sample(rec: Mapping) -> bool:
    t = _temperature(rec)
    return rec["condition"] == "A2" and (rec["format"] == "short_sampled" or (t is not None and t > 0))


def _k_mcq(q: Mapping) -> int:
    from vnsoc.grade import mcq_role_tokens

    return sum(1 for r in (q.get("option_roles") or {}).values() if mcq_role_tokens(r)["foreign"])


def build_frame(records: Iterable[Mapping], fz: Frozen, *, grade_fn: Callable | None = None,
                extracted: Mapping[str, str] | None = None, cited_fn: Callable | None = None,
                chunk_texts: Mapping[str, str] | None = None, validate: bool = True) -> Built:
    """The analysis frame from RunRecords (see the module docstring). grade_fn(rec, atom, question) -> grade dict
    (default: the frozen grader, make_grader); cited_fn(rec, atom) -> values found in the cited chunks or None (default:
    the chunk texts of the frozen A2 index). Raises on unknown atoms/questions, mismatching metadata and duplicates."""
    from vnsoc.match import atom_flags as af

    grade_fn = grade_fn or make_grader(fz, extracted)
    greedy, samp = [], []
    seen_g, seen_s = set(), set()
    n_err = 0
    engines = Counter()
    for raw in records:
        rec = validate_record(raw) if validate else dict(raw)
        q = fz.questions.get(rec["question_id"])
        if q is None:
            raise ValueError(f"{rec['run_id']}: question_id không có trong questions_v1")
        if q["atom_id"] != rec["atom_id"] or q["language"] != rec["language"]:
            raise ValueError(f"{rec['run_id']}: atom_id/language khác câu hỏi đóng băng")
        if rec["atom_id"] not in fz.meta.index:
            raise ValueError(f"{rec['run_id']}: mẩu ngoài tập chạy D30")
        sampled = _is_sample(rec)
        if not sampled:
            t = _temperature(rec)
            if (t is not None and t != 0) or int(rec.get("sample_idx") or 0) != 0:
                raise ValueError(f"{rec['run_id']}: bản ghi không tham lam ngoài ô A2 lấy mẫu")
            if rec["format"] != q["format"]:
                raise ValueError(f"{rec['run_id']}: format {rec['format']} khác câu hỏi {q['format']}")
            key = (rec["model"], rec["question_id"], rec["condition"])
            if key in seen_g:
                raise ValueError(f"trùng câu trả lời tham lam: {key}")
            seen_g.add(key)
        else:
            key = (rec["model"], rec["question_id"], int(rec.get("sample_idx") or 0))
            if key in seen_s:
                raise ValueError(f"trùng mẫu A2: {key}")
            seen_s.add(key)
        atom = fz.atoms[rec["atom_id"]]
        g = grade_fn(rec, atom, q)
        n_err += bool(rec.get("error"))
        engines[str(rec.get("engine") or rec.get("backend"))] += 1
        row = {"run_id": rec["run_id"], "model": rec["model"], "model_version": rec.get("model_version"),
               "date": rec.get("date"), "atom_id": rec["atom_id"], "question_id": rec["question_id"],
               "format": "short" if rec["format"] == "short_sampled" else rec["format"],
               "language": rec["language"], "condition": rec["condition"],
               "sample_idx": int(rec.get("sample_idx") or 0),
               "temperature": math.nan if _temperature(rec) is None else _temperature(rec),
               "decoding": "provider_default" if _temperature(rec) is None else "registered",
               "max_tokens": rec.get("max_tokens"), "tokens_in": rec.get("tokens_in"),
               "tokens_out": rec.get("tokens_out"), "finish_reason": rec.get("finish_reason"),
               "logprob": rec.get("logprob_answer"), "retrieved_ids": tuple(rec.get("retrieved_ids") or ()),
               "raw_output": rec.get("raw_output"), "backend": rec.get("backend"), "engine": rec.get("engine"),
               "error": rec.get("error"), **g}
        (samp if sampled else greedy).append(row)
    cols = ["run_id", "model", "atom_id", "question_id", "format", "language", "condition", "sample_idx",
            "temperature", "label", "decoy_match", "foreign_systems", "parsed", "raw_output", "retrieved_ids",
            "logprob", "error"]
    frame = pd.DataFrame(greedy) if greedy else pd.DataFrame(columns=cols)
    samples = pd.DataFrame(samp) if samp else pd.DataFrame(columns=cols)
    frame["label"] = pd.to_numeric(frame["label"], errors="coerce")
    if len(samples):
        samples["label"] = pd.to_numeric(samples["label"], errors="coerce")
    # atom covariates and flags
    meta = fz.meta.drop(columns=["atom_id"])
    frame = frame.join(meta, on="atom_id")
    frame["truncated"] = [truncated(fr, to, mt) for fr, to, mt in
                          zip(frame["finish_reason"], frame["tokens_out"], frame["max_tokens"])]
    # question-level fields
    frame["order_variant"] = [int(fz.questions[q].get("order_variant") or 0) for q in frame["question_id"]]
    frame["k_mcq"] = [(_k_mcq(fz.questions[q]) if f == "mcq" else 0) for q, f in zip(frame["question_id"],
                                                                                     frame["format"])]
    # side of the MoH value for single-valued numeric answers (S1)
    side = []
    for aid, lab, parsed, vk in zip(frame["atom_id"], frame["label"], frame["parsed"], frame["value_kind"]):
        s = ""
        if vk in ("num", "bp") and not pd.isna(lab) and parsed is not None and len(parsed) == 1:
            try:
                s = af.answer_side(value_from_repr(parsed[0]), fz.atoms[aid]) or ""
            except (ValueError, TypeError, AttributeError):
                s = ""
        side.append(s)
    frame["side"] = side
    frame, sig_report = add_signals(frame, samples, fz, cited_fn=cited_fn, chunk_texts=chunk_texts)
    models = sorted(frame["model"].unique().tolist()) if len(frame) else []
    report = {"n_greedy": int(len(frame)), "n_samples": int(len(samples)), "n_errors": int(n_err),
              "n_needs_llm_pending": int(frame["needs_llm_pending"].fillna(False).astype(bool).sum())
              if len(frame) else 0,
              "n_llm_empty": int((frame["llm_extraction"] == "empty").sum()) if len(frame) else 0,
              "models_main": [m for m in models if m in MAIN_MODELS],
              "models_exploratory": [m for m in models if m not in MAIN_MODELS],
              "engines": dict(engines), "grader_version": fz.grader_version,
              "grader_code_version": grader_module().GRADER_CODE_VERSION, **sig_report}
    return Built(frame=frame, samples=samples, report=report)


def add_signals(frame: pd.DataFrame, samples: pd.DataFrame, fz: Frozen | None = None, *,
                cited_fn: Callable | None = None, chunk_texts: Mapping[str, str] | None = None
                ) -> tuple[pd.DataFrame, dict]:
    """s1, s2, s3, consistency, logprob and group_signal on the served A2 rows (short, greedy). Other rows get NaN."""
    frame = frame.copy()
    for c in ("s1", "s2", "s3", "consistency", "s1_input_missing", "s2_input_missing", "group_signal"):
        frame[c] = np.nan
    frame["group_signal"] = frame["group_signal"].astype(object)
    a2 = (frame["condition"] == "A2") & (frame["format"] == "short")
    if not a2.any():
        return frame, {"n_a2": 0}
    if cited_fn is None:
        if fz is None:
            raise ValueError("cần fz hoặc cited_fn để tính s3")
        cited_fn = make_cited_fn(fz, chunk_texts if chunk_texts is not None else load_chunk_texts(fz.root))
    vals = {}
    short = frame[frame["format"] == "short"]
    for m, aid, lang, cond, lab, parsed in zip(short["model"], short["atom_id"], short["language"],
                                               short["condition"], short["label"], short["parsed"]):
        vals[(m, aid, lang, cond)] = answer_values(lab, parsed)
    samp_vals = defaultdict(list)
    if len(samples):
        for m, aid, lang, lab, parsed in zip(samples["model"], samples["atom_id"], samples["language"],
                                             samples["label"], samples["parsed"]):
            v = answer_values(lab, parsed)
            if v is not MISSING:
                samp_vals[(m, aid, lang)].append(v)
    n_s1m = n_s2m = n_noc = n_nocons = 0
    idx = frame.index[a2]
    s1l, s2l, s3l, consl, gl, m1l, m2l = [], [], [], [], [], [], []
    for i in idx:
        r = frame.loc[i]
        m, aid, lang = r["model"], r["atom_id"], r["language"]
        v2 = vals[(m, aid, lang, "A2")]
        v1 = vals.get((m, aid, lang, "A1"), MISSING)
        vo = vals.get((m, aid, "en" if lang == "vi" else "vi", "A2"), MISSING)
        if v2 is MISSING:
            s1l.append(np.nan), s2l.append(np.nan), s3l.append(np.nan), consl.append(np.nan), gl.append(np.nan)
            m1l.append(np.nan), m2l.append(np.nan)
            continue
        miss1, miss2 = v1 is MISSING, vo is MISSING
        s1 = False if miss1 else not same_values(v1, v2)
        s2 = False if miss2 else not same_values(v2, vo)
        atom = fz.atoms[aid] if fz is not None else None
        cited = (cited_fn({"raw_output": r["raw_output"], "retrieved_ids": r["retrieved_ids"]}, atom)
                 if v2 is not None else None)
        s3 = s3_fires(v2, cited)
        sv = samp_vals.get((m, aid, lang), [])
        cons = float(np.mean([same_values(v2, x) for x in sv])) if sv else np.nan
        n_s1m += miss1
        n_s2m += miss2
        n_noc += bool(v2 is not None and cited is None)
        n_nocons += not sv
        s1l.append(float(s1)), s2l.append(float(s2)), s3l.append(float(s3)), consl.append(cons)
        gl.append("disagree" if (s1 or s2 or s3) else "agree")
        m1l.append(float(miss1)), m2l.append(float(miss2))
    frame.loc[idx, "s1"] = s1l
    frame.loc[idx, "s2"] = s2l
    frame.loc[idx, "s3"] = s3l
    frame.loc[idx, "consistency"] = consl
    frame.loc[idx, "group_signal"] = pd.Series(gl, index=idx, dtype=object)
    frame.loc[idx, "s1_input_missing"] = m1l
    frame.loc[idx, "s2_input_missing"] = m2l
    return frame, {"n_a2": int(a2.sum()), "n_s1_input_missing": int(n_s1m), "n_s2_input_missing": int(n_s2m),
                   "n_no_valid_citation": int(n_noc), "n_without_samples": int(n_nocons)}


# ------------------------------------------------------------------ analysis populations
def _drop(frame: pd.DataFrame, *, exclude_atoms: Iterable[str] = (), exclude_questions: Iterable[str] = ()):
    d = frame
    ea, eq = set(exclude_atoms or ()), set(exclude_questions or ())
    if ea:
        d = d[~d["atom_id"].isin(ea)]
    if eq:
        d = d[~d["question_id"].isin(eq)]
    return d


def main_models(models: Iterable[str] | None = None, exclude_models: Iterable[str] = ()) -> list[str]:
    ms = list(models) if models is not None else list(MAIN_MODELS)
    extra = sorted(set(ms) - set(MAIN_MODELS))
    if extra:
        raise ValueError(f"mô hình ngoài danh sách đăng ký không được gộp vào H1-H4/RQ3: {extra}")
    return [m for m in ms if m not in set(exclude_models or ())]


def confirmatory_frame(frame: pd.DataFrame, *, models: Iterable[str] | None = None,
                       exclude_models: Iterable[str] = (), exclude_atoms: Iterable[str] = (),
                       exclude_questions: Iterable[str] = ()) -> pd.DataFrame:
    """H1-H4 / DR3 population: registered main models only, grader-validation atoms removed, pilot atoms kept."""
    ms = main_models(models, exclude_models)
    d = frame[frame["model"].isin(ms) & ~frame["grader_validation"].astype(bool)]
    if "temperature" in d.columns and d["temperature"].isna().any():
        # only the Claude arm has no temperature (provider default decoding); the confirmatory filters read a missing
        # temperature as greedy (fillna(0)), so a main-model row without one must never get here
        raise ValueError("bản ghi của mô hình chính thiếu temperature")
    return _drop(d, exclude_atoms=exclude_atoms, exclude_questions=exclude_questions).copy()


def rq3_frame_frozen(conf: pd.DataFrame) -> pd.DataFrame:
    """RQ3 population: short answers of the confirmatory frame minus pilot atoms; every row must carry its frozen
    split (ref/cal/test), else SplitError."""
    if conf["grader_validation"].astype(bool).any():
        raise SplitError("khung RQ3 còn mẩu kiểm bộ chấm")
    d = conf[~conf["pilot"].astype(bool) & (conf["format"] == "short")]
    bad = ~d["split"].isin(SPLITS)
    if bad.any():
        raise SplitError(f"{int(bad.sum())} hàng / {d.loc[bad, 'atom_id'].nunique()} mẩu của RQ3 không có split đóng "
                         f"băng (ví dụ {d.loc[bad, 'atom_id'].drop_duplicates().head(3).tolist()}): không rơi về "
                         "split_map")
    return d.copy()


def descriptive_frame(frame: pd.DataFrame, models: Iterable[str] | None = None) -> pd.DataFrame:
    """Descriptive reports (RQ1 etc.): main models, grader-validation atoms removed (D58)."""
    ms = main_models(models)
    return frame[frame["model"].isin(ms) & ~frame["grader_validation"].astype(bool)].copy()


def gv_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """The 120 grader-validation atoms, reported on their own (prereg §3.1 item 7)."""
    return frame[frame["grader_validation"].astype(bool)].copy()


def exploratory_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Models outside the registered main set (e.g. the exploratory API branch): never pooled with H1-H4/RQ3."""
    return frame[~frame["model"].isin(MAIN_MODELS) & ~frame["grader_validation"].astype(bool)].copy()


def certified_rq3_frozen(df: pd.DataFrame, *, model: str, split_col: str = "split", **kw) -> dict:
    """confirmatory.certified_rq3 on the frozen split column only: raises SplitError if a row lacks ref/cal/test or if
    the registered function did not use the column."""
    if split_col not in df.columns or not df[split_col].isin(SPLITS).all():
        raise SplitError(f"RQ3 ({model}): cột {split_col} thiếu ref/cal/test ở một số hàng")
    r = cf.certified_rq3(df, model=model, split_col=split_col, split_unit="atom", **kw)
    if r.get("split_source") != "column":
        raise SplitError(f"RQ3 ({model}): split_source = {r.get('split_source')}")
    r["split_column"] = split_col
    return r


def _safe(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as e:                      # SplitError is a RuntimeError: never swallowed
        return {"computed": False, "reason": str(e)}


def _rq3_rows(rq: pd.DataFrame, model: str) -> tuple[pd.DataFrame, int]:
    """Drop the served answers of `model` without any sampled answer (consistency undefined): counted, never
    imputed (Addendum 4 operationalisation)."""
    miss = (rq["model"] == model) & (rq["condition"] == "A2") & (rq["format"] == "short") & rq["consistency"].isna() \
        & rq["label"].notna()
    return rq[~miss], int(miss.sum())


def run_main(frame: pd.DataFrame, *, models: Iterable[str] | None = None, exclude_models: Iterable[str] = (),
             exclude_atoms: Iterable[str] = (), exclude_questions: Iterable[str] = (), n_boot: int = cf.N_BOOT,
             seed: int = cf.BOOT_SEED, rq3: bool = True, regime_b_splits: int = cf.RQ3_REGIME_B_SPLITS,
             rerandomisations: int = cf.RQ3_RERANDOMISATIONS) -> dict:
    """Every registered confirmatory result on the right population (prereg §5.0 'Everything').
    H1-H4, Holm, DR3, missing-data bounds: confirmatory.run_all(rq3=False) on confirmatory_frame. RQ3 per model on
    rq3_frame_frozen: regime (a) VI (+ re-randomisations), cluster-split sensitivity (split_cluster over U), EN, and
    regime (b). exclude_models: sensitivity without a model (e.g. vistral_7b, rev-novelty#6); exclude_atoms /
    exclude_questions: errata sensitivity (prereg §5.4). The primary analysis passes none of them.
    Beside H1 (Addendum 4, because the simulated size of the registered H1 rule with the real structure exceeds its
    limit): 'h1_k1' (sensitivity_m2.h1_k1) and B.10, which run_all reports as 'h1_guideline_clusters'."""
    from vnsoc.analysis import sensitivity_m2 as sm

    conf = confirmatory_frame(frame, models=models, exclude_models=exclude_models, exclude_atoms=exclude_atoms,
                              exclude_questions=exclude_questions)
    ms = sorted(set(conf["model"]))
    if not ms:
        raise ValueError("không có mô hình chính nào trong khung")
    out = cf.run_all(conf, models=ms, n_boot=n_boot, seed=seed, rq3=False)
    out["h1_k1"] = _safe(sm.h1_k1, conf, models=ms, n_boot=n_boot, seed=seed)
    h1rows = conf[(conf["condition"] == "A1") & (conf["language"] == "vi") & (conf["format"] == "short")
                  & conf["in_h1"].astype(bool)]
    out["meta"].update({
        "population": "confirmatory_frame (main models, grader-validation atoms removed, pilot kept)",
        "models_excluded": sorted(set(exclude_models or ())),
        "exploratory_models_not_pooled": sorted(set(frame["model"]) - set(MAIN_MODELS)),
        "n_atoms_excluded_errata": len(set(exclude_atoms or ())), "n_questions_excluded_errata":
            len(set(exclude_questions or ())),
        "grader_validation_atoms_in_frame": int(conf["grader_validation"].astype(bool).sum()),
        "pilot_atoms_in_h1": sorted(h1rows.loc[h1rows["pilot"].astype(bool), "atom_id"].unique().tolist()),
    })
    if rq3:
        rq = rq3_frame_frozen(conf)
        res = {}
        for m in ms:
            dm, n_drop = _rq3_rows(rq, m)
            r = {"vi": _safe(certified_rq3_frozen, dm, model=m, language="vi", n_rerandomise=rerandomisations),
                 "vi_cluster_split": _safe(certified_rq3_frozen, dm, model=m, language="vi",
                                           split_col="split_cluster"),
                 "en": _safe(certified_rq3_frozen, dm, model=m, language="en"),
                 "vi_regime_b": (_safe(cf.rq3_regime_b, dm, model=m, language="vi", n_splits=regime_b_splits)
                                 if regime_b_splits else None),
                 "n_served_without_samples_dropped": n_drop}
            res[m] = r
        out["rq3"] = cf._py(res)
        out["meta"]["rq3_split_atoms"] = {s: int(rq.loc[rq["split"] == s, "atom_id"].nunique()) for s in SPLITS}
    return cf._py(out)


def run_h4_rq3_without(frame: pd.DataFrame, model: str = "vistral_7b", *, n_boot: int = cf.N_BOOT,
                       seed: int = cf.BOOT_SEED, regime_b_splits: int = cf.RQ3_REGIME_B_SPLITS,
                       rerandomisations: int = cf.RQ3_RERANDOMISATIONS) -> dict:
    """Sensitivity registered in Addendum 4 (rev-novelty#6): H4 (primary estimator) and RQ3 without one model (the
    cell run on another hardware). RQ3 is per model, so 'without' leaves the other models' RQ3 unchanged; H4 changes
    because its strata pool the models."""
    conf = confirmatory_frame(frame, exclude_models=(model,))
    return run_h4_rq3_on(conf, {"model_excluded": model}, n_boot=n_boot, seed=seed, regime_b_splits=regime_b_splits,
                         rerandomisations=rerandomisations)


def gpu_of(engine) -> str | None:
    """GPU type recorded by the Modal runner at the end of the engine string ('... modal-A10G'); None if absent."""
    m = re.search(r"modal-(\S+)", str(engine or ""))
    return m.group(1) if m else None


def run_h4_rq3_without_fallback_gpu(frame: pd.DataFrame, registered_gpu: str, *, n_boot: int = cf.N_BOOT,
                                    seed: int = cf.BOOT_SEED, regime_b_splits: int = cf.RQ3_REGIME_B_SPLITS,
                                    rerandomisations: int = cf.RQ3_RERANDOMISATIONS) -> dict:
    """Addendum 4 §10.6 (rev-novelty#6): H4 and RQ3 without every answer served on a GPU other than the registered one
    (the capacity fallback of §5). A model's A2 greedy and sampled blocks run on one GPU type, so dropping the greedy
    rows drops their signals too. Not run when no answer of the main models used another GPU."""
    main = frame["model"].isin(MAIN_MODELS)
    gpu = frame["engine"].map(gpu_of) if "engine" in frame.columns else pd.Series(None, index=frame.index)
    fb = main & gpu.notna() & gpu.ne(registered_gpu)
    out = {"registered_gpu": registered_gpu, "used": bool(fb.any()), "n_answers_fallback": int(fb.sum()),
           "n_answers_no_gpu_recorded": int((main & gpu.isna()).sum()),
           "gpus": {str(k): int(v) for k, v in gpu[main].value_counts(dropna=False).items()}}
    if not fb.any():
        return out
    return run_h4_rq3_on(confirmatory_frame(frame[~fb]), out, n_boot=n_boot, seed=seed,
                         regime_b_splits=regime_b_splits, rerandomisations=rerandomisations)


def run_h4_rq3_on(conf: pd.DataFrame, head: dict, *, n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED,
                  regime_b_splits: int | None = cf.RQ3_REGIME_B_SPLITS,
                  rerandomisations: int = cf.RQ3_RERANDOMISATIONS) -> dict:
    """H4 (primary estimator) and RQ3 regime (a), VI, per model, on a confirmatory frame already restricted."""
    ms = sorted(set(conf["model"]))
    out = {**head, "models": ms, "h4": _safe(cf.h4_risk_ratio, conf, models=ms, n_boot=n_boot, seed=seed)}
    if regime_b_splits is not None:
        rq = rq3_frame_frozen(conf)
        out["rq3"] = {}
        for m in ms:
            dm, _ = _rq3_rows(rq, m)
            out["rq3"][m] = {"vi": _safe(certified_rq3_frozen, dm, model=m, language="vi",
                                         n_rerandomise=rerandomisations)}
    return cf._py(out)
