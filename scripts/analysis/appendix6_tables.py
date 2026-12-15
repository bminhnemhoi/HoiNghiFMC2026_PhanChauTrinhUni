"""Tables A6.4 to A6.13 of Multimedia Appendix 6, §13, written as Markdown to results/tables/a6_*.md.

The tables only lay out recorded results (results/main_dr9/results.json, results/addendum5_dry_run/results.json, the
mixed-model files, results/tables/h1_vs_rest.csv and run_qa.csv) or count labels in the analysis frame of the primary
grader with the functions that produced the recorded shares. They add no test and no interval. Table A6.6 (RQ3
comparators) is written by scripts/analysis/rq3_comparators.py. Totals are checked against the recorded results.

  $PY scripts/analysis/appendix6_tables.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc.analysis import build_frame as bf  # noqa: E402
from vnsoc.analysis import results_main as res  # noqa: E402

TABLES = ROOT / "results/tables"
FRAME = ROOT / "data/processed/analysis_main_dr9/frame.parquet"
MAIN = ROOT / "results/main_dr9"
NAMES = {"qwen3_8b": "Qwen3-8B", "sailor2_8b": "Sailor2-8B-Chat", "vistral_7b": "Vistral-7B-Chat",
         "claude_haiku_5_5": "Claude Haiku 5.5", "claude_sonnet_5_5": "Claude Sonnet 5.5"}
OPEN = ("qwen3_8b", "sailor2_8b", "vistral_7b")
CLAUDE = ("claude_haiku_5_5", "claude_sonnet_5_5")
SYSTEMS = {"US": "United States", "EU_UK": "Europe and United Kingdom", "WHO_global": "WHO (global)",
           "WHO_WPRO": "WHO Western Pacific Region", "OTHER": "Other systems"}
SLOTS = {"classification": "Classification", "dose": "Dose", "duration": "Duration", "first_line": "First-line choice",
         "procedure": "Procedure", "schedule": "Schedule", "target": "Target", "threshold": "Threshold"}
KINDS = {"bp": "Blood pressure", "cat": "Category", "drugs": "Drug list", "num": "Number", "schedule": "Schedule"}
STATES = {"moh": "MoH value", "documented": "Foreign or superseded value", "undocumented": "Unattributed value",
          "no_value": "No value"}
LANG = {"vi": "Vietnamese", "en": "English"}
MIN_SOURCE_N = 3          # source versions matched fewer times are summed in one row
SOURCE = re.compile(r"(.+?)\|(\d{4}(?:-\d{2}){0,2})(?:;|$)")
# working notes in Vietnamese inside recorded source names, put into English for the supplement
TRANSLATE = {"(khu vực Đông Nam Á)": "(South-East Asia Region)", "bộ slide chính thức": "official slide set",
             "cập nhật": "updated"}


def pct(x, nd: int = 1) -> str:
    return "—" if x is None or x != x else f"{100 * float(x):.{nd}f}"


def md(head: list[str], rows: list[list]) -> str:
    bad = [r for r in rows if len(r) != len(head)]
    if bad:
        raise ValueError(f"row length differs from the header: {bad[0]}")
    clean = [[str(c).replace("|", "/") for c in r] for r in rows]
    return "\n".join("| " + " | ".join(r) + " |" for r in [head, ["---"] * len(head), *clean]) + "\n"


def split_sources(text: str) -> list[str]:
    """'source|version_date' entries of one answer; a source name may itself contain ';'."""
    out = [f"{a.strip()}|{b}" for a, b in SOURCE.findall(text or "")]
    if text and sum(len(a) + len(b) + 1 for a, b in SOURCE.findall(text)) < len(text) - len(out):
        raise ValueError(f"unparsed source text: {text}")
    return out


def english(name: str) -> str:
    for a, b in TRANSLATE.items():
        name = name.replace(a, b)
    if re.search(r"[ăâđêôơưĂÂĐÊÔƠƯạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]", name):
        raise ValueError(f"source name still holds Vietnamese text: {name}")
    return name


def foreign_by_source(conf: pd.DataFrame, rec: dict) -> str:
    """Table A6.4: foreign matches (L4) on the H1 set, A1, Vietnamese, by system and by source version."""
    d = res.h1_rows(conf)
    x = d[d["label"].eq(4)]
    if len(x) != rec["n_l4"]:
        raise SystemExit(f"L4 answers {len(x)} differ from the recorded {rec['n_l4']}")
    rows = [["System", SYSTEMS[s], v["n"], pct(v["n"] / len(x))] for s, v in rec["systems"].items()]
    c = Counter(s for t in x["foreign_sources"] for s in split_sources(t))
    top = sorted(((n, s) for s, n in c.items() if n >= MIN_SOURCE_N), key=lambda t: (-t[0], t[1]))
    for i, (n, s) in enumerate(top):
        name, date = s.rsplit("|", 1)
        rows.append(["Source version" if i == 0 else "", f"{english(name)} (version {date})", n, pct(n / len(x))])
    rest = len(c) - len(top)
    rows.append(["", f"{rest} other source versions, each matched by fewer than {MIN_SOURCE_N} answers", "—", "—"])
    rows[1:len(rec["systems"])] = [["", *r[1:]] for r in rows[1:len(rec["systems"])]]
    return md(["Level", "Matched by", f"Answers (of {len(x)})", "%"], rows)


def h1_vs_rest(t: pd.DataFrame) -> str:
    """Table A6.5: composition of the H1 set and of the other eligible conflict atoms."""
    head = {"slot_type": ("Slot type", SLOTS), "value_kind": ("Value kind", KINDS), "guideline": ("Guideline", None),
            "foreign_system (atoms holding it)": ("Foreign system (an atom can have several)", SYSTEMS)}
    rows = []
    for var, (name, lab) in head.items():
        for i, r in enumerate(t[t["variable"].eq(var)].itertuples()):
            rows.append([name if i == 0 else "", lab[r.level] if lab else r.level, f"{r.n_h1} ({r.pct_h1:.1f})",
                         f"{r.n_rest} ({r.pct_rest:.1f})", f"{r.diff_pp:+.1f}".replace("-", "−")])
    return md(["Variable", "Level", "H1 set, n (%)", "Other conflict atoms, n (%)", "Difference, percentage points"], rows)


def crosstab(conf: pd.DataFrame, rec: list[dict]) -> str:
    """Table A6.7: signal group × conflict status × answer type of the served A2 answers, and unanimity."""
    t = pd.DataFrame(rec)
    new = res.signal_crosstab(conf)
    if new["n"].sum() != t["n"].sum() or len(new) != len(t):
        raise SystemExit("the cross-tabulation differs from the recorded one")
    d = res._sel(conf, cond="A2")
    d = d[d["label"].notna() & d["group_signal"].notna()]
    rows = []
    for m in OPEN:
        for g, gn in (("agree", "Agreement"), ("disagree", "Disagreement")):
            for j, (st, sn) in enumerate((("conflict", "Conflict"), ("other", "Other"))):
                x = t[t["model"].eq(m) & t["group_signal"].eq(g)
                      & (t["conflict_status"].eq("conflict") if st == "conflict" else t["conflict_status"].ne("conflict"))]
                k = {e: int(x.loc[x["error_type"].eq(e), "n"].sum()) for e in ("concordant", "L3", "L4", "L5", "L6")}
                y = d[d["model"].eq(m) & d["group_signal"].eq(g) & d["label"].isin([3, 4, 5])
                      & (d["conflict_status"].eq("conflict") if st == "conflict" else d["conflict_status"].ne("conflict"))]
                assert len(y) == k["L3"] + k["L4"] + k["L5"]
                rows.append([NAMES[m] if (g, j) == ("agree", 0) else "", gn if j == 0 else "", sn, k["concordant"],
                             k["L3"], k["L4"], k["L5"], k["L6"], int(y["consistency"].eq(1).sum())])
    return md(["Model", "Signal group", "Atom status", "MoH value", "L3, superseded", "L4, foreign", "L5, unattributed",
               "L6, no value", "L3–L5 with all five samples equal"], rows)


def transitions(a51: dict, a57: dict) -> str:
    """Table A6.8: states of the same model–atom pair under two conditions or languages (Addendum 5, pooled)."""
    rows = []
    for title, t in (("A1 to A3, Vietnamese (H3 atoms)", a51), ("Vietnamese to English, A1 (H1 atoms)", a57)):
        if any(t[a]["missing"] for a in STATES) or any(t["missing"].values()):
            raise SystemExit("a transition table holds missing pairs")
        for i, a in enumerate(STATES):
            n = sum(t[a][b] for b in STATES)
            rows.append([title if i == 0 else "", STATES[a], n, *[t[a][b] for b in STATES]])
    return md(["Comparison", "First answer", "Pairs", *[f"Second answer: {v[0].lower() + v[1:] if not v.startswith('MoH') else v}"
                                                         for v in STATES.values()]], rows)


def per_model_a5(A: dict) -> str:
    """Table A6.9: Addendum 5 analyses A5.1, A5.7 and A5.2 by model (counts and shares, no interval)."""
    rows = []
    for key, name in (("a51", "A5.1: same value kept from A1 to A3"), ("a57", "A5.7: Vietnamese value repeated in English")):
        for i, m in enumerate(OPEN):
            r = A[key]["per_model"][m]
            rows.append([name if i == 0 else "", NAMES[m], f"{r['k_doc']}/{r['n_doc']} ({pct(r['rho_doc'])})",
                         f"{r['k_undoc']}/{r['n_undoc']} ({pct(r['rho_undoc'])})", pct(r["diff"]).replace("-", "−")])
    for i, m in enumerate(OPEN):
        r = A["a52"]["per_model"][m]
        rows.append(["A5.2: A1 answer gives the cued value, by whether it did when the source was named" if i == 0 else "",
                     NAMES[m], f"{r['k1']}/{r['n_pc_cued']} ({pct(r['phi1'])})", f"{r['k0']}/{r['n_pc_other']} ({pct(r['phi0'])})",
                     pct(r["diff"]).replace("-", "−")])
    return md(["Analysis", "Model", "Foreign or superseded answers (A5.2: cued value given), k/n (%)",
               "Unattributed answers (A5.2: not given), k/n (%)", "Difference, percentage points"], rows)


def pairs_a5(a58: dict) -> str:
    """Table A6.10: co-occurrence of foreign matches between two models (A5.8, Vietnamese, A1)."""
    rows = []
    for k, r in a58["per_pair"].items():
        a, b = k.split("|")
        rows.append([f"{NAMES[a]} and {NAMES[b]}", pct(r["pi1"]), pct(r["pi0"]), pct(r["cooc_diff"]),
                     f"{r['k_foreign_agree']}/{r['n_foreign']}", f"{r['k_undoc_agree']}/{r['n_undoc']}"])
    return md(["Models", "π1, %", "π0, %", "Difference, percentage points",
               "Both foreign, same value (k/n)", "Both unattributed, same value (k/n)"], rows)


def claude_labels(ex: pd.DataFrame) -> str:
    """Table A6.11: label distribution of the commercial arm on conflict atoms, by condition and language."""
    rows = []
    for m in CLAUDE:
        first = True
        for c in ("A0", "A1", "A2", "A3"):
            for lg in LANG:
                d = res._sel(ex, cond=c, lang=lg, models=[m])
                s = res.label_shares(d[d["conflict_status"].eq("conflict")])
                rows.append([NAMES[m] if first else "", c, LANG[lg], s["n"], pct(s["L1"] + s["L2"]), pct(s["L3"]),
                             pct(s["L4"]), pct(s["L5"]), pct(s["L6"])])
                first = False
    return md(["Model", "Condition", "Language", "Answers", "MoH value, %", "L3, %", "L4, %", "L5, %", "L6, %"], rows)


def claude_a2_and_shared(ex: pd.DataFrame, conf: pd.DataFrame, questions: dict, api: dict) -> str:
    """Table A6.12: A2 decomposition of the commercial arm, and Δ on the H1 atoms that both arms answered."""
    lists = ex.assign(retrieved_ids=[list(v) if v is not None and not isinstance(v, float) else []
                                     for v in ex["retrieved_ids"]])
    rows = []
    for m in CLAUDE:
        for i, lg in enumerate(LANG):
            r = res.retrieval_decomposition(lists[lists["model"].eq(m) & lists["language"].eq(lg)], questions)["pooled"]
            rows.append([NAMES[m] if i == 0 else "", f"A2, {LANG[lg]}: non-concordant answers", r["n_nonconcordant"]])
            rows.append(["", f"A2, {LANG[lg]}: of these, gold passage not retrieved, %", pct(r["retrieval_err_share"])])
        a = api["models"][m]
        h, o = a["h1"], a["open_models_on_common_atoms"]
        rows.append(["", f"Δ at A1, Vietnamese, on {a['n_common_atoms']} shared atoms (95% CI)",
                     f"{h['delta']:.3f} ({h['ci_lo']:.3f} to {h['ci_hi']:.3f})"])
        last = o
    rows.append(["Open models, pooled", f"Δ at A1, Vietnamese, on the same {last['n_atoms']} atoms (95% CI)",
                 f"{last['delta']:.3f} ({last['ci_lo']:.3f} to {last['ci_hi']:.3f})"])
    return md(["Model", "Quantity", "Value"], rows)


TERMS = {"(Intercept)": "Intercept", "modelsailor2_8b": "Sailor2-8B-Chat (vs Qwen3-8B)",
         "modelvistral_7b": "Vistral-7B-Chat (vs Qwen3-8B)", "languageen": "English (vs Vietnamese)",
         "conditionA2": "A2 (vs A1)", "conditionA3": "A3 (vs A1)",
         "modelsailor2_8b:languageen": "Sailor2-8B-Chat × English", "modelvistral_7b:languageen": "Vistral-7B-Chat × English",
         "modelsailor2_8b:conditionA2": "Sailor2-8B-Chat × A2", "modelvistral_7b:conditionA2": "Vistral-7B-Chat × A2",
         "modelsailor2_8b:conditionA3": "Sailor2-8B-Chat × A3", "modelvistral_7b:conditionA3": "Vistral-7B-Chat × A3",
         **{f"slot_type{k}": f"{v} (vs threshold)" for k, v in SLOTS.items()}}


def mixed_model(folder: Path) -> str:
    """Table A6.13: odds ratios of the descriptive mixed models (W: wrong or no value; L4; L5)."""
    cols = {"W": "W, any non-concordant answer", "label4": "L4, foreign value", "label5": "L5, unattributed value"}
    t = {k: pd.read_csv(folder / f"glmm_{k}.csv").set_index("term") for k in cols}
    rows = []
    for term in t["W"].index:
        if term == "(Intercept)":
            continue
        rows.append([TERMS[term], *[f"{r['OR']:.2f} ({r['lo95']:.2f}–{r['hi95']:.2f})" if r["OR"] >= 0.01 else
                                    f"{r['OR']:.3f} ({r['lo95']:.3f}–{r['hi95']:.3f})" for r in (t[k].loc[term] for k in cols)]])
    return md(["Term", *[f"{v}: OR (95% CI)" for v in cols.values()]], rows)


def run_cells(q: pd.DataFrame) -> str:
    """Table A6.14: greedy short answers without an answer line and stopped at the token limit, by cell."""
    q = q[q["format"].eq("short")].set_index(["model", "condition", "language"])
    rows = []
    for c in ("A0", "A1", "A2", "A3"):
        for lg in LANG:
            cells = [q.loc[(m, c, lg)] for m in (*OPEN, *CLAUDE)]
            rows.append([f"{c}, {LANG[lg]}", int(cells[0]["received"]),
                         *[f"{r['no_answer_line_pct']:.1f} / {r['truncated_pct']:.1f}" for r in cells]])
    return md(["Condition and language", "Answers per model", *[NAMES[m] for m in (*OPEN, *CLAUDE)]], rows)


def main() -> int:
    R = json.loads((MAIN / "results.json").read_text(encoding="utf-8"))
    A = json.loads((ROOT / "results/addendum5_dry_run/results.json").read_text(encoding="utf-8"))
    if A["meta"]["mode"] != "write" or A["meta"]["synthetic"]:
        raise SystemExit("the Addendum 5 results are not the recorded ones")
    frame = pd.read_parquet(FRAME)
    conf, ex = bf.confirmatory_frame(frame), bf.exploratory_frame(frame)
    q = {x["question_id"]: x for x in
         map(json.loads, (ROOT / "data/frozen/questions_v1.jsonl").read_text(encoding="utf-8").splitlines())}
    out = {"a6_foreign_by_source": foreign_by_source(conf, R["h1_desc"]),
           "a6_h1_vs_rest": h1_vs_rest(pd.read_csv(TABLES / "h1_vs_rest.csv")),
           "a6_rq3_crosstab": crosstab(conf, R["crosstab"]),
           "a6_a5_transitions": transitions(A["a51"]["transitions"], A["a57"]["transitions"]),
           "a6_a5_per_model": per_model_a5(A), "a6_a5_pairs": pairs_a5(A["a58"]),
           "a6_claude_labels": claude_labels(ex), "a6_claude_a2_shared": claude_a2_and_shared(ex, conf, q, R["api"]),
           "a6_mixed_model": mixed_model(MAIN / "glmm"), "a6_run_cells": run_cells(pd.read_csv(TABLES / "run_qa.csv"))}
    for name, text in out.items():
        (TABLES / f"{name}.md").write_text(text, encoding="utf-8", newline="\n")
        print(f"results/tables/{name}.md: {text.count(chr(10)) - 2} rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
