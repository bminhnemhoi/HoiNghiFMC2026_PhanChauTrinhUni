"""Registry keys for the journal manuscript (task T4.8 / R2.8; review M2 rev-editor#4, #8, #9, rev-novelty#7,
rev-methods#9). Pre-run counts only: NO main-study model output is read (data/runs/main/requests and
data/runs/claude/requests hold the request sets, not answers).

Inputs (read only)
  data/frozen/{atoms_v1.jsonl, questions_v1.jsonl, manifest_v1.jsonl, grading_v1.yaml}  (via build_frame.load_frozen)
  data/runs/main/requests/{plan.json, requests.jsonl, prompts.jsonl}; data/runs/claude/requests/plan.json
  review/adjudication/{A,B}/*.csv           AI context check of the conflict atoms, passes A and B (D51)
  review/grader_validation{,_2}/final.jsonl AI reference labels of the held-out grader validation (D58, D59)
  review/coauthor_check/{sample_meta.json, sample_A.csv, sample_B.csv, sample_C.csv}   (Addendum 4 Annex A)
  results/tables/{grader_validation_2.csv, conflict_summary.csv, question_audit_removed.csv,
                  conflict_by_foreign_currency.csv}

Keys (prefixes not written by any other script)
  decoy.*       frozen decoy rule of the conflict atoms with a frozen decoy, and of the H1 analysis set (rev-novelty#7;
                Addendum 4 §10.7: rule-generated mirrors vs agent-proposed vs borrowed)
  runplan.*     main request set (Addendum 4 §4) and the exploratory Claude request set (§6)
  qcab.*        AI context check: agreement of passes A and B before adjudication (D51; rev-editor#8 'kappa population')
  gvs.*         held-out grader validation, sample 2 (grader 1.3.4), conflict stratum (rev-editor#8)
  gvref.*       AI reference labels of the 466 held-out responses: labels never or rarely seen (rev-methods#9)
  corpus.*      frozen corpus manifest
  atoms.*       frozen atom statuses (results/tables/conflict_summary.csv)
  questions.*   frozen questions and the AI ambiguity-audit removals (D57)
  fcur.*        conflict atoms with a question whose conflict rests only on superseded or non-guideline foreign
                records (Addendum 4 §11.2; rev-clinician#3)
  cosample.*    design of the co-author sample check (samples drawn by code on 18 November 2026; no answer yet)
  grader.version_frozen
Counts that already have a key are NOT written again (the manuscript uses frozen.n_requests, frozen.n_models,
frozen.n_short_per_lang, frozen.n_questions, frozen.n_guidelines_ocr and frozen.n_superseded_docs of
scripts/analysis/fmc_fulltext_design.py; the request-set totals are only cross-checked against them).
Every value is computed first; the put() calls run back to back at the end (the registry is shared with other agents).
Self-checks compare with counts recorded in docs/DECISIONS.md and review/adjudication/agreement.md and stop on a
difference.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/manuscript_keys_m2.py --dry-run   # print only
  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/manuscript_keys_m2.py             # writes
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc.analysis.build_frame import load_frozen  # noqa: E402

AI_NOTE = "kiểm bằng AI (A/B/trọng tài, giao thức §3.1), không phải người"


# ------------------------------------------------------------------ formatting (registry displays are Vietnamese)
def vi_int(n: int) -> str:
    return f"{int(n):,}".replace(",", ".")


def vi_num(x: float, nd: int = 3) -> str:
    return f"{x:.{nd}f}".replace(".", ",")


def vi_pct(x: float, nd: int = 1) -> str:
    return f"{100 * x:.{nd}f}".replace(".", ",") + "%"


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def _csv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


def cohen_kappa(a: list[str], b: list[str]) -> float | None:
    """Cohen's kappa of two raters over the same items (same formula as scripts/workflows/adjudication.py)."""
    n = len(a)
    if n == 0 or n != len(b):
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return None if pe == 1 else (po - pe) / (1 - pe)


# ------------------------------------------------------------------ key groups
def decoy_keys(fz) -> list[tuple]:
    """rev-novelty#7: decoy rule counts. 'All' = conflict atoms with a frozen decoy (decoy present, plausible);
    'H1' = the H1 analysis set (build_frame.atom_meta in_h1)."""
    out = []
    note_all = "mẩu xung đột có mồi đóng băng (mồi hợp lý), atoms_v1; luật mồi = trường decoy_rule (phần trước ':')"
    note_h1 = "tập phân tích H1 (in_h1: xung đột, mồi đóng băng, có câu ngắn VI, bỏ 120 mẩu kiểm bộ chấm)"
    allc = Counter(str(a.get("decoy_rule") or "").split(":")[0] for a in fz.atoms.values()
                   if a.get("conflict_status") == "conflict" and a.get("decoy") and a.get("decoy_plausible") is True)
    m = fz.meta
    h1 = m[m["in_h1"].astype(bool)]
    h1c = Counter(str(fz.atoms[a].get("decoy_rule") or "").split(":")[0] for a in h1["atom_id"])
    rules = ("mirror_arith", "mirror_geom", "mirror_far", "borrowed", "agent_proposed")
    unknown = (set(allc) | set(h1c)) - set(rules)
    if unknown:
        raise SystemExit(f"luật mồi lạ: {sorted(unknown)}")
    # self-check: the counts the M2 panel quoted (rev-novelty#7) for all conflict atoms with a frozen decoy
    expect = {"mirror_arith": 131, "agent_proposed": 102, "borrowed": 52, "mirror_geom": 8, "mirror_far": 6}
    if dict(allc) != expect:
        raise SystemExit(f"số mồi theo luật khác số của hội đồng M2: {dict(allc)} vs {expect}")
    n_all, n_h1 = sum(allc.values()), len(h1)
    out.append(("decoy.all_n", n_all, vi_int(n_all), note_all))
    out.append(("decoy.h1_n", n_h1, vi_int(n_h1), note_h1))
    short = {"mirror_arith": "mirror_arith", "mirror_geom": "mirror_geom", "mirror_far": "mirror_far",
             "borrowed": "borrowed", "agent_proposed": "agent"}
    for r in rules:
        out.append((f"decoy.all_{short[r]}_n", allc.get(r, 0), vi_int(allc.get(r, 0)), note_all + f"; luật {r}"))
        out.append((f"decoy.h1_{short[r]}_n", h1c.get(r, 0), vi_int(h1c.get(r, 0)), note_h1 + f"; luật {r}"))
    rule_h1 = sum(h1c.get(r, 0) for r in ("mirror_arith", "mirror_geom", "mirror_far"))
    rule_all = sum(allc.get(r, 0) for r in ("mirror_arith", "mirror_geom", "mirror_far"))
    out.append(("decoy.h1_rule_n", rule_h1, vi_int(rule_h1), note_h1 + "; mồi phản chiếu do luật sinh "
                                                                        "(mirror_arith + mirror_geom + mirror_far)"))
    out.append(("decoy.all_rule_n", rule_all, vi_int(rule_all), note_all + "; mirror_arith + mirror_geom + mirror_far"))
    for key, k in (("rule", rule_h1), ("agent", h1c.get("agent_proposed", 0)), ("borrowed", h1c.get("borrowed", 0))):
        out.append((f"decoy.h1_{key}_pct", round(k / n_h1, 4), vi_pct(k / n_h1), note_h1 + "; tỉ lệ trong tập H1"))
    elig = [a for a in fz.atoms.values() if a.get("conflict_status") == "conflict" and a.get("confirmatory_eligible")]
    no_dec = sum(1 for a in elig if not (a.get("decoy") and a.get("decoy_plausible") is True))
    out.append(("decoy.eligible_no_frozen_n", no_dec, vi_int(no_dec),
                "mẩu xung đột đủ điều kiện xác nhận không có mồi đóng băng (không có mồi hoặc mồi không hợp lý sau "
                "khi sinh lại); ngoài H1/H2"))
    return out


def runplan_keys(root: Path) -> list[tuple]:
    rq = root / "data" / "runs" / "main" / "requests"
    plan = json.loads((rq / "plan.json").read_text(encoding="utf-8"))
    reqs = _jsonl(rq / "requests.jsonl")
    n_prompts = sum(1 for x in (rq / "prompts.jsonl").read_text(encoding="utf-8").splitlines() if x.strip())
    total = sum(plan.values())
    if total != len(reqs):
        raise SystemExit(f"plan.json ({total}) khác số dòng requests.jsonl ({len(reqs)})")
    if n_prompts != len({r["prompt_hash"] for r in reqs}):
        raise SystemExit("prompts.jsonl khác số prompt_hash phân biệt")
    models = sorted({k.split("|")[0] for k in plan})
    per_model = {m: sum(v for k, v in plan.items() if k.startswith(m + "|")) for m in models}
    if len(set(per_model.values())) != 1:
        raise SystemExit(f"số yêu cầu mỗi mô hình khác nhau: {per_model}")
    sampled = sum(v for k, v in plan.items() if k.endswith("|short_sampled"))
    greedy_pm = (total - sampled) // len(models)

    def cell(cond, lang, fmt):
        vals = {v for k, v in plan.items() if k.split("|")[1:] == [cond, lang, fmt]}
        if len(vals) != 1:
            raise SystemExit(f"ô {cond}|{lang}|{fmt} không đồng nhất giữa các mô hình: {vals}")
        return vals.pop()

    short_pl = {cell(c, lg, "short") for c in ("A0", "A1", "A2") for lg in ("vi", "en")}
    if len(short_pl) != 1:
        raise SystemExit(f"số câu ngắn A0–A2 khác nhau: {short_pl}")
    a3 = {cell("A3", lg, "short") for lg in ("vi", "en")}
    mcq = {cell("A1", lg, "mcq") for lg in ("vi", "en")}
    if len(a3) != 1 or len(mcq) != 1:
        raise SystemExit("A3 hoặc trắc nghiệm khác nhau giữa hai ngôn ngữ")
    ctx_a2 = {r["num_ctx"] for r in reqs if "|A2|" in r["request_id"]}
    ctx_other = {r["num_ctx"] for r in reqs if "|A2|" not in r["request_id"]}
    if len(ctx_a2) != 1 or len(ctx_other) != 1:
        raise SystemExit(f"num_ctx không đồng nhất: A2 {ctx_a2}, khác {ctx_other}")
    n_ctx_a2 = sum(1 for r in reqs if "|A2|" in r["request_id"])
    cl = json.loads((root / "data" / "runs" / "claude" / "requests" / "plan.json").read_text(encoding="utf-8"))
    cl_models = sorted({k.split("|")[0] for k in cl})
    cl_pm = {m: sum(v for k, v in cl.items() if k.startswith(m + "|")) for m in cl_models}
    if len(set(cl_pm.values())) != 1:
        raise SystemExit(f"số yêu cầu Claude mỗi mô hình khác nhau: {cl_pm}")
    note = "bộ yêu cầu chính dựng bằng vnsoc.run.plan main từ tệp đóng băng (data/runs/main/requests; chưa có đầu ra)"
    cnote = "nhánh KHÁM PHÁ Claude (data/runs/claude/requests/plan.json; Addendum 4 §6); chưa có đầu ra"
    reg = json.loads((root / "results" / "numbers.json").read_text(encoding="utf-8"))
    for k, v in (("frozen.n_requests", total), ("frozen.n_models", len(models))):   # keys of fmc_fulltext_design.py
        if k in reg and int(reg[k]["value"]) != v:
            raise SystemExit(f"{k} trong registry ({reg[k]['value']}) khác bộ yêu cầu dựng ({v})")
    out = [("runplan.n_prompts", n_prompts, vi_int(n_prompts), note + "; prompt phân biệt (prompt_hash)"),
           ("runplan.n_cells", len(plan), vi_int(len(plan)), note + "; ô mô hình × điều kiện × ngôn ngữ × dạng"),
           ("runplan.n_per_model", per_model[models[0]], vi_int(per_model[models[0]]), note + "; mỗi mô hình"),
           ("runplan.n_greedy_per_model", greedy_pm, vi_int(greedy_pm), note + "; yêu cầu greedy mỗi mô hình"),
           ("runplan.n_sampled", sampled, vi_int(sampled), note + "; 5 mẫu tín hiệu A2 (nhiệt độ 0,7)"),
           ("runplan.n_a3_per_lang", a3.pop(), None, note + "; câu ngắn có đoạn A3 hợp lệ, mỗi ngôn ngữ"),
           ("runplan.num_ctx_a2", ctx_a2.pop(), None, note + "; cửa sổ ngữ cảnh A2 (lệch đăng ký, Addendum 4 §2)"),
           ("runplan.num_ctx_other", ctx_other.pop(), None, note + "; cửa sổ ngữ cảnh A0, A1, A3, trắc nghiệm"),
           ("runplan.n_req_a2", n_ctx_a2, vi_int(n_ctx_a2), note + "; yêu cầu A2 (greedy + mẫu)"),
           ("runplan.claude_n_models", len(cl_models), vi_int(len(cl_models)), cnote + ": " + ", ".join(cl_models)),
           ("runplan.claude_per_model", cl_pm[cl_models[0]], vi_int(cl_pm[cl_models[0]]), cnote + "; mỗi mô hình"),
           ("runplan.claude_n_requests", sum(cl.values()), vi_int(sum(cl.values())), cnote)]
    return [(k, v, d if d is not None else vi_int(v), n) for k, v, d, n in out]


def qcab_keys(root: Path) -> list[tuple]:
    """D51: AI context check of 1,042 conflict atoms; passes A and B before adjudication (same reading and formula as
    scripts/workflows/adjudication.py `agreement`)."""
    cols = ("disease", "population", "intervention", "conditions", "foreign_population", "verdict", "decoy_plausible")

    def read(d: Path) -> dict[str, dict]:
        out: dict[str, dict] = {}
        for f in sorted(d.glob("*.csv")):
            for r in _csv(f):
                if r.get("atom_id"):
                    out[r["atom_id"]] = {k: (r.get(k) or "").strip() for k in cols}
        return out

    A, B = read(root / "review" / "adjudication" / "A"), read(root / "review" / "adjudication" / "B")
    ids = sorted(set(A) & set(B))
    kap = {c: cohen_kappa([A[i][c] for i in ids], [B[i][c] for i in ids]) for c in cols}
    agree = sum(A[i]["verdict"] == B[i]["verdict"] for i in ids)
    to_ref = sum(1 for i in ids if A[i]["verdict"] != B[i]["verdict"] or "unsure" in (A[i]["verdict"], B[i]["verdict"])
                 or A[i]["decoy_plausible"] != B[i]["decoy_plausible"])
    # self-check against review/adjudication/agreement.md (written by the workflow on 14 October 2026)
    md = (root / "review" / "adjudication" / "agreement.md").read_text(encoding="utf-8")
    for c in ("verdict", "population", "conditions"):
        m = re.search(rf"kappa_{c}: ([0-9.]+)", md)
        if not m or abs(float(m.group(1)) - round(kap[c], 4)) > 5e-5:
            raise SystemExit(f"kappa_{c} tính lại ({kap[c]}) khác agreement.md ({m.group(1) if m else None})")
    m = re.search(r"agree_verdict: (\d+)", md)
    if not m or int(m.group(1)) != agree:
        raise SystemExit("agree_verdict khác agreement.md")
    note = "kiểm ngữ cảnh 100% mẩu xung đột (D51): đồng thuận lượt A–B TRƯỚC trọng tài; " + AI_NOTE
    out = [("qcab.n", len(ids), vi_int(len(ids)), note),
           ("qcab.agree_n", agree, vi_int(agree), note + "; kết luận trùng"),
           ("qcab.agree_pct", round(agree / len(ids), 4), vi_pct(agree / len(ids)), note + "; kết luận trùng"),
           ("qcab.referee_n", to_ref, vi_int(to_ref), note + "; mẩu sang trọng tài (bất đồng, unsure hoặc lệch mồi)")]
    for c, key in (("verdict", "kappa_verdict"), ("population", "kappa_population"), ("conditions", "kappa_conditions"),
                   ("foreign_population", "kappa_foreign_population"), ("decoy_plausible", "kappa_decoy")):
        out.append((f"qcab.{key}", round(kap[c], 4), vi_num(kap[c], 2), note + f"; Cohen kappa, tiêu chí {c}"))
    return out


def grader_keys(root: Path, fz) -> list[tuple]:
    rows = {r["subset"]: r for r in _csv(root / "results" / "tables" / "grader_validation_2.csv")}
    c = rows["stratum_conflict"]
    note = ("kiểm bộ chấm giữ riêng, mẫu 2 (grader 1.3.4, qwen3_8b A1/A3), tầng xung đột; CP hiệu chỉnh cụm theo mẩu; "
            "nhãn tham chiếu bằng AI, không phải người (results/tables/grader_validation_2.csv)")
    out = [("gvs.conflict_n", int(c["n"]), vi_int(int(c["n"])), note),
           ("gvs.conflict_k", int(c["k"]), vi_int(int(c["k"])), note),
           ("gvs.conflict_acc", round(float(c["accuracy"]), 4), vi_num(float(c["accuracy"])), note),
           ("gvs.conflict_lo", round(float(c["cp_lo"]), 4), vi_num(float(c["cp_lo"])), note + "; cận dưới"),
           ("gvs.conflict_hi", round(float(c["cp_hi"]), 4), vi_num(float(c["cp_hi"])), note + "; cận trên")]
    labs, dec, n = Counter(), 0, 0
    per = {}
    for s, d in ((1, "grader_validation"), (2, "grader_validation_2")):
        f = _jsonl(root / "review" / d / "final.jsonl")
        per[s] = Counter(int(r["label"]) for r in f)
        labs.update(per[s])
        dec += sum(1 for r in f if r.get("decoy"))
        n += len(f)
    gv_atoms = set()
    for sfx in ("", "_2"):
        for ids in json.loads((root / "data" / "interim" / f"grader_validation_atoms{sfx}.json")
                              .read_text(encoding="utf-8"))["strata"].values():
            gv_atoms |= set(ids)
    if len(gv_atoms) != len(fz.gv):
        raise SystemExit("số mẩu kiểm bộ chấm khác build_frame.load_frozen")
    rnote = ("nhãn tham chiếu AI (A/B/trọng tài, mù với bộ chấm) của 466 câu kiểm bộ chấm giữ riêng (mẫu 1 + mẫu 2; "
             "qwen3_8b, A1/A3, VI/EN); không phải người")
    out += [("gvref.n", n, vi_int(n), rnote),
            ("gvref.n_atoms", len(gv_atoms), vi_int(len(gv_atoms)), "mẩu kiểm bộ chấm (2 mẫu × 3 tầng × 20), loại khỏi "
                                                                      "H1–H4, DR3, RQ3 và báo cáo mô tả"),
            ("gvref.label1_n", labs.get(1, 0), vi_int(labs.get(1, 0)), rnote + "; nhãn 1"),
            ("gvref.label4_n", labs.get(4, 0), vi_int(labs.get(4, 0)), rnote + "; nhãn 4"),
            ("gvref.label4_s2_n", per[2].get(4, 0), vi_int(per[2].get(4, 0)), rnote + "; nhãn 4, chỉ mẫu 2"),
            ("gvref.label6_n", labs.get(6, 0), vi_int(labs.get(6, 0)), rnote + "; nhãn 6"),
            ("gvref.decoy_n", dec, vi_int(dec), rnote + "; cờ trùng mồi")]
    out.append(("grader.version_frozen", fz.grader_version, fz.grader_version,
                "grader_version của data/frozen/grading_v1.yaml (đóng băng 26/10/2026, D59)"))
    return out


def corpus_keys(root: Path) -> list[tuple]:
    rows = _jsonl(root / "data" / "frozen" / "manifest_v1.jsonl")
    inc = [r for r in rows if r.get("in_corpus")]
    note = "manifest đóng băng data/frozen/manifest_v1.jsonl (15/10/2026)"
    vals = [("corpus.n_catalogued", len(rows), note + "; mọi văn bản đã lập danh mục"),
            ("corpus.n_catalogued_current", sum(1 for r in rows if r.get("status") == "current"),
             note + "; status = current"),
            ("corpus.n_with_predecessor", sum(1 for r in inc if r.get("supersedes")),
             note + "; văn bản trong kho có điều khoản thay thế văn bản Bộ Y tế cũ"),
            ("corpus.n_partially_amended", sum(1 for r in inc if r.get("partially_amended_by")),
             note + "; văn bản trong kho bị sửa đổi một phần")]
    return [(k, int(v), vi_int(v), n) for k, v, n in vals]


def atoms_keys(root: Path, reg: dict) -> list[tuple]:
    allrow = next(r for r in _csv(root / "results" / "tables" / "conflict_summary.csv")
                  if r["dimension"] == "all" and r["value"] == "all")
    if int(allrow["atoms"]) != int(reg["qc.n_atoms"]["value"]) or int(allrow["conflict"]) != int(reg["qc.n_conflict"]["value"]):
        raise SystemExit("conflict_summary.csv khác qc.n_atoms/qc.n_conflict trong registry")
    note = "mẩu đóng băng atoms_v1 theo trạng thái (results/tables/conflict_summary.csv)"
    return [(f"atoms.n_{c}", int(allrow[c]), vi_int(int(allrow[c])), note + f"; {c}")
            for c in ("concordant", "no_counterpart", "indistinguishable")]


def question_keys(root: Path, fz) -> list[tuple]:
    qs = list(fz.questions.values())
    c = Counter((q.get("format"), q.get("language")) for q in qs)
    if c[("short", "vi")] != c[("short", "en")]:
        raise SystemExit("số câu ngắn VI khác EN")
    edited = sum(1 for q in qs if q.get("language") == "en" and q.get("translation_hand_edited") is True)
    rem = _csv(root / "results" / "tables" / "question_audit_removed.csv")
    amb = sum(1 for r in rem if str(r.get("reason", "")).startswith("ambiguity"))
    note = "bộ câu hỏi đóng băng data/frozen/questions_v1.jsonl"
    rnote = "câu bị gỡ ở kiểm AI bộ câu hỏi (D57; results/tables/question_audit_removed.csv); " + AI_NOTE
    return [("questions.n_translation_edited", edited, vi_int(edited), note + "; câu EN có translation_hand_edited"),
            ("questions.n_removed", len(rem), vi_int(len(rem)), rnote),
            ("questions.n_removed_ambiguity", amb, vi_int(amb), rnote + "; lý do bắt đầu bằng 'ambiguity'")]


def fcur_keys(root: Path) -> list[tuple]:
    rows = {r["measure"]: r for r in _csv(root / "results" / "tables" / "conflict_by_foreign_currency.csv")
            if r["scope"] == "conflict_with_questions"}
    note = ("mẩu xung đột có câu hỏi; cờ hiện hành/loại nguồn của bản ghi nước ngoài (Addendum 4 §11.2; "
            "results/tables/conflict_by_foreign_currency.csv); " + AI_NOTE)
    out = []
    for key, meas in (("n_conflict_q", "n_conflict_atoms"), ("only_superseded", "only_superseded"),
                      ("only_non_guideline", "only_non_guideline"),
                      ("only_superseded_or_non_guideline", "only_superseded_or_non_guideline"),
                      ("remain_drop_both", "recomputed_drop_superseded_and_non_guideline__conflict"),
                      ("remain_current_guideline", "recomputed_current_confirmed_and_guideline_only__conflict")):
        v = int(rows[meas]["n"])
        out.append((f"fcur.{key}", v, vi_int(v), note + f"; {meas}"))
    return out


def cosample_keys(root: Path) -> list[tuple]:
    d = root / "review" / "coauthor_check"
    meta = {p["part"]: p for p in json.loads((d / "sample_meta.json").read_text(encoding="utf-8"))["parts"]}
    A, B, C = _csv(d / "sample_A.csv"), _csv(d / "sample_B.csv"), _csv(d / "sample_C.csv")
    if len(A) != meta["A"]["n"] or len(B) != meta["B"]["n"] or len(C) != meta["C"]["n"]:
        raise SystemExit("cỡ mẫu khác sample_meta.json")
    b_cert = sum(1 for r in B if r.get("stratum") != "random")
    c_strata = Counter(r.get("stratum") for r in C)
    note = ("thiết kế kiểm mẫu bằng người của hai đồng tác giả (sinh viên, không phải bác sĩ), rút bằng mã ngày "
            "18/11/2026 (Addendum 4 Annex A); CHƯA có câu trả lời")
    vals = [("cosample.a_n", len(A), "phần A: mẩu tập H1 đối chiếu ảnh trang PDF"),
            ("cosample.a_docs", len({r["guideline"] for r in A}), "phần A: số văn bản có mẩu trong mẫu"),
            ("cosample.a_families", len({r["conflict_family"] for r in A}), "phần A: số nhóm xung đột trong mẫu"),
            ("cosample.a_both", meta["A"]["both"], "phần A: mẩu giao cho cả hai người"),
            ("cosample.b_n", len(B), "phần B: câu trả lời kiểm bộ chấm gán nhãn mù"),
            ("cosample.b_pool", meta["B"]["pool"], "phần B: tổng câu kiểm bộ chấm giữ riêng"),
            ("cosample.b_certainty", b_cert, "phần B: tầng chắc chắn (nhãn 4, cờ mồi hoặc nhãn 6 của bộ chấm)"),
            ("cosample.b_random", len(B) - b_cert, "phần B: tầng ngẫu nhiên"),
            ("cosample.b_both", meta["B"]["both"], "phần B: câu giao cho cả hai người"),
            ("cosample.c_n", len(C), "phần C: mồi chấm độ hợp lý"),
            ("cosample.c_h1", c_strata.get("ai_plausible", 0), "phần C: mồi tập H1 (AI chấm hợp lý)"),
            ("cosample.c_implausible", len(C) - c_strata.get("ai_plausible", 0), "phần C: mồi AI chấm không hợp lý")]
    dmeta = d / "sample_D_meta.json"
    if dmeta.exists():                      # Part D (added at gate HGM2, 7 December 2026; Annex A §10)
        md = json.loads(dmeta.read_text(encoding="utf-8"))["part"]
        D = _csv(d / "sample_D.csv")
        if len(D) != md["n"]:
            raise SystemExit("cỡ mẫu phần D khác sample_D_meta.json")
        vals += [("cosample.d_n", len(D), "phần D: bản ghi nước ngoài của tập H1 đối chiếu tài liệu gốc"),
                 ("cosample.d_pool", md["pool_records"], "phần D: số bản ghi nước ngoài trong khung (tập H1)"),
                 ("cosample.d_both", md["both"], "phần D: mục giao cho cả hai người")]
    return [(k, int(v), vi_int(v), note + "; " + n) for k, v, n in vals]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="tính và in, không ghi registry")
    a = ap.parse_args(argv)
    fz = load_frozen()
    reg = json.loads((ROOT / "results" / "numbers.json").read_text(encoding="utf-8"))
    keys: list[tuple] = []
    keys += decoy_keys(fz)
    keys += runplan_keys(ROOT)
    keys += qcab_keys(ROOT)
    keys += grader_keys(ROOT, fz)
    keys += corpus_keys(ROOT)
    keys += atoms_keys(ROOT, reg)
    keys += question_keys(ROOT, fz)
    keys += fcur_keys(ROOT)
    keys += cosample_keys(ROOT)
    names = [k[0] for k in keys]
    dup = sorted({k for k in names if names.count(k) > 1})
    if dup:
        raise SystemExit(f"khóa trùng: {dup}")
    foreign = [k for k in names if k in reg and not str(reg[k].get("source", "")).endswith("manuscript_keys_m2.py")]
    if foreign:
        raise SystemExit(f"khóa đã do mã khác ghi, không ghi đè: {foreign}")
    for k in keys:
        print(f"{k[0]:42s} {k[2]}")
    print(f"{len(keys)} khóa")
    if a.dry_run:
        return 0
    from vnsoc.numbers import put

    for k, v, d, note in keys:                       # every value computed above; the puts run back to back
        put(k, v, d, note)
    after = json.loads((ROOT / "results" / "numbers.json").read_text(encoding="utf-8"))
    lost = [k for k in names if k not in after]
    print(f"đã ghi {len(keys) - len(lost)}/{len(keys)} khóa vào results/numbers.json"
          + (f"; THIẾU sau khi ghi (ghi đồng thời?): {lost}" if lost else ""))
    return 1 if lost else 0


if __name__ == "__main__":
    sys.exit(main())
