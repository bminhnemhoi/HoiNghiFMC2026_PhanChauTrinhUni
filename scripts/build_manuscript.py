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
VENUE = re.compile(r"^(?P<j>.*?)\s+(?P<v>\d+)(?:\((?P<i>[^)]+)\))?:(?P<p>[A-Za-z]?\d[\w\-–]*)\s*$")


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


def csl_item(r: dict) -> dict:
    it = {"id": r["key"], "title": r["title"], "author": authors(r.get("authors", "")),
          "issued": {"date-parts": [[int(r["year"])]]}}
    venue = str(r.get("venue") or "")
    if r.get("doi"):
        it["DOI"] = r["doi"]
    if r.get("url"):
        it["URL"] = r["url"]
    if r.get("arxiv") or "preprint" in venue.lower():
        it["type"] = "article"
        it["publisher"] = "medRxiv" if "medrxiv" in venue.lower() else ("arXiv" if r.get("arxiv") else venue)
        if r.get("arxiv"):
            it["number"] = f"arXiv:{r['arxiv']}"
    elif r.get("url") and not r.get("doi"):
        it["type"] = "webpage"
        it["container-title"] = venue
    else:
        it["type"] = "article-journal"
        m = VENUE.match(venue)
        if m:
            it["container-title"], it["volume"], it["page"] = m["j"], m["v"], m["p"]
            if m["i"]:
                it["issue"] = m["i"]
        else:
            it["container-title"] = venue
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
