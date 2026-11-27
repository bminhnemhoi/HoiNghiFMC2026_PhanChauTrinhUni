"""Registry keys of the registered matching sensitivity (prereg §3.3 'Matching quality', §5 item 7 'Data quality').

Input: review/matching/pilot_sensitivity.json, written by `$PY -m vnsoc.match.sensitivity` (pilot atoms' recorded
foreign values re-found through the main pipeline; data before the freeze, no model output). Two item sets, as
registered: every pilot atom with recorded foreign values ('pilot') and the pilot atoms built from a row of the seed table
(`seed_row` in data/interim/pilot_atoms.jsonl; 'seed'). Two stages: candidates (code) and attached (after AI review and
code checks). Recall over all items and over reachable items, each with an exact Clopper–Pearson 95% interval (items;
the registration asks for Clopper–Pearson and names no cluster adjustment).

  $PY scripts/analysis/matching_sensitivity_keys.py        # writes matchsens.* keys
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402

SRC = ROOT / "review" / "matching" / "pilot_sensitivity.json"
PILOT = ROOT / "data" / "interim" / "pilot_atoms.jsonl"


def cp(k: int, n: int, level: float = 0.95) -> tuple[float, float]:
    from scipy import stats

    a = (1 - level) / 2
    lo = 0.0 if k == 0 else float(stats.beta.ppf(a, k, n - k + 1))
    hi = 1.0 if k == n else float(stats.beta.ppf(1 - a, k + 1, n - k))
    return lo, hi


def summarise(rows: list[dict], keep=None) -> dict:
    rs = [r for r in rows if keep is None or r["pilot"] in keep]
    n = sum(int(r["items"]) for r in rs)
    k = sum(int(r["recovered"]) for r in rs)
    reach = sum(int(r.get("reachable", 0)) for r in rs)          # other_kind rows: nothing reachable
    if k > reach:
        raise ValueError("số tìm lại vượt số với tới được")
    return {"atoms": len({r["pilot"] for r in rs}), "items": n, "recovered": k, "reachable": reach,
            "recall": k / n if n else float("nan"), "recall_ci": cp(k, n) if n else (float("nan"),) * 2,
            "recall_reachable": k / reach if reach else float("nan"),
            "recall_reachable_ci": cp(k, reach) if reach else (float("nan"),) * 2}


def pct(x: float) -> str:
    return f"{100 * x:.1f}".replace(".", ",") + "%"


def main() -> int:
    d = json.loads(SRC.read_text(encoding="utf-8"))
    seed = {a["atom_id"] for a in (json.loads(x) for x in PILOT.read_text(encoding="utf-8").splitlines() if x.strip())
            if a.get("seed_row")}
    note = "prereg §3.3 Matching quality; review/matching/pilot_sensitivity.json (vnsoc.match.sensitivity, trước đóng băng)"
    for stage in ("candidates", "attached"):
        rows = d[stage]["rows"]
        tot = summarise(rows)
        if tot["recovered"] != d[stage]["items_recovered"] or tot["items"] != d[stage]["items"]:
            raise SystemExit(f"{stage}: tổng theo hàng khác tổng của tệp")
        for scope, keep in (("pilot", None), ("seed", seed)):
            s = summarise(rows, keep)
            p = f"matchsens.{stage}.{scope}"
            sub = f"{note}; {stage}; {'mọi mẩu thí điểm có giá trị nước ngoài ghi' if keep is None else 'mẩu thí điểm từ bảng hạt giống (seed_row)'}"
            numbers.put(f"{p}.atoms", s["atoms"], str(s["atoms"]), sub)
            numbers.put(f"{p}.items", s["items"], str(s["items"]), sub)
            numbers.put(f"{p}.recovered", s["recovered"], str(s["recovered"]), sub)
            numbers.put(f"{p}.reachable", s["reachable"], str(s["reachable"]), sub)
            numbers.put(f"{p}.recall", round(s["recall"], 4), pct(s["recall"]), sub + "; Clopper–Pearson theo giá trị")
            lo, hi = s["recall_ci"]
            numbers.put(f"{p}.recall_ci", [round(lo, 4), round(hi, 4)], f"{pct(lo)}–{pct(hi)}", sub)
            numbers.put(f"{p}.recall_reachable", round(s["recall_reachable"], 4), pct(s["recall_reachable"]), sub)
            lo, hi = s["recall_reachable_ci"]
            numbers.put(f"{p}.recall_reachable_ci", [round(lo, 4), round(hi, 4)], f"{pct(lo)}–{pct(hi)}", sub)
            print(p, {k: v for k, v in s.items()})
    # denominators and coverage (prereg §3.3: items split into reachable, store gaps and another value kind)
    import yaml

    att = d["attached"]
    numbers.put("matchsens.items_other_kind", att["items_other_kind"], str(att["items_other_kind"]),
                note + "; giá trị mà mẩu chính có kiểu giá trị khác (không thể ghép)")
    numbers.put("matchsens.items_store_gap", att["items_store_gap"], str(att["items_store_gap"]),
                note + "; giá trị không có trong kho nước ngoài hoặc không qua bộ lọc cứng")
    pil = {a["atom_id"]: a for a in (json.loads(x) for x in PILOT.read_text(encoding="utf-8").splitlines() if x.strip())}
    in_rows = {r["pilot"] for r in att["rows"]}
    lost = [a for a, x in pil.items() if x.get("foreign") and a not in in_rows]
    lost_items = sum(1 for a in lost for f in pil[a]["foreign"] for it in f["values"] if not it.get("derived"))
    numbers.put("matchsens.not_refound_atoms", len(lost), str(len(lost)),
                note + "; mẩu thí điểm có giá trị nước ngoài nhưng không tìm lại được trong trích xuất chính (ngoài mẫu số)")
    numbers.put("matchsens.not_refound_items", lost_items, str(lost_items), note + "; giá trị nước ngoài của các mẩu đó")
    seed_rows = {pil[a]["seed_row"] for a in in_rows if pil[a].get("seed_row")}
    table = yaml.safe_load((ROOT / "data" / "seed" / "seed_conflicts.yaml").read_text(encoding="utf-8"))
    n_table = len(table["rows"]) if isinstance(table, dict) and "rows" in table else len(table)
    numbers.put("matchsens.seed_rows_used", len(seed_rows), str(len(seed_rows)),
                note + "; dòng bảng hạt giống có mẩu thí điểm trong phép đo")
    numbers.put("matchsens.seed_rows_total", n_table, str(n_table), note + "; số dòng bảng hạt giống (data/seed/seed_conflicts.yaml)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
