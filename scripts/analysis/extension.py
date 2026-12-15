"""Driver of the model-extension study (Addendum 6; D94). Analysis code: vnsoc.analysis.extension.

  file     record the OSF deposit of Addendum 6 (URL and time copied from the OSF page); until this record exists the
           runner sends no main request and every command that reads a model output is refused
  grade    data/runs/extension/raw/<model>.jsonl (+ .sha256) -> graded frame (grader 1.4.0 by default), and the
           worklist of answers that need the fixed LLM extraction prompt. Worklist rows carry an opaque id: the
           extracting agent sees neither the model nor the condition
  results  graded frame -> E1-E4, secondary tables -> results/extension/summary.json and keys ext.*. Refused while a
           core model is missing before the registered deadline or an answer still waits for extraction, and refused a
           second time unless --rerun gives the reason (kept in the summary). There is no trial mode

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/extension.py file --url U --filed-at T
  ... extension.py grade [--grader frozen] [--extracted review/extension/extracted.jsonl]
  ... extension.py results
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import extension as ax  # noqa: E402
from vnsoc.analysis.results_main import Keys  # noqa: E402
from vnsoc.run import extension as rx  # noqa: E402
from vnsoc.run import filing  # noqa: E402

RAW = ROOT / "data" / "runs" / "extension" / "raw"
WORK = ROOT / "data" / "processed" / "analysis_extension"
OUT = ROOT / "results" / "extension"
REQ = ROOT / "extension" / "inputs" / "requests_v1.jsonl"
NOTE = "Addendum 6 (mô hình mới); "


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def file_addendum(url: str, filed_at: str) -> dict:
    from vnsoc.run.engine import verify_registered

    verify_registered("analysis", ROOT)
    add = filing.addendum_path(ROOT)
    p = add.parent / filing.RECORD
    if p.exists():
        raise SystemExit(f"đã có bản ghi: {p.read_text(encoding='utf-8')}")
    if not url.startswith(filing.OSF):
        raise SystemExit(f"cần địa chỉ {filing.OSF}…, nhận được {url}")
    rec = {"addendum": add.name, "sha256": filing.sha256(add), "url": url, "filed_at": filed_at,
           "recorded_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
           "requests_sha256": filing.sha256(REQ)}
    p.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    return rec


def complete_rows(raw: list[dict], rows: list[dict], model_key: str) -> None:
    """Every registered request of the model is present, with its registered prompt, and nothing else is."""
    want = {f"{r['question_id']}|{r['condition']}|{model_key}|0": r["prompt_hash"] for r in rows}
    if any(r["prompt_hash"] != want.get(r["request_id"]) for r in raw):
        raise SystemExit(f"{model_key}: có câu hỏi khác tệp yêu cầu đã đăng ký")
    miss = set(want) - {r["request_id"] for r in raw}
    if miss:
        raise SystemExit(f"{model_key}: thiếu {len(miss)}/{len(want)} câu")


def load_models(models: list[str] | None = None) -> tuple[list[dict], dict]:
    """RunRecords of every complete raw file whose SHA-256 matches its .sha256 file."""
    from vnsoc.run.engine import file_sha256

    ax.require_filed()
    rows = _jsonl(REQ)
    recs, info = [], {}
    for m in rx.models():
        if models and m["key"] not in models:
            continue
        p = RAW / f"{m['key']}.jsonl"
        s = p.with_suffix(".sha256")
        if not p.exists() or not s.exists():
            info[m["key"]] = "chưa có hoặc chưa đủ"
            continue
        if file_sha256(p) != s.read_text(encoding="utf-8").split()[0]:
            raise SystemExit(f"{p.name}: SHA-256 khác tệp .sha256")
        raw = ax.load_rows(p)
        complete_rows(raw, rows, m["key"])
        r = ax.records(rx.index_for(rows, m["key"]), raw, f"{m['tag']}@{m['manifest'][:12]}",
                       dt.date.fromtimestamp(p.stat().st_mtime).isoformat())
        info[m["key"]] = {"records": len(r), "errors": sum(bool(x["error"]) for x in r)}
        recs += r
    return recs, info


def grade(a) -> None:
    from vnsoc.analysis.build_frame import load_frozen
    from vnsoc.run.engine import verify_registered

    ax.require_filed()
    verify_registered("analysis", ROOT)
    os.environ["VNSOC_GRADER"] = a.grader
    recs, info = load_models(a.models)
    print(json.dumps(info, ensure_ascii=False, indent=1))
    if not recs:
        raise SystemExit("chưa có mô hình nào chạy xong")
    ext = ax.extractions([ROOT / p for p in a.extracted or []], recs)
    fz = load_frozen()
    frame = ax.grade(recs, fz, ext)
    keys = {r["atom_id"]: r["cue_source_key"] for r in _jsonl(REQ) if r["condition"] == "PC"}
    d = ax.outcomes(frame, fz, keys)
    WORK.mkdir(parents=True, exist_ok=True)
    suf = "" if a.grader == "dr9" else "_g135"
    frame.to_parquet(WORK / f"frame{suf}.parquet")
    d.to_parquet(WORK / f"outcomes{suf}.parquet")
    todo = ax.worklist(frame, fz)
    (WORK / f"needs_llm_worklist{suf}.jsonl").write_text(
        "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in todo), encoding="utf-8")
    print(f"{len(d)} câu, {int((~d['graded']).sum())} chưa có nhãn, {len(todo)} chờ tách đáp án bằng LLM")


def keys_from(C: dict, S: dict) -> Keys:
    K = Keys()
    K.count("ext.n_core", len(C["core_models"]), NOTE + "số mô hình trong E1–E3")
    for k in ("E1", "E2", "E3", "E4"):
        e, low = C[k], k.lower()
        if e.get("computed") is False:
            K.text(f"ext.{low}.status", "not computed", NOTE + str(e.get("reason")))
            continue
        K.rate(f"ext.{low}.est", e["estimate"], NOTE + f"{k}: ước lượng")
        K.ci(f"ext.{low}.ci", e["lo"], e["hi"], NOTE + f"{k}: khoảng 95% (quy tắc thận trọng)")
        K.p(f"ext.{low}.p", e["p_one_sided"], NOTE + f"{k}: P một phía")
        if k != "E1":
            K.p(f"ext.{low}.p_holm", C["holm"][k]["p_holm"], NOTE + f"{k}: P hiệu chỉnh Holm (E2–E4)")
            K.text(f"ext.{low}.supported", "yes" if C["holm"][k]["reject"] else "no", NOTE + f"{k}: kết luận")
    e1, e2, e3 = C["E1"], C["E2"], C["E3"]
    K.text("ext.e1.supported", "yes" if e1["supported"] else "no", NOTE + "E1: kết luận")
    K.count("ext.e1.n", e1["n_rows"], NOTE + "E1: số câu chấm được")
    K.count("ext.e1.n_missing", e1["missing"]["n_missing"], NOTE + "E1: số câu thiếu nhãn")
    K.ci("ext.e1.missing_bounds", e1["missing"]["lo"], e1["missing"]["hi"], NOTE + "E1: cận khi câu thiếu tính hai cực")
    K.rate("ext.e2.gain", e2["gain"], NOTE + "E2: mức tăng tỉ lệ theo Bộ Y tế, A1 − A0")
    K.ci("ext.e2.gain_ci", e2["gain_lo"], e2["gain_hi"], NOTE + "E2: khoảng 95% của mức tăng")
    for k in ("pull_foreign", "pull_moh", "a0_cued", "a0_moh"):
        K.rate(f"ext.e3.{k}", e3[k], NOTE + f"E3: {k}")
    for m, r in S["per_model"].items():
        for c, x in r.items():
            if "delta_s" in x:                                     # one cell
                base = f"ext.m.{m}.{c.lower()}"
                for k in ("moh", "foreign_s", "cued", "abstain"):
                    K.pct(f"{base}.{k}", x[k], NOTE + f"{m}, {c}: {k}")
                K.rate(f"{base}.delta_s", x["delta_s"]["estimate"], NOTE + f"{m}, {c}: Δ chặt")
                K.ci(f"{base}.delta_s_ci", x["delta_s"]["lo"], x["delta_s"]["hi"], NOTE + f"{m}, {c}: Δ chặt, BCa 95%")
                if x["net_s_of_wrong"]:
                    K.pct(f"{base}.foreign_of_wrong", x["foreign_s_of_wrong"]["estimate"],
                          NOTE + f"{m}, {c}: phần giá trị nước ngoài trong câu sai")
                    K.pct(f"{base}.net_of_wrong", x["net_s_of_wrong"]["estimate"],
                          NOTE + f"{m}, {c}: phần đó trừ mồi")
            else:                                                  # gain_A1, pull_moh, pull_foreign, asymmetry
                K.rate(f"ext.m.{m}.{c.lower()}", x["estimate"], NOTE + f"{m}: {c}")
                K.ci(f"ext.m.{m}.{c.lower()}_ci", x["lo"], x["hi"], NOTE + f"{m}: {c}, BCa 95%")
    b = S["e1_between_developers"]
    K.rate("ext.s.sd_models", b["sd_models"], NOTE + "độ lệch chuẩn của Δ chặt giữa các mô hình")
    for k in ("delta_registered", "e1_equal_models", "e1_english", "e1_between_developers"):
        if k in S:
            K.rate(f"ext.s.{k}", S[k]["estimate"], NOTE + k)
            K.ci(f"ext.s.{k}_ci", S[k]["lo"], S[k]["hi"],
                 NOTE + f"{k}, " + ("t, đơn vị là nhà phát triển" if k == "e1_between_developers" else "BCa 95%"))
    for v, x in S["e1_without_developer"].items():
        n = v.lower().replace(" ", "_")
        K.rate(f"ext.s.e1_without.{n}", x["estimate"], NOTE + f"E1 khi bỏ {v}")
        K.ci(f"ext.s.e1_without.{n}_ci", x["lo"], x["hi"], NOTE + f"E1 khi bỏ {v}, BCa 95%")
    for m, x in S["pairs"].items():
        for k in ("moh", "delta_s"):
            K.rate(f"ext.pair.{m}.{k}", x[k]["estimate"], NOTE + f"{m} − {x['base']}: {k}")
            K.ci(f"ext.pair.{m}.{k}_ci", x[k]["lo"], x[k]["hi"], NOTE + f"{m} − {x['base']}: {k}, BCa 95%")
    return K


def require_complete(missing: list[str], deadline: str, today: dt.date) -> None:
    """No look at E1-E4 while a core model can still arrive."""
    if missing and today.isoformat() <= deadline:
        raise SystemExit(f"chưa đủ mô hình trong tập xác nhận: {missing}; trước hết ngày {deadline} không tính E1–E4")


def results(a) -> None:
    import pandas as pd

    from vnsoc.run.engine import verify_registered

    filed = ax.require_filed()
    verify_registered("analysis", ROOT)
    d = pd.read_parquet(WORK / "outcomes.parquet")
    D = ax.design()
    require_complete(sorted(set(D["core"]) - set(d["model"])), rx.config()["run_deadline"], dt.date.today())
    lists = ["needs_llm_worklist.jsonl"] + (["needs_llm_worklist_g135.jsonl"] if
                                            (WORK / "outcomes_g135.parquet").exists() else [])
    wait = sum(bool(x.strip()) for f in lists for x in (WORK / f).read_text(encoding="utf-8").splitlines())
    if wait:
        raise SystemExit(f"còn {wait} câu chờ tách đáp án: tách xong, chạy lại `grade --extracted`, rồi mới tính E1–E4")
    final = OUT / "summary.json"
    if final.exists() and not a.rerun:
        raise SystemExit("phân tích xác nhận đã chạy; chạy lại phải có --rerun \"lý do\"")
    C = ax.confirmatory(d, D, n_boot=a.n_boot)
    S = ax.secondary(d, D, n_boot=a.n_boot)
    g135 = WORK / "outcomes_g135.parquet"
    out = {"addendum": filed, "rerun": a.rerun, "confirmatory": C, "secondary": S}
    if g135.exists():
        out["confirmatory_g135"] = ax.confirmatory(pd.read_parquet(g135), D, n_boot=a.n_boot)
    OUT.mkdir(parents=True, exist_ok=True)
    final.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=lambda x: x.item()
                                if hasattr(x, "item") else str(x)), encoding="utf-8")
    for k, (v, disp, note) in keys_from(C, S).rows.items():
        print(f"  {k} = {disp}")
        numbers.put(k, v, disp, note=note)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="extension")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("file")
    f.add_argument("--url", required=True)
    f.add_argument("--filed-at", required=True)
    g = sub.add_parser("grade")
    g.add_argument("--grader", choices=("dr9", "frozen"), default="dr9")
    g.add_argument("--extracted", nargs="*")
    g.add_argument("--models", nargs="*")
    r = sub.add_parser("results")
    r.add_argument("--rerun", help="lý do chạy lại phân tích xác nhận (ghi vào summary.json)")
    r.add_argument("--n-boot", type=int, default=rx.config()["n_boot"])
    a = ap.parse_args(argv)
    if a.cmd == "file":
        print(json.dumps(file_addendum(a.url, a.filed_at), ensure_ascii=False, indent=1))
    elif a.cmd == "grade":
        grade(a)
    else:
        results(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
