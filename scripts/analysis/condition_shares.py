"""Keys ctx.*, h1m.* and api.*_strict_* (vnsoc.analysis.condition_shares; post hoc descriptive, D101).

  $PY scripts/analysis/condition_shares.py [--put] [--n-boot N]     -> results/main_dr9/condition_shares.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import api_explore  # noqa: E402
from vnsoc.analysis import build_frame as bf  # noqa: E402
from vnsoc.analysis import condition_shares as cs  # noqa: E402
from vnsoc.analysis import confirmatory as cf  # noqa: E402
from vnsoc.analysis.results_main import Keys  # noqa: E402

FRAME = ROOT / "data/processed/analysis_main_dr9/frame.parquet"
MAIN = ROOT / "results/main_dr9/results.json"
NOTE = "MÔ TẢ, tính sau khi biết kết quả (D101); bộ chấm 1.4.0; "


def check(S: dict, strict: dict, R: dict) -> None:
    """The recorded pooled values must come out again."""
    lad = R["rq2"]["ladder"]["l34_vi"]
    for c, v in lad.items():
        if abs(S["vi"][c]["fs"]["estimate"] - v) > 1e-12:
            raise SystemExit(f"{c}: {S['vi'][c]['fs']['estimate']} khác bản ghi {v}")
    mean = sum(x["delta"] for x in strict.values()) / len(strict)
    if abs(mean - R["strict"]["strict_symmetric"]["delta"]) > 1e-12:
        raise SystemExit("Δ chặt theo mô hình không khớp bản ghi gộp")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--put", action="store_true")
    ap.add_argument("--n-boot", type=int, default=cf.N_BOOT)
    a = ap.parse_args(argv)
    kw = {"n_boot": a.n_boot, "seed": cf.BOOT_SEED}
    frame = pd.read_parquet(FRAME)
    fz = bf.load_frozen()
    short = frame[frame["format"].eq("short") & frame["temperature"].fillna(0).eq(0)]
    conf = bf.confirmatory_frame(short)
    S = {lg: cs.shares(conf, lg, **kw) for lg in ("vi", "en")}
    D = {lg: cs.differences(conf, lg, **kw) for lg in ("vi", "en")}
    a1 = short[short["condition"].eq("A1") & short["language"].eq("vi")]
    sf = cs.strict_frame(a1, fz)
    strict = cs.h1_by_model(bf.confirmatory_frame(sf), bf.MAIN_MODELS, **kw)
    registered = cs.h1_by_model(bf.confirmatory_frame(a1), bf.MAIN_MODELS, **kw)
    api = api_explore.describe_api(sf, conditions=("A1",), languages=("vi",), **kw).to_dict("records")
    check(S, strict, json.loads(MAIN.read_text(encoding="utf-8")))
    out = {"shares": S, "differences": D, "strict_by_model": strict, "registered_by_model": registered,
           "api_strict": api, "n_boot": a.n_boot}
    (ROOT / "results/main_dr9/condition_shares.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x)),
        encoding="utf-8")
    K = Keys()
    for lg in S:
        for c, r in S[lg].items():
            b = f"ctx.{c.lower()}_{lg}"
            K.count(f"{b}.n", r["n"], NOTE + f"{c}, {lg}: số câu trên mẩu xung đột")
            for k in cs.OUTCOMES:
                K.pct(f"{b}.{k}", r[k]["estimate"], NOTE + f"{c}, {lg}: {k}")
                K.ci(f"{b}.{k}_ci", r[k]["lo"], r[k]["hi"], NOTE + f"{c}, {lg}: {k}, BCa 95%", nd=1, pct=True)
        for p, r in D[lg].items():
            b = f"ctx.diff_{p.lower()}_{lg}"
            for k in ("moh", "fs"):
                K.add(f"{b}.{k}", r[k]["estimate"], *_pp(r[k]["estimate"]), NOTE + f"{p}, {lg}: hiệu ghép cặp {k}")
                K.ci(f"{b}.{k}_ci", 100 * r[k]["lo"], 100 * r[k]["hi"],
                     NOTE + f"{p}, {lg}: hiệu ghép cặp {k}, điểm phần trăm, BCa 95%", nd=1)
    for name, T in (("strict", strict), ("reg", registered)):
        for m, r in T.items():
            b = f"h1m.{m}.{name}"
            K.rate(f"{b}_delta", r["delta"], NOTE + f"{m}: Δ ({name})")
            nd = 4 if -0.0005 < r["ci_lo"] < 0 else 3          # "0,000" would hide that the interval includes zero
            K.ci(f"{b}_delta_ci", r["ci_lo"], r["ci_hi"], NOTE + f"{m}: Δ ({name}), khoảng thận trọng 95%", nd=nd)
    for r in api:
        b = f"api.{r['model'].split('_')[1]}_a1_vi_strict_delta"
        K.rate(b, r["delta"], NOTE + f"{r['model']}: Δ chặt đối xứng (khám phá)")
        K.ci(f"{b}_ci", r["delta_lo"], r["delta_hi"], NOTE + f"{r['model']}: Δ chặt đối xứng, 95% (khám phá)")
    recorded_keys(K, json.loads(MAIN.read_text(encoding="utf-8")), fz, a1, sf)
    for k, (v, disp, note) in K.rows.items():
        print(f"{k} = {disp}")
        if a.put:
            numbers.put(k, v, disp, note=note)
    return 0


def recorded_keys(K: Keys, R: dict, fz, a1: pd.DataFrame, sf: pd.DataFrame) -> None:
    """Counts and intervals that the recorded results hold but results_main did not register."""
    m = fz.meta
    h, hs = (x[x["in_h1"].astype(bool) & x["model"].isin(bf.MAIN_MODELS)] for x in (a1, sf))
    f, d = h["label"].eq(4), h["decoy_match"].fillna(False).astype(bool)
    K.count("ctx.n_superseded_on_record", int(m.loc[m["in_dr3"], "has_superseded"].sum()),
            NOTE + "mẩu xung đột được hỏi có giá trị bản Bộ Y tế cũ")
    K.count("h1.n_l4", int(f.sum()), NOTE + "tập H1: số câu khớp giá trị nước ngoài")
    K.count("h1.n_decoy", int(d.sum()), NOTE + "tập H1: số câu khớp mồi (chưa nhân trọng số)")
    K.count("h1.strict_wd_foreign", int((f & ~hs["label"].eq(4)).sum()), NOTE + "số câu bị rút ở phân tích chặt")
    K.count("h1.strict_wd_decoy", int((d & ~hs["decoy_match"].fillna(False).astype(bool)).sum()),
            NOTE + "số câu khớp mồi bị rút ở phân tích chặt")
    K.count("rag.n_gold_each", json_number("rag.n_gold_vi"), "rag.n_gold_vi viết với dấu phân cách hàng nghìn (cùng số "
            "câu ở hai ngôn ngữ)")
    K.count("b20.false_h1_n", round(json_number("b20.false_h1")), NOTE + "b20.false_h1 làm tròn về số nguyên")
    for r in R["ladder"]:
        if r["rung"] in ("slot", "all"):
            K.ci(f"h1.ladder_{r['rung']}_ci", r["ci_lo"], r["ci_hi"], NOTE + f"bậc {r['rung']}: khoảng 95%")
    rob = R["main"]["h1_robustness"]
    for k in ("S3", "N1"):
        x, low = rob[k], k.lower()
        K.count(f"h1.{low}_n", x["n_atoms"] * len(bf.MAIN_MODELS), NOTE + f"{k}: số câu")
        K.rate(f"h1.{low}_est", x["delta"], NOTE + f"{k}: Δ")
        K.ci(f"h1.{low}_est_ci", x["ci_lo"], x["ci_hi"], NOTE + f"{k}: khoảng 95%")


def json_number(key: str) -> float:
    reg = json.loads((ROOT / "results/numbers.json").read_text(encoding="utf-8"))
    return float(reg.get("numbers", reg)[key]["value"])


def _pp(x: float) -> tuple[str]:
    """Percentage points with one decimal, Vietnamese comma, true minus."""
    return (f"{100 * x:.1f}".replace("-", "−").replace(".", ","),)


if __name__ == "__main__":
    raise SystemExit(main())
