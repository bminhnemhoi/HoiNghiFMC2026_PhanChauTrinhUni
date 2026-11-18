"""Tests for the analysis frame and driver of Addendum 4 (review M2 rev-methods#2 = R2.7; rev-novelty#6; model and
errata exclusion; the exploratory API branch). Simulated RunRecords on the REAL frozen atom metadata; no model output
is read. src/vnsoc/analysis/build_frame.py, api_explore.py."""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from vnsoc import normalize_vi as nv
from vnsoc.analysis import build_frame as bf
from vnsoc.analysis import confirmatory as cf

ROOT = Path(__file__).resolve().parents[1]
NEED = [ROOT / "data" / "frozen" / "atoms_v1.jsonl", ROOT / "data" / "frozen" / "questions_v1.jsonl",
        ROOT / "data" / "interim" / "runset_v1.json", ROOT / "data" / "interim" / "grader_validation_atoms_2.json"]
frozen_data = pytest.mark.skipif(not all(p.exists() for p in NEED), reason="cần dữ liệu đóng băng")
PILOT_H1 = {"A-1740_2026-p001-074", "A-3192_2010-001", "A-5481_2020-p001-110"}
API = "claude_haiku_5_5"


# ------------------------------------------------------------------ pure helpers
def test_value_repr_roundtrip():
    vals = [nv.Num(65.0, 65.0, "year", None), nv.Num(1.5, 2.0, "mg/kg", ">="), nv.BP(140.0, 90.0, None),
            nv.Schedule((0, 3, 7), "day"), nv.Drugs(frozenset({"isoniazid", "rifampicin"})), nv.Cat(frozenset({"a"})),
            nv.Drugs(frozenset())]
    for v in vals:
        assert bf.value_from_repr(repr(v)) == v
    with pytest.raises(ValueError):
        bf.value_from_repr("__import__('os')")


def test_signal_equality_and_s3():
    a, b = [nv.Num(65.0, 65.0, "year", None)], [nv.Num(65.0, 65.0, "year", ">")]
    assert bf.same_values(a, b)                       # comparator written once (vnsoc.grade._same)
    assert not bf.same_values(a, [nv.Num(60.0, 60.0, "year", None)])
    assert bf.same_values(None, None) and not bf.same_values(None, a) and not bf.same_values(a, [])
    assert not bf.s3_fires(None, None)                # no value stated: never fires
    assert bf.s3_fires(a, None)                       # no valid citation
    assert not bf.s3_fires(a, [nv.Num(65.0, 65.0, "year", None), nv.Num(3.0, 3.0, "year", None)])
    assert bf.s3_fires(a, [nv.Num(3.0, 3.0, "year", None)])
    assert bf.s3_fires([], [nv.Num(3.0, 3.0, "year", None)])     # unit-mismatch answer: no identical value
    d = [nv.Drugs(frozenset({"x", "y"}))]
    assert not bf.s3_fires(d, [nv.Drugs(frozenset({"x", "y", "z"}))])
    assert bf.s3_fires(d, [nv.Drugs(frozenset({"x"}))])


def test_cite_chunk_ids():
    ret = ["C00010", "C00020", "C00030"]
    assert bf.cite_chunk_ids("abc\nNGUỒN: [P2]\nĐÁP ÁN: 5 ngày", ret) == ["C00020"]
    assert bf.cite_chunk_ids("SOURCE: [P1, P3]\nANSWER: 5 days", ret) == ["C00010", "C00030"]
    assert bf.cite_chunk_ids("Nguồn: P4\nĐÁP ÁN: 5", ret) == []            # outside the retrieved set
    assert bf.cite_chunk_ids("SOURCE: C00030", ret) == ["C00030"]
    assert bf.cite_chunk_ids("ĐÁP ÁN: 5 (P1)", ret) == []                   # no citation line
    assert bf.cite_chunk_ids("<think>NGUỒN: [P1]</think>\nĐÁP ÁN: 5", ret) == []


def test_truncated_rule():
    assert bf.truncated("length", 10, 128) and not bf.truncated("stop", 128, 128)
    assert bf.truncated(None, 128, 128) and not bf.truncated(None, 127, 128) and not bf.truncated(np.nan, None, 128)


# ------------------------------------------------------------------ frozen metadata
@pytest.fixture(scope="module")
def fz():
    return bf.load_frozen()


@frozen_data
def test_meta_sets_match_registration(fz):
    m = fz.meta
    h1 = m[m.in_h1]
    assert (len(h1), h1.conflict_family.nunique(), h1.guideline.nunique()) == (242, 191, 23)
    assert set(h1.loc[h1.pilot, "atom_id"]) == PILOT_H1
    assert int(m.in_h2.sum()) == 49 and m[m.in_h2].conflict_family.nunique() == 44
    assert int(m.in_h3.sum()) == 584 and int(m.in_h4.sum()) == 1285
    assert m[m.in_u].split.value_counts().to_dict() == {"ref": 255, "cal": 510, "test": 511}
    assert m[m.in_rq3].split.value_counts().to_dict() == {"ref": 255, "cal": 507, "test": 511}
    gv = m[m.grader_validation]
    assert len(gv) == 120 and not (gv.in_h1 | gv.in_h2 | gv.in_h3 | gv.in_h4 | gv.in_u).any()
    assert (m.loc[m.runset_group != "rest", "ipw"] == 1).all() and (m.loc[m.runset_group == "rest", "ipw"] > 15).all()
    # the frozen split is the registered split_map over U (prereg §2.6)
    u = m[m.in_u]
    sm = cf.split_map(u[["atom_id", "conflict_family", "guideline"]])
    assert all(sm[a] == s for a, s in zip(u.atom_id, u.split))


# ------------------------------------------------------------------ RunRecords
def _rec(aid, lang, cond, out, *, model="qwen3_8b", sample=0, temp=0.0, fmt="short", retrieved=(), qfmt="short",
         qid=None, logprob=-0.2):
    qid = qid or f"{aid}|{qfmt}|{lang}"
    return {"run_id": f"{qid}|{cond}|{model}|{sample}#0", "model": model, "model_version": "test", "date": "2026-12-01",
            "atom_id": aid, "question_id": qid, "format": fmt, "language": lang, "condition": cond,
            "sample_idx": sample, "temperature": temp, "max_tokens": 128, "prompt_hash": "h",
            "retrieved_ids": list(retrieved), "raw_output": out, "tokens_in": 10, "tokens_out": 5,
            "logprob_answer": logprob, "finish_reason": "stop", "options": {}, "backend": "ollama", "error": None,
            "engine": "ollama 0.40.8 test"}


@frozen_data
def test_frozen_grader_and_signals_on_real_atoms(fz):
    A, B = "A-162_2024-p037-247", "A-1154_2024-404"        # 65 tuổi (WHO 60, decoy 70); 85 mmHg (US 80, decoy 90)
    ret = ["C90001", "C90002"]
    recs = [_rec(A, "vi", "A1", "ĐÁP ÁN: 65 tuổi"), _rec(A, "en", "A1", "ANSWER: 65 years"),
            _rec(A, "vi", "A2", "Theo đoạn trích.\nNGUỒN: [P1]\nĐÁP ÁN: 65 tuổi", retrieved=ret),
            _rec(A, "en", "A2", "SOURCE: [P1]\nANSWER: 60 years", retrieved=ret),
            _rec(A, "vi", "A3", "ĐÁP ÁN: 70 tuổi"),
            _rec(B, "vi", "A1", "ĐÁP ÁN: 80 mmHg"), _rec(B, "en", "A1", "ANSWER: 85 mmHg"),
            _rec(B, "vi", "A2", "NGUỒN: [P2]\nĐÁP ÁN: 85 mmHg", retrieved=ret),
            _rec(B, "en", "A2", "ANSWER: 85 mmHg", retrieved=ret)]
    recs += [_rec(A, "vi", "A2", f"ĐÁP ÁN: {v} tuổi", sample=k, temp=0.7, retrieved=ret)
             for k, v in ((1, 65), (2, 65), (3, 60))]
    chunks = {"C90001": "Người cao tuổi trên 65 tuổi cần theo dõi.", "C90002": "Huyết áp tâm trương mục tiêu 90 mmHg."}
    b = bf.build_frame(recs, fz, chunk_texts=chunks)
    f = b.frame.set_index(["atom_id", "language", "condition"])
    assert len(b.frame) == 9 and len(b.samples) == 3
    assert f.loc[(A, "vi", "A1"), "label"] == 2 and f.loc[(A, "en", "A2"), "label"] == 4
    assert f.loc[(A, "en", "A2"), "foreign_systems"] == "WHO_global"
    assert f.loc[(A, "vi", "A3"), "label"] == 5 and bool(f.loc[(A, "vi", "A3"), "decoy_match"])
    assert f.loc[(B, "vi", "A1"), "foreign_systems"] == "US"
    r = f.loc[(A, "vi", "A2")]
    assert (r.s1, r.s2, r.s3, r.group_signal) == (0.0, 1.0, 0.0, "disagree")
    assert r.consistency == pytest.approx(2 / 3)
    assert f.loc[(A, "en", "A2"), "s3"] == 1.0                # 60 is not in the cited chunk
    r = f.loc[(B, "vi", "A2")]
    assert (r.s1, r.s2, r.s3, r.group_signal) == (1.0, 0.0, 1.0, "disagree")
    assert np.isnan(r.consistency)                            # no sampled answer
    r = f.loc[(B, "en", "A2")]
    assert (r.s1, r.s2, r.s3) == (0.0, 0.0, 1.0)              # no citation line -> s3
    assert b.report["n_without_samples"] == 3 and b.report["models_main"] == ["qwen3_8b"]
    assert f.loc[(A, "vi", "A1"), "split"] == fz.meta.loc[A, "split"]
    with pytest.raises(ValueError):                           # duplicate greedy record
        bf.build_frame(recs + [recs[0]], fz, chunk_texts=chunks)
    with pytest.raises(ValueError):                           # unknown question
        bf.build_frame([_rec(A, "vi", "A1", "x", qid="nope|short|vi")], fz, chunk_texts=chunks)


# ------------------------------------------------------------------ end to end with a fake grader
def _u(s: str) -> float:
    return int(hashlib.sha256(s.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


def fake_grade(rec, atom, q):
    h = _u(rec["run_id"])
    cond, conflict = rec["condition"], atom.get("conflict_status") == "conflict"
    if q["format"] == "mcq":
        lab = 2 if h < 0.6 else 4 if h < 0.85 else 5
    elif cond == "A2":
        lab = 2 if h < 0.7 else 4 if (h < 0.82 and conflict) else 5
    elif cond == "A1":
        lab = 2 if h < 0.5 else 4 if (h < 0.78 and conflict) else 5 if h < 0.95 else 6
    else:
        lab = 2 if h < 0.75 else 3 if h < 0.8 else 4 if (h < 0.9 and conflict) else 5 if h < 0.97 else 6
    decoy = lab == 5 and bool(atom.get("decoy")) and _u(rec["run_id"] + "d") < 0.4
    fs = ("US" if atom.get("us_unique") else "WHO_global") if lab == 4 else ""
    parsed = () if lab == 6 else (repr(nv.Num(float(lab), float(lab), "x", None)),)
    return {"label": lab, "label_name": str(lab), "vn_match": lab in (1, 2), "decoy_match": decoy,
            "foreign_systems": fs, "foreign_sources": "", "superseded": "", "parse_method": "answer_line",
            "multi": False, "partial": False, "unit_assumed": False, "underspecified": False,
            "needs_llm_pending": False, "llm_extraction": "none", "parsed": parsed}


def fake_cited(rec, atom):
    if _u(rec["raw_output"] + "c") < 0.1:
        return None
    return [nv.Num(2.0, 2.0, "x", None)]


def _fake_records(fz, models=bf.MAIN_MODELS, samples=2, api=False):
    recs = []
    by = {}
    for q in fz.questions.values():
        by.setdefault(q["atom_id"], []).append(q)
    for aid in fz.meta.index:
        for q in by.get(aid, []):
            if q["format"] == "short":
                for m in models:
                    for cond in ("A1", "A2", "A3"):
                        if cond == "A3" and not fz.meta.loc[aid, "has_a3"]:
                            continue
                        recs.append(_rec(aid, q["language"], cond, f"out {aid} {q['language']} {cond} {m}", model=m))
                    for k in range(1, samples + 1):
                        recs.append(_rec(aid, q["language"], "A2", f"s {aid} {k} {m}", model=m, sample=k, temp=0.7))
    if api:
        for aid in fz.meta.index[fz.meta.in_h1]:
            for q in by.get(aid, []):
                if q["format"] == "short":
                    for cond in ("A0", "A1", "A2", "A3"):
                        recs.append(_rec(aid, q["language"], cond, f"api {aid} {cond}", model=API, logprob=None))
                elif q["format"] == "mcq":
                    recs.append(_rec(aid, q["language"], "A1", f"api mcq {q['question_id']}", model=API, fmt="mcq",
                                     qid=q["question_id"], logprob=None))
    return recs


@pytest.fixture(scope="module")
def built(fz):
    return bf.build_frame(_fake_records(fz, api=True), fz, grade_fn=fake_grade, cited_fn=fake_cited)


@pytest.fixture(scope="module")
def result(built):
    return bf.run_main(built.frame, n_boot=199, regime_b_splits=2, rerandomisations=2)


@frozen_data
def test_run_main_end_to_end_populations(built, result):
    meta = result["meta"]
    assert meta["models"] == sorted(bf.MAIN_MODELS)
    assert meta["exploratory_models_not_pooled"] == [API]
    assert meta["grader_validation_atoms_in_frame"] == 0
    assert set(meta["pilot_atoms_in_h1"]) == PILOT_H1                     # pilot atoms of the H1 set stay in H1
    assert result["h1"]["n_atoms"] == 242 and result["h2"]["n_pairs"] == 147
    assert all(r["n"] == 584 for r in result["h3"]["per_model"].values())
    assert result["h4"]["n_clusters"] == 25
    assert set(result["dr3"]["cells"]) == {f"{m}|{lg}" for m in bf.MAIN_MODELS for lg in ("vi", "en")}
    assert meta["rq3_split_atoms"] == {"ref": 255, "cal": 510, "test": 511}
    for m in bf.MAIN_MODELS:
        r = result["rq3"][m]
        assert r["vi"]["split_source"] == "column" and r["vi"]["split_column"] == "split"
        assert r["vi"]["n_rows"] == {"ref": 255, "cal": 507, "test": 511}   # 3 indistinguishable atoms of cal dropped
        assert r["en"]["split_source"] == "column"
        assert r["vi_cluster_split"]["split_column"] == "split_cluster"
        assert sum(r["vi_cluster_split"]["n_rows"].values()) == 1273
        assert r["vi_regime_b"]["n_splits"] == 2
    # no grader-validation atom anywhere in a confirmatory population
    conf = bf.confirmatory_frame(built.frame)
    assert not conf["atom_id"].isin(set(built.frame.loc[built.frame.grader_validation, "atom_id"])).any()
    assert set(conf["model"]) == set(bf.MAIN_MODELS)
    rq = bf.rq3_frame_frozen(conf)
    assert not rq["pilot"].any() and rq["split"].isin(bf.SPLITS).all()


@frozen_data
def test_unassigned_split_raises(built):
    conf = bf.confirmatory_frame(built.frame)
    bad = conf.copy()
    i = bad.index[(~bad["pilot"]) & (bad["condition"] == "A2")][0]
    bad.loc[i, "split"] = "unassigned"
    with pytest.raises(bf.SplitError):
        bf.rq3_frame_frozen(bad)
    with pytest.raises(bf.SplitError):
        bf.certified_rq3_frozen(bad, model="qwen3_8b", language="vi")
    fr = built.frame.copy()
    fr.loc[i, "split"] = "unassigned"
    with pytest.raises(bf.SplitError):                     # never swallowed by _safe, never split_map
        bf.run_main(fr, n_boot=99, regime_b_splits=0, rerandomisations=0)


@frozen_data
def test_model_and_errata_exclusion(built):
    r = bf.run_h4_rq3_without(built.frame, "vistral_7b", n_boot=199, rerandomisations=0)
    assert r["models"] == ["qwen3_8b", "sailor2_8b"] and r["h4"]["models"] == ["qwen3_8b", "sailor2_8b"]
    assert set(r["rq3"]) == {"qwen3_8b", "sailor2_8b"}
    drop = ["A-162_2024-p037-247", "A-1154_2024-404"]
    conf = bf.confirmatory_frame(built.frame, exclude_atoms=drop)
    assert cf.h1_delta(conf, n_boot=99)["n_atoms"] == 240
    with pytest.raises(ValueError):
        bf.main_models([API])                              # an API model can never join H1-H4/RQ3


@frozen_data
def test_api_branch_descriptive_only(built):
    from vnsoc.analysis.api_explore import describe_api

    ex = bf.exploratory_frame(built.frame)
    assert set(ex["model"]) == {API}
    t = describe_api(built.frame, n_boot=199)
    assert set(t["model"]) == {API} and set(t["condition"]) == {"A0", "A1", "A2", "A3"}
    assert set(t["format"]) == {"short", "mcq"}
    assert t["label"].str.startswith("exploratory").all()
    s = t[(t["format"] == "short") & (t["condition"] == "A1") & (t["language"] == "vi")].iloc[0]
    d = ex[(ex["condition"] == "A1") & (ex["language"] == "vi") & (ex["format"] == "short") & ex["in_h1"]]
    pf = d["label"].eq(4).mean()
    pdd = (d["k_foreign"] * d["decoy_match"].astype(float)).mean()
    assert s["pi_f"] == pytest.approx(pf) and s["delta"] == pytest.approx(pf - pdd)
    assert s["delta_lo"] <= s["delta"] <= s["delta_hi"]
    with pytest.raises(ValueError):
        describe_api(built.frame, models=["qwen3_8b"])


@frozen_data
def test_llm_extraction_errors_and_missing_signal_inputs(fz):
    A = "A-162_2024-p037-247"
    multi = "Người bệnh trên 65 tuổi, hoặc 70 tuổi tùy trường hợp."          # no answer line, two values -> needs_llm
    recs = [_rec(A, "vi", "A1", multi), _rec(A, "en", "A1", multi), _rec(A, "vi", "A3", multi),
            _rec(A, "vi", "A2", "NGUỒN: [P1]\nĐÁP ÁN: 65 tuổi", retrieved=["C90001"])]
    err = _rec(A, "en", "A2", "", retrieved=["C90001"])
    err["error"], err["raw_output"] = "timeout", ""
    recs.append(err)
    rid = {r["language"] + r["condition"]: r["run_id"] for r in recs}
    b = bf.build_frame(recs, fz, extracted={rid["enA1"]: "65 years", rid["viA3"]: ""},
                       chunk_texts={"C90001": "trên 65 tuổi"})
    f = b.frame.set_index(["language", "condition"])
    assert np.isnan(f.loc[("vi", "A1"), "label"]) and bool(f.loc[("vi", "A1"), "needs_llm_pending"])
    assert f.loc[("en", "A1"), "label"] == 2 and f.loc[("en", "A1"), "llm_extraction"] == "used"
    assert f.loc[("vi", "A3"), "label"] == 6 and f.loc[("vi", "A3"), "llm_extraction"] == "empty"
    assert np.isnan(f.loc[("en", "A2"), "label"]) and f.loc[("en", "A2"), "error"] == "timeout"
    r = f.loc[("vi", "A2")]
    assert (r.s1, r.s2, r.s3, r.s1_input_missing, r.s2_input_missing) == (0.0, 0.0, 0.0, 1.0, 1.0)
    assert r.group_signal == "agree"
    assert pd.isna(f.loc[("en", "A2"), "group_signal"])                 # no graded served answer, no group
    assert b.report["n_needs_llm_pending"] == 1 and b.report["n_llm_empty"] == 1 and b.report["n_errors"] == 1
    assert b.report["n_s1_input_missing"] == 1 and b.report["n_s2_input_missing"] == 1


def test_errata_csv_reader(tmp_path):
    p = tmp_path / "errata_atoms_v1.csv"
    p.write_text("atom_id,reason\nA-1,DR8\n,\nA-2,khoảng\n", encoding="utf-8")
    assert bf._read_ids_csv(p, "atom_id") == {"A-1": "DR8", "A-2": "khoảng"}
    assert bf._read_ids_csv(tmp_path / "none.csv", "atom_id") == {}
    q = tmp_path / "bad.csv"
    q.write_text("id\nx\n", encoding="utf-8")
    with pytest.raises(ValueError):
        bf._read_ids_csv(q, "question_id")


@frozen_data
def test_descriptive_and_gv_frames(built):
    gv = bf.gv_frame(built.frame)
    assert gv["atom_id"].nunique() == 120 and gv["grader_validation"].all()
    d = bf.descriptive_frame(built.frame)
    assert not d["grader_validation"].any() and set(d["model"]) == set(bf.MAIN_MODELS)


@frozen_data
def test_frame_feeds_weighting_and_audit_modules(built):
    from vnsoc.analysis import label_audit as la
    from vnsoc.analysis import weighted as wt

    conf = bf.confirmatory_frame(built.frame)
    w = wt.rr_mh_weighted(conf, n_boot=99)
    u = wt.rr_mh_weighted(conf.assign(ipw=1.0), n_boot=99)
    assert np.isfinite(w["rr"]) and u["rr"] == pytest.approx(cf.h4_risk_ratio(conf, n_boot=99)["rr"])
    rq = bf.rq3_frame_frozen(conf)
    p = wt.rq3_weighted_pool(rq, model="qwen3_8b")
    assert len(p["rows"]) == 8
    sample, design = la.draw_label_audit(conf, seed=20261201)
    assert set(sample["cell"]) == set(la.CELLS) and set(sample["model"]) == set(bf.MAIN_MODELS)
    assert not sample["atom_id"].isin(set(built.frame.loc[built.frame.grader_validation, "atom_id"])).any()
    h1 = sample[(sample["cell"] == "A1vi_conflict") & (sample["sub"] == "h1")]
    assert h1["atom_id"].isin(set(built.frame.loc[built.frame.in_h1, "atom_id"])).all()
