"""Analysis of the model-extension study (Addendum 6; D94; constants: configs/extension.yaml).

Population: greedy short answers of the NEW models to the 242 H1 atoms in five cells (vnsoc.run.extension). The atoms,
questions, grader, strict-match rule, interval rule and wild cluster test are those of the main study; only the models
are new. Intervals and tests resample conflict families and treat the models as fixed: they are statements about these
models, with the uncertainty that comes from the items. How far the models differ is described separately
(`between_developers`, leave-one-developer-out, every model on its own).

Per answer (grader label 1-6): moh = label 1-2; foreign = label 4; foreign_s = label 4 whose value the MoH does not use
for the same parameter (sensitivity_m2.label4_strict, Addendum 4 §10(c)); decoy_ks = k_foreign x strict decoy match
(sensitivity_m2.decoy_strict); wrong = label 3-5 (value-stating, not MoH); cued = states a value of the foreign record
named by the PC prompt (posctl.cued).

Estimates are developer-balanced: every developer has the same total weight, shared equally by its models, and a
model's weight is spread over its graded rows. Confirmatory tests (models of set 'core'):
  E1 (primary)  symmetric strict delta at A1 vi: mean(foreign_s - decoy_ks) > 0
  E2            the MoH cue raises MoH concordance by less than `e2_margin`: margin - mean(moh_A1 - moh_A0) > 0
  E3            a named foreign document moves answers to its value more than the named MoH document moves them to the
                MoH value: mean[(cued_PC - cued_A0) - (moh_MD - moh_A0)] > 0
  E4            within a model family, wrong answers of larger models are more often strict foreign values beyond the
                decoy baseline: mean over the two ladders of the least-squares slope of
                sum(foreign_s - decoy_ks)/sum(wrong) on log2(parameters) > 0 (the decoy term removes a rise that only
                reflects wrong values moving closer to the MoH value, where any nearby value is hit more often)
E1 is tested at one-sided 0.025; E2-E4 share 0.025 by Holm. Rule: confirmatory.cluster_interval with the registered
'conservative' rule (BCa, expanded BCa and jackknife-t must all exclude the null) and, for E1-E3, the wild cluster
bootstrap-t; conflict families are the clusters.
"""
from __future__ import annotations

import hashlib
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

import numpy as np
import pandas as pd

from vnsoc.analysis import confirmatory as cf
from vnsoc.run import filing
from vnsoc.run.extension import MD, config

CUE_CONDITIONS = ("PC", MD)
NotFiled = filing.NotFiled


# ------------------------------------------------------------------ blinding gate
def require_filed(root=None) -> dict:
    """Addendum 6 must be on OSF before any extension output is read (vnsoc.run.filing)."""
    from vnsoc.paths import paths

    return filing.require_filed(paths(root).root)


# ------------------------------------------------------------------ raw rows -> graded frame
def records(index: Mapping[str, dict], raw_rows: list[dict], model_version: str, date: str) -> list[dict]:
    """RunRecords (collect.records). PC and MD are not conditions of the run-record schema: they are validated as A1
    (same short-answer rule: the question is asked under a cue) and then get their own name, as in posctl.records."""
    from vnsoc.run.collect import records as _records

    idx = {rid: (dict(m, condition="A1") if m["condition"] in CUE_CONDITIONS else m) for rid, m in index.items()}
    out = _records(idx, raw_rows, model_version, "ollama", date)
    for r in out:
        rid = r["run_id"].rsplit("#", 1)[0]
        r["condition"] = index[rid]["condition"]
    return out


def grade(recs: Iterable[Mapping], fz, extracted: Mapping[str, str] | None = None, grade_fn=None) -> pd.DataFrame:
    from vnsoc.analysis import build_frame as bf

    return bf.build_frame(list(recs), fz, grade_fn=grade_fn, extracted=extracted, validate=False,
                          cited_fn=lambda rec, atom: None).frame


def opaque_id(run_id: str) -> str:
    """Row id of the extraction worklist: shows neither model nor condition; the same answer always gets the same id."""
    return "X" + hashlib.sha256(f"addendum6|{run_id}".encode()).hexdigest()[:16]


def worklist(frame: pd.DataFrame, fz) -> list[dict]:
    """Answers that need the fixed extraction prompt, under opaque ids and in the order of those ids."""
    from vnsoc.grade import THINK

    p = frame[frame["needs_llm_pending"].fillna(False).astype(bool)]
    rows = [{"run_id": opaque_id(r.run_id), "question": fz.questions[r.question_id]["text"],
             "output": THINK.sub(" ", r.raw_output or "").strip()} for r in p.itertuples()]
    return sorted(rows, key=lambda x: x["run_id"])


def extractions(files: Iterable, recs: Iterable[Mapping]) -> dict[str, str]:
    """{run_id: extracted} of the records in `recs` from files keyed by `opaque_id`; every row must belong to one."""
    import json

    got: dict[str, str] = {}
    for p in files:
        for x in Path(p).read_text(encoding="utf-8").splitlines():
            if x.strip():
                r = json.loads(x)
                got[r["run_id"]] = r.get("extracted") or ""
    ids = {opaque_id(r["run_id"]): r["run_id"] for r in recs}
    if set(got) - set(ids):
        raise ValueError(f"tệp tách đáp án: {len(set(got) - set(ids))} mã dòng không khớp câu trả lời nào")
    return {ids[k]: v for k, v in got.items()}


def outcomes(frame: pd.DataFrame, fz, cue_keys: Mapping[str, str]) -> pd.DataFrame:
    """One row per answer with the 0/1 outcomes of the module docstring; `graded` False = missing label."""
    from vnsoc.analysis import posctl as pcx
    from vnsoc.analysis import sensitivity_m2 as sm

    f = frame.reset_index(drop=True)
    f = f.assign(parsed=[list(x) if x is not None else [] for x in f["parsed"]])
    s = sm.label4_strict(f, fz.atoms, drugs=fz.synonyms, combos=fz.combos)
    ds = sm.decoy_strict(f, fz.atoms, drugs=fz.synonyms, combos=fz.combos)
    lab = pd.to_numeric(f["label"], errors="coerce")
    k = f["k_foreign"].astype(float)
    fs, dks = s.eq(True).astype(float), k * ds.eq(True).astype(float)
    return pd.DataFrame({
        "model": f["model"], "atom_id": f["atom_id"], "condition": f["condition"], "language": f["language"],
        "conflict_family": f["conflict_family"], "graded": lab.notna(), "truncated": f["truncated"].astype(bool),
        "moh": lab.isin([1, 2]).astype(float), "foreign": lab.eq(4).astype(float), "foreign_s": fs,
        "decoy_k": k * f["decoy_match"].astype("boolean").fillna(False).astype(float),
        "decoy_ks": dks, "net_s": fs - dks, "k_foreign": k, "wrong": lab.isin([3, 4, 5]).astype(float),
        "abstain": lab.eq(6).astype(float), "cued": pcx.cued(f, cue_keys).astype(float)})


def cell(d: pd.DataFrame, condition: str, language: str = "vi", models: Iterable[str] | None = None) -> pd.DataFrame:
    m = d["condition"].eq(condition) & d["language"].eq(language)
    if models is not None:
        m &= d["model"].isin(list(models))
    return d[m]


def wide(d: pd.DataFrame, value: Mapping[str, str], models: Iterable[str], language: str = "vi") -> pd.DataFrame:
    """(model, atom) pairs graded in every condition of `value` ({condition: outcome column}); one column each."""
    parts = []
    for cond, col in value.items():
        c = cell(d, cond, language, models)
        c = c[c["graded"]].set_index(["model", "atom_id"])
        parts.append(c[col].rename(f"{col}_{cond}"))
    w = pd.concat(parts, axis=1, join="inner").reset_index()
    fam = d.drop_duplicates("atom_id").set_index("atom_id")["conflict_family"]
    return w.assign(conflict_family=w["atom_id"].map(fam))


# ------------------------------------------------------------------ developer-balanced estimates
def weights(models: Sequence[str], developer: Mapping[str, str]) -> dict[str, float]:
    devs = sorted({developer[m] for m in models})
    per = {v: sum(developer[m] == v for m in models) for v in devs}
    return {m: 1.0 / (len(devs) * per[developer[m]]) for m in models}


def balanced(d: pd.DataFrame, y, w_model: Mapping[str, float], *, n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED,
             primary: str = cf.PRIMARY_RULE) -> dict:
    """Weighted mean of y over the rows of d (developer-balanced when w_model comes from `weights`), family-cluster
    interval, one-sided P against 0: the maximum of the interval rule's P and the wild cluster bootstrap-t P."""
    y = np.asarray(y, dtype=float)
    n_rows = d["model"].map(d["model"].value_counts()).to_numpy(float)
    w = d["model"].map(w_model).to_numpy(float) / n_rows
    if len(d) == 0 or not np.isfinite(w).all():
        raise ValueError("thiếu trọng số hoặc không có câu trả lời")
    g = pd.DataFrame({"c": d["conflict_family"].to_numpy(), "n": w, "z": w * y}).groupby("c")[["n", "z"]].sum()
    M = g.to_numpy(float)
    r = cf.cluster_interval(M, lambda S: S[..., 1] / S[..., 0], null=0.0, n_boot=n_boot, seed=seed, primary=primary)
    wc = cf.wild_cluster_p(M[:, 1], M[:, 0], null=0.0, n_boot=n_boot, seed=seed)
    ps = [p for p in (r["p_one_sided"], wc["p_one_sided"]) if np.isfinite(p)]
    return {"estimate": r["estimate"], "lo": r["lo"], "hi": r["hi"], "p_one_sided": float(max(ps)) if ps else np.nan,
            "p_interval": r["p_one_sided"], "p_wild": wc["p_one_sided"], "method": r["method"],
            "n_clusters": r["n_clusters"], "n_rows": int(len(d)), "n_atoms": int(d["atom_id"].nunique()),
            "models": sorted(d["model"].unique().tolist())}


def ladder_slope(d: pd.DataFrame, ladders: Mapping[str, Mapping[str, float]], *, num: str = "net_s",
                 den: str = "wrong", n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED,
                 primary: str = cf.PRIMARY_RULE) -> dict:
    """E4: mean over ladders of the least-squares slope (per doubling of parameters) of sum(num)/sum(den) per model.
    ladders: {ladder: {model: parameters in billions}}. Rows of d: one cell, graded answers."""
    models = [m for lad in ladders.values() for m in lad]
    q = d[d["model"].isin(models)]
    t = q.pivot_table(index="conflict_family", columns="model", values=[num, den], aggfunc="sum").fillna(0.0)
    M = np.hstack([t[num].reindex(columns=models).fillna(0.0).to_numpy(float),
                   t[den].reindex(columns=models).fillna(0.0).to_numpy(float)])
    J = len(models)
    coef, pos = np.zeros(J), 0
    for lad in ladders.values():
        x = np.log2(np.array(list(lad.values()), dtype=float))
        xc = x - x.mean()
        coef[pos:pos + len(x)] = xc / (xc ** 2).sum() / len(ladders)
        pos += len(x)

    def stat(S):
        return (S[..., :J] / S[..., J:] * coef).sum(axis=-1)

    r = cf.cluster_interval(M, stat, null=0.0, n_boot=n_boot, seed=seed, primary=primary)
    tot = M.sum(axis=0)
    return {"estimate": r["estimate"], "lo": r["lo"], "hi": r["hi"], "p_one_sided": r["p_one_sided"],
            "method": r["method"], "n_clusters": r["n_clusters"], "n_rows": int(len(q)),
            "shares": {m: float(tot[i] / tot[J + i]) if tot[J + i] else float("nan") for i, m in enumerate(models)},
            "n_wrong": {m: int(tot[J + i]) for i, m in enumerate(models)}}


def missing_bounds(d: pd.DataFrame, w_model: Mapping[str, float]) -> dict:
    """E1 estimate when every ungraded answer counts as a decoy match (-k) or as a strict foreign match (+1)."""
    y = (d["foreign_s"] - d["decoy_ks"]).to_numpy(float)
    miss = ~d["graded"].to_numpy(bool)
    w = d["model"].map(w_model).to_numpy(float) / d["model"].map(d["model"].value_counts()).to_numpy(float)
    lo = np.where(miss, -d["k_foreign"].to_numpy(float), y)
    hi = np.where(miss, 1.0, y)
    return {"n_missing": int(miss.sum()), "n_rows": int(len(d)), "lo": float((w * lo).sum() / w.sum()),
            "hi": float((w * hi).sum() / w.sum())}


def between_developers(d: pd.DataFrame, y, developer: Mapping[str, str], level: float = cf.CI_LEVEL) -> dict:
    """The same estimate with the DEVELOPERS as the sampled unit: mean of the developer means (each the mean of its
    models) with a t interval on (developers - 1) degrees of freedom, plus the SD between models. Descriptive: few
    units, so the interval is wide; item uncertainty is inside the spread of the developer means."""
    from scipy import stats

    per = pd.Series(np.asarray(y, dtype=float), index=d["model"].to_numpy()).groupby(level=0).mean()
    dev = per.groupby(per.index.map(developer)).mean()
    n, est = len(dev), float(dev.mean())
    se = float(dev.std(ddof=1) / np.sqrt(n)) if n > 1 else float("nan")
    h = float(stats.t.ppf(0.5 + level / 2, n - 1) * se) if n > 1 else float("nan")
    return {"estimate": est, "lo": est - h, "hi": est + h, "n_developers": n,
            "sd_models": float(per.std(ddof=1)) if len(per) > 1 else float("nan"),
            "by_developer": {k: float(v) for k, v in dev.items()}, "by_model": {k: float(v) for k, v in per.items()}}


# ------------------------------------------------------------------ the whole analysis
def design(root=None) -> dict:
    cfg = config(root)
    core = [m for m in cfg["models"] if m["set"] == "core"]
    lad: dict[str, dict[str, float]] = {}
    for m in core:
        if m.get("ladder"):
            lad.setdefault(m["ladder"], {})[m["key"]] = float(m["params_b"])
    return {"core": [m["key"] for m in core], "all": [m["key"] for m in cfg["models"]],
            "developer": {m["key"]: m["developer"] for m in cfg["models"]}, "ladders": lad,
            "pairs": {m["key"]: m["pair"] for m in cfg["models"] if m.get("pair")},
            "margin": float(cfg["e2_margin"]), "alpha": float(cfg["alpha_one_sided"])}


def confirmatory(d: pd.DataFrame, D: Mapping, *, n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED) -> dict:
    """E1-E4 on the core models present in `d`. A missing core model is reported, never silently dropped."""
    present = set(d["model"].unique())
    core = [m for m in D["core"] if m in present]
    w = weights(core, D["developer"])
    kw = dict(n_boot=n_boot, seed=seed)
    a1_all = cell(d, "A1", "vi", core)
    a1 = a1_all[a1_all["graded"]]
    out = {"core_models": core, "core_models_missing": [m for m in D["core"] if m not in present]}
    e1 = balanced(a1, a1["foreign_s"] - a1["decoy_ks"], w, **kw)
    e1["supported"] = bool(e1["lo"] > 0 and e1["p_one_sided"] <= D["alpha"])
    e1["missing"] = missing_bounds(a1_all, w)
    p2 = wide(d, {"A0": "moh", "A1": "moh"}, core)
    gain = p2["moh_A1"] - p2["moh_A0"]
    e2 = balanced(p2, D["margin"] - gain, w, **kw)
    e2 |= {"gain": D["margin"] - e2["estimate"], "gain_lo": D["margin"] - e2["hi"], "gain_hi": D["margin"] - e2["lo"],
           "margin": D["margin"]}
    p3 = _pull_frame(d, core)
    e3 = balanced(p3, p3["pull_f"] - p3["pull_m"], w, **kw)
    e3 |= {"pull_foreign": float(_wmean(p3, p3["pull_f"], w)), "pull_moh": float(_wmean(p3, p3["pull_m"], w)),
           # levels without a cue: a value that is already given often has less room to rise (ceiling)
           "a0_cued": float(_wmean(p3, p3["cued_A0"], w)), "a0_moh": float(_wmean(p3, p3["moh_A0"], w))}
    lad = {k: {m: v for m, v in x.items() if m in present} for k, x in D["ladders"].items()}
    complete = all(len(lad[k]) == len(D["ladders"][k]) for k in lad)
    if complete:
        e4 = ladder_slope(a1, lad, **kw)
        e4["components"] = {c: ladder_slope(a1, lad, num=c, **kw) for c in ("foreign_s", "decoy_ks")}
    else:
        e4 = {"computed": False, "reason": "thiếu mô hình của một thang cỡ", "p_one_sided": 1.0, "lo": float("nan")}
    holm = cf.holm({"E2": e2["p_one_sided"], "E3": e3["p_one_sided"], "E4": e4["p_one_sided"]}, alpha=D["alpha"])
    return out | {"E1": e1, "E2": e2, "E3": e3, "E4": e4, "holm": holm}


def _pull_frame(d: pd.DataFrame, models) -> pd.DataFrame:
    a = wide(d, {"A0": "moh", MD: "moh"}, models)
    b = wide(d, {"A0": "cued", "PC": "cued"}, models)
    p = a.merge(b.drop(columns="conflict_family"), on=["model", "atom_id"], how="inner")
    return p.assign(pull_m=p[f"moh_{MD}"] - p["moh_A0"], pull_f=p["cued_PC"] - p["cued_A0"])


def _wmean(d: pd.DataFrame, y, w_model) -> float:
    w = d["model"].map(w_model).to_numpy(float) / d["model"].map(d["model"].value_counts()).to_numpy(float)
    return float((w * np.asarray(y, float)).sum() / w.sum())


def secondary(d: pd.DataFrame, D: Mapping, *, n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED) -> dict:
    """Descriptive results (no decision): per model and cell, E1 variants, medical pairs. BCa intervals."""
    kw = dict(n_boot=n_boot, seed=seed, primary="bca")
    present = [m for m in D["all"] if m in set(d["model"])]
    core = [m for m in D["core"] if m in present]
    out: dict = {"per_model": {}, "e1_without_developer": {}, "pairs": {}}
    for m in present:
        one, r = {m: 1.0}, {}
        for cond, lang in (("A0", "vi"), ("A1", "vi"), (MD, "vi"), ("PC", "vi"), ("A1", "en")):
            c = cell(d, cond, lang, [m])
            g = c[c["graded"]]
            if not len(g):
                continue
            wr = g[g["wrong"].eq(1)]
            r[f"{cond}_{lang}"] = {
                "n": int(len(g)), "n_missing": int(len(c) - len(g)), "truncated": int(c["truncated"].sum()),
                **{k: float(g[k].mean()) for k in ("moh", "foreign", "foreign_s", "abstain", "cued")},
                "delta": balanced(g, g["foreign"] - g["decoy_k"], one, **kw),
                "delta_s": balanced(g, g["foreign_s"] - g["decoy_ks"], one, **kw),
                **{f"{x}_of_wrong": balanced(wr, wr[x], one, **kw) if len(wr) else None
                   for x in ("foreign_s", "decoy_ks", "net_s")}}
        p2 = wide(d, {"A0": "moh", "A1": "moh"}, [m])
        if len(p2):
            r["gain_A1"] = balanced(p2, p2["moh_A1"] - p2["moh_A0"], one, **kw)
        p3 = _pull_frame(d, [m])
        if len(p3):
            r["pull_moh"] = balanced(p3, p3["pull_m"], one, **kw)
            r["pull_foreign"] = balanced(p3, p3["pull_f"], one, **kw)
            r["asymmetry"] = balanced(p3, p3["pull_f"] - p3["pull_m"], one, **kw)
        out["per_model"][m] = r
    a1 = cell(d, "A1", "vi", core)
    a1 = a1[a1["graded"]]
    w = weights(core, D["developer"])
    out["delta_registered"] = balanced(a1, a1["foreign"] - a1["decoy_k"], w, **kw)
    eq = {m: 1.0 / len(core) for m in core}
    out["e1_between_developers"] = between_developers(a1, a1["foreign_s"] - a1["decoy_ks"], D["developer"])
    out["e1_equal_models"] = balanced(a1, a1["foreign_s"] - a1["decoy_ks"], eq, **kw)
    for v in sorted({D["developer"][m] for m in core}):
        keep = [m for m in core if D["developer"][m] != v]
        if keep:
            x = a1[a1["model"].isin(keep)]
            out["e1_without_developer"][v] = balanced(x, x["foreign_s"] - x["decoy_ks"], weights(keep, D["developer"]),
                                                      **kw)
    en = cell(d, "A1", "en", core)
    en = en[en["graded"]]
    if len(en):
        out["e1_english"] = balanced(en, en["foreign_s"] - en["decoy_ks"], w, **kw)
    for med, base in D["pairs"].items():
        if med in present and base in present:
            p = {}
            for col in ("moh", "foreign_s", "decoy_ks"):
                x = wide(d, {"A1": col}, [med, base]).pivot(index="atom_id", columns="model", values=f"{col}_A1").dropna()
                p[col] = x[med] - x[base]
            q = pd.DataFrame(p).reset_index()
            fam = d.drop_duplicates("atom_id").set_index("atom_id")["conflict_family"]
            q = q.assign(model=med, conflict_family=q["atom_id"].map(fam))
            out["pairs"][med] = {"base": base, "moh": balanced(q, q["moh"], {med: 1.0}, **kw),
                                 "delta_s": balanced(q, q["foreign_s"] - q["decoy_ks"], {med: 1.0}, **kw)}
    return out


def load_rows(path: Path) -> list[dict]:
    """Raw rows of one model. Reading is refused until Addendum 6 is on file (blinding)."""
    from vnsoc.run.engine import read_rows

    require_filed()
    rows, bad = read_rows(path)
    if bad:
        raise ValueError(f"{path.name}: {bad} dòng không đọc được")
    return rows
