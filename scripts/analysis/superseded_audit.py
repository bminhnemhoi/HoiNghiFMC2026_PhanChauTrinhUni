"""Effect of the audit of superseded MoH values (review/superseded_audit_2026-12-16.jsonl, D102) on the graded answers.

Frozen atoms are not edited. The script counts the audit verdicts, the answers that carry the label "superseded" (L3) on
atoms whose superseded value was not confirmed, and the version-drift description without those atoms. A superseded value
also enters the tolerance and the conflict status of its atom (registration §6.2), so both are recomputed without the
unconfirmed values: atoms that would have been conflict atoms, and H4 with the answers of the H4 atoms regraded.
Descriptive, computed after the results were known; the registered results are not changed.

  $PY scripts/analysis/superseded_audit.py [--put]     -> results/main_dr9/superseded_audit.json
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
from vnsoc import grade_dr9  # noqa: E402
from vnsoc.analysis import build_frame as bf  # noqa: E402
from vnsoc.analysis import confirmatory as cf  # noqa: E402
from vnsoc.grade import compute_tolerance, conflict_status  # noqa: E402

FRAME = ROOT / "data/processed/analysis_main_dr9/frame.parquet"
AUDIT = ROOT / "review/superseded_audit_2026-12-16.jsonl"
MAIN = ROOT / "results/main_dr9/results.json"
NOTE = "kiểm 66 giá trị bản BYT cũ bằng AI sau khi có kết quả (D102); mô tả"


def summarize(short: pd.DataFrame, verdict: dict[str, str]) -> dict:
    """`short`: short-answer greedy rows; `verdict`: audit verdict per atom."""
    bad = {a for a, v in verdict.items() if v != "ok"}
    asked = short[short["atom_id"].isin(verdict)]
    conf = bf.confirmatory_frame(short)
    cb = conf[conf["conflict_status"].eq("conflict") & conf["atom_id"].isin(bad)]
    dr = conf[conf["condition"].eq("A1") & conf["runset_group"].eq("drift") & conf["label"].notna()]
    keep = dr[~dr["atom_id"].isin(bad)]
    return {"n": len(verdict), "n_ok": len(verdict) - len(bad), "n_not_ok": len(bad),
            "n_misread": sum(v == "misread" for v in verdict.values()),
            "n_population": sum(v == "population_differs" for v in verdict.values()),
            "n_same": sum(v == "same_as_current" for v in verdict.values()),
            "n_unclear": sum(v == "cannot_confirm" for v in verdict.values()),
            "n_asked": int(asked["atom_id"].nunique()), "n_asked_not_ok": len(bad & set(asked["atom_id"])),
            "n_conflict_not_ok": int(cb["atom_id"].nunique()), "n_l3_conflict_not_ok": int(cb["label"].eq(3).sum()),
            "drift_all": float(dr["label"].eq(3).mean()), "drift_n_ok": int(keep["atom_id"].nunique()),
            "drift_ok": float(keep["label"].eq(3).mean())}


def without_superseded(atom: dict) -> dict:
    """Copy of a frozen atom as it would have been built without its superseded value."""
    a = {**atom, "superseded": []}
    a["tolerance"] = compute_tolerance(a)
    return a


def design_effect(atoms: dict, bad: set[str], asked: set[str]) -> dict:
    """Atoms that change to 'conflict' when the unconfirmed superseded value is left out."""
    for a in bad:
        if conflict_status(atoms[a]) != atoms[a]["conflict_status"]:
            raise SystemExit(f"{a}: trạng thái tính lại khác bản đóng băng")
    flip = {a for a in bad if atoms[a]["conflict_status"] != "conflict"
            and conflict_status(without_superseded(atoms[a])) == "conflict"}
    out = flip - asked
    return {"n_flip": len(flip), "n_flip_not_asked": len(out),
            "n_flip_not_asked_decoy": sum(bool(atoms[a].get("decoy")) for a in out)}


def h4_effect(conf: pd.DataFrame, fz, bad: set[str], n_boot: int) -> dict:
    """H4 after regrading the answers of the affected H4 atoms with the tolerance that leaves the value out."""
    kw = {"models": bf.MAIN_MODELS, "n_boot": n_boot, "seed": cf.BOOT_SEED}
    d = conf.copy()
    hit = d["in_h4"].astype(bool) & d["atom_id"].isin(bad) & d["label"].notna()
    changed = []
    for i, r in d[hit].iterrows():
        atom = fz.atoms[r["atom_id"]]
        new = without_superseded(atom)
        if new["tolerance"] == float(atom.get("tolerance") or 0) and r["label"] != 3:
            continue
        if r["llm_extraction"] != "none":
            raise SystemExit(f"{r['run_id']}: câu tách bằng LLM, cần chuỗi tách để chấm lại")
        old, g = (grade_dr9.grade_short(r["raw_output"], x, r["language"], fz.synonyms, fz.combos,
                                        condition=r["condition"]) for x in (atom, new))
        if old.label != r["label"]:
            raise SystemExit(f"{r['run_id']}: chấm lại không ra nhãn đã ghi")
        if g.label != old.label and r["condition"] == "A2" and r["model"] in bf.MAIN_MODELS:
            changed.append(i)
            d.loc[i, "label"] = g.label
    a, b = cf.h4_risk_ratio(conf, **kw), cf.h4_risk_ratio(d, **kw)
    return {"h4_n_changed": len(changed), "before": a, "after": b}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--put", action="store_true")
    ap.add_argument("--n-boot", type=int, default=cf.N_BOOT)
    a = ap.parse_args(argv)
    verdict = {r["atom_id"]: r["verdict"] for r in map(json.loads, AUDIT.read_text(encoding="utf-8").splitlines())}
    f = pd.read_parquet(FRAME)
    short = f[f["format"].eq("short") & f["temperature"].fillna(0).eq(0)]
    out = summarize(short, verdict)
    fz, bad = bf.load_frozen(), {a for a, v in verdict.items() if v != "ok"}
    out |= design_effect(fz.atoms, bad, set(short["atom_id"]))
    h4 = h4_effect(bf.confirmatory_frame(short), fz, bad, a.n_boot)
    print(json.dumps(h4, default=str)[:900])
    main_h4 = json.loads(MAIN.read_text(encoding="utf-8"))["main"]["h4"]
    if abs(main_h4["rr"] - h4["before"]["rr"]) > 1e-9:
        raise SystemExit("RR của H4 tính lại khác bản ghi")
    out |= {"h4_n_changed": h4["h4_n_changed"], "h4_rr": h4["after"]["rr"],
            "h4_rr_ci": [h4["after"]["ci_lo"], h4["after"]["ci_hi"]]}
    rec = json.loads(MAIN.read_text(encoding="utf-8"))["drift"]["l3_a1"]
    if abs(rec - out["drift_all"]) > 1e-12:
        raise SystemExit(f"tỉ lệ drift tính lại {out['drift_all']} khác bản ghi {rec}")
    print(json.dumps(out, indent=1))
    (ROOT / "results/main_dr9/superseded_audit.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8",
                                                                 newline="\n")
    if a.put:
        for k, v in out.items():
            if k == "drift_all":
                continue
            if k == "h4_rr":
                disp = f"{v:.2f}".replace(".", ",")
            elif k == "h4_rr_ci":
                disp = "–".join(f"{x:.2f}" for x in v).replace(".", ",")
            else:
                disp = str(v) if isinstance(v, int) else f"{100 * v:.1f}%".replace(".", ",")
            numbers.put(f"supaudit.{k}", v, disp, NOTE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
