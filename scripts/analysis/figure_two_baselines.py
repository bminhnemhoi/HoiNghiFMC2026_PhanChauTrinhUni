"""Figure 2C (exploratory): two chance baselines for foreign matches, side by side, per model and pooled.

For each cell (pooled open models, then each open model; Vietnamese A1 short answers on H1 conflict atoms):
  * decoy baseline (registered H1):  Delta = pi_f - pi_d, with its registered interval (results_main: main.h1 and
    main.h1_per_model);
  * local-perturbation baseline (GT-FENG, Addendum 4 Section 17.1): excess foreign matches per answer, (O - N) / n_responses,
    family "foreign", with the conflict-family bootstrap interval of E divided by the same n_responses
    (scripts/analysis/gtfeng.py results.json: cells.<cell>.main.families.foreign).
Both are excess foreign matches per answer over a chance comparator, so they share one axis; the figure shows whether
they agree, and which is more sensitive if they do not. Nothing is tested here; it reads the two results files only.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/figure_two_baselines.py \
      --results results/main/results.json --gtfeng results/gtfeng/results.json [--out results/figures]
  # rehearsal (synthetic): --results results/rehearsal/results.json --gtfeng results/rehearsal_gtfeng/results.json
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CELLS = ("pooled", "qwen3_8b", "sailor2_8b", "vistral_7b")


def _fm():
    spec = importlib.util.spec_from_file_location("figures_main", ROOT / "scripts" / "analysis" / "figures_main.py")
    fm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fm)
    return fm


def rows(R: dict, G: dict) -> list[dict]:
    """One row per cell present in both files: decoy (delta, lo, hi) and perturbation (excess, lo, hi) per answer."""
    out = []
    main = R.get("main") or {}
    for c in CELLS:
        h = main.get("h1") if c == "pooled" else (main.get("h1_per_model") or {}).get(c)
        g = ((G.get("cells") or {}).get(c) or {}).get("main") or {}
        f = (g.get("families") or {}).get("foreign") or {}
        n = g.get("n_responses")
        if not h or h.get("delta") is None or not f or not n:
            continue
        ci = (f.get("ci") or {}).get("E") or [None, None]
        out.append({"cell": c, "decoy": h["delta"], "decoy_lo": h.get("ci_lo"), "decoy_hi": h.get("ci_hi"),
                    "pert": f["E"] / n, "pert_lo": None if ci[0] is None else ci[0] / n,
                    "pert_hi": None if ci[1] is None else ci[1] / n, "n_responses": n})
    return out


def draw(rs: list[dict], out: Path, synthetic: bool) -> list[str]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fm = _fm()
    fm.setup()
    names = {"pooled": "Pooled open models"} | fm.NAMES
    fig, ax = plt.subplots(figsize=(4.6, 0.62 * len(rs) + 1.0))
    for i, r in enumerate(rs):
        y = len(rs) - 1 - i
        for dy, key, col, mk, lab in ((0.14, "decoy", fm.OKABE_ITO["blue"], "o", "Decoy baseline (H1): π_f − π_d"),
                                      (-0.14, "pert", fm.OKABE_ITO["black"], "s",
                                       "Local-perturbation baseline: (observed − expected) / answers")):
            v, lo, hi = r[key] * 100, r[f"{key}_lo"], r[f"{key}_hi"]
            xerr = None if lo is None or hi is None else [[v - lo * 100], [hi * 100 - v]]
            ax.errorbar(v, y + dy, xerr=xerr, fmt=mk, color=col, ms=4.5, capsize=2.5, lw=1,
                        label=lab if i == 0 else None)
    ax.axvline(0, color=fm.OKABE_ITO["grey"], lw=0.8, ls="--")
    ax.set_yticks(range(len(rs)), [names.get(r["cell"], r["cell"]) for r in reversed(rs)])
    ax.set_ylim(-0.6, len(rs) - 0.4)
    ax.set_xlabel("Excess foreign matches per 100 answers (95% CI)")
    ax.set_title("C. Two chance baselines (exploratory)", loc="left")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.28), ncol=1)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout()
    return fm.save(fig, out, "fig2c_two_baselines", synthetic=synthetic)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True, help="results.json of scripts/analysis/results_main.py")
    ap.add_argument("--gtfeng", required=True, help="results.json of scripts/analysis/gtfeng.py")
    ap.add_argument("--out", default=str(ROOT / "results" / "figures"))
    a = ap.parse_args(argv)
    R = json.loads(Path(a.results).read_text(encoding="utf-8"))
    G = json.loads(Path(a.gtfeng).read_text(encoding="utf-8"))
    syn = bool((R.get("meta") or {}).get("synthetic") or (G.get("meta") or {}).get("synthetic"))
    rs = rows(R, G)
    if not rs:
        raise SystemExit("không có ô nào có đủ cả hai mốc")
    for r in rs:
        print(f"  {r['cell']}: decoy {r['decoy']:.4f} [{r['decoy_lo']}, {r['decoy_hi']}]; "
              f"perturbation {r['pert']:.4f} [{r['pert_lo']}, {r['pert_hi']}] (n={r['n_responses']})")
    for f in draw(rs, Path(a.out), syn):
        print("->", f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
