"""Deposit record of Addendum 6 (standard library only: the Kaggle runner imports this module).

prereg/addenda/addendum_6_filed.json is written by `scripts/analysis/extension.py file` after the addendum is on OSF. The
runner sends no main request and the analysis reads no output before the record exists, and both refuse a record that
does not belong to the addendum text in the repository."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

FOLDER = ("prereg", "addenda")
RECORD = "addendum_6_filed.json"
OSF = "https://osf.io/"


class NotFiled(RuntimeError):
    """Addendum 6 is not on OSF, or the record does not match the addendum in the repository."""


def addendum_path(root: Path) -> Path:
    found = sorted(Path(root).joinpath(*FOLDER).glob("*addendum_6*.md"))
    if len(found) != 1:
        raise NotFiled(f"cần đúng một tệp Addendum 6, thấy {len(found)}")
    return found[0]


def sha256(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def require_filed(root: Path) -> dict:
    """The deposit record, checked: OSF address, time of deposit, SHA-256 of the addendum text."""
    p = Path(root).joinpath(*FOLDER, RECORD)
    if not p.exists():
        raise NotFiled(f"Addendum 6 chưa có bản ghi nộp OSF ({'/'.join(FOLDER)}/{RECORD}): "
                       "chưa gửi câu hỏi chính và chưa đọc đầu ra của nghiên cứu mở rộng")
    rec = json.loads(p.read_text(encoding="utf-8"))
    if not str(rec.get("url") or "").startswith(OSF) or not rec.get("filed_at"):
        raise NotFiled(f"{RECORD}: thiếu địa chỉ OSF hoặc thời điểm nộp")
    add = addendum_path(root)
    if rec.get("addendum") != add.name or rec.get("sha256") != sha256(add):
        raise NotFiled(f"{RECORD}: SHA-256 không khớp {add.name} trong repo")
    return rec
