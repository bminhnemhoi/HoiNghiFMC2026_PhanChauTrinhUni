"""Count the answers that the model server cut off without an error (D104): rows stored as valid without `done_reason`.

  $PY scripts/analysis/cutoff_answers.py [--put]     # run again when a raw file of the extension is added

Only the technical field is read, never an answer, so the count does not break the blinding of Addendum 6.
Keys: cutoff.main_n, cutoff.quant_n, cutoff.ext_n (cut off at first), cutoff.ext_left (still cut off), cutoff.ext_files.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "extension"))

from resend_incomplete import cut_off, incomplete  # noqa: E402

from vnsoc import numbers  # noqa: E402
from vnsoc.run.engine import read_rows  # noqa: E402

RUNS = ROOT / "data" / "runs"
NOTE = "câu bị máy chủ cắt dở mà không báo lỗi (thiếu done_reason; D104): "


def count(files: list[Path]) -> tuple[int, int]:
    """(requests with a cut-off answer at some point, requests whose answer in use is cut off)."""
    n = left = 0
    for p in files:
        rows = read_rows(p)[0]
        n += len({r["request_id"] for r in rows if cut_off(r)})
        left += len(incomplete(rows))
    return n, left


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="cutoff_answers")
    ap.add_argument("--put", action="store_true")
    a = ap.parse_args(argv)
    from vnsoc.analysis.build_frame import MAIN_MODELS

    main_files = [RUNS / "open" / "raw" / f"{m}.jsonl" for m in MAIN_MODELS]
    ext = sorted((RUNS / "extension" / "raw").glob("*.jsonl"))
    quant = [RUNS / "quant" / f"{k}.jsonl" for k in ("q8", "q4")]
    miss = [p for p in main_files + quant if not p.exists()]
    if miss or not ext:
        raise SystemExit(f"thiếu tệp thô: {[p.name for p in miss]}")
    (m, _), (q, _), (e, e_left) = count(main_files), count(quant), count(ext)
    for k, v, n in (("main_n", m, "nghiên cứu chính"), ("quant_n", q, "kiểm 8 bit (q8 và q4)"),
                    ("ext_n", e, f"nghiên cứu mở rộng, {len(ext)} mô hình đã chạy"),
                    ("ext_left", e_left, "nghiên cứu mở rộng, sau khi gửi lại"),
                    ("ext_files", len(ext), "số mô hình mở rộng đã đếm")):
        print(f"cutoff.{k} = {v}")
        if a.put:
            numbers.put(f"cutoff.{k}", v, str(v), NOTE + n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
