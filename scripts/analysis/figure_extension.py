"""Figure 4 of manuscript/jamia/main.md: extension study (Addendum 6). Written before any main request of the extension
was sent, so that the display does not depend on the results. Reads results/extension/summary.json only.

  (A) strict Δ under the MoH cue (Vietnamese) by model, 95% BCa interval, with the registered developer-balanced
      estimate E1 (its conservative interval) below;
  (B) net foreign share of non-concordant answers (strict foreign minus weighted decoy) against model size, the two
      families of E4 joined by lines;
  (C) shift from no cue to a named document: toward the foreign value (foreign guideline named) and toward the MoH
      value (MoH document named), by model (the two parts of E3).
Colour means the same as in Figure 2: vermillion = foreign value, blue = MoH value. Filled marks = core models, open
marks = descriptive medical models.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/figure_extension.py \
      [--summary results/extension/summary.json] [--out results/figures] [--synthetic]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))

import figures_main as fm  # noqa: E402
import numpy as np  # noqa: E402

from vnsoc.run import extension as rx  # noqa: E402

plt = fm.plt
FOREIGN, MOH = fm.OKABE_ITO["vermillion"], fm.OKABE_ITO["blue"]
INK, MUTED = "#222222", "#8A8A8A"
FAMILY = {"qwen35": ("Qwen3.5", "o", "-", INK), "gemma3": ("Gemma 3", "s", "--", "#6B6B6B")}


def model_rows(S: dict) -> list[dict]:
    """Models present in the summary, in the order of configs/extension.yaml (never sorted by result)."""
    pm = S["secondary"]["per_model"]
    return [m for m in rx.models() if m["key"] in pm and "A1_vi" in pm[m["key"]]]


def panel_a(ax, S: dict, rows: list[dict]) -> None:
    pm, e1 = S["secondary"]["per_model"], S["confirmatory"]["E1"]
    for y, m in enumerate(rows):
        d, core = pm[m["key"]]["A1_vi"]["delta_s"], m["set"] == "core"
        ax.plot([d["lo"], d["hi"]], [y, y], color=FOREIGN, lw=1.2, solid_capstyle="butt", zorder=2)
        ax.plot(d["estimate"], y, "o", ms=5, mec=FOREIGN, mfc=FOREIGN if core else "white", mew=1.2, zorder=3)
    y = len(rows) + 0.4
    ax.plot([e1["lo"], e1["hi"]], [y, y], color=INK, lw=2, solid_capstyle="butt")
    ax.plot(e1["estimate"], y, "D", ms=6, color=INK)
    ax.axvline(0, color=MUTED, lw=0.8, zorder=1)
    ax.set_yticks(list(range(len(rows))) + [y], [m["name"] for m in rows] + ["E1 (registered)"])
    ax.get_yticklabels()[-1].set_fontweight("bold")
    ax.set_ylim(y + 0.7, -0.7)
    ax.set_xlabel("Strict Δ: foreign minus decoy matches")
    ax.set_title("A. Excess foreign matches, MoH cue", loc="left")


def panel_b(ax, S: dict, rows: list[dict]) -> None:
    pm = S["secondary"]["per_model"]
    ladders: dict[str, list] = {}
    for m in rows:
        x = pm[m["key"]]["A1_vi"].get("net_s_of_wrong")
        if x is None:
            continue
        fam = m.get("ladder")
        if fam:
            ladders.setdefault(fam, []).append((m["params_b"], x["estimate"], x["lo"], x["hi"]))
        else:
            ax.plot(m["params_b"], x["estimate"], "^", ms=4.5, mfc="#CFCFCF" if m["set"] == "core" else "white",
                    mec=MUTED, mew=0.8, zorder=2)
    for k, (fam, pts) in enumerate(sorted(ladders.items())):
        name, mk, ls, col = FAMILY[fam]
        pts = np.array(sorted(pts))
        jit = pts[:, 0] * (1 + (0.02 if k else -0.02))             # tách hai khoảng ở cùng cỡ
        ax.vlines(jit, pts[:, 2], pts[:, 3], color=col, lw=0.8, zorder=3)
        ax.plot(jit, pts[:, 1], marker=mk, ls=ls, color=col, ms=5, lw=1.5, label=name, zorder=4)
    ax.plot([], [], "^", ms=4.5, mfc="#CFCFCF", mec=MUTED, mew=0.8, label="Other models")
    ax.axhline(0, color=MUTED, lw=0.8, zorder=1)
    ax.set_xscale("log", base=2)
    ticks = [4, 8, 16, 32]
    ax.set_xticks(ticks, [str(t) for t in ticks])
    ax.set_xlim(3.3, 36)
    ax.set_xlabel("Parameters (billions, log scale)")
    ax.set_ylabel("Net foreign share of\nnon-concordant answers")
    ax.set_title("B. Net foreign share, by size", loc="left")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=3, columnspacing=1.2,
              handletextpad=0.5)


def panel_c(ax, S: dict, rows: list[dict]) -> None:
    pm = S["secondary"]["per_model"]
    for y, m in enumerate(rows):
        r, core = pm[m["key"]], m["set"] == "core"
        if "pull_foreign" not in r:
            continue
        f, v = r["pull_foreign"]["estimate"], r["pull_moh"]["estimate"]
        ax.plot([f, v], [y, y], color="#CFCFCF", lw=1.5, zorder=1)
        ax.plot(f, y, "o", ms=5.5, mec=FOREIGN, mfc=FOREIGN if core else "white", mew=1.2, zorder=3)
        ax.plot(v, y, "s", ms=5, mec=MOH, mfc=MOH if core else "white", mew=1.2, zorder=2)
    ax.plot([], [], "o", ms=5.5, color=FOREIGN, label="Foreign guideline named: its value")
    ax.plot([], [], "s", ms=5, color=MOH, label="MoH document named: MoH value")
    ax.axvline(0, color=MUTED, lw=0.8, zorder=0)
    ax.set_yticks(range(len(rows)), [m["name"] for m in rows])
    ax.set_ylim(len(rows) - 0.3, -0.7)
    ax.set_xlabel("Change in share of answers, named document minus no cue")
    ax.set_title("C. Which document moves the answer", loc="left")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=2)


def figure(S: dict, out: Path, synthetic: bool = False) -> list[str]:
    fm.setup()
    rows = model_rows(S)
    fig = plt.figure(figsize=(7.2, 6.2))
    g = fig.add_gridspec(2, 2, height_ratios=[1, 1], hspace=0.5, wspace=0.62)
    panel_a(fig.add_subplot(g[0, 0]), S, rows)
    panel_b(fig.add_subplot(g[0, 1]), S, rows)
    panel_c(fig.add_subplot(g[1, :]), S, rows)
    return fm.save(fig, out, "fig_extension", synthetic)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="figure_extension")
    ap.add_argument("--summary", default="results/extension/summary.json")
    ap.add_argument("--out", default="results/figures")
    ap.add_argument("--synthetic", action="store_true")
    a = ap.parse_args(argv)
    S = json.loads((ROOT / a.summary).read_text(encoding="utf-8"))
    print("\n".join(figure(S, ROOT / a.out, a.synthetic)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
