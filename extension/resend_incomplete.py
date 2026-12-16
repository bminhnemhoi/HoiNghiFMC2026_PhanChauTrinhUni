"""Find answers that the server cut off without an error, and send those requests again (deviation D104).

  python extension/resend_incomplete.py --check --out out                 # count them in every raw file; nothing is sent
  python extension/resend_incomplete.py --model KEY --out out [--pull]    # send them again and renew the .sha256 file

A complete Ollama reply always states why it ended (`done_reason`: stop or length). When the model process dies in the
middle of an answer, the server can return the text so far without an error and without that field; the registered runner
(run_extension.py, pinned by Addendum 6) stored such rows as answers. This script decides by that field only: it never
prints or inspects an answer. It sends the request through the registered runner's own code, with at most three tries in
all (Addendum 6 §6), and appends the new rows. Earlier rows stay in the file; the analysis uses the last complete row.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT / "src", ROOT / "extension"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import run_extension as rr  # noqa: E402
from vnsoc.run import engine, filing  # noqa: E402

MAX_TRIES = 3


def cut_off(row: dict) -> bool:
    """An answer stored as valid although the server did not say why it ended."""
    return engine.is_ok(row) and not (row.get("done_reason") or [None])[0]


def incomplete(rows: list[dict]) -> dict[str, int]:
    """request_id -> tries already made, for requests whose answer in use (engine.dedupe) was cut off."""
    used = {r["request_id"] for r in engine.dedupe(rows) if cut_off(r)}
    return {rid: sum(r["request_id"] == rid for r in rows) for rid in sorted(used)}


class Strict:
    """The registered server object, except that a reply without done_reason is an error."""

    def __init__(self, server):
        self._s = server

    def __getattr__(self, name):
        return getattr(self._s, name)

    def chat(self, b: dict) -> dict:
        res = self._s.chat(b)
        if not res.get("error") and not res.get("done_reason"):
            return {"error": "incomplete reply: the server gave no done_reason"}
        return res


def resend(server, model: dict, cfg: dict, rows: list[dict], out: Path) -> dict:
    p = out / f"{model['key']}.jsonl"
    old, bad = engine.read_rows(p)
    if bad:
        raise SystemExit(f"STOP: {p.name}: {bad} unreadable lines")
    tries = incomplete(old)
    new: list[dict] = []
    for left in sorted({MAX_TRIES - n for n in tries.values() if n < MAX_TRIES}):
        ids = {rid for rid, n in tries.items() if MAX_TRIES - n == left}
        part = [r for r in rows if f"{r['question_id']}|{r['condition']}|{model['key']}|0" in ids]
        if len(part) != len(ids):
            raise SystemExit(f"STOP: {model['key']}: a request is not in the registered file")
        tmp = Path(tempfile.mkdtemp(prefix="resend_"))
        try:
            for _ in range(left):
                if not rr.run(Strict(server), model, cfg, part, tmp, max_attempts=left)["left"]:
                    break
            new += engine.read_rows(tmp / f"{model['key']}.jsonl")[0]
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    if new:
        engine.repair_tail(p)
        with p.open("a", encoding="utf-8", newline="\n") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in new)
    still = incomplete(engine.read_rows(p)[0])
    sha = p.with_suffix(".sha256")
    res = {"model_key": model["key"], "cut_off": sorted(tries), "rows_added": len(new), "still_cut_off": sorted(still),
           "sha256_before": sha.read_text(encoding="utf-8").split()[0] if sha.exists() else None}
    if new and sha.exists():
        res["sha256_after"] = engine.file_sha256(p)
        sha.write_text(f"{res['sha256_after']}  {p.name}\n", encoding="utf-8")
    if tries:
        (out / f"{model['key']}.resend.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="resend_incomplete")
    ap.add_argument("--model")
    ap.add_argument("--out", default="out")
    ap.add_argument("--url", default="http://127.0.0.1:11434")
    ap.add_argument("--pull", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    cfg, out, found = rr.load_config(), Path(a.out), 0
    keys = {m["key"]: m for m in cfg["models"]}
    if a.check or not a.model:
        for k in keys:
            if (out / f"{k}.jsonl").exists():
                n = len(incomplete(engine.read_rows(out / f"{k}.jsonl")[0]))
                found += n
                print(f"{k}: {n} cut-off answers")
        return 1 if found else 0
    if a.model not in keys:
        raise SystemExit(f"STOP: unknown model {a.model}")
    model = keys[a.model]
    if not (out / f"{a.model}.jsonl").exists():
        raise SystemExit(f"STOP: no raw file of {a.model} in {out}")
    if not incomplete(engine.read_rows(out / f"{a.model}.jsonl")[0]):
        print(f"{a.model}: 0 cut-off answers")
        return 0
    filing.require_filed(ROOT)
    rows = [json.loads(x) for x in rr.check_inputs().read_text(encoding="utf-8").splitlines()]
    srv = rr.Server(a.url)
    if a.pull:
        srv.pull(model["tag"])
    rr.check_model(model, cfg, srv.version(), srv.info(model["tag"]))
    r = resend(srv, model, cfg, rows, out)
    print(json.dumps(r, indent=1))
    return 1 if r["still_cut_off"] else 0


if __name__ == "__main__":
    sys.exit(main())
