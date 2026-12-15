"""Journal manuscript (JMIR Medical Informatics) as DOCX: main text and Multimedia Appendices, citations numbered by
citeproc in the JMIR style. A build for checking layout and references at any stage; the submission package (T8.1)
uses the same path once every placeholder has its value.

  $PY scripts/build_manuscript.py            # -> manuscript/build/journal/{main.docx, multimedia_appendix_N.docx,
                                             #    references.json, build_report.txt}

Steps: (1) `vnsoc.numbers render` fills registry placeholders into manuscript/build/ (placeholders without a value stay
visible); (2) manuscript/references.yaml -> CSL-JSON (only keys cited in the rendered files); (3) pandoc --citeproc
with manuscript/csl/journal-of-medical-internet-research.csl (CSL repository, JMIR style). Reports citation keys
that pandoc could not resolve, references not yet verified (citations_verified.json) and unresolved placeholders.
"""
from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

MAN = ROOT / "manuscript"
BUILD = MAN / "build"
OUT = BUILD / "journal"
CSL = MAN / "csl" / "journal-of-medical-internet-research.csl"
CITE = re.compile(r"@([A-Za-z][A-Za-z0-9_]+)")
# "<journal> <volume>[(<issue>)][:<pages>]"; pages may be "7444-7453", "e70324", "S207-S238".
VENUE = re.compile(r"^(?P<j>.*?\D)\s+(?P<v>\d+)\s*(?:\((?P<i>[^)]+)\))?\s*(?::\s*(?P<p>[A-Za-z]?\d[\w\-–]*))?\s*$")


def pandoc() -> str:
    exe = shutil.which("pandoc") or str(Path.home() / "AppData" / "Local" / "Pandoc" / "pandoc.exe")
    if not Path(exe).exists() and not shutil.which("pandoc"):
        raise SystemExit("không tìm thấy pandoc")
    return exe


def authors(s) -> list[dict]:
    names = s if isinstance(s, list) else [x.strip() for x in str(s).split(",")]
    out = []
    for n in names:
        n = n.strip().rstrip(".")
        if not n:
            continue
        if n.lower() in ("et al", "et al."):
            out.append({"literal": "et al"})
            continue
        parts = n.split()
        if len(parts) >= 2 and parts[-1].isupper() and len(parts[-1]) <= 4:       # "Feng J", "Bui MT"
            out.append({"family": " ".join(parts[:-1]), "given": " ".join(parts[-1])})   # "MT" -> "M T": keep initials
        else:
            out.append({"literal": n})
    return out


def ama_authors(s) -> list[dict]:
    """AMA 11: list all authors when there are 6 or fewer; with 7 or more, the first 3 followed by "et al"."""
    names = authors(s)
    if any("literal" in n and n["literal"] == "et al" for n in names):
        return names                                   # list already truncated in references.yaml
    return names if len(names) <= 6 else names[:3] + [{"literal": "et al"}]


MONTHS = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august",
                                      "september", "october", "november", "december"], 1)}
DMY = re.compile(r"(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})")
# Proceedings and Findings volumes; "Proceedings of the National Academy of Sciences" is a journal, so require an
# event word for "Proceedings of ...".
CONF = re.compile(r"^(?:Findings of the\b|Proceedings of\b.*\b(?:Conference|Meeting|Workshop|Symposium)\b)")
CONF_PAGE = re.compile(r"^(?P<c>.+?)(?::\s*(?P<p>[A-Za-z]?\d+(?:\s*[-–]\s*[A-Za-z]?\d+)?))?\s*$")
TRAILING_NOTE = re.compile(r"\s+\(([^()]*)\)\s*$")      # " (Comment)", " (accessed 27 September 2026)", ...


def _dmy(s: str) -> list[int] | None:
    m = DMY.search(s or "")
    if m and m[2].lower() in MONTHS:
        return [int(m[3]), MONTHS[m[2].lower()], int(m[1])]
    return None


def _page(p: str | None) -> str | None:
    if not p:
        return None
    p = re.sub(r"\s*[-–]\s*", "-", p)
    a, _, b = p.partition("-")
    return a if b == a else p                          # "e95867-e95867" -> "e95867"


def parse_venue(venue) -> dict:
    """Split a references.yaml `venue` string into CSL parts.

    "European Radiology 36(10):7444-7453"                      -> container, volume 36, issue 10, page 7444-7453
    "Journal of Medical Systems 50(1):172 (Comment); PMID 1"   -> container, volume, issue, page; pmid; note "Comment"
    "Academic Radiology (online ahead of print, 20 November 2026); PMID 2" -> container only; epub date; pmid
    "Findings of the Association for Computational Linguistics: EMNLP 2025:707-730" -> conference, page 707-730
    "Qwen blog (29 April 2025)"                                -> container "Qwen blog"; date 2025-04-29
    Keys: container, volume, issue, page, conference (bool), journal_like (bool: a volume was found), pmid, pmcid,
    accessed / epub / date (date-parts), notes (other parenthetical or ;-separated remarks)."""
    v = html.unescape(" ".join(str(venue or "").split()))
    segs = [s.strip() for s in v.split(";")]
    main, out = segs[0], {"notes": [], "conference": False, "journal_like": False}
    for s in segs[1:]:
        if m := re.fullmatch(r"PMID:?\s*(\d+)", s):
            out["pmid"] = m[1]
        elif m := re.fullmatch(r"(PMC\d+)", s):
            out["pmcid"] = m[1]
        elif s:
            out["notes"].append(s)
    while m := TRAILING_NOTE.search(main):             # trailing remarks; an issue "67(1)" has no space before "("
        note, main = m[1].strip(), main[:m.start()].rstrip()
        d = _dmy(note)
        if note.lower().startswith("accessed") and d:
            out["accessed"] = d
        elif re.match(r"(?i)(epub|online ahead of print)", note) and d:
            out["epub"] = d
        elif d and DMY.fullmatch(note):
            out["date"] = d
        else:
            out["notes"].insert(0, note)
    if CONF.match(main):
        m = CONF_PAGE.match(main)
        out.update(conference=True, container=m["c"].strip(), page=_page(m["p"]))
    elif m := VENUE.match(main):
        out.update(journal_like=True, container=m["j"].strip(), volume=m["v"], issue=m["i"], page=_page(m["p"]))
    else:
        out["container"] = main
    return out


def _date(x) -> list[int] | None:
    """`accessed:` value in references.yaml (ISO date, YAML date or '27 September 2026') -> date-parts."""
    if x is None:
        return None
    if hasattr(x, "year") and hasattr(x, "month"):
        return [x.year, x.month, x.day]
    if m := re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", str(x).strip()):
        return [int(m[1]), int(m[2]), int(m[3])]
    return _dmy(str(x))


def csl_item(r: dict) -> dict:
    """One references.yaml entry -> CSL-JSON for the JMIR style (AMA).

    MoH decisions (kind: moh_decision) are webpages with the venue verbatim. Order otherwise: preprints (venue says preprint, or an OSF registration) -> conference papers -> journal articles (a volume
    was parsed, or a DOI is recorded) -> webpages (url only). An entry with an `arxiv` id whose venue is a journal or
    proceedings is rendered as the published version, not as the arXiv preprint."""
    it = {"id": r["key"], "title": r["title"], "author": ama_authors(r.get("authors", "")),
          "issued": {"date-parts": [[int(r["year"])]]}}
    venue = str(r.get("venue") or "")
    pv = parse_venue(venue)
    vl = venue.lower()
    if r.get("doi"):
        it["DOI"] = r["doi"]
    if r.get("kind") == "moh_decision":               # MoH decision: venue kept verbatim ("Decision n/QĐ-BYT, ...")
        it["type"] = "webpage"
        it["container-title"] = venue
        if r.get("url"):
            it["URL"] = r["url"]
        acc = _date(r.get("accessed"))
        if acc:
            it["accessed"] = {"date-parts": [acc]}
        else:
            it["container-title"] = f"{venue} [access date needed]"
        return it
    if "preprint" in vl or vl.startswith(("arxiv", "medrxiv", "biorxiv", "osf registries")):
        it["type"] = "article"
        if "medrxiv" in vl:
            it["publisher"] = "medRxiv"
        elif vl.startswith("arxiv"):
            it["publisher"] = "arXiv"
        else:                                          # "JMIR Preprints (...)" -> "JMIR Preprints"
            it["publisher"] = re.sub(r"(?i)\s+preprint$", "", pv["container"]).strip() or venue
        if r.get("arxiv"):
            it["number"] = f"arXiv:{r['arxiv']}"
        if r.get("url") and not r.get("doi"):
            it["URL"] = r["url"]
    elif pv["conference"]:
        it["type"] = "paper-conference"
        it["container-title"] = pv["container"]
        if pv.get("page"):
            it["page"] = pv["page"]
    elif pv["journal_like"] or r.get("doi"):
        it["type"] = "article-journal"
        it["container-title"] = pv["container"]
        for k in ("volume", "issue", "page"):
            if pv.get(k):
                it[k] = pv[k]
        if r.get("journal_abbrev"):
            it["container-title-short"] = str(r["journal_abbrev"])
        # a print journal article without a DOI (Holm 1979, Korn 1998): no URL, so AMA needs no access date
    else:
        it["type"] = "webpage"
        it["container-title"] = pv["container"]
        if r.get("url"):
            it["URL"] = r["url"]
        if pv.get("date") and pv["date"][0] == int(r["year"]):
            it["issued"] = {"date-parts": [pv["date"]]}
        acc = _date(r.get("accessed")) or pv.get("accessed")
        if acc:
            it["accessed"] = {"date-parts": [acc]}
        else:
            it["container-title"] = f"{pv['container']} [access date needed]"
    return it


TABLE_MARK = re.compile(r"^<!--\s*table:\s*(\S+?)\s*(?:\(.*?\))?\s*-->[ \t]*$", re.M)
FIG_MARK = re.compile(r"^<!--\s*figure:\s*(\S+?)\s*(?:\(.*?\))?\s*-->[ \t]*$", re.M)


def insert_tables(text: str, root: Path = ROOT) -> tuple[str, list[str]]:
    """Replace each marker line `<!-- table: results/tables/X.md (...) -->` by the generated table file (written by
    analysis code under results/tables/). A table not generated yet becomes a visible placeholder line."""
    missing: list[str] = []

    def sub(m: re.Match) -> str:
        rel = m.group(1)
        p = (root / rel).resolve()
        if not str(p).startswith(str((root / "results" / "tables").resolve())):
            raise SystemExit(f"table marker outside results/tables: {rel}")
        if not p.exists():
            missing.append(rel)
            return f"[Table not generated yet: {rel}]"
        return p.read_text(encoding="utf-8").rstrip("\n")

    def fig(m: re.Match) -> str:
        rel = m.group(1)
        p = (root / rel).resolve()
        if not str(p).startswith(str((root / "results" / "figures").resolve())):
            raise SystemExit(f"figure marker outside results/figures: {rel}")
        if not p.exists():
            missing.append(rel)
            return f"[Figure not generated yet: {rel}]"
        return f"![]({p.relative_to(root.resolve()).as_posix()}){{width=100%}}"

    return FIG_MARK.sub(fig, TABLE_MARK.sub(sub, text)), missing


CHECKLIST = "tripod_llm_checklist.md"


def docx_name(md_name: str) -> str:
    """main.md -> main.docx; appendix_3_x.md -> multimedia_appendix_3.docx; the TRIPOD-LLM checklist is Appendix 2."""
    if md_name == "main.md":
        return "main.docx"
    if md_name == CHECKLIST:
        return "multimedia_appendix_2.docx"
    num = re.match(r"appendix_(\d+)", md_name)
    return f"multimedia_appendix_{num[1] if num else Path(md_name).stem}.docx"


def main() -> int:
    r = subprocess.run([sys.executable, "-m", "vnsoc.numbers", "render"], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stdout[-1500:], r.stderr[-1500:])
        return 1
    files = [BUILD / "main.md"] + sorted((BUILD / "appendix").glob("appendix_*.md"))
    if (BUILD / CHECKLIST).exists():
        files.append(BUILD / CHECKLIST)              # Multimedia Appendix 2: completed TRIPOD-LLM checklist
    if not files[0].exists():
        raise SystemExit("render không tạo manuscript/build/main.md")
    tables_missing: list[str] = []
    for f in files:
        t, miss = insert_tables(f.read_text(encoding="utf-8"))
        tables_missing += miss
        f.write_text(t, encoding="utf-8")
    refs = {x["key"]: x for x in yaml.safe_load((MAN / "references.yaml").read_text(encoding="utf-8"))}
    status = {x["key"]: x["status"] for x in json.loads((MAN / "citations_verified.json").read_text(encoding="utf-8"))}
    cited: set[str] = set()
    for f in files:
        t = re.sub(r"<!--.*?-->", " ", f.read_text(encoding="utf-8"), flags=re.S)
        cited |= {k for k in CITE.findall(t) if k in refs}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "references.json").write_text(json.dumps([csl_item(refs[k]) for k in sorted(cited)], ensure_ascii=False,
                                                    indent=1), encoding="utf-8")
    exe, report = pandoc(), []
    for f in files:
        name = docx_name(f.name)
        p = subprocess.run([exe, str(f), "--from", "markdown+pipe_tables+footnotes-implicit_figures", "--citeproc",
                            "--bibliography", str(OUT / "references.json"), "--csl", str(CSL),
                            "--resource-path", str(ROOT), "-o", str(OUT / name)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        warn = [x for x in p.stderr.splitlines() if x.strip()]
        report.append(f"{name}: exit {p.returncode}; {len(warn)} cảnh báo")
        report += [f"  {w}" for w in warn[:20]]
    left = sum(len(re.findall(r"\{\{", f.read_text(encoding="utf-8"))) for f in files)
    unverified = sorted(k for k in cited if status.get(k) != "ok")
    report += [f"trích dẫn: {len(cited)} khóa; chưa kiểm xong (HG7.3): {', '.join(unverified) or 'không'}",
               f"placeholder chưa có giá trị trong bản dựng: {left}",
               f"bảng/hình chưa dựng: {', '.join(tables_missing) or 'không'}"]
    (OUT / "build_report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
