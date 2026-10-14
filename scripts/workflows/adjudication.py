"""AI double adjudication of conflict atoms (T3.4 → HG3.5 under the solo design; review/adjudication_rubric.md).

  $PY scripts/workflows/adjudication.py batches --size 40     # conflict atoms -> logs/wf/adjudicate/conf__NN.jsonl
  $PY scripts/workflows/adjudication.py batches --kinds num,bp --prefix confnum   # one wave by value kind
  $PY scripts/workflows/adjudication.py agreement             # A vs B -> review/adjudication/agreement.md + referee batches
  $PY scripts/workflows/adjudication.py final                 # A, B, referee -> review/adjudication/conflicts_final.csv

Two independent auditors (A, B) write review/adjudication/<A|B>/conf__NN.csv with the columns of CSV_COLS; neither
sees the other's files. `agreement` computes Cohen's kappa on the atom verdict and on each check, and writes the atoms
where A and B disagree (or either is unsure) to logs/wf/adjudicate/referee__NN.jsonl for a referee, whose output is
review/adjudication/R/referee__NN.csv (same columns). `final` takes the A/B verdict where they agree and the referee's
otherwise.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
CHECKS = ("disease", "population", "intervention", "conditions", "foreign_population")
DECOY = ("decoy_tc1", "decoy_tc2", "decoy_tc3", "decoy_plausible")   # prereg §3.1 item 3; 'na' when the atom has no decoy
CSV_COLS = ("atom_id",) + CHECKS + ("verdict", "reason") + DECOY
VALUES = ("pass", "fail", "unsure")


def _atoms(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def write_batches(atoms: list[dict], out: Path, size: int, prefix: str = "conf", kinds: set[str] | None = None) -> list[Path]:
    """Conflict atoms (optionally only some value kinds: a wave whose decoys are final) in batches of `size`.
    Refuses to overwrite an existing batch of the same prefix (auditors may already be working on it)."""
    from vnsoc.review_ui import card_data

    if out.exists() and any(out.glob(f"{prefix}__*.jsonl")):
        raise SystemExit(f"đã có lô {prefix}__*.jsonl trong {out}: dùng --prefix khác")
    rows = sorted((card_data(a) for a in atoms if a.get("conflict_status") == "conflict"
                   and (kinds is None or a.get("value_kind") in kinds)), key=lambda r: r["atom_id"])
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for i in range(0, len(rows), size):
        f = out / f"{prefix}__{i // size + 1:02d}.jsonl"
        f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows[i:i + size]), encoding="utf-8")
        files.append(f)
    return files


def read_csvs(d: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for f in sorted(d.glob("*.csv")) if d.exists() else []:
        with f.open(encoding="utf-8", newline="") as h:
            for r in csv.DictReader(h):
                if r.get("atom_id"):
                    out[r["atom_id"]] = {k: (r.get(k) or "").strip() for k in CSV_COLS}
    return out


def kappa(a: list[str], b: list[str]) -> float | None:
    """Cohen's kappa for two raters over the same items (None when undefined)."""
    n = len(a)
    if n == 0 or n != len(b):
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return None if pe == 1 else round((po - pe) / (1 - pe), 4)


def agreement(A: dict[str, dict], B: dict[str, dict]) -> tuple[dict, list[str]]:
    ids = sorted(set(A) & set(B))
    rep = {"n_A": len(A), "n_B": len(B), "n_both": len(ids),
           "kappa_verdict": kappa([A[i]["verdict"] for i in ids], [B[i]["verdict"] for i in ids]),
           "agree_verdict": sum(A[i]["verdict"] == B[i]["verdict"] for i in ids)}
    for c in CHECKS:
        rep[f"kappa_{c}"] = kappa([A[i][c] for i in ids], [B[i][c] for i in ids])
    rep["kappa_decoy_plausible"] = kappa([A[i]["decoy_plausible"] for i in ids], [B[i]["decoy_plausible"] for i in ids])
    rep["verdicts_A"] = dict(Counter(A[i]["verdict"] for i in ids))
    rep["verdicts_B"] = dict(Counter(B[i]["verdict"] for i in ids))
    to_ref = [i for i in ids if A[i]["verdict"] != B[i]["verdict"] or "unsure" in (A[i]["verdict"], B[i]["verdict"])
              or A[i]["decoy_plausible"] != B[i]["decoy_plausible"]]
    return rep, to_ref


def final(A: dict, B: dict, R: dict) -> tuple[list[dict], list[str]]:
    rows, missing = [], []
    for i in sorted(set(A) | set(B)):
        a, b = A.get(i), B.get(i)
        if a and b and a["verdict"] == b["verdict"] and a["verdict"] != "unsure"                 and a["decoy_plausible"] == b["decoy_plausible"]:
            rows.append(dict(a, source="A=B"))
        elif i in R:
            rows.append(dict(R[i], source="referee"))
        else:
            missing.append(i)
    return rows, missing


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["batches", "agreement", "final"])
    ap.add_argument("--atoms", default="data/interim/atoms_matched.jsonl")
    ap.add_argument("--size", type=int, default=40)
    ap.add_argument("--kinds", default="", help="batches: comma-separated value kinds (default: all)")
    ap.add_argument("--prefix", default="conf", help="batches: batch label prefix (a new wave needs a new prefix)")
    a = ap.parse_args(argv)
    adj, logs = ROOT / "review" / "adjudication", ROOT / "logs" / "wf" / "adjudicate"
    if a.cmd == "batches":
        src = ROOT / a.atoms
        if not src.exists():
            src = ROOT / "data" / "interim" / "atoms_matched_parts.jsonl"
        files = write_batches(_atoms(src), logs, a.size, a.prefix, set(a.kinds.split(",")) if a.kinds else None)
        print(f"{len(files)} lô mẩu xung đột ({src.name}) -> {logs}")
        return 0
    A, B = read_csvs(adj / "A"), read_csvs(adj / "B")
    if a.cmd == "agreement":
        rep, to_ref = agreement(A, B)
        src = {}
        for f in sorted(logs.glob("conf*__*.jsonl")):
            src.update({r["atom_id"]: r for r in _atoms(f)})
        for f in logs.glob("referee__*.jsonl"):
            f.unlink()
        rows = [src[i] for i in to_ref if i in src]
        for k in range(0, len(rows), 40):
            (logs / f"referee__{k // 40 + 1:02d}.jsonl").write_text(
                "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows[k:k + 40]), encoding="utf-8")
        adj.mkdir(parents=True, exist_ok=True)
        lines = ["# Đồng thuận hai kiểm toán viên AI (A, B) — mẩu xung đột", "",
                 "Kiểm bởi AI, không có người kiểm (DECISIONS 2026-09-26T20:40).", ""]
        lines += [f"- {k}: {v}" for k, v in rep.items()]
        lines += ["", f"Chuyển trọng tài: {len(to_ref)} mẩu (bất đồng hoặc unsure)."]
        (adj / "agreement.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(json.dumps(rep, ensure_ascii=False), f"| trọng tài: {len(to_ref)}")
        return 0
    rows, missing = final(A, B, read_csvs(adj / "R"))
    with (adj / "conflicts_final.csv").open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(CSV_COLS) + ["source"])
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} mẩu có kết luận; thiếu trọng tài: {len(missing)}; {dict(Counter(r['verdict'] for r in rows))}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
