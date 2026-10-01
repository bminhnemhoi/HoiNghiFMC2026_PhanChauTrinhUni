"""Pipeline status from what is on disk (no model calls): per-document extraction, audits, superseded and foreign
review progress, matching outcome and the DR2 thresholds. Writes review/pipeline_status.md and prints a summary.

  $PY scripts/pipeline_status.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "workflows"))


def _jsonl(f: Path) -> list[dict]:
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()] if f.exists() else []


def main() -> int:
    import resume_args as ra

    from vnsoc.extract.atoms_merge import load_parts

    atoms = load_parts(ROOT / "data" / "interim" / "atoms_parts")
    by_doc = Counter(a["guideline"] for a in atoms)
    plan = json.loads((ROOT / "scripts" / "workflows" / "extract_plan.json").read_text(encoding="utf-8"))
    sup_rows = _jsonl(ROOT / "data" / "interim" / "superseded_candidates.jsonl")
    sup_status = defaultdict(Counter)
    for r in sup_rows:
        sup_status[r["guideline"]][r["status"]] += 1
    sup_done = {r["atom_id"] for f in (ROOT / "data" / "interim" / "superseded_parts").glob("*.jsonl") for r in _jsonl(f)}
    pair_done = {(r["atom_id"], r["record_id"]) for f in (ROOT / "data" / "interim" / "match_parts").glob("*.jsonl")
                 for r in _jsonl(f)}
    cands = _jsonl(ROOT / "data" / "interim" / "match_candidates.jsonl")
    cand_by_doc = Counter()
    atom_doc = {a["atom_id"]: a["guideline"] for a in atoms}
    for c in cands:
        cand_by_doc[atom_doc.get(c["atom_id"], "?")] += len(c["candidates"])
    lines = ["# Trạng thái quy trình (tự sinh: scripts/pipeline_status.py)", "",
             "| Văn bản | Trang | Phần xong | Mẩu | Kiểm toán | Cần sửa | Bản cũ cần xét / đã xét | Cặp nước ngoài ứng viên |",
             "|---|---|---|---|---|---|---|---|"]
    tot = Counter()
    for d in plan:
        key, doc = d["key"], d["key"].replace("/", "_")
        done = sum(ra.chunk_done(d, c) for c in d["chunks"]) if not d.get("repair") else len(d["chunks"])
        af = ROOT / "review" / "extraction_audit" / f"{doc}.json"
        audit = json.loads(af.read_text(encoding="utf-8")) if af.exists() else None
        aud = f"{audit.get('ok')}/{audit.get('sampled')} đúng, {audit.get('error')} sai" if audit else "—"
        rep = ("có" if audit.get("needs_repair") else "không") if audit else "—"
        need = sup_status[key].get("changed", 0)
        lines.append(f"| {key} | {d['pages']} | {done}/{len(d['chunks'])} | {by_doc.get(key, 0)} | {aud} | {rep} | "
                     f"{need} / {sum(1 for a in atoms if a['guideline'] == key and a['atom_id'] in sup_done)} | "
                     f"{cand_by_doc.get(key, 0)} |")
        tot["atoms"] += by_doc.get(key, 0)
        tot["audited"] += audit is not None
    matched = _jsonl(ROOT / "data" / "interim" / "atoms_matched_parts.jsonl")
    st = Counter(a.get("conflict_status") for a in matched)
    fam = {a.get("conflict_family") for a in matched if a.get("conflict_status") == "conflict" and a.get("conflict_family")}
    fv = _jsonl(ROOT / "data" / "interim" / "foreign_values.jsonl")
    faud = sorted(p.stem for p in (ROOT / "review" / "foreign_audit").glob("*.json")) if (ROOT / "review" / "foreign_audit").exists() else []
    lines += ["", f"- Mẩu: {tot['atoms']}; văn bản đã kiểm toán: {tot['audited']}/{len(plan)}.",
              f"- Kho nước ngoài: {len(fv)} bản ghi hợp lệ; nhóm đã kiểm độc lập: {len(faud)}/12 ({', '.join(faud) or '—'}).",
              f"- Bản cũ: agent đã xét {len(sup_done)} mẩu; cặp nước ngoài đã xét: {len(pair_done)}.",
              f"- Sau gắn đối chiếu: {dict(st) if st else 'chưa chạy attach'}; nhóm xung đột: {len(fam)}.",
              "- DR2 (trước đóng băng kho 15/10): cần ≥ 400 mẩu xung đột và ≥ 25 nhóm xung đột."]
    out = ROOT / "review" / "pipeline_status.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-6:]))
    print(f"-> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
