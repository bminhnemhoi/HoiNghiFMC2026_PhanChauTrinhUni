"""Input of the descriptive GLMMs in R (prereg §5.1.8; analysis_R/glmm_descriptive.R).

One row per graded greedy response with the columns the R script expects: model, language, condition, format,
group, atom_id, guideline, slot_type, label, has_superseded. The reference slot type ("the most frequent slot type
among frozen conflict atoms, determined before any output") is computed from the atom list only.

  $PY -m vnsoc.analysis.glmm_prep <grades.parquet> <atoms.jsonl> <out.parquet>     # prints the reference slot type
  $PY -m vnsoc.analysis.glmm_prep --pilot                                          # pilot smoke test -> logs/glmm_pilot/
"""
from __future__ import annotations

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

from vnsoc.paths import paths

RSCRIPT = r"C:\Program Files\R\R-4.6.1\bin\Rscript.exe"


def reference_slot(atoms: list[dict]) -> str:
    """Most frequent slot type among conflict atoms (ties: alphabetical)."""
    c = Counter(a["slot_type"] for a in atoms if a.get("conflict_status") == "conflict")
    if not c:
        c = Counter(a["slot_type"] for a in atoms)
    top = max(c.values())
    return sorted(k for k, v in c.items() if v == top)[0]


def prepare(grades, atoms: list[dict]):
    """DataFrame for the R script (greedy runs only: run_id ending '#0')."""
    import pandas as pd

    by = {a["atom_id"]: a for a in atoms}
    g = grades.copy()
    if "run_id" in g.columns:
        g = g[g["run_id"].astype(str).str.endswith("#0")]
    g["slot_type"] = g["atom_id"].map(lambda x: (by.get(x) or {}).get("slot_type"))
    g["has_superseded"] = g["atom_id"].map(lambda x: bool((by.get(x) or {}).get("superseded")))
    cols = ["model", "language", "condition", "format", "group", "atom_id", "guideline", "slot_type", "label",
            "has_superseded"]
    out = g[cols].dropna(subset=["label", "slot_type"]).copy()
    out["label"] = out["label"].astype(int)
    return pd.DataFrame(out)


def run_r(inp: Path, ref: str, out_dir: Path, root=None) -> int:
    script = paths(root).root / "analysis_R" / "glmm_descriptive.R"
    r = subprocess.run([RSCRIPT, str(script), str(inp), ref, str(out_dir)], capture_output=True, text=True)
    sys.stdout.write(r.stdout[-2000:])
    sys.stderr.write(r.stderr[-2000:])
    return r.returncode


def main(argv=None) -> int:
    import pandas as pd

    argv = argv if argv is not None else sys.argv[1:]
    P = paths()
    if argv[:1] == ["--pilot"]:
        grades = pd.read_parquet(P.root / "results" / "pilot" / "pilot_grades_grader-1.2.0.parquet")
        atoms = [json.loads(x) for x in (P.root / "data" / "interim" / "pilot_atoms.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        for a in atoms:                                   # pilot groups: conflict status as analysed in the pilot
            a.setdefault("conflict_status", a.get("conflict_status"))
        out_dir = P.root / "logs" / "glmm_pilot"
        out_dir.mkdir(parents=True, exist_ok=True)
        df = prepare(grades, atoms)
        inp = out_dir / "glmm_input.parquet"
        df.to_parquet(inp, index=False)
        ref = reference_slot(atoms)
        print(f"pilot: {len(df)} dòng; slot tham chiếu = {ref}")
        return run_r(inp, ref, out_dir)
    if len(argv) != 3:
        print(__doc__)
        return 2
    grades = pd.read_parquet(argv[0])
    atoms = [json.loads(x) for x in Path(argv[1]).read_text(encoding="utf-8").splitlines() if x.strip()]
    df = prepare(grades, atoms)
    df.to_parquet(argv[2], index=False)
    print(f"{len(df)} dòng -> {argv[2]}; slot tham chiếu = {reference_slot(atoms)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
