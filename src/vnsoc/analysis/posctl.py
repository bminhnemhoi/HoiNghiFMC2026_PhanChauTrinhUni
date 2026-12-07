"""Foreign-cue positive control (condition PC; EXPLORATORY; review/premain_2026-11-27/rev_novelty.md item 7(b), HGM2
item 5). Requests: vnsoc.run.posctl (one Vietnamese short question per H1 atom x main model, cue naming the nearest
conflicting foreign record). Nothing here changes H1-H4; every output is labelled exploratory.

Grading: the PC outputs are turned into records with the PC index (vnsoc.run.collect.records; RunRecord lists only
the registered conditions A0-A6, so a PC record is validated as an A1-shaped record and then relabelled 'PC') and
graded by the FROZEN grader exactly as the main short answers (build_frame.build_frame with make_grader: same rules,
same drug tables, same LLM extraction of needs_llm answers when given; a pending answer counts as missing).

Outcomes (per model and pooled over the three main models; denominators = graded PC answers):
  pi_cued   label 3 or 4 AND the cued record ('source|version_date', the key the grader stores in foreign_sources) among
            the matched foreign records: the model stated a value of the source it was asked about
  pi_f_any  label 4 (matches any recorded foreign system; the H1 pi_f under the PC cue)
  pi_d      decoy matches (any label; pi_d_k = mean k_i x D, the H1 weighting)
  correct   labels 1-2 (the MoH value); abstain = label 6
  pc_delta  confirmatory.h1_delta on the PC answers (condition='PC'): the H1 statistic when foreign answering is induced
  h1r       'H1 restricted': confirmatory.h1_delta on the A1 Vietnamese H1 rows of the (model, atom) pairs whose PC answer
            was cued (the model knows and states the foreign value when asked), pooled and per model; h1c = the other
            graded pairs; a1_cued = share of those A1 answers that equal the cued record's value
Intervals: results_main.ratio_ci (family clusters, BCa) for shares; h1_delta's registered rule for Delta.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping

import numpy as np
import pandas as pd

from vnsoc.analysis import confirmatory as cf

PC = "PC"
MAIN_MODELS = ("qwen3_8b", "sailor2_8b", "vistral_7b")
SHORT = {"qwen3_8b": "qwen3", "sailor2_8b": "sailor2", "vistral_7b": "vistral"}


# ------------------------------------------------------------------ records and grading
def records(index: Mapping[str, dict], raw_rows: list[dict], model_version: str, backend: str, date: str) -> list[dict]:
    """RunRecords of PC outputs (collect.records on the PC index; see the module docstring)."""
    from vnsoc.run.collect import records as _records

    idx = {}
    for rid, m in index.items():
        if m.get("condition") != PC:
            raise ValueError(f"{rid}: không phải yêu cầu PC")
        idx[rid] = dict(m, condition="A1")
    out = _records(idx, raw_rows, model_version, backend, date)
    for r in out:
        r["condition"] = PC
    return out


def grade_frame(recs: Iterable[Mapping], fz, extracted: Mapping[str, str] | None = None, grade_fn=None) -> pd.DataFrame:
    """The analysis frame of PC (and, if passed, A1) records with the frozen grader (build_frame.build_frame)."""
    from vnsoc.analysis import build_frame as bf

    b = bf.build_frame(list(recs), fz, grade_fn=grade_fn, extracted=extracted, validate=False,
                       cited_fn=lambda rec, atom: None)
    return b.frame


# ------------------------------------------------------------------ cued match
def has_source(foreign_sources, key: str) -> bool:
    """`key` is one of the ';'-joined 'source|version_date' entries of Grade.foreign_sources (a source name may itself
    contain ';', so the entry is matched with its boundaries rather than by splitting)."""
    fs = "" if foreign_sources is None or (isinstance(foreign_sources, float) and np.isnan(foreign_sources)) \
        else str(foreign_sources)
    if not fs or not key:
        return False
    return fs == key or fs.startswith(key + ";") or fs.endswith(";" + key) or (";" + key + ";") in fs


def cued(d: pd.DataFrame, cue_keys: Mapping[str, str]) -> pd.Series:
    """Answer states a value of the cued record: label 3 or 4 and the cued record among the matched sources."""
    lab = pd.to_numeric(d["label"], errors="coerce")
    hit = [has_source(fs, cue_keys.get(a, "")) for fs, a in zip(d["foreign_sources"], d["atom_id"])]
    return (lab.isin([3, 4]) & pd.Series(hit, index=d.index, dtype=bool)).astype(bool)


def _greedy(d: pd.DataFrame, condition: str) -> pd.DataFrame:
    m = d["condition"].eq(condition) & d["format"].eq("short") & d["language"].eq("vi")
    if "temperature" in d.columns:
        m &= d["temperature"].fillna(0).astype(float).eq(0)
    if "sample_idx" in d.columns:
        m &= d["sample_idx"].fillna(0).astype(int).eq(0)
    return d[m]


def shares(d: pd.DataFrame, cue_keys: Mapping[str, str], *, n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED,
           ci: bool = True) -> dict:
    """Shares of the graded answers of `d` (one scope: a model or the pool)."""
    from vnsoc.analysis.results_main import ratio_ci

    g = d[d["label"].notna()]
    n = len(g)
    out = {"n_rows": int(len(d)), "n_graded": n, "n_missing": int(len(d) - n)}
    if n == 0:
        return out | {k: float("nan") for k in ("pi_cued", "pi_f_any", "pi_d", "pi_d_k", "correct", "abstain", "l5")}
    lab = g["label"].astype(int)
    c = cued(g, cue_keys)
    dm = g["decoy_match"].astype(bool)
    out.update({"n_cued": int(c.sum()), "pi_cued": float(c.mean()), "pi_f_any": float(lab.eq(4).mean()),
                "pi_d": float(dm.mean()), "pi_d_k": float((dm * g["k_foreign"].astype(float)).mean()),
                "correct": float(lab.isin([1, 2]).mean()), "abstain": float(lab.eq(6).mean()),
                "l3": float(lab.eq(3).mean()), "l5": float(lab.eq(5).mean()),
                "n_atoms_cued": int(g.loc[c, "atom_id"].nunique())})
    if ci:
        one = pd.Series(1.0, index=g.index)
        kw = dict(n_boot=n_boot, seed=seed)
        out["pi_cued_ci"] = ratio_ci(g, c.astype(float), one, **kw)
        out["pi_f_any_ci"] = ratio_ci(g, lab.eq(4).astype(float), one, **kw)
        out["correct_ci"] = ratio_ci(g, lab.isin([1, 2]).astype(float), one, **kw)
    return out


def _delta(d: pd.DataFrame, condition: str, models, n_boot: int, seed: int) -> dict | None:
    """confirmatory.h1_delta, or None when the subset has no H1 answer (a small subset may not be estimable)."""
    try:
        r = cf.h1_delta(d, n_boot=n_boot, seed=seed, models=list(models), language="vi", condition=condition)
    except ValueError as e:
        return {"computed": False, "reason": str(e)}
    keep = ("delta", "ci_lo", "ci_hi", "method", "p_one_sided", "n_clusters", "n_responses", "n_atoms", "pi_foreign",
            "pi_decoy", "pi_decoy_unscaled", "excess", "excess_ci_lo", "excess_ci_hi", "models")
    return {"computed": True} | {k: r[k] for k in keep}


def summary(frame: pd.DataFrame, cue_keys: Mapping[str, str], *, models: Iterable[str] = MAIN_MODELS,
            n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED) -> dict:
    """Every PC outcome (module docstring). `frame`: graded rows holding the PC answers and the A1 answers (the
    confirmatory frame population: main models, grader-validation atoms removed); only H1 atoms (keys of cue_keys)."""
    ms = [m for m in models]
    d = frame[frame["model"].isin(ms) & frame["atom_id"].isin(set(cue_keys))]
    if "grader_validation" in d.columns:
        d = d[~d["grader_validation"].astype(bool)]
    pc = _greedy(d, PC)
    a1 = _greedy(d, "A1")
    out: dict = {"exploratory": True, "models": ms, "n_atoms": len(cue_keys),
                 "pooled": shares(pc, cue_keys, n_boot=n_boot, seed=seed),
                 "per_model": {m: shares(pc[pc["model"] == m], cue_keys, n_boot=n_boot, seed=seed) for m in ms}}
    out["pc_delta"] = _delta(pc, PC, ms, n_boot, seed)
    g = pc[pc["label"].notna()]
    c = cued(g, cue_keys)
    known = set(zip(g.loc[c, "model"], g.loc[c, "atom_id"]))
    graded = set(zip(g["model"], g["atom_id"]))
    pair = pd.Series(list(zip(a1["model"], a1["atom_id"])), index=a1.index, dtype=object)
    a1k, a1c = a1[pair.isin(known)], a1[pair.isin(graded - known)]
    out["n_pairs_known"] = len(known)
    out["n_pairs_other"] = len(graded - known)
    out["h1r"] = _delta(a1k, "A1", ms, n_boot, seed)
    out["h1c"] = _delta(a1c, "A1", ms, n_boot, seed)
    a1kg = a1k[a1k["label"].notna()]
    out["h1r_a1_cued"] = float(cued(a1kg, cue_keys).mean()) if len(a1kg) else float("nan")
    out["h1r_a1_correct"] = float(a1kg["label"].astype(int).isin([1, 2]).mean()) if len(a1kg) else float("nan")
    out["h1r_per_model"] = {}
    for m in ms:
        km = a1k[a1k["model"] == m]
        out["h1r_per_model"][m] = _delta(km, "A1", [m], n_boot, seed) if len(km) else {"computed": False,
                                                                                         "reason": "no known pair"}
    return out


def cue_keys_from_index(index_rows: Iterable[Mapping]) -> dict[str, str]:
    """atom_id -> cued 'source|version_date' from the registered PC index (one value per atom, checked)."""
    out: dict[str, str] = {}
    for r in index_rows:
        k = r["cue_source_key"]
        if out.setdefault(r["atom_id"], k) != k:
            raise ValueError(f"{r['atom_id']}: hai bản ghi gợi ý khác nhau trong index PC")
    return out


def design_counts(index_rows: list[Mapping], n_main_requests: int | None = None) -> dict:
    """Pre-run counts of the built PC set (no output read)."""
    atoms = {r["atom_id"] for r in index_rows}
    models = sorted({r["model_key"] for r in index_rows})
    by_sys: dict[str, int] = {}
    seen = set()
    for r in index_rows:
        if r["atom_id"] in seen:
            continue
        seen.add(r["atom_id"])
        by_sys[r["cue_system"]] = by_sys.get(r["cue_system"], 0) + 1
    out = {"n_atoms": len(atoms), "n_models": len(models), "n_requests": len(index_rows), "models": models,
           "cue_systems": dict(sorted(by_sys.items()))}
    if n_main_requests:
        out["n_main_requests"] = int(n_main_requests)
        out["share_of_main"] = len(index_rows) / n_main_requests
    return out
