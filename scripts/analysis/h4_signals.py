"""Driver of analysis S6 of Addendum 7: H4 without the citation check (post hoc, exploratory).
Analysis code: vnsoc.analysis.h4_signals. Plan: review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md,
section S6; addendum draft: addendum7_draft_stored.md, sections 1.3, 4.0 and 4.4 (the addendum governs).
Written by an AI agent (Claude) on 24 December 2026; no person has checked this code.

  run   Gated: refused unless Addendum 7 is on file and the code is the filed code (addendum7_gate.require_filed,
        the first line of the command). It reads the main frame (data/processed/analysis_main_dr9/frame.parquet,
        grader 1.4.0) through the gate and computes
          - the registered H4 again, with the group rebuilt from the three signals s1, s2 and s3, and
          - RR_12, the same call with the group rebuilt from s1 and s2 only (the citation check s3 left out),
        with the registered number of resamples and seed (confirmatory.N_BOOT, confirmatory.BOOT_SEED; there is
        no option to change them), guideline clusters and the registered interval. Assertions, before anything is
        written (h4_signals.check): the first computation shows the numbers the addendum prints for the registered
        H4 and agrees to 0.001 with the registry keys h4.rr_mh and h4.rr_ci; the registered group is the group
        rebuilt from the three signals; answers move from disagree to agree only. It prints the number of answers
        that move from disagree to agree and the registered counts of missing inputs, writes
        results/tables/h4_signals.json and then the registry keys h4x.* (names: h4_signals.KEYS).
        No P value is printed, stored or registered, and no decision is taken. Running it again gives the same
        file and the same keys.

It reads no raw model output (data/runs/) and no extension table.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/h4_signals.py run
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
from vnsoc.analysis import confirmatory as cf  # noqa: E402
from vnsoc.analysis import h4_signals as hs  # noqa: E402
from vnsoc.analysis import results_main as rm  # noqa: E402

OUT = "results/tables/h4_signals.json"            # relative to the root; the plan names no output file for S6
REGISTRY = "results/numbers.json"                 # read for the registered H4 keys; written only by numbers.put


def registry(root: Path) -> dict:
    """The registry of the root, for the check against the registered H4 keys ({} without the file)."""
    p = root / REGISTRY
    if not p.is_file():
        return {}
    reg = json.loads(p.read_bytes().decode("utf-8"))
    return reg if isinstance(reg, dict) else {}


def report(res: dict, checked: dict, n_keys: int) -> None:
    """The printed fields of section 4.4: the answers that move from disagree to agree and the registered counts of
    missing inputs, with the row and the fixed sentence. No P value."""
    x, mv, mi, got = res["h4x"], res["moves"], res["missing_inputs"], checked["recomputed"]
    gate.say(f"S6 (Addendum 7, mục {hs.SECTION}): {hs.TITLE} [KHÁM PHÁ, hậu nghiệm: {hs.LABEL}]")
    gate.say(f"  kiểm tra: H4 đã đăng ký tính lại với ba tín hiệu = {rm.vnum(got['rr'], 2)} "
             f"({rm.vci(got['ci_lo'], got['ci_hi'], 2)}); khớp số in trong addendum và các khóa "
             f"{', '.join(checked['registry_keys'].values())} (lệch không quá {rm.vnum(checked['tolerance'], 3)})")
    gate.say(f"  RR_12 (bất đồng = s1 hoặc s2): {rm.vnum(x['rr'], 2)} ({rm.vci(x['ci_lo'], x['ci_hi'], 2)}); "
             f"quy tắc khoảng: {hs.INTERVAL_RULE} [{x['method']}; {rm.vint(x['n_clusters'])} cụm; "
             f"B = {rm.vint(x['n_boot'])}; seed {x['seed']}]")
    gate.say(f"  câu nêu giá trị trong ước lượng: {rm.vint(x['n_responses'])} (bất đồng {rm.vint(x['n_disagree'])}, "
             f"đồng thuận {rm.vint(x['n_agree'])})")
    gate.say("  số câu chuyển từ bất đồng (disagree) sang đồng thuận (agree) khi bỏ s3: "
             f"{rm.vint(mv['disagree_to_agree'])} câu của ước lượng; ngoài ước lượng (câu không nêu giá trị): "
             f"{rm.vint(mv['disagree_to_agree_no_value'])}")
    gate.say("  số đầu vào thiếu theo định nghĩa đã đăng ký (tín hiệu không bật): "
             + "; ".join(f"{s}: {rm.vint(mi[s]['answers'])} câu của ước lượng, {rm.vint(mi[s]['served'])} trong mọi "
                         "câu phục vụ" for s in hs.MISSING_INPUTS))
    gate.say(f"  câu cố định: {hs.running_text(res['sentence'])}")
    gate.say(f"  mệnh đề cho bản dài: {hs.running_text(res['clause'])}")
    gate.say(f"  đã ghi {OUT} và {n_keys} khóa h4x.*")


def cmd_run(a, root=None) -> int:  # noqa: ARG001 - the command has no option
    g = gate.require_filed(root)                  # first line: the record, the hash list, this driver and its module
    frame = gate.read_frame(g, hs.FRAME, columns=list(hs.COLUMNS))
    res = hs.analyse(frame, n_boot=cf.N_BOOT, seed=cf.BOOT_SEED)      # the registered resamples and seed
    checked = hs.check(res, registry(g.root))     # CheckFailed: nothing is written
    rows = hs.keys(res)
    doc = {"gate": g, **hs.document(res, checked)}
    out = g.root / OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes((json.dumps(doc, ensure_ascii=False, indent=1, allow_nan=False) + "\n").encode("utf-8"))
    for key, (value, display, note) in rows.items():
        numbers.put(key, value, display, note=note, root=g.root)
    report(res, checked, len(rows))
    return 0


def main(argv=None, root=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_subparsers(dest="cmd", required=True).add_parser("run", help="gated: H4 without the citation check")
    a = ap.parse_args(argv)
    return {"run": cmd_run}[a.cmd](a, root)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (gate.Refused, hs.CheckFailed) as e:
        raise SystemExit(str(e)) from None
