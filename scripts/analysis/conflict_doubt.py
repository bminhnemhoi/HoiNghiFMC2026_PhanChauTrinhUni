"""Driver of S3 of Addendum 7: pairing quality on conflict pairs and the excess by AI-audit doubt. Analysis code:
vnsoc.analysis.conflict_doubt. Plan: review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md, section S3;
addendum draft (it governs): addendum7_draft_stored.md, sections 1.3, 4.0 and 4.2.
Written by an AI agent (Claude) on 24 December 2026; no person has checked this code.

  audit   Audit files and frozen atoms only; reads no answer; may run before the filing record. Part (a): the pass
          rate of the AI pairing check by stratum of conflict_status. The bounds of part (b):
          atom_rules.false_conflict_bound with the conflict-pair rate beside the registered call. The doubt strata of
          part (c). Writes the strata file data/interim/addendum7/doubt_strata_v1.csv and
          results/tables/conflict_doubt_audit.json, and prints every count beside what the addendum states. Writes no
          registry key. When a count differs from the addendum, every difference is printed, the exit status is 1
          and nothing is written to the official places; with --out DIR both files are written to DIR, so that the
          items can be inspected. An existing strata file with other content is never replaced.
  delta   Gated (addendum7_gate.require_filed; the strata file and the size table must be the filed ones). Main
          frame (grader 1.4.0), the main models: part (c), the registered Δ of G0 and of G1 with the family-cluster
          registered interval (it governs the sentence), guideline clusters beside, the strict Δ and Δ_G0 − Δ_G1 as
          table entries; and the tipping point of part (b), recomputed. Parts (a) and the bounds are computed again
          from the audit files and must still be the numbers the addendum states; otherwise nothing is written.
          The Δ and the strict Δ of the whole H1 set and the tipping point are compared with the reported keys
          (h1.delta, h1.strict_sym_delta, h1.tipping_point) when the registry holds them: a difference is printed
          as a warning and stored, and changes no number.
          Writes results/tables/conflict_doubt.json, conflict_doubt_delta.csv, conflict_doubt_bound.csv and the keys
          dbt.*, those of the audit files included. Rows are labelled "exploratory, post hoc". No decision.

The number of resamples (10,000) and the seed (20261001) are the registered ones; no option changes them.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/conflict_doubt.py audit [--out DIR]
  ... conflict_doubt.py delta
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
from vnsoc.analysis import atom_rules as ar  # noqa: E402
from vnsoc.analysis import build_frame as bf  # noqa: E402
from vnsoc.analysis import confirmatory as cf  # noqa: E402
from vnsoc.analysis import conflict_doubt as cd  # noqa: E402
from vnsoc.paths import paths  # noqa: E402

OUT_AUDIT = "results/tables/conflict_doubt_audit.json"
OUT = "results/tables/conflict_doubt.json"
OUT_DELTA = "results/tables/conflict_doubt_delta.csv"
OUT_BOUND = "results/tables/conflict_doubt_bound.csv"
WRITTEN_BY = "code written by an AI agent (Claude); no person has checked it"
SECTION = "Addendum 7, section 4.2 (S3 of the plan)"


def _write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def _json(obj) -> bytes:
    return (json.dumps(cd.plain(obj), ensure_ascii=False, indent=1) + "\n").encode("utf-8")


def _show_audit(A: dict, view: dict, diffs: list) -> None:
    c, h = A["pairs"]["strata"]["conflict"], A["pairs"]["conflict_h1"]
    gate.say("Phần (a) — tỉ lệ đạt của kiểm cặp bằng AI, theo tầng conflict_status (khoảng chính xác 95%):")
    for st, r in A["pairs"]["strata"].items():
        gate.say(f"  {st}: {r['k']}/{r['n']} = {r['p']:.3f} ({r['lo']:.3f} đến {r['hi']:.3f})")
    a = A["pairs"]["all"]
    gate.say(f"  mọi cặp (như đã đăng ký): {a['k']}/{a['n']} = {a['p']:.3f}")
    gate.say(f"  cặp xung đột nằm trên mẩu H1: {h['n']}, trong đó đạt {h['k']}; cặp xung đột không đạt: "
             f"{c['n_fail']}, trong đó không đạt ở same_question: {c['n_fail_same_question']}")
    gate.say("Phần (b) — cận của số xung đột giả (atom_rules.false_conflict_bound):")
    for name in ("conflict_pair", "registered"):
        b = A["bounds"][name]
        gate.say(f"  {name} {tuple(b['args'])}: cận cặp {b['u_pairs']:.3f}, hợp {b['u_union']:.3f}, "
                 f"{b['false_conflicts']:.2f} → {b['false_conflicts_n']} mẩu")
    if "strata" in A:
        gate.say("Phần (c) — tầng nghi ngờ (verdict unsure hoặc fail ở lượt A hoặc B):")
        for s in cd.STRATA:
            x = A["strata"][s]
            gate.say(f"  {s}: {x['n_items']} mẩu, {x['n_families']} nhóm xung đột, {x['n_guidelines']} văn bản")
        f = A["strata"]["fail_only"]
        gate.say(f"  nếu chỉ tính fail (không dùng): {f['G0']} và {f['G1']}")
    gate.say(f"So với Addendum 7: {len(view) - len(diffs)}/{len(view)} số khớp")
    for d in diffs:
        gate.say(f"LỆCH so với Addendum 7: {d['name']}: văn bản nêu {d['stated']!r}, tệp cho {d['found']!r}")


def cmd_audit(a, root=None, fz=None, stated=None) -> int:
    """No gate: this command reads audit files and frozen atoms only and writes no registry key."""
    r = paths(root).root
    fz = fz or bf.load_frozen()
    stated = cd.STATED if stated is None else stated
    A = cd.audit(r, fz.meta)
    view = cd.stated_view(A["pairs"], A["bounds"], A["strata"])
    diffs = cd.check_stated(view, stated)
    _show_audit(A, view, diffs)
    out_dir = Path(a.out) if a.out else None
    strata_path = out_dir / Path(cd.STRATA_FILE).name if out_dir else r / cd.STRATA_FILE
    json_path = out_dir / Path(OUT_AUDIT).name if out_dir else r / OUT_AUDIT
    if diffs and out_dir is None:
        gate.say(f"KHÔNG GHI {cd.STRATA_FILE}: các số đếm khác Addendum 7. Dùng --out để ghi ra nơi khác và xem.")
        return 1
    data = cd.strata_csv(A["strata_rows"])
    if strata_path.exists() and strata_path.read_bytes() != data:
        gate.say(f"KHÔNG GHI {strata_path.name}: tệp đã có với nội dung khác. Tệp tầng được cố định bằng SHA-256; "
                 "xóa tệp cũ hoặc dùng --out nếu thật sự cần dựng lại.")
        return 1
    _write(strata_path, data)
    rows = A.pop("strata_rows")
    _write(json_path, _json({"module": "conflict_doubt", "command": "audit", "written_by": WRITTEN_BY,
                             "section": SECTION, "label": cd.LABEL, "reads": "audit files and frozen atoms; no answer",
                             **A, "strata_file": {"path": cd.STRATA_FILE, "sha256": cd.sha256(strata_path),
                                                  "n_rows": len(rows), "columns": list(cd.STRATA_COLUMNS)},
                             "stated": {"reproduced": not diffs, "differences": diffs, "found": view},
                             "sentences": cd.sentences()}))
    gate.say(f"Đã ghi {strata_path.name} ({len(rows)} mẩu, SHA-256 {cd.sha256(strata_path)}) và {json_path.name}. "
             "Không ghi khóa registry nào.")
    return 1 if diffs else 0


def _resamples(root: Path) -> tuple[int, int]:
    """The registered number of resamples and seed, read from confirmatory at call time. In the repository itself
    nothing else is accepted; a throw-away root of a test may run with fewer resamples."""
    n, seed = int(cf.N_BOOT), int(cf.BOOT_SEED)
    if (n, seed) != (cd.N_BOOT, cd.BOOT_SEED) and Path(root).resolve() == paths(None).root:
        raise cd.Stopped(f"số lần lấy mẫu lại và hạt giống phải là {cd.N_BOOT} và {cd.BOOT_SEED} như đã đăng ký, "
                         f"đang là {n} và {seed}")
    return n, seed


REPORTED = ("h1.delta", "h1.strict_sym_delta", "h1.tipping_point")


def _reported(root: Path, D: dict, T: dict) -> dict:
    """What this run gives for the whole H1 set beside the keys that were reported from the same frame. A guard on
    the frame, not a result: no new number comes from it."""
    p = root / "results" / "numbers.json"
    reg = json.loads(p.read_bytes().decode("utf-8")) if p.is_file() else {}
    got = (round(D["whole_set"]["delta"], 4), round(D["whole_set"]["strict_delta"], 4), T["t_star"])
    out = {}
    for key, value in zip(REPORTED, got):
        was = (reg.get(key) or {}).get("value")
        out[key] = {"registry": was, "this_run": value, "same": None if was is None else bool(was == value)}
    return out


def _show_delta(res: dict) -> None:
    D, T, W = res["delta"], res["tipping"], res["power"]
    gate.say(f"Phần (c) — Δ theo tầng nghi ngờ; nhãn: {cd.LABEL}; mô hình: {', '.join(D['models'])}")
    for s in cd.STRATA:
        reg, gl, st = D[s]["registered"], D[s]["guideline"], D[s]["strict"]
        gate.say(f"  {s} ({res['strata'][s]['n_items']} mẩu, {reg['n_answers']} câu): Δ đăng ký = {reg['delta']:.4f} "
                 f"({reg['lo']:.4f} đến {reg['hi']:.4f}); {reg['n_clusters']} nhóm xung đột; {reg['rule']}")
        gate.say(f"    đi kèm, không có câu riêng: {gl['n_clusters']} văn bản; {gl['rule']}: {gl['lo']:.4f} đến "
                 f"{gl['hi']:.4f}")
        gate.say(f"    ô của bảng, không có câu: Δ chặt = {st['delta']:.4f} ({st['lo']:.4f} đến {st['hi']:.4f}); "
                 f"{st['rule']}")
    df = D["difference"]
    gate.say(f"  ô của bảng, không có câu: Δ_G0 − Δ_G1 = {df['delta']:.4f} ({df['lo']:.4f} đến {df['hi']:.4f}); "
             f"{df['n_clusters']} nhóm xung đột lấy mẫu lại chung; {df['rule']}")
    gate.say(f"  công suất mô phỏng của G0 (Δ thật {W['true_delta']:.4f}): {W['count']}/{W['replicates']}")
    gate.say(f"Phần (b) — điểm lật tính lại: t* = {T['t_star']}; số xung đột giả có thể có: cận đăng ký "
             f"{T['plausible']['registered']:.2f}, cận theo tỉ lệ cặp xung đột {T['plausible']['conflict_pair']:.2f}")
    for name, x in res["sentences"].items():
        if x:
            gate.say(f"  câu ({name}): {x['running_text']}")


def cmd_delta(a, root=None, fz=None, stated=None) -> int:  # noqa: ARG001 - one signature for the two commands
    g = gate.require_filed(root, need=cd.NEED)                   # first line: the record, the hashes, the two data files
    n_boot, seed = _resamples(g.root)
    fz = fz or bf.load_frozen()
    stated = cd.STATED if stated is None else stated
    rows = cd.read_strata(g.root / cd.STRATA_FILE)
    strata = cd.strata_counts(rows, fz.meta)
    A = cd.audit_pairs(g.root, fz.meta.index[fz.meta["in_h1"].astype(bool)])
    view = cd.stated_view(A["pairs"], A["bounds"], strata)
    diffs = cd.check_stated(view, stated)
    if diffs:
        raise cd.Stopped("các số đếm từ tệp kiểm và tệp tầng khác Addendum 7, không ghi gì: "
                         + "; ".join(f"{d['name']}: nêu {d['stated']!r}, tệp cho {d['found']!r}" for d in diffs))
    power = cd.g0_power(cd.read_csv(g.root / cd.SIZE_TABLE))
    conf = bf.confirmatory_frame(gate.read_frame(g, "main"))
    index = ar.moh_value_index(fz.atoms.values(), scope=ar.STRICT_PRIMARY, drugs=fz.synonyms, combos=fz.combos)
    D = cd.deltas(conf, cd.stratum_items(rows), fz.atoms, index, n_boot=n_boot, seed=seed)
    T = cd.tipping(conf, A["bounds"], models=D["models"], n_boot=n_boot, seed=seed)
    # the registered tipping point that section 4.2 quotes: compared and printed, never a reason to change a number
    T["stated_registered"] = stated.get("tipping.registered")
    T["reproduces_stated"] = T["stated_registered"] is None or T["t_star"] == T["stated_registered"]
    res = {"module": "conflict_doubt", "command": "delta", "written_by": WRITTEN_BY, "section": SECTION,
           "label": cd.LABEL, "caption_label": cd.LABEL, "decision": "none", "gate": g,
           "frame": {"path": gate.FRAMES["main"], "grader": "1.4.0"}, "n_boot": n_boot, "seed": seed,
           "inputs": {**A["inputs"], **{f: g["code"][f] for f in cd.NEED}},
           "pairs": A["pairs"], "bounds": A["bounds"], "strata": strata, "power": power, "delta": D, "tipping": T,
           "stated": {"reproduced": True, "found": view}}
    res["checks"] = _reported(g.root, D, T)
    res["sentences"] = cd.sentences(D)
    res["tables"] = {"delta": cd.table_delta(res), "bound": cd.table_bound(res),
                     "bound_prints": cd.TABLE_BOUND_NOTE}
    K = cd.keys(res)
    res["keys"] = list(K.rows)
    _write(g.root / OUT, _json(res))
    _write(g.root / OUT_DELTA, cd.csv_bytes(res["tables"]["delta"], cd.DELTA_COLUMNS))
    _write(g.root / OUT_BOUND, cd.csv_bytes(res["tables"]["bound"], cd.BOUND_COLUMNS))
    _show_delta(res)
    if not T["reproduces_stated"]:
        gate.say(f"CẢNH BÁO: t* tính lại ({T['t_star']}) khác giá trị đã đăng ký mà Addendum 7 nêu "
                 f"({T['stated_registered']}); cả hai được ghi trong {OUT}.")
    for key, c in res["checks"].items():
        if c["same"] is False:
            gate.say(f"CẢNH BÁO: {key} đã báo cáo là {c['registry']}, lần chạy này cho {c['this_run']} trên cùng tập "
                     f"H1: khung có thể không phải khung đã báo cáo; cả hai được ghi trong {OUT}.")
    for k, (v, disp, note) in K.rows.items():
        numbers.put(k, v, disp, note=note, root=g.root)
    gate.say(f"Đã ghi {OUT}, {OUT_DELTA}, {OUT_BOUND} và {len(K)} khóa dbt.*")
    return 0


def main(argv=None, root=None, fz=None, stated=None) -> int:
    ap = argparse.ArgumentParser(prog="conflict_doubt", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("audit", help="audit files and frozen atoms only; no gate; no registry key")
    p.add_argument("--out", default=None, help="write the strata file and the JSON to this folder instead of "
                   f"{cd.STRATA_FILE} and {OUT_AUDIT}")
    sub.add_parser("delta", help="gated: part (c) and the tipping point of part (b); writes the keys dbt.*")
    a = ap.parse_args(argv)
    return {"audit": cmd_audit, "delta": cmd_delta}[a.cmd](a, root, fz, stated)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (gate.Refused, cd.Stopped) as e:
        raise SystemExit(str(e)) from None
