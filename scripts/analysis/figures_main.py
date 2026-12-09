"""Figures 1-5 of manuscript/main.md, matplotlib, PDF + PNG, Okabe-Ito colour-blind-safe palette, deterministic (no
timestamps in the files; fixed hash salt). Figure 1 reads only the number registry (results/numbers.json, design counts
fixed before the runs); Figures 2-5 read the results of scripts/analysis/results_main.py (results.json).

  Figure 1  Study workflow with the count of every step (registry keys; no hand-typed number).

  Figure 2  Attribution at A1 on conflict atoms. (A) label shares L1-L6 by model and language (stacked), with the
            k_i-weighted decoy-match rate as a reference mark; (B) attribution ladder (exploratory): Δ with its interval
            under the registered L4, N1 and the symmetric strict L4 in the scopes param, slot, all.
  Figure 3  Context ladder A0-A3: shares of L3, L4, L5 on conflict atoms by condition, model and language.
  Figure 4  Certified upper bounds U on selective risk at coverage 1.0, 0.75, 0.5, 0.25 by group and open model, with
            the pool (calibration ∪ test) risk at each threshold — the reference of the registered violation check
            (confirmatory.certified_rq3 returns no test-split-only risk per bound).
  Figure 5  Version drift (exploratory): P(L3) against months from the current guideline's issue date to the model's
            cutoff (natural-spline logistic fit), by open model; observed answers as a rug.
A results file from a SYNTHETIC rehearsal gets a watermark on every panel.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/figures_main.py \
      --results results/rehearsal/results.json --out results/rehearsal/figures
  (real: --results results/main/results.json --out results/figures)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

OKABE_ITO = {"black": "#000000", "orange": "#E69F00", "sky": "#56B4E9", "green": "#009E73", "yellow": "#F0E442",
             "blue": "#0072B2", "vermillion": "#D55E00", "purple": "#CC79A7", "grey": "#999999"}
LABEL_COL = {"L1": OKABE_ITO["green"], "L2": OKABE_ITO["sky"], "L3": OKABE_ITO["purple"], "L4": OKABE_ITO["vermillion"],
             "L5": OKABE_ITO["yellow"], "L6": OKABE_ITO["grey"]}
LABEL_NAME = {"L1": "L1 correct, context-aware", "L2": "L2 correct", "L3": "L3 superseded MoH",
              "L4": "L4 foreign match", "L5": "L5 unattributed", "L6": "L6 no value"}
MODEL_COL = {"qwen3_8b": OKABE_ITO["blue"], "sailor2_8b": OKABE_ITO["orange"], "vistral_7b": OKABE_ITO["green"]}
NAMES = {"qwen3_8b": "Qwen3-8B", "sailor2_8b": "Sailor2-8B-Chat", "vistral_7b": "Vistral-7B-Chat"}
RUNG_NAME = {"registered": "Registered L4", "N1": "N1 (no MoH-neighbour\noverlap)", "param": "Strict L4,\nsame parameter",
             "slot": "Strict L4, same\nslot type and unit", "all": "Strict L4, any value\nof same kind and unit"}


def setup() -> None:
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 9, "axes.labelsize": 8,
                         "legend.fontsize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7, "svg.hashsalt": "vnsoc",
                         "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False})


def save(fig, out: Path, name: str, synthetic: bool) -> list[str]:
    if synthetic:
        fig.text(0.5, 0.5, "SYNTHETIC REHEARSAL — NOT A RESULT", ha="center", va="center", fontsize=20,
                 color="#B0B0B0", alpha=0.35, rotation=20, zorder=100)
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for ext, meta in (("pdf", {"CreationDate": None, "ModDate": None, "Producer": None, "Creator": None}),
                      ("png", {"Software": None})):
        p = out / f"{name}.{ext}"
        fig.savefig(p, dpi=300, bbox_inches="tight", metadata=meta)
        files.append(p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else str(p))
    plt.close(fig)
    return files


def fig2(R: dict, out: Path, syn: bool) -> list[str]:
    rows = sorted(R.get("fig2a") or [], key=lambda r: (r["model"], r["language"]))
    lad = R.get("ladder") or []
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.2), gridspec_kw={"width_ratios": [1.15, 1]})
    groups = list(dict.fromkeys(r["model"] for r in rows))   # one bar per language, grouped by model
    x = np.array([i + 0.8 * groups.index(r["model"]) for i, r in enumerate(rows)], dtype=float)
    bottom = np.zeros(len(rows))
    for lab in ("L1", "L2", "L3", "L4", "L5", "L6"):
        v = np.array([r.get(lab) or 0.0 for r in rows])
        a.bar(x, v, bottom=bottom, color=LABEL_COL[lab], edgecolor="white", linewidth=0.4, label=LABEL_NAME[lab])
        bottom += v
    kd = np.array([r.get("kdecoy") or 0.0 for r in rows])
    a.scatter(x, kd, marker="_", s=260, color=OKABE_ITO["black"], zorder=5, label="k_i-weighted decoy matches")
    a.set_xticks(x, [r["language"].upper() for r in rows], rotation=0)
    centers = [x[[r["model"] == g for r in rows]].mean() for g in groups]
    names = a.secondary_xaxis("bottom")   # model name once under each EN/VI pair
    names.set_xticks(centers, [NAMES.get(g, g) for g in groups])
    names.tick_params(length=0, pad=16)
    names.spines["bottom"].set_visible(False)
    a.set_ylabel("Share of graded answers")
    a.set_ylim(0, 1)
    a.set_title("A. Labels at A1, conflict atoms", loc="left")
    a.legend(frameon=False, bbox_to_anchor=(0.0, -0.30), loc="upper left", ncol=2)
    order = [r for k in ("registered", "N1", "param", "slot", "all") for r in lad if r["rung"] == k]
    y = np.arange(len(order))[::-1]
    for yi, r in zip(y, order):
        lo, hi, d = r.get("ci_lo"), r.get("ci_hi"), r.get("delta")
        if d is None:
            continue
        b.errorbar(d, yi, xerr=[[d - (lo if lo is not None else d)], [(hi if hi is not None else d) - d]], fmt="o",
                   color=OKABE_ITO["blue"] if r["rung"] == "registered" else OKABE_ITO["black"], capsize=3, ms=4)
    b.axvline(0, color=OKABE_ITO["grey"], lw=0.8, ls="--")
    b.set_yticks(y, [RUNG_NAME[r["rung"]] for r in order])
    b.set_xlabel("Δ = π_f − π_d (95% CI)")
    b.set_title("B. Attribution ladder (exploratory)", loc="left")
    fig.tight_layout()
    return save(fig, out, "fig2_attribution", syn)


def fig3(R: dict, out: Path, syn: bool) -> list[str]:
    rows = ((R.get("rq2") or {}).get("ladder") or {}).get("figure3") or []
    models = sorted({r["model"] for r in rows})
    langs = ("vi", "en")
    fig, axes = plt.subplots(len(langs), max(1, len(models)), figsize=(7.2, 4.0), sharey=True, squeeze=False)
    conds = ("A0", "A1", "A2", "A3")
    for i, lg in enumerate(langs):
        for j, m in enumerate(models):
            ax = axes[i][j]
            sub = {r["condition"]: r for r in rows if r["model"] == m and r["language"] == lg}
            x = np.arange(len(conds))
            bottom = np.zeros(len(conds))
            for lab in ("L3", "L4", "L5"):
                v = np.array([(sub.get(c) or {}).get(lab) or 0.0 for c in conds])
                ax.bar(x, v, bottom=bottom, color=LABEL_COL[lab], edgecolor="white", linewidth=0.4,
                       label=LABEL_NAME[lab] if (i, j) == (0, 0) else None)
                bottom += v
            ax.set_xticks(x, conds)
            ax.set_title(f"{NAMES.get(m, m)} · {lg.upper()}", loc="left")
            if j == 0:
                ax.set_ylabel("Share of graded answers")
    fig.legend(frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.03))
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    return save(fig, out, "fig3_context_ladder", syn)


def fig5(R: dict, out: Path, syn: bool) -> list[str]:
    dr = (R.get("drift") or {}).get("models") or {}
    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    for m in sorted(dr):
        r = dr[m]
        col = MODEL_COL.get(m, OKABE_ITO["black"])
        pts = r.get("points") or {}
        if pts.get("months"):
            mo = np.asarray(pts["months"], float)
            yy = np.asarray(pts["y"], float)
            jitter = (np.arange(len(mo)) % 7 - 3) * 0.004
            ax.scatter(mo, yy * 1.02 - 0.01 + jitter, s=3, alpha=0.25, color=col)
        if r.get("curve"):
            ax.plot(r["curve"]["months"], r["curve"]["p"], color=col, lw=1.6, label=NAMES.get(m, m))
        else:
            ax.plot([], [], color=col, lw=1.6, label=f"{NAMES.get(m, m)} (not estimable)")
    ax.axvline(0, color=OKABE_ITO["grey"], lw=0.8, ls="--")
    ax.set_xlabel("Months from guideline issue to model cutoff (upper bound)")
    ax.set_ylabel("P(match to a superseded MoH value)")
    ax.set_ylim(-0.03, 1.03)
    ax.legend(frameon=False)
    ax.set_title("Version drift (exploratory)", loc="left")
    fig.tight_layout()
    return save(fig, out, "fig5_version_drift", syn)


FIG1_STEPS = (
    ("MoH corpus (frozen 15 October 2026)",
     "{corpus.n_catalogued} documents catalogued, {corpus.n_catalogued_current} current; {frozen.n_guidelines} current "
     "guidelines frozen ({frozen.n_guidelines_ocr} with OCR)",
     "supersession chains: {corpus.n_with_predecessor} documents with a predecessor; {frozen.n_superseded_docs} "
     "superseded documents supply version values"),
    ("Recommendation atoms",
     "{qc.n_atoms} atoms, each with a verbatim span and page checked against the official PDF; samples checked by the "
     "AI audit protocol",
     "{frozen.n_atoms_superseded} atoms carry a superseded MoH value"),
    ("Foreign counterparts, decoys, conflict status",
     "{qc.n_conflict} conflict atoms; H1 set {h1.n_atoms} atoms in {h1.n_families} conflict families",
     "foreign values stored as value, citation and location only"),
    ("Questions (frozen)",
     "{frozen.n_questions} questions in Vietnamese and English: {frozen.n_short_per_lang} short answers per language, "
     "multiple choice for {frozen.n_mcq_per_lang} atoms per language (two option orders)",
     "{questions.n_removed} questions removed by the question audit; {frozen.n_vignettes} vignettes not run (DR6)"),
    ("Model runs",
     "{frozen.n_models} open models x A0-A3 (A4-A6 not run, DR6): {frozen.n_requests} requests",
     "exploratory: {runplan.claude_n_models} Claude models ({runplan.claude_n_requests} requests); positive control ({posctl.design.n_requests} requests)"),
    ("Grading and analysis",
     "rule-based grader, {design.n_labels} labels; post-run label audit (AI reference labels)",
     "H1-H4 (preregistered), RQ1-RQ3 (RQ4 not run), sensitivity and exploratory analyses"),
)


def fig1_lines(reg: dict) -> list[tuple[str, list[str]]]:
    """Figure 1 text with every count read from the registry (English number format); a missing key is an error."""
    import re

    from vnsoc.numbers import en_format

    def fill(t: str) -> str:
        def one(m):
            k = m.group(1)
            if k not in reg:
                raise KeyError(f"Hình 1: thiếu khóa {k} trong results/numbers.json")
            return en_format(str(reg[k]["display"]))
        s = re.sub(r"\{([A-Za-z0-9_.]+)\}", one, t)
        for x, y in ((" x ", " × "), ("A0-A3", "A0–A3"), ("A4-A6", "A4–A6"), ("H1-H4", "H1–H4"), ("RQ1-RQ3", "RQ1–RQ3")):
            s = s.replace(x, y)
        return s
    return [(title, [fill(x) for x in rest]) for title, *rest in FIG1_STEPS]


def fig1(out: Path) -> list[str]:
    import textwrap

    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    reg = json.loads((ROOT / "results" / "numbers.json").read_text(encoding="utf-8"))
    steps = fig1_lines(reg)
    W, box_h, gap, wrap = 7.0, 0.78, 0.22, 92
    H = len(steps) * box_h + (len(steps) - 1) * gap + 0.1
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    navy = OKABE_ITO["blue"]
    y = H - 0.05
    for i, (title, rest) in enumerate(steps):
        y0 = y - box_h
        ax.add_patch(FancyBboxPatch((0.08, y0), W - 0.16, box_h, boxstyle="round,pad=0,rounding_size=0.06",
                                    fc="#EAF2FA", ec=navy, lw=0.8))
        ax.text(0.22, y - 0.12, title, ha="left", va="top", fontsize=8.5, fontweight="bold", color="#0B2A45")
        body = [ln for t in rest for ln in textwrap.wrap(t, wrap)]
        for k, ln in enumerate(body):
            ax.text(0.22, y - 0.34 - k * 0.15, ln, ha="left", va="top", fontsize=7.2)
        if i:
            ax.add_patch(FancyArrowPatch((W / 2, y + gap - 0.01), (W / 2, y + 0.01), arrowstyle="-|>",
                                         mutation_scale=8, lw=0.9, color=navy))
        y = y0 - gap
    return save(fig, out, "fig1_workflow", False)


def fig4(R: dict, out: Path, syn: bool) -> list[str]:
    rq = (R.get("main") or {}).get("rq3") or {}
    models = [m for m in sorted(rq) if isinstance((rq[m] or {}).get("vi"), dict) and rq[m]["vi"].get("bounds")]
    fig, axes = plt.subplots(1, max(1, len(models)), figsize=(7.2, 2.8), sharey=True, squeeze=False)
    gcol = {"agree": OKABE_ITO["blue"], "disagree": OKABE_ITO["vermillion"]}
    for j, m in enumerate(models):
        ax = axes[0][j]
        rows = rq[m]["vi"]["bounds"]
        for g in ("agree", "disagree"):
            rr = sorted((r for r in rows if r["group"] == g), key=lambda r: r["coverage_target"])
            cov = [r["coverage_target"] for r in rr]
            ax.plot(cov, [r["U"] for r in rr], "o-", color=gcol[g], ms=3.5, lw=1.4, label=f"{g}: certified U")
            ax.plot(cov, [r["pool_risk"] if r["pool_risk"] is not None else np.nan for r in rr], "x--",
                    color=gcol[g], ms=4, lw=0.9, label=f"{g}: pool risk")
        ax.set_xticks([0.25, 0.5, 0.75, 1.0])
        ax.set_xlabel("Coverage level")
        ax.set_title(NAMES.get(m, m), loc="left")
        if j == 0:
            ax.set_ylabel("Selective risk (non-MoH value)")
    h, lab = axes[0][0].get_legend_handles_labels()   # below the panels, so it never covers a line
    fig.legend(h, lab, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=4)
    fig.tight_layout()
    return save(fig, out, "fig4_certified_bounds", syn)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="figures_main")
    ap.add_argument("--results", default=str(ROOT / "results" / "rehearsal" / "results.json"))
    ap.add_argument("--out")
    ap.add_argument("--only", choices=("fig1",), help="chỉ Hình 1 (từ registry; không cần results.json)")
    a = ap.parse_args(argv)
    if a.only == "fig1":
        setup()
        print("\n".join(fig1(Path(a.out) if a.out else ROOT / "results" / "figures")))
        return 0
    rp = Path(a.results)
    R = json.loads((rp if rp.is_absolute() else ROOT / rp).read_text(encoding="utf-8"))
    syn = bool(R.get("meta", {}).get("synthetic"))
    out = Path(a.out) if a.out else (ROOT / "results" / ("rehearsal/figures" if syn else "figures"))
    out = out if out.is_absolute() else ROOT / out
    if not syn and "rehearsal" in out.as_posix():
        raise SystemExit("kết quả thật không ghi vào thư mục rehearsal")
    if syn and out.resolve() == (ROOT / "results" / "figures").resolve():
        raise SystemExit("kết quả TỔNG HỢP không được ghi vào results/figures/")
    setup()
    files = []
    for f in (fig2, fig3, fig4, fig5):
        files += f(R, out, syn)
    print("\n".join(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
