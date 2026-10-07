"""Versioned reference sources (skill counterpart-matching): proof that a recorded value was read from a real page.

`fetch(url)` downloads a page or PDF once into data/cache/foreign/ (git-ignored, never released) and returns its
SHA-256, fetch date and plain text. The dataset keeps only VALUE + source + version date + locator + url + fetched_at
+ page_sha256 — never passages (ADA/ESC/AHA/GINA/GOLD are copyrighted). `contains()` / `grep()` let an agent prove
that the value string it records occurs in the fetched source; their output is for verification, not for storage.

  $PY -m vnsoc.match.sources fetch <url>              # -> sha256, path, chars, pages
  $PY -m vnsoc.match.sources grep <url> "<needle>"    # short contexts (+ PDF page numbers) around each hit
"""
from __future__ import annotations

import argparse
import functools
import datetime as dt
import hashlib
import os
import time
import html
import json
import re
import sys
import unicodedata
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

from vnsoc.paths import paths

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/126.0 Safari/537.36 vn-soc-audit research (non-commercial)")
PAGE_MARK = "\n[[page {}]]\n"
DASHES = dict.fromkeys(map(ord, "‐‑‒–—―−"), "-")


def forbidden_hosts(root=None) -> tuple[str, ...]:
    """Hosts that must never be accessed automatically: configs/project.yaml corpus.forbidden_hosts."""
    import yaml

    cfg = yaml.safe_load((paths(root).configs / "project.yaml").read_text(encoding="utf-8"))
    return tuple((cfg.get("corpus") or {}).get("forbidden_hosts") or ())


@dataclass
class Fetched:
    url: str
    path: Path
    sha256: str
    fetched_at: str
    content_type: str
    text: str


def cache_dir(root=None) -> Path:
    d = paths(root).root / "data" / "cache" / "foreign"
    d.mkdir(parents=True, exist_ok=True)
    return d


class _Text(HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "head"}
    BLOCK = {"p", "div", "br", "li", "tr", "td", "th", "h1", "h2", "h3", "h4", "h5", "h6", "section", "table"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def html_to_text(raw: str) -> str:
    p = _Text()
    p.feed(raw)
    text = html.unescape("".join(p.out))
    return re.sub(r"[ \t\r\f\v]+", " ", re.sub(r"\n\s*\n+", "\n", text)).strip()


MIN_PAGE_CHARS = 20          # a PDF page with less text than this has no usable text layer (scanned)
PAGE_MARK_RE = re.compile(r"\[\[page \d+\]\]")
BLOCK_RE = re.compile(r"just a moment|checking your browser|enable javascript and cookies|captcha|access denied|"
                      r"are you a robot|verify you are (a )?human|request unsuccessful|pardon our interruption|"
                      r"attention required", re.I)


def ocr_dir(sha256: str, root=None) -> Path:
    """OCR sidecar of a scanned cached PDF (Tesseract; `sources ocr`): data/cache/sources_ocr/<sha[:20]>/pNNN.txt."""
    return paths(root).root / "data" / "cache" / "sources_ocr" / sha256[:20]


def pdf_to_text(data: bytes, sha256: str | None = None, root=None) -> str:
    """Text of every page after a PAGE_MARK; a page without a text layer takes its OCR sidecar text when one exists."""
    import pymupdf as fitz

    out = []
    with fitz.open(stream=data, filetype="pdf") as doc:
        for i, p in enumerate(doc, 1):
            t = p.get_text("text")
            if len(t.strip()) < MIN_PAGE_CHARS and sha256:
                f = ocr_dir(sha256, root) / f"p{i:03d}.txt"
                if f.exists():
                    t = f.read_text(encoding="utf-8")
            out.append(PAGE_MARK.format(i) + t)
    return "".join(out)


def slide_images(z, n: str) -> list[str]:
    """Media paths of the pictures embedded in slide part `n` of a pptx zip (via the slide's .rels file)."""
    rels = n.replace("ppt/slides/", "ppt/slides/_rels/") + ".rels"
    if rels not in z.namelist():
        return []
    xml = z.read(n).decode("utf-8", errors="replace")
    ids = set(re.findall(r'r:embed="([^"]+)"', xml))
    out = []
    for rid, target in re.findall(r'Id="([^"]+)"[^>]*Target="([^"]+)"', z.read(rels).decode("utf-8", errors="replace")):
        if rid in ids and re.search(r"\.(png|jpe?g|gif|bmp|tiff?)$", target, re.I):
            out.append("ppt/" + target.replace("../", ""))
    return [m for m in out if m in z.namelist()]


def ooxml_text(data: bytes, sha256: str | None = None, root=None) -> str | None:
    """Text of a pptx (one PAGE_MARK per slide, in slide order; plus the OCR sidecar sNNN.txt of the slide's pictures
    when `sources ocr` made one), docx or xlsx file; None if not an OOXML zip."""
    import io
    import zipfile

    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        return None
    names = z.namelist()

    def runs(xml: str, tag: str, para: str) -> str:
        return "\n".join(" ".join(html.unescape(t) for t in re.findall(rf"<{tag}[^>]*>(.*?)</{tag}>", p, re.S))
                         for p in re.split(rf"</{para}>", xml))

    slides = sorted((n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)),
                    key=lambda n: int(re.search(r"(\d+)\.xml$", n).group(1)))
    if slides:
        out = []
        for n in slides:
            k = int(re.search(r"(\d+)\.xml$", n).group(1))
            side = ocr_dir(sha256, root) / f"s{k:03d}.txt" if sha256 else None
            extra = side.read_text(encoding="utf-8") if side is not None and side.exists() else ""
            out.append(PAGE_MARK.format(k) + runs(z.read(n).decode("utf-8", errors="replace"), "a:t", "a:p")
                       + ("\n" + extra if extra else ""))
        return "".join(out)
    if "word/document.xml" in names:
        return runs(z.read("word/document.xml").decode("utf-8", errors="replace"), "w:t", "w:p")
    if "xl/sharedStrings.xml" in names:
        vals = [html.unescape(t) for t in re.findall(r"<t[^>]*>(.*?)</t>",
                                                       z.read("xl/sharedStrings.xml").decode("utf-8", errors="replace"), re.S)]
        for n in names:
            if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n):
                vals += re.findall(r"<v>(.*?)</v>", z.read(n).decode("utf-8", errors="replace"))
        return "\n".join(vals)
    return None


def source_kind(sha256: str, root=None) -> str | None:
    """'pdf' | 'scanned' (a PDF whose pages mostly lack a text layer and have no OCR sidecar) | 'ooxml' | 'blocked'
    (an anti-bot/interstitial page, by content) | 'html'; None if not cached."""
    _, idx = _index(root)
    meta = next((m for m in idx.values() if m["sha256"] == sha256 and (cache_dir(root) / m["file"]).exists()), None)
    if meta is None:
        return None
    data = (cache_dir(root) / meta["file"]).read_bytes()
    if data[:2] == b"PK":
        return "ooxml"
    t = _cached_text(sha256, str(root) if root is not None else None) or ""
    if data[:5] == b"%PDF-":
        pages = PAGE_MARK_RE.split(t)[1:]
        with_text = sum(1 for x in pages if len(x.strip()) >= MIN_PAGE_CHARS)
        return "scanned" if pages and with_text / len(pages) < 0.5 else "pdf"
    return "blocked" if len(t) < 4000 and BLOCK_RE.search(t) else "html"


def ocr_source(sha256: str, root=None, dpi: int = 300, lang: str = "eng") -> int:
    """OCR (Tesseract) every page of a cached PDF that lacks a text layer into its sidecar; returns pages written."""
    import subprocess
    import tempfile

    import pymupdf as fitz

    from vnsoc.extract.ocr import tessdata_dir, tesseract_bin

    exe = tesseract_bin()
    if not exe:
        raise SystemExit("Chưa cài Tesseract")
    _, idx = _index(root)
    meta = next(m for m in idx.values() if m["sha256"] == sha256)
    data = (cache_dir(root) / meta["file"]).read_bytes()
    td = tessdata_dir(root)
    base = [exe] + (["--tessdata-dir", str(td)] if td else [])
    d = ocr_dir(sha256, root)
    d.mkdir(parents=True, exist_ok=True)
    n = 0
    if data[:2] == b"PK":                                   # pptx: OCR the pictures of each slide (tables as images)
        import io
        import zipfile

        z = zipfile.ZipFile(io.BytesIO(data))
        slides = [x for x in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", x)]
        with tempfile.TemporaryDirectory() as tmp:
            for sl in slides:
                k = int(re.search(r"(\d+)\.xml$", sl).group(1))
                target = d / f"s{k:03d}.txt"
                if target.exists():
                    continue
                texts = []
                for j, media in enumerate(slide_images(z, sl)):
                    img = Path(tmp) / f"s{k}_{j}{Path(media).suffix}"
                    img.write_bytes(z.read(media))
                    r = subprocess.run(base + [str(img), "stdout", "-l", lang, "--psm", "3"], capture_output=True)
                    texts.append(r.stdout.decode("utf-8", errors="replace"))
                target.write_text("\n".join(texts), encoding="utf-8")
                n += 1
        (d / "meta.json").write_text(json.dumps({"sha256": sha256, "file": meta["file"], "lang": lang, "kind": "pptx",
                                                 "date": dt.date.today().isoformat()}, ensure_ascii=False), encoding="utf-8")
        _cached_text.cache_clear()
        folded_text.cache_clear()
        return n
    with fitz.open(stream=data, filetype="pdf") as doc, tempfile.TemporaryDirectory() as tmp:
        for i, page in enumerate(doc, 1):
            if len(page.get_text("text").strip()) >= MIN_PAGE_CHARS or (d / f"p{i:03d}.txt").exists():
                continue
            img = Path(tmp) / f"p{i}.png"
            page.get_pixmap(dpi=dpi).save(img)
            r = subprocess.run(base + [str(img), "stdout", "-l", lang, "--psm", "3"], capture_output=True)
            (d / f"p{i:03d}.txt").write_text(r.stdout.decode("utf-8", errors="replace"), encoding="utf-8")
            n += 1
    (d / "meta.json").write_text(json.dumps({"sha256": sha256, "file": meta["file"], "lang": lang, "dpi": dpi,
                                             "date": dt.date.today().isoformat()}, ensure_ascii=False), encoding="utf-8")
    _cached_text.cache_clear()
    folded_text.cache_clear()
    return n


def _index(root=None) -> tuple[Path, dict]:
    f = cache_dir(root) / "index.json"
    return f, (json.loads(f.read_text(encoding="utf-8")) if f.exists() else {})


def _to_text(data: bytes, ctype: str, sha256: str | None = None, root=None) -> str:
    if data[:5] == b"%PDF-" or ("pdf" in ctype and b"%PDF-" in data[:1024]):
        return pdf_to_text(data, sha256, root)
    if data[:2] == b"PK":
        t = ooxml_text(data, sha256, root)
        if t is not None:
            return t
    raw = data.decode("utf-8", errors="replace")
    try:
        return html_to_text(raw)
    except Exception:  # noqa: BLE001 — malformed or binary payload (e.g. zip/XML served as html): strip tags crudely
        return re.sub(r"\s+", " ", re.sub(r"<[^>]{0,2000}>", " ", raw)).strip()


def fetch(url: str, refresh: bool = False, timeout: int = 60, root=None) -> Fetched:
    if any(h in url for h in forbidden_hosts(root)):
        raise ValueError("nguồn bị cấm truy cập tự động (configs/project.yaml corpus.forbidden_hosts)")
    idx_file, idx = _index(root)
    hit = idx.get(url)
    if hit and not refresh and (cache_dir(root) / hit["file"]).exists():
        data = (cache_dir(root) / hit["file"]).read_bytes()
        return Fetched(url, cache_dir(root) / hit["file"], hit["sha256"], hit["fetched_at"], hit["content_type"],
                       _to_text(data, hit["content_type"]))
    import requests

    r = requests.get(url, headers={"User-Agent": UA, "Accept": "text/html,application/pdf,*/*"}, timeout=timeout)
    r.raise_for_status()
    data, ctype = r.content, r.headers.get("content-type", "").lower()
    sha = hashlib.sha256(data).hexdigest()
    ext = ".pdf" if ("pdf" in ctype or data[:5] == b"%PDF-") else ".html"
    name = sha[:20] + ext
    (cache_dir(root) / name).write_bytes(data)
    fetched_at = dt.date.today().isoformat()
    write_index_entry(url, {"file": name, "sha256": sha, "fetched_at": fetched_at, "content_type": ctype,
                            "final_url": r.url}, root)
    return Fetched(url, cache_dir(root) / name, sha, fetched_at, ctype, _to_text(data, ctype))


def write_index_entry(url: str, meta: dict, root=None) -> None:
    """Add one entry to index.json under a lock file, re-reading the index first: several agents fetch in parallel and
    a plain read-modify-write lost 226 entries (files kept, index lines overwritten; store audits of 2/10/2026)."""
    lock = cache_dir(root) / "index.lock"
    for _ in range(400):
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            try:
                if time.time() - lock.stat().st_mtime > 60:          # stale lock of a killed process
                    lock.unlink(missing_ok=True)
                    continue
            except FileNotFoundError:
                continue
            time.sleep(0.05)
    else:
        raise TimeoutError(f"không lấy được {lock}")
    try:
        idx_file, idx = _index(root)
        idx[url] = meta
        tmp = idx_file.with_name("index.json.tmp")
        tmp.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, idx_file)
    finally:
        os.close(fd)
        lock.unlink(missing_ok=True)


def repair_index(records: list[dict], root=None) -> tuple[int, int]:
    """Restore index entries lost by concurrent writes: for every recorded page_sha256 absent from the index whose cached
    file (named by its first 20 hex digits) still exists and hashes to exactly that value, add one entry keyed by the
    record's URL (one entry per hash, so block_hashes is unaffected). Returns (restored, still missing)."""
    d = cache_dir(root)
    _, idx = _index(root)
    have = {m["sha256"] for m in idx.values()}
    todo: dict[str, dict] = {}
    for r in records:
        sha = r.get("page_sha256") or ""
        if len(sha) == 64 and sha not in have:
            todo.setdefault(sha, r)
    restored = missing = 0
    for sha, r in sorted(todo.items()):
        f = next((f for f in sorted(d.glob(sha[:20] + ".*"))
                  if f.suffix in (".pdf", ".html") and hashlib.sha256(f.read_bytes()).hexdigest() == sha), None)
        if f is None:
            missing += 1
            continue
        url = r.get("url") or f"sha256:{sha}"
        key = url if url not in idx else f"{url}#restored-{sha[:12]}"
        write_index_entry(key, {"file": f.name, "sha256": sha, "fetched_at": r.get("fetched_at"),
                                "content_type": "application/pdf" if f.suffix == ".pdf" else "text/html",
                                "final_url": url, "restored": "index entry rebuilt from the file hash"}, root)
        idx[key] = {"sha256": sha}
        restored += 1
    return restored, missing


def block_hashes(root=None) -> set[str]:
    """SHA-256 of HTML pages served for >= 2 different requested URLs: interstitial / anti-bot / consent pages
    (e.g. a repository returning the same HTML for several PDF links). Such a hash is not evidence of a value."""
    _, idx = _index(root)
    by: dict[str, set[str]] = {}
    for url, meta in idx.items():
        if "html" in (meta.get("content_type") or "") or meta["file"].endswith(".html"):
            by.setdefault(meta["sha256"], set()).add(url)
    return {sha for sha, urls in by.items() if len(urls) >= 2}


def cached_text(sha256: str, root=None) -> str | None:
    """Plain text of a cached source by its SHA-256 (None if not in the cache). Memoised per (sha, root): a cached file
    never changes under its hash, and the store check reads the same large PDFs for hundreds of records."""
    return _cached_text(sha256, str(root) if root is not None else None)


@functools.lru_cache(maxsize=128)
def _cached_text(sha256: str, root: str | None) -> str | None:
    _, idx = _index(root)
    for meta in idx.values():
        if meta["sha256"] == sha256 and (cache_dir(root) / meta["file"]).exists():
            return _to_text((cache_dir(root) / meta["file"]).read_bytes(), meta.get("content_type") or "", sha256, root)
    return None


@functools.lru_cache(maxsize=128)
def folded_text(sha256: str, root: str | None = None) -> str | None:
    """fold() of cached_text, memoised (see cached_text)."""
    t = _cached_text(sha256, root)
    return None if t is None else fold(t)


def fold(s: str) -> str:
    """Case/dash/whitespace-insensitive form for matching value strings against source text."""
    s = unicodedata.normalize("NFKC", s or "").translate(DASHES).replace(" ", " ").lower()
    return re.sub(r"\s+", " ", s).strip()


def contains(text: str, needle: str) -> bool:
    return fold(needle) in fold(text)


def grep(text: str, needle: str, width: int = 90, limit: int = 8) -> list[tuple[int | None, str]]:
    """(pdf page or None, short context) for each hit. For the agent's own checking only — do not store."""
    t, n = fold(text), fold(needle)
    marks = [(m.start(), int(m.group(1))) for m in re.finditer(r"\[\[page (\d+)\]\]", t)]
    out, start = [], 0
    while n and len(out) < limit:
        i = t.find(n, start)
        if i < 0:
            break
        page = max((p for pos, p in marks if pos <= i), default=None)
        out.append((page, t[max(0, i - width): i + len(n) + width]))
        start = i + len(n)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="sources")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("fetch"); s.add_argument("url"); s.add_argument("--refresh", action="store_true")
    sub.add_parser("repair-index", help="restore index entries lost by concurrent writes (from the cached files' hashes)")
    s = sub.add_parser("ocr", help="OCR the pages without a text layer of a cached PDF (sha256 or prefix >= 12 hex)")
    s.add_argument("sha"); s.add_argument("--lang", default="eng")
    s = sub.add_parser("grep", help="search a cached source by URL or by its SHA-256 (full or a prefix of >= 12 hex)")
    s.add_argument("url"); s.add_argument("needle"); s.add_argument("--width", type=int, default=90)
    a = ap.parse_args(argv)
    if a.cmd == "repair-index":
        parts = paths().root / "data" / "interim" / "foreign_parts"
        recs = [json.loads(x) for f in sorted(parts.glob("*.jsonl")) for x in f.read_text(encoding="utf-8").splitlines()
                if x.strip()]
        restored, missing = repair_index(recs)
        print(f"khôi phục {restored} mục chỉ mục; {missing} mã băm vẫn không có tệp")
        return 0
    if a.cmd == "ocr":
        _, idx = _index()
        shas = sorted({m["sha256"] for m in idx.values() if m["sha256"].startswith(a.sha)})
        if len(shas) != 1:
            print(f"{len(shas)} bản đệm có sha256 bắt đầu bằng {a.sha}")
            return 1
        print(f"OCR {ocr_source(shas[0], lang=a.lang)} trang -> {ocr_dir(shas[0])}")
        return 0
    if a.cmd == "grep" and re.fullmatch(r"[0-9a-f]{12,64}", a.url):
        _, idx = _index()
        shas = sorted({m["sha256"] for m in idx.values() if m["sha256"].startswith(a.url)})
        if len(shas) != 1:
            print(f"{len(shas)} bản đệm có sha256 bắt đầu bằng {a.url}")
            return 1
        text = cached_text(shas[0])
        if text is None:
            print(f"không đọc được bản đệm {shas[0][:16]}")
            return 1
        hits = grep(text, a.needle, a.width)
        for page, ctx in hits:
            print(f"[p.{page}] …{ctx}…" if page else f"…{ctx}…")
        print(f"{len(hits)} kết quả · sha256={shas[0][:16]}")
        return 0 if hits else 1
    f = fetch(a.url, refresh=getattr(a, "refresh", False))
    if a.cmd == "fetch":
        pages = f.text.count("[[page ")
        print(json.dumps({"url": f.url, "sha256": f.sha256, "fetched_at": f.fetched_at, "path": str(f.path),
                          "content_type": f.content_type, "chars": len(f.text), "pdf_pages": pages}, ensure_ascii=False))
        return 0
    hits = grep(f.text, a.needle, a.width)
    for page, ctx in hits:
        print(f"[p.{page}] …{ctx}…" if page else f"…{ctx}…")
    print(f"{len(hits)} kết quả · sha256={f.sha256[:16]} · fetched_at={f.fetched_at}")
    return 0 if hits else 1


if __name__ == "__main__":
    sys.exit(main())
