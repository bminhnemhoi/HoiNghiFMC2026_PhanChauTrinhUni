"""Model-extension study (Addendum 6): request set, runner, blinding gate and analysis. No model output is read."""
import datetime as dt
import importlib.util
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from vnsoc.analysis import extension as ax
from vnsoc.run import engine, filing
from vnsoc.run import extension as rx

ROOT = Path(__file__).resolve().parents[1]
REQ = ROOT / "extension" / "inputs" / "requests_v1.jsonl"


def _runner():
    spec = importlib.util.spec_from_file_location("run_extension", ROOT / "extension" / "run_extension.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------------------------ request set
@pytest.mark.parametrize("title,want", [
    ("Quyết định 1740/QĐ-BYT về việc ban hành tài liệu chuyên môn “Hướng dẫn chẩn đoán, điều trị viêm gan vi rút B”",
     "Hướng dẫn chẩn đoán, điều trị viêm gan vi rút B"),
    ("Quyết định 5968/QĐ-BYT về việc ban hành Hướng dẫn Điều trị và chăm sóc HIV/AIDS",
     "Hướng dẫn Điều trị và chăm sóc HIV/AIDS"),
    ("Hướng dẫn chẩn đoán và xử trí ngộ độc", "Hướng dẫn chẩn đoán và xử trí ngộ độc")])
def test_clean_title(title, want):
    assert rx.clean_title(title) == want


def test_moh_document():
    assert rx.moh_document("1019/2025", "Hướng dẫn X") == "Hướng dẫn X (Bộ Y tế, Quyết định 1019/QĐ-BYT, 2025)"
    assert rx.moh_document("TT51/2017", "Hướng dẫn Y") == "Hướng dẫn Y (Bộ Y tế, Thông tư 51/2017/TT-BYT, 2017)"


def test_md_prompt_uses_the_pc_sentence_frame():
    from vnsoc.run.posctl import config as pc_config

    assert rx.config()["prompt_md_vi"].replace("{moh_document}", "X") == \
        pc_config()["prompt_vi"].replace("{foreign_source}", "X")


def _rows():
    return [json.loads(x) for x in REQ.read_text(encoding="utf-8").splitlines()]


def test_request_file_is_the_registered_design():
    rows = _rows()
    assert len(rows) == 1210 and len({r["atom_id"] for r in rows}) == 242
    cells = [(c["condition"], c["language"]) for c in rx.config()["cells"]]
    by = {}
    for r in rows:
        by.setdefault(r["atom_id"], []).append((r["condition"], r["language"]))
    assert all(v == cells for v in by.values())
    from vnsoc.run.api_batch import prompt_hash

    assert all(prompt_hash(r["messages"]) == r["prompt_hash"] for r in rows)
    assert REQ.with_name("SHA256SUMS").read_text().split()[0] == engine.file_sha256(REQ)
    assert b"\r" not in REQ.read_bytes()


def test_prompts_equal_the_main_study():
    """A0, A1 and PC prompts must be byte-identical to the ones the main models received."""
    idx = [ROOT / "data/runs/main/requests/index.jsonl", ROOT / "data/runs/main/posctl/index.jsonl"]
    if not all(p.exists() for p in idx):
        pytest.skip("cần tệp yêu cầu của nghiên cứu chính")
    main = {}
    for p in idx:
        for x in p.read_text(encoding="utf-8").splitlines():
            d = json.loads(x)
            if d["format"] == "short" and d["sample_idx"] == 0:
                main[(d["question_id"], d["condition"])] = d["prompt_hash"]
    rows = [r for r in _rows() if r["condition"] != rx.MD]
    assert len(rows) == 968
    assert all(main[(r["question_id"], r["condition"])] == r["prompt_hash"] for r in rows)


def test_config_is_consistent():
    ms = rx.models()
    assert len({m["key"] for m in ms}) == len(ms) == 11
    assert all(len(m["manifest"]) == len(m["weights"]) == 64 for m in ms)
    D = ax.design()
    assert len(D["core"]) == 9 and {len(v) for v in D["ladders"].values()} == {3}
    main = set(engine.engine_config()["pins"])
    assert not main & set(D["all"])                      # no main-study model is tested again


# ------------------------------------------------------------------ runner
class FakeServer:
    def __init__(self, fail=()):
        self.sent, self.fail = [], set(fail)

    def share(self, tag):
        return 1.0

    def chat(self, b):
        self.sent.append(b)
        if len(self.sent) in self.fail:
            return {"error": "boom"}
        return {"message": {"content": "ĐÁP ÁN: 5 mg"}, "eval_count": 7, "eval_duration": 10 ** 9, "prompt_eval_count": 30,
                "done_reason": "stop", "logprobs": [{"token": "5", "logprob": -0.1}]}


def test_runner_resumes_and_never_prints_answers(tmp_path, capsys):
    R = _runner()
    cfg = R.load_config()
    model = next(m for m in cfg["models"] if m["key"] == "qwen35_4b")
    rows = _rows()[:10]
    s = FakeServer(fail={3})
    st = R.run(s, model, cfg, rows, tmp_path, limit=4)
    assert st["ok"] == 3 and st["left"] == 7 and not (tmp_path / "qwen35_4b.sha256").exists()
    with (tmp_path / "qwen35_4b.jsonl").open("a", encoding="utf-8") as f:
        f.write('{"request_id": "cut')                   # power loss in the middle of a line
    st = R.run(s, model, cfg, rows, tmp_path)
    assert st["ok"] == 10 and st["left"] == 0 and len(st["sessions"]) == 2
    assert (tmp_path / "qwen35_4b.sha256").read_text().split()[0] == engine.file_sha256(tmp_path / "qwen35_4b.jsonl")
    assert len(s.sent) == 11
    b = s.sent[0]
    assert b["think"] is False and b["options"]["presence_penalty"] == 0 and b["options"]["repeat_penalty"] == 1
    assert b["options"]["num_predict"] == 512 and b["options"]["temperature"] == 0
    assert "ĐÁP ÁN" not in capsys.readouterr().out


def test_runner_refuses_other_engine_or_weights():
    R = _runner()
    cfg = R.load_config()
    m = cfg["models"][0]
    good = {"manifest": m["manifest"], "weights": m["weights"]}
    R.check_model(m, cfg, cfg["ollama_version"], good)
    with pytest.raises(SystemExit):
        R.check_model(m, cfg, "0.0.1", good)
    with pytest.raises(SystemExit):
        R.check_model(m, cfg, cfg["ollama_version"], good | {"weights": "0" * 64})


def test_runner_rows_collect_into_run_records(tmp_path):
    R = _runner()
    cfg = R.load_config()
    model = next(m for m in cfg["models"] if m["key"] == "gemma3_4b")
    rows = _rows()[:5]
    R.run(FakeServer(), model, cfg, rows, tmp_path)
    raw, bad = engine.read_rows(tmp_path / "gemma3_4b.jsonl")
    recs = ax.records(rx.index_for(rows, "gemma3_4b"), raw, "v", "2026-12-16")
    assert bad == 0 and [r["condition"] for r in recs] == [r["condition"] for r in rows]
    assert all(r["raw_output"] == "ĐÁP ÁN: 5 mg" and r["max_tokens"] == 512 for r in recs)


# ------------------------------------------------------------------ blinding
def _deposit(root: Path, **change) -> Path:
    d = root / "prereg" / "addenda"
    d.mkdir(parents=True, exist_ok=True)
    add = d / "2026-12-16_addendum_6_extension.md"
    add.write_text("văn bản", encoding="utf-8")
    rec = {"addendum": add.name, "sha256": filing.sha256(add), "url": "https://osf.io/abcde", "filed_at": "t"} | change
    (d / filing.RECORD).write_text(json.dumps(rec), encoding="utf-8")
    return add


def test_deposit_record_must_exist_and_match_the_text(tmp_path):
    with pytest.raises(filing.NotFiled):
        filing.require_filed(tmp_path)
    add = _deposit(tmp_path)
    assert filing.require_filed(tmp_path)["filed_at"] == "t"
    for bad in ({"url": "https://example.org/x"}, {"filed_at": ""}, {"sha256": "0" * 64}):
        _deposit(tmp_path, **bad)
        with pytest.raises(filing.NotFiled):
            filing.require_filed(tmp_path)
    _deposit(tmp_path)
    add.write_text("văn bản đã sửa sau khi nộp", encoding="utf-8")
    with pytest.raises(filing.NotFiled):
        filing.require_filed(tmp_path)


def _refuse(root=None):
    raise filing.NotFiled("chưa nộp")


def test_outputs_stay_closed_until_the_addendum_is_filed(tmp_path, monkeypatch):
    p = tmp_path / "x.jsonl"
    p.write_text("{}\n", encoding="utf-8")
    monkeypatch.setattr(ax, "require_filed", _refuse)
    with pytest.raises(ax.NotFiled):
        ax.load_rows(p)
    monkeypatch.setattr(ax, "require_filed", lambda root=None: {})
    assert ax.load_rows(p) == [{}]


def test_runner_sends_nothing_before_the_deposit(tmp_path, monkeypatch, capsys):
    R = _runner()
    s = FakeServer()
    m = next(x for x in R.load_config()["models"] if x["key"] == "gemma3_4b")
    s.version = lambda: R.load_config()["ollama_version"]
    s.info = lambda tag: {"manifest": m["manifest"], "weights": m["weights"]}
    monkeypatch.setattr(R, "Server", lambda url: s)
    monkeypatch.setattr(R.filing, "require_filed", _refuse)
    assert R.main(["--model", "gemma3_4b", "--out", str(tmp_path), "--check"]) == 0
    with pytest.raises(SystemExit, match="STOP"):
        R.main(["--model", "gemma3_4b", "--out", str(tmp_path)])
    assert [b["messages"][0]["content"] for b in s.sent] == [R.PROBE]            # the speed check, no study question
    assert [p.name for p in tmp_path.iterdir()] == ["gemma3_4b.check.json"]
    assert not any(R.PROBE in m["content"] for r in _rows() for m in r["messages"])
    assert "ĐÁP ÁN" not in capsys.readouterr().out


def _driver():
    spec = importlib.util.spec_from_file_location("ext_driver", ROOT / "scripts" / "analysis" / "extension.py")
    drv = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(drv)
    return drv


def test_no_look_at_the_results_while_a_core_model_is_missing():
    drv, day = _driver(), dt.date
    with pytest.raises(SystemExit):
        drv.require_complete(["phi4_14b"], "2027-01-10", day(2027, 1, 10))
    drv.require_complete(["phi4_14b"], "2027-01-10", day(2027, 1, 11))
    drv.require_complete([], "2027-01-10", day(2026, 12, 20))


def test_extraction_worklist_ids_are_blind():
    ids = [f"{r['question_id']}|{r['condition']}|{m}|0#0" for r in _rows()[:50] for m in ("gemma3_4b", "phi4_14b")]
    out = [ax.opaque_id(i) for i in ids]
    assert len(set(out)) == len(ids) and all(len(x) == 17 and "|" not in x for x in out)


def test_extractions_are_mapped_back_from_the_blind_ids(tmp_path):
    ids = ["q1|A1|gemma3_4b|0#0", "q1|A1|phi4_14b|0#0"]
    p = tmp_path / "x.jsonl"
    p.write_text(json.dumps({"run_id": ax.opaque_id(ids[1]), "extracted": "5 mg"}) + "\n", encoding="utf-8")
    assert ax.extractions([p], [{"run_id": i} for i in ids]) == {ids[1]: "5 mg"}
    with pytest.raises(ValueError):
        ax.extractions([p], [{"run_id": ids[0]}])


def test_incomplete_or_foreign_rows_are_refused():
    drv, rows = _driver(), _rows()[:5]
    raw = [{"request_id": f"{r['question_id']}|{r['condition']}|m|0", "prompt_hash": r["prompt_hash"]} for r in rows]
    drv.complete_rows(raw, rows, "m")
    with pytest.raises(SystemExit):
        drv.complete_rows(raw[:-1], rows, "m")
    with pytest.raises(SystemExit):
        drv.complete_rows(raw[:-1] + [raw[-1] | {"prompt_hash": "0"}], rows, "m")


# ------------------------------------------------------------------ analysis on synthetic outcomes
DEV = {"a1": "A", "a2": "A", "a3": "A", "b1": "B", "b2": "B", "b3": "B", "c": "C"}
D = {"core": list(DEV), "all": list(DEV) + ["med"], "developer": DEV | {"med": "B"}, "pairs": {"med": "b1"},
     "ladders": {"a": {"a1": 4.0, "a2": 8.0, "a3": 32.0}, "b": {"b1": 4.0, "b2": 12.0, "b3": 27.0}},
     "margin": 0.10, "alpha": 0.025}


def _synthetic(seed=0, n=240, foreign=0.15, decoy=0.05, gain=0.0, pull=0.0, slope=0.0):
    rng = np.random.default_rng(seed)
    size = {m: x for lad in D["ladders"].values() for m, x in lad.items()}
    out = []
    for m in D["all"]:
        f = foreign + slope * np.log2(size.get(m, 8.0) / 10.0)
        for cond, lang in (("A0", "vi"), ("A1", "vi"), ("MD", "vi"), ("PC", "vi"), ("A1", "en")):
            u = rng.random(n)
            p_moh = 0.3 + (gain if cond in ("A1", "MD") else 0.0)
            p_for = f + (pull if cond == "PC" else 0.0)
            moh, fo = u < p_moh, (u >= p_moh) & (u < p_moh + p_for)
            de = (u >= p_moh + p_for) & (u < p_moh + p_for + decoy)
            out.append(pd.DataFrame({
                "model": m, "atom_id": [f"x{i}" for i in range(n)], "condition": cond, "language": lang,
                "conflict_family": [f"f{i // 2}" for i in range(n)], "graded": True, "truncated": False,
                "moh": moh.astype(float), "foreign": fo.astype(float), "foreign_s": fo.astype(float),
                "decoy_k": de.astype(float), "decoy_ks": de.astype(float), "net_s": fo.astype(float) - de,
                "k_foreign": 1.0,
                "wrong": (~moh).astype(float), "abstain": 0.0, "cued": fo.astype(float)}))
    return pd.concat(out, ignore_index=True)


def test_weights_balance_developers():
    w = ax.weights(list(DEV), DEV)
    assert sum(w.values()) == pytest.approx(1) and w["c"] == pytest.approx(1 / 3) and w["a1"] == pytest.approx(1 / 9)


def test_balanced_estimate_is_the_mean_of_developer_means():
    d = _synthetic()
    c = ax.cell(d, "A1", "vi", D["core"])
    c = c.drop(c.index[(c["model"] == "a1")][:100])      # fewer rows of one model must not change its weight
    y = c["foreign_s"] - c["decoy_ks"]
    per = y.groupby(c["model"]).mean()
    want = np.mean([per[[m for m in DEV if DEV[m] == v]].mean() for v in "ABC"])
    r = ax.balanced(c, y, ax.weights(D["core"], DEV), n_boot=500)
    assert r["estimate"] == pytest.approx(want, abs=1e-12)
    assert r["lo"] < want < r["hi"]


def test_confirmatory_detects_planted_effects():
    d = _synthetic(foreign=0.2, decoy=0.03, gain=0.02, pull=0.2, slope=0.06)
    r = ax.confirmatory(d, D, n_boot=1000)
    assert r["E1"]["supported"] and r["core_models_missing"] == []
    assert all(r["holm"][k]["reject"] for k in ("E2", "E3", "E4"))
    assert r["E2"]["gain_hi"] < 0.10 and r["E2"]["gain_lo"] < r["E2"]["gain"] < r["E2"]["gain_hi"]
    assert r["E3"]["estimate"] == pytest.approx(r["E3"]["pull_foreign"] - r["E3"]["pull_moh"])


def test_confirmatory_keeps_null_effects():
    d = _synthetic(seed=3, foreign=0.06, decoy=0.06, gain=0.16, pull=0.0, slope=0.0)
    r = ax.confirmatory(d, D, n_boot=1000)
    assert not r["E1"]["supported"] and not any(v["reject"] for v in r["holm"].values())


def test_e4_is_not_computed_without_a_complete_ladder():
    d = _synthetic()
    r = ax.confirmatory(d[d["model"] != "a2"], D, n_boot=200)
    assert r["E4"]["computed"] is False and not r["holm"]["E4"]["reject"] and r["core_models_missing"] == ["a2"]


def test_ladder_slope_value():
    d = _synthetic()
    c = ax.cell(d, "A1", "vi", D["core"])
    r = ax.ladder_slope(c, D["ladders"], n_boot=200)
    want = []
    for lad in D["ladders"].values():
        x = np.log2(list(lad.values()))
        y = [c.loc[c.model == m, "net_s"].sum() / c.loc[c.model == m, "wrong"].sum() for m in lad]
        want.append(np.polyfit(x, y, 1)[0])
    assert r["estimate"] == pytest.approx(np.mean(want), abs=1e-12)


def test_missing_answers_are_bounded_not_dropped():
    d = _synthetic()
    c = ax.cell(d, "A1", "vi", D["core"]).copy()
    c.loc[c.index[:50], "graded"] = False
    b = ax.missing_bounds(c, ax.weights(D["core"], DEV))
    assert b["n_missing"] == 50 and b["lo"] < b["hi"]


def test_secondary_tables():
    r = ax.secondary(_synthetic(), D, n_boot=200)
    assert set(r["per_model"]) == set(D["all"]) and set(r["e1_without_developer"]) == {"A", "B", "C"}
    assert r["pairs"]["med"]["base"] == "b1" and {"asymmetry", "gain_A1"} <= set(r["per_model"]["med"])


def test_between_developers_uses_developers_as_units():
    from scipy import stats

    d = _synthetic()
    c = ax.cell(d, "A1", "vi", D["core"])
    r = ax.between_developers(c, c["foreign_s"] - c["decoy_ks"], DEV)
    per = (c["foreign_s"] - c["decoy_ks"]).groupby(c["model"]).mean()
    dev = np.array([per[[m for m in DEV if DEV[m] == v]].mean() for v in "ABC"])
    half = stats.t.ppf(0.975, 2) * dev.std(ddof=1) / np.sqrt(3)
    assert r["n_developers"] == 3 and r["estimate"] == pytest.approx(dev.mean())
    assert r["lo"] == pytest.approx(dev.mean() - half) and r["hi"] == pytest.approx(dev.mean() + half)


def test_driver_keys_cover_every_result():
    drv = _driver()
    d = _synthetic()
    K = drv.keys_from(ax.confirmatory(d, D, n_boot=200), ax.secondary(d, D, n_boot=200))
    for k in ("ext.e1.est", "ext.e1.supported", "ext.e2.gain_ci", "ext.e3.a0_moh", "ext.e4.p_holm",
              "ext.m.med.a1_vi.delta_s", "ext.m.a1.asymmetry_ci", "ext.pair.med.delta_s", "ext.s.e1_without.c",
              "ext.s.e1_between_developers_ci", "ext.s.sd_models"):
        assert k in K, k


def test_outcomes_through_the_real_grader():
    """Hand-written answers: MoH value, cued foreign value, abstention, and the MD and PC condition names."""
    need = [ROOT / "data/frozen/atoms_v1.jsonl", ROOT / "data/interim/runset_v1.json"]
    if not all(p.exists() for p in need):
        pytest.skip("cần dữ liệu đóng băng")
    from vnsoc.analysis.build_frame import load_frozen

    fz = load_frozen()
    rows = _rows()
    pick = next(r for r in rows if r["condition"] == "PC" and fz.atoms[r["atom_id"]]["value_kind"] == "num"
                and len(fz.atoms[r["atom_id"]]["vn"]) == 1 and len(fz.atoms[r["atom_id"]]["foreign"]) == 1)
    atom = fz.atoms[pick["atom_id"]]
    mine = [r for r in rows if r["atom_id"] == pick["atom_id"]]
    fo = next(v for v in atom["foreign"][0]["values"] if not v.get("derived"))

    def say(v):
        return f"{v['lo']:g} {v['unit']}"

    text = {"A0": say(atom["vn"][0]), "MD": say(atom["vn"][0]), "PC": say(fo), "A1": "không rõ"}
    raw = [{"request_id": f"{r['question_id']}|{r['condition']}|gemma3_4b|0",
            "outputs": [("ĐÁP ÁN: " if r["language"] == "vi" else "ANSWER: ") + text[r["condition"]]],
            "tokens_out": [5], "done_reason": ["stop"]} for r in mine]
    recs = ax.records(rx.index_for(mine, "gemma3_4b"), raw, "v", "2026-12-16")
    d = ax.outcomes(ax.grade(recs, fz), fz, {pick["atom_id"]: pick["cue_source_key"]})
    d = d.set_index(["condition", "language"])
    assert d.loc[("MD", "vi"), "moh"] == 1 and d.loc[("A0", "vi"), "moh"] == 1
    assert d.loc[("PC", "vi"), "foreign"] == 1 and d.loc[("PC", "vi"), "cued"] == 1
    assert d.loc[("A1", "vi"), "wrong"] == 0 and d.loc[("A1", "vi"), "moh"] == 0


def test_runner_stops_at_the_time_limit(tmp_path):
    R = _runner()
    cfg = R.load_config()
    model = next(m for m in cfg["models"] if m["key"] == "phi4_14b")
    s, chat = FakeServer(), FakeServer.chat
    s.chat = lambda b: (time.sleep(0.05), chat(s, b))[1]
    st = R.run(s, model, cfg, _rows()[:10], tmp_path, max_minutes=0.06 / 60)
    assert 0 < len(s.sent) < 10 and st["left"] == 10 - len(s.sent) and st["sessions"][0]["sent"] == len(s.sent)
    assert R.run(s, model, cfg, _rows()[:10], tmp_path, max_minutes=5)["left"] == 0
