"""Figure 1B: anatomy of one conflict atom (frozen values only; no model output is read).

The atom is chosen by a rule fixed before the unlock event (docs/DECISIONS.md D76): among the H1-eligible atoms of
data/frozen/atoms_v1.jsonl (confirmatory_eligible, conflict_status 'conflict', a frozen decoy), keep numeric atoms with
a single MoH value that also carry a US value, a WHO value (global or WPRO) and a superseded MoH value; take the
smallest atom_id. Foreign guidelines appear only as value + citation + location, as everywhere in the project.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/figure_atom_anatomy.py
      -> results/figures/fig1b_atom_anatomy.{pdf,png}
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

WHO = {"WHO_global", "WHO_WPRO"}
SYSTEM_NAME = {"US": "US", "WHO_global": "WHO", "WHO_WPRO": "WHO Western Pacific", "EU_UK": "Europe/UK"}
CMP = {">=": "≥ ", "<=": "≤ ", ">": "> ", "<": "< ", None: "", "=": ""}


def eligible(a: dict) -> bool:
    if not (a.get("confirmatory_eligible") and a.get("conflict_status") == "conflict" and a.get("decoy")):
        return False
    vn = a.get("vn") or []
    if a.get("value_kind") != "num" or len(vn) != 1 or vn[0]["lo"] != vn[0]["hi"]:
        return False
    systems = {f["system"] for f in a.get("foreign") or []}
    return "US" in systems and bool(systems & WHO) and bool(a.get("superseded"))


def select_atom(atoms: list[dict]) -> dict:
    cand = sorted((a for a in atoms if eligible(a)), key=lambda a: a["atom_id"])
    if not cand:
        raise SystemExit("no atom satisfies the Figure 1B rule")
    return cand[0]


def _num(v: float) -> str:
    return f"{v:g}"


def rows(a: dict) -> list[dict]:
    """One row per comparator: label, value, text, role (moh, superseded, foreign_same, foreign_conflict, decoy)."""
    vn = a["vn"][0]
    out = [{"label": f"MoH, Decision {a['guideline'].split('/')[0]}/{a['guideline'].split('/')[1]} (current)",
            "value": vn["lo"], "text": CMP.get(vn.get("cmp"), "") + _num(vn["lo"]), "role": "moh"}]
    for s in a.get("superseded") or []:
        for v in s["values"]:
            out.append({"label": f"MoH, Decision {s['guideline']} (superseded)", "value": v["lo"],
                        "text": CMP.get(v.get("cmp"), "") + _num(v["lo"]), "role": "superseded"})
    tol = float(a.get("tolerance") or 0)
    for f in sorted(a.get("foreign") or [], key=lambda f: (f["system"], f["version_date"])):
        for v in f["values"]:
            same = abs(v["lo"] - vn["lo"]) <= tol
            out.append({"label": f"{SYSTEM_NAME.get(f['system'], f['system'])}, {f['version_date'][:4]}",
                        "value": v["lo"], "text": CMP.get(v.get("cmp"), "") + _num(v["lo"]),
                        "role": "foreign_same" if same else "foreign_conflict", "source": f["source"],
                        "locator": f.get("locator", "")})
    for v in a["decoy"]:
        out.append({"label": "Decoy (fixed before the runs)", "value": v["lo"], "text": _num(v["lo"]), "role": "decoy"})
    return out


def draw(a: dict, out_dir: Path) -> list[str]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    import importlib.util

    spec = importlib.util.spec_from_file_location("figures_main", ROOT / "scripts" / "analysis" / "figures_main.py")
    fm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fm)
    fm.setup()
    col = {"moh": fm.LABEL_COL["L2"], "superseded": fm.LABEL_COL["L3"], "foreign_conflict": fm.LABEL_COL["L4"],
           "foreign_same": fm.OKABE_ITO["grey"], "decoy": fm.OKABE_ITO["black"]}
    grade = {"moh": "→ L2 (MoH value)", "superseded": "→ L3 (superseded MoH)",
             "foreign_conflict": "→ L4 (foreign match)", "foreign_same": "same as MoH: not a conflict",
             "decoy": "→ decoy match (chance comparator)"}
    R = [r for r in rows(a) if r["role"] != "superseded"]        # recorded superseded value misread (D102)
    vn = a["vn"][0]["lo"]
    tol = float(a.get("tolerance") or 0)
    xs = [r["value"] for r in R]
    lo, hi = min(xs + [vn - tol]) - 1, max(xs + [vn + tol]) + 1
    fig, ax = plt.subplots(figsize=(6.6, 0.42 * len(R) + 0.9))
    ax.axvspan(vn - tol, vn + tol, color=col["moh"], alpha=0.15, lw=0, label=f"MoH value ± tolerance ({_num(tol)})")
    for i, r in enumerate(R):
        y = len(R) - 1 - i
        ax.plot([lo, hi], [y, y], color="#E6E6E6", lw=0.6, zorder=1)
        ax.scatter([r["value"]], [y], s=42, color=col[r["role"]], zorder=3,
                   marker="D" if r["role"] == "decoy" else "o", edgecolor="white", linewidth=0.5)
        ax.text(r["value"] + 0.25, y + 0.18, f"{r['text']}   {grade[r['role']]}", fontsize=6.8, va="bottom",
                color="#333333")
    ax.set_yticks(range(len(R)))
    ax.set_yticklabels([r["label"] for r in reversed(R)])
    ax.set_xlim(lo, hi + 4)
    ax.set_ylim(-0.6, len(R) - 0.2)
    unit = {"year": "years", "h": "hours", "day": "days"}.get(a.get("unit"), a.get("unit") or "")
    ax.set_xlabel(f"Recorded value ({unit})")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(loc="lower right", frameon=False)
    files = fm.save(fig, out_dir, "fig1b_atom_anatomy", synthetic=False)
    return files


def main(argv: list[str]) -> int:
    atoms = [json.loads(x) for x in (ROOT / "data" / "frozen" / "atoms_v1.jsonl").read_text(encoding="utf-8")
             .splitlines() if x.strip()]
    a = select_atom(atoms)
    R = rows(a)
    print(f"atom {a['atom_id']} ({a['guideline']}, p. {a['page']})")
    for r in R:
        print(f"  {r['label']}: {r['text']} [{r['role']}]" + (f" — {r['source']}; {r['locator']}" if "source" in r else ""))
    if "--dry-run" in argv:
        return 0
    for f in draw(a, ROOT / "results" / "figures"):
        print("->", f)
    if "--write" in argv:
        from vnsoc.numbers import put

        note = f"Figure 1B atom {a['atom_id']} (rule D76; frozen atoms_v1)"
        for k, v in anatomy_keys(a).items():
            put(k, v, _num(v), note)
        print(f"{len(anatomy_keys(a))} khóa anatomy.* đã ghi")
    return 0


def anatomy_keys(a: dict) -> dict[str, float]:
    """Registry values for the Figure 1B caption (numbers read from the frozen atom, nothing typed by hand)."""
    R = rows(a)
    by = {r["role"]: r["value"] for r in R}
    keys = {"anatomy.page": a["page"], "anatomy.vn": a["vn"][0]["lo"], "anatomy.tol": float(a.get("tolerance") or 0),
            "anatomy.superseded": by["superseded"], "anatomy.decoy": by["decoy"],
            "anatomy.foreign_conflict": by["foreign_conflict"]}
    return {k: int(v) if float(v).is_integer() else v for k, v in keys.items()}


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
