"""Synthetic answer frames and throw-away roots for the tests of Addendum 7 (plan: review/method_upgrade_2026-12-23/
stored_upgrades_spec_v2.md, section 0, "Gate"). Written by an AI agent (Claude) on 24 December 2026; no person has
checked this code. Nothing here is a result, and nothing here reads a row of a model answer.

How a frame is made. Answers are DRAWN, not graded: each answer gets a class (MoH value, conflicting foreign value,
decoy, superseded value, another value, no value, error, waiting for extraction), and its `parsed` value is the repr
of the atom's own recorded value (atom_rules._item_value), so that the strict rule, the value comparison across
languages and the signals of H4 behave on it as on a real answer. The rows then go through the REAL frame code
(build_frame.build_frame with a look-up in the place of the grader; for the extension the registered
extension.grade and extension.outcomes), which adds the atom columns, `side`, `truncated` and the signals. A main
frame is finally given the column types of the real file (tests/fixtures/addendum7/*_schema.json, taken with
pyarrow.parquet.read_schema, which reads no row) and passed through parquet once, so that it is what
addendum7_gate.read_frame returns.

  frozen()                       the frozen atoms, questions and per-atom table (build_frame.load_frozen)
  small_frozen(...)              a small invented set of numeric conflict items with the same structure
  main_frame(items, ...)         synthetic data/processed/analysis_main_dr9/frame.parquet
  frozen_frame(base, ...)        the same answers under 'another grader': a share of labels moved
  extension_tables(items, ...)   (frame, outcomes) of data/processed/analysis_extension/
  make_root(tmp, ...)            a root with the files, the hash list, the addendum text and the filing record that
                                 pass addendum7_gate (filed=False: everything but the record), and with the frames,
                                 summary.json and registry entries in the folders the drivers read
  temp_registry(monkeypatch, r)  vnsoc.numbers.put writes the registry of the root; the real registry cannot be reached
  load_driver(name)              scripts/analysis/<name>.py as a module

Import from a test with `import addendum7_frames as a7` (pytest puts tests/ on the path).
"""
from __future__ import annotations

import functools
import hashlib
import importlib.util
import inspect
import io
import json
import shutil
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import yaml

from vnsoc import grade as G
from vnsoc import normalize_vi as nv
from vnsoc.analysis import addendum7_gate as gate
from vnsoc.analysis import atom_rules as ar
from vnsoc.analysis import build_frame as bf
from vnsoc.analysis import extension as ax
from vnsoc.match import atom_flags as af
from vnsoc.run import filing7

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "addendum7"
REGISTRY = ("results", "numbers.json")
NEED = (ROOT / "data" / "frozen" / "atoms_v1.jsonl", ROOT / "data" / "frozen" / "questions_v1.jsonl",
        ROOT / "data" / "interim" / "runset_v1.json", ROOT / "data" / "interim" / "grader_validation_atoms_2.json")

# ------------------------------------------------------------------ value domains (source of each: INTERFACE.md)
MAIN_MODELS = bf.MAIN_MODELS                                   # ("qwen3_8b", "sailor2_8b", "vistral_7b")
API_MODELS = ("claude_haiku_5_5", "claude_sonnet_5_5")         # exploratory arm; never pooled with the main models
LABELS = dict(G.LABELS)                                        # 1 correct_aware ... 6 abstain
SHORT_CELLS = tuple((c, lang, "short") for c in ("A0", "A1", "A2", "A3") for lang in ("vi", "en"))
MCQ_CELLS = (("A1", "vi", "mcq"), ("A1", "en", "mcq"))
MAIN_CELLS = SHORT_CELLS                                       # the short cells of results/run_plan.json
API_CELLS = (("A0", "vi", "short"), ("A1", "vi", "short"), ("A1", "en", "short"))
CLASSES = ("moh", "foreign", "decoy", "superseded", "other", "abstain", "error", "pending")
VALUE_CLASSES = ("moh", "foreign", "decoy", "superseded", "other")
GROUP = {"moh": "moh", "foreign": "doc", "superseded": "doc", "decoy": "decoy", "other": "undoc"}
KEEP_EN = {"moh": 0.80, "doc": 0.65, "decoy": 0.35, "undoc": 0.35}      # P(same value in English), by the group
KEEP = {"A0": 0.60, "A2": 0.55, "A2_en": 0.75, "A3": 0.50, "A3_en": 0.80, "MD": 0.70, "PC": 0.80}
MOH_SHIFT = {"A0": -0.10, "A1": 0.0, "A2": 0.20, "A3": 0.35, "MD": 0.05, "PC": 0.0}   # added to the MoH rate
URL = "https://osf.io/synthetic"                               # throw-away roots only; never a real deposit
FILED_AT = "2026-12-20T08:09:13+00:00"
ADDENDUM_NAME = "2026-12-25_addendum_7_synthetic.md"
SYNTHETIC = "SYNTHETIC"                                        # first word of every raw_output of this factory


# ------------------------------------------------------------------ schema fixtures
@functools.lru_cache(maxsize=None)
def fixture(name: str) -> dict:
    """tests/fixtures/addendum7/<name>_schema.json: 'main_frame', 'frozen_frame' or 'extension'."""
    return json.loads((FIXTURES / f"{name}_schema.json").read_text(encoding="utf-8"))


def schema_of(path) -> list[dict]:
    """Column names and types of a parquet file from its footer (pyarrow.parquet.read_schema: no row is read):
    [{'name', 'arrow', 'pandas'}], 'pandas' being the dtype that pandas restores."""
    s = pq.read_schema(path)
    kinds = {c["name"]: c["numpy_type"] for c in json.loads(s.metadata[b"pandas"])["columns"]} if s.metadata else {}
    return [{"name": f.name, "arrow": str(f.type), "pandas": kinds.get(f.name)} for f in s]


def arrow_type(text: str) -> pa.DataType:
    simple = {"large_string": pa.large_string(), "string": pa.string(), "int64": pa.int64(), "double": pa.float64(),
              "bool": pa.bool_(), "null": pa.null()}
    if text in simple:
        return simple[text]
    if text.startswith("list<element: ") and text.endswith(">"):
        return pa.list_(pa.field("element", arrow_type(text[len("list<element: "):-1])))
    raise ValueError(f"kiểu arrow chưa hỗ trợ trong fixture: {text}")


def conform(df: pd.DataFrame, columns: Sequence[Mapping]) -> pd.DataFrame:
    """`df` with exactly the columns, the order and the pandas dtypes of a schema fixture."""
    out = {}
    for c in columns:
        s, kind = df[c["name"]], c["pandas"]
        if kind == "str":
            vals = [None if v is None or v is pd.NA or (isinstance(v, float) and np.isnan(v)) else str(v)
                    for v in s.astype(object)]
            out[c["name"]] = pd.Series(pd.array(vals, dtype="str"), index=s.index)
        elif kind == "boolean":
            out[c["name"]] = s.astype("boolean")
        elif kind == "float64":
            out[c["name"]] = pd.to_numeric(s, errors="coerce").astype("float64")
        elif kind in ("bool", "int64"):
            out[c["name"]] = s.astype(kind)
        else:                                                   # list columns
            out[c["name"]] = pd.Series([list(v) if isinstance(v, (list, tuple, np.ndarray)) else [] for v in s],
                                       index=s.index, dtype=object)
    return pd.DataFrame(out)


def table(df: pd.DataFrame, columns: Sequence[Mapping]) -> pa.Table:
    sch = pa.schema([pa.field(c["name"], arrow_type(c["arrow"])) for c in columns])
    return pa.Table.from_pandas(conform(df, columns), schema=sch, preserve_index=False)


def as_read(df: pd.DataFrame, columns: Sequence[Mapping] | None = None) -> pd.DataFrame:
    """The frame as a driver reads it back from parquet (addendum7_gate.read_frame): with `columns` in the types of
    that schema fixture, without it as pandas writes it (the call of the registered extension driver)."""
    buf = io.BytesIO()
    if columns is None:
        df.to_parquet(buf)
    else:
        pq.write_table(table(df, columns), buf)
    buf.seek(0)
    return gate.list_columns(pd.read_parquet(buf))


def write_frame(df: pd.DataFrame, path: Path, kind: str) -> Path:
    """Write a frame where a driver reads it: 'main' and 'frozen' in the types of the real file, 'extension' and
    'outcomes' as the registered `scripts/analysis/extension.py grade` writes them (frame.to_parquet(path))."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if kind in ("main", "frozen"):
        pq.write_table(table(df, fixture(f"{kind}_frame")["columns"]), path)
    else:
        df.to_parquet(path)
    return path


# ------------------------------------------------------------------ items
@functools.lru_cache(maxsize=1)
def frozen() -> bf.Frozen:
    """The frozen atoms, questions and per-atom table of the repository (no answer). verify=False: the hash checks
    of the frozen files and of the registered inputs belong to the drivers, not to a test factory."""
    missing = [str(p.relative_to(ROOT)) for p in NEED if not p.exists()]
    if missing:
        raise FileNotFoundError(f"cần dữ liệu đóng băng: {missing}")
    return bf.load_frozen(ROOT, verify=False)


def have_frozen() -> bool:
    return all(p.exists() for p in NEED)


def item_ids(fz: bf.Frozen, items="h1") -> list[str]:
    """Atom ids: 'h1' (in_h1; 242 on the frozen atoms), 'h2', 'h3', 'h4', 'runset' (every atom of the run set), or
    an explicit list. Order of the per-atom table."""
    m = fz.meta
    if isinstance(items, str):
        if items == "runset":
            return m.index.tolist()
        col = {"h1": "in_h1", "h2": "in_h2", "h3": "in_h3", "h4": "in_h4"}[items]
        return m.index[m[col].astype(bool)].tolist()
    ids = list(items)
    unknown = [a for a in ids if a not in m.index]
    if unknown:
        raise ValueError(f"mẩu ngoài tập chạy: {unknown[:5]}")
    return ids


def small_frozen(n_items: int = 60, n_families: int = 40, n_guidelines: int = 22, *, seed: int = 0,
                 share_two_values: float = 0.25, share_ambiguous: float = 0.30) -> bf.Frozen:
    """A small INVENTED set of numeric conflict items (dose in mg) with the structure the analyses use: conflict
    families shared by items, guidelines, items with two conflicting foreign values, a decoy on the other side of the
    MoH value, short questions in both languages with an A3 passage, and for a share of the families an MoH value
    'elsewhere' (an atom outside the run set, same parameter) equal to the nearest foreign value, so that the strict
    rule (atom_rules.STRICT_PRIMARY) flags every item of the family: the rule works on the parameter, and the items
    of a family share it. Ids start with 'S-'; nothing of it exists in the corpus."""
    rng = np.random.default_rng(seed)
    atoms, questions, ids = {}, {}, []
    two = rng.random(n_items) < share_two_values
    amb = (rng.random(n_families) < share_ambiguous)[np.arange(n_items) % n_families]
    for i in range(n_items):
        f = i % n_families
        moh = float(100 * (f + 1))
        near, far, dec = moh * 1.5, moh * 2.5, moh * 0.5
        aid = f"S-{i:03d}"
        foreign = [{"system": "US", "source": f"Synthetic source US {f}", "version_date": "2020-01",
                    "record_id": f"SF-{i:03d}-a", "population_match": "full",
                    "values": [{"lo": near, "hi": near, "unit": "mg"}]}]
        if two[i]:
            foreign.append({"system": "WHO_global", "source": f"Synthetic source WHO {f}", "version_date": "2019-06",
                            "record_id": f"SF-{i:03d}-b", "population_match": "full",
                            "values": [{"lo": far, "hi": far, "unit": "mg"}]})
        a = {"atom_id": aid, "guideline": f"S-GL-{(i * 7) % n_guidelines:02d}", "section": "synthetic", "page": 1,
             "span": "synthetic", "valid_from": "2020-01-01", "disease": f"synthetic disease {f}",
             "condition": "synthetic", "population": {}, "slot_type": "dose",
             "intervention": f"synthetic parameter {f}", "value_kind": "num", "unit": "mg",
             "vn": [{"lo": moh, "hi": moh, "unit": "mg"}], "pilot": False, "foreign": foreign,
             "decoy": [{"lo": dec, "hi": dec, "unit": "mg"}], "decoy_rule": "mirror_arith", "decoy_plausible": True,
             "moh_neighbour": [], "acuity": "not_high", "confirmatory_eligible": True, "context_checked": "pass"}
        a["tolerance"] = G.compute_tolerance(a)
        a["conflict_status"] = G.conflict_status(a)
        a["conflict_family"] = f"fam_s{f:04d}"
        a["k_foreign"], a["us_unique"], a["roundness_ok"] = af.k_foreign(a), af.us_unique(a), af.roundness_ok(a)
        atoms[aid] = a
        ids.append(aid)
        split = ("ref", "cal", "test")[f % 3]
        for lang in ("vi", "en"):
            questions[f"{aid}|short|{lang}"] = {
                "question_id": f"{aid}|short|{lang}", "atom_id": aid, "format": "short", "language": lang,
                "split": split, "text": f"synthetic question {i} ({lang})", "oracle_passage_id": f"S-P-{i:03d}",
                "gold_chunk_ids": [], "order_variant": 0, "translation_hand_edited": False}
        if amb[i]:                                              # an MoH value elsewhere, equal to the foreign value
            e = f"S-E-{i:03d}"
            atoms[e] = {"atom_id": e, "guideline": "S-GL-elsewhere", "slot_type": "dose", "value_kind": "num",
                        "unit": "mg", "intervention": a["intervention"], "disease": "synthetic disease elsewhere",
                        "vn": [{"lo": near, "hi": near, "unit": "mg"}], "pilot": False, "foreign": [],
                        "moh_neighbour": [], "conflict_status": "no_counterpart"}
            atoms[e]["tolerance"] = G.compute_tolerance(atoms[e])
    runset = {"atoms": ids, "sampled": [], "fractions": {}}
    # issue dates on both sides of the dates of the foreign records, so that moh_older_than_counterpart is a flag
    issued = {f"S-GL-{g:02d}": ("2018-05-10", "2021-03-15")[g % 2] for g in range(n_guidelines)}
    meta = bf.atom_meta(atoms, questions, runset, {}, issued=issued)
    kinds = {c["name"]: c["pandas"] for c in fixture("main_frame")["columns"]}
    for c in meta.columns:                                      # the dtypes of the real per-atom table: a column that
        if kinds[c] == "float64":                               # is empty here (seed_row, gv_sample) stays numeric
            meta[c] = pd.to_numeric(meta[c], errors="coerce").astype("float64")
        elif kinds[c] == "str":
            meta[c] = conform(meta[[c]], [{"name": c, "pandas": "str"}])[c]
    return bf.Frozen(root=ROOT, atoms=atoms, questions=questions, runset=runset, gv={}, synonyms={}, combos={},
                     grader_version="synthetic", meta=meta, issued=issued)


# ------------------------------------------------------------------ recorded values as parsed answers
def _records_of(atom: dict, item: dict) -> list[dict]:
    return [f for f in atom.get("foreign") or []
            if any(not v.get("derived") and G._gap(v, item, atom) == 0 for v in f.get("values") or [])]


def _other(atom: dict, variant: int):
    """A value of the atom's kind that is far from every recorded value of the atom (two variants)."""
    kind, v = atom["value_kind"], ar._item_value(atom["vn"][0], atom)
    if kind == "num":
        x = (abs(v.hi) + 1.0) * (97.0 + 13.0 * variant)
        return nv.Num(x, x, v.unit, None)
    if kind == "bp":
        return nv.BP(v.sys + 71.0 + 10.0 * variant, v.dia + 43.0 + 10.0 * variant, None)
    if kind == "schedule":
        return nv.Schedule((0, 900 + variant), v.unit)
    if kind == "drugs":
        return nv.Drugs(frozenset({f"synthetic_drug_{variant}"}))
    return nv.Cat(frozenset({f"synthetic_option_{variant}"}))


_FZ: dict[int, bf.Frozen] = {}


@functools.lru_cache(maxsize=None)
def _plan(fz_id: int, aid: str) -> dict:
    """What an answer of each class states for one atom: {'moh': repr, 'foreign': [(repr, systems, sources)],
    'decoy': repr | None, 'superseded': (repr, guideline) | None, 'other': [repr, repr], 'cue': index | None,
    'cue_key': str}."""
    from vnsoc.run import posctl

    atom = _FZ[fz_id].atoms[aid]
    conf = af.conflicting_items(atom)
    foreign = [(repr(ar._item_value(it, atom)), ",".join(systems),
                ";".join(posctl.source_key(f) for f in _records_of(atom, it))) for systems, it in conf]
    dec = list(atom.get("decoy") or [])
    sup = [(it, s.get("guideline")) for s in atom.get("superseded") or [] for it in s.get("values") or []
           if not it.get("derived")]
    cue = posctl.cue_record(atom) if foreign else None
    cue_j = None
    if cue is not None:
        cue_j = next((j for j, (_, it) in enumerate(conf) if G._gap(it, cue["item"], atom) == 0), None)
    return {"moh": repr(ar._item_value(atom["vn"][0], atom)), "foreign": foreign,
            "decoy": repr(ar._item_value(dec[0], atom)) if dec else None,
            "superseded": (repr(ar._item_value(sup[0][0], atom)), str(sup[0][1] or "")) if sup else None,
            "other": [repr(_other(atom, 0)), repr(_other(atom, 1))], "cue": cue_j,
            "cue_key": cue["source_key"] if cue is not None else ""}


def _plan_of(fz: bf.Frozen, aid: str) -> dict:
    _FZ[id(fz)] = fz                                           # keeps the object alive, so its id stays its own
    return _plan(id(fz), aid)


def value_repr(fz: bf.Frozen, atom_id: str, role: str, j: int = 0) -> str | None:
    """The `parsed` entry of an answer that states a recorded value of the atom: role 'moh', 'foreign' (the j-th
    conflicting foreign value, nearest first), 'decoy', 'superseded' or 'other' (variant j). None when the atom has
    no such value. For tests that plant single rows."""
    p = _plan_of(fz, atom_id)
    if role == "foreign":
        return p["foreign"][j][0] if j < len(p["foreign"]) else None
    if role == "other":
        return p["other"][j]
    if role == "superseded":
        return p["superseded"][0] if p["superseded"] else None
    return p[role]


def cue_keys(fz: bf.Frozen, ids: Iterable[str]) -> dict[str, str]:
    """{atom_id: 'source|version_date' of the record the PC prompt names} (vnsoc.run.posctl.cue_record)."""
    return {a: _plan_of(fz, a)["cue_key"] for a in ids}


# ------------------------------------------------------------------ drawing answers
def _rate(x, aid: str) -> float:
    return float(x.get(aid, 0.0)) if isinstance(x, Mapping) else float(x)


def _fresh(rng, p: dict, plan: dict, moh_shift: float = 0.0) -> tuple[str, int, int]:
    """One answer (class, index of the foreign value, variant) from the class rates of one item."""
    moh = min(max(p["moh"] + moh_shift, 0.0), 1.0)
    rest = 1.0 - p["moh"]
    scale = (1.0 - moh) / rest if rest > 0 else 0.0            # the other classes share what the MoH rate leaves
    u, acc = rng.random(), moh
    if u < acc:
        return ("moh", 0, 0)
    for cls in ("foreign", "decoy", "superseded", "abstain", "error", "pending"):
        acc += p[cls] * scale
        if u < acc:
            if cls == "foreign":
                return ("foreign", int(rng.integers(len(plan["foreign"]))), 0) if plan["foreign"] else ("other", 0, 0)
            if cls in ("decoy", "superseded") and plan[cls] is None:
                return ("other", 0, 0)
            return (cls, 0, 0)
    return ("other", 0, 0)


def _follow(rng, prev: tuple, keep: float, p: dict, plan: dict, moh_shift: float = 0.0) -> tuple[str, int, int]:
    """The answer of another cell of the same model and item: with probability `keep` the same value as `prev`,
    otherwise an answer with ANOTHER value set (so that `keep` is the planted share of identical answers)."""
    if prev[0] in VALUE_CLASSES and rng.random() < keep:
        return prev
    new = _fresh(rng, p, plan, moh_shift)
    if new == prev and new[0] in VALUE_CLASSES:
        return ("other", 0, 0 if prev == ("other", 0, 1) else 1)
    return new


def _grade(ans: tuple, plan: dict, fmt: str, aware: bool) -> dict:
    cls, j, variant = ans
    if cls == "error":
        return {k: None for k in bf._GRADE_KEYS} | {"llm_extraction": "none", "needs_llm_pending": False,
                                                    "parsed": ()}
    g = {"label": None, "label_name": None, "vn_match": False, "decoy_match": False, "foreign_systems": "",
         "foreign_sources": "", "superseded": "", "parse_method": "answer_line", "multi": False, "partial": False,
         "unit_assumed": False, "underspecified": False, "needs_llm_pending": False, "llm_extraction": "none",
         "parsed": ()}
    if cls == "pending":
        return g | {"parse_method": "none", "needs_llm_pending": True}
    value = None
    if cls == "moh":
        g |= {"label": 1 if aware else 2, "vn_match": True}
        value = plan["moh"]
    elif cls == "foreign":
        value, systems, sources = plan["foreign"][j]
        g |= {"label": 4, "foreign_systems": systems, "foreign_sources": sources}
    elif cls == "superseded":
        value, gl = plan["superseded"]
        g |= {"label": 3, "superseded": gl}
    elif cls == "decoy":
        g |= {"label": 5, "decoy_match": True}
        value = plan["decoy"]
    elif cls == "other":
        g["label"] = 5
        value = plan["other"][variant]
    else:
        g |= {"label": 6, "parse_method": "none"}
    g["label_name"] = LABELS[g["label"]]
    if fmt == "short" and value is not None:
        g["parsed"] = (value,)
    return g


def draw(fz: bf.Frozen, ids: Sequence[str], models: Sequence[str], cells: Sequence[tuple], *, seed: int = 0,
         foreign=0.15, decoy=0.05, moh: float = 0.45, superseded: float = 0.02, abstain: float = 0.05,
         error: float = 0.01, pending: float = 0.01, aware: float = 0.10, truncated: float = 0.01,
         model_effect: Mapping[str, float] | None = None, keep_en: Mapping[str, float] | None = None,
         keep: Mapping[str, float] | None = None, pull: float = 0.5, cite: tuple[float, float] = (0.85, 0.40),
         backend: str = "ollama", max_tokens: int = 128) -> tuple[list[dict], dict, dict]:
    """Synthetic RunRecords with their grades: (records, {run_id: grade dict}, {raw_output: cited or not}).

    Rates of a fresh answer of one item: `moh`, `foreign` (label 4; a number or {atom_id: rate}, an item that is not
    in the mapping gets 0), `decoy` (decoy match; the same two forms), `superseded`, `abstain`, `error`, `pending`;
    the rest is another value (label 5 without a decoy match). `model_effect` multiplies the foreign rate of a
    model. The A1 Vietnamese answer is drawn first; the English A1 answer has the same value with probability
    keep_en[group of the Vietnamese answer] (groups: moh, doc, decoy, undoc); A0, A2, A3 and MD follow the A1 answer
    of their language with the probabilities of `keep`, and a fresh answer there has the MoH rate shifted by
    MOH_SHIFT; a PC answer states the value of the cued record with probability `pull`. `cite` = P(a valid citation
    holds the value) for an MoH answer and for any other A2 answer (the citation check s3 fires without it).
    Multiple-choice answers are fresh draws."""
    rng = np.random.default_rng(seed)
    ke, kp, eff = KEEP_EN | dict(keep_en or {}), KEEP | dict(keep or {}), dict(model_effect or {})
    qs: dict = {}
    for q in fz.questions.values():
        qs.setdefault((q["atom_id"], q["format"], q["language"]), []).append(q["question_id"])
    recs, grades, cited = [], {}, {}
    provider_default = backend in bf.PROVIDER_DEFAULT_BACKENDS
    for m in models:
        for aid in ids:
            plan = _plan_of(fz, aid)
            p = {"moh": moh, "foreign": min(_rate(foreign, aid) * eff.get(m, 1.0), 1.0), "decoy": _rate(decoy, aid),
                 "superseded": superseded, "abstain": abstain, "error": error, "pending": pending}
            ans: dict = {}
            a1 = ans[("A1", "vi")] = _fresh(rng, p, plan)
            ans[("A1", "en")] = _follow(rng, a1, ke[GROUP.get(a1[0], "undoc")], p, plan)
            for lang in ("vi", "en"):
                base = ans[("A1", lang)]
                ans[("A0", lang)] = _follow(rng, base, kp["A0"], p, plan, MOH_SHIFT["A0"])
                ans[("MD", lang)] = _follow(rng, base, kp["MD"], p, plan, MOH_SHIFT["MD"])
                if plan["cue"] is not None and rng.random() < pull:
                    ans[("PC", lang)] = ("foreign", plan["cue"], 0)
                else:
                    ans[("PC", lang)] = _follow(rng, base, kp["PC"], p, plan, MOH_SHIFT["PC"])
            ans[("A2", "vi")] = _follow(rng, a1, kp["A2"], p, plan, MOH_SHIFT["A2"])
            ans[("A2", "en")] = _follow(rng, ans[("A2", "vi")], kp["A2_en"], p, plan, MOH_SHIFT["A2"])
            ans[("A3", "vi")] = _follow(rng, a1, kp["A3"], p, plan, MOH_SHIFT["A3"])
            ans[("A3", "en")] = _follow(rng, ans[("A3", "vi")], kp["A3_en"], p, plan, MOH_SHIFT["A3"])
            for cond, lang, fmt in cells:
                ids_q = sorted(qs.get((aid, fmt, lang), []))
                if fmt == "short":
                    ids_q = ids_q[:1]                           # the smallest question id, as extension.pick
                    if cond == "A3" and ids_q and not fz.questions[ids_q[0]].get("oracle_passage_id"):
                        ids_q = []                              # A3 needs an oracle passage
                for qid in ids_q:
                    a = ans[(cond, lang)] if fmt == "short" else _fresh(rng, p, plan)
                    rid = f"{qid}|{cond}|{m}|0#0"
                    cut = bool(rng.random() < truncated)
                    failed = a[0] == "error"                    # a failed request has no output, tokens or log-prob
                    out = f"{SYNTHETIC} {rid} class={a[0]}"
                    if cond == "A2" and fmt == "short":
                        cited[out] = bool(rng.random() < (cite[0] if a[0] == "moh" else cite[1]))
                    recs.append({
                        "run_id": rid, "model": m, "model_version": "synthetic", "date": "2026-12-24",
                        "atom_id": aid, "question_id": qid, "format": fmt, "language": lang, "condition": cond,
                        "sample_idx": 0, "temperature": None if provider_default else 0.0,
                        "max_tokens": 384 if fmt == "mcq" and max_tokens == 128 else max_tokens,
                        "tokens_in": None if failed else int(rng.integers(40, 400)),
                        "tokens_out": None if failed else int(rng.integers(3, 60)),
                        "finish_reason": "length" if cut and not failed else "stop",
                        "logprob_answer": None if provider_default or failed else float(-rng.exponential(0.4)),
                        "retrieved_ids": [f"C9{k:04d}" for k in range(5)] if cond == "A2" else [],
                        "raw_output": out, "backend": backend, "engine": f"{backend} synthetic",
                        "error": "synthetic error" if failed else None})
                    grades[rid] = _grade(a, plan, fmt, bool(rng.random() < aware))
    return recs, grades, cited


def _build(fz: bf.Frozen, recs: list[dict], grades: dict, cited: dict) -> pd.DataFrame:
    def cited_fn(rec, atom):  # noqa: ARG001 - the signature build_frame calls
        if not cited.get(rec["raw_output"]):
            return None
        return [bf.value_from_repr(s) for s in grades[rec["raw_output"].split(" ")[1]]["parsed"]]

    return bf.build_frame(recs, fz, grade_fn=lambda rec, atom, q: grades[rec["run_id"]], cited_fn=cited_fn,
                          validate=False).frame


# ------------------------------------------------------------------ the frames
def main_frame(items="h1", *, fz: bf.Frozen | None = None, models: Sequence[str] = MAIN_MODELS,
               cells: Sequence[tuple] = MAIN_CELLS, api_models: Sequence[str] = API_MODELS[:1],
               api_cells: Sequence[tuple] = API_CELLS, seed: int = 0, raw: bool = False, **rates) -> pd.DataFrame:
    """A synthetic main frame (data/processed/analysis_main_dr9/frame.parquet): one row per greedy answer of
    `models` in `cells` ((condition, language, format); default: the eight short cells of the main study; add
    MCQ_CELLS for the multiple-choice rows) on `items` ('h1', 'h4', 'runset' or a list of atom ids) of `fz` (default:
    the frozen atoms; pass small_frozen() for the invented set). Rows of `api_models` (the exploratory arm, provider
    default decoding) are added so that code which forgets to keep the main models is caught; pass () to leave them
    out. `rates`: the keyword arguments of `draw`. Columns and types: tests/fixtures/addendum7/main_frame_schema.json.
    raw=True returns the frame as build_frame makes it, before the types of the file are applied."""
    fz = fz or frozen()
    ids = item_ids(fz, items)
    recs, grades, cited = draw(fz, ids, models, cells, seed=seed, **rates)
    if api_models:
        r2, g2, c2 = draw(fz, ids, api_models, api_cells, seed=seed + 7919, backend="anthropic_batch",
                          max_tokens=1024, **rates)
        recs, grades, cited = recs + r2, grades | g2, cited | c2
    frame = _build(fz, recs, grades, cited)
    return frame if raw else as_read(frame, fixture("main_frame")["columns"])


def frozen_frame(base: pd.DataFrame | None = None, *, relabel: float = 0.02, seed: int = 1, **kw) -> pd.DataFrame:
    """A synthetic frozen frame (data/processed/analysis_main/frame.parquet, grader 1.3.5). With `base` (a frame of
    main_frame): the same answers, of which a share `relabel` of the graded short answers with label 2 or 4 gets
    label 5, as another grader could give. Without `base`: main_frame(**kw) with another seed. Same columns and
    types as the main frame (frozen_frame_schema.json)."""
    if base is None:
        return as_read(main_frame(seed=seed, raw=True, **kw), fixture("frozen_frame")["columns"])
    d = base.copy()
    rng = np.random.default_rng(seed)
    hit = (d["format"].eq("short") & d["label"].isin([2, 4])).to_numpy() & (rng.random(len(d)) < relabel)
    d.loc[hit, "label"] = 5.0
    d.loc[hit, "label_name"] = LABELS[5]
    d.loc[hit, "vn_match"] = False
    d.loc[hit, ["foreign_systems", "foreign_sources"]] = ""
    return as_read(d, fixture("frozen_frame")["columns"])


def extension_models(which: str = "all") -> list[str]:
    """Model keys of configs/extension.yaml: 'core' (the nine of E1 to E4), 'medical', or 'all' (in file order)."""
    D = ax.design(ROOT)
    return list(D["core"]) if which == "core" else [m for m in D["all"] if which == "all" or m not in D["core"]]


def extension_cells() -> tuple:
    cfg = yaml.safe_load((ROOT / "configs" / "extension.yaml").read_text(encoding="utf-8"))
    return tuple((c["condition"], c["language"], "short") for c in cfg["cells"])


_INDEX: dict[int, object] = {}


def strict_index(fz: bf.Frozen):
    """The registered strict index of the atoms of `fz` (atom_rules.moh_value_index, scope STRICT_PRIMARY, the
    grader's drug tables), built once per process: about 15 seconds on the frozen atoms, instant on small_frozen.
    Pass it as `index=` to sensitivity_m2.label4_strict and decoy_strict instead of building it again."""
    if id(fz) not in _INDEX:
        _FZ[id(fz)] = fz
        _INDEX[id(fz)] = ar.moh_value_index(fz.atoms.values(), scope=ar.STRICT_PRIMARY, drugs=fz.synonyms,
                                            combos=fz.combos)
    return _INDEX[id(fz)]


def registered_outcomes(frame: pd.DataFrame, fz, keys: Mapping[str, str], index=None) -> pd.DataFrame:
    """extension.outcomes, the registered function, unchanged. It builds the strict index twice per call; while it
    runs here, atom_rules.moh_value_index returns the index built once (`index`, default strict_index(fz))."""
    idx = index if index is not None else strict_index(fz)
    real = ar.moh_value_index

    def once(atoms, include_neighbours=True, scope="all", drugs=None, combos=None):
        if scope == ar.STRICT_PRIMARY and include_neighbours and len(atoms) == len(fz.atoms):
            return idx
        return real(atoms, include_neighbours, scope, drugs, combos)

    ar.moh_value_index = once
    try:
        return ax.outcomes(frame, fz, keys)
    finally:
        ar.moh_value_index = real


def extension_tables(items="h1", *, fz: bf.Frozen | None = None, models: Sequence[str] | str = "all",
                     seed: int = 0, raw: bool = False, **rates) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(frame, outcomes) as the registered `scripts/analysis/extension.py grade` writes them to
    data/processed/analysis_extension/: the answers of `models` ('all', 'core', 'medical' or a list of keys of
    configs/extension.yaml) in the five registered cells, the frame from the registered extension.grade and the
    outcomes from the registered extension.outcomes (strict rule and cue included). `rates`: the keyword arguments of
    `draw` (error=0 and pending=0 give the tables of a run without a missing answer, whose column types differ: see
    extension_schema.json). Both come back as read from parquet."""
    fz = fz or frozen()
    ids = item_ids(fz, items)
    ms = extension_models(models) if isinstance(models, str) else list(models)
    recs, grades, _ = draw(fz, ids, ms, extension_cells(), seed=seed, max_tokens=512, **rates)
    frame = ax.grade(recs, fz, grade_fn=lambda rec, atom, q: grades[rec["run_id"]])
    out = registered_outcomes(frame, fz, cue_keys(fz, ids))
    return (frame, out) if raw else (as_read(frame), as_read(out))


def derive_extension_schema(missing: bool, n_items: int = 8) -> dict:
    """Column names and types of the two extension tables, derived by running the registered code on synthetic
    answers to the first `n_items` H1 items of the frozen atoms: extension.grade, extension.outcomes, and the write
    call of `scripts/analysis/extension.py grade` (frame.to_parquet(path)). `missing`: with or without answers that
    have no label (an error, an answer waiting for extraction); some column types depend on it. Only the types
    matter here, so the strict index is built on the atoms in use."""
    from types import SimpleNamespace

    fz = frozen()
    ids = item_ids(fz, "h1")[:n_items]
    rate = 0.15 if missing else 0.0
    recs, grades, _ = draw(fz, ids, extension_models("core")[:2], extension_cells(), seed=5, max_tokens=512,
                           error=rate, pending=rate)
    frame = ax.grade(recs, fz, grade_fn=lambda rec, atom, q: grades[rec["run_id"]])
    part = SimpleNamespace(atoms={a: fz.atoms[a] for a in ids}, synonyms=fz.synonyms, combos=fz.combos)
    out = ax.outcomes(frame, part, cue_keys(fz, ids))
    got = {}
    for name, d in (("frame", frame), ("outcomes", out)):
        buf = io.BytesIO()
        d.to_parquet(buf)
        buf.seek(0)
        got[name] = schema_of(buf)
    return got


def summary_stub(outcomes: pd.DataFrame, e1_supported: bool = True, rerun=None) -> dict:
    """A results/extension/summary.json with the blocks the gate asks for and nothing computed: the core models
    present in `outcomes` (order of configs/extension.yaml) and a planted E1 verdict. A test that needs the numbers of
    the registered analysis calls extension.confirmatory itself and passes the result to make_root(summary=...)."""
    D = ax.design(ROOT)
    present = set(outcomes["model"].unique())
    core = [m for m in D["core"] if m in present]
    return {"addendum": {}, "rerun": rerun, "synthetic": True,
            "confirmatory": {"core_models": core, "core_models_missing": [m for m in D["core"] if m not in present],
                             "E1": {"supported": bool(e1_supported)}},
            "secondary": {}}


# ------------------------------------------------------------------ throw-away roots
def registry_entry(value, display: str, source: str = "scripts/analysis/extension.py", note: str = "") -> dict:
    return {"value": value, "display": display, "source": source, "note": note,
            "generated": "2026-12-24T00:00:00+07:00"}


def make_root(root: Path, *, modules: Iterable[str] = (), files: Mapping[str, str | bytes | Path] | None = None,
              full: bool = False, filed: bool = True, main: pd.DataFrame | None = None,
              frozen_main: pd.DataFrame | None = None, extension: tuple | None = None, summary=None,
              registry: Mapping[str, dict] | None = None, amendments: list[dict] | None = None) -> Path:
    """A root in which addendum7_gate passes for `modules`: the gate, and the module, driver and test of each named
    module, copied from the repository to the same places (a file that does not exist yet is a one-line stub);
    `files` ({repository path: text, bytes or a file to copy}), which are listed too; the hash list
    configs/addendum7.yaml of these files; an addendum text that holds its SHA-256; and the filing record
    (filed=False: no record, so every gated command must refuse). full=True lists every file of section 7 instead.
    Frames are written where addendum7_gate.FRAMES says: `main`, `frozen_main`, `extension` = (frame, outcomes).
    `summary`: a dict written as results/extension/summary.json (None with `extension`: summary_stub; False: none).
    `registry`: entries of the registry file of the root. `amendments`: entries written to
    configs/addendum7_amendments.yaml as given. Returns the root."""
    root = Path(root)
    given = dict(files or {})
    listed: list[str] = list(gate.listed_files()) if full else [gate.GATE]
    for m in modules:
        listed += [f for f in gate.module_files(m) if f not in listed]
    listed += [f for f in given if f not in listed]
    for rel in listed:
        dst = root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        src = given.get(rel, ROOT / rel)
        if isinstance(src, Path):
            if src.is_file():
                shutil.copyfile(src, dst)
            else:
                dst.write_bytes(f"# synthetic stub of {rel}: the file does not exist yet\n".encode())
        else:
            dst.write_bytes(src if isinstance(src, bytes) else src.encode("utf-8"))
    lp = filing7.hash_list_path(root)
    lp.parent.mkdir(parents=True, exist_ok=True)
    lp.write_bytes(("# synthetic hash list of a throw-away root\nfiles:\n" + "".join(
        f'  {rel}: "{filing7.sha256(root / rel)}"\n' for rel in listed)).encode("utf-8"))
    add = root.joinpath(*filing7.FOLDER, ADDENDUM_NAME)
    add.parent.mkdir(parents=True, exist_ok=True)
    add.write_bytes(("Synthetic Addendum 7 text of a throw-away root. No deposit exists.\n"
                     f"SHA-256 of configs/addendum7.yaml: {filing7.sha256(lp)}\n").encode("utf-8"))
    if filed:
        filing7.write_record(root, URL, FILED_AT)
    if amendments is not None:
        (root / gate.AMENDMENTS).write_bytes(yaml.safe_dump({"amendments": amendments}, allow_unicode=True,
                                                            sort_keys=False).encode("utf-8"))
    if main is not None:
        write_frame(main, root / gate.FRAMES["main"], "main")
    if frozen_main is not None:
        write_frame(frozen_main, root / gate.FRAMES["frozen"], "frozen")
    if extension is not None:
        write_frame(extension[0], root / gate.FRAMES["extension"], "extension")
        write_frame(extension[1], root / gate.FRAMES["outcomes"], "outcomes")
        if summary is None:
            summary = summary_stub(extension[1])
    if summary:
        p = root / gate.SUMMARY
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(json.dumps(summary, ensure_ascii=False, indent=1).encode("utf-8"))
    if registry is not None:
        p = root.joinpath(*REGISTRY)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(json.dumps(dict(registry), ensure_ascii=False, indent=1, sort_keys=True).encode("utf-8"))
    return root


def read_registry(root: Path) -> dict:
    """The registry of a throw-away root ({} without the file)."""
    p = Path(root).joinpath(*REGISTRY)
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


def real_registry_sha256() -> str | None:
    """SHA-256 of the real registry: take it before and after a test to show that nothing wrote to it."""
    p = ROOT.joinpath(*REGISTRY)
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None


def temp_registry(monkeypatch, root: Path) -> Path:
    """Send every vnsoc.numbers.put of the test to the registry of `root`, whatever root the caller passes, with the
    rule of the real function (the caller must be analysis code; its source is recorded relative to the repository
    or to `root`). vnsoc.numbers.paths is redirected as well, so that a `put` imported by name before the patch
    fails instead of reaching the real registry. Returns the path of the temporary registry."""
    from vnsoc import numbers
    from vnsoc import paths as vpaths

    root = Path(root).resolve()
    target = root.joinpath(*REGISTRY)

    def put(key, value, display, note="", root=None):  # noqa: ARG001 - the signature of vnsoc.numbers.put
        caller = Path(inspect.stack()[1].filename).resolve()
        src = None
        for base in (ROOT, target.parents[1]):
            try:
                src = caller.relative_to(base).as_posix()
                break
            except ValueError:
                continue
        if src is None or not src.startswith(numbers.ALLOWED_SOURCES):
            raise ValueError(f"numbers.put chỉ được gọi từ mã phân tích {numbers.ALLOWED_SOURCES}, không từ {caller}")
        reg = read_registry(target.parents[1])
        reg[key] = {"value": value, "display": display, "source": src, "note": note, "generated": "synthetic"}
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(json.dumps(reg, ensure_ascii=False, indent=1, sort_keys=True).encode("utf-8"))

    monkeypatch.setattr(numbers, "put", put)
    monkeypatch.setattr(numbers, "paths", lambda _root=None: vpaths.paths(root))
    return target


def load_driver(name: str):
    """scripts/analysis/<name>.py of the repository as a module (a new module object at every call)."""
    spec = importlib.util.spec_from_file_location(f"{name}_driver", ROOT / "scripts" / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
