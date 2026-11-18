"""T4.3: the main-run plan (expected request counts per model|condition|language|format, prereg §2.5 run matrix) and
the laptop-hour forecast for DR6 (prereg §3.4: "measured throughput x frozen question counts", registered in the freeze
addendum before any main run).

Matrix (configs/conditions.yaml, configs/models.yaml local_main): every open model answers every short question at
A0, A1, A2, A3 (A3 only with a valid oracle passage) greedily (sample 0), 5 sampled A2 answers per short question
(RQ3 signal), every MCQ at A1; A4 (full chapter) on a 300-question subset for qwen3_8b and llama31_8b; A6 vignettes
(exploratory, first to be cut under DR6). A5 is not run (a mixed MoH + foreign excerpt corpus would store foreign
guideline text, which the project's legal rule forbids; A5 is first in the DR6 cut order).
A4 subset (**Operationalisation**, the registration gives only its size): 150 conflict atoms with a short question,
excluding pilot and grader-validation atoms, sorted by atom id and shuffled with random.Random(20261001); their VI and EN
short questions (300).
Seconds per request: laptop benchmark review/runs/throughput_2026-10-02.json (A0 and MCQ take the A1 time, sampled A2 the
A2 time, A6 1.2 x A1); A4 has no laptop measurement (28,000-token context does not fit a 6 GB GPU) and is forecast
separately with `a4_sec` (default 90 s, to be replaced by a measurement).

  $PY -m vnsoc.run.forecast        # -> results/run_plan.json, results/run_forecast.json, data/interim/a4_subset.json
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter

import yaml

from vnsoc.paths import paths

A4_SEED, A4_ATOMS = 20261001, 150
MODELS = ("qwen3_8b", "sailor2_8b", "vistral_7b", "llama31_8b")
MAIN_MODELS = ("qwen3_8b", "sailor2_8b", "vistral_7b")          # D60: DR6 third cut drops llama31_8b
MODAL_CELLS = {"vistral_7b|A2|short_sampled"}                   # D60: on Modal L4 (whole cell, both languages)


def a4_subset(questions: list[dict], atoms: dict, excluded: set[str], n: int = A4_ATOMS,
              seed: int = A4_SEED) -> list[str]:
    ids = sorted({q["atom_id"] for q in questions if q["format"] == "short"
                  and atoms[q["atom_id"]].get("conflict_status") == "conflict"
                  and not atoms[q["atom_id"]].get("pilot") and q["atom_id"] not in excluded})
    random.Random(seed).shuffle(ids)
    return sorted(ids[:n])


def plan(questions: list[dict], a4_atoms: set[str], models=MODELS, n_samples: int = 5,
         a4_models=("qwen3_8b", "llama31_8b"), vignettes: bool = True) -> dict[str, int]:
    c: Counter = Counter()
    for q in questions:
        lg, f = q["language"], q["format"]
        for m in models:
            if f == "short":
                for cond in ("A0", "A1", "A2") + (("A3",) if q.get("oracle_passage_id") else ()):
                    c[f"{m}|{cond}|{lg}|short"] += 1
                c[f"{m}|A2|{lg}|short_sampled"] += n_samples
                if q["atom_id"] in a4_atoms and m in a4_models:
                    c[f"{m}|A4|{lg}|short"] += 1
            elif f == "mcq":
                c[f"{m}|A1|{lg}|mcq"] += 1
            elif f == "vignette" and vignettes:
                c[f"{m}|A6|{lg}|vignette"] += 1
    return dict(sorted(c.items()))


def hours(pl: dict[str, int], sec: dict[str, dict], a4_sec: float) -> dict:
    def s(m, cond, fmt):
        t = sec[m]
        if cond == "A4":
            return a4_sec
        if fmt == "vignette":
            return 1.2 * t["A1"]["sec_mean"]
        key = {"A0": "A1", "A1": "A1", "A2": "A2", "A3": "A3"}[cond]
        return t[key]["sec_mean"]

    by_model, by_cond = Counter(), Counter()
    for k, n in pl.items():
        m, cond, _, fmt = k.split("|")
        h = n * s(m, cond, fmt) / 3600
        by_model[m] += h
        by_cond[f"{cond}|{fmt}"] += h
    tot = sum(by_model.values())
    a4 = sum(v for k, v in by_cond.items() if k.startswith("A4"))
    a6 = sum(v for k, v in by_cond.items() if k.startswith("A6"))
    return {"total_h": round(tot, 1), "without_A6_h": round(tot - a6, 1), "without_A6_A4_h": round(tot - a6 - a4, 1),
            "by_model_h": {k: round(v, 1) for k, v in by_model.items()},
            "by_condition_h": {k: round(v, 1) for k, v in sorted(by_cond.items())}}


CELL_OF = {("A0", "short"): "A1|short|0", ("A1", "short"): "A1|short|0", ("A2", "short"): "A2|short|0",
           ("A2", "short_sampled"): "A2|short|1", ("A3", "short"): "A3|short|0", ("A1", "mcq"): "A1|mcq|0"}


def hours_v2(pl: dict[str, int], tp: dict[str, dict], stat: str = "sec_mean") -> dict[str, float]:
    """Laptop hours per model from a R2.2 throughput file (scripts/bench_r22.py; cells A1/A2/A2-sample/A3/MCQ)."""
    out: Counter = Counter()
    for k, n in pl.items():
        m, cond, _, fmt = k.split("|")
        out[m] += n * tp[m][CELL_OF[(cond, fmt)]][stat] / 3600
    return {m: round(h, 2) for m, h in out.items()}


def forecast_v2(pl: dict[str, int], tp: dict[str, dict], modal_models: tuple[str, ...] = (),
                wall_speedup: float = 1.53, usd_per_l4_hour: float = 0.80 * 1.35) -> dict:
    """R2.2: laptop hours at the mean and at the 90th percentile of the measured seconds per request; models in
    `modal_models` run entirely on a Modal L4 (one hardware per model, rev-feasibility#11), at the wall-clock speed-up
    measured on 26/10 (1.53×, rev-feasibility#6) and the L4 rate incl. CPU/memory overhead."""
    mean, p90 = hours_v2(pl, tp, "sec_mean"), hours_v2(pl, tp, "sec_p90")
    lap = [m for m in mean if m not in modal_models]
    l4_h = {m: round(mean[m] / wall_speedup, 2) for m in modal_models}
    l4_h90 = {m: round(p90[m] / wall_speedup, 2) for m in modal_models}
    return {"laptop_h_by_model_mean": mean, "laptop_h_by_model_p90": p90,
            "laptop_models": lap, "modal_models": list(modal_models),
            "laptop_h_mean": round(sum(mean[m] for m in lap), 1), "laptop_h_p90": round(sum(p90[m] for m in lap), 1),
            "modal_l4_h_mean": round(sum(l4_h.values()), 1), "modal_l4_h_p90": round(sum(l4_h90.values()), 1),
            "modal_usd_mean": round(sum(l4_h.values()) * usd_per_l4_hour, 2),
            "modal_usd_p90": round(sum(l4_h90.values()) * usd_per_l4_hour, 2),
            "all_laptop_h_mean": round(sum(mean.values()), 1), "all_laptop_h_p90": round(sum(p90.values()), 1),
            "wall_speedup_assumed": wall_speedup, "usd_per_l4_hour": usd_per_l4_hour,
            "requests_total": sum(pl.values())}


def main_v2(argv) -> int:
    """$PY -m vnsoc.run.forecast v2 --throughput review/runs/throughput_2026-11-18.json [--modal sailor2_8b]
    Reads the REGISTERED plan (results/run_plan.json, unchanged) and writes results/run_forecast.json."""
    import argparse

    ap = argparse.ArgumentParser(prog="forecast v2")
    ap.add_argument("--throughput", required=True)
    ap.add_argument("--modal", nargs="*", default=[])
    ap.add_argument("--speedup", type=float, default=1.53)
    a = ap.parse_args(argv)
    P = paths()
    pl = json.loads((P.root / "results" / "run_plan.json").read_text(encoding="utf-8"))
    tp = json.loads((P.root / a.throughput).read_text(encoding="utf-8"))
    fc = forecast_v2(pl, tp["models"], tuple(a.modal), a.speedup)
    fc.update({"throughput_source": a.throughput, "throughput_date": tp.get("date"), "n_per_cell": tp.get("n_per_cell"),
               "dr6_threshold_h": 80, "scenario": f"R2.2/D61: Modal L4 for whole models {a.modal or 'none'}",
               "supersedes": "D60 forecast (vistral read from the ChatML benchmark, num_ctx 4096, n = 6; rev-feasibility#1–2)"})
    (P.root / "results" / "run_forecast.json").write_text(json.dumps(fc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(fc, ensure_ascii=False))
    return 0


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if argv and argv[0] == "v2":
        return main_v2(argv[1:])
    a4_sec = float(argv[argv.index("--a4-sec") + 1]) if "--a4-sec" in argv else 90.0
    P = paths()
    qs = [json.loads(x) for x in (P.root / "data" / "interim" / "questions.jsonl").read_text(encoding="utf-8").splitlines()
          if x.strip()]
    atoms = {json.loads(x)["atom_id"]: json.loads(x) for x in
             (P.root / "data" / "frozen" / "atoms_v1.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()}
    excl = set()
    for f in ("grader_validation_atoms.json", "grader_validation_atoms_2.json"):
        p = P.root / "data" / "interim" / f
        if p.exists():
            excl |= {i for v in json.loads(p.read_text(encoding="utf-8"))["strata"].values() for i in v}
    sub = a4_subset(qs, atoms, excl)
    # D60 (author, 26/10/2026): DR6 cuts applied in the registered order — A5/A6, A4, then the third cut (llama31_8b,
    # the last model in the run order; approved by the author); the cells listed in MODAL_CELLS run on a Modal L4 with
    # the same Ollama version, tag and digest (each model x condition cell on one hardware only).
    full = "--registered-full" in argv
    pl = (plan(qs, set(sub)) if full else plan(qs, set(), models=MAIN_MODELS, a4_models=(), vignettes=False))
    sec = json.loads((P.root / "review" / "runs" / "throughput_2026-10-02.json").read_text(encoding="utf-8"))["models"]
    fc = hours(pl, sec, a4_sec)
    if not full:
        lap = {k: v for k, v in pl.items() if "|".join(k.split("|")[i] for i in (0, 1, 3)) not in MODAL_CELLS}
        fc["laptop_h"] = hours(lap, sec, a4_sec)["total_h"]
        fc["modal_cells"] = sorted(MODAL_CELLS)
        fc["modal_laptop_equiv_h"] = round(fc["total_h"] - fc["laptop_h"], 1)
        fc["scenario"] = "D60: DR6 cuts A5/A6, A4, llama31_8b; Modal L4 for modal_cells"
    cfg = yaml.safe_load((P.configs / "conditions.yaml").read_text(encoding="utf-8"))
    fc.update({"a4_sec_assumed": a4_sec, "throughput_source": "review/runs/throughput_2026-10-02.json",
               "dr6_threshold_h": 80, "requests_total": sum(pl.values()),
               "signal_sampling": cfg.get("signal_sampling")})
    (P.root / "results" / "run_plan.json").write_text(json.dumps(pl, indent=1), encoding="utf-8")
    (P.root / "results" / "run_forecast.json").write_text(json.dumps(fc, ensure_ascii=False, indent=1), encoding="utf-8")
    (P.root / "data" / "interim" / "a4_subset.json").write_text(
        json.dumps({"seed": A4_SEED, "n_atoms": len(sub), "atoms": sub}, indent=1), encoding="utf-8")
    print(json.dumps(fc, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
