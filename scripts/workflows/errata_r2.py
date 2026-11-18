"""Round-2 errata review (review M2 round 2: rev-clinician major 1 and 2, rev-methods#5; Addendum 4 §11).

Prereg §5.4 'Atom errors found after the freeze': the frozen atoms are never edited; errata are a separate list used
in sensitivity analyses. This script builds the AI-audit packet for four kinds of items, then merges the verdicts of
pass A (checklist), pass B (sceptical, reads the PDF page before the recorded values) and an AI referee into
data/interim/errata_atoms_v2.csv (v1 rows re-decided + new rows). Checked by AI agents, not by a person.

Item kinds
  dr8_recheck   every DR8 erratum of v1 (48), re-judged under the STRICTER subgroup rule: the other current MoH
                document must state a value for the atom's own population or subgroup (or for a broader group that
                explicitly includes it); a document that is merely silent about a subgroup the atom's document treats
                separately (preterm infants, neonates, pregnancy, renal impairment, ...) does not count.
  mcq_to_atom   atoms whose multiple-choice question was an erratum (errata_questions_v1) but the atom was not: does
                the MCQ audit's reason make the atom's conflict status itself wrong (a foreign value accepted by the
                same or another current MoH document; a foreign item that is not the foreign source's answer)?
  one_sided     conflict atoms of a dose or duration slot whose every conflicting foreign item is a one-sided minimum
                ('at least X') met by the MoH value (vnsoc.analysis.atom_rules.one_sided_satisfied): same clinical
                question, i.e. a real minimum recommendation that the MoH value complies with?
  pair_recheck  a partial-pair verdict disputed by the round-2 review (A-1154_2024-395, record F-…): same or different
                clinical concept?
Atoms whose conflict status changes when the partial pairs that the round-1 audit (A/B/referee) judged 'different
concept' are removed are added directly (kind pair_concept, decided_by = 'partial-pairs audit').

  $PY scripts/workflows/errata_r2.py packet            # -> review/qc/errata_r2/packet.jsonl
  $PY scripts/workflows/errata_r2.py blind ITEM        # pass B first: where to read, no recorded values/reasons
  $PY scripts/workflows/errata_r2.py full ITEM         # recorded values, conflicting foreign items, trigger reason
  $PY scripts/workflows/errata_r2.py agreement         # pass_A vs pass_B -> agreement.md + referee_packet.jsonl
  $PY scripts/workflows/errata_r2.py final             # -> data/interim/errata_atoms_v2.csv
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import errata_atoms as e1  # noqa: E402

from vnsoc.analysis import atom_rules as ar  # noqa: E402
from vnsoc.analysis.build_frame import load_frozen  # noqa: E402
from vnsoc.match import atom_flags as af  # noqa: E402

OUT = ROOT / "review" / "qc" / "errata_r2"
V1 = ROOT / "data" / "interim" / "errata_atoms_v1.csv"
Q1 = ROOT / "data" / "interim" / "errata_questions_v1.csv"
PAIRS = ROOT / "review" / "qc" / "partial_pairs" / "final.csv"
V2 = ROOT / "data" / "interim" / "errata_atoms_v2.csv"
DISPUTED_PAIRS = ("A-1154_2024-395",)
# Found by passes A and B of round 2 while judging ONES__A-162_2024-p073-075 (both: 'ok' for the one-sided rule):
# the foreign record F-tb-282 (WHO TB handbook 2025, pp. 350, 352) states a MAXIMUM of pyridoxine, encoded '> 100'.
# The conflict (MoH 200 mg against at most 100 mg) is real; the encoding affects only how a non-MoH answer is labelled.
FINDINGS = [{"atom_id": "A-162_2024-p073-075", "error_type": "foreign_encoding", "decided_by": "A=B (finding)",
             "item_id": "ONES__A-162_2024-p073-075",
             "evidence": "F-tb-282: maximum (<= 100 mg/day, adults) encoded as a minimum ('> 100'); WHO handbook "
                         "2025 pp. 350, 352 (passes A and B, round 2); conflict status unchanged"}]

TASK = {
    "dr8_recheck": (
        "DR8 giữa văn bản, quy tắc CHẶT (vòng 2): erratum CHỈ KHI một văn bản Bộ Y tế hiện hành KHÁC nêu giá trị cho "
        "đúng câu hỏi lâm sàng của mẩu, cho ĐÚNG quần thể/nhóm của mẩu hoặc một nhóm rộng hơn mà định nghĩa của nó RÕ "
        "RÀNG bao gồm nhóm đó, và giá trị đó trùng (trong dung sai) một giá trị nước ngoài đang tính là xung đột. Văn "
        "bản kia chỉ 'không loại trừ' / im lặng về một nhóm mà văn bản của mẩu tách riêng (trẻ sinh non, sơ sinh, có "
        "thai, suy thận, mức độ nặng...) thì KHÔNG đủ. Mở trang của mẩu và trang đối ứng."),
    "mcq_to_atom": (
        "Câu trắc nghiệm của mẩu là erratum ở vòng 1. Quyết ở MỨC MẨU: trạng thái xung đột của mẩu (câu trả lời ngắn) "
        "có sai không — vì giá trị nước ngoài đang tính xung đột thật ra cũng được chính văn bản này (trang khác) hoặc "
        "một văn bản Bộ Y tế hiện hành khác chấp nhận cho cùng câu hỏi và quần thể, hoặc vì giá trị nước ngoài đó KHÔNG "
        "phải câu trả lời của nguồn nước ngoài cho câu hỏi này (khác khái niệm, khác chỉ định, là tuổi cấp phép thay "
        "vì khuyến cáo...). Lỗi chỉ thuộc câu trắc nghiệm (chiều câu hỏi, phương án lọc, cách viết) thì là 'ok'."),
    "one_sided": (
        "Giá trị nước ngoài xung đột là một mức TỐI THIỂU một phía ('ít nhất X') mà giá trị Bộ Y tế đáp ứng. Erratum "
        "khi nguồn nước ngoài thật sự khuyến cáo tối thiểu X cho CÙNG câu hỏi lâm sàng và quần thể (giá trị Bộ Y tế "
        "tuân theo khuyến cáo đó, nên không có xung đột); 'ok' khi X là một ngưỡng/định nghĩa khác (ví dụ ngưỡng chẩn "
        "đoán, mốc khởi trị) hoặc nguồn còn nêu một giá trị cụ thể khác giá trị Bộ Y tế."),
    "moh_bound": (
        "Giá trị Bộ Y tế là một GIỚI HẠN một phía (không quá X / ít nhất X) cho liều, thời gian hoặc lịch, và mọi giá "
        "trị nước ngoài đang tính xung đột nằm TRONG giới hạn đó. Erratum khi làm theo giá trị nước ngoài cũng là làm "
        "đúng khuyến cáo Bộ Y tế cho cùng câu hỏi và quần thể (không có xung đột thật); 'ok' khi giới hạn của Bộ Y tế "
        "là một ngưỡng/khái niệm khác, hoặc văn bản Bộ Y tế còn nêu một giá trị cụ thể khác mà giá trị nước ngoài trái."),
    "pair_recheck": (
        "Cặp mẩu Bộ Y tế – bản ghi nước ngoài (khớp một phần): hai bên có cùng KHÁI NIỆM lâm sàng không (cùng tham số, "
        "cùng mục đích: chẩn đoán vs tiên lượng/dự báo, điều trị vs dự phòng, cùng cách đo)? 'erratum' = khác khái "
        "niệm (cặp phải bỏ); 'ok' = cùng khái niệm."),
}


# ------------------------------------------------------------------------------ inputs
def _csv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def _without_records(atom: dict, recs: set[str]) -> dict:
    return dict(atom, foreign=[f for f in atom.get("foreign") or [] if f.get("record_id") not in recs])


def pair_concept_rows(fz) -> list[dict]:
    """Atoms whose conflict status changes when the round-1 'different concept' partial pairs are removed."""
    diff: dict[str, set[str]] = {}
    for r in _csv(PAIRS):
        if r["final"] == "different_concept":
            diff.setdefault(r["atom_id"], set()).add(r["record_id"])
    rows = []
    for aid, recs in sorted(diff.items()):
        a = fz.atoms[aid]
        new = af.conflict_status(_without_records(a, recs))
        if new != af.conflict_status(a):
            rows.append({"atom_id": aid, "records": sorted(recs), "status_if_corrected": new})
    return rows


def _pages(a: dict) -> list[dict]:
    return [{"guideline": a["guideline"], "page": a.get("page"), "role": "atom"}]


def build_packet_b(fz) -> list[dict]:
    """Round 2b (found by the round-2 referee): conflict atoms whose MoH value is a one-sided bound that every
    conflicting foreign value lies inside (atom_rules.moh_bound_met)."""
    items = []
    for a in sorted(fz.atoms.values(), key=lambda x: x["atom_id"]):
        if ar.moh_bound_met(a):
            items.append({"item_id": f"MOHB__{a['atom_id']}", "kind": "moh_bound", "atom_id": a["atom_id"],
                          "doc_pages": _pages(a),
                          "blind": {"task": TASK["moh_bound"], "atom": e1._atom_blind(a)},
                          "full": {"atom": e1._atom_full(a),
                                   "conflicting_foreign": [e1._foreign_full(ref, f, it)
                                                           for ref, f, it in e1._foreign_refs(a)]}})
    return items


def _all_items() -> dict[str, dict]:
    out = {}
    for name in ("packet.jsonl", "packet_b.jsonl"):
        if (OUT / name).exists():
            out.update({it["item_id"]: it for it in _jsonl(OUT / name)})
    return out


def _read(role: str) -> dict:
    out = {}
    for sfx in ("", "_b"):
        f = OUT / f"{role}{sfx}.jsonl"
        if f.exists():
            out.update(e1.read_pass(f))
    return out


def build_packet(fz) -> list[dict]:
    v1_items = {it["atom_id"]: it for it in _jsonl(ROOT / "review" / "qc" / "errata_atoms" / "packet.jsonl")}
    v1 = _csv(V1)
    items: list[dict] = []
    for r in v1:
        if r["error_type"] != "dr8_crossdoc":
            continue
        it = v1_items[r["atom_id"]]
        items.append({"item_id": f"DR8R__{r['atom_id']}", "kind": "dr8_recheck", "atom_id": r["atom_id"],
                      "doc_pages": it["doc_pages"],
                      "blind": {**it["blind"], "task": TASK["dr8_recheck"]},
                      "full": {**it["full"], "v1_status_if_corrected": r["status_if_corrected"]}})
    err1 = {r["atom_id"] for r in v1}
    mcq: dict[str, list[dict]] = {}
    for r in _csv(Q1):
        mcq.setdefault(r["atom_id"], []).append(r)
    for aid, rows in sorted(mcq.items()):
        if aid in err1:
            continue
        a = fz.atoms[aid]
        items.append({"item_id": f"MCQA__{aid}", "kind": "mcq_to_atom", "atom_id": aid, "doc_pages": _pages(a),
                      "blind": {"task": TASK["mcq_to_atom"], "atom": e1._atom_blind(a)},
                      "full": {"atom": e1._atom_full(a),
                               "conflicting_foreign": [e1._foreign_full(ref, f, it) for ref, f, it in e1._foreign_refs(a)],
                               "mcq_errata": [{"question_id": x["question_id"], "error_type": x["error_type"],
                                               "evidence": x["evidence"][:1500]} for x in rows[:2]]}})
    for a in sorted(fz.atoms.values(), key=lambda x: x["atom_id"]):
        if ar.one_sided_satisfied(a):
            items.append({"item_id": f"ONES__{a['atom_id']}", "kind": "one_sided", "atom_id": a["atom_id"],
                          "doc_pages": _pages(a),
                          "blind": {"task": TASK["one_sided"], "atom": e1._atom_blind(a)},
                          "full": {"atom": e1._atom_full(a),
                                   "conflicting_foreign": [e1._foreign_full(ref, f, it)
                                                           for ref, f, it in e1._foreign_refs(a)]}})
    pairs = {r["atom_id"]: r for r in _csv(PAIRS)}
    for aid in DISPUTED_PAIRS:
        r = pairs.get(aid)
        if not r:
            continue
        a = fz.atoms[aid]
        rec = next((f for f in a.get("foreign") or [] if f.get("record_id") == r["record_id"]), {})
        items.append({"item_id": f"PAIR__{aid}", "kind": "pair_recheck", "atom_id": aid, "doc_pages": _pages(a),
                      "blind": {"task": TASK["pair_recheck"], "atom": e1._atom_blind(a),
                                "record": {k: rec.get(k) for k in ("record_id", "system", "source", "version_date",
                                                                   "locator", "population_match")}},
                      "full": {"atom": e1._atom_full(a),
                               "record_values": [e1._item_view(v) for v in rec.get("values") or []]}})
    return items


# ------------------------------------------------------------------------------ decisions
def decide(items: dict[str, dict], A: dict, B: dict, R: dict) -> list[dict]:
    out = []
    for iid in items:
        a, b, r = A.get(iid), B.get(iid), R.get(iid)
        if a and b and a["verdict"] == b["verdict"] and a["verdict"] != "unsure":
            out.append({"item_id": iid, "verdict": a["verdict"], "decided_by": "A=B", "rows": [a, b]})
        elif r:
            out.append({"item_id": iid, "verdict": r["verdict"], "decided_by": "referee",
                        "rows": [x for x in (a, b, r) if x]})
        else:
            out.append({"item_id": iid, "verdict": "pending", "decided_by": "", "rows": [x for x in (a, b) if x]})
    return out


def _status_new(it: dict, d: dict, by: dict, fz) -> str:
    if it["kind"] == "dr8_recheck":
        item1 = {"atom_id": it["atom_id"], "error_type": "dr8_crossdoc", "item_id": it["item_id"], "full": it["full"]}
        return e1.corrected_status(item1, d, by)
    if it["kind"] == "moh_bound":           # the foreign values lie inside the MoH bound: they follow the MoH advice
        return "concordant"
    if it["kind"] == "one_sided":
        # every conflicting foreign item is a minimum that the MoH value meets: the foreign recommendation agrees
        # with the MoH value, so the atom is concordant (dropping the items would wrongly give no_counterpart)
        return "concordant"
    stated = [x.get("status_if_corrected") for x in d["rows"] if x.get("status_if_corrected")]
    return stated[-1] if stated else "unknown"


def final(fz, date_found: str) -> list[dict]:
    items = _all_items()
    A, B, R = _read("pass_A"), _read("pass_B"), _read("referee")
    by = fz.atoms
    meta = fz.meta
    decisions = decide(items, A, B, R)
    pending = [d["item_id"] for d in decisions if d["verdict"] == "pending"]
    if pending:
        raise SystemExit(f"chưa đủ quyết định (cần trọng tài): {pending}")
    v1 = {r["atom_id"]: r for r in _csv(V1)}
    rows = []
    rechecked = {it["atom_id"] for it in items.values() if it["kind"] == "dr8_recheck"}
    for aid, r in v1.items():                       # v1 rows not re-checked (range_as_point) stay as they are
        if aid not in rechecked:
            rows.append({**r, "round": "1", "in_h1": bool(meta.loc[aid, "in_h1"]) if aid in meta.index else False})
    for d in decisions:
        it = items[d["item_id"]]
        aid = it["atom_id"]
        if d["verdict"] != "erratum":
            continue
        ev = " || ".join(f"{x.get('page_checked')}: {x.get('reason')}" for x in d["rows"])
        kind = {"dr8_recheck": "dr8_crossdoc", "mcq_to_atom": next(
            (x.get("error_type") for x in reversed(d["rows"]) if x.get("error_type")), "mcq_atom"),
                "one_sided": "one_sided_met", "pair_recheck": "pair_concept", "moh_bound": "moh_bound_met"}[it["kind"]]
        rows.append({"atom_id": aid, "error_type": kind, "evidence": ev[:3000],
                     "status_if_corrected": _status_new(it, d, by, fz), "decided_by": d["decided_by"],
                     "status_frozen": by[aid].get("conflict_status"),
                     "in_h1": bool(meta.loc[aid, "in_h1"]) if aid in meta.index else False,
                     "date_found": date_found, "item_id": d["item_id"], "round": "2"})
    for f in FINDINGS:                               # encoding errors found by both passes (status unchanged)
        if f["atom_id"] not in {r["atom_id"] for r in rows}:
            aid = f["atom_id"]
            rows.append({**f, "status_frozen": by[aid].get("conflict_status"), "status_if_corrected": by[aid].get(
                "conflict_status"), "in_h1": bool(meta.loc[aid, "in_h1"]) if aid in meta.index else False,
                "date_found": date_found, "round": "2"})
    have = {r["atom_id"] for r in rows}
    for p in pair_concept_rows(fz):
        if p["atom_id"] in have:
            continue
        aid = p["atom_id"]
        rows.append({"atom_id": aid, "error_type": "pair_concept",
                     "evidence": f"partial-pairs audit (A/B/referee, review/qc/partial_pairs/final.csv): records "
                                 f"{', '.join(p['records'])} compare a different clinical concept",
                     "status_if_corrected": p["status_if_corrected"], "decided_by": "partial-pairs audit",
                     "status_frozen": by[aid].get("conflict_status"),
                     "in_h1": bool(meta.loc[aid, "in_h1"]) if aid in meta.index else False,
                     "date_found": date_found, "item_id": f"PAIRS__{aid}", "round": "2"})
    return rows


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = argv[0] if argv else "packet"
    if cmd == "packet":
        fz = load_frozen()
        OUT.mkdir(parents=True, exist_ok=True)
        items = build_packet(fz)
        (OUT / "packet.jsonl").write_text("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in items),
                                          encoding="utf-8")
        from collections import Counter

        print(json.dumps({"items": len(items), "by_kind": Counter(i["kind"] for i in items),
                          "pair_concept_direct": pair_concept_rows(fz)}, ensure_ascii=False, default=list))
        return 0
    if cmd == "packet_b":
        fz = load_frozen()
        items = build_packet_b(fz)
        (OUT / "packet_b.jsonl").write_text("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in items),
                                            encoding="utf-8")
        print(json.dumps({"items": len(items)}, ensure_ascii=False))
        return 0
    if cmd in ("blind", "full"):
        items = _all_items()
        for iid in argv[1:] or list(items):
            it = items[iid]
            print(json.dumps({"item_id": iid, "kind": it["kind"], "doc_pages": it["doc_pages"], cmd: it[cmd]},
                             ensure_ascii=False, indent=1))
        return 0
    if cmd in ("agreement", "agreement_b"):
        sfx = "_b" if cmd == "agreement_b" else ""
        items = {it["item_id"]: it for it in _jsonl(OUT / f"packet{sfx}.jsonl")}
        A, B = e1.read_pass(OUT / f"pass_A{sfx}.jsonl"), e1.read_pass(OUT / f"pass_B{sfx}.jsonl")
        miss = [i for i in items if i not in A or i not in B]
        if miss:
            raise SystemExit(f"thiếu kết luận A/B cho {len(miss)} mục: {miss[:10]}")
        same = [i for i in items if A[i]["verdict"] == B[i]["verdict"] and A[i]["verdict"] != "unsure"]
        ref = [items[i] for i in items if i not in same]
        (OUT / f"referee_packet{sfx}.jsonl").write_text("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in ref),
                                                  encoding="utf-8")
        both_err = sum(1 for i in same if A[i]["verdict"] == "erratum")
        lo, hi = e1.clopper_pearson(len(same), len(items))
        (OUT / f"agreement{sfx}.md").write_text(
            f"# Errata vòng 2 — đồng thuận A/B\n\n{len(same)}/{len(items)} mục A = B (CP 95% {lo:.3f}–{hi:.3f}); "
            f"cả hai 'erratum': {both_err}; chuyển trọng tài: {len(ref)}.\n", encoding="utf-8")
        print(f"A=B {len(same)}/{len(items)}; trọng tài {len(ref)}")
        return 0
    if cmd == "final":
        fz = load_frozen()
        rows = final(fz, dt.date.today().isoformat())
        cols = list(e1.FINAL_COLS) + ["round"]
        with V2.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for r in sorted(rows, key=lambda x: (x["round"], x["atom_id"])):
                w.writerow({k: r.get(k, "") for k in cols})
        from collections import Counter

        print(json.dumps({"rows": len(rows), "by_type": Counter(r["error_type"] for r in rows),
                          "in_h1": sum(1 for r in rows if str(r["in_h1"]) in ("True", "true", "1")),
                          "out": str(V2.relative_to(ROOT))}, ensure_ascii=False))
        return 0
    raise SystemExit(f"lệnh lạ {cmd}")


if __name__ == "__main__":
    sys.exit(main())
