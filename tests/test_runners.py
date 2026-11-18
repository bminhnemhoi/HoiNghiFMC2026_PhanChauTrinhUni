"""R2.1 (review/M2 rev-feasibility#3–#6, #9–#11; rev-editor#5): request builder, per-request seeds, resume rules,
engine pins, main-run gate, laptop runner on a fake server, Modal ledger, Claude batch entries/parsing."""
from __future__ import annotations

import json

import pytest

from vnsoc.run import api_batch, engine, ollama_local, plan

ATOM = {"atom_id": "A-1", "guideline": "2760/2023", "page": 3, "section": "Mục 2. Điều trị", "span": "x"}


def _q(qid, fmt="short", lang="vi", **kw):
    base = {"question_id": f"{qid}|{fmt}|{lang}", "atom_id": kw.pop("atom_id", "A-1"), "format": fmt,
            "language": lang, "text": "Liều tối đa là bao nhiêu (mg)?", "oracle_passage_id": "A-1#A3"}
    if fmt == "mcq":
        base.update(text="Chọn liều đúng:", options={"A": "1 mg", "B": "2 mg", "C": "3 mg", "D": "4 mg"})
    base.update(kw)
    return base


CHUNKS = {f"C{i:05d}": {"chunk_id": f"C{i:05d}", "doc": "2760/2023", "page_first": i, "page_last": i + 1,
                        "text": f"đoạn {i}"} for i in range(1, 6)}
RETR = {"A-1|short|vi": list(CHUNKS), "A-2|short|vi": list(CHUNKS)}


def test_sample_seeds_fixed_distinct_and_greedy_zero():
    s = [engine.sample_seed("A-1|short|vi", "A2", k) for k in range(6)]
    assert s[0] == 0
    assert len(set(s[1:])) == 5 and all(0 < x < engine.SEED_MOD for x in s[1:])
    assert s == [engine.sample_seed("A-1|short|vi", "A2", k) for k in range(6)]        # deterministic
    assert engine.sample_seed("A-2|short|vi", "A2", 1) != s[1]


def test_build_main_matrix_seeds_and_queue_order():
    qs = [_q("A-1"), _q("A-2", atom_id="A-2", oracle_passage_id=None), _q("A-1", fmt="mcq")]
    atoms = {"A-1": ATOM, "A-2": dict(ATOM, atom_id="A-2")}
    reqs, index, counts, prompts = plan.build_main(qs, atoms, {"A-1#A3": "đoạn oracle"}, RETR, CHUNKS,
                                                   ["m1", "m2"], last_atoms=frozenset({"A-1"}))
    # per model: A-1 short A0,A1,A2,A3 + 5 samples; A-2 short A0,A1,A2 (no oracle passage) + 5; MCQ A1
    assert counts["m1|A2|vi|short_sampled"] == 10 and counts["m1|A3|vi|short"] == 1 and counts["m1|A1|vi|mcq"] == 1
    assert len(reqs) == 2 * (4 + 5 + 3 + 5 + 1)
    samp = [r for r in reqs if r["request_id"].endswith(("|1", "|2", "|3", "|4", "|5")) and "|A2|" in r["request_id"]]
    assert all(r["sampling"]["temperature"] == 0.7 and r["sampling"]["top_p"] == 0.95 for r in samp)
    a1 = [r["sampling"]["seed"] for r in samp if r["request_id"].startswith("A-1|short|vi|A2|m1|")]
    assert len(set(a1)) == 5
    greedy = [r for r in reqs if r["request_id"].endswith("|0")]
    assert all(r["sampling"]["temperature"] == 0.0 and r["sampling"]["seed"] == 0 for r in greedy)
    assert all(r["stage"] == "main" for r in reqs)
    # A2 samples share the greedy prompt; prompts stored once
    a2 = {r["prompt_hash"] for r in reqs if r["request_id"].startswith("A-1|short|vi|A2|m1|")}
    assert len(a2) == 1 and a2 <= set(prompts)
    # queue: model order, then non-validation before validation atoms (A-1 is 'last'), greedy before samples
    m1 = [r["request_id"] for r in reqs if r["model_key"] == "m1"]
    first_a1 = min(i for i, x in enumerate(m1) if x.startswith("A-1|"))
    assert all(x.startswith("A-2|") for x in m1[:first_a1])
    a2_ids = [x for x in m1 if x.startswith("A-2|")]
    assert not any(x.endswith(("|1", "|2")) for x in a2_ids[:3])                          # greedy first
    # one model load per context window inside each block (num_ctx 4096 for A0/A1/A3/MCQ, 8192 for A2)
    by_rid = {r["request_id"]: r for r in reqs}
    for blk in ([x for x in a2_ids], [x for x in m1 if x.startswith("A-1|")]):
        ctx = [by_rid[x]["num_ctx"] for x in blk]
        assert sum(1 for i in range(1, len(ctx)) if ctx[i] != ctx[i - 1]) == 1, ctx
    s = [x for x in a2_ids if not x.endswith("|0")]                                      # samples consecutive
    assert s == [f"A-2|short|vi|A2|m1|{k}" for k in range(1, 6)]
    meta = {m["request_id"]: m for m in index}
    assert meta["A-1|short|vi|A2|m1|0"]["retrieved_ids"] == list(CHUNKS)
    assert "[P5]" in prompts[meta["A-1|short|vi|A2|m1|0"]["prompt_hash"]][0]["content"]


def test_build_main_no_signal_for_api_arm():
    reqs, _, counts, _ = plan.build_main([_q("A-1")], {"A-1": ATOM}, {"A-1#A3": "p"}, RETR, CHUNKS,
                                         ["claude_haiku_5_5"], signal_models=())
    assert not any(k.endswith("short_sampled") for k in counts)
    assert len(reqs) == 4


def test_a2_prompt_requires_retrieval():
    from vnsoc.run.prompts import messages

    with pytest.raises(ValueError):
        messages(_q("A-1"), "A2", ATOM)
    txt = messages(_q("A-1", lang="en"), "A2", ATOM, retrieved=[CHUNKS["C00001"], CHUNKS["C00002"]])[0]["content"]
    assert "[P1] (Decision 2760/QĐ-BYT (2023), pp. 1–2) đoạn 1" in txt and "SOURCE: [P?]" in txt


def test_resume_truncated_tail_and_error_retries(tmp_path):
    out = tmp_path / "raw.jsonl"
    rows = [{"request_id": "a", "outputs": ["ok"], "error": None},
            {"request_id": "b", "outputs": [None], "error": "timeout"},
            {"request_id": "c", "outputs": [None], "error": "x"}, {"request_id": "c", "outputs": [None], "error": "x"},
            {"request_id": "c", "outputs": [None], "error": "x"}]
    out.write_text("".join(json.dumps(r) + "\n" for r in rows) + '{"request_id": "d", "outp', encoding="utf-8")
    got, bad = engine.read_rows(out)
    assert len(got) == 5 and bad == 1
    assert engine.repair_tail(out) and engine.read_rows(out)[1] == 0
    reqs = [{"request_id": x} for x in "abcde"]
    todo, st = engine.pending(reqs, engine.read_rows(out)[0], max_attempts=3)
    assert [r["request_id"] for r in todo] == ["b", "d", "e"] and st["gave_up"] == ["c"]
    dd = engine.dedupe(rows + [{"request_id": "b", "outputs": ["late"], "error": None},
                               {"request_id": "a", "outputs": [None], "error": "y"}])
    by = {r["request_id"]: r for r in dd}
    assert by["b"]["outputs"] == ["late"] and by["a"]["outputs"] == ["ok"]


def test_check_pins_refuses_mismatch():
    p = engine.pin("vistral_7b")
    ver = engine.engine_config()["ollama_version"]
    ok = engine.check_pins("vistral_7b", ver, p["manifest"], p["weights"])
    assert ok["weights"].startswith("d7a2da04a18e")
    with pytest.raises(engine.EngineMismatch):
        engine.check_pins("vistral_7b", "0.40.8", p["manifest"], p["weights"])
    with pytest.raises(engine.EngineMismatch):          # the manifest of the hf.co tag is not the weights blob
        engine.check_pins("vistral_7b", ver, p["manifest"], p["base_manifest"])
    with pytest.raises(engine.EngineMismatch):
        engine.check_pins("vistral_7b", ver, "0" * 64, p["weights"])


def test_weights_from_modelfile():
    mf = "# x\nFROM D:\\ollama\\models\\blobs\\sha256-" + "ab" * 32 + "\nTEMPLATE x"
    assert engine.weights_from_modelfile(mf) == "ab" * 32
    assert engine.weights_from_modelfile("FROM qwen3:8b") is None


def test_chat_body_uses_request_seed_and_think_only_when_registered():
    req = {"messages": [{"role": "user", "content": "q"}],
           "sampling": {"temperature": 0.7, "top_p": 0.95, "max_tokens": 128, "seed": 123}}
    b = engine.chat_body(req, "sailor2:8b", 8192)
    assert b["options"] == {"temperature": 0.7, "num_predict": 128, "seed": 123, "num_ctx": 8192, "top_p": 0.95}
    assert "think" not in b
    assert engine.chat_body(req, "qwen3:8b", 8192, think=False)["think"] is False


def _fake_server(monkeypatch, version, seen):
    p = engine.pin("qwen3_8b")
    monkeypatch.setattr(ollama_local, "model_info", lambda tag: {
        "tag": tag, "digest": p["manifest"], "weights": p["weights"], "quantization": "Q4_K_M", "ollama": version,
        "template": "", "parameters": ""})
    monkeypatch.setattr(ollama_local, "other_server_models", lambda url=None: [])
    monkeypatch.setattr(ollama_local, "gpu_share", lambda tag: {"size": 10, "size_vram": 10, "vram_share": 1.0})

    def post(path, body, timeout=600):
        seen.append(body)
        return {"message": {"content": f"ĐÁP ÁN: {body['options']['seed']} mg"}, "prompt_eval_count": 10,
                "eval_count": 5, "done_reason": "stop"}

    monkeypatch.setattr(ollama_local, "_post", post)


def _reqs(tmp_path, stage):
    rs = [{"request_id": f"q|A2|qwen3_8b|{k}", "model_key": "qwen3_8b", "stage": stage,
           "messages": [{"role": "user", "content": "q"}],
           "sampling": {"temperature": 0.7 if k else 0.0, "max_tokens": 128,
                        "seed": engine.sample_seed("q", "A2", k), "top_p": 0.95 if k else 1.0}} for k in range(6)]
    f = tmp_path / "requests.jsonl"
    f.write_text("".join(json.dumps(r) + "\n" for r in rs), encoding="utf-8")
    return f


def test_laptop_runner_seeds_resume_and_refusals(tmp_path, monkeypatch):
    seen: list[dict] = []
    ver = engine.engine_config()["ollama_version"]
    _fake_server(monkeypatch, ver, seen)
    f, out = _reqs(tmp_path, "smoke"), tmp_path / "raw.jsonl"
    st = ollama_local.run(str(f), "qwen3_8b", str(out))
    assert st["requests"] == 6 and st["errors"] == 0
    seeds = [b["options"]["seed"] for b in seen]
    assert seeds[0] == 0 and len(set(seeds[1:])) == 5 and "think" in seen[0] and seen[0]["think"] is False
    rows, _ = engine.read_rows(out)
    assert len({r["options"]["seed"] for r in rows}) == 6
    assert ollama_local.run(str(f), "qwen3_8b", str(out))["requests"] == 0            # resume: nothing left
    _fake_server(monkeypatch, "0.40.8", seen)                                             # version drift
    with pytest.raises(engine.EngineMismatch):
        ollama_local.run(str(f), "qwen3_8b", str(tmp_path / "raw2.jsonl"))


def test_main_stage_requests_blocked_until_gate(tmp_path, monkeypatch):
    seen: list[dict] = []
    _fake_server(monkeypatch, engine.engine_config()["ollama_version"], seen)
    monkeypatch.setattr(engine, "gate_done", lambda gate=engine.MAIN_GATE, root=None: False)
    with pytest.raises(engine.GateNotDone):
        ollama_local.run(str(_reqs(tmp_path, "main")), "qwen3_8b", str(tmp_path / "raw.jsonl"))
    assert not seen
    monkeypatch.setattr(engine, "gate_done", lambda gate=engine.MAIN_GATE, root=None: True)
    with pytest.raises(engine.InputChanged):                       # gate done, but not the registered request file
        ollama_local.run(str(_reqs(tmp_path, "main")), "qwen3_8b", str(tmp_path / "raw.jsonl"))
    monkeypatch.setattr(engine, "require_registered_request_file", lambda path, root=None: None)
    assert ollama_local.run(str(_reqs(tmp_path, "main")), "qwen3_8b", str(tmp_path / "raw.jsonl"))["requests"] == 6


def test_collect_keeps_seed_and_engine(tmp_path):
    from vnsoc.run.collect import records

    idx = {f"q|A2|m|{k}": {"model_key": "m", "atom_id": "A-1", "question_id": "q", "format": "short",
                            "language": "vi", "condition": "A2", "sample_idx": k, "temperature": 0.7,
                            "max_tokens": 128, "prompt_hash": "h"} for k in (1, 2)}
    raw = [{"request_id": "q|A2|m|1", "outputs": [None], "error": "boom", "options": {"seed": 11}},
           {"request_id": "q|A2|m|1", "outputs": ["a"], "options": {"seed": 11}, "engine": "ollama x modal-L4"},
           {"request_id": "q|A2|m|2", "outputs": ["b"], "options": {"seed": 22}, "engine": "ollama x laptop"}]
    recs = records(idx, raw, "v", "ollama", "2026-11-18")
    assert len(recs) == 2 and {r["options"]["seed"] for r in recs} == {11, 22}
    assert {r["engine"] for r in recs} == {"ollama x modal-L4", "ollama x laptop"} and not any(r["error"] for r in recs)


def test_anthropic_entries_and_parsing():
    cfg = {"model": "claude-sonnet-5-5", "max_tokens": 128, "thinking": {"type": "between_tools"}, "effort": "low",
           "price_in": 2.0, "price_out": 10.0, "batch_discount": 0.5}
    cid = api_batch.anthropic_custom_id("A-1|short|vi|A2|claude_sonnet_5_5|0")
    assert cid.startswith("r") and len(cid) == 41 and api_batch._CID_OK.match(cid)
    e = api_batch.anthropic_request(cid, cfg, [{"role": "user", "content": "q"}])
    p = e["params"]
    assert p["thinking"] == {"type": "between_tools"} and p["output_config"] == {"effort": "low"}
    assert p["max_tokens"] == 128 and "temperature" not in p and "top_p" not in p
    ok = api_batch.parse_anthropic_result({"custom_id": cid, "result": {"type": "succeeded", "message": {
        "model": "claude-sonnet-5-5", "stop_reason": "end_turn",
        "content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": "ANSWER: 5 mg"}],
        "usage": {"input_tokens": 100, "output_tokens": 7}}}})
    assert ok["text"] == "ANSWER: 5 mg" and ok["tokens_in"] == 100 and ok["error"] is None
    ref = api_batch.parse_anthropic_result({"custom_id": cid, "result": {"type": "succeeded", "message": {
        "stop_reason": "refusal", "stop_details": {"category": "bio"}, "content": [], "usage": {}}}})
    assert ref["text"] is None and ref["error"].startswith("refusal")
    err = api_batch.parse_anthropic_result({"custom_id": cid, "result": {"type": "errored", "error": {
        "type": "error", "error": {"type": "invalid_request_error", "message": "bad"}}}})
    assert err["error"].startswith("errored") and "invalid_request_error" in err["error"]
    big = api_batch.anthropic_request(cid, cfg, [{"role": "user", "content": "x" * 20000}])
    ub = api_batch.anthropic_upper_bound_usd([big], cfg)          # 20k chars at 1.4 chars/token + 128 output, batch price
    assert ub == pytest.approx((20000 / 1.4 * 2.0 + 128 * 10.0) / 1e6 * 0.5, rel=0.01)
    assert api_batch.anthropic_cost(1_000_000, 100_000, cfg) == pytest.approx(1.5)


def test_modal_ledger_and_cap(tmp_path, monkeypatch):
    pytest.importorskip("modal")
    import importlib.util
    import pathlib

    spec = importlib.util.spec_from_file_location("modal_ollama", pathlib.Path("scripts/modal_ollama.py"))
    mo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mo)
    monkeypatch.setattr(mo, "LEDGER", tmp_path / "modal_ledger.csv")
    assert mo.ledger_total() == 0.0
    mo.ledger_add(time="t", job="R2.10", model_key="vistral_7b", chunk=0, n_requests=100, wall_s=300,
                  est_usd=0.0767, cum_usd=0.0767)
    mo.ledger_add(time="t", job="R2.10", model_key="vistral_7b", chunk="1#fail1", n_requests=0, wall_s=10,
                  est_usd=0.0026)
    assert mo.ledger_total() == pytest.approx(0.0793)
    assert mo.cap_usd() > 0
    s = mo._spec("vistral_7b")
    assert s["pin"]["create"]["model"] == "vistral-7b-chat-vnsoc" and s["pin"]["weights"].startswith("d7a2da04a18e")


def test_main_queue_uses_seeded_random_atom_order():
    import random

    ids = [f"A-{i}" for i in range(1, 9)]
    qs = [_q(a, atom_id=a, oracle_passage_id=None) for a in ids]
    atoms = {a: dict(ATOM, atom_id=a) for a in ids}
    retr = {f"{a}|short|vi": list(CHUNKS) for a in ids}
    reqs, _, _, _ = plan.build_main(qs, atoms, {}, retr, CHUNKS, ["m1"], signal_models=())
    first4096 = [r["request_id"].split("|")[0] for r in reqs if r["num_ctx"] == 4096]
    seen = list(dict.fromkeys(first4096))
    want = sorted(ids)
    random.Random(plan.QUEUE_SEED).shuffle(want)
    assert seen == want and seen != sorted(ids)


def test_collect_claude_records_carry_the_call_sent():
    # review M2 round 2 (rev-editor#6): temperature not set (provider default), 1,024 tokens, stop reason normalised
    from vnsoc.run import collect

    meta = {"r1": {"model_key": "claude_haiku_5_5", "atom_id": "A-1", "question_id": "A-1|short|vi", "format": "short",
                   "language": "vi", "condition": "A1", "sample_idx": 0, "temperature": 0.0, "max_tokens": 128,
                   "prompt_hash": "h", "retrieved_ids": []}}
    row = {"request_id": "r1", "outputs": ["... ĐÁP ÁN: 5 mg"], "tokens_in": 10, "tokens_out": [1024],
           "done_reason": ["max_tokens"], "options": {"model": "claude-haiku-5-5", "max_tokens": 1024},
           "engine": "anthropic claude-haiku-5-5-20261001 message-batch msgbatch_x", "error": None}
    rec = collect.records(meta, [row], "claude-haiku-5-5", "anthropic_batch", "2026-11-18")[0]
    assert rec["temperature"] is None and rec["max_tokens"] == 1024 and rec["finish_reason"] == "length"
    assert rec["model_version"] == "claude-haiku-5-5-20261001"


def test_registered_inputs_refuse_changed_files(tmp_path, monkeypatch):
    # review M2 round 2 (rev-editor#3, rev-methods#8): a changed or unregistered input stops the run
    import yaml

    from vnsoc.paths import paths

    root = tmp_path
    (root / "configs").mkdir()
    (root / "data" / "runs" / "main" / "requests").mkdir(parents=True)
    req = root / "data" / "runs" / "main" / "requests" / "requests.jsonl"
    req.write_text('{"request_id": "x"}\n', encoding="utf-8")
    h = engine.file_sha256(req)
    (root / "configs" / "registered_inputs.yaml").write_text(
        yaml.safe_dump({"runs": {"data/runs/main/requests/requests.jsonl": h}}), encoding="utf-8")
    monkeypatch.setattr("vnsoc.paths.paths", lambda r=None: paths(root))
    engine.require_registered_request_file(req, root=root)
    req.write_text('{"request_id": "y"}\n', encoding="utf-8")
    with pytest.raises(engine.InputChanged):
        engine.require_registered_request_file(req, root=root)
    other = root / "data" / "runs" / "main" / "requests" / "other.jsonl"
    other.write_text("", encoding="utf-8")
    with pytest.raises(engine.InputChanged):
        engine.require_registered_request_file(other, root=root)


def test_logprobs_requested_and_answer_span_mean():
    # registration §2.5 'Record per call' (mean token log-probability of the answer span); review M2 round 2
    body = engine.chat_body({"messages": [], "sampling": {"temperature": 0.0}}, "qwen3:8b", 4096, False)
    assert body["logprobs"] is True and "logprobs" not in body["options"]
    js = {"logprobs": [{"token": "Liều ", "logprob": -0.1}, {"token": "là 5 mg.\n", "logprob": -0.2},
                       {"token": "ĐÁP ÁN:", "logprob": -0.3}, {"token": " 5", "logprob": -1.0},
                       {"token": " mg", "logprob": -0.5}]}
    tl = engine.token_logprobs(js)
    text = "".join(t for t, _ in tl)
    assert engine.answer_logprob(text, tl) == pytest.approx((-1.0 - 0.5) / 2)     # only the answer-line value
    assert engine.answer_logprob("không có dòng đáp án", [["không có dòng đáp án", -0.4]]) == pytest.approx(-0.4)
    assert engine.token_logprobs({}) is None and engine.answer_logprob(text, None) is None
