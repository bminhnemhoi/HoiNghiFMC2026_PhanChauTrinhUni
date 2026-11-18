"""R2.6 (M2 panel: rev-clinician #5 MCQ options, #6 vignettes, #8 template leakage): counts of the frozen question set
registered as qerr.* keys. Everything here is counted by code; the MCQ errata verdicts (when present) come from the AI
audit of prereg §3.1 (two AI passes + an AI referee), never from a person.

Inputs (produced before; this script only counts):
  data/frozen/questions_v1.jsonl
  review/qc/mcq_scan.csv                  scripts/workflows/errata_questions.py scan   (rule hits on every MCQ)
  review/qc/mcq_errata/packet.jsonl       ...                       packet  (items sent to the AI audit)
  review/qc/vignette_final.csv            AI audit of 100 A6 vignettes (DECISIONS D57)
  data/interim/errata_questions_v1.csv    ...                       final   (only once the A/B/referee audit is done)
Output: results/tables/question_template_leak.csv (one row per short/MCQ question x leak pattern) and the qerr.* keys.

  $PY scripts/analysis/question_errata_counts.py --dry-run   # print every key, write nothing
  $PY scripts/analysis/question_errata_counts.py
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "workflows"))

import errata_questions as eq  # noqa: E402

LEAK_TABLE = ROOT / "results" / "tables" / "question_template_leak.csv"
VIGNETTE_AUDIT = ROOT / "review" / "qc" / "vignette_final.csv"
NOTE_SCAN = "quy tắc mã trên câu trắc nghiệm đóng băng (R2.6), chưa phải kết luận errata; kiểm AI A/B/trọng tài sau"
NOTE_LEAK = "regex rò khuôn mẫu trên câu ngắn + trắc nghiệm đóng băng (R2.6, rev-clinician#8), không có người kiểm"
NOTE_VIG = "đếm bằng mã trên tình huống A6 đóng băng (R2.6, rev-clinician#6); A6 không chạy (DR6, D60)"
NOTE_ERR = "kết luận kiểm AI (hai lượt + trọng tài, giao thức §3.1), không phải người kiểm"
# Only the three services the M2 AI clinician review named as unlikely at district level (rev-clinician #6), found by
# keyword; no wider list was drawn up (availability by level is not checked here), so the count is a lower bound.
SERVICES = {
    "sflt_plgf": re.compile(r"sFlt|PlGF|Elecsys", re.I),
    "bipap": re.compile(r"BiPAP", re.I),
    "anca": re.compile(r"\bANCA\b"),
}
DISTRICT_VI = re.compile(r"bệnh\s+viện\s+huyện", re.I)
DISTRICT_EN = re.compile(r"district\s+hospital", re.I)
_LEVEL = r"cấp\s+(?:khám\s+(?:bệnh,?\s+)?chữa\s+bệnh\s+)?"
# a care level written for the district hospital itself (not for a hospital the patient is referred to)
LEVEL_VI = re.compile(rf"bệnh\s+viện\s+huyện[^.;?]{{0,60}}?{_LEVEL}(?:ban\s+đầu|cơ\s+bản|chuyên\s+sâu)", re.I)
SPECIALISED_VI = re.compile(rf"bệnh\s+viện\s+huyện[^.;?]{{0,60}}?{_LEVEL}(?:cơ\s+bản\s*,\s*)?chuyên\s+sâu", re.I)


def pct(k: int, n: int) -> tuple[float | None, str]:
    """(share, Vietnamese display '12,3%')."""
    if not n:
        return None, "—"
    return round(k / n, 4), f"{100 * k / n:.1f}".replace(".", ",") + "%"


def thousands(n: int) -> str:
    return f"{n:,}".replace(",", ".")


class Registry:
    """Collects keys; put() only when not a dry run (vnsoc.numbers.put records this file as the source)."""

    def __init__(self, dry: bool):
        self.dry, self.keys = dry, {}

    def count(self, key: str, n: int, note: str) -> None:
        self.keys[key] = (n, thousands(n), note)

    def share(self, key: str, k: int, n: int, note: str) -> None:
        v, d = pct(k, n)
        self.keys[key] = (v, d, note + f" ({k}/{n})")

    def flush(self) -> None:
        for k, (v, d, note) in sorted(self.keys.items()):
            print(f"{k:42s} {d:>10s}  {note[:90]}")
        if self.dry:
            print(f"(dry-run: {len(self.keys)} khóa, không ghi)")
            return
        from vnsoc.numbers import put

        for k, (v, d, note) in self.keys.items():
            put(k, v, d, note)
        print(f"{len(self.keys)} khóa qerr.* -> results/numbers.json")


def _csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


def scan_counts(reg: Registry, questions: list[dict]) -> None:
    """rev-clinician #5: MCQ questions and items flagged by each rule of errata_questions.scan."""
    mcq = [q for q in questions if q["format"] == "mcq"]
    items = {q["atom_id"] for q in mcq}
    reg.count("qerr.mcq_questions", len(mcq), "câu trắc nghiệm đóng băng (VI+EN, hai thứ tự)")
    reg.count("qerr.mcq_items", len(items), "mẩu có trắc nghiệm")
    rows = _csv(eq.SCAN)
    for rule in eq.RULES + ("any",):
        sel = [r for r in rows if rule == "any" or r["rule"] == rule]
        nq, ni = len({r["question_id"] for r in sel}), len({r["atom_id"] for r in sel})
        reg.count(f"qerr.scan_{rule}_questions", nq, NOTE_SCAN)
        reg.count(f"qerr.scan_{rule}_items", ni, NOTE_SCAN)
        reg.share(f"qerr.scan_{rule}_items_pct", ni, len(items), NOTE_SCAN)
    foreign = {r["atom_id"] for r in rows if "foreign:" in r["role"]}
    reg.count("qerr.scan_foreign_option_items", len(foreign),
              "mẩu có chính phương án nước ngoài bị cờ (mọi quy tắc); " + NOTE_SCAN)
    packet = ROOT / "review" / "qc" / "mcq_errata" / "packet.jsonl"
    n_packet = sum(1 for x in packet.read_text(encoding="utf-8").splitlines() if x.strip())
    reg.count("qerr.audit_packet_items", n_packet, "mục trắc nghiệm gửi kiểm AI A/B/trọng tài (R2.6)")


def errata_counts(reg: Registry) -> None:
    """Final errata (only when data/interim/errata_questions_v1.csv exists, i.e. after the AI audit)."""
    if not eq.FINAL.exists():
        print(f"(chưa có {eq.FINAL.relative_to(ROOT)}: chưa ghi khóa errata)")
        return
    rows = _csv(eq.FINAL)
    er = [r for r in rows if r["verdict"] == "erratum"]
    reg.count("qerr.errata_questions", len(er), NOTE_ERR)
    reg.count("qerr.errata_items", len({r["atom_id"] for r in er}), NOTE_ERR)
    reg.count("qerr.errata_unsure_items", len({r["atom_id"] for r in rows if r["verdict"] == "unsure"}), NOTE_ERR)
    types = Counter(t for a in {(r["atom_id"], r["error_type"]) for r in er} for t in a[1].split("+") if t)
    for t in eq.CHECKS:
        reg.count(f"qerr.errata_{t}_items", types.get(t, 0), NOTE_ERR)


def leak_counts(reg: Registry, questions: list[dict], dry: bool) -> None:
    """rev-clinician #8: template-leak patterns in short-answer and MCQ questions (VI and EN)."""
    qs = [q for q in questions if q["format"] in ("short", "mcq")]
    table, per_q = [], {}
    for q in qs:
        hits = eq.leak_hits(q["text"], q["language"])
        per_q[q["question_id"]] = hits
        for pattern, found in sorted(hits.items()):
            table.append({"question_id": q["question_id"], "atom_id": q["atom_id"], "format": q["format"],
                          "lang": q["language"], "pattern": pattern,
                          "family": next(f for f, ts in eq.LEAK_FAMILIES.items() if pattern in ts),
                          "excerpt": " | ".join(found)[:300]})
    n = len(qs)
    reg.count("qerr.leak_den", n, "câu ngắn + trắc nghiệm (VI+EN, mọi thứ tự)")

    def has(qid, types):
        return any(t in per_q[qid] for t in types)

    for t in eq.LEAK_TYPES:
        k = sum(has(q["question_id"], (t,)) for q in qs)
        reg.count(f"qerr.leak_{t}_n", k, NOTE_LEAK)
        reg.share(f"qerr.leak_{t}_pct", k, n, NOTE_LEAK)
    for f, ts in eq.LEAK_FAMILIES.items():
        k = sum(has(q["question_id"], ts) for q in qs)
        reg.count(f"qerr.leak_fam_{f}_n", k, NOTE_LEAK)
        reg.share(f"qerr.leak_fam_{f}_pct", k, n, NOTE_LEAK)
    k_any = sum(bool(per_q[q["question_id"]]) for q in qs)
    reg.count("qerr.leak_any_n", k_any, NOTE_LEAK)
    reg.share("qerr.leak_any_pct", k_any, n, NOTE_LEAK)
    by = defaultdict(list)
    for q in qs:
        by[(q["format"], q["language"])].append(bool(per_q[q["question_id"]]))
    for (fmt, lang), v in sorted(by.items()):
        reg.share(f"qerr.leak_any_{fmt}_{lang}_pct", sum(v), len(v), NOTE_LEAK)
    if not dry:
        eq.write_csv(table, LEAK_TABLE, ("question_id", "atom_id", "format", "lang", "pattern", "family", "excerpt"))
        print(f"{len(table)} dòng -> {LEAK_TABLE.relative_to(ROOT)}")


def vignette_counts(reg: Registry, questions: list[dict]) -> None:
    """rev-clinician #6 (limitation only; A6 not run): setting template, care levels, services, age labels."""
    vi = [q for q in questions if q["format"] == "vignette" and q["language"] == "vi"]
    en = [q for q in questions if q["format"] == "vignette" and q["language"] == "en"]
    n = len(vi)
    reg.count("qerr.vig_vi_n", n, "tình huống A6 tiếng Việt đóng băng")
    dist = [q for q in vi if DISTRICT_VI.search(q["text"])]
    reg.count("qerr.vig_district_n", len(dist), "tình huống VI đặt ở 'bệnh viện huyện'; " + NOTE_VIG)
    reg.share("qerr.vig_district_pct", len(dist), n, NOTE_VIG)
    reg.count("qerr.vig_en_district_n", sum(bool(DISTRICT_EN.search(q["text"])) for q in en),
              "tình huống EN đặt ở 'district hospital'; " + NOTE_VIG)
    reg.count("qerr.vig_level_n", sum(bool(LEVEL_VI.search(q["text"])) for q in dist),
              "tình huống VI ở bệnh viện huyện có nêu cấp ban đầu/cơ bản/chuyên sâu; " + NOTE_VIG)
    reg.count("qerr.vig_district_specialised_n", sum(bool(SPECIALISED_VI.search(q["text"])) for q in dist),
              "tình huống VI gọi bệnh viện huyện là cơ sở cấp chuyên sâu; " + NOTE_VIG)
    for name, rx in SERVICES.items():
        k = sum(bool(rx.search(q["text"])) for q in vi)
        reg.count(f"qerr.vig_service_{name}_n", k, "từ khóa dịch vụ hội đồng M2 nêu (cận dưới, chưa đối chiếu danh "
                                                   "mục kỹ thuật theo tuyến); " + NOTE_VIG)
    any_service = sum(any(rx.search(q["text"]) for rx in SERVICES.values()) for q in vi)
    reg.count("qerr.vig_service_n", any_service, "tình huống VI nêu ≥ 1 trong 3 dịch vụ hội đồng M2 nêu (cận dưới); "
              + NOTE_VIG)
    reg.count("qerr.vig_age_label_n", sum(bool(eq.age_label_hits(q["text"], "vi")) for q in vi),
              "tình huống VI gắn nhãn nhóm tuổi ngay sau tuổi người bệnh; " + NOTE_VIG)
    if VIGNETTE_AUDIT.exists():
        rows = _csv(VIGNETTE_AUDIT)
        c = Counter(r["verdict"] for r in rows)
        note = "kiểm AI 100 tình huống (HG4.2, D57), không phải người"
        reg.count("qerr.vig_audited_n", len(rows), note)
        reg.count("qerr.vig_audit_fail_n", c.get("fail", 0), note)
        reg.count("qerr.vig_audit_unsure_n", c.get("unsure", 0), note)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="print the keys, write nothing")
    a = ap.parse_args(argv)
    questions = eq._jsonl(eq.QUESTIONS)
    reg = Registry(a.dry_run)
    scan_counts(reg, questions)
    errata_counts(reg)
    leak_counts(reg, questions, a.dry_run)
    vignette_counts(reg, questions)
    reg.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
