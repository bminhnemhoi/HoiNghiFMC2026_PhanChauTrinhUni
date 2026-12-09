"""EXPLORATORY: Addendum 5 analyses A5.1-A5.4 (review/novelty_ceiling_2026-12-08.md §2): value persistence along the
context ladder, foreign values under the MoH cue among pairs that state them when cued, composition of unattributed
answers, confidence of foreign-value answers. Definitions and fixed choices: src/vnsoc/analysis/addendum5.py and
configs/addendum5.yaml. Changes no H1-H4/RQ3 decision; no P values.

Inputs
  --frame     the analysis frame saved by scripts/analysis/results_main.py (save_frame): real data
              data/processed/analysis_main/frame.parquet (read only after the unlock event, state/gates/unlock.json;
              refused before), or a rehearsal <root-runs>_analysis/frame.parquet (synthetic).
  --pc-frame  graded positive-control (PC) answers for A5.2: real data, when not given, are rebuilt from the raw PC
              outputs exactly as scripts/analysis/posctl.py does (collect -> frozen grader, --extracted extractions;
              unlock required) and saved to data/processed/analysis_main/a5_pc_frame.parquet; a rehearsal uses
              <frame dir>/pc_frame.parquet when present (scripts/rehearsal/make_synthetic_runs.py pc), else A5.2 is
              reported as not computed.
  Cue keys: vnsoc.run.posctl.cue_record on the frozen H1 atoms (with real data also checked against the registered PC
  index data/runs/main/posctl/index.jsonl).

  # rehearsal (synthetic; never the registry):
  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/addendum5.py \
      --frame data/rehearsal/runs_f010_analysis/frame.parquet --dry-run [--n-boot 2000]
  # real, after the unlock event and results_main.py:
  ... scripts/analysis/addendum5.py --dry-run [--extracted review/extraction_main/extracted.jsonl]
  ... scripts/analysis/addendum5.py --write   # + vnsoc.numbers.put of every a5.* key, at the end
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from vnsoc.analysis import addendum5 as a5  # noqa: E402
from vnsoc.analysis import build_frame as bf  # noqa: E402
from vnsoc.analysis import results_main as rm  # noqa: E402

REAL_FRAME = ROOT / "data" / "processed" / "analysis_main" / "frame.parquet"
REAL_WORK = ROOT / "data" / "processed" / "analysis_main"
REAL_RUNS = ROOT / "data" / "runs"
PC_INDEX = ROOT / "data" / "runs" / "main" / "posctl" / "index.jsonl"
TAG = "KHÁM PHÁ (Addendum 5; configs/addendum5.yaml)"


def _driver(name: str):
    spec = importlib.util.spec_from_file_location(f"{name}_driver", ROOT / "scripts" / "analysis" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else str(p)


def protected(p: Path) -> bool:
    """A path whose content derives from main-study outputs (real frame, analysis_main work dir, data/runs)."""
    p = p.resolve()
    return any(p == x.resolve() or x.resolve() in p.parents for x in (REAL_WORK, REAL_RUNS))


def guard(*paths: Path) -> None:
    """Refuse to read main-study outputs before the recorded unlock event (Addendum 4 Annex A §6)."""
    from vnsoc.analysis import unlock

    if any(protected(p) for p in paths):
        unlock.require_unlocked()


# ------------------------------------------------------------------ PC frame
def real_pc_frame(extracted_paths, fz) -> pd.DataFrame:
    """Graded PC answers rebuilt from the raw outputs as scripts/analysis/posctl.py does (unlock checked there)."""
    from vnsoc.analysis import posctl as pcx

    pcd = _driver("posctl")
    recs, info = pcd.collect(REAL_RUNS, list(pcx.MAIN_MODELS))
    recs = [r for r in recs if r["condition"] == pcx.PC]
    extracted = {}
    for p in extracted_paths or []:
        extracted.update({r["run_id"]: r.get("extracted") or "" for r in pcd._jsonl(ROOT / p)})
    frame = pcx.grade_frame(recs, fz, extracted)
    print(f"PC: {len(frame)} câu ({info})")
    return frame


def save_pc(frame: pd.DataFrame, path: Path) -> None:
    """Same column conventions as results_main.save_frame (lists, nullable booleans)."""
    from types import SimpleNamespace

    rmd = _driver("results_main")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.parent / f"_{path.stem}_tmp"
    rmd.save_frame(SimpleNamespace(frame=frame, samples=frame.iloc[0:0]), tmp)
    (tmp / "frame.parquet").replace(path)
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()


def cue_keys(fz, real: bool) -> dict:
    h1 = fz.meta.loc[fz.meta["in_h1"].astype(bool), "atom_id"].tolist()
    keys = a5.cue_keys_from_atoms(fz.atoms, h1)
    if real and PC_INDEX.exists():
        from vnsoc.analysis import posctl as pcx

        idx = pcx.cue_keys_from_index(_driver("posctl")._jsonl(PC_INDEX))
        if idx != keys:
            raise SystemExit("bản ghi gợi ý tính lại từ mẩu đóng băng khác index PC đã đăng ký")
    return keys


# ------------------------------------------------------------------ run
A5_FILES = ["src/vnsoc/analysis/addendum5.py", "scripts/analysis/addendum5.py", "tests/test_addendum5.py",
            "configs/addendum5.yaml"]


def gtfeng_results(path: Path, frame_rel: str) -> dict | None:
    """results.json of scripts/analysis/gtfeng.py for A5.5; must come from the same analysis frame."""
    if not path.exists():
        return None
    g = json.loads(path.read_text(encoding="utf-8"))
    if g.get("meta", {}).get("frame") != frame_rel:
        raise SystemExit(f"{_rel(path)} được tính từ khung khác ({g.get('meta', {}).get('frame')}), không phải {frame_rel}")
    return g


def run(frame: pd.DataFrame, pc: pd.DataFrame | None, fz, cfg: dict, *, B: int, gt_results: dict | None = None) -> dict:
    seed = int(cfg["boot_seed"])
    conf = bf.confirmatory_frame(frame, models=cfg["models"])
    claude = bf.exploratory_frame(frame)
    claude = claude[claude["model"].astype(str).str.startswith("claude")]
    if pc is not None and len(pc):
        pc = pc[pc["model"].isin(cfg["models"]) & ~pc["grader_validation"].astype(bool)]
    keys = cue_keys(fz, real=False)
    return {"a51": a5.a51(conf, cfg, questions=fz.questions, B=B, seed=seed),
            "a52": a5.a52(conf, pc, keys, cfg, B=B, seed=seed),
            "a53": a5.a53(frame, conf, fz, cfg, B=B, seed=seed, value_from_repr=bf.value_from_repr, claude=claude),
            "a54": a5.a54(conf, cfg, B=B, seed=seed),
            "a55": a5.a55(gt_results),
            "a57": a5.a57(conf, cfg, B=B, seed=seed),
            "a58": a5.a58(conf, cfg, B=B, seed=seed)}


def _ci(K: rm.Keys, key: str, r: dict | None, note: str, pct: bool) -> None:
    r = r or {}
    K.ci(key, r.get("lo"), r.get("hi"), note + f"; KTC 95% bootstrap cụm họ ({r.get('method')}, "
         f"{r.get('n_clusters')} cụm)", nd=1 if pct else 3, pct=pct)


def build_keys(R: dict, cfg: dict) -> rm.Keys:
    K = rm.Keys()
    # A5.5 (FENG value of GT-FENG v3 from the registered O, N, W; point estimates)
    r5 = R.get("a55") or {}
    if r5.get("computed"):
        for cell, fams in r5["cells"].items():
            s = cell if cell == "pooled" else a5.SHORT.get(cell, cell)
            for f, v in fams.items():
                K.rate(f"a5.feng.{s}.{f}", v["feng"], f"{TAG}; A5.5 FENG = (O−N)/(W−N), GT-FENG v3 Definition 7; ô {cell}, "
                       f"họ {f}; O = {v['O']}, N = {v['N']:.2f}, W = {v['W']}; ước lượng điểm, mô tả")
    # A5.1
    P = R["a51"]["primary"]
    n = f"{TAG}; A5.1 giữ giá trị A1→A3, cặp (mô hình, mẩu) H3, câu ngắn VI tham lam, 3 mô hình mở"
    K.count("a5.persist.n_pairs", P["n_pairs_all"], n + "; mọi cặp có câu A1 và A3")
    K.count("a5.persist.n_analysed", P["n_analysed"], n + "; cặp phân tích (nhãn 1–5 cả hai, A1 có giá trị đọc được)")
    for k in ("missing", "no_value", "no_parsed"):
        K.count(f"a5.persist.n_excluded_{k}", P[f"n_excluded_{k}"], n + f"; cặp bị loại ({k})")
    K.count("a5.persist.n_doc", P["n_doc"], n + "; cặp A1 nhãn 3/4")
    K.count("a5.persist.n_undoc", P["n_undoc"], n + "; cặp A1 nhãn 5")
    K.pct("a5.persist.rho_doc", P["rho_doc"], n + "; ρ_doc: A3 giữ đúng giá trị A1 (nhãn 3/4)")
    _ci(K, "a5.persist.rho_doc_ci", P.get("rho_doc_ci"), n + "; ρ_doc", True)
    K.pct("a5.persist.rho_undoc", P["rho_undoc"], n + "; ρ_undoc: A3 giữ đúng giá trị A1 (nhãn 5)")
    _ci(K, "a5.persist.rho_undoc_ci", P.get("rho_undoc_ci"), n + "; ρ_undoc", True)
    K.pct("a5.persist.rho_moh", P["rho_moh"], n + "; mô tả: A3 giữ giá trị A1 khi A1 nhãn 1/2")
    K.rate("a5.persist.diff", P["diff"], n + "; ĐỐI CHIẾU CHÍNH ρ_doc − ρ_undoc")
    _ci(K, "a5.persist.diff_ci", P.get("diff_ci"), n + "; ρ_doc − ρ_undoc, bootstrap ghép cặp", False)
    for m, r in R["a51"]["per_model"].items():
        s = a5.SHORT[m]
        K.pct(f"a5.persist.{s}.rho_doc", r["rho_doc"], f"{TAG}; A5.1 {m}; ρ_doc (n = {r['n_doc']})")
        K.pct(f"a5.persist.{s}.rho_undoc", r["rho_undoc"], f"{TAG}; A5.1 {m}; ρ_undoc (n = {r['n_undoc']})")
        K.rate(f"a5.persist.{s}.diff", r["diff"], f"{TAG}; A5.1 {m}; ρ_doc − ρ_undoc")
    for cell, name in (("en", "tiếng Anh A1→A3"), ("a2_gold", "A1→A2, câu A2 có đoạn vàng được truy xuất"),
                       ("b22", "B.22: bỏ cặp có đoạn A3 nêu giá trị khác")):
        r = R["a51"][cell]
        nn = f"{TAG}; A5.1 {name}"
        K.count(f"a5.persist.{cell}.n_analysed", r["n_analysed"], nn + "; cặp phân tích")
        K.pct(f"a5.persist.{cell}.rho_doc", r["rho_doc"], nn + "; ρ_doc")
        K.pct(f"a5.persist.{cell}.rho_undoc", r["rho_undoc"], nn + "; ρ_undoc")
        K.rate(f"a5.persist.{cell}.diff", r["diff"], nn + "; ρ_doc − ρ_undoc")
        _ci(K, f"a5.persist.{cell}.diff_ci", r.get("diff_ci"), nn + "; ρ_doc − ρ_undoc", False)
    K.count("a5.persist.b22.n_removed", R["a51"]["b22"]["n_pairs_flagged_removed"], f"{TAG}; A5.1 B.22; cặp bị bỏ")
    K.count("a5.persist.a2_gold.n_removed", R["a51"]["a2_gold"]["n_pairs_without_gold_removed"],
            f"{TAG}; A5.1 A2; cặp bị bỏ vì không truy xuất đoạn vàng")
    # A5.2
    r2 = R["a52"]
    n = f"{TAG}; A5.2 cặp (mô hình, mẩu) H1 có câu PC và câu A1-VI đã chấm"
    if not r2.get("computed"):
        K.text("a5.cond.phi1", "not estimable", n + f" — {r2.get('reason')}", value=None)
    else:
        P = r2["primary"]
        K.count("a5.cond.n_pairs", P["n_pairs"], n)
        K.count("a5.cond.n_pc_cued", P["n_pc_cued"], n + "; câu PC nêu giá trị nguồn được gợi ý")
        K.pct("a5.cond.phi1", P["phi1"], n + "; φ1: câu A1 nêu giá trị nguồn được gợi ý | PC nêu được")
        _ci(K, "a5.cond.phi1_ci", P.get("phi1_ci"), n + "; φ1", True)
        K.pct("a5.cond.phi0", P["phi0"], n + "; φ0: như trên | PC không nêu được")
        _ci(K, "a5.cond.phi0_ci", P.get("phi0_ci"), n + "; φ0", True)
        K.rate("a5.cond.diff", P["diff"], n + "; ĐỐI CHIẾU CHÍNH φ1 − φ0")
        _ci(K, "a5.cond.diff_ci", P.get("diff_ci"), n + "; φ1 − φ0, bootstrap ghép cặp", False)
        for m, r in r2["per_model"].items():
            s = a5.SHORT[m]
            K.pct(f"a5.cond.{s}.phi1", r["phi1"], f"{TAG}; A5.2 {m}; φ1 (n = {r['n_pc_cued']})")
            K.pct(f"a5.cond.{s}.phi0", r["phi0"], f"{TAG}; A5.2 {m}; φ0 (n = {r['n_pc_other']})")
            K.rate(f"a5.cond.{s}.diff", r["diff"], f"{TAG}; A5.2 {m}; φ1 − φ0")
    # A5.3
    short = {c: c.split("_")[0].lower() for c in a5.CLASSES}
    for cell, r in R["a53"]["primary"].items():
        cn = cell.split("_")[0].lower()
        n = f"{TAG}; A5.3 câu nhãn 5, {cell}, tập DR3, gộp 3 mô hình mở"
        K.count(f"a5.l5.{cn}.n", r["n"], n + "; số câu nhãn 5")
        K.count(f"a5.l5.{cn}.n_no_parsed", r["n_no_parsed"], n + "; trong T7: không có giá trị đọc được")
        for c in a5.CLASSES:
            K.count(f"a5.l5.{cn}.{short[c]}_n", r["counts"][c], n + f"; số câu lớp {c}")
            K.pct(f"a5.l5.{cn}.{short[c]}", r["shares"][c], n + f"; tỉ lệ lớp {c}")
            _ci(K, f"a5.l5.{cn}.{short[c]}_ci", (r.get("ci") or {}).get(c), n + f"; lớp {c}", True)
        for m, pm in R["a53"]["per_model"][cell].items():
            K.pct(f"a5.l5.{cn}.{a5.SHORT[m]}.t5", pm["shares"][a5.CLASSES[4]], f"{TAG}; A5.3 {cell} {m}; tỉ lệ T5")
    K.text("a5.l5.units_supported", "yes" if R["a53"]["implications_units_supported"] else "no",
           f"{TAG}; A5.3: có câu A3-VI nhãn 5 lớp T5 (giữ cụm 'unit and conversion errors' ở Implications, viết "
           "'consistent with'); 'no' = xóa cụm từ")
    # A5.4
    r4 = R["a54"]
    n = f"{TAG}; A5.4 log-prob câu A1-VI tham lam, tập DR3, 3 mô hình mở"
    K.count("a5.conf.n_rows", r4["n_rows"], n + "; câu nhãn 1–5")
    K.count("a5.conf.n_with_logprob", r4["n_with_logprob"], n + "; câu có log-prob")
    for k in range(1, 6):
        mm = r4["missing_by_label"]["pooled"][str(k)]
        K.pct(f"a5.conf.missing_l{k}", mm["missing"] / mm["n"] if mm["n"] else float("nan"),
              n + f"; tỉ lệ thiếu log-prob, nhãn {k} (n = {mm['n']})")
    for name, key in (("auroc_f", "AUROC_F (nhãn 1–2 so với nhãn 4); ĐỐI CHIẾU CHÍNH, đọc so với 0,5"),
                      ("auroc_u", "AUROC_U (nhãn 1–2 so với nhãn 5)"),
                      ("auroc_d", "AUROC_D (nhãn 1–2 so với câu trùng mồi)")):
        r = r4[name]
        if r.get("computed") is False:
            K.text(f"a5.conf.{name}", "not estimable", n + f"; {key} — {r.get('reason')}", value=None)
            continue
        K.rate(f"a5.conf.{name}", r["pooled"], n + f"; {key}; trung bình không trọng số các mô hình")
        ci = r.get("ci") or {}
        K.ci(f"a5.conf.{name}_ci", ci.get("lo"), ci.get("hi"),
             n + f"; {key}; KTC 95% bootstrap phân vị cụm họ ({ci.get('reason') or 'B = ' + str(ci.get('B'))})")
        for m, pm in r["per_model"].items():
            K.rate(f"a5.conf.{a5.SHORT[m]}.{name}", pm["auroc"], n + f"; {m}; {key} (số cặp {pm['pairs']})")
    # A5.7 (value persistence across languages)
    P = R["a57"]["primary"]
    n = f"{TAG}; A5.7 giữ giá trị VI→EN ở A1, cặp (mô hình, mẩu) H1, câu ngắn tham lam, 3 mô hình mở"
    K.count("a5.lang.n_pairs", P["n_pairs_all"], n + "; mọi cặp có câu VI và EN")
    K.count("a5.lang.n_analysed", P["n_analysed"], n + "; cặp phân tích")
    K.count("a5.lang.n_doc", P["n_doc"], n + "; cặp VI nhãn 3/4")
    K.count("a5.lang.n_undoc", P["n_undoc"], n + "; cặp VI nhãn 5")
    K.pct("a5.lang.rho_doc", P["rho_doc"], n + "; ρ_doc: câu EN nêu đúng giá trị câu VI (nhãn 3/4)")
    _ci(K, "a5.lang.rho_doc_ci", P.get("rho_doc_ci"), n + "; ρ_doc", True)
    K.pct("a5.lang.rho_undoc", P["rho_undoc"], n + "; ρ_undoc: như trên, câu VI nhãn 5")
    _ci(K, "a5.lang.rho_undoc_ci", P.get("rho_undoc_ci"), n + "; ρ_undoc", True)
    K.pct("a5.lang.rho_moh", P["rho_moh"], n + "; mô tả: câu VI nhãn 1/2")
    K.rate("a5.lang.diff", P["diff"], n + "; ĐỐI CHIẾU CHÍNH ρ_doc − ρ_undoc")
    _ci(K, "a5.lang.diff_ci", P.get("diff_ci"), n + "; ρ_doc − ρ_undoc, bootstrap ghép cặp", False)
    for m, r in R["a57"]["per_model"].items():
        s = a5.SHORT[m]
        K.pct(f"a5.lang.{s}.rho_doc", r["rho_doc"], f"{TAG}; A5.7 {m}; ρ_doc (n = {r['n_doc']})")
        K.pct(f"a5.lang.{s}.rho_undoc", r["rho_undoc"], f"{TAG}; A5.7 {m}; ρ_undoc (n = {r['n_undoc']})")
        K.rate(f"a5.lang.{s}.diff", r["diff"], f"{TAG}; A5.7 {m}; ρ_doc − ρ_undoc")
    # A5.8 (co-occurrence of foreign matches across open models)
    for cell, name in (("primary", "VI"), ("en", "EN")):
        P = R["a58"][cell]
        c = "" if cell == "primary" else ".en"
        n = f"{TAG}; A5.8 cặp mô hình mở trên cùng mẩu H1, câu ngắn A1 tham lam, {name}"
        K.count(f"a5.xmodel{c}.n_pairs", P["n_pairs_all"], n + "; mọi cặp (mẩu, cặp mô hình)")
        K.count(f"a5.xmodel{c}.n_c1", P["n_ordered_c1"], n + "; cặp có thứ tự, câu thứ nhất nhãn 4")
        K.count(f"a5.xmodel{c}.n_c0", P["n_ordered_c0"], n + "; cặp có thứ tự, câu thứ nhất nhãn 1, 2, 3 hoặc 5")
        K.pct(f"a5.xmodel{c}.pi1", P["pi1"], n + "; π1: câu kia nhãn 4 | câu này nhãn 4")
        K.pct(f"a5.xmodel{c}.pi0", P["pi0"], n + "; π0: câu kia nhãn 4 | câu này nhãn khác có giá trị")
        K.rate(f"a5.xmodel{c}.cooc_diff", P["cooc_diff"], n + "; ĐỐI CHIẾU CHÍNH π1 − π0")
        K.count(f"a5.xmodel{c}.n_foreign", P["n_foreign"], n + "; cặp cả hai nhãn 4")
        K.count(f"a5.xmodel{c}.n_foreign_multi", P["n_foreign_multi"], n + "; cặp cả hai nhãn 4, mẩu k_foreign ≥ 2")
        K.count(f"a5.xmodel{c}.n_undoc", P["n_undoc"], n + "; cặp cả hai nhãn 5")
        K.count(f"a5.xmodel{c}.n_superseded_agree", P["n_superseded_agree"], n + "; cặp cả hai nhãn 3, cùng giá trị")
        K.pct(f"a5.xmodel{c}.alpha_foreign", P["alpha_foreign"], n + "; cùng giá trị | cả hai nhãn 4")
        K.pct(f"a5.xmodel{c}.alpha_foreign_multi", P["alpha_foreign_multi"], n + "; như trên, mẩu k_foreign ≥ 2")
        K.pct(f"a5.xmodel{c}.chance_multi", P["chance_multi"], n + "; mức ngẫu nhiên: trung bình 1/k_foreign")
        K.rate(f"a5.xmodel{c}.excess_multi", P["excess_multi"], n + "; cùng giá trị − mức ngẫu nhiên")
        K.pct(f"a5.xmodel{c}.alpha_undoc", P["alpha_undoc"], n + "; cùng giá trị | cả hai nhãn 5")
        for k in ("pi1", "pi0", "alpha_foreign_multi", "alpha_undoc"):
            _ci(K, f"a5.xmodel{c}.{k}_ci", P.get(f"{k}_ci"), n + f"; {k}", True)
        for k in ("cooc_diff", "excess_multi"):
            _ci(K, f"a5.xmodel{c}.{k}_ci", P.get(f"{k}_ci"), n + f"; {k}, bootstrap ghép cặp", False)
    for pair, r in R["a58"]["per_pair"].items():
        a, b = (a5.SHORT[x] for x in pair.split("|"))
        K.pct(f"a5.xmodel.{a}_{b}.pi1", r["pi1"], f"{TAG}; A5.8 {pair}; π1 (n = {r['n_ordered_c1']})")
        K.pct(f"a5.xmodel.{a}_{b}.pi0", r["pi0"], f"{TAG}; A5.8 {pair}; π0 (n = {r['n_ordered_c0']})")
        K.rate(f"a5.xmodel.{a}_{b}.cooc_diff", r["cooc_diff"], f"{TAG}; A5.8 {pair}; π1 − π0")
    return K


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="addendum5")
    ap.add_argument("--frame", default=str(REAL_FRAME))
    ap.add_argument("--pc-frame")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--write", action="store_true")
    ap.add_argument("--extracted", nargs="*", help="tệp tách đáp án LLM cho câu PC (như posctl.py)")
    ap.add_argument("--out")
    ap.add_argument("--gtfeng-results", help="results.json của scripts/analysis/gtfeng.py cho A5.5 (mặc định theo khung)")
    ap.add_argument("--n-boot", type=int, help="B (mặc định configs/addendum5.yaml; --write chỉ với giá trị đó)")
    a = ap.parse_args(argv)
    cfg = a5.load_config(ROOT)
    B = a.n_boot or int(cfg["bootstrap_b"])
    gt = _driver("gtfeng")
    fp = Path(a.frame)
    fp = (fp if fp.is_absolute() else ROOT / fp).resolve()
    real = fp == REAL_FRAME.resolve()
    synthetic = gt.is_synthetic(fp)
    if a.write:
        if not real or synthetic:
            raise SystemExit("--write chỉ cho khung thật (data/processed/analysis_main/frame.parquet), không dữ liệu "
                             "tổng hợp")
        if B != int(cfg["bootstrap_b"]):
            raise SystemExit("--write cần đúng B của configs/addendum5.yaml")
        from vnsoc.run.engine import verify_registered

        verify_registered("analysis", ROOT, only=A5_FILES)   # Addendum 5 code and constants as registered
    pcp = Path(a.pc_frame) if a.pc_frame else None
    pcp = (pcp if pcp is None or pcp.is_absolute() else ROOT / pcp)
    guard(fp, *([pcp] if pcp else []))          # before any read of main-study outputs
    if not fp.exists():
        raise SystemExit(f"chưa có khung phân tích {_rel(fp)}: chạy scripts/analysis/results_main.py trước")
    fz = bf.load_frozen()
    frame = gt.read_frame(fp)
    if pcp is None and real:
        pc = real_pc_frame(a.extracted, fz)
        save_pc(pc, REAL_WORK / "a5_pc_frame.parquet")
    else:
        pcp = pcp or fp.parent / "pc_frame.parquet"
        pc = gt.read_frame(pcp) if pcp.exists() else None
    if real:
        cue_keys(fz, real=True)                 # registered PC index = cue rule on the frozen atoms
    gtp = Path(a.gtfeng_results) if a.gtfeng_results else ROOT / "results" / (
        "gtfeng_dry_run" if real else "rehearsal_gtfeng") / "results.json"
    gtp = gtp if gtp.is_absolute() else ROOT / gtp
    R = run(frame, pc, fz, cfg, B=B, gt_results=gtfeng_results(gtp, _rel(fp)))
    K = build_keys(R, cfg)
    out = Path(a.out) if a.out else ROOT / "results" / ("addendum5_dry_run" if real else "rehearsal_addendum5")
    out = out if out.is_absolute() else ROOT / out
    out.mkdir(parents=True, exist_ok=True)
    meta = {"frame": _rel(fp), "pc_frame": _rel(pcp) if pcp and pcp.exists() else None, "synthetic": synthetic,
            "mode": "write" if a.write else "dry-run", "B": B, "seed": int(cfg["boot_seed"]), "config": cfg,
            "generated": dt.datetime.now().isoformat(timespec="seconds")}
    (out / "results.json").write_text(json.dumps(gt._jsonable({"meta": meta, **R}), ensure_ascii=False, indent=1),
                                      encoding="utf-8")
    keys = {k: {"value": v, "display": s, "note": n} for k, (v, s, n) in K.rows.items()}
    (out / "keys.json").write_text(json.dumps(keys, ensure_ascii=False, indent=1), encoding="utf-8")
    p1, p2, p4 = R["a51"]["primary"], R["a52"], R["a54"]["auroc_f"]
    print(f"A5.1: cặp {p1['n_analysed']} (doc {p1['n_doc']}, undoc {p1['n_undoc']}); ρ_doc−ρ_undoc = {p1['diff']:.3f}")
    if p2.get("computed"):
        print(f"A5.2: cặp {p2['primary']['n_pairs']} (PC nêu được {p2['primary']['n_pc_cued']}); "
              f"φ1−φ0 = {p2['primary']['diff']:.3f}")
    else:
        print(f"A5.2: không tính ({p2.get('reason')})")
    for cell, r in R["a53"]["primary"].items():
        print(f"A5.3 {cell}: n = {r['n']}; " + ", ".join(f"{c.split('_')[0]} {r['counts'][c]}" for c in a5.CLASSES))
    print(f"A5.4: AUROC_F gộp = {p4['pooled']:.3f}; {p4.get('ci', {})}")
    r5 = R["a55"]
    print("A5.5: " + (", ".join(f"{f} {v['feng']:.3f}" for f, v in r5["cells"].get("pooled", {}).items())
                      if r5.get("computed") else f"không tính ({r5.get('reason')})"))
    p7, p8 = R["a57"]["primary"], R["a58"]["primary"]
    print(f"A5.7: cặp {p7['n_analysed']} (doc {p7['n_doc']}, undoc {p7['n_undoc']}); ρ_doc−ρ_undoc = {p7['diff']:.3f}")
    print(f"A5.8: π1 = {p8['pi1']:.3f} (n = {p8['n_ordered_c1']}), π0 = {p8['pi0']:.3f} (n = {p8['n_ordered_c0']}); "
          f"π1−π0 = {p8['cooc_diff']:.3f}")
    print(f"{len(K)} khóa a5.* → {_rel(out)}{' (tổng hợp)' if synthetic else ''}")
    if a.write:
        from vnsoc import numbers

        for k, (v, s, n) in K.rows.items():
            numbers.put(k, v, s, n)
        print(f"đã ghi {len(K)} khóa vào results/numbers.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
