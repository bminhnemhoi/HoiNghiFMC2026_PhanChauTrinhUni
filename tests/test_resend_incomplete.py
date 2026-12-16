"""Answers cut off without an error are found by done_reason only and sent again through the registered runner (D104)."""
import importlib.util
import json
from pathlib import Path

from vnsoc.run import engine

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("resend_incomplete", ROOT / "extension" / "resend_incomplete.py")
ri = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ri)


def _row(rid, done, text="x", error=None):
    return {"request_id": rid, "outputs": [text], "error": error, "done_reason": [done]}


def test_incomplete_uses_the_answer_in_use():
    rows = [_row("a", "stop"), _row("b", None), _row("c", None), _row("c", "stop"), _row("d", None, None, "boom"),
            _row("e", "length"), _row("f", None, None, "boom"), _row("f", None)]
    assert ri.incomplete(rows) == {"b": 1, "f": 2}


class Fake:
    def __init__(self, replies):
        self.replies, self.sent = list(replies), 0

    def chat(self, b):
        self.sent += 1
        return self.replies.pop(0)

    def share(self, tag):
        return 1.0


CUT = {"message": {"content": "cut"}}
FULL = {"message": {"content": "full"}, "done_reason": "stop", "eval_count": 3, "prompt_eval_count": 5}


def _setup(tmp_path):
    cfg = ri.rr.load_config()
    model = cfg["models"][0]
    reqs = [json.loads(x) for x in ri.rr.check_inputs().read_text(encoding="utf-8").splitlines()[:3]]
    ids = [r["request_id"] for r in ri.rr.requests_for(reqs, model["key"])]
    p = tmp_path / f"{model['key']}.jsonl"
    p.write_text("".join(json.dumps(_row(i, None if n == 1 else "stop")) + "\n" for n, i in enumerate(ids)), encoding="utf-8")
    p.with_suffix(".sha256").write_text(f"{engine.file_sha256(p)}  {p.name}\n", encoding="utf-8")
    return cfg, model, reqs, ids, p


def test_resend_appends_and_keeps_the_first_rows(tmp_path):
    cfg, model, reqs, ids, p = _setup(tmp_path)
    before, srv = p.read_bytes(), Fake([CUT, FULL])
    r = ri.resend(srv, model, cfg, reqs, tmp_path)
    assert srv.sent == 2 and r["cut_off"] == [ids[1]] and r["still_cut_off"] == []
    assert p.read_bytes().startswith(before)
    used = {x["request_id"]: x for x in engine.dedupe(engine.read_rows(p)[0])}
    assert used[ids[1]]["outputs"] == ["full"] and len(used) == 3
    assert p.with_suffix(".sha256").read_text(encoding="utf-8").split()[0] == engine.file_sha256(p)
    assert ri.resend(Fake([]), model, cfg, reqs, tmp_path)["rows_added"] == 0


def test_resend_stops_after_three_tries_in_all(tmp_path):
    cfg, model, reqs, ids, _ = _setup(tmp_path)
    srv = Fake([CUT] * 9)
    r = ri.resend(srv, model, cfg, reqs, tmp_path)
    assert srv.sent == 2 and r["still_cut_off"] == [ids[1]]
