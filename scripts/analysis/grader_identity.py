"""Identity check of grader code 1.3.5 against 1.3.4 (D68, Addendum 4 §14) on every stored short-answer output.

1.3.4 is the registered grader of Addendum 3 (git commit 589a200, SHA-256 0e530951…); 1.3.5 adds a termination guard.
Pre-run check (default): every short answer of every stored raw output file that is NOT a main-study output
(data/runs/*/raw minus vnsoc.analysis.unlock.is_main_output) and of the synthetic rehearsals (data/rehearsal/runs_f010
and the full data/rehearsal/runs) is graded by both versions (atoms: data/frozen/atoms_v1.jsonl and the pilot atoms;
rules: data/frozen/grading_v1.yaml); every field of Grade.as_dict() is compared. Only grades are compared: no output
text is read or written, except the synthetic rehearsal texts on which 1.3.4 does not return (listed in the report).
Main check (--main, only after the unlock event of Addendum 4 Annex A): the same comparison on the main-study outputs,
reported per model (registration §1.3 item 4 / DR9: after a grader change both versions are reported); keys
grader135.main.*.

  $PY scripts/analysis/grader_identity.py            # writes review/qc/grader_1_3_5_identity.json
  $PY scripts/analysis/grader_identity.py --put      # and the registry keys grader135.*
  $PY scripts/analysis/grader_identity.py --main --put   # after unlock: review/qc/grader_1_3_5_identity_main.json
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import grade as new  # noqa: E402

OLD_COMMIT = "589a200"                   # grader 1.3.4 (R1.2b); the file registered in Addendum 3 §1
OLD_SHA = "0e530951eca01e28af40df41e779896119b14375e8f339264275c059b400d4aa"
OUT = ROOT / "review" / "qc" / "grader_1_3_5_identity.json"
SYNTHETIC = "data/rehearsal/"


def load_old():
    import hashlib

    src = subprocess.run(["git", "show", f"{OLD_COMMIT}:src/vnsoc/grade.py"], cwd=ROOT, capture_output=True,
                         check=True).stdout
    if hashlib.sha256(src).hexdigest() != OLD_SHA:
        raise SystemExit("bản 1.3.4 lấy từ git không khớp mã băm Addendum 3")
    tmp = Path(tempfile.mkdtemp()) / "grade_1_3_4.py"
    tmp.write_bytes(src)
    spec = importlib.util.spec_from_file_location("vnsoc.grade_1_3_4", tmp)
    mod = importlib.util.module_from_spec(spec)          # type: ignore[arg-type]
    sys.modules["vnsoc.grade_1_3_4"] = mod
    spec.loader.exec_module(mod)                         # type: ignore[union-attr]
    return mod


def load_atoms() -> dict:
    atoms: dict = {}
    for p in [ROOT / "data" / "frozen" / "atoms_v1.jsonl", *sorted((ROOT / "data" / "interim" / "pilot").glob("*.jsonl"))]:
        for ln in p.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                a = json.loads(ln)
                if "atom_id" in a and "value_kind" in a:
                    atoms.setdefault(a["atom_id"], a)
    return atoms


def raw_files(main: bool = False) -> list[Path]:
    from vnsoc.analysis.unlock import is_main_output, require_unlocked

    # data/runs/extension/raw/ stays blinded until the single grading of Addendum 6 (D113): never read it here.
    # data/runs/cue/raw/ (the cue session of December 2026) is not part of this comparison: its files would change
    # the counts of a re-run (review/method_upgrade_2026-12-23/cue_analysis_verify.md A.6)
    fs = sorted(f for f in (ROOT / "data" / "runs").glob("*/raw/*.jsonl")
                if f.is_file() and f.parent.parent.name not in ("cue", "extension"))
    if main:
        require_unlocked(ROOT)                               # never before the unlock event (Annex A §6)
        return [f for f in fs if is_main_output(f, ROOT)]
    reh = sorted(f for f in (ROOT / "data" / "rehearsal").glob("runs*/*/raw/*.jsonl") if f.is_file())
    return [f for f in fs if not is_main_output(f, ROOT)] + reh


def _key(g) -> str:
    return json.dumps(g.as_dict(), sort_keys=True, ensure_ascii=False, default=str)


def check(files: list[Path], old, atoms: dict) -> dict:
    cfg = yaml.safe_load((ROOT / "data" / "frozen" / "grading_v1.yaml").read_text(encoding="utf-8"))
    syn, combos = cfg.get("drugs") or {}, cfg.get("combos") or {}
    per_file, diffs, crashes, seen = {}, [], [], {}
    nr_by_model: Counter = Counter()          # ANSWERS (not distinct inputs) where 1.3.4 does not return
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        c: Counter = Counter()
        for ln in f.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            r = json.loads(ln)
            if r.get("error"):
                c["error_rows"] += 1
                continue
            rid = r.get("request_id") or r["run_id"].split("#")[0]
            aid, fmt, lang, cond = rid.split("|")[:4]
            if fmt != "short":
                continue
            a = atoms.get(aid)
            if a is None:
                c["atom_missing"] += 1
                continue
            for t in (r["outputs"] if "outputs" in r else [r.get("raw_output")]):
                if t is None:
                    continue
                c["short_outputs"] += 1
                k = (t, aid, lang, cond)
                if k not in seen:
                    gn = new.grade_short(t, a, lang, syn, combos, condition=cond)
                    try:
                        go = old.grade_short(t, a, lang, syn, combos, condition=cond)
                        seen[k] = "identical" if _key(go) == _key(gn) else "different"
                        if seen[k] == "different":
                            diffs.append({"file": rel, "request_id": rid})
                    except RecursionError:
                        seen[k] = "old_no_return"
                        crashes.append({"file": rel, "request_id": rid, "synthetic": rel.startswith(SYNTHETIC),
                                        "text": t if rel.startswith(SYNTHETIC) else None,
                                        "label_1_3_5": gn.label, "parse_method_1_3_5": gn.parse_method,
                                        "needs_llm_1_3_5": gn.needs_llm})
                c[seen[k]] += 1
                if seen[k] == "old_no_return":
                    nr_by_model[rid.split("|")[4]] += 1
        per_file[rel] = dict(c)
    tot: Counter = Counter()
    real: Counter = Counter()
    for f, v in per_file.items():
        tot.update(v)
        if not f.startswith(SYNTHETIC):
            real.update(v)
    return {"old": f"git {OLD_COMMIT} src/vnsoc/grade.py (1.3.4, SHA-256 {OLD_SHA})",
            "new": f"src/vnsoc/grade.py (code {new.GRADER_CODE_VERSION})",
            "compared": "every field of Grade.as_dict() for every short-answer output (identical inputs graded once)",
            "total": dict(tot), "real_model_outputs": dict(real),
            "synthetic_outputs": {k: tot[k] - real.get(k, 0) for k in tot},
            "differences": diffs, "old_no_return": crashes, "old_no_return_answers_by_model": dict(nr_by_model),
            "per_file": per_file}


def _vi(n) -> str:
    """Registry display: Vietnamese thousands separator ('110.469')."""
    return f"{int(n):,}".replace(",", ".")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--put", action="store_true", help="ghi khóa grader135.* vào registry")
    ap.add_argument("--main", action="store_true", help="đầu ra chạy chính (chỉ sau khi mở khóa)")
    ap.add_argument("--from-report", action="store_true", help="đọc báo cáo JSON đã lưu thay vì chấm lại")
    a = ap.parse_args(argv)
    sys.setrecursionlimit(1000)
    out = OUT.with_name(OUT.stem + "_main.json") if a.main else OUT
    if a.from_report:                                    # keys from the saved report, without regrading
        rep = json.loads(out.read_text(encoding="utf-8"))
    else:
        rep = check(raw_files(a.main), load_old(), load_atoms())
    if not a.from_report:                                # never rewrite the saved report from itself
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    t, r = rep["total"], rep["real_model_outputs"]
    print(json.dumps({"total": t, "real": r, "differences": len(rep["differences"]),
                      "old_no_return": len(rep["old_no_return"])}, indent=1))
    if rep["differences"]:
        print("CÓ KHÁC BIỆT — không được dùng 1.3.5", file=sys.stderr)
        return 1
    if a.put and a.main:
        from vnsoc import numbers

        note = "D68; review/qc/grader_1_3_5_identity_main.json; đầu ra chạy chính (sau mở khóa)"
        numbers.put("grader135.main.n_outputs", t.get("short_outputs", 0), _vi(t.get('short_outputs', 0)), note)
        numbers.put("grader135.main.n_guard", t.get("old_no_return", 0), str(t.get("old_no_return", 0)),
                    note + "; câu 1.3.4 không dừng (chỉ ở đây 1.3.5 khác 1.3.4)")
        by = rep.get("old_no_return_answers_by_model") or {}
        numbers.put("grader135.main.n_guard_by_model", dict(by), ", ".join(f"{m} {n}" for m, n in sorted(by.items()))
                    or "0", note + " (số câu trả lời theo mô hình)")
        return 0
    if a.put:
        from vnsoc import numbers

        n_nr = len(rep["old_no_return"])
        n_nr_real = sum(not x["synthetic"] for x in rep["old_no_return"])
        returned = t.get("identical", 0) + t.get("different", 0)
        note = ("D68; review/qc/grader_1_3_5_identity.json; mọi câu trả lời ngắn đã lưu trừ đầu ra chạy chính, cộng hai "
                "bộ diễn tập tổng hợp (10% và đầy đủ)")
        numbers.put("grader135.n_outputs", t.get("short_outputs", 0), _vi(t.get('short_outputs', 0)), note)
        numbers.put("grader135.n_real", r.get("short_outputs", 0), _vi(r.get('short_outputs', 0)), note)
        numbers.put("grader135.n_synthetic", t.get("short_outputs", 0) - r.get("short_outputs", 0),
                    _vi(t.get('short_outputs', 0) - r.get('short_outputs', 0)), note)
        numbers.put("grader135.n_returned", returned, _vi(returned), note)
        numbers.put("grader135.n_identical", t.get("identical", 0), _vi(t.get('identical', 0)), note)
        numbers.put("grader135.n_old_no_return", t.get("old_no_return", 0), str(t.get("old_no_return", 0)),
                    note + " (outputs; distinct inputs: " + str(n_nr) + ")")
        numbers.put("grader135.n_old_no_return_real", n_nr_real, str(n_nr_real), note)
    return 0


if __name__ == "__main__":
    sys.exit(main())
