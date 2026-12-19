"""Erratum F5: publication dates of two WHO records against the frozen foreign store (registry keys errata.f5.*).

The WHO publication pages give other dates than the frozen records F-tb-179 and F-tb-083 (WHO operational handbook
on TB preventive treatment, first and second editions). The dates from the WHO pages were read by a person
(review/errata/who_publication_dates.csv). Frozen files are not changed. The analyses use these dates for the order of
editions (latest-version bias), against model data cut-off dates (knowable values) and against MoH issue dates (source
newer than the MoH document; vnsoc.match.atom_flags). The script refuses unless each shift keeps the year and the order
of the two editions and no cut-off date of configs/*.yaml and no MoH issue date of the manifest lies between the frozen
and the corrected date of a record, so that no analysis can change.

  $PY scripts/analysis/errata_who_dates.py          # print the keys
  $PY scripts/analysis/errata_who_dates.py --put    # write them to results/numbers.json
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

ATOMS = ROOT / "data/frozen/atoms_v1.jsonl"
DATES = ROOT / "review/errata/who_publication_dates.csv"
ATOM = "A-162_2024-p109-063"          # the atom of Figure 1B
ORDER = ["F-tb-179", "F-tb-083"]      # first and second edition


def us_date(iso: str) -> str:
    """'2020-03-22' -> 'March 22, 2020' (US style, as in the manuscript)."""
    d = dt.date.fromisoformat(iso)
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def store_dates(path: Path = ATOMS) -> dict[str, str]:
    """version_date of each record in ORDER, over all atoms; refuses if one record carries two dates."""
    seen: dict[str, set[str]] = {r: set() for r in ORDER}
    for line in path.open(encoding="utf-8"):
        if not any(r in line for r in ORDER):
            continue
        for f in json.loads(line).get("foreign", []):
            if f.get("record_id") in seen:
                seen[f["record_id"]].add(f["version_date"])
    out = {}
    for r, ds in seen.items():
        if len(ds) != 1:
            raise SystemExit(f"{r}: {len(ds)} version_date values in the frozen store: {sorted(ds)}")
        out[r] = ds.pop()
    return out


def boundaries() -> list[str]:
    """Dates the analyses compare foreign version dates with: every cutoff_used in configs/*.yaml and every MoH issue
    date in data/interim/manifest.jsonl (ISO strings; a month-only cut-off counts from its first day)."""
    import yaml

    out: list[str] = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "cutoff_used" and v:
                    s = str(v)
                    out.append(s if len(s) == 10 else (s + "-01-01")[:10] if len(s) == 4 else s + "-01")
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    for f in sorted((ROOT / "configs").glob("*.yaml")):
        walk(yaml.safe_load(f.read_text(encoding="utf-8")))
    for line in (ROOT / "data/interim/manifest.jsonl").open(encoding="utf-8"):
        iss = json.loads(line).get("issued")
        if iss:
            out.append(str(iss)[:10])
    return out


def check(store: dict[str, str], page: dict[str, str], bounds: list[str] = ()) -> None:
    """Each shift keeps the year, both sources give the same order of editions, and no boundary date lies between the
    frozen and the corrected date of a record (inclusive)."""
    for r in ORDER:
        if store[r][:4] != page[r][:4]:
            raise SystemExit(f"{r}: year changes ({store[r]} -> {page[r]}); the erratum is not date-only")
    if not (store[ORDER[0]] < store[ORDER[1]] and page[ORDER[0]] < page[ORDER[1]]):
        raise SystemExit("the order of the two editions differs")
    for r in ORDER:
        lo, hi = sorted((store[r], page[r]))
        hit = sorted({b for b in bounds if lo <= b <= hi})
        if hit:
            raise SystemExit(f"{r}: boundary dates between {lo} and {hi}: {hit}; an analysis may change")


def keys() -> dict[str, tuple[str, str]]:
    rows = {r["record_id"]: r for r in csv.DictReader(DATES.open(encoding="utf-8"))}
    page = {r: rows[r]["who_page_date"] for r in ORDER}
    store = store_dates()
    bounds = boundaries()
    check(store, page, bounds)
    atom = next(json.loads(ln) for ln in ATOMS.open(encoding="utf-8") if f'"{ATOM}"' in ln)
    tol = atom["tolerance"]
    checked = {rows[r]["checked_on"] for r in ORDER}
    if len(checked) != 1:
        raise SystemExit(f"two check dates: {sorted(checked)}")
    note = f"{DATES.relative_to(ROOT).as_posix()}; frozen {ATOMS.relative_to(ROOT).as_posix()}"
    out = {
        "errata.f5.check_date": (us_date(checked.pop()), "date of the person's check; " + note),
        "errata.f5.tol_years": (f"{tol:g}", f"tolerance of {ATOM} (years), frozen"),
    }
    for i, r in enumerate(ORDER, 1):
        out[f"errata.f5.who{i}_page"] = (us_date(page[r]), f"{r}: WHO publication page; " + note)
        out[f"errata.f5.who{i}_store"] = (us_date(store[r]), f"{r}: version_date in the frozen store; " + note)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--put", action="store_true")
    a = ap.parse_args()
    ks = keys()
    for k, (disp, note) in ks.items():
        print(f"{k} = {disp}   ({note})")
    if a.put:
        from vnsoc import numbers
        for k, (disp, note) in ks.items():
            value = float(disp) if k.endswith("tol_years") else disp
            numbers.put(k, value, disp, note)
        print(f"{len(ks)} keys written")


if __name__ == "__main__":
    main()
