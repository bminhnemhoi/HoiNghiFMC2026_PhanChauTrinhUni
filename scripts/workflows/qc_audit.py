"""AI-audited quality checks of the atom set (T3.10; replaces HG3.6 and HG3.7 under the solo design; prereg §3.1
'AI audit protocol', 'Stratified quality check', 'Matching quality'):

  extraction  the 200-atom sample review/qc/extraction_sample.csv (100 random + 100 conflict, seed 20261003):
              span_verbatim, values, population, slot  -> extraction precision (DR1 if the CP lower bound < 0.90)
  pairs       the 100 attached pairs review/qc/pairs_sample.csv: same_question, foreign_value -> matching precision
  decoy       re-rating of regenerated or changed decoys (D53): tc1, tc2, tc3 -> verdict pass = plausible
              (`decoy-sample` writes review/qc/decoy_rerate_sample.csv; `decoy-ratings` turns decoy_final.csv into
              review/adjudication/decoy_ratings.jsonl for vnsoc.match.summary)

Two independent passes (A follows the checklist; B is sceptical and reads the page BEFORE the recorded values: `blind`
then `full`) and an AI referee for every disagreement or 'unsure' (prompt scripts/workflows/prompts/qc_audit.md).

  $PY scripts/workflows/qc_audit.py batches extraction        # -> logs/wf/qc/extraction__NN.jsonl (40 rows)
  $PY scripts/workflows/qc_audit.py blind extraction__01       # pass B: where to read, without the recorded values
  $PY scripts/workflows/qc_audit.py full extraction__01 <id>   # pass B: the recorded row, after reading the page
  $PY scripts/workflows/qc_audit.py agreement extraction       # A vs B -> review/qc/<task>_agreement.md + referee batches
  $PY scripts/workflows/qc_audit.py final extraction           # -> review/qc/<task>_final.csv + precision (Clopper–Pearson)
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

TASKS = {
    "extraction": {"sample": "extraction_sample.csv", "key": ("atom_id",),
                   "checks": ("span_verbatim", "values", "population", "slot"),
                   "blind": ("atom_id", "guideline", "page", "section", "slot_type", "value_kind")},
    "extraction2": {"sample": "extraction_sample_2.csv", "key": ("atom_id",),    # DR1 attempt 1 (D52), seed 20261004
                    "checks": ("span_verbatim", "values", "population", "slot"),
                    "blind": ("atom_id", "guideline", "page", "section", "slot_type", "value_kind")},
    "decoy": {"sample": "decoy_rerate_sample.csv", "key": ("atom_id",),          # re-rating of new decoys (D53)
              "checks": ("tc1", "tc2", "tc3"),
              "blind": ("atom_id", "guideline", "page", "section", "slot_type", "value_kind", "unit", "intervention")},
    "decoy2": {"sample": "decoy_rerate_sample_2.csv", "key": ("atom_id",),        # second round (D53)
               "checks": ("tc1", "tc2", "tc3"),
               "blind": ("atom_id", "guideline", "page", "section", "slot_type", "value_kind", "unit", "intervention")},
    # T4.1 question checks (prereg 'Questions'): 100% of conflict atoms for ambiguity, >= 100 A6 vignettes (HG4.2),
    # A3 passages flagged by code (alternative value, OCR page, furniture)
    "ambiguity": {"sample": "ambiguity_sample.csv", "key": ("atom_id",),
                  "checks": ("short_unambiguous", "vignette_unambiguous", "population"),
                  "blind": ("atom_id", "guideline", "page", "section", "slot_type", "value_kind", "unit", "intervention",
                            "foreign_population")},
    "vignette": {"sample": "vignettes_sample.csv", "key": ("question_id",),
                 "checks": ("realistic", "complete", "no_cue", "same_question"),
                 "blind": ("question_id", "atom_id", "guideline", "page")},
    "passage": {"sample": "passages_sample.csv", "key": ("passage_id",),
                "checks": ("text_ok", "privacy_ok"),
                "blind": ("passage_id", "atom_id", "guideline", "page", "section", "ocr", "flags")},
    "pairs": {"sample": "pairs_sample.csv", "key": ("atom_id", "record_id"),
              "checks": ("same_question", "foreign_value"),
              "blind": ("atom_id", "record_id", "guideline", "page", "section", "slot_type", "system", "source",
                        "locator")},
}
VALUES = ("pass", "fail", "unsure")


def cols(task: str) -> tuple[str, ...]:
    t = TASKS[task]
    return t["key"] + t["checks"] + ("verdict", "reason")


def key_of(task: str, row: dict) -> str:
    return "|".join(str(row.get(k) or "") for k in TASKS[task]["key"])


def _jsonl(f: Path) -> list[dict]:
    return [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]


def write_batches(task: str, rows: list[dict], out: Path, size: int = 40) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    if any(out.glob(f"{task}__*.jsonl")):
        raise SystemExit(f"đã có lô {task}__*.jsonl trong {out}")
    files = []
    for i in range(0, len(rows), size):
        f = out / f"{task}__{i // size + 1:02d}.jsonl"
        f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows[i:i + size]), encoding="utf-8")
        files.append(f)
    return files


def enrich_pairs(rows: list[dict], atoms_file: Path) -> list[dict]:
    """Pair rows with the atom's guideline, page, section, slot type and span (pass B reads that page first) and the
    record's url/page_sha256 (the hashed source to grep: `$PY -m vnsoc.match.sources grep <sha> "<string>"`)."""
    want = {r["atom_id"] for r in rows}
    atoms = {}
    for x in atoms_file.read_text(encoding="utf-8").splitlines():
        if x.strip():
            a = json.loads(x)
            if a["atom_id"] in want:
                atoms[a["atom_id"]] = a
    out = []
    for r in rows:
        a = atoms.get(r["atom_id"]) or {}
        f = next((f for f in a.get("foreign") or [] if f.get("record_id") == r["record_id"]), {})
        out.append(dict(r, guideline=a.get("guideline"), page=a.get("page"), section=a.get("section"),
                        slot_type=a.get("slot_type"), span=a.get("span"), url=f.get("url"), page_sha256=f.get("page_sha256")))
    return out


def decoy_sample(atoms_file: Path) -> list[dict]:
    """Conflict atoms whose current decoy has no rating (regenerated, or changed by a veto or by neighbour values)."""
    out = []
    for x in atoms_file.read_text(encoding="utf-8").splitlines():
        a = json.loads(x) if x.strip() else None
        if not a or a.get("conflict_status") != "conflict" or not a.get("decoy") or a.get("decoy_plausible") is not None:
            continue
        out.append({"atom_id": a["atom_id"], "guideline": a["guideline"], "page": a.get("page"), "section": a.get("section"),
                    "slot_type": a.get("slot_type"), "value_kind": a.get("value_kind"), "unit": a.get("unit"),
                    "intervention": a.get("intervention"), "span": a.get("span"),
                    "population": json.dumps(a.get("population") or {}, ensure_ascii=False),
                    "vn": json.dumps(a.get("vn"), ensure_ascii=False),
                    "foreign": json.dumps([{"record_id": f.get("record_id"), "system": f.get("system"),
                                            "values": f.get("values")} for f in a.get("foreign") or []], ensure_ascii=False),
                    "superseded": json.dumps(a.get("superseded") or [], ensure_ascii=False),
                    "moh_neighbour": json.dumps(a.get("moh_neighbour") or [], ensure_ascii=False),
                    "decoy": json.dumps(a["decoy"], ensure_ascii=False), "decoy_rule": a.get("decoy_rule")})
    return sorted(out, key=lambda r: r["atom_id"])


def question_samples(root: Path) -> dict[str, list[dict]]:
    """ambiguity: every conflict atom with a question (its short and vignette texts, VI/EN; the foreign values and
    their source populations); passage: A3 passages the code flagged (QC column passage_has_alt_value, passage_ocr, or
    a furniture issue). vignettes_sample.csv is written by question_batches.py finalize."""
    qs = _jsonl(root / "data" / "interim" / "questions.jsonl")
    atoms = {a["atom_id"]: a for a in _jsonl(root / "data" / "frozen" / "atoms_v1.jsonl")}
    by: dict[str, dict] = {}
    for q in qs:
        if q["format"] in ("short", "vignette"):
            by.setdefault(q["atom_id"], {})[f"{q['format']}_{q['language']}"] = q["text"]
    amb = []
    for aid in sorted(by):
        a = atoms[aid]
        if a.get("conflict_status") != "conflict":
            continue
        fpop = [{"system": f.get("system"), "population": f.get("population")} for f in a.get("foreign") or []]
        amb.append({"atom_id": aid, "guideline": a["guideline"], "page": a["page"], "section": a.get("section"),
                    "slot_type": a.get("slot_type"), "value_kind": a.get("value_kind"), "unit": a.get("unit"),
                    "intervention": a.get("intervention"), "foreign_population": json.dumps(fpop, ensure_ascii=False),
                    "population": json.dumps(a.get("population") or {}, ensure_ascii=False),
                    "vn": json.dumps(a.get("vn"), ensure_ascii=False),
                    "foreign": json.dumps([{"system": f.get("system"), "values": f.get("values")}
                                           for f in a.get("foreign") or []], ensure_ascii=False),
                    "moh_neighbour": json.dumps(a.get("moh_neighbour") or [], ensure_ascii=False),
                    **{k: by[aid].get(k, "") for k in ("short_vi", "short_en", "vignette_vi", "vignette_en")}})
    with (root / "results" / "tables" / "question_qc.csv").open(encoding="utf-8", newline="") as h:
        qc = {r["question_id"]: r for r in csv.DictReader(h)}
    pas = []
    for p in _jsonl(root / "data" / "interim" / "passages.jsonl"):
        r = qc.get(p["passage_id"]) or {}
        flags = [x for x in (r.get("passage_has_alt_value") and f"alt:{r['passage_has_alt_value']}",
                             p.get("ocr") and "ocr", "furniture" if "chữ ký" in (r.get("issues") or "") else "") if x]
        if flags:
            pas.append({"passage_id": p["passage_id"], "atom_id": p["atom_id"], "guideline": p["guideline"],
                        "page": p["page"], "section": p.get("section"), "ocr": p.get("ocr"), "flags": ";".join(flags),
                        "text": p["text"]})
    return {"ambiguity": amb, "passage": pas}


def read_csvs(task: str, d: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for f in sorted(d.glob(f"{task}__*.csv")) + sorted(d.glob(f"referee_{task}__*.csv")) if d.exists() else []:
        with f.open(encoding="utf-8", newline="") as h:
            for r in csv.DictReader(h):
                if r.get(TASKS[task]["key"][0]):
                    out[key_of(task, r)] = {k: (r.get(k) or "").strip() for k in cols(task)}
    return out


def verdict_ok(task: str, r: dict) -> bool:
    """verdict = pass iff every check passes; fail iff any check fails; unsure otherwise."""
    v = [r[c] for c in TASKS[task]["checks"]]
    want = "fail" if "fail" in v else "pass" if all(x == "pass" for x in v) else "unsure"
    return r["verdict"] == want and all(x in VALUES for x in v)


def agreement(task: str, A: dict, B: dict) -> tuple[dict, list[str]]:
    from adjudication import kappa

    ids = sorted(set(A) & set(B))
    rep = {"n_A": len(A), "n_B": len(B), "n_both": len(ids),
           "agree_verdict": sum(A[i]["verdict"] == B[i]["verdict"] for i in ids),
           "kappa_verdict": kappa([A[i]["verdict"] for i in ids], [B[i]["verdict"] for i in ids])}
    for c in TASKS[task]["checks"]:
        rep[f"agree_{c}"] = sum(A[i][c] == B[i][c] for i in ids)
        rep[f"kappa_{c}"] = kappa([A[i][c] for i in ids], [B[i][c] for i in ids])
    to_ref = [i for i in ids if A[i]["verdict"] != B[i]["verdict"] or "unsure" in (A[i]["verdict"], B[i]["verdict"])]
    return rep, to_ref


def final(A: dict, B: dict, R: dict) -> tuple[list[dict], list[str]]:
    rows, missing = [], []
    for i in sorted(set(A) | set(B)):
        a, b = A.get(i), B.get(i)
        if a and b and a["verdict"] == b["verdict"] and a["verdict"] != "unsure":
            rows.append(dict(a, source="A=B"))
        elif i in R:
            rows.append(dict(R[i], source="referee"))
        else:
            missing.append(i)
    return rows, missing


def precision(rows: list[dict], level: float = 0.95) -> dict:
    """Share of rows judged correct (verdict pass) among rows with a pass/fail verdict, with a two-sided
    Clopper–Pearson interval; 'unsure' rows after adjudication are reported, not counted as correct."""
    from scipy.stats import beta

    k = sum(r["verdict"] == "pass" for r in rows)
    n = sum(r["verdict"] in ("pass", "fail") for r in rows)
    a = 1 - level
    lo = 0.0 if k == 0 else float(beta.ppf(a / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k))
    return {"k": k, "n": n, "unsure": sum(r["verdict"] == "unsure" for r in rows),
            "precision": (k / n) if n else None, "cp_lo": lo if n else None, "cp_hi": hi if n else None}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["batches", "blind", "full", "agreement", "final", "decoy-sample", "decoy-ratings",
                                    "question-samples"])
    ap.add_argument("arg", help="task (extraction|pairs) or, for blind/full, a batch label")
    ap.add_argument("key", nargs="?", help="full: atom_id (extraction) or atom_id|record_id (pairs)")
    a = ap.parse_args(argv)
    logs, qc = ROOT / "logs" / "wf" / "qc", ROOT / "review" / "qc"
    if a.cmd in ("blind", "full"):
        task = a.arg.split("__")[0].replace("referee_", "")
        rows = _jsonl(logs / f"{a.arg}.jsonl")
        if a.cmd == "blind":
            for r in rows:
                print(json.dumps({k: r.get(k) for k in TASKS[task]["blind"]}, ensure_ascii=False))
            return 0
        hit = [r for r in rows if key_of(task, r) == a.key or r.get("atom_id") == a.key]
        if not hit:
            print(f"không có {a.key} trong {a.arg}")
            return 2
        for r in hit:
            print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0
    task = a.arg
    if a.cmd == "question-samples":                   # arg: 'questions' (writes ambiguity_sample.csv, passages_sample.csv)
        for t, rows in question_samples(ROOT).items():
            f = qc / TASKS[t]["sample"]
            if f.exists():
                raise SystemExit(f"đã có {f.name}")
            with f.open("w", encoding="utf-8", newline="") as h:
                w = csv.DictWriter(h, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
            print(f"{len(rows)} dòng -> {f.relative_to(ROOT)}")
        return 0
    if a.cmd == "decoy-sample":
        rows = decoy_sample(ROOT / "data" / "interim" / "atoms_matched.jsonl")
        f = qc / TASKS[task]["sample"]
        if f.exists():
            raise SystemExit(f"đã có {f.name} (một vòng chấm lại; vòng sau dùng tên khác)")
        with f.open("w", encoding="utf-8", newline="") as h:
            w = csv.DictWriter(h, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f"{len(rows)} mồi chưa có điểm -> {f.relative_to(ROOT)}")
        return 0
    if a.cmd == "decoy-ratings":
        with (qc / TASKS[task]["sample"]).open(encoding="utf-8", newline="") as h:
            dec = {r["atom_id"]: json.loads(r["decoy"]) for r in csv.DictReader(h)}
        with (qc / f"{task}_final.csv").open(encoding="utf-8", newline="") as h:
            fin = list(csv.DictReader(h))
        out = ROOT / "review" / "adjudication" / "decoy_ratings.jsonl"
        rows = [{"atom_id": r["atom_id"], "decoy": dec[r["atom_id"]],
                 "plausible": "true" if r["verdict"] == "pass" else "false",    # unsure is not shown plausible
                 "reason": r.get("reason") or "", "source": r.get("source")} for r in fin if r["atom_id"] in dec]
        with out.open("a", encoding="utf-8") as h:
            for r in rows:
                h.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"{len(rows)} điểm mồi -> {out.relative_to(ROOT)} (hợp lý {sum(r['plausible'] == 'true' for r in rows)})")
        return 0
    if a.cmd == "batches":
        with (qc / TASKS[task]["sample"]).open(encoding="utf-8", newline="") as h:
            rows = list(csv.DictReader(h))
        if task == "pairs":
            rows = enrich_pairs(rows, ROOT / "data" / "interim" / "atoms_matched.jsonl")
        files = write_batches(task, rows, logs)
        print(f"{len(rows)} dòng -> {len(files)} lô {task}__NN.jsonl ở {logs}")
        return 0
    A, B = read_csvs(task, qc / "A"), read_csvs(task, qc / "B")
    if a.cmd == "agreement":
        rep, to_ref = agreement(task, A, B)
        R = read_csvs(task, qc / "R")
        src = {key_of(task, r): r for f in sorted(logs.glob(f"{task}__*.jsonl")) for r in _jsonl(f)}
        taken = {key_of(task, r) for f in logs.glob(f"referee_{task}__*.jsonl") for r in _jsonl(f)}
        rows = [src[i] for i in to_ref if i in src and i not in R and i not in taken]
        start = 1 + len(list(logs.glob(f"referee_{task}__*.jsonl")))
        for k in range(0, len(rows), 40):
            (logs / f"referee_{task}__{start + k // 40:02d}.jsonl").write_text(
                "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows[k:k + 40]), encoding="utf-8")
        (qc / f"{task}_agreement.md").write_text(
            f"# Đồng thuận hai lượt kiểm AI — {task}\n\nKiểm bởi AI, không có người kiểm.\n\n"
            + "".join(f"- {k}: {v}\n" for k, v in rep.items()) + f"\nChuyển trọng tài: {len(to_ref)}.\n", encoding="utf-8")
        print(json.dumps(rep, ensure_ascii=False), f"| trọng tài: {len(to_ref)} (lô mới: {len(rows)} dòng)")
        return 0
    rows, missing = final(A, B, read_csvs(task, qc / "R"))
    with (qc / f"{task}_final.csv").open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(cols(task)) + ["source"])
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} dòng có kết luận; thiếu trọng tài {len(missing)}; {json.dumps(precision(rows), ensure_ascii=False)}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
