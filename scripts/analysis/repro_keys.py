"""Registry keys of the pre-run reproducibility and hardware checks (Addendum 4 §5, D65; review M2 rev-methods#8,
rev-novelty#6, rev-editor#6).

Reads review/runs/agreement_2026-11-18.json (written by scripts/run_agreement.py from the benchmark outputs on
grader-validation atoms; labels of the frozen grader compared for agreement only) and results/run_forecast.json.
Writes repro.* and fc.* keys:  $PY scripts/analysis/repro_keys.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402

AGREE = ROOT / "review" / "runs" / "agreement_2026-11-18.json"
FORECAST = ROOT / "results" / "run_forecast.json"


def pct(x: int, n: int) -> float:
    return round(100.0 * x / n, 1)


def summary(ag: dict) -> dict:
    same = ag["qwen_modal_seq_vs_seq"]["overall"]
    order = ag["qwen_A10G_order_consecutive_vs_kmajor"]["overall"]
    par = ag["qwen_modal_seq_vs_par4"]["greedy"]
    cross = [ag[k]["overall"] for k in ("qwen_L4seq_vs_A10Gseq", "sailor2_L4seq_vs_A10Gseq", "vistral_L4seq_vs_A10Gseq")]
    lap = ag["qwen3_8b_laptop8192_vs_modal_seq"]["greedy"]
    laplap = ag["qwen_laptop_underload_vs_laptop8192"]["greedy"]
    cross_pct = [pct(c["label_same"], c["n_graded"]) for c in cross]
    rep = {m: ag[k]["overall"] for m, k in (("qwen", "qwen_A10G_seq_vs_seq"), ("sailor2", "sailor2_8b_A10G_seq_vs_seq"),
                                             ("vistral", "vistral_7b_A10G_seq_vs_seq"))}
    win = [ag[k]["overall"] for k in ("qwen3_8b_A10G_A1_ctx4096_vs_8192", "sailor2_8b_A10G_A1_ctx4096_vs_8192",
                                      "vistral_7b_A10G_A1_ctx4096_vs_8192")]
    out = {
        "same_gpu_identical": same["text_same"], "same_gpu_n": same["n"],
        "order_identical": order["text_same"], "order_n": order["n"],
        "par4_text_pct": pct(par["text_same"], par["n"]), "par4_label_pct": pct(par["label_same"], par["n_graded"]),
        "cross_gpu_label_pct_min": min(cross_pct), "cross_gpu_label_pct_max": max(cross_pct),
        "laptop_modal_label_pct": pct(lap["label_same"], lap["n_graded"]),
        "laptop_laptop_label_pct": pct(laplap["label_same"], laplap["n_graded"]),
        "window_a1_identical": sum(w["text_same"] for w in win), "window_a1_n": sum(w["n"] for w in win),
    }
    for m, r in rep.items():
        out[f"a10g_rep_{m}_text_pct"] = pct(r["text_same"], r["n"])
        out[f"a10g_rep_{m}_label_pct"] = pct(r["label_same"], r["n_graded"])
    out["a10g_rep_n"] = rep["qwen"]["n"]
    return out


def vi(v: float, nd: int = 1) -> str:
    """Display in the registry's Vietnamese style (decimal comma); vnsoc.numbers.en_format swaps it for English."""
    return f"{v:.{nd}f}".replace(".", ",")


def main() -> int:
    s = summary(json.loads(AGREE.read_text(encoding="utf-8")))
    notes = {
        "same_gpu_identical": "đầu ra giống hệt khi chạy lại cùng GPU (L4), tuần tự, cùng thứ tự, 2 container (qwen3, 150 yêu cầu)",
        "same_gpu_n": "số yêu cầu so ở phép chạy lại cùng GPU",
        "order_identical": "mẫu A2 giống hệt khi đổi thứ tự (A10G, 10 câu × 5 mẫu)",
        "order_n": "số yêu cầu so khi đổi thứ tự",
        "par4_text_pct": "% văn bản greedy giống hệt: 4 yêu cầu song song vs tuần tự (L4)",
        "par4_label_pct": "% nhãn greedy trùng: 4 song song vs tuần tự",
        "cross_gpu_label_pct_min": "% nhãn trùng L4 vs A10G (thấp nhất trong 3 mô hình)",
        "cross_gpu_label_pct_max": "% nhãn trùng L4 vs A10G (cao nhất)",
        "laptop_modal_label_pct": "% nhãn greedy trùng laptop vs Modal L4 (qwen3)",
        "laptop_laptop_label_pct": "% nhãn greedy trùng laptop vs laptop, hai lần nạp (qwen3)",
        "window_a1_identical": "câu A1 giống hệt giữa cửa sổ 4.096 và 8.192 trên A10G (3 mô hình × 30)",
        "window_a1_n": "số câu A1 so ở phép thử cửa sổ",
        "a10g_rep_n": "số yêu cầu mỗi mô hình ở phép chạy lặp trên A10G (container khác)",
    }
    for m in ("qwen", "sailor2", "vistral"):
        notes[f"a10g_rep_{m}_text_pct"] = f"% văn bản giống hệt khi chạy lặp trên A10G ở container khác ({m})"
        notes[f"a10g_rep_{m}_label_pct"] = f"% nhãn trùng khi chạy lặp trên A10G ở container khác ({m})"
    for k, v in s.items():
        disp = f"{vi(v)}%" if "_pct" in k else f"{v:,}".replace(",", ".")
        numbers.put(f"repro.{k}", v, disp, note=notes[k])
    fc = json.loads(FORECAST.read_text(encoding="utf-8"))
    for k, note in (("gpu_h_mean", "giờ GPU dự báo chạy chính (A10G tuần tự)"),
                    ("usd_mean", "USD dự báo chạy chính Modal"), ("usd_p90", "USD dự báo, bootstrap P90")):
        v = fc[k]
        numbers.put(f"fc.{k}", v, vi(v, 1) if k.startswith("gpu") else vi(v, 2), note=note)
    print(json.dumps(s, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
