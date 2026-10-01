"""Targets for a second, targeted foreign collection (T2.6b): MoH atoms of a disease group that have no foreign candidate
at all (data/interim/match_candidates.jsonl), in the slots where foreign guidance states comparable values. Written as
QUESTIONS only (slot, intervention, condition, population, unit) — the MoH value is deliberately left out, so the
collector records what the foreign guideline says without being steered towards or away from the MoH value.

  $PY scripts/workflows/collect_targets.py --group hiv_pmtct --max 120   # -> logs/wf/collect/hiv_pmtct_targets.md
  $PY scripts/workflows/collect_targets.py --summary                      # counts per group and slot
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

SLOTS = ("threshold", "duration", "schedule", "first_line", "target", "dose")   # order = priority (conflict-prone first)
KINDS = ("num", "drugs", "bp", "schedule")


def targets(root: Path = ROOT) -> dict[str, list[dict]]:
    from vnsoc.extract.atoms_merge import load_parts
    from vnsoc.match.candidates import disease_keywords, group_of, groups_for

    atoms = load_parts(root / "data" / "interim" / "atoms_parts")
    have = {json.loads(x)["atom_id"] for x in (root / "data" / "interim" / "match_candidates.jsonl")
            .read_text(encoding="utf-8").splitlines() if x.strip()}
    groups, kw = group_of(root), disease_keywords(root)
    out: dict[str, list[dict]] = defaultdict(list)
    for a in atoms:
        if a["atom_id"] in have or a.get("value_kind") not in KINDS or a.get("slot_type") not in SLOTS:
            continue
        gs = groups_for(a, groups, kw, fields=("disease",))      # the disease's own group, not a comorbidity (D35b)
        if gs:
            out[gs[-1] if len(gs) > 1 else gs[0]].append(a)        # the disease-specific group when there is one
    for g in out:
        out[g].sort(key=lambda a: (SLOTS.index(a["slot_type"]), a["guideline"], a["atom_id"]))
    return out


def render(group: str, atoms: list[dict], limit: int) -> str:
    lines = [f"# Mẩu Bộ Y tế chưa có đối chiếu nước ngoài — nhóm {group} ({min(limit, len(atoms))}/{len(atoms)} mẩu)", "",
             "Mỗi dòng là một CÂU HỎI lâm sàng (không kèm giá trị Bộ Y tế). Tìm giá trị cho đúng câu hỏi đó trong hướng dẫn",
             "nước ngoài hiện hành (và ấn bản trước nếu có); không có thì bỏ qua.", ""]
    for a in atoms[:limit]:
        pop = "; ".join(f"{k}: {v}" for k, v in (a.get("population") or {}).items())
        lines.append(f"- {a['atom_id']} · {a['slot_type']}/{a['value_kind']}{(' · đơn vị ' + a['unit']) if a.get('unit') else ''}"
                     f" · {a.get('intervention', '')} · {a.get('condition', '')} · quần thể: {pop or '—'}")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--group")
    ap.add_argument("--max", type=int, default=120)
    ap.add_argument("--summary", action="store_true")
    args = ap.parse_args(argv)
    t = targets()
    if args.summary or not args.group:
        for g, atoms in sorted(t.items(), key=lambda x: -len(x[1])):
            print(f"{g:18s} {len(atoms):5d}  {dict(Counter(a['slot_type'] for a in atoms))}")
        return 0
    d = ROOT / "logs" / "wf" / "collect"
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"{args.group}_targets.md"
    f.write_text(render(args.group, t.get(args.group, []), args.max), encoding="utf-8")
    print(f"{min(args.max, len(t.get(args.group, [])))} mẩu -> {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
