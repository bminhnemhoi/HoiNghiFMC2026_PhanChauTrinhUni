"""Table 2 of the journal manuscript (guideline corpus), built from frozen pre-run data only; NO model output is read.

Rows: the in_corpus documents of data/frozen/manifest_v1.jsonl. Columns: the issuing decision or circular, year, topic
(English; specialty in parentheses, an author-side translation of the manifest's Vietnamese disease field kept in
TOPIC_EN below), text layer or OCR, the MoH documents it replaces in whole (manifest `supersedes`) or in part
(results/tables/supersession.csv: documents whose `partially_amended_by` names it, and the partial amendment of a
replaced document), frozen atoms, frozen conflict atoms, and atoms carrying a superseded MoH value.
Totals are checked against the registry (qc.n_atoms, qc.n_conflict, frozen.n_atoms_superseded,
design.frozen_n_guidelines); the script stops on a difference. Writes nothing to the registry.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/table2_corpus.py
      -> results/tables/table2_corpus.csv and results/tables/table2_corpus.md (inserted into the build of
         manuscript/main.md by scripts/build_manuscript.py at the marker <!-- table: results/tables/table2_corpus.md -->)
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

OUT = ROOT / "results" / "tables"
TOPIC_EN = {
    "1019/2025": "Measles (infectious diseases)",
    "1154/2024": "Hypertensive disorders of pregnancy, preeclampsia and eclampsia (obstetrics)",
    "1470/2024": "Gestational diabetes (obstetrics, endocrinology)",
    "162/2024": "Tuberculosis, including drug-resistant tuberculosis (infectious diseases, pulmonology)",
    "1740/2026": "Hepatitis B (infectious diseases, hepatology)",
    "1840/2025": "Seasonal influenza (infectious diseases)",
    "1857/2022": "Acute and chronic heart failure (cardiology)",
    "2131/2026": "Chronic obstructive pulmonary disease (pulmonology)",
    "2147/2026": "Community-acquired pneumonia in adults (pulmonology, infectious diseases)",
    "2388/2024": "Chronic kidney disease and selected kidney diseases (nephrology)",
    "2760/2023": "Dengue (infectious diseases)",
    "2855/2024": "Hepatitis C (infectious diseases, hepatology)",
    "2892/2022": "Obesity (endocrinology)",
    "292/2024": "Hand, foot and mouth disease (pediatrics, infectious diseases)",
    "3192/2010": "Hypertension (cardiology)",
    "3312/2024": "Stroke (neurology)",
    "3377/2023": "Malaria (infectious diseases)",
    "3610/2015": "Poisoning, including snakebite (toxicology, emergency medicine)",
    "5481/2020": "Type 2 diabetes (endocrinology)",
    "5642/2015": "Selected infectious diseases, such as tetanus, typhoid fever, scrub typhus and sepsis "
                 "(infectious diseases)",
    "5904/2019": "Noncommunicable diseases at commune health stations: hypertension, diabetes, chronic obstructive "
                 "pulmonary disease and adult asthma (primary care)",
    "5968/2021": "HIV/AIDS (infectious diseases)",
    "6101/2019": "Melioidosis (infectious diseases)",
    "678/2025": "Prevention of mother-to-child transmission of HIV, hepatitis B and syphilis (obstetrics, "
                "infectious diseases)",
    "TT51/2017": "Anaphylaxis (emergency medicine, allergy)",
}


def label(key: str) -> str:
    """'1740/2026' -> 'Decision 1740/QĐ-BYT'; 'TT51/2017' -> 'Circular 51/2017/TT-BYT'."""
    num, year = key.split("/")
    if num.upper().startswith("TT"):
        return f"Circular {num[2:]}/{year}/TT-BYT"
    return f"Decision {num}/QĐ-BYT"


def year_of(key: str) -> str:
    return key.split("/")[1]


def ref(key: str) -> str:
    return f"{label(key)} ({year_of(key)})" if not key.upper().startswith("TT") else label(key)


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def build(root: Path = ROOT) -> list[dict]:
    from vnsoc.analysis.build_frame import load_frozen

    fz = load_frozen(root)                       # checks data/frozen/SHA256SUMS
    atoms = list(fz.atoms.values())
    man = _jsonl(root / "data" / "frozen" / "manifest_v1.jsonl")
    sup = list(csv.DictReader((root / "results" / "tables" / "supersession.csv").open(encoding="utf-8")))
    n_all = Counter(a["guideline"] for a in atoms)
    n_conf = Counter(a["guideline"] for a in atoms if a.get("conflict_status") == "conflict")
    n_sup = Counter(a["guideline"] for a in atoms if a.get("superseded"))
    verified = {r["doc_key"]: r.get("verified") for r in sup}
    partial_by: dict[str, list[str]] = {}
    amended: dict[str, list[str]] = {}
    for r in sup:
        for k in [x.strip() for x in (r.get("partially_amended_by") or "").split(";") if x.strip()]:
            if r["status"] == "partial":
                partial_by.setdefault(k, []).append(r["doc_key"])      # k repeals part of r
            elif r["status"] == "superseded":
                amended.setdefault(r["doc_key"], []).append(k)         # r was amended in part by k before it was replaced
    rows = []
    for m in man:
        if not m.get("in_corpus"):
            continue
        k = m["doc_key"]
        if k not in TOPIC_EN:
            raise SystemExit(f"Table 2: no English topic for {k}")
        whole = list(m.get("supersedes") or [])
        pred = [ref(p) for p in whole]
        pred += [f"{ref(a)}, the partial amendment of {label(p)}" + ("" if verified.get(a) == "yes" else
                                                                       " (inferred; stated by no document)")
                 for p in whole for a in amended.get(p, [])]
        pred += [f"{ref(p)} in part" for p in sorted(partial_by.get(k, []))]
        rows.append({"doc_key": k, "guideline": label(k), "year": year_of(k), "topic": TOPIC_EN[k],
                     "text_layer_or_ocr": "OCR" if m.get("ocr") else "Text layer",
                     "superseded_predecessors": "; ".join(pred) or "None stated",
                     "atoms": n_all.get(k, 0), "conflict_atoms": n_conf.get(k, 0),
                     "atoms_with_superseded_value": n_sup.get(k, 0),
                     "amended_in_part_by": "; ".join(ref(x) for x in (m.get("partially_amended_by") or []))})
    rows.sort(key=lambda r: r["topic"].lower())
    return rows


def check(rows: list[dict], root: Path = ROOT) -> None:
    reg = json.loads((root / "results" / "numbers.json").read_text(encoding="utf-8"))
    want = {"design.frozen_n_guidelines": len(rows), "qc.n_atoms": sum(r["atoms"] for r in rows),
            "qc.n_conflict": sum(r["conflict_atoms"] for r in rows),
            "frozen.n_atoms_superseded": sum(r["atoms_with_superseded_value"] for r in rows)}
    bad = {k: (reg.get(k, {}).get("value"), v) for k, v in want.items() if reg.get(k, {}).get("value") != v}
    if bad:
        raise SystemExit(f"Table 2 totals differ from the registry (registry, table): {bad}")


def fmt(n: int) -> str:
    return f"{n:,}"          # English separators: the table is inserted into the English manuscript


def markdown(rows: list[dict]) -> str:
    head = ["Guideline", "Year", "Topic (specialty)", "Text layer or OCR", "Superseded predecessor(s)", "Atoms",
            "Conflict atoms", "Atoms with a superseded value"]
    out = ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"]
    for r in rows:
        out.append(f"| {r['guideline']} | {r['year']} | {r['topic']} | {r['text_layer_or_ocr']} | "
                   f"{r['superseded_predecessors']} | {fmt(r['atoms'])} | {fmt(r['conflict_atoms'])} | "
                   f"{fmt(r['atoms_with_superseded_value'])} |")
    out.append(f"| Total | | | | | {fmt(sum(r['atoms'] for r in rows))} | "
               f"{fmt(sum(r['conflict_atoms'] for r in rows))} | "
               f"{fmt(sum(r['atoms_with_superseded_value'] for r in rows))} |")
    notes = [f"{r['guideline']} was amended in part by {r['amended_in_part_by']}; the amendment is not counted as a "
             "separate guideline." for r in rows if r["amended_in_part_by"]]
    out += ["", "OCR: optical character recognition. Predecessors are those stated in the documents' own clauses unless "
            "marked as inferred (Multimedia Appendix 3, §1.3 and Table A3.2). " + " ".join(notes)]
    return "\n".join(out) + "\n"


def main() -> int:
    rows = build()
    check(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "table2_corpus.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (OUT / "table2_corpus.md").write_text(markdown(rows), encoding="utf-8")
    print(f"Table 2: {len(rows)} guidelines -> results/tables/table2_corpus.{{csv,md}}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
