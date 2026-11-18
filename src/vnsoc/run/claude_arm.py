"""Exploratory Claude arm (Addendum 4 §6, D65): one model's main requests sent through the Message Batches API in
chunks of WHOLE atoms, never above the registered paid-API cap.

* Atom order: atom ids sorted, shuffled with random.Random(20261001) — fixed before any main request, so that if the
  stop rule applies the completed atoms are a random subset; the 120 grader-validation atoms (excluded from every
  analysis) come last, as in the open-model queue.
* Chunk: the next atoms in that order whose requests are still pending (engine.pending: no successful row, fewer
  than max_attempts tries), added while the chunk's upper bound (api_batch.anthropic_upper_bound_usd, the amount
  submit() reserves) fits the remaining budget (vnsoc.budget.remaining) and the chunk has at most 2,000 requests.
* Stop rule: when not even one more pending atom fits the remaining budget, nothing more is sent (exit code 3).
* A chunk is submitted only after the previous one is fetched and settled (budget.settle with the billed tokens).
  The submit itself checks the run gate (HG4.14) for stage "main" and reserves the upper bound (hard cap).
* Resumable: the in-flight job is kept in <work>/<model>.state.json; a restart polls/fetches it before anything else.

  $PY -m vnsoc.run.claude_arm --model-key claude_haiku_5_5 --requests data/runs/claude/requests/requests.jsonl \\
      --out data/runs/claude/raw/main_claude_haiku_5_5.jsonl [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
from pathlib import Path

from vnsoc import budget
from vnsoc.run import api_batch
from vnsoc.run.engine import pending, read_rows

ORDER_SEED = 20261001
MAX_CHUNK = 2000
SLACK_USD = 0.01          # rounding of per-atom upper bounds (4 decimals each) vs the chunk's own bound


def atom_of(request_id: str) -> str:
    return request_id.split("|")[0]


def atom_order(atom_ids, seed: int = ORDER_SEED, last: frozenset = frozenset()) -> list[str]:
    """Atom ids sorted, shuffled with random.Random(seed); the atoms in `last` (the 120 grader-validation atoms,
    excluded from every analysis, D58) form a second shuffled block at the end (review M2 round 2, rev-editor#5)."""
    ids = sorted(set(atom_ids))
    rng = random.Random(seed)
    head, tail = [a for a in ids if a not in last], [a for a in ids if a in last]
    rng.shuffle(head)
    rng.shuffle(tail)
    return head + tail


def grader_validation_atoms(root: Path | None = None) -> frozenset:
    from vnsoc.paths import paths

    d = paths(root).root / "data" / "interim"
    out: set[str] = set()
    for f in sorted(d.glob("grader_validation_atoms*.json")):
        x = json.loads(f.read_text(encoding="utf-8"))
        x = x.get("strata", x)
        out |= {i for v in (x.values() if isinstance(x, dict) else [x]) for i in v}
    if not out:
        raise FileNotFoundError("không thấy data/interim/grader_validation_atoms*.json")
    return frozenset(out)


def next_chunk(order: list[str], todo_by_atom: dict[str, list[dict]], ub_by_atom: dict[str, float], avail: float,
               max_chunk: int = MAX_CHUNK) -> tuple[list[str], float]:
    """Atoms of the next chunk (in `order`, pending ones only) and its upper bound. Stops at the first atom that does
    not fit (budget or size) so that completed atoms stay a prefix of the random order. [] = nothing fits."""
    chosen, ub, n = [], 0.0, 0
    for a in order:
        reqs = todo_by_atom.get(a)
        if not reqs:
            continue
        if n + len(reqs) > max_chunk and chosen:
            break
        if ub + ub_by_atom[a] > avail - SLACK_USD:
            break
        chosen.append(a)
        ub += ub_by_atom[a]
        n += len(reqs)
    return chosen, round(ub, 4)


class Arm:
    def __init__(self, model_key: str, requests_path: str, out: str, work: str | None = None, max_attempts: int = 3):
        from vnsoc.run.plan import load_requests

        self.model_key, self.out, self.max_attempts = model_key, out, max_attempts
        self.cfg = api_batch._cfg(model_key)
        self.reqs = load_requests(requests_path, model_key)
        self.work = Path(work or Path(out).parent.parent / "chunks")
        (self.work / "batches").mkdir(parents=True, exist_ok=True)
        self.state_f = self.work / f"{model_key}.state.json"
        self.requests_path = requests_path
        self.order = atom_order((atom_of(r["request_id"]) for r in self.reqs), last=grader_validation_atoms())

    # -------------------------------------------------------------------------------------------------- planning
    def entry(self, r: dict) -> dict:
        cid = api_batch.anthropic_custom_id(r["request_id"])
        return api_batch.anthropic_request(cid, self.cfg, r["messages"], self.cfg.get("max_tokens_override")
                                           or (r.get("sampling") or {}).get("max_tokens"))

    def todo(self) -> tuple[dict[str, list[dict]], dict]:
        todo, info = pending(self.reqs, read_rows(self.out)[0], self.max_attempts)
        by_atom: dict[str, list[dict]] = {}
        for r in todo:
            by_atom.setdefault(atom_of(r["request_id"]), []).append(r)
        return by_atom, info

    def ub_by_atom(self, todo_by_atom: dict[str, list[dict]]) -> dict[str, float]:
        return {a: api_batch.anthropic_upper_bound_usd([self.entry(r) for r in rs], self.cfg)
                for a, rs in todo_by_atom.items()}

    def write_chunk(self, idx: int, reqs: list[dict]) -> str:
        path = self.work / "batches" / f"{self.model_key}_c{idx:03d}.jsonl"
        entries, cmap = [], {}
        for r in reqs:
            e = self.entry(r)
            cmap[e["custom_id"]] = r["request_id"]
            entries.append(e)
        path.write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in entries), encoding="utf-8")
        Path(str(path) + ".map.json").write_text(json.dumps(cmap, ensure_ascii=False), encoding="utf-8")
        stages = sorted({r.get("stage") or "" for r in reqs})
        Path(str(path) + ".meta.json").write_text(json.dumps({"stages": stages, "requests": self.requests_path,
                                                              "model_key": self.model_key}), encoding="utf-8")
        return str(path)

    # -------------------------------------------------------------------------------------------------- state
    def _state(self) -> dict:
        return json.loads(self.state_f.read_text(encoding="utf-8")) if self.state_f.exists() else {"chunks": []}

    def _save(self, st: dict) -> None:
        self.state_f.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")

    def _finish(self, st: dict, poll_s: int) -> None:
        """Poll the in-flight chunk until it ends, then fetch (appends rows, settles the reservation)."""
        cur = st["chunks"][-1]
        while True:
            status = api_batch.poll(cur["job_id"])
            if status.startswith("ended"):
                break
            time.sleep(poll_s)
        done_ids = {r.get("job_id") for r in read_rows(self.out)[0]}
        if cur["job_id"] not in done_ids:
            api_batch.fetch(cur["job_id"], self.out)
        cur["fetched"] = True
        self._save(st)

    # -------------------------------------------------------------------------------------------------- run
    def plan(self) -> dict:
        by_atom, info = self.todo()
        ubs = self.ub_by_atom(by_atom)
        avail, chunks, order = budget.remaining(), [], [a for a in self.order if a in by_atom]
        left = dict(by_atom)
        while True:
            atoms, ub = next_chunk(order, left, ubs, avail)
            if not atoms:
                break
            chunks.append({"atoms": len(atoms), "requests": sum(len(left[a]) for a in atoms), "upper_bound_usd": ub})
            for a in atoms:
                left.pop(a)
            order = [a for a in order if a in left]
            avail = round(avail - ub, 4)   # worst case: every chunk costs its upper bound
        return {"model_key": self.model_key, "requests_total": len(self.reqs), "done": info["done"],
                "pending_requests": sum(len(v) for v in by_atom.values()), "pending_atoms": len(by_atom),
                "budget_remaining_usd": budget.remaining(), "chunks_if_every_chunk_cost_its_bound": chunks,
                "atoms_left_out_in_that_worst_case": len(left)}

    def run(self, task: str = "T5.6C", poll_s: int = 60) -> int:
        if any(r.get("stage") == "main" for r in self.reqs):     # registered Claude request file (Addendum 4 §4)
            from vnsoc.run.engine import require_registered_request_file

            require_registered_request_file(self.requests_path)
        st = self._state()
        if st["chunks"] and not st["chunks"][-1].get("fetched"):
            self._finish(st, poll_s)
        while True:
            by_atom, info = self.todo()
            if not by_atom:
                print(f"XONG {self.model_key}: {info['done']}/{len(self.reqs)} yêu cầu có kết quả; "
                      f"bỏ cuộc {len(info['gave_up'])}. {budget.status_line()}")
                return 0
            order = [a for a in self.order if a in by_atom]
            ubs = self.ub_by_atom({a: by_atom[a] for a in order[: MAX_CHUNK]})
            atoms, ub = next_chunk(order, by_atom, ubs, budget.remaining())
            if not atoms:
                print(f"DỪNG (quy tắc dừng, Addendum 4 §6): còn {len(by_atom)} mẩu chưa gửi, ngân sách còn "
                      f"{budget.remaining():.2f} USD không đủ cận trên của mẩu kế tiếp. {budget.status_line()}")
                return 3
            reqs = [r for a in atoms for r in by_atom[a]]
            path = self.write_chunk(len(st["chunks"]), reqs)
            job = api_batch.submit(self.model_key, path, task)          # gate + reservation (hard cap)
            st["chunks"].append({"job_id": job, "batch": path, "atoms": len(atoms), "requests": len(reqs),
                                 "upper_bound_usd": ub, "fetched": False})
            self._save(st)
            self._finish(st, poll_s)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="claude_arm")
    ap.add_argument("--model-key", required=True)
    ap.add_argument("--requests", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--task", default="T5.6C")
    ap.add_argument("--poll-s", type=int, default=60)
    ap.add_argument("--dry-run", action="store_true", help="chỉ in kế hoạch chia khúc với ngân sách hiện tại")
    a = ap.parse_args(argv)
    arm = Arm(a.model_key, a.requests, a.out)
    if a.dry_run:
        print(json.dumps(arm.plan(), ensure_ascii=False, indent=1))
        return 0
    try:
        return arm.run(a.task, a.poll_s)
    except budget.BudgetExceeded as e:
        print(e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
