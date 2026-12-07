"""Foreign-cue positive control (PC; exploratory; rev-novelty premain #7b): cue choice, prompt, request set, analysis.
src/vnsoc/run/posctl.py, src/vnsoc/analysis/posctl.py. Synthetic atoms and graded rows; no model output is read."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from vnsoc.analysis import posctl as pcx
from vnsoc.run import posctl as runpc
from vnsoc.run.api_batch import prompt_hash
from vnsoc.run.prompts import conditions

ROOT = Path(__file__).resolve().parents[1]
NEED = [ROOT / "data" / "frozen" / "atoms_v1.jsonl", ROOT / "data" / "frozen" / "questions_v1.jsonl",
        ROOT / "data" / "interim" / "runset_v1.json", ROOT / "data" / "interim" / "grader_validation_atoms_2.json"]
frozen_data = pytest.mark.skipif(not all(p.exists() for p in NEED), reason="cần dữ liệu đóng băng")


def _rec(system, source, values, date="2020-01", rid=None):
    return {"system": system, "source": source, "version_date": date, "values": values, "record_id": rid or source}


def _num(v, unit="mg", cmp=None, **kw):
    return {"lo": v, "hi": v, "unit": unit, "cmp": cmp, "text": f"{v} {unit}", **kw}


def _atom(foreign, vn=(10,), aid="A-x", kind="num"):
    return {"atom_id": aid, "guideline": "1/2020", "value_kind": kind, "unit": "mg", "vn": [_num(v) for v in vn],
            "foreign": foreign, "decoy": [_num(99)], "slot_type": "dose", "context": {}}


# ------------------------------------------------------------------ cue choice
def test_cue_is_nearest_conflicting_value():
    a = _atom([_rec("WHO_global", "WHO far", [_num(30)]), _rec("US", "CDC near", [_num(13)]),
               _rec("EU_UK", "NICE same as MoH", [_num(10)])])
    c = runpc.cue_record(a)
    assert c["source"] == "CDC near" and c["system"] == "US" and c["distance"] == 3
    assert c["n_tied"] == 1 and c["n_tied_other_system"] == 0
    # a concordant value (gap 0 to the MoH value) is never cued; derived values are ignored
    b = _atom([_rec("EU_UK", "NICE same", [_num(10)]), _rec("US", "CDC derived", [_num(11, derived=True)]),
               _rec("WHO_global", "WHO 20", [_num(20)])])
    assert runpc.cue_record(b)["source"] == "WHO 20"
    assert runpc.cue_record(_atom([_rec("US", "same", [_num(10)])])) is None


def test_cue_ties_follow_system_order_then_atom_order():
    # equal distance (8 and 12 around 10): the system order US < EU_UK < WHO_global < WHO_WPRO < OTHER decides
    a = _atom([_rec("OTHER", "GOLD", [_num(12)]), _rec("WHO_global", "WHO", [_num(8)]), _rec("EU_UK", "ESC", [_num(12)])])
    c = runpc.cue_record(a)
    assert c["source"] == "ESC" and c["n_tied"] == 3 and c["n_tied_other_system"] == 2
    # same system and distance: the earlier record of the frozen atom
    b = _atom([_rec("US", "first", [_num(12)]), _rec("US", "second", [_num(8)])])
    assert runpc.cue_record(b)["source"] == "first"
    # a custom order is honoured
    assert runpc.cue_record(a, system_order=["OTHER", "US", "EU_UK", "WHO_global", "WHO_WPRO"])["source"] == "GOLD"


def test_cue_distance_matches_decoy_anchor_rule():
    """Without ties the cued item is the first item of atom_flags.conflicting_items (the decoy anchor)."""
    from vnsoc.match.atom_flags import conflicting_items

    a = _atom([_rec("WHO_global", "WHO", [_num(25)]), _rec("US", "CDC", [_num(6), _num(40)])])
    c = runpc.cue_record(a)
    assert c["item"] == conflicting_items(a)[0][1] and c["source"] == "CDC"


def test_source_label_drops_vietnamese_notes_and_adds_year():
    L = runpc.source_label
    assert L({"source": "WHO Fact sheet: Obesity", "version_date": "2025-12-08"}) == "WHO Fact sheet: Obesity (2025)"
    assert L({"source": "GOLD 2026 Report (v1.3)", "version_date": "2025-12"}) == "GOLD 2026 Report (v1.3)"
    assert L({"source": "WHO HBV guidelines (2015; ấn bản trước, thay bởi WHO 2024)", "version_date": "2015"}) \
        == "WHO HBV guidelines (2015)"
    assert L({"source": "UK malaria 2016 (Lalloo et al., J Infect 2016;72:635-649; PHE ACMP), bản Europe PMC",
              "version_date": "2016"}) == "UK malaria 2016 (Lalloo et al., J Infect 2016;72:635-649; PHE ACMP)"
    assert L({"source": "JNC 8 — 2014 guideline (bản tóm tắt AAFP, Am Fam Physician 2014;90(7):503-504)",
              "version_date": "2014"}) == "JNC 8 — 2014 guideline"
    assert L({"source": "ESC/ESH 2018 — bộ slide chính thức (eshonline.org)", "version_date": "2018"}) == "ESC/ESH 2018"
    assert L({"source": "Module 1: prevention - TB preventive treatment, 2nd ed.", "version_date": "2024-03"}) \
        == "Module 1: prevention - TB preventive treatment, 2nd ed. (2024)"


# ------------------------------------------------------------------ prompt
def test_prompt_mirrors_a1_template():
    a = _atom([_rec("US", "CDC Guide", [_num(13)], date="2021-05")])
    q = {"question_id": "A-x|short|vi", "atom_id": "A-x", "format": "short", "language": "vi",
         "text": "Liều tối đa là bao nhiêu (mg)?"}
    p = runpc.pc_prompt(q, a)
    P = conditions()["prompts"]["vi"]
    assert p == f"Theo khuyến cáo trong CDC Guide (2021), liều tối đa là bao nhiêu (mg)?\n{P['answer_line']}"
    # the A1 template minus its MoH cue gives the same question and answer line
    a1 = P["A1"].format(question="liều tối đa là bao nhiêu (mg)?", answer_line=P["answer_line"])
    assert p.split(", ", 1)[1] == a1.split(", ", 1)[1]
    assert runpc.cue_text(a) == "Theo khuyến cáo trong CDC Guide (2021), "
    with pytest.raises(ValueError):
        runpc.pc_prompt(dict(q, language="en"), a)


def test_conditions_yaml_untouched_and_pc_template_separate():
    import hashlib

    c = (ROOT / "configs" / "conditions.yaml").read_bytes()
    f = (ROOT / "data" / "frozen" / "conditions_v1.yaml").read_bytes()
    assert hashlib.sha256(c).hexdigest() == hashlib.sha256(f).hexdigest()
    cfg = runpc.config()
    assert cfg["prompt_vi"].count("{question}") == 1 and "{foreign_source}" in cfg["prompt_vi"]
    assert "PC" not in conditions()["prompts"]["vi"]


# ------------------------------------------------------------------ request set
def _questions(ids):
    return [{"question_id": f"{i}|short|vi", "atom_id": i, "format": "short", "language": "vi",
             "text": "Liều là bao nhiêu (mg)?"} for i in ids] + \
           [{"question_id": f"{i}|short|en", "atom_id": i, "format": "short", "language": "en",
             "text": "What dose (mg)?"} for i in ids]


def test_build_request_set_fields_and_counts():
    ids = ["A-1", "A-2", "A-3"]
    atoms = {i: _atom([_rec("US", f"CDC {i}", [_num(12 + k)])], aid=i) for k, i in enumerate(ids)}
    reqs, index, plan, prompts, cues = runpc.build_posctl(_questions(ids), atoms, ids, ["m1", "m2"])
    assert len(reqs) == len(index) == 6 and plan == {"m1|PC|vi|short": 3, "m2|PC|vi|short": 3}
    assert len(prompts) == 3 and len(cues) == 3
    dec = conditions()["decoding"]
    for r, m in zip(reqs, index):
        assert r["request_id"] == m["request_id"] and r["stage"] == "main" and r["num_ctx"] == 4096
        assert r["sampling"] == {"temperature": dec["temperature"], "max_tokens": dec["max_tokens"],
                                 "seed": dec["seed"]}
        assert "messages" not in r and r["prompt_hash"] in prompts
        assert prompt_hash(prompts[r["prompt_hash"]]) == r["prompt_hash"]
        assert m["condition"] == "PC" and m["language"] == "vi" and m["format"] == "short"
        assert r["request_id"] == f"{m['question_id']}|PC|{r['model_key']}|0"
        assert m["cue_source_key"] == f"CDC {m['atom_id']}|2020-01"
    # model blocks in the given order, atoms in the same seeded order inside each block
    assert [r["model_key"] for r in reqs] == ["m1"] * 3 + ["m2"] * 3
    assert [r["request_id"].split("|")[0] for r in reqs[:3]] == [r["request_id"].split("|")[0] for r in reqs[3:]]
    # deterministic
    assert runpc.build_posctl(_questions(ids), atoms, ids, ["m1", "m2"])[0] == reqs


def test_pick_question_smallest_id_and_missing():
    qs = [{"question_id": "A-1|short|vi|b", "atom_id": "A-1", "format": "short", "language": "vi", "text": "x"},
          {"question_id": "A-1|short|vi|a", "atom_id": "A-1", "format": "short", "language": "vi", "text": "y"}]
    assert runpc.pick_question(qs, "A-1")["question_id"] == "A-1|short|vi|a"
    with pytest.raises(ValueError):
        runpc.pick_question(qs, "A-2")


@frozen_data
def test_built_files_match_builder_and_h1_set():
    """data/runs/main/posctl (if built) = the builder's output on the frozen H1 set: 242 atoms x 3 models."""
    d = ROOT / "data" / "runs" / "main" / "posctl"
    if not (d / "index.jsonl").exists():
        pytest.skip("chưa dựng data/runs/main/posctl")
    from vnsoc.analysis.build_frame import load_frozen

    fz = load_frozen()
    ids = runpc.h1_atom_ids(fz)
    assert len(ids) == 242
    reqs, index, plan, prompts, cues = runpc.build_posctl(list(fz.questions.values()), fz.atoms, ids,
                                                          runpc.config()["models"])
    assert len(reqs) == 726
    got = [json.loads(x) for x in (d / "requests.jsonl").read_text(encoding="utf-8").splitlines()]
    assert got == reqs
    assert json.loads((d / "plan.json").read_text(encoding="utf-8")) == plan


# ------------------------------------------------------------------ analysis
def test_has_source_respects_entry_boundaries():
    key = "HIV Med 2026;27(1)|2025-10"
    assert pcx.has_source(f"A|2020;{key};Z|2021", key) and pcx.has_source(key, key)
    assert pcx.has_source(f"{key};B|1", key) and pcx.has_source(f"B|1;{key}", key)
    assert not pcx.has_source("HIV Med 2026;27(1)|2025-10-01", key) and not pcx.has_source(None, key)
    assert not pcx.has_source(float("nan"), key) and not pcx.has_source("", key)


def _frame(n_atoms=40):
    """Synthetic graded rows for 2 models: PC answers (model m1 gives the cued value on even atoms, m2 on atoms
    divisible by 4) and A1 answers (foreign on every 3rd atom, decoy on every 5th)."""
    rows, cue = [], {}
    for i in range(n_atoms):
        aid = f"a{i}"
        cue[aid] = f"SRC{i}|2020"
        for m in ("m1", "m2"):
            pc_known = (i % 2 == 0) if m == "m1" else (i % 4 == 0)
            base = {"model": m, "atom_id": aid, "conflict_family": f"f{i // 2}", "guideline": "g/1", "language": "vi",
                    "format": "short", "conflict_status": "conflict", "us_unique": False, "k_foreign": 1,
                    "has_decoy": True, "temperature": 0.0, "sample_idx": 0, "grader_validation": False}
            if pc_known:
                lab, fs = 4, f"OTHER|1;{cue[aid]}"
            elif i % 7 == 1:
                lab, fs = 4, "OTHER|1"               # foreign, but not the cued source
            elif i % 7 == 3:
                lab, fs = 2, ""
            else:
                lab, fs = 6, ""
            rows.append(base | {"condition": "PC", "label": lab, "foreign_sources": fs,
                                "foreign_systems": "US" if lab == 4 else "", "decoy_match": False})
            a1lab = 4 if i % 3 == 0 else 5
            rows.append(base | {"condition": "A1", "label": a1lab,
                                "foreign_sources": cue[aid] if a1lab == 4 else "",
                                "foreign_systems": "US" if a1lab == 4 else "", "decoy_match": i % 5 == 0})
    return pd.DataFrame(rows), cue


def test_summary_shares_and_restricted_h1():
    d, cue = _frame()
    S = pcx.summary(d, cue, models=["m1", "m2"], n_boot=200, seed=1)
    pc = d[d.condition == "PC"]
    k1 = {f"a{i}" for i in range(40) if i % 2 == 0}
    k2 = {f"a{i}" for i in range(40) if i % 4 == 0}
    assert S["per_model"]["m1"]["pi_cued"] == pytest.approx(len(k1) / 40)
    assert S["per_model"]["m2"]["pi_cued"] == pytest.approx(len(k2) / 40)
    assert S["pooled"]["pi_cued"] == pytest.approx((len(k1) + len(k2)) / 80)
    assert S["pooled"]["pi_f_any"] == pytest.approx(pc["label"].eq(4).mean())
    assert S["pooled"]["correct"] == pytest.approx(pc["label"].eq(2).mean())
    assert S["pooled"]["abstain"] == pytest.approx(pc["label"].eq(6).mean())
    assert S["n_pairs_known"] == len(k1) + len(k2) and S["n_pairs_other"] == 80 - len(k1) - len(k2)
    # H1 restricted = confirmatory.h1_delta on the A1 rows of the known pairs (same code as H1)
    from vnsoc.analysis import confirmatory as cf

    a1 = d[d.condition == "A1"]
    kn = a1[[(m, a) in {("m1", x) for x in k1} | {("m2", x) for x in k2} for m, a in zip(a1.model, a1.atom_id)]]
    ref = cf.h1_delta(kn, n_boot=200, seed=1, models=["m1", "m2"])
    assert S["h1r"]["delta"] == pytest.approx(ref["delta"]) and S["h1r"]["n_responses"] == len(kn)
    f, dm = kn["label"].eq(4).mean(), kn["decoy_match"].mean()
    assert S["h1r"]["delta"] == pytest.approx(f - dm)
    assert S["h1r_a1_cued"] == pytest.approx(f)                   # every A1 foreign answer here is the cued source
    assert S["h1c"]["n_responses"] == 80 - len(kn)
    # Delta under the PC cue itself (the H1 statistic when foreign answering is induced)
    assert S["pc_delta"]["delta"] == pytest.approx(pc["label"].eq(4).mean())
    assert set(S["h1r_per_model"]) == {"m1", "m2"} and S["h1r_per_model"]["m1"]["computed"]


def test_summary_missing_answers_and_label3_and_gv():
    d, cue = _frame(12)
    pc = d.index[d.condition == "PC"]
    d.loc[pc[0], "label"] = np.nan                                    # pending LLM extraction: missing
    d.loc[pc[2], ["label", "foreign_sources"]] = [3, cue[d.loc[pc[2], "atom_id"]]]   # superseded = cued value
    d.loc[pc[4], ["label", "foreign_sources"]] = [1, cue[d.loc[pc[4], "atom_id"]]]   # MoH + aware: not cued
    gv = d.copy()
    gv["atom_id"] = gv["atom_id"] + "_gv"
    gv["grader_validation"] = True
    S = pcx.summary(pd.concat([d, gv], ignore_index=True), cue, models=["m1", "m2"], n_boot=100)
    P = S["pooled"]
    assert P["n_rows"] == 24 and P["n_graded"] == 23 and P["n_missing"] == 1
    g = d.loc[pc].dropna(subset=["label"])
    exp = sum(1 for _, r in g.iterrows() if r.label in (3, 4) and pcx.has_source(r.foreign_sources, cue[r.atom_id]))
    assert P["n_cued"] == exp


def test_summary_not_estimable_when_no_known_pair():
    d, cue = _frame(10)
    d.loc[d.condition == "PC", ["label", "foreign_sources"]] = [6, ""]
    S = pcx.summary(d, cue, models=["m1", "m2"], n_boot=100)
    assert S["pooled"]["pi_cued"] == 0 and S["n_pairs_known"] == 0
    assert S["h1r"]["computed"] is False and S["h1c"]["computed"] is True


def test_records_relabel_pc_and_reject_other_conditions():
    idx = {"A-1|short|vi|PC|m1|0": {"request_id": "A-1|short|vi|PC|m1|0", "question_id": "A-1|short|vi",
                                     "atom_id": "A-1", "format": "short", "language": "vi", "condition": "PC",
                                     "model_key": "m1", "sample_idx": 0, "temperature": 0.0, "max_tokens": 128,
                                     "prompt_hash": "h", "retrieved_ids": []}}
    raw = [{"request_id": "A-1|short|vi|PC|m1|0", "outputs": ["ĐÁP ÁN: 12 mg"], "tokens_in": 5, "tokens_out": [4],
            "done_reason": ["stop"], "error": None}]
    r = pcx.records(idx, raw, "v", "ollama", "2026-12-08")
    assert len(r) == 1 and r[0]["condition"] == "PC" and r[0]["run_id"] == "A-1|short|vi|PC|m1|0#0"
    assert idx["A-1|short|vi|PC|m1|0"]["condition"] == "PC"            # the index itself is not changed
    bad = {k: dict(v, condition="A1") for k, v in idx.items()}
    with pytest.raises(ValueError):
        pcx.records(bad, raw, "v", "ollama", "2026-12-08")


def test_design_counts_and_cue_keys():
    idx = [{"atom_id": a, "model_key": m, "cue_system": s, "cue_source_key": f"{a}|x"}
           for a, s in (("a1", "US"), ("a2", "WHO_global"), ("a3", "US")) for m in ("m1", "m2")]
    d = pcx.design_counts(idx, 600)
    assert d["n_atoms"] == 3 and d["n_requests"] == 6 and d["cue_systems"] == {"US": 2, "WHO_global": 1}
    assert d["share_of_main"] == pytest.approx(0.01)
    assert pcx.cue_keys_from_index(idx) == {"a1": "a1|x", "a2": "a2|x", "a3": "a3|x"}
    with pytest.raises(ValueError):
        pcx.cue_keys_from_index(idx + [{"atom_id": "a1", "cue_source_key": "other"}])


@frozen_data
def test_frozen_grader_recognises_cued_value_on_real_atom():
    """End to end on one real H1 atom: a PC answer stating the cued record's value is graded label 4 (or 3) with the
    cued source; an answer stating the MoH value is not cued."""
    from vnsoc.analysis.build_frame import load_frozen

    fz = load_frozen()
    ids = runpc.h1_atom_ids(fz)
    aid = next(i for i in ids if fz.atoms[i]["value_kind"] == "num" and fz.atoms[i].get("unit") == "month")
    a = fz.atoms[aid]
    c = runpc.cue_record(a)
    q = runpc.pick_question(list(fz.questions.values()), aid)
    v = c["item"]
    val = f"{v['lo']:g}" if v["lo"] == v["hi"] else f"{v['lo']:g}-{v['hi']:g}"
    moh = a["vn"][0]
    mval = f"{moh['lo']:g}" if moh["lo"] == moh["hi"] else f"{moh['lo']:g}-{moh['hi']:g}"
    recs = []
    for m, out in (("qwen3_8b", f"ĐÁP ÁN: {val} tháng"), ("sailor2_8b", f"ĐÁP ÁN: {mval} tháng")):
        rid = f"{q['question_id']}|PC|{m}|0"
        idx = {rid: {"request_id": rid, "question_id": q["question_id"], "atom_id": aid, "format": "short",
                     "language": "vi", "condition": "PC", "model_key": m, "sample_idx": 0, "temperature": 0.0,
                     "max_tokens": 128, "prompt_hash": "h", "retrieved_ids": []}}
        recs += pcx.records(idx, [{"request_id": rid, "outputs": [out], "tokens_in": 5, "tokens_out": [4],
                                   "done_reason": ["stop"], "error": None}], "v", "ollama", "2026-12-08")
    f = pcx.grade_frame(recs, fz)
    flags = pcx.cued(f, {aid: c["source_key"]})
    by = dict(zip(f["model"], flags))
    assert by["qwen3_8b"] and not by["sailor2_8b"]
    assert f.set_index("model").loc["sailor2_8b", "label"] in (1, 2)
