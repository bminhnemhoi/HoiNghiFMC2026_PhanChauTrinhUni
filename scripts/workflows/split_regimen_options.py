"""D43(3)/D45: re-encode foreign `drugs` items that list options INSIDE one regimen ("TDF + 3TC (hoặc FTC) + DTG",
"TDF/XTC + DTG", "labetalol TM hoặc nicardipine") as one item per concrete regimen with complete key_drugs. Nothing is
added from the sources: every new item spells out an option already written in the record's own text (XTC = 3TC or FTC,
the notation of the source). The grader joins every drug named in an item's text into ONE regimen (rule E4), so the old
encoding made, e.g., F-hiv_pmtct-001 differ from the identical MoH regimen (gap inf) — DECISIONS D43(3).

  $PY scripts/workflows/split_regimen_options.py --dry-run     # print the planned items
  $PY scripts/workflows/split_regimen_options.py               # write (only when no agent writes these stores)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

TDF, TAF, L, F, DTG = "tenofovir-disoproxil", "tenofovir-alafenamide", "lamivudine", "emtricitabine", "dolutegravir"
ABC, RAL, DRV, RTV = "abacavir", "raltegravir", "darunavir", "ritonavir"


def it(drugs: list[str], text: str) -> dict:
    return {"key_drugs": drugs, "text": text}


# (file stem, record_id, item index) -> replacement items (spelled-out options of that item's own text)
PLAN: dict[tuple[str, str, int], list[dict]] = {
    ("hiv_pmtct", "F-hiv_pmtct-001", 0): [it([TDF, L, DTG], "TDF + 3TC + DTG"), it([TDF, F, DTG], "TDF + FTC + DTG")],
    ("hiv_pmtct", "F-hiv_pmtct-001", 1): [it([TAF, L, DTG], "TAF + 3TC + DTG"), it([TAF, F, DTG], "TAF + FTC + DTG")],
    ("hiv_pmtct", "F-hiv_pmtct-002", 0): [it([TDF, L, DTG], "TDF + 3TC + DTG"), it([TDF, F, DTG], "TDF + FTC + DTG")],
    ("hiv_pmtct", "F-hiv_pmtct-003", 2): [it([TDF, L, DTG], "TDF + 3TC + DTG"), it([TDF, F, DTG], "TDF + FTC + DTG"),
                                         it([TAF, F, DTG], "TAF + FTC + DTG")],
    ("hiv_pmtct", "F-hiv_pmtct-003", 3): [it([TDF, L, RAL], "TDF + 3TC + RAL"), it([TDF, F, RAL], "TDF + FTC + RAL")],
    ("hiv_pmtct", "F-hiv_pmtct-003", 4): [it([L, DTG], "3TC + DTG (HBsAg âm, VL < 500 000)"),
                                         it([F, DTG], "FTC + DTG (HBsAg âm, VL < 500 000)")],
    ("hiv_pmtct", "F-hiv_pmtct-012", 0): [it([TDF, L, DRV, RTV], "TDF + 3TC + DRV/r"),
                                         it([TDF, F, DRV, RTV], "TDF + FTC + DRV/r")],
    ("hiv_pmtct", "F-hiv_pmtct-012", 1): [it([TAF, L, DRV, RTV], "TAF + 3TC + DRV/r"),
                                         it([TAF, F, DRV, RTV], "TAF + FTC + DRV/r")],
    ("hiv_pmtct", "F-hiv_pmtct-054", 0): [it(["nevirapine"], "NVP (ưu tiên)")],
    ("hiv_pmtct", "F-hiv_pmtct-089", 0): [it([TDF, L, DTG], "TDF + 3TC + DTG"), it([TDF, F, DTG], "TDF + FTC + DTG")],
    ("hiv_pmtct", "F-hiv_pmtct-091", 1): [it([DTG, TDF, F], "DTG + TDF + FTC"), it([DTG, TDF, L], "DTG + TDF + 3TC"),
                                         it([DTG, TAF, F], "DTG + TAF + FTC"), it([DTG, TAF, L], "DTG + TAF + 3TC")],
    ("hiv_pmtct", "F-hiv_pmtct-092", 0): [it([TDF, F, DTG], "TDF/FTC + DTG"), it([TAF, F, DTG], "TAF/FTC + DTG")],
    ("hiv_pmtct", "F-hiv_pmtct-300", 1): [it([ABC, F, DTG], "ABC + FTC + DTG")],
    ("hiv_pmtct", "F-hiv_pmtct-301", 1): [it([ABC, F, DTG], "ABC + FTC + DTG")],
    ("pilot__hiv_pmtct", "F-pilot-tbhiv-05-1", 0): [it([TDF, L, DTG], "TDF + 3TC + DTG (ưu tiên)"),
                                                   it([TDF, F, DTG], "TDF + FTC + DTG (ưu tiên)")],
    ("pilot__hiv_pmtct", "F-pilot-tbhiv-05-2", 1): [it([DTG, TDF, F], "DTG + TDF + FTC"), it([DTG, TDF, L], "DTG + TDF + 3TC")],
    ("pilot__hiv_pmtct", "F-pilot-tbhiv-05-2", 2): [it([DTG, TAF, F], "DTG + TAF + FTC"), it([DTG, TAF, L], "DTG + TAF + 3TC")],
    ("hypertension", "F-hypertension-122", 0): [it(["labetalol"], "labetalol TM"), it(["nicardipine"], "nicardipine")],
    ("dengue_hfmd", "F-dengue_hfmd-123", 0): [it(["midazolam"], "midazolam (an thần)"),
                                             it(["phenytoin"], "phenytoin (chống co giật)")],
}
NOTES = {   # what the removed wording said, kept in the record note (no value is lost)
    "F-hiv_pmtct-054": "phương án thay thế (nguồn): DTG hoặc 3TC",
    "F-hiv_pmtct-300": "nguồn ghi 'ABC (or TAF) + 3TC (or FTC)'",
    "F-hiv_pmtct-301": "nguồn ghi 'ABC (or TAF) + 3TC (or FTC)'",
    "F-hypertension-122": "kèm magnesium sulfate (nguồn)",
}


def apply(rec: dict, stem: str) -> bool:
    keys = sorted((k for k in PLAN if k[0] == stem and k[1] == rec["record_id"]), key=lambda k: -k[2])
    if not keys:
        return False
    vals = list(rec["values"])
    for _, _, i in keys:                                   # from the last index: earlier indices stay valid
        vals[i:i + 1] = PLAN[(stem, rec["record_id"], i)]
    seen, out = set(), []
    for v in vals:                                         # drop exact duplicates created by the split
        k = (tuple(sorted(v.get("key_drugs") or [])), v.get("text"))
        if k not in seen:
            seen.add(k)
            out.append(v)
    rec["values"] = out
    extra = NOTES.get(rec["record_id"])
    note = rec.get("note") or ""
    tag = "mỗi phác đồ một mục (D45)" + (f"; {extra}" if extra else "")
    if tag not in note and len(note) + len(tag) + 3 <= 200:   # store limit: free-text fields <= 200 characters
        rec["note"] = (note + " | " if note else "") + tag
    return True


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    parts = ROOT / "data" / "interim" / "foreign_parts"
    done = set()
    for stem in sorted({k[0] for k in PLAN}):
        f = parts / f"{stem}.jsonl"
        lines = [x for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
        out = []
        for x in lines:
            r = json.loads(x)
            if apply(r, stem):
                done.add(r["record_id"])
                print(r["record_id"], "->", [v.get("text") for v in r["values"]])
                out.append(json.dumps(r, ensure_ascii=False))
            else:
                out.append(x)
        if not a.dry_run:
            f.write_text("".join(y + "\n" for y in out), encoding="utf-8")
    missing = {k[1] for k in PLAN} - done
    if missing:
        print("KHÔNG TÌM THẤY:", sorted(missing))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
