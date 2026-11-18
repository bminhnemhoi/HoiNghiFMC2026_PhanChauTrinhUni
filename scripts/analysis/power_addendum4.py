"""Addendum 4: power and interval width of the registered H1-H4 tests with the REAL analysis-set structure and M = 3
models (review M2 rev-editor#3, rev-novelty#3, rev-methods#6). Simulated data only; no model output is read.

Runs vnsoc.analysis.power_addendum4 (generative model of the registered simulation, frozen structure of
data/frozen/atoms_v1.jsonl + questions_v1.jsonl, grader-validation atoms removed) at the registered B = 10,000 and
writes results/tables/power_addendum4.csv (simulation rows + the §3.3 analytic rows with the real sizes). Registry
keys are written later by scripts/analysis/addendum4_numbers.py (one run, at the end) from this CSV.

Resumable: every finished replicate is appended to logs/agents/stat_m2/power_reps.jsonl and skipped on a rerun
(same seeds, so a resumed run gives the same table). The frozen structure is built in a child process, so the
parent never holds the 45 MB atom file while the workers run.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/power_addendum4.py --workers 2
  options: --quick (10% of the replicates, separate checkpoint, writes to logs/agents/stat_m2/ only), --n-boot B
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):   # one BLAS thread per worker process
    os.environ.setdefault(_v, "1")

import pandas as pd  # noqa: E402

from vnsoc.analysis import confirmatory as cf  # noqa: E402
from vnsoc.analysis import power_addendum4 as pw  # noqa: E402

OUT = ROOT / "results" / "tables" / "power_addendum4.csv"
TMP = ROOT / "logs" / "agents" / "stat_m2"


def _build_struct() -> pd.DataFrame:
    from vnsoc.analysis.build_frame import load_frozen

    return pw.structure_from_meta(load_frozen().meta)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--n-boot", type=int, default=cf.N_BOOT)
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args(argv)
    TMP.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=1) as ex:
        struct = ex.submit(_build_struct).result()
    sizes = pw.structure_sizes(struct)
    print("cấu trúc thật:", json.dumps(sizes, ensure_ascii=False), flush=True)
    ck = TMP / ("power_reps_quick.jsonl" if a.quick else "power_reps.jsonl")
    done = {}
    if ck.exists():
        for line in ck.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if r.get("n_boot") == a.n_boot:
                    done[(r["scenario"], r["seed"])] = r
    jobs = pw.jobs_for(struct, n_boot=a.n_boot, reps_scale=0.1 if a.quick else 1.0)
    todo = [j for j in jobs if (j[0], j[4]) not in done]
    print(f"{len(jobs)} lần lặp, đã có {len(jobs) - len(todo)}, còn {len(todo)}", flush=True)
    with ck.open("a", encoding="utf-8") as h, ProcessPoolExecutor(max_workers=max(1, a.workers)) as ex:
        futs = [ex.submit(pw.one_rep, j) for j in todo]
        for i, f in enumerate(as_completed(futs), 1):
            r = {k: (bool(v) if isinstance(v, bool) else v) for k, v in f.result().items()}
            r["n_boot"] = a.n_boot
            h.write(json.dumps(cf._py(r), ensure_ascii=False) + "\n")
            h.flush()
            done[(r["scenario"], r["seed"])] = r
            if i % 200 == 0:
                print(f"  {i}/{len(todo)} ({time.time() - t0:.0f}s)", flush=True)
    keep = {(j[0], j[4]) for j in jobs}
    rows = [r for k, r in done.items() if k in keep]
    sim = pw.summarise(rows, struct)
    tab = pw.finalise_table(sim, pw.analytic_rows(sizes), sizes, a.n_boot,
                            generated=datetime.now().isoformat(timespec="seconds"))
    dest = (TMP / "power_addendum4_quick.csv") if a.quick else OUT
    tab.to_csv(dest, index=False, encoding="utf-8")
    print(sim.to_string(), flush=True)
    print(f"-> {dest.relative_to(ROOT)} ({time.time() - t0:.0f}s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
