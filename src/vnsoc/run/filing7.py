"""Deposit record of Addendum 7 (standard library only, like vnsoc.run.filing, which is hash-registered, tied to
Addendum 6 and not edited). Written by an AI agent on 24 December 2026 and revised by an AI agent the same day after
a review by two AI agents (review/method_upgrade_2026-12-23/extension_companion_verify.md); no person has checked
this code.

prereg/addenda/addendum_7_filed.json is written by `scripts/analysis/extension_companion.py file` after the author
has put the addendum on OSF; the address and the time of deposit are copied from the OSF page by the author, never
made up by an agent. A driver that depends on Addendum 7 calls `require_filed` first and stops on a record that is
missing or does not belong to the addendum text in the repository. This module is the only writer of the record.

Contract (the one of vnsoc.run.filing, for Addendum 7):
  addendum_path(root)                  the single regular file in prereg/addenda/ whose name contains 'addendum_7'
                                       and ends in '.md' (letters compared without case, so that a draft or a second
                                       copy is never overlooked). None or several: refused. Its name must have the
                                       form <YYYY-MM-DD>_addendum_7[_<words>].md, written exactly so, and must not
                                       contain 'addendum_6': such a file would also be counted by the registered
                                       gate of Addendum 6 and stop the registered analysis
  require_filed(root)                  the record, after checking the OSF address, the time of deposit (strict form
                                       below; not in the future; not before the deposit of Addendum 6 when that
                                       record is readable) and the SHA-256 of the addendum text
  write_record(root, url, filed_at)    creates the record after the same checks; refuses an existing record unless
                                       overwrite=True (the replaced record is kept under 'replaced'). The same
                                       deposit given twice is not a new record: the existing one is returned
  listed_hashes(data)                  {repository path: SHA-256} of a parsed hash list (configs/addendum7.yaml):
                                       every mapping item 'path: 64 hexadecimal digits' and every mapping with the
                                       items 'path' (or 'file') and 'sha256', at any depth
  require_hashes(root, listed, need)   the code pin of the addendum: the addendum text contains the SHA-256 of
                                       configs/addendum7.yaml, every listed file has the listed SHA-256, and every
                                       path of `need` is listed. Without it a driver could be changed after the
                                       deposit and every check on the record would still pass
Time of deposit: YYYY-MM-DDTHH:MM[:SS[.ffffff]] followed by 'Z' or an offset ±HH:MM. The form is matched before the
standard parser is called, so that the same record is accepted or refused by every supported Python version.
Address: https://osf.io/<letters and digits>[/, ? or # and more], printable ASCII only.
Every refusal raises NotFiled7.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from collections.abc import Iterable, Mapping
from pathlib import Path

FOLDER = ("prereg", "addenda")
RECORD = "addendum_7_filed.json"
RECORD_6 = "addendum_6_filed.json"
PATTERN = "*addendum_7*.md"
HASH_LIST = ("configs", "addendum7.yaml")
OSF = "https://osf.io/"
FIELDS = ("addendum", "sha256", "url", "filed_at")
NAME = re.compile(r"\d{4}-\d{2}-\d{2}_addendum_7(?:_[A-Za-z0-9][A-Za-z0-9_\-]*)?\.md")
URL = re.compile(r"https://osf\.io/[A-Za-z0-9]+(?:[/?#][\x21-\x7e]*)?")
HM = r"(?:[01]\d|2[0-3]):[0-5]\d"
TIME = re.compile(rf"(\d{{4}}-\d{{2}}-\d{{2}}T{HM})(?::([0-5]\d)(?:\.(\d{{1,6}}))?)?(Z|[+\-]{HM})")
HEX64 = re.compile(r"[0-9a-f]{64}")


class NotFiled7(RuntimeError):
    """Addendum 7 is not on OSF, the record does not match the addendum in the repository, or a record was refused."""


def addendum_path(root: Path) -> Path:
    folder = Path(root).joinpath(*FOLDER)
    try:
        found = sorted(p for p in folder.iterdir() if "addendum_7" in p.name.lower()
                       and p.name.lower().endswith(".md") and p.is_file()) if folder.is_dir() else []
    except OSError as e:
        raise NotFiled7(f"không đọc được thư mục {'/'.join(FOLDER)}: {e}") from None
    if len(found) != 1:
        raise NotFiled7(f"cần đúng một tệp Addendum 7 ({'/'.join(FOLDER)}/{PATTERN}), thấy {len(found)}")
    name = found[0].name
    if not NAME.fullmatch(name):
        raise NotFiled7(f"tên tệp Addendum 7 phải có dạng <YYYY-MM-DD>_addendum_7[_<chữ>].md, thấy {name!r}")
    if "addendum_6" in name.lower():
        raise NotFiled7(f"tên tệp Addendum 7 không được chứa 'addendum_6' ({name!r}): cổng đã đăng ký của Addendum 6 "
                        "sẽ đếm thêm tệp này và chặn phân tích đã đăng ký; hãy đổi tên tệp")
    return found[0]


def record_path(root: Path) -> Path:
    return Path(root).joinpath(*FOLDER, RECORD)


def sha256(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def is_osf(url) -> bool:
    """An address https://osf.io/<letters and digits>, optionally followed by '/', '?' or '#' and printable ASCII."""
    return isinstance(url, str) and URL.fullmatch(url) is not None


def parse_time(filed_at) -> dt.datetime:
    """The time of deposit in the strict form of the module docstring, as a time with an offset."""
    s = filed_at.strip() if isinstance(filed_at, str) else ""
    m = TIME.fullmatch(s)
    if not m:
        raise NotFiled7("thời điểm nộp phải có dạng YYYY-MM-DDTHH:MM[:SS] kèm 'Z' hoặc độ lệch ±HH:MM "
                        f"(ví dụ 2026-12-26T08:09:13+00:00), nhận được {filed_at!r}")
    head, sec, frac, off = m.groups()
    text = f"{head}:{sec or '00'}.{(frac or '0').ljust(6, '0')}{'+00:00' if off == 'Z' else off}"
    try:
        return dt.datetime.fromisoformat(text)
    except ValueError:
        raise NotFiled7(f"thời điểm nộp không phải một thời điểm có thật: {filed_at!r}") from None


def addendum6_time(root: Path) -> dt.datetime | None:
    """Time of deposit in the record of Addendum 6; None when that record is absent or its time is not in the strict
    form (the record of Addendum 6 is checked by vnsoc.run.filing, not here)."""
    try:
        rec = json.loads(Path(root).joinpath(*FOLDER, RECORD_6).read_text(encoding="utf-8"))
        return parse_time(rec.get("filed_at"))
    except (OSError, ValueError, AttributeError, NotFiled7):
        return None


def check_time(root: Path, filed_at, now: dt.datetime | None = None) -> dt.datetime:
    """The time of deposit, refused when it is later than `now` (default: the present) or earlier than the deposit
    of Addendum 6."""
    t = parse_time(filed_at)
    now = now if now is not None else dt.datetime.now(dt.timezone.utc)
    if t > now:
        raise NotFiled7(f"thời điểm nộp ở tương lai ({filed_at!r}; bây giờ là {now.isoformat(timespec='seconds')}): "
                        "chép đúng thời điểm trên trang OSF")
    t6 = addendum6_time(root)
    if t6 is not None and t < t6:
        raise NotFiled7(f"thời điểm nộp ({filed_at!r}) sớm hơn lần nộp Addendum 6 ({t6.isoformat()})")
    return t


def require_filed(root: Path, now: dt.datetime | None = None) -> dict:
    """The deposit record, checked: OSF address, time of deposit, SHA-256 of the addendum text."""
    p = record_path(root)
    if not p.is_file():
        raise NotFiled7(f"Addendum 7 chưa có bản ghi nộp OSF ({'/'.join(FOLDER)}/{RECORD}): "
                        "chưa chạy phân tích nào phụ thuộc Addendum 7")
    try:
        rec = json.loads(p.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        raise NotFiled7(f"{RECORD}: không đọc được JSON") from None
    if not isinstance(rec, dict):
        raise NotFiled7(f"{RECORD}: không phải một bản ghi")
    if not is_osf(rec.get("url")) or not rec.get("filed_at"):
        raise NotFiled7(f"{RECORD}: thiếu địa chỉ OSF hoặc thời điểm nộp")
    try:
        check_time(root, rec["filed_at"], now)
    except NotFiled7 as e:
        raise NotFiled7(f"{RECORD}: {e}") from None
    add = addendum_path(root)
    if rec.get("addendum") != add.name or rec.get("sha256") != sha256(add):
        raise NotFiled7(f"{RECORD}: SHA-256 không khớp {add.name} trong repo")
    return rec


def write_record(root: Path, url: str, filed_at: str, *, overwrite: bool = False,
                 now: dt.datetime | None = None) -> dict:
    """Create the deposit record of the addendum text now in the repository and return it."""
    add = addendum_path(root)
    if not is_osf(url):
        raise NotFiled7(f"cần địa chỉ {OSF}<mã>…, chỉ gồm ký tự ASCII in được, nhận được {url!r}")
    check_time(root, filed_at, now)
    rec = {"addendum": add.name, "sha256": sha256(add), "url": url, "filed_at": filed_at.strip()}
    p = record_path(root)
    old = None
    if p.exists():
        try:
            raw = p.read_bytes()
        except OSError as e:
            raise NotFiled7(f"{RECORD}: không đọc được, không ghi đè: {e}") from None
        text = raw.decode("utf-8", errors="replace")
        try:
            old = json.loads(raw.decode("utf-8"))
        except ValueError:
            old = {"unreadable": text}
        if isinstance(old, dict) and all(old.get(k) == rec[k] for k in FIELDS):
            return old                                             # the same deposit: nothing to write
        if not overwrite:
            raise NotFiled7(f"đã có bản ghi nộp Addendum 7, không ghi đè: {text}")
    rec["recorded_at"] = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    if old is not None:
        rec["replaced"] = old
    p.write_bytes(json.dumps(rec, ensure_ascii=False, indent=1).encode("utf-8"))
    return rec


# ------------------------------------------------------------------ the code pin of the addendum
def hash_list_path(root: Path) -> Path:
    return Path(root).joinpath(*HASH_LIST)


def listed_hashes(data) -> dict[str, str]:
    """{repository path: SHA-256} of a parsed hash list, in either of two layouts, at any depth and under any group
    names: (a) a mapping item whose key is the path and whose value is 64 lower-case hexadecimal digits (the layout
    of configs/registered_inputs.yaml); (b) a mapping with the items 'path' (or 'file') and 'sha256'. A path listed
    twice with two values, an absolute path and a path with '..' are refused."""
    out: dict[str, str] = {}

    def add(path: str, value: str) -> None:
        rel = path.replace("\\", "/")
        if rel.startswith("/") or ":" in rel or ".." in rel.split("/"):
            raise NotFiled7(f"danh sách băm: đường dẫn phải nằm trong repo, thấy {path!r}")
        if out.get(rel, value) != value:
            raise NotFiled7(f"danh sách băm: {rel} có hai giá trị khác nhau")
        out[rel] = value

    def is_hash(v) -> bool:
        return isinstance(v, str) and HEX64.fullmatch(v) is not None

    def walk(x) -> None:
        if isinstance(x, Mapping):
            named = x.get("path", x.get("file"))
            if isinstance(named, str) and is_hash(x.get("sha256")):       # layout (b)
                add(named, x["sha256"])
                return
            for k, v in x.items():
                if isinstance(k, str) and is_hash(v):                     # layout (a)
                    add(k, v)
                else:
                    walk(v)
        elif isinstance(x, (list, tuple)):
            for v in x:
                walk(v)

    walk(data)
    return out


def require_hashes(root: Path, listed: Mapping[str, str], need: Iterable[str] = ()) -> dict:
    """The code pin, checked in this order: (1) the hash list configs/addendum7.yaml exists and the addendum text
    contains its SHA-256 (the record of deposit fixes the text, the text fixes the list); (2) every path of `need` is
    listed; (3) every listed file exists and has the listed SHA-256. Returns {'hash_list': {'path', 'sha256'},
    'files': {path: SHA-256}}."""
    root = Path(root)
    lp = hash_list_path(root)
    name = "/".join(HASH_LIST)
    if not lp.is_file():
        raise NotFiled7(f"chưa có danh sách băm {name} của Addendum 7: mã phụ thuộc Addendum 7 chưa được cố định")
    own = sha256(lp)
    add = addendum_path(root)
    try:
        text = add.read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        raise NotFiled7(f"không đọc được {add.name}: {e}") from None
    if own not in text:
        raise NotFiled7(f"văn bản {add.name} không chứa SHA-256 của {name} ({own[:12]}…): danh sách băm không phải "
                        "bản đã nộp cùng Addendum 7")
    missing = sorted(set(need) - set(listed))
    if missing:
        raise NotFiled7(f"{name} không liệt kê: {missing}")
    for rel, want in listed.items():
        f = root / rel
        if not f.is_file():
            raise NotFiled7(f"thiếu tệp ghi trong {name}: {rel}")
        got = sha256(f)
        if got != want:
            raise NotFiled7(f"{rel}: SHA-256 {got[:12]} khác giá trị {want[:12]} ghi trong {name}: tệp đã đổi sau khi "
                            "Addendum 7 được cố định")
    return {"hash_list": {"path": name, "sha256": own}, "files": dict(listed)}
