"""S5, the blind-spot test of Addendum 7 (addendum draft: review/method_upgrade_2026-12-23/addendum7_draft_stored.md,
sections 2.3 and 4.5; plan: stored_upgrades_spec_v2.md, section S5). Functions: src/vnsoc/analysis/blindspot.py.
Written by an AI agent (Claude) on 24 December 2026; no person has checked this code.

Both commands read answer frames and write registry keys, so both start with the gate of Addendum 7
(vnsoc.analysis.addendum7_gate): refused until prereg/addenda/addendum_7_filed.json exists and every pinned file has
its SHA-256. Neither has an option that changes the number of resamples (B and the seed of configs/addendum5.yaml).

  main        the main-model rows (section 4.5; label "exploratory, post hoc"). Reads the frozen frame (grader 1.3.5)
              only to compute C_u there and to assert that it reproduces the registry keys a5.lang.* to 0.001; nothing
              is written when it does not. Then C_u, C_d, J and the supplementary table on the main frame (grader
              1.4.0) -> results/addendum7/blindspot_main.json and the keys bs.*
  extension   the extension rows (section 2.3; label "pre-specified, not independent of the main results"), for the
              models that E1 used. Refused without results/extension/summary.json; runs once: a second run needs
              --rerun "REASON", which is stored in the output. -> results/extension/blindspot.json and the keys
              ext.bs.*

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/blindspot.py main
  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/blindspot.py extension [--rerun "REASON"]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

try:
    import vnsoc  # noqa: F401
except ModuleNotFoundError:                                  # run as a script without PYTHONPATH=src
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import addendum7_gate as gate  # noqa: E402
from vnsoc.analysis import blindspot as bs  # noqa: E402
from vnsoc.analysis import build_frame as bf  # noqa: E402
from vnsoc.analysis import extension as ax  # noqa: E402

OUT_MAIN = "results/addendum7/blindspot_main.json"
OUT_EXT = "results/extension/blindspot.json"
REGISTRY = "results/numbers.json"
# registered code and constants that the rows rest on (configs/registered_inputs.yaml), checked before any frame is read
REGISTERED = ["src/vnsoc/analysis/addendum5.py", "configs/addendum5.yaml", "src/vnsoc/analysis/extension.py",
              "configs/extension.yaml"]


def _registered() -> dict:
    from vnsoc.run.engine import verify_registered

    return verify_registered("analysis", None, only=REGISTERED)


def _write(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(bs.jsonable(obj), ensure_ascii=False, indent=1, allow_nan=False) + "\n"
    path.write_bytes(text.encode("utf-8"))


def _put(K, root) -> None:
    for key, (value, display, note) in K.rows.items():
        numbers.put(key, value, display, note=note, root=root)


def _show(res: dict) -> None:
    for by, block in (("family", res["governing"]), ("guideline", res["companion"])):
        for c, r in block.items():
            if r["estimated"]:
                gate.say(f"  {bs.DEFINITION[c]} [{by}]: {r['estimate']:.4f} ({r['lo']:.4f} to {r['hi']:.4f}), "
                         f"{r['method']}, {r['n_clusters']} clusters, n = {r['n1']} / {r['n0']}")
            else:
                gate.say(f"  {bs.DEFINITION[c]} [{by}]: {r['display']}")


def cmd_main(a, root=None, fz=None) -> int:
    g = gate.require_filed(root)                             # first: the filing record and the pinned code
    cfg = bs.config()
    rs = bs.resamples(cfg)
    kw = {"B": rs["B"], "seed": rs["seed"]}
    pinned = _registered()
    models = list(cfg["models"])
    frozen = bf.confirmatory_frame(gate.read_frame(g, "frozen"), models=models)
    reg_path = g.root / REGISTRY
    registry = json.loads(reg_path.read_bytes().decode("utf-8")) if reg_path.is_file() else {}
    rep = bs.reproduce_a57(frozen, cfg, registry, **kw)
    bs.require_a57(rep)                                      # nothing is written unless A5.7 is reproduced
    gate.say(f"A5.7 on the {bs.FRAME['frozen']}: reproduced to {rep['tolerance']} ({len(rep['rows'])} keys)")
    fz = fz or bf.load_frozen()
    main = bf.confirmatory_frame(gate.read_frame(g, "main"), models=models)
    res = bs.analysis(main, fz, cfg, models=models, developer=bs.main_developers(models), kind="main",
                      index=bs.strict_index(fz), **kw)
    K = bs.build_keys(res, rep)
    out = {"module": "blindspot", "command": "main", "written_by": "code written by an AI agent; no person checked it",
           "label": bs.LABEL_MAIN, "generated": dt.datetime.now().isoformat(timespec="seconds"), "gate": g,
           "registered_inputs": pinned, "a57_reproduction": rep, "result": res,
           "table": {"name": bs.TABLE, "note": bs.TABLE_NOTE, "rows": bs.table_layout(res, rep)},
           "keys": list(K.rows)}
    _write(g.root / OUT_MAIN, out)
    _put(K, g.root)
    gate.say(f"S5, main models ({bs.LABEL_MAIN}), {bs.FRAME['main']}:")
    _show(res)
    gate.say(f"{len(K)} keys bs.* -> {REGISTRY}; {OUT_MAIN}")
    return 0


def cmd_extension(a, root=None, fz=None) -> int:
    g = gate.extension_gate(OUT_EXT, a.rerun, root)          # first: filed, then summary.json, then run once
    cfg = bs.config()
    rs = bs.resamples(cfg)
    kw = {"B": rs["B"], "seed": rs["seed"]}
    pinned = _registered()
    models = list(g["summary"]["core_models"])               # the models that E1 used
    e1 = (g.summary["confirmatory"].get("E1") or {}).get("supported")
    if not isinstance(e1, bool):                             # the clause of section 2.4 needs the verdict of E1
        raise bs.Mismatch(f"{gate.SUMMARY} không có kết luận E1 (confirmatory.E1.supported)")
    frame = bs.extension_frame(gate.read_frame(g, "extension"), models)
    outcomes = gate.read_frame(g, "outcomes")
    fz = fz or bf.load_frozen()
    index = bs.strict_index(fz)
    check = bs.check_outcomes(frame, outcomes, fz, models, index)
    res = bs.analysis(frame, fz, cfg, models=models, developer=ax.design()["developer"], kind="extension",
                      index=index, e1_supported=e1, **kw)
    K = bs.build_keys(res)
    out = {"module": "blindspot", "command": "extension",
           "written_by": "code written by an AI agent; no person checked it", "label": bs.LABEL_EXT,
           "generated": dt.datetime.now().isoformat(timespec="seconds"), "gate": g, "run_once": g["run_once"],
           "registered_inputs": pinned, "strict_flags_against_outcomes": check, "e1_supported": e1, "result": res,
           "table": {"name": bs.TABLE, "note": bs.TABLE_NOTE, "rows": bs.table_layout(res)}, "keys": list(K.rows)}
    _write(g.root / OUT_EXT, out)
    _put(K, g.root)
    se = res["sentences"]
    gate.say(f"S5, extension ({bs.LABEL_EXT}), {res['n_models']} models:")
    _show(res)
    gate.say(f"  sentence [{se['branch']}]: {se['text'] or '(none)'}")
    gate.say(f"  J [{se['j_branch']}]: {se['j_text'] or '(the interval alone)'}")
    for line in se["counts_against_the_article"]:            # a result against the article is reported, not hidden
        gate.say(f"  COUNTS AGAINST THE ARTICLE: {line}")
    gate.say(f"{len(K)} keys ext.bs.* -> {REGISTRY}; {OUT_EXT}")
    return 0


def main(argv=None, root=None, fz=None) -> int:
    ap = argparse.ArgumentParser(prog="blindspot", description="S5 of Addendum 7: the blind-spot test")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("main", help="main-model rows (section 4.5); gated")
    e = sub.add_parser("extension", help="extension rows (section 2.3); gated; once, after E1 to E4")
    e.add_argument("--rerun", default=None, metavar="REASON", help="reason for a second run; stored in the output")
    a = ap.parse_args(argv)
    return {"main": cmd_main, "extension": cmd_extension}[a.cmd](a, root, fz)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except gate.Refused as e:
        raise SystemExit(str(e)) from None
