"""Cue session: runner (experiments/cue/run_cue.py), plan gate (vnsoc.run.cuegate), Kaggle kernel template
(kaggle/cue_kernel.py) and `scripts/kaggle_t4.py render-cue`. A fake server stands in for Ollama: no model, no study
question leaves the machine, and the only network traffic is to a small HTTP server of this file on 127.0.0.1 (the
test of the real Server class). Answers of the fake servers are fixed strings. No test depends on whether the
repository's own configs/cuespec.yaml is approved or on whether a plan record exists: each sets its own copy."""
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
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from vnsoc.run import cuegate, engine
from vnsoc.run import cuespec as rc

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / "experiments" / "cue" / "inputs"
ANSWER = "ĐÁP ÁN: 5 mg"
PAST, FUTURE = "2020-01-04T10:00:00+07:00", "2999-01-04T10:00:00+07:00"
OSF_PLAN = {"url": "https://osf.io/abcde", "filed_at": PAST}
COMMIT_PLAN = {"commit": "0123456789abcdef0123456789abcdef01234567", "committed_at": PAST}
PLAN_TEXT = "experiments/cue/plan_v1.md"
DROP = object()
NEW_FILES = ["src/vnsoc/run/cuegate.py", "experiments/cue/run_cue.py", "kaggle/cue_kernel.py"]
MODELS = ["qwen3_8b", "sailor2_8b", "vistral_7b"]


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


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _sums(folder: Path = INPUTS) -> dict:
    return {name: h for h, name in (ln.split() for ln in (folder / "SHA256SUMS").read_text().splitlines())}


def full_record(root: Path, kind: str = "osf", **change) -> dict:
    """A complete plan record for `root`: every key of the record as `scripts/analysis/cuespec.py file` writes it (an
    OSF deposit) or as the author writes it by hand (a commit), with a stand-in plan text written under
    experiments/cue/ of that root. `change` replaces keys; the value DROP removes one."""
    text = root / PLAN_TEXT
    text.parent.mkdir(parents=True, exist_ok=True)
    if not text.exists():
        text.write_bytes(b"the plan (a stand-in written by a test)\n")
    folder, conf = root / "experiments" / "cue" / "inputs", root / "configs" / "cuespec.yaml"
    sums = _sums(folder if folder.exists() else INPUTS)
    rec = dict(OSF_PLAN if kind == "osf" else COMMIT_PLAN) | {
        "plan": PLAN_TEXT, "sha256": _sha(text), "inputs": sums, "requests_sha256": sums["requests_v1.jsonl"],
        "config_sha256": _sha(conf if conf.exists() else ROOT / "configs" / "cuespec.yaml"),
        "recorded_at": "2020-01-04T03:10:00+00:00"} | change
    return {k: v for k, v in rec.items() if v is not DROP}


def _approve(repo: Path, value: bool = True) -> None:
    y = repo / "configs" / "cuespec.yaml"
    text, n = re.subn(r"(?m)^sentences_approved:\s*(true|false)\s*$", f"sentences_approved: {str(value).lower()}",
                      y.read_text(encoding="utf-8"))
    assert n == 1
    y.write_text(text, encoding="utf-8", newline="\n")


def _record(root: Path, rec: dict) -> Path:
    p = root / "experiments" / "cue" / "plan_filed.json"
    p.write_text(json.dumps(rec), encoding="utf-8", newline="\n")
    return p


def make_root(tmp_path: Path, approved: bool = False, plan: dict | None = None, name: str = "root",
              kind: str | None = None, **change) -> Path:
    """A copy of what the runner reads (configs, request files) with the approval flag of the test. `plan` is
    written as the plan record as it is; `kind` ("osf" | "commit") writes a complete record instead (full_record)."""
    root = tmp_path / name
    shutil.copytree(ROOT / "configs", root / "configs")
    shutil.copytree(INPUTS, root / "experiments" / "cue" / "inputs")
    _approve(root, approved)
    if kind is not None:
        plan = full_record(root, kind, **change)
    if plan is not None:
        _record(root, plan)
    return root


def _ready(tmp_path: Path, name: str = "root", kind: str = "osf", **change) -> Path:
    """Approved sentences and a complete plan record: the state in which a study run may start."""
    return make_root(tmp_path, True, name=name, kind=kind, **change)


@pytest.fixture(scope="module")
def READY(tmp_path_factory):
    return _ready(tmp_path_factory.mktemp("ready"))


class FakeServer:
    """Ollama stand-in. `behave(body, n)` may name another reply for the n-th chat call: 'error' (an HTTP reply that
    carries an error), 'cut' (an answer without done_reason), 'length' (an answer stopped at the token limit),
    'raise' (no HTTP reply at all) or 'interrupt' (the process is interrupted)."""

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
        if how == "interrupt":
            raise KeyboardInterrupt
        if how == "cut":                                    # the server died in the middle of the answer (D104)
            return {"message": {"content": "ĐÁP ÁN: dở"}, "eval_count": 3, "prompt_eval_count": 30}
        if how == "length":                                 # a complete reply that used every allowed token
            return {"message": {"content": "ĐÁP ÁN: dài"}, "eval_count": 128, "prompt_eval_count": 30,
                    "done_reason": "length"}
        return {"message": {"content": ANSWER}, "eval_count": 7, "eval_duration": 10 ** 9, "prompt_eval_count": 30,
                "done_reason": "stop", "logprobs": [{"token": "5", "logprob": -0.1}]}

    def study(self, R) -> list[dict]:
        return [b for b in self.sent if b["messages"][0]["content"] != R.PROBE]


def text_of(b: dict) -> str:
    return b["messages"][0]["content"]


def gate_pass(R, key: str, root: Path):
    """The pass of the real gate sequence (a) to (e); the gates talk to a fake server of their own."""
    return R.pass_gates(R.model_of(key, root), lambda: FakeServer(key), root)


@pytest.fixture
def RUN(R, READY):
    """R.run behind a pass of the real gate sequence on the ready root. The pass is made with its own fake server,
    so the server a test hands over receives study requests only."""
    passes = {}

    def run(server, key: str, rows, out, **kw):
        if key not in passes:
            passes[key] = gate_pass(R, key, READY)
        return R.run(passes[key], Path(out), rows=rows, server=server, **kw)
    return run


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
    assert (mine[0] == "ok") == (case in ("osf", "commit", "osf_and_commit", "plan_text_ok", "plan_without_hash",
                                           "extra_keys", "date_only", "no_zone", "future"))
    if mine[0] == "ok":
        assert mine[1] == theirs[1] and mine[1]["kind"] in ("osf", "commit") and mine[1]["record"] == "plan_filed.json"
    # the reader only reads; the gate needs every key of the record, and none of these short records has them all
    with pytest.raises(cuegate.PlanError):
        cuegate.require_plan(tmp_path)


@pytest.mark.parametrize("kind,label", [("osf", "prespecified"), ("commit", "exploratory_plan")])
def test_a_complete_record_passes_the_gate_and_is_read_alike(tmp_path, kind, label):
    from vnsoc.analysis import cuespec as acs

    rec = full_record(tmp_path, kind)
    assert list(rec)[2:] == ["plan", "sha256", "inputs", "requests_sha256", "config_sha256", "recorded_at"]
    _record(tmp_path, rec)
    got = cuegate.require_plan(tmp_path)
    assert got == cuegate.plan_record(tmp_path) == acs.plan_record(tmp_path) == rec | {"kind": kind,
                                                                                        "record": "plan_filed.json"}
    # what the gate lets through, the analysis reads: the label a run under it can get
    first = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    assert acs.wording(got, first)["status"] == label == cuegate.label_if_run(got)
    assert cuegate.not_listed(got) == [] and cuegate.plan_text(got, tmp_path) == tmp_path / PLAN_TEXT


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
    for kind, key in (("osf", "filed_at"), ("commit", "committed_at")):
        other.write_text(json.dumps(full_record(tmp_path, kind, **{key: "2027-01-05T09:00:00+07:00"})), encoding="utf-8")
        with pytest.raises(cuegate.PlanError, match=f"{key} .* is not earlier"):     # 09:00 at +07:00 is 02:00 UTC
            cuegate.require_plan(tmp_path, other, now=now)
        assert cuegate.require_plan(tmp_path, other, now=now + dt.timedelta(seconds=1))["kind"] == kind


def test_input_hashes_of_the_plan_record(tmp_path):
    sums = _sums()
    rec = {"record": "plan_filed.json"}
    assert cuegate.check_inputs(rec, INPUTS) == {}             # the reader's view: nothing listed, nothing compared
    assert cuegate.not_listed(rec) == ["requests_v1.jsonl", "px_cues.jsonl", "config_sha256"]
    assert cuegate.check_inputs(rec | {"inputs": sums}, INPUTS) == sums
    assert cuegate.check_inputs(rec | {"requests_sha256": sums["requests_v1.jsonl"]}, INPUTS) == \
        {"requests_v1.jsonl": sums["requests_v1.jsonl"]}
    assert cuegate.not_listed(rec | {"requests_sha256": sums["requests_v1.jsonl"]}) == ["px_cues.jsonl", "config_sha256"]
    for bad in ({"inputs": {"requests_v1.jsonl": "0" * 64}}, {"requests_sha256": "0" * 64},
                {"inputs": {"absent.jsonl": "0" * 64}}, {"inputs": {"../inputs/px_cues.jsonl": sums["px_cues.jsonl"]}},
                {"inputs": ["requests_v1.jsonl"]}, {"inputs": sums, "requests_sha256": "0" * 64}):
        with pytest.raises(cuegate.PlanError):
            cuegate.check_inputs(rec | bad, INPUTS)
    # the gate's view: the record must LIST the three values, and the files must have them
    conf = _sha(ROOT / "configs" / "cuespec.yaml")
    assert cuegate.check_bindings(rec | {"inputs": sums, "config_sha256": conf}, ROOT) == \
        {"inputs": sums, "config_sha256": conf}
    for bad, why in (({}, "lists no SHA-256 for requests_v1.jsonl, px_cues.jsonl"),
                     ({"inputs": {"px_cues.jsonl": sums["px_cues.jsonl"]}}, "lists no SHA-256 for requests_v1.jsonl"),
                     ({"requests_sha256": sums["requests_v1.jsonl"]}, "lists no SHA-256 for px_cues.jsonl"),
                     ({"inputs": sums}, "lists no config_sha256"),
                     ({"inputs": sums, "config_sha256": "0" * 64}, "configs/cuespec.yaml: SHA-256"),
                     ({"inputs": sums | {"px_cues.jsonl": "0" * 64}, "config_sha256": conf}, "px_cues.jsonl: SHA-256")):
        with pytest.raises(cuegate.PlanError, match=why):
            cuegate.check_bindings(rec | bad, ROOT)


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


def _refused(R, root: Path, out: Path, want: str, name: str = "") -> None:
    """Both the study run and --gate end with the STOP `want` (a regular expression)."""
    for argv in (["--model", "qwen3_8b", "--out", str(out)], ["--gate"]):
        with pytest.raises(SystemExit) as e:
            R.main(argv, root=root)
        assert str(e.value).startswith("STOP: ") and re.search(want, str(e.value)), (name, argv, str(e.value))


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
        # (name, approved, plan record or changes to a complete one, change to the copied files, the STOP)
        ("not approved, plan filed", False, {}, None, "sentences_approved is not true"),                # (a) before (b)
        ("approved, no plan", True, None, None, "no plan record"),                                      # (b)
        ("approved, useless record", True, {"note": "x"}, None, "neither an OSF deposit"),
        ("approved, deposit not before now", True, {"filed_at": FUTURE}, None, "not earlier than the current time"),
        ("approved, time without zone", True, {"filed_at": "2020-01-04"}, None, "time zone"),
        ("approved, plan lists another request file", True,
         {"inputs": sums | {"requests_v1.jsonl": "0" * 64}, "requests_sha256": DROP}, None,
         "request file: requests_v1.jsonl: SHA-256"),                                                   # (c)
        ("approved, request file changed", True, {}, "tamper", "request file: requests_v1.jsonl: SHA-256"),
        ("approved, a request row removed and the sums rewritten", True, {}, "drop", "request file: 2177 rows"),
    ]
    for i, (name, approved, plan, change, want) in enumerate(cases):
        root = make_root(tmp_path, approved, name=f"r{i}")
        if plan is not None:
            _record(root, plan if "note" in plan else full_record(root, **plan))
        req = root / "experiments" / "cue" / "inputs" / "requests_v1.jsonl"
        if change == "tamper":
            req.write_bytes(req.read_bytes() + b"\n")
        elif change == "drop":
            req.write_bytes(b"".join(req.read_bytes().splitlines(keepends=True)[:-1]))
            (req.parent / "SHA256SUMS").write_text(
                f"{engine.file_sha256(req)}  requests_v1.jsonl\n{sums['px_cues.jsonl']}  px_cues.jsonl\n", encoding="utf-8")
        _refused(R, root, tmp_path / "out", re.escape(want), name)
    assert not made and not (tmp_path / "out").exists()


# review finding 1: the gate needs the hashes; a record that lists none opens nothing
def _swap_first_prompt(root: Path) -> str:
    """Change the first prompt of the request file of `root`, recompute its prompt hash and rewrite SHA256SUMS: a
    request file that agrees with itself but is not the built one. Returns the new text."""
    from vnsoc.run.api_batch import prompt_hash

    folder = root / "experiments" / "cue" / "inputs"
    lines = (folder / "requests_v1.jsonl").read_text(encoding="utf-8").splitlines()
    row = json.loads(lines[0])
    assert row["cell"] not in ("GI", "EX", "EN")             # so that only the plan record can notice the change
    row["messages"][0]["content"] = "Một câu hỏi khác hẳn.\n" + row["messages"][0]["content"]
    row["prompt_hash"] = prompt_hash(row["messages"])
    lines[0] = json.dumps(row, ensure_ascii=False)
    (folder / "requests_v1.jsonl").write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    (folder / "SHA256SUMS").write_text(f"{_sha(folder / 'requests_v1.jsonl')}  requests_v1.jsonl\n"
                                       f"{_sha(folder / 'px_cues.jsonl')}  px_cues.jsonl\n", encoding="utf-8")
    return row["messages"][0]["content"]


@pytest.mark.parametrize("name,change,stop,status", [
    ("no hashes", {"inputs": DROP, "requests_sha256": DROP, "config_sha256": DROP},
     "lists no SHA-256 for requests_v1.jsonl, px_cues.jsonl", "not listed: requests_v1.jsonl, px_cues.jsonl, config_sha256"),
    ("only the PX file", {"inputs": "px", "requests_sha256": DROP}, "lists no SHA-256 for requests_v1.jsonl",
     "not listed: requests_v1.jsonl"),
    ("only the request file", {"inputs": DROP}, "lists no SHA-256 for px_cues.jsonl", "not listed: px_cues.jsonl"),
    ("no config hash", {"config_sha256": DROP}, "no `config_sha256`", "not listed: config_sha256"),
    ("a value that is no hash", {"config_sha256": "abc"}, "no `config_sha256`", "STOP: plan record: configs/cuespec.yaml"),
    ("another config", {"config_sha256": "0" * 64}, "plan record: configs/cuespec.yaml: SHA-256",
     "STOP: plan record: configs/cuespec.yaml: SHA-256"),
    ("another PX file", {"inputs": "px0"}, "request file: px_cues.jsonl: SHA-256",
     "STOP: request file: px_cues.jsonl: SHA-256"),
])
@pytest.mark.parametrize("kind", ["osf", "commit"])
def test_gate_requires_the_hashes_of_the_plan_record(R, tmp_path, monkeypatch, kind, name, change, stop, status):
    made = _no_server(R, monkeypatch)
    root = make_root(tmp_path, True)
    sums = _sums()
    if change.get("inputs") == "px":
        change = change | {"inputs": {"px_cues.jsonl": sums["px_cues.jsonl"]}}
    elif change.get("inputs") == "px0":
        change = change | {"inputs": sums | {"px_cues.jsonl": "0" * 64}}
    _record(root, full_record(root, kind, **change))
    changed = _swap_first_prompt(root) if name in ("no hashes", "only the PX file") else None
    _refused(R, root, tmp_path / "out", re.escape(stop), name)
    st = R.gate_status(root)
    assert st["approved"] == "ok" and st["plan_inputs"].startswith(status) and st["plan_inputs"] != "ok"
    assert (st["plan"] == "ok") == (name in ("another config", "another PX file"))
    assert not made and not (tmp_path / "out").exists()
    if changed:                                              # with its hashes back, the record refuses the changed file
        _record(root, full_record(root, kind, inputs=sums, requests_sha256=sums["requests_v1.jsonl"]))
        _refused(R, root, tmp_path / "out", "request file: requests_v1.jsonl: SHA-256")
        assert R.gate_status(root)["plan_inputs"].startswith("STOP: request file: requests_v1.jsonl: SHA-256")


# review finding 3: a record that does not show that the plan came first
@pytest.mark.parametrize("name,kind,change,why", [
    ("commit, time in the future", "commit", {"commit": "0" * 40, "committed_at": FUTURE}, "committed_at .* is not earlier"),
    ("commit, no commit id, no time", "commit", {"commit": "x", "committed_at": "tomorrow"}, "40 hex digits"),
    ("commit, two words", "commit", {"commit": "x", "committed_at": "x"}, "40 hex digits"),
    ("commit, short id", "commit", {"commit": "0123abc"}, "40 hex digits"),
    ("commit, time is a word", "commit", {"committed_at": "tomorrow"}, "committed_at 'tomorrow' is not an ISO-8601 time"),
    ("commit, time without zone", "commit", {"committed_at": "2020-01-04T10:00:00"}, "time zone"),
    ("commit, date only", "commit", {"committed_at": "2020-01-04"}, "time zone"),
    ("osf, no path", "osf", {"url": "https://osf.io/"}, "names no deposit"),
    ("osf, a blank in the address", "osf", {"url": "https://osf.io/ab cd"}, "names no deposit"),
    ("osf, time in the future", "osf", {"filed_at": FUTURE}, "filed_at .* is not earlier"),
    ("plan without its hash", "osf", {"sha256": DROP}, "are both required"),
    ("hash without a plan", "osf", {"plan": DROP}, "are both required"),
    ("plan absent, no hash", "commit", {"plan": "experiments/cue/absent.md", "sha256": DROP}, "are both required"),
    ("plan outside experiments/cue", "osf", {"plan": "notes/plan.md", "sha256": "notes"}, "one file under experiments/cue/"),
    ("plan with ..", "osf", {"plan": "experiments/cue/../../notes/plan.md", "sha256": "notes"},
     "one file under experiments/cue/"),
    ("plan is the record", "osf", {"plan": "experiments/cue/plan_filed.json", "sha256": "0" * 64}, "SHA-256 of|one file"),
    ("plan is a folder", "osf", {"plan": "experiments/cue/inputs", "sha256": "0" * 64}, "SHA-256 of"),
    ("plan text changed", "commit", {"sha256": "0" * 64}, "SHA-256 of experiments/cue/plan_v1.md"),
])
def test_gate_refuses_a_record_that_does_not_show_the_plan_came_first(R, tmp_path, monkeypatch, name, kind, change, why):
    made = _no_server(R, monkeypatch)
    root = make_root(tmp_path, True)
    (root / "notes").mkdir()
    (root / "notes" / "plan.md").write_bytes(b"a plan text outside experiments/cue\n")
    if change.get("sha256") == "notes":
        change = change | {"sha256": _sha(root / "notes" / "plan.md")}
    _record(root, full_record(root, kind, **change))
    with pytest.raises(cuegate.PlanError, match=why):
        cuegate.require_plan(root)
    _refused(R, root, tmp_path / "out", why, name)
    assert R.gate_status(root)["plan"].startswith("STOP: ") and "plan_label_if_run_now" not in R.gate_status(root)
    assert not made and not (tmp_path / "out").exists()


# review finding 2: the request file must be built from the sentences that gate (a) approves
def test_request_file_must_be_built_from_the_approved_sentences(R, tmp_path, monkeypatch, ROWS):
    # a sentence edited in the YAML and approved WITHOUT a rebuild: the request file still holds the old wording
    made = _no_server(R, monkeypatch)
    root = make_root(tmp_path, True)
    y = root / "configs" / "cuespec.yaml"
    old = "không theo khuyến cáo của bất kỳ tổ chức nước ngoài nào, {question}"
    text = y.read_text(encoding="utf-8")
    assert text.count(old) == 1
    y.write_text(text.replace(old, "không theo khuyến cáo của bất kỳ tổ chức nào ở nước ngoài, {question}"),
                 encoding="utf-8", newline="\n")
    rc.check_config(root)                                    # the edited sentence keeps the required ending
    _record(root, full_record(root))                         # every hash correct, the edited config included
    _refused(R, root, tmp_path / "out", "request file: prompts that are not built from the sentence .*EN: 0 of 242 rows")
    with pytest.raises(SystemExit, match="STOP: request file: prompts that are not built"):
        R.main(["--model", "qwen3_8b", "--out", str(tmp_path / "out"), "--check"], root=root)
    assert not made and not (tmp_path / "out").exists()
    # the committed request file: 242 of 242 rows of each new-sentence cell start with the approved text and end
    # with the registered answer line
    assert R.check_sentences(ROWS, ROOT) == {"GI": 242, "EX": 242, "EN": 242}
    frames = R.sentence_frames(ROOT)
    line = "\n" + rc.conditions(ROOT)["prompts"]["vi"]["answer_line"]
    for cell in ("GI", "EX", "EN"):
        mine = [r["messages"][0]["content"] for r in ROWS if r["cell"] == cell]
        head = rc.config(ROOT)["new_sentences"][cell]["template_vi"].split("{question}")[0]
        assert frames[cell] == (head, line) and len(mine) == 242
        assert all(t.startswith(head) and t.endswith(line) for t in mine)
    # one row with another ending, one cell short of a row
    rows = [dict(r) for r in ROWS]
    i = next(i for i, r in enumerate(rows) if r["cell"] == "GI")
    rows[i] = dict(rows[i], messages=[{"role": "user", "content": rows[i]["messages"][0]["content"] + " Trả lời ngắn."}])
    with pytest.raises(ValueError, match="GI: 241 of 242 rows"):
        R.check_sentences(rows, ROOT)
    with pytest.raises(ValueError, match="GI: 241 of 241 rows"):
        R.check_sentences(rows[:i] + rows[i + 1:], ROOT)


@pytest.mark.parametrize("key,info,want", [
    ("qwen3_8b", {"weights": "0" * 64}, "qwen3_8b"),
    ("qwen3_8b", {"manifest": "0" * 64}, "manifest 000000000000 is neither"),
    ("sailor2_8b", {"manifest": engine.pin("vistral_7b", ROOT)["manifest_alt"][0]}, "manifest"),    # another model's alt
    ("vistral_7b", {"template": "{{ .Prompt }}"}, "template"),
    ("vistral_7b", {"weights": None}, "vistral_7b"),
])
def test_other_engine_or_model_is_refused_before_any_prompt(R, READY, tmp_path, monkeypatch, key, info, want):
    s = FakeServer(key, **info)
    monkeypatch.setattr(R, "Server", lambda url: s)
    with pytest.raises(SystemExit) as e:
        R.main(["--model", key, "--out", str(tmp_path / "out")], root=READY)
    assert str(e.value).startswith(f"STOP: {key}") and want in str(e.value)
    with pytest.raises(SystemExit, match="STOP"):
        R.main(["--model", key, "--out", str(tmp_path / "out"), "--check"], root=READY)
    assert s.sent == [] and not (tmp_path / "out").exists()


def test_other_ollama_version_is_refused(R, READY, tmp_path, monkeypatch):
    s = FakeServer()
    s._version = "0.40.21"
    monkeypatch.setattr(R, "Server", lambda url: s)
    with pytest.raises(SystemExit, match="STOP: qwen3_8b: .*0.40.21"):
        R.main(["--model", "qwen3_8b", "--out", str(tmp_path / "out")], root=READY)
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


def test_hardware_of_the_fixed_design(R, READY, tmp_path, monkeypatch):
    s = FakeServer()
    monkeypatch.setattr(R, "Server", lambda url: s)
    monkeypatch.setattr(R, "gpu_names", lambda: ["Tesla T4", "Tesla P100-PCIE-16GB"])
    with pytest.raises(SystemExit, match="STOP: GPU .* runs on Tesla T4 only"):
        R.main(["--model", "qwen3_8b", "--out", str(tmp_path / "out")], root=READY)
    monkeypatch.setattr(R, "gpu_names", lambda: [])
    with pytest.raises(SystemExit, match="STOP: GPU not found"):
        R.main(["--model", "qwen3_8b", "--out", str(tmp_path / "out")], root=READY)
    assert s.sent == []                                     # not even the general-knowledge prompt
    monkeypatch.setattr(R, "gpu_names", lambda: ["Tesla T4"])
    half = FakeServer(share=0.5)
    monkeypatch.setattr(R, "Server", lambda url: half)
    with pytest.raises(SystemExit, match="share of the model on the GPU is 0.5"):
        R.main(["--model", "qwen3_8b", "--out", str(tmp_path / "out")], root=READY)
    assert [text_of(b) for b in half.sent] == [R.PROBE] and not (tmp_path / "out").exists()


# review finding 9: the real gpu_names, with a stub in the place of nvidia-smi
def test_gpu_names_asks_nvidia_smi(tmp_path, monkeypatch):
    fresh = _load("experiments/cue/run_cue.py", "run_cue_gpu")           # not the fixture: gpu_names is the real one
    asked = []

    def stub(cmd, **kw):
        asked.append((cmd, kw.get("timeout")))
        return subprocess.CompletedProcess(cmd, 0, stdout="Tesla P100-PCIE-16GB\n\n Tesla T4 \n", stderr="")
    monkeypatch.setattr(fresh.subprocess, "run", stub)
    assert fresh.gpu_names() == ["Tesla P100-PCIE-16GB", "Tesla T4"]
    assert asked == [(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"], 20)]

    def absent(cmd, **kw):
        raise FileNotFoundError(cmd[0])
    monkeypatch.setattr(fresh.subprocess, "run", absent)
    assert fresh.gpu_names() == []                           # no tool: the hardware gate then stops ("GPU not found")
    monkeypatch.setattr(fresh.subprocess, "run", lambda cmd, **kw: (_ for _ in ()).throw(
        subprocess.TimeoutExpired(cmd, 20)))
    assert fresh.gpu_names() == []
    # the gate with the real function: a machine whose tool names another GPU is refused before any prompt
    monkeypatch.setattr(fresh.subprocess, "run", stub)
    root, s = _ready(tmp_path), FakeServer()
    monkeypatch.setattr(fresh, "Server", lambda url: s)
    with pytest.raises(SystemExit, match="STOP: GPU .*P100.* runs on Tesla T4 only"):
        fresh.main(["--model", "qwen3_8b", "--out", str(tmp_path / "out")], root=root)
    assert s.sent == []


@pytest.mark.skipif(sys.platform == "win32", reason="a script on PATH is not a program on Windows")
def test_gpu_names_with_a_stub_program_on_path(tmp_path, monkeypatch):
    fresh = _load("experiments/cue/run_cue.py", "run_cue_gpu_path")
    stub = tmp_path / "bin" / "nvidia-smi"
    stub.parent.mkdir()
    stub.write_text('#!/bin/sh\n[ "$1" = "--query-gpu=name" ] && [ "$2" = "--format=csv,noheader" ] || exit 9\n'
                    'echo "Tesla P100-PCIE-16GB"\necho "Tesla T4"\n', encoding="utf-8")
    stub.chmod(0o755)
    monkeypatch.setenv("PATH", str(stub.parent) + os.pathsep + os.environ.get("PATH", ""))
    assert fresh.gpu_names() == ["Tesla P100-PCIE-16GB", "Tesla T4"]


def test_a_ready_session_runs_and_records_its_provenance(R, tmp_path, monkeypatch, capsys):
    root, s = _ready(tmp_path), FakeServer("vistral_7b", manifest=engine.pin("vistral_7b", ROOT)["manifest_alt"][0])
    monkeypatch.setattr(R, "Server", lambda url: s)
    out = tmp_path / "out"
    assert R.main(["--gate"], root=root) == 0
    assert R.gate_status(root) == {"approved": "ok", "plan": "ok", "plan_label_if_run_now": "prespecified",
                                   "plan_inputs": "ok"}
    assert R.main(["--model", "vistral_7b", "--out", str(out), "--pull", "--limit", "5"], root=root) == 3
    assert s.pulled == ["vistral_7b"] and text_of(s.sent[0]) == R.PROBE and len(s.study(R)) == 5
    st = json.loads((out / "vistral_7b.stats.json").read_text(encoding="utf-8"))
    assert st["ok"] == 5 and st["left"] == 2173 and st["requests"] == 2178 and not st["complete"]
    rec = root / "experiments" / "cue" / "plan_filed.json"
    assert st["plan"]["kind"] == "osf" and st["plan"]["filed_at"] == PAST and st["inputs"] == _sums()
    assert st["plan"]["record_sha256"] == engine.file_sha256(rec)
    assert st["plan"]["config_sha256"] == _sha(root / "configs" / "cuespec.yaml") and st["plan"]["plan"] == PLAN_TEXT
    assert st["manifest_is"] == "manifest_alt" and st["template_ok"] is True and st["probe"]["vram_share"] == 1.0
    assert st["sessions"][0]["stopped"] == "limit" and not (out / "vistral_7b.sha256").exists()
    first = cuegate.parse_time(st["first_request_at"])
    assert first is not None and cuegate.parse_time(PAST) < first           # ISO-8601 with zone, after the deposit
    row = engine.read_rows(out / "vistral_7b.jsonl")[0][0]
    assert row["engine"].endswith(engine.pin("vistral_7b", ROOT)["manifest_alt"][0][:12]) and "think" not in s.sent[1]
    assert ANSWER not in capsys.readouterr().out
    # a commit record opens the same gates; the label a run under it can get is another one
    other = _ready(tmp_path, "commit", kind="commit")
    assert R.main(["--gate"], root=other) == 0 and "exploratory_plan" in capsys.readouterr().out
    assert R.gate_status(other)["plan_label_if_run_now"] == "exploratory_plan"


# ------------------------------------------------------------------ ids, body, rows
def test_ids_come_from_the_cell_so_a0_and_a0b_differ(RUN, tmp_path, ROWS):
    reqs = rc.requests_for(ROWS, "sailor2_8b", ROOT)
    a0 = {r["question_id"]: r for r in reqs if r["cell"] == "A0"}
    dup = {r["question_id"]: r for r in reqs if r["cell"] == "A0b"}
    assert len(a0) == len(dup) == 242 and len({r["request_id"] for r in reqs}) == len(reqs) == 2178
    for q, r in a0.items():
        assert r["request_id"] != dup[q]["request_id"] and r["prompt_hash"] == dup[q]["prompt_hash"]
        assert r["condition"] == dup[q]["condition"] == "A0"            # an id built from the condition would collide
    sub = atom_rows(ROWS)
    s = FakeServer("sailor2_8b")
    RUN(s, "sailor2_8b", sub, tmp_path)
    raw, bad = engine.read_rows(tmp_path / "sailor2_8b.jsonl")
    want = rc.requests_for(sub, "sailor2_8b", ROOT)
    assert bad == 0 and [r["request_id"] for r in raw] == [r["request_id"] for r in want]
    assert [(r["cell"], r["block"]) for r in raw] == [(r["cell"], r["block"]) for r in sub]
    assert sorted(r["cell"] for r in raw) == sorted(rc.cell_codes(ROOT)) and len({r["request_id"] for r in raw}) == 9
    assert all(r["request_id"].endswith("|sailor2_8b|0") for r in raw)


@pytest.mark.parametrize("key", MODELS)
def test_body_is_the_registered_main_body(R, RUN, tmp_path, ROWS, key):
    sub, model, s = atom_rows(ROWS), R.model_of(key, ROOT), FakeServer(key)
    RUN(s, key, sub, tmp_path)
    reqs = rc.requests_for(sub, key, ROOT)
    assert s.sent == [engine.chat_body(r, model["tag"], 4096, model.get("think")) for r in reqs]
    for b, r in zip(s.sent, sub):
        assert b["options"] == {"temperature": 0.0, "num_predict": 128, "seed": 0, "num_ctx": 4096, "top_p": 1.0}
        assert b["messages"] == r["messages"] and b["stream"] is False and b["logprobs"] is True
        assert set(b) == {"model", "messages", "stream", "options", "logprobs"} | ({"think"} if key == "qwen3_8b" else set())
    assert all(b["think"] is False for b in s.sent) if key == "qwen3_8b" else all("think" not in b for b in s.sent)
    raw = engine.read_rows(tmp_path / f"{key}.jsonl")[0]
    assert all(r["options"] == s.sent[0]["options"] for r in raw)


def test_rows_have_the_format_of_the_extension_runner_plus_cell_and_block(RUN, tmp_path, ROWS):
    RUN(FakeServer(), "qwen3_8b", atom_rows(ROWS), tmp_path)
    raw = engine.read_rows(tmp_path / "qwen3_8b.jsonl")[0]
    assert list(raw[0]) == ["request_id", "outputs", "tokens_in", "tokens_out", "model_key", "prompt_hash", "error",
                            "token_logprobs", "done_reason", "options", "seconds", "engine", "cell", "block"]
    assert raw[0]["outputs"] == [ANSWER] and raw[0]["done_reason"] == ["stop"] and raw[0]["tokens_out"] == [7]
    assert raw[0]["token_logprobs"] == [[["5", -0.1]]] and raw[0]["engine"].startswith("ollama 0.40.16 qwen3:8b ")


def test_rows_collect_into_run_records_of_the_analysis(RUN, tmp_path, ROWS):
    from vnsoc.analysis import cuespec as acs

    sub = atom_rows(ROWS, 2)
    RUN(FakeServer("vistral_7b"), "vistral_7b", sub, tmp_path)
    raw, bad = engine.read_rows(tmp_path / "vistral_7b.jsonl")
    index = rc.index_for(sub, "vistral_7b", ROOT)
    recs = acs.records(index, raw, "v", "2027-01-05")
    assert bad == 0 and len(recs) == 18 and all(r["raw_output"] == ANSWER and r["max_tokens"] == 128 for r in recs)
    assert [acs.cell_of(index, r["run_id"]) for r in recs] == [r["cell"] for r in sub]
    assert [r["condition"] for r in recs] == [r["condition"] for r in sub]


# ------------------------------------------------------------------ resume, tries, time
def test_resume_sends_only_the_missing_rows(RUN, tmp_path, ROWS, capsys):
    sub, s = atom_rows(ROWS, 2), FakeServer()
    st = RUN(s, "qwen3_8b", sub, tmp_path, limit=4)
    assert st["ok"] == 4 and st["left"] == 14 and not st["complete"] and not (tmp_path / "qwen3_8b.sha256").exists()
    with (tmp_path / "qwen3_8b.jsonl").open("a", encoding="utf-8") as f:
        f.write('{"request_id": "cut')                      # power loss in the middle of a line
    first = [text_of(b) for b in s.sent]
    st = RUN(s, "qwen3_8b", sub, tmp_path)
    assert st["ok"] == 18 and st["left"] == 0 and st["complete"] and len(st["sessions"]) == 2
    assert [text_of(b) for b in s.sent] == [r["messages"][0]["content"] for r in sub] and len(s.sent) == 18
    assert first == [r["messages"][0]["content"] for r in sub[:4]]
    assert (tmp_path / "qwen3_8b.sha256").read_text().split() == [engine.file_sha256(tmp_path / "qwen3_8b.jsonl"),
                                                                  "qwen3_8b.jsonl"]
    assert RUN(s, "qwen3_8b", sub, tmp_path)["sessions"][2]["sent"] == 0 and len(s.sent) == 18
    assert [x["rows_before"] for x in st["sessions"]] == [0, 4]
    out = capsys.readouterr()
    assert "COMPLETE" in out.out and ANSWER not in out.out + out.err and "dở" not in out.out + out.err


def test_a_cut_off_answer_is_stored_as_given_and_sent_again(R, RUN, tmp_path, ROWS):
    sub = atom_rows(ROWS)
    s = FakeServer(behave=lambda b, n: "cut" if n == 2 else None)
    st = RUN(s, "qwen3_8b", sub, tmp_path)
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
                                                          prompt_hash=reqs[4]["prompt_hash"], cell=reqs[4]["cell"],
                                                          block=reqs[4]["block"])) + "\n", encoding="utf-8")
    assert engine.pending(reqs, engine.read_rows(other / "qwen3_8b.jsonl")[0])[1]["done"] == 1
    s2 = FakeServer()
    assert RUN(s2, "qwen3_8b", sub, other)["complete"] and len(s2.sent) == 9
    assert text_of(s2.sent[4]) == sub[4]["messages"][0]["content"]


# review finding 9 (mutant R4): an answer that used every allowed token is an answer, and is not sent again
def test_an_answer_stopped_at_the_token_limit_is_not_sent_again(R, RUN, tmp_path, ROWS):
    sub = atom_rows(ROWS)
    long_one = sub[3]["messages"][0]["content"]
    s = FakeServer(behave=lambda b, n: "length" if text_of(b) == long_one else None)
    st = RUN(s, "qwen3_8b", sub, tmp_path)
    raw = engine.read_rows(tmp_path / "qwen3_8b.jsonl")[0]
    assert len(s.sent) == 9 == len(raw) and [text_of(b) for b in s.sent].count(long_one) == 1
    assert raw[3]["done_reason"] == ["length"] and raw[3]["outputs"] == ["ĐÁP ÁN: dài"] and not R.cut_off(raw[3])
    assert R.seen(raw) == raw and st["complete"] and st["ok"] == 9 and st["gave_up"] == []
    assert st["sessions"][0]["stopped_at_max_tokens"] == 1 and st["sessions"][0]["cut_off"] == 0
    assert st["cut_off_in_use"] == 0 and st["sessions"][0]["errors"] == 0
    again = FakeServer()
    assert RUN(again, "qwen3_8b", sub, tmp_path)["complete"] and again.sent == []
    for reason, cut in ((None, True), ("", True), ("stop", False), ("length", False), ("load", False)):
        assert R.cut_off(dict(raw[0], done_reason=[reason])) is cut
    assert not R.cut_off(dict(raw[0], error="boom", outputs=[None], done_reason=[None]))     # an error is an error


def test_three_tries_at_most(RUN, tmp_path, ROWS):
    sub = atom_rows(ROWS)
    bad_err, bad_cut = sub[2]["messages"][0]["content"], sub[5]["messages"][0]["content"]
    s = FakeServer(behave=lambda b, n: {bad_err: "error", bad_cut: "cut"}.get(text_of(b)))
    st = RUN(s, "qwen3_8b", sub, tmp_path)
    sent = [text_of(b) for b in s.sent]
    assert sent.count(bad_err) == 3 and sent.count(bad_cut) == 3 and len(sent) == 9 + 4
    reqs = rc.requests_for(sub, "qwen3_8b", ROOT)
    assert st["gave_up"] == sorted([reqs[2]["request_id"], reqs[5]["request_id"]]) and st["left"] == 0
    assert st["ok"] == 7 and not st["complete"] and st["no_answer"] == 1 and st["cut_off_in_use"] == 1
    assert st["sessions"][0]["errors"] == 3 and st["sessions"][0]["cut_off"] == 3 and st["sessions"][0]["no_reply"] == 0
    assert (tmp_path / "qwen3_8b.sha256").exists()          # nothing is left to send: the file is final
    raw = engine.read_rows(tmp_path / "qwen3_8b.jsonl")[0]
    assert [r["outputs"] for r in raw if r["error"]] == [[None]] * 3
    assert [r["error"] for r in raw if r["error"]] == ["boom"] * 3
    again = FakeServer()
    assert RUN(again, "qwen3_8b", sub, tmp_path)["left"] == 0 and again.sent == []


# review finding 11: the documented rule for a failure with no HTTP reply (it is not one of the three tries)
def test_a_failure_with_no_http_reply_is_not_one_of_the_three_tries(R, RUN, tmp_path, ROWS):
    sub = atom_rows(ROWS)
    reqs = rc.requests_for(sub, "qwen3_8b", ROOT)
    shaky, n = sub[5]["messages"][0]["content"], []           # GI: no other row of the atom has this prompt
    assert sub[5]["cell"] == "GI" and sum(r["messages"][0]["content"] == shaky for r in sub) == 1

    def behave(b, k):
        if text_of(b) == shaky:
            n.append(1)
            return {1: "raise", 2: "raise", 3: "error", 4: "error"}.get(len(n))    # the fifth call answers
    s = FakeServer(behave=behave)
    st = RUN(s, "qwen3_8b", sub, tmp_path)
    raw = engine.read_rows(tmp_path / "qwen3_8b.jsonl")[0]
    mine = [r for r in raw if r["request_id"] == reqs[5]["request_id"]]
    assert [r["error"] for r in mine] == ["no reply: ConnectionError: server down"] * 2 + ["boom"] * 2 + [None]
    assert [R.no_reply(r) for r in mine] == [True, True, False, False, False] and mine[0]["outputs"] == [None]
    assert st["complete"] and st["gave_up"] == [] and len(s.sent) == 9 + 4       # two lost calls and three tries
    assert st["sessions"][0]["no_reply"] == 2 and st["sessions"][0]["errors"] == 4
    assert len(R.seen(raw)) == len(raw) - 2 and all(not R.no_reply(r) for r in R.seen(raw))
    # a request that never gets a reply is given up after NO_REPLY_MAX such failures, not sent for ever
    assert R.NO_REPLY_MAX == 6 > R.MAX_ERRORS_IN_A_ROW
    lost = tmp_path / "lost"
    s2 = FakeServer(behave=lambda b, k: "raise" if text_of(b) == shaky else None)
    st = RUN(s2, "qwen3_8b", sub, lost)
    assert [text_of(b) for b in s2.sent].count(shaky) == 6 and len(s2.sent) == 8 + 6
    assert st["gave_up"] == [reqs[5]["request_id"]] and st["left"] == 0 and not st["complete"] and st["ok"] == 8
    assert st["sessions"][0]["no_reply"] == 6 and (lost / "qwen3_8b.sha256").exists()
    again = FakeServer()
    assert RUN(again, "qwen3_8b", sub, lost)["left"] == 0 and again.sent == []


def test_a_dead_server_cannot_use_up_any_try(R, RUN, tmp_path, ROWS):
    sub = atom_rows(ROWS, 3)
    for session in range(3):                                # three sessions against a server that is not there
        s = FakeServer(behave=lambda b, n: "raise")
        st = RUN(s, "qwen3_8b", sub, tmp_path)
        assert len(s.sent) == R.MAX_ERRORS_IN_A_ROW == 5 and st["sessions"][session]["stopped"] == "errors in a row"
        assert st["left"] == 27 and st["gave_up"] == [] and not (tmp_path / "qwen3_8b.sha256").exists()
        assert st["sessions"][session]["no_reply"] == 5 == st["sessions"][session]["errors"]
    raw = engine.read_rows(tmp_path / "qwen3_8b.jsonl")[0]
    assert len(raw) == 15 and all(R.no_reply(r) for r in raw) and len({r["request_id"] for r in raw}) == 5
    ok = FakeServer()                                       # the first five requests still have their three tries
    st = RUN(ok, "qwen3_8b", sub, tmp_path)
    assert st["complete"] and len(ok.sent) == 27 and st["gave_up"] == []


# review finding 9 (mutant R1): cut-off answers count towards the failures in a row
def test_five_cut_off_answers_in_a_row_end_the_session(R, RUN, tmp_path, ROWS):
    sub = atom_rows(ROWS, 3)
    s = FakeServer(behave=lambda b, n: "cut")               # the D104 failure: every answer ends without a reason
    st = RUN(s, "qwen3_8b", sub, tmp_path)
    assert len(s.sent) == R.MAX_ERRORS_IN_A_ROW == 5 and st["sessions"][0]["stopped"] == "errors in a row"
    assert st["sessions"][0]["cut_off"] == 5 and st["sessions"][0]["errors"] == 0 and st["left"] == 27
    assert st["ok"] == 0 and st["cut_off_in_use"] == 5 and not (tmp_path / "qwen3_8b.sha256").exists()
    # an answer between two failures starts the count again: four, one answer, four more is no reason to stop
    mixed = tmp_path / "mixed"
    s2 = FakeServer(behave=lambda b, n: None if n == 5 or n > 9 else "cut")
    st = RUN(s2, "qwen3_8b", sub, mixed)
    assert st["complete"] and st["sessions"][0]["stopped"] is None and st["sessions"][0]["cut_off"] == 8
    assert len(s2.sent) == 27 + 8


def test_time_limit_stops_cleanly(RUN, tmp_path, ROWS):
    sub, s = atom_rows(ROWS, 2), FakeServer()
    chat = s.chat
    s.chat = lambda b: (time.sleep(0.2), chat(b))[1]        # 18 requests need 3.6 s; the limit is 1 s
    st = RUN(s, "qwen3_8b", sub, tmp_path, max_minutes=1.0 / 60)
    assert 0 < len(s.sent) < 18 and st["left"] == 18 - len(s.sent) and st["sessions"][0]["sent"] == len(s.sent)
    assert st["sessions"][0]["stopped"] == "time limit" and st["sessions"][0]["ended_at"]
    s.chat = chat
    assert RUN(s, "qwen3_8b", sub, tmp_path, max_minutes=5)["left"] == 0 and len(s.sent) == 18


def _rewrite(p: Path, rows: list) -> bytes:
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")
    return p.read_bytes()


def test_output_of_another_request_file_is_not_continued(RUN, tmp_path, ROWS):
    sub = atom_rows(ROWS)
    RUN(FakeServer(), "qwen3_8b", sub[:3], tmp_path)
    p = tmp_path / "qwen3_8b.jsonl"
    rows = engine.read_rows(p)[0]
    for change, why in (({"prompt_hash": "0" * 16}, "1 another prompt"),
                        ({"request_id": rows[0]["request_id"].replace("|qwen3_8b|", "|sailor2_8b|")},
                         "1 another request id")):
        _rewrite(p, [dict(rows[0], **change), *rows[1:]])
        s = FakeServer()
        with pytest.raises(SystemExit, match="STOP: qwen3_8b.jsonl: 0 unreadable lines, 1 rows of another request "
                                             rf"file or another run \({why}\); this output cannot be continued"):
            RUN(s, "qwen3_8b", sub, tmp_path)
        assert s.sent == []
    p.write_text("not json\n" + "".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    with pytest.raises(SystemExit, match="STOP: qwen3_8b.jsonl: 1 unreadable lines"):
        RUN(FakeServer(), "qwen3_8b", sub, tmp_path)
    for line in ("[1, 2]", '"text"', "5", '{"request_id": ["a"]}', "{}"):       # JSON, but not a row of a run
        before = (line + "\n" + "".join(json.dumps(r) + "\n" for r in rows)).encode("utf-8")
        p.write_bytes(before)
        s = FakeServer()
        with pytest.raises(SystemExit, match="STOP: qwen3_8b.jsonl: 0 unreadable lines, 1 rows of another request"):
            RUN(s, "qwen3_8b", sub, tmp_path)
        assert s.sent == [] and p.read_bytes() == before


# review finding 4: id and prompt hash are also those of the stored main-study rows; the other fields must agree too
OPTIONS = {"temperature": 0.0, "num_predict": 128, "seed": 0, "num_ctx": 4096, "top_p": 1.0}
QWEN = engine.pin("qwen3_8b", ROOT)


@pytest.mark.parametrize("name,change,why", [
    ("the row of another model", {"model_key": "sailor2_8b"}, "another model"),
    ("no model key", {"model_key": DROP}, "another model"),
    ("another cell", {"cell": "A0"}, "another cell or block"),
    ("another block", {"block": "dup"}, "another cell or block"),
    ("a row of the main study: no cell, no block", {"cell": DROP, "block": DROP}, "another cell or block"),
    ("a longer answer allowed", {"options": OPTIONS | {"num_predict": 384}}, "another decoding"),
    ("the penalty of the extension", {"options": OPTIONS | {"repeat_penalty": 1.1}}, "another decoding"),
    ("another context window", {"options": OPTIONS | {"num_ctx": 8192}}, "another decoding"),
    ("no options", {"options": DROP}, "another decoding"),
    ("another Ollama version", {"engine": f"ollama 0.40.21 qwen3:8b {QWEN['manifest'][:12]}"}, "another engine"),
    ("another tag", {"engine": f"ollama 0.40.16 qwen3:14b {QWEN['manifest'][:12]}"}, "another engine"),
    ("another manifest", {"engine": "ollama 0.40.16 qwen3:8b 000000000000"}, "another engine"),
    ("the engine label of the main study", {"engine": "ollama qwen3:8b"}, "another engine"),
    ("no engine label", {"engine": DROP}, "another engine"),
])
def test_a_row_is_of_this_session_only_if_every_field_agrees(RUN, tmp_path, ROWS, name, change, why):
    sub = atom_rows(ROWS)
    RUN(FakeServer(), "qwen3_8b", sub, tmp_path, limit=3)
    p = tmp_path / "qwen3_8b.jsonl"
    rows = engine.read_rows(p)[0]
    assert len(rows) == 3 and rows[1]["options"] == OPTIONS and rows[1]["engine"] == f"ollama 0.40.16 qwen3:8b {QWEN['manifest'][:12]}"
    other = {k: v for k, v in (rows[1] | change).items() if v is not DROP}
    assert other["request_id"] == rows[1]["request_id"] and other["prompt_hash"] == rows[1]["prompt_hash"]
    assert other != rows[1] and rows[1]["cell"] == "A1" and rows[1]["block"] == "main"
    assert engine.is_ok(other)                              # id, prompt hash and a complete answer: all the old check saw
    before = _rewrite(p, [rows[0], other, rows[2]])
    s = FakeServer()
    with pytest.raises(SystemExit) as e:
        RUN(s, "qwen3_8b", sub, tmp_path)
    assert re.fullmatch(r"STOP: qwen3_8b\.jsonl: 0 unreadable lines, 1 rows of another request file or another run "
                        rf"\(1 {why}[^)]*\); this output cannot be continued", str(e.value)), (name, str(e.value))
    assert s.sent == [] and p.read_bytes() == before and not (tmp_path / "qwen3_8b.sha256").exists()


def test_rows_under_a_registered_manifest_alt_stay_rows_of_the_session(R, READY, tmp_path, ROWS):
    sub, model = atom_rows(ROWS), R.model_of("vistral_7b", READY)
    alt = model["manifest_alt"][0]
    assert R.engine_labels(model, READY) == {f"ollama 0.40.16 vistral-7b-chat-vnsoc {m[:12]}"
                                             for m in (model["manifest"], alt)}
    under_alt = R.pass_gates(model, lambda: FakeServer("vistral_7b", manifest=alt), READY)
    registered = R.pass_gates(model, lambda: FakeServer("vistral_7b"), READY)
    assert under_alt.found["manifest_is"] == "manifest_alt" and registered.found["manifest_is"] == "registered"
    st = R.run(under_alt, tmp_path, rows=sub, server=FakeServer("vistral_7b"), limit=4)
    assert st["sessions"][0]["pins"]["manifest"] == alt and st["manifest_is"] == "manifest_alt"
    s = FakeServer("vistral_7b")
    st = R.run(registered, tmp_path, rows=sub, server=s)     # the same weights under the other registered manifest
    raw = engine.read_rows(tmp_path / "vistral_7b.jsonl")[0]
    assert st["complete"] and len(s.sent) == 5 and [x["pins"]["manifest_is"] for x in st["sessions"]] == [
        "manifest_alt", "registered"]
    assert [r["engine"][-12:] for r in raw] == [alt[:12]] * 4 + [model["manifest"][:12]] * 5
    assert R.engine_labels(R.model_of("qwen3_8b", READY), READY) == {f"ollama 0.40.16 qwen3:8b {QWEN['manifest'][:12]}"}


# review finding 12: the request loop is reached only through the gate sequence
def test_run_sends_nothing_without_the_pass_of_the_gates(R, READY, tmp_path, ROWS, monkeypatch):
    sub, s, out = atom_rows(ROWS), FakeServer(), tmp_path / "out"
    model = R.model_of("qwen3_8b", READY)
    for first in (s, None, model, {"root": READY, "model": model}, object()):
        with pytest.raises(SystemExit, match=r"STOP: run\(\) needs the pass of the gate sequence"):
            R.run(first, out, rows=sub, server=s)
    with pytest.raises(SystemExit, match=r"STOP: run\(\) needs the pass of the gate sequence"):
        R.run(s, model, sub, out, READY)                     # the call of the reviewed runner
    with pytest.raises(SystemExit, match="STOP: a gate pass is made only by the gate sequence"):
        R.GatePass(None, root=READY, model=model, rows=sub)
    with pytest.raises(SystemExit, match="STOP: a gate pass is made only by the gate sequence"):
        R.GatePass(object(), root=READY, model=model, rows=sub)
    # the gate sequence makes no pass where a gate fails: not approved, no record, another GPU, another model
    for root in (make_root(tmp_path, False, name="a", kind="osf"), make_root(tmp_path, True, name="b")):
        with pytest.raises(SystemExit, match="^STOP: "):
            R.pass_gates(R.model_of("qwen3_8b", root), lambda: pytest.fail("a server was contacted"), root)
    with pytest.raises(SystemExit, match="^STOP: qwen3_8b: .*000000000000"):
        R.pass_gates(model, lambda: FakeServer(weights="0" * 64), READY)
    monkeypatch.setattr(R, "gpu_names", lambda: ["Tesla P100-PCIE-16GB"])
    with pytest.raises(SystemExit, match="^STOP: GPU "):
        R.pass_gates(model, lambda: s, READY)
    assert s.sent == [] and not out.exists()
    monkeypatch.setattr(R, "gpu_names", lambda: ["Tesla T4", "Tesla T4"])
    gates = R.pass_gates(model, lambda: s, READY)
    assert [text_of(b) for b in s.sent] == [R.PROBE] and gates.model["key"] == "qwen3_8b" and len(gates.rows) == 2178
    # the pass covers the rows the gates verified, and no other row
    other = dict(sub[0], messages=[{"role": "user", "content": "Một câu hỏi khác."}], prompt_hash="0" * 16)
    for rows in ([other], [*sub, other], [dict(sub[0], request_id="x")], ["text"], [None]):
        with pytest.raises(SystemExit, match="STOP: run\\(\\) was given rows that the gate sequence did not verify"):
            R.run(gates, out, rows=rows, server=s)
    assert len(s.sent) == 1 and not out.exists()
    for kw in ({"limit": 0}, {"limit": -5}, {"max_minutes": 0}, {"max_minutes": -1.0}, {"max_minutes": float("nan")}):
        with pytest.raises(SystemExit, match="STOP: the (limit must be at least 1|time limit must be above 0)"):
            R.run(gates, out, rows=sub, server=s, **kw)
    assert len(s.sent) == 1 and not out.exists()
    st = R.run(gates, out, rows=sub)                         # the server of the pass is the server of the run
    assert st["complete"] and len(s.sent) == 1 + 9


def test_limit_and_time_must_be_above_zero(R, READY, tmp_path, monkeypatch):
    made = _no_server(R, monkeypatch)
    for flag, value in (("--limit", "0"), ("--limit", "-5"), ("--max-minutes", "0"), ("--max-minutes", "-3")):
        with pytest.raises(SystemExit, match=f"STOP: {flag} must be "):
            R.main(["--model", "qwen3_8b", "--out", str(tmp_path / "out"), flag, value], root=READY)
    assert not made and not (tmp_path / "out").exists()


# review finding 11: what a session leaves in the stats file, however it ends
def test_every_session_records_its_plan_record_inputs_and_pins(R, RUN, READY, tmp_path, ROWS):
    sub = atom_rows(ROWS, 2)
    st = RUN(FakeServer(), "qwen3_8b", sub, tmp_path, limit=3)
    rec = engine.file_sha256(READY / "experiments" / "cue" / "plan_filed.json")
    for x in (st, json.loads((tmp_path / "qwen3_8b.stats.json").read_text(encoding="utf-8"))):
        assert x["plan"]["record_sha256"] == rec and x["inputs"] == _sums()
        s0 = x["sessions"][0]
        assert s0["plan"] == {"record_sha256": rec, "kind": "osf", "record": "plan_filed.json"}
        assert s0["inputs"] == _sums() and s0["rows_before"] == 0 and s0["stopped"] == "limit" and s0["ended_at"]
        assert s0["pins"] == {"ollama": "0.40.16", "manifest": QWEN["manifest"], "manifest_is": "registered",
                              "weights": QWEN["weights"], "template_ok": None}
    st = RUN(FakeServer(), "qwen3_8b", sub, tmp_path)
    assert [x["plan"]["record_sha256"] for x in st["sessions"]] == [rec, rec] and st["sessions"][1]["rows_before"] == 3


def test_a_changed_plan_record_does_not_continue_a_session(R, tmp_path, ROWS):
    root, sub, out = _ready(tmp_path), atom_rows(ROWS, 2), tmp_path / "out"
    model = R.model_of("qwen3_8b", root)
    first = R.pass_gates(model, lambda: FakeServer(), root)
    R.run(first, out, rows=sub, server=FakeServer(), limit=3)
    before = (out / "qwen3_8b.stats.json").read_bytes()
    _record(root, full_record(root, url="https://osf.io/zzzzz"))        # a valid record, but not the one of the start
    second = R.pass_gates(model, lambda: FakeServer(), root)
    assert second.plan["record_sha256"] != first.plan["record_sha256"]
    s = FakeServer()
    with pytest.raises(SystemExit, match="STOP: qwen3_8b.stats.json: the plan record now has SHA-256 "
                                         f"{second.plan['record_sha256'][:12]}, the first session read "
                                         f"{first.plan['record_sha256'][:12]}.* --accept-new-plan-record"):
        R.run(second, out, rows=sub, server=s)
    assert s.sent == [] and (out / "qwen3_8b.stats.json").read_bytes() == before
    st = R.run(second, out, rows=sub, server=s, accept_new_record=True)          # the author's decision, on record
    assert st["complete"] and len(s.sent) == 15 and st["plan"]["record_sha256"] == second.plan["record_sha256"]
    assert [x["plan"]["record_sha256"] for x in st["sessions"]] == [first.plan["record_sha256"],
                                                                    second.plan["record_sha256"]]
    # a third session under the second record: the first session's record still decides
    with pytest.raises(SystemExit, match="the first session read"):
        R.run(second, out, rows=sub, server=s)
    assert R.run(first, out, rows=sub, server=s)["sessions"][2]["sent"] == 0     # the record of the start: accepted


def test_a_session_that_is_interrupted_or_killed_leaves_a_closed_entry(R, RUN, tmp_path, ROWS):
    sub = atom_rows(ROWS, 2)
    s = FakeServer(behave=lambda b, n: "interrupt" if n == 4 else None)
    with pytest.raises(KeyboardInterrupt):
        RUN(s, "qwen3_8b", sub, tmp_path)
    sp = tmp_path / "qwen3_8b.stats.json"
    d = json.loads(sp.read_text(encoding="utf-8"))
    assert d["ok"] == 3 and d["left"] == 15 and d["sessions"][0]["sent"] == 3    # written in the `finally` of run
    assert d["sessions"][0]["stopped"] == "interrupted: KeyboardInterrupt" and d["sessions"][0]["ended_at"]
    with pytest.raises(SystemExit, match="terminated by a signal"):              # what the SIGTERM handler raises
        R._on_terminate(15, None)
    src = (ROOT / "experiments" / "cue" / "run_cue.py").read_text(encoding="utf-8")
    assert src.rstrip().endswith("signal.signal(signal.SIGTERM, _on_terminate)\n    sys.exit(main())")
    # a process that was killed outright: the entry of its session has no end and counters up to 24 requests old
    d["sessions"][0] |= {"ended_at": None, "stopped": None, "sent": 0}
    sp.write_text(json.dumps(d), encoding="utf-8")
    st = RUN(FakeServer(), "qwen3_8b", sub, tmp_path, limit=2)
    assert st["sessions"][0]["stopped"] == "no end recorded: the process was killed"
    assert st["sessions"][0]["rows_written"] == 3 and st["sessions"][0]["ended_at"] is None
    assert st["sessions"][1]["rows_before"] == 3 and st["sessions"][1]["sent"] == 2 and st["ok"] == 5


def test_a_stats_file_that_cannot_be_read_is_not_written_over(RUN, tmp_path, ROWS):
    sub = atom_rows(ROWS)
    st = RUN(FakeServer(), "qwen3_8b", sub, tmp_path, limit=2)
    sp, first = tmp_path / "qwen3_8b.stats.json", st["first_request_at"]
    for text in ('{"first_request_at": "20', "[1, 2]", '{"sessions": "x"}', '{"sessions": [1]}'):
        sp.write_text(text, encoding="utf-8")
        s = FakeServer()
        with pytest.raises(SystemExit, match="STOP: qwen3_8b.stats.json: not (readable as JSON|a stats file)"
                                             ".*this output cannot be continued"):
            RUN(s, "qwen3_8b", sub, tmp_path)
        assert s.sent == [] and sp.read_text(encoding="utf-8") == text
    assert first is not None and len(engine.read_rows(tmp_path / "qwen3_8b.jsonl")[0]) == 2


# ------------------------------------------------------------------ first_request_at
def test_first_request_at_is_written_before_the_request_and_kept(R, RUN, tmp_path, ROWS, monkeypatch):
    sub = atom_rows(ROWS)
    RUN(FakeServer(), "qwen3_8b", [], tmp_path / "warm")    # the gate pass is made before the clock is replaced
    clock = iter(f"2027-01-05T02:{m:02d}:00+00:00" for m in range(60))
    monkeypatch.setattr(R, "now_iso", lambda: next(clock))
    sp, seen_on_disk = tmp_path / "qwen3_8b.stats.json", []

    def behave(b, n):
        seen_on_disk.append(json.loads(sp.read_text(encoding="utf-8"))["first_request_at"] if sp.exists() else None)

    st = RUN(FakeServer(behave=behave), "qwen3_8b", sub, tmp_path, limit=2)
    t1 = st["first_request_at"]
    assert t1 == "2027-01-05T02:01:00+00:00" and seen_on_disk == [t1, t1]        # on disk before the request left
    assert st["sessions"][0]["started_at"] == "2027-01-05T02:00:00+00:00" < t1 < st["sessions"][0]["ended_at"]
    st = RUN(FakeServer(), "qwen3_8b", sub, tmp_path)
    assert st["first_request_at"] == t1 and len(st["sessions"]) == 2 and st["complete"]
    assert json.loads(sp.read_text(encoding="utf-8"))["first_request_at"] == t1 and "first_request_at_note" not in st
    # a session that sends nothing records no time
    assert json.loads((tmp_path / "warm" / "qwen3_8b.stats.json").read_text(encoding="utf-8"))["first_request_at"] is None


def test_the_platform_line_can_never_stop_a_run(R, RUN, tmp_path, ROWS, monkeypatch):
    """Seen on the laptop on 24 December 2026: platform.platform() of Python 3.12 (a WMI query on Windows) raised
    ValueError in 1 process of 25, between the "to run" line and the first request. The stats line must not depend
    on it: Windows is named without that call, and anywhere else a failure becomes a note."""
    calls = []

    def broken(*a, **k):
        calls.append(1)
        raise ValueError("invalid literal for int() with base 10: 'ProductType=1'")

    monkeypatch.setattr(R.platform, "platform", broken)
    st = RUN(FakeServer(), "qwen3_8b", atom_rows(ROWS), tmp_path)
    assert st["complete"] and st["ok"] == 9 and isinstance(st["platform"], str) and st["platform"]
    if sys.platform == "win32":
        assert calls == [] and st["platform"].startswith("Windows-")
    else:
        assert calls == [1] and "ValueError" in st["platform"]                  # asked once per run, not per request
    monkeypatch.setattr(R.sys, "getwindowsversion", broken, raising=False)      # whatever fails, the line is a note
    assert "ValueError" in R.platform_name()


def test_first_request_at_is_never_invented(RUN, tmp_path, ROWS):
    sub = atom_rows(ROWS)
    RUN(FakeServer(), "qwen3_8b", sub, tmp_path, limit=3)
    (tmp_path / "qwen3_8b.stats.json").unlink()             # rows came back from an earlier session, the stats did not
    st = RUN(FakeServer(), "qwen3_8b", sub, tmp_path)
    assert st["complete"] and st["first_request_at"] is None and "unknown" in st["first_request_at_note"]


# ------------------------------------------------------------------ nothing of an answer leaves the raw file
def test_no_answer_text_in_stdout_stats_or_check_file(R, tmp_path, ROWS, monkeypatch, capsys):
    root = _ready(tmp_path)
    s = FakeServer(behave=lambda b, n: "cut" if n == 3 else "error" if n == 5 else "raise" if n == 7 else None)
    monkeypatch.setattr(R, "Server", lambda url: s)
    out = tmp_path / "out"
    assert R.main(["--model", "qwen3_8b", "--out", str(out), "--check"], root=root) == 0
    assert R.main(["--model", "qwen3_8b", "--out", str(out), "--limit", "30"], root=root) == 3
    printed = capsys.readouterr()
    files = {p.name: p.read_text(encoding="utf-8") for p in out.iterdir()}
    assert sorted(files) == ["qwen3_8b.check.json", "qwen3_8b.jsonl", "qwen3_8b.stats.json"]
    for secret in (ANSWER, "ĐÁP ÁN", "dở", "boom", "server down"):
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
    assert d["pins"]["manifest_is"] == "manifest_alt" and d["pins"]["template_ok"] is True and d["inputs"] == _sums()
    assert d["tokens_per_s"] == 7.0 and d["gpu_ok"] and d["on_gpu"] and d["requests"] == 2178
    assert d["hours_if_every_answer_is_cut"] == round(2178 * 128 / 7.0 / 3600, 2)
    assert ANSWER not in capsys.readouterr().out and ANSWER not in json.dumps(d, ensure_ascii=False)
    with pytest.raises(SystemExit, match="STOP: .*sentences_approved"):          # the same folder, without --check
        R.main(["--model", "vistral_7b", "--out", str(out)], root=root)
    assert len(s.sent) == 1


def test_gate_status_never_says_ok_for_a_value_it_did_not_compare(R, tmp_path):
    sums = _sums()
    ready = _ready(tmp_path, "ready")
    assert R.gate_status(ready) == {"approved": "ok", "plan": "ok", "plan_label_if_run_now": "prespecified",
                                    "plan_inputs": "ok"}
    assert R.gate_status(_ready(tmp_path, "commit", kind="commit"))["plan_label_if_run_now"] == "exploratory_plan"
    # the record of the reviewed test: a deposit and a time, no hash at all. It was reported "plan_inputs: ok".
    bare = make_root(tmp_path, True, OSF_PLAN, name="bare")
    st = R.gate_status(bare)
    assert st["plan_inputs"] == "not listed: requests_v1.jsonl, px_cues.jsonl, config_sha256"
    assert st["plan"].startswith("STOP: ") and "plan_label_if_run_now" not in st and st["approved"] == "ok"
    part = make_root(tmp_path, True, OSF_PLAN | {"inputs": sums}, name="part")
    assert R.gate_status(part)["plan_inputs"] == "not listed: config_sha256"
    wrong = make_root(tmp_path, True, OSF_PLAN | {"requests_sha256": "0" * 64}, name="wrong")
    assert R.gate_status(wrong)["plan_inputs"].startswith("STOP: request file: requests_v1.jsonl: SHA-256")
    conf = make_root(tmp_path, True, name="conf", kind="osf", config_sha256="0" * 64)
    assert R.gate_status(conf)["plan_inputs"].startswith("STOP: plan record: configs/cuespec.yaml: SHA-256")
    none = make_root(tmp_path, True, name="none")
    assert set(R.gate_status(none)) == {"approved", "plan"}                      # no record: nothing to compare
    assert R.binding_status({"record": "plan_filed.json"}, ready).startswith("not listed: ")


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


# ------------------------------------------------------------------ review finding 9: the real Server class over HTTP
class LocalOllama:
    """A small HTTP server on 127.0.0.1 that answers the Ollama routes the runner uses with fixed strings, so that
    the real `Server` class (the `requests` calls, the paths, the bodies) is exercised. `behave(body, n)` may name
    another reply for the n-th /api/chat call: 'http500' (an error reply), 'html' (a reply that is not JSON), 'list'
    (JSON that is not an object) or 'drop' (the connection is closed without any reply)."""

    def __init__(self, key: str = "qwen3_8b"):
        pin = engine.pin(key, ROOT)
        self.pin, self.vram, self.behave = pin, 1.0, lambda b, n: None
        self.spec = json.loads((ROOT / pin["create_from"]).read_text(encoding="utf-8")) if pin.get("create_from") else {}
        self.calls, self.held, self.loaded, self.chats = [], [], [], 0
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):                     # nothing on stderr
                pass

            def reply(self, code: int, obj, raw: bytes | None = None):
                data = raw if raw is not None else json.dumps(obj, ensure_ascii=False).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                outer.calls.append(("GET", self.path, None))
                if self.path == "/api/version":
                    self.reply(200, {"version": engine.engine_config(ROOT)["ollama_version"]})
                elif self.path == "/api/tags":
                    self.reply(200, {"models": [{"name": n, "digest": pin["manifest"], "details": {"family": "x"}}
                                                for n in outer.held]})
                elif self.path == "/api/ps":
                    self.reply(200, {"models": [{"name": n, "size": 1000, "size_vram": int(1000 * outer.vram)}
                                                for n in outer.loaded]})
                else:
                    self.reply(404, {"error": "not found"})

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                outer.calls.append(("POST", self.path, body))
                if self.path == "/api/pull":
                    if not pin.get("create_from"):
                        outer.held.append(body["model"])
                    self.reply(200, {"status": "success"})
                elif self.path == "/api/create":
                    outer.held.append(body["model"] + ":latest")           # as Ollama lists a tag it has built
                    self.reply(200, {"status": "success"})
                elif self.path == "/api/show":
                    self.reply(200, {"modelfile": f"# Modelfile\nFROM /root/.ollama/models/blobs/sha256-{pin['weights']}\n",
                                     "template": outer.spec.get("template", "{{ .Prompt }}")})
                elif self.path == "/api/chat":
                    outer.chats += 1
                    how = outer.behave(body, outer.chats)
                    if how == "drop":
                        return                              # no status line, no body: the client gets no HTTP reply
                    if how == "http500":
                        return self.reply(500, {"error": "boom"})
                    if how == "html":
                        return self.reply(200, None, b"<html>gateway</html>")
                    if how == "list":
                        return self.reply(200, [1, 2])
                    outer.loaded = [n for n in outer.held if n.split(":latest")[0] == body["model"] or n == body["model"]]
                    self.reply(200, {"message": {"content": ANSWER}, "eval_count": 7, "eval_duration": 10 ** 9,
                                     "prompt_eval_count": 30, "done_reason": "stop", "load_duration": 2 * 10 ** 9,
                                     "logprobs": [{"token": "5", "logprob": -0.1}]})
                else:
                    self.reply(404, {"error": f"no route {self.path}"})

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=10)

    def routes(self) -> list[tuple[str, str]]:
        return [(m, p) for m, p, _ in self.calls]

    def bodies(self, path: str) -> list[dict]:
        return [b for _, p, b in self.calls if p == path]


def _local(monkeypatch):
    for name in ("NO_PROXY", "no_proxy"):                   # `requests` must not send 127.0.0.1 through a proxy
        monkeypatch.setenv(name, "127.0.0.1,localhost")


def test_real_server_class_against_a_local_http_server(R, tmp_path, ROWS, monkeypatch):
    _local(monkeypatch)
    root, out = _ready(tmp_path), tmp_path / "out"
    model = R.model_of("vistral_7b", root)
    tag, probe_body = model["tag"], engine.chat_body(
        {"messages": [{"role": "user", "content": R.PROBE}], "sampling": {"temperature": 0.0, "max_tokens": 128, "seed": 0},
         "num_ctx": 4096}, model["tag"], 4096, None)
    with LocalOllama("vistral_7b") as web:
        argv = ["--model", "vistral_7b", "--url", web.url + "/", "--out", str(out)]
        with pytest.raises(SystemExit, match=f"STOP: the server has no model {tag}; add --pull"):
            R.main([*argv, "--check"], root=root)
        assert web.routes() == [("GET", "/api/version"), ("GET", "/api/tags")]
        # --pull --check: the base tag is pulled, the registered tag is built from its spec, then one general prompt
        assert R.main([*argv, "--pull", "--check"], root=root) == 0
        assert web.routes()[2:] == [("POST", "/api/pull"), ("POST", "/api/create"), ("GET", "/api/version"),
                                    ("GET", "/api/tags"), ("POST", "/api/show"), ("POST", "/api/chat"), ("GET", "/api/ps")]
        assert web.bodies("/api/pull") == [{"model": model["base_tag"], "stream": False}]
        assert web.bodies("/api/create") == [json.loads((ROOT / model["create_from"]).read_text(encoding="utf-8"))]
        assert web.bodies("/api/show") == [{"model": tag}] and web.bodies("/api/chat") == [probe_body]
        d = json.loads((out / "vistral_7b.check.json").read_text(encoding="utf-8"))
        assert d["vram_share"] == 1.0 and d["on_gpu"] and d["tokens_per_s"] == 7.0 and d["load_s"] == 2.0
        assert d["pins"] == {"ollama": "0.40.16", "manifest": model["manifest"], "manifest_is": "registered",
                             "weights": model["weights"], "template_ok": True}
        # a study run of three requests through the same class
        assert R.main([*argv, "--limit", "3"], root=root) == 3
        reqs = rc.requests_for(ROWS, "vistral_7b", ROOT)
        assert web.bodies("/api/chat")[1:] == [probe_body] + [engine.chat_body(r, tag, 4096, None) for r in reqs[:3]]
        assert not any(p == "/api/generate" for _, p in web.routes())
        raw = engine.read_rows(out / "vistral_7b.jsonl")[0]
        assert [r["request_id"] for r in raw] == [r["request_id"] for r in reqs[:3]]
        assert all(r["outputs"] == [ANSWER] and r["done_reason"] == ["stop"] and r["tokens_out"] == [7]
                   and r["tokens_in"] == 30 and r["token_logprobs"] == [[["5", -0.1]]] for r in raw)
        st = json.loads((out / "vistral_7b.stats.json").read_text(encoding="utf-8"))
        assert st["ok"] == 3 and st["probe"]["vram_share"] == 1.0 and st["sessions"][0]["vram_share"] == 1.0
        # the model is half on the GPU: gate (e) stops the next session before any study request
        web.vram, n = 0.5, len(web.bodies("/api/chat"))
        with pytest.raises(SystemExit, match="STOP: vistral_7b: share of the model on the GPU is 0.5, must be 1.0"):
            R.main(argv, root=root)
        assert web.bodies("/api/chat")[n:] == [probe_body]
        web.vram = 1.0
        # the kinds of reply of /api/chat: an HTTP reply always comes back as a dict, no reply raises
        srv, b = R.Server(web.url), engine.chat_body(reqs[0], tag, 4096, None)
        for how, want in (("http500", "HTTP 500: "), ("html", "HTTP 200: the reply is not JSON"),
                          ("list", "HTTP 200: the reply is not a JSON object")):
            web.behave = lambda body, k, how=how: how
            assert srv.chat(b)["error"].startswith(want)
        web.behave = lambda body, k: "drop"
        with pytest.raises(Exception) as e:
            srv.chat(b)
        assert not isinstance(e.value, SystemExit) and "Connection" in type(e.value).__name__
        assert srv.share("qwen3:8b") is None and srv.share(tag) == 1.0
        # and in a run: one lost connection, two error replies, then the answer: three tries, and the lost one is none
        sub = atom_rows(ROWS)
        shaky, seen_n = sub[3]["messages"][0]["content"], []            # PC: no other row of the atom has this prompt
        rid = rc.requests_for(sub, "vistral_7b", ROOT)[3]["request_id"]

        def behave(body, k):
            if text_of(body) == shaky:
                seen_n.append(k)
                return {1: "drop", 2: "http500", 3: "http500"}.get(len(seen_n))
        web.behave = behave
        gates = R.pass_gates(model, lambda: R.Server(web.url), root)
        st = R.run(gates, tmp_path / "out2", rows=sub)
        mine = [r for r in engine.read_rows(tmp_path / "out2" / "vistral_7b.jsonl")[0] if r["request_id"] == rid]
        assert [str(r["error"])[:9] for r in mine] == ["no reply:", "HTTP 500:", "HTTP 500:", "None"]
        assert st["complete"] and st["gave_up"] == [] and st["sessions"][0]["no_reply"] == 1
        assert st["sessions"][0]["errors"] == 3 and "boom" in mine[1]["error"]
    with pytest.raises(Exception) as e:                     # the server is gone: no HTTP reply at all
        R.Server(web.url).chat(b, timeout=10)
    assert not isinstance(e.value, SystemExit)


def test_real_server_class_pulls_a_plain_tag_and_reports_errors_as_stop(R, tmp_path, monkeypatch):
    _local(monkeypatch)
    root = _ready(tmp_path)
    model = R.model_of("qwen3_8b", root)
    with LocalOllama("qwen3_8b") as web:
        srv = R.Server(web.url)
        srv.pull(model, root)
        assert web.calls == [("POST", "/api/pull", {"model": "qwen3:8b", "stream": False})]
        assert srv.version() == "0.40.16" and srv.info("qwen3:8b")["weights"] == model["weights"]
        assert srv.info("qwen3:8b")["manifest"] == model["manifest"] and srv.share("qwen3:8b") is None
        with pytest.raises(SystemExit, match="STOP: /api/absent: "):
            srv._post("/api/absent", {}, 10)
        gates = R.pass_gates(model, lambda: srv, root)
        assert gates.found["manifest_is"] == "registered" and gates.probe["vram_share"] == 1.0
        assert web.bodies("/api/chat")[0]["think"] is False and len(web.bodies("/api/chat")) == 1


# ------------------------------------------------------------------ kernel template
KERNEL = ROOT / "kaggle" / "cue_kernel.py"
PLACEHOLDERS = ("__SUMS_SHA256__", "__BUNDLE_SHA256__", "__GIT_COMMIT__", "__MAX_MIN__", "__MODE__")


def kernel(tmp_path: Path, mode: str):
    src = KERNEL.read_text(encoding="utf-8")
    for k, v in zip(PLACEHOLDERS, ("s" * 64, "b" * 64, "c" * 40, "40.0", mode)):
        src = src.replace(f'"{k}"', f'"{v}"')
    return _load("kaggle/cue_kernel.py", f"cue_kernel_{mode}", src, tmp_path)


def test_kernel_template_placeholders_and_rules(R):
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
              and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ("MODELS_0", "MODELS_1", "RUNNER", "OTHER_RUN")}
    assert consts == {"MODELS_0": ["qwen3_8b", "sailor2_8b"], "MODELS_1": ["vistral_7b"],
                      "RUNNER": "experiments/cue/run_cue.py", "OTHER_RUN": R.OTHER_RUN}
    assert consts["MODELS_0"] + consts["MODELS_1"] == list(rc.config(ROOT)["models"])
    # the kernel never opens a raw output row: it reads the runner's stats and check files, nothing with answer text
    for never in ('"outputs"', "raw_output", "print(text", "json.loads(ln", ".jsonl\").read", "token_logprobs"):
        assert never not in src
    # the study form of the runner command is built in one place only
    assert src.count('"--max-minutes"') == 1 and src.count("run_model(") == 2 and src.count("runner_cmd(") == 3
    # the kernel never passes the author's flag for a changed plan record
    assert "accept-new-plan-record" not in src
    # review finding 6: the exit code of the kernel is the one `entry` returns
    assert src.rstrip().endswith('if __name__ == "__main__":\n    sys.exit(entry())')


def test_kernel_keeps_the_guard_functions_of_the_smoke_kernel():
    def defs(path):
        return {n.name: ast.dump(n) for n in ast.parse(path.read_text(encoding="utf-8")).body
                if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    smoke, cue = defs(ROOT / "kaggle" / "smoke_t4.py"), defs(KERNEL)
    for name in ("minutes", "left", "budget", "tick", "note", "step", "sh", "sha256_file", "env_info", "short",
                 "find_bundle", "ensure_zstd", "install_ollama", "Server", "crash_summary"):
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
    monkeypatch.setattr(K, "call", lambda *a, **k: pytest.fail("the runner was called"))
    with pytest.raises(RuntimeError, match="no study run"):
        K.run_model(_Srv(), "qwen3_8b")
    done = []
    monkeypatch.setattr(K, "step", lambda name, fn, store=None: done.append(name) or {"ok": True})
    monkeypatch.setattr(K, "save", lambda: None)
    K.lane(_Srv(), ["qwen3_8b", "sailor2_8b"], {"qwen3_8b": "qwen3:8b", "sailor2_8b": "sailor2:8b"})
    assert done == ["check", "check"] and all("run" not in v for v in K.REPORT["models"].values())
    assert "counts" not in K.REPORT


def test_kernel_in_run_mode_checks_first_and_leaves_the_gates_to_the_runner(tmp_path, monkeypatch):
    K = kernel(tmp_path, "run")
    cmd = K.runner_cmd("run", "vistral_7b", _Srv(), tmp_path, 12.34)
    assert cmd[-2:] == ["--max-minutes", "12.3"] and "--check" not in cmd and "--pull" not in cmd
    assert K.runner_cmd("check", "vistral_7b", _Srv(), tmp_path)[-1] == "--check"
    with pytest.raises(RuntimeError):
        K.runner_cmd("run", "vistral_7b", _Srv(), tmp_path)           # no time budget, no run
    done = []
    monkeypatch.setattr(K, "save", lambda: None)
    monkeypatch.setattr(K, "OUT", tmp_path / "out")
    monkeypatch.setattr(K, "step", lambda name, fn, store=None: done.append(name) or (None if len(done) == 1 else {"x": 1}))
    K.lane(_Srv(), ["qwen3_8b", "sailor2_8b"], {"qwen3_8b": "qwen3:8b", "sailor2_8b": "sailor2:8b"})
    assert done == ["check", "check", "run"]                 # a failed check skips the run of that model only
    assert K.REPORT["models"]["qwen3_8b"]["run"] == {"ok": False, "skipped": "the check failed"}


# review finding 9 (mutant K3): a kernel rendered with another mode does nothing at all
def test_kernel_with_an_unknown_mode_runs_no_step(tmp_path, monkeypatch):
    for mode in ("study", "", "RUN", "check "):
        K = kernel(tmp_path, mode)
        monkeypatch.setattr(K, "OUT", tmp_path / f"out_{len(mode)}_{mode.strip() or 'none'}")
        for name in ("env_info", "find_bundle", "install_ollama", "call", "restore", "Server"):
            monkeypatch.setattr(K, name, lambda *a, name=name, **k: pytest.fail(f"{name} was called in mode {mode!r}"))
        assert K.entry() == 1
        rep = json.loads((K.OUT / "session.json").read_text(encoding="utf-8"))
        assert rep["fatal"] == f"RuntimeError: unknown mode {mode!r}" and rep["steps"] == {} and rep["models"] == {}
        assert rep["exit_code"] == 1 and rep["exit_reason"] == "fatal error" and rep["ended_at"] and rep["started_at"]
        assert [p.name for p in K.OUT.iterdir()] == ["session.json"]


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


# review finding 9 (mutant K9): a runner that outlives its time is ended, and the call comes back
def test_kernel_ends_a_runner_that_outlives_its_time(tmp_path, monkeypatch):
    K = kernel(tmp_path, "run")
    assert K.MIN_KILL_S == 60.0 and K.GRACE_S == 20.0       # the values of a real session
    monkeypatch.setattr(K, "TMP", tmp_path / "private")
    # The runner must have started (handler set, progress line printed) before it is asked to end, also on a loaded
    # machine: the wait is taken from the time a Python process needs to start here and now.
    t = time.time()
    subprocess.run([sys.executable, "-c", "import pathlib, signal, sys, time"], check=True)
    wait = max(1.5, 5 * (time.time() - t) + 1.0)
    monkeypatch.setattr(K, "MIN_KILL_S", wait)
    monkeypatch.setattr(K, "GRACE_S", 3.0)
    mark, fake = tmp_path / "ended.txt", tmp_path / "slow_runner.py"
    fake.write_text("import pathlib, signal, sys, time\n"
                    "def bye(*a):\n"
                    "    pathlib.Path(sys.argv[1]).write_text('stats written', encoding='utf-8')\n"
                    "    sys.exit(3)\n"
                    "signal.signal(signal.SIGTERM, bye)\n"
                    "print('[qwen3_8b] 25/100 · 0.60 s/request', flush=True)\n"
                    f"time.sleep({wait + 60:.0f})\n", encoding="utf-8")
    t = time.time()
    r = K.call([sys.executable, str(fake), str(mark)], "slow", 0.2)      # asked: 0.2 s; never sooner than MIN_KILL_S
    took = time.time() - t
    assert r == {"exit": "timeout", "last_progress": "[qwen3_8b] 25/100 · 0.60 s/request"}
    assert wait - 0.1 <= took < wait + 30, (wait, took)     # not before MIN_KILL_S, and long before the runner's own end
    # SIGTERM lets the runner leave through its handler (run_cue.py then writes its stats); Windows has no SIGTERM
    assert mark.exists() == (sys.platform != "win32")
    # a runner that ends in time is not touched, and its timer is cancelled
    fake.write_text("print('[qwen3_8b] 9/9 · 0.10 s/request')\n", encoding="utf-8")
    before = threading.active_count()
    assert K.call([sys.executable, str(fake)], "quick", 0.2) == {"exit": 0, "last_progress": "[qwen3_8b] 9/9 · 0.10 s/request"}
    for _ in range(100):
        if threading.active_count() <= before:
            break
        time.sleep(0.1)
    assert threading.active_count() <= before


# review finding 9 (mutant K4): no study run is started with less than five minutes left after the reserve
def test_kernel_does_not_start_a_run_with_little_time_left(tmp_path, monkeypatch):
    K = kernel(tmp_path, "run")
    monkeypatch.setattr(K, "OUT", tmp_path / "out")
    assert (K.RESERVE_MIN, K.MIN_RUN_MIN) == (8.0, 5.0)
    calls, now = [], [40.0]
    monkeypatch.setattr(K, "left", lambda: now[0])
    monkeypatch.setattr(K, "call", lambda cmd, tag, timeout: calls.append((cmd[cmd.index("--max-minutes") + 1], timeout))
                        or {"exit": 3, "last_progress": ""})
    for minutes_left, want in ((40.0, ("32.0", 2220.0)), (14.0, ("6.0", 660.0)), (13.0, ("5.0", 600.0))):
        now[0] = minutes_left
        assert K.run_model(_Srv(), "qwen3_8b")["exit"] == 3 and calls.pop() == want
    for minutes_left in (12.9, 8.0, 4.0):
        now[0] = minutes_left
        with pytest.raises(TimeoutError, match=f"{minutes_left:.1f} min left: not started; the next session continues"):
            K.run_model(_Srv(), "qwen3_8b")
    now[0] = 2.0
    with pytest.raises(TimeoutError, match="time budget"):
        K.run_model(_Srv(), "qwen3_8b")
    assert calls == []
    # in the lane the same guard is a skipped run with a time-limit note, not a failed step
    monkeypatch.setattr(K, "check_model", lambda srv, key: {"gpu_ok": True})
    now[0] = 12.0
    K.lane(_Srv(), ["qwen3_8b"], {"qwen3_8b": "qwen3:8b"})
    rec = K.REPORT["models"]["qwen3_8b"]
    assert rec["check"]["ok"] and rec["run"] == {"ok": False, "skipped": "time limit"} and "12.0 min left" in rec["time_limit"]
    now[0] = 2.0
    K.lane(_Srv(), ["sailor2_8b"], {"sailor2_8b": "sailor2:8b"})
    assert set(K.REPORT["models"]["sailor2_8b"]) == {"time_limit"} and K.REPORT["errors"] == [] and calls == []
    assert K.ended_by_time("qwen3_8b") and K.ended_by_time("sailor2_8b") and not K.ended_by_time("vistral_7b")


# review finding 10: no path with the name of the Kaggle account in the report
class _Glob:
    """`glob` for a kernel under test: '/kaggle/input' is a folder of the test."""

    def __init__(self, fake: Path):
        import glob as real

        self.real, self.fake = real, str(fake).replace("\\", "/")

    def glob(self, pattern: str, recursive: bool = False) -> list[str]:
        assert pattern.startswith("/kaggle/input")
        return [p.replace("\\", "/") for p in self.real.glob(self.fake + pattern[len("/kaggle/input"):], recursive=recursive)]


def _input_tree(tmp_path: Path, K, monkeypatch, form: str, extra: bool = False) -> Path:
    """A stand-in for /kaggle/input/datasets/<account>/vnsoc-bundle/ that holds a two-file bundle."""
    files = {"src/vnsoc/run/engine.py": b"x = 1\n", "configs/models.yaml": b"a: 1\n"}
    sums = kt.sums_text(files).encode("utf-8")
    inp = tmp_path / f"input_{form}_{extra}"
    home = inp / "datasets" / "account-of-the-author" / "vnsoc-bundle"
    home.mkdir(parents=True)
    if form == "archive":
        (home / "vnsoc_bundle.tgz").write_bytes(kt.pack(files))
    else:
        for name, data in (files | {"SHA256SUMS": sums}).items():
            (home / name).parent.mkdir(parents=True, exist_ok=True)
            (home / name).write_bytes(data)
    if extra:
        (home / "notes.txt").write_bytes(b"x\n")
    monkeypatch.setattr(K, "glob", _Glob(inp))
    monkeypatch.setattr(K, "SUMS_SHA256", hashlib.sha256(sums).hexdigest())
    monkeypatch.setattr(K, "BUNDLE", tmp_path / f"bundle_{form}_{extra}")
    monkeypatch.setattr(K, "OUT", tmp_path / f"out_{form}_{extra}")
    monkeypatch.setattr(sys, "path", list(sys.path))        # find_bundle puts the bundle's src first
    monkeypatch.setenv("VNSOC_ROOT", os.environ.get("VNSOC_ROOT", ""))
    return inp


def test_kernel_report_names_no_kaggle_account(tmp_path, monkeypatch):
    K = kernel(tmp_path, "check")
    assert K.short("/kaggle/input/datasets/account-of-the-author/vnsoc-bundle/vnsoc_bundle.tgz") == "vnsoc-bundle/vnsoc_bundle.tgz"
    assert K.short("/kaggle/input/vnsoc-cue-t4/out/qwen3_8b.jsonl") == "out/qwen3_8b.jsonl"
    assert K.short(Path("a") / "b" / "c.txt") == "b/c.txt" and K.short("c.txt") == "c.txt"
    for form in ("archive", "unpacked"):
        _input_tree(tmp_path, K, monkeypatch, form)
        info = K.step("bundle", K.find_bundle)
        assert info["form"] == form and info["sums_ok"] and info["files"] == 2 and info["changed"] == info["extra"] == []
        assert info["inputs"] == (["vnsoc-bundle/vnsoc_bundle.tgz"] if form == "archive" else
                                  ["configs/models.yaml", "run/engine.py", "vnsoc-bundle/SHA256SUMS"])
        assert info["n_inputs"] == len(info["inputs"])
        text = (K.OUT / "session.json").read_text(encoding="utf-8")
        assert "account-of-the-author" not in text and '"bundle"' in text
    # a bundle that Kaggle changed: the refusal names the files the same way
    _input_tree(tmp_path, K, monkeypatch, "unpacked", extra=True)
    assert K.step("bundle", K.find_bundle) is None
    text = (K.OUT / "session.json").read_text(encoding="utf-8")
    rec = json.loads(text)["steps"]["bundle"]
    assert rec["error"].startswith("RuntimeError: bundle hash mismatch: sums_ok=True changed=[] extra=['notes.txt']")
    assert "vnsoc-bundle/notes.txt" in rec["error"] and "account-of-the-author" not in text
    # no bundle at all
    empty = tmp_path / "input_none" / "datasets" / "account-of-the-author" / "other"
    empty.mkdir(parents=True)
    (empty / "a.txt").write_bytes(b"x")
    monkeypatch.setattr(K, "glob", _Glob(tmp_path / "input_none"))
    with pytest.raises(RuntimeError, match=r"bundle not found under /kaggle/input \(1 files\): \['other/a.txt'\]"):
        K.find_bundle()
    # second line of defence: a path under /kaggle/input that reaches a message keeps its file name only
    assert K.scrub("open /kaggle/input/datasets/account-of-the-author/vnsoc-bundle/vnsoc_bundle.tgz: bad") == \
        "open /kaggle/input/.../vnsoc_bundle.tgz: bad"
    assert K.scrub('"/kaggle/input/datasets/account-of-the-author"') == '"/kaggle/input/..."'
    assert K.scrub("/kaggle/working/out/session.json /tmp/bundle/x") == "/kaggle/working/out/session.json /tmp/bundle/x"
    K.REPORT["steps"]["x"] = {"error": "ReadError: /kaggle/input/datasets/account-of-the-author/vnsoc-bundle/vnsoc_bundle.tgz"}
    K.save()
    text = (K.OUT / "session.json").read_text(encoding="utf-8")
    assert "account-of-the-author" not in text and "/kaggle/input/.../vnsoc_bundle.tgz" in text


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
    assert info["qwen3_8b"]["from"] == "state/qwen3_8b.jsonl" and info["qwen3_8b"]["of_this_runner"] is False
    assert "someone" not in json.dumps(info)                 # review finding 10: the account folder is not recorded
    assert json.loads((out / "qwen3_8b.stats.json").read_text())["first_request_at"] == "t"
    assert info["vistral_7b"]["stats_file"] is False and info["sailor2_8b"] == {"kept": "already in the output folder"}
    assert K.restore(["qwen3_8b"], str(tmp_path / "nothing"), tmp_path / "out2") == {}


# review finding 13: an output of this runner is preferred to a longer file that is not one
def test_kernel_prefers_an_output_of_this_runner_and_falls_back_after_a_refusal(R, RUN, tmp_path, ROWS, monkeypatch):
    K = kernel(tmp_path, "run")
    inp, out = tmp_path / "input", tmp_path / "out"
    mine, other, third = inp / "vnsoc-cue-t4" / "out", inp / "datasets" / "someone" / "state", inp / "older" / "out"
    RUN(FakeServer(), "qwen3_8b", atom_rows(ROWS, 2), mine, limit=9)              # nine real rows with their stats
    other.mkdir(parents=True)
    (other / "qwen3_8b.jsonl").write_text('{"request_id": "a"}\n' * 50, encoding="utf-8")       # the review's case
    assert K.of_runner(mine / "qwen3_8b.jsonl", "qwen3_8b") and not K.of_runner(other / "qwen3_8b.jsonl", "qwen3_8b")
    assert not K.of_runner(mine / "qwen3_8b.jsonl", "sailor2_8b") and not K.of_runner(inp / "absent.jsonl", "qwen3_8b")
    found = K.candidates("qwen3_8b", str(inp))
    assert [K.short(p) for p in found] == ["out/qwen3_8b.jsonl", "state/qwen3_8b.jsonl"]
    info = K.restore(["qwen3_8b"], str(inp), out)["qwen3_8b"]
    assert info["rows"] == 9 and info["of_this_runner"] and info["stats_file"] and info["candidates"] == 2
    assert (out / "qwen3_8b.jsonl").read_bytes() == (mine / "qwen3_8b.jsonl").read_bytes()
    # a stats file that says "cue" beside rows that are not of this session: the runner refuses, the next one is taken
    third.mkdir(parents=True)
    shutil.copyfile(mine / "qwen3_8b.stats.json", third / "qwen3_8b.stats.json")
    first = (mine / "qwen3_8b.jsonl").read_text(encoding="utf-8").splitlines()[0]
    (third / "qwen3_8b.jsonl").write_text((first.replace("ollama 0.40.16", "ollama 0.40.21") + "\n") * 30, encoding="utf-8")
    (third / "qwen3_8b.sha256").write_text("x  qwen3_8b.jsonl\n", encoding="utf-8")
    assert K.of_runner(third / "qwen3_8b.jsonl", "qwen3_8b")
    out2, seen_rows = tmp_path / "out2", []
    monkeypatch.setattr(K, "OUT", out2)
    monkeypatch.setattr(K, "left", lambda: 40.0)
    info = K.restore(["qwen3_8b"], str(inp), out2)["qwen3_8b"]
    assert info["from"] == "out/qwen3_8b.jsonl" and info["rows"] == 30 and info["candidates"] == 3      # the longest first
    assert [K.short(p) for p in K.CANDIDATES["qwen3_8b"]] == ["out/qwen3_8b.jsonl", "out/qwen3_8b.jsonl", "state/qwen3_8b.jsonl"]
    assert (out2 / "qwen3_8b.sha256").exists() is False

    def call(cmd, tag, timeout):                            # the real runner, with a fake server
        seen_rows.append(K.n_lines(out2 / "qwen3_8b.jsonl"))
        s = FakeServer()
        try:
            st = RUN(s, "qwen3_8b", atom_rows(ROWS, 2), Path(cmd[cmd.index("--out") + 1]))
            return {"exit": 0 if st["complete"] else 3, "last_progress": "", "sent": len(s.sent)}
        except SystemExit as e:
            return {"exit": 1, "last_progress": "", "stop": str(e), "sent": len(s.sent)}
    monkeypatch.setattr(K, "call", call)
    r = K.run_model(_Srv(), "qwen3_8b")
    assert seen_rows == [30, 9] and r["exit"] == 0 and r["sent"] == 9            # nothing was sent for the refused file
    assert r["restore_again"][0]["refused"] == "out/qwen3_8b.jsonl" and K.OTHER_RUN in r["restore_again"][0]["stop"]
    assert r["restore_again"][1]["taken"]["rows"] == 9 and r["restore_again"][1]["taken"]["of_this_runner"]
    assert r["counts"]["complete"] and r["counts"]["ok"] == 18 and r["counts"]["sessions"] == 2
    assert "someone" not in json.dumps(r) and K.OTHER_RUN == R.OTHER_RUN
    # a refusal for another reason, or no other candidate, is the result of the model: no second call
    monkeypatch.setattr(K, "CANDIDATES", {"qwen3_8b": ["a", "b"]})
    monkeypatch.setattr(K, "call", lambda cmd, tag, timeout: seen_rows.append("called") or
                        {"exit": 1, "last_progress": "", "stop": "STOP: no plan record"})
    with pytest.raises(RuntimeError, match="STOP: no plan record"):
        K.run_model(_Srv(), "qwen3_8b")
    monkeypatch.setattr(K, "CANDIDATES", {"qwen3_8b": ["a"]})
    monkeypatch.setattr(K, "call", lambda cmd, tag, timeout: seen_rows.append("called") or
                        {"exit": 1, "last_progress": "", "stop": f"STOP: x: 0 unreadable lines, 3 {K.OTHER_RUN}"})
    with pytest.raises(RuntimeError, match="rows of another request file"):
        K.run_model(_Srv(), "qwen3_8b")
    assert seen_rows[2:] == ["called", "called"]


def test_kernel_counts_come_from_the_stats_file(RUN, tmp_path, ROWS):
    K = kernel(tmp_path, "run")
    out = tmp_path / "out"
    RUN(FakeServer(), "qwen3_8b", atom_rows(ROWS), out)
    c = K.counts_of("qwen3_8b", out)
    assert c["requests"] == 9 == c["ok"] and c["left"] == 0 and c["complete"] and c["gave_up"] == 0 and c["sessions"] == 1
    assert c["sha256"] == engine.file_sha256(out / "qwen3_8b.jsonl") and c["first_request_at"]
    assert c["rows_in_file"] == 9 and "stale_stats" not in c and c["last_session"]["stopped"] is None
    assert K.counts_of("vistral_7b", out) is None and ANSWER not in json.dumps(c, ensure_ascii=False)
    # review finding 13: a runner that was killed left counters up to 24 requests old; they are not reported as counts
    sp = out / "qwen3_8b.stats.json"
    d = json.loads(sp.read_text(encoding="utf-8"))
    d["sessions"][0] |= {"ended_at": None, "rows_before": 2}
    d |= {"ok": 4, "left": 5, "complete": False}
    sp.write_text(json.dumps(d), encoding="utf-8")
    c = K.counts_of("qwen3_8b", out)
    assert c["stale_stats"] == {"ok": 4, "left": 5, "cut_off_in_use": 0, "no_answer": 0}
    assert c["ok"] is None and c["left"] is None and c["complete"] is False and c["rows_in_file"] == 9
    assert c["rows_written_by_last_session"] == 7 and c["requests"] == 9 and c["first_request_at"]
    sp.write_text("{not json", encoding="utf-8")
    assert K.counts_of("qwen3_8b", out) == {"error": "qwen3_8b.stats.json: not readable (JSONDecodeError)", "complete": False}
    sp.write_text("[1]", encoding="utf-8")
    assert K.counts_of("qwen3_8b", out)["complete"] is False


class AnyModelServer:
    """One fake Ollama that serves every registered tag (the two lanes of the kernel share it). `behave(tag, text)`
    may name another reply for a chat call: 'error' (an error reply) or a number of seconds to wait first."""

    def __init__(self, behave=None):
        self.sent, self.pulled, self.by_tag, self.behave = [], [], {}, behave or (lambda tag, text: None)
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
        how = self.behave(b["model"], text_of(b))
        if how == "error":
            return {"error": "boom"}
        if how:
            time.sleep(how)
        return {"message": {"content": ANSWER}, "eval_count": 7, "eval_duration": 10 ** 9, "prompt_eval_count": 30,
                "done_reason": "stop"}


def simulate(K, R, root: Path, tmp_path: Path, monkeypatch, name: str = "working", server=None, tweak=None,
             at_call=None):
    """Run the whole kernel with everything outside Python replaced: no Kaggle folder, no Ollama, no subprocess. The
    runner is the real one, called in this process with the arguments the kernel built (`tweak` may change them;
    `at_call(tag)` is called before each runner call). Returns the session report (with the kernel's exit code), the
    server and the runner calls."""
    srv, calls = server or AnyModelServer(), []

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
        if at_call:
            at_call(tag)
        try:
            return {"exit": R.main(tweak(cmd[2:]) if tweak else cmd[2:], root=root), "last_progress": ""}
        except SystemExit as e:
            return {"exit": 1, "last_progress": "", "stop": str(e)}

    monkeypatch.setattr(R, "Server", lambda url: srv)
    for attr, value in (("OUT", tmp_path / name / "out"), ("TMP", tmp_path / name / "private"), ("BUNDLE", root),
                        ("env_info", lambda: {"n_gpu": 2, "all_t4": True}), ("Server", S), ("call", call),
                        ("find_bundle", lambda: {"form": "archive", "sums_ok": True}),
                        ("install_ollama", lambda version: {"binary": "/usr/local/bin/ollama"}),
                        ("sh", lambda cmd, timeout=600: "")):
        monkeypatch.setattr(K, attr, value)
    code = K.entry()
    rep = json.loads((K.OUT / "session.json").read_text(encoding="utf-8"))
    assert rep["exit_code"] == code and rep["ended_at"] and (code == 0) == (rep["exit_reason"] == "")
    return rep, srv, calls


def test_kernel_check_session_end_to_end_sends_three_general_prompts_only(R, tmp_path, monkeypatch):
    K = kernel(tmp_path, "check")
    rep, srv, calls = simulate(K, R, make_root(tmp_path), tmp_path, monkeypatch)        # not approved, no plan
    assert rep["mode"] == "check" and rep["errors"] == [] and "fatal" not in rep and rep["started_at"] <= rep["ended_at"]
    assert rep["exit_code"] == 0                             # review finding 6: every model checked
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
    assert rep["exit_code"] == 1 and rep["exit_reason"] == "failed steps: run"          # review finding 6
    for k in MODELS:
        assert rep["models"][k]["check"]["ok"] and not rep["models"][k]["run"]["ok"]
        assert rep["models"][k]["run"]["error"].startswith("RuntimeError: STOP: no plan record")
    assert {t for _, t in srv.sent} == {R.PROBE} and len(srv.sent) == 3
    assert [p.name for p in K.OUT.iterdir()] == ["session.json"]


# review finding 6: the exit code of the kernel
def test_kernel_exit_code_tells_a_failed_session_from_one_that_ran_out_of_time(R, tmp_path, monkeypatch):
    root = _ready(tmp_path)
    # a step fails before any model: session.json is written, then exit 1
    K = kernel(tmp_path, "check")
    monkeypatch.setattr(K, "OUT", tmp_path / "w0" / "out")
    monkeypatch.setattr(K, "env_info", lambda: {"n_gpu": 2})

    def no_bundle():
        raise RuntimeError("bundle not found under /kaggle/input (0 files): []")
    monkeypatch.setattr(K, "find_bundle", no_bundle)
    assert K.entry() == 1
    rep = json.loads((K.OUT / "session.json").read_text(encoding="utf-8"))
    assert rep["errors"] == ["bundle"] and rep["exit_code"] == 1 and rep["exit_reason"] == "failed steps: bundle"
    assert rep["ended_at"] and rep["models"] == {} and "fatal" not in rep
    # a check session in which one model is not the registered one
    K = kernel(tmp_path, "check")
    bad = AnyModelServer()
    bad.by_tag["sailor2:8b"]["weights"] = "0" * 64
    rep, _, _ = simulate(K, R, root, tmp_path, monkeypatch, "w1", server=bad)
    assert rep["exit_code"] == 1 and rep["exit_reason"] == "failed steps: check" and rep["errors"] == ["check"]
    assert rep["models"]["sailor2_8b"]["check"]["error"].startswith("RuntimeError: STOP: sailor2_8b: ")
    assert rep["models"]["qwen3_8b"]["check"]["ok"] and rep["models"]["vistral_7b"]["check"]["ok"]
    # a run session that the time limit ended: exit 0, the next session continues
    states = {}

    def report_now(tag):                                    # under the kernel's lock: Windows refuses to replace a
        with K.LOCK:                                        # file that another thread is reading
            states.setdefault(tag, (K.OUT / "session.json").read_text(encoding="utf-8"))

    def short_time(argv):
        return [*argv[:argv.index("--max-minutes")], "--max-minutes", "0.0005"] if "--max-minutes" in argv else argv
    K = kernel(tmp_path, "run")
    slow = AnyModelServer(lambda tag, text: None if text == R.PROBE else 0.05)
    rep, srv, _ = simulate(K, R, root, tmp_path, monkeypatch, "w2", server=slow, tweak=short_time, at_call=report_now)
    assert rep["exit_code"] == 0 and rep["exit_reason"] == "" and rep["errors"] == [] and rep["complete"] is False
    for k in MODELS:
        assert rep["models"][k]["run"]["value"]["exit"] == 3 and rep["counts"][k]["complete"] is False
        assert rep["counts"][k]["last_session"]["stopped"] == "time limit" and rep["counts"][k]["left"] > 2000
    assert len([1 for _, t in srv.sent if t != R.PROBE]) <= 3 * 3
    # review finding 13: the counts are in session.json after every model, not only at the end
    after_first = json.loads(states["sailor2_8b_check"])
    assert after_first["counts"]["qwen3_8b"]["last_session"]["stopped"] == "time limit"
    assert after_first["complete"] is False and "ended_at" not in after_first
    # a run session that ended for another reason (five failures in a row): exit 1
    K = kernel(tmp_path, "run")
    broken = AnyModelServer(lambda tag, text: None if text == R.PROBE else "error")
    rep, srv, _ = simulate(K, R, root, tmp_path, monkeypatch, "w3", server=broken)
    assert rep["exit_code"] == 1 and rep["errors"] == [] and rep["complete"] is False
    assert rep["exit_reason"] == "not complete for a reason other than the time limit: qwen3_8b, sailor2_8b, vistral_7b"
    for k in MODELS:
        assert rep["counts"][k]["last_session"]["stopped"] == "errors in a row" and rep["counts"][k]["ok"] == 0
        assert rep["models"][k]["run"]["ok"] and rep["models"][k]["run"]["value"]["exit"] == 3
    assert len([1 for _, t in srv.sent if t != R.PROBE]) == 15 and "boom" not in json.dumps(rep)
    # the rule itself, on reports written by hand
    K = kernel(tmp_path, "run")
    done, part = {"complete": True}, {"complete": False, "last_session": {"stopped": "time limit"}}
    for models, counts, want in (
            ({k: {"run": {"value": {"exit": 0}}} for k in MODELS}, dict.fromkeys(MODELS, done), 0),
            ({k: {"run": {"value": {"exit": 3}}} for k in MODELS}, dict.fromkeys(MODELS, part), 0),
            ({k: {"run": {"value": {"exit": "timeout"}}} for k in MODELS}, dict.fromkeys(MODELS, {"complete": False}), 0),
            ({k: {"time_limit": "not run: 4.0 min left"} for k in MODELS}, dict.fromkeys(MODELS), 0),
            ({k: {"run": {"value": {"exit": 2}}} for k in MODELS}, dict.fromkeys(MODELS, {"complete": False}), 1),
            ({k: {"run": {"value": {"exit": 3}}} for k in MODELS},
             dict.fromkeys(MODELS, {"complete": False, "last_session": {"stopped": "limit"}}), 1),
            ({}, {}, 1)):
        K.REPORT.update(models=models, counts=counts, errors=[])
        assert K.exit_code()[0] == want, (models, counts)
    K.REPORT.update(models={k: {"run": {"value": {"exit": 0}}} for k in MODELS}, counts=dict.fromkeys(MODELS, done))
    assert K.exit_code() == (0, "")
    K.REPORT["errors"] = ["server1"]
    assert K.exit_code() == (1, "failed steps: server1")
    K.REPORT["fatal"] = "RuntimeError: x"
    assert K.exit_code() == (1, "fatal error")


def test_kernel_run_session_end_to_end_and_resume(R, tmp_path, monkeypatch, ROWS):
    root = _ready(tmp_path)
    K = kernel(tmp_path, "run")
    rep, srv, calls = simulate(K, R, root, tmp_path, monkeypatch)
    assert rep["mode"] == "run" and rep["complete"] is True and rep["errors"] == [] and "fatal" not in rep
    assert rep["exit_code"] == 0 and rep["exit_reason"] == ""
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
        assert c["sha256"] == engine.file_sha256(K.OUT / f"{k}.jsonl") and c["sessions"] == 1 and c["rows_in_file"] == 2178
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
    assert got["qwen3_8b"]["from"] == "out/qwen3_8b.jsonl" and got["qwen3_8b"]["of_this_runner"]
    assert rep2["complete"] is True and rep2["exit_code"] == 0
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


def _commit(repo: Path, msg: str) -> str:
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "--allow-empty", "-m", msg)
    return kt.git("rev-parse", "HEAD", root=repo).decode().strip()


def bundle_repo(tmp_path: Path) -> Path:
    """A git repository that holds what the real bundle will hold: the TRACKED files of the bundle paths plus the new
    files of this task (so a file that exists only in the working tree cannot make the bundle look complete). The
    sentences are NOT approved in it and it has no plan record, whatever the state of the real repository is (review
    finding 7: the author runs this file after approving the sentences and writing the record)."""
    repo = tmp_path / "repo"
    listed = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "--", *kt.BUNDLE_PATHS, "kaggle/cue_kernel.py"],
                            check=True, capture_output=True).stdout.decode("utf-8").split("\0")
    for rel in sorted({x for x in listed if x} | set(NEW_FILES) | {".gitattributes"}):
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / rel, repo / rel)
    _approve(repo, False)
    assert not (repo / kt.CUE_RECORD).exists()
    _git(repo, "init", "-q")
    _git(repo, "config", "core.autocrlf", "false")          # as in this repository: every file byte for byte
    _commit(repo, "bundle paths")
    return repo


def _plan(repo: Path, rec: dict) -> None:
    (repo / kt.CUE_RECORD).write_text(json.dumps(rec), encoding="utf-8", newline="\n")


def test_bundle_paths_hold_the_cue_session():
    assert kt.CONFIG_FILES == ["configs/cuespec.yaml", "configs/models.yaml", "configs/conditions.yaml",
                               "configs/posctl.yaml", "configs/ollama/vistral-7b-chat-vnsoc.json"]
    assert kt.BUNDLE_PATHS == ["src/vnsoc", *kt.CONFIG_FILES, "data/kaggle_requests/smoke.jsonl",
                               "data/kaggle_requests/cal_v1.jsonl", "data/kaggle_requests/long_v1.jsonl",
                               "kaggle/smoke_partb.py", "experiments/cue/inputs", "experiments/cue/run_cue.py"]
    assert all((ROOT / p).is_file() for p in kt.CONFIG_FILES)                 # files, never the folder
    kt.check_paths(kt.BUNDLE_PATHS + [kt.CUE_RECORD])
    assert kt.CUE_RECORD == "/".join(cuegate.PLAN_RECORD) and kt.MAX_JOB_MIN == 600
    assert kt.CUE_FOLDER == "/".join(cuegate.PLAN_FOLDER) and kt.CUE_RECORD.startswith(kt.CUE_FOLDER + "/")
    for p in ("docs/HANDOFF.md", "prereg/addenda/addendum_7.md", "review/x.md", "manuscript/main.md", "state/x.json",
              "data/runs/extension/x.jsonl", "data/frozen/atoms_v1.jsonl", "configs/.env.local", "results/numbers.json"):
        with pytest.raises(kt.BundleError, match="may not leave the laptop"):
            kt.check_paths(["src/vnsoc/paths.py", p])


# review finding 5: configs/project.yaml (the authors' e-mail addresses) does not travel
def test_bundle_packs_only_the_config_files_that_are_read_and_no_email_address(tmp_path):
    repo = bundle_repo(tmp_path)
    (repo / "configs" / "project.yaml").write_text("authors:\n  - name: A\n    email: someone@example.org\n",
                                                   encoding="utf-8", newline="\n")
    (repo / "configs" / "budget.yaml").write_text("cap_usd: 40\n", encoding="utf-8", newline="\n")
    sha = _commit(repo, "config files that are not read by the runner")
    kt.bundle(tmp_path / "b", "HEAD", "someone", root=repo)
    held = kt.bundle_files(tmp_path / "b")
    assert "configs/project.yaml" not in held and "configs/budget.yaml" not in held
    assert {n for n in held if n.startswith("configs/")} == set(kt.CONFIG_FILES)
    assert not any(kt.EMAIL.search(data) for data in held.values())
    # the path list of the reviewed script (the whole folder) is refused; the message names the file, not the address
    with pytest.raises(kt.BundleError) as e:
        kt.bundle(tmp_path / "b2", "HEAD", "someone", ["src/vnsoc", "configs"], root=repo)
    assert "files that hold an e-mail address may not leave the laptop: ['configs/project.yaml']" in str(e.value)
    assert "someone@example.org" not in str(e.value) and not (tmp_path / "b2").exists()
    # the rule itself
    kt.check_paths(["a.py"], {"a.py": b"x = 1\n"})
    for text in (b"mail: a.b-c@d-e.example.org\n", b"<first.last+tag@uni.edu.vn>", "liên hệ: bm@tdtu.edu.vn".encode("utf-8"),
                 b'{"email": "x_y%z@host.io"}'):
        with pytest.raises(kt.BundleError, match=r"e-mail address may not leave the laptop: \['docs.md'\]"):
            kt.check_paths(["docs.md"], {"docs.md": text})
    for text in (b"@pytest.fixture\n", b"x = a @ b\n", b"git@", b"user@host\n", b"x@y.z\n", b"import a.b\n"):
        kt.check_paths(["a.py"], {"a.py": text})
    # an archive made before this rule (or by another tool) is refused when it is read, so no kernel is rendered on it
    old = tmp_path / "old"
    old.mkdir()
    (old / kt.ARCHIVE).write_bytes(kt.pack({"src/vnsoc/a.py": b"x = 1\n",
                                            "configs/project.yaml": b"email: someone@example.org\n"}))
    (old / "dataset-metadata.json").write_text(json.dumps({"id": "someone/vnsoc-bundle", "description": f"x {sha}"}),
                                               encoding="utf-8")
    for call in (lambda: kt.read_bundle(old), lambda: kt.render_smoke(old, "someone", sha, 40.0, root=repo)):
        with pytest.raises(kt.BundleError, match=r"e-mail address may not leave the laptop: \['configs/project.yaml'\]"):
            call()
    assert not (repo / "kaggle" / "jobs").exists()


def test_render_cue_check_then_run_refusals(tmp_path, monkeypatch):
    monkeypatch.setattr(kt.tempfile, "tempdir", str(tmp_path))
    repo = bundle_repo(tmp_path)                             # not approved, no record: set there, not read from ROOT
    assert rc.config(repo)["sentences_approved"] is False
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
    _plan(repo, full_record(repo))
    with pytest.raises(kt.BundleError, match="plan_filed.json is not in commit"):
        kt.render_cue(tmp_path / "b1", "someone", sha1, "run", root=repo)
    # a committed record that binds no file (the record the reviewed gate accepted): the runner's gate refuses it
    _plan(repo, OSF_PLAN | {"plan": PLAN_TEXT, "sha256": _sha(repo / PLAN_TEXT)})
    sha2 = _commit(repo, "plan, no hashes")
    kt.bundle(tmp_path / "b2", "HEAD", "someone", root=repo)
    with pytest.raises(kt.BundleError, match="refused by the bundle's runner: STOP: .*lists no SHA-256 for "
                                             "requests_v1.jsonl, px_cues.jsonl"):
        kt.render_cue(tmp_path / "b2", "someone", sha2, "run", root=repo)
    # a complete record whose deposit is not earlier than now
    _plan(repo, full_record(repo, filed_at=FUTURE))
    sha3 = _commit(repo, "plan, wrong time")
    kt.bundle(tmp_path / "b3", "HEAD", "someone", root=repo)
    with pytest.raises(kt.BundleError, match="refused by the bundle's runner: STOP: .*not earlier"):
        kt.render_cue(tmp_path / "b3", "someone", sha3, "run", root=repo)
    # approved, a complete record committed with its plan text: the run kernel is rendered
    _plan(repo, full_record(repo))
    sha4 = _commit(repo, "plan")
    kt.bundle(tmp_path / "b4", "HEAD", "someone", root=repo)
    assert {kt.CUE_RECORD, PLAN_TEXT} <= set(kt.bundle_files(tmp_path / "b4"))
    d = kt.render_cue(tmp_path / "b4", "someone", sha4, "run", root=repo, resume_kernels=["someone/vnsoc-cue-t4"],
                      resume_datasets=["someone/vnsoc-cue-state"], slug="vnsoc-cue-t4-s2")
    run, meta = (d / "run.py").read_text(encoding="utf-8"), json.loads((d / "kernel-metadata.json").read_text())
    assert d.name == "vnsoc-cue-t4-s2" and 'MODE = "run"' in run and 'MAX_MIN = float("330.0")' in run
    assert meta["is_private"] is True and meta["kernel_sources"] == ["someone/vnsoc-cue-t4"]
    assert meta["dataset_sources"] == ["someone/vnsoc-bundle", "someone/vnsoc-cue-state"]
    # the provenance refusals of render-smoke hold here too
    with pytest.raises(kt.BundleError, match="the bundle was built from"):
        kt.render_cue(tmp_path / "b3", "someone", sha4, "check", root=repo)
    with pytest.raises(kt.BundleError, match="between 10 and 600"):
        kt.render_cue(tmp_path / "b4", "someone", sha4, "run", 700, root=repo)
    with pytest.raises(kt.BundleError, match="mode must be"):
        kt.render_cue(tmp_path / "b4", "someone", sha4, "study", root=repo)
    with pytest.raises(kt.BundleError, match="kernel name"):
        kt.render_cue(tmp_path / "b4", "someone", sha4, "check", root=repo, slug="vnsoc-smoke-t4")
    k = repo / "kaggle" / "cue_kernel.py"
    k.write_text(k.read_text(encoding="utf-8") + "X = 1\n", encoding="utf-8", newline="\n")
    with pytest.raises(kt.BundleError, match="differs from commit"):
        kt.render_cue(tmp_path / "b4", "someone", sha4, "check", root=repo)


# review finding 14: the plan path of the record is one file under experiments/cue/, never a folder or another place
def test_bundle_takes_the_plan_text_only_as_one_file_under_experiments_cue(tmp_path):
    repo = bundle_repo(tmp_path)
    for rel in ("docs/HANDOFF.md", "docs/LOG.md", "review/spec.md", "notes/plan.md", "experiments/cue/plan_v1.md",
                "experiments/cue/plans/plan_v2.md"):
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_bytes(b"the plan\n")
    h, out = hashlib.sha256(b"the plan\n").hexdigest(), tmp_path / "b"
    elsewhere, absent = "it must be one file under experiments/cue/", "which is not a file in commit"
    for plan, why in (("docs", elsewhere),                                       # the review's case: a whole folder
                      ("docs/HANDOFF.md", elsewhere), ("review/spec.md", elsewhere), ("notes/plan.md", elsewhere),
                      ("experiments/cue/../../docs/HANDOFF.md", elsewhere), ("experiments/cue", elsewhere),
                      ("experiments/cue/", elsewhere), ("/experiments/cue/plan_v1.md", elsewhere),
                      ("experiments\\cue\\plan_v1.md", elsewhere), ("experiments/cue/./plan_v1.md", elsewhere),
                      (kt.CUE_RECORD, elsewhere), ("", elsewhere), (5, elsewhere), (["experiments/cue/plan_v1.md"], elsewhere),
                      ("experiments/cue/inputs", absent), ("experiments/cue/plans", absent),
                      ("experiments/cue/absent.md", absent)):
        _plan(repo, OSF_PLAN | {"plan": plan, "sha256": h})
        _commit(repo, f"plan {plan!r}")
        with pytest.raises(kt.BundleError, match=why):
            kt.bundle(out, "HEAD", "someone", root=repo)
        assert not out.exists(), plan
    for plan in ("experiments/cue/plan_v1.md", "experiments/cue/plans/plan_v2.md"):
        _plan(repo, OSF_PLAN | {"plan": plan, "sha256": h})
        _commit(repo, f"plan {plan!r}")
        kt.bundle(out, "HEAD", "someone", root=repo)
        names = set(kt.bundle_files(out))
        assert {kt.CUE_RECORD, plan} <= names and not any(n.startswith(("docs/", "review/", "notes/")) for n in names)
        assert len([n for n in names if n.endswith(".md")]) == 1
    # a record without a plan path travels as it is (the runner's gate refuses it); an unreadable one too
    for text in (json.dumps(OSF_PLAN), "{not json", "[1]"):
        (repo / kt.CUE_RECORD).write_text(text, encoding="utf-8", newline="\n")
        _commit(repo, "record without a plan path")
        kt.bundle(out, "HEAD", "someone", root=repo)
        names = set(kt.bundle_files(out))
        assert kt.CUE_RECORD in names and not any(n.endswith(".md") for n in names)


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
class Fake:
    """Stands in for the Ollama server: the registered pins of one model and a fixed reply."""
    sent = 0
    def __init__(self, key):
        self.pin = R.engine.pin(key, R.ROOT)
    def version(self):
        return R.engine.engine_config(R.ROOT)["ollama_version"]
    def info(self, tag):
        spec = self.pin.get("create_from")
        spec = json.loads((R.ROOT / spec).read_text(encoding="utf-8")) if spec else {}
        return {"manifest": self.pin["manifest"], "weights": self.pin["weights"], "template": spec.get("template")}
    def share(self, tag):
        return 1.0
    def chat(self, b):
        Fake.sent += 1
        return {"message": {"content": "x"}, "eval_count": 1, "eval_duration": 10 ** 9, "prompt_eval_count": 1,
                "done_reason": "stop"}
R.gpu_names = lambda: ["Tesla T4"]
res = {"root": str(R.ROOT), "gates": R.gate_status(R.ROOT), "models": {}}
for k in R.cuespec.config(R.ROOT)["models"]:
    m = R.model_of(k, R.ROOT)
    try:
        gates = R.pass_gates(m, lambda: Fake(k), R.ROOT)   # the gate sequence (a) to (e) of a study run
    except SystemExit as e:
        res["models"][k] = str(e)
        continue
    reqs = R.cuespec.requests_for(gates.rows, k, R.ROOT)
    idx = R.cuespec.index_for(gates.rows, k, R.ROOT)
    st = R.run(gates, out, rows=gates.rows[:3])
    res["models"][k] = [len(gates.rows), len(reqs), len({r["request_id"] for r in reqs}), len(idx), st["ok"],
                        st["complete"], st["plan"]["kind"]]
res["sent"] = Fake.sent
res["mods"] = {n: getattr(m, "__file__", None) for n, m in sys.modules.items() if n.split(".")[0] == "vnsoc"}
res["opened"], res["wmi"] = sorted(set(opened)), len(wmi)
print(json.dumps(res))
'''


def _unpack(tmp_path: Path, repo: Path, name: str) -> Path:
    kt.bundle(tmp_path / f"b_{name}", "HEAD", "someone", root=repo)
    bundle = tmp_path / f"unpacked_{name}"
    with tarfile.open(fileobj=io.BytesIO((tmp_path / f"b_{name}" / kt.ARCHIVE).read_bytes())) as t:
        t.extractall(bundle, filter="data")
    return bundle


def test_the_bundle_alone_is_enough_for_the_runner(tmp_path):
    repo = bundle_repo(tmp_path)
    driver = tmp_path / "driver.py"
    driver.write_text(DRIVER, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k not in ("VNSOC_ROOT", "CLAUDE_PROJECT_DIR", "PYTHONPATH")}
    env = dict(env, PYTHONUTF8="1")

    def drive(bundle: Path, out: Path) -> dict:
        r = subprocess.run([sys.executable, str(driver), str(bundle), str(out)], capture_output=True, text=True,
                           encoding="utf-8", env=env, cwd=tmp_path)
        assert r.returncode == 0, r.stderr[-2000:]
        return json.loads(r.stdout.strip().splitlines()[-1])

    def cli(bundle: Path, *argv: str):
        r = subprocess.run([sys.executable, str(bundle / "experiments" / "cue" / "run_cue.py"), *argv],
                           capture_output=True, text=True, encoding="utf-8", env=env, cwd=tmp_path)
        return r.returncode, r.stdout + r.stderr

    # the bundle of a repository in which nothing is approved: the gate sequence makes no pass, nothing is sent
    plain = _unpack(tmp_path, repo, "plain")
    tops = {p.relative_to(plain).parts[0] for p in plain.rglob("*") if p.is_file()}
    assert tops == {"SHA256SUMS", "configs", "data", "experiments", "kaggle", "src"}
    assert {p.relative_to(plain).parts[1] for p in (plain / "data").rglob("*") if p.is_file()} == {"kaggle_requests"}
    assert {p.relative_to(plain).as_posix() for p in (plain / "configs").rglob("*") if p.is_file()} == set(kt.CONFIG_FILES)
    res = drive(plain, tmp_path / "out_plain")
    assert Path(res["root"]).resolve() == plain.resolve() and res["sent"] == 0 and not (tmp_path / "out_plain").exists()
    assert all(v.startswith("STOP: configs/cuespec.yaml sentences_approved is not true") for v in res["models"].values())
    assert sorted(res["models"]) == sorted(MODELS) and res["gates"]["plan"].startswith("STOP: no plan record")
    for argv, code, word in ((["--list"], 0, "2178 requests per model"), (["--gate"], 1, "STOP: ")):
        assert cli(plain, *argv)[0] == code and word in cli(plain, *argv)[1]

    # approved, with a complete record and its plan text in the commit: the gates pass and three rows per model run
    _approve(repo)
    _plan(repo, full_record(repo))
    _commit(repo, "approved, plan on record")
    bundle = _unpack(tmp_path, repo, "ready")
    res = drive(bundle, tmp_path / "out")
    assert Path(res["root"]).resolve() == bundle.resolve() and res["sent"] == 3 * (1 + 3)
    assert res["models"] == {k: [2178, 2178, 2178, 2178, 3, True, "osf"] for k in MODELS}
    assert res["gates"] == {"approved": "ok", "plan": "ok", "plan_label_if_run_now": "prespecified", "plan_inputs": "ok"}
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
    # review finding 5: the config files that are read are the config files that are packed, all of them
    assert {u for u in used if not u.startswith("src/vnsoc/")} == {
        "experiments/cue/run_cue.py", "experiments/cue/inputs/SHA256SUMS", "experiments/cue/inputs/requests_v1.jsonl",
        "experiments/cue/inputs/px_cues.jsonl", kt.CUE_RECORD, PLAN_TEXT, *kt.CONFIG_FILES}
    # the command line works from the bundle as well
    for argv, code, word in ((["--list"], 0, "2178 requests per model"), (["--gate"], 0, "gates passed: sentences approved")):
        assert cli(bundle, *argv)[0] == code and word in cli(bundle, *argv)[1]
