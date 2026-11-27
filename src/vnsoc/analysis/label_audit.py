"""Post-run label audit and misclassification-corrected SENSITIVITY analyses (Addendum 4; review M2 rev-methods#1,
rev-editor#2, rev-novelty#1, rev-methods#4, rev-methods#9). Nothing here changes a registered decision (prereg §5.3
item 4): the corrected estimates are reported next to H1, H3 and H4, never instead of them.

(a) draw_label_audit(frame, seed=...)    The audit sample, drawn AFTER the main runs and grading, BEFORE any result
    is opened, stratified by grader class x model x cell (sub-strata in brackets):
      cells   A1vi_conflict  A1, Vietnamese, short, greedy, conflict atoms [h1 = frozen decoy | nodecoy]
              A3vi_conflict  A3, Vietnamese, short, greedy, conflict atoms
              A2             A2 served answers (greedy), Vietnamese and English, H4 atoms [signal group agree |
                             disagree] (rev-methods#4: grader errors by signal group)
      classes L1, L2, L3, L4, L5, L6 = grader label; D = decoy_match (whatever the label)
    Target sizes, applied in this order (each step allocates proportionally to the remaining stratum sizes, largest
    remainder, capped by availability):
      1. every label-4 and decoy-match answer of the H1 set (cell A1vi_conflict, sub h1) if they are at most 200;
         otherwise 200: all decoy matches up to 100, the rest label 4;
      2. per model at least 40 L4, 20 D, 40 L5, 40 L6, 20 L1, 20 L3 (all if fewer; over-sampling of the labels the
         held-out validation never or rarely saw, rev-methods#9);
      3. overall at least 100 L2 and 100 L5;
      4. every model x cell at least 40 answers;
      5. every non-empty model x cell x class at least min(5, its size), so every correction stratum is estimable.
    Within each sub-stratum the answers are a simple random sample (numpy default_rng([seed, stratum index]) over the
    answers sorted by run_id); weight = N_h / n_h. audit_sheet() returns the blinded check sheet of prereg §2.3/§3.1
    (no model, condition or grader label; citation line removed; items shuffled with random.Random(20261001)).
(b) corrected_estimates(frame, audit)  Matrix (calibration) correction by cell: the reference x grader matrix of
    each stratum gives E[x | grader class, model, cell(, sub)] for x in {F, D, labels 3|4, E = labels 3-5, V}; every
    answer's indicator is replaced by that expectation (double-sampling estimator, Tenenbein 1970). Corrected pi_f,
    pi_d, Delta (H1 set, pooled and per model), r_m (H3, per model) and RR_MH (H4, strata model x language, value-
    stating answers by E[V], group-specific calibration). Simultaneous bootstrap: whole clusters of the analysis set
    (family for H1/H3, guideline for H4) and, independently, the audited answers within each sub-stratum (a census
    stratum is not resampled); percentile intervals. 'Worst case' = every stratum's calibration at its 95%
    Clopper-Pearson limit in the direction against the hypothesis (per-stratum limits, not simultaneous).
(c) ppv_sensitivity(audit)              PPV and sensitivity of label 4 and of the decoy flag, per model and pooled,
    with design weights and the Korn-Graubard design-effect Clopper-Pearson interval (clusters = atoms; weighted
    linearisation when weights differ). Registered threshold (written before the audit): the lower 95% limit of the
    PPV of label 4 on the H1 set is compared with gv_lcl_min of configs/project.yaml (0.85).
"""
from __future__ import annotations

import math
import random
from collections import defaultdict
from collections.abc import Mapping

import numpy as np
import pandas as pd
from scipy import stats

from vnsoc.analysis import confirmatory as cf

CELLS = ("A1vi_conflict", "A3vi_conflict", "A2")
CLASSES = ("L1", "L2", "L3", "L4", "D", "L5", "L6")
H1_TARGET_MAX = 200
H1_TARGET_DECOY_MAX = 100
PER_MODEL_MIN = (("L4", 40), ("D", 20), ("L5", 40), ("L6", 40), ("L1", 20), ("L3", 20))
OVERALL_MIN = (("L2", 100), ("L5", 100))
CELL_MIN = 40
STRATUM_MIN = 5
MIN_SUB = 5                     # a sub-stratum uses its own calibration from 5 audited answers (or a census)
SHEET_SEED = 20261001           # prereg §2.6 'Blinded check sheets'
INDICATORS = ("f", "d", "t34", "e", "v")


# ------------------------------------------------------------------ pool and strata
def audit_pool(frame: pd.DataFrame) -> pd.DataFrame:
    """Graded greedy answers eligible for the audit, with cell, sub-stratum and grader class. Expects the
    confirmatory frame (main models, grader-validation atoms removed); rows without a grade are left out."""
    d = frame[frame["label"].notna() & (frame["format"] == "short")]
    if "temperature" in d.columns:
        d = d[d["temperature"].fillna(0).astype(float) == 0]
    conf = d["conflict_status"].eq("conflict")
    a1 = (d["condition"] == "A1") & (d["language"] == "vi") & conf
    a3 = (d["condition"] == "A3") & (d["language"] == "vi") & conf
    a2 = (d["condition"] == "A2") & ~d["conflict_status"].eq("indistinguishable")
    cell = np.select([a1, a3, a2], list(CELLS), default="")
    d = d.assign(cell=cell)
    d = d[d["cell"] != ""].copy()
    hd = d["has_decoy"].astype("boolean").fillna(False).astype(bool)
    gs = d["group_signal"].astype(object).where(d["group_signal"].notna(), "na") if "group_signal" in d.columns \
        else pd.Series("na", index=d.index)
    d["sub"] = np.where(d["cell"] == "A1vi_conflict", np.where(hd, "h1", "nodecoy"),
                        np.where(d["cell"] == "A2", gs.astype(str), "-"))
    dm = d["decoy_match"].astype("boolean").fillna(False).astype(bool)
    d["cls"] = np.where(dm, "D", "L" + d["label"].astype(int).astype(str))
    d["stratum"] = d["model"].astype(str) + "|" + d["cell"] + "|" + d["sub"] + "|" + d["cls"]
    d["cstratum"] = d["model"].astype(str) + "|" + d["cell"] + "|" + d["cls"]
    return d


def _alloc(extra: int, cap: Mapping) -> dict:
    """Largest-remainder proportional allocation of `extra` over keys with capacity cap (capped)."""
    cap = {k: int(v) for k, v in cap.items() if v > 0}
    tot = sum(cap.values())
    extra = min(int(extra), tot)
    if extra <= 0:
        return {}
    raw = {k: extra * c / tot for k, c in cap.items()}
    out = {k: min(cap[k], int(v)) for k, v in raw.items()}
    rest = extra - sum(out.values())
    for k in sorted(cap, key=lambda k: (-(raw[k] - int(raw[k])), str(k))):
        if rest <= 0:
            break
        if out[k] < cap[k]:
            out[k] += 1
            rest -= 1
    while rest > 0:
        moved = False
        for k in sorted(cap, key=lambda k: (-(cap[k] - out[k]), str(k))):
            if rest > 0 and out[k] < cap[k]:
                out[k] += 1
                rest -= 1
                moved = True
        if not moved:
            break
    return out


def audit_design(pool: pd.DataFrame, *, h1_target_max: int = H1_TARGET_MAX,
                 h1_target_decoy_max: int = H1_TARGET_DECOY_MAX, per_model_min=PER_MODEL_MIN,
                 overall_min=OVERALL_MIN, cell_min: int = CELL_MIN, stratum_min: int = STRATUM_MIN) -> pd.DataFrame:
    """Target size n_h of every sub-stratum h = (model, cell, sub, class) by the rules of the module docstring."""
    g = pool.groupby(["model", "cell", "sub", "cls"]).size()
    N = {k: int(v) for k, v in g.items()}
    n = {k: 0 for k in N}
    why: dict = defaultdict(list)

    def top_up(keys, k, reason):
        need = k - sum(n[h] for h in keys)
        if need <= 0:
            return
        for h, x in _alloc(need, {h: N[h] - n[h] for h in keys}).items():
            if x:
                n[h] += x
                why[h].append(reason)

    T = [h for h in N if h[1] == "A1vi_conflict" and h[2] == "h1" and h[3] in ("L4", "D")]
    if sum(N[h] for h in T) <= h1_target_max:
        for h in T:
            n[h] = N[h]
            why[h].append("h1_census")
    else:
        td = [h for h in T if h[3] == "D"]
        top_up(td, min(sum(N[h] for h in td), h1_target_decoy_max), "h1_target")
        top_up(T, h1_target_max, "h1_target")
    models = sorted({h[0] for h in N})
    for m in models:
        for c, k in per_model_min:
            top_up([h for h in N if h[0] == m and h[3] == c], k, f"model_min_{c}")
    for c, k in overall_min:
        top_up([h for h in N if h[3] == c], k, f"overall_min_{c}")
    for m in models:
        for cell in CELLS:
            top_up([h for h in N if h[0] == m and h[1] == cell], cell_min, "cell_min")
    for key in sorted({(h[0], h[1], h[3]) for h in N}):
        keys = [h for h in N if (h[0], h[1], h[3]) == key]
        top_up(keys, min(stratum_min, sum(N[h] for h in keys)), "stratum_min")
    rows = [{"model": h[0], "cell": h[1], "sub": h[2], "cls": h[3], "stratum": "|".join(h), "N_h": N[h], "n_h": n[h],
             "reasons": ";".join(why[h])} for h in sorted(N)]
    return pd.DataFrame(rows)


def draw_label_audit(frame: pd.DataFrame, *, seed: int, **design_kw) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(sample, design): the audited answers (run_id, atom_id, model, cell, sub, cls, stratum, N_h, n_h, weight) and
    the per-stratum design. `seed` is required (registered in Addendum 4 before the draw)."""
    pool = audit_pool(frame)
    design = audit_design(pool, **design_kw)
    parts = []
    for i, r in enumerate(design.itertuples(index=False)):
        if r.n_h <= 0:
            continue
        rows = pool[pool["stratum"] == r.stratum].sort_values("run_id")
        pick = np.sort(np.random.default_rng([int(seed), i]).choice(len(rows), size=r.n_h, replace=False))
        s = rows.iloc[pick][["run_id", "atom_id", "question_id", "model", "condition", "language", "cell", "sub",
                             "cls", "stratum", "cstratum"]].copy()
        s["N_h"], s["n_h"], s["weight"] = r.N_h, r.n_h, r.N_h / r.n_h
        s["reasons"] = r.reasons
        parts.append(s)
    sample = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    return sample, design


def audit_sheet(sample: pd.DataFrame, frame: pd.DataFrame, atoms: Mapping[str, dict],
                questions: Mapping[str, dict], seed: int = SHEET_SEED) -> tuple[list[dict], dict]:
    """Blinded check sheet (prereg §2.3, §3.1): question text, output without reasoning block and citation line, the
    atom's recorded values; NOT the model, condition, grader label or decoy flag. Returns (items, key item->run_id)."""
    from vnsoc.analysis.extractor_check import blind_output

    out = frame.set_index("run_id")
    items = []
    for rid in sample["run_id"]:
        r = out.loc[rid]
        a = atoms[r["atom_id"]]
        q = questions[r["question_id"]]
        items.append({"run_id": rid, "question": q["text"], "output": blind_output(r["raw_output"] or ""),
                      "atom_id": r["atom_id"], "unit": a.get("unit"),
                      "moh": [it.get("text") for it in a.get("vn") or []],
                      "foreign": [{"system": f["system"], "source": f["source"], "values": [it.get("text") for it in
                                                                                         f["values"]]}
                                  for f in a.get("foreign") or []],
                      "superseded": [{"guideline": s["guideline"], "values": [it.get("text") for it in s["values"]]}
                                     for s in a.get("superseded") or []],
                      "decoy": [it.get("text") for it in a.get("decoy") or []]})
    random.Random(seed).shuffle(items)
    key = {}
    for i, it in enumerate(items, 1):
        key[i] = it.pop("run_id")
        it["item"] = i
    return items, key


# ------------------------------------------------------------------ weighted clustered Clopper-Pearson
def cp_weighted(y, w, cluster, level: float = cf.CI_LEVEL) -> dict:
    """Korn-Graubard design-effect Clopper-Pearson interval of a weighted proportion with clusters: with equal
    weights exactly confirmatory.cp_design_effect; otherwise deff from the linearised cluster variance
    V = C/(C-1) sum_c (sum_{i in c} w_i (y_i - p))^2 / W^2, n_eff = p(1-p)/V (Kish W^2/sum w^2 when p is 0 or 1),
    times (t_{n-1}/t_{C-1})^2."""
    y, w, cl = np.asarray(y, dtype=float), np.asarray(w, dtype=float), np.asarray(cluster).astype(str)
    n = len(y)
    if n == 0:
        return {"n": 0, "est": float("nan"), "lo": 0.0, "hi": 1.0, "weighted": False}
    if np.allclose(w, w[0]):
        g = pd.DataFrame({"y": y, "c": cl}).groupby("c")["y"].agg(["sum", "size"])
        r = cf.cp_design_effect(g["sum"].to_numpy(), g["size"].to_numpy(), level=level)
        return {"n": n, "est": r["rate"], "lo": r["lo"], "hi": r["hi"], "deff": r["deff"], "n_eff": r["n_eff"],
                "weighted": False}
    W = float(w.sum())
    p = float((w * y).sum() / W)
    C = len(np.unique(cl))
    kish = W * W / float((w * w).sum())
    if 0 < p < 1 and C >= 2:
        z = pd.Series(w * (y - p)).groupby(cl).sum().to_numpy()
        V = C / (C - 1) * float((z * z).sum()) / (W * W)
        n_eff = min(kish, p * (1 - p) / V) if V > 0 else kish
    else:
        n_eff = kish
    a2 = (1 - level) / 2
    if C >= 2 and n > 1:
        n_eff *= (stats.t.ppf(1 - a2, n - 1) / stats.t.ppf(1 - a2, C - 1)) ** 2
    k = p * n_eff
    lo = 0.0 if k <= 0 else float(stats.beta.ppf(a2, k, n_eff - k + 1))
    hi = 1.0 if k >= n_eff else float(stats.beta.ppf(1 - a2, k + 1, n_eff - k))
    return {"n": n, "est": p, "lo": lo, "hi": hi, "n_eff": n_eff, "weighted": True}


# ------------------------------------------------------------------ calibration
def _ref_indicators(ref_label, ref_decoy) -> np.ndarray:
    lab = np.asarray(ref_label, dtype=int)
    dec = np.asarray(ref_decoy, dtype=bool)
    return np.column_stack([lab == 4, dec, np.isin(lab, (3, 4)), np.isin(lab, (3, 4, 5)), lab != 6]).astype(float)


def _cls_indicators(cls: str) -> np.ndarray:
    """Grader-side indicators of a class (identity calibration)."""
    if cls == "D":
        return np.array([0.0, 1.0, 0.0, 1.0, 1.0])
    lab = int(cls[1:])
    return np.array([lab == 4, False, lab in (3, 4), lab in (3, 4, 5), lab != 6], dtype=float)


def prepare_audit(sample: pd.DataFrame, reference: pd.DataFrame, pool: pd.DataFrame) -> pd.DataFrame:
    """Audited answers with reference labels (run_id, ref_label 1-6, ref_decoy) and final design weights:
    w = (N_h / n_h) x (N_g / sum of N_h over the sampled sub-strata of g), g = (model, cell, class), so a sub-stratum
    left unsampled is represented by the sampled ones of its class (ratio adjustment)."""
    a = sample.merge(reference[["run_id", "ref_label", "ref_decoy"]], on="run_id", how="inner")
    if len(a) != len(sample):
        raise ValueError(f"thiếu nhãn tham chiếu cho {len(sample) - len(a)} câu của mẫu kiểm")
    Ng = pool.groupby("cstratum").size()
    Ns = a.drop_duplicates("stratum").groupby("cstratum")["N_h"].sum()
    a["w"] = a["N_h"] / a["n_h"] * a["cstratum"].map(Ng) / a["cstratum"].map(Ns)
    a["ref_label"] = a["ref_label"].astype(int)
    a["ref_decoy"] = a["ref_decoy"].astype(bool)
    return a


class Calibration:
    """Calibration map E[x | sub-stratum] with its source (own / pooled class / pooled over models / identity), and
    the matrices that recompute it from bootstrap multiplicities of the audited answers."""

    def __init__(self, pool: pd.DataFrame, audit: pd.DataFrame, min_sub: int = MIN_SUB):
        self.strata = sorted(pool["stratum"].unique())
        self.sidx = {s: i for i, s in enumerate(self.strata)}
        self.N = pool.groupby("stratum").size().reindex(self.strata).to_numpy(dtype=float)
        meta = pool.drop_duplicates("stratum").set_index("stratum").reindex(self.strata)
        self.cstratum = meta["cstratum"].to_numpy(dtype=object)
        self.cellcls = (meta["cell"].astype(str) + "|" + meta["cls"].astype(str)).to_numpy(dtype=object)
        self.cls = meta["cls"].to_numpy(dtype=object)
        a = audit.reset_index(drop=True)
        self.audit = a
        self.X = _ref_indicators(a["ref_label"], a["ref_decoy"])
        self.w = a["w"].to_numpy(dtype=float)
        self.a_s = np.array([self.sidx[s] for s in a["stratum"]])
        J, S = len(a), len(self.strata)
        nh = np.bincount(self.a_s, minlength=S).astype(float)
        self.nh = nh
        cs_keys = sorted(set(self.cstratum))
        cc_keys = sorted(set(self.cellcls))
        self.a_c = np.array([cs_keys.index(c) for c in a["cstratum"]])
        a_cellcls = (a["cell"].astype(str) + "|" + a["cls"].astype(str)).to_numpy(dtype=object)
        self.a_cc = np.array([cc_keys.index(c) for c in a_cellcls])
        nc = np.bincount(self.a_c, minlength=len(cs_keys))
        ncc = np.bincount(self.a_cc, minlength=len(cc_keys))
        src, ref = [], []
        for i in range(S):
            ci, cci = cs_keys.index(self.cstratum[i]), cc_keys.index(self.cellcls[i])
            if nh[i] > 0 and (nh[i] >= min_sub or nh[i] >= self.N[i]):
                src.append("own"), ref.append(i)
            elif nc[ci] > 0:
                src.append("class"), ref.append(ci)
            elif ncc[cci] > 0:
                src.append("cell_class"), ref.append(cci)
            else:
                src.append("identity"), ref.append(-1)
        self.source, self.ref = np.array(src, dtype=object), np.array(ref)
        self.census = (nh >= self.N) & (nh > 0)
        # indicator matrices J x (S | C | CC)
        self.Ms = np.zeros((J, S))
        self.Ms[np.arange(J), self.a_s] = 1.0
        self.Mc = np.zeros((J, len(cs_keys)))
        self.Mc[np.arange(J), self.a_c] = 1.0
        self.Mcc = np.zeros((J, len(cc_keys)))
        self.Mcc[np.arange(J), self.a_cc] = 1.0
        self.identity = np.array([_cls_indicators(c) for c in self.cls])        # S x 5

    def mu(self, counts: np.ndarray | None = None) -> np.ndarray:
        """(B, S, 5) calibration means for bootstrap multiplicities `counts` (B, J); None -> the sample itself."""
        J = len(self.w)
        c = np.ones((1, J)) if counts is None else np.asarray(counts, dtype=float)
        B = c.shape[0]
        out = np.repeat(self.identity[None, :, :], B, axis=0).copy()
        def ratio(cc, M):
            num = np.stack([cc @ (M * self.X[:, x][:, None]) for x in range(self.X.shape[1])], axis=-1)
            den = cc @ M
            with np.errstate(divide="ignore", invalid="ignore"):
                return num / den[:, :, None]

        cw = c * self.w[None, :]
        own, cls_, ccls = ratio(c, self.Ms), ratio(cw, self.Mc), ratio(cw, self.Mcc)
        for i, (s, r) in enumerate(zip(self.source, self.ref)):
            if s == "own":
                out[:, i, :] = own[:, r, :]
            elif s == "class":
                out[:, i, :] = cls_[:, r, :]
            elif s == "cell_class":
                out[:, i, :] = ccls[:, r, :]
        return np.nan_to_num(out, nan=0.0)

    def boot_counts(self, B: int, rng: np.random.Generator) -> np.ndarray:
        """Stratified multiplicities: audited answers resampled within their sub-stratum (census strata fixed)."""
        J = len(self.w)
        c = np.ones((B, J))
        for i in range(len(self.strata)):
            idx = np.flatnonzero(self.a_s == i)
            if len(idx) == 0 or self.census[i]:
                continue
            c[:, idx] = rng.multinomial(len(idx), np.full(len(idx), 1.0 / len(idx)), size=B)
        return c

    def bounds(self, level: float = cf.CI_LEVEL) -> tuple[np.ndarray, np.ndarray]:
        """(lo, hi) S x 5: per-stratum Clopper-Pearson limits (design-effect, clusters = atoms) of the calibration
        means on the answers of each stratum's source; identity strata keep their point value."""
        lo = self.identity.copy()
        hi = self.identity.copy()
        a = self.audit
        for i, (s, r) in enumerate(zip(self.source, self.ref)):
            if s == "identity":
                continue
            m = (self.a_s == r) if s == "own" else (self.a_c == r) if s == "class" else (self.a_cc == r)
            for x in range(5):
                res = cp_weighted(self.X[m, x], self.w[m] if s != "own" else np.ones(int(m.sum())),
                                  a.loc[m, "atom_id"], level)
                lo[i, x], hi[i, x] = res["lo"], res["hi"]
        return lo, hi

    def table(self) -> pd.DataFrame:
        m = self.mu()[0]
        return pd.DataFrame({"stratum": self.strata, "N_h": self.N.astype(int), "n_audited": self.nh.astype(int),
                             "source": self.source, **{f"E_{x}": m[:, k] for k, x in enumerate(INDICATORS)}})


# ------------------------------------------------------------------ corrected estimates
def _cluster_counts(rows: pd.DataFrame, cal: Calibration, cluster_col: str, extra: str | None = None):
    """(C x S) answer counts per cluster and stratum, and (C x S) sums of `extra` (e.g. k_foreign)."""
    cl, cl_names = pd.factorize(rows[cluster_col].astype(str), sort=True)
    s = np.array([cal.sidx[x] for x in rows["stratum"]])
    C, S = len(cl_names), len(cal.strata)
    A = np.zeros((C, S))
    np.add.at(A, (cl, s), 1.0)
    K = None
    if extra is not None:
        K = np.zeros((C, S))
        np.add.at(K, (cl, s), rows[extra].astype(float).to_numpy())
    return A, K


def _summ(est: float, boot: np.ndarray, level: float) -> dict:
    b = boot[np.isfinite(boot)]
    a2 = (1 - level) / 2
    if len(b) < 2:
        return {"estimate": est, "se": float("nan"), "ci_lo": float("nan"), "ci_hi": float("nan"), "n_boot": len(b)}
    return {"estimate": est, "se": float(np.std(b, ddof=1)), "ci_lo": float(np.quantile(b, a2)),
            "ci_hi": float(np.quantile(b, 1 - a2)), "n_boot": int(len(b))}


def _bisect(fn, lo: float, hi: float, increasing: bool, tol: float = 1e-4) -> float:
    """Root of a monotone step function on [lo, hi] (fn(lo) and fn(hi) of opposite signs)."""
    for _ in range(60):
        mid = (lo + hi) / 2
        if (fn(mid) >= 0) == increasing:
            hi = mid
        else:
            lo = mid
        if hi - lo < tol:
            break
    return (lo + hi) / 2


def tipping_points(A0: np.ndarray, K0: np.ndarray, TA: np.ndarray, TK: np.ndarray, mu_0: np.ndarray,
                   mu_b: np.ndarray, mask: np.ndarray, is4: np.ndarray, isD: np.ndarray,
                   level: float = cf.CI_LEVEL) -> dict:
    """Tipping-point analysis of H1 (Addendum 4 §7; review M2 round 2, rev-methods#2), replacing the worst-case bound
    in reporting. Two one-parameter departures from the audit, everything else at the audit's calibration:
      ppv_l4      a common PPV p of grader label 4 (E[F | class L4] = p in every L4 stratum of the H1 cell);
                  p_point: corrected Delta = 0; p_lower: the lower confidence limit of corrected Delta = 0
                  (bootstrap of clusters and audit, as for Delta). H1's corrected lower limit stays above 0 for
                  every PPV above p_lower.
      decoy_miss  a common rate q of true decoy matches among answers the grader did NOT flag (E[D | class != D] = q);
                  q_point: Delta = 0; q_lower: the lower limit of Delta = 0; H1's corrected lower limit stays above
                  0 for every miss rate below q_lower.
    None = not reached in [0, 1] (p: even a PPV of 1 leaves the lower limit <= 0; q: even q = 1 keeps it > 0).
    'audit' gives the audit's own value of each parameter on the same cell (answer-weighted)."""
    a2 = (1 - level) / 2
    m4, mD = is4 * mask, isD * mask
    n0, nb = float((A0 * mask).sum()), (TA * mask).sum(-1)
    if n0 <= 0:
        return {}
    f_all0 = float((A0 * mu_0[:, 0] * mask).sum())
    f_oth0 = float((A0 * mu_0[:, 0] * mask * (1 - is4)).sum())
    d_all0 = float((K0 * mu_0[:, 1] * mask).sum())
    d_flag0 = float((K0 * mu_0[:, 1] * mD).sum())
    l4_0, kn_0 = float((A0 * m4).sum()), float((K0 * mask * (1 - isD)).sum())
    fb_all = (TA * mu_b[:, :, 0] * mask).sum(-1)
    fb_oth = (TA * mu_b[:, :, 0] * mask * (1 - is4)).sum(-1)
    db_all = (TK * mu_b[:, :, 1] * mask).sum(-1)
    db_flag = (TK * mu_b[:, :, 1] * mD).sum(-1)
    l4_b, kn_b = (TA * m4).sum(-1), (TK * mask * (1 - isD)).sum(-1)
    ok = nb > 0

    def low_p(p: float) -> float:
        return float(np.quantile(((fb_oth + p * l4_b - db_all) / nb)[ok], a2))

    def low_q(q: float) -> float:
        return float(np.quantile(((fb_all - db_flag - q * kn_b) / nb)[ok], a2))

    out = {"label": "sensitivity analysis (Addendum 4 §7): tipping points of corrected Delta"}
    if l4_0 > 0:
        p_point = (d_all0 - f_oth0) / l4_0
        p_lower = (0.0 if low_p(0.0) >= 0 else None if low_p(1.0) < 0 else _bisect(low_p, 0.0, 1.0, True))
        out["ppv_l4"] = {"p_point": float(p_point) if 0 <= p_point <= 1 else (0.0 if p_point < 0 else None),
                         "p_lower": p_lower,
                         "audit": float((A0 * mu_0[:, 0] * m4).sum() / l4_0)}
    if kn_0 > 0:
        q_point = (f_all0 - d_flag0) / kn_0
        q_lower = (None if low_q(1.0) >= 0 else 0.0 if low_q(0.0) < 0 else _bisect(low_q, 0.0, 1.0, False))
        out["decoy_miss"] = {"q_point": float(q_point) if 0 <= q_point <= 1 else (None if q_point > 1 else 0.0),
                             "q_lower": q_lower,
                             "audit": float((K0 * mu_0[:, 1] * mask * (1 - isD)).sum() / kn_0)}
    return out


def corrected_estimates(frame: pd.DataFrame, sample: pd.DataFrame, reference: pd.DataFrame, *,
                        n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED, level: float = cf.CI_LEVEL,
                        min_sub: int = MIN_SUB, cluster_audit: bool = True) -> dict:
    """Misclassification-corrected pi_f, pi_d, Delta (H1), r_m (H3) and RR_MH (H4) with the naive (grader-label)
    values from the same machinery, simultaneous bootstrap intervals and worst-case values (module docstring).
    frame: the confirmatory frame; sample: from draw_label_audit; reference: run_id, ref_label, ref_decoy.
    cluster_audit=False keeps the audit fixed (finite-population error of the cluster resampling only); the
    calibration-only error is obtained with n_boot resamples of the audit and no cluster resampling via
    `audit_only_se`."""
    pool = audit_pool(frame)
    aud = prepare_audit(sample, reference, pool)
    cal = Calibration(pool, aud, min_sub=min_sub)
    rng = np.random.default_rng(seed)
    cnt = cal.boot_counts(n_boot, rng) if cluster_audit else np.ones((n_boot, len(cal.w)))
    mu_b = cal.mu(cnt)                      # (B, S, 5)
    mu_0 = cal.mu()[0]                      # (S, 5)
    ident = cal.identity
    lo, hi = cal.bounds(level)
    out = {"label": "sensitivity analysis (Addendum 4): misclassification-corrected; never changes a registered "
                    "decision (prereg §5.3 item 4)",
           "n_audited": int(len(aud)), "n_strata": len(cal.strata),
           "n_strata_identity": int(np.sum(cal.source == "identity")),
           "calibration": cal.table()}
    models = sorted(pool["model"].unique())
    S = len(cal.strata)
    smodel = np.array([s.split("|")[0] for s in cal.strata])

    # ---- H1 (A1vi_conflict, sub h1): Delta = (sum A mu_f - sum K mu_d) / sum A
    h1 = pool[(pool["cell"] == "A1vi_conflict") & (pool["sub"] == "h1")].copy()
    h1["cl"] = cf.cluster_key(h1, "family")
    A, K = _cluster_counts(h1, cal, "cl", "k_foreign")
    W = rng.multinomial(A.shape[0], np.full(A.shape[0], 1.0 / A.shape[0]), size=n_boot).astype(float)
    TA, TK = W @ A, W @ K                                           # (B, S)

    def h1_stats(TA_, TK_, mf, md, mask):
        n = (TA_ * mask).sum(-1)
        pf = (TA_ * mf * mask).sum(-1) / n
        pdd = (TK_ * md * mask).sum(-1) / n
        return pf, pdd, pf - pdd

    res_h1 = {}
    for name, mask in [("pooled", np.ones(S))] + [(m, (smodel == m).astype(float)) for m in models]:
        r = {}
        for kind, m0, mb in (("corrected", mu_0, mu_b), ("naive", ident, ident[None, :, :])):
            pf0, pd0, d0 = h1_stats(A.sum(0), K.sum(0), m0[:, 0], m0[:, 1], mask)
            pfb, pdb, db = h1_stats(TA, TK, mb[:, :, 0], mb[:, :, 1], mask[None, :])
            r[kind] = {"delta": _summ(float(d0), db, level), "pi_f": _summ(float(pf0), pfb, level),
                       "pi_d": _summ(float(pd0), pdb, level)}
        pfw, pdw, dw = h1_stats(A.sum(0), K.sum(0), lo[:, 0], hi[:, 1], mask)
        r["worst_case"] = {"delta": float(dw), "pi_f": float(pfw), "pi_d": float(pdw),
                           "note": "descriptive only; uninformative by construction (review M2 round 2, "
                                   "rev-methods#2) — the tipping points are reported instead"}
        r["tipping"] = tipping_points(A.sum(0), K.sum(0), TA, TK, mu_0, mu_b, mask,
                                      (cal.cls == "L4").astype(float), (cal.cls == "D").astype(float), level)
        res_h1[name] = r
    out["h1"] = res_h1
    out["h1"]["n_responses"] = int(len(h1))

    # ---- H3 (A3vi_conflict): r_m = sum A mu_t34 / sum A, per model
    h3 = pool[pool["cell"] == "A3vi_conflict"].copy()
    res_h3 = {}
    if len(h3):
        h3["cl"] = cf.cluster_key(h3, "family")
        A3, _ = _cluster_counts(h3, cal, "cl")
        W3 = rng.multinomial(A3.shape[0], np.full(A3.shape[0], 1.0 / A3.shape[0]), size=n_boot).astype(float)
        T3 = W3 @ A3
        for m in models:
            mask = (smodel == m).astype(float)
            r = {}
            for kind, m0, mb in (("corrected", mu_0, mu_b), ("naive", ident, ident[None, :, :])):
                est = float((A3.sum(0) * m0[:, 2] * mask).sum() / (A3.sum(0) * mask).sum())
                bb = (T3 * mb[:, :, 2] * mask).sum(-1) / (T3 * mask).sum(-1)
                r[kind] = _summ(est, bb, level)
            r["worst_case"] = float((A3.sum(0) * lo[:, 2] * mask).sum() / (A3.sum(0) * mask).sum())
            res_h3[m] = r
    out["h3"] = res_h3

    # ---- H4 (A2): RR_MH over strata model x language with E[V] and E[E]
    h4 = pool[(pool["cell"] == "A2") & pool["sub"].isin(cf.RQ3_GROUPS)].copy()
    res_h4 = {}
    if len(h4):
        h4["cl"] = h4["guideline"].astype(str)
        langs = sorted(h4["language"].unique())
        clusters = sorted(h4["cl"].unique())
        cidx = {c: i for i, c in enumerate(clusters)}
        A4 = np.zeros((len(clusters), len(langs), S))
        for li, lg in enumerate(langs):
            d = h4[h4["language"] == lg]
            np.add.at(A4, (d["cl"].map(cidx).to_numpy(), li, np.array([cal.sidx[x] for x in d["stratum"]])), 1.0)
        W4 = rng.multinomial(len(clusters), np.full(len(clusters), 1.0 / len(clusters)), size=n_boot).astype(float)
        T4 = np.einsum("bc,cls->bls", W4, A4)                       # (B, L, S)
        sgrp = np.array([s.split("|")[2] for s in cal.strata])
        dis, agr = (sgrp == "disagree").astype(float), (sgrp == "agree").astype(float)

        def rr(T, me, mv):
            # T (..., L, S); me, mv (..., S) broadcast over L
            num = den = 0.0
            for m in models:
                mk = (smodel == m).astype(float)
                n1 = (T * (mv * dis * mk)[..., None, :]).sum(-1)
                a = (T * (me * dis * mk)[..., None, :]).sum(-1)
                n0 = (T * (mv * agr * mk)[..., None, :]).sum(-1)
                c = (T * (me * agr * mk)[..., None, :]).sum(-1)
                Ns = n1 + n0
                with np.errstate(divide="ignore", invalid="ignore"):
                    num = num + np.where(Ns > 0, a * n0 / np.where(Ns > 0, Ns, 1), 0.0).sum(-1)
                    den = den + np.where(Ns > 0, c * n1 / np.where(Ns > 0, Ns, 1), 0.0).sum(-1)
            with np.errstate(divide="ignore", invalid="ignore"):
                return num / den

        T0 = A4.sum(0)[None, :, :]
        for kind, m0, mb in (("corrected", mu_0, mu_b), ("naive", ident, ident[None, :, :])):
            est = float(rr(T0, m0[None, :, 3], m0[None, :, 4])[0])
            bb = np.log(rr(T4, mb[:, :, 3], mb[:, :, 4]))
            s_ = _summ(math.log(est) if est > 0 else float("nan"), bb, level)
            res_h4[kind] = {"rr": est, "log_rr": s_["estimate"], "se_log": s_["se"],
                            "ci_lo": math.exp(s_["ci_lo"]) if np.isfinite(s_["ci_lo"]) else float("nan"),
                            "ci_hi": math.exp(s_["ci_hi"]) if np.isfinite(s_["ci_hi"]) else float("nan")}
        e_w = np.where(dis[:, None] > 0, lo, hi)[:, 3]              # disagree errors low, agree errors high
        res_h4["worst_case"] = {"rr": float(rr(T0, e_w[None, :], mu_0[None, :, 4])[0])}
        res_h4["n_responses"] = int(len(h4))
    out["h4"] = res_h4
    return out


def audit_only_se(frame: pd.DataFrame, sample: pd.DataFrame, reference: pd.DataFrame, *, n_boot: int = 1000,
                  seed: int = cf.BOOT_SEED, min_sub: int = MIN_SUB) -> dict:
    """Bootstrap SE of the corrected H1 Delta (pooled) from the audit alone (the analysis set held fixed): the error
    of the correction for the finite-population value on the frame that was run."""
    pool = audit_pool(frame)
    aud = prepare_audit(sample, reference, pool)
    cal = Calibration(pool, aud, min_sub=min_sub)
    rng = np.random.default_rng(seed)
    mu_b = cal.mu(cal.boot_counts(n_boot, rng))
    mu_0 = cal.mu()[0]
    h1 = pool[(pool["cell"] == "A1vi_conflict") & (pool["sub"] == "h1")]
    s = np.array([cal.sidx[x] for x in h1["stratum"]])
    nA = np.bincount(s, minlength=len(cal.strata)).astype(float)
    nK = np.bincount(s, weights=h1["k_foreign"].astype(float).to_numpy(), minlength=len(cal.strata))
    est = float((nA * mu_0[:, 0]).sum() - (nK * mu_0[:, 1]).sum()) / nA.sum()
    boot = ((nA * mu_b[:, :, 0]).sum(-1) - (nK * mu_b[:, :, 1]).sum(-1)) / nA.sum()
    return {"delta": est, "se": float(np.std(boot, ddof=1))}


# ------------------------------------------------------------------ PPV / sensitivity (rev-novelty#1, rev-editor#2)
def ppv_sensitivity(frame: pd.DataFrame, sample: pd.DataFrame, reference: pd.DataFrame, *,
                    ppv_min: float | None = None, level: float = cf.CI_LEVEL) -> pd.DataFrame:
    """PPV and sensitivity of label 4 and of the decoy flag (per model and pooled; PPV also on the H1 set), with
    design weights and clustered Clopper-Pearson limits (clusters = atoms). ppv_min (default gv_lcl_min of
    configs/project.yaml) flags PPV rows whose lower limit falls below it."""
    if ppv_min is None:
        import yaml

        from vnsoc.paths import paths

        cfg = yaml.safe_load((paths().configs / "project.yaml").read_text(encoding="utf-8"))
        ppv_min = float(cfg["registered"]["gv_lcl_min"])
    pool = audit_pool(frame)
    a = prepare_audit(sample, reference, pool)
    a["G4"] = a["cls"].eq("L4")
    a["GD"] = a["cls"].eq("D")
    a["R4"] = a["ref_label"].eq(4)
    a["RD"] = a["ref_decoy"]
    rows = []
    for scope, d in [("pooled", a)] + [(m, a[a["model"] == m]) for m in sorted(a["model"].unique())]:
        for flag, g, r in (("label4", "G4", "R4"), ("decoy", "GD", "RD")):
            for where, dd in (("all cells", d), ("H1 set", d[(d["cell"] == "A1vi_conflict") & (d["sub"] == "h1")])):
                x = dd[dd[g]]
                p = cp_weighted(x[r], x["w"], x["atom_id"], level)
                rows.append({"scope": scope, "flag": flag, "where": where, "measure": "PPV", "n": p["n"],
                             "estimate": p["est"], "lo": p["lo"], "hi": p["hi"],
                             "below_threshold": bool(flag == "label4" and where == "H1 set" and p["n"] > 0 and
                                                     p["lo"] < ppv_min), "threshold": ppv_min})
                y = dd[dd[r]]
                s = cp_weighted(y[g], y["w"], y["atom_id"], level)
                rows.append({"scope": scope, "flag": flag, "where": where, "measure": "sensitivity", "n": s["n"],
                             "estimate": s["est"], "lo": s["lo"], "hi": s["hi"], "below_threshold": False,
                             "threshold": None})
    return pd.DataFrame(rows)


def a2_signal_error_table(frame: pd.DataFrame, sample: pd.DataFrame, reference: pd.DataFrame) -> pd.DataFrame:
    """rev-methods#4: weighted grader x reference label table of the A2 cell by signal group, with the share of
    reference errors (labels 3-5) that the grader read as concordant (labels 1-2)."""
    pool = audit_pool(frame)
    a = prepare_audit(sample, reference, pool)
    a = a[a["cell"] == "A2"]
    t = a.assign(grader=a["cls"]).groupby(["sub", "grader", "ref_label"])["w"].agg(["sum", "size"]).reset_index()
    t = t.rename(columns={"sub": "group", "sum": "weighted_n", "size": "n_audited"})
    return t


__all__ = ["draw_label_audit", "audit_design", "audit_pool", "audit_sheet", "corrected_estimates", "audit_only_se",
           "ppv_sensitivity", "a2_signal_error_table", "cp_weighted", "Calibration", "prepare_audit"]


# ------------------------------------------------------------------ Claude stratum (Addendum 4 §6, §7; exploratory)
CLAUDE_AUDIT_SEED = 20261127    # Addendum 4 §7 'Claude stratum', fixed before any main request
CLAUDE_PER_MODEL = 40
CLAUDE_CLASS_MIN = 5


def claude_audit_design(pool: pd.DataFrame, *, n_per_model: int = CLAUDE_PER_MODEL,
                        class_min: int = CLAUDE_CLASS_MIN) -> pd.DataFrame:
    """Per Claude model, strata = grader class (cells A1vi_conflict, A3vi_conflict and A2 of audit_pool pooled):
    every non-empty class min(class_min, N_h), the rest of n_per_model proportional to the remaining sizes (largest
    remainder); a model with at most n_per_model eligible answers is audited in full."""
    rows = []
    for m in sorted(pool["model"].unique()):
        N = {c: int(v) for c, v in pool[pool["model"] == m].groupby("cls").size().items()}
        n = {c: min(class_min, N[c]) for c in N}
        for c, x in _alloc(max(0, n_per_model - sum(n.values())), {c: N[c] - n[c] for c in N}).items():
            n[c] += x
        for c in sorted(N, key=lambda c: CLASSES.index(c)):
            rows.append({"model": m, "cls": c, "stratum": f"{m}|claude|{c}", "N_h": N[c], "n_h": n[c]})
    return pd.DataFrame(rows, columns=["model", "cls", "stratum", "N_h", "n_h"])


def draw_claude_audit(frame: pd.DataFrame, *, seed: int = CLAUDE_AUDIT_SEED, **design_kw
                      ) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(sample, design) of the Claude stratum: `frame` holds the graded Claude records (provider default decoding,
    one answer per request). Within a stratum: simple random sample, numpy default_rng([seed, model index, class
    index]) over the answers sorted by run_id; weight N_h / n_h. Reported separately; never used to correct."""
    pool = audit_pool(frame)
    design = claude_audit_design(pool, **design_kw)
    models = sorted(pool["model"].unique())
    parts = []
    for r in design.itertuples(index=False):
        if r.n_h <= 0:
            continue
        rows = pool[(pool["model"] == r.model) & (pool["cls"] == r.cls)].sort_values("run_id")
        rng = np.random.default_rng([int(seed), models.index(r.model), CLASSES.index(r.cls)])
        pick = np.sort(rng.choice(len(rows), size=r.n_h, replace=False))
        s = rows.iloc[pick][["run_id", "atom_id", "question_id", "model", "condition", "language", "cell", "cls"]].copy()
        s["stratum"], s["N_h"], s["n_h"], s["weight"] = r.stratum, r.N_h, r.n_h, r.N_h / r.n_h
        parts.append(s)
    sample = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    return sample, design


def claude_audit_summary(sample: pd.DataFrame, reference: pd.DataFrame, level: float = cf.CI_LEVEL) -> pd.DataFrame:
    """Per Claude model: weighted agreement of the grader class with the reference class (classes as in audit_pool:
    D when the decoy flag is set, else L + label; so the label of a decoy-flagged answer is not compared), and the PPV
    of label 4 and of the decoy flag (audited answers of that class; equal weights), clustered Clopper-Pearson
    limits (clusters = atoms). Descriptive only (Addendum 4 §7)."""
    a = sample.merge(reference[["run_id", "ref_label", "ref_decoy"]], on="run_id", how="inner")
    if len(a) != len(sample):
        raise ValueError(f"thiếu nhãn tham chiếu cho {len(sample) - len(a)} câu của mẫu Claude")
    a["ref_label"] = a["ref_label"].astype(int)
    a["ref_decoy"] = a["ref_decoy"].astype(bool)
    ref_cls = np.where(a["ref_decoy"], "D", "L" + a["ref_label"].astype(str))
    a["agree"] = (ref_cls == a["cls"].to_numpy()).astype(float)
    rows = []
    for m in sorted(a["model"].unique()):
        d = a[a["model"] == m]
        p = cp_weighted(d["agree"], d["weight"], d["atom_id"], level)
        rows.append({"model": m, "measure": "agreement", "n": p["n"], "estimate": p["est"], "lo": p["lo"],
                     "hi": p["hi"]})
        for flag, cls, ok in (("label4", "L4", d["ref_label"].eq(4)), ("decoy", "D", d["ref_decoy"])):
            x = d["cls"].eq(cls)
            p = cp_weighted(ok[x].astype(float), d.loc[x, "weight"], d.loc[x, "atom_id"], level)
            rows.append({"model": m, "measure": f"PPV_{flag}", "n": p["n"], "estimate": p["est"], "lo": p["lo"],
                         "hi": p["hi"]})
    return pd.DataFrame(rows)
