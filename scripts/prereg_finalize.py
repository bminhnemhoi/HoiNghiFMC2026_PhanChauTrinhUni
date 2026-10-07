#!/usr/bin/env python3
"""HG2.9 helper: resolve the "[pending author confirmation, see review/prereg/response.md Dxx]" markers of the
registration text after THE AUTHOR has decided, and build the upload package. Claude runs `accept` only after the
author's own decision in chat (quoted in --note); it never decides for the author.

  PYTHONUTF8=1 .venv/Scripts/python scripts/prereg_finalize.py status            # markers left, per decision
  PYTHONUTF8=1 .venv/Scripts/python scripts/prereg_finalize.py accept --ids all --note "<author's words, date>"
  PYTHONUTF8=1 .venv/Scripts/python scripts/prereg_finalize.py accept --ids D13,D14 --note "..."
  PYTHONUTF8=1 .venv/Scripts/python scripts/prereg_finalize.py pack              # logs/osf_upload/: zip + text

`accept` removes a marker only when EVERY decision it names is accepted (the default text stays as written), and logs
the acceptance in review/prereg/response.md. A decision the author changes is edited by hand first (DECISIONS +
Addendum), then accepted. Re-run scripts/prereg_snapshot.py --pdf afterwards (the text is hashed).
"""
from __future__ import annotations

import argparse
import re
import sys
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREREG = ROOT / "prereg" / "osf_preregistration.md"
RESPONSE = ROOT / "review" / "prereg" / "response.md"
MARKER = re.compile(r" ?\[pending author confirmation, see review/prereg/response\.md ([^\]]+)\]")


def marker_ids(inner: str) -> list[str]:
    """'D20, D23' -> ['D20', 'D23']; 'D30 — the author approved …' -> ['D30']."""
    return re.findall(r"\bD\d+\b", inner.split("—")[0])


def status(text: str) -> Counter:
    return Counter(i for m in MARKER.finditer(text) for i in marker_ids(m.group(1)))


def accept(text: str, ids: set[str] | None) -> tuple[str, int]:
    """Remove markers whose decisions are all in `ids` (None = all). Returns (new text, markers removed)."""
    n = 0

    def repl(m: re.Match) -> str:
        nonlocal n
        if ids is None or set(marker_ids(m.group(1))) <= ids:
            n += 1
            return ""
        return m.group(0)

    return MARKER.sub(repl, text), n


def pack() -> Path:
    out = ROOT / "logs" / "osf_upload"
    out.mkdir(parents=True, exist_ok=True)
    z = out / "analysis_plan.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as h:
        for f in sorted((ROOT / "prereg" / "analysis_plan").rglob("*")):
            if f.is_file():
                h.write(f, f.relative_to(ROOT / "prereg"))
        for f in sorted((ROOT / "prereg" / "addenda").glob("*.md")):
            h.write(f, f.relative_to(ROOT / "prereg"))
    (out / "osf_preregistration.md").write_text(PREREG.read_text(encoding="utf-8"), encoding="utf-8")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    a = sub.add_parser("accept")
    a.add_argument("--ids", required=True, help="all | D13,D14,...")
    a.add_argument("--note", required=True, help="the author's own words and date (logged)")
    sub.add_parser("pack")
    args = ap.parse_args(argv)
    text = PREREG.read_text(encoding="utf-8")
    if args.cmd == "status":
        st = status(text)
        print(f"{sum(st.values())} lần nhắc chờ xác nhận: " + ", ".join(f"{k}×{v}" for k, v in
                                                                    sorted(st.items(), key=lambda x: int(x[0][1:]))))
        return 0
    if args.cmd == "accept":
        ids = None if args.ids.strip().lower() == "all" else {x.strip() for x in args.ids.split(",") if x.strip()}
        new, n = accept(text, ids)
        PREREG.write_text(new, encoding="utf-8")
        stamp = datetime.now().astimezone().isoformat(timespec="minutes")
        with RESPONSE.open("a", encoding="utf-8") as h:
            h.write(f"\n- {stamp} · Tác giả xác nhận {'mọi mục mặc định' if ids is None else ', '.join(sorted(ids))} "
                    f"(gỡ {n} dấu chờ trong bản đăng ký bằng scripts/prereg_finalize.py). Lời tác giả: {args.note}\n")
        print(f"gỡ {n} dấu; còn {sum(status(new).values())}. Chạy lại: scripts/prereg_snapshot.py --pdf")
        return 0
    out = pack()
    print(f"gói tải lên OSF -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
