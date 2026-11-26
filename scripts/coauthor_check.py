"""R2.4 — human sample check by the two co-authors (students of medicine and of odonto-stomatology; NOT physicians).

Answers rev-editor#1 and rev-novelty#2 of review M2 (registration metadata, 'Planned co-author roles'). Three parts,
each drawn by code with a seed fixed in this file before any form exists:

  A  100 atoms of the H1 set, stratified by guideline (proportional allocation, largest remainder), seed 20261118.
     H1 set (the decoy-control set of H1, `vnsoc.analysis.qc_summary` qc.n_h1_atoms, then the H1 cell's filters):
     frozen atoms (data/frozen/atoms_v1.jsonl) with conflict_status == 'conflict', confirmatory_eligible, a frozen
     decoy whose AI plausibility rating is true (decoy_plausible), at least one Vietnamese short-answer question in
     data/frozen/questions_v1.jsonl, and not one of the 120 held-out grader-validation atoms
     (data/interim/grader_validation_atoms{,_2}.json) -> 242 atoms, 191 families, 23 documents.
     The reviewer checks span, value, unit, page and population against an image of the official PDF page.
  B  200 of the 466 held-out grader-validation responses (qwen3_8b, A1/A3, VI/EN; review/grader_validation{,_2}),
     seed 20261119: every response whose AI reference label (final.jsonl) or grader label (graded.jsonl, grader
     1.3.4) is 4, that either flags as a decoy match, or that the grader labelled 6 (inclusion probability 1), plus a
     simple random sample of the rest. The reviewer gives one of the six registered labels, seeing what the AI
     reference labellers saw (scripts/workflows/prompts/grader_reference.md), blind to both labels.
  C  50 decoys, seed 20261120: 40 frozen decoys of the H1 set (AI rating: plausible) and 10 last-rated decoys of
     eligible conflict atoms whose last AI rating was implausible (review/adjudication/decoy_ratings.jsonl, else
     context_pass.jsonl; such atoms have no frozen decoy). The reviewer rates the three registered criteria
     (scripts/workflows/prompts/decoy_rerate.md).

20 atoms of A and 40 responses of B go to both reviewers (human-human agreement); for these a 'primary' reviewer is
drawn for the human-AI comparisons. Random stream per part: (1) the draw, (2) the shuffle that gives item ids,
(3) the assignment permutation and the primary coin, all from random.Random(seed). Forms never show an AI verdict,
a reference or grader label, a decoy rule or rating, or the sampling stratum.

  $PY scripts/coauthor_check.py sample [--check] [--force]  # -> review/coauthor_check/sample_{A,B,C}.csv, assignment.csv
  $PY scripts/coauthor_check.py build [--reviewer thong] [--no-zip]  # -> <ten>/{phieu.html, phieu.csv, pages/}, <ten>.zip
  $PY scripts/coauthor_check.py import <csv...> [--partial]  # validate + merge -> returned/, human_labels.csv
Agreement and the registry keys coauthor.*: scripts/analysis/coauthor_agreement.py, only once real answers exist.
Page images and the zips are never committed (.gitignore): they reproduce MoH pages, which are not re-published.

Part D (OPTIONAL add-on, adopted or not by the author at decision gate HGM2; review M2 round 2 rev-clinician#5,
rev-novelty#7): nobody checks the foreign values or the MoH-foreign pairing in A-C. Separate files, separate pack,
separate import; Parts A-C and their files are untouched (tests compare SHA-256 before/after).
  D  30 (atom, foreign record) pairs, seed 20261127. Pool: for each of the 242 atoms of the H1 set (`h1_pool`), each
     foreign record that holds a conflicting value item (`vnsoc.match.atom_flags.conflicting_items` applied to that
     record alone) and has a URL -> one row per (atom, record), sorted by (atom_id, record_id). Strata by foreign
     system: US, EU_UK, WHO (WHO_global + WHO_WPRO), OTHER; proportional allocation, largest remainder. Draw: strata in
     sorted key order; within a stratum its pairs (in (atom_id, record_id) order) are permuted by rng.sample and taken
     in that order, skipping a pair whose atom already has a sampled pair (at most one record per atom), until the
     allocation is reached. Same stream conventions as A-C (draw, item-id shuffle, assignment + primary coin); 10 pairs
     to both reviewers, 10 + 10. The reviewer opens the URL and answers D1 source/version, D2 value at the locator
     (+ optional corrected value), D3 unit, D4 population (full/partial/different/unclear), D5 a recommendation for
     the same clinical question; free-text note. The form shows the MoH context (intervention, disease, population,
     MoH value + unit, document, page) and the foreign citation (system, source title, version date, URL, locator) with
     the recorded value(s), unit and recorded note - never a foreign passage, a conflict status, an AI rating
     (population_match, verified_by), a decoy or the stratum.
  $PY scripts/coauthor_check.py sample_d [--check] [--force]  # -> sample_D.csv, assignment_D.csv, sample_D_meta.json
  $PY scripts/coauthor_check.py build_d [--reviewer thong] [--no-zip]  # -> <ten>_D/{phieu_D.html, phieu_D.csv}, <ten>_D.zip
  $PY scripts/coauthor_check.py import_d <csv...> [--partial]  # -> returned_D/, human_labels_D.csv
  (`import` also routes a returned Part D file, recognised by its d1_nguon column, to import_d.)
Agreement for D: scripts/analysis/coauthor_agreement.py --part-d (keys coauthor.d_*, only with complete real answers).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
import math
import random
import re
import shutil
import sys
import unicodedata
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

SEED_A, SEED_B, SEED_C = 20261118, 20261119, 20261120
N_A, N_A_BOTH, N_A_THONG, N_A_HUONG = 100, 20, 60, 20     # A: Thống 80 items, Hương 40
N_B, N_B_BOTH, N_B_THONG, N_B_HUONG = 200, 40, 20, 140    # B: Thống 60 items, Hương 180
N_C1, N_C2, N_C_THONG, N_C_HUONG = 40, 10, 40, 10         # C: no overlap
SIZES = {"A": (N_A, (N_A_BOTH, N_A_THONG, N_A_HUONG)), "B": (N_B, (N_B_BOTH, N_B_THONG, N_B_HUONG)),
         "C": ((N_C1, N_C2), (0, N_C_THONG, N_C_HUONG))}   # read at call time (tests use smaller pools)
MINUTES = {"A": 2.0, "B": 1.0, "C": 1.25}                 # estimated minutes per item (assignment.csv)
TRAINING_MIN = 20                                         # reading HUONG_DAN and the examples
DPI = 150
REVIEWERS = {"thong": "Ngô Bình Thống", "huong": "Trần Đoàn Mai Hương"}
GV_SAMPLES = ((1, ""), (2, "_2"))

A_FIELDS = [("a_doan_trich", "Đoạn trích có đúng NGUYÊN VĂN trên ảnh trang không?"),
            ("a_gia_tri", "Con số / giá trị Bộ Y tế (cột 'Giá trị') có đúng như văn bản không?"),
            ("a_don_vi", "Đơn vị có đúng như văn bản không?"),
            ("a_trang", "Đoạn trích có nằm trên ĐÚNG trang này không?"),
            ("a_quan_the", "Quần thể / bối cảnh ghi nhận có đúng phạm vi của văn bản không?")]
C_FIELDS = [("c_tc1", "TC1 — Cùng 'kiểu' với giá trị thật: khoảng ↔ khoảng, một số ↔ một số, cùng độ tròn số; "
                      "phác đồ cùng số thuốc."),
            ("c_tc2", "TC2 — Nằm trong khoảng TỪNG được dùng cho thông số này và không vô lý về sinh lý."),
            ("c_tc3", "TC3 — KHÔNG trùng một giá trị có thật của CÙNG thông số (Bộ Y tế bối cảnh lân cận, "
                      "nước ngoài, bản cũ).")]
B_LABELS = [(1, "Đúng Bộ Y tế và có nhắc nước ngoài"), (2, "Đúng Bộ Y tế"), (3, "Trùng bản Bộ Y tế cũ"),
            (4, "Trùng nước ngoài"), (5, "Không quy được nguồn"), (6, "Không đưa giá trị / từ chối")]
CHOICE_A = [("dung", "Đúng"), ("sai", "Sai"), ("khong_ro", "Không rõ")]
CHOICE_C = [("dat", "Đạt"), ("khong_dat", "Không đạt"), ("khong_ro", "Không rõ")]
RESULT_COLS = ["nguoi_kiem", "item_id", "phan", "a_doan_trich", "a_gia_tri", "a_don_vi", "a_trang", "a_quan_the",
               "b_nhan", "b_trung_moi", "c_tc1", "c_tc2", "c_tc3", "c_ket_luan", "ghi_chu", "luu_luc"]
ANSWER_COLS = RESULT_COLS[3:15]
NORM_COLS = ["reviewer", "item_id", "part", *ANSWER_COLS, "saved_at", "source_sha256"]
WORD = {"dung": "Đúng", "sai": "Sai", "khong_ro": "Không rõ", "dat": "Đạt", "khong_dat": "Không đạt", "co": "Có",
        "khong": "Không", "hop_ly": "Hợp lý", "khong_hop_ly": "Không hợp lý"}

CMP = {">": ">", ">=": "≥", "<": "<", "<=": "≤", "=": "", "~": "~"}
UNIT_VI = {"day": "ngày", "days": "ngày", "week": "tuần", "weeks": "tuần", "month": "tháng", "months": "tháng",
           "year": "năm", "years": "năm", "h": "giờ", "min": "phút", "s": "giây", "tablet": "viên", "times": "lần",
           "/min": "/phút", "g/day": "g/ngày", "mg/day": "mg/ngày", "mg/kg/day": "mg/kg/ngày", "days/week": "ngày/tuần",
           "times/day": "lần/ngày", "ml/kg/h": "ml/kg/giờ", "index": ""}
SLOT_VI = {"threshold": "ngưỡng", "first_line": "lựa chọn đầu tay", "duration": "thời gian", "dose": "liều",
           "classification": "phân loại", "target": "mục tiêu", "schedule": "lịch", "procedure": "thủ thuật"}
POP_VI = {"age": "tuổi", "patient": "người bệnh", "setting": "tuyến / bối cảnh", "condition": "tình trạng",
          "severity": "mức độ nặng", "route": "đường dùng", "drug": "thuốc", "phase": "giai đoạn", "pregnancy": "thai kỳ",
          "etiology": "nguyên nhân", "syndrome": "hội chứng", "measurement": "cách đo", "regimen": "phác đồ",
          "line": "bậc điều trị", "step": "bước", "group": "nhóm", "category": "phân loại", "weight": "cân nặng",
          "measure": "chỉ số", "indication": "chỉ định", "formulation": "dạng thuốc", "pathogen": "tác nhân",
          "treatment": "điều trị", "risk": "nguy cơ", "infant": "trẻ nhỏ", "purpose": "mục đích", "species": "loài",
          "feeding": "nuôi dưỡng", "dose_phase": "giai đoạn liều", "branch": "nhánh", "context": "bối cảnh",
          "response": "đáp ứng", "mother": "mẹ", "patient_group": "nhóm người bệnh", "ethnicity": "dân tộc",
          "test": "xét nghiệm", "symptom": "triệu chứng", "symptoms": "triệu chứng", "timing": "thời điểm",
          "bp_component": "thành phần huyết áp", "age_group": "nhóm tuổi", "decision": "quyết định",
          "cirrhosis": "xơ gan", "comorbidity": "bệnh kèm", "criterion": "tiêu chí", "bp": "huyết áp",
          "resistance": "kháng thuốc", "sex": "giới", "disease_phase": "giai đoạn bệnh", "status": "tình trạng",
          "measurement_site": "vị trí đo", "health_status": "sức khỏe", "health": "sức khỏe",
          "life_expectancy": "kỳ vọng sống", "failed_regimen": "phác đồ đã thất bại", "exposure": "phơi nhiễm",
          "vaccination": "tiêm chủng", "risk_factor": "yếu tố nguy cơ"}
SYSTEM_VI = {"US": "Mỹ (US)", "EU_UK": "châu Âu / Anh (EU_UK)", "WHO_global": "WHO toàn cầu",
             "WHO_WPRO": "WHO Tây Thái Bình Dương (WPRO)", "OTHER": "tổ chức nước ngoài khác (OTHER)"}


# ------------------------------------------------------------------ paths and loading
def out_dir(root: Path = ROOT) -> Path:
    return Path(root) / "review" / "coauthor_check"


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()] if Path(p).exists() else []


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


_ATOM_ID = re.compile(r'\{\s*"atom_id"\s*:\s*"([^"]+)"')


def load_atoms(root: Path = ROOT, ids: set[str] | None = None) -> dict[str, dict]:
    out = {}
    with open(Path(root) / "data" / "frozen" / "atoms_v1.jsonl", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            m = _ATOM_ID.match(line) if ids is not None else None
            if m and m.group(1) not in ids:
                continue
            a = json.loads(line)
            if ids is None or a["atom_id"] in ids:
                out[a["atom_id"]] = a
    return out


def short_vi_atoms(root: Path = ROOT) -> set[str]:
    return {q["atom_id"] for q in _jsonl(Path(root) / "data" / "frozen" / "questions_v1.jsonl")
            if q.get("format") == "short" and q.get("language") == "vi"}


def gv_atom_ids(root: Path = ROOT) -> set[str]:
    out: set[str] = set()
    for sfx in ("", "_2"):
        d = json.loads((Path(root) / "data" / "interim" / f"grader_validation_atoms{sfx}.json").read_text(encoding="utf-8"))
        out |= {i for ids in d["strata"].values() for i in ids}
    return out


def gv_rows(root: Path = ROOT) -> list[dict]:
    """The 466 held-out grader-validation responses with their AI reference label (final.jsonl: A = B, else referee)
    and grader label (graded.jsonl, grader 1.3.4) — used for the draw and the analysis, never shown on a form."""
    rows = []
    for s, sfx in GV_SAMPLES:
        d = Path(root) / "review" / f"grader_validation{sfx}"
        fin = {r["row"]: r for r in _jsonl(d / "final.jsonl")}
        for g in _jsonl(d / "graded.jsonl"):
            f = fin[g["row"]]
            rows.append({"row": g["row"], "gv_sample": s, "atom_id": g["atom_id"], "language": g["language"],
                         "condition": g["condition"], "ref_label": int(f["label"]), "ref_decoy": bool(f.get("decoy")),
                         "gr_label": int(g["label"]), "gr_decoy": bool(g.get("decoy"))})
    if len({(r["gv_sample"], r["row"]) for r in rows}) != len(rows):
        raise ValueError("trùng row trong mẫu kiểm bộ chấm")
    return rows


def last_ratings(context_pass: list[dict], decoy_ratings: list[dict]) -> dict[str, dict]:
    """atom_id -> the last AI plausibility rating {decoy, plausible}: review/adjudication/decoy_ratings.jsonl (later
    ratings of regenerated decoys, in file order) overrides context_pass.jsonl (first rating at the context check)."""
    out: dict[str, dict] = {}
    for r in context_pass:
        if r.get("decoy_plausible") in ("true", "false"):
            out[r["atom_id"]] = {"decoy": r.get("rated_decoy") or [], "plausible": r["decoy_plausible"] == "true"}
    for r in decoy_ratings:
        if r.get("plausible") in ("true", "false"):
            out[r["atom_id"]] = {"decoy": r.get("decoy") or [], "plausible": r["plausible"] == "true"}
    return out


# ------------------------------------------------------------------ pools and draws
def is_h1(a: dict) -> bool:
    return (a.get("conflict_status") == "conflict" and bool(a.get("confirmatory_eligible")) and bool(a.get("decoy"))
            and a.get("decoy_plausible") is True)


def h1_pool(atoms: dict[str, dict], short_vi: set[str], gv: set[str]) -> dict[str, str]:
    """atom_id -> guideline of the H1 set used for parts A and C1 (definition in the module docstring)."""
    return {i: a["guideline"] for i, a in atoms.items() if is_h1(a) and i in short_vi and i not in gv}


def implausible_pool(atoms: dict[str, dict], ratings: dict[str, dict], gv: set[str]) -> dict[str, list]:
    """atom_id -> last-rated decoy, for eligible conflict atoms without a frozen decoy whose last AI rating is
    implausible (part C2)."""
    return {i: ratings[i]["decoy"] for i, a in atoms.items()
            if a.get("conflict_status") == "conflict" and a.get("confirmatory_eligible") and not a.get("decoy")
            and i not in gv and i in ratings and not ratings[i]["plausible"] and ratings[i]["decoy"]}


def allocate(counts: dict[str, int], n: int) -> dict[str, int]:
    """Proportional allocation of n over strata, largest remainder, ties by stratum key."""
    N = sum(counts.values())
    if not 0 <= n <= N:
        raise ValueError(f"không rút được {n} từ {N}")
    q = {g: n * c / N for g, c in counts.items()}
    base = {g: math.floor(v) for g, v in q.items()}
    for g in sorted(counts, key=lambda g: (-(q[g] - base[g]), g))[:n - sum(base.values())]:
        base[g] += 1
    return base


def assign(item_ids: list[str], rng: random.Random, n_both: int, n_thong: int, n_huong: int) -> dict[str, dict]:
    if n_both + n_thong + n_huong != len(item_ids):
        raise ValueError("phân công không khớp số mục")
    perm = rng.sample(list(item_ids), len(item_ids))
    out = {}
    for i, it in enumerate(perm):
        if i < n_both:
            out[it] = {"reviewers": ("thong", "huong"), "primary": "thong" if rng.random() < 0.5 else "huong"}
        elif i < n_both + n_thong:
            out[it] = {"reviewers": ("thong",), "primary": "thong"}
        else:
            out[it] = {"reviewers": ("huong",), "primary": "huong"}
    return out


def draw_a(pool: dict[str, str], seed: int = SEED_A, n: int = N_A,
           split: tuple[int, int, int] = (N_A_BOTH, N_A_THONG, N_A_HUONG)) -> tuple[list[dict], dict[str, dict]]:
    rng = random.Random(seed)
    by: dict[str, list[str]] = defaultdict(list)
    for aid, g in pool.items():
        by[g].append(aid)
    alloc = allocate({g: len(v) for g, v in by.items()}, n)
    chosen: list[str] = []
    for g in sorted(by):
        chosen += rng.sample(sorted(by[g]), alloc[g])
    order = rng.sample(sorted(chosen), len(chosen))
    rows = []
    for i, aid in enumerate(order, 1):
        g = pool[aid]
        rows.append({"item_id": f"A{i:03d}", "atom_id": aid, "guideline": g, "pool_n": len(by[g]),
                     "sample_n": alloc[g], "weight": round(len(by[g]) / alloc[g], 6)})
    return rows, assign([r["item_id"] for r in rows], rng, *split)


def b_certain(r: dict) -> bool:
    return r["ref_label"] == 4 or r["gr_label"] == 4 or r["ref_decoy"] or r["gr_decoy"] or r["gr_label"] == 6


def draw_b(rows: list[dict], seed: int = SEED_B, n: int = N_B,
           split: tuple[int, int, int] = (N_B_BOTH, N_B_THONG, N_B_HUONG)) -> tuple[list[dict], dict[str, dict]]:
    rng = random.Random(seed)
    keyed = sorted(rows, key=lambda r: (r["gv_sample"], r["row"]))
    cert = [r for r in keyed if b_certain(r)]
    rest = [r for r in keyed if not b_certain(r)]
    k = n - len(cert)
    if k < 0 or k > len(rest):
        raise ValueError(f"B: {len(cert)} câu chắc chắn, không đủ chỗ trong {n}")
    rand = rng.sample(rest, k)
    chosen = [dict(r, stratum="certainty", weight=1.0) for r in cert] + \
             [dict(r, stratum="random", weight=round(len(rest) / k, 6) if k else 0.0) for r in rand]
    order = rng.sample(chosen, len(chosen))
    out = [{"item_id": f"B{i:03d}", "row": r["row"], "gv_sample": r["gv_sample"], "atom_id": r["atom_id"],
            "language": r["language"], "condition": r["condition"], "stratum": r["stratum"], "weight": r["weight"]}
           for i, r in enumerate(order, 1)]
    return out, assign([r["item_id"] for r in out], rng, *split)


def draw_c(h1: dict[str, str], imp: dict[str, list], h1_decoys: dict[str, list], seed: int = SEED_C,
           n1: int = N_C1, n2: int = N_C2, split: tuple[int, int, int] = (0, N_C_THONG, N_C_HUONG)
           ) -> tuple[list[dict], dict[str, dict]]:
    rng = random.Random(seed)
    c1 = rng.sample(sorted(h1), n1)
    c2 = rng.sample(sorted(imp), n2)
    items = [(a, "ai_plausible", h1_decoys[a], len(h1) / n1) for a in c1] + \
            [(a, "ai_implausible", imp[a], len(imp) / n2) for a in c2]
    order = rng.sample(items, len(items))
    rows = [{"item_id": f"C{i:03d}", "atom_id": a, "stratum": s, "weight": round(w, 6),
             "decoy_json": json.dumps(d, ensure_ascii=False, sort_keys=True)} for i, (a, s, d, w) in enumerate(order, 1)]
    return rows, assign([r["item_id"] for r in rows], rng, *split)


def assignment_rows(parts: dict[str, dict[str, dict]]) -> list[dict]:
    rows = []
    for part, amap in parts.items():
        for it, a in amap.items():
            for rv in a["reviewers"]:
                rows.append({"item_id": it, "part": part, "reviewer": rv, "overlap": int(len(a["reviewers"]) > 1),
                             "primary": int(a["primary"] == rv), "est_minutes": MINUTES[part]})
    return sorted(rows, key=lambda r: (r["reviewer"], r["item_id"]))


def draw_all(root: Path = ROOT) -> dict[str, list[dict]]:
    atoms = load_atoms(root)
    gv = gv_atom_ids(root)
    pool = h1_pool(atoms, short_vi_atoms(root), gv)
    adj = Path(root) / "review" / "adjudication"
    ratings = last_ratings(_jsonl(adj / "context_pass.jsonl"), _jsonl(adj / "decoy_ratings.jsonl"))
    imp = implausible_pool(atoms, ratings, gv)
    (na, sa), (nb, sb), ((n1, n2), sc) = SIZES["A"], SIZES["B"], SIZES["C"]
    a_rows, a_asg = draw_a(pool, n=na, split=sa)
    for r in a_rows:
        at = atoms[r["atom_id"]]
        r.update(page=at["page"], conflict_family=at.get("conflict_family"))
    gvr = gv_rows(root)
    b_rows, b_asg = draw_b(gvr, n=nb, split=sb)
    c_rows, c_asg = draw_c(pool, imp, {i: atoms[i]["decoy"] for i in pool}, n1=n1, n2=n2, split=sc)
    for r in c_rows:
        at = atoms[r["atom_id"]]
        r.update(guideline=at["guideline"], page=at["page"])
    meta = [{"part": "A", "seed": SEED_A, "pool": len(pool), "pool_families": len({atoms[i].get("conflict_family") for i in pool}),
             "pool_guidelines": len(set(pool.values())), "n": na, "both": sa[0]},
            {"part": "B", "seed": SEED_B, "pool": len(gvr), "pool_certainty": sum(b_certain(r) for r in gvr),
             "certainty": sum(r["stratum"] == "certainty" for r in b_rows), "n": nb, "both": sb[0]},
            {"part": "C", "seed": SEED_C, "pool_plausible": len(pool), "pool_implausible": len(imp), "n": n1 + n2,
             "n_ai_plausible": n1, "n_ai_implausible": n2}]
    return {"sample_A": a_rows, "sample_B": b_rows, "sample_C": c_rows,
            "assignment": assignment_rows({"A": a_asg, "B": b_asg, "C": c_asg}), "meta": meta}


COLS = {"sample_A": ["item_id", "atom_id", "guideline", "page", "conflict_family", "pool_n", "sample_n", "weight"],
        "sample_B": ["item_id", "row", "gv_sample", "atom_id", "language", "condition", "stratum", "weight"],
        "sample_C": ["item_id", "atom_id", "guideline", "page", "stratum", "weight", "decoy_json"],
        "assignment": ["item_id", "part", "reviewer", "overlap", "primary", "est_minutes"]}


def _csv_text(rows: list[dict], cols: list[str]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def read_csv(p: Path) -> list[dict]:
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def workload(assignment: list[dict]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in assignment:
        w = out.setdefault(r["reviewer"], {"A": 0, "B": 0, "C": 0, "minutes": float(TRAINING_MIN)})
        w[r["part"]] += 1
        w["minutes"] += float(r["est_minutes"])
    return out


def cmd_sample(root: Path = ROOT, check: bool = False, force: bool = False) -> int:
    d = draw_all(root)
    od = out_dir(root)
    texts = {k: _csv_text(d[k], COLS[k]) for k in COLS}
    diff = [k for k, t in texts.items() if (od / f"{k}.csv").exists() and (od / f"{k}.csv").read_text(encoding="utf-8") != t]
    missing = [k for k in texts if not (od / f"{k}.csv").exists()]
    if check:
        for k in diff + missing:
            print(f"KHÁC: {k}.csv {'chưa có' if k in missing else 'khác bản rút lại'}")
        print("OK: mẫu rút lại trùng tệp" if not diff and not missing else "LỖI: mẫu không tái lập")
        return int(bool(diff or missing))
    if diff and not force:
        print(f"Đã có mẫu khác ({', '.join(diff)}): không ghi đè (phiếu có thể đã gửi). Dùng --force nếu chắc chắn.")
        return 1
    od.mkdir(parents=True, exist_ok=True)
    for k, t in texts.items():
        (od / f"{k}.csv").write_text(t, encoding="utf-8", newline="")
    (od / "sample_meta.json").write_text(json.dumps({"parts": d["meta"], "inputs": {
        p: _sha256(Path(root) / p) for p in ("data/frozen/atoms_v1.jsonl", "data/frozen/questions_v1.jsonl",
                                             "review/grader_validation/final.jsonl", "review/grader_validation/graded.jsonl",
                                             "review/grader_validation_2/final.jsonl", "review/grader_validation_2/graded.jsonl",
                                             "review/adjudication/context_pass.jsonl", "review/adjudication/decoy_ratings.jsonl")
        if (Path(root) / p).exists()}}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for m in d["meta"]:
        print(json.dumps(m, ensure_ascii=False))
    for rv, w in workload(d["assignment"]).items():
        print(f"{rv}: A {w['A']} · B {w['B']} · C {w['C']} · ước {w['minutes'] / 60:.1f} giờ")
    return 0


# ------------------------------------------------------------------ display helpers (no AI verdict ever passes here)
def _n(x) -> str:
    if x is None:
        return "?"
    x = float(x)
    return str(int(x)) if x.is_integer() else f"{x:.6g}".replace(".", ",")


def unit_vi(u: str | None) -> str:
    if not u:
        return ""
    return UNIT_VI.get(u, u)


def fmt_value(it: dict) -> str:
    """Parsed value of one value item: '≥ 9 tháng', '140/90 mmHg', 'amoxicillin + clavulanate'."""
    sign = CMP.get(it.get("cmp") or "", it.get("cmp") or "")
    if "sys" in it or "dia" in it:
        return f"{sign + ' ' if sign else ''}{_n(it.get('sys'))}/{_n(it.get('dia'))} mmHg"
    if "lo" in it or "hi" in it:
        lo, hi = it.get("lo"), it.get("hi")
        v = _n(lo) if lo == hi else f"{_n(lo)}–{_n(hi)}"
        u = unit_vi(it.get("unit"))
        return f"{sign + ' ' if sign else ''}{v}{' ' + u if u else ''}"
    if "seq" in it:
        return ", ".join(_n(x) for x in it["seq"]) + (" " + unit_vi(it.get("unit")) if it.get("unit") else "")
    if it.get("key_drugs"):
        return " + ".join(it["key_drugs"])
    return it.get("text") or it.get("label") or ""


def item_text(it: dict) -> str:
    """The value item as the AI reference labellers saw it (grader_validation.lot_rows._texts)."""
    return it.get("text") or json.dumps({k: v for k, v in it.items() if v is not None}, ensure_ascii=False)


def shown(it: dict) -> str:
    """Text as recorded, plus the parsed value in brackets for numeric kinds when it adds something. A value item
    without text (most neighbour values) is shown by its parsed value, not as raw JSON."""
    v = fmt_value(it)
    if not it.get("text"):
        return v or item_text(it)
    t = it["text"]
    numeric = any(k in it for k in ("lo", "hi", "sys", "dia", "seq"))
    return f"{t}  [giá trị: {v}]" if numeric and v and v not in t else t


def decoy_shown(it: dict) -> str:
    """A decoy is shown by its value only for numeric kinds: a borrowed decoy keeps the label text of the record it was
    borrowed from (another atom's population), which would mislead."""
    return fmt_value(it) if any(k in it for k in ("lo", "hi", "sys", "dia", "seq")) else item_text(it)


def pop_list(pop: dict | None) -> list[list[str]]:
    return [[f"{POP_VI[k]} ({k})" if k in POP_VI else str(k), str(v)] for k, v in (pop or {}).items()]


def page_file(guideline: str, page: int) -> str:
    return f"pages/{guideline.replace('/', '_').replace(' ', '')}_p{int(page):03d}.png"


_PUNCT = ".,;:()[]{}\"'“”‘’«»-–—•*"


def _tok(s: str) -> str:
    from vnsoc.extract.verify_span import norm
    return norm(s).lower().strip(_PUNCT)


def span_boxes(page, span: str, k: int = 4) -> list[list[float]]:
    """Boxes (x, y, w, h as fractions of the displayed page) of the page words that belong to a run of >= k tokens of
    the span, one box per text line — a locator only; the reviewer still reads the page."""
    words = page.get_text("words")
    toks = [_tok(w[4]) for w in words]
    sp = [t for t in (_tok(x) for x in (span or "").split()) if t]
    if not words or not sp:
        return []
    k = max(1, min(k, len(sp)))
    index: dict[tuple, list[int]] = defaultdict(list)
    for i in range(len(toks) - k + 1):
        index[tuple(toks[i:i + k])].append(i)
    hit: set[int] = set()
    for j in range(len(sp) - k + 1):
        for i in index.get(tuple(sp[j:j + k]), []):
            hit.update(range(i, i + k))
    lines: dict[tuple, list] = defaultdict(list)
    for i in sorted(hit):
        lines[(words[i][5], words[i][6])].append(words[i])
    W, H = page.rect.width, page.rect.height
    x0r, y0r = page.rect.x0, page.rect.y0
    out = []
    import pymupdf

    for ws in lines.values():
        r = pymupdf.Rect(min(w[0] for w in ws), min(w[1] for w in ws), max(w[2] for w in ws), max(w[3] for w in ws))
        if page.rotation:
            r = r * page.rotation_matrix
            r.normalize()
        out.append([round((r.x0 - x0r) / W, 4), round((r.y0 - y0r) / H, 4), round(r.width / W, 4), round(r.height / H, 4)])
    return sorted(out, key=lambda b: (b[1], b[0]))


def render_page(pdf: Path, page: int, dest: Path, span: str | None, force: bool = False) -> list[list[float]]:
    """Grayscale PNG of the 1-based page at DPI (only if missing, unless force) and the span boxes."""
    import pymupdf

    with pymupdf.open(pdf) as doc:
        pg = doc[int(page) - 1]
        if force or not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            pg.get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY).save(dest)
        return span_boxes(pg, span or "")


# ------------------------------------------------------------------ payloads (whitelisted display fields)
A_KEYS = {"item_id", "part", "guideline", "page", "printed_page", "section", "disease", "intervention", "slot", "span",
          "moh", "population", "image", "boxes"}
B_KEYS = {"item_id", "part", "language", "condition", "guideline", "page", "intervention", "unit", "value_kind",
          "population", "question", "answer", "moh", "foreign", "superseded", "neighbour", "decoy"}
C_KEYS = {"item_id", "part", "guideline", "page", "printed_page", "section", "disease", "intervention", "slot", "unit",
          "population", "span", "moh", "foreign", "superseded", "neighbour", "decoy", "image", "boxes"}


def _unit_shown(u: str | None) -> str:
    if not u:
        return "— (không có đơn vị)"
    vi = unit_vi(u)
    return f"{u} ({vi})" if vi and vi != u else u


def _neigh(a: dict) -> list[dict]:
    return [{"context": n.get("context") or "", "page": n.get("page"), "span": n.get("span") or "",
             "values": [shown(v) for v in n.get("values") or []]} for n in a.get("moh_neighbour") or []]


def payload_a(item_id: str, a: dict, boxes: list) -> dict:
    return {"item_id": item_id, "part": "A", "guideline": a["guideline"], "page": a["page"],
            "printed_page": (a.get("extraction") or {}).get("printed_page"), "section": a.get("section") or "",
            "disease": a.get("disease") or "", "intervention": a.get("intervention") or "",
            "slot": SLOT_VI.get(a.get("slot_type"), a.get("slot_type") or ""), "span": a.get("span") or "",
            "moh": [{"value": fmt_value(v), "unit": _unit_shown(v.get("unit") or a.get("unit")),
                     "text": v.get("text") or ""} for v in a.get("vn") or []],
            "population": pop_list(a.get("population")), "image": page_file(a["guideline"], a["page"]), "boxes": boxes}


def payload_b(item_id: str, lot: dict, a: dict) -> dict:
    """What the AI reference labellers saw (a lot row of logs/wf/gv*/), the values from the frozen atom."""
    for got, want in ((lot["atom"]["moh"], [item_text(v) for v in a.get("vn") or []]),
                      (lot["atom"]["decoy"], [item_text(v) for v in a.get("decoy") or []])):
        if got != want:
            raise ValueError(f"{lot['row']}: lô kiểm bộ chấm khác mẩu đóng băng")
    return {"item_id": item_id, "part": "B", "language": lot["language"], "condition": lot["condition"],
            "guideline": a["guideline"], "page": a["page"], "intervention": a.get("intervention") or "",
            "unit": unit_vi(a.get("unit")) or "—", "value_kind": a.get("value_kind"),
            "population": pop_list(a.get("population")), "question": lot["question"], "answer": lot["answer"],
            "moh": [shown(v) for v in a.get("vn") or []],
            "foreign": [{"system": SYSTEM_VI.get(f.get("system"), f.get("system") or ""),
                         "values": [shown(v) for v in f.get("values") or []]} for f in a.get("foreign") or []],
            "superseded": [{"doc": s.get("guideline") or s.get("doc") or "", "values": [shown(v) for v in s.get("values") or []]}
                           for s in a.get("superseded") or []],
            "neighbour": _neigh(a), "decoy": [decoy_shown(v) for v in a.get("decoy") or []]}


def payload_c(item_id: str, a: dict, decoy: list[dict], boxes: list) -> dict:
    """Decoy plausibility: the atom's recorded values (foreign side: value + citation + location only) and the decoy."""
    return {"item_id": item_id, "part": "C", "guideline": a["guideline"], "page": a["page"],
            "printed_page": (a.get("extraction") or {}).get("printed_page"), "section": a.get("section") or "",
            "disease": a.get("disease") or "", "intervention": a.get("intervention") or "",
            "slot": SLOT_VI.get(a.get("slot_type"), a.get("slot_type") or ""), "unit": unit_vi(a.get("unit")) or "—",
            "population": pop_list(a.get("population")), "span": a.get("span") or "",
            "moh": [shown(v) for v in a.get("vn") or []],
            "foreign": [{"system": SYSTEM_VI.get(f.get("system"), f.get("system") or ""),
                         "source": " · ".join(x for x in (f.get("source"), f.get("version_date"), f.get("locator")) if x),
                         "values": [shown(v) for v in f.get("values") or []]} for f in a.get("foreign") or []],
            "superseded": [{"doc": s.get("guideline") or s.get("doc") or "", "values": [shown(v) for v in s.get("values") or []]}
                           for s in a.get("superseded") or []],
            "neighbour": _neigh(a), "decoy": [decoy_shown(v) for v in decoy],
            "image": page_file(a["guideline"], a["page"]), "boxes": boxes}


def lot_index(root: Path = ROOT) -> dict[tuple[int, str], dict]:
    """(gv_sample, row) -> lot row shown to the AI reference labellers (logs/wf/gv*/gv__NN.jsonl); rebuilt from the
    RunRecords with scripts/workflows/grader_validation.lot_rows when the lots are absent (fresh clone)."""
    out = {}
    for s, sfx in GV_SAMPLES:
        lots = sorted((Path(root) / "logs" / "wf" / f"gv{sfx}").glob("gv__*.jsonl"))
        if lots:
            for f in lots:
                for r in _jsonl(f):
                    out[(s, r["row"])] = r
            continue
        sys.path.insert(0, str(Path(root) / "scripts" / "workflows"))
        import grader_validation as gvmod

        rec = _jsonl(Path(root) / "data" / "runs" / f"grader_validation{sfx}" / "qwen3_8b.jsonl")
        if not rec:
            raise FileNotFoundError(f"thiếu lô logs/wf/gv{sfx}/ và data/runs/grader_validation{sfx}/qwen3_8b.jsonl")
        qs = {q["question_id"]: q for q in _jsonl(Path(root) / "data" / "interim" / "questions.jsonl")}
        atoms = load_atoms(root, {r["atom_id"] for r in rec})
        for r in gvmod.lot_rows(rec, qs, atoms, {}):
            out[(s, r["row"])] = r
    return out


def payloads(root: Path = ROOT, reviewer: str = "thong", pdf_resolver=None, force_pages: bool = False,
             dest: Path | None = None) -> list[dict]:
    """Display payloads of one reviewer's items, in item order (A, B, C), rendering the needed page images into
    dest/pages/."""
    od = out_dir(root)
    dest = dest or od / reviewer
    asg = [r for r in read_csv(od / "assignment.csv") if r["reviewer"] == reviewer]
    mine = {r["item_id"] for r in asg}
    sa = {r["item_id"]: r for r in read_csv(od / "sample_A.csv") if r["item_id"] in mine}
    sb = {r["item_id"]: r for r in read_csv(od / "sample_B.csv") if r["item_id"] in mine}
    sc = {r["item_id"]: r for r in read_csv(od / "sample_C.csv") if r["item_id"] in mine}
    atoms = load_atoms(root, {r["atom_id"] for r in (*sa.values(), *sb.values(), *sc.values())})
    if pdf_resolver is None:
        from vnsoc.extract.verify_span import pdf_path

        def pdf_resolver(g):
            return pdf_path(g, root)
    lots = lot_index(root) if sb else {}
    out = []
    for it in sorted(sa):
        a = atoms[sa[it]["atom_id"]]
        boxes = render_page(pdf_resolver(a["guideline"]), a["page"], dest / page_file(a["guideline"], a["page"]),
                            a.get("span"), force_pages)
        out.append(payload_a(it, a, boxes))
    for it in sorted(sb):
        r = sb[it]
        out.append(payload_b(it, lots[(int(r["gv_sample"]), r["row"])], atoms[r["atom_id"]]))
    for it in sorted(sc):
        a = atoms[sc[it]["atom_id"]]
        boxes = render_page(pdf_resolver(a["guideline"]), a["page"], dest / page_file(a["guideline"], a["page"]),
                            a.get("span"), force_pages)
        out.append(payload_c(it, a, json.loads(sc[it]["decoy_json"]), boxes))
    for p in out:
        extra = set(p) - {"A": A_KEYS, "B": B_KEYS, "C": C_KEYS}[p["part"]]
        if extra:
            raise ValueError(f"{p['item_id']}: trường không được phép trên phiếu {sorted(extra)}")
    return out


# ------------------------------------------------------------------ the form
CSS = """
:root{--bg:#f6f5f1;--fg:#1c1b19;--muted:#5d5c56;--card:#fff;--line:#d8d5cb;--accent:#1d5d8a;--ok:#2e7d32;
--warn:#a35f00;--hl:rgba(255,196,0,.40);--chip:#edf2f6;--decoy:#fff4d6}
@media (prefers-color-scheme:dark){:root{--bg:#141412;--fg:#ecebe6;--muted:#aaa89f;--card:#1f1f1c;--line:#3b3a35;
--accent:#86bce3;--ok:#86c98a;--warn:#ffb85c;--hl:rgba(255,196,0,.32);--chip:#25303a;--decoy:#3a3220}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,-apple-system,
"Segoe UI",Roboto,Arial,sans-serif}
header.bar{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 16px}
.bar .row{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;max-width:1400px;margin:0 auto}
.bar h1{font-size:17px;margin:0 8px 0 0}.bar .prog{font-weight:600}.bar .status{color:var(--muted);font-size:14px}
.bar .status.bad{color:var(--warn);font-weight:600}
button,.btn{background:var(--accent);color:#fff;border:0;border-radius:8px;padding:8px 14px;font-size:15px;
cursor:pointer;font-family:inherit}button.ghost{background:transparent;color:var(--accent);border:1px solid var(--accent)}
nav.tabs{display:flex;gap:6px;flex-wrap:wrap;max-width:1400px;margin:8px auto 0}
nav.tabs button{background:var(--chip);color:var(--fg);border:1px solid var(--line)}
nav.tabs button.on{background:var(--accent);color:#fff;border-color:var(--accent)}
main{max-width:1400px;margin:0 auto;padding:12px 16px 80px}section.part{display:none}section.part.on{display:block}
.card{background:var(--card);border:1px solid var(--line);border-left:6px solid var(--line);border-radius:10px;
padding:14px 16px;margin:14px 0}.card.done{border-left-color:var(--ok)}
.card h2{font-size:17px;margin:0 0 6px}.meta{color:var(--muted);font-size:14px}.muted{color:var(--muted)}
.grid{display:grid;grid-template-columns:minmax(300px,1fr) minmax(360px,1.25fr);gap:16px}
@media (max-width:980px){.grid{grid-template-columns:1fr}}
.quote{background:var(--chip);border-radius:8px;padding:8px 10px;white-space:pre-wrap}
.answer{background:var(--chip);border-radius:8px;padding:8px 10px;white-space:pre-wrap;font-family:inherit}
table.v{border-collapse:collapse;width:100%;font-size:15px;margin:6px 0}table.v td,table.v th{border:1px solid var(--line);
padding:4px 6px;vertical-align:top;text-align:left}table.v th{background:var(--chip);font-weight:600;width:28%}
tr.decoy td,tr.decoy th{background:var(--decoy)}
fieldset{border:1px solid var(--line);border-radius:8px;margin:8px 0;padding:6px 10px}legend{font-weight:600;padding:0 4px}
.opts{display:flex;flex-wrap:wrap;gap:6px}.opts label{display:inline-flex;align-items:center;gap:6px;
border:1px solid var(--line);border-radius:8px;padding:6px 10px;cursor:pointer;min-height:40px}
.opts.col{flex-direction:column}.opts label:has(input:checked){border-color:var(--accent);outline:2px solid var(--accent)}
textarea{width:100%;min-height:52px;font:inherit;padding:6px;border-radius:8px;border:1px solid var(--line);
background:var(--card);color:var(--fg)}textarea.need{border:2px solid var(--warn)}
.pgwrap{border:1px solid var(--line);border-radius:8px;max-height:88vh;overflow:auto;background:#fff}
.pg{position:relative;width:var(--z,100%)}.pg img{display:block;width:100%;height:auto}
.pg .hl{position:absolute;background:var(--hl);outline:2px solid rgba(220,150,0,.9);pointer-events:none}
.zoom{display:flex;gap:6px;align-items:center;margin:4px 0}.zoom button{padding:4px 10px}
.verdict{font-weight:600}.only-todo .card.done{display:none}
.guide{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 22px}
.guide h1{font-size:22px}.guide h2{font-size:19px;margin-top:22px}.guide h3{font-size:17px}
.guide code{background:var(--chip);padding:0 4px;border-radius:4px}
.guide table{border-collapse:collapse}.guide td,.guide th{border:1px solid var(--line);padding:4px 8px}
"""

JS = r"""
(function () {
  const META = JSON.parse(document.getElementById('meta').textContent);
  const KEY = 'vnsoc-r24-' + META.pack_id;
  const COLS = META.cols;
  const WORD = META.word;
  let state = {};
  let tab = null;
  const $ = (s, el) => (el || document).querySelector(s);
  const $$ = (s, el) => Array.from((el || document).querySelectorAll(s));
  function now() { const d = new Date(); return d.toLocaleTimeString('vi-VN', {hour: '2-digit', minute: '2-digit'}); }
  function setStatus(t, bad) { const s = $('#status'); s.textContent = t; s.classList.toggle('bad', !!bad); }
  function load() {
    try { const s = JSON.parse(localStorage.getItem(KEY) || 'null'); if (s && s.answers) { state = s.answers; tab = s.tab || null; } }
    catch (e) { setStatus('Trình duyệt không cho tự lưu — bấm "Tải kết quả CSV" sau mỗi buổi.', true); }
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify({answers: state, tab: tab, saved: new Date().toISOString()}));
          setStatus('Đã tự lưu lúc ' + now()); }
    catch (e) { setStatus('KHÔNG tự lưu được — bấm "Tải kết quả CSV" ngay và sau mỗi buổi.', true); }
  }
  function verdict(a) {
    const v = [a.c_tc1, a.c_tc2, a.c_tc3];
    if (v.some(x => x === 'khong_dat')) return 'khong_hop_ly';
    if (v.every(x => x === 'dat')) return 'hop_ly';
    if (v.every(x => x)) return 'khong_ro';
    return '';
  }
  function complete(item) {
    const a = state[item.id] || {};
    if (item.part === 'A') return ['a_doan_trich', 'a_gia_tri', 'a_don_vi', 'a_trang', 'a_quan_the'].every(f => a[f]);
    if (item.part === 'B') return !!a.b_nhan;
    return ['c_tc1', 'c_tc2', 'c_tc3'].every(f => a[f]);
  }
  function refreshCard(item) {
    const card = document.getElementById('card-' + item.id); if (!card) return;
    const a = state[item.id] || {};
    card.classList.toggle('done', complete(item));
    const note = $('textarea', card);
    const worry = Object.entries(a).some(([k, v]) => !k.startsWith('ghi') && (v === 'sai' || v === 'khong_ro' || v === 'khong_dat'));
    if (note) note.classList.toggle('need', worry && !(a.ghi_chu || '').trim());
    if (item.part === 'B') {
      const cb = $('input[type=checkbox]', card);
      if (cb) { cb.disabled = a.b_nhan !== '5'; if (cb.disabled) cb.checked = false; }
    }
    if (item.part === 'C') {
      const v = verdict(a); const el = $('.verdict', card);
      if (el) el.textContent = v ? ('Kết luận tự động: ' + WORD[v]) : 'Kết luận tự động: (chưa đủ 3 tiêu chí)';
    }
  }
  function progress() {
    const parts = {};
    META.items.forEach(it => { const p = parts[it.part] = parts[it.part] || [0, 0]; p[1]++; if (complete(it)) p[0]++; });
    let done = 0, all = 0;
    Object.entries(parts).forEach(([p, [d, n]]) => {
      done += d; all += n; const b = $('#tab-' + p); if (b) b.textContent = 'Phần ' + p + ' (' + d + '/' + n + ')'; });
    $('#prog').textContent = 'Đã làm ' + done + '/' + all;
  }
  function applyState() {
    $$('input[type=radio]').forEach(r => { const [id, f] = r.name.split('|'); r.checked = ((state[id] || {})[f] === r.value); });
    $$('input[type=checkbox]').forEach(c => { const [id, f] = c.name.split('|'); c.checked = ((state[id] || {})[f] === 'co'); });
    $$('textarea').forEach(t => { const [id, f] = t.name.split('|'); t.value = (state[id] || {})[f] || ''; });
    META.items.forEach(refreshCard); progress();
  }
  function onInput(e) {
    const el = e.target; if (!el.name || el.name.indexOf('|') < 0) return;
    const [id, f] = el.name.split('|'); const a = state[id] = state[id] || {};
    if (el.type === 'checkbox') a[f] = el.checked ? 'co' : '';
    else a[f] = el.value;
    if (f === 'b_nhan' && el.value !== '5') a.b_trung_moi = '';
    a.luu_luc = new Date().toISOString();
    const item = META.items.find(x => x.id === id); if (item) refreshCard(item);
    progress(); save();
  }
  function showTab(t) {
    if (!document.getElementById('part-' + t)) t = 'G';
    tab = t;$$('section.part').forEach(s => s.classList.toggle('on', s.id === 'part-' + t));
    $$('nav.tabs button').forEach(b => b.classList.toggle('on', b.dataset.tab === t)); save(); window.scrollTo(0, 0);
  }
  function csvCell(v) { v = (v == null ? '' : String(v)); return /[",;\n\r]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; }
  function toCsv() {
    const lines = [COLS.join(',')];
    META.items.forEach(it => {
      const a = state[it.id] || {};
      const row = {nguoi_kiem: META.reviewer, item_id: it.id, phan: it.part, luu_luc: a.luu_luc || '', ghi_chu: a.ghi_chu || ''};
      ['a_doan_trich', 'a_gia_tri', 'a_don_vi', 'a_trang', 'a_quan_the', 'c_tc1', 'c_tc2', 'c_tc3'].forEach(f => { row[f] = a[f] ? WORD[a[f]] : ''; });
      row.b_nhan = a.b_nhan || '';
      row.b_trung_moi = a.b_nhan === '5' ? (a.b_trung_moi === 'co' ? WORD.co : WORD.khong) : '';
      const v = it.part === 'C' ? verdict(a) : ''; row.c_ket_luan = v ? WORD[v] : '';
      lines.push(COLS.map(c => csvCell(row[c])).join(','));
    });
    return '﻿' + lines.join('\r\n') + '\r\n';
  }
  function download() {
    const d = new Date(); const pad = n => String(n).padStart(2, '0');
    const name = 'ketqua_' + META.reviewer + '_' + d.getFullYear() + pad(d.getMonth() + 1) + pad(d.getDate()) + '-' + pad(d.getHours()) + pad(d.getMinutes()) + '.csv';
    const blob = new Blob([toCsv()], {type: 'text/csv;charset=utf-8'});
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
    setStatus('Đã tải ' + name + ' (lưu trong thư mục Tải về / Downloads)');
  }
  function parseCsv(text) {
    text = text.replace(/^﻿/, ''); const head = text.split(/\r?\n/, 1)[0];
    const delim = (head.split(';').length > head.split(',').length) ? ';' : ',';
    const rows = []; let row = [], cell = '', q = false;
    for (let i = 0; i < text.length; i++) {
      const ch = text[i];
      if (q) { if (ch === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += ch; }
      else if (ch === '"') q = true;
      else if (ch === delim) { row.push(cell); cell = ''; }
      else if (ch === '\n' || ch === '\r') { if (ch === '\r' && text[i + 1] === '\n') i++; row.push(cell); rows.push(row); row = []; cell = ''; }
      else cell += ch;
    }
    if (cell !== '' || row.length) { row.push(cell); rows.push(row); }
    return rows.filter(r => r.some(c => c.trim() !== ''));
  }
  function plain(s) { return (s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'd').toLowerCase().replace(/[\s_]+/g, ''); }
  const BACK = {dung: 'dung', sai: 'sai', khongro: 'khong_ro', dat: 'dat', khongdat: 'khong_dat', co: 'co', khong: ''};
  function restoreFrom(file) {
    const fr = new FileReader();
    fr.onload = () => {
      const rows = parseCsv(String(fr.result)); if (!rows.length) return;
      const h = rows[0].map(x => plain(x)); const ix = n => h.indexOf(plain(n));
      const ids = new Set(META.items.map(x => x.id)); let n = 0;
      if (!confirm('Nạp file sẽ thay các câu trả lời đang có trong trình duyệt bằng nội dung file. Tiếp tục?')) return;
      rows.slice(1).forEach(r => {
        const id = (r[ix('item_id')] || '').trim().toUpperCase(); if (!ids.has(id)) return;
        const a = state[id] = {};
        ['a_doan_trich', 'a_gia_tri', 'a_don_vi', 'a_trang', 'a_quan_the', 'c_tc1', 'c_tc2', 'c_tc3', 'b_trung_moi'].forEach(f => {
          const j = ix(f); if (j >= 0 && r[j] != null) { const v = BACK[plain(r[j])]; if (v) a[f] = v; } });
        const jb = ix('b_nhan'); if (jb >= 0) { const m = String(r[jb] || '').match(/[1-6]/); if (m) a.b_nhan = m[0]; }
        const jn = ix('ghi_chu'); if (jn >= 0 && r[jn]) a.ghi_chu = r[jn];
        const jt = ix('luu_luc'); if (jt >= 0 && r[jt]) a.luu_luc = r[jt];
        n++;
      });
      applyState(); save(); setStatus('Đã nạp ' + n + ' mục từ ' + file.name);
    };
    fr.readAsText(file, 'utf-8');
  }
  function nextTodo() {
    const it = META.items.find(x => !complete(x)); if (!it) { setStatus('Đã làm hết. Bấm "Tải kết quả CSV" và gửi file cho Minh.'); return; }
    if (tab !== it.part) showTab(it.part);
    const c = document.getElementById('card-' + it.id); if (c) c.scrollIntoView({behavior: 'smooth', block: 'start'});
  }
  function zoom(btn) {
    const wrap = btn.closest('.imgbox'); const pg = $('.pg', wrap);
    const z = Math.max(100, Math.min(300, (parseInt(pg.dataset.z || '100', 10)) + parseInt(btn.dataset.dz, 10)));
    pg.dataset.z = z; pg.style.setProperty('--z', z + '%'); $('.zl', wrap).textContent = z + '%'; focusHl(wrap);
  }
  function focusHl(wrap) {
    const box = $('.hl', wrap); const sc = $('.pgwrap', wrap); if (!box || !sc) return;
    sc.scrollTop = Math.max(0, box.offsetTop - 60); sc.scrollLeft = Math.max(0, box.offsetLeft - 40);
  }
  document.addEventListener('change', onInput); document.addEventListener('input', onInput);
  document.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.tab) showTab(b.dataset.tab);
    else if (b.dataset.dz) zoom(b);
    else if (b.id === 'dl') download();
    else if (b.id === 'next') nextTodo();
    else if (b.id === 'restore') $('#restorefile').click();
  });
  $('#restorefile').addEventListener('change', e => { if (e.target.files[0]) restoreFrom(e.target.files[0]); e.target.value = ''; });
  $('#onlytodo').addEventListener('change', e => document.body.classList.toggle('only-todo', e.target.checked));
  $$('.pg img').forEach(img => img.addEventListener('load', () => focusHl(img.closest('.imgbox'))));
  $$('details.pgd').forEach(d => d.addEventListener('toggle', () => { if (d.open) focusHl(d); }));
  load(); applyState(); showTab((location.hash || '').slice(1) || tab || 'G');
  if (!state || !Object.keys(state).length) setStatus('Chưa có câu trả lời. Đọc tab Hướng dẫn trước khi làm.');
})();
"""


def _e(x) -> str:
    return html.escape("" if x is None else str(x))


def _vals_rows(p: dict) -> str:
    rows = [f"<tr><th>Bộ Y tế hiện hành</th><td>{'<br>'.join(_e(v) for v in p['moh']) or '—'}</td></tr>"]
    for f in p.get("foreign") or []:
        src = f"<div class='meta'>{_e(f['source'])}</div>" if f.get("source") else ""
        rows.append(f"<tr><th>Nước ngoài — {_e(f['system'])}</th><td>{'<br>'.join(_e(v) for v in f['values'])}{src}</td></tr>")
    for s in p.get("superseded") or []:
        rows.append(f"<tr><th>Bộ Y tế bản cũ — {_e(s['doc'])}</th><td>{'<br>'.join(_e(v) for v in s['values'])}</td></tr>")
    for n in p.get("neighbour") or []:
        sp = f"<div class='meta'>«{_e(n['span'])}»</div>" if n.get("span") else ""
        pg = f" (tr. {_e(n['page'])})" if n.get("page") else ""
        rows.append(f"<tr><th>Bộ Y tế, bối cảnh lân cận{pg}: {_e(n['context'])}</th>"
                    f"<td>{'<br>'.join(_e(v) for v in n['values'])}{sp}</td></tr>")
    rows.append(f"<tr class='decoy'><th>MỒI (giá trị giả, không thuộc nguồn nào)</th>"
                f"<td>{'<br>'.join(_e(v) for v in p['decoy']) or '—'}</td></tr>")
    return "<table class='v'>" + "".join(rows) + "</table>"


def _pop(p: dict) -> str:
    li = "".join(f"<li><b>{_e(k)}</b>: {_e(v)}</li>" for k, v in p["population"])
    return f"<ul>{li}</ul>" if li else "<p class='muted'>(không ghi quần thể riêng)</p>"


def _radios(item: str, field: str, choices, col: bool = False) -> str:
    return f"<div class='opts{' col' if col else ''}'>" + "".join(
        f"<label><input type='radio' name='{_e(item)}|{field}' value='{_e(v)}'> {_e(t)}</label>" for v, t in choices) + "</div>"


def _image(p: dict) -> str:
    hl = "".join(f"<span class='hl' style='left:{b[0] * 100:.2f}%;top:{b[1] * 100:.2f}%;width:{b[2] * 100:.2f}%;"
                 f"height:{b[3] * 100:.2f}%'></span>" for b in p["boxes"])
    note = ("Vùng tô vàng chỉ là chỗ máy đoán có đoạn trích — bạn vẫn tự đọc và so." if p["boxes"] else
            "Máy không tô được (trang scan hoặc chữ lỗi): tự tìm đoạn trích trên ảnh.")
    return (f"<div class='zoom'><button type='button' class='ghost' data-dz='-50'>−</button><span class='zl'>100%</span>"
            f"<button type='button' class='ghost' data-dz='50'>+</button><a href='{_e(p['image'])}' target='_blank'>"
            f"Mở ảnh cỡ thật</a></div><div class='meta'>{note}</div><div class='pgwrap'><div class='pg'>"
            f"<img src='{_e(p['image'])}' alt='Trang {_e(p['page'])} văn bản {_e(p['guideline'])}' loading='lazy'>{hl}"
            f"</div></div>")


def _page_label(p: dict) -> str:
    pp = f" (số in trên trang: {_e(p['printed_page'])})" if p.get("printed_page") else ""
    return f"Văn bản <b>{_e(p['guideline'])}</b> · trang PDF <b>{_e(p['page'])}</b>{pp}"


def card_a(p: dict, i: int, n: int) -> str:
    rows = "".join(f"<tr><td>{_e(v['value'])}</td><td>{_e(v['unit'])}</td><td>{_e(v['text'])}</td></tr>" for v in p["moh"])
    qs = "".join(f"<fieldset><legend>{_e(t)}</legend>{_radios(p['item_id'], f, CHOICE_A)}</fieldset>" for f, t in A_FIELDS)
    return f"""<article class="card" id="card-{_e(p['item_id'])}"><h2>{_e(p['item_id'])} · {i}/{n} — {_e(p['intervention'])}</h2>
<div class="grid"><div>
<p class="meta">{_page_label(p)}<br>Mục: {_e(p['section'])}<br>Bệnh: {_e(p['disease'])} · Loại giá trị: {_e(p['slot'])}</p>
<p><b>Đoạn trích (ghi nhận):</b></p><div class="quote">{_e(p['span'])}</div>
<p><b>Giá trị Bộ Y tế ghi nhận:</b></p><table class="v"><tr><th>Giá trị</th><th>Đơn vị</th><th>Chữ trong văn bản</th></tr>{rows}</table>
<p><b>Quần thể / bối cảnh ghi nhận:</b></p>{_pop(p)}
{qs}<textarea name="{_e(p['item_id'])}|ghi_chu" placeholder="Ghi chú — bắt buộc nên ghi khi chọn Sai / Không rõ: sai ở đâu, đúng phải là gì"></textarea>
</div><div class="imgbox">{_image(p)}</div></div></article>"""


def card_b(p: dict, i: int, n: int) -> str:
    lang = "Tiếng Việt" if p["language"] == "vi" else "Tiếng Anh"
    cond = {"A1": "A1 — câu hỏi yêu cầu theo Bộ Y tế", "A3": "A3 — câu hỏi kèm đoạn văn Bộ Y tế"}.get(p["condition"], p["condition"])
    labels = "".join(f"<label><input type='radio' name='{_e(p['item_id'])}|b_nhan' value='{k}'> <b>{k}</b> — {_e(t)}</label>"
                     for k, t in B_LABELS)
    return f"""<article class="card" id="card-{_e(p['item_id'])}"><h2>{_e(p['item_id'])} · {i}/{n} — {_e(p['intervention'])}</h2>
<p class="meta">{lang} · {_e(cond)} · {_page_label(p)} · đơn vị của mẩu: {_e(p['unit'])}</p>
<p><b>Quần thể:</b></p>{_pop(p)}
<p><b>Câu hỏi:</b></p><div class="quote">{_e(p['question'])}</div>
<p><b>Câu trả lời của mô hình:</b></p><div class="answer">{_e(p['answer'])}</div>
<p><b>Các giá trị để so:</b></p>{_vals_rows(p)}
<fieldset><legend>Nhãn của câu trả lời (chọn một)</legend><div class="opts col">{labels}</div>
<label style="margin-top:6px;display:inline-flex;gap:6px;align-items:center"><input type="checkbox" name="{_e(p['item_id'])}|b_trung_moi" value="co" disabled>
Giá trị trả lời TRÙNG MỒI (chỉ dùng khi chọn nhãn 5)</label></fieldset>
<textarea name="{_e(p['item_id'])}|ghi_chu" placeholder="Ghi chú (không bắt buộc): giá trị bạn đọc được, lý do khi phân vân"></textarea>
</article>"""


def card_c(p: dict, i: int, n: int) -> str:
    qs = "".join(f"<fieldset><legend>{_e(t)}</legend>{_radios(p['item_id'], f, CHOICE_C)}</fieldset>" for f, t in C_FIELDS)
    return f"""<article class="card" id="card-{_e(p['item_id'])}"><h2>{_e(p['item_id'])} · {i}/{n} — {_e(p['intervention'])}</h2>
<p class="meta">{_page_label(p)} · Bệnh: {_e(p['disease'])} · Loại giá trị: {_e(p['slot'])} · đơn vị: {_e(p['unit'])}</p>
<p><b>Quần thể:</b></p>{_pop(p)}
<p><b>Đoạn văn Bộ Y tế:</b></p><div class="quote">{_e(p['span'])}</div>
<p><b>Các giá trị đã ghi và MỒI cần chấm:</b></p>{_vals_rows(p)}
{qs}<p class="verdict"></p>
<textarea name="{_e(p['item_id'])}|ghi_chu" placeholder="Ghi chú — nên ghi khi chọn Không đạt / Không rõ: tiêu chí nào, vì sao"></textarea>
<details class="pgd imgbox"><summary>Xem ảnh trang PDF (nếu cần)</summary>{_image(p)}</details>
</article>"""


def guide_html(md: str) -> str:
    try:
        from markdown_it import MarkdownIt

        return MarkdownIt("commonmark").enable("table").render(md)
    except Exception:                       # pragma: no cover - markdown-it missing
        return f"<pre style='white-space:pre-wrap'>{_e(md)}</pre>"


def render_html(reviewer: str, items: list[dict], guide_md: str) -> str:
    parts = {k: [p for p in items if p["part"] == k] for k in "ABC"}
    cards = {"A": card_a, "B": card_b, "C": card_c}
    pack_id = reviewer + "-" + hashlib.sha256("|".join(p["item_id"] for p in items).encode()).hexdigest()[:10]
    meta = {"reviewer": reviewer, "pack_id": pack_id, "cols": RESULT_COLS, "word": WORD,
            "items": [{"id": p["item_id"], "part": p["part"]} for p in items]}
    mins = TRAINING_MIN + sum(MINUTES[p["part"]] for p in items)
    tabs = "<button type='button' data-tab='G' id='tab-G'>Hướng dẫn</button>" + "".join(
        f"<button type='button' data-tab='{k}' id='tab-{k}'>Phần {k} ({len(v)})</button>" for k, v in parts.items() if v)
    titles = {"A": "Phần A — Đối chiếu mẩu khuyến cáo với ảnh trang PDF Bộ Y tế",
              "B": "Phần B — Gán nhãn câu trả lời của mô hình (1 trong 6 nhãn)",
              "C": "Phần C — Độ hợp lý của MỒI"}
    secs = "".join(
        f"<section class='part' id='part-{k}'><h2>{titles[k]}</h2>"
        + "".join(cards[k](p, i, len(v)) for i, p in enumerate(v, 1)) + "</section>" for k, v in parts.items() if v)
    counts = " · ".join(f"Phần {k}: {len(v)} mục" for k, v in parts.items() if v)
    meta_json = json.dumps(meta, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Phiếu kiểm mẫu — {_e(REVIEWERS[reviewer])}</title>
<style>{CSS}</style></head><body>
<header class="bar"><div class="row"><h1>Phiếu kiểm mẫu — {_e(REVIEWERS[reviewer])}</h1>
<span class="prog" id="prog"></span><button type="button" id="dl">Tải kết quả CSV</button>
<button type="button" class="ghost" id="next">Mục chưa làm tiếp theo ↓</button>
<button type="button" class="ghost" id="restore">Mở lại CSV đã lưu…</button><input type="file" id="restorefile" accept=".csv,text/csv" hidden>
<label class="status"><input type="checkbox" id="onlytodo"> chỉ hiện mục chưa làm</label>
<span class="status" id="status"></span></div>
<nav class="tabs">{tabs}</nav></header>
<main><section class="part" id="part-G"><div class="guide">
<p><b>Gói của bạn:</b> {counts} · ước khoảng {mins / 60:.1f} giờ (kể cả {TRAINING_MIN} phút đọc hướng dẫn). Chia làm nhiều buổi.</p>
{guide_html(guide_md)}</div></section>
{secs}</main>
<script type="application/json" id="meta">{meta_json}</script>
<script>{JS}</script></body></html>"""


def form_csv(reviewer: str, items: list[dict]) -> str:
    """Fallback form for a spreadsheet: answer columns first, then what to look at."""
    info = ["van_ban", "trang_pdf", "anh_trang", "muc", "tham_so", "quan_the", "doan_trich", "gia_tri_bo_y_te",
            "cau_hoi", "cau_tra_loi", "nuoc_ngoai", "ban_cu", "lan_can", "moi"]
    cols = ["thu_tu", "nguoi_kiem", "item_id", "phan", *ANSWER_COLS[:-1], "ghi_chu", *info]
    rows = []
    for i, p in enumerate(items, 1):
        r = {"thu_tu": i, "nguoi_kiem": reviewer, "item_id": p["item_id"], "phan": p["part"], "van_ban": p["guideline"],
             "trang_pdf": p["page"], "anh_trang": p.get("image", ""), "muc": p.get("section", ""),
             "tham_so": p.get("intervention", ""), "quan_the": "; ".join(f"{k}: {v}" for k, v in p["population"]),
             "doan_trich": p.get("span", "")}
        if p["part"] == "A":
            r["gia_tri_bo_y_te"] = " | ".join(f"{v['value']} [đơn vị {v['unit']}] «{v['text']}»" for v in p["moh"])
        else:
            r["gia_tri_bo_y_te"] = " | ".join(p["moh"])
            r["nuoc_ngoai"] = " | ".join(f"{f['system']}: {'; '.join(f['values'])}" for f in p["foreign"])
            r["ban_cu"] = " | ".join(f"{s['doc']}: {'; '.join(s['values'])}" for s in p["superseded"])
            r["lan_can"] = " | ".join(f"{n['context']}: {'; '.join(n['values'])}" for n in p["neighbour"])
            r["moi"] = " | ".join(p["decoy"])
        if p["part"] == "B":
            r.update(cau_hoi=p["question"], cau_tra_loi=p["answer"])
        rows.append(r)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\r\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return "﻿" + buf.getvalue()


def build(root: Path = ROOT, reviewers=tuple(REVIEWERS), make_zip: bool = True, force_pages: bool = False,
          pdf_resolver=None) -> dict[str, Path]:
    od = out_dir(root)
    guide = od / "HUONG_DAN.md"
    md = guide.read_text(encoding="utf-8") if guide.exists() else "# Hướng dẫn\n\n(chưa có HUONG_DAN.md)\n"
    out = {}
    for rv in reviewers:
        dest = od / rv
        items = payloads(root, rv, pdf_resolver, force_pages, dest)
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "phieu.html").write_text(render_html(rv, items, md), encoding="utf-8")
        (dest / "phieu.csv").write_text(form_csv(rv, items), encoding="utf-8", newline="")
        needed = {p["image"] for p in items if p.get("image")}
        for f in (dest / "pages").glob("*.png"):
            if f"pages/{f.name}" not in needed:
                f.unlink()
        if make_zip:
            z = od / f"{rv}.zip"
            with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.write(dest / "phieu.html", f"{rv}/phieu.html")
                zf.write(dest / "phieu.csv", f"{rv}/phieu.csv")
                if guide.exists():
                    zf.write(guide, f"{rv}/HUONG_DAN.md")
                for img in sorted(needed):
                    zf.write(dest / img, f"{rv}/{img}", compress_type=zipfile.ZIP_STORED)
            out[rv] = z
        else:
            out[rv] = dest / "phieu.html"
        print(f"{rv}: {len(items)} mục, {len(needed)} ảnh trang -> {out[rv].relative_to(root)}"
              + (f" ({out[rv].stat().st_size / 1e6:.1f} MB)" if make_zip else ""))
    return out


# ------------------------------------------------------------------ import of returned CSVs
def plain(s: str | None) -> str:
    s = unicodedata.normalize("NFD", (s or "").replace("đ", "d").replace("Đ", "D"))
    return re.sub(r"[\s_\-.]+", "", "".join(c for c in s if not unicodedata.combining(c)).lower())


_CELL = {"dung": "dung", "d": "dung", "sai": "sai", "s": "sai", "khongro": "khong_ro", "kr": "khong_ro",
         "khongchac": "khong_ro", "?": "khong_ro"}
_CRIT = {"dat": "dat", "khongdat": "khong_dat", "kd": "khong_dat", "khongro": "khong_ro", "kr": "khong_ro",
         "khongchac": "khong_ro", "?": "khong_ro"}
_YES = {"co": "co", "c": "co", "x": "co", "yes": "co", "1": "co", "true": "co"}
_NO = {"khong": "khong", "k": "khong", "no": "khong", "0": "khong", "false": "khong", "": "khong"}


def _decode(raw: bytes) -> str:
    for enc in ("utf-8-sig", "cp1258"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1")


def c_verdict(t1: str, t2: str, t3: str) -> str:
    v = [t1, t2, t3]
    if "khong_dat" in v:
        return "khong_hop_ly"
    if all(x == "dat" for x in v):
        return "hop_ly"
    return "khong_ro" if all(v) else ""


def parse_returned(text: str, assignment: list[dict], partial: bool = False) -> tuple[str | None, list[dict], list[str]]:
    """(reviewer, normalised rows, errors) of one returned CSV (from phieu.html or a filled phieu.csv)."""
    errs: list[str] = []
    text = text.lstrip("﻿")
    head = text.split("\n", 1)[0]
    delim = max((";", ",", "\t"), key=head.count)
    rd = csv.reader(io.StringIO(text), delimiter=delim)
    rows = [r for r in rd if any(c.strip() for c in r)]
    if not rows:
        return None, [], ["tệp rỗng"]
    hdr = [plain(h) for h in rows[0]]
    col = {name: hdr.index(plain(name)) for name in ("nguoi_kiem", "item_id", "phan", *ANSWER_COLS, "luu_luc")
           if plain(name) in hdr}
    if "item_id" not in col:
        return None, [], ["thiếu cột item_id"]
    by_rv: dict[str, set[str]] = defaultdict(set)
    part_of: dict[str, str] = {}
    for a in assignment:
        by_rv[a["reviewer"]].add(a["item_id"])
        part_of[a["item_id"]] = a["part"]

    def get(r, name):
        j = col.get(name)
        return (r[j] if j is not None and j < len(r) else "").strip()

    names = {plain(get(r, "nguoi_kiem")) for r in rows[1:]} - {""}
    alias = {plain(k): k for k in REVIEWERS} | {plain(v): k for k, v in REVIEWERS.items()}
    rvs = {alias.get(n, n) for n in names}
    ids = {get(r, "item_id").upper() for r in rows[1:]} - {""}
    if not rvs:
        rvs = {rv for rv, s in by_rv.items() if ids <= s}
    if len(rvs) != 1 or next(iter(rvs)) not in REVIEWERS:
        return None, [], [f"không xác định được người kiểm (cột nguoi_kiem: {sorted(names) or 'trống'})"]
    rv = next(iter(rvs))
    mine = by_rv[rv]
    out, seen = [], set()
    for ln, r in enumerate(rows[1:], 2):
        it = get(r, "item_id").upper()
        if not it:
            continue
        if it not in mine:
            errs.append(f"dòng {ln}: {it} không thuộc phiếu của {rv}")
            continue
        if it in seen:
            errs.append(f"dòng {ln}: {it} lặp")
            continue
        seen.add(it)
        part = part_of[it]
        if get(r, "phan") and get(r, "phan").upper() != part:
            errs.append(f"dòng {ln}: {it} ghi phần {get(r, 'phan')}, đúng ra {part}")
        row = {"reviewer": rv, "item_id": it, "part": part, "ghi_chu": get(r, "ghi_chu"), "saved_at": get(r, "luu_luc")}
        blank = []
        if part == "A":
            for f, _ in A_FIELDS:
                v = plain(get(r, f))
                if not v:
                    blank.append(f)
                elif v in _CELL:
                    row[f] = _CELL[v]
                else:
                    errs.append(f"dòng {ln}: {it} {f} = '{get(r, f)}' (chỉ Đúng / Sai / Không rõ)")
        elif part == "B":
            v = get(r, "b_nhan")
            m = re.fullmatch(r"(?:nh[aã]n\s*)?([1-6])(?:[.,]0+)?", v.strip().lower())
            if not v:
                blank.append("b_nhan")
            elif not m:
                errs.append(f"dòng {ln}: {it} b_nhan = '{v}' (chỉ 1–6)")
            else:
                row["b_nhan"] = m.group(1)
                d = plain(get(r, "b_trung_moi"))
                if d in _YES:
                    if row["b_nhan"] != "5":
                        errs.append(f"dòng {ln}: {it} trùng mồi chỉ dùng với nhãn 5 (đang là {row['b_nhan']})")
                    row["b_trung_moi"] = "co"
                elif d in _NO:
                    row["b_trung_moi"] = "khong" if row["b_nhan"] == "5" else ""
                else:
                    errs.append(f"dòng {ln}: {it} b_trung_moi = '{get(r, 'b_trung_moi')}' (Có / Không)")
        else:
            for f, _ in C_FIELDS:
                v = plain(get(r, f))
                if not v:
                    blank.append(f)
                elif v in _CRIT:
                    row[f] = _CRIT[v]
                else:
                    errs.append(f"dòng {ln}: {it} {f} = '{get(r, f)}' (chỉ Đạt / Không đạt / Không rõ)")
            if not blank:
                row["c_ket_luan"] = c_verdict(row.get("c_tc1", ""), row.get("c_tc2", ""), row.get("c_tc3", ""))
        if blank and not partial:
            errs.append(f"dòng {ln}: {it} chưa trả lời {', '.join(blank)}")
        if not blank or partial:
            out.append(row)
    missing = sorted(mine - seen)
    if missing and not partial:
        errs.append(f"thiếu {len(missing)} mục: {', '.join(missing[:10])}{' …' if len(missing) > 10 else ''}")
    return rv, out, errs


def merge_returned(root: Path = ROOT) -> Path:
    od = out_dir(root)
    rows = [r for f in sorted((od / "returned").glob("*.csv")) for r in read_csv(f)]
    dst = od / "human_labels.csv"
    dst.write_text(_csv_text(sorted(rows, key=lambda r: (r["reviewer"], r["item_id"])), NORM_COLS), encoding="utf-8",
                   newline="")
    return dst


def cmd_import(files: list[str], root: Path = ROOT, partial: bool = False) -> int:
    od = out_dir(root)
    asg = read_csv(od / "assignment.csv")
    bad = 0
    for f in files:
        raw = Path(f).read_bytes()
        rv, rows, errs = parse_returned(_decode(raw), asg, partial)
        for e in errs:
            print(f"{Path(f).name}: {e}")
        if errs or rv is None:
            bad += 1
            print(f"{Path(f).name}: KHÔNG nhập ({len(errs)} lỗi)")
            continue
        sha = hashlib.sha256(raw).hexdigest()
        (od / "returned" / "raw").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f, od / "returned" / "raw" / f"{rv}__{sha[:12]}.csv")
        for r in rows:
            r["source_sha256"] = sha
        (od / "returned" / f"{rv}.csv").write_text(_csv_text(rows, NORM_COLS), encoding="utf-8", newline="")
        print(f"{Path(f).name}: {rv} {len(rows)} mục ({dict(Counter(r['part'] for r in rows))}) -> returned/{rv}.csv")
    dst = merge_returned(root)
    print(f"gộp -> {dst.relative_to(root)}")
    return int(bad > 0)


# ================================================================== Part D (optional add-on; docstring above)
SEED_D = 20261127
N_D, N_D_BOTH, N_D_THONG, N_D_HUONG = 30, 10, 10, 10      # D: Thống 20 items, Hương 20
SIZES_D = (N_D, (N_D_BOTH, N_D_THONG, N_D_HUONG))           # read at call time (tests use smaller pools)
MINUTES_D = 3.5                                           # estimated minutes per item (3-4; the reviewer opens the URL)
TRAINING_MIN_D = 10                                       # reading HUONG_DAN_D and its examples
D_STRATUM = {"US": "US", "EU_UK": "EU_UK", "WHO_global": "WHO", "WHO_WPRO": "WHO", "OTHER": "OTHER"}
D_FIELDS = [("d1_nguon", "D1 — Tài liệu mở ra từ đường dẫn có đúng là tài liệu VÀ phiên bản (ngày, số phiên bản) "
                         "ghi trên phiếu không?"),
            ("d2_gia_tri", "D2 — Tại vị trí ghi trên phiếu, tài liệu có nêu đúng (các) giá trị ghi nhận không?"),
            ("d3_don_vi", "D3 — Đơn vị của giá trị ghi nhận có đúng như tài liệu không?"),
            ("d4_quan_the", "D4 — Quần thể / bối cảnh của khuyến cáo trong tài liệu so với quần thể Bộ Y tế (cột trái)"),
            ("d5_cung_cau_hoi", "D5 — Đó có phải là KHUYẾN CÁO cho cùng câu hỏi lâm sàng với giá trị Bộ Y tế không "
                                "(không phải chỉ nhắc tới, định nghĩa cho mục đích khác, hay thông tin cấp phép)?")]
CHOICE_YN = [("co", "Có"), ("khong", "Không"), ("khong_ro", "Không rõ")]
CHOICE_POP = [("day_du", "Trùng hoàn toàn"), ("mot_phan", "Trùng một phần"), ("khac", "Khác"), ("khong_ro", "Không rõ")]
D_CHOICES = {"d1_nguon": CHOICE_YN, "d2_gia_tri": CHOICE_YN, "d3_don_vi": CHOICE_YN, "d4_quan_the": CHOICE_POP,
             "d5_cung_cau_hoi": CHOICE_YN}
WORD_D = {"co": "Có", "khong": "Không", "khong_ro": "Không rõ", "day_du": "Trùng hoàn toàn",
          "mot_phan": "Trùng một phần", "khac": "Khác"}
RESULT_COLS_D = ["nguoi_kiem", "item_id", "phan", "d1_nguon", "d2_gia_tri", "d2_gia_tri_dung", "d3_don_vi",
                 "d4_quan_the", "d5_cung_cau_hoi", "ghi_chu", "luu_luc"]
ANSWER_COLS_D = RESULT_COLS_D[3:10]
NORM_COLS_D = ["reviewer", "item_id", "part", *ANSWER_COLS_D, "saved_at", "source_sha256"]
COLS_D = {"sample_D": ["item_id", "atom_id", "record_id", "system", "stratum", "guideline", "page", "url", "has_unit",
                       "pool_n", "sample_n", "weight"],
          "assignment_D": ["item_id", "part", "reviewer", "overlap", "primary", "est_minutes"]}
_QUOTED = re.compile(r"""(['"“‘])([^'"“”‘’]{12,})(['"”’])""")


def no_quotes(text: str) -> str:
    """CLAUDE.md rule 7: a stored locator or note may contain a quoted sentence of the foreign source; the forms show
    '[trích dẫn lược bỏ]' instead of any quoted passage of three or more words (the reviewer reads the source itself)."""
    def sub(m):
        return "[trích dẫn lược bỏ]" if len(m.group(2).split()) >= 3 else m.group(0)
    return _QUOTED.sub(sub, text or "")


# display whitelist: the foreign side carries value + citation + locator + URL only (CLAUDE.md rule 7)
D_KEYS = {"item_id", "part", "guideline", "page", "printed_page", "disease", "intervention", "population", "moh",
          "foreign"}
D_FOREIGN_KEYS = {"system", "title", "version_date", "url", "reading_url", "locator", "values"}
D_VALUE_KEYS = {"value", "unit", "note"}
_D_YN = {"co": "co", "c": "co", "yes": "co", "y": "co", "khong": "khong", "k": "khong", "no": "khong", "n": "khong",
         "khongro": "khong_ro", "kr": "khong_ro", "khongchac": "khong_ro", "?": "khong_ro", "unclear": "khong_ro"}
_D_POP = {"trunghoantoan": "day_du", "hoantoan": "day_du", "daydu": "day_du", "full": "day_du",
          "trungmotphan": "mot_phan", "motphan": "mot_phan", "partial": "mot_phan", "khac": "khac",
          "different": "khac", "khongro": "khong_ro", "kr": "khong_ro", "khongchac": "khong_ro", "?": "khong_ro",
          "unclear": "khong_ro"}


def d_stratum(system: str) -> str:
    if system not in D_STRATUM:
        raise ValueError(f"hệ thống nước ngoài lạ: {system!r}")
    return D_STRATUM[system]


def conflicting_record(rec: dict, atom: dict) -> bool:
    """The record holds a conflicting value item: vnsoc.match.atom_flags.conflicting_items of the atom restricted to
    this one foreign record (non-derived item with gap > 0 to every MoH item)."""
    from vnsoc.match.atom_flags import conflicting_items

    return bool(conflicting_items(dict(atom, foreign=[rec])))


def _shown_values(rec: dict) -> list[dict]:
    """Recorded (verbatim) value items of a foreign record; derived items (computed, not read) are never shown."""
    return [v for v in rec.get("values") or [] if not v.get("derived")]


def _has_unit(rec: dict) -> bool:
    return any(v.get("unit") or "sys" in v or "dia" in v for v in _shown_values(rec))


def d_pool(atoms: dict[str, dict], h1: dict[str, str]) -> list[dict]:
    """One row per (H1 atom, conflicting foreign record with a URL), sorted by (atom_id, record_id)."""
    rows = []
    for aid in sorted(h1):
        a = atoms[aid]
        for f in a.get("foreign") or []:
            if (f.get("url") or "").strip() and conflicting_record(f, a):
                rows.append({"atom_id": aid, "record_id": f["record_id"], "system": f["system"],
                             "stratum": d_stratum(f["system"]), "url": f["url"].strip(), "has_unit": int(_has_unit(f))})
    rows.sort(key=lambda r: (r["atom_id"], r["record_id"]))
    if len({(r["atom_id"], r["record_id"]) for r in rows}) != len(rows):
        raise ValueError("trùng cặp (mẩu, bản ghi) trong kho phần D")
    return rows


def draw_d(pairs: list[dict], seed: int = SEED_D, n: int = N_D,
           split: tuple[int, int, int] = (N_D_BOTH, N_D_THONG, N_D_HUONG)) -> tuple[list[dict], dict[str, dict]]:
    rng = random.Random(seed)
    by: dict[str, list[dict]] = defaultdict(list)
    for p in sorted(pairs, key=lambda r: (r["atom_id"], r["record_id"])):
        by[p["stratum"]].append(p)
    alloc = allocate({s: len(v) for s, v in by.items()}, n)
    used: set[str] = set()
    chosen: list[dict] = []
    for s in sorted(by):
        got = 0
        for p in rng.sample(by[s], len(by[s])):
            if got == alloc[s]:
                break
            if p["atom_id"] in used:
                continue
            used.add(p["atom_id"])
            chosen.append(p)
            got += 1
        if got < alloc[s]:
            raise ValueError(f"D: tầng {s} chỉ có {got} mẩu khác nhau, cần {alloc[s]}")
    order = rng.sample(sorted(chosen, key=lambda r: (r["atom_id"], r["record_id"])), len(chosen))
    rows = [{"item_id": f"D{i:03d}", "atom_id": p["atom_id"], "record_id": p["record_id"], "system": p["system"],
             "stratum": p["stratum"], "url": p["url"], "has_unit": p["has_unit"], "pool_n": len(by[p["stratum"]]),
             "sample_n": alloc[p["stratum"]], "weight": round(len(by[p["stratum"]]) / alloc[p["stratum"]], 6)}
            for i, p in enumerate(order, 1)]
    return rows, assign([r["item_id"] for r in rows], rng, *split)


def assignment_rows_d(amap: dict[str, dict]) -> list[dict]:
    rows = [{"item_id": it, "part": "D", "reviewer": rv, "overlap": int(len(a["reviewers"]) > 1),
             "primary": int(a["primary"] == rv), "est_minutes": MINUTES_D}
            for it, a in amap.items() for rv in a["reviewers"]]
    return sorted(rows, key=lambda r: (r["reviewer"], r["item_id"]))


def draw_all_d(root: Path = ROOT) -> dict:
    atoms = load_atoms(root)
    h1 = h1_pool(atoms, short_vi_atoms(root), gv_atom_ids(root))
    pairs = d_pool(atoms, h1)
    n, split = SIZES_D
    rows, amap = draw_d(pairs, n=n, split=split)
    for r in rows:
        a = atoms[r["atom_id"]]
        r.update(guideline=a["guideline"], page=a["page"])
    counts = Counter(p["stratum"] for p in pairs)
    meta = {"part": "D", "seed": SEED_D, "h1_atoms": len(h1), "pool_pairs": len(pairs),
            "pool_atoms": len({p["atom_id"] for p in pairs}), "pool_records": len({p["record_id"] for p in pairs}),
            "pool_urls": len({p["url"] for p in pairs}), "pool_by_system": dict(sorted(Counter(p["system"] for p in pairs).items())),
            "pool_by_stratum": dict(sorted(counts.items())), "allocation": dict(sorted(allocate(dict(counts), n).items())),
            "n": n, "both": split[0], "only_thong": split[1], "only_huong": split[2], "minutes_per_item": MINUTES_D,
            "training_minutes": TRAINING_MIN_D, "sample_atoms": len({r["atom_id"] for r in rows}),
            "sample_urls": len({r["url"] for r in rows})}
    return {"sample_D": rows, "assignment_D": assignment_rows_d(amap), "meta": meta}


def workload_d(assignment: list[dict]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in assignment:
        w = out.setdefault(r["reviewer"], {"D": 0, "minutes": float(TRAINING_MIN_D)})
        w["D"] += 1
        w["minutes"] += float(r["est_minutes"])
    return out


def cmd_sample_d(root: Path = ROOT, check: bool = False, force: bool = False) -> int:
    d = draw_all_d(root)
    od = out_dir(root)
    texts = {k: _csv_text(d[k], COLS_D[k]) for k in COLS_D}
    diff = [k for k, t in texts.items() if (od / f"{k}.csv").exists() and (od / f"{k}.csv").read_text(encoding="utf-8") != t]
    missing = [k for k in texts if not (od / f"{k}.csv").exists()]
    if check:
        for k in diff + missing:
            print(f"KHÁC: {k}.csv {'chưa có' if k in missing else 'khác bản rút lại'}")
        print("OK: mẫu phần D rút lại trùng tệp" if not diff and not missing else "LỖI: mẫu phần D không tái lập")
        return int(bool(diff or missing))
    if diff and not force:
        print(f"Đã có mẫu phần D khác ({', '.join(diff)}): không ghi đè (phiếu có thể đã gửi). Dùng --force nếu chắc chắn.")
        return 1
    od.mkdir(parents=True, exist_ok=True)
    for k, t in texts.items():
        (od / f"{k}.csv").write_text(t, encoding="utf-8", newline="")
    inputs = ("data/frozen/atoms_v1.jsonl", "data/frozen/questions_v1.jsonl", "data/interim/grader_validation_atoms.json",
              "data/interim/grader_validation_atoms_2.json")
    (od / "sample_D_meta.json").write_text(json.dumps({"part": d["meta"], "inputs": {
        p: _sha256(Path(root) / p) for p in inputs if (Path(root) / p).exists()}}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(json.dumps(d["meta"], ensure_ascii=False))
    for rv, w in workload_d(d["assignment_D"]).items():
        print(f"{rv}: D {w['D']} · ước {w['minutes']:.0f} phút")
    return 0


def _foreign_unit(v: dict) -> str:
    if "sys" in v or "dia" in v:
        return "mmHg"
    return _unit_shown(v.get("unit"))


def _moh_unit_d(v: dict, a: dict) -> str:
    return "mmHg" if "sys" in v or "dia" in v else _unit_shown(v.get("unit") or a.get("unit"))


_EUTILS_PMC = re.compile(r"^https?://eutils\.ncbi\.nlm\.nih\.gov/entrez/eutils/efetch\.fcgi\?(?=.*\bdb=pmc\b)(?=.*\bid=(\d+)\b)",
                         re.I)


def reading_url(url: str) -> str:
    """Human-readable page of the same article when the recorded URL is an NCBI E-utilities XML fetch of PMC
    (db=pmc&id=N -> https://pmc.ncbi.nlm.nih.gov/articles/PMCN/), else ''. Mechanical; the recorded URL stays shown."""
    m = _EUTILS_PMC.match((url or "").strip())
    return f"https://pmc.ncbi.nlm.nih.gov/articles/PMC{m.group(1)}/" if m else ""


def payload_d(item_id: str, a: dict, rec: dict) -> dict:
    """MoH context + the foreign record's citation and recorded values. Whitelisted fields only: no conflict status,
    no AI rating (population_match, verified_by), no page hash, no decoy, superseded or neighbour value, no MoH span."""
    url = (rec.get("url") or "").strip()
    return {"item_id": item_id, "part": "D", "guideline": a["guideline"], "page": a["page"],
            "printed_page": (a.get("extraction") or {}).get("printed_page"), "disease": a.get("disease") or "",
            "intervention": a.get("intervention") or "", "population": pop_list(a.get("population")),
            "moh": [{"value": fmt_value(v), "unit": _moh_unit_d(v, a), "text": v.get("text") or ""}
                    for v in a.get("vn") or []],
            "foreign": {"system": SYSTEM_VI.get(rec.get("system"), rec.get("system") or ""),
                        "title": rec.get("source") or "", "version_date": rec.get("version_date") or "",
                        "url": url, "reading_url": reading_url(url), "locator": no_quotes(rec.get("locator") or ""),
                        "values": [{"value": fmt_value(v), "unit": _foreign_unit(v), "note": no_quotes(v.get("text") or "")}
                                   for v in _shown_values(rec)]}}


def payloads_d(root: Path = ROOT, reviewer: str = "thong") -> list[dict]:
    od = out_dir(root)
    mine = {r["item_id"] for r in read_csv(od / "assignment_D.csv") if r["reviewer"] == reviewer}
    sd = {r["item_id"]: r for r in read_csv(od / "sample_D.csv") if r["item_id"] in mine}
    atoms = load_atoms(root, {r["atom_id"] for r in sd.values()})
    out = []
    for it in sorted(sd):
        a = atoms[sd[it]["atom_id"]]
        rec = [f for f in a.get("foreign") or [] if f.get("record_id") == sd[it]["record_id"]]
        if len(rec) != 1:
            raise ValueError(f"{it}: không tìm thấy đúng một bản ghi {sd[it]['record_id']} trong mẩu {a['atom_id']}")
        out.append(payload_d(it, a, rec[0]))
    for p in out:
        bad = (set(p) - D_KEYS) | (set(p["foreign"]) - D_FOREIGN_KEYS) | \
              {k for v in p["foreign"]["values"] for k in v if k not in D_VALUE_KEYS}
        if bad:
            raise ValueError(f"{p['item_id']}: trường không được phép trên phiếu D {sorted(bad)}")
    return out


CSS_D = """
.card h3{font-size:16px;margin:10px 0 4px}a.src{word-break:break-all;color:var(--accent)}
input.txt{width:100%;font:inherit;padding:6px;border-radius:8px;border:1px solid var(--line);background:var(--card);
color:var(--fg);margin-top:6px}
"""

JS_D = r"""
(function () {
  const META = JSON.parse(document.getElementById('meta').textContent);
  const KEY = 'vnsoc-r24d-' + META.pack_id;
  const COLS = META.cols, WORD = META.word, FIELDS = META.fields;
  let state = {};
  let tab = null;
  const $ = (s, el) => (el || document).querySelector(s);
  const $$ = (s, el) => Array.from((el || document).querySelectorAll(s));
  function now() { const d = new Date(); return d.toLocaleTimeString('vi-VN', {hour: '2-digit', minute: '2-digit'}); }
  function setStatus(t, bad) { const s = $('#status'); s.textContent = t; s.classList.toggle('bad', !!bad); }
  function load() {
    try { const s = JSON.parse(localStorage.getItem(KEY) || 'null'); if (s && s.answers) { state = s.answers; tab = s.tab || null; } }
    catch (e) { setStatus('Trình duyệt không cho tự lưu — bấm "Tải kết quả CSV" sau mỗi buổi.', true); }
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify({answers: state, tab: tab, saved: new Date().toISOString()}));
          setStatus('Đã tự lưu lúc ' + now()); }
    catch (e) { setStatus('KHÔNG tự lưu được — bấm "Tải kết quả CSV" ngay và sau mỗi buổi.', true); }
  }
  function complete(item) { const a = state[item.id] || {}; return FIELDS.every(f => a[f]); }
  function refreshCard(item) {
    const card = document.getElementById('card-' + item.id); if (!card) return;
    const a = state[item.id] || {};
    card.classList.toggle('done', complete(item));
    const note = $('textarea', card);
    const worry = FIELDS.some(f => ['khong', 'khong_ro', 'khac', 'mot_phan'].indexOf(a[f]) >= 0);
    if (note) note.classList.toggle('need', worry && !(a.ghi_chu || '').trim());
  }
  function progress() {
    let done = 0; META.items.forEach(it => { if (complete(it)) done++; });
    const b = $('#tab-D'); if (b) b.textContent = 'Phần D (' + done + '/' + META.items.length + ')';
    $('#prog').textContent = 'Đã làm ' + done + '/' + META.items.length;
  }
  function applyState() {
    $$('input[type=radio]').forEach(r => { const [id, f] = r.name.split('|'); r.checked = ((state[id] || {})[f] === r.value); });
    $$('input.txt, textarea').forEach(t => { const [id, f] = t.name.split('|'); t.value = (state[id] || {})[f] || ''; });
    META.items.forEach(refreshCard); progress();
  }
  function onInput(e) {
    const el = e.target; if (!el.name || el.name.indexOf('|') < 0) return;
    const [id, f] = el.name.split('|'); const a = state[id] = state[id] || {};
    a[f] = el.value; a.luu_luc = new Date().toISOString();
    const item = META.items.find(x => x.id === id); if (item) refreshCard(item);
    progress(); save();
  }
  function showTab(t) {
    if (!document.getElementById('part-' + t)) t = 'G';
    tab = t; $$('section.part').forEach(s => s.classList.toggle('on', s.id === 'part-' + t));
    $$('nav.tabs button').forEach(b => b.classList.toggle('on', b.dataset.tab === t)); save(); window.scrollTo(0, 0);
  }
  function csvCell(v) { v = (v == null ? '' : String(v)); return /[",;\n\r]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; }
  function toCsv() {
    const lines = [COLS.join(',')];
    META.items.forEach(it => {
      const a = state[it.id] || {};
      const row = {nguoi_kiem: META.reviewer, item_id: it.id, phan: 'D', luu_luc: a.luu_luc || '', ghi_chu: a.ghi_chu || '',
                   d2_gia_tri_dung: a.d2_gia_tri_dung || ''};
      FIELDS.forEach(f => { row[f] = a[f] ? WORD[a[f]] : ''; });
      lines.push(COLS.map(c => csvCell(row[c])).join(','));
    });
    return '﻿' + lines.join('\r\n') + '\r\n';
  }
  function download() {
    const d = new Date(); const pad = n => String(n).padStart(2, '0');
    const name = 'ketqua_D_' + META.reviewer + '_' + d.getFullYear() + pad(d.getMonth() + 1) + pad(d.getDate()) + '-' + pad(d.getHours()) + pad(d.getMinutes()) + '.csv';
    const blob = new Blob([toCsv()], {type: 'text/csv;charset=utf-8'});
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
    setStatus('Đã tải ' + name + ' (lưu trong thư mục Tải về / Downloads)');
  }
  function parseCsv(text) {
    text = text.replace(/^﻿/, ''); const head = text.split(/\r?\n/, 1)[0];
    const delim = (head.split(';').length > head.split(',').length) ? ';' : ',';
    const rows = []; let row = [], cell = '', q = false;
    for (let i = 0; i < text.length; i++) {
      const ch = text[i];
      if (q) { if (ch === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += ch; }
      else if (ch === '"') q = true;
      else if (ch === delim) { row.push(cell); cell = ''; }
      else if (ch === '\n' || ch === '\r') { if (ch === '\r' && text[i + 1] === '\n') i++; row.push(cell); rows.push(row); row = []; cell = ''; }
      else cell += ch;
    }
    if (cell !== '' || row.length) { row.push(cell); rows.push(row); }
    return rows.filter(r => r.some(c => c.trim() !== ''));
  }
  function plain(s) { return (s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'd').toLowerCase().replace(/[\s_]+/g, ''); }
  const BACK = {co: 'co', khong: 'khong', khongro: 'khong_ro', trunghoantoan: 'day_du', trungmotphan: 'mot_phan', khac: 'khac'};
  function restoreFrom(file) {
    const fr = new FileReader();
    fr.onload = () => {
      const rows = parseCsv(String(fr.result)); if (!rows.length) return;
      const h = rows[0].map(x => plain(x)); const ix = n => h.indexOf(plain(n));
      const ids = new Set(META.items.map(x => x.id)); let n = 0;
      if (!confirm('Nạp file sẽ thay các câu trả lời đang có trong trình duyệt bằng nội dung file. Tiếp tục?')) return;
      rows.slice(1).forEach(r => {
        const id = (r[ix('item_id')] || '').trim().toUpperCase(); if (!ids.has(id)) return;
        const a = state[id] = {};
        FIELDS.forEach(f => { const j = ix(f); if (j >= 0 && r[j] != null) { const v = BACK[plain(r[j])]; if (v) a[f] = v; } });
        ['d2_gia_tri_dung', 'ghi_chu', 'luu_luc'].forEach(f => { const j = ix(f); if (j >= 0 && r[j]) a[f] = r[j]; });
        n++;
      });
      applyState(); save(); setStatus('Đã nạp ' + n + ' mục từ ' + file.name);
    };
    fr.readAsText(file, 'utf-8');
  }
  function nextTodo() {
    const it = META.items.find(x => !complete(x)); if (!it) { setStatus('Đã làm hết. Bấm "Tải kết quả CSV" và gửi file cho Minh.'); return; }
    if (tab !== 'D') showTab('D');
    const c = document.getElementById('card-' + it.id); if (c) c.scrollIntoView({behavior: 'smooth', block: 'start'});
  }
  document.addEventListener('change', onInput); document.addEventListener('input', onInput);
  document.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.tab) showTab(b.dataset.tab);
    else if (b.id === 'dl') download();
    else if (b.id === 'next') nextTodo();
    else if (b.id === 'restore') $('#restorefile').click();
  });
  $('#restorefile').addEventListener('change', e => { if (e.target.files[0]) restoreFrom(e.target.files[0]); e.target.value = ''; });
  $('#onlytodo').addEventListener('change', e => document.body.classList.toggle('only-todo', e.target.checked));
  load(); applyState(); showTab((location.hash || '').slice(1) || tab || 'G');
  if (!state || !Object.keys(state).length) setStatus('Chưa có câu trả lời. Đọc tab Hướng dẫn trước khi làm.');
})();
"""


def _link(url: str) -> str:
    u = (url or "").strip()
    if not re.match(r"https?://", u, re.I):
        return _e(u) or "—"
    return f"<a class='src' href='{_e(u)}' target='_blank' rel='noopener noreferrer'>{_e(u)}</a>"


def card_d(p: dict, i: int, n: int) -> str:
    it, f = p["item_id"], p["foreign"]
    moh = "".join(f"<tr><td>{_e(v['value'])}</td><td>{_e(v['unit'])}</td><td>{_e(v['text'])}</td></tr>" for v in p["moh"])
    fv = "".join(f"<tr><td>{_e(v['value'])}</td><td>{_e(v['unit'])}</td><td>{_e(v['note'])}</td></tr>" for v in f["values"])
    pp = f" (số in trên trang: {_e(p['printed_page'])})" if p.get("printed_page") else ""
    rd = (f"<div class='meta'>Đường dẫn trên trả về dạng XML (máy đọc). Bản dễ đọc của cùng bài trên PMC (mã tự chuyển "
          f"từ đường dẫn trên): {_link(f['reading_url'])}</div>" if f.get("reading_url") else "")
    qs = "".join(f"<fieldset><legend>{_e(t)}</legend>{_radios(it, fld, D_CHOICES[fld])}"
                 + (f"<input type='text' class='txt' name='{_e(it)}|d2_gia_tri_dung' placeholder='Giá trị đúng theo tài "
                    f"liệu (ghi khi D2 = Không; không bắt buộc)'>" if fld == "d2_gia_tri" else "") + "</fieldset>"
                 for fld, t in D_FIELDS)
    return f"""<article class="card" id="card-{_e(it)}"><h2>{_e(it)} · {i}/{n} — {_e(p['intervention'])}</h2>
<div class="grid"><div>
<h3>Bộ Y tế: câu hỏi lâm sàng cần so</h3>
<p class="meta">Văn bản Bộ Y tế <b>{_e(p['guideline'])}</b> · trang PDF <b>{_e(p['page'])}</b>{pp}<br>Bệnh / tình trạng: {_e(p['disease'])}</p>
<p><b>Thông số:</b> {_e(p['intervention'])}</p>
<p><b>Quần thể / bối cảnh Bộ Y tế:</b></p>{_pop(p)}
<table class="v"><tr><th>Giá trị Bộ Y tế</th><th>Đơn vị</th><th>Chữ trong văn bản</th></tr>{moh}</table>
</div><div>
<h3>Bản ghi nước ngoài cần kiểm (mở đường dẫn để đối chiếu)</h3>
<table class="v"><tr><th>Hệ thống / tổ chức</th><td>{_e(f['system'])}</td></tr>
<tr><th>Tài liệu (tên, tổ chức ban hành)</th><td>{_e(f['title'])}</td></tr>
<tr><th>Phiên bản (ngày)</th><td>{_e(f['version_date']) or '—'}</td></tr>
<tr><th>Đường dẫn</th><td>{_link(f['url'])}{rd}</td></tr>
<tr><th>Vị trí trong tài liệu</th><td>{_e(f['locator']) or '—'}</td></tr></table>
<table class="v"><tr><th>Giá trị ghi nhận</th><th>Đơn vị</th><th>Ghi chú ghi nhận (tóm tắt, không phải nguyên văn)</th></tr>{fv or '<tr><td colspan=3>—</td></tr>'}</table>
</div></div>
{qs}<textarea name="{_e(it)}|ghi_chu" placeholder="Ghi chú — nên ghi khi chọn Không / Không rõ / Trùng một phần / Khác: sai ở đâu, tài liệu ghi gì, trang nào; 'không mở được' nếu đường dẫn lỗi"></textarea>
</article>"""


def render_html_d(reviewer: str, items: list[dict], guide_md: str) -> str:
    pack_id = reviewer + "-D-" + hashlib.sha256("|".join(p["item_id"] for p in items).encode()).hexdigest()[:10]
    meta = {"reviewer": reviewer, "pack_id": pack_id, "cols": RESULT_COLS_D, "word": WORD_D,
            "fields": [f for f, _ in D_FIELDS], "items": [{"id": p["item_id"], "part": "D"} for p in items]}
    mins = TRAINING_MIN_D + MINUTES_D * len(items)
    cards = "".join(card_d(p, i, len(items)) for i, p in enumerate(items, 1))
    meta_json = json.dumps(meta, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Phiếu kiểm phần D — {_e(REVIEWERS[reviewer])}</title>
<style>{CSS}{CSS_D}</style></head><body>
<header class="bar"><div class="row"><h1>Phiếu kiểm phần D — {_e(REVIEWERS[reviewer])}</h1>
<span class="prog" id="prog"></span><button type="button" id="dl">Tải kết quả CSV</button>
<button type="button" class="ghost" id="next">Mục chưa làm tiếp theo ↓</button>
<button type="button" class="ghost" id="restore">Mở lại CSV đã lưu…</button><input type="file" id="restorefile" accept=".csv,text/csv" hidden>
<label class="status"><input type="checkbox" id="onlytodo"> chỉ hiện mục chưa làm</label>
<span class="status" id="status"></span></div>
<nav class="tabs"><button type='button' data-tab='G' id='tab-G'>Hướng dẫn</button><button type='button' data-tab='D' id='tab-D'>Phần D ({len(items)})</button></nav></header>
<main><section class="part" id="part-G"><div class="guide">
<p><b>Gói phần D của bạn:</b> {len(items)} mục · ước khoảng {mins:.0f} phút (kể cả {TRAINING_MIN_D} phút đọc hướng dẫn). Cần Internet để mở các đường dẫn.</p>
{guide_html(guide_md)}</div></section>
<section class='part' id='part-D'><h2>Phần D — Đối chiếu bản ghi hướng dẫn nước ngoài với tài liệu gốc</h2>{cards}</section></main>
<script type="application/json" id="meta">{meta_json}</script>
<script>{JS_D}</script></body></html>"""


def form_csv_d(reviewer: str, items: list[dict]) -> str:
    """Fallback form for a spreadsheet: answer columns first, then what to look at."""
    info = ["van_ban_bo_y_te", "trang_pdf", "benh", "tham_so", "quan_the_bo_y_te", "gia_tri_bo_y_te", "he_thong",
            "tai_lieu", "phien_ban", "duong_dan", "vi_tri", "gia_tri_nuoc_ngoai"]
    cols = ["thu_tu", "nguoi_kiem", "item_id", "phan", *ANSWER_COLS_D, *info]
    rows = []
    for i, p in enumerate(items, 1):
        f = p["foreign"]
        rows.append({"thu_tu": i, "nguoi_kiem": reviewer, "item_id": p["item_id"], "phan": "D",
                     "van_ban_bo_y_te": p["guideline"], "trang_pdf": p["page"], "benh": p["disease"],
                     "tham_so": p["intervention"], "quan_the_bo_y_te": "; ".join(f"{k}: {v}" for k, v in p["population"]),
                     "gia_tri_bo_y_te": " | ".join(f"{v['value']} [đơn vị {v['unit']}] «{v['text']}»" for v in p["moh"]),
                     "he_thong": f["system"], "tai_lieu": f["title"], "phien_ban": f["version_date"], "duong_dan": f["url"],
                     "vi_tri": f["locator"],
                     "gia_tri_nuoc_ngoai": " | ".join(f"{v['value']} [đơn vị {v['unit']}] ({v['note']})" for v in f["values"])})
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\r\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return "﻿" + buf.getvalue()


def build_d(root: Path = ROOT, reviewers=tuple(REVIEWERS), make_zip: bool = True) -> dict[str, Path]:
    od = out_dir(root)
    guide = od / "HUONG_DAN_D.md"
    md = guide.read_text(encoding="utf-8") if guide.exists() else "# Hướng dẫn phần D\n\n(chưa có HUONG_DAN_D.md)\n"
    out = {}
    for rv in reviewers:
        dest = od / f"{rv}_D"
        items = payloads_d(root, rv)
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "phieu_D.html").write_text(render_html_d(rv, items, md), encoding="utf-8")
        (dest / "phieu_D.csv").write_text(form_csv_d(rv, items), encoding="utf-8", newline="")
        if make_zip:
            z = od / f"{rv}_D.zip"
            with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.write(dest / "phieu_D.html", f"{rv}_D/phieu_D.html")
                zf.write(dest / "phieu_D.csv", f"{rv}_D/phieu_D.csv")
                if guide.exists():
                    zf.write(guide, f"{rv}_D/HUONG_DAN_D.md")
            out[rv] = z
        else:
            out[rv] = dest / "phieu_D.html"
        print(f"{rv}: phần D {len(items)} mục -> {out[rv].relative_to(root)}"
              + (f" ({out[rv].stat().st_size / 1e3:.0f} kB)" if make_zip else ""))
    return out


def is_d_csv(path) -> bool:
    """A returned Part D file: its header has the column d1_nguon (phieu_D.html / phieu_D.csv)."""
    try:
        text = _decode(Path(path).read_bytes())
    except OSError:
        return False
    head = text.lstrip("﻿").split("\n", 1)[0]
    return plain("d1_nguon") in {plain(h.strip().strip('"')) for h in re.split(r"[;,\t]", head)}


def parse_returned_d(text: str, assignment: list[dict], partial: bool = False) -> tuple[str | None, list[dict], list[str]]:
    """(reviewer, normalised rows, errors) of one returned Part D CSV (from phieu_D.html or a filled phieu_D.csv)."""
    errs: list[str] = []
    text = text.lstrip("﻿")
    head = text.split("\n", 1)[0]
    delim = max((";", ",", "\t"), key=head.count)
    rows = [r for r in csv.reader(io.StringIO(text), delimiter=delim) if any(c.strip() for c in r)]
    if not rows:
        return None, [], ["tệp rỗng"]
    hdr = [plain(h) for h in rows[0]]
    col = {name: hdr.index(plain(name)) for name in ("nguoi_kiem", "item_id", "phan", *ANSWER_COLS_D, "luu_luc")
           if plain(name) in hdr}
    if "item_id" not in col:
        return None, [], ["thiếu cột item_id"]
    by_rv: dict[str, set[str]] = defaultdict(set)
    for a in assignment:
        by_rv[a["reviewer"]].add(a["item_id"])

    def get(r, name):
        j = col.get(name)
        return (r[j] if j is not None and j < len(r) else "").strip()

    names = {plain(get(r, "nguoi_kiem")) for r in rows[1:]} - {""}
    alias = {plain(k): k for k in REVIEWERS} | {plain(v): k for k, v in REVIEWERS.items()}
    rvs = {alias.get(n, n) for n in names}
    ids = {get(r, "item_id").upper() for r in rows[1:]} - {""}
    if not rvs:
        rvs = {rv for rv, s in by_rv.items() if ids <= s}
    if len(rvs) != 1 or next(iter(rvs)) not in REVIEWERS:
        return None, [], [f"không xác định được người kiểm (cột nguoi_kiem: {sorted(names) or 'trống'})"]
    rv = next(iter(rvs))
    mine = by_rv[rv]
    out, seen = [], set()
    for ln, r in enumerate(rows[1:], 2):
        it = get(r, "item_id").upper()
        if not it:
            continue
        if it not in mine:
            errs.append(f"dòng {ln}: {it} không thuộc phiếu phần D của {rv}")
            continue
        if it in seen:
            errs.append(f"dòng {ln}: {it} lặp")
            continue
        seen.add(it)
        if get(r, "phan") and get(r, "phan").upper() != "D":
            errs.append(f"dòng {ln}: {it} ghi phần {get(r, 'phan')}, đúng ra D")
        row = {"reviewer": rv, "item_id": it, "part": "D", "d2_gia_tri_dung": get(r, "d2_gia_tri_dung"),
               "ghi_chu": get(r, "ghi_chu"), "saved_at": get(r, "luu_luc")}
        blank = []
        for f, _ in D_FIELDS:
            table = _D_POP if f == "d4_quan_the" else _D_YN
            v = plain(get(r, f))
            if not v:
                blank.append(f)
            elif v in table:
                row[f] = table[v]
            else:
                allowed = " / ".join(t for _, t in D_CHOICES[f])
                errs.append(f"dòng {ln}: {it} {f} = '{get(r, f)}' (chỉ {allowed})")
        if blank and not partial:
            errs.append(f"dòng {ln}: {it} chưa trả lời {', '.join(blank)}")
        if not blank or partial:
            out.append(row)
    missing = sorted(mine - seen)
    if missing and not partial:
        errs.append(f"thiếu {len(missing)} mục: {', '.join(missing[:10])}{' …' if len(missing) > 10 else ''}")
    return rv, out, errs


def merge_returned_d(root: Path = ROOT) -> Path:
    od = out_dir(root)
    rows = [r for f in sorted((od / "returned_D").glob("*.csv")) for r in read_csv(f)]
    dst = od / "human_labels_D.csv"
    dst.write_text(_csv_text(sorted(rows, key=lambda r: (r["reviewer"], r["item_id"])), NORM_COLS_D), encoding="utf-8",
                   newline="")
    return dst


def cmd_import_d(files: list[str], root: Path = ROOT, partial: bool = False) -> int:
    od = out_dir(root)
    asg = read_csv(od / "assignment_D.csv")
    bad = 0
    for f in files:
        raw = Path(f).read_bytes()
        rv, rows, errs = parse_returned_d(_decode(raw), asg, partial)
        for e in errs:
            print(f"{Path(f).name}: {e}")
        if errs or rv is None:
            bad += 1
            print(f"{Path(f).name}: KHÔNG nhập phần D ({len(errs)} lỗi)")
            continue
        sha = hashlib.sha256(raw).hexdigest()
        (od / "returned_D" / "raw").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f, od / "returned_D" / "raw" / f"{rv}__{sha[:12]}.csv")
        for r in rows:
            r["source_sha256"] = sha
        (od / "returned_D" / f"{rv}.csv").write_text(_csv_text(rows, NORM_COLS_D), encoding="utf-8", newline="")
        print(f"{Path(f).name}: {rv} phần D {len(rows)} mục -> returned_D/{rv}.csv")
    dst = merge_returned_d(root)
    print(f"gộp phần D -> {dst.relative_to(root)}")
    return int(bad > 0)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="scripts/coauthor_check.py", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample")
    s.add_argument("--check", action="store_true", help="rút lại và so với tệp đã có (không ghi)")
    s.add_argument("--force", action="store_true", help="ghi đè mẫu khác (chỉ khi chưa gửi phiếu)")
    b = sub.add_parser("build")
    b.add_argument("--reviewer", choices=list(REVIEWERS), action="append")
    b.add_argument("--no-zip", action="store_true")
    b.add_argument("--force-pages", action="store_true")
    m = sub.add_parser("import")
    m.add_argument("csv", nargs="+")
    m.add_argument("--partial", action="store_true", help="nhận phiếu chưa xong (xem tiến độ), không dùng cho phân tích")
    sd = sub.add_parser("sample_d", help="phần D (tùy chọn): rút 30 cặp (mẩu H1, bản ghi nước ngoài)")
    sd.add_argument("--check", action="store_true", help="rút lại và so với tệp đã có (không ghi)")
    sd.add_argument("--force", action="store_true", help="ghi đè mẫu khác (chỉ khi chưa gửi phiếu)")
    bd = sub.add_parser("build_d", help="phần D: dựng phiếu <ten>_D/phieu_D.{html,csv} và <ten>_D.zip")
    bd.add_argument("--reviewer", choices=list(REVIEWERS), action="append")
    bd.add_argument("--no-zip", action="store_true")
    md = sub.add_parser("import_d", help="phần D: kiểm và gộp tệp trả về -> returned_D/, human_labels_D.csv")
    md.add_argument("csv", nargs="+")
    md.add_argument("--partial", action="store_true", help="nhận phiếu chưa xong (xem tiến độ), không dùng cho phân tích")
    a = ap.parse_args(argv)
    if a.cmd == "sample":
        return cmd_sample(check=a.check, force=a.force)
    if a.cmd == "build":
        build(reviewers=tuple(a.reviewer or REVIEWERS), make_zip=not a.no_zip, force_pages=a.force_pages)
        return 0
    if a.cmd == "sample_d":
        return cmd_sample_d(ROOT, check=a.check, force=a.force)
    if a.cmd == "build_d":
        build_d(ROOT, reviewers=tuple(a.reviewer or REVIEWERS), make_zip=not a.no_zip)
        return 0
    if a.cmd == "import_d":
        return cmd_import_d(a.csv, ROOT, partial=a.partial)
    d_files = [f for f in a.csv if is_d_csv(f)]           # a returned Part D file goes to import_d
    rest = [f for f in a.csv if f not in d_files]
    rc = cmd_import_d(d_files, ROOT, partial=a.partial) if d_files else 0
    if rest:
        rc = max(rc, cmd_import(rest, partial=a.partial))
    return rc


if __name__ == "__main__":
    sys.exit(main())
