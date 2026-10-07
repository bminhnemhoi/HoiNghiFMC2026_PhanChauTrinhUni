"""D45: MoH `drugs` items list the FULL regimen in key_drugs, like the foreign items after split_regimen_options.py.
Nine MoH items of 5968/2021 named 3TC/FTC only in their text (key_drugs held the other drugs), while other items of the
same guideline (p030-028, p030-194) key 3TC/FTC — and the conflict status compares key_drugs only, so the same regimen
looked different from the foreign records. Each item below is re-encoded from its own recorded text (the span is not
touched; atom_ids kept); "3TC (hoặc FTC)" becomes two items, as p030-028 already is.

  $PY scripts/workflows/complete_atom_regimens.py --dry-run
  $PY scripts/workflows/complete_atom_regimens.py && $PY -m vnsoc.extract.atoms_merge --only 5968_2021
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TDF, L, F, DTG, AZT, ABC, LPV, RTV, RAL = ("tenofovir-disoproxil", "lamivudine", "emtricitabine", "dolutegravir",
                                           "zidovudine", "abacavir", "lopinavir", "ritonavir", "raltegravir")


def it(d: list[str], t: str) -> dict:
    return {"key_drugs": d, "text": t}


# (atom_id, old text) -> new items; the old item is located by its text, so a re-run is a no-op
PLAN = {
    ("A-5968_2021-p001-175", "TDF + 3TC (hoặc FTC) + DTG"): [it([TDF, L, DTG], "TDF + 3TC + DTG"),
                                                          it([TDF, F, DTG], "TDF + FTC + DTG")],
    ("A-5968_2021-p001-176", "TDF + 3TC (hoặc FTC) + LPV/r"): [it([TDF, L, LPV, RTV], "TDF + 3TC + LPV/r"),
                                                            it([TDF, F, LPV, RTV], "TDF + FTC + LPV/r")],
    ("A-5968_2021-p001-176", "TDF + 3TC (hoặc FTC) + RAL"): [it([TDF, L, RAL], "TDF + 3TC + RAL"),
                                                          it([TDF, F, RAL], "TDF + FTC + RAL")],
    ("A-5968_2021-p001-177", "AZT + 3TC + DTG"): [it([AZT, L, DTG], "AZT + 3TC + DTG")],
    ("A-5968_2021-p001-177", "ABC + 3TC + DTG"): [it([ABC, L, DTG], "ABC + 3TC + DTG")],
    ("A-5968_2021-p001-177", "TDF + 3TC + DTG"): [it([TDF, L, DTG], "TDF + 3TC + DTG")],
    ("A-5968_2021-p001-178", "AZT + 3TC + LPV/r"): [it([AZT, L, LPV, RTV], "AZT + 3TC + LPV/r")],
    ("A-5968_2021-p001-178", "AZT + 3TC + RAL"): [it([AZT, L, RAL], "AZT + 3TC + RAL")],
    ("A-5968_2021-p117-128", "TLD liều cố định: TDF 300 mg, 3TC 300 mg và DTG 50 mg"):
        [it([TDF, L, DTG], "TLD liều cố định: TDF 300 mg, 3TC 300 mg và DTG 50 mg")],
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    done = set()
    for f in sorted((ROOT / "data" / "interim" / "atoms_parts").glob("5968_2021*.jsonl")):
        lines = [x for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
        out, changed = [], 0
        for x in lines:
            atom = json.loads(x)
            keys = [k for k in PLAN if k[0] == atom.get("atom_id")]
            if not keys:
                out.append(x)
                continue
            vn = []
            for item in atom["vn"]:
                k = (atom["atom_id"], item.get("text"))
                if k in PLAN:
                    vn += PLAN[k]
                    done.add(k)
                else:
                    vn.append(item)
            if vn != atom["vn"]:
                atom["vn"] = vn
                ex = atom.setdefault("extraction", {})
                notes = ex.get("notes") or ""
                tag = "D45: key_drugs ghi đủ phác đồ (3TC/FTC), tách '3TC (hoặc FTC)' thành hai mục"
                if tag not in notes:
                    ex["notes"] = (notes + " | " if notes else "") + tag
                changed += 1
                print(atom["atom_id"], "->", [v["text"] for v in vn])
            out.append(json.dumps(atom, ensure_ascii=False))
        if changed and not a.dry_run:
            f.write_text("".join(y + "\n" for y in out), encoding="utf-8")
    already = {k for k in PLAN if k not in done}
    if already:
        print("không còn văn bản cũ (đã sửa hoặc không có):", sorted(already))
    return 0


if __name__ == "__main__":
    sys.exit(main())
