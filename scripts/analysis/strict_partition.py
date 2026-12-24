"""Driver of S1 of Addendum 7: the strict rule as a partition of the H1 items. Analysis code:
vnsoc.analysis.strict_partition. Plan: review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md, section S1;
addendum draft (it governs): addendum7_draft_stored.md, sections 1.3, 2.0, 2.1, 2.4, 4.0 and 4.1.
Written by an AI agent (Claude) on 24 December 2026; no person has checked this code.

  partition   Frozen atoms only (and the registered errata file); reads no answer; may run before the filing
              record. Writes the partition file data/interim/addendum7/strict_partition_v1.csv and prints the counts
              and the handicap factors beside what the addendum states. Writes no registry key. When a count differs
              from the addendum, every difference is printed, the exit status is 1 and the official file is not
              written; a file named with --out is written, so that the items can be inspected.
  main        Gated (addendum7_gate.require_filed; the partition file and the size table must be the filed ones).
              Main frame (grader 1.4.0), the three main models: the strict Delta of the clean and of the ambiguous
              part, each with the family-cluster registered interval and, beside it, guideline clusters and the
              errata-corrected set. The recombination check is an assertion: the response-weighted mean of the two
              parts must equal the registered strict Delta (registry key h1.strict_sym_delta) to 0.001; when it
              fails nothing is written. Writes results/tables/strict_partition_main.json and the keys sp.*, the
              atoms-only ones included. Rows are labelled "exploratory, post hoc".
  extension   Gated, once, after E1 to E4 (addendum7_gate.extension_gate: filed, then results/extension/summary.json,
              then run once; a second run needs --rerun REASON, which is stored in the output). Rows of
              outcomes.parquet of the core models that E1 used, developer-balanced as E1. Writes
              results/extension/strict_partition.json and the keys ext.sp.*. Rows are labelled "pre-specified, not
              independent of the main results"; the decision on E1 is not touched.

The number of resamples (10,000) and the seed (20261001) are the registered ones; no option changes them.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/strict_partition.py partition [--out FILE]
  ... strict_partition.py main
  ... strict_partition.py extension [--rerun "reason"]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import addendum7_gate as gate  # noqa: E402
from vnsoc.analysis import build_frame as bf  # noqa: E402
from vnsoc.analysis import confirmatory as cf  # noqa: E402
from vnsoc.analysis import extension as ax  # noqa: E402
from vnsoc.analysis import strict_partition as sp  # noqa: E402
from vnsoc.paths import paths  # noqa: E402
from vnsoc.run import filing7  # noqa: E402

OUT_MAIN = "results/tables/strict_partition_main.json"
OUT_EXTENSION = "results/extension/strict_partition.json"
WRITTEN_BY = "code written by an AI agent (Claude); no person has checked it"


def _plain(x):
    return x.item() if hasattr(x, "item") else str(x)


def _write(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(obj, ensure_ascii=False, indent=1, default=_plain) + "\n").encode("utf-8"))


def _show_atoms(c: dict, h: dict) -> None:
    gate.say(f"Tập H1: {c['n_items']} mẩu, {c['n_families']} nhóm xung đột, {c['n_guidelines']} hướng dẫn")
    for p in sp.PARTS:
        x = c["parts"][p]
        gate.say(f"  {p}: {x['n_items']} mẩu, {x['n_families']} nhóm, {x['n_guidelines']} hướng dẫn; sau errata "
                 f"{x['n_items_errata']} mẩu")
    gate.say(f"  nhóm xung đột nằm ở cả hai phần: {c['n_families_both']}")
    gate.say(f"Giá trị nước ngoài bị gắn cờ: {h['n_foreign_flagged']} (không bị: {h['n_foreign_unflagged']}); "
             f"trọng số mồi bị gắn cờ: {h['decoy_weight_flagged']} (không bị: {h['decoy_weight_unflagged']})")
    gate.say("Hệ số của p trong Δ chặt kỳ vọng khi trả lời ngẫu nhiên: "
             + "; ".join(f"{k} {v:.4f}" for k, v in h["factor"].items()))
    gate.say(f"Mẩu mà mọi giá trị nước ngoài bị gắn cờ: {h['n_all_flagged']}; trong đó còn giữ mồi: "
             f"{h['n_all_flagged_keep_decoy']}")


def _show_rows(res: dict) -> None:
    gate.say(f"{res['table']}, {res['title']} — {res['study']}; nhãn: {res['label']}; {res['n_models']} mô hình")
    for r in res["rows"]:
        gate.say(f"  {r['part']}: N = {r['n_items']} mẩu, {r['n_answers']} câu; Δ = {r['delta']:.4f} "
                 f"({r['lo']:.4f} đến {r['hi']:.4f}); {r['interval_rule']}; {r['verdict']}")
        g, e = r["guideline"], r["errata"]
        gate.say(f"    đi kèm, không có câu riêng: {g['interval_rule']}: {g['lo']:.4f} đến {g['hi']:.4f}")
        gate.say(f"    đi kèm, không có câu riêng: tập đã sửa errata ({e['n_items']} mẩu): Δ = {e['delta']:.4f} "
                 f"({e['lo']:.4f} đến {e['hi']:.4f}); {e['interval_rule']}")
        if "withdrawn" in r:
            w = r["withdrawn"]
            gate.say(f"    số lần khớp bị rút trên mẩu sạch: {w['total']} (giá trị nước ngoài {w['foreign']}, mồi "
                     f"{w['decoy']})")
        if "power" in r:
            x = r["power"]
            gate.say(f"    công suất mô phỏng ở hiệu ứng vừa (Δ chặt thật {x['true_delta']:.4f}): {x['count']}/"
                     f"{x['replicates']}" + (f" [{x['label']}]" if x["label"] else ""))
        if "random_x" in r:
            x = r["random_x"]
            gate.say(f"    X = {x['count']} trong {x['replicates']} nghiên cứu mô phỏng (cụm theo hướng dẫn: "
                     f"{x['guideline_count']})" + (f" [{x['label']}]" if x["label"] else ""))
        for s in r["sentences"]:
            gate.say(f"    câu: {s}")
        for s in r["notes"]:
            gate.say(f"    ghi chú: {s}")
        if r.get("note_after_row"):
            gate.say(f"    sau hàng: {r['note_after_row']}")
    gate.say(f"  dưới bảng: {res['line_under_table']}")


def cmd_partition(a, root=None, fz=None, design=None) -> int:  # noqa: ARG001 - one signature for the three commands
    fz = fz or bf.load_frozen()
    table = sp.partition(fz, sp.errata_leaving(fz.root))
    c, h = sp.counts(table), sp.handicap(table)
    _show_atoms(c, h)
    official = paths(root).root / sp.PARTITION
    out = Path(a.out) if a.out else official
    data = sp.partition_text(table).encode("utf-8")
    diffs = sp.stated_differences(c, h)
    for x in diffs:
        gate.say(f"LỆCH so với Addendum 7: {x}")
    if diffs and out.resolve() == official.resolve():
        gate.say(f"KHÔNG GHI {sp.PARTITION}: các số đếm khác Addendum 7. Dùng --out để ghi ra nơi khác và xem các mẩu.")
        return 1
    if out.exists() and out.read_bytes() != data:
        gate.say(f"KHÔNG GHI {out.name}: tệp đã có với nội dung khác. Tệp phân hoạch được cố định bằng SHA-256; "
                 "xóa tệp cũ hoặc dùng --out nếu thật sự cần dựng lại.")
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    gate.say(f"Đã ghi {out.name}: {len(table)} mẩu, SHA-256 {filing7.sha256(out)}. Không ghi khóa registry nào.")
    return 1 if diffs else 0


def cmd_main(a, root=None, fz=None, design=None) -> int:  # noqa: ARG001
    g = gate.require_filed(root, need=sp.NEED)                   # first line: the record, the hashes, the two data files
    frame = gate.read_frame(g, "main")
    fz = fz or bf.load_frozen()
    table = sp.read_partition(g.root / sp.PARTITION)
    index = sp.build_index(fz)
    differ = sp.same_partition(table, sp.partition(fz, table.loc[table["errata_leaves"], "atom_id"], index))
    if differ:
        raise sp.Stopped(f"tệp phân hoạch khác phân hoạch tính lại từ mẩu đóng băng ở {len(differ)} mẩu "
                         f"(ví dụ {differ[:3]})")
    size = sp.size_lines(sp.read_size_table(g.root / sp.SIZE_TABLE), sp.MAIN)
    registered = sp.registered_value(paths(g.root).numbers)
    res = sp.main_study(bf.confirmatory_frame(frame), fz.atoms, index, table, registered=registered,
                        models=bf.MAIN_MODELS, n_boot=cf.N_BOOT, seed=cf.BOOT_SEED, size=size)
    rows = sp.registry_rows(res).rows
    _write(g.root / OUT_MAIN, {"analysis": "Addendum 7, S1, main-study rows (section 4.1)", "written_by": WRITTEN_BY,
                               "gate": g, **res})
    _show_rows(res)
    rec = res["recombination"]
    gate.say(f"  kiểm tra ghép lại: {rec['recombined']:.4f} so với {rec['registered_key']} = {rec['registered']} "
             f"(sai khác cho phép {rec['tolerance']}): đạt")
    for k, (v, disp, note) in rows.items():
        numbers.put(k, v, disp, note=note, root=g.root)
    gate.say(f"Đã ghi {OUT_MAIN} và {len(rows)} khóa sp.*")
    return 0


def cmd_extension(a, root=None, fz=None, design=None) -> int:  # noqa: ARG001
    g = gate.extension_gate(OUT_EXTENSION, a.rerun, root, need=sp.NEED)       # filed, then summary.json, then once
    d = gate.read_frame(g, "outcomes")
    D = design or ax.design()
    table = sp.read_partition(g.root / sp.PARTITION)
    size = sp.size_lines(sp.read_size_table(g.root / sp.SIZE_TABLE), sp.EXTENSION)
    res = sp.extension_study(d, table, g["summary"]["core_models"], D["developer"],
                             e1=g.summary["confirmatory"].get("E1"), n_core_design=len(D["core"]),
                             n_boot=cf.N_BOOT, seed=cf.BOOT_SEED, size=size)
    rows = sp.registry_rows(res).rows
    _write(g.root / OUT_EXTENSION, {"analysis": "Addendum 7, S1, extension rows (section 2.1)",
                                    "written_by": WRITTEN_BY, "gate": g, "run_once": g["run_once"], **res})
    _show_rows(res)
    for k, (v, disp, note) in rows.items():
        numbers.put(k, v, disp, note=note, root=g.root)
    gate.say(f"Đã ghi {OUT_EXTENSION} và {len(rows)} khóa ext.sp.*")
    return 0


def main(argv=None, root=None, fz=None, design=None) -> int:
    ap = argparse.ArgumentParser(prog="strict_partition", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("partition", help="frozen atoms only; writes the partition file; no registry key")
    p.add_argument("--out", default=None, help=f"write the partition file here instead of {sp.PARTITION}")
    sub.add_parser("main", help="gated; main frame; keys sp.*")
    e = sub.add_parser("extension", help="gated; once, after E1 to E4; keys ext.sp.*")
    e.add_argument("--rerun", default=None, help="reason for a second run; stored in the output")
    a = ap.parse_args(argv)
    return {"partition": cmd_partition, "main": cmd_main, "extension": cmd_extension}[a.cmd](a, root, fz, design)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (gate.Refused, sp.Stopped) as e:
        raise SystemExit(str(e)) from None
