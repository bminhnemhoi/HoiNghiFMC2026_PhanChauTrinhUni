"""Companion driver of the model-extension study (decision D108, parts D and G; gate: Addendum 7).
Analysis code: vnsoc.analysis.extension_companion. Written by an AI agent on 24 December 2026 and revised by an AI
agent the same day after a review by two AI agents (review/method_upgrade_2026-12-23/extension_companion_verify.md);
no person has checked this code. The registered driver scripts/analysis/extension.py is hash-registered, is not
edited, and stays the only code that decides E1 to E4; this driver adds two displays and takes no decision.

  file     record the OSF deposit of Addendum 7 (address and time copied from the OSF page by the author) in
           prereg/addenda/addendum_7_filed.json, after the code pin (check 3 below) holds; an existing record is not
           overwritten without --overwrite
  results  refused, in this order, unless:
           (1) addendum6   Addendum 6 is on file (vnsoc.run.filing);
           (2) addendum7   Addendum 7 is on file (vnsoc.run.filing7);
           (3) hashes      the code pin of Addendum 7 holds: the addendum text contains the SHA-256 of
                           configs/addendum7.yaml, every file listed there is unchanged, and this driver, its
                           analysis module, filing7.py and the wording rules are listed;
           (4) registered  every hash-registered analysis input is unchanged, and the registered extension code and
                           constants are in that list;
           (5) summary     results/extension/summary.json exists and holds the blocks of the registered driver;
           (6) registry    results/numbers.json holds ext.n_core and ext.e1.supported written by
                           scripts/analysis/extension.py, and they agree with summary.json: the registered analysis
                           has run, so this driver is never the first look at E1 to E4;
           (7) outcomes    the graded outcomes frame of the registered `grade` step exists.
           It then ties the frame to summary.json (per-model counts and means, E4 shares and estimate; refusal
           'consistency'), computes the slope of each model family (the registered ladder_slope, one family at a
           time; descriptive: no interval, no P value, no decision; shown only when the registered E4 is supported
           and the two readings of the share agree), copies E1 to E4 under grader 1.3.5 from summary.json (nothing
           recomputed; shown only when both passes cover the same models and answers), and writes the keys
           ext.e4.fam.* and ext.g135.* (names: docstring of vnsoc.analysis.extension_companion) and then
           results/extension/companion.json. The same key names are written on every run; a registry key of this
           driver that the run would not write, or a key of another source, is a refusal ('keys'). A malformed
           input is a refusal under the name of its check, not a traceback. --dry-run prints the keys and writes
           companion_dry_run.json only. Running it again gives the same file and the same keys

It reads data/processed/analysis_extension/outcomes.parquet and results/extension/summary.json; it never reads a raw
model output (data/runs/).

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/extension_companion.py file --url U --filed-at T
  ... extension_companion.py results [--dry-run]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import extension as ax  # noqa: E402
from vnsoc.analysis import extension_companion as ac  # noqa: E402
from vnsoc.run import filing, filing7  # noqa: E402

SOURCE = "scripts/analysis/extension_companion.py"
REGISTERED_SOURCE = "scripts/analysis/extension.py"
WORK = ("data", "processed", "analysis_extension")
OUT = ("results", "extension")
# files that the hash list of Addendum 7 must hold for this driver to run
PINNED = ("src/vnsoc/analysis/extension_companion.py", SOURCE, "src/vnsoc/run/filing7.py",
          "manuscript/jamia/interpretation_rules_addendum6.md")
# registered inputs of Addendum 6 that must be IN the registered list (an empty list checks nothing)
REGISTERED = (REGISTERED_SOURCE, "src/vnsoc/analysis/extension.py", "src/vnsoc/run/filing.py",
              "src/vnsoc/run/extension.py", "configs/extension.yaml")
REGISTERED_KEYS = ("ext.n_core", "ext.e1.supported")       # written by every run of the registered `results`
BAD_INPUT = (KeyError, TypeError, ValueError, AttributeError)


class Refused(SystemExit):
    """A refusal of this driver; `gate` names the check that failed."""

    def __init__(self, gate: str, message: str):
        super().__init__(f"TỪ CHỐI [{gate}]: {message}")
        self.gate = gate


def _why(e: BaseException, known: tuple = ()) -> str:
    return str(e) if isinstance(e, known) else f"đầu vào hỏng hoặc không đọc được ({type(e).__name__}: {e})"


def say(text: str) -> None:
    """print() that cannot fail on a console whose encoding lacks a character (cp1252 has no '−')."""
    try:
        print(text)
    except UnicodeEncodeError:
        enc = getattr(sys.stdout, "encoding", None) or "ascii"
        print(text.encode(enc, errors="replace").decode(enc))


def hash_list(root: Path) -> dict:
    """Check 3: the code pin of Addendum 7 (vnsoc.run.filing7.require_hashes) with the files of `PINNED`."""
    import yaml

    p = filing7.hash_list_path(root)
    data = yaml.safe_load(p.read_text(encoding="utf-8")) if p.is_file() else {}
    return filing7.require_hashes(root, filing7.listed_hashes(data), PINNED)


def registry(root: Path) -> dict:
    p = root / "results" / "numbers.json"
    reg = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    if not isinstance(reg, dict):
        raise ValueError("results/numbers.json không phải một bảng khóa")
    return reg


def registered_keys(reg: dict, C: dict) -> dict:
    """Check 6: the keys that every run of the registered `results` writes exist, come from the registered driver
    and agree with summary.json."""
    got = {}
    for k in REGISTERED_KEYS:
        e = reg.get(k)
        if not isinstance(e, dict) or e.get("source") != REGISTERED_SOURCE:
            raise Refused("registry", f"results/numbers.json chưa có khóa {k} do {REGISTERED_SOURCE} ghi: phân tích "
                          "đã đăng ký (`scripts/analysis/extension.py results`) phải chạy xong trước; driver bổ trợ "
                          "không bao giờ là lần đầu xem E1–E4")
        got[k] = e
    sup = C["E1"]["supported"]
    want = "yes" if sup is True else "no" if sup is False else None
    if got["ext.n_core"].get("value") != len(C["core_models"]) or got["ext.e1.supported"].get("display") != want:
        raise Refused("registry", "khóa ext.n_core, ext.e1.supported trong results/numbers.json không khớp "
                      "summary.json: summary.json không phải của lần chạy đã ghi các khóa đó")
    return got


def gates(root: Path) -> dict:
    """The seven checks, in the fixed order; returns the records, the parsed summary and the outcomes path."""
    from vnsoc.run.engine import InputChanged, verify_registered

    try:
        rec6 = filing.require_filed(root)
    except Exception as e:
        raise Refused("addendum6", _why(e, (filing.NotFiled,))) from None
    try:
        rec7 = filing7.require_filed(root)
    except Exception as e:
        raise Refused("addendum7", _why(e, (filing7.NotFiled7,))) from None
    try:
        pin = hash_list(root)
    except Exception as e:
        raise Refused("hashes", _why(e, (filing7.NotFiled7,))) from None
    try:
        verify_registered("analysis", root)
        verify_registered("analysis", root, only=list(REGISTERED))
    except Exception as e:
        raise Refused("registered", _why(e, (InputChanged,))) from None
    path = root.joinpath(*OUT, "summary.json")
    if not path.is_file():
        raise Refused("summary", f"chưa có {'/'.join(OUT)}/summary.json: phân tích đã đăng ký "
                      "(`scripts/analysis/extension.py results`) phải chạy trước; driver bổ trợ không bao giờ là "
                      "lần đầu xem E1–E4")
    try:
        raw = path.read_bytes()
        summary = json.loads(raw.decode("utf-8"))
        ok = all(isinstance(summary[k], dict) for k in ("confirmatory", "secondary"))
    except Exception as e:
        raise Refused("summary", f"summary.json: {_why(e)}") from None
    if not ok:
        raise Refused("summary", "summary.json không có khối 'confirmatory' và 'secondary' của driver đã đăng ký")
    try:
        reg = registry(root)
        regkeys = registered_keys(reg, summary["confirmatory"])
    except BAD_INPUT + (OSError,) as e:
        raise Refused("registry", f"results/numbers.json hoặc summary.json: {_why(e)}") from None
    outcomes = root.joinpath(*WORK, "outcomes.parquet")
    if not outcomes.is_file():
        raise Refused("outcomes", f"chưa có {'/'.join(WORK)}/outcomes.parquet (bảng kết cục do "
                      "`scripts/analysis/extension.py grade` ghi)")
    return {"addendum_6": rec6, "addendum_7": rec7, "pin": pin, "summary": summary, "summary_raw": raw,
            "registry": reg, "registered_keys": regkeys, "outcomes": outcomes}


def filing_order(rec7: dict, regkeys: dict, rerun) -> dict:
    """Was Addendum 7 filed before the registered driver wrote its results? D108 allows changes to the wording only
    until `extension.py results` runs. True | False | None (None: a time cannot be read, or the registered analysis
    was run again, so the time of its first run is not in the registry). The note goes into every key."""
    t7 = filing7.parse_time(rec7["filed_at"])
    times = []
    for e in regkeys.values():
        try:
            times.append(filing7.parse_time(e.get("generated")))
        except filing7.NotFiled7:
            pass
    first = min(times) if len(times) == len(regkeys) else None
    before = None if first is None else bool(t7 < first)
    if before and rerun:
        before = None
    note = {True: "", False: "Addendum 7 nộp SAU khi driver đã đăng ký ghi kết quả: hậu nghiệm (post hoc); ",
            None: "không xác định được Addendum 7 nộp trước hay sau kết quả đã đăng ký; "}[before]
    return {"addendum_7_filed_at": rec7["filed_at"],
            "registered_results_generated": None if first is None else first.isoformat(),
            "registered_rerun": rerun, "filed_before_registered_results": before, "note": note}


def key_conflicts(names, reg: dict) -> dict:
    """Registry keys that stop a run: a key of this run that another source wrote (never overwritten), and a key
    under this driver's prefixes that this run would not write (it would stay beside the new ones)."""
    def src(k):
        return reg[k].get("source") if isinstance(reg[k], dict) else None

    other = {k: src(k) for k in names if k in reg and src(k) != SOURCE}
    stale = sorted(k for k in reg if k.startswith(ac.PREFIXES) and k not in set(names))
    return {"other_source": other, "stale": stale}


def json_safe(x):
    """Plain JSON values; a non-finite number becomes null."""
    if isinstance(x, dict):
        return {str(k): json_safe(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [json_safe(v) for v in x]
    if hasattr(x, "item") and not isinstance(x, (str, bytes)):
        x = x.item()
    if isinstance(x, float) and not math.isfinite(x):
        return None
    return x


def results(a, root: Path = ROOT, design: dict | None = None) -> dict:
    import pandas as pd

    g = gates(root)
    summary = g["summary"]
    C, S = summary["confirmatory"], summary["secondary"]
    try:
        d = pd.read_parquet(g["outcomes"])
    except Exception as e:
        raise Refused("outcomes", f"outcomes.parquet: {_why(e)}") from None
    try:
        D = design if design is not None else ax.design(root)
        fam = ac.per_family_slopes(d, D)
        check = ac.consistency(d, D, fam, C, S)
    except BAD_INPUT as e:
        raise Refused("consistency", f"không đối chiếu được outcomes.parquet với summary.json: {_why(e)}") from None
    if not check["ok"]:
        raise Refused("consistency", f"outcomes.parquet không khớp summary.json ở: {check['problems']} (lệch lớn nhất "
                      f"của ô A1 tiếng Việt {check['max_cell_diff']}; trung bình độ dốc các họ "
                      f"{check['mean_of_families']}, E4 đã lưu {check['registered_e4']}; lệch tỉ lệ lớn nhất "
                      f"{check['max_share_diff']}): bảng kết cục hoặc thiết kế không phải của lần phân tích đã đăng "
                      "ký; không ghi gì")
    try:
        order = filing_order(g["addendum_7"], g["registered_keys"], summary.get("rerun"))
        shares = ac.share_check(fam, S)
        view = ac.family_display(fam, C, shares)
        word_d = ac.family_wording(view)
        table = ac.g135_table(summary)
        word_g = ac.wording(table)
        K = ac.keys(view, shares, table, order["note"])
    except BAD_INPUT as e:
        raise Refused("summary", f"summary.json: {_why(e)}") from None
    bad = key_conflicts(K.rows, g["registry"])
    if bad["other_source"]:
        raise Refused("keys", f"khóa đã thuộc nguồn khác, không ghi đè: {bad['other_source']}")
    if bad["stale"]:
        raise Refused("keys", f"registry còn khóa của driver này mà lần chạy này không ghi: {bad['stale']}; không ghi "
                      "thêm để tránh hai bộ khóa trái nhau")
    out = {"driver": SOURCE, "dry_run": bool(a.dry_run), "addendum_7": g["addendum_7"],
           "addendum_6": {k: g["addendum_6"].get(k) for k in ("addendum", "sha256")},
           "addendum_7_hash_list": g["pin"]["hash_list"],
           "code_sha256": {p: g["pin"]["files"][p] for p in PINNED},
           "summary_sha256": hashlib.sha256(g["summary_raw"]).hexdigest(),
           "outcomes_sha256": filing7.sha256(g["outcomes"]),
           "order": {k: v for k, v in order.items() if k != "note"},
           "resampling": "none (D108 part D: descriptive, no interval)",
           "status": "descriptive companion; no decision; E1-E4 are decided by scripts/analysis/extension.py",
           "e4_families": view, "e4_consistency": check, "e4_share_check": shares, "e4_wording": word_d,
           "g135": table, "g135_wording": word_g,
           "keys": {k: disp for k, (_, disp, _) in K.rows.items()}}
    dst = root.joinpath(*OUT, "companion_dry_run.json" if a.dry_run else "companion.json")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not a.dry_run:
        dst.unlink(missing_ok=True)            # companion.json exists only when every key of its run was stored
        done = 0
        try:
            for k, (v, disp, note) in K.rows.items():
                numbers.put(k, v, disp, note=note, root=root)
                done += 1
        except Exception as e:
            raise Refused("registry_write", f"ghi được {done}/{len(K)} khóa rồi hỏng ({type(e).__name__}: {e}); "
                          "companion.json không được ghi; sửa lỗi rồi chạy lại lệnh này để ghi đủ") from None
    tmp = dst.with_name(dst.name + ".tmp")
    tmp.write_bytes(json.dumps(json_safe(out), ensure_ascii=False, indent=1, allow_nan=False).encode("utf-8"))
    os.replace(tmp, dst)
    for k, (_, disp, _) in K.rows.items():
        say(f"  {k} = {disp}")
    if shares["state"] == "differs":
        say("CẢNH BÁO: tỉ lệ mà độ dốc đã đăng ký dùng khác tỉ lệ in ở ext.m.<model>.a1_vi.net_of_wrong (lệch lớn "
            f"nhất {shares['max_abs_diff']}): độ dốc từng họ KHÔNG được ghi; tác giả phải quyết định cách đọc D108 "
            f"mục D và ghi vào Addendum 7; xem e4_share_check trong {dst.name}")
    if not view["shown"]:
        say(f"LƯU Ý: độ dốc từng họ không được hiển thị ({view['reason']}): {ac.REASONS[view['reason']]}")
    if table["state"] != "computed":
        say(f"CẢNH BÁO: bảng D108 mục G không có ({table['state']}): summary.json không có lượt chấm thứ hai "
            "(confirmatory_g135), hoặc hai lượt chấm không cùng mô hình và số câu")
    if order["filed_before_registered_results"] is not True:
        say(f"CẢNH BÁO: {order['note']}ghi chú này nằm trong mọi khóa")
    say(f"{'CHẠY THỬ, không ghi khóa' if a.dry_run else 'đã ghi ' + str(len(K)) + ' khóa'}: {dst}")
    return out


def file_addendum(url: str, filed_at: str, root: Path = ROOT, overwrite: bool = False) -> dict:
    try:
        filing7.addendum_path(root)
    except filing7.NotFiled7 as e:
        raise Refused("file", str(e)) from None
    try:
        hash_list(root)                        # the code is pinned before the deposit is recorded
    except Exception as e:
        raise Refused("hashes", _why(e, (filing7.NotFiled7,))) from None
    try:
        return filing7.write_record(root, url, filed_at, overwrite=overwrite)
    except filing7.NotFiled7 as e:
        raise Refused("file", str(e)) from None


def main(argv=None, root: Path = ROOT, design: dict | None = None) -> int:
    ap = argparse.ArgumentParser(prog="extension_companion")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("file")
    f.add_argument("--url", required=True)
    f.add_argument("--filed-at", required=True)
    f.add_argument("--overwrite", action="store_true", help="thay bản ghi đã có (bản cũ được giữ trong 'replaced')")
    r = sub.add_parser("results")
    r.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "file":
        say(json.dumps(file_addendum(a.url, a.filed_at, root, a.overwrite), ensure_ascii=False, indent=1))
    else:
        results(a, root, design)
    return 0


if __name__ == "__main__":
    sys.exit(main())
