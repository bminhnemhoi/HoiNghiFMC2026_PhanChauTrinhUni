"""Upload the preregistration addenda to the OSF project linked to the registration (https://osf.io/s9exr; registration
https://osf.io/jcwkd). Human gates HG4.15 (Addenda 2–3, final since October) and HG4.14 (Addendum 4 + Annex A, after
milestone M2). The AUTHOR runs this script (CLAUDE.md: OSF submissions are the author's act); Claude only prepared it.

Needs an OSF personal access token with scope osf.full_write in the project .env as OSF_TOKEN=... (created at
https://osf.io/settings/tokens). The token is read with python-dotenv and never printed.

For every file: compute SHA-256 locally → upload through the OSF files API (WaterButler; a new version if a file of
the same name exists) → compare the SHA-256 that OSF reports → record name, OSF path, modified time (OSF's timestamp)
and links in state/gates/<gate>_osf_upload.json.

  .venv\\Scripts\\python.exe scripts\\osf_upload_addenda.py --set 2-3 --dry-run   # check token + list files, no upload
  .venv\\Scripts\\python.exe scripts\\osf_upload_addenda.py --set 2-3             # HG4.15
  .venv\\Scripts\\python.exe scripts\\osf_upload_addenda.py --set 4               # HG4.14 (only when Claude says final)
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
NODE = "s9exr"
API = "https://api.osf.io/v2"
FILES = "https://files.osf.io/v1/resources"
SETS = {
    "2-3": ("HG4.15", ["prereg/addenda/2026-10-25_addendum_2_atom_freeze.md",
                       "prereg/addenda/2026-10-26_addendum_3_question_freeze.md"]),
    "4": ("HG4.14", ["prereg/addenda/2026-11-18_addendum_4_pre_run.md",
                     "review/coauthor_check/addendum4_procedure.md"]),
    "5": ("HG4.18", ["prereg/addenda/2026-12-08_addendum_5_exploratory.md"]),
    "6": ("HG4.19", ["prereg/addenda/2026-12-16_addendum_6_extension.md",
                     "prereg/addenda/addendum_6_format_check.json"]),
}
UPLOAD_NAMES = {"review/coauthor_check/addendum4_procedure.md": "2026-11-18_addendum_4_annex_A_coauthor_check.md"}


def _token() -> str:
    from dotenv import dotenv_values

    tok = (dotenv_values(ROOT / ".env") or {}).get("OSF_TOKEN")
    if not tok:
        raise SystemExit("Thiếu OSF_TOKEN trong .env (tạo tại https://osf.io/settings/tokens, quyền osf.full_write)")
    return tok


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def existing(session) -> dict[str, dict]:
    """name -> file entry at the root of the project's OSF Storage."""
    out, url = {}, f"{API}/nodes/{NODE}/files/osfstorage/?page[size]=100"
    while url:
        r = session.get(url, timeout=60)
        r.raise_for_status()
        js = r.json()
        for d in js.get("data", []):
            if d["attributes"].get("kind") == "file":
                out[d["attributes"]["name"]] = d
        url = (js.get("links") or {}).get("next")
    return out


def upload(session, path: Path, name: str, current: dict | None) -> dict:
    data = path.read_bytes()
    if current:                                   # new version of the same file
        url = current["links"]["upload"] + "?kind=file"
    else:
        url = f"{FILES}/{NODE}/providers/osfstorage/?kind=file&name={quote(name)}"
    r = session.put(url, data=data, timeout=300)
    r.raise_for_status()
    return r.json()


def main(argv=None) -> int:
    import requests

    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True, choices=sorted(SETS))
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    gate, files = SETS[a.set]
    s = requests.Session()
    s.headers["Authorization"] = f"Bearer {_token()}"
    me = s.get(f"{API}/users/me/", timeout=60)
    if me.status_code != 200:
        raise SystemExit(f"Token không hợp lệ (HTTP {me.status_code})")
    print(f"Đăng nhập OSF: {me.json()['data']['attributes'].get('full_name')} · project https://osf.io/{NODE}")
    have = existing(s)
    records = []
    for rel in files:
        p = ROOT / rel
        name = UPLOAD_NAMES.get(rel, p.name)
        sha = _sha(p)
        print(f"- {rel} → {name} (SHA-256 {sha[:16]}…){' [đã có trên OSF: tải phiên bản mới]' if name in have else ''}")
        if a.dry_run:
            continue
        js = upload(s, p, name, have.get(name))
        attr = js.get("data", {}).get("attributes", {}) or js.get("attributes", {})
        osf_sha = ((attr.get("extra") or {}).get("hashes") or {}).get("sha256")
        if osf_sha and osf_sha != sha:
            raise SystemExit(f"SHA-256 trên OSF ({osf_sha[:16]}…) khác tệp gốc — dừng")
        records.append({"file": rel, "osf_name": name, "sha256": sha, "osf_sha256": osf_sha,
                        "osf_path": attr.get("path"), "osf_modified_utc": attr.get("modified_utc") or attr.get("modified"),
                        "links": js.get("data", {}).get("links", {}) or js.get("links", {})})
        print(f"  ✓ tải xong, OSF ghi thời điểm {records[-1]['osf_modified_utc']}; SHA-256 khớp: {osf_sha == sha}")
    if a.dry_run:
        print("(dry-run: chưa tải gì)")
        return 0
    out = ROOT / "state" / "gates" / f"{gate}_osf_upload.json"
    out.write_text(json.dumps({"gate": gate, "node": NODE, "uploaded_at_local": dt.datetime.now().isoformat(
        timespec="seconds"), "files": records}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Bằng chứng: {out}\nGõ trong Claude Code: XONG {gate} đã tải lên https://osf.io/{NODE}/files (xem {out.name})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
