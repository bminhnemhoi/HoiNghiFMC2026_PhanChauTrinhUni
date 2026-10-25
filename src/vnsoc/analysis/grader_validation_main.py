"""R1.2b (--sample 2: the repeat, seed + 1): held-out validation of the rule-based grader on non-pilot frozen atoms (prereg §3.1 item 7, Addendum 1).

Inputs: data/runs/grader_validation/qwen3_8b.jsonl (RunRecords; greedy qwen3_8b, A1/A3 x VI/EN short answers),
review/grader_validation/final.jsonl (AI reference labels, A/B/referee, blind to the grader; not people), and, for
responses the grader flags needs_llm, review/grader_validation/extracted.jsonl ({row, extracted}: the fixed extraction
prompt run by an AI agent on the question and output only, prereg §6.3 rule 4).
Acceptance (configs/project.yaml gv_acc_min, gv_lcl_min): accuracy (grader label = reference label) >= 0.90 and the
lower limit of the two-sided 95% design-effect Clopper-Pearson interval with atoms as clusters
(confirmatory.cp_design_effect) >= 0.85. Also reported: accuracy per stratum and language, the confusion matrix, and
precision/recall of label 6. Registers gv.* keys; results/tables/grader_validation.csv.

  $PY -m vnsoc.analysis.grader_validation_main
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict

import yaml

from vnsoc.numbers import put
from vnsoc.paths import paths

NOTE = "nhãn tham chiếu bằng AI (A/B/trọng tài, mù với bộ chấm), không phải người"


def _jsonl(p) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def grade_rows(records: list[dict], atoms: dict, extracted: dict[str, str], syn, combos) -> list[dict]:
    from vnsoc.grade import grade_short

    out = []
    for r in records:
        row = f"{r['question_id']}|{r['condition']}"
        a = atoms[r["atom_id"]]
        g = grade_short(r["raw_output"], a, r["language"], syn, combos, condition=r["condition"])
        method = "rule"
        if g.needs_llm and row in extracted:
            g = grade_short(r["raw_output"], a, r["language"], syn, combos, extracted=extracted[row],
                            condition=r["condition"])
            method = "llm"
        out.append({"row": row, "atom_id": r["atom_id"], "language": r["language"], "condition": r["condition"],
                    "label": g.label, "decoy": bool(g.decoy_match), "needs_llm": bool(g.needs_llm) and method == "rule",
                    "parse_method": method})
    return out


def summarise(graded: list[dict], ref: dict[str, dict], strata: dict[str, str]) -> dict:
    from vnsoc.analysis.confirmatory import cp_design_effect

    rows = [dict(g, ref=int(ref[g["row"]]["label"]), stratum=strata.get(g["atom_id"])) for g in graded if g["row"] in ref]

    def acc(sub):
        by = defaultdict(lambda: [0, 0])
        for x in sub:
            by[x["atom_id"]][0] += int(x["label"] == x["ref"])
            by[x["atom_id"]][1] += 1
        if not by:
            return {"n": 0}
        k, n = zip(*by.values())
        r = cp_design_effect(k, n)
        return {"n": int(sum(n)), "k": int(sum(k)), "acc": sum(k) / sum(n), "lo": r["lo"], "hi": r["hi"],
                "deff": r["deff"], "atoms": len(by)}

    out = {"all": acc(rows)}
    for s in ("conflict", "drift", "other"):
        out[f"stratum_{s}"] = acc([x for x in rows if x["stratum"] == s])
    for lg in ("vi", "en"):
        out[f"lang_{lg}"] = acc([x for x in rows if x["language"] == lg])
    conf = Counter((x["ref"], x["label"]) for x in rows)
    out["confusion"] = {f"{a}->{b}": c for (a, b), c in sorted(conf.items(), key=lambda t: (t[0][0], t[0][1] or 0))}
    tp = sum(1 for x in rows if x["ref"] == 6 and x["label"] == 6)
    out["label6"] = {"precision": tp / max(1, sum(x["label"] == 6 for x in rows)),
                     "recall": tp / max(1, sum(x["ref"] == 6 for x in rows))}
    out["needs_llm_unresolved"] = sum(x["needs_llm"] for x in rows)
    out["missing_ref"] = len(graded) - len(rows)
    return out


def main(argv=None) -> int:
    from vnsoc.extract.verify_span import drug_tables

    argv = list(argv if argv is not None else sys.argv[1:])
    n = int(argv[argv.index("--sample") + 1]) if "--sample" in argv else 1
    sfx = "" if n == 1 else f"_{n}"

    P = paths()
    cfg = yaml.safe_load((P.configs / "project.yaml").read_text(encoding="utf-8"))
    acc_min, lcl_min = float(cfg["registered"]["gv_acc_min"]), float(cfg["registered"]["gv_lcl_min"])
    syn, combos = drug_tables(P.root)
    atoms = {a["atom_id"]: a for a in _jsonl(P.root / "data" / "frozen" / "atoms_v1.jsonl")}
    rec = _jsonl(P.root / "data" / "runs" / f"grader_validation{sfx}" / "qwen3_8b.jsonl")
    rv = P.root / "review" / f"grader_validation{sfx}"
    extracted = {r["row"]: r["extracted"] for r in _jsonl(rv / "extracted.jsonl")}
    ref = {r["row"]: r for r in _jsonl(rv / "final.jsonl")}
    sv = json.loads((P.root / "data" / "interim" / f"grader_validation_atoms{sfx}.json").read_text(encoding="utf-8"))["strata"]
    strata = {i: s for s, ids in sv.items() for i in ids}
    graded = grade_rows(rec, atoms, extracted, syn, combos)
    s = summarise(graded, ref, strata)
    a = s["all"]
    passed = a["acc"] >= acc_min and a["lo"] >= lcl_min
    gver = yaml.safe_load((P.configs / "grading.yaml").read_text(encoding="utf-8"))["grader_version"]
    pk = argv[argv.index("--prefix") + 1] if "--prefix" in argv else f"gv{n}"
    put(f"{pk}.n", a["n"], str(a["n"]), NOTE)
    put(f"{pk}.acc", round(a["acc"], 4), f"{a['acc']:.3f}".replace(".", ","), NOTE)
    put(f"{pk}.lo", round(a["lo"], 4), f"{a['lo']:.3f}".replace(".", ","), "cận dưới CP hiệu chỉnh cụm theo mẩu; " + NOTE)
    put(f"{pk}.hi", round(a["hi"], 4), f"{a['hi']:.3f}".replace(".", ","), NOTE)
    put(f"{pk}.passed", int(passed), "đạt" if passed else "không đạt", f"grader_version {gver}; ngưỡng {acc_min}/{lcl_min}")
    if n == 2 and "--prefix" not in argv:    # the registered result is the repeat (§3.1 item 7): gv.* = sample 2
        for k, v, d in (("n", a["n"], str(a["n"])), ("acc", round(a["acc"], 4), f"{a['acc']:.3f}".replace(".", ",")),
                        ("lo", round(a["lo"], 4), f"{a['lo']:.3f}".replace(".", ",")),
                        ("hi", round(a["hi"], 4), f"{a['hi']:.3f}".replace(".", ",")),
                        ("passed", int(passed), "đạt" if passed else "không đạt")):
            put(f"gv.{k}", v, d, f"kết quả kiểm bộ chấm chính thức = lần lặp (mẫu 2, grader {gver}); " + NOTE)
    tab = P.root / "results" / "tables" / f"grader_validation{sfx}.csv"
    with tab.open("w", encoding="utf-8", newline="") as h:
        w = csv.writer(h)
        w.writerow(("subset", "n", "k", "accuracy", "cp_lo", "cp_hi", "deff", "atoms"))
        for k, v in s.items():
            if isinstance(v, dict) and "n" in v and v["n"]:
                w.writerow((k, v["n"], v["k"], round(v["acc"], 4), round(v["lo"], 4), round(v["hi"], 4),
                            round(v["deff"], 3), v["atoms"]))
    (rv / "graded.jsonl").write_text("".join(json.dumps(g, ensure_ascii=False) + "\n" for g in graded), encoding="utf-8")
    print(json.dumps(s, ensure_ascii=False, default=float))
    print(f"grader {gver}: {'ĐẠT' if passed else 'KHÔNG ĐẠT'} (acc {a['acc']:.3f}, cận dưới {a['lo']:.3f})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
