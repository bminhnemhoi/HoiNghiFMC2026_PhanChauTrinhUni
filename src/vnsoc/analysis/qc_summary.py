"""T3.10: data-quality numbers of the atom set after the AI audits (prereg §3.1 'Stratified quality check',
'Matching quality', 'Agreement'), registered as qc.* keys, and the final atom set written to data/interim/atoms.jsonl.

Sources (all produced by the A/B/referee protocol, checked by AI, not by a person):
  review/qc/extraction_final.csv, extraction2_final.csv   extraction precision, sample 1 (seed 20261003) and 2 (D52)
  review/qc/pairs_final.csv                                matching precision (100 attached pairs)
  review/adjudication/conflicts_final.csv                  context check of 100% of conflict atoms
  data/interim/atoms_matched.jsonl                         the matched set after the audit (vnsoc.match.summary)
qc.extraction_cp_lower is the LAST measurement (sample 2, after DR1 attempt 1); both samples are registered.

  $PY -m vnsoc.analysis.qc_summary
"""
from __future__ import annotations

import csv
import json
import shutil
import sys
from collections import Counter

from vnsoc.numbers import put
from vnsoc.paths import paths

NOTE = "kiểm bằng AI (A/B/trọng tài, giao thức §3.1), không phải người kiểm"


def cp(k: int, n: int, level: float = 0.95) -> tuple[float, float]:
    from scipy.stats import beta

    a = 1 - level
    return (0.0 if k == 0 else float(beta.ppf(a / 2, k, n - k + 1)),
            1.0 if k == n else float(beta.ppf(1 - a / 2, k + 1, n - k)))


def precision(rows: list[dict]) -> dict:
    k = sum(r["verdict"] == "pass" for r in rows)
    n = len(rows)
    lo, hi = cp(k, n)
    return {"k": k, "n": n, "p": k / n if n else None, "lo": lo, "hi": hi}


def _csv(f):
    with f.open(encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


def main(argv=None) -> int:
    P = paths()
    qc, adj = P.root / "review" / "qc", P.root / "review" / "adjudication"
    out_rows = []
    res = {}
    for key, fin, samp in (("extraction1", "extraction_final.csv", "extraction_sample.csv"),
                           ("extraction2", "extraction2_final.csv", "extraction_sample_2.csv")):
        rows, s = _csv(qc / fin), {r["atom_id"]: r for r in _csv(qc / samp)}
        res[key] = precision(rows)
        for st in ("random", "conflict"):
            res[f"{key}_{st}"] = precision([r for r in rows if s[r["atom_id"]]["stratum"] == st])
    res["pairs"] = precision(_csv(qc / "pairs_final.csv"))
    conf = _csv(adj / "conflicts_final.csv")
    res["context"] = precision(conf)
    atoms = [json.loads(x) for x in (P.root / "data" / "interim" / "atoms_matched.jsonl").read_text(encoding="utf-8")
             .splitlines() if x.strip()]
    c = [a for a in atoms if a.get("conflict_status") == "conflict"]
    el = [a for a in c if a.get("confirmatory_eligible")]
    n_conf, n_el = len(c), len(el)
    n_fam = len({a.get("conflict_family") for a in el if a.get("conflict_family")})
    with_decoy = [a for a in el if a.get("decoy") and a.get("decoy_plausible")]
    for k, v in res.items():
        for m in ("p", "lo", "hi"):
            put(f"qc.{k}_{m}", round(v[m], 4), f"{v[m]:.3f}".replace(".", ","), NOTE)
        put(f"qc.{k}_k", v["k"], str(v["k"]), NOTE)
        put(f"qc.{k}_n", v["n"], str(v["n"]), NOTE)
        out_rows.append({"measure": k, "k": v["k"], "n": v["n"], "precision": round(v["p"], 4),
                         "cp_lower": round(v["lo"], 4), "cp_upper": round(v["hi"], 4)})
    put("qc.extraction_cp_lower", round(res["extraction2"]["lo"], 4), f"{res['extraction2']['lo']:.3f}".replace(".", ","),
        "lần đo sau cùng (mẫu 2, sau lần sửa 1 của DR1); " + NOTE)
    put("qc.pairs_cp_lower", round(res["pairs"]["lo"], 4), f"{res['pairs']['lo']:.3f}".replace(".", ","), NOTE)
    put("qc.n_conflict", n_conf, f"{n_conf:,}".replace(",", "."), "mẩu xung đột sau kiểm ngữ cảnh")
    put("qc.n_conflict_eligible", n_el, str(n_el), "đủ điều kiện xác nhận")
    put("qc.n_families", n_fam, str(n_fam), "nhóm xung đột của mẩu đủ điều kiện")
    put("qc.n_h1_atoms", len(with_decoy), str(len(with_decoy)), "đủ điều kiện + mồi hợp lý (tập H1 trước đóng băng)")
    put("qc.n_atoms", len(atoms), f"{len(atoms):,}".replace(",", "."), "mẩu sau kiểm ngữ cảnh")
    fam_gl: dict[str, Counter] = {}
    for a in el:
        fam_gl.setdefault(a["conflict_family"], Counter())[a["guideline"]] += 1
    n_multi = sum(len(v) > 1 for v in fam_gl.values())
    put("qc.n_families_multi_guideline", n_multi, str(n_multi), "nhóm xung đột trải > 1 văn bản (prereg §1.1)")
    pil = [a for a in el if a.get("pilot") or a.get("seed_row")]
    put("qc.n_pilot_eligible", len(pil), str(len(pil)), "mẩu xung đột đủ điều kiện có pilot hoặc seed_row (B.1)")
    put("qc.n_pilot_h1", sum(a in with_decoy for a in pil), str(sum(a in with_decoy for a in pil)), "mẩu H1 có pilot/seed_row")
    with (P.root / "results" / "tables" / "family_guideline.csv").open("w", encoding="utf-8", newline="") as h:
        w = csv.writer(h)
        w.writerow(("conflict_family", "guideline", "atoms"))
        w.writerows((f, g, n) for f, c in sorted(fam_gl.items()) for g, n in sorted(c.items()))
    removed = P.root / "data" / "interim" / "atoms_removed.jsonl"
    n_rm = sum(1 for x in removed.read_text(encoding="utf-8").splitlines() if x.strip()) if removed.exists() else 0
    put("qc.n_removed", n_rm, str(n_rm), "mẩu bị gỡ ở kiểm ngữ cảnh (D51)")
    tab = P.root / "results" / "tables" / "extraction_qc.csv"
    tab.parent.mkdir(parents=True, exist_ok=True)
    with tab.open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(out_rows[0]))
        w.writeheader()
        w.writerows(out_rows)
    shutil.copyfile(P.root / "data" / "interim" / "atoms_matched.jsonl", P.root / "data" / "interim" / "atoms.jsonl")
    print(json.dumps({k: {m: round(v[m], 3) if isinstance(v[m], float) else v[m] for m in v} for k, v in res.items()},
                     ensure_ascii=False))
    print(f"xung đột {n_conf} (đủ điều kiện {n_el}), nhóm {n_fam}, H1 {len(with_decoy)}, gỡ {n_rm}; "
          f"verdict kiểm ngữ cảnh {dict(Counter(r['verdict'] for r in conf))} -> {tab.relative_to(P.root)}, atoms.jsonl")
    return 0


if __name__ == "__main__":
    sys.exit(main())
