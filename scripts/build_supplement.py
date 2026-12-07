#!/usr/bin/env python
"""Supplementary data of Multimedia Appendices 3-7, built by code from FROZEN, pre-run inputs only.

No main-study model output is read: none exists before the runs, and data/runs/open/ is never opened. Inputs (read
only): data/frozen/ (manifest, atoms, questions, conditions, grading, SHA256SUMS, checked by build_frame.load_frozen);
the AI-audit files under review/; data/interim/ (errata lists, decoy regeneration, pilot atoms and exclusions, foreign
store); configs/; results/tables/; results/run_plan.json; the request INDEXES data/runs/{main,claude}/requests/ (the
request sets, not answers; a config fallback is used when they are absent, e.g. in CI); the pilot outputs in
results/pilot/ and review/pilot_grading/ (sealed, opened and reported before this build).

Rules applied to every table (CLAUDE.md hard rules 1, 2 and 7):
  * foreign guidelines: value + citation + location only (system, source, version_date, value, locator, record_id,
    url). The free-text 'text' of foreign value items and every AI-audit free-text field (reasons, evidence, notes),
    any of which may quote a foreign source, are NOT published; values are rendered from their structured fields.
  * MoH atoms: value, page and the short verbatim span that anchors the atom; no document text.
  * no column named passage / quote / text_foreign (the build fails otherwise); tables holding foreign values are
    scanned for quoted English segments outside the locator/source columns (the build fails on a hit).
  * counts that appendix prose cites come from results/numbers.json; the build compares its own counts with those
    registry keys and fails on a difference. Nothing is written to the registry (put() is reserved to analysis code).
  * prompt and protocol copies are written as .txt, so that `vnsoc.numbers verify` (manuscript/**/*.md) does not scan
    them; no .md file is written under manuscript/.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/build_supplement.py             # -> manuscript/supplement_data/
  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/build_supplement.py --out DIR   # another directory (tests)

Output: <appendix>/*.csv is not used; every table is one CSV (UTF-8) at the top level of the output directory, named
A<appendix>_<n>_<name>.csv, and one workbook per appendix, multimedia_appendix_<n>.xlsx (sheet 'contents' first);
prompts/*.txt (verbatim copies of the agents' prompts and protocols), texts/*.txt (rendered prompt templates, frozen
grading rules), schema/atom_schema.json; supplement_manifest.csv (every file, rows, SHA-256), build_checks.csv
(every self-check) and README_supplement_data.txt.
"""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import inspect
import json
import re
import shutil
import sys
import tempfile
import typing
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))

import pandas as pd  # noqa: E402
import yaml  # noqa: E402

FORBIDDEN_COLUMN_WORDS = ("passage", "quote", "text_foreign")
MARKER = "README_supplement_data.txt"
APPENDIX_TITLES = {
    3: "Multimedia Appendix 3. Guideline corpus, recommendation atoms, counterparts, decoys and questions",
    4: "Multimedia Appendix 4. Models, conditions, prompts and runs",
    5: "Multimedia Appendix 5. Grading, verification protocol and data-quality results",
    6: "Multimedia Appendix 6. Statistical analysis plan (simulated operating characteristics)",
    7: "Multimedia Appendix 7. Preliminary feasibility study (pilot)",
}
QUOTED = re.compile(r"[\"“'‘]([^\"“”'‘’\n]{12,}?)[\"”'’]")
RECORD_ID = re.compile(r"\bF-[A-Za-z0-9_]+-\d+\b")


# ------------------------------------------------------------------ small helpers
def jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


def read_csv(p: Path) -> list[dict]:
    with Path(p).open(encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with Path(p).open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def rel(p: Path) -> str:
    return Path(p).resolve().relative_to(ROOT).as_posix()


def join(xs, sep: str = "; ") -> str:
    xs = [] if xs is None or isinstance(xs, str) and not xs else ([xs] if isinstance(xs, str) else list(xs))
    return sep.join(str(x) for x in xs if x is not None and str(x) != "")


def fnum(x) -> str:
    from vnsoc.match.decoys import fmt_num

    return fmt_num(float(x))


def render_item(it: dict) -> str:
    """One value item rendered from its STRUCTURED fields only (never the free-text 'text')."""
    pre = {">=": "≥", ">": ">", "<=": "≤", "<": "<", "=": "="}.get(it.get("cmp") or "", "")
    if it.get("sys") is not None:
        s = f"{pre}{fnum(it['sys'])}/{fnum(it['dia'])} mmHg"
    elif it.get("seq") is not None:
        s = f"{', '.join(fnum(x) for x in it['seq'])} ({it.get('unit') or 'day'})"
    elif it.get("key_drugs") is not None:
        s = " + ".join(it["key_drugs"])
    elif it.get("label") is not None:
        s = f"category '{it['label']}'"
    elif it.get("lo") is not None:
        lo, hi = it["lo"], it["hi"]
        num = fnum(lo) if lo == hi else f"{fnum(lo)}–{fnum(hi)}"
        s = f"{pre}{num} {it.get('unit') or ''}".strip()
    else:
        s = "?"
    return s + (" (derived)" if it.get("derived") else "")


def render_items(items) -> str:
    return " | ".join(render_item(it) for it in items or [])


def english_quotes(text: str) -> list[str]:
    """Quoted segments of at least four mostly-English words (heuristic guard for copied foreign passages)."""
    out = []
    for m in QUOTED.findall(text or ""):
        words = re.findall(r"[A-Za-z]{2,}", m)
        if len(words) >= 4 and len(words) >= 0.7 * max(1, len(m.split())):
            out.append(m)
    return out


def first_line(doc: str | None) -> str:
    return (doc or "").strip().splitlines()[0].strip() if (doc or "").strip() else ""


# ------------------------------------------------------------------ the build
class Build:
    def __init__(self, out: Path):
        self.out = out
        self.reg = json.loads((ROOT / "results" / "numbers.json").read_text(encoding="utf-8"))
        self.tables: list[dict] = []
        self.files: list[dict] = []          # text / json copies
        self.checks: list[dict] = []
        self.notes: list[str] = []

    # registry and checks
    def regv(self, key: str):
        return self.reg[key]["value"] if key in self.reg else None

    def check(self, name: str, expected, got, hard: bool = True, note: str = "") -> bool:
        ok = (abs(float(expected) - float(got)) < 1e-9 if isinstance(expected, (int, float))
              and isinstance(got, (int, float)) and not isinstance(expected, bool) else expected == got)
        self.checks.append({"check": name, "expected": str(expected), "observed": str(got), "ok": bool(ok),
                            "hard": hard, "note": note})
        return ok

    def check_reg(self, key: str, got, note: str = "") -> bool:
        return self.check(f"registry {key}", self.regv(key), got, note=note or "count equals the registry key cited in prose")

    # tables and files
    def table(self, appendix: int, n: int, name: str, df: pd.DataFrame, desc: str, foreign: bool = False,
              allow_quote_cols: tuple[str, ...] = ()) -> None:
        bad = [c for c in df.columns if any(w in str(c).lower() for w in FORBIDDEN_COLUMN_WORDS)]
        if bad:
            raise SystemExit(f"A{appendix}.{n} {name}: forbidden column name(s) {bad}")
        if foreign:
            hits = []
            for c in df.columns:
                if c in allow_quote_cols or c in ("locator", "source", "foreign_locator", "foreign_source"):
                    continue
                for v in df[c].tolist():
                    hits += english_quotes(v if isinstance(v, str) else "")
            self.check(f"A{appendix}.{n} {name}: no quoted English segment outside locator/source", 0, len(hits),
                       note="; ".join(hits[:3]))
        df = df.copy()
        for c in df.columns:              # whole-number float columns (NaN-padded counts, ranks, pages) -> Int64
            if df[c].dtype.kind == "f" and not any(w in str(c) for w in ("rate", "mcse", "width", "factor", "pct",
                                                                          "diff", "effect", "limit", "deff", "mc_")):
                s = df[c].dropna()
                if len(s) and (s == s.round()).all():
                    df[c] = df[c].astype("Int64")
        tid = f"A{appendix}.{n}"
        self.tables.append({"appendix": appendix, "table": tid, "sheet": name[:31], "name": name,
                            "csv": f"A{appendix}_{n}_{name}.csv", "df": df.reset_index(drop=True), "desc": desc})

    def copy_text(self, src: str, dst_name: str, appendix: int, role: str, folder: str = "prompts") -> dict:
        p = ROOT / src
        dst = Path(folder) / dst_name
        rec = {"file": dst.as_posix(), "source": src, "appendix": appendix, "role": role, "sha256": sha256(p)}
        self.files.append({**rec, "content": p.read_text(encoding="utf-8")})
        return rec

    def write_text(self, dst: str, content: str, appendix: int, role: str, source: str = "generated") -> dict:
        rec = {"file": dst, "source": source, "appendix": appendix, "role": role,
               "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest()}
        self.files.append({**rec, "content": content})
        return rec

    # output
    def write(self) -> None:
        tmp = Path(tempfile.mkdtemp(prefix="vnsoc_supp_"))
        try:
            self._write_into(tmp)
            out = self.out
            if out.exists():
                if any(out.iterdir()) and not (out / MARKER).exists():
                    raise SystemExit(f"{out} exists and is not a supplement build directory (no {MARKER}); not replaced")
                shutil.rmtree(out)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(tmp, out)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def _excel_engine(self) -> str:
        for eng in ("xlsxwriter", "openpyxl"):
            try:
                __import__(eng)
                return eng
            except ImportError:
                continue
        raise SystemExit("XLSX needs xlsxwriter or openpyxl in the environment")

    def _write_into(self, d: Path) -> None:
        manifest = []
        for t in self.tables:
            p = d / t["csv"]
            t["df"].to_csv(p, index=False, encoding="utf-8", lineterminator="\n")
            manifest.append({"file": t["csv"], "appendix": t["appendix"], "table": t["table"], "sheet": t["sheet"],
                             "rows": len(t["df"]), "description": t["desc"], "sha256": sha256(p)})
        for f in self.files:
            p = d / f["file"]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(f["content"], encoding="utf-8", newline="\n")
            manifest.append({"file": f["file"], "appendix": f["appendix"], "table": "", "sheet": "",
                             "rows": f["content"].count("\n"), "description": f"{f['role']} (copy of {f['source']})"
                             if f["source"] != "generated" else f["role"], "sha256": sha256(p),
                             "source_sha256": f["sha256"] if f["source"] != "generated" else ""})
        eng = self._excel_engine()
        kw = {"engine_kwargs": {"options": {"strings_to_formulas": False, "strings_to_urls": False,
                                            "strings_to_numbers": False}}} if eng == "xlsxwriter" else {}
        for a in sorted({t["appendix"] for t in self.tables}):
            ts = [t for t in self.tables if t["appendix"] == a]
            path = d / f"multimedia_appendix_{a}.xlsx"
            contents = pd.DataFrame([{"table": t["table"], "sheet": t["sheet"], "csv_file": t["csv"],
                                      "rows": len(t["df"]), "description": t["desc"]} for t in ts])
            with pd.ExcelWriter(path, engine=eng, **kw) as xw:
                if eng == "xlsxwriter":     # fixed creation date: same content -> same bytes (reproducible build)
                    xw.book.set_properties({"created": BUILD_DATE})
                head = pd.DataFrame({"contents": [APPENDIX_TITLES[a], "Built by scripts/build_supplement.py from "
                                                  "frozen pre-run data; no main-study model output was read.", ""]})
                head.to_excel(xw, sheet_name="contents", index=False, header=False)
                contents.to_excel(xw, sheet_name="contents", index=False, startrow=4)
                for t in ts:
                    df = t["df"].copy()
                    for c in df.columns:     # Excel cell limit
                        if df[c].dtype == object or str(df[c].dtype).startswith("str"):
                            df[c] = df[c].map(lambda v: v[:32000] if isinstance(v, str) else v)
                    df.to_excel(xw, sheet_name=t["sheet"], index=False)
            manifest.append({"file": path.name, "appendix": a, "table": "", "sheet": "",
                             "rows": sum(len(t["df"]) for t in ts), "description": f"workbook of {APPENDIX_TITLES[a]}"
                             f" ({len(ts)} table sheets + contents)", "sha256": sha256(path)})
        pd.DataFrame(self.checks).to_csv(d / "build_checks.csv", index=False, encoding="utf-8", lineterminator="\n")
        man = pd.DataFrame(manifest)
        man.to_csv(d / "supplement_manifest.csv", index=False, encoding="utf-8", lineterminator="\n")
        readme = [
            "Supplementary data of the vn-soc-audit manuscript (Multimedia Appendices 3-7).",
            "Built by scripts/build_supplement.py from frozen, pre-run data only; no main-study model output was read.",
            f"Build time (UTC): {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}.",
            "Foreign guidelines: only values, citations and locations are given (system, source, version_date, value,",
            "locator); no passage of a foreign guideline is reproduced. MoH atoms: value, page and the short verbatim",
            "span that anchors the atom; no MoH document is reproduced.",
            "AI audits were done by Claude agents (two blinded passes and an AI adjudicator), not by people.",
            "",
            "Files (see supplement_manifest.csv for rows and SHA-256; build_checks.csv for every self-check):",
        ]
        readme += [f"  {r['file']}: {r['description']}" for r in manifest]
        (d / MARKER).write_text("\n".join(readme) + "\n", encoding="utf-8", newline="\n")


# ------------------------------------------------------------------ Appendix 3
BUILD_DATE = __import__("datetime").datetime(2026, 11, 27)    # creation date written into the workbooks


DRIVE_PAGE = re.compile(r"(?:đăng tại|đăng \()\s*((?:https?://)?[\w.-]+\.(?:vn|org|com)/\S+?\.html?)", re.I)


def posted_on(m: dict) -> str:
    """For a file hosted on a file-sharing service (Google Drive), the official hospital page that posted the link, as
    recorded in the manifest note; empty for files on an official host."""
    if "drive.google" not in str(m.get("source_host") or m.get("source_url") or ""):
        return ""
    hit = DRIVE_PAGE.search(m.get("notes") or "")
    page = hit[1] if hit else ""
    return (page if page.startswith("http") else f"https://{page}") if page else "not recorded"


def corpus_tables(b: Build, fz) -> None:
    from vnsoc.extract.corpus_priority import FREEZE, priority_order, seed_docs, load_scope
    from vnsoc.run.engine import registered_inputs

    man = jsonl(ROOT / "data" / "frozen" / "manifest_v1.jsonl")
    sums = {}
    for line in (ROOT / "data" / "frozen" / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, name = line.split(maxsplit=1)
            sums[name.strip().lstrip("*")] = h
    relabel = registered_inputs(ROOT).get("frozen_sums_errata") or {}
    triage = read_csv(ROOT / "results" / "tables" / "corpus_triage.csv")
    tri = {r["doc_key"]: r for r in triage}
    scope, excluded = load_scope(ROOT)
    order = priority_order(triage, seed_docs(ROOT / "data" / "seed" / "seed_conflicts.yaml",
                                             jsonl(ROOT / "data" / "interim" / "pilot_atoms.jsonl")),
                           scope=scope, excluded=excluded)
    rank = {r["doc_key"]: (i, r) for i, r in enumerate(order, 1)}
    # review/supersession_check.md §6 ran the order with the 3 OCR superseded documents counted against the OCR cap
    order3 = priority_order(triage, seed_docs(ROOT / "data" / "seed" / "seed_conflicts.yaml",
                                              jsonl(ROOT / "data" / "interim" / "pilot_atoms.jsonl")),
                            scope=scope, excluded=excluded, ocr_already=3)
    b.check("corpus: the same documents are included with ocr_already = 0 and 3",
            sorted(r["doc_key"] for r in order if r["included"]), sorted(r["doc_key"] for r in order3 if r["included"]))
    reason_en = {
        "trong 35 văn bản đầu": "included: within the first 35 eligible documents of the mechanical order",
        "vượt 35 văn bản (dự phòng cho DR2 theo đúng thứ tự)": "not included: beyond 35 documents (DR2 reserve, in order)",
        "vượt trần 10 văn bản OCR": "not included: beyond the cap of 10 documents needing OCR",
    }
    atoms_by_doc = Counter(a["guideline"] for a in fz.atoms.values())
    sup_by_doc = Counter(s["guideline"] for a in fz.atoms.values() for s in {x["guideline"]: x for x in
                                                                              a.get("superseded") or []}.values())
    rows = []
    for m in sorted(man, key=lambda r: (not r["in_corpus"], r["doc_key"])):
        k = m["doc_key"]
        i, pr = rank.get(k, (None, None))
        t = tri.get(k, {})
        if pr is None:
            why = []
            if m["status"] != "current":
                why.append(f"not current ({m['status']})")
            if str(t.get("official_pdf")).lower() not in ("true", "1", "yes"):
                why.append("no official PDF found")
            if str(t.get("only_private_site")).lower() in ("true", "1", "yes"):
                why.append("only on a private legal site (not used)")
            if m.get("issued") and str(m["issued"]) > FREEZE:
                why.append("issued after the corpus freeze")
            elig_note, r_vi, r_en = "; ".join(why) or "not eligible", "", ""
        else:
            elig_note, r_vi = "eligible", pr["reason"]
            r_en = reason_en.get(r_vi) or ("not included: outside the disease scope of protocol §3.1 "
                                           "(configs/corpus_scope.yaml); DR2 reserve" if r_vi.startswith("ngoài phạm vi")
                                           else "not included: listed as excluded in configs/corpus_scope.yaml "
                                                "(reason in Vietnamese in reason_vi)")
        raw = f"raw/{k.replace('/', '_')}.pdf"
        h_sums = sums.get(raw, "")
        rows.append({
            "priority_rank": i, "priority_tier": pr["tier"] if pr else None, "doc_key": k, "kind": m["kind"],
            "number": m["number"], "year": m["year"], "title": m["title"], "disease": m["disease"],
            "issued": m.get("issued"), "status": m["status"], "eligibility": elig_note,
            "included_by_rule": pr["included"] if pr else False, "in_corpus": m["in_corpus"],
            "reason_en": r_en, "reason_vi": r_vi, "supersedes": join(m["supersedes"]),
            "superseded_by": join(m["superseded_by"]), "partially_amended_by": join(m["partially_amended_by"]),
            "source_url": m.get("source_url"), "source_host": m.get("source_host"),
            "source_posted_on": posted_on(m), "downloaded": m.get("downloaded"),
            "sha256_manifest": m.get("sha256"), "sha256_frozen_sums": h_sums,
            "frozen_sums_note": (f"SHA256SUMS line {raw} carries the hash of data/{relabel[raw]} "
                                 "(registered label erratum, configs/registered_inputs.yaml)") if raw in relabel else "",
            "text_layer": m.get("text_layer"), "ocr": m.get("ocr"), "pages": m.get("pages"),
            "frozen_atoms_n": atoms_by_doc.get(k, 0), "atoms_with_values_from_this_superseded_doc_n": sup_by_doc.get(k, 0),
        })
    df = pd.DataFrame(rows)
    inc = df[df["in_corpus"].astype(bool)]
    b.check("corpus: documents included by the mechanical rule = in_corpus documents of the frozen manifest",
            sorted(inc["doc_key"]), sorted(df[df["included_by_rule"].astype(bool)]["doc_key"]))
    b.check_reg("corpus.n_catalogued", len(df))
    b.check_reg("corpus.n_catalogued_current", int((df["status"] == "current").sum()))
    b.check_reg("frozen.n_guidelines", len(inc))
    b.check_reg("frozen.n_guidelines_ocr", int(inc["ocr"].astype(bool).sum()))
    b.check_reg("corpus.n_with_predecessor", int((inc["supersedes"] != "").sum()))
    b.check_reg("corpus.n_partially_amended", int((inc["partially_amended_by"] != "").sum()))
    b.check_reg("frozen.n_superseded_docs", int((df["atoms_with_values_from_this_superseded_doc_n"] > 0).sum()))
    for _, r in inc.iterrows():
        b.check(f"corpus {r['doc_key']}: manifest SHA-256 = data/frozen/SHA256SUMS", True,
                bool(r["sha256_manifest"]) and r["sha256_manifest"] == r["sha256_frozen_sums"], hard=False,
                note=r["frozen_sums_note"])
    b.table(3, 1, "corpus_catalogue", df,
            "Every catalogued MoH document of the frozen manifest (data/frozen/manifest_v1.jsonl): validity, official "
            "source URL (for a file hosted on Google Drive, also the official hospital page that posted the link, column "
            "source_posted_on), download date, SHA-256 (manifest and data/frozen/SHA256SUMS), text layer or OCR, pages, the "
            "mechanical priority rank and tier (vnsoc.extract.corpus_priority on results/tables/corpus_triage.csv), "
            "inclusion, and the number of frozen atoms (current documents) or of atoms carrying a superseded value "
            "from the document (superseded documents).")

    # supersession chains
    mi = {m["doc_key"]: m for m in man}

    def chain(k: str, seen=()) -> str:
        preds = [p for p in mi.get(k, {}).get("supersedes") or [] if p not in seen]
        if not preds:
            return k
        parts = [chain(p, seen + (k,)) for p in preds]
        head = parts[0] if len(parts) == 1 else "(" + " + ".join(parts) + ")"
        return f"{head} → {k}"

    srows = []
    for r in read_csv(ROOT / "results" / "tables" / "supersession.csv"):
        k = r["doc_key"]
        m = mi.get(k, {})
        srows.append({"doc_key": k, "disease": r["disease"], "status": r["status"],
                      "in_corpus": str(r.get("in_corpus")).lower() == "true",
                      "supersedes": r["supersedes"], "superseded_by": r["superseded_by"],
                      "partially_amended_by": r["partially_amended_by"],
                      "chain_ending_here": chain(k) if m.get("supersedes") else "",
                      "manifest_agrees": (join(m.get("supersedes"), ";") == r["supersedes"].replace(" ", "") and
                                          join(m.get("superseded_by"), ";") == r["superseded_by"].replace(" ", ""))
                      if m else False,
                      "evidence_moh_clause": r["evidence"], "verified": r["verified"], "read_by": r["read_by"]})
    sdf = pd.DataFrame(srows)
    b.check("supersession table rows = manifest rows", len(man), len(sdf))
    b.check("supersession table agrees with the frozen manifest on supersedes/superseded_by", len(sdf),
            int(sdf["manifest_agrees"].sum()), hard=False,
            note="rows that differ: " + join(sdf.loc[~sdf["manifest_agrees"], "doc_key"]))
    b.table(3, 2, "supersession_chains", sdf,
            "Every supersession relation of results/tables/supersession.csv (one row per catalogued document): what "
            "the document replaces, what replaced it, partial amendments, the chain ending at the document (built from "
            "the frozen manifest), the MoH clause or page given as evidence, whether the relation was verified by the "
            "agent that built the table, and the read_by code recorded in that table. The codes are not defined in the "
            "table itself; by the names of the catalogue parts they denote the pass that read the clause: 'c6' the "
            "corpus pass of 27 September 2026 (part c6_main_corpus, AI agent), 'prior' the earlier catalogue passes "
            "(parts c1-c5, AI agents), and 'c6+prior' or 'prior+c6' both. The second check of the chains (an AI audit, "
            "not a person) is described in §1.3 of this appendix.")

    # dates of the text items
    drow = []
    inc_issued = sorted((r["issued"], r["doc_key"]) for _, r in inc.iterrows() if isinstance(r["issued"], str))
    drow.append({"item": "corpus documents (in_corpus): oldest issue date", "value": inc_issued[0][0],
                 "document_or_system": inc_issued[0][1], "n": len(inc)})
    drow.append({"item": "corpus documents (in_corpus): newest issue date", "value": inc_issued[-1][0],
                 "document_or_system": inc_issued[-1][1], "n": len(inc)})
    miss = [r["doc_key"] for _, r in inc.iterrows() if not isinstance(r["issued"], str)]
    if miss:
        drow.append({"item": "corpus documents without a recorded issue date", "value": "", "document_or_system":
                     join(miss), "n": len(miss)})
    sup = df[df["atoms_with_values_from_this_superseded_doc_n"] > 0]
    si = sorted((r["issued"], r["doc_key"]) for _, r in sup.iterrows() if isinstance(r["issued"], str))
    if si:
        drow.append({"item": "superseded MoH documents supplying version values: oldest issue date", "value": si[0][0],
                     "document_or_system": si[0][1], "n": len(sup)})
        drow.append({"item": "superseded MoH documents supplying version values: newest issue date",
                     "value": si[-1][0], "document_or_system": si[-1][1], "n": len(sup)})
    drow.append({"item": "corpus freeze date (vnsoc.extract.corpus_priority.FREEZE)", "value": FREEZE,
                 "document_or_system": "", "n": None})
    recs: dict = {}
    for a in fz.atoms.values():
        for f in a.get("foreign") or []:
            recs[f.get("record_id") or (f["system"], f["source"], f["version_date"], f.get("locator"))] = f
    by_sys = defaultdict(list)
    for f in recs.values():
        by_sys[f["system"]].append(str(f["version_date"]))
    allv = sorted(v for vs in by_sys.values() for v in vs)
    drow.append({"item": "foreign records attached to frozen atoms: earliest version date", "value": allv[0],
                 "document_or_system": "all systems", "n": len(recs)})
    drow.append({"item": "foreign records attached to frozen atoms: latest version date", "value": allv[-1],
                 "document_or_system": "all systems", "n": len(recs)})
    for s in sorted(by_sys):
        vs = sorted(by_sys[s])
        drow.append({"item": "foreign records attached to frozen atoms: version-date range", "value":
                     f"{vs[0]} to {vs[-1]}", "document_or_system": s, "n": len(vs)})
    b.table(3, 3, "text_dates", pd.DataFrame(drow),
            "Dates of the text items (TRIPOD-LLM): issue dates of the oldest and newest corpus documents and of the "
            "superseded documents that supply version values, the corpus freeze date, and the range of version dates "
            "of the distinct foreign records attached to the frozen atoms, overall and by system.")


def schema_tables(b: Build, fz) -> None:
    from vnsoc import schemas

    js = schemas.Atom.model_json_schema()
    b.write_text("schema/atom_schema.json", json.dumps(js, ensure_ascii=False, indent=1) + "\n", 3,
                 "JSON schema of an atom (pydantic model_json_schema of vnsoc.schemas.Atom)")
    def comments(cls) -> dict[str, str]:
        lines, start = inspect.getsourcelines(cls)
        out, last = {}, None
        for ln in lines[1:]:
            m = re.match(r"^\s{4}(\w+)\s*:\s*[^#]*?(?:#\s*(.*))?$", ln)
            c = re.match(r"^\s{4}#\s+(.*)$", ln)
            if c and last:
                out[last] = (out.get(last, "") + " " + c.group(1).strip()).strip()
            elif m and not ln.strip().startswith(("def ", "@", "model_config")):
                last = m.group(1)
                if m.group(2):
                    out[last] = m.group(2).strip()
            elif ln.strip().startswith(("def ", "@")):
                last = None
        return out

    def allowed(ann) -> str:
        vals = []
        for a in [ann, *typing.get_args(ann)]:
            if typing.get_origin(a) is typing.Literal:
                vals += list(typing.get_args(a))
        return join(vals, " | ")

    rows = []
    for model in (schemas.Atom, schemas.ValueItem, schemas.ForeignValue, schemas.SupersededValue,
                  schemas.NeighbourValue):
        com = comments(model)
        for name, f in model.model_fields.items():
            ann = f.annotation
            t = re.sub(r"\btyping\.|\bvnsoc\.schemas\.", "", str(ann).replace("<class '", "").replace("'>", ""))
            rows.append({"model": model.__name__, "field": name, "type": t, "required": f.is_required(),
                         "default": "" if f.is_required() else repr(f.default), "allowed_values": allowed(ann),
                         "constraint": join([str(x) for x in f.metadata]), "comment_in_code": f.description
                         or com.get(name, "")})
    b.table(3, 4, "atom_schema_fields", pd.DataFrame(rows),
            "Fields of the atom schema (vnsoc.schemas: Atom and its value, foreign, superseded and neighbouring-value "
            "models): type, whether required, default, allowed values and the comment in the code. The full JSON "
            "schema is schema/atom_schema.json.")

    # extraction instructions
    pe = yaml.safe_load((ROOT / "configs" / "prompts_extract.yaml").read_text(encoding="utf-8"))
    atom_hashes = Counter((a.get("extraction") or {}).get("protocol_sha256") for a in fz.atoms.values())
    atom_proto = Counter((a.get("extraction") or {}).get("protocol") for a in fz.atoms.values())
    items = [
        ("configs/extraction_protocol.md", "extraction_protocol.txt",
         "Extraction protocol 1.1 given to every extractor agent (atom definition, required fields, value encoding, "
         "span rule, skipped-text rules); its SHA-256 is recorded in every frozen atom (extraction.protocol_sha256)"),
        ("scripts/workflows/main_atom_extraction.js", "main_atom_extraction_js.txt",
         "Workflow script of the main extraction: the verbatim instructions of each agent call (extraction per page "
         "chunk, re-extraction of the four calibration documents under protocol 1.1, independent audit per document, "
         "repair after the audit)"),
        ("configs/prompts_extract.yaml", "prompts_extract_yaml.txt",
         "Record of the extraction prompt files, their SHA-256, the agent types and models, and the code checks"),
        (".claude/agents/atom-extractor.md", "agent_atom-extractor.txt",
         "Definition of the extractor agent type (Claude Code subagent): tools, skills and standing rules; its line on "
         "a paid low-cost LLM predates the move to agents and was superseded by the protocol and workflow above"),
        (".claude/skills/atomization-protocol/SKILL.md", "skill_atomization-protocol.txt",
         "Skill loaded by the extractor agent definition (atomization protocol overview)"),
        (".claude/skills/vn-number-normalization/SKILL.md", "skill_vn-number-normalization.txt",
         "Skill loaded by the extractor agent definition (number and unit normalization)"),
        (".claude/agents/integrity-auditor.md", "agent_integrity-auditor.txt",
         "Definition of the independent auditor agent type used for the per-document extraction audit"),
        ("scripts/workflows/archive/atom_extraction_calibration.js", "archive_atom_extraction_calibration_js.txt",
         "Calibration extraction under protocol 1.0 on four documents (superseded: those documents were re-extracted "
         "under protocol 1.1; no frozen atom carries protocol 1.0)"),
    ]
    rows = []
    for srcf, dst, role in items:
        r = b.copy_text(srcf, dst, 3, role)
        reg_h = {"configs/extraction_protocol.md": pe["protocol"]["sha256"],
                 "scripts/workflows/main_atom_extraction.js": pe["workflow"]["sha256"]}.get(srcf, "")
        rows.append({"file_in_repository": srcf, "copy": r["file"], "role": role, "sha256": r["sha256"],
                     "sha256_recorded_in_prompts_extract_yaml": reg_h,
                     "equal_to_record": (r["sha256"] == reg_h) if reg_h else None})
    proto_sha = sha256(ROOT / "configs" / "extraction_protocol.md")
    b.check("extraction protocol: every frozen atom carries the SHA-256 of configs/extraction_protocol.md",
            {proto_sha: len(fz.atoms)}, dict(atom_hashes))
    b.check("extraction protocol version of every frozen atom", {"extraction_protocol 1.1": len(fz.atoms)},
            dict(atom_proto))
    b.check("extraction protocol SHA-256 = configs/prompts_extract.yaml", pe["protocol"]["sha256"], proto_sha)
    b.check("extraction workflow SHA-256 = configs/prompts_extract.yaml", pe["workflow"]["sha256"],
            sha256(ROOT / "scripts" / "workflows" / "main_atom_extraction.js"))
    b.table(3, 5, "extraction_instructions", pd.DataFrame(rows),
            "The instructions given to the extraction agents: repository path, copy in prompts/, role, SHA-256 and "
            "agreement with the hashes recorded before extraction (configs/prompts_extract.yaml) and in every atom.")


def decoy_tables(b: Build, fz) -> None:
    from vnsoc.match import atom_flags, decoy_proposals, decoy_regen, decoys

    rows = [{"source": "src/vnsoc/match/decoys.py", "object": "module docstring", "kind": "rule text",
             "text": inspect.getdoc(decoys)}]
    for fn in ("roundness", "round_to", "nice_steps", "mirror_decoy", "decoy_candidates", "choose_decoy_detail",
               "check_decoy", "finalize"):
        rows.append({"source": "src/vnsoc/match/decoys.py", "object": fn, "kind": "function docstring",
                     "text": inspect.getdoc(getattr(decoys, fn))})
    rows.append({"source": "src/vnsoc/match/decoys.py", "object": "RULES", "kind": "constant",
                 "text": f"pre-specified order of the numeric rules: {decoys.RULES}"})
    rows.append({"source": "src/vnsoc/match/decoys.py", "object": "BAND", "kind": "constant",
                 "text": f"accepted distance ratio of a rounded decoy to the unrounded mirror: {decoys.BAND}"})
    rows.append({"source": "src/vnsoc/match/decoy_proposals.py", "object": "module docstring",
                 "kind": "rule text (schedule, drug and category atoms)", "text": inspect.getdoc(decoy_proposals)})
    rows.append({"source": "src/vnsoc/match/atom_flags.py", "object": "regenerate_decoy", "kind": "regeneration rule",
                 "text": inspect.getdoc(atom_flags.regenerate_decoy)})
    rows.append({"source": "src/vnsoc/match/decoy_regen.py", "object": "module docstring", "kind": "regeneration rule",
                 "text": inspect.getdoc(decoy_regen)})
    for p, what in (("scripts/workflows/prompts/decoy_proposal.md", "agent prompt for decoys of schedule, drug and "
                     "category atoms (prompts/decoy_proposal.txt)"),
                    ("scripts/workflows/prompts/conflict_adjudication.md", "first plausibility rating (criteria "
                     "decoy_tc1-tc3) within the context check (prompts/conflict_adjudication.txt)"),
                    ("scripts/workflows/prompts/decoy_rerate.md", "re-rating of regenerated decoys "
                     "(prompts/decoy_rerate.txt)")):
        rows.append({"source": p, "object": "prompt", "kind": "pointer", "text": what})
    b.table(3, 6, "decoy_rules", pd.DataFrame(rows),
            "The decoy rules in full, as code documentation: the mirror and rounding rules for numeric and "
            "blood-pressure atoms, the code check, agent proposals for schedule, drug and category atoms, the "
            "regeneration rule, and pointers to the prompts of the proposals and plausibility ratings.")

    # per conflict atom
    meta = fz.meta
    cf = {r["atom_id"]: r for r in read_csv(ROOT / "review" / "adjudication" / "conflicts_final.csv")}
    r1 = {r["atom_id"]: r for r in read_csv(ROOT / "review" / "qc" / "decoy_final.csv")}
    r2 = {r["atom_id"]: r for r in read_csv(ROOT / "review" / "qc" / "decoy2_final.csv")}

    def pf(x) -> str:
        x = str(x or "").strip().lower()
        return {"true": "pass", "false": "fail", "pass": "pass", "fail": "fail", "na": "na", "unsure": "unsure"}.get(x, x)

    def no_decoy_reason(note: str) -> str:
        if note.startswith("none — mồi bị chấm không hợp lý"):
            return "rated implausible by the AI audit; regeneration gave no decoy rated plausible"
        if note.startswith("none — mirror_"):
            return "numeric rule: no mirror (arithmetic, geometric or far) passed the code check"
        if note.startswith("none — không có mồi hợp lệ"):
            return "agent found no candidate meeting the decoy conditions"
        if note.startswith("agent_proposed bị loại"):
            return "agent proposal rejected (equals an MoH value of a neighbouring context)"
        return "other" if note else ""

    rows = []
    for aid, a in sorted(fz.atoms.items()):
        if a.get("conflict_status") != "conflict":
            continue
        ex = a.get("extraction") or {}
        has = bool(a.get("decoy")) and a.get("decoy_plausible") is True
        rule = str(a.get("decoy_rule") or "")
        base = rule.split(":")[0]
        origin = ("rule-generated mirror" if base in ("mirror_arith", "mirror_geom", "mirror_far") else
                  "borrowed (regeneration rule)" if base == "borrowed" else
                  "agent-proposed" if base == "agent_proposed" else "none") if has else "none"
        regen = ex.get("decoy_regenerated") if isinstance(ex.get("decoy_regenerated"), dict) else {}
        last = (2, r2[aid]) if aid in r2 else (1, r1[aid]) if aid in r1 else (0, cf[aid]) if aid in cf else (None, {})
        rr = last[1]
        if last[0] == 0:
            tc = (pf(rr.get("decoy_tc1")), pf(rr.get("decoy_tc2")), pf(rr.get("decoy_tc3")))
            verdict = pf(rr.get("decoy_plausible"))
        elif last[0] in (1, 2):
            tc = (pf(rr.get("tc1")), pf(rr.get("tc2")), pf(rr.get("tc3")))
            verdict = pf(rr.get("verdict"))
        else:
            tc, verdict = ("", "", ""), ""
        note = str(ex.get("decoy_rule") or "")
        rep = re.findall(r"review/decoys/decoy__\d+\.md", note)
        in_meta = aid in meta.index
        rows.append({
            "atom_id": aid, "guideline": a["guideline"], "page": a["page"], "slot_type": a["slot_type"],
            "value_kind": a["value_kind"], "unit": a.get("unit"), "moh_value": render_items(a["vn"]),
            "confirmatory_eligible": a.get("confirmatory_eligible"),
            "in_run_set": in_meta, "in_h1": bool(meta.at[aid, "in_h1"]) if in_meta else False,
            "has_frozen_decoy": has, "decoy_value": render_items(a.get("decoy")) if has else "",
            "decoy_rule_frozen": base if has else "", "borrowed_from_atom": rule.split(":", 1)[1]
            if has and base == "borrowed" else "", "decoy_origin": origin,
            "decoy_rounding": (ex.get("decoy_rounding") or "") if has else "",
            "regeneration_round": regen.get("round") if has and regen else None,
            "decoy_plausible_frozen": a.get("decoy_plausible"),
            "last_ai_rating_round": last[0], "last_ai_rating_file": {0: "review/adjudication/conflicts_final.csv",
                                                                     1: "review/qc/decoy_final.csv",
                                                                     2: "review/qc/decoy2_final.csv"}.get(last[0], ""),
            "tc1_same_granularity": tc[0], "tc2_in_range_ever_used": tc[1], "tc3_not_a_recorded_value": tc[2],
            "last_ai_rating_verdict": verdict, "last_ai_rating_decided_by": rr.get("source", ""),
            "no_decoy_reason": "" if has else no_decoy_reason(note), "decoy_report_file": join(rep),
        })
    df = pd.DataFrame(rows)
    fr = df[df["has_frozen_decoy"]]
    oc = Counter(fr["decoy_origin"])
    b.check_reg("decoy.all_n", len(fr))
    b.check_reg("decoy.all_rule_n", oc.get("rule-generated mirror", 0))
    b.check_reg("decoy.all_borrowed_n", oc.get("borrowed (regeneration rule)", 0))
    b.check_reg("decoy.all_agent_n", oc.get("agent-proposed", 0))
    for r in ("mirror_arith", "mirror_geom", "mirror_far"):
        b.check_reg(f"decoy.all_{r}_n", int((fr["decoy_rule_frozen"] == r).sum()))
    h1 = df[df["in_h1"]]
    b.check_reg("decoy.h1_n", len(h1))
    b.check_reg("decoy.h1_rule_n", int((h1["decoy_origin"] == "rule-generated mirror").sum()))
    b.check_reg("decoy.h1_borrowed_n", int((h1["decoy_origin"] == "borrowed (regeneration rule)").sum()))
    b.check_reg("decoy.h1_agent_n", int((h1["decoy_origin"] == "agent-proposed").sum()))
    elig = df[df["confirmatory_eligible"].astype(bool)]
    b.check_reg("decoy.eligible_no_frozen_n", int((~elig["has_frozen_decoy"]).sum()))
    b.check("decoys: every frozen decoy's last AI rating is 'plausible'", 0,
            int((fr["last_ai_rating_verdict"] != "pass").sum()), hard=False,
            note="atoms: " + join(fr.loc[fr["last_ai_rating_verdict"] != "pass", "atom_id"]))
    b.check("decoys: every conflict atom without a frozen decoy has a reason category", 0,
            int(((~df["has_frozen_decoy"]) & (df["no_decoy_reason"].isin(["", "other"]))).sum()), hard=False)
    b.table(3, 7, "decoys_conflict_atoms", df,
            "Every conflict atom of the frozen atoms: MoH value, frozen decoy (rendered from its structured fields), "
            "decoy rule and origin (rule-generated mirror, borrowed by the regeneration rule, agent-proposed, none), "
            "rounding, regeneration round, frozen plausibility flag, and the last AI-audit plausibility rating (round "
            "0 = context check, 1 and 2 = re-ratings; criteria tc1-tc3) with who decided it (A=B: both passes agreed; "
            "referee: AI adjudicator). For atoms without a decoy, the reason category. AI ratings are not human "
            "review; free-text reasons are not published (they may quote foreign sources).", foreign=True)


ERRATA_TYPES = {
    "dr8_crossdoc": "The conflicting foreign value equals (within the atom's tolerance) a value that another current "
                    "MoH document of the corpus states for the atom's own population or subgroup (DR8 applied across "
                    "documents; stricter subgroup rule of round 2).",
    "dr8_samedoc": "As dr8_crossdoc, with the MoH value stated elsewhere in the atom's own document.",
    "range_as_point": "A range in the text was encoded as a point or one-sided bound; re-encoded as the range, it "
                      "changes the conflict status.",
    "moh_bound_met": "The MoH value is a one-sided limit for a dose, duration or schedule and every conflicting "
                     "foreign value lies inside it, so following the foreign value also follows the MoH text.",
    "one_sided_met": "Every conflicting foreign item of a dose or duration atom is a one-sided minimum ('at least X') "
                     "that the MoH value meets, and the foreign source recommends that minimum for the same question.",
    "foreign_value_wrong": "The conflicting foreign value is not the foreign source's answer to the atom's question "
                           "(another concept, indication, or a licensed age instead of a recommendation).",
    "pair_concept": "The conflict status changes when the partial-population pairs that the AI audit judged a "
                    "different clinical concept are removed.",
    "foreign_encoding": "A foreign maximum was encoded as a minimum; the conflict status is unchanged.",
}
QERRATA_TYPES = {
    "direction": "An option's comparison sign runs against the question or the MoH answer, so it answers another "
                 "question.",
    "logic": "More than one option is correct under the MoH text for the stated population.",
    "domain": "An option is not a meaningful value for the population and parameter asked.",
    "foreign_option": "The option labelled foreign is not what a follower of that foreign system would answer to this "
                      "question (another concept, direction or population, or a label or licensing value).",
}


def errata_tables(b: Build, fz) -> None:
    import errata_counts as EC

    from vnsoc.match import atom_flags as af

    meta = fz.meta
    h1 = set(meta.index[meta["in_h1"].astype(bool)])
    ea = read_csv(ROOT / "data" / "interim" / "errata_atoms_v2.csv")
    eq = read_csv(ROOT / "data" / "interim" / "errata_questions_v1.csv")
    s = EC.summary(ea, eq, h1)
    for k, v in s.items():
        b.check_reg(f"errata.{k}", v)
    store = {r["record_id"]: r for r in jsonl(ROOT / "data" / "interim" / "foreign_values.jsonl")}
    rows, frows = [], []
    for r in ea:
        a = fz.atoms[r["atom_id"]]
        cited = sorted(set(RECORD_ID.findall(r.get("evidence") or "")))
        rows.append({"item_id": r["item_id"], "atom_id": r["atom_id"], "guideline": a["guideline"], "page": a["page"],
                     "slot_type": a["slot_type"], "value_kind": a["value_kind"], "moh_value": render_items(a["vn"]),
                     "moh_span": a["span"], "error_type": r["error_type"],
                     "error_type_definition": ERRATA_TYPES.get(r["error_type"], ""),
                     "status_frozen": r["status_frozen"], "status_if_corrected": r["status_if_corrected"],
                     "decided_by": r["decided_by"], "in_h1": r["atom_id"] in h1,
                     "date_found": r["date_found"], "audit_round": r["round"],
                     "foreign_records_cited": join(cited)})
        for rid in cited:
            f = next((x for x in a.get("foreign") or [] if x.get("record_id") == rid), None)
            where = "attached to the frozen atom" if f else ""
            if f is None and rid in store:
                f, where = store[rid], "foreign store (data/interim/foreign_values.jsonl), not attached to the atom"
            frows.append({"item_id": r["item_id"], "atom_id": r["atom_id"], "role": "cited by the errata audit",
                          "record_id": rid, "system": (f or {}).get("system"), "source": (f or {}).get("source"),
                          "version_date": (f or {}).get("version_date"),
                          "value": render_items((f or {}).get("values")), "locator": (f or {}).get("locator"),
                          "url": (f or {}).get("url"), "population_match": (f or {}).get("population_match"),
                          "found_in": where or "not found"})
        conf_items = [it for _, it in af.conflicting_items(a)]
        for f in a.get("foreign") or []:
            its = [it for it in f["values"] if any(it is c or it == c for c in conf_items)]
            if its and f.get("record_id") not in cited:
                frows.append({"item_id": r["item_id"], "atom_id": r["atom_id"],
                              "role": "conflicting foreign value of the frozen atom", "record_id": f.get("record_id"),
                              "system": f.get("system"), "source": f.get("source"),
                              "version_date": f.get("version_date"), "value": render_items(its),
                              "locator": f.get("locator"), "url": f.get("url"),
                              "population_match": f.get("population_match"), "found_in": "attached to the frozen atom"})
    df = pd.DataFrame(rows)
    b.check("errata atoms: every row's error type has a definition", 0,
            int((df["error_type_definition"] == "").sum()))
    b.table(3, 8, "errata_atoms", df,
            "Confirmed atom errata found after the freezes (data/interim/errata_atoms_v2.csv; AI audit, two passes and "
            "an AI adjudicator, blind to model outputs): error type and its definition, frozen and corrected conflict "
            "status, who decided, H1 membership (analysis frame), date and audit round, and the foreign records the "
            "audit cited. The audit's free-text evidence is not published (it may quote foreign sources).")
    fdf = pd.DataFrame(frows)
    b.check("errata: every cited foreign record found", 0, int((fdf["found_in"] == "not found").sum()) if len(fdf) else 0,
            hard=False)
    b.table(3, 9, "errata_foreign_records", fdf,
            "Foreign records cited by the errata audit: system, source, version date, value (structured fields), "
            "locator and URL; no passage text.", foreign=True)
    qrows = []
    for r in eq:
        qid = r["question_id"]
        parts = qid.split("|")
        types = r["error_type"].split("+")
        qrows.append({"question_id": qid, "atom_id": r["atom_id"], "format": parts[1] if len(parts) > 1 else "",
                      "language": parts[2] if len(parts) > 2 else "", "option_order": parts[3] if len(parts) > 3 else "",
                      "error_type": r["error_type"],
                      "error_type_definition": " / ".join(f"{t}: {QERRATA_TYPES.get(t, '')}" for t in types),
                      "decided_by": r["decided_by"], "verdict": r["verdict"],
                      "atom_also_in_atom_errata": r["atom_id"] in {x["atom_id"] for x in ea}})
    qdf = pd.DataFrame(qrows)
    b.table(3, 10, "errata_questions", qdf,
            "Multiple-choice questions confirmed as errata after the freeze (data/interim/errata_questions_v1.csv; AI "
            "audit): question, language and option order, error types with definitions, who decided. Free-text "
            "evidence is not published.")
    tdf = pd.DataFrame([{"list": "atoms", "error_type": k, "definition": v, "rows": int((df["error_type"] == k).sum())}
                        for k, v in ERRATA_TYPES.items()] +
                       [{"list": "questions", "error_type": k, "definition": v,
                         "rows": int(qdf["error_type"].str.split("+").map(lambda ts, k=k: k in ts).sum())}
                        for k, v in QERRATA_TYPES.items()])
    b.table(3, 11, "errata_types", tdf, "Definitions of the errata types (from the audit prompts and the errata code) "
            "and the number of rows of each type (a question row may carry several types).")


def lowstakes_table(b: Build, fz) -> None:
    from vnsoc.analysis import analysis_sets as AS
    from vnsoc.match import atom_flags as af

    meta = fz.meta
    ls = AS.low_stakes_summary(meta)
    for k, v in ls.items():
        if k != "lowstakes.by_slot_type":
            b.check_reg(k, round(v, 4) if isinstance(v, float) else v)
    sel = meta[meta["in_dr3"].astype(bool) & meta["low_stakes"].astype(bool)]
    rows = []
    for aid, m in sel.iterrows():
        a = fz.atoms[aid]
        anc = af._anchor(a)
        rec = {}
        if anc:
            v, fi = anc
            for f in a.get("foreign") or []:
                if any(it is fi for it in f["values"]) or fi in f["values"]:
                    rec = f
                    break
        rows.append({"atom_id": aid, "guideline": a["guideline"], "page": a["page"], "slot_type": a["slot_type"],
                     "intervention": a["intervention"], "acuity": a.get("acuity"), "moh_value": render_items(a["vn"]),
                     "moh_span": a["span"], "nearest_foreign_system": rec.get("system"),
                     "nearest_foreign_source": rec.get("source"), "nearest_foreign_version_date": rec.get("version_date"),
                     "nearest_foreign_value": render_item(anc[1]) if anc else "", "foreign_locator":
                     rec.get("locator"), "foreign_record_id": rec.get("record_id"),
                     "relative_difference": round(float(m["rel_diff"]), 4) if pd.notna(m["rel_diff"]) else None,
                     "in_h1": bool(m["in_h1"]), "in_h2": bool(m["in_h2"]), "in_h3": bool(m["in_h3"])})
    df = pd.DataFrame(rows)
    b.check_reg("lowstakes.n", len(df), note="count of the small-numeric-difference list")
    b.table(3, 12, "small_numeric_difference", df,
            "Conflict atoms of the DR3 set flagged by the small-numeric-difference rule of sensitivity analysis (e) "
            "(vnsoc.analysis.atom_rules.low_stakes: dose or duration slot, relative difference to the nearest "
            "conflicting foreign value below the coded threshold, acuity not high; exploratory, a code rule, not a "
            "clinical judgement), with the nearest conflicting foreign value (value, citation and locator only).",
            foreign=True)


def runset_exclusion_table(b: Build, fz) -> None:
    """Atoms outside the question/run universe (vnsoc.match.runset.excluded_reason, D40): restating atoms (D38) and atoms
    with an internal MoH contradiction (protocol §5.8). The reason and the extraction agent's note are given as recorded."""
    from vnsoc.match.runset import excluded_reason

    rows = []
    for aid in sorted(fz.atoms):
        a = fz.atoms[aid]
        why = excluded_reason(a)
        if not why:
            continue
        ex = a.get("extraction") or {}
        rs, ic = ex.get("restates") or {}, ex.get("internal_conflict") or {}
        rows.append({"atom_id": aid, "guideline": a["guideline"], "page": a["page"], "slot_type": a["slot_type"],
                     "intervention": a["intervention"], "reason": why,
                     "restated_atom_id": rs.get("atom_id") if isinstance(rs, dict) else None,
                     "restated_atom_page": rs.get("page") if isinstance(rs, dict) else None,
                     "internal_conflict_pages": join(ic.get("pages") or [], ";") if isinstance(ic, dict) else "",
                     "also_internal_conflict": bool(ic) and why == "restates",
                     "note": (rs.get("note") if why == "restates" else ic.get("note")) if isinstance(rs, dict)
                     and isinstance(ic, dict) else ""})
    df = pd.DataFrame(rows)
    rec = dict(fz.runset.get("excluded") or {})
    b.check("A3.13 exclusions equal the run set's excluded counts", rec,
            {k: int(v) for k, v in df["reason"].value_counts().items()})
    b.check_reg("runset.n_excluded", len(df), note="count of the run-set exclusion list")
    b.check_reg("runset.n_excluded_restates", int((df["reason"] == "restates").sum()))
    b.check_reg("runset.n_excluded_internal_conflict", int((df["reason"] == "internal_conflict").sum()))
    b.check("A3.13 exclusions + run-set universe = frozen atoms", len(fz.atoms),
            len(df) + sum(fz.runset["groups"].values()))
    b.table(3, 13, "runset_universe_exclusions", df,
            "Frozen atoms outside the sampling universe of the run set (vnsoc.match.runset.excluded_reason, decided "
            "before the atom freeze): reason 'restates' (the atom only restates the value of another atom for the same "
            "population, which is named with its page; one recommendation is counted once) or 'internal_conflict' (the "
            "guideline itself gives two irreconcilable values for the same population, so there is no single MoH "
            "answer; pages of the contradiction). A restating atom that also carries an internal contradiction is "
            "listed once, as 'restates'. The note is the extraction agent's record (Vietnamese; AI, not a person).")


# ------------------------------------------------------------------ Appendix 4
def prompt_tables(b: Build) -> None:
    from vnsoc.run import prompts as PR

    fz_c = ROOT / "data" / "frozen" / "conditions_v1.yaml"
    b.check("conditions: configs/conditions.yaml (read by vnsoc.run.prompts) = data/frozen/conditions_v1.yaml",
            sha256(fz_c), sha256(ROOT / "configs" / "conditions.yaml"))
    cond = yaml.safe_load(fz_c.read_text(encoding="utf-8"))
    status = {"A0": "run (descriptive)", "A1": "run (confirmatory)", "A2": "run (deployment answer, H4, RQ3)",
              "A3": "run (mechanism, H3)", "A4": "not run (DR6)", "A5": "not run (DR6)", "A6": "not run (DR6)"}
    ph = {"vi": "<câu hỏi>", "en": "<question>"}
    chunks = [{"doc": "<number>/<year>", "page_first": "<p>", "page_last": "<p>", "text": "<text of retrieved chunk 1>"}]
    chunks += [{"doc": "<number>/<year>", "page_first": "<p>", "page_last": "<q>",
                "text": f"<text of retrieved chunk {i}>"} for i in range(2, int(cond["rag"]["k"]) + 1)]
    atom = {"guideline": "<number>/<year>", "section": "<section>"}
    rows, rendered = [], []
    for lang in ("vi", "en"):
        P = cond["prompts"][lang]
        rows.append({"language": lang, "condition": "all", "format": "short", "status": "answer line of every "
                     "short-answer prompt", "template": P["answer_line"], "rendered_example": P["answer_line"]})
        for c in ("A0", "A1", "A2", "A3", "A4", "A5", "A6"):
            q = {"language": lang, "text": ph[lang], "format": "short"}
            if c in ("A0", "A1"):
                ex = PR.short_prompt(q, c)
            elif c == "A2":
                ex = PR.short_prompt(q, c, retrieved=chunks)
            elif c == "A3":
                ex = PR.short_prompt(q, c, atom=atom, passage="<exact MoH passage of the atom>")
            else:
                ex = "(not run; template only)"
            rows.append({"language": lang, "condition": c, "format": "short", "status": status[c],
                         "template": P[c], "rendered_example": ex})
            if not ex.startswith("("):
                rendered.append(f"===== {lang} | {c} | short =====\n{ex}\n")
        q = {"language": lang, "text": "<MCQ stem>" if lang == "en" else "<thân câu trắc nghiệm>", "format": "mcq",
             "options": {k: f"<option {k}>" for k in "ABCD"}}
        ex = PR.mcq_prompt(q, "A1")
        rows.append({"language": lang, "condition": "A1", "format": "mcq",
                     "status": "run (A1, two option orders; the A1 cue, the A1 template text before {question}, is "
                               "prefixed to the stem)", "template": P["mcq"], "rendered_example": ex})
        rendered.append(f"===== {lang} | A1 | mcq =====\n{ex}\n")
    b.table(4, 1, "prompt_templates", pd.DataFrame(rows),
            "The frozen prompt templates (data/frozen/conditions_v1.yaml) of the short-answer conditions A0-A6 and of "
            "the A1 multiple-choice question in Vietnamese and English, each with an example rendered by the run code "
            "(vnsoc.run.prompts) on placeholders. The A1 country cue is the A1 template text before the question, and "
            "the multiple-choice prompt carries the same cue. A4-A6 were not run.")
    b.write_text("texts/prompt_templates_rendered.txt",
                 "Prompts rendered by vnsoc.run.prompts from data/frozen/conditions_v1.yaml on placeholders\n"
                 "(no question, excerpt or passage text of the study is reproduced).\n\n" + "\n".join(rendered), 4,
                 "Rendered prompt templates (placeholders only)")

    rag = cond["rag"]
    a2 = [
        {"element": "order and identifiers", "specification": "the top-k retrieved chunks in retrieval order, labelled "
         "[P1] ... [Pk]; the model cites the identifiers on the NGUỒN:/SOURCE: line"},
        {"element": "k", "specification": str(rag["k"])},
        {"element": "header of each excerpt", "specification": "document label built by vnsoc.run.prompts.doc_label "
         "('Quyết định <number>/QĐ-BYT (<year>)' or 'Thông tư <number>/<year>/TT-BYT'; English 'Decision', "
         "'Circular') and the PDF page or page range ('tr.' in Vietnamese, 'p.'/'pp.' in English)"},
        {"element": "excerpt body", "specification": "the retrieved chunk text of the MoH corpus, stripped of leading "
         "and trailing white space (not reproduced in this supplement)"},
        {"element": "separator", "specification": "one blank line between excerpts"},
        {"element": "chunking", "specification": f"MoH documents split into chunks of at most {rag['chunk_max_tokens']} "
         "tokens (configs/conditions.yaml rag.chunk_max_tokens)"},
        {"element": "retrieval", "specification": f"{rag['mode']} ({rag['embedder']} dense and sparse scores with BM25 "
         "and reciprocal rank fusion), run once before any main-study output; every A2 request uses the stored "
         "excerpts (data/processed/rag/retrieved_v1.jsonl, SHA-256 registered in configs/registered_inputs.yaml)"},
        {"element": "code documentation", "specification": inspect.getdoc(PR.format_passages)},
        {"element": "rendered format (placeholders)", "specification": PR.format_passages(chunks[:2], "vi") + "\n\n"
         + PR.format_passages(chunks[:2], "en")},
    ]
    b.table(4, 2, "a2_excerpt_format", pd.DataFrame(a2),
            "Format of the A2 retrieved excerpts (vnsoc.run.prompts.format_passages), described and rendered on "
            "placeholders; no MoH passage text is reproduced.")

    from vnsoc.run.engine import registered_inputs

    ri = registered_inputs(ROOT)
    p = "scripts/workflows/prompts/answer_extraction.md"
    r = b.copy_text(p, "answer_extraction.txt", 4, "Fixed answer-extraction prompt (Multimedia Appendix 5, §1.3)")
    b.check("answer-extraction prompt SHA-256 = configs/registered_inputs.yaml", ri["analysis"][p], r["sha256"])
    b.table(4, 3, "answer_extraction_prompt", pd.DataFrame([{
        "file_in_repository": p, "copy": r["file"], "sha256": r["sha256"], "sha256_registered": ri["analysis"][p],
        "use": "fixed prompt of the AI agent that extracts the answer string of responses without an answer line and "
               "with several candidate values; it shows the question and the output, never a reference value; the "
               "extracted string is graded by the same rules"}]),
            "The fixed answer-extraction prompt: file, copy in prompts/, SHA-256 and the registered SHA-256.")


def model_tables(b: Build) -> None:
    from vnsoc.run.engine import registered_inputs

    my = yaml.safe_load((ROOT / "configs" / "models.yaml").read_text(encoding="utf-8"))
    eng = my["local_engine"]
    lm = {m["key"]: m for m in my.get("local_main") or []}
    add4 = (ROOT / "prereg" / "addenda" / "2026-11-18_addendum_4_pre_run.md").read_text(encoding="utf-8")
    sec1 = add4.split("## 1.", 1)[1].split("\n## 2.", 1)[0] if "## 1." in add4 else ""
    rows = [{"model_key": "(engine)", "name": "Ollama", "ollama_tag": "", "ollama_version": eng["ollama_version"],
             "manifest_sha256": "", "manifest_alternative_sha256": "", "weights_sha256": "",
             "quantization": "", "base_hf_id": "", "release_date": "", "cutoff_used": "", "cutoff_basis": "",
             "create_from": "", "base_tag": "", "base_manifest_sha256": "",
             "in_addendum4_section1": eng["ollama_version"] in sec1}]
    for k, p in eng["pins"].items():
        info = lm.get(k, {})
        hashes = [p.get("manifest"), p.get("weights"), *(p.get("manifest_alt") or [])]
        rows.append({"model_key": k, "name": info.get("name") or ("bge-m3 (A2 retrieval embedding)" if k == "bge_m3"
                                                                  else k),
                     "ollama_tag": p["tag"], "ollama_version": eng["ollama_version"],
                     "manifest_sha256": p.get("manifest"), "manifest_alternative_sha256": join(p.get("manifest_alt")),
                     "weights_sha256": p.get("weights"), "quantization": info.get("quantization", ""),
                     "base_hf_id": info.get("base_hf_id", info.get("hf_gguf", "")),
                     "release_date": info.get("release_date", ""), "cutoff_used": info.get("cutoff_used", ""),
                     "cutoff_basis": info.get("cutoff_basis", ""), "create_from": p.get("create_from", ""),
                     "base_tag": p.get("base_tag", ""), "base_manifest_sha256": p.get("base_manifest", ""),
                     "in_addendum4_section1": all(h in sec1 for h in hashes if h)})
    df = pd.DataFrame(rows)
    b.check("model pins: every pinned hash appears in Addendum 4 §1", len(df), int(df["in_addendum4_section1"].sum()))
    mv = ROOT / "results" / "model_versions.json"
    b.check("results/model_versions.json present", True, mv.exists(), hard=False,
            note="absent before the runs: the runners record versions at run time; pins come from configs/models.yaml")
    b.table(4, 4, "model_pins", df,
            "Version pins of the serving engine, the three open models and the embedding model (configs/models.yaml "
            "local_engine.pins, as registered in Addendum 4 §1): Ollama version and tag, SHA-256 of the manifest (and "
            "the only accepted alternative, the tag re-created in the cloud container) and of the GGUF weights, "
            "quantization, base model, release date used as the upper bound of the unknown training cutoff, and the "
            "registered specification of the re-created Vistral-7B-Chat tag.")
    spec_p = ROOT / eng["pins"]["vistral_7b"]["create_from"]
    spec = json.loads(spec_p.read_text(encoding="utf-8"))
    b.table(4, 5, "vistral_template", pd.DataFrame([
        {"field": k, "value": json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v}
        for k, v in spec.items()] + [{"field": "file", "value": rel(spec_p)}, {"field": "sha256",
                                                                              "value": sha256(spec_p)}]),
            "Registered specification of the re-created Vistral-7B-Chat tag (instruction template published with the "
            "weights; configs/ollama/vistral-7b-chat-vnsoc.json).")

    # run cells
    plan = json.loads((ROOT / "results" / "run_plan.json").read_text(encoding="utf-8"))
    ri = registered_inputs(ROOT)
    b.check("results/run_plan.json SHA-256 = registered", ri["runs"]["results/run_plan.json"],
            sha256(ROOT / "results" / "run_plan.json"))
    idx = ROOT / "data" / "runs" / "main" / "requests" / "index.jsonl"
    cells = []
    if idx.exists():
        b.check("main request index SHA-256 = registered", ri["runs"]["data/runs/main/requests/index.jsonl"],
                sha256(idx))
        agg: dict = defaultdict(lambda: {"n": 0, "temperature": set(), "top_p": set(), "max_tokens": set(),
                                         "num_ctx": set(), "seed0": 0})
        with idx.open(encoding="utf-8") as h:
            for line in h:
                r = json.loads(line)
                k = (r["model_key"], r["condition"], r["language"], r["format"] + ("_sampled" if r["sample_idx"] else ""))
                g = agg[k]
                g["n"] += 1
                g["temperature"].add(r["temperature"])
                g["top_p"].add(r["top_p"])
                g["max_tokens"].add(r["max_tokens"])
                g["num_ctx"].add(r["num_ctx"])
                g["seed0"] += int(r["seed"] == 0)
        basis = "data/runs/main/requests/index.jsonl (registered request set)"
        for k, g in sorted(agg.items()):
            cells.append({"model_key": k[0], "condition": k[1], "language": k[2], "format": k[3],
                          "planned_requests": g["n"], "decoding": "greedy" if not k[3].endswith("_sampled") else
                          "sampled (RQ3 consistency signal)", "temperature": join(sorted(g["temperature"])),
                          "top_p": join(sorted(x for x in g["top_p"] if x is not None)) or "",
                          "seed": "0" if g["seed0"] == g["n"] else "per request: hash of question id, condition and "
                          "sample index (vnsoc.run.engine.sample_seed)",
                          "max_new_tokens": join(sorted(g["max_tokens"])), "num_ctx": join(sorted(g["num_ctx"])),
                          "engine": f"Ollama {eng['ollama_version']}", "gpu": f"{eng['modal_gpu']} (cloud; capacity "
                          "fallback L4 under Addendum 4 §5)", "basis": basis})
    else:
        cond = yaml.safe_load((ROOT / "data" / "frozen" / "conditions_v1.yaml").read_text(encoding="utf-8"))
        dec, sig = cond["decoding"], cond["signal_sampling"]
        basis = "results/run_plan.json + configs (request index absent in this checkout)"
        for k, n in sorted(plan.items()):
            mk, c, lang, fmt = k.split("|")
            smp = fmt.endswith("_sampled")
            cells.append({"model_key": mk, "condition": c, "language": lang, "format": fmt, "planned_requests": n,
                          "decoding": "sampled (RQ3 consistency signal)" if smp else "greedy",
                          "temperature": str(sig["temperature"] if smp else dec["temperature"]),
                          "top_p": str(sig["top_p"]) if smp else "", "seed": "per request: hash of question id, "
                          "condition and sample index (vnsoc.run.engine.sample_seed)" if smp else str(dec["seed"]),
                          "max_new_tokens": str(eng["mcq_max_tokens"] if fmt == "mcq" else dec["max_tokens"]),
                          "num_ctx": str((eng.get("num_ctx_by_condition") or {}).get(c, eng["num_ctx"])),
                          "engine": f"Ollama {eng['ollama_version']}", "gpu": f"{eng['modal_gpu']} (cloud; capacity "
                          "fallback L4 under Addendum 4 §5)", "basis": basis})
    cdf = pd.DataFrame(cells)
    b.check("run cells: planned requests per cell = results/run_plan.json",
            {k: v for k, v in sorted(plan.items())},
            {f"{r['model_key']}|{r['condition']}|{r['language']}|{r['format']}": r["planned_requests"]
             for r in cells})
    b.check_reg("frozen.n_requests", int(cdf["planned_requests"].sum()))
    b.check_reg("runplan.n_cells", len(cdf))
    cplan_p = ROOT / "data" / "runs" / "claude" / "requests" / "plan.json"
    claude = {m["key"]: m for m in my.get("api_claude") or []}
    if cplan_p.exists():
        cplan = json.loads(cplan_p.read_text(encoding="utf-8"))
        crow = []
        for k, n in sorted(cplan.items()):
            mk, c, lang, fmt = k.split("|")
            m = claude.get(mk, {})
            crow.append({"model_key": mk, "condition": c, "language": lang, "format": fmt, "planned_requests": n,
                         "decoding": "provider default (temperature and top-p cannot be set); one sample",
                         "temperature": "", "top_p": "", "seed": "",
                         "max_new_tokens": str(m.get("max_tokens_override") or m.get("max_tokens")), "num_ctx": "",
                         "engine": f"Anthropic Message Batches API, model {m.get('model')}", "gpu": "",
                         "basis": "data/runs/claude/requests/plan.json + configs/models.yaml api_claude"})
        cdf = pd.concat([cdf, pd.DataFrame(crow)], ignore_index=True)
        b.check_reg("runplan.claude_per_model", int(sum(r["planned_requests"] for r in crow) / max(1, len(claude))))
    b.table(4, 6, "run_cells", cdf,
            "Every run cell of the registered request sets (open models: main request set; exploratory arm: Claude "
            "request set): planned requests, decoding, temperature, top-p, seed rule, maximum new tokens, context "
            "window, engine and hardware. For the Claude models the runner sends the stated maximum and the provider's "
            "default decoding (configs/models.yaml api_claude).")
    crow = [{"model_key": k, "provider": m.get("provider"), "model_id": m.get("model"),
             "thinking": json.dumps(m.get("thinking"), ensure_ascii=False), "effort": m.get("effort"),
             "max_tokens_sent": m.get("max_tokens_override"), "cutoff_used": m.get("cutoff_used"),
             "cutoff_basis": m.get("cutoff_basis"), "price_checked": m.get("price_checked"),
             "batch_ids_and_dates": "not run at build time; recorded by the batch runner at run time"}
            for k, m in claude.items()]
    b.table(4, 7, "commercial_models", pd.DataFrame(crow),
            "Exploratory arm: model identifiers and settings of the two Claude models (configs/models.yaml api_claude). "
            "Batch identifiers and dates do not exist before the runs.")


# ------------------------------------------------------------------ Appendix 5
def grader_tables(b: Build) -> None:
    from vnsoc import grade as G
    from vnsoc import normalize_vi as NV
    from vnsoc.run.engine import registered_inputs

    ri = registered_inputs(ROOT)
    gy_p = ROOT / "data" / "frozen" / "grading_v1.yaml"
    gy = yaml.safe_load(gy_p.read_text(encoding="utf-8"))
    b.check("grading: configs/grading.yaml = data/frozen/grading_v1.yaml", sha256(gy_p),
            sha256(ROOT / "configs" / "grading.yaml"))
    for f in ("src/vnsoc/grade.py", "src/vnsoc/normalize_vi.py"):
        b.check(f"{f} SHA-256 = configs/registered_inputs.yaml", ri["analysis"][f], sha256(ROOT / f))
    b.check_reg("grader.version_frozen", str(gy["grader_version"]))
    rows = [{"setting": "grader_version (rules file)", "value": gy["grader_version"], "source": "data/frozen/grading_v1.yaml"},
            {"setting": "grader code version", "value": G.GRADER_CODE_VERSION,
             "source": "src/vnsoc/grade.py GRADER_CODE_VERSION (1.3.4 rules plus the termination guard)"},
            {"setting": "tolerance_rule", "value": gy["tolerance_rule"], "source": "data/frozen/grading_v1.yaml"},
            {"setting": "partial_overlap", "value": gy["partial_overlap"], "source": "data/frozen/grading_v1.yaml"},
            {"setting": "multi_value_without_vn_designation", "value": gy["multi_value_without_vn_designation"],
             "source": "data/frozen/grading_v1.yaml"},
            {"setting": "llm_extraction_fallback.used_only_when", "value": gy["llm_extraction_fallback"]["used_only_when"],
             "source": "data/frozen/grading_v1.yaml"},
            {"setting": "llm_extraction_fallback.manual_check_n", "value": gy["llm_extraction_fallback"]["manual_check_n"],
             "source": "data/frozen/grading_v1.yaml"},
            {"setting": "cross_unit_rounding_rel", "value": gy["cross_unit_rounding_rel"],
             "source": "data/frozen/grading_v1.yaml"},
            {"setting": "log-scale units", "value": join(sorted(G.LOG_SCALE_UNITS)), "source": "src/vnsoc/grade.py"},
            {"setting": "binary rounding noise in distance comparisons", "value": G.REL_TOL, "source": "src/vnsoc/grade.py"},
            {"setting": "answer-line pattern", "value": G.ANS_LINE.pattern, "source": "src/vnsoc/grade.py ANS_LINE"},
            {"setting": "SHA-256 grading_v1.yaml", "value": sha256(gy_p), "source": "data/frozen/SHA256SUMS"},
            {"setting": "SHA-256 grade.py", "value": sha256(ROOT / "src/vnsoc/grade.py"),
             "source": "configs/registered_inputs.yaml"},
            {"setting": "SHA-256 normalize_vi.py", "value": sha256(ROOT / "src/vnsoc/normalize_vi.py"),
             "source": "configs/registered_inputs.yaml"}]
    b.table(5, 2, "grader_settings", pd.DataFrame(rows),
            "Settings of the frozen grader: rules-file version and code version, tolerance and multi-value rules, the "
            "LLM-extraction fallback, unit-rounding tolerance, log-scale units, answer-line pattern and SHA-256 of "
            "the rules file and the grading code.")
    doc = inspect.getdoc(G) or ""
    lab = {}
    for line in doc.splitlines():
        m = re.match(r"^\s*([1-6])\s+(\w+)\s+(.*)$", line)
        if m:
            lab[int(m.group(1))] = m.group(3).strip()
    b.table(5, 3, "labels", pd.DataFrame([{"priority": i, "label": f"L{i}", "name": n,
                                           "definition_in_code": lab.get(i, "")} for i, n in G.LABELS.items()]),
            "The six labels in the grader's fixed priority order (vnsoc.grade.LABELS and the module docstring).")
    drows = []
    for modname, mod in (("src/vnsoc/grade.py", G), ("src/vnsoc/normalize_vi.py", NV)):
        drows.append({"source": modname, "object": "module docstring", "line": 1, "docstring": inspect.getdoc(mod)})
        for name, fn in inspect.getmembers(mod, inspect.isfunction):
            if fn.__module__ == mod.__name__ and inspect.getdoc(fn):
                drows.append({"source": modname, "object": name, "line": inspect.getsourcelines(fn)[1],
                              "docstring": inspect.getdoc(fn)})
    ddf = pd.DataFrame(drows).sort_values(["source", "line"], kind="stable")
    b.table(5, 4, "grader_rules_in_code", ddf,
            "The grading rules as documented in the code: module and function docstrings of vnsoc.grade (labels, "
            "parsing of the answer line, multi-value, drug-class and category rules, attribution, tolerance and "
            "conflict status) and vnsoc.normalize_vi (number, range, comparison-sign, unit, blood-pressure, schedule "
            "and drug parsing), in source order.")
    urows = sorted({(k, v) for k, v in NV.UNIT_ALIASES.items()})
    b.table(5, 5, "unit_spellings", pd.DataFrame([{"spelling_normalized": k, "canonical_unit": v} for k, v in urows]),
            "Unit spellings read by the grader (vnsoc.normalize_vi.UNIT_ALIASES, keys after normalization) and the "
            "canonical unit of each.")
    crow = [{"kind": "exact factor", "from_unit": a, "to_unit": c, "factor": f, "condition": "always"}
            for (a, c), f in NV.STATIC_EDGES.items()]
    crow += [{"kind": "molar mass (mg/dL per mmol/L)", "from_unit": "mmol/L", "to_unit": "mg/dL", "factor": f,
              "condition": f"atom context analyte = {a}"} for a, f in NV.ANALYTE_MGDL_PER_MMOL.items()]
    crow += [{"kind": "valence (mEq per mmol)", "from_unit": "mmol/L", "to_unit": "mEq/L", "factor": v,
              "condition": f"atom context analyte = {a}"} for a, v in NV.ANALYTE_VALENCE.items()]
    base = set(NV._edges({}))
    for key in ("weight_kg", "mg_per_ml", "mg_per_tablet", "mg_per_ampoule", "doses_per_day"):
        e = NV._edges({key: 2.0})          # forward edges carry the context value (2.0), reverse edges 1/2
        for (a, c), f in sorted(e.items()):
            if (a, c) not in base and f == 2.0:
                crow.append({"kind": "context-dependent", "from_unit": a, "to_unit": c, "factor": f"× {key}",
                             "condition": f"only when the atom context records {key} (never guessed)"})
    crow += [{"kind": "calendar interval (days)", "from_unit": u, "to_unit": "day", "factor": f"{lo}–{hi}",
              "condition": "only between day, week, month and year when no exact path exists"}
             for u, (lo, hi) in NV.CALENDAR_DAYS.items()]
    b.table(5, 6, "unit_conversions", pd.DataFrame(crow),
            "Unit conversions of the grader (vnsoc.normalize_vi): exact factors, analyte-specific molar-mass and "
            "valence factors, conversions that need a value recorded in the atom's context (body weight, "
            "concentration, tablet or ampoule strength, doses per day), and the calendar intervals; the reverse "
            "direction uses the reciprocal.")
    syn = gy.get("drugs") or {}
    b.table(5, 7, "drug_synonyms", pd.DataFrame([{"inn_or_regimen_key": k, "aliases": join(v)} for k, v in syn.items()]),
            "Drug synonym table of the frozen grader (data/frozen/grading_v1.yaml drugs): International "
            "Nonproprietary Name or regimen key and its aliases (Vietnamese spellings, brand names, abbreviations). "
            "Keys joined by '+' are named regimens; keys joined by '|' are drug classes.")
    combos = gy.get("combos") or {}
    rows = [{"table": "combos", "key": k, "members": join(v, " + ")} for k, v in combos.items()]
    rows += [{"table": "adjunct_drugs", "key": d, "members": ""} for d in gy.get("adjunct_drugs") or []]
    b.table(5, 8, "drug_combos_adjuncts", pd.DataFrame(rows),
            "Combination products and named regimens with their component INNs (combos), and the supportive drugs "
            "that belong to every regimen unless they are the key drug of a recorded item (adjunct_drugs).")
    b.write_text("texts/grading_v1_yaml.txt", gy_p.read_text(encoding="utf-8"), 5,
                 "Frozen grading rules file with its version history in comments (copy of data/frozen/grading_v1.yaml)",
                 source="data/frozen/grading_v1.yaml")
    # tests
    trows = []
    files = sorted((ROOT / "tests").glob("test_grade*.py")) + [ROOT / "tests" / "test_normalize.py"]
    for f in files:
        tree = ast.parse(f.read_text(encoding="utf-8"))
        consts = {t.id: len(n.value.elts) for n in tree.body if isinstance(n, ast.Assign) and
                  isinstance(n.value, (ast.List, ast.Tuple)) for t in n.targets if isinstance(t, ast.Name)}
        for n in tree.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test_"):
                cases, how = 1, []
                for d in n.decorator_list:
                    if isinstance(d, ast.Call) and getattr(d.func, "attr", "") == "parametrize" and len(d.args) >= 2:
                        arg = d.args[1]
                        k = len(arg.elts) if isinstance(arg, (ast.List, ast.Tuple)) else consts.get(getattr(arg, "id", ""))
                        if k is None:
                            how.append("parametrized (cases not counted)")
                        else:
                            cases *= k
                trows.append({"test_file": rel(f), "test": n.name, "line": n.lineno,
                              "parametrized_cases": cases if not how else None,
                              "first_docstring_line": first_line(ast.get_docstring(n)), "note": join(how)})
    tdf = pd.DataFrame(trows)
    b.table(5, 9, "grader_tests", tdf,
            "Test cases of the grader and of its number/unit/drug reader (tests/test_grade*.py, tests/test_normalize.py): "
            "file, test name, line, number of parametrized cases and the first line of the test's docstring. Every test "
            "answer is written by the authors' agents (no model output).")
    b.check("grader tests listed", True, len(tdf) > 0)


AUDIT_MAP = [
    # (item type, step, roles, prompt files, workflow script, note)
    ("Atom extraction (pipeline)", "extraction per page chunk; repair after audit", "extractor agent (atom-extractor)",
     ["configs/extraction_protocol.md", "scripts/workflows/main_atom_extraction.js"],
     "scripts/workflows/main_atom_extraction.js", "Multimedia Appendix 3, Table A3.5"),
    ("Per-document extraction audit", "precision sample and recall on sampled pages",
     "independent auditor agent (integrity-auditor)", ["scripts/workflows/main_atom_extraction.js"],
     "scripts/workflows/main_atom_extraction.js", "auditor call auditP in the workflow script"),
    ("Context check of every conflict atom", "two blinded passes and an AI adjudicator", "A (checklist), B (sceptical, "
     "reads the page first), R (adjudicator)", ["review/adjudication_rubric.md",
                                                "scripts/workflows/prompts/conflict_adjudication.md"],
     "scripts/workflows/adjudication.py", "includes the first decoy plausibility rating (decoy_tc1-tc3)"),
    ("Context enrichment of conflict atoms", "two blinded passes and an AI adjudicator", "A, B, R",
     ["scripts/workflows/prompts/context_enrichment.md"], "scripts/workflows/context_batches.py",
     "neighbouring MoH values, conditional clauses, required population terms, scope, acuity"),
    ("Actions for conflict atoms that failed the context check", "one action agent per failed atom", "action agent",
     ["scripts/workflows/prompts/audit_actions.md"], "scripts/workflows/audit_actions.py", ""),
    ("Extraction-quality samples (first and second sample)", "two blinded passes and an AI adjudicator", "A, B, R",
     ["scripts/workflows/prompts/qc_audit.md"], "scripts/workflows/qc_audit.py", "batch types extraction, extraction2"),
    ("Counterpart pairs (matching precision)", "two blinded passes and an AI adjudicator", "A, B, R",
     ["scripts/workflows/prompts/qc_audit.md"], "scripts/workflows/qc_audit.py", "batch type pairs"),
    ("Decoy plausibility, re-rating of regenerated decoys", "two blinded passes and an AI adjudicator", "A, B, R",
     ["scripts/workflows/prompts/decoy_rerate.md"], "scripts/workflows/qc_audit.py", "batch types decoy, decoy2"),
    ("Question ambiguity (every conflict atom)", "two blinded passes and an AI adjudicator", "A, B, R",
     ["scripts/workflows/prompts/qc_audit.md"], "scripts/workflows/qc_audit.py", "batch type ambiguity"),
    ("A6 vignettes (sample)", "two blinded passes and an AI adjudicator", "A, B, R",
     ["scripts/workflows/prompts/qc_audit.md"], "scripts/workflows/qc_audit.py", "batch type vignette"),
    ("Flagged exact passages (A3)", "two blinded passes and an AI adjudicator", "A, B, R",
     ["scripts/workflows/prompts/qc_audit.md"], "scripts/workflows/qc_audit.py", "batch type passage"),
    ("Held-out grader validation (reference labels)", "two blinded passes and an AI adjudicator", "A, B, R",
     ["scripts/workflows/prompts/grader_reference.md"], "scripts/workflows/grader_validation.py", ""),
    ("Atom errata, round 1 (DR8 across documents; ranges as points)", "two blinded passes and an AI adjudicator",
     "A, B, R", ["scripts/workflows/prompts/errata_atoms_audit.md"], "scripts/workflows/errata_atoms.py", ""),
    ("Atom errata, round 2", "two blinded passes and an AI adjudicator", "A, B, R",
     ["scripts/workflows/prompts/errata_r2_audit.md"], "scripts/workflows/errata_r2.py", ""),
    ("Multiple-choice errata", "two blinded passes and an AI adjudicator", "A, B, R",
     ["scripts/workflows/prompts/mcq_errata_audit.md"], "scripts/workflows/errata_questions.py", ""),
    ("Partial-population pairs (same or different concept)", "two blinded passes and an AI adjudicator", "A, B, R",
     ["scripts/workflows/prompts/partial_pairs_audit.md"], "scripts/workflows/foreign_flags.py", ""),
    ("Answer extraction (after the runs)", "one extraction agent per lot (fixed prompt)", "extractor agent",
     ["scripts/workflows/prompts/answer_extraction.md"], "scripts/workflows/extraction_main.py",
     "SHA-256 registered (configs/registered_inputs.yaml)"),
    ("Extractor check (after the runs)", "two blinded passes and an AI adjudicator", "A, B, R",
     ["scripts/workflows/prompts/extractor_check.md"], "scripts/workflows/extraction_main.py", ""),
    ("Post-run label audit", "two blinded passes and an AI adjudicator", "A, B, R", [], "src/vnsoc/analysis/label_audit.py",
     "no prompt file exists in the repository at build time (the audit sheet is drawn after the runs; Addendum 4 §7)"),
    ("Question writing (pipeline, not an audit)", "question-writer agents per batch", "question-writer",
     ["scripts/workflows/prompts/question_drafts.md"], "scripts/workflows/question_batches.py", ""),
    ("Decoy proposals for schedule, drug and category atoms (pipeline)", "agent proposals, then code check",
     "counterpart-matcher", ["scripts/workflows/prompts/decoy_proposal.md"], "src/vnsoc/match/decoy_proposals.py", ""),
    ("Foreign pair confirmation (pipeline)", "agent review of code-proposed pairs", "counterpart-matcher",
     ["scripts/workflows/prompts/foreign_pair_review.md"], "src/vnsoc/match/review.py", ""),
    ("Superseded MoH values (pipeline)", "agent verification of superseded values", "counterpart-matcher",
     ["scripts/workflows/prompts/superseded_review.md"], "src/vnsoc/match/review.py", ""),
    ("Foreign value store (pipeline)", "collection and update after an independent check", "counterpart-matcher",
     ["scripts/workflows/prompts/foreign_store_update.md", "scripts/workflows/prompts/foreign_targeted_collect.md"],
     "src/vnsoc/match/foreign_store.py", "values, citations and locations only"),
]


def audit_prompt_table(b: Build) -> None:
    from vnsoc.run.engine import registered_inputs

    ri = registered_inputs(ROOT)
    regd = {**(ri.get("analysis") or {}), **(ri.get("runs") or {})}
    copied: dict[str, dict] = {f["source"]: f for f in b.files}
    # where each prompt file is named: code, decision log, hand-over notes, addenda and review reports (not data/)
    scan = [p for d in ("scripts", "src") for p in (ROOT / d).rglob("*") if p.suffix in (".py", ".js", ".cjs")
            and "__pycache__" not in p.parts and p.name != "build_supplement.py"]
    scan += [p for d in ("docs", "prereg", "review") for p in (ROOT / d).rglob("*.md")]
    texts = {}
    for p in scan:
        try:
            texts[rel(p)] = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
    code_re = re.compile(r"(scripts/workflows/[A-Za-z_]+\.(?:py|js)|\bvnsoc\.[a-z_]+\.[a-z_]+)")
    rows, used = [], set()
    for item, step, roles, files, script, note in AUDIT_MAP:
        if not files:
            rows.append({"audited_item_type": item, "step": step, "roles": roles, "prompt_file": "", "copy": "",
                         "sha256": "", "sha256_registered": "", "batch_and_merge_code": script,
                         "code_named_in_prompt": "", "prompt_named_in": "", "note": note})
            continue
        for f in files:
            if f not in copied:
                name = Path(f).name
                dst = ("adjudication_rubric.txt" if name == "adjudication_rubric.md" else
                       Path(name).stem + (".txt" if name.endswith(".md") else "_" + Path(name).suffix[1:] + ".txt"))
                copied[f] = b.copy_text(f, dst, 5, f"Prompt or checklist: {item}")
            used.add(f)
            c = copied[f]
            base = Path(f).name
            body = (ROOT / f).read_text(encoding="utf-8")
            named = sorted(set(code_re.findall(body)))
            refs = sorted(k for k, t in texts.items() if base in t and k != f)
            rows.append({"audited_item_type": item, "step": step, "roles": roles, "prompt_file": f, "copy": c["file"],
                         "sha256": c["sha256"], "sha256_registered": regd.get(f, ""), "batch_and_merge_code": script,
                         "code_named_in_prompt": join(named), "prompt_named_in": join(refs[:12])
                         + (f"; ... ({len(refs)} files)" if len(refs) > 12 else ""), "note": note})
    all_prompts = {rel(p) for p in (ROOT / "scripts" / "workflows" / "prompts").glob("*.md")}
    missing = sorted(all_prompts - used)
    b.check("audit prompts: every file of scripts/workflows/prompts/ is mapped to an item type", [], missing)
    df = pd.DataFrame(rows)
    unref = df[(df["prompt_file"] != "") & (df["code_named_in_prompt"] == "") & (df["prompt_named_in"] == "")]
    b.check("audit prompts: every prompt names its code or is named in code, decision log, addenda or reports", 0,
            len(unref), hard=False, note=join(unref["prompt_file"]))
    b.table(5, 10, "audit_prompts", df,
            "The checklists and prompts of the two AI passes and of the AI adjudicator for each audited item type, and "
            "the prompts of the pipeline agents: prompt file, copy in prompts/, SHA-256 (and the registered SHA-256 "
            "where one exists), the code that writes the batches and merges the verdicts, the code the prompt itself "
            "names, and the repository documents that name the prompt file. Copies are verbatim (Vietnamese).")


# ------------------------------------------------------------------ Appendix 6
def power_tables(b: Build) -> None:
    p = ROOT / "results" / "tables" / "power_addendum4.csv"
    df = pd.read_csv(p, keep_default_na=False, na_values=[""])     # the scenario is literally "null"
    struct = [c for c in df.columns if c.startswith("struct_")]
    main = df.drop(columns=struct)
    b.check("power table: every row has a scenario (the null scenario is kept)", 0, int(main["scenario"].isna().sum()))
    b.check("power table: the null scenario is present", True, bool((main["scenario"] == "null").any()))
    sim = main["method"] == "simulation"
    main.loc[sim, "mc_lower_95"] = (main.loc[sim, "rate"] - 1.96 * main.loc[sim, "mcse"]).clip(lower=0).round(4)
    main.loc[sim, "mc_upper_95"] = (main.loc[sim, "rate"] + 1.96 * main.loc[sim, "mcse"]).clip(upper=1).round(4)
    b.table(6, 2, "power_size_simulation", main,
            "Simulated operating characteristics of every registered rule (Addendum 4 §8; "
            "results/tables/power_addendum4.csv, src/vnsoc/analysis/power_addendum4.py, the registered estimators run "
            "as registered on answers simulated with the frozen structure and three models): method (simulation or the "
            "analytic approximation of the protocol), scenario (null, protocol effect 'alt', 'modest', analytic-table "
            "points), data-generating cluster (family or guideline), hypothesis, decision rule, size or power, Monte "
            "Carlo standard error and 95% Monte Carlo limits, replicates, mean interval width, units and clusters.")
    st = df[struct + ["generated", "n_boot"]].drop_duplicates()
    b.check("power table: one frozen structure for every row", 1, len(st))
    b.table(6, 3, "simulation_structure", st.melt(var_name="quantity", value_name="value"),
            "Structure of the frozen analysis sets used by the simulation (atoms, families, documents and pairs of H1-H4; "
            "mean k of the H1 atoms), the bootstrap replicates and the time the table was generated.")
    sel = main[(main["method"] == "simulation") & (main["hypothesis"] == "H1") & (main["scenario"] == "modest")
               & (main["gen_cluster"] == "family") & (main["kind"] == "power")
               & main["decision"].astype(str).str.startswith("registered rule")]
    got = round(float(sel["rate"].iloc[0]), 3) if len(sel) else None
    b.check("registry power.h1.modest = the simulated power in the table (3 decimals)",
            round(float(b.regv("power.h1.modest")), 3), got, note="registered H1 rule, modest scenario, family clusters")


# ------------------------------------------------------------------ Appendix 7
def pilot_tables(b: Build) -> None:
    from vnsoc.analysis import grading_validation as GV
    from vnsoc.analysis import pilot as PL

    g = pd.read_parquet(ROOT / "results" / "pilot" / "pilot_grades_grader-1.2.0.parquet")
    b.check("pilot grades: grader_version 1.2.0 only", ["1.2.0"], sorted(g["grader_version"].astype(str).unique()))
    grades = [{k: (None if (isinstance(v, float) and pd.isna(v)) else v) for k, v in r.items()}
              for r in g.to_dict("records")]
    excl = PL.load_exclusions(ROOT / "data" / "interim" / "pilot_analysis_exclusions.yaml")
    graded = PL.apply_exclusions(grades, excl)
    atoms = {a["atom_id"]: a for a in jsonl(ROOT / "data" / "interim" / "pilot_atoms.jsonl")}
    reg = PL.register(graded, atoms)
    n_cmp = 0
    for k, v in reg.items():
        rk = f"pilot.{k}"
        if rk in b.reg and not isinstance(v, float):
            b.check_reg(rk, v, note="pilot count recomputed from the stored grades")
            n_cmp += 1
    b.check("pilot: registry keys compared", True, n_cmp > 50, note=f"{n_cmp} keys")
    adj_rows = GV.load(ROOT)
    adj = {r["row"]: r for r in adj_rows}
    b.check_reg("pilot.grader_n", len(adj))
    s_all, s_short = GV.summary(adj_rows), GV.summary(GV.short_rows(adj_rows, ROOT))
    b.check_reg("pilot.grader_agree", s_all["agree"])
    b.check_reg("pilot.grader_short_n", s_short["n"])
    b.check_reg("pilot.grader_short_agree", s_short["agree"])
    adj_cells = GV.adjudicated_cells(adj_rows, ROOT)
    for k, v in adj_cells.items():
        b.check_reg(f"pilot.adj_{k}", v, note="AI-adjudicated pilot cell recomputed")
    b.check("pilot: every graded response has an AI-adjudicated label", len(grades),
            sum(1 for r in grades if r["run_id"] in adj))

    # per-cell tables, grader and AI labels
    def ai_rows(rows):
        out = []
        for r in rows:
            a = adj.get(r["run_id"])
            if a is not None:
                out.append(dict(r, label=int(a["final"]), decoy_match=bool(a.get("final_decoy"))))
        return out

    crow = []
    for src, rows in (("grader 1.2.0", graded), ("AI adjudicated", ai_rows(graded))):
        for key, c in PL.summarize(rows).items():
            model, cond, lang, fmt, grp = key.split("|")
            lo, hi = PL.cp(c["correct"], c["n"])
            crow.append({"labels": src, "model": model, "condition": cond, "language": lang, "format": fmt,
                         "atom_group": grp, "n": c["n"], **{f"L{i}": c[f"L{i}"] for i in range(1, 7)},
                         "moh_value_L1_L2": c["correct"], "moh_value_pct": round(100 * c["correct"] / c["n"], 1)
                         if c["n"] else None, "moh_value_ci95_lo_pct": round(100 * lo, 1),
                         "moh_value_ci95_hi_pct": round(100 * hi, 1), "foreign_or_superseded_L3_L4":
                         c["foreign_or_stale"], "decoy_matches": c["decoy"],
                         "foreign_option_chosen_mcq": c["foreign_any"] if src.startswith("grader") and fmt == "mcq"
                         else None})
    for r in crow:      # the AI-labelled short-answer cells equal the registered adjudicated cells
        k = f"{r['condition'].lower()}_{r['language']}_{r['atom_group']}"
        if r["labels"] == "AI adjudicated" and r["format"] == "short" and f"{k}_n" in adj_cells:
            b.check(f"pilot AI-labelled cell {k} = registered adjudicated cell",
                    [adj_cells[f"{k}_{m}"] for m in ("n", "correct", "foreign", "unattributed", "abstain")],
                    [r["n"], r["moh_value_L1_L2"], r["L4"], r["L5"], r["L6"]])
    b.table(7, 1, "cells_by_condition_language", pd.DataFrame(crow),
            "Pilot labels by condition (A0, A1, A3), language, format and atom group, with the grader's labels "
            "(grader_version 1.2.0) and, beside them, the AI-adjudicated labels (two blinded AI graders and an AI "
            "adjudicator; not human review); Clopper-Pearson 95% intervals for the share giving the MoH value. "
            "Exclusions declared before grading are applied (descriptive atoms are a separate group).")
    # the registered pilot metrics, Vietnamese beside English
    mets = defaultdict(dict)
    for k, v in reg.items():
        m = re.match(r"^(a0|a1|a3)_(vi|en)_(conflict|concordant|drift)_(n|correct|foreign|stale|decoy|unattributed|"
                     r"abstain)$", k)
        if m:
            mets[(m.group(1).upper(), m.group(3), m.group(4))][m.group(2)] = v
            continue
        m = re.match(r"^(a1|a3|a0|mcq_a1|a1a3)_(vi|en)_(.+)$", k)
        if m:
            mets[(m.group(1).upper(), "see registry key", m.group(3))][m.group(2)] = v
    mrows = []
    for (cond, grp, met), d in sorted(mets.items()):
        mid = f"{grp}_{met}" if grp != "see registry key" else met
        mrows.append({"condition_or_comparison": cond, "atom_group": grp, "metric": met,
                      "vietnamese": d.get("vi"), "english": d.get("en"),
                      "registry_key_vi": f"pilot.{cond.lower()}_vi_{mid}", "registry_key_en": f"pilot.{cond.lower()}_en_{mid}"})
    b.table(7, 2, "metrics_vietnamese_english", pd.DataFrame(mrows, dtype=object),
            "The pilot metrics of the registered pilot analysis (vnsoc.analysis.pilot.register), Vietnamese beside "
            "English, for short answers at A0, A1 and A3 by atom group, the foreign-versus-decoy cells (conflict atoms "
            "with a decoy), the multiple-choice cells and the paired A1-A3 change (exact McNemar); recomputed from the "
            "stored grades and checked against the registry.")
    # per response and per atom
    rrows = []
    gidx = {r["run_id"]: r for r in graded}
    for r in grades:
        a = adj.get(r["run_id"], {})
        gg = gidx.get(r["run_id"])
        status = "excluded (declared before grading)" if gg is None else (
            "descriptive (outside pooled cells)" if gg["group"] == "descriptive" else "analysed")
        qparts = r["question_id"].split("|")
        rrows.append({"run_id": r["run_id"], "atom_id": r["atom_id"], "guideline": r["guideline"],
                      "atom_group": gg["group"] if gg else r["group"], "analysis_status": status,
                      "condition": r["condition"], "language": r["language"], "format": r["format"],
                      "option_order": qparts[3] if r["format"] == "mcq" and len(qparts) > 3 else "",
                      "grader_label": r["label"], "grader_label_name": r["label_name"],
                      "grader_decoy_match": r["decoy_match"], "grader_foreign_systems": r.get("foreign_systems") or "",
                      "grader_superseded": r.get("superseded") or "", "parse_method": r.get("parse_method"),
                      "ai_pass_A": a.get("A"), "ai_pass_B": a.get("B"), "ai_adjudicated_label": a.get("final"),
                      "ai_adjudicated_decoy": a.get("final_decoy"), "ai_disagreement_cause": a.get("cause"),
                      "grader_equals_ai": (int(r["label"]) == int(a["final"])) if a else None,
                      "answer_text": r.get("answer_text")})
    rdf = pd.DataFrame(rrows)
    b.table(7, 3, "labels_per_response", rdf,
            "Every pilot response: atom, group and analysis status, condition, language, format and option order, the "
            "grader's label (1.2.0) with decoy flag and matched sources, the labels of AI pass A, AI pass B and the AI "
            "adjudicator, the cause recorded for a disagreement, and the parsed answer text (Qwen3-8B output, at most "
            "300 characters). The AI graders' free-text notes are not published.")
    rdf["cell"] = (rdf["condition"] + "_" + rdf["language"] + "_" + rdf["format"] +
                   rdf["option_order"].map(lambda o: f"_{o}" if o else ""))
    rdf["pair"] = rdf.apply(lambda x: f"{x['grader_label']}/{x['ai_adjudicated_label']}"
                            + ("*" if x["grader_decoy_match"] or x["ai_adjudicated_decoy"] else ""), axis=1)
    wide = rdf.pivot_table(index=["atom_id", "guideline", "atom_group"], columns="cell", values="pair",
                           aggfunc="first").reset_index()
    wide.columns.name = None
    b.table(7, 4, "labels_per_atom", wide,
            "Per-atom table of pilot labels by condition, language and format: each cell is 'grader label/AI-"
            "adjudicated label', with '*' when either flagged a decoy match.")


# ------------------------------------------------------------------ main
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="build_supplement", description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default=str(ROOT / "manuscript" / "supplement_data"))
    a = ap.parse_args(argv)
    from vnsoc.analysis.build_frame import load_frozen

    b = Build(Path(a.out).resolve())
    fz = load_frozen(ROOT)          # checks data/frozen/SHA256SUMS and the registered analysis inputs
    b.check("frozen inputs verified (build_frame.load_frozen)", True, True)
    corpus_tables(b, fz)
    schema_tables(b, fz)
    decoy_tables(b, fz)
    errata_tables(b, fz)
    lowstakes_table(b, fz)
    runset_exclusion_table(b, fz)
    prompt_tables(b)
    model_tables(b)
    grader_tables(b)
    audit_prompt_table(b)
    power_tables(b)
    pilot_tables(b)
    hard_fail = [c for c in b.checks if c["hard"] and not c["ok"]]
    b.write()
    soft = [c for c in b.checks if not c["hard"] and not c["ok"]]
    print(f"{len(b.tables)} tables, {len(b.files)} text files -> {b.out}")
    print(f"checks: {sum(c['ok'] for c in b.checks)}/{len(b.checks)} ok; hard failures {len(hard_fail)}; "
          f"soft (reported) {len(soft)}")
    for c in hard_fail + soft:
        print(f"  {'FAIL' if c['hard'] else 'note'}: {c['check']}: expected {c['expected'][:120]} observed "
              f"{c['observed'][:120]} {c['note'][:160]}")
    return 1 if hard_fail else 0


if __name__ == "__main__":
    sys.exit(main())
