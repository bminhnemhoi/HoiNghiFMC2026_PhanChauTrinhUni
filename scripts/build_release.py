"""T4.4: build the Zenodo v1 package (draft; the author publishes it at HG4.5).

Content policy (CLAUDE.md legal rule 7; T4.4 acceptance): values + citation + location only.
- MoH: no verbatim span, no passage, no full text; values as STRUCTURED items (number ranges, units, comparison signs,
  drug keys, category labels, day sequences) — every free-text `text` field is dropped; document number, page and
  section heading are given so anyone can check the official PDF.
- Foreign guidelines: values as structured items + source citation, version date, URL, locator, SHA-256 of the
  fetched page; never any excerpt or paraphrase (the `text` field is dropped).
Licenses: data CC BY 4.0, code MIT. Metadata: .zenodo.json (no DOI is minted here; no token is read or printed).

  $PY scripts/build_release.py           # -> release/zenodo_v1/
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "release" / "zenodo_v1"
VALUE_KEYS = ("lo", "hi", "unit", "cmp", "sys", "dia", "seq", "key_drugs", "label", "derived")


def clean_items(items) -> list[dict]:
    """Structured value items without any free text."""
    return [{k: it[k] for k in VALUE_KEYS if it.get(k) is not None} for it in items or []]


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def conflict_rows(atoms: list[dict], excluded: set[str]) -> tuple[list[dict], list[dict]]:
    a_rows, f_rows = [], []
    for a in atoms:
        if a.get("conflict_status") != "conflict":
            continue
        a_rows.append({
            "atom_id": a["atom_id"], "moh_document": a["guideline"], "page": a.get("page"),
            "section_heading": a.get("section"), "disease": a.get("disease"), "condition": a.get("condition"),
            "slot_type": a.get("slot_type"), "value_kind": a.get("value_kind"), "intervention": a.get("intervention"),
            "unit": a.get("unit"), "population": json.dumps(a.get("population") or {}, ensure_ascii=False),
            "moh_values": json.dumps(clean_items(a.get("vn")), ensure_ascii=False),
            "superseded_values": json.dumps([{"moh_document": s.get("guideline") or s.get("doc"),
                                              "values": clean_items(s.get("values"))}
                                             for s in a.get("superseded") or []], ensure_ascii=False),
            "decoy": json.dumps(clean_items(a.get("decoy")), ensure_ascii=False),
            "decoy_rule": a.get("decoy_rule"),          # R2.8 / rev-novelty#7: rule-generated, agent-proposed or borrowed
            "decoy_plausible": a.get("decoy_plausible"), "tolerance": a.get("tolerance"),
            "conflict_family": a.get("conflict_family"), "k_foreign": a.get("k_foreign"),
            "confirmatory_eligible": a.get("confirmatory_eligible"),
            "grader_validation_excluded": a["atom_id"] in excluded, "pilot": bool(a.get("pilot")),
            "valid_from": a.get("valid_from"), "acuity": a.get("acuity"), "moh_scope": a.get("moh_scope")})
        for f in a.get("foreign") or []:
            f_rows.append({"atom_id": a["atom_id"], "record_id": f.get("record_id"), "system": f.get("system"),
                           "source": f.get("source"), "version_date": f.get("version_date"), "url": f.get("url"),
                           "locator": f.get("locator"), "page_sha256": f.get("page_sha256"),
                           "fetched_at": f.get("fetched_at"), "population_match": f.get("population_match"),
                           "values": json.dumps(clean_items(f.get("values")), ensure_ascii=False)})
    return a_rows, f_rows


def zenodo_name(author: dict) -> str:
    """'Family, Given' from the Vietnamese name the author confirmed (family name first): 'Ngô, Bình Minh'."""
    parts = (author.get("name_vi") or author.get("name") or "").split()
    return f"{parts[0]}, {' '.join(parts[1:])}" if len(parts) > 1 else " ".join(parts)


def _write_csv(p: Path, rows: list[dict]) -> None:
    with p.open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


MIT = """MIT License

Copyright (c) 2026 Binh Minh Ngo, Binh Thong Ngo, Tran Doan Mai Huong

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
"""

CCBY = """The data files of this record (conflicts_v1.csv, foreign_values_v1.csv, codebook.md, provenance.json) are licensed
under the Creative Commons Attribution 4.0 International License (CC BY 4.0):
https://creativecommons.org/licenses/by/4.0/legalcode

They contain only structured values, citations and locations. They do not contain the text of the Vietnamese Ministry
of Health documents or of any foreign guideline; consult the cited official sources for the text. Values were extracted
and checked by AI agents (two AI passes under a fixed protocol and an AI referee; all are Claude agents, so the passes
are separate but not independent checks), not by clinicians.
"""


def main(argv=None) -> int:
    atoms = _jsonl(ROOT / "data" / "frozen" / "atoms_v1.jsonl")
    excl = set()
    for f in ("grader_validation_atoms.json", "grader_validation_atoms_2.json"):
        p = ROOT / "data" / "interim" / f
        if p.exists():
            excl |= {i for v in json.loads(p.read_text(encoding="utf-8"))["strata"].values() for i in v}
    a_rows, f_rows = conflict_rows(atoms, excl)
    OUT.mkdir(parents=True, exist_ok=True)
    _write_csv(OUT / "conflicts_v1.csv", a_rows)
    _write_csv(OUT / "foreign_values_v1.csv", f_rows)
    (OUT / "LICENSE-CODE.txt").write_text(MIT, encoding="utf-8")
    (OUT / "LICENSE-DATA.txt").write_text(CCBY, encoding="utf-8")
    frozen = ROOT / "data" / "frozen"
    prov = {"frozen_sha256": {p.name: _sha(p) for p in sorted(frozen.glob("*_v1.*"))},
            "osf_registration": "https://osf.io/jcwkd", "osf_doi": "10.17605/OSF.IO/JCWKD",
            "addenda": sorted(p.name for p in (ROOT / "prereg" / "addenda").glob("2026-*.md")),
            "n_conflict_atoms": len(a_rows), "n_foreign_values": len(f_rows),
            "n_conflict_families": len({r["conflict_family"] for r in a_rows if r["conflict_family"]})}
    (OUT / "provenance.json").write_text(json.dumps(prov, ensure_ascii=False, indent=1), encoding="utf-8")
    cfg = yaml.safe_load((ROOT / "configs" / "project.yaml").read_text(encoding="utf-8"))
    creators = [{"name": zenodo_name(x), "affiliation": x.get("affiliation_en") or x.get("affiliation")}
                for x in cfg.get("authors") or []]
    meta = {"title": "Whose Standard of Care? Conflicts between Vietnamese Ministry of Health treatment guidelines and "
                     "foreign guidelines — conflict set v1 (values, citations, locations)",
            "upload_type": "dataset", "version": "v1", "access_right": "open", "license": "cc-by-4.0",
            "creators": creators,
            "description": ("Structured values of 752 recommendations in 25 current Vietnamese Ministry of Health "
                            "diagnosis-and-treatment documents that conflict with a named foreign guideline value, with "
                            "the foreign values, citations, versions, locations and page hashes, superseded MoH values "
                            "and the decoy values used in the preregistered study. No guideline text is included. "
                            "Extraction and checks were done by AI agents (two AI passes plus an AI referee, all Claude "
                            "agents, so not independent checks), not by clinicians. Decoys were built by registered "
                            "rules, proposed by an AI agent or borrowed from another record (column decoy_rule). "
                            "Code: MIT; data: CC BY 4.0."),
            "keywords": ["clinical guidelines", "Vietnam", "large language models", "standard of care",
                         "guideline conflict", "medical AI evaluation"],
            "related_identifiers": [{"identifier": "10.17605/OSF.IO/JCWKD", "relation": "isDocumentedBy",
                                     "scheme": "doi"}]}
    (OUT / ".zenodo.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(a_rows)} mẩu xung đột, {len(f_rows)} giá trị nước ngoài -> {OUT.relative_to(ROOT)}; "
          f"tác giả trong metadata: {len(creators)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
