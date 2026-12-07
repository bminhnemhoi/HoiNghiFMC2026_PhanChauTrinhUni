"""Registry keys for the illustrative example in the FMC poster talk script (manuscript/fmc/kich_ban_trinh_bay_poster.md).

The example is one pilot atom with a verbatim span and page: the BMI threshold for overweight in the indication for
diabetes screening in Decision 5481/QĐ-BYT (2020) versus the WHO global adult definition of overweight. The values are
read from data/interim/pilot_atoms.jsonl and checked against the verbatim span; nothing is typed by hand.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/fmc_talk_keys.py [--dry-run]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

ATOM = "P-controls-09"


def _fmt(x: float) -> str:
    return f"{x:g}".replace(".", ",")


def example_keys(atoms: dict[str, dict]) -> dict[str, tuple[float, str]]:
    a = atoms[ATOM]
    vn = a["vn"][0]
    who = next(f for f in a["foreign"] if f["system"] == "WHO_global")["values"][0]
    if not (vn["lo"] == vn["hi"] and who["lo"] == who["hi"]):
        raise SystemExit(f"{ATOM}: expected single values")
    if f"BMI ≥ {_fmt(vn['lo'])}" not in a["span"]:
        raise SystemExit(f"{ATOM}: VN value {vn['lo']} not in the verbatim span")
    if a.get("conflict_status") != "conflict" or a["guideline"] != "5481/2020":
        raise SystemExit(f"{ATOM}: not the expected conflict atom of 5481/2020")
    return {"example.bmi_vn": (vn["lo"], _fmt(vn["lo"])), "example.bmi_who": (who["lo"], _fmt(who["lo"])),
            "example.bmi_page": (a["page"], str(a["page"]))}


def main(argv: list[str]) -> int:
    atoms = {json.loads(x)["atom_id"]: json.loads(x)
             for x in (ROOT / "data" / "interim" / "pilot_atoms.jsonl").read_text(encoding="utf-8").splitlines()
             if x.strip()}
    keys = example_keys(atoms)
    for k, (v, d) in keys.items():
        print(f"{k} = {d}")
    if "--dry-run" in argv:
        return 0
    from vnsoc.numbers import put

    note = f"pilot atom {ATOM} (Decision 5481/QĐ-BYT 2020; WHO fact sheet, obesity and overweight); FMC talk example"
    for k, (v, d) in keys.items():
        put(k, int(v) if float(v).is_integer() else v, d, note)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
