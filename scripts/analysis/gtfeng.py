"""EXPLORATORY: GT-FENG Rule 7 local-perturbation baseline (Feng J, arXiv 2611.18279 v2, §4.2) on the wrong A1
Vietnamese short answers of the H1 set, per registered main model and pooled; O, N, E = O - N and the permutation p
value beside the H1 Delta. Definitions and fixed choices: src/vnsoc/analysis/gtfeng.py and configs/gtfeng.yaml
(review/gtfeng_rule7_2026-11-27.md; review/premain_2026-11-27/rev_novelty.md item 7(a)). Changes no H1-H4 decision.

Input: the analysis frame saved by scripts/analysis/results_main.py (save_frame): real data
data/processed/analysis_main/frame.parquet; a rehearsal <root-runs>_analysis/frame.parquet (synthetic outputs of
scripts/rehearsal/make_synthetic_runs.py).

Specifications (every cell: pooled and each model): main (grader tolerance, s = 2 x tolerance, families foreign /
superseded / any, cluster-bootstrap intervals); sensitivities 'strict' (strict L4, scope param), 'exact' (tolerance 0)
and 'round' (step = the answer's 1-2-5 roundness), family foreign.

  # rehearsal (synthetic; never the registry):
  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/gtfeng.py \
      --frame data/rehearsal/runs_analysis/frame.parquet --dry-run [--perturbations 2000 --n-boot 2000]
  # real, after results_main.py has saved the frame (unlock recorded):
  ... scripts/analysis/gtfeng.py --dry-run        # -> results/gtfeng_dry_run/{keys.json,results.json}
  ... scripts/analysis/gtfeng.py --write          # + vnsoc.numbers.put of every gtfeng.* key, at the end
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from vnsoc.analysis import atom_rules as ar  # noqa: E402
from vnsoc.analysis import build_frame as bf  # noqa: E402
from vnsoc.analysis import confirmatory as cf  # noqa: E402
from vnsoc.analysis import gtfeng as gt  # noqa: E402
from vnsoc.analysis import results_main as rm  # noqa: E402

REAL_FRAME = ROOT / "data" / "processed" / "analysis_main" / "frame.parquet"
REAL_RUNS = ROOT / "data" / "runs"
SENSITIVITIES = (("strict", {"strict": True}), ("exact", {"exact": True}), ("round", {"step_rule": "round"}))
TAG = "GT-FENG Rule 7 (khám phá; Feng 2026 §4.2; configs/gtfeng.yaml)"


def restore_bools(df: pd.DataFrame) -> pd.DataFrame:
    """Flag columns saved as the strings 'True'/'False' (older save_frame) back to booleans: astype(bool) would read
    'False' as True."""
    df = df.copy()
    for c in df.columns:
        if pd.api.types.is_object_dtype(df[c]) or pd.api.types.is_string_dtype(df[c]):
            nn = df[c].dropna()
            if len(nn) and nn.map(lambda v: isinstance(v, str) and v in ("True", "False")).all():
                df[c] = pd.array([None if pd.isna(v) else v == "True" for v in df[c].astype(object)],
                                 dtype="boolean")
    if "parsed" in df.columns:
        df["parsed"] = df["parsed"].map(lambda v: [] if v is None or isinstance(v, float) else list(v))
    return df


def read_frame(p: Path) -> pd.DataFrame:
    if p.suffix == ".pkl":
        return restore_bools(pd.read_pickle(p))
    return restore_bools(pd.read_parquet(p))


def is_synthetic(frame_path: Path) -> bool:
    runs = frame_path.parent.parent / frame_path.parent.name.removesuffix("_analysis")
    real_marked = (REAL_RUNS / "_synthetic" / "manifest.json").exists() and frame_path.resolve() == REAL_FRAME.resolve()
    return (runs / "_synthetic" / "manifest.json").exists() or real_marked


def run(frame: pd.DataFrame, fz, cfg: dict, *, P: int, B: int) -> dict:
    conf = bf.confirmatory_frame(frame)
    models = [m for m in bf.MAIN_MODELS if m in set(conf["model"])]
    idx = ar.moh_value_index(fz.atoms.values(), scope=ar.STRICT_PRIMARY, drugs=fz.synonyms, combos=fz.combos)
    elsewhere = lambda v, a: ar.matches_moh_elsewhere(v, a, idx) is not None  # noqa: E731
    kw = dict(synonyms=fz.synonyms, combos=fz.combos, P=P, B=B)
    out = {}
    for cell, ms in [("pooled", models)] + [(m, [m]) for m in models]:
        d, n_no_decoy = cf._h1_set(conf, models=ms, language="vi", condition="A1")
        r = {"models": ms, "n_conflict_atoms_without_decoy_excluded": n_no_decoy,
             "main": gt.analyse_cell(d, fz.atoms, cfg, bf.value_from_repr, **kw)}
        one = dict(cfg, families=[cfg["primary_family"]])
        for name, opt in SENSITIVITIES:
            o = dict(opt)
            if o.pop("strict", False):
                o["elsewhere"] = elsewhere
            r[name] = gt.analyse_cell(d, fz.atoms, one, bf.value_from_repr, bootstrap=False, **kw, **o)
        out[cell] = r
    return out


def build_keys(R: dict, cfg: dict) -> rm.Keys:
    K = rm.Keys()
    fam0 = cfg["primary_family"]
    for cell, r in R.items():
        m = r["main"]
        b = f"gtfeng.{cell}"
        who = "gộp 3 mô hình chính" if cell == "pooled" else cell
        note = f"{TAG}; {who}; câu sai A1-VI tập H1, num/bp, một giá trị"
        K.count(f"{b}.n_responses", m["n_responses"], note + "; số câu trả lời H1 của ô (mẫu số của π_f)")
        K.count(f"{b}.n_wrong", m["n_wrong"], note + "; số câu nhãn 3–5 (mọi kiểu giá trị)")
        f0 = m["families"][fam0]
        K.count(f"{b}.n_items", f0["n_items"], note + "; số câu sai đưa vào O và N (num/bp, một giá trị, I_k khác rỗng)")
        K.count(f"{b}.n_excluded", m["n_wrong"] - f0["n_items"],
                note + "; câu sai bị loại (drugs/cat/schedule, nhiều giá trị, I_k rỗng)")
        K.rate(f"{b}.delta", m["delta"], note + "; Δ = π_f − π_d (ước lượng điểm, cùng công thức confirmatory.h1_delta)")
        for f, fr in m["families"].items():
            p = b if f == fam0 else f"{b}.{f}"
            fn = f"{note}; họ F = {f}"
            K.count(f"{p}.o", fr["O"], fn + "; O = số câu sai grounded in F")
            K.rate(f"{p}.n", fr["N"], fn + "; N = Σ tỉ lệ giá trị lân cận grounded in F", nd=1)
            K.rate(f"{p}.e", fr["E"], fn + "; E = O − N", nd=1)
            K.p(f"{p}.p", fr["p"], fn + f"; tỉ lệ trong P = {m['P']} lần nhiễu có số câu grounded ≥ O")
            if f != fam0:
                continue
            K.rate(f"{p}.o_share", fr["O_share"], fn + "; O / số câu trả lời H1 của ô (đặt cạnh π_f)")
            K.rate(f"{p}.n_share", fr["N_share"], fn + "; N / số câu trả lời H1 của ô")
            ci = fr.get("ci") or {}
            for s in ("O", "N", "E"):
                lo, hi = (ci.get(s) or [None, None]) if ci.get("computed") else (None, None)
                K.ci(f"{p}.{s.lower()}_ci", lo, hi, fn + f"; KTC 95% bootstrap phân vị theo họ xung đột của {s} "
                     f"({ci.get('reason', 'B = ' + str(ci.get('B')))})", nd=1)
        if cell != "pooled":
            continue
        for name, _ in SENSITIVITIES:
            fr = r[name]["families"][fam0]
            sn = f"{note}; độ nhạy {name}; họ F = {fam0}"
            K.count(f"{b}.{name}.o", fr["O"], sn + "; O")
            K.rate(f"{b}.{name}.n", fr["N"], sn + "; N", nd=1)
            K.rate(f"{b}.{name}.e", fr["E"], sn + "; E = O − N", nd=1)
            K.p(f"{b}.{name}.p", fr["p"], sn + "; P hoán vị")
    return K


def _jsonable(x):
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    return cf._py(x)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="gtfeng")
    ap.add_argument("--frame", default=str(REAL_FRAME))
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--write", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--perturbations", type=int, help="P (mặc định configs/gtfeng.yaml; --write chỉ với giá trị đó)")
    ap.add_argument("--n-boot", type=int, help="B (mặc định configs/project.yaml bootstrap_b)")
    a = ap.parse_args(argv)
    cfg = gt.load_config(ROOT)
    P = a.perturbations or int(cfg["perturbations"])
    B = a.n_boot or int(cfg["bootstrap_b"])
    fp = Path(a.frame)
    fp = (fp if fp.is_absolute() else ROOT / fp).resolve()
    real = fp == REAL_FRAME.resolve()
    synthetic = is_synthetic(fp)
    if a.write:
        if not real or synthetic:
            raise SystemExit("--write chỉ cho khung thật (data/processed/analysis_main/frame.parquet), không dữ liệu "
                             "tổng hợp")
        if (P, B) != (int(cfg["perturbations"]), int(cfg["bootstrap_b"])):
            raise SystemExit("--write cần đúng P (configs/gtfeng.yaml) và B (configs/project.yaml)")
    if not fp.exists():
        raise SystemExit(f"chưa có khung phân tích {fp.relative_to(ROOT) if fp.is_relative_to(ROOT) else fp}: chạy "
                         "scripts/analysis/results_main.py trước")
    out = Path(a.out) if a.out else ROOT / "results" / ("gtfeng_dry_run" if real else "rehearsal_gtfeng")
    out = out if out.is_absolute() else ROOT / out
    out.mkdir(parents=True, exist_ok=True)
    frame = read_frame(fp)
    fz = bf.load_frozen()
    R = run(frame, fz, cfg, P=P, B=B)
    K = build_keys(R, cfg)
    meta = {"frame": fp.relative_to(ROOT).as_posix() if fp.is_relative_to(ROOT) else str(fp), "synthetic": synthetic,
            "mode": "write" if a.write else "dry-run", "P": P, "B": B, "config": {k: v for k, v in cfg.items()},
            "generated": dt.datetime.now().isoformat(timespec="seconds")}
    (out / "results.json").write_text(json.dumps(_jsonable({"meta": meta, "cells": R}), ensure_ascii=False, indent=1),
                                      encoding="utf-8")
    keys = {k: {"value": v, "display": s, "note": n} for k, (v, s, n) in K.rows.items()}
    (out / "keys.json").write_text(json.dumps(keys, ensure_ascii=False, indent=1), encoding="utf-8")
    for cell, r in R.items():
        f = r["main"]["families"][cfg["primary_family"]]
        print(f"{cell:>11}: n={r['main']['n_responses']} sai={r['main']['n_wrong']} dùng={f['n_items']} "
              f"O={f['O']} N={f['N']:.2f} E={f['E']:.2f} p={f['p']:.4f} Δ={r['main']['delta']:.3f}")
    print(f"{len(K)} khóa gtfeng.* → {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}"
          f"{' (tổng hợp)' if synthetic else ''}")
    if a.write:
        from vnsoc import numbers

        for k, (v, s, n) in K.rows.items():
            numbers.put(k, v, s, n)
        print(f"đã ghi {len(K)} khóa vào results/numbers.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
