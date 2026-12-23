"""Cue session: runner (experiments/cue/run_cue.py), plan gate (vnsoc.run.cuegate), Kaggle kernel template
(kaggle/cue_kernel.py) and `scripts/kaggle_t4.py render-cue`. A fake server stands in for Ollama: no network, no
model, no study question leaves the machine. Answers of the fake server are fixed strings."""
import ast
import datetime as dt
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

from vnsoc.run import cuegate, engine
from vnsoc.run import cuespec as rc

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / "experiments" / "cue" / "inputs"
ANSWER = "ĐÁP ÁN: 5 mg"
PAST, FUTURE = "2020-01-04T10:00:00+07:00", "2999-01-04T10:00:00+07:00"
OSF_PLAN = {"url": "https://osf.io/abcde", "filed_at": PAST}
NEW_FILES = ["src/vnsoc/run/cuegate.py", "experiments/cue/run_cue.py", "kaggle/cue_kernel.py"]


def _load(rel: str, name: str, text: str | None = None, folder: Path | None = None):
    path = ROOT / rel
    if text is not None:
        path = folder / Path(rel).name
        path.write_text(text, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def R(monkeypatch):
    """The runner, on a machine that reports the GPU of the fixed design."""
    mod = _load("experiments/cue/run_cue.py", "run_cue")
    monkeypatch.setattr(mod, "gpu_names", lambda: ["Tesla T4", "Tesla T4"])
    return mod


@pytest.fixture(scope="module")
def ROWS():
    return rc.load(INPUTS, ROOT)


def atom_rows(rows: list[dict], n_atoms: int = 1) -> list[dict]:
    """The nine rows (eight cells and A0b) of the first `n_atoms` atoms of the queue, in file order."""
    first = list(dict.fromkeys(r["atom_id"] for r in rows))[:n_atoms]
    return [r for r in rows if r["atom_id"] in first]


def make_root(tmp_path: Path, approved: bool = False, plan: dict | None = None, name: str = "root") -> Path:
    """A copy of what the runner reads (configs, request files) with the approval flag and plan record of the test."""
    root = tmp_path / name
    shutil.copytree(ROOT / "configs", root / "configs")
    shutil.copytree(INPUTS, root / "experiments" / "cue" / "inputs")
    y = root / "configs" / "cuespec.yaml"
    text, n = re.subn(r"(?m)^sentences_approved:\s*(true|false)\s*$", f"sentences_approved: {str(approved).lower()}",
                      y.read_text(encoding="utf-8"))
    assert n == 1
    y.write_text(text, encoding="utf-8")
    if plan is not None:
        (root / "experiments" / "cue" / "plan_filed.json").write_text(json.dumps(plan), encoding="utf-8")
    return root


class FakeServer:
    """Ollama stand-in. `behave(body, n)` may name another reply for the n-th chat call: 'error', 'cut', 'raise'."""

    def __init__(self, key: str = "qwen3_8b", behave=None, share: float = 1.0, **info):
        pin = engine.pin(key, ROOT)
        spec = json.loads((ROOT / pin["create_from"]).read_text(encoding="utf-8")) if pin.get("create_from") else {}
        self.sent, self.pulled, self.behave, self._share = [], [], behave or (lambda b, n: None), share
        self._info = {"manifest": pin["manifest"], "weights": pin["weights"], "template": spec.get("template")} | info
        self._version = engine.engine_config(ROOT)["ollama_version"]

    def version(self):
        return self._version

    def info(self, tag):
        return dict(self._info)

    def pull(self, model, root=None):
        self.pulled.append(model["key"])

    def share(self, tag):
        return self._share

    def chat(self, b):
        self.sent.append(b)
        how = self.behave(b, len(self.sent))
        if how == "error":
            return {"error": "boom"}
        if how == "raise":
            raise ConnectionError("server down")
        if how == "cut":                                    # the server died in the middle of the answer (D104)
            return {"message": {"content": "ĐÁP ÁN: dở"}, "eval_count": 3, "prompt_eval_count": 30}
        return {"message": {"content": ANSWER}, "eval_count": 7, "eval_duration": 10 ** 9, "prompt_eval_count": 30,
                "done_reason": "stop", "logprobs": [{"token": "5", "logprob": -0.1}]}

    def study(self, R) -> list[dict]:
        return [b for b in self.sent if b["messages"][0]["content"] != R.PROBE]


def text_of(b: dict) -> str:
    return b["messages"][0]["content"]


# ------------------------------------------------------------------ plan record: one reader for runner and analysis
PLAN_CASES = {
    "osf": OSF_PLAN,
    "commit": {"commit": "0" * 40, "committed_at": PAST},
    "osf_and_commit": OSF_PLAN | {"commit": "0" * 40, "committed_at": PAST},
    "other_site": {"url": "https://example.org/x", "filed_at": PAST},
    "no_time": {"url": "https://osf.io/abcde", "filed_at": ""},
    "commit_no_time": {"commit": "0" * 40},
    "note_only": {"note": "nothing useful"},
    "plan_text_ok": OSF_PLAN | {"plan": "experiments/cue/plan_v1.md", "sha256": hashlib.sha256(b"the plan").hexdigest()},
    "plan_text_changed": OSF_PLAN | {"plan": "experiments/cue/plan_v1.md", "sha256": "0" * 64},
    "plan_text_missing": OSF_PLAN | {"plan": "experiments/cue/absent.md", "sha256": "0" * 64},
    "plan_without_hash": OSF_PLAN | {"plan": "experiments/cue/absent.md"},
    "extra_keys": OSF_PLAN | {"inputs": {"requests_v1.jsonl": "0" * 64}, "requests_sha256": "0" * 64, "recorded_at": "x"},
    "date_only": {"url": "https://osf.io/abcde", "filed_at": "2020-01-04"},
    "no_zone": {"url": "https://osf.io/abcde", "filed_at": "2020-01-04T10:00:00"},
    "future": {"url": "https://osf.io/abcde", "filed_at": FUTURE},
}


def _outcome(fn):
    try:
        return "ok", fn()
    except Exception as e:  # noqa: BLE001
        return "refused", type(e).__name__


@pytest.mark.parametrize("case", sorted(PLAN_CASES))
def test_runner_and_analysis_read_the_plan_record_alike(tmp_path, case):
    from vnsoc.analysis import cuespec as acs

    p = tmp_path / "experiments" / "cue" / "plan_filed.json"
    p.parent.mkdir(parents=True)
    (p.parent / "plan_v1.md").write_text("the plan", encoding="utf-8")
    assert cuegate.plan_record(tmp_path) is None and acs.plan_record(tmp_path) is None
    p.write_text(json.dumps(PLAN_CASES[case]), encoding="utf-8")
    mine, theirs = _outcome(lambda: cuegate.plan_record(tmp_path)), _outcome(lambda: acs.plan_record(tmp_path))
    assert mine[0] == theirs[0]
    if mine[0] == "ok":
        assert mine[1] == theirs[1] and mine[1]["kind"] in ("osf", "commit") and mine[1]["record"] == "plan_filed.json"
    # what the runner lets through, the analysis reads; and an OSF record it lets through can be labelled pre-specified
    gate = _outcome(lambda: cuegate.require_plan(tmp_path))
    assert (gate[0] == "ok") == (case in ("osf", "commit", "osf_and_commit", "plan_text_ok", "plan_without_hash",
                                           "extra_keys"))
    if gate[0] == "ok":
        first = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        want = "prespecified" if gate[1]["kind"] == "osf" else "exploratory_plan"
        assert acs.wording(theirs[1], first)["status"] == want == cuegate.label_if_run(gate[1])


def test_plan_record_paths_and_broken_files(tmp_path):
    from vnsoc.analysis import cuespec as acs

    other = tmp_path / "x" / "plan.json"
    other.parent.mkdir()
    other.write_text(json.dumps(OSF_PLAN), encoding="utf-8")
    for path in ("x/plan.json", str(other)):
        assert cuegate.plan_record(tmp_path, path) == acs.plan_record(tmp_path, path)
    with pytest.raises(cuegate.PlanError, match="no plan record"):
        cuegate.require_plan(tmp_path)
    for broken in ("{not json", "[1, 2]", '"text"'):
        other.write_text(broken, encoding="utf-8")
        with pytest.raises(cuegate.PlanError):
            cuegate.plan_record(tmp_path, other)
    now = dt.datetime(2027, 1, 5, 2, 0, tzinfo=dt.timezone.utc)
    other.write_text(json.dumps({"url": "https://osf.io/abcde", "filed_at": "2027-01-05T09:00:00+07:00"}), encoding="utf-8")
    with pytest.raises(cuegate.PlanError, match="not earlier"):          # 09:00 at +07:00 is 02:00 UTC: not earlier
        cuegate.require_plan(tmp_path, other, now=now)
    assert cuegate.require_plan(tmp_path, other, now=now + dt.timedelta(seconds=1))["kind"] == "osf"


def test_input_hashes_of_the_plan_record(tmp_path):
    sums = {name: h for h, name in (ln.split() for ln in (INPUTS / "SHA256SUMS").read_text().splitlines())}
    rec = {"record": "plan_filed.json"}
    assert cuegate.check_inputs(rec, INPUTS) == {}
    assert cuegate.check_inputs(rec | {"inputs": sums}, INPUTS) == sums
    assert cuegate.check_inputs(rec | {"requests_sha256": sums["requests_v1.jsonl"]}, INPUTS) == \
        {"requests_v1.jsonl": sums["requests_v1.jsonl"]}
    for bad in ({"inputs": {"requests_v1.jsonl": "0" * 64}}, {"requests_sha256": "0" * 64},
                {"inputs": {"absent.jsonl": "0" * 64}}, {"inputs": {"../inputs/px_cues.jsonl": sums["px_cues.jsonl"]}},
                {"inputs": ["requests_v1.jsonl"]}, {"inputs": sums, "requests_sha256": "0" * 64}):
        with pytest.raises(cuegate.PlanError):
            cuegate.check_inputs(rec | bad, INPUTS)


def test_gate_module_needs_the_standard_library_only():
    tree = ast.parse((ROOT / "src" / "vnsoc" / "run" / "cuegate.py").read_text(encoding="utf-8"))
    mods = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names} | \
           {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    assert mods <= {"__future__", "datetime", "hashlib", "json", "pathlib"}


# ------------------------------------------------------------------ refusals before the first study request
def _no_server(R, monkeypatch) -> list:
    made = []

    def server(url):
        made.append(url)
        raise AssertionError("a server was contacted")
    monkeypatch.setattr(R, "Server", server)
    return made


def test_the_repository_as_it_is_sends_nothing(R, tmp_path, monkeypatch, capsys):
    if rc.config(ROOT).get("sentences_approved") is True and (ROOT / "experiments/cue/plan_filed.json").exists():
        pytest.skip("the author has approved the sentences and filed the plan")
    made = _no_server(R, monkeypatch)
    with pytest.raises(SystemExit, match="^STOP: "):
        R.main(["--model", "qwen3_8b", "--out", str(tmp_path / "out")])
    with pytest.raises(SystemExit, match="^STOP: "):
        R.main(["--gate"])
    assert not made and not (tmp_path / "out").exists()


def test_refusal_order_without_any_http_call(R, tmp_path, monkeypatch):
    made = _no_server(R, monkeypatch)
    sums = R.input_sums(ROOT)
    cases = [
        # (name, approved, plan record, change to the copied files, the STOP that must come)
        ("not approved, plan filed", False, OSF_PLAN, None, "sentences_approved is not true"),          # (a) before (b)
        ("approved, no plan", True, None, None, "no plan record"),                                      # (b)
        ("approved, useless record", True, {"note": "x"}, None, "neither an OSF deposit"),
        ("approved, deposit not before now", True, {"url": "https://osf.io/abcde", "filed_at": FUTURE}, None,
         "not earlier than the current time"),
        ("approved, time without zone", True, {"url": "https://osf.io/abcde", "filed_at": "2020-01-04"}, None,
         "time zone"),
        ("approved, plan lists another request file", True, OSF_PLAN | {"inputs": sums | {"requests_v1.jsonl": "0" * 64}},
         None, "request file: requests_v1.jsonl: SHA-256"),                                             # (c)
        ("approved, request file changed", True, OSF_PLAN, "tamper", "request file: requests_v1.jsonl: SHA-256"),
        ("approved, a request row removed and the sums rewritten", True, OSF_PLAN, "drop", "request file: 2177 rows"),
    ]
    for i, (name, approved, plan, change, want) in enumerate(cases):
        root = make_root(tmp_path, approved, plan, name=f"r{i}")
        req = root / "experiments" / "cue" / "inputs" / "requests_v1.jsonl"
        if change == "tamper":
            req.write_bytes(req.read_bytes() + b"\n")
        elif change == "drop":
            req.write_bytes(b"".join(req.read_bytes().splitlines(keepends=True)[:-1]))
            (req.parent / "SHA256SUMS").write_text(
                f"{engine.file_sha256(req)}  requests_v1.jsonl\n{sums['px_cues.jsonl']}  px_cues.jsonl\n", encoding="utf-8")
        for argv in (["--model", "qwen3_8b", "--out", str(tmp_path / "out")], ["--gate"]):
            with pytest.raises(SystemExit) as e:
                R.main(argv, root=root)
            assert str(e.value).startswith("STOP: ") and want in str(e.value), name
    assert not made and not (tmp_path / "out").exists()


def _ready(tmp_path) -> Path:
    return make_root(tmp_path, True, OSF_PLAN | {"inputs": _sums()})


def _sums() -> dict:
    return {name: h for h, name in (ln.split() for ln in (INPUTS / "SHA256SUMS").read_text().splitlines())}


@pytest.mark.parametrize("key,info,want", [
    ("qwen3_8b", {"weights": "0" * 64}, "qwen3_8b"),
    ("qwen3_8b", {"manifest": "0" * 64}, "manifest 000000000000 is neither"),
    ("sailor2_8b", {"manifest": engine.pin("vistral_7b", ROOT)["manifest_alt"][0]}, "manifest"),    # another model's alt
    ("vistral_7b", {"template": "{{ .Prompt }}"}, "template"),
    ("vistral_7b", {"weights": None}, "vistral_7b"),
])
def test_other_engine_or_model_is_refused_before_any_prompt(R, tmp_path, monkeypatch, key, info, want):
    root, s = _ready(tmp_path), FakeServer(key, **info)
    monkeypatch.setattr(R, "Server", lambda url: s)
    with pytest.raises(SystemExit) as e:
        R.main(["--model", key, "--out", str(tmp_path / "out")], root=root)
    assert str(e.value).startswith(f"STOP: {key}") and want in str(e.value)
    with pytest.raises(SystemExit, match="STOP"):
        R.main(["--model", key, "--out", str(tmp_path / "out"), "--check"], root=root)
    assert s.sent == [] and not (tmp_path / "out").exists()


def test_other_ollama_version_is_refused(R, tmp_path, monkeypatch):
    root, s = _ready(tmp_path), FakeServer()
    s._version = "0.40.21"
    monkeypatch.setattr(R, "Server", lambda url: s)
    with pytest.raises(SystemExit, match="STOP: qwen3_8b: .*0.40.21"):
        R.main(["--model", "qwen3_8b", "--out", str(tmp_path / "out")], root=root)
    assert s.sent == []


def test_registered_manifest_alt_is_accepted_for_its_own_model(R):
    m = R.model_of("vistral_7b", ROOT)
    spec = json.loads((ROOT / m["create_from"]).read_text(encoding="utf-8"))
    info = {"manifest": m["manifest_alt"][0], "weights": m["weights"], "template": spec["template"]}
    v = engine.engine_config(ROOT)["ollama_version"]
    assert R.check_model(m, v, info, ROOT)["manifest_is"] == "manifest_alt"
    assert R.check_model(m, v, info | {"manifest": m["manifest"]}, ROOT)["manifest_is"] == "registered"
    with pytest.raises(SystemExit, match="STOP: unknown model"):
        R.model_of("gemma3_4b", ROOT)                       # an extension model is not a model of this session


def test_hardware_of_the_fixed_design(R, tmp_path, monkeypatch):
    root = _ready(tmp_path)
    s = FakeServer()
    monkeypatch.setattr(R, "Server", lambda url: s)
    monkeypatch.setattr(R, "gpu_names", lambda: ["Tesla T4", "Tesla P100-PCIE-16GB"])
    with pytest.raises(SystemExit, match="STOP: GPU .* runs on Tesla T4 only"):
        R.main(["--model", "qwen3_8b", "--out", str(tmp_path / "out")], root=root)
    monkeypatch.setattr(R, "gpu_names", lambda: [])
    with pytest.raises(SystemExit, match="STOP: GPU not found"):
        R.main(["--model", "qwen3_8b", "--out", str(tmp_path / "out")], root=root)
    assert s.sent == []                                     # not even the general-knowledge prompt
    monkeypatch.setattr(R, "gpu_names", lambda: ["Tesla T4"])
    half = FakeServer(share=0.5)
    monkeypatch.setattr(R, "Server", lambda url: half)
    with pytest.raises(SystemExit, match="share of the model on the GPU is 0.5"):
        R.main(["--model", "qwen3_8b", "--out", str(tmp_path / "out")], root=root)
    assert [text_of(b) for b in half.sent] == [R.PROBE] and not (tmp_path / "out").exists()


def test_a_ready_session_runs_and_records_its_provenance(R, tmp_path, monkeypatch, capsys):
    root, s = _ready(tmp_path), FakeServer("vistral_7b", manifest=engine.pin("vistral_7b", ROOT)["manifest_alt"][0])
    monkeypatch.setattr(R, "Server", lambda url: s)
    out = tmp_path / "out"
    assert R.main(["--gate"], root=root) == 0
    assert R.main(["--model", "vistral_7b", "--out", str(out), "--pull", "--limit", "5"], root=root) == 3
    assert s.pulled == ["vistral_7b"] and text_of(s.sent[0]) == R.PROBE and len(s.study(R)) == 5
    st = json.loads((out / "vistral_7b.stats.json").read_text(encoding="utf-8"))
    assert st["ok"] == 5 and st["left"] == 2173 and st["requests"] == 2178 and not st["complete"]
    assert st["plan"]["kind"] == "osf" and st["plan"]["filed_at"] == PAST and st["inputs"] == _sums()
    assert st["plan"]["record_sha256"] == engine.file_sha256(root / "experiments" / "cue" / "plan_filed.json")
    assert st["manifest_is"] == "manifest_alt" and st["template_ok"] is True and st["probe"]["vram_share"] == 1.0
    assert st["sessions"][0]["stopped"] == "limit" and not (out / "vistral_7b.sha256").exists()
    first = cuegate.parse_time(st["first_request_at"])
    assert first is not None and cuegate.parse_time(PAST) < first           # ISO-8601 with zone, after the deposit
    row = engine.read_rows(out / "vistral_7b.jsonl")[0][0]
    assert row["engine"].endswith(engine.pin("vistral_7b", ROOT)["manifest_alt"][0][:12]) and "think" not in s.sent[1]
    assert ANSWER not in capsys.readouterr().out


# ------------------------------------------------------------------ ids, body, rows
def test_ids_come_from_the_cell_so_a0_and_a0b_differ(R, tmp_path, ROWS):
    reqs = rc.requests_for(ROWS, "sailor2_8b", ROOT)
    a0 = {r["question_id"]: r for r in reqs if r["cell"] == "A0"}
    dup = {r["question_id"]: r for r in reqs if r["cell"] == "A0b"}
    assert len(a0) == len(dup) == 242 and len({r["request_id"] for r in reqs}) == len(reqs) == 2178
    for q, r in a0.items():
        assert r["request_id"] != dup[q]["request_id"] and r["prompt_hash"] == dup[q]["prompt_hash"]
        assert r["condition"] == dup[q]["condition"] == "A0"            # an id built from the condition would collide
    sub = atom_rows(ROWS)
    s = FakeServer("sailor2_8b")
    R.run(s, R.model_of("sailor2_8b", ROOT), sub, tmp_path, ROOT)
    raw, bad = engine.read_rows(tmp_path / "sailor2_8b.jsonl")
    want = rc.requests_for(sub, "sailor2_8b", ROOT)
    assert bad == 0 and [r["request_id"] for r in raw] == [r["request_id"] for r in want]
    assert [(r["cell"], r["block"]) for r in raw] == [(r["cell"], r["block"]) for r in sub]
    assert sorted(r["cell"] for r in raw) == sorted(rc.cell_codes(ROOT)) and len({r["request_id"] for r in raw}) == 9
    assert all(r["request_id"].endswith("|sailor2_8b|0") for r in raw)


@pytest.mark.parametrize("key", ["qwen3_8b", "sailor2_8b", "vistral_7b"])
def test_body_is_the_registered_main_body(R, tmp_path, ROWS, key):
    sub, model, s = atom_rows(ROWS), R.model_of(key, ROOT), FakeServer(key)
    R.run(s, model, sub, tmp_path, ROOT)
    reqs = rc.requests_for(sub, key, ROOT)
    assert s.sent == [engine.chat_body(r, model["tag"], 4096, model.get("think")) for r in reqs]
    for b, r in zip(s.sent, sub):
        assert b["options"] == {"temperature": 0.0, "num_predict": 128, "seed": 0, "num_ctx": 4096, "top_p": 1.0}
        assert b["messages"] == r["messages"] and b["stream"] is False and b["logprobs"] is True
        assert set(b) == {"model", "messages", "stream", "options", "logprobs"} | ({"think"} if key == "qwen3_8b" else set())
    assert all(b["think"] is False for b in s.sent) if key == "qwen3_8b" else all("think" not in b for b in s.sent)
    raw = engine.read_rows(tmp_path / f"{key}.jsonl")[0]
    assert all(r["options"] == s.sent[0]["options"] for r in raw)


def test_rows_have_the_format_of_the_extension_runner_plus_cell_and_block(R, tmp_path, ROWS):
    R.run(FakeServer(), R.model_of("qwen3_8b", ROOT), atom_rows(ROWS), tmp_path, ROOT)
    raw = engine.read_rows(tmp_path / "qwen3_8b.jsonl")[0]
    assert list(raw[0]) == ["request_id", "outputs", "tokens_in", "tokens_out", "model_key", "prompt_hash", "error",
                            "token_logprobs", "done_reason", "options", "seconds", "engine", "cell", "block"]
    assert raw[0]["outputs"] == [ANSWER] and raw[0]["done_reason"] == ["stop"] and raw[0]["tokens_out"] == [7]
    assert raw[0]["token_logprobs"] == [[["5", -0.1]]] and raw[0]["engine"].startswith("ollama 0.40.16 qwen3:8b ")


def test_rows_collect_into_run_records_of_the_analysis(R, tmp_path, ROWS):
    from vnsoc.analysis import cuespec as acs

    sub = atom_rows(ROWS, 2)
    R.run(FakeServer("vistral_7b"), R.model_of("vistral_7b", ROOT), sub, tmp_path, ROOT)
    raw, bad = engine.read_rows(tmp_path / "vistral_7b.jsonl")
    index = rc.index_for(sub, "vistral_7b", ROOT)
    recs = acs.records(index, raw, "v", "2027-01-05")
    assert bad == 0 and len(recs) == 18 and all(r["raw_output"] == ANSWER and r["max_tokens"] == 128 for r in recs)
    assert [acs.cell_of(index, r["run_id"]) for r in recs] == [r["cell"] for r in sub]
    assert [r["condition"] for r in recs] == [r["condition"] for r in sub]


# ------------------------------------------------------------------ resume, tries, time
def test_resume_sends_only_the_missing_rows(R, tmp_path, ROWS, capsys):
    sub, model, s = atom_rows(ROWS, 2), R.model_of("qwen3_8b", ROOT), FakeServer()
    st = R.run(s, model, sub, tmp_path, ROOT, limit=4)
    assert st["ok"] == 4 and st["left"] == 14 and not st["complete"] and not (tmp_path / "qwen3_8b.sha256").exists()
    with (tmp_path / "qwen3_8b.jsonl").open("a", encoding="utf-8") as f:
        f.write('{"request_id": "cut')                      # power loss in the middle of a line
    first = [text_of(b) for b in s.sent]
    st = R.run(s, model, sub, tmp_path, ROOT)
    assert st["ok"] == 18 and st["left"] == 0 and st["complete"] and len(st["sessions"]) == 2
    assert [text_of(b) for b in s.sent] == [r["messages"][0]["content"] for r in sub] and len(s.sent) == 18
    assert first == [r["messages"][0]["content"] for r in sub[:4]]
    assert (tmp_path / "qwen3_8b.sha256").read_text().split() == [engine.file_sha256(tmp_path / "qwen3_8b.jsonl"),
                                                                  "qwen3_8b.jsonl"]
    assert R.run(s, model, sub, tmp_path, ROOT)["sessions"][2]["sent"] == 0 and len(s.sent) == 18
    out = capsys.readouterr()
    assert "COMPLETE" in out.out and ANSWER not in out.out + out.err and "dở" not in out.out + out.err


def test_a_cut_off_answer_is_stored_as_given_and_sent_again(R, tmp_path, ROWS):
    sub, model = atom_rows(ROWS), R.model_of("qwen3_8b", ROOT)
    s = FakeServer(behave=lambda b, n: "cut" if n == 2 else None)
    st = R.run(s, model, sub, tmp_path, ROOT)
    raw = engine.read_rows(tmp_path / "qwen3_8b.jsonl")[0]
    assert len(s.sent) == 10 == len(raw) and text_of(s.sent[9]) == text_of(s.sent[1])       # second pass, same session
    assert raw[1]["error"] is None and raw[1]["done_reason"] == [None] and raw[1]["outputs"] == ["ĐÁP ÁN: dở"]
    assert R.cut_off(raw[1]) and engine.is_ok(raw[1]) and not engine.is_ok(R.seen(raw)[1]) and not R.cut_off(raw[0])
    assert R.seen(raw)[0] is raw[0] and raw[1]["error"] is None                  # the view changes no stored row
    assert st["complete"] and st["ok"] == 9 and st["cut_off_in_use"] == 0 and st["sessions"][0]["cut_off"] == 1
    assert {r["request_id"]: r["outputs"][0] for r in engine.dedupe(raw)}[raw[1]["request_id"]] == ANSWER
    # the same rule for a file that already holds such a row (engine.pending alone would call it done)
    other = tmp_path / "other"
    other.mkdir()
    reqs = rc.requests_for(sub, "qwen3_8b", ROOT)
    (other / "qwen3_8b.jsonl").write_text(json.dumps(dict(raw[1], request_id=reqs[4]["request_id"],
                                                          prompt_hash=reqs[4]["prompt_hash"])) + "\n", encoding="utf-8")
    assert engine.pending(reqs, engine.read_rows(other / "qwen3_8b.jsonl")[0])[1]["done"] == 1
    s2 = FakeServer()
    assert R.run(s2, model, sub, other, ROOT)["complete"] and len(s2.sent) == 9
    assert text_of(s2.sent[4]) == sub[4]["messages"][0]["content"]


def test_three_tries_at_most(R, tmp_path, ROWS):
    sub, model = atom_rows(ROWS), R.model_of("qwen3_8b", ROOT)
    bad_err, bad_cut = sub[2]["messages"][0]["content"], sub[5]["messages"][0]["content"]
    s = FakeServer(behave=lambda b, n: {bad_err: "error", bad_cut: "cut"}.get(text_of(b)))
    st = R.run(s, model, sub, tmp_path, ROOT)
    sent = [text_of(b) for b in s.sent]
    assert sent.count(bad_err) == 3 and sent.count(bad_cut) == 3 and len(sent) == 9 + 4
    reqs = rc.requests_for(sub, "qwen3_8b", ROOT)
    assert st["gave_up"] == sorted([reqs[2]["request_id"], reqs[5]["request_id"]]) and st["left"] == 0
    assert st["ok"] == 7 and not st["complete"] and st["no_answer"] == 1 and st["cut_off_in_use"] == 1
    assert st["sessions"][0]["errors"] == 3 and st["sessions"][0]["cut_off"] == 3
    assert (tmp_path / "qwen3_8b.sha256").exists()          # nothing is left to send: the file is final
    raw = engine.read_rows(tmp_path / "qwen3_8b.jsonl")[0]
    assert [r["outputs"] for r in raw if r["error"]] == [[None]] * 3
    again = FakeServer()
    assert R.run(again, model, sub, tmp_path, ROOT)["left"] == 0 and again.sent == []
    # a network failure is a try like any other, and it is recorded without the answer of another request
    net = tmp_path / "net"
    s3 = FakeServer(behave=lambda b, n: "raise" if n == 1 else None)
    assert R.run(s3, model, sub, net, ROOT)["complete"] and len(s3.sent) == 10
    assert engine.read_rows(net / "qwen3_8b.jsonl")[0][0]["error"].startswith("ConnectionError")


def test_a_dead_server_cannot_use_up_every_try(R, tmp_path, ROWS):
    sub, model = atom_rows(ROWS, 3), R.model_of("qwen3_8b", ROOT)
    s = FakeServer(behave=lambda b, n: "raise")
    st = R.run(s, model, sub, tmp_path, ROOT)
    assert len(s.sent) == R.MAX_ERRORS_IN_A_ROW == 5 and st["sessions"][0]["stopped"] == "errors in a row"
    assert st["left"] == 27 and st["gave_up"] == [] and not (tmp_path / "qwen3_8b.sha256").exists()
    ok = FakeServer()
    assert R.run(ok, model, sub, tmp_path, ROOT)["complete"] and len(ok.sent) == 27


def test_time_limit_stops_cleanly(R, tmp_path, ROWS):
    import time

    sub, model, s = atom_rows(ROWS, 2), R.model_of("qwen3_8b", ROOT), FakeServer()
    chat = s.chat
    s.chat = lambda b: (time.sleep(0.05), chat(b))[1]
    st = R.run(s, model, sub, tmp_path, ROOT, max_minutes=0.12 / 60)
    assert 0 < len(s.sent) < 18 and st["left"] == 18 - len(s.sent) and st["sessions"][0]["sent"] == len(s.sent)
    assert st["sessions"][0]["stopped"] == "time limit" and st["sessions"][0]["ended_at"]
    assert R.run(s, model, sub, tmp_path, ROOT, max_minutes=5)["left"] == 0 and len(s.sent) == 18


def test_output_of_another_request_file_is_not_continued(R, tmp_path, ROWS):
    sub, model = atom_rows(ROWS), R.model_of("qwen3_8b", ROOT)
    R.run(FakeServer(), model, sub[:3], tmp_path, ROOT)
    p = tmp_path / "qwen3_8b.jsonl"
    rows = engine.read_rows(p)[0]
    for change in ({"prompt_hash": "0" * 16}, {"request_id": rows[0]["request_id"].replace("|qwen3_8b|", "|sailor2_8b|")}):
        p.write_text("".join(json.dumps(r) + "\n" for r in [dict(rows[0], **change), *rows[1:]]), encoding="utf-8")
        s = FakeServer()
        with pytest.raises(SystemExit, match="STOP: qwen3_8b.jsonl: 0 unreadable lines, 1 rows of another request"):
            R.run(s, model, sub, tmp_path, ROOT)
        assert s.sent == []
    p.write_text("not json\n" + "".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    with pytest.raises(SystemExit, match="STOP: qwen3_8b.jsonl: 1 unreadable lines"):
        R.run(FakeServer(), model, sub, tmp_path, ROOT)


# ------------------------------------------------------------------ first_request_at
def test_first_request_at_is_written_before_the_request_and_kept(R, tmp_path, ROWS, monkeypatch):
    sub, model = atom_rows(ROWS), R.model_of("qwen3_8b", ROOT)
    clock = iter(f"2027-01-05T02:{m:02d}:00+00:00" for m in range(60))
    monkeypatch.setattr(R, "now_iso", lambda: next(clock))
    sp, seen_on_disk = tmp_path / "qwen3_8b.stats.json", []

    def behave(b, n):
        seen_on_disk.append(json.loads(sp.read_text(encoding="utf-8"))["first_request_at"] if sp.exists() else None)

    st = R.run(FakeServer(behave=behave), model, sub, tmp_path, ROOT, limit=2)
    t1 = st["first_request_at"]
    assert t1 == "2027-01-05T02:01:00+00:00" and seen_on_disk == [t1, t1]        # on disk before the request left
    assert st["sessions"][0]["started_at"] == "2027-01-05T02:00:00+00:00" < t1 < st["sessions"][0]["ended_at"]
    st = R.run(FakeServer(), model, sub, tmp_path, ROOT)
    assert st["first_request_at"] == t1 and len(st["sessions"]) == 2 and st["complete"]
    assert json.loads(sp.read_text(encoding="utf-8"))["first_request_at"] == t1 and "first_request_at_note" not in st
    # a session that sends nothing records no time
    idle = tmp_path / "idle"
    assert R.run(FakeServer(), model, [], idle, ROOT)["first_request_at"] is None


def test_the_platform_line_can_never_stop_a_run(R, tmp_path, ROWS, monkeypatch):
    """Seen on the laptop on 24 December 2026: platform.platform() of Python 3.12 (a WMI query on Windows) raised
    ValueError in 1 process of 25, between the "to run" line and the first request. The stats line must not depend
    on it: Windows is named without that call, and anywhere else a failure becomes a note."""
    calls = []

    def broken(*a, **k):
        calls.append(1)
        raise ValueError("invalid literal for int() with base 10: 'ProductType=1'")

    monkeypatch.setattr(R.platform, "platform", broken)
    model, sub = R.model_of("qwen3_8b", ROOT), atom_rows(ROWS)
    st = R.run(FakeServer(), model, sub, tmp_path, ROOT)
    assert st["complete"] and st["ok"] == 9 and isinstance(st["platform"], str) and st["platform"]
    if sys.platform == "win32":
        assert calls == [] and st["platform"].startswith("Windows-")
    else:
        assert calls == [1] and "ValueError" in st["platform"]                  # asked once per run, not per request
    monkeypatch.setattr(R.sys, "getwindowsversion", broken, raising=False)      # whatever fails, the line is a note
    assert "ValueError" in R.platform_name()


def test_first_request_at_is_never_invented(R, tmp_path, ROWS):
    sub, model = atom_rows(ROWS), R.model_of("qwen3_8b", ROOT)
    R.run(FakeServer(), model, sub, tmp_path, ROOT, limit=3)
    (tmp_path / "qwen3_8b.stats.json").unlink()             # rows came back from an earlier session, the stats did not
    st = R.run(FakeServer(), model, sub, tmp_path, ROOT)
    assert st["complete"] and st["first_request_at"] is None and "unknown" in st["first_request_at_note"]


# ------------------------------------------------------------------ nothing of an answer leaves the raw file
def test_no_answer_text_in_stdout_stats_or_check_file(R, tmp_path, ROWS, monkeypatch, capsys):
    root = _ready(tmp_path)
    s = FakeServer(behave=lambda b, n: "cut" if n == 3 else "error" if n == 5 else None)
    monkeypatch.setattr(R, "Server", lambda url: s)
    out = tmp_path / "out"
    assert R.main(["--model", "qwen3_8b", "--out", str(out), "--check"], root=root) == 0
    assert R.main(["--model", "qwen3_8b", "--out", str(out), "--limit", "30"], root=root) == 3
    printed = capsys.readouterr()
    files = {p.name: p.read_text(encoding="utf-8") for p in out.iterdir()}
    assert sorted(files) == ["qwen3_8b.check.json", "qwen3_8b.jsonl", "qwen3_8b.stats.json"]
    for secret in (ANSWER, "ĐÁP ÁN", "dở", "boom"):
        assert secret not in printed.out + printed.err
        assert secret not in files["qwen3_8b.stats.json"] and secret not in files["qwen3_8b.check.json"]
    assert ANSWER in files["qwen3_8b.jsonl"]                 # the raw file is the only place
    for r in atom_rows(ROWS):                               # and no question either
        assert r["messages"][0]["content"] not in printed.out + files["qwen3_8b.stats.json"]


# ------------------------------------------------------------------ --check and --list
def test_check_sends_exactly_one_non_study_prompt(R, tmp_path, ROWS, monkeypatch, capsys):
    root = make_root(tmp_path)                              # not approved, no plan record
    s = FakeServer("vistral_7b", manifest=engine.pin("vistral_7b", ROOT)["manifest_alt"][0])
    monkeypatch.setattr(R, "Server", lambda url: s)
    monkeypatch.setattr(R, "run", lambda *a, **k: pytest.fail("the request loop was entered"))
    out = tmp_path / "out"
    assert R.main(["--model", "vistral_7b", "--out", str(out), "--pull", "--check"], root=root) == 0
    assert [text_of(b) for b in s.sent] == [R.PROBE] and s.pulled == ["vistral_7b"]
    assert not any(R.PROBE in m["content"] or m["content"] in R.PROBE for r in ROWS for m in r["messages"])
    frozen = ROOT / "data" / "frozen" / "questions_v1.jsonl"
    if frozen.exists():
        assert json.dumps(R.PROBE, ensure_ascii=False)[1:-1] not in frozen.read_text(encoding="utf-8")
    assert s.sent[0] == engine.chat_body({"messages": [{"role": "user", "content": R.PROBE}],
                                          "sampling": {"temperature": 0.0, "max_tokens": 128, "seed": 0},
                                          "num_ctx": 4096}, "vistral-7b-chat-vnsoc", 4096, None)
    assert [p.name for p in out.iterdir()] == ["vistral_7b.check.json"]
    d = json.loads((out / "vistral_7b.check.json").read_text(encoding="utf-8"))
    assert d["gates"]["approved"].startswith("STOP: ") and "sentences_approved" in d["gates"]["approved"]
    assert d["gates"]["plan"].startswith("STOP: no plan record") and "plan_inputs" not in d["gates"]
    ready = make_root(tmp_path, True, OSF_PLAN | {"inputs": _sums()}, name="ready")
    assert R.gate_status(ready) == {"approved": "ok", "plan": "ok", "plan_label_if_run_now": "prespecified",
                                    "plan_inputs": "ok"}
    wrong = make_root(tmp_path, True, OSF_PLAN | {"requests_sha256": "0" * 64}, name="wrong")
    assert R.gate_status(wrong)["plan_inputs"].startswith("STOP: request file: requests_v1.jsonl: SHA-256")
    assert d["pins"]["manifest_is"] == "manifest_alt" and d["pins"]["template_ok"] is True and d["inputs"] == _sums()
    assert d["tokens_per_s"] == 7.0 and d["gpu_ok"] and d["on_gpu"] and d["requests"] == 2178
    assert d["hours_if_every_answer_is_cut"] == round(2178 * 128 / 7.0 / 3600, 2)
    assert ANSWER not in capsys.readouterr().out and ANSWER not in json.dumps(d, ensure_ascii=False)
    with pytest.raises(SystemExit, match="STOP: .*sentences_approved"):          # the same folder, without --check
        R.main(["--model", "vistral_7b", "--out", str(out)], root=root)
    assert len(s.sent) == 1


def test_list_and_manifest_file_on_disk(R, tmp_path, capsys):
    assert R.main(["--list"]) == 0
    out = capsys.readouterr().out
    assert all(k in out for k in ("qwen3_8b", "sailor2_8b", "vistral_7b", "2178 requests per model"))
    # Ollama 0.40.16: the named manifest is under manifests-v2/ollama.com/...; the legacy file is the fallback
    legacy = engine.manifest_path(tmp_path, "qwen3:8b")
    assert R.manifest_file_info(tmp_path, "qwen3:8b", "x") == {"manifest_file": None}
    legacy.parent.mkdir(parents=True)
    legacy.write_bytes(b"legacy")
    assert R.manifest_file_info(tmp_path, "qwen3:8b", "x")["manifest_file"] == "manifests/registry.ollama.ai/library/qwen3/8b"
    v2 = tmp_path / "manifests-v2" / "ollama.com" / "library" / "qwen3" / "8b"
    v2.parent.mkdir(parents=True)
    v2.write_bytes(b"v2")
    d = R.manifest_file_info(tmp_path, "qwen3:8b", hashlib.sha256(b"v2").hexdigest())
    assert d["manifest_file"] == "manifests-v2/ollama.com/library/qwen3/8b" and d["manifest_file_matches_api"] is True
    assert R.names("vistral-7b-chat-vnsoc") == ("vistral-7b-chat-vnsoc", "vistral-7b-chat-vnsoc:latest")


# ------------------------------------------------------------------ kernel template
KERNEL = ROOT / "kaggle" / "cue_kernel.py"
PLACEHOLDERS = ("__SUMS_SHA256__", "__BUNDLE_SHA256__", "__GIT_COMMIT__", "__MAX_MIN__", "__MODE__")


def kernel(tmp_path: Path, mode: str):
    src = KERNEL.read_text(encoding="utf-8")
    for k, v in zip(PLACEHOLDERS, ("s" * 64, "b" * 64, "c" * 40, "40.0", mode)):
        src = src.replace(f'"{k}"', f'"{v}"')
    return _load("kaggle/cue_kernel.py", f"cue_kernel_{mode}", src, tmp_path)


def test_kernel_template_placeholders_and_rules():
    src = KERNEL.read_text(encoding="utf-8")
    compile(src, "cue_kernel.py", "exec")
    for k in PLACEHOLDERS:
        assert src.count(f'"{k}"') == 1
    # one server per GPU, one request at a time, one loaded model; blobs outside the saved folder
    for must in ('OLLAMA_NUM_PARALLEL="1"', 'OLLAMA_MAX_LOADED_MODELS="1"', "CUDA_VISIBLE_DEVICES=str(self.idx)",
                 'self.models_dir = f"/tmp/ollama{idx}"', 'OUT = Path("/kaggle/working/out")'):
        assert must in src
    tree = ast.parse(src)
    consts = {n.targets[0].id: ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
              and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ("MODELS_0", "MODELS_1", "RUNNER")}
    assert consts == {"MODELS_0": ["qwen3_8b", "sailor2_8b"], "MODELS_1": ["vistral_7b"],
                      "RUNNER": "experiments/cue/run_cue.py"}
    assert consts["MODELS_0"] + consts["MODELS_1"] == list(rc.config(ROOT)["models"])
    # the kernel never opens a raw output row: it reads the runner's stats and check files, nothing with answer text
    for never in ('"outputs"', "raw_output", "print(text", "json.loads(ln", ".jsonl\").read", "token_logprobs"):
        assert never not in src
    # the study form of the runner command is built in one place only
    assert src.count('"--max-minutes"') == 1 and src.count("run_model(") == 2 and src.count("runner_cmd(") == 3


def test_kernel_keeps_the_guard_functions_of_the_smoke_kernel():
    def defs(path):
        return {n.name: ast.dump(n) for n in ast.parse(path.read_text(encoding="utf-8")).body
                if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    smoke, cue = defs(ROOT / "kaggle" / "smoke_t4.py"), defs(KERNEL)
    for name in ("minutes", "left", "budget", "tick", "note", "step", "sh", "sha256_file", "env_info", "find_bundle",
                 "ensure_zstd", "install_ollama", "Server", "crash_summary"):
        assert cue[name] == smoke[name], name


class _Srv:
    url, models_dir = "http://127.0.0.1:11434", "/tmp/ollama0"

    def post(self, *a, **k):
        return {}


def test_kernel_in_check_mode_cannot_start_a_study_run(tmp_path, monkeypatch):
    K = kernel(tmp_path, "check")
    cmd = K.runner_cmd("check", "qwen3_8b", _Srv(), tmp_path)
    assert cmd[-2:] == ["--pull", "--check"] and "--max-minutes" not in cmd and "--limit" not in cmd
    assert cmd[1].replace("\\", "/").endswith("/experiments/cue/run_cue.py") and cmd[2:4] == ["--model", "qwen3_8b"]
    for what in ("run", "study", ""):
        with pytest.raises(RuntimeError, match="no study run"):
            K.runner_cmd(what, "qwen3_8b", _Srv(), tmp_path, 10.0)
    with pytest.raises(RuntimeError, match="no study run"):
        K.run_model(_Srv(), "qwen3_8b")
    done = []
    monkeypatch.setattr(K, "step", lambda name, fn, store=None: done.append(name) or {"ok": True})
    monkeypatch.setattr(K, "save", lambda: None)
    K.lane(_Srv(), ["qwen3_8b", "sailor2_8b"], {"qwen3_8b": "qwen3:8b", "sailor2_8b": "sailor2:8b"})
    assert done == ["check", "check"] and all("run" not in v for v in K.REPORT["models"].values())


def test_kernel_in_run_mode_checks_first_and_leaves_the_gates_to_the_runner(tmp_path, monkeypatch):
    K = kernel(tmp_path, "run")
    cmd = K.runner_cmd("run", "vistral_7b", _Srv(), tmp_path, 12.34)
    assert cmd[-2:] == ["--max-minutes", "12.3"] and "--check" not in cmd and "--pull" not in cmd
    assert K.runner_cmd("check", "vistral_7b", _Srv(), tmp_path)[-1] == "--check"
    with pytest.raises(RuntimeError):
        K.runner_cmd("run", "vistral_7b", _Srv(), tmp_path)           # no time budget, no run
    done = []
    monkeypatch.setattr(K, "save", lambda: None)
    monkeypatch.setattr(K, "step", lambda name, fn, store=None: done.append(name) or (None if len(done) == 1 else {"x": 1}))
    K.lane(_Srv(), ["qwen3_8b", "sailor2_8b"], {"qwen3_8b": "qwen3:8b", "sailor2_8b": "sailor2:8b"})
    assert done == ["check", "check", "run"]                 # a failed check skips the run of that model only
    assert K.REPORT["models"]["qwen3_8b"]["run"] == {"ok": False, "skipped": "the check failed"}


def test_kernel_runner_call_keeps_progress_and_stop_lines_only(tmp_path, monkeypatch, capsys):
    K = kernel(tmp_path, "run")
    monkeypatch.setattr(K, "TMP", tmp_path / "private")
    fake = tmp_path / "fake_runner.py"
    fake.write_text("import sys\n"
                    "print('[qwen3_8b] 25/100 · 0.60 s/request')\n"
                    "print('ĐÁP ÁN: 5 mg')\n"
                    "print('[qwen3_8b] 50/100 · 0.61 s/request')\n"
                    "sys.exit(int(sys.argv[1]))\n", encoding="utf-8")
    r = K.call([sys.executable, str(fake), "3"], "t1", 60)
    assert r == {"exit": 3, "last_progress": "[qwen3_8b] 50/100 · 0.61 s/request"}
    assert "ĐÁP ÁN" not in capsys.readouterr().out
    fake.write_text("raise SystemExit('STOP: configs/cuespec.yaml sentences_approved is not true')\n", encoding="utf-8")
    r = K.call([sys.executable, str(fake)], "t2", 60)
    assert r["exit"] == 1 and r["stop"].startswith("STOP: configs/cuespec.yaml") and "crash" not in r
    fake.write_text("raise ValueError('ĐÁP ÁN: 5 mg')\n", encoding="utf-8")
    r = K.call([sys.executable, str(fake)], "t3", 60)
    assert r["exit"] == 1 and "ValueError" in r["crash"] and "5 mg" not in json.dumps(r, ensure_ascii=False)


def test_kernel_restores_the_fullest_earlier_output(tmp_path):
    K = kernel(tmp_path, "run")
    inp, out = tmp_path / "input", tmp_path / "out"
    a, b = inp / "vnsoc-cue-t4" / "out", inp / "datasets" / "someone" / "state"
    a.mkdir(parents=True)
    b.mkdir(parents=True)
    (a / "qwen3_8b.jsonl").write_text('{"request_id": "a"}\n' * 3, encoding="utf-8")
    (a / "qwen3_8b.stats.json").write_text('{"first_request_at": "old"}', encoding="utf-8")
    (b / "qwen3_8b.jsonl").write_text('{"request_id": "a"}\n' * 5, encoding="utf-8")
    (b / "qwen3_8b.stats.json").write_text('{"first_request_at": "t"}', encoding="utf-8")
    (b / "qwen3_8b.sha256").write_text("x  qwen3_8b.jsonl\n", encoding="utf-8")
    (b / "vistral_7b.jsonl").write_text('{"request_id": "v"}\n', encoding="utf-8")
    (inp / "requests_v1.jsonl").write_text("{}\n" * 9, encoding="utf-8")              # the bundle's request file
    out.mkdir()
    (out / "sailor2_8b.jsonl").write_text("{}\n", encoding="utf-8")
    info = K.restore(["qwen3_8b", "sailor2_8b", "vistral_7b"], str(inp), out)
    assert sorted(p.name for p in out.iterdir()) == ["qwen3_8b.jsonl", "qwen3_8b.stats.json", "sailor2_8b.jsonl",
                                                     "vistral_7b.jsonl"]
    assert info["qwen3_8b"]["rows"] == 5 and info["qwen3_8b"]["candidates"] == 2 and info["qwen3_8b"]["stats_file"]
    assert info["qwen3_8b"]["from"] == "datasets/someone/state/qwen3_8b.jsonl"
    assert json.loads((out / "qwen3_8b.stats.json").read_text())["first_request_at"] == "t"
    assert info["vistral_7b"]["stats_file"] is False and info["sailor2_8b"] == {"kept": "already in the output folder"}
    assert K.restore(["qwen3_8b"], str(tmp_path / "nothing"), tmp_path / "out2") == {}


def test_kernel_counts_come_from_the_stats_file(R, tmp_path, ROWS):
    K = kernel(tmp_path, "run")
    out = tmp_path / "out"
    R.run(FakeServer(), R.model_of("qwen3_8b", ROOT), atom_rows(ROWS), out, ROOT)
    c = K.counts_of("qwen3_8b", out)
    assert c["requests"] == 9 == c["ok"] and c["left"] == 0 and c["complete"] and c["gave_up"] == 0 and c["sessions"] == 1
    assert c["sha256"] == engine.file_sha256(out / "qwen3_8b.jsonl") and c["first_request_at"]
    assert K.counts_of("vistral_7b", out) is None and ANSWER not in json.dumps(c, ensure_ascii=False)


class AnyModelServer:
    """One fake Ollama that serves every registered tag (the two lanes of the kernel share it)."""

    def __init__(self):
        self.sent, self.pulled, self.by_tag = [], [], {}
        for k in rc.config(ROOT)["models"]:
            pin = engine.pin(k, ROOT)
            spec = json.loads((ROOT / pin["create_from"]).read_text(encoding="utf-8")) if pin.get("create_from") else {}
            self.by_tag[pin["tag"]] = {"manifest": (pin.get("manifest_alt") or [pin["manifest"]])[0],
                                       "weights": pin["weights"], "template": spec.get("template")}

    def version(self):
        return engine.engine_config(ROOT)["ollama_version"]

    def info(self, tag):
        return dict(self.by_tag[tag])

    def pull(self, model, root=None):
        self.pulled.append(model["key"])

    def share(self, tag):
        return 1.0

    def chat(self, b):
        self.sent.append((b["model"], text_of(b)))
        return {"message": {"content": ANSWER}, "eval_count": 7, "eval_duration": 10 ** 9, "prompt_eval_count": 30,
                "done_reason": "stop"}


def simulate(K, R, root: Path, tmp_path: Path, monkeypatch, name: str = "working"):
    """Run the whole kernel with everything outside Python replaced: no Kaggle folder, no Ollama, no subprocess. The
    runner is the real one, called in this process with the arguments the kernel built."""
    srv, calls = AnyModelServer(), []

    class S:
        def __init__(self, idx):
            self.idx, self.url, self.models_dir = idx, f"http://127.0.0.1:{11434 + idx}", str(tmp_path / f"ollama{idx}")

        def start(self):
            return {"version": srv.version()}

        def stop(self):
            pass

        def post(self, path, body, timeout=900):
            return {}

    def call(cmd, tag, timeout):
        calls.append((cmd[cmd.index("--url") + 1][-5:], tag))
        try:
            return {"exit": R.main(cmd[2:], root=root), "last_progress": ""}
        except SystemExit as e:
            return {"exit": 1, "last_progress": "", "stop": str(e)}

    monkeypatch.setattr(R, "Server", lambda url: srv)
    for attr, value in (("OUT", tmp_path / name / "out"), ("TMP", tmp_path / name / "private"), ("BUNDLE", root),
                        ("env_info", lambda: {"n_gpu": 2, "all_t4": True}), ("Server", S), ("call", call),
                        ("find_bundle", lambda: {"form": "archive", "sums_ok": True}),
                        ("install_ollama", lambda version: {"binary": "/usr/local/bin/ollama"}),
                        ("sh", lambda cmd, timeout=600: "")):
        monkeypatch.setattr(K, attr, value)
    K.entry()
    return json.loads((K.OUT / "session.json").read_text(encoding="utf-8")), srv, calls


MODELS = ["qwen3_8b", "sailor2_8b", "vistral_7b"]


def test_kernel_check_session_end_to_end_sends_three_general_prompts_only(R, tmp_path, monkeypatch):
    K = kernel(tmp_path, "check")
    rep, srv, calls = simulate(K, R, make_root(tmp_path), tmp_path, monkeypatch)        # not approved, no plan
    assert rep["mode"] == "check" and rep["errors"] == [] and "fatal" not in rep and rep["started_at"] <= rep["ended_at"]
    assert all(rep["steps"][s]["ok"] for s in ("env", "bundle", "ollama_install", "server0", "server1"))
    assert "resume" not in rep["steps"] and "counts" not in rep and "first_request_at" not in rep
    assert sorted(calls) == [("11434", "qwen3_8b_check"), ("11434", "sailor2_8b_check"), ("11435", "vistral_7b_check")]
    assert sorted(srv.sent) == sorted((engine.pin(k, ROOT)["tag"], R.PROBE) for k in MODELS)
    for k in MODELS:
        v = rep["models"][k]["check"]["value"]
        assert set(rep["models"][k]) == {"check"} and v["gpu_ok"] and v["on_gpu"] and v["tokens_per_s"] == 7.0
        assert v["gates"]["approved"].startswith("STOP: ") and v["gates"]["plan"].startswith("STOP: no plan record")
        assert v["pins"]["manifest_is"] == ("manifest_alt" if k == "vistral_7b" else "registered")
    assert [p.name for p in K.OUT.iterdir()] == ["session.json"]
    assert ANSWER not in (K.OUT / "session.json").read_text(encoding="utf-8")


def test_kernel_run_session_refused_by_the_runner_writes_no_output(R, tmp_path, monkeypatch):
    K = kernel(tmp_path, "run")
    rep, srv, calls = simulate(K, R, make_root(tmp_path, True), tmp_path, monkeypatch)   # approved, no plan record
    assert rep["mode"] == "run" and rep["complete"] is False and rep["first_request_at"] is None
    assert rep["counts"] == dict.fromkeys(MODELS) and sorted(set(rep["errors"])) == ["run"]
    for k in MODELS:
        assert rep["models"][k]["check"]["ok"] and not rep["models"][k]["run"]["ok"]
        assert rep["models"][k]["run"]["error"].startswith("RuntimeError: STOP: no plan record")
    assert {t for _, t in srv.sent} == {R.PROBE} and len(srv.sent) == 3
    assert [p.name for p in K.OUT.iterdir()] == ["session.json"]


def test_kernel_run_session_end_to_end_and_resume(R, tmp_path, monkeypatch, ROWS):
    root = make_root(tmp_path, True, OSF_PLAN | {"inputs": _sums()})
    K = kernel(tmp_path, "run")
    rep, srv, calls = simulate(K, R, root, tmp_path, monkeypatch)
    assert rep["mode"] == "run" and rep["complete"] is True and rep["errors"] == [] and "fatal" not in rep
    assert all(rep["steps"][s]["ok"] for s in ("env", "bundle", "ollama_install", "resume", "server0", "server1"))
    assert rep["steps"]["resume"].get("value") in (None, {})
    # server 0 (GPU 0): qwen3_8b then sailor2_8b; server 1 (GPU 1): vistral_7b; the check comes before each run
    assert [t for port, t in calls if port == "11434"] == ["qwen3_8b_check", "qwen3_8b_run", "sailor2_8b_check",
                                                           "sailor2_8b_run"]
    assert [t for port, t in calls if port == "11435"] == ["vistral_7b_check", "vistral_7b_run"]
    firsts = []
    for k in MODELS:
        c, tag = rep["counts"][k], engine.pin(k, ROOT)["tag"]
        assert rep["models"][k]["check"]["ok"] and rep["models"][k]["run"]["value"]["exit"] == 0
        assert c["requests"] == c["ok"] == 2178 and c["left"] == c["gave_up"] == c["cut_off_in_use"] == 0 and c["complete"]
        assert c["sha256"] == engine.file_sha256(K.OUT / f"{k}.jsonl") and c["sessions"] == 1
        mine = [t for m, t in srv.sent if m == tag]
        assert mine.count(R.PROBE) == 2 and [t for t in mine if t != R.PROBE] == [text_of(r) for r in ROWS]
        firsts.append(c["first_request_at"])
    assert rep["first_request_at"] == min(firsts) and cuegate.parse_time(rep["first_request_at"])
    assert sorted(p.name for p in K.OUT.iterdir()) == sorted(
        [f"{k}.{ext}" for k in MODELS for ext in ("jsonl", "sha256", "stats.json")] + ["session.json"])
    text = (K.OUT / "session.json").read_text(encoding="utf-8")
    assert ANSWER not in text and text_of(ROWS[0]) not in text and "ĐÁP ÁN" not in text

    # a later session: the earlier output is attached as a source; one model had stopped after 100 rows
    inp = tmp_path / "input" / "vnsoc-cue-t4" / "out"
    inp.mkdir(parents=True)
    for p in K.OUT.iterdir():
        if p.name.endswith((".jsonl", ".stats.json")):
            shutil.copyfile(p, inp / p.name)
    q = inp / "qwen3_8b.jsonl"
    q.write_bytes(b"".join(q.read_bytes().splitlines(keepends=True)[:100]))
    K2 = kernel(tmp_path, "run")
    monkeypatch.setattr(K2, "INPUT", str(tmp_path / "input"))
    rep2, srv2, _ = simulate(K2, R, root, tmp_path, monkeypatch, name="working2")
    got = rep2["steps"]["resume"]["value"]
    assert got["qwen3_8b"]["rows"] == 100 and got["qwen3_8b"]["stats_file"] and got["sailor2_8b"]["rows"] == 2178
    assert got["qwen3_8b"]["from"] == "vnsoc-cue-t4/out/qwen3_8b.jsonl" and rep2["complete"] is True
    study = [(m, t) for m, t in srv2.sent if t != R.PROBE]
    assert {m for m, _ in study} == {"qwen3:8b"} and [t for _, t in study] == [text_of(r) for r in ROWS[100:]]
    assert rep2["counts"]["qwen3_8b"]["sessions"] == 2 and rep2["first_request_at"] == rep["first_request_at"]
    assert rep2["counts"]["qwen3_8b"]["first_request_at"] == rep["counts"]["qwen3_8b"]["first_request_at"]
    assert engine.file_sha256(K2.OUT / "sailor2_8b.jsonl") == rep["counts"]["sailor2_8b"]["sha256"]


# ------------------------------------------------------------------ bundle and render-cue
kt = _load("scripts/kaggle_t4.py", "kaggle_t4_cue")


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.org", "-c",
                    "core.autocrlf=false", *args], check=True, capture_output=True)


def bundle_repo(tmp_path: Path) -> Path:
    """A git repository that holds what the real bundle will hold: the TRACKED files of the bundle paths plus the new
    files of this task (so a file that exists only in the working tree cannot make the bundle look complete)."""
    repo = tmp_path / "repo"
    listed = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "--", *kt.BUNDLE_PATHS, "kaggle/cue_kernel.py"],
                            check=True, capture_output=True).stdout.decode("utf-8").split("\0")
    for rel in sorted({x for x in listed if x} | set(NEW_FILES) | {".gitattributes"}):
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, repo / rel)
    _git(repo, "init", "-q")
    _git(repo, "config", "core.autocrlf", "false")          # as in this repository: every file byte for byte
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "bundle paths")
    return repo


def _commit(repo: Path, msg: str) -> str:
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", msg)
    return kt.git("rev-parse", "HEAD", root=repo).decode().strip()


def _approve(repo: Path, value: bool = True) -> None:
    y = repo / "configs" / "cuespec.yaml"
    text, n = re.subn(r"(?m)^sentences_approved:\s*(true|false)\s*$", f"sentences_approved: {str(value).lower()}",
                      y.read_text(encoding="utf-8"))
    assert n == 1
    y.write_text(text, encoding="utf-8", newline="\n")


def _plan(repo: Path, **rec) -> None:
    (repo / kt.CUE_RECORD).write_text(json.dumps(rec), encoding="utf-8", newline="\n")


def test_bundle_paths_hold_the_cue_session():
    assert kt.BUNDLE_PATHS == ["src/vnsoc", "configs", "data/kaggle_requests/smoke.jsonl",
                               "data/kaggle_requests/cal_v1.jsonl", "data/kaggle_requests/long_v1.jsonl",
                               "kaggle/smoke_partb.py", "experiments/cue/inputs", "experiments/cue/run_cue.py"]
    kt.check_paths(kt.BUNDLE_PATHS + [kt.CUE_RECORD])
    assert kt.CUE_RECORD == "/".join(cuegate.PLAN_RECORD) and kt.MAX_JOB_MIN == 600


def test_render_cue_check_then_run_refusals(tmp_path, monkeypatch):
    monkeypatch.setattr(kt.tempfile, "tempdir", str(tmp_path))
    repo = bundle_repo(tmp_path)
    sha = kt.git("rev-parse", "HEAD", root=repo).decode().strip()
    info = kt.bundle(tmp_path / "b0", "HEAD", "someone", root=repo)
    names = set(kt.bundle_files(tmp_path / "b0"))
    assert {"experiments/cue/run_cue.py", "experiments/cue/inputs/requests_v1.jsonl", "experiments/cue/inputs/SHA256SUMS",
            "experiments/cue/inputs/px_cues.jsonl", "src/vnsoc/run/cuegate.py", "configs/cuespec.yaml"} <= names
    assert kt.CUE_RECORD not in names and info["files"] == len(names) - 1
    assert not any(n.startswith(kt.FORBIDDEN) for n in names)

    # mode check: the default, allowed without approval and without a plan
    d = kt.render_cue(tmp_path / "b0", "someone", sha, root=repo)
    run = (d / "run.py").read_text(encoding="utf-8")
    meta = json.loads((d / "kernel-metadata.json").read_text())
    assert d.name == "vnsoc-cue-t4" and 'MODE = "check"' in run and 'MAX_MIN = float("40.0")' in run and sha in run
    assert not any(f'"{k}"' in run for k in PLACEHOLDERS) and info["sums_sha256"] in run and info["bundle_sha256"] in run
    assert meta["is_private"] is True and meta["enable_gpu"] is True and meta["machine_shape"] == "NvidiaTeslaT4"
    assert meta["id"] == "someone/vnsoc-cue-t4" and meta["dataset_sources"] == ["someone/vnsoc-bundle"]
    assert meta["kernel_sources"] == [] and json.loads((d / "bundle.json").read_text())["mode"] == "check"

    # mode run, sentences not approved
    with pytest.raises(kt.BundleError, match="sentences_approved is not true"):
        kt.render_cue(tmp_path / "b0", "someone", sha, "run", root=repo)
    assert 'MODE = "check"' in (d / "run.py").read_text(encoding="utf-8")        # nothing was rewritten
    # approval in the working tree only does not count: the bundle is built from the commit
    _approve(repo)
    with pytest.raises(kt.BundleError, match="sentences_approved is not true"):
        kt.render_cue(tmp_path / "b0", "someone", sha, "run", root=repo)
    # approved and committed, no plan record
    sha1 = _commit(repo, "approve")
    kt.bundle(tmp_path / "b1", "HEAD", "someone", root=repo)
    with pytest.raises(kt.BundleError, match="plan_filed.json is not in commit"):
        kt.render_cue(tmp_path / "b1", "someone", sha1, "run", root=repo)
    # a plan record in the working tree only does not count either
    _plan(repo, **OSF_PLAN)
    with pytest.raises(kt.BundleError, match="plan_filed.json is not in commit"):
        kt.render_cue(tmp_path / "b1", "someone", sha1, "run", root=repo)
    # a committed record that the runner's gate refuses (deposit not before now)
    _plan(repo, url="https://osf.io/abcde", filed_at=FUTURE)
    sha2 = _commit(repo, "plan, wrong time")
    kt.bundle(tmp_path / "b2", "HEAD", "someone", root=repo)
    with pytest.raises(kt.BundleError, match="refused by the bundle's runner: STOP: .*not earlier"):
        kt.render_cue(tmp_path / "b2", "someone", sha2, "run", root=repo)
    # approved, plan committed with its text and the input hashes: the run kernel is rendered
    (repo / "experiments" / "cue" / "plan_v1.md").write_text("the plan\n", encoding="utf-8", newline="\n")
    _plan(repo, **OSF_PLAN, plan="experiments/cue/plan_v1.md", sha256=hashlib.sha256(b"the plan\n").hexdigest(),
          inputs=_sums())
    sha3 = _commit(repo, "plan")
    kt.bundle(tmp_path / "b3", "HEAD", "someone", root=repo)
    assert {kt.CUE_RECORD, "experiments/cue/plan_v1.md"} <= set(kt.bundle_files(tmp_path / "b3"))
    d = kt.render_cue(tmp_path / "b3", "someone", sha3, "run", root=repo, resume_kernels=["someone/vnsoc-cue-t4"],
                      resume_datasets=["someone/vnsoc-cue-state"], slug="vnsoc-cue-t4-s2")
    run, meta = (d / "run.py").read_text(encoding="utf-8"), json.loads((d / "kernel-metadata.json").read_text())
    assert d.name == "vnsoc-cue-t4-s2" and 'MODE = "run"' in run and 'MAX_MIN = float("330.0")' in run
    assert meta["is_private"] is True and meta["kernel_sources"] == ["someone/vnsoc-cue-t4"]
    assert meta["dataset_sources"] == ["someone/vnsoc-bundle", "someone/vnsoc-cue-state"]
    # the provenance refusals of render-smoke hold here too
    with pytest.raises(kt.BundleError, match="the bundle was built from"):
        kt.render_cue(tmp_path / "b2", "someone", sha3, "check", root=repo)
    with pytest.raises(kt.BundleError, match="between 10 and 600"):
        kt.render_cue(tmp_path / "b3", "someone", sha3, "run", 700, root=repo)
    with pytest.raises(kt.BundleError, match="mode must be"):
        kt.render_cue(tmp_path / "b3", "someone", sha3, "study", root=repo)
    with pytest.raises(kt.BundleError, match="kernel name"):
        kt.render_cue(tmp_path / "b3", "someone", sha3, "check", root=repo, slug="vnsoc-smoke-t4")
    k = repo / "kaggle" / "cue_kernel.py"
    k.write_text(k.read_text(encoding="utf-8") + "X = 1\n", encoding="utf-8", newline="\n")
    with pytest.raises(kt.BundleError, match="differs from commit"):
        kt.render_cue(tmp_path / "b3", "someone", sha3, "check", root=repo)


def test_bundle_refuses_a_plan_text_that_may_not_leave_the_laptop(tmp_path):
    repo = bundle_repo(tmp_path)
    (repo / "review").mkdir()
    (repo / "review" / "spec.md").write_text("the plan\n", encoding="utf-8")
    _plan(repo, **OSF_PLAN, plan="review/spec.md", sha256=hashlib.sha256(b"the plan\n").hexdigest())
    _commit(repo, "plan under review/")
    with pytest.raises(kt.BundleError, match="may not leave the laptop"):
        kt.bundle(tmp_path / "b", "HEAD", "someone", root=repo)
    _plan(repo, **OSF_PLAN, plan="experiments/cue/absent.md", sha256="0" * 64)
    _commit(repo, "plan text not committed")
    with pytest.raises(kt.BundleError, match="not in commit"):
        kt.bundle(tmp_path / "b", "HEAD", "someone", root=repo)


def test_render_cue_refuses_a_bundle_without_the_runner(tmp_path):
    repo = tmp_path / "repo"
    (repo / "src" / "vnsoc").mkdir(parents=True)
    (repo / "src" / "vnsoc" / "a.py").write_text("x = 1\n", encoding="utf-8")
    _git(repo, "init", "-q")
    sha = _commit(repo, "x")
    kt.bundle(tmp_path / "b", "HEAD", "someone", ["src/vnsoc"], root=repo)
    with pytest.raises(kt.BundleError, match="does not hold"):
        kt.render_cue(tmp_path / "b", "someone", sha, root=repo)


DRIVER = r'''
import importlib.util, json, sys
from pathlib import Path
opened, wmi = [], []
def hook(ev, a):
    if ev == "open" and a and isinstance(a[0], (str, bytes)):
        opened.append(str(a[0]))
    elif ev.startswith("_wmi"):
        wmi.append(ev)
sys.addaudithook(hook)
bundle, out = Path(sys.argv[1]), Path(sys.argv[2])
spec = importlib.util.spec_from_file_location("run_cue", bundle / "experiments" / "cue" / "run_cue.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
rows = R.check_inputs(R.ROOT)                          # cuespec.check_config, load, validate_row, counts
res = {"root": str(R.ROOT), "rows": len(rows), "models": {}}
class Fake:
    sent = 0
    def share(self, tag): return 1.0
    def chat(self, b):
        Fake.sent += 1
        return {"message": {"content": "x"}, "eval_count": 1, "prompt_eval_count": 1, "done_reason": "stop"}
R.gpu_names = lambda: ["Tesla T4"]
for k in R.cuespec.config(R.ROOT)["models"]:
    reqs = R.cuespec.requests_for(rows, k, R.ROOT)
    idx = R.cuespec.index_for(rows, k, R.ROOT)
    m = R.model_of(k, R.ROOT)
    st = R.run(Fake(), m, rows[:3], out, R.ROOT)
    res["models"][k] = [len(reqs), len({r["request_id"] for r in reqs}), len(idx), st["ok"], st["complete"]]
res["gates"] = R.gate_status(R.ROOT)
res["mods"] = {n: getattr(m, "__file__", None) for n, m in sys.modules.items() if n.split(".")[0] == "vnsoc"}
res["opened"], res["wmi"] = sorted(set(opened)), len(wmi)
print(json.dumps(res))
'''


def test_the_bundle_alone_is_enough_for_the_runner(tmp_path):
    repo = bundle_repo(tmp_path)
    kt.bundle(tmp_path / "b", "HEAD", "someone", root=repo)
    bundle = tmp_path / "unpacked"
    with tarfile.open(fileobj=io.BytesIO((tmp_path / "b" / kt.ARCHIVE).read_bytes())) as t:
        t.extractall(bundle, filter="data")
    tops = {p.relative_to(bundle).parts[0] for p in bundle.rglob("*") if p.is_file()}
    assert tops == {"SHA256SUMS", "configs", "data", "experiments", "kaggle", "src"}
    assert {p.relative_to(bundle).parts[1] for p in (bundle / "data").rglob("*") if p.is_file()} == {"kaggle_requests"}
    driver = tmp_path / "driver.py"
    driver.write_text(DRIVER, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k not in ("VNSOC_ROOT", "CLAUDE_PROJECT_DIR", "PYTHONPATH")}
    r = subprocess.run([sys.executable, str(driver), str(bundle), str(tmp_path / "out")], capture_output=True,
                       text=True, encoding="utf-8", env=dict(env, PYTHONUTF8="1"), cwd=tmp_path)
    assert r.returncode == 0, r.stderr[-2000:]
    res = json.loads(r.stdout.strip().splitlines()[-1])
    assert Path(res["root"]).resolve() == bundle.resolve() and res["rows"] == 2178
    assert res["models"] == {k: [2178, 2178, 2178, 3, True] for k in ("qwen3_8b", "sailor2_8b", "vistral_7b")}
    assert res["gates"]["plan"].startswith("STOP: no plan record")
    assert res["wmi"] == 0          # no WMI query on Windows: platform.platform() makes four, and one of them failed
    # every project module came from the bundle, and no file of the repository was opened (the interpreter and its
    # packages live in .venv; the editable install only puts the repository's src on the path, behind the bundle's)
    assert res["mods"] and all(Path(f).resolve().is_relative_to(bundle.resolve()) for f in res["mods"].values() if f)
    assert {"vnsoc.run.cuespec", "vnsoc.run.cuegate", "vnsoc.run.engine", "vnsoc.run.posctl", "vnsoc.run.prompts",
            "vnsoc.run.api_batch", "vnsoc.run.plan", "vnsoc.budget", "vnsoc.paths"} <= set(res["mods"])
    assert not any(m.startswith(("vnsoc.analysis", "vnsoc.grade", "vnsoc.match")) for m in res["mods"])
    real = ROOT.resolve()
    inside = [p for p in res["opened"] if Path(p).resolve().is_relative_to(real)
              and not Path(p).resolve().is_relative_to(real / ".venv")]
    assert inside == []
    used = {Path(p).resolve().relative_to(bundle.resolve()).as_posix() for p in res["opened"]
            if Path(p).resolve().is_relative_to(bundle.resolve()) and "__pycache__" not in p}
    assert {u for u in used if not u.startswith("src/vnsoc/")} == {
        "experiments/cue/run_cue.py", "experiments/cue/inputs/SHA256SUMS", "experiments/cue/inputs/requests_v1.jsonl",
        "experiments/cue/inputs/px_cues.jsonl", "configs/cuespec.yaml", "configs/models.yaml", "configs/conditions.yaml",
        "configs/posctl.yaml"}
    # the command line works from the bundle as well
    for argv, code, word in ((["--list"], 0, "2178 requests per model"), (["--gate"], 1, "STOP: ")):
        r = subprocess.run([sys.executable, str(bundle / "experiments" / "cue" / "run_cue.py"), *argv],
                           capture_output=True, text=True, encoding="utf-8", env=dict(env, PYTHONUTF8="1"), cwd=tmp_path)
        assert r.returncode == code and word in r.stdout + r.stderr
