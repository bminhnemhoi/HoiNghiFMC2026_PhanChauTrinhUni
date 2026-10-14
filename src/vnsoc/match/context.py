"""Context enrichment of conflict atoms at the AI-audited context check (prereg §3.1 item 3 'Context check'): the
fields the registered rubric requires besides the five pass/fail checks —

  moh_neighbour   MoH values of neighbouring contexts in the CURRENT corpus (another step, population or level of
                  care) with page and verbatim span (schemas.NeighbourValue); used by the decoy check, the MCQ options,
                  the A3 passage flags and the N1 robustness subset
  required_terms  categorical population attributes that decide the MoH value, with Vietnamese and English synonyms
  moh_scope       drug / category atoms: preferred | acceptable | exhaustive
  acuity          high | not_high from the registered topic list (atom_flags.acuity_suggestion gives the code reading)

Agents write data/interim/context_parts/<batch>.jsonl rows {atom_id, moh_neighbour, required_terms, moh_scope, acuity,
note} (a later file overrides an earlier one for the same atom). `apply` sets a row's fields only when `check_row`
finds no problem — every neighbour span verbatim on its page and its values parsed back from it by the grader's
parser (vnsoc.extract.verify_span.verify_atom), the enums valid — so nothing an agent writes enters an atom unchecked.
vnsoc.match.review attach applies the rows before the decoy rule, so decoys are re-checked against the neighbours.

  $PY -m vnsoc.match.context check data/interim/context_parts/<batch>.jsonl
  $PY -m vnsoc.match.context status
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from vnsoc.paths import paths

SCOPES = ("preferred", "acceptable", "exhaustive")
ACUITY = ("high", "not_high")
FIELDS = ("moh_neighbour", "required_terms", "moh_scope", "acuity")


def parts_dir(root=None) -> Path:
    return paths(root).root / "data" / "interim" / "context_parts"


def load(root=None) -> dict[str, dict]:
    d = parts_dir(root)
    out: dict[str, dict] = {}
    for f in sorted(d.glob("*.jsonl")) if d.exists() else []:
        for x in f.read_text(encoding="utf-8").splitlines():
            if x.strip():
                r = json.loads(x)
                out[r["atom_id"]] = r
    return out


def check_row(atom: dict, row: dict, root=None, synonyms=None, combos=None, verify=None) -> list[str]:
    """Problems of one context row for `atom` (empty = the row may be applied)."""
    from vnsoc.schemas import NeighbourValue

    if verify is None:
        from vnsoc.extract.verify_span import verify_atom as verify
    probs = []
    for i, nb in enumerate(row.get("moh_neighbour") or []):
        try:
            NeighbourValue.model_validate(nb)
        except Exception as e:  # noqa: BLE001 — report the schema error, do not apply
            probs.append(f"moh_neighbour[{i}]: schema: {str(e).splitlines()[0][:120]}")
            continue
        pseudo = dict(atom, guideline=nb.get("guideline") or atom["guideline"], page=nb["page"], span=nb["span"],
                      vn=nb["values"], extraction={})
        v = verify(pseudo, root, synonyms, combos)
        if not v.get("ok"):
            probs.append(f"moh_neighbour[{i}] ({nb.get('context')}): {v.get('reason')}")
    rt = row.get("required_terms")
    if rt is not None:
        if not isinstance(rt, dict) or any(not isinstance(v, dict) or not set(v) <= {"vi", "en"}
                                           or not all(isinstance(t, list) and all(isinstance(s, str) for s in t)
                                                      for t in v.values()) for v in rt.values()):
            probs.append("required_terms: phải là {khóa quần thể: {vi: [..], en: [..]}}")
    sc = row.get("moh_scope")
    if atom.get("value_kind") in ("drugs", "cat"):
        if sc not in SCOPES:
            probs.append(f"moh_scope phải thuộc {SCOPES} (mẩu thuốc/phân loại)")
    elif sc is not None:
        probs.append("moh_scope chỉ dành cho mẩu thuốc/phân loại")
    if row.get("acuity") not in ACUITY:
        probs.append(f"acuity phải thuộc {ACUITY}")
    return probs


def apply(atom: dict, ctx: dict[str, dict], root=None, synonyms=None, combos=None, verify=None) -> dict:
    """The atom with the fields of its context row when the row passes check_row; problems go to
    extraction.context_problems (the row is then not applied)."""
    row = ctx.get(atom.get("atom_id"))
    if not row:
        return atom
    probs = check_row(atom, row, root, synonyms, combos, verify)
    ex = dict(atom.get("extraction") or {})
    if probs:
        ex["context_problems"] = probs[:10]
        return dict(atom, extraction=ex)
    out = dict(atom, extraction={k: v for k, v in ex.items() if k != "context_problems"})
    for k in FIELDS:
        if row.get(k) is not None:
            out[k] = row[k]
    return out


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    P = paths()
    from vnsoc.extract.atoms_merge import load_parts
    from vnsoc.extract.verify_span import drug_tables

    atoms = {a["atom_id"]: a for a in load_parts(P.root / "data" / "interim" / "atoms_parts")}
    syn, combos = drug_tables(P.root)
    if args[:1] == ["check"] and len(args) == 2:
        rows = [json.loads(x) for x in Path(args[1]).read_text(encoding="utf-8").splitlines() if x.strip()]
        bad = 0
        for i, r in enumerate(rows, 1):
            a = atoms.get(r.get("atom_id"))
            probs = ["không có mẩu"] if a is None else check_row(a, r, P.root, syn, combos)
            if probs:
                bad += 1
                print(f"dòng {i} {r.get('atom_id')}: " + "; ".join(probs))
        print(f"{Path(args[1]).name}: {len(rows)} dòng, {bad} dòng có vấn đề")
        return 1 if bad else 0
    if args[:1] == ["status"]:
        ctx = load(P.root)
        print(f"{len(ctx)} mẩu có dòng bổ sung ngữ cảnh; "
              f"{sum(1 for r in ctx.values() if r.get('moh_neighbour'))} có giá trị lân cận")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
