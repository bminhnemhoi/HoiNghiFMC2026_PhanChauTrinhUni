"""Context enrichment of conflict atoms (prereg §3.1 item 3; prompt scripts/workflows/prompts/context_enrichment.md):
batches for the two AI passes, and the merge of their rows into data/interim/context_parts/merged.jsonl.

  $PY scripts/workflows/context_batches.py batches      # conflict atoms -> logs/wf/context/ctx__NN.jsonl (40 per batch)
  $PY scripts/workflows/context_batches.py merge        # review/context/A|B (+ R) -> data/interim/context_parts/merged.jsonl
                                                        #   + logs/wf/context/referee_ctx__NN.jsonl for disagreements

Merge (every row is first checked by code, vnsoc.match.context.check_row; a failing row of one pass is dropped):
  moh_neighbour   union of the code-verified neighbours of A and B (same guideline, page and values counted once)
  required_terms  union of keys; synonyms of a key merged
  moh_scope       A = B, else the referee's
  acuity          A = B, else the referee's
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))


def _jsonl(f: Path) -> list[dict]:
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()] if f.exists() else []


def _rows(d: Path) -> dict[str, dict]:
    return {r["atom_id"]: r for f in sorted(d.glob("*.jsonl")) for r in _jsonl(f)} if d.exists() else {}


def union_neighbours(*lists: list[dict]) -> list[dict]:
    out, seen = [], set()
    for nb in (x for lst in lists for x in lst or []):
        key = (nb.get("guideline"), nb.get("page"), json.dumps(nb.get("values"), sort_keys=True, ensure_ascii=False))
        if key not in seen:
            seen.add(key)
            out.append(nb)
    return out


def union_terms(*maps: dict) -> dict:
    out: dict[str, dict[str, list[str]]] = {}
    for m in maps:
        for k, v in (m or {}).items():
            d = out.setdefault(k, {"vi": [], "en": []})
            for lang in ("vi", "en"):
                d[lang] += [t for t in (v or {}).get(lang, []) if t not in d[lang]]
    return out


def merge_row(atom: dict, a: dict | None, b: dict | None, r: dict | None, check) -> tuple[dict | None, list[str]]:
    """(merged row or None when a scope/acuity disagreement still needs the referee, notes)."""
    notes, good = [], []
    for name, row in (("A", a), ("B", b)):
        if row is None:
            continue
        probs = check(atom, row)
        if probs:                                    # keep the code-verified neighbours only
            nbs = [nb for nb in row.get("moh_neighbour") or [] if not check(atom, dict(row, moh_neighbour=[nb]))]
            row = dict(row, moh_neighbour=nbs)
            notes.append(f"{name}: {probs[0][:120]}")
        good.append(row)
    if len(good) < 2:
        return None, notes + ["thiếu một lượt"]
    a, b = good
    out = {"atom_id": atom["atom_id"], "moh_neighbour": union_neighbours(a.get("moh_neighbour"), b.get("moh_neighbour")),
           "required_terms": union_terms(a.get("required_terms"), b.get("required_terms"))}
    for k in ("moh_scope", "acuity"):
        if a.get(k) == b.get(k):
            out[k] = a.get(k)
        elif r is not None:
            out[k] = r.get(k)
        else:
            return None, notes + [f"{k}: A={a.get(k)} B={b.get(k)} → trọng tài"]
    if check(atom, out):
        return None, notes + ["dòng gộp không qua kiểm: " + "; ".join(check(atom, out))[:160]]
    return out, notes


def main(argv=None) -> int:
    cmd = (sys.argv[1:] if argv is None else argv)[:1]
    logs, rev = ROOT / "logs" / "wf" / "context", ROOT / "review" / "context"
    atoms = {a["atom_id"]: a for a in _jsonl(ROOT / "data" / "interim" / "atoms_matched.jsonl")}
    conf = sorted(i for i, a in atoms.items() if a.get("conflict_status") == "conflict")
    if cmd == ["batches"]:
        from vnsoc.match.atom_flags import acuity_suggestion
        from vnsoc.review_ui import card_data

        logs.mkdir(parents=True, exist_ok=True)
        if any(logs.glob("ctx__*.jsonl")):
            raise SystemExit(f"đã có lô ctx__*.jsonl trong {logs}")
        rows = [dict(card_data(atoms[i]), acuity_suggestion=acuity_suggestion(atoms[i])) for i in conf]
        for k in range(0, len(rows), 40):
            (logs / f"ctx__{k // 40 + 1:02d}.jsonl").write_text(
                "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows[k:k + 40]), encoding="utf-8")
        print(f"{len(rows)} mẩu xung đột -> {logs} ({-(-len(rows) // 40)} lô)")
        return 0
    if cmd == ["merge"]:
        from vnsoc.extract.verify_span import drug_tables
        from vnsoc.match.context import check_row

        syn, combos = drug_tables(ROOT)

        def check(atom, row):
            return check_row(atom, row, ROOT, syn, combos)

        A, B, R = _rows(rev / "A"), _rows(rev / "B"), _rows(rev / "R")
        merged, pending, notes = [], [], 0
        for i in conf:
            m, n = merge_row(atoms[i], A.get(i), B.get(i), R.get(i), check)
            notes += bool(n)
            if m is None:
                pending.append(i)
            else:
                merged.append(m)
        out = ROOT / "data" / "interim" / "context_parts" / "merged.jsonl"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in merged), encoding="utf-8")
        need = [i for i in pending if i in A and i in B and i not in R]
        src = {r["atom_id"]: r for f in sorted(logs.glob("ctx__*.jsonl")) for r in _jsonl(f)}
        taken = {r["atom_id"] for f in logs.glob("referee_ctx__*.jsonl") for r in _jsonl(f)}
        rows = [dict(src[i], pass_A=A[i], pass_B=B[i]) for i in need if i in src and i not in taken]
        start = 1 + len(list(logs.glob("referee_ctx__*.jsonl")))
        for k in range(0, len(rows), 40):
            (logs / f"referee_ctx__{start + k // 40:02d}.jsonl").write_text(
                "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows[k:k + 40]), encoding="utf-8")
        print(f"gộp {len(merged)}/{len(conf)} mẩu -> {out.relative_to(ROOT)}; chờ: {len(pending)} "
              f"(trọng tài mới {len(rows)}); có ghi chú lỗi một lượt: {notes}; "
              f"có giá trị lân cận: {sum(1 for r in merged if r['moh_neighbour'])}")
        return 0 if not pending else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
