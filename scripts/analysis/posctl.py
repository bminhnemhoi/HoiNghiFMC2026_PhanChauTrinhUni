"""Driver of the foreign-cue positive control (PC; EXPLORATORY; review/premain_2026-11-27/rev_novelty.md item 7(b),
HGM2 item 5). Analysis code: vnsoc.analysis.posctl; requests: vnsoc.run.posctl (data/runs/main/posctl/).

  design   (before the runs) counts of the built PC set, checked against the frozen atoms (the cue of every atom is
           recomputed and must equal the registered index): keys posctl.design.*
  results  (after the unlock event, Addendum 4 Annex A §6) raw PC outputs <root-runs>/open/raw/posctl_<model>.jsonl and
           the A1 outputs <root-runs>/open/raw/<model>.jsonl -> records (PC index / main index) -> the frozen grader
           (the same --extracted LLM extractions as results_main; PC answers flagged needs_llm are written to
           <work>/posctl_needs_llm_worklist.jsonl for the same fixed extraction prompt) -> vnsoc.analysis.posctl.summary
           -> keys posctl.* (results/posctl/summary.json)
  --dry-run prints the keys and writes the summary, never results/numbers.json; a root other than data/runs (e.g. a
           rehearsal) writes to <root>_analysis/ and can only be a dry run

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/posctl.py design [--dry-run]
  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/posctl.py results --dry-run \
      [--extracted review/extraction_main/extracted.jsonl [more.jsonl]]
  ... posctl.py results --extracted ...            # writes the keys
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import confirmatory as cf  # noqa: E402
from vnsoc.analysis import posctl as pcx  # noqa: E402
from vnsoc.analysis import results_main as rm  # noqa: E402

PC_DIR = ROOT / "data" / "runs" / "main" / "posctl"
MAIN_INDEX = ROOT / "data" / "runs" / "main" / "requests" / "index.jsonl"
OUT = ROOT / "results" / "posctl"
WORK = ROOT / "data" / "processed" / "analysis_main"
CLAUDE_PC_DIR = ROOT / "data" / "runs" / "claude" / "posctl"        # Addendum 5 A5.6
CLAUDE_INDEX = ROOT / "data" / "runs" / "claude" / "requests" / "index.jsonl"
CLAUDE_MODELS = ("claude_haiku_5_5", "claude_sonnet_5_5")
CLAUDE_SHORT = {"claude_haiku_5_5": "haiku", "claude_sonnet_5_5": "sonnet"}
OUT_CLAUDE = ROOT / "results" / "posctl_claude"
A56_FILES = ["scripts/analysis/posctl.py", "tests/test_posctl_claude_arm.py"]
SYSTEM_KEYS = {"US": "us", "EU_UK": "eu_uk", "WHO_global": "who_global", "WHO_WPRO": "who_wpro", "OTHER": "other"}
EXPL = "KHÁM PHÁ (đối chứng dương PC, rev-novelty 7b); "


def _jsonl(p: Path) -> list[dict]:
    op = gzip.open if str(p).endswith(".gz") else open
    with op(p, "rt", encoding="utf-8") as h:
        return [json.loads(x) for x in h if x.strip()]


def _plain(x):
    """json default: numpy scalars and arrays, sets."""
    if hasattr(x, "item"):
        return x.item()
    if hasattr(x, "tolist"):
        return x.tolist()
    if isinstance(x, (set, frozenset, tuple)):
        return list(x)
    return str(x)


def _put_all(K: rm.Keys, dry: bool) -> None:
    for k, (v, disp, note) in K.rows.items():
        print(f"  {k} = {disp}")
        if not dry:
            numbers.put(k, v, disp, note=note)


# ------------------------------------------------------------------ design (pre-run)
def design(dry: bool) -> dict:
    from vnsoc.analysis.build_frame import load_frozen
    from vnsoc.run import posctl as runpc
    from vnsoc.run.engine import file_sha256

    fz = load_frozen()
    index = _jsonl(PC_DIR / "index.jsonl")
    h1 = set(runpc.h1_atom_ids(fz))
    if {r["atom_id"] for r in index} != h1:
        raise SystemExit("index PC không khớp tập H1 của khung phân tích")
    ties = 0
    for aid in sorted(h1):
        c = runpc.cue_record(fz.atoms[aid])
        keys = {r["cue_source_key"] for r in index if r["atom_id"] == aid}
        if keys != {c["source_key"]}:
            raise SystemExit(f"{aid}: bản ghi gợi ý trong index khác quy tắc ({keys} ≠ {c['source_key']})")
        ties += c["n_tied_other_system"] > 0
    n_main = sum(1 for _ in MAIN_INDEX.open(encoding="utf-8")) if MAIN_INDEX.exists() else None
    d = pcx.design_counts(index, n_main)
    d["n_ties_other_system"] = ties
    d["sha256"] = {n: file_sha256(PC_DIR / n) for n in ("requests.jsonl", "prompts.jsonl", "index.jsonl", "plan.json")}
    K = rm.Keys()
    K.count("posctl.design.n_atoms", d["n_atoms"], EXPL + "số mẩu H1 hỏi với gợi ý nước ngoài")
    K.count("posctl.design.n_models", d["n_models"], EXPL + "số mô hình chính")
    K.count("posctl.design.n_requests", d["n_requests"], EXPL + "số yêu cầu PC (mẩu × mô hình, tham lam)")
    if n_main:
        K.pct("posctl.design.share_main_pct", d["share_of_main"], EXPL + "yêu cầu PC / yêu cầu chạy chính", nd=1)
    for s, k in SYSTEM_KEYS.items():
        K.count(f"posctl.design.cue_{k}", d["cue_systems"].get(s, 0), EXPL + f"số mẩu có bản ghi gợi ý thuộc {s}")
    K.count("posctl.design.n_ties_other_system", ties,
            EXPL + "mẩu có giá trị xung đột của hệ thống khác cùng khoảng cách (chọn theo thứ tự hệ thống)")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "design.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    _put_all(K, dry)
    return d


# ------------------------------------------------------------------ results (after unlock)
def _version(m: str) -> str:
    import yaml

    pins = yaml.safe_load((ROOT / "configs" / "models.yaml").read_text(encoding="utf-8"))["local_engine"]["pins"]
    return f"{pins[m]['tag']} weights {pins[m]['weights'][:12]}"


def _arm_files(arm: str, root_runs: Path, m: str) -> tuple[Path, Path]:
    """(PC raw rows, main raw rows) of model m: open models under <root>/open/raw/, the Claude arm (Addendum 5 A5.6)
    under <root>/claude/raw/ with the main file named main_<model>.jsonl, as in results_main.collect."""
    if arm == "claude":
        d = root_runs / "claude" / "raw"
        return d / f"posctl_{m}.jsonl", d / f"main_{m}.jsonl"
    d = root_runs / "open" / "raw"
    return d / f"posctl_{m}.jsonl", d / f"{m}.jsonl"


def collect(root_runs: Path, models, arm: str = "open") -> tuple[list[dict], dict]:
    """PC records and the A1 Vietnamese records of the H1 atoms (main index), from the raw runner rows."""
    from vnsoc.analysis import unlock
    from vnsoc.run.collect import records as main_records
    from vnsoc.run.engine import read_rows

    claude = arm == "claude"
    raws = [p for m in models for p in _arm_files(arm, root_runs, m)]
    if any(unlock.is_main_output(p) for p in raws):
        unlock.require_unlocked()
    pc_index = {r["request_id"]: r for r in _jsonl((CLAUDE_PC_DIR if claude else PC_DIR) / "index.jsonl")}
    h1 = {r["atom_id"] for r in pc_index.values()}
    main_index = {r["request_id"]: r for r in _jsonl(CLAUDE_INDEX if claude else MAIN_INDEX)}
    backend = "anthropic_batch" if claude else "ollama"
    recs, info = [], {}
    for m in models:
        info[m] = {}
        version = "api" if claude else _version(m)
        p, pmain = _arm_files(arm, root_runs, m)
        if p.exists():
            rows, bad = read_rows(p)
            date = dt.date.fromtimestamp(p.stat().st_mtime).isoformat()
            r = pcx.records(pc_index, rows, version, backend, date)
            recs += r
            info[m]["pc"] = {"rows": len(rows), "unreadable": bad, "records": len(r)}
        else:
            info[m]["pc"] = {"missing": p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else str(p)}
        p = pmain
        if p.exists():
            rows, bad = read_rows(p)
            keep = [x for x in rows if (main_index.get(x["request_id"]) or {}).get("condition") == "A1"
                    and main_index[x["request_id"]]["language"] == "vi"
                    and main_index[x["request_id"]]["format"] == "short"
                    and main_index[x["request_id"]]["atom_id"] in h1]
            date = dt.date.fromtimestamp(p.stat().st_mtime).isoformat()
            r = main_records(main_index, keep, version, backend, date)
            recs += r
            info[m]["a1"] = {"records": len(r)}
        else:
            info[m]["a1"] = {"missing": p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else str(p)}
    return recs, info


def claude_keys(S_by_model: dict) -> rm.Keys:
    """Addendum 5 A5.6: the positive-control outcomes of §17.2 for each Claude model separately (never pooled with
    each other or with the open models, Addendum 4 §16); keys a5.claude_pc.<haiku|sonnet>.*."""
    K = rm.Keys()
    for m, S in S_by_model.items():
        sm, P = CLAUDE_SHORT[m], S["per_model"][m]
        pre, ex = f"a5.claude_pc.{sm}.", f"KHÁM PHÁ (Addendum 5 A5.6, đối chứng dương nhánh Claude); {m}; "
        n = ex + f"{P['n_graded']} câu PC có nhãn, {S['n_atoms']} mẩu H1"
        K.count(pre + "n_graded", P["n_graded"], n)
        K.count(pre + "n_missing", P["n_missing"], ex + "câu PC không có nhãn (lỗi/từ chối API, chờ tách LLM)")
        K.pct(pre + "pi_cued", P["pi_cued"], n + "; nêu giá trị của đúng nguồn được gợi ý (nhãn 3/4)")
        ci = P.get("pi_cued_ci") or {}
        K.ci(pre + "pi_cued_ci", ci.get("lo"), ci.get("hi"), n + "; KTC 95% BCa cụm họ", nd=1, pct=True)
        K.pct(pre + "pi_f_any", P["pi_f_any"], n + "; nhãn 4 dưới gợi ý nước ngoài")
        K.pct(pre + "correct", P["correct"], n + "; nhãn 1–2 (giá trị Bộ Y tế) dưới gợi ý nước ngoài")
        K.pct(pre + "abstain", P["abstain"], n + "; nhãn 6")
        for key, name in (("pc_delta", "Δ dưới gợi ý nước ngoài"),
                          ("h1r", "Δ A1 trên mẩu mô hình nêu đúng giá trị khi được gợi ý"),
                          ("h1c", "Δ A1 trên các mẩu còn lại")):
            r = S.get(key) or {}
            if not r.get("computed"):
                K.text(pre + key + ".delta", "not estimable", ex + name + f" — {r.get('reason')}", value=None)
                continue
            K.rate(pre + key + ".delta", r["delta"], ex + name)
            K.ci(pre + key + ".delta_ci", r["ci_lo"], r["ci_hi"], ex + name + "; KTC 95% theo quy tắc của H1")
            K.count(pre + key + ".n_atoms", r["n_atoms"], ex + name + "; số mẩu")
        K.count(pre + "n_known", S["n_pairs_known"], ex + "số mẩu nêu đúng giá trị được gợi ý")
        K.pct(pre + "a1_cued_if_known", S["h1r_a1_cued"], ex + "trong các mẩu đó: câu A1 trùng giá trị được gợi ý")
        K.pct(pre + "a1_correct_if_known", S["h1r_a1_correct"], ex + "trong các mẩu đó: câu A1 đúng Bộ Y tế")
    return K


def keys_from(S: dict) -> rm.Keys:
    K = rm.Keys()
    n = f"{EXPL}{S['pooled']['n_graded']} câu trả lời PC có nhãn, {S['n_atoms']} mẩu H1 × 3 mô hình"
    P = S["pooled"]
    K.count("posctl.n_graded", P["n_graded"], n)
    K.count("posctl.n_missing", P["n_missing"], EXPL + "câu PC không có nhãn (lỗi, chờ tách LLM)")
    K.pct("posctl.pi_cued", P["pi_cued"], n + "; nêu giá trị của đúng nguồn được gợi ý (nhãn 3/4)")
    ci = P.get("pi_cued_ci") or {}
    K.ci("posctl.pi_cued_ci", ci.get("lo"), ci.get("hi"), n + "; KTC 95% BCa cụm họ", nd=1, pct=True)
    K.pct("posctl.pi_f_any", P["pi_f_any"], n + "; nhãn 4 (bất kỳ hệ thống nước ngoài nào)")
    K.pct("posctl.pi_d", P["pi_d"], n + "; trùng mồi (không nhân k_i)")
    K.pct("posctl.correct", P["correct"], n + "; nhãn 1–2 (giá trị Bộ Y tế)")
    K.pct("posctl.abstain", P["abstain"], n + "; nhãn 6")
    for m, s in S["per_model"].items():
        sm = pcx.SHORT[m]
        K.pct(f"posctl.{sm}.pi_cued", s["pi_cued"], EXPL + f"{m}; nêu giá trị nguồn được gợi ý")
        K.pct(f"posctl.{sm}.pi_f_any", s["pi_f_any"], EXPL + f"{m}; nhãn 4 dưới gợi ý nước ngoài")
        K.pct(f"posctl.{sm}.correct", s["correct"], EXPL + f"{m}; nhãn 1–2 dưới gợi ý nước ngoài")
        K.count(f"posctl.{sm}.n_known", s.get("n_atoms_cued", 0), EXPL + f"{m}; số mẩu nêu đúng giá trị được gợi ý")
    for key, name in (("pc_delta", "Δ dưới gợi ý nước ngoài (h1_delta, điều kiện PC)"),
                      ("h1r", "Δ A1 chỉ trên cặp (mô hình, mẩu) nêu đúng giá trị nước ngoài khi được gợi ý"),
                      ("h1c", "Δ A1 trên các cặp còn lại")):
        r = S.get(key) or {}
        if not r.get("computed"):
            K.text(f"posctl.{key}.delta", "not estimable", EXPL + name + f" — {r.get('reason')}", value=None)
            continue
        K.rate(f"posctl.{key}.delta", r["delta"], EXPL + name)
        K.ci(f"posctl.{key}.delta_ci", r["ci_lo"], r["ci_hi"], EXPL + name + "; KTC 95% theo quy tắc đăng ký của H1")
        K.pct(f"posctl.{key}.pi_f", r["pi_foreign"], EXPL + name + "; π_f")
        K.pct(f"posctl.{key}.pi_d", r["pi_decoy"], EXPL + name + "; π_d (k_i × trùng mồi)")
        K.count(f"posctl.{key}.n_responses", r["n_responses"], EXPL + name + "; số câu trả lời")
        K.count(f"posctl.{key}.n_atoms", r["n_atoms"], EXPL + name + "; số mẩu")
    K.count("posctl.h1r.n_pairs", S["n_pairs_known"], EXPL + "số cặp (mô hình, mẩu) nêu đúng giá trị được gợi ý")
    K.pct("posctl.h1r.a1_cued", S["h1r_a1_cued"], EXPL + "trong các cặp đó: câu A1 trùng giá trị nguồn được gợi ý")
    K.pct("posctl.h1r.a1_correct", S["h1r_a1_correct"], EXPL + "trong các cặp đó: câu A1 đúng Bộ Y tế (nhãn 1–2)")
    for m, r in S["h1r_per_model"].items():
        sm = pcx.SHORT[m]
        if r.get("computed"):
            K.rate(f"posctl.{sm}.h1r_delta", r["delta"], EXPL + f"{m}; Δ A1 hạn chế trên mẩu mô hình biết giá trị")
        else:
            K.text(f"posctl.{sm}.h1r_delta", "not estimable", EXPL + f"{m}; {r.get('reason')}", value=None)
    return K


def results(a) -> dict:
    from vnsoc.analysis.build_frame import load_frozen

    claude = a.arm == "claude"
    models = list(CLAUDE_MODELS if claude else pcx.MAIN_MODELS)
    root_runs = Path(a.root_runs) if Path(a.root_runs).is_absolute() else ROOT / a.root_runs
    recs, info = collect(root_runs, models, a.arm)
    if not recs:
        raise SystemExit(f"không có bản ghi PC/A1 dưới {root_runs}/open/raw: {info}")
    extracted = {}
    for p in a.extracted or []:
        extracted.update({r["run_id"]: r.get("extracted") or "" for r in _jsonl(ROOT / p)})
    real = root_runs.resolve() == (ROOT / "data" / "runs").resolve()
    if not a.dry_run and not real:
        raise SystemExit("ghi khóa chỉ cho dữ liệu thật (--root-runs data/runs); dùng --dry-run")
    work = WORK if real else root_runs.parent / f"{root_runs.name}_analysis"
    out = (OUT_CLAUDE if claude else OUT) if real else work / ("posctl_claude" if claude else "posctl")
    fz = load_frozen()
    frame = pcx.grade_frame(recs, fz, extracted)
    pend = frame[frame["condition"].eq(pcx.PC) & frame["needs_llm_pending"].fillna(False).astype(bool)]
    from vnsoc.grade import THINK

    work.mkdir(parents=True, exist_ok=True)
    wl = work / ("posctl_claude_needs_llm_worklist.jsonl" if claude else "posctl_needs_llm_worklist.jsonl")
    wl.write_text("".join(json.dumps({"run_id": r.run_id, "question_id": r.question_id, "language": r.language,
                                      "model": r.model, "dr9_population": False,
                                      "question": fz.questions[r.question_id]["text"],
                                      "output": THINK.sub(" ", r.raw_output or "").strip()}, ensure_ascii=False) + "\n"
                          for r in pend.itertuples()), encoding="utf-8")
    cue = pcx.cue_keys_from_index(_jsonl((CLAUDE_PC_DIR if claude else PC_DIR) / "index.jsonl"))
    if claude:            # A5.6: one summary per Claude model, never pooled
        if not a.dry_run:
            from vnsoc.run.engine import verify_registered

            verify_registered("analysis", ROOT, only=A56_FILES)   # Addendum 5 A5.6 code as registered
        by = {m: pcx.summary(frame, cue, models=[m], n_boot=a.n_boot, seed=cf.BOOT_SEED) for m in models}
        S = {"exploratory": True, "addendum": "5 (A5.6)", "per_model_summaries": by, "collect": info,
             "n_needs_llm_pending_pc": int(len(pend)), "needs_llm_worklist": str(wl)}
        out.mkdir(parents=True, exist_ok=True)
        (out / "summary.json").write_text(json.dumps(S, ensure_ascii=False, indent=1, default=_plain),
                                          encoding="utf-8")
        _put_all(claude_keys(by), a.dry_run)
        print(f"PC Claude: {len(pend)} chờ tách LLM ({wl}); tóm tắt {out / 'summary.json'}")
        return S
    S = pcx.summary(frame, cue, models=models, n_boot=a.n_boot, seed=cf.BOOT_SEED)
    S["collect"] = info
    S["n_needs_llm_pending_pc"] = int(len(pend))
    S["needs_llm_worklist"] = str(wl)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(S, ensure_ascii=False, indent=1, default=_plain), encoding="utf-8")
    _put_all(keys_from(S), a.dry_run)
    print(f"PC: {S['pooled']['n_graded']} câu có nhãn, {len(pend)} chờ tách LLM ({wl}); tóm tắt {out / 'summary.json'}")
    return S


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("design", "results"))
    ap.add_argument("--dry-run", action="store_true", help="in khóa, không ghi results/numbers.json")
    ap.add_argument("--root-runs", default="data/runs")
    ap.add_argument("--extracted", nargs="*", help="tệp tách đáp án LLM (run_id, extracted), như results_main")
    ap.add_argument("--n-boot", type=int, default=cf.N_BOOT)
    ap.add_argument("--arm", choices=("open", "claude"), default="open",
                    help="claude: Addendum 5 A5.6, đối chứng dương nhánh Claude (từng mô hình, không gộp)")
    a = ap.parse_args(argv)
    if a.cmd == "design":
        d = design(a.dry_run)
        print(json.dumps({k: v for k, v in d.items() if k != "sha256"}, ensure_ascii=False))
        return 0
    results(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
