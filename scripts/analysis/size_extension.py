"""Driver of S2 part A of Addendum 7: the size of the E1 rule, simulated before grading, and the power lines of S1
and S3. Analysis code: vnsoc.analysis.size_extension. Plan: review/method_upgrade_2026-12-23/
stored_upgrades_spec_v2.md, section "S2, Part A"; addendum draft (it governs): addendum7_draft_stored.md, section 3.
Written by an AI agent (Claude) on 24 December 2026; no person has checked this code.

  simulate   Frozen atoms, configs/extension.yaml and three files computed from frozen atoms and audit files (the
             partition file, the companion sets file, the doubt strata file); reads no answer; may run before the
             filing record. Runs the thirty cells of section 3 with the registered settings (2,000 replicates per
             null cell, 500 per power cell, B = 10,000: no option changes B) and writes
             results/tables/size_extension.csv. Writes no registry key and calls no gate.
             Before anything is simulated the design is compared with the numbers that the addendum prints
             (boundaries, true Δ of the power lines, item counts): on a difference every difference is printed, the
             exit status is 1 and nothing runs. Before the table is written the checks of the simulator are made on
             the replicates of the run (mean of the estimates within 3 Monte Carlo standard errors of its expectation
             in every null cell): on a failure nothing is written. An existing table with other content is never
             replaced. Finished replicates are kept in logs/addendum7/size_extension_reps.jsonl (with --out: beside
             the output), so a stopped run goes on where it stopped; the seeds are fixed, so it gives the same counts.
             --workers N        processes (1 to 4; default 2)
             --dry-run          the design, the comparison with the addendum and the number of replicates left; no
                                simulation, nothing written
             --out FILE         write the table to FILE instead of its place in the repository
             --inputs DIR       read the three input files from DIR (by file name); needs --out
             --check FRACTION   a check of the code, not the table of the addendum: FRACTION of the replicates (at
                                least 10 per cell), B unchanged; needs --out; every row is marked
                                "check of the code: not the table of Addendum 7" and `keys` refuses such a file
  table      Prints the table of section 3 (19 rows, 10 columns) from the CSV. Reads nothing else, writes nothing.
             --table FILE       the CSV to print (default results/tables/size_extension.csv)
  keys       Gated (addendum7_gate.require_filed, first line): refused until Addendum 7 is on file and the code, the
             table and the three input files are the filed ones. Checks that the table has the registered settings and
             that its fixed numbers are those of the design computed from the filed input files, then writes the keys
             size.e1.* (names: size_extension.key_names()) and results/tables/size_extension_keys.json.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/size_extension.py simulate [--workers 4]
  ... size_extension.py table
  ... size_extension.py keys
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):   # one BLAS thread per worker process
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import scipy  # noqa: E402

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import addendum7_gate as gate  # noqa: E402
from vnsoc.analysis import build_frame as bf  # noqa: E402
from vnsoc.analysis import confirmatory as cf  # noqa: E402
from vnsoc.analysis import conflict_doubt as cd  # noqa: E402
from vnsoc.analysis import e1_companions as ec  # noqa: E402
from vnsoc.analysis import extension as ax  # noqa: E402
from vnsoc.analysis import power_addendum4 as pa  # noqa: E402
from vnsoc.analysis import size_extension as se  # noqa: E402
from vnsoc.analysis import strict_partition as sp  # noqa: E402
from vnsoc.paths import paths  # noqa: E402

OUT = se.SIZE_TABLE                                        # results/tables/size_extension.csv (addendum, section 7)
CHECKPOINT = "logs/addendum7/size_extension_reps.jsonl"    # finished replicates of the registered run; not hashed
RECORD = "results/tables/size_extension_keys.json"         # written by `keys`, after filing; not in the hash list
MAX_WORKERS = 4
WRITTEN_BY = "code written by an AI agent (Claude); no person has checked it"
READERS = {se.PARTITION: (sp.read_partition, "strict_partition.py partition"),
           se.SETS: (ec.read_sets, "e1_companions.py sets"),
           se.STRATA: (cd.read_strata, "conflict_doubt.py audit")}


class Mismatch(RuntimeError):
    """The filed table does not fit the design computed from the filed input files."""


def _sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _read_inputs(root: Path, folder: Path | None) -> tuple[dict, dict]:
    """The three input files with the reader of the module that writes each: from their places under the root, or
    (folder) by file name from a folder. Returns ({path in the repository: content}, {path: SHA-256})."""
    got, sha = {}, {}
    for rel, (reader, command) in READERS.items():
        p = (folder / Path(rel).name) if folder is not None else (root / rel)
        if not p.is_file():
            raise se.Stopped(f"thiếu tệp đầu vào {p}: chạy `{command}` trước (kế hoạch, 'Order of work', bước 3)")
        got[rel], sha[rel] = reader(p), _sha(p)
    return got, sha


def _design(inputs: dict, D: dict) -> se.Design:
    return se.design(inputs[se.PARTITION], inputs[se.SETS], inputs[se.STRATA], D)


def _show_design(d: se.Design, settings: se.Settings) -> None:
    gate.say(f"Thiết kế: {len(d.cells)} ô; B = {settings.n_boot:,}; {settings.null:,} lần lặp mỗi ô giả thuyết không, "
             f"{settings.power:,} mỗi ô công suất; hạt giống = {se.BASE_SEED} + {se.SEED_STEP} × ô + lần lặp")
    gate.say(f"Mô hình lõi (thứ tự của configs/extension.yaml): {', '.join(d.core)}")
    for r in d.rows:
        gate.say(f"  ô {se.cells_text(r.cells)}: {r.line.label} | {len(r.models)} mô hình | {r.n_items} mẩu | "
                 f"{se.scenario_text(r.line, r.kind, r.foreign, r.expected)} | tham số nước ngoài {r.foreign!r} | "
                 f"Σ w ρ = {r.multiplier:.4f} | Δ kỳ vọng {r.expected:.6f}")


def _fingerprint(sha: dict, struct: pd.DataFrame, settings: se.Settings) -> tuple[str, dict]:
    parts = dict(sha) | {"struct": se.struct_digest(struct)}
    parts |= {rel: _sha(ROOT / rel) for rel in ("configs/extension.yaml", *se.SIMULATOR_CODE)}
    parts |= {"generator": json.dumps(cf.DEFAULT_EFFECT, sort_keys=True), "settings": json.dumps(list(settings)),
              "numpy": np.__version__, "pandas": pd.__version__, "scipy": scipy.__version__}
    return se.fingerprint(parts), parts


def _load_checkpoint(path: Path, fp: str, wanted: set) -> tuple[dict, int]:
    """Finished replicates of this fingerprint that the run needs; the number of other lines (ignored)."""
    done, other = {}, 0
    if path.is_file():
        for line in path.read_bytes().decode("utf-8").splitlines():
            if not line.strip():
                continue
            try:
                r = json.loads(line)
                key = (int(r["cell"]), int(r["rep"]))
            except (ValueError, KeyError, TypeError):
                other += 1                     # a line cut off when a run was stopped
                continue
            if r.get("fp") == fp and key in wanted:
                done[key] = r
            else:
                other += 1
    return done, other


def _run(ctx: dict, todo: list, n_boot: int, workers: int, keep) -> None:
    """Every replicate of `todo`, in order; `keep` gets each result as it arrives."""
    if workers <= 1:
        for cell, rep in todo:
            keep(se.replicate(ctx, cell, rep, n_boot))
        return
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(max_workers=workers, initializer=se.init_worker, initargs=(ctx,)) as ex:
        for r in ex.map(se.work, [(c, r, n_boot) for c, r in todo], chunksize=8):
            keep(r)


def cmd_simulate(a, root=None, fz=None, stated=None, settings=None) -> int:
    """`fz`, `stated` and `settings` are for tests with an invented item set: the frozen object, the numbers the
    design must give, and settings small enough to run in a test (never the table of the addendum)."""
    R = paths(root).root
    official = R / OUT
    if a.check is not None:
        if not 0 < a.check < 1:
            raise se.Stopped("--check cần một tỉ lệ lớn hơn 0 và nhỏ hơn 1")
        settings = se.Settings(se.N_BOOT, max(10, round(se.REGISTERED.null * a.check)),
                               max(10, round(se.REGISTERED.power * a.check)))
    settings = se.REGISTERED if settings is None else se.Settings(*settings)
    out = Path(a.out) if a.out else official
    if not out.is_absolute():
        out = R / out
    special = tuple(settings) != tuple(se.REGISTERED) or a.inputs is not None
    if special and out.resolve() == official.resolve():
        raise se.Stopped(f"{OUT} chỉ được ghi với thiết lập đã đăng ký và các tệp đầu vào ở đúng chỗ của chúng; "
                         "bản kiểm tra mã hoặc bản chạy với --inputs phải dùng --out tới một nơi khác")
    inputs, sha = _read_inputs(R, Path(a.inputs) if a.inputs else None)
    if fz is None:
        from vnsoc.run.engine import verify_registered

        verify_registered("analysis", None, se.REGISTERED_INPUTS)
        fz = bf.load_frozen()              # checks the frozen files and every registered input
    D = ax.design()
    struct = pa.structure_from_meta(fz.meta)
    del fz
    d = _design(inputs, D)
    _show_design(d, settings)
    diffs = se.stated_differences(d, stated)
    for x in diffs:
        gate.say(f"LỆCH so với Addendum 7: {x}")
    if diffs:
        gate.say("KHÔNG CHẠY: thiết kế tính từ các tệp đầu vào khác các số Addendum 7 in ở mục 3. Báo tác giả.")
        return 1
    ctx = se.context(struct, d)
    fp, parts = _fingerprint(sha, struct, settings)
    jobs = se.jobs(d, settings)
    ck = (R / CHECKPOINT) if out.resolve() == official.resolve() else out.with_name(out.name + ".reps.jsonl")
    done, other = _load_checkpoint(ck, fp, set(jobs))
    todo = [j for j in jobs if j not in done]
    run = se.RUN_REGISTERED if tuple(settings) == tuple(se.REGISTERED) else se.RUN_CHECK
    gate.say(f"Lần chạy: {run}. Dấu vân tay {fp[:16]} (tệp đầu vào, cấu trúc đóng băng, mã, thiết lập).")
    gate.say(f"{len(jobs):,} lần lặp; đã có {len(done):,} trong {ck.name}"
             + (f" (bỏ qua {other:,} dòng của lần chạy khác)" if other else "") + f"; còn {len(todo):,}")
    if a.dry_run:
        for k, v in sorted(parts.items()):
            gate.say(f"  {k}: {v}")
        gate.say("--dry-run: không mô phỏng, không ghi gì.")
        return 0
    workers = max(1, min(int(a.workers), MAX_WORKERS))
    ck.parent.mkdir(parents=True, exist_ok=True)
    t0, n = time.time(), 0
    with ck.open("ab") as h:
        def keep(r: dict) -> None:
            nonlocal n
            done[(r["cell"], r["rep"])] = r
            h.write((json.dumps({**r, "fp": fp}, ensure_ascii=False) + "\n").encode("utf-8"))
            h.flush()
            n += 1
            if n % 200 == 0 or n == len(todo):
                gate.say(f"  {n:,}/{len(todo):,} lần lặp ({time.time() - t0:.0f} giây, {workers} tiến trình)")

        _run(ctx, todo, settings.n_boot, workers, keep)
    rows = se.summarise(d, done.values(), settings, fingerprint=fp)
    for r in rows:
        gate.say(f"  ô {r['cell']}: {r['count']}/{r['replicates']} ({r['event']}); trung bình ước lượng "
                 f"{r['mean_estimate']:.5f}, kỳ vọng {r['expected_delta']:.5f}, MCSE {r['mcse']:.5f}"
                 + ("" if r["mean_within_3_mcse"] else "  <-- ngoài 3 MCSE"))
    bad = se.failed_checks(rows)
    if bad:
        gate.say(f"KHÔNG GHI BẢNG: kiểm tra bộ mô phỏng không đạt ở ô {[r['cell'] for r in bad]} (trung bình ước lượng "
                 "cách kỳ vọng hơn 3 MCSE). Các lần lặp vẫn nằm trong tệp điểm dừng. Báo tác giả.")
        return 1
    data = se.table_csv(rows)
    if out.resolve() == official.resolve() and out.is_file() and out.read_bytes() != data:
        gate.say(f"KHÔNG GHI {OUT}: tệp đã có với nội dung khác. Bảng được cố định bằng SHA-256; xóa tệp cũ nếu thật sự "
                 "cần dựng lại (số đếm sẽ như cũ, thời gian máy và ngày chạy thì khác).")
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    gate.say(se.addendum_markdown(rows))
    total = se.registered_seconds(rows)
    gate.say(f"Thời gian máy của lần chạy này: {se.machine_time_text(sum(r['machine_seconds'] for r in rows))}. "
             f"Ước lượng cho thiết lập đã đăng ký: {total / 3600:.1f} giờ tiến trình "
             f"(khoảng {total / 3600 / MAX_WORKERS:.1f} giờ với {MAX_WORKERS} tiến trình).")
    gate.say(f"Đã ghi {out} ({run}); SHA-256 {hashlib.sha256(data).hexdigest()}")
    gate.say("Chưa ghi khóa registry nào: các khóa size.e1.* chỉ được ghi bằng lệnh `keys`, sau khi Addendum 7 đã nộp.")
    return 0


def cmd_table(a, root=None, fz=None, stated=None, settings=None) -> int:  # noqa: ARG001 - one signature for all
    p = Path(a.table) if a.table else paths(root).root / OUT
    gate.say(se.addendum_markdown(se.read_table(p)))
    return 0


def cmd_keys(a, root=None, fz=None, stated=None, settings=None) -> int:  # noqa: ARG001 - the command takes no option
    g = gate.require_filed(root, need=[OUT, *se.INPUTS])     # first line: record, hash list, code, table, input files
    from vnsoc.run.engine import verify_registered

    verify_registered("analysis", None, se.REGISTERED_INPUTS)
    rows = se.read_table(g.root / OUT, registered=True)
    inputs, _ = _read_inputs(g.root, None)
    d = _design(inputs, ax.design())
    diffs = se.stated_differences(d, stated) + se.differs_from_design(rows, d)
    if diffs:
        raise Mismatch(f"bảng đã nộp {OUT} không khớp thiết kế tính từ các tệp đầu vào đã nộp hoặc các số của "
                       f"Addendum 7; không ghi khóa nào: {diffs[:5]}")
    K = se.keys(rows)
    for key, (value, display, note) in K.rows.items():
        numbers.put(key, value, display, note=note, root=g.root)
    res = {"analysis": "S2 part A, size of the E1 rule, simulated before grading (Addendum 7, section 3)",
           "written_by": WRITTEN_BY, "reads": "frozen structure and files computed from frozen atoms; no answer",
           "gate": g, "table": {"path": OUT, "sha256": g["code"][OUT], "fingerprint": rows[0]["fingerprint"]},
           "inputs": {rel: g["code"][rel] for rel in se.INPUTS},
           "keys": {k: {"value": v, "display": disp} for k, (v, disp, _) in K.rows.items()},
           "fixed_text": {"title": se.TITLE, "null": se.NULL_TEXT, "ambiguous_lines": se.HEAD_BELOW,
                          "power_lines": se.HEAD_POWER, "notes": list(se.NOTES), "beside_e1": se.BESIDE_E1,
                          "what_the_result_can_do": se.WHAT_IT_CAN_DO},
           "markdown": se.addendum_markdown(rows)}
    out = g.root / RECORD
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes((json.dumps(res, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    gate.say(f"Đã ghi {len(K)} khóa {se.PREFIX}.* và {RECORD}.")
    return 0


def main(argv=None, root=None, fz=None, stated=None, settings=None) -> int:
    ap = argparse.ArgumentParser(prog="size_extension")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("simulate", help="mô phỏng ba mươi ô của mục 3 (không đọc câu trả lời nào); ghi bảng CSV")
    s.add_argument("--out", default=None, help=f"ghi bảng ở nơi khác thay vì {OUT}")
    s.add_argument("--inputs", default=None, help="thư mục chứa ba tệp đầu vào (theo tên tệp); cần --out")
    s.add_argument("--workers", type=int, default=2, choices=range(1, MAX_WORKERS + 1), help="số tiến trình (1-4)")
    s.add_argument("--check", type=float, default=None,
                   help="kiểm tra mã: tỉ lệ số lần lặp (0-1); cần --out; không phải bảng của Addendum 7")
    s.add_argument("--dry-run", action="store_true", help="chỉ in thiết kế và so với Addendum 7; không mô phỏng")
    t = sub.add_parser("table", help="in bảng của mục 3 từ tệp CSV")
    t.add_argument("--table", default=None, help=f"tệp CSV cần in (mặc định {OUT})")
    sub.add_parser("keys", help="qua cổng Addendum 7: ghi các khóa size.e1.* từ bảng đã nộp")
    a = ap.parse_args(argv)
    return {"simulate": cmd_simulate, "table": cmd_table, "keys": cmd_keys}[a.cmd](a, root, fz, stated, settings)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (gate.Refused, se.Stopped, Mismatch) as e:
        raise SystemExit(str(e)) from None
