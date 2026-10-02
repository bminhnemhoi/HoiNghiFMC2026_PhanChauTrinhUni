"""Targets for a second, targeted foreign collection (T2.6b): MoH atoms of a disease group that have no foreign candidate
at all (data/interim/match_candidates.jsonl), in the slots where foreign guidance states comparable values. Written as
QUESTIONS only (slot, intervention, condition, population, unit) — the MoH value is deliberately left out, so the
collector records what the foreign guideline says without being steered towards or away from the MoH value.

  $PY scripts/workflows/collect_targets.py --group hiv_pmtct --max 120   # -> logs/wf/collect/hiv_pmtct_targets.md
  $PY scripts/workflows/collect_targets.py --summary                      # counts per group and slot

Second round (--unmatched, suffix "_u"): also atoms whose candidates were ALL rejected by the pair review (decision
"no" for every reviewed pair, none pending), i.e. the store lacks the record that answers their question; atoms
listed in an earlier target file or already named by a record's note (targeted_pairs) are skipped. Atoms outside the
question universe (D40: restates, internal_conflict) are never targets. --condition narrows to a regex over
condition/disease (e.g. the STI atoms of the HIV group).
  $PY scripts/workflows/collect_targets.py --unmatched --summary
  $PY scripts/workflows/collect_targets.py --unmatched --group ckd --max 100 --suffix _u
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

SLOTS = ("threshold", "duration", "schedule", "first_line", "target", "dose")   # order = priority (conflict-prone first)
# Second round (--unmatched): slots ordered by the share of conflicts among atoms attached in the first round (attach of
# 2/10/2026 13:20: first_line 0.53, threshold 0.28, target 0.22, duration 0.20, dose 0.17, schedule 0.12) — effort
# allocation from match status only, never from MoH values or model outputs (DECISIONS D42).
SLOTS_U = ("first_line", "threshold", "target", "duration", "dose", "schedule")
KINDS = ("num", "drugs", "bp", "schedule")


def _jsonl(f: Path) -> list[dict]:
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()] if f.exists() else []


def decisions(root: Path = ROOT) -> dict[str, list[str]]:
    """atom_id -> the decisions of its reviewed foreign pairs (data/interim/match_parts/foreign__*.jsonl)."""
    out: dict[str, list[str]] = defaultdict(list)
    for f in sorted((root / "data" / "interim" / "match_parts").glob("foreign__*.jsonl")):
        for r in _jsonl(f):
            out[r["atom_id"]].append(r.get("decision"))
    return out


def pending(root: Path = ROOT) -> set[str]:
    """Atoms with a candidate pair not reviewed yet (in match_candidates, not in any match_parts file)."""
    done = {(r["atom_id"], r["record_id"]) for f in (root / "data" / "interim" / "match_parts").glob("foreign__*.jsonl")
            for r in _jsonl(f)}
    return {c["atom_id"] for c in _jsonl(root / "data" / "interim" / "match_candidates.jsonl")
            if any((c["atom_id"], x["record_id"]) not in done for x in c.get("candidates") or [])}


def listed(root: Path = ROOT) -> set[str]:
    """Atoms already written into a target file (logs/wf/collect/*_targets*.md)."""
    out = set()
    for f in sorted((root / "logs" / "wf" / "collect").glob("*_targets*.md")):
        out |= {line[2:].split(" ", 1)[0] for line in f.read_text(encoding="utf-8").splitlines() if line.startswith("- A-")}
    return out


def named_by_records(root: Path = ROOT) -> set[str]:
    """Atoms already named in the note of a foreign record (a targeted collection wrote a record for them)."""
    from vnsoc.match.review import ATOM_ID_RE

    return {aid for f in sorted((root / "data" / "interim" / "foreign_parts").glob("*.jsonl")) for r in _jsonl(f)
            for aid in ATOM_ID_RE.findall(r.get("note") or "")}


def is_target(a: dict, have: set, dec: dict, busy: set, skip: set, unmatched: bool, cond: re.Pattern | None) -> bool:
    """Target rule: a comparable slot/kind, inside the question universe (D40), not skipped, matching `cond`; and
    either without any candidate, or (unmatched) with every reviewed pair rejected and none pending."""
    from vnsoc.match.runset import excluded_reason

    aid = a["atom_id"]
    if a.get("value_kind") not in KINDS or a.get("slot_type") not in SLOTS or aid in skip or excluded_reason(a):
        return False
    if cond and not cond.search(f"{a.get('condition') or ''} {a.get('disease') or ''}"):
        return False
    if aid not in have:
        return True
    d = dec.get(aid) or []
    return unmatched and bool(d) and aid not in busy and not any(x in ("match", "partial") for x in d)


def targets(root: Path = ROOT, unmatched: bool = False, cond: re.Pattern | None = None) -> dict[str, list[dict]]:
    from vnsoc.extract.atoms_merge import load_parts
    from vnsoc.match.candidates import disease_keywords, group_of, groups_for

    atoms = load_parts(root / "data" / "interim" / "atoms_parts")
    have = {json.loads(x)["atom_id"] for x in (root / "data" / "interim" / "match_candidates.jsonl")
            .read_text(encoding="utf-8").splitlines() if x.strip()}
    dec, busy = (decisions(root), pending(root)) if unmatched else ({}, set())
    skip = (listed(root) | named_by_records(root)) if unmatched else set()
    groups, kw = group_of(root), disease_keywords(root)
    out: dict[str, list[dict]] = defaultdict(list)
    for a in atoms:
        if not is_target(a, have, dec, busy, skip, unmatched, cond):
            continue
        gs = groups_for(a, groups, kw, fields=("disease",))      # the disease's own group, not a comorbidity (D35b)
        if gs:
            out[gs[-1] if len(gs) > 1 else gs[0]].append(a)        # the disease-specific group when there is one
    order = SLOTS_U if unmatched else SLOTS
    for g in out:
        out[g].sort(key=lambda a: (order.index(a["slot_type"]), a["guideline"], a["atom_id"]))
    return out


def render(group: str, atoms: list[dict], limit: int) -> str:
    lines = [f"# Mẩu Bộ Y tế chưa có đối chiếu nước ngoài — nhóm {group} ({min(limit, len(atoms))}/{len(atoms)} mẩu)", "",
             "(Không có ứng viên, hoặc mọi ứng viên đã bị bước xét cặp loại vì trả lời câu hỏi khác.)", "",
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
    ap.add_argument("--unmatched", action="store_true", help="also atoms whose reviewed pairs were all rejected")
    ap.add_argument("--condition", help="regex over condition/disease")
    ap.add_argument("--suffix", default="", help="output file suffix, e.g. _u (never overwrite an earlier round)")
    args = ap.parse_args(argv)
    t = targets(unmatched=args.unmatched, cond=re.compile(args.condition, re.I) if args.condition else None)
    if args.summary or not args.group:
        for g, atoms in sorted(t.items(), key=lambda x: -len(x[1])):
            print(f"{g:18s} {len(atoms):5d}  {dict(Counter(a['slot_type'] for a in atoms))}")
        return 0
    d = ROOT / "logs" / "wf" / "collect"
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"{args.group}_targets{args.suffix}.md"
    if f.exists() and args.unmatched:
        print(f"đã có {f.name}: chọn --suffix khác (không ghi đè danh sách của vòng trước)")
        return 1
    f.write_text(render(args.group, t.get(args.group, []), args.max), encoding="utf-8")
    print(f"{min(args.max, len(t.get(args.group, [])))} mẩu -> {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
