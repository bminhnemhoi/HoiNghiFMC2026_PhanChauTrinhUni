"""T5.4, the registered exploratory quantization check (registration §5.6 item 6; Addendum 4): qwen3_8b at Q8_0 against
its registered Q4_K_M weights on 300 short-answer questions. Fixed before the runs (D100, configs/quant_check.yaml); the
cluster of atoms without a conflict family was corrected after the outputs were graded (D104).

sample    per condition (A1, A3), the requests of each language are sorted by request_id and shuffled with one
          random.Random(seed); 75 Vietnamese and 75 English questions are taken alternately.
compare   on questions graded in both arms: share with the same label, and the difference in pi_f (share of label 4
          among answers on conflict atoms), paired, bootstrapped over clusters (BCa): the conflict family or, for an atom
          without one, its guideline (confirmatory.cluster_key).
The same pair of estimates is given for q8 and q4 on the laptop (quantization only), q8 and the registered run
(quantization and hardware) and q4 and the registered run (hardware only).
"""
from __future__ import annotations

import random
from collections.abc import Iterable, Mapping, Sequence

import pandas as pd

from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis.addendum5 import paired_diff_ci, share_ci

LANGS = ("vi", "en")
PAIRS = {"q8_q4": ("q8", "q4"), "q8_registered": ("q8", "registered"), "q4_registered": ("q4", "registered")}


def sample(index: Iterable[Mapping], exclude_atoms: Iterable[str], *, model_key: str, conditions: Sequence[str],
           per_condition: int, seed: int) -> list[str]:
    """request_ids of the check, in run order."""
    out, rng, skip = [], random.Random(seed), set(exclude_atoms)
    pool = [r for r in index if r["model_key"] == model_key and r["format"] == "short" and r["sample_idx"] == 0
            and r["atom_id"] not in skip]
    for cond in conditions:
        by = {}
        for lang in LANGS:
            by[lang] = sorted(r["request_id"] for r in pool if r["condition"] == cond and r["language"] == lang)
            rng.shuffle(by[lang])
        n = per_condition // len(LANGS)
        if min(len(v) for v in by.values()) < n:
            raise ValueError(f"{cond}: không đủ câu hỏi")
        out += [by[lang][i] for i in range(n) for lang in LANGS]
    return out


def compare(a: pd.DataFrame, b: pd.DataFrame, *, n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED) -> dict:
    """a against b: frames with run_id, label, conflict_family, guideline, conflict (bool); one row per question."""
    m = a.assign(cluster=cf.cluster_key(a))[["run_id", "label", "conflict", "cluster"]].merge(b[["run_id", "label"]], on="run_id",
                                                                    suffixes=("_a", "_b"), validate="one_to_one")
    lost = int(m[["label_a", "label_b"]].isna().any(axis=1).sum())
    m = m.dropna(subset=["label_a", "label_b"])
    same, kw = m["label_a"].eq(m["label_b"]).astype(float), dict(B=n_boot, seed=seed)
    c = m[m["conflict"]]
    one = [1.0] * len(c)
    agree = share_ci(m["cluster"], same, [1.0] * len(m), **kw)
    if agree["n"] != len(m):
        raise ValueError(f"tỉ lệ cùng nhãn chỉ tính trên {agree['n']}/{len(m)} câu")
    return {"n": int(len(m)), "n_lost": lost, "n_conflict": int(len(c)), "n_same": int(same.sum()), "agree": agree,
            "pi_f_a": float(c["label_a"].eq(4).mean()), "pi_f_b": float(c["label_b"].eq(4).mean()),
            "diff": paired_diff_ci(c["cluster"], c["label_a"].eq(4), one, c["label_b"].eq(4), one, **kw)}


def results(frames: Mapping[str, pd.DataFrame], **kw) -> dict:
    return {name: compare(frames[x], frames[y], **kw) for name, (x, y) in PAIRS.items()}
