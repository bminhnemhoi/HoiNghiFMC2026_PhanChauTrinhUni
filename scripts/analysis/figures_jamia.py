"""Figures 1-3 of manuscript/jamia/main.md (D101): plain-language labels, one item set per panel, values from result files.

  fig_jamia1  (A) item flow from the MoH corpus to the H1 set; (B) the anatomy item (rule D76, frozen values only)
  fig_jamia2  H1 set, Vietnamese, MoH named: (A) excess of foreign over decoy matches by model, registered and strict;
              (B) pooled excess when the values that the MoH uses elsewhere are withdrawn in widening steps
  fig_jamia3  conflict items: answers by condition and language (MoH value, foreign or superseded, other, none)
Color: blue = MoH value, vermillion = foreign or superseded value, greys = the rest, black = decoy.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/figures_jamia.py [--out results/figures]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))

import figure_atom_anatomy as anatomy  # noqa: E402
import figures_main as fm  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from vnsoc.numbers import en_format  # noqa: E402

plt = fm.plt
MOH, FOREIGN, INK, MUTED = fm.OKABE_ITO["blue"], fm.OKABE_ITO["vermillion"], "#222222", "#8A8A8A"
OTHER, NONE, TINT = "#BFBFBF", "#EDEDED", "#E8F1F8"
MODELS = (("qwen3_8b", "Qwen3-8B"), ("sailor2_8b", "Sailor2-8B-Chat"), ("vistral_7b", "Vistral-7B-Chat"))
API = (("claude_sonnet_5_5", "Claude Sonnet 5.5"), ("claude_haiku_5_5", "Claude Haiku 5.5"))
CONDITIONS = (("A0", "No cue"), ("A1", "MoH named"), ("A2", "Retrieved passages"), ("A3", "Exact passage"))
RUNGS = (("registered", "None withdrawn\n(registered)"), ("param", "Same parameter\n(registered strict)"),
         ("slot", "Same type of value\nand unit"), ("all", "Any value in\nthe same unit"))
FLOW = (("{design.frozen_n_guidelines} current MoH guidelines", "frozen October 15, 2026"),
        ("{qc.n_atoms} items", "one value, verbatim span and page"),
        ("{qc.n_conflict} conflict items", "a named foreign value differs"),
        ("{h3.n_atoms_before_a3} conflict items asked", "not duplicate or contradictory, usable\nquestion, not used to validate the grader"),
        ("{h1.n_atoms} items with a decoy (H1 set)", "a plausible decoy could be defined"))


def fill(text: str, reg: dict) -> str:
    import re

    return re.sub(r"\{([A-Za-z0-9_.]+)\}", lambda m: en_format(str(reg[m.group(1)]["display"])), text)


def fig1(reg: dict, atom: dict, out: Path) -> list[str]:
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.35), gridspec_kw={"width_ratios": [1, 1.45]})
    a.set_axis_off()
    a.set_xlim(0, 1)
    n, h = len(FLOW), 0.148
    ys = np.linspace(1 - h, 0, n)
    a.set_ylim(-0.01, 1.01)
    for i, (y, (head, sub)) in enumerate(zip(ys, FLOW)):
        last = i == n - 1
        a.add_patch(FancyBboxPatch((0.01, y), 0.98, h, boxstyle="round,pad=0,rounding_size=0.02", lw=0.9,
                                   ec=MOH, fc=TINT if not last else "#CFE2F1"))
        two = "\n" in sub
        a.text(0.5, y + h * (0.76 if two else 0.68), fill(head, reg), ha="center", va="center", fontsize=8,
               fontweight="bold", color=INK)
        a.text(0.5, y + h * (0.31 if two else 0.27), sub, ha="center", va="center", fontsize=6.6, color=INK,
               linespacing=1.05)
        if i:
            a.annotate("", (0.5, y + h + 0.003), (0.5, ys[i - 1] - 0.003),
                       arrowprops={"arrowstyle": "-|>", "lw": 0.9, "color": MOH, "shrinkA": 0, "shrinkB": 0})
    a.set_title("A. From guidelines to the H1 set", loc="left")
    role = {"moh": (MOH, "MoH value"),
            "foreign_conflict": (FOREIGN, "foreign value (conflict)"), "foreign_same": (MUTED, "same as MoH: no conflict"),
            "decoy": ("#000000", "decoy")}
    R = [r for r in anatomy.rows(atom) if r["role"] != "superseded"]      # recorded superseded value misread (D102)
    vn, tol = atom["vn"][0]["lo"], float(atom.get("tolerance") or 0)
    b.axvspan(vn - tol, vn + tol, color=MOH, alpha=0.13, lw=0)
    b.text(vn, len(R) - 0.38, "MoH value ± tolerance", ha="center", va="bottom", fontsize=6.6, color=MOH)
    for i, r in enumerate(R):
        y = len(R) - 1 - i
        col, name = role[r["role"]]
        b.plot(r["value"], y, "D" if r["role"] == "decoy" else "o", ms=6, color=col,
               mew=1.3, zorder=3)
        right = r["value"] > 8
        b.text(r["value"] + (-0.45 if right else 0.45), y, f"{r['text']}  {name}", fontsize=7, va="center",
               ha="right" if right else "left", color=INK)
    b.set_yticks(range(len(R)), [r["label"].replace(", Decision ", " ").replace(" (fixed before the runs)", "")
                                 for r in reversed(R)])
    b.set_ylim(-0.6, len(R) + 0.1)
    b.set_xlim(-0.8, 8)
    b.set_xlabel("Minimum age for weekly isoniazid–rifapentine (years)")
    b.set_title("B. One item", loc="left")
    b.spines["left"].set_visible(False)
    b.tick_params(axis="y", length=0)
    fig.tight_layout(w_pad=1.5)
    return fm.save(fig, out, "fig_jamia1", False)


def _interval(ax, y, r, color, filled, marker="o", lw=1.2):
    ax.plot([r["ci_lo"], r["ci_hi"]], [y, y], color=color, lw=lw, solid_capstyle="butt", zorder=2)
    ax.plot(r["delta"], y, marker, ms=5, mec=color, mfc=color if filled else "white", mew=1.2, zorder=3)


def fig2(C: dict, R: dict, api_reg: dict, out: Path) -> list[str]:
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw={"width_ratios": [1.25, 1]})
    pooled = {"reg": {k: R["main"]["h1"][k] for k in ("delta", "ci_lo", "ci_hi")}, "strict": R["strict"]["strict_symmetric"]}
    rows = [("Three open models", pooled["reg"], pooled["strict"], INK)]
    rows += [(name, C["registered_by_model"][m], C["strict_by_model"][m], FOREIGN) for m, name in MODELS]
    strict_api = {r["model"]: {"delta": r["delta"], "ci_lo": r["delta_lo"], "ci_hi": r["delta_hi"]}
                  for r in C["api_strict"]}
    rows += [(name, api_reg[m], strict_api[m], MUTED) for m, name in API]
    ys = [0, 1.25, 2.25, 3.25, 4.5, 5.5]
    for y, (_, reg, st, col) in zip(ys, rows):
        _interval(a, y - 0.15, reg, col, True)
        _interval(a, y + 0.17, st, col, False)
    a.axvline(0, color=MUTED, lw=0.8, zorder=1)
    a.set_yticks(ys, [r[0] for r in rows])
    a.get_yticklabels()[0].set_fontweight("bold")
    a.set_ylim(6.0, -0.6)
    a.plot([], [], "o", ms=5, color=INK, label="All foreign values (registered)")
    a.plot([], [], "o", ms=5, mec=INK, mfc="white", mew=1.2, label="Strict")
    a.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.42, -0.2), ncol=2, handletextpad=0.2,
             columnspacing=1.2)
    a.set_xlabel("Δ: foreign minus decoy matches")
    a.set_title("A. Excess of foreign values, by model", loc="left")
    lad = {r["rung"]: r for r in R["ladder"]}
    for y, (k, _) in enumerate(RUNGS):
        _interval(b, y, lad[k], INK, k == "registered")
    b.axvline(0, color=MUTED, lw=0.8, zorder=1)
    b.set_yticks(range(len(RUNGS)), [t for _, t in RUNGS])
    b.set_ylim(len(RUNGS) - 0.4, -0.6)
    b.set_xlabel("Δ, three open models")
    b.set_title("B. MoH values withdrawn", loc="left")
    for ax in (a, b):
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
    fig.tight_layout(w_pad=1.5)
    return fm.save(fig, out, "fig_jamia2", False)


def fig3(C: dict, out: Path) -> list[str]:
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.35), sharey=True)
    parts = (("moh", MOH, "MoH value", "white"), ("fs", FOREIGN, "Foreign or superseded value", "white"),
             ("other", OTHER, "Other value", INK), ("none", NONE, "No value", INK))
    for ax, (lg, title) in zip(axes, (("vi", "A. Questions in Vietnamese"), ("en", "B. Questions in English"))):
        for y, (c, _) in enumerate(CONDITIONS):
            left = 0.0
            for k, col, _, tcol in parts:
                v = C["shares"][lg][c][k]["estimate"]
                ax.barh(y, v, left=left, height=0.68, color=col, edgecolor="white", linewidth=0.8)
                if v >= 0.06:
                    ax.text(left + v / 2, y, f"{100 * v:.1f}", ha="center", va="center", fontsize=7, color=tcol)
                left += v
        ax.set_yticks(range(4), [t for _, t in CONDITIONS])
        ax.set_ylim(3.5, -0.5)
        ax.set_xlim(0, 1)
        ax.set_xticks(np.linspace(0, 1, 6), [f"{x:.0f}" for x in np.linspace(0, 100, 6)])
        ax.set_xlabel("Share of answers (%)")
        ax.set_title(title, loc="left")
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
    hs = [plt.Rectangle((0, 0), 1, 1, fc=col) for _, col, _, _ in parts]
    fig.tight_layout(rect=(0, 0.08, 1, 1), w_pad=1.5)
    fig.legend(hs, [t for _, _, t, _ in parts], frameon=False, loc="lower center", ncol=4, handlelength=1.1,
               handleheight=1.0)
    return fm.save(fig, out, "fig_jamia3", False)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "results" / "figures"))
    a = ap.parse_args(argv)
    out = Path(a.out)
    reg = json.loads((ROOT / "results/numbers.json").read_text(encoding="utf-8"))
    reg = reg.get("numbers", reg)
    C = json.loads((ROOT / "results/main_dr9/condition_shares.json").read_text(encoding="utf-8"))
    R = json.loads((ROOT / "results/main_dr9/results.json").read_text(encoding="utf-8"))
    api = {m: dict(zip(("delta", "ci_lo", "ci_hi"),
                       (reg[f"api.{m.split('_')[1]}_a1_vi_delta"]["value"],
                        *reg[f"api.{m.split('_')[1]}_a1_vi_delta_ci"]["value"]))) for m, _ in API}
    atoms = [json.loads(x) for x in (ROOT / "data/frozen/atoms_v1.jsonl").read_text(encoding="utf-8").splitlines()
             if x.strip()]
    fm.setup()
    for f in fig1(reg, anatomy.select_atom(atoms), out) + fig2(C, R, api, out) + fig3(C, out):
        print("->", f)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
