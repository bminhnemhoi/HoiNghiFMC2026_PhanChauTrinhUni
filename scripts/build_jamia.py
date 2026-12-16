"""Short manuscript (manuscript/jamia/main.md; target IJMI, D103) as DOCX, with a check of the working limits.

  $PY scripts/build_jamia.py            # -> manuscript/build/jamia/{main.docx, references.json, limits.txt}
  $PY scripts/build_jamia.py --check    # limits only (no pandoc); exit 1 if one is exceeded

Limits are read from configs/venue_jamia.yaml. Words are counted on the rendered text (placeholders filled from the
registry). The body runs from <!-- body:start --> to <!-- body:end -->; tables, figure and table captions, headings,
citations and comments are not counted. A placeholder without a value counts as one word, so a draft that waits for
results is measured fairly. Reference building is shared with scripts/build_manuscript.py.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

import build_manuscript as bm  # noqa: E402

SRC = ROOT / "manuscript" / "build" / "jamia" / "main.md"
OUT = ROOT / "manuscript" / "build" / "jamia"
OPEN = re.compile(r"\[(?:TODO|One sentence|Completeness|E1 sentence|E2, E3|Extension|Co-author)")
CSL = ROOT / "manuscript" / "csl" / "american-medical-association.csl"
LIMITS = ROOT / "configs" / "venue_jamia.yaml"


def section(text: str, name: str) -> str:
    m = re.search(rf"<!-- {name}:start -->(.*?)<!-- {name}:end -->", text, re.S)
    if not m:
        raise SystemExit(f"thiếu dấu mốc {name}:start / {name}:end")
    return m[1]


def prose(text: str) -> str:
    """Running text only: no comments, headings, tables, captions or citations."""
    t = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    t = re.sub(r"\{\{.*?\}\}", "X", t)
    keep = [x for x in t.splitlines()
            if not re.match(r"\s*(#|\||\*\*(?:Table|Figure)\s+\d)", x)]
    t = re.sub(r"\s*\[@[^\]]*\]", "", "\n".join(keep))
    return re.sub(r"[*_`]", "", t)


def words(text: str) -> int:
    return len([w for w in prose(text).split() if re.search(r"\w", w)])


def measure(text: str, lim: dict) -> list[tuple[str, int, int]]:
    body = section(text, "body")
    clean = re.sub(r"<!--(?!\s*figure:).*?-->", " ", body, flags=re.S)
    return [("body words", words(body), lim["body_words_max"]),
            ("abstract words", words(section(text, "abstract")), lim["abstract_words_max"]),
            ("tables", len(re.findall(r"^\*\*Table \d+\.\*\*", clean, re.M)), lim["tables_max"]),
            ("figures", len(re.findall(r"^\*\*Figure \d+\.\*\*", clean, re.M)), lim["figures_max"])]


def by_section(text: str) -> list[tuple[str, int]]:
    parts = re.split(r"^## (.+)$", section(text, "body"), flags=re.M)
    return [(parts[i], words(parts[i + 1])) for i in range(1, len(parts), 2)]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="build_jamia")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    r = subprocess.run([sys.executable, "-m", "vnsoc.numbers", "render"], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(r.stdout[-1500:], r.stderr[-1500:])
        return 1
    text = SRC.read_text(encoding="utf-8")
    lim = yaml.safe_load(LIMITS.read_text(encoding="utf-8"))
    rows = measure(text, lim)
    over = [n for n, x, m in rows if x > m]
    rep = [f"{n}: {x} / {m}{'  VƯỢT' if x > m else ''}" for n, x, m in rows]
    rep += ["  " + ", ".join(f"{n.title()} {x}" for n, x in by_section(text))]
    heads = re.findall(r"^\*\*(.+?):\*\*", section(text, "abstract"), re.M)
    if heads != lim["abstract_headings"]:
        rep.append(f"tiêu đề abstract {heads} khác {lim['abstract_headings']}")
        over.append("abstract headings")
    left = sorted(set(re.findall(r"\{\{(.+?)\}\}", re.sub(r"<!--.*?-->", " ", text, flags=re.S))))
    rep.append(f"placeholder chưa có giá trị: {len(left)}; chỗ [TODO hoặc câu chờ kết quả]: {len(OPEN.findall(text))}")
    if not a.check:
        t, miss = bm.insert_tables(text)
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "main_for_docx.md").write_text(t, encoding="utf-8")
        refs = {x["key"]: x for x in yaml.safe_load((ROOT / "manuscript" / "references.yaml").read_text(encoding="utf-8"))}
        status = {x["key"]: x["status"] for x in
                  json.loads((ROOT / "manuscript" / "citations_verified.json").read_text(encoding="utf-8"))}
        cited = sorted({k for k in bm.CITE.findall(re.sub(r"<!--.*?-->", " ", t, flags=re.S)) if k in refs})
        (OUT / "references.json").write_text(json.dumps([bm.csl_item(refs[k]) for k in cited], ensure_ascii=False,
                                                        indent=1), encoding="utf-8")
        p = subprocess.run([bm.pandoc(), str(OUT / "main_for_docx.md"), "--from",
                            "markdown+pipe_tables+footnotes-implicit_figures", "--citeproc", "--bibliography",
                            str(OUT / "references.json"), "--csl", str(CSL), "--resource-path", str(ROOT), "-o",
                            str(OUT / "main.docx")], capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        rep += [f"main.docx: exit {p.returncode}"] + [f"  {x}" for x in p.stderr.splitlines() if x.strip()][:20]
        rep += [f"trích dẫn: {len(cited)}; chưa kiểm xong: "
                f"{', '.join(k for k in cited if status.get(k) not in ('ok', 'ok_manual')) or 'không'}",
                f"bảng/hình chưa dựng: {', '.join(miss) or 'không'}"]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "limits.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("\n".join(rep))
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
