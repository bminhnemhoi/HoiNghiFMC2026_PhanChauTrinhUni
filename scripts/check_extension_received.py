"""Check the extension output files received from a collaborator before anything else reads them (D106).

For each model in RECEIVED: the .jsonl, .stats.json and .sha256 files are present in data/runs/extension/raw/; the
SHA-256 of the .jsonl equals both its .sha256 file and the value the collaborator posted (issue #20, 17 December 2026);
every request of the registered request file appears exactly once, with the registered prompt hash; and no row is cut
off (an answer without an error must have a done_reason). Only ids, hashes, error fields and done_reason are read:
no answer text is opened or printed, so the blinding of Addendum 6 is kept.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/check_extension_received.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "runs" / "extension" / "raw"
REQ = ROOT / "extension" / "inputs" / "requests_v1.jsonl"

# SHA-256 of <model>.jsonl as posted by Hiếu in issue #20 (comment of 17 December 2026, 22:42 UTC)
RECEIVED = {
    "gemma3_12b": "39432ce7fa28568f5c70db6c38131418e6de1d96d0073e2229d3bccccdd37461",
    "ministral3_14b": "30f0debebde1d1fe2471f9ef3c1c25d6bf9325d9645e30c1d5f6da8bc27947d2",
    "phi4_14b": "c78f3e141e5eaf80c2296ea1fa5db5109c705b688f548654408b086468f9dac5",
    "gemma3_27b": "6b79af3fae0f6b21c7bbd2075f53f5cb42e68694b2ac19ff8a4c8832f01e796f",
    "qwen35_9b": "76565959457601d314d21465d6a8f35afa5770507c1ffe2861ea19dc918c70bc",
    "qwen35_27b": "88208daca9a3d26a80f5a25f79217231917eb615b57ca1ddfb79dd8b27454608",
    "medgemma_27b": "8da0e57cfc4d006fbfd1811c92edc3e942798b2a0c229d68ef59b113aed4ce86",
}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def registered(model: str, rows: list[dict]) -> dict[str, str]:
    """{request_id: prompt_hash} of the registered requests for this model, with the ids that the registered runner
    gives them (extension/run_extension.py, requests_for)."""
    return {f"{r['question_id']}|{r['condition']}|{model}|0": str(r.get("prompt_hash") or "") for r in rows}


def check(model: str, posted: str, requests: list[dict], raw: Path = RAW) -> list[str]:
    """Problems found for one model (empty list = accepted)."""
    out = []
    files = {s: raw / f"{model}{s}" for s in (".jsonl", ".stats.json", ".sha256")}
    missing = [p.name for p in files.values() if not p.exists()]
    if missing:
        return [f"missing {', '.join(missing)}"]
    h = sha256(files[".jsonl"])
    if h != posted:
        out.append(f"SHA-256 {h[:12]}… differs from the posted {posted[:12]}…")
    if files[".sha256"].read_text(encoding="utf-8").split()[0].strip() != h:
        out.append("SHA-256 differs from the .sha256 file")
    want = registered(model, requests)
    seen, last = {}, {}
    for line in files[".jsonl"].read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        rid = r.get("request_id")
        seen[rid] = seen.get(rid, 0) + 1
        last[rid] = {"error": r.get("error"), "done_reason": r.get("done_reason")}   # the resent row comes last
        if rid in want and want[rid] and r.get("prompt_hash") != want[rid]:
            out.append(f"prompt hash differs for {rid}")
    err = sum(1 for r in last.values() if r["error"])
    cut = sum(1 for r in last.values() if not r["error"] and not r["done_reason"])
    dup = sum(1 for n in seen.values() if n > 1)
    resent = (raw / f"{model}.resend.json").exists()      # D104: a resend keeps the first row and appends the new one
    lacking = len(set(want) - set(seen))
    extra = len(set(seen) - set(want))
    if (dup and not resent) or lacking or extra:
        out.append(f"{len(seen)} ids: {dup} repeated, {lacking} registered ids missing, {extra} not registered")
    if cut:
        out.append(f"{cut} rows cut off without an error (resend under D104)")
    if err:
        out.append(f"{err} rows with an error")
    return out


def main() -> int:
    requests = [json.loads(x) for x in REQ.read_text(encoding="utf-8").splitlines() if x.strip()]
    bad = 0
    for model, posted in RECEIVED.items():
        problems = check(model, posted, requests)
        bad += bool(problems)
        print(f"{model:15s} {'OK' if not problems else 'PROBLEM: ' + '; '.join(problems)}")
    print("all accepted" if not bad else f"{bad} model(s) not accepted")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
