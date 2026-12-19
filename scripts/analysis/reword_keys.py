"""Rewrite the wording and number format of registry keys from the saved results, without grading again (D105).

results_main.py computes the results and then turns them into registry keys (vnsoc.analysis.results_main.build_keys).
When only that second step changes (a sentence, the number of decimals shown), this script repeats it on the saved
results.json of both graders. It refuses to write if a stored value differs from the saved one, or if the set of numbers
in a sentence differs: such a change needs results_main.py itself. A changed number of decimals in the display of a
numeric value is listed for reading, not checked.

  $PY scripts/analysis/reword_keys.py           # list the keys whose text would change
  $PY scripts/analysis/reword_keys.py --put     # write them (registry, results.json and keys.json of each grader)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc.analysis import results_main as res  # noqa: E402

REGISTRY = ROOT / "results/numbers.json"
RUNS = {"": ROOT / "results/main_dr9", "g135.": ROOT / "results/main"}      # key prefix -> saved results (D91)


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def refresh_texts(R: dict) -> dict:
    """Rebuild the sentences that results.json stores; every number in R stays as computed."""
    R["rule_h1"] = res.reporting_rule_h1(R["main"]["h1"], {
        "b10": R["main"].get("h1_guideline_clusters"), "strict_sym": (R.get("strict") or {}).get("strict_symmetric"),
        "errata": (R.get("errata_corrected") or {}).get("h1"), "k1": (R["main"].get("h1_k1") or {}).get("h1")})
    new = res.rq3_summary(R["main"].get("rq3") or {})
    R["rq3_summary"].update({k: new[k] for k in ("dr4_text", "dr5_text", "regime_b_text")})
    if R.get("drift"):
        R["drift"]["model_text"] = res.drift_model_text(R["drift"]["models"])
    return R


def numbers(text: str) -> set[str]:
    return set(re.findall(r"\d+(?:[.,]\d+)*", text))


def changes(old: dict, new: dict) -> tuple[list[str], list[str]]:
    """(keys whose display changed, keys whose value, or the numbers in a text, changed). old and new:
    {key: {"value", "display", "note"}}."""
    text, bad = [], []
    for k, n in new.items():
        o = old[k]
        is_text = isinstance(o["value"], str) and o["value"] == o["display"]
        if (numbers(o["value"]) != numbers(n["value"])) if is_text else (o["value"] != n["value"]):
            bad.append(k)
        elif o["display"] != n["display"]:
            text.append(k)
    return text, bad


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--put", action="store_true")
    a = ap.parse_args(argv)
    reg = load(REGISTRY)
    reg = reg.get("numbers", reg)
    plan = []
    for pre, d in RUNS.items():
        R, saved = refresh_texts(load(d / "results.json")), load(d / "keys.json")
        rows = json.loads(json.dumps({k: {"value": v, "display": s, "note": n}
                                      for k, (v, s, n) in res.build_keys(R).rows.items()}, default=str))
        if set(rows) != set(saved):
            raise SystemExit(f"{d.name}: not the saved keys: {sorted(set(rows) ^ set(saved))}")
        text, bad = changes(saved, rows)
        if bad:
            raise SystemExit(f"{d.name}: values differ, run results_main.py instead: {bad}")
        stale = [k for k in text if reg[pre + k]["display"] not in (saved[k]["display"], rows[k]["display"])]
        if stale:
            raise SystemExit(f"registry changed after results_main.py: {stale}")
        plan.append((pre, d, R, rows, text))
        for k in text:
            print(f"{pre}{k}\n  - {saved[k]['display']}\n  + {rows[k]['display']}")
    if a.put:
        from vnsoc.numbers import put

        for pre, d, R, rows, text in plan:
            for k in text:
                put(pre + k, rows[k]["value"], rows[k]["display"], rows[k]["note"])
            (d / "results.json").write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding="utf-8")
            (d / "keys.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print("written:", sum(len(t) for *_, t in plan), "keys")
    return 0


if __name__ == "__main__":
    sys.exit(main())
