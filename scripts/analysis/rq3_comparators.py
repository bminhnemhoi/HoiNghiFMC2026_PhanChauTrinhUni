"""RQ3 comparators (prereg §5.1.7, descriptive): the five policies on the frozen split and their violation frequencies
over the registered re-randomisations. Grader 1.4.0 (primary, D90). Comparator 5 uses a specialty map written after the
outputs existed (configs/rq3_specialty.yaml; D96) and is therefore post hoc.

The script first reproduces the recorded primary RQ3 bounds (results/main_dr9/results.json) from the same arrays and
stops if one differs, so that the comparators rest on exactly the registered scores and split.

  $PY scripts/analysis/rq3_comparators.py            # compute, write results/main_dr9/rq3_comparators.json + the table
  $PY scripts/analysis/rq3_comparators.py --put      # and the registry keys rq3cmp.*
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import build_frame as bf  # noqa: E402
from vnsoc.analysis import confirmatory as cf  # noqa: E402
from vnsoc.analysis import rq3_comparators as rc  # noqa: E402

FRAME = ROOT / "data/processed/analysis_main_dr9/frame.parquet"
RESULTS = ROOT / "results/main_dr9/results.json"
SPECIALTY = ROOT / "configs/rq3_specialty.yaml"
OUT = ROOT / "results/main_dr9/rq3_comparators.json"
TABLE = ROOT / "results/tables/a6_rq3_comparators.md"
NAMES = {"qwen3_8b": "Qwen3-8B", "sailor2_8b": "Sailor2-8B-Chat", "vistral_7b": "Vistral-7B-Chat"}
LANG = {"vi": "Vietnamese", "en": "English"}
POLICY = {"1_no_abstention": "No abstention", "2_agreement_only": "Agreement group only",
          "3_single_group_ltt": "Learn-then-Test, one group", "4_conformal_risk_control": "Conformal risk control",
          "5_specialty_groups": "Learn-then-Test by specialty (post hoc groups)"}


def check_bounds(dm: pd.DataFrame, recorded: dict, model: str, lang: str) -> bool:
    """The recorded two-group bounds, recomputed here, are identical (False when the recorded analysis had no result)."""
    if recorded.get("computed") is False:
        return False
    new = cf._py(bf.certified_rq3_frozen(dm, model=model, language=lang))["bounds"]
    for a, b in zip(new, recorded["bounds"], strict=True):
        if (a["group"], a["n"], a["k"]) != (b["group"], b["n"], b["k"]) or abs(a["U"] - b["U"]) > 1e-9:
            raise SystemExit(f"{model}/{lang}: recomputed bound {a} differs from the recorded {b}")
    return True


def compute(frame: pd.DataFrame, recorded: dict, groups: dict, n: int) -> dict:
    rq = bf.rq3_frame_frozen(bf.confirmatory_frame(frame))
    out = {}
    for m in NAMES:
        dm, _ = bf._rq3_rows(rq, m)
        out[m] = {}
        for lg in LANG:
            ok = check_bounds(dm, recorded[m][lg], m, lg)
            out[m][lg] = {**rc.run(dm, groups, model=m, language=lg, n_rerandomise=n), "primary_reproduced": ok}
    return cf._py(out)


def _pct(x) -> str:
    return "—" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{100 * x:.1f}"


def table(res: dict) -> str:
    """Markdown table, one row per model, language and policy, on the test answers of the frozen split."""
    L = ["| Model and language (test answers) | Policy | Answered, % | Non-MoH values among answered, % | "
         "Non-MoH values among answered, disagreement group, % | Answers given with a non-MoH value, % of all |",
         "| --- | --- | --- | --- | --- | --- |"]
    for m in NAMES:
        for lg in LANG:
            r = res[m][lg]
            for i, (k, name) in enumerate(POLICY.items()):
                p = r["policies"][k]
                head = f"{NAMES[m]}, {LANG[lg]} ({p['n']})" if i == 0 else ""
                L.append(f"| {head} | {name} | {_pct(p['coverage'])} | {_pct(p['risk'])} | {_pct(p['risk_disagree'])} | "
                         f"{_pct(p['joint_loss'])} |")
    return "\n".join(L) + "\n"


def vn(x: float, nd: int = 1) -> str:
    return f"{100 * x:.{nd}f}%".replace(".", ",")


def keys(res: dict) -> dict[str, tuple]:
    cells = [(m, lg, res[m][lg]) for m in NAMES for lg in LANG]
    src = "results/main_dr9/rq3_comparators.json"
    cert = [(m, lg, r) for m, lg, r in cells if r["policies"]["3_single_group_ltt"]["certified"]]
    crc = [r["policies"]["4_conformal_risk_control"] for _, _, r in cells]
    rr = [r["rerandomised"] for _, _, r in cells]
    nspec = sum(len(r["policies"]["5_specialty_groups"]["certified_groups"]) for _, _, r in cells)
    ntot = sum(r["policies"]["5_specialty_groups"]["G"] for _, _, r in cells)

    def rng(k, v, note):
        return {f"rq3cmp.{k}_min": (min(v), vn(min(v)), f"{note} (nhỏ nhất); {src}"),
                f"rq3cmp.{k}_max": (max(v), vn(max(v)), f"{note} (lớn nhất); {src}")}

    out = {"rq3cmp.n_cells": (len(cells), str(len(cells)), f"RQ3, so sánh: số cặp mô hình × ngôn ngữ; {src}"),
           "rq3cmp.ltt1_certified_n": (len(cert), str(len(cert)), f"so sánh 3 (một nhóm): số cặp chứng nhận được; {src}"),
           "rq3cmp.ltt1_certified_which": ([f"{m}/{lg}" for m, lg, _ in cert],
                                           ", ".join(f"{NAMES[m]} ({LANG[lg]})" for m, lg, _ in cert) or "none",
                                           f"so sánh 3: cặp chứng nhận được; {src}"),
           "rq3cmp.specialty_certified_n": (nspec, str(nspec), f"so sánh 5 (hậu kỳ): số nhóm chuyên khoa chứng nhận được; {src}"),
           "rq3cmp.specialty_n": (ntot, str(ntot), f"so sánh 5 (hậu kỳ): tổng số nhóm chuyên khoa × cặp; {src}")}
    if len(cert) == 1:
        m, lg, r = cert[0]
        p = r["policies"]["3_single_group_ltt"]
        for k in ("coverage", "risk", "risk_disagree"):
            out[f"rq3cmp.ltt1_{k}"] = (p[k], vn(p[k]), f"so sánh 3, {m}/{lg}, phần kiểm tra: {k}; {src}")
        out["rq3cmp.ltt1_redraw_certified"] = (r["rerandomised"]["ltt1_certified_rate"],
                                               vn(r["rerandomised"]["ltt1_certified_rate"]),
                                               f"so sánh 3, {m}/{lg}: tỉ lệ lần chia lại chứng nhận được; {src}")
    out |= rng("ltt1_redraw_certified", [x["ltt1_certified_rate"] for x in rr], "so sánh 3: tỉ lệ lần chia lại chứng nhận được")
    out |= rng("ltt1_violation_disagree", [x["ltt1_violation_rate_disagree"] for x in rr],
               "so sánh 3: tần suất vượt alpha trong nhóm bất đồng")
    out |= rng("crc_coverage", [p["coverage"] for p in crc], "so sánh 4: tỉ lệ trả lời, phần kiểm tra")
    out |= rng("crc_risk", [p["risk"] for p in crc], "so sánh 4: tỉ lệ giá trị ngoài BYT trong câu được trả lời")
    out |= rng("crc_joint", [x["crc_mean_joint_loss"] for x in rr], "so sánh 4: tổn thất kết hợp trung bình qua các lần chia lại")
    out |= rng("specialty_bound_violation", [x["specialty_bound_violation_rate"] for x in rr],
               "so sánh 5 (hậu kỳ): tần suất một cận bị vượt")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rerandomisations", type=int, default=cf.RQ3_RERANDOMISATIONS)
    ap.add_argument("--put", action="store_true")
    a = ap.parse_args(argv)
    if a.put and a.rerandomisations != cf.RQ3_RERANDOMISATIONS:
        raise SystemExit("--put needs the registered number of re-randomisations")
    spec = yaml.safe_load(SPECIALTY.read_text(encoding="utf-8"))
    recorded = json.loads(RESULTS.read_text(encoding="utf-8"))["main"]["rq3"]
    res = compute(pd.read_parquet(FRAME), recorded, spec["groups"], a.rerandomisations)
    OUT.write_text(json.dumps({"meta": {"frame": FRAME.relative_to(ROOT).as_posix(), "grader": "1.4.0",
                                        "rerandomisations": a.rerandomisations, "seed": cf.SPLIT_SEED,
                                        "specialty_map": SPECIALTY.relative_to(ROOT).as_posix(),
                                        "specialty_assigned_before_outputs": spec["assigned_before_outputs"]},
                               "results": res}, ensure_ascii=False, indent=1, allow_nan=False,
                              default=float) + "\n", encoding="utf-8")
    TABLE.write_text(table(res), encoding="utf-8", newline="\n")
    for k, (value, display, note) in keys(res).items():
        print(k, "=", display)
        if a.put:
            numbers.put(k, value, display, note)
    return 0


if __name__ == "__main__":
    np.seterr(all="warn")
    raise SystemExit(main())
