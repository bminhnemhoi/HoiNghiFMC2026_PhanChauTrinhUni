"""Addendum 4 (review M2): every registry key of the pre-run analyses, written in ONE run at the end (the registry is
shared with other agents, so all values are computed first and put() is called only after every computation has
succeeded). No model output is read: the inputs are the frozen data, the grader-validation sample 2
(review/grader_validation_2/graded.jsonl), the QC counts already in the registry (qc.extraction2_conflict_k/n,
qc.pairs_k/n) and results/tables/power_addendum4.csv (scripts/analysis/power_addendum4.py, simulated data).

Writes results/tables/h1_vs_rest.csv and the keys
  h1.* h2.* h3.* h4.* rq3.*      analysis-set sizes by the registered definitions (analysis_sets.set_sizes, reconcile)
  power.* size.* ciw.*           power, size and mean interval width of the registered rules, real structure, M = 3
  b20.*                          false-conflict bound for the tipping points B.20 (atom_rules.false_conflict_bound)
  h1rest.*                       H1 set vs the other eligible conflict atoms (rev-editor#7)
  lowstakes.*                    small-numeric-difference stratum, EXPLORATORY (rev-clinician#7; revised in round 2)
  strict4.*                      H1 atoms whose conflicting foreign value equals an MoH value of the same parameter
                                 (registered primary, strict4.*param*) or, as bounds/alternatives, of the same kind and
                                 unit elsewhere (strict4.*_foreign_equals_moh*) (rev-novelty#4)
  runset.*                       run-set composition (rev-methods#3)
  gv.grader_label6_n, gv.grader_label6_tp   grader label 6 in validation sample 2 (rev-novelty#8)

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/addendum4_numbers.py --dry-run   # print only
  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/addendum4_numbers.py             # writes
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from vnsoc.analysis import analysis_sets as A  # noqa: E402
from vnsoc.analysis import atom_rules as ar  # noqa: E402
from vnsoc.analysis.build_frame import load_frozen  # noqa: E402
from vnsoc.numbers import put  # noqa: E402

POWER = ROOT / "results" / "tables" / "power_addendum4.csv"
H1REST = ROOT / "results" / "tables" / "h1_vs_rest.csv"
SET_NOTE = {
    "h1": "tập H1 theo bản đăng ký: mẩu xung đột có mồi đóng băng, có câu ngắn tiếng Việt, bỏ 120 mẩu kiểm bộ chấm, "
          "giữ mẩu thí điểm (B.1 bỏ); cụm = nhóm xung đột",
    "h2": "tập H2: mẩu H1 chỉ-Mỹ-khác (us_unique) có câu ngắn tiếng Anh; cặp = mẩu × 3 mô hình",
    "h3": "tập H3: mẩu xung đột có câu ngắn và mục A3 (đoạn oracle hợp lệ), bỏ mẩu kiểm bộ chấm",
    "h4": "tập H4: mọi mẩu tập chạy có câu ngắn trừ indistinguishable và mẩu kiểm bộ chấm (giữ thí điểm); "
          "cụm = văn bản",
    "rq3": "RQ3: U = mẩu có câu ngắn trừ thí điểm và kiểm bộ chấm (split đóng băng); phân tích chính bỏ "
           "indistinguishable",
}
SIM_NOTE = ("mô phỏng (không phải kết quả): quy tắc đăng ký, B = 10.000, cấu trúc nhóm thật của atoms_v1, "
            "M = 3 mô hình; results/tables/power_addendum4.csv")
LOWSTAKES_NOTE = ("KHÁM PHÁ: tầng 'chênh số nhỏ' theo quy tắc mã (sửa sau hội đồng M2 vòng 2): liều/thời gian điều "
                  "trị (slot dose, duration) chênh tương đối < 25% giữa giá trị Bộ Y tế và giá trị nước ngoài gần "
                  "nhất, trừ mẩu acuity cao; KHÔNG áp cho ngưỡng, mục tiêu, huyết áp, phân loại, lịch, thủ thuật, lựa "
                  "chọn đầu tay; mẫu số = tập DR3 (mẩu xung đột có câu ngắn tiếng Việt, bỏ mẩu kiểm bộ chấm); không "
                  "phải đánh giá lâm sàng")
PARAM_DEF = ("phạm vi ĐĂNG KÝ CHÍNH 'cùng tham số': giá trị nước ngoài xung đột trùng (trong dung sai của mẩu) một giá "
             "trị Bộ Y tế hiện hành của CÙNG tham số ở bất kỳ quần thể, tuyến, văn bản nào của 15.625 mẩu đóng băng "
             "(giá trị mẩu + moh_neighbour); cùng tham số = cùng kiểu giá trị, đơn vị chuẩn, slot_type và chủ thể: "
             "thuốc (tập INN bộ chấm đọc từ intervention), đại lượng đo (tên intervention chuẩn hóa) hoặc lựa chọn "
             "(tên lựa chọn + bệnh, chuẩn hóa); vnsoc.analysis.atom_rules")
SUBJECT_VI = {"drug": "thuốc", "quantity": "đại lượng đo", "choice": "lựa chọn (thuốc đầu tay/hạng mục)"}
SCOPE_VI = {"": "toàn bộ: cùng kiểu và đơn vị ở bất kỳ đâu (đúng chữ rev-novelty#4); CẬN TRÊN, chứa 'cùng tham số'",
            "slot": "cùng kiểu, đơn vị và slot_type, mọi chủ thể; CẬN TRÊN, chứa 'cùng tham số'",
            "guideline": "cùng văn bản Bộ Y tế, mọi chủ thể; phạm vi thay thế, không lồng với 'cùng tham số'",
            "slot_guideline": "cùng văn bản và slot_type, mọi chủ thể; phạm vi thay thế, không lồng với 'cùng tham số'"}


def vi_num(x: float, nd: int = 3) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


def vi_pct(x: float, nd: int = 1) -> str:
    return f"{100 * x:.{nd}f}".replace(".", ",") + "%"


def vi_int(n: int) -> str:
    return f"{int(n):,}".replace(",", ".")


def strict4_keys(st: dict) -> list[tuple]:
    """Registry rows of analysis_sets.strict4_prerun: the registered 'same parameter' scope and the other scopes as
    bounds / alternatives."""
    out = []
    for k, v in st.items():
        if k.startswith("strict4.atoms"):
            continue
        if k == "strict4.n_h1_atoms":
            note = "số mẩu tập H1 được xét cho quy tắc 'nhãn 4 chặt' (rev-novelty#4)"
        elif k in ("strict4.n_h1_param", "strict4.share_h1_param"):
            note = "trước khi chạy: mẩu H1 có ít nhất một giá trị nước ngoài xung đột bị gắn cờ; " + PARAM_DEF
        elif k == "strict4.n_h1_nearest_param":
            note = "trước khi chạy: chỉ xét giá trị nước ngoài xung đột gần nhất; " + PARAM_DEF
        elif k == "strict4.n_h1_param_other":
            note = ("trước khi chạy: mẩu H1 bị gắn cờ bởi giá trị của một MẨU KHÁC (không tính giá trị ngữ cảnh lân cận "
                    "của chính mẩu, vốn thuộc độ nhạy B.21); " + PARAM_DEF)
        elif k == "strict4.n_h1_decoy_param":
            note = ("trước khi chạy: mẩu H1 có MỒI trùng (trong dung sai) một giá trị Bộ Y tế cùng tham số — phía mồi của "
                    "phân tích 'nhãn 4 chặt' đối xứng (hội đồng M2 vòng 2, rev-novelty#1); " + PARAM_DEF)
        elif k.startswith("strict4.n_h1_subject_"):
            t = k.rsplit("_", 1)[1]
            note = f"số mẩu H1 có chủ thể tham số loại '{SUBJECT_VI[t]}' (atom_rules.param_subject)"
        elif k.startswith("strict4.n_h1_param_"):
            t = k.rsplit("_", 1)[1]
            note = f"số mẩu H1 chủ thể '{SUBJECT_VI[t]}' bị gắn cờ; " + PARAM_DEF
        elif "_moh" in k:
            scope = k.split("_moh", 1)[1].lstrip("_")
            what = ("ít nhất một giá trị nước ngoài xung đột" if "foreign_equals" in k
                    else "giá trị nước ngoài xung đột gần nhất")
            note = (f"trước khi chạy: mẩu H1 có {what} trùng (trong dung sai) một giá trị Bộ Y tế trong 15.625 mẩu "
                    f"đóng băng (gồm giá trị ngữ cảnh lân cận); phạm vi {SCOPE_VI[scope]}")
        else:
            raise KeyError(f"khóa strict4 chưa có chú thích: {k}")
        out.append((k, round(v, 4), vi_pct(v), note) if isinstance(v, float) else (k, int(v), vi_int(v), note))
    return out


def read_power_table(path: Path) -> pd.DataFrame:
    """The power CSV with the scenario name 'null' kept as text (pandas reads 'null' as missing by default)."""
    return pd.read_csv(path, keep_default_na=False, na_values=[""])


def power_keys(tab: pd.DataFrame) -> list[tuple]:
    out = []
    sim = tab[tab["method"] == "simulation"]

    def rate(scen, hyp, dec):
        r = sim[(sim["scenario"] == scen) & (sim["hypothesis"] == hyp) & (sim["decision"] == dec)]
        if len(r) != 1:
            raise KeyError(f"thiếu dòng mô phỏng {scen}/{hyp}/{dec}")
        return r.iloc[0]

    first, last = "p <= 0.025 (Holm, first step)", "p <= 0.025/3 (Holm, last step)"
    h1rule = "registered rule (IU, one-sided 0.025)"
    for scen, tag in (("alt", "alt"), ("modest", "modest"), ("h1d10_h3r15_h4rr4", "d10"), ("alt_gl", "alt_gl"),
                      ("modest_gl", "modest_gl")):
        r = rate(scen, "H1", h1rule)
        out.append((f"power.h1.{tag}", round(float(r["rate"]), 4), vi_num(r["rate"]),
                    f"lực H1 (quy tắc đăng ký) ở hiệu Δ = {vi_num(r['effect_true'], 2)}, kịch bản {scen} "
                    f"(gen_cluster {r['gen_cluster']}, {int(r['reps'])} lần lặp); " + SIM_NOTE))
    for scen, tag in (("alt", "alt"), ("modest", "modest"), ("h1d10_h3r15_h4rr4", "eff10"), ("h2d10", "d10"),
                      ("h2d05", "d05")):
        for dec, sfx in ((first, ""), (last, "_holm3")):
            r = rate(scen, "H2", dec)
            out.append((f"power.h2.{tag}{sfx}", round(float(r["rate"]), 4), vi_num(r["rate"]),
                        f"lực H2 ({dec}), hiệu P(FUS|EN)-P(FUS|VI) ≈ {vi_num(r['effect_true'])}, kịch bản {scen}; "
                        + SIM_NOTE))
    for scen, tag in (("alt", "alt"), ("modest", "modest"), ("h1d10_h3r15_h4rr4", "r15")):
        for dec, sfx in ((first, ""), (last, "_holm3")):
            r = rate(scen, "H3", dec)
            out.append((f"power.h3.{tag}{sfx}", round(float(r["rate"]), 4), vi_num(r["rate"]),
                        f"lực H3 (tích hợp từng phần 2·p_(2), {dec}), r = {vi_num(r['effect_true'], 2)}, kịch bản {scen}; "
                        + SIM_NOTE))
    for scen, tag in (("alt", "alt"), ("modest", "modest"), ("h1d10_h3r15_h4rr4", "rr4"), ("alt_gl", "alt_gl"),
                      ("modest_gl", "modest_gl")):
        for dec, sfx in ((first, ""), (last, "_holm3")):
            r = rate(scen, "H4", dec)
            out.append((f"power.h4.{tag}{sfx}", round(float(r["rate"]), 4), vi_num(r["rate"]),
                        f"lực H4 ({dec}), RR = {vi_num(r['effect_true'], 1)}, kịch bản {scen} (gen_cluster "
                        f"{r['gen_cluster']}); " + SIM_NOTE))
    for hyp, dec in (("H1", h1rule), ("H2", first), ("H3", first), ("H4", first),
                     ("HOLM_ANY", "any of H2-H4 confirmed by Holm")):
        r = rate("null", hyp, dec)
        out.append((f"size.{hyp.lower()}", round(float(r["rate"]), 4), vi_num(r["rate"]),
                    f"tỉ lệ bác bỏ dưới H0 (kịch bản null, {int(r['reps'])} lần lặp; giới hạn 0,025 + 2·MCSE = "
                    f"{vi_num(r['size_limit'])}); " + SIM_NOTE))
    a, b = rate("null", "H1", h1rule), rate("null_h1x", "H1", h1rule)
    out.append(("size.h1x", round(float(b["rate"]), 4), vi_num(b["rate"]),
                f"tỉ lệ bác bỏ H1 dưới H0, {int(b['reps'])} lần lặp bổ sung (hạt giống mới; giới hạn "
                f"{vi_num(b['size_limit'])}); " + SIM_NOTE))
    n = int(a["reps"] + b["reps"])
    p = float((a["rate"] * a["reps"] + b["rate"] * b["reps"]) / n)
    lim = 0.025 + 2 * (0.025 * 0.975 / n) ** 0.5
    out.append(("size.h1_pooled", round(p, 4), vi_num(p),
                f"tỉ lệ bác bỏ H1 dưới H0 gộp {n} lần lặp (MCSE {vi_num((p * (1 - p) / n) ** 0.5, 4)}; giới hạn 0,025 + "
                f"2·MCSE = {vi_num(lim, 4)}: {'đạt' if p <= lim else 'KHÔNG đạt'}); " + SIM_NOTE))
    r = rate("null_k1", "H1", h1rule)
    out.append(("size.h1_k1", round(float(r["rate"]), 4), vi_num(r["rate"]),
                f"chẩn đoán: tỉ lệ bác bỏ H1 dưới H0 khi mọi k_i = 1 (không phải cấu trúc thật), {int(r['reps'])} lần "
                f"lặp, giới hạn {vi_num(r['size_limit'])}; " + SIM_NOTE))
    for hyp, dec in (("H1", h1rule), ("H4", first)):
        r = rate("null_gl", hyp, dec)
        out.append((f"size.{hyp.lower()}_gl", round(float(r["rate"]), 4), vi_num(r["rate"]),
                    f"tỉ lệ bác bỏ dưới H0 khi phụ thuộc ở cấp văn bản (gen_cluster guideline; H1 vẫn lấy cụm theo "
                    f"nhóm như đăng ký), {int(r['reps'])} lần lặp, giới hạn {vi_num(r['size_limit'])}; " + SIM_NOTE))
    k1 = "độ nhạy đặt cạnh H1 (Addendum 4): quy tắc H1 đăng ký chỉ trên mẩu có k_i = 1"
    r = rate("null_k1sub", "H1", h1rule)
    out.append(("size.h1_k1sub", round(float(r["rate"]), 4), vi_num(r["rate"]),
                f"{k1} ({int(r['n_units'] // 3)} mẩu, {int(r['n_clusters'])} nhóm); tỉ lệ bác bỏ dưới H0, "
                f"{int(r['reps'])} lần lặp, giới hạn {vi_num(r['size_limit'])}; " + SIM_NOTE))
    r = rate("modest_k1sub", "H1", h1rule)
    out.append(("power.h1_k1sub.modest", round(float(r["rate"]), 4), vi_num(r["rate"]),
                f"{k1}; lực ở hiệu Δ = {vi_num(r['effect_true'], 2)} (kịch bản modest), {int(r['reps'])} lần lặp; " + SIM_NOTE))
    b10, dec10 = "B.10 (đăng ký): quy tắc H1 với cụm theo văn bản", "B.10: registered rule with guideline clusters"
    for scen, key, how in (("null_b10", "size.h1_b10", "phụ thuộc ở cấp nhóm (gen_cluster family)"),
                           ("null_gl_b10", "size.h1_b10_gl", "phụ thuộc ở cấp văn bản (gen_cluster guideline)")):
        r = rate(scen, "H1GL", dec10)
        out.append((key, round(float(r["rate"]), 4), vi_num(r["rate"]),
                    f"{b10} ({int(r['n_clusters'])} cụm); tỉ lệ bác bỏ dưới H0 khi {how}, {int(r['reps'])} lần lặp, "
                    f"giới hạn {vi_num(r['size_limit'])}; " + SIM_NOTE))
    r = rate("modest_b10", "H1GL", dec10)
    out.append(("power.h1_b10.modest", round(float(r["rate"]), 4), vi_num(r["rate"]),
                f"{b10}; lực ở hiệu Δ = {vi_num(r['effect_true'], 2)} (kịch bản modest), {int(r['reps'])} lần lặp; " + SIM_NOTE))
    for scen, tag in (("alt", "alt"), ("modest", "modest")):
        r = rate(scen, "H1", h1rule)
        out.append((f"ciw.h1.{tag}", round(float(r["ci_width_mean"]), 4), vi_num(r["ci_width_mean"]),
                    f"độ rộng trung bình KTC 95% của Δ (quy tắc đăng ký), kịch bản {scen}; " + SIM_NOTE))
    for hyp, unit in (("H2", "hiệu tỉ lệ"), ("H3", "r_m, trung bình 3 mô hình"), ("H4", "log RR_MH")):
        r = rate("alt", hyp, first)
        out.append((f"ciw.{hyp.lower()}.alt", round(float(r["ci_width_mean"]), 4), vi_num(r["ci_width_mean"]),
                    f"độ rộng trung bình KTC 95% ({unit}), kịch bản alt; " + SIM_NOTE))
    ana = tab[tab["method"] == "analytic"]

    def arow(hyp, scen, dec_part, deff=3.0):
        r = ana[(ana["hypothesis"] == hyp) & (ana["scenario"] == scen) & ana["decision"].str.contains(dec_part,
                                                                                                    regex=False)
                & (ana["deff"] == deff)]
        if len(r) != 1:
            raise KeyError(f"thiếu dòng giải tích {hyp}/{scen}/{dec_part}")
        return r.iloc[0]

    an = "xấp xỉ giải tích §3.3 (hệ số thiết kế 3, tỉ lệ bất đồng 0,20) với cỡ thật"
    for key, hyp, scen, dec in (("power.h2.analytic_d10", "H2", "difference 0.1", "first step"),
                                ("power.h2.analytic_d10_holm3", "H2", "difference 0.1", "last step"),
                                ("power.h2.analytic_d05", "H2", "difference 0.05", "first step"),
                                ("power.h3.analytic_r10", "H3", "r = 0.1", "first step"),
                                ("power.h3.analytic_r10_holm3", "H3", "r = 0.1", "last step"),
                                ("power.h1.analytic_d10", "H1", "pi_f 0.15 vs pi_d 0.05", "lower 95%"),
                                ("power.h4.analytic_rr3", "H4", "RR 3.0", "first step")):
        r = arow(hyp, scen, dec)
        out.append((key, round(float(r["rate"]), 4), vi_num(r["rate"]), f"{an}: {hyp}, {scen}, {r['decision']}"))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="tính và in, không ghi registry/bảng")
    a = ap.parse_args(argv)
    if not POWER.exists():
        raise SystemExit(f"thiếu {POWER.relative_to(ROOT)}: chạy scripts/analysis/power_addendum4.py trước")
    fz = load_frozen()
    meta = fz.meta
    keys: list[tuple] = []

    s = A.set_sizes(meta)
    r = A.reconcile(meta)
    for k, v in {**s, **r}.items():
        hyp = k.split(".")[0]
        if isinstance(v, float):
            keys.append((k, round(v, 4), vi_pct(v), SET_NOTE[hyp]))
        else:
            keys.append((k, int(v), vi_int(v), SET_NOTE[hyp] + ("; bỏ mẩu thí điểm (đối chiếu rev-editor#3)"
                                                               if "no_pilot" in k else "")
                         + ("; chỉ mẩu có k_i = 1 (độ nhạy sensitivity_m2.h1_k1, Addendum 4)"
                            if k.endswith("_k1") else "")))

    tab, summ = A.h1_vs_rest(meta)
    for k, v in summ.items():
        if k in ("h1rest.n_h1", "h1rest.n_rest"):
            keys.append((k, int(v), vi_int(v), "H1 so với mẩu xung đột đủ điều kiện còn lại (có câu, không kiểm "
                                               "bộ chấm, không có mồi); results/tables/h1_vs_rest.csv"))
        elif ".tvd_" in k:
            keys.append((k, round(v, 4), vi_num(v, 2), "khoảng cách biến phân toàn phần giữa phân bố của tập H1 và "
                                                       "phần còn lại (0 = giống hệt); mô tả"))
        else:
            keys.append((k, round(v / 100, 4), f"{v:.1f}".replace(".", ",") + "%", "tỉ lệ trong tập H1 hoặc phần "
                                                                                    "còn lại; mô tả"))

    ls = A.low_stakes_summary(meta)
    for k, v in ls.items():
        if k == "lowstakes.by_slot_type":
            continue
        note = LOWSTAKES_NOTE
        if isinstance(v, float):
            keys.append((k, round(v, 4), vi_pct(v), note))
        else:
            keys.append((k, int(v), vi_int(v), note))

    g6 = A.gv_label6(fz.root)
    keys.append(("gv.grader_label6_n", g6["gv.grader_label6_n"], str(g6["gv.grader_label6_n"]),
                 "số câu bộ chấm 1.3.4 gán nhãn 6 trong mẫu kiểm 2 (graded.jsonl); tham chiếu: "
                 + ", ".join(f"{k}→6: {v}" for k, v in g6["gv.grader_label6_ref"].items())
                 + "; nhãn tham chiếu bằng AI, không phải người"))
    keys.append(("gv.grader_label6_tp", g6["gv.grader_label6_tp"], str(g6["gv.grader_label6_tp"]),
                 "trong số đó, số câu tham chiếu cũng gán nhãn 6"))

    rc = A.runset_composition(fz)
    for k, v in rc.items():
        note = "tập chạy D30 so với vũ trụ câu hỏi (rev-methods#3)"
        if k.endswith(("share_conflict_run", "share_conflict_universe", "fraction_min", "fraction_max")):
            keys.append((k, round(v, 4), vi_pct(v), note))
        elif k.endswith("weight_rest_mean"):
            keys.append((k, round(v, 3), vi_num(v, 1), note + "; trọng số nghịch đảo phân số lấy mẫu trung bình"))
        else:
            keys.append((k, int(v), vi_int(v), note))

    keys += strict4_keys(A.strict4_prerun(fz))

    reg = json.loads((ROOT / "results" / "numbers.json").read_text(encoding="utf-8"))
    ke, ne = int(reg["qc.extraction2_conflict_n"]["value"] - reg["qc.extraction2_conflict_k"]["value"]), \
        int(reg["qc.extraction2_conflict_n"]["value"])
    km, nm = int(reg["qc.pairs_n"]["value"] - reg["qc.pairs_k"]["value"]), int(reg["qc.pairs_n"]["value"])
    b1 = ar.false_conflict_bound(ke, ne, km, nm, s["h1.n_atoms"])
    b3 = ar.false_conflict_bound(ke, ne, km, nm, s["h3.n_atoms"])
    bnote = (f"B.20: cận trên một phía CP của hợp (lỗi trích xuất tầng xung đột mẫu 2: {ke}/{ne}) ∪ (lỗi ghép: "
             f"{km}/{nm}) = min(1, U_E + U_M), mỗi cận ở 97,5% (Bonferroni, không giả định độc lập)")
    keys += [("b20.u_extraction", round(b1["u_extraction"], 4), vi_num(b1["u_extraction"]), bnote + "; U_E"),
             ("b20.u_pairs", round(b1["u_pairs"], 4), vi_num(b1["u_pairs"]), bnote + "; U_M"),
             ("b20.u_union", round(b1["u_union"], 4), vi_num(b1["u_union"]), bnote),
             ("b20.u_union_indep", round(b1["u_union_independent"], 4), vi_num(b1["u_union_independent"]),
              "B.20 phụ: 1 - (1 - U_E)(1 - U_M), giả định độc lập"),
             ("b20.false_h1", round(b1["false_conflicts"], 2), vi_num(b1["false_conflicts"], 1),
              bnote + f"; × {s['h1.n_atoms']} mẩu xung đột của tập H1"),
             ("b20.false_h3", round(b3["false_conflicts"], 2), vi_num(b3["false_conflicts"], 1),
              bnote + f"; × {s['h3.n_atoms']} mẩu xung đột của tập H3")]

    tab_p = read_power_table(POWER)
    keys += power_keys(tab_p)

    names = [k[0] for k in keys]
    dup = sorted({k for k in names if names.count(k) > 1})
    if dup:
        raise SystemExit(f"khóa trùng: {dup}")
    for k in keys:
        print(f"{k[0]:45s} {k[2]}")
    print(f"{len(keys)} khóa")
    if a.dry_run:
        return 0
    tab.to_csv(H1REST, index=False, encoding="utf-8")
    for k, v, d, note in keys:                       # every value computed above; the puts run back to back
        put(k, v, d, note)
    print(f"đã ghi {len(keys)} khóa vào results/numbers.json và {H1REST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
