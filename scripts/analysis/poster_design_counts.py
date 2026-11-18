"""Frozen design count used by the FMC 2026 E-poster (T7.2P): size of the frozen MoH guideline corpus.

design.frozen_n_guidelines = documents of data/frozen/manifest_v1.jsonl with in_corpus = true and status = current
(the current MoH guidelines frozen on 15/10/2026). The script stops if that number differs from the number of
guidelines that have atoms in data/frozen/atoms_v1.jsonl, so the poster never shows a corpus size that the frozen
atoms do not support. This is a design count of frozen data, not a result of the main model runs.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/poster_design_counts.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from vnsoc.numbers import put  # noqa: E402

MANIFEST = ROOT / "data" / "frozen" / "manifest_v1.jsonl"
ATOMS = ROOT / "data" / "frozen" / "atoms_v1.jsonl"


def frozen_guidelines(manifest: Path = MANIFEST, atoms: Path = ATOMS) -> int:
    rows = [json.loads(x) for x in manifest.read_text(encoding="utf-8").splitlines() if x.strip()]
    current = {r["doc_key"] for r in rows if r.get("in_corpus") and r.get("status") == "current"}
    with atoms.open(encoding="utf-8") as f:
        with_atoms = {json.loads(x)["guideline"] for x in f if x.strip()}
    if len(current) != len(with_atoms):
        raise SystemExit(f"manifest_v1: {len(current)} văn bản hiện hành trong kho, nhưng atoms_v1 có mẩu từ "
                         f"{len(with_atoms)} văn bản — không ghi registry")
    return len(current)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="poster_design_counts")
    ap.add_argument("--dry-run", action="store_true", help="chỉ in, không ghi results/numbers.json")
    a = ap.parse_args(argv)
    n = frozen_guidelines()
    print(f"design.frozen_n_guidelines = {n}")
    if not a.dry_run:
        put("design.frozen_n_guidelines", n, str(n),
            "văn bản BYT hiện hành trong kho đóng băng 15/10/2026 (manifest_v1: in_corpus, status current) = số văn "
            "bản có mẩu trong atoms_v1; số thiết kế, không phải kết quả chạy chính")
    return 0


if __name__ == "__main__":
    sys.exit(main())
