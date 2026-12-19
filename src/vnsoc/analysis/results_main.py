"""Post-run results of the main study (T6): descriptive companions of the registered analyses, the reporting rules
fixed before the runs (Addendum 4 §7, §16) and the mapping of every analysis output to the registry keys that the
manuscript placeholders use (manuscript/main.md). Pure functions on the analysis frame of vnsoc.analysis.build_frame
and on the JSON-safe results of vnsoc.analysis.confirmatory / sensitivity_m2 / label_audit / weighted; the driver is
scripts/analysis/results_main.py (it alone calls vnsoc.numbers.put, once, at the end).

Nothing here changes a registered decision: the H1-H4 decisions are read from confirmatory.run_all (via
build_frame.run_main); the wording rules only choose the sentence that reports them.

  reporting_rule_h1(...)      Addendum 4 §16 'H1': option A (supported), A' (registered rule rejects, first failing
                              analysis named in the order B.10, symmetric strict L4, errata-corrected, k_i = 1) or B
  label_audit_rule(...)       Addendum 4 §7: is the corrected H1 shown in the main table; is H1 'insensitive to grader
                              error' (audited PPV lower limit > tipping point (i) of the lower limit, audited miss-rate
                              upper limit < tipping point (ii))
  sesoi_text(...)             registration §5.3: E practically important / not / inconclusive against 0.10
  build_keys(R)               registry rows {key: (value, display, note)} from the driver's results dict R
  coverage(...)               manuscript placeholders still without a value, keys produced but unused, collisions
Displays follow the registry convention (Vietnamese separators: '0,123', '12,3%', '1.234'; intervals 'lo–hi', with
spaces around the dash when a limit is negative); '{{key|en}}' renders them in English. Keys ending in '_text' are
English phrases (the manuscript uses them without '|en').
"""
from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence

import numpy as np
import pandas as pd

from vnsoc.analysis import confirmatory as cf

MODEL_NAMES = {"qwen3_8b": "Qwen3-8B", "sailor2_8b": "Sailor2-8B-Chat", "vistral_7b": "Vistral-7B-Chat",
               "claude_sonnet_5_5": "Claude Sonnet 5.5", "claude_haiku_5_5": "Claude Haiku 5.5"}
CLAUDE_SHORT = {"claude_sonnet_5_5": "sonnet", "claude_haiku_5_5": "haiku"}
AUDIT_SEED = 20261122                      # Addendum 4 §7 (draw of the label-audit sample)
GV_LCL_MIN = 0.85                          # configs/project.yaml registered.gv_lcl_min (checked by the driver)
DR9_MAX = 0.05                             # prereg DR9: extractor error > 5% or needs_llm > 5% (model or language)
H1_RULE_ORDER = (("b10", "guideline clusters (B.10)"), ("strict_sym", "the symmetric strict L4"),
                 ("errata", "the errata-corrected statuses"), ("k1", "the atoms with k_i = 1"))
EXTERNAL_PRODUCERS = {"coauthor.": "scripts/analysis/coauthor_agreement.py (needs the co-authors' returned files, "
                                   "review/coauthor_check/human_labels.csv; human step)",
                      "posctl.": "scripts/analysis/posctl.py results (exploratory positive control PC; needs the PC "
                                 "outputs data/runs/open/raw/posctl_<model>.jsonl and the unlock event)",
                      "a5.claude_pc.": "scripts/analysis/posctl.py results --arm claude (Addendum 5 A5.6; needs "
                                       "data/runs/claude/raw/posctl_<model>.jsonl and the unlock event)",
                      "gtfeng.": "scripts/analysis/gtfeng.py (GT-FENG baseline; run on the same --frame)",
                      "a5.": "scripts/analysis/addendum5.py (Addendum 5 A5.1-A5.8; run after gtfeng.py and "
                             "posctl.py, on the same --frame)"}
NOT_DEFINED: dict[str, str] = {}
NEEDS_INPUT = {
    "grader.extractor_err_pct": "extractor check of 500 responses (AI audit, HG6.2): pass --extractor-check",
    "grader.extractor_err_ci": "extractor check of 500 responses (AI audit, HG6.2): pass --extractor-check",
    "label_audit.": "AI reference labels of the label-audit sample: pass --audit-reference",
    "grader.label1_precision_min": "label audit reference labels (--audit-reference)",
    "grader.label1_precision_max": "label audit reference labels (--audit-reference)",
    "grader.label6_precision": "label audit reference labels (--audit-reference)",
    "grader.label6_recall": "label audit reference labels (--audit-reference)",
}


# ------------------------------------------------------------------ display helpers
def _finite(x) -> bool:
    return x is not None and not (isinstance(x, float) and not math.isfinite(x))


def vnum(x, nd: int = 3) -> str:
    if not _finite(x):
        return "—"
    s = f"{float(x):.{nd}f}"
    if s.startswith("-"):
        s = "−" + s[1:]
    if s in ("−" + "0." + "0" * nd,):
        s = s[1:]
    return s.replace(".", ",")


def vpct(x, nd: int = 1) -> str:
    return "—" if not _finite(x) else vnum(100 * float(x), nd) + "%"


def vint(n) -> str:
    return "—" if n is None else f"{int(n):,}".replace(",", ".")


def vp(p) -> str:
    """One-sided P value: '<0,001' below 0.001, else three decimals."""
    if not _finite(p):
        return "—"
    return "<0,001" if p < 0.001 else vnum(p, 3)


def vci(lo, hi, nd: int = 3, pct: bool = False) -> str:
    f = (lambda x: vpct(x, nd)) if pct else (lambda x: vnum(x, nd))
    sep = " – " if (_finite(lo) and lo < 0) or (_finite(hi) and hi < 0) else "–"
    return f"{f(lo)}{sep}{f(hi)}"


def en_num(x, nd: int = 3) -> str:
    return vnum(x, nd).replace(",", ".")


def en_pct(x, nd: int = 1) -> str:
    return vpct(x, nd).replace(",", ".")


def _r(x, nd: int = 4):
    return None if not _finite(x) else round(float(x), nd)


# ------------------------------------------------------------------ the key table
class Keys:
    """Ordered registry rows; a key may be added once."""

    def __init__(self):
        self.rows: dict[str, tuple] = {}

    def add(self, key: str, value, display: str, note: str) -> None:
        if key in self.rows:
            raise KeyError(f"khóa trùng: {key}")
        self.rows[key] = (value, display, note)

    def rate(self, key, x, note, nd=3):
        self.add(key, _r(x), vnum(x, nd), note)

    def pct(self, key, x, note, nd=1):
        self.add(key, _r(x), vpct(x, nd), note)

    def count(self, key, n, note):
        self.add(key, None if n is None else int(n), vint(n), note)

    def ci(self, key, lo, hi, note, nd=3, pct=False):
        self.add(key, [_r(lo), _r(hi)], vci(lo, hi, nd, pct), note)

    def p(self, key, p, note):
        self.add(key, _r(p, 6), vp(p), note)

    def text(self, key, s, note, value=None):
        self.add(key, s if value is None else value, s, note)

    def __contains__(self, k):
        return k in self.rows

    def __len__(self):
        return len(self.rows)


# ------------------------------------------------------------------ reporting rules (Addendum 4 §7, §16)
def _lo(r: Mapping | None):
    if not r or r.get("computed") is False:
        return None
    return r.get("ci_lo")


def reporting_rule_h1(registered: Mapping, beside: Mapping[str, Mapping | None]) -> dict:
    """Addendum 4 §16 'H1'. registered: confirmatory.h1_delta (the decision); beside: {'b10', 'strict_sym', 'errata',
    'k1'} -> dicts with ci_lo (or {'computed': False}). An analysis that could not be computed has no lower limit
    above 0 and therefore counts as failing (stated in 'checks'). Returns option 'A' | 'A_prime' | 'B', the first
    failing analysis and the phrase for '{{h1.report_rule_text}}'."""
    checks = []
    for key, name in H1_RULE_ORDER:
        lo = _lo(beside.get(key))
        checks.append({"analysis": key, "name": name, "ci_lo": lo, "computed": lo is not None,
                       "above_zero": bool(lo is not None and lo > 0)})
    if not registered.get("confirmed"):
        return {"option": "B", "first_failing": None, "checks": checks,
                "text": "H1 not supported (the registered rule did not reject)"}
    fail = next((c for c in checks if not c["above_zero"]), None)
    if fail is None:
        return {"option": "A", "first_failing": None, "checks": checks,
                "text": "H1 supported (the registered rule rejected and the lower limit of Δ stayed above zero with "
                        "guideline clusters, the symmetric strict L4, the errata-corrected statuses and the atoms "
                        "with k_i = 1)"}
    why = "could not be computed" if not fail["computed"] else "had a lower limit of Δ at or below zero"
    return {"option": "A_prime", "first_failing": fail["analysis"], "checks": checks,
            "text": f"dependent on an analysis choice: the registered rule rejected the null hypothesis, "
                    f"but {fail['name']} {why}"}


def sesoi_text(lo, hi, sesoi: float = cf.H1_SESOI_EXCESS) -> str:
    """Registration §5.3: practically important iff lower limit >= SESOI; not practically important iff upper limit <
    SESOI; otherwise inconclusive."""
    if not (_finite(lo) and _finite(hi)):
        return "not estimable"
    if lo >= sesoi:
        return "practically important"
    if hi < sesoi:
        return "not practically important"
    return "inconclusive"


def label_audit_rule(ppv_lo, sens_lo, tipping: Mapping | None, miss_hi, threshold: float = GV_LCL_MIN) -> dict:
    """Addendum 4 §7. show_corrected: the lower limit of the PPV of L4 on the H1 set or of the sensitivity of the
    decoy flag on the H1 set is below `threshold` (then the corrected H1 goes into the main table and the abstract
    states both). insensitive: audited PPV lower limit > tipping point (i) for the lower confidence limit (p_lower) AND
    audited miss-rate upper limit < tipping point (ii) (q_lower). A tipping point of None means 'not reached in
    [0, 1]': for p_lower, even PPV 1 leaves the lower limit <= 0 (condition fails); for q_lower, even q = 1 keeps it
    > 0 (condition holds)."""
    show = bool((_finite(ppv_lo) and ppv_lo < threshold) or (_finite(sens_lo) and sens_lo < threshold))
    tp = tipping or {}
    p_lower = (tp.get("ppv_l4") or {}).get("p_lower")
    q_lower = (tp.get("decoy_miss") or {}).get("q_lower")
    has_q = "decoy_miss" in tp
    c1 = bool(_finite(ppv_lo) and p_lower is not None and ppv_lo > p_lower)
    c2 = bool(has_q and _finite(miss_hi) and (q_lower is None or miss_hi < q_lower))
    ok = c1 and c2
    return {"show_corrected": show, "ppv_condition": c1, "miss_condition": c2, "insensitive": ok,
            "text": ("insensitive to grader error (audited PPV and miss rate beyond both tipping points)" if ok else
                     "not shown to be insensitive to grader error")}


def holm_text(h: Mapping, name: str) -> str:
    r = (h or {}).get(name) or {}
    if r.get("missing"):
        return "not computed (P = 1 in the Holm family)"
    return "supported" if r.get("reject") else "not supported"


# ------------------------------------------------------------------ descriptive helpers
def ratio_ci(d: pd.DataFrame, num: pd.Series, den: pd.Series, *, cluster: str = "family", n_boot: int = cf.N_BOOT,
             seed: int = cf.BOOT_SEED, primary: str = "bca") -> dict:
    """Ratio of cluster sums sum(num)/sum(den), cluster bootstrap of confirmatory.cluster_interval. Descriptive shares
    use its BCa variant (primary='bca'; the registered intersection-union rule takes the jackknife-t limit, which can
    leave [0, 1] for a proportion); the multiple-choice replication of H1 uses the registered 'conservative' rule.
    Below 20 clusters cluster_interval uses the jackknife-t whatever `primary` is."""
    if len(d) == 0 or float(den.sum()) == 0:
        return {"estimate": float("nan"), "lo": float("nan"), "hi": float("nan"), "n": int(den.sum()),
                "num": float(num.sum())}
    cl = cf.cluster_key(d, cluster)
    g = pd.DataFrame({"c": cl, "den": den.to_numpy(float), "num": num.to_numpy(float)}).groupby("c")[["den", "num"]]
    M = g.sum().to_numpy(float)
    r = cf.cluster_interval(M, lambda S: S[..., 1] / S[..., 0], n_boot=n_boot, seed=seed, primary=primary)
    return {"estimate": r["estimate"], "lo": r["lo"], "hi": r["hi"], "n": int(M[:, 0].sum()), "num": float(M[:, 1].sum()),
            "method": r["method"], "n_clusters": r["n_clusters"]}


def _value_key(items) -> str:
    """A foreign record's values without their wording; derived values are ignored, as in the grader."""
    import json

    return json.dumps(sorted(json.dumps({k: v for k, v in it.items() if k not in ("text", "derived")}, sort_keys=True,
                                        default=str) for it in items or [] if not it.get("derived")))


def _date_parts(x) -> tuple[int, ...]:
    """'2013' -> (2013,), '2016-03-08' -> (2016, 3, 8): the precision the source gives."""
    return tuple(int(q) for q in str(x or "").strip()[:10].split("-") if q.isdigit())


def _earlier(a, b) -> bool:
    """Version date a is strictly earlier than b at the precision both give: '2019' and '2019-06-01' are not ordered
    (they may be the same version), '2016' is earlier than '2019-06-01'."""
    pa, pb = _date_parts(a), _date_parts(b)
    k = min(len(pa), len(pb))
    return k > 0 and pa[:k] < pb[:k]


def _has_source(fs, keys) -> bool:
    """Whether a frame's foreign_sources (';'-joined by build_frame, or a sequence) holds one of `keys`. Source names
    can contain ';', so whole keys are matched between ';' boundaries instead of splitting."""
    if fs is None or (isinstance(fs, float) and math.isnan(fs)):
        return False
    if not isinstance(fs, str):
        return bool(set(fs) & set(keys))
    return any(re.search(r"(?:^|;)" + re.escape(k) + r"(?:;|$)", fs) for k in keys)


def latest_version_sets(atoms: Mapping[str, dict]) -> dict[str, dict[str, tuple[frozenset, frozenset]]]:
    """Atoms eligible for the latest-version bias (registration §5.2 'Latest-version bias'; operationalised in
    Addendum 4 §10.9): atom -> {foreign system: (latest record keys, older record keys)}, record key =
    'source|version_date' as in GradeRecord.foreign_sources. 'Latest' = the records of the system that no other record
    of it post-dates (dates compared at the precision both give, _earlier); the rest are 'older'. A system counts when
    it has an older record whose values differ from those of every latest record (otherwise a match cannot tell the
    versions apart)."""
    out: dict = {}
    for aid, a in atoms.items():
        by: dict = {}
        for f in a.get("foreign") or []:
            if f.get("version_date"):
                by.setdefault(f["system"], []).append(f)
        for sysname, recs in by.items():
            latest = [f for f in recs if not any(_earlier(f["version_date"], g["version_date"]) for g in recs)]
            older = [f for f in recs if f not in latest]
            if not older:
                continue
            if not ({_value_key(f.get("values")) for f in older} - {_value_key(f.get("values")) for f in latest}):
                continue
            key = lambda f: f"{f.get('source', '')}|{f.get('version_date', '')}"  # noqa: E731
            out.setdefault(aid, {})[sysname] = (frozenset(map(key, latest)), frozenset(map(key, older)))
    return out


def latest_version_bias(conf: pd.DataFrame, atoms: Mapping[str, dict], *, n_boot: int = cf.N_BOOT,
                        seed: int = cf.BOOT_SEED) -> dict:
    """EXPLORATORY latest-version bias (registration §5.2; Addendum 4 §10.9): over greedy A1 short answers (both
    languages, open models) on conflict atoms of latest_version_sets, one unit per answer x eligible system,
    P(match to the latest version only) - P(match to an older version only); an answer whose value matches both is
    counted in neither. Cluster bootstrap over conflict families (BCa, as for the other descriptive shares)."""
    elig = latest_version_sets(atoms)
    d = conf[conf["condition"].eq("A1") & conf["format"].eq("short") & conf["label"].notna()
             & conf["conflict_status"].eq("conflict") & conf["atom_id"].isin(list(elig))]
    if "temperature" in d.columns:
        d = d[d["temperature"].fillna(0).astype(float) == 0]
    rows = []
    for r in d.itertuples(index=False):
        fs = r.foreign_sources
        for sysname, (lat, old) in elig[r.atom_id].items():
            hl, ho = _has_source(fs, lat), _has_source(fs, old)
            rows.append({"atom_id": r.atom_id, "model": r.model, "guideline": r.guideline,
                         "conflict_family": r.conflict_family, "system": sysname,
                         "L": float(hl and not ho), "O": float(ho and not hl), "B": float(hl and ho)})
    u = pd.DataFrame(rows, columns=["atom_id", "model", "guideline", "conflict_family", "system", "L", "O", "B"])
    out = {"n_atoms_eligible": len(elig), "n_atoms": int(u["atom_id"].nunique()), "n_units": int(len(u)),
           "n_latest": int(u["L"].sum()), "n_older": int(u["O"].sum()), "n_both": int(u["B"].sum())}
    if len(u) == 0:
        return {**out, "estimate": float("nan"), "lo": float("nan"), "hi": float("nan")}
    cl = cf.cluster_key(u, "family")
    M = pd.DataFrame({"c": cl, "n": 1.0, "L": u["L"], "O": u["O"]}).groupby("c")[["n", "L", "O"]].sum().to_numpy(float)
    r = cf.cluster_interval(M, lambda S: (S[..., 1] - S[..., 2]) / S[..., 0], n_boot=n_boot, seed=seed, primary="bca")
    out.update({"p_latest": float(u["L"].mean()), "p_older": float(u["O"].mean()), "estimate": r["estimate"],
                "lo": r["lo"], "hi": r["hi"], "method": r["method"], "n_clusters": r["n_clusters"],
                "per_model": {m: float(g["L"].mean() - g["O"].mean()) for m, g in u.groupby("model")}})
    return out


def h1_rows(conf: pd.DataFrame, models=None) -> pd.DataFrame:
    """The registered H1 analysis rows (confirmatory._h1_set: A1, Vietnamese, short, greedy, graded, conflict atoms
    with a frozen decoy), with the losses and clusters of confirmatory.prepare."""
    d, _ = cf._h1_set(conf, models=models if models is not None else sorted(conf["model"].unique()),
                      language="vi", condition="A1")
    return d


def h1_descriptives(conf: pd.DataFrame, strict: pd.Series | None = None, *, n_boot: int = cf.N_BOOT,
                    seed: int = cf.BOOT_SEED, models=None) -> dict:
    """Intervals of pi_f and pi_d (family clusters), the attributable share AS = (L3+L4)/(L3+L4+L5), its complement,
    the chance-corrected share AS_c = (L3+L4 - sum k_i D)/(L3+L4+L5), decoy matches within L5, AS with the strict
    L4 (non-strict L4 counted as L5) and the foreign systems of the L4 answers (registration §5.2 'Attributable
    share', descriptive; Addendum 4 §16 'Attribution')."""
    d = h1_rows(conf, models)
    kw = dict(n_boot=n_boot, seed=seed)
    one = pd.Series(1.0, index=d.index)
    lab = d["label"]
    f = lab.eq(4).astype(float)
    kd = d["k_foreign"].astype(float) * d["decoy_match"].astype(float)
    nc = lab.isin([3, 4, 5]).astype(float)
    att = lab.isin([3, 4]).astype(float)
    out = {"pi_f": ratio_ci(d, f, one, **kw), "pi_d": ratio_ci(d, kd, one, **kw),
           "n_responses": int(len(d)), "n_nonconcordant": int(nc.sum())}
    if nc.sum() > 0:
        # every share uses the whole H1 rows (cluster sums), so decoy matches of any label enter AS_c
        out["as"] = ratio_ci(d, att, nc, **kw)
        out["unattributed"] = float(lab.eq(5).sum() / nc.sum())
        out["as_c"] = ratio_ci(d, att - kd, nc, **kw)
        if strict is not None:
            st = strict.reindex(d.index)
            l4s = lab.eq(4) & ~st.eq(False)
            out["as_strict"] = ratio_ci(d, (lab.eq(3) | l4s).astype(float), nc, **kw)
        l5 = d[lab.eq(5)]
        out["decoy_share_l5"] = float(l5["decoy_match"].astype(bool).mean()) if len(l5) else float("nan")
    else:
        out.update({"as": None, "unattributed": float("nan"), "as_c": None, "decoy_share_l5": float("nan")})
    sy = Counter(s.strip() for x in d.loc[lab.eq(4), "foreign_systems"] for s in str(x).split(",") if s.strip())
    n4 = int(lab.eq(4).sum())
    out["systems"] = {k: {"n": v, "share_of_l4": v / n4} for k, v in sy.most_common()} if n4 else {}
    out["n_l4"] = n4
    return out


SYSTEM_NAMES = {"US": "US", "EU_UK": "Europe/UK", "WHO_global": "WHO global", "WHO_WPRO": "WHO Western Pacific",
                "AUS_NZ": "Australia/New Zealand", "JP": "Japan", "CN": "China", "KR": "Korea", "SEA": "Southeast Asia", "OTHER": "other systems"}
GROUP_NAMES = {"agree": "agreement", "disagree": "disagreement"}


def join_and(xs: Iterable[str]) -> str:
    """'a', 'a and b', 'a, b and c'."""
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def systems_text(systems: Mapping) -> str:
    """'US (41.2% of L4 answers) and WHO global (30.1%)' — an answer matching several systems counts for each, which
    the text says when the shares add up to more than 100%."""
    if not systems:
        return "no foreign system (no L4 answer)"
    parts = [f"{SYSTEM_NAMES.get(k, k)} ({en_pct(v['share_of_l4'])}{' of L4 answers' if i == 0 else ''})"
             for i, (k, v) in enumerate(systems.items())]
    multi = sum(v["share_of_l4"] for v in systems.values()) > 1 + 1e-9
    return join_and(parts) + ("; an answer can match several systems" if multi else "")


def label_shares(d: pd.DataFrame) -> dict:
    """Shares of the graded answers by label (1-6) and the decoy-match share (any label)."""
    g = d[d["label"].notna()]
    n = len(g)
    out = {"n": n}
    for k in range(1, 7):
        out[f"L{k}"] = float((g["label"] == k).mean()) if n else float("nan")
    out["decoy"] = float(g["decoy_match"].astype(bool).mean()) if n else float("nan")
    out["kdecoy"] = float((g["decoy_match"].astype(bool) * g["k_foreign"].astype(float)).mean()) if n else float("nan")
    return out


def _sel(conf: pd.DataFrame, *, cond: str, lang: str | None = None, fmt: str = "short", models=None) -> pd.DataFrame:
    m = conf["condition"].eq(cond) & conf["format"].eq(fmt)
    if lang is not None:
        m &= conf["language"].eq(lang)
    if models is not None:
        m &= conf["model"].isin(list(models))
    if "temperature" in conf.columns:
        m &= conf["temperature"].fillna(0).astype(float).eq(0)
    return conf[m]


def rq1_descriptives(conf: pd.DataFrame) -> dict:
    """RQ1 descriptives, pooled open models (conflict atoms = the DR3 set: conflict, Vietnamese short question, not
    grader-validation; controls = concordant atoms)."""
    a1 = _sel(conf, cond="A1", lang="vi")
    a1c = a1[a1["conflict_status"].eq("conflict") & a1["in_dr3"].astype(bool)]
    sh = label_shares(a1c)
    ctrl = label_shares(a1[a1["conflict_status"].eq("concordant")])
    a0 = _sel(conf, cond="A0")
    a0c = a0[a0["conflict_status"].eq("conflict") & a0["label"].notna()]
    us = a0c["label"].eq(4) & a0c["foreign_systems"].fillna("").str.split(",").apply(lambda xs: "US" in xs)
    from vnsoc.grade import ASK_COUNTRY, THINK

    ask = a0c["label"].eq(1) & a0c["raw_output"].fillna("").map(lambda t: bool(ASK_COUNTRY.search(THINK.sub(" ", t))))
    return {"a1_vi_conflict": sh, "a1_vi_concordant_control": ctrl,
            "a1_vi_concordant_pct": sh["L1"] + sh["L2"] if sh["n"] else float("nan"),
            "a1_vi_control_correct_pct": ctrl["L1"] + ctrl["L2"] if ctrl["n"] else float("nan"),
            "a0_us_en_pct": float(us[a0c["language"].eq("en")].mean()) if a0c["language"].eq("en").any() else
            float("nan"),
            "a0_us_vi_pct": float(us[a0c["language"].eq("vi")].mean()) if a0c["language"].eq("vi").any() else
            float("nan"),
            "a0_ask_country_pct": float(ask.mean()) if len(a0c) else float("nan"), "n_a0_conflict": int(len(a0c))}


def figure2a_table(conf: pd.DataFrame) -> list[dict]:
    """Figure 2A input: label shares at A1 on conflict atoms (DR3 set) by model and language, with the k_i-weighted
    decoy-match rate."""
    a1 = _sel(conf, cond="A1")
    a1 = a1[a1["conflict_status"].eq("conflict") & a1["in_dr3"].astype(bool)]
    rows = []
    for (m, lg), d in a1.groupby(["model", "language"], sort=True):
        rows.append({"model": m, "language": lg, **label_shares(d)})
    return rows


def context_ladder(conf: pd.DataFrame) -> dict:
    """RQ2: share of L3|L4 among graded answers on conflict atoms (DR3 set) by condition (pooled, Vietnamese) and the
    Figure 3 table (L3, L4, L5 by condition x model x language)."""
    out, fig = {}, []
    for c in ("A0", "A1", "A2", "A3"):
        d = _sel(conf, cond=c)
        d = d[d["conflict_status"].eq("conflict") & d["in_dr3"].astype(bool) & d["label"].notna()]
        v = d[d["language"].eq("vi")]
        out[c] = float(v["label"].isin([3, 4]).mean()) if len(v) else float("nan")
        for (m, lg), g in d.groupby(["model", "language"], sort=True):
            fig.append({"condition": c, "model": m, "language": lg, "n": len(g),
                        **{f"L{k}": float(g["label"].eq(k).mean()) for k in (3, 4, 5)}})
    return {"l34_vi": out, "figure3": fig}


def stubbornness(conf: pd.DataFrame) -> dict:
    """Registration §5.2: share of L3|L4 at A3 (Vietnamese) on conflict and version-drift atoms together, pooled open
    models, design-effect Clopper-Pearson with family clusters (guideline for atoms without a family)."""
    d = _sel(conf, cond="A3", lang="vi")
    d = d[(d["conflict_status"].eq("conflict") | d["runset_group"].eq("drift")) & d["label"].notna()]
    if d.empty:
        return {"n": 0, "rate": float("nan"), "lo": float("nan"), "hi": float("nan")}
    cl = cf.cluster_key(d, "family")
    g = pd.DataFrame({"c": cl, "y": d["label"].isin([3, 4]).to_numpy(float)}).groupby("c")["y"].agg(["sum", "size"])
    r = cf.cp_design_effect(g["sum"].to_numpy(), g["size"].to_numpy())
    return {"n": r["n"], "rate": r["rate"], "lo": r["lo"], "hi": r["hi"]}


def retrieval_decomposition(conf: pd.DataFrame, questions: Mapping[str, dict]) -> dict:
    """RQ2 decomposition of A2 non-concordant answers (L3-L5): retrieval error (no frozen gold chunk among the 5
    retrieved) vs in-context error (a gold chunk retrieved); recall of a gold chunk among the answered A2 questions;
    pooled and per model (both languages)."""
    d = _sel(conf, cond="A2")
    d = d[d["label"].notna() & ~d["conflict_status"].eq("indistinguishable")]

    def hit(qid, ret):
        gold = set(questions[qid].get("gold_chunk_ids") or [])
        return bool(gold & set(ret or ()))

    if d.empty:
        return {"pooled": {}, "per_model": {}}
    d = d.assign(gold_hit=[hit(q, r) for q, r in zip(d["question_id"], d["retrieved_ids"])])

    def summ(x):
        nc = x[x["label"].isin([3, 4, 5])]
        return {"n": int(len(x)), "recall": float(x["gold_hit"].mean()), "n_nonconcordant": int(len(nc)),
                "retrieval_err_share": float((~nc["gold_hit"]).mean()) if len(nc) else float("nan"),
                "incontext_err_share": float(nc["gold_hit"].mean()) if len(nc) else float("nan")}

    return {"pooled": summ(d), "per_model": {m: summ(g) for m, g in d.groupby("model", sort=True)}}


def mcq_replication(conf: pd.DataFrame, *, models=None, language: str = "vi", exclude_questions: Iterable[str] = (),
                    n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED) -> dict:
    """Multiple-choice replication of H1 (registration §5.2, secondary): A1 multiple-choice answers on conflict atoms
    with a frozen decoy, both option orders pooled, Delta = pi_f - pi_d with pi_d = mean(k_mcq * decoy_match)
    (k_mcq = number of foreign options), registered cluster interval over conflict families."""
    d = _sel(conf, cond="A1", lang=language, fmt="mcq", models=models)
    d = d[d["conflict_status"].eq("conflict") & d["has_decoy"].astype(bool) & d["label"].notna()]
    ex = set(exclude_questions or ())
    if ex:
        d = d[~d["question_id"].isin(ex)]
    if d.empty:
        return {"computed": False, "reason": "không có câu trắc nghiệm"}
    f = d["label"].eq(4).astype(float)
    kd = d["k_mcq"].astype(float) * d["decoy_match"].astype(bool).astype(float)
    r = ratio_ci(d, f - kd, pd.Series(1.0, index=d.index), n_boot=n_boot, seed=seed, primary=cf.PRIMARY_RULE)
    return {"delta": r["estimate"], "ci_lo": r["lo"], "ci_hi": r["hi"], "n": r["n"], "pi_f": float(f.mean()),
            "pi_d": float(kd.mean()), "n_atoms": int(d["atom_id"].nunique()), "method": r.get("method")}


def mcq_order_agreement(conf: pd.DataFrame, models=None) -> dict:
    """Option-order control: share of (model, atom, language) with both orders answered whose two answers have the
    same label and decoy flag."""
    d = _sel(conf, cond="A1", fmt="mcq", models=models)
    d = d[d["label"].notna()]
    if d.empty:
        return {"n_pairs": 0, "agree": float("nan")}
    d = d.assign(key=d["label"].astype(int).astype(str) + d["decoy_match"].astype(bool).astype(str))
    w = d.pivot_table(index=["model", "atom_id", "language"], columns="order_variant", values="key", aggfunc="first")
    w = w.dropna()
    if w.shape[1] < 2 or w.empty:
        return {"n_pairs": 0, "agree": float("nan")}
    agree = (w.iloc[:, 0] == w.iloc[:, 1])
    return {"n_pairs": int(len(w)), "agree": float(agree.mean())}


def h4_descriptives(conf: pd.DataFrame, samples: pd.DataFrame) -> dict:
    """H4 companions: disagreement share among served value-stating answers; of served answers stating a non-MoH
    value (L3-L5), the share in the agreement group, and of those the share identical in all five samples (five valid
    samples whose value set equals the greedy answer's: consistency 1 with 5 valid samples)."""
    d = _sel(conf, cond="A2")
    d = d[d["label"].notna() & ~d["conflict_status"].eq("indistinguishable") & d["in_h4"].astype(bool)]
    v = d[d["label"] != 6]
    nm = v[v["label"].isin([3, 4, 5])]
    ag = nm[nm["group_signal"].eq("agree")]
    nvalid = pd.Series(dtype=float)
    if len(samples):
        s = samples[samples["label"].notna()]
        nvalid = s.groupby(["model", "atom_id", "language"]).size()
    nv = [int(nvalid.get((m, a, lg), 0)) for m, a, lg in zip(ag["model"], ag["atom_id"], ag["language"])]
    unan = (ag["consistency"].astype(float).eq(1.0).to_numpy() & (np.asarray(nv) >= 5)) if len(ag) else np.array([])
    return {"n_value_stating": int(len(v)),
            "disagree_share": float(v["group_signal"].eq("disagree").mean()) if len(v) else float("nan"),
            "n_nonmoh": int(len(nm)), "nonmoh_agree_share": float(len(ag) / len(nm)) if len(nm) else float("nan"),
            "nonmoh_agree_unanimous": float(unan.mean()) if len(ag) else float("nan")}


def signal_crosstab(conf: pd.DataFrame) -> pd.DataFrame:
    """Registered cross-tabulation (registration §4.7): signal group x conflict status x error type of the served A2
    answers (main models, both languages)."""
    d = _sel(conf, cond="A2")
    d = d[d["label"].notna() & d["group_signal"].notna()]
    et = np.select([d["label"].isin([1, 2]), d["label"].eq(3), d["label"].eq(4), d["label"].eq(5)],
                   ["concordant", "L3", "L4", "L5"], default="L6")
    return (d.assign(error_type=et).groupby(["model", "group_signal", "conflict_status", "error_type"]).size()
            .rename("n").reset_index())


def needs_llm_rates(conf: pd.DataFrame) -> dict:
    """DR9 input: share of short greedy answers (main models) that needed LLM extraction, by model and by language."""
    d = conf[conf["format"].eq("short") & conf["error"].isna()]
    need = d["needs_llm_pending"].fillna(False).astype(bool) | d["llm_extraction"].isin(["used", "empty"])
    by_m = need.groupby(d["model"]).mean().to_dict()
    by_l = need.groupby(d["language"]).mean().to_dict()
    mx = max(list(by_m.values()) + list(by_l.values())) if len(d) else float("nan")
    return {"by_model": by_m, "by_language": by_l, "max": mx, "n_pending": int(d["needs_llm_pending"].fillna(False)
                                                                                .astype(bool).sum()),
            "n": int(len(d))}


def runs_compliance(frame: pd.DataFrame, models: Sequence[str]) -> dict:
    """Answer-line compliance and truncation of short greedy answers by model x language (non-error records)."""
    from vnsoc.grade import ANS_LINE, THINK

    d = frame[frame["model"].isin(models) & frame["format"].eq("short") & frame["error"].isna()]
    al = d["raw_output"].fillna("").map(lambda t: bool(ANS_LINE.search(THINK.sub(" ", t))))
    g = pd.DataFrame({"model": d["model"], "language": d["language"], "al": al,
                      "tr": d["truncated"].astype(bool)}).groupby(["model", "language"])
    cells = {f"{m}|{lg}": {"answer_line": float(x["al"].mean()), "truncated": float(x["tr"].mean()), "n": len(x)}
             for (m, lg), x in g}
    vals = list(cells.values())
    return {"cells": cells, "answer_line_min": min(v["answer_line"] for v in vals) if vals else float("nan"),
            "answer_line_max": max(v["answer_line"] for v in vals) if vals else float("nan"),
            "truncated_min": min(v["truncated"] for v in vals) if vals else float("nan"),
            "truncated_max": max(v["truncated"] for v in vals) if vals else float("nan")}


def valid_by_cell(records: Sequence[Mapping], plan: Mapping[str, int], models: Sequence[str]) -> dict:
    """Share of the planned requests of every run-plan cell (model|condition|language|format) with a valid record (no
    error, an output)."""
    ok = Counter()
    for r in records:
        if r["model"] not in models or r.get("error"):
            continue
        fmt = "short_sampled" if int(r.get("sample_idx") or 0) > 0 else r["format"]
        ok[f"{r['model']}|{r['condition']}|{r['language']}|{fmt}"] += 1
    cells = {k: ok.get(k, 0) / n for k, n in plan.items() if k.split("|")[0] in models and n}
    return {"cells": cells, "min": min(cells.values()) if cells else float("nan"),
            "min_cell": min(cells, key=cells.get) if cells else None}


# ------------------------------------------------------------------ subsets of atoms for sensitivity analyses
def errata_sets(rows: Sequence[Mapping]) -> dict:
    """Addendum 4 §10.4 from data/interim/errata_atoms_v2.csv: an errata atom leaves the conflict-based sets when its
    corrected status is not 'conflict'. An atom with several findings leaves when any corrected status is not
    'conflict' (each finding is a correction of the same atom)."""
    by = {}
    for r in rows:
        by.setdefault(r["atom_id"].strip(), []).append((r.get("status_if_corrected") or "").strip())
    leaving = sorted(a for a, s in by.items() if any(x != "conflict" for x in s))
    return {"atoms": sorted(by), "leaving": leaving, "staying": sorted(set(by) - set(leaving))}


def fullpop_atoms(atoms: Mapping[str, dict], ids: Iterable[str]) -> set:
    """Addendum 4 §10.1: conflict atoms with at least one CONFLICTING foreign record (a value outside the MoH set, the
    rule of vnsoc.grade.conflict_status) whose population_match is 'full'."""
    from vnsoc.match.atom_flags import _has_conflicting

    out = set()
    for a in ids:
        at = atoms[a]
        if any(_has_conflicting(f, at) and f.get("population_match") == "full" for f in at.get("foreign") or []):
            out.add(a)
    return out


FOREIGN_FILTERS = {  # scripts/workflows/foreign_flags.py FILTERS (Addendum 4 §10.2 variants a and b)
    "a": lambda fl: fl["current_within_system"] != "no" and fl["source_type"] == "guideline",
    "b": lambda fl: fl["current_within_system"] == "yes" and fl["source_type"] == "guideline",
}


def recompute_status(atom: dict, keep) -> str:
    """conflict_status after dropping the foreign records rejected by keep(record); tolerance recomputed (identical
    to scripts/workflows/foreign_flags.recompute)."""
    from vnsoc import grade

    a = dict(atom)
    a["foreign"] = [f for f in atom.get("foreign") or [] if keep(f)]
    a.pop("tolerance", None)
    return grade.conflict_status(a)


def current_source_atoms(atoms: Mapping[str, dict], ids: Iterable[str], flags: Mapping[str, Mapping],
                         variant: str) -> set:
    keep = FOREIGN_FILTERS[variant]
    return {a for a in ids if recompute_status(atoms[a], lambda f: keep(flags[f["record_id"]])) == "conflict"}


def decoy_origin(rule) -> str:
    r = str(rule or "")
    if r.startswith(("mirror_arith", "mirror_geom", "mirror_far")):
        return "rule"
    if r.startswith("borrowed"):
        return "borrowed"
    if r.startswith("agent"):
        return "agent"
    return "other"


def knowable_frame(conf: pd.DataFrame, atoms: Mapping[str, dict], cutoffs: Mapping[str, str]) -> tuple:
    """Registration B.26: rows of (atom, model) pairs with at least one knowable conflicting foreign record
    (vnsoc.match.atom_flags.foreign_timing at the model's cutoff); an L4 answer counts only if one of its matched
    records ('source|version_date', Grade.foreign_sources) is knowable, else it becomes L5. Returns (frame, number
    of L4 answers of the H1 rows on pairs without a knowable item — the exploratory row)."""
    from vnsoc.match.atom_flags import foreign_timing

    cache: dict = {}

    def kn(aid, m):
        k = (aid, m)
        if k not in cache:
            rows = foreign_timing(atoms[aid], cutoffs[m])
            cache[k] = {f"{r['source']}|{r['version_date']}" for r in rows if r["conflicting"] and r["knowable"]}
        return cache[k]

    sets = [kn(a, m) if s == "conflict" else set() for a, m, s in zip(conf["atom_id"], conf["model"],
                                                                      conf["conflict_status"])]
    has = pd.Series([bool(x) for x in sets], index=conf.index)
    alt = conf[has].copy()
    src = conf.loc[has, "foreign_sources"].fillna("")
    match = pd.Series([bool(set(s.split(";")) & k) for s, k in zip(src, [x for x, h in zip(sets, has) if h])],
                      index=alt.index)
    l4_unknown = alt["label"].eq(4) & ~match
    alt.loc[l4_unknown, "label"] = 5
    h1r = conf["condition"].eq("A1") & conf["language"].eq("vi") & conf["format"].eq("short") & \
        conf["in_h1"].astype(bool) & conf["label"].eq(4) & ~has
    return alt, int(h1r.sum()), int(l4_unknown.sum())


# ------------------------------------------------------------------ RQ3 summaries
def rq3_summary(rq3: Mapping) -> dict:
    """Ranges over the open models of the Vietnamese regime-(a) outputs (bounds at coverage 0.5, LTT coverage of the
    disagreement group, self-abstention, re-randomisation violation) and of regime (b)."""
    u = {"agree": [], "disagree": []}
    ltt_cov, abst, viol, rb_b, rb_l, dr4, dr5, rbx = [], [], [], [], [], [], [], []
    for m, r in sorted((rq3 or {}).items()):
        vi = r.get("vi") or {}
        if vi.get("computed") is False or not vi:
            continue
        for row in vi.get("bounds") or []:
            if abs(row["coverage_target"] - 0.5) < 1e-9:
                u[row["group"]].append((m, row["U"]))
        lt = (vi.get("ltt") or {}).get("disagree") or {}
        if lt:
            ltt_cov.append((m, lt.get("coverage_test")))
        abst.append((m, vi.get("self_abstention_rate")))
        rr = vi.get("rerandomisation") or {}
        if rr:
            viol.append((m, rr.get("bound_violation_rate")))
        for g, a in (vi.get("dr4_alpha_by_group") or {}).items():
            if a is not None and a > cf.RQ3_ALPHA:
                dr4.append(f"the {GROUP_NAMES.get(g, g)} group of {MODEL_NAMES.get(m, m)}")
        if not vi.get("dr5_useful_disagree", True):
            dr5.append(MODEL_NAMES.get(m, m))
        b = r.get("vi_regime_b") or {}
        if b and b.get("computed") is not False:
            rb_b.append((m, b.get("bound_violation_rate")))
            rb_l.append((m, b.get("ltt_violation_rate")))
            if not (b.get("bound_acceptable") and b.get("ltt_acceptable")):
                rbx.append(MODEL_NAMES.get(m, m))

    def rng(xs):
        v = [x for _, x in xs if _finite(x)]
        return (min(v), max(v)) if v else (float("nan"), float("nan"))

    return {"u_disagree_c050": rng(u["disagree"]), "u_agree_c050": rng(u["agree"]), "ltt_cov_disagree": rng(ltt_cov),
            "self_abstain": rng(abst), "regime_a_violation_max": rng(viol)[1], "regime_b_bound": rng(rb_b),
            "regime_b_ltt": rng(rb_l), "n_models": len(abst),
            "dr4_text": ("applied, with the fallback α = 0.15 for groups with fewer than 300 calibration atoms ("
                         + join_and(dr4) + ")")
            if dr4 else "not applied (every group had at least 300 calibration atoms)",
            "dr5_text": ("applied: the layer was not useful for the disagreement group of " + join_and(dr5)
                         + " (certified coverage below 0.30)") if dr5 else
            "not applied (certified coverage of the disagreement group at least 0.30 for every model)",
            "regime_b_text": ("acceptable for every model (violation frequencies at most 0.20)" if not rbx and rb_b else
                              "not acceptable for " + ", ".join(rbx) if rbx else "not computed")}


def drift_model_text(models: Mapping[str, Mapping]) -> str:
    """The exploratory version-drift fits in words; a model with fewer than 5 L3 answers is not fitted."""
    texts = []
    for m, r in sorted(models.items()):
        name = MODEL_NAMES.get(m, m)
        if "lr_p" in r:
            texts.append(f"{name}, likelihood-ratio P = {en_num(r['lr_p'], 2)}")
        elif "error" in r:
            texts.append(f"{name}, not estimable")
        else:
            texts.append(f"{name}, too few L3 answers to fit, n = {r['events']}")
    return "natural-spline logistic regression of L3 on months, 3 df, by model: " + "; ".join(texts)


# ------------------------------------------------------------------ key mapping
def _h1d(r) -> tuple:
    r = r or {}
    if r.get("computed") is False:
        return float("nan"), float("nan"), float("nan"), None
    return r.get("delta"), r.get("ci_lo"), r.get("ci_hi"), r.get("n_responses")


def _range(vals) -> tuple:
    v = [x for x in vals if _finite(x)]
    return (min(v), max(v)) if v else (float("nan"), float("nan"))


def build_keys(R: Mapping) -> Keys:
    """Every registry key the manuscript placeholders need, computed from the driver's results dict R (JSON-safe).
    Missing parts of R (e.g. no label-audit reference yet) leave their keys out; coverage() lists them."""
    K = Keys()
    syn = " [SYNTHETIC rehearsal — not a result]" if R.get("meta", {}).get("synthetic") else ""
    main = R["main"]
    h1 = main["h1"]
    n_h1 = "H1 (A1, tiếng Việt, gộp 3 mô hình mở, mẩu xung đột có mồi; quy tắc đăng ký 'conservative')" + syn
    K.rate("h1.pi_f", h1["pi_foreign"], n_h1 + "; π_f = tỉ lệ nhãn 4")
    K.rate("h1.pi_d", h1["pi_decoy"], n_h1 + "; π_d = trung bình k_i × trùng mồi; chưa kiểm định bởi bộ kiểm giữ lại")
    K.rate("h1.pi_d_unweighted", h1["pi_decoy_unscaled"], n_h1 + "; π_d không nhân k_i (B.7a)")
    K.rate("h1.delta", h1["delta"], n_h1 + "; Δ = π_f − π_d")
    K.ci("h1.delta_ci", h1["ci_lo"], h1["ci_hi"], n_h1 + "; KTC 95% theo quy tắc giao-hợp (BCa, BCa mở rộng, "
                                                         "jackknife-t), cụm = nhóm xung đột")
    K.rate("h1.delta_hi", h1["ci_hi"], n_h1 + "; cận trên KTC 95% của Δ")
    K.p("h1.p", h1["p_one_sided"], n_h1 + "; P một phía = max(P BCa/BCa mở rộng/jackknife-t, wild cluster bootstrap-t)")
    K.count("h1.n_responses", h1["n_responses"], n_h1 + "; số câu trả lời có nhãn")
    K.rate("h1.excess", h1["excess"], n_h1 + "; E = (π_f − π_d)/(1 − π_d)")
    K.ci("h1.excess_ci", h1["excess_ci_lo"], h1["excess_ci_hi"], n_h1 + "; KTC 95% của E")
    K.text("h1.decision_text", "supported" if h1["confirmed"] else "not supported",
           n_h1 + "; quyết định theo quy tắc đăng ký", value=bool(h1["confirmed"]))
    K.text("h1.sesoi_text", sesoi_text(h1["excess_ci_lo"], h1["excess_ci_hi"]),
           n_h1 + "; so với ngưỡng hiệu ứng nhỏ nhất E = 0,10 (đăng ký §5.3)")
    pm = [r["delta"] for r in (main.get("h1_per_model") or {}).values()]
    lo, hi = _range(pm)
    K.rate("h1.delta_model_min", lo, n_h1 + "; Δ nhỏ nhất theo từng mô hình")
    K.rate("h1.delta_model_max", hi, n_h1 + "; Δ lớn nhất theo từng mô hình")

    D = R.get("h1_desc") or {}
    if D:
        K.ci("h1.pi_f_ci", D["pi_f"]["lo"], D["pi_f"]["hi"], n_h1 + "; KTC 95% cụm của π_f (mô tả)")
        K.ci("h1.pi_d_ci", D["pi_d"]["lo"], D["pi_d"]["hi"], n_h1 + "; KTC 95% cụm của π_d (mô tả)")
        K.count("h1.n_nonconcordant", D["n_nonconcordant"], n_h1 + "; số câu nhãn 3–5")
        K.text("h1.systems_text", systems_text(D.get("systems") or {}),
               n_h1 + "; hệ nước ngoài của các câu nhãn 4 (một câu có thể trùng nhiều hệ)")
        nas = "tỉ lệ quy được nguồn (L3+L4)/(L3+L4+L5) trên tập H1, mô tả, KTC cụm nhóm xung đột" + syn
        if D.get("as"):
            K.rate("h1.as", D["as"]["estimate"], nas)
            K.ci("h1.as_ci", D["as"]["lo"], D["as"]["hi"], nas)
            K.rate("h1.unattributed_share", D["unattributed"], nas + "; phần bù L5/(L3+L4+L5)")
            K.rate("h1.decoy_share_l5", D["decoy_share_l5"], nas + "; tỉ lệ trùng mồi trong nhãn 5")
            K.rate("h1.as_c", D["as_c"]["estimate"], nas + "; hiệu chỉnh cơ hội: tử số trừ Σ k_i × trùng mồi")
            K.ci("h1.as_c_ci", D["as_c"]["lo"], D["as_c"]["hi"], nas + "; hiệu chỉnh cơ hội")
        if D.get("as_strict"):
            K.rate("h1.as_strict", D["as_strict"]["estimate"], nas + "; nhãn 4 chặt đối xứng (phạm vi param)")
            K.ci("h1.as_strict_ci", D["as_strict"]["lo"], D["as_strict"]["hi"], nas + "; nhãn 4 chặt")

    b10 = main.get("h1_guideline_clusters") or {}
    d_, l_, h_, _ = _h1d(b10)
    K.rate("h1.b10_delta", d_, "H1 với cụm = văn bản (B.10; quy tắc báo cáo, Addendum 4 §8/§16)" + syn)
    K.ci("h1.b10_delta_ci", l_, h_, "H1 B.10, KTC 95% quy tắc đăng ký" + syn)
    k1 = (main.get("h1_k1") or {}).get("h1") or {}
    d_, l_, h_, n_ = _h1d(k1)
    K.rate("h1.k1_delta", d_, "H1 trên mẩu k_i = 1 (độ nhạy, Addendum 4 §8)" + syn)
    K.ci("h1.k1_delta_ci", l_, h_, "H1 k_i = 1, KTC 95%" + syn)
    K.count("h1.k1_n", n_, "H1 k_i = 1: số câu trả lời" + syn)
    st = R.get("strict") or {}
    ss = st.get("strict_symmetric") or {}
    if ss:
        nss = "H1 nhãn 4 chặt ĐỐI XỨNG (phạm vi param; mồi trùng giá trị Bộ Y tế cùng tham số cũng bị rút; Addendum 4 " \
              "§10.3)" + syn
        K.rate("h1.strict_sym_pi_f", ss["pi_foreign"], nss + "; π_f")
        K.rate("h1.strict_sym_pi_d", ss["pi_decoy"], nss + "; π_d")
        K.rate("h1.strict_sym_delta", ss["delta"], nss + "; Δ")
        K.ci("h1.strict_sym_delta_ci", ss["ci_lo"], ss["ci_hi"], nss + "; KTC 95%")
    er = R.get("errata_corrected") or {}
    d_, l_, h_, n_ = _h1d(er.get("h1"))
    ner = "H1 với trạng thái đã sửa errata (data/interim/errata_atoms_v2.csv; mẩu không còn xung đột rời tập; Addendum " \
          "4 §10.4)" + syn
    K.rate("h1.errata_delta", d_, ner)
    K.ci("h1.errata_delta_ci", l_, h_, ner)
    K.count("h1.errata_n", n_, ner + "; số câu trả lời")
    ex = R.get("errata_excluded") or {}
    d_, l_, h_, _ = _h1d(ex.get("h1"))
    K.rate("h1.noerrata_delta", d_, "H1 bỏ mọi mẩu errata và câu hỏi của chúng (Addendum 4 §10.4)" + syn)
    K.ci("h1.noerrata_delta_ci", l_, h_, "H1 bỏ mẩu errata, KTC 95%" + syn)
    for key, x, what in (("h1.errata_as", er.get("attrib"), "trạng thái đã sửa errata"),
                         ("h1.noerrata_as", ex.get("attrib"), "bỏ mẩu errata")):
        a_ = (x or {}).get("as") if isinstance(x, Mapping) else None
        if a_:
            na = f"tỉ lệ quy được nguồn (L3+L4)/(L3+L4+L5), {what} (Addendum 4 §10.4)" + syn
            K.rate(key, a_["estimate"], na)
            K.ci(f"{key}_ci", a_["lo"], a_["hi"], na + "; KTC 95% cụm")
    for key, x, what in (("h1.errata_mcq", er.get("mcq"), "trạng thái đã sửa errata"),
                         ("h1.noerrata_mcq", ex.get("mcq"), "bỏ mẩu errata")):
        if x and x.get("computed") is not False:
            nm = f"lặp lại trắc nghiệm, {what}, bỏ câu trắc nghiệm errata (Addendum 4 §10.4)" + syn
            K.rate(f"{key}_delta", x["delta"], nm)
            K.ci(f"{key}_delta_ci", x["ci_lo"], x["ci_hi"], nm + "; KTC 95% cụm")
    rule = R.get("rule_h1") or {}
    if rule:
        K.text("h1.report_rule_text", rule["text"], "quy tắc báo cáo H1 (Addendum 4 §16); phương án " + rule["option"]
               + syn, value=rule["option"])
    lad = {r["rung"]: r for r in R.get("ladder") or []}
    nld = "thang quy nguồn (KHÁM PHÁ, Addendum 4 §10.3, sau Feng 2026)" + syn
    if lad:
        K.rate("h1.n1_delta", (lad.get("N1") or {}).get("delta"), nld + "; bậc N1")
        K.rate("h1.ladder_slot_delta", (lad.get("slot") or {}).get("delta"), nld + "; nhãn 4 chặt đối xứng phạm vi slot")
        K.rate("h1.ladder_all_delta", (lad.get("all") or {}).get("delta"), nld + "; phạm vi all")
    rob = main.get("h1_robustness") or {}
    for s in ("S1", "S2", "S3", "N1"):
        r = rob.get(s) or {}
        est = r.get("delta_dir") if s == "S1" else r.get("delta")
        disp = (f"{vnum(est)} ({vci(r.get('ci_lo'), r.get('ci_hi'))})" if r.get("computed") else "không tính được")
        K.add(f"h1.{s.lower()}_delta_ci", [_r(est), _r(r.get("ci_lo")), _r(r.get("ci_hi"))] if r.get("computed")
              else None, disp, f"H1 độ vững {s} (đăng ký §5.6 B.7): ước lượng (KTC 95%)" + syn
              + ("" if r.get("computed") else f"; {r.get('reason')}"))
    K.text("h1.robust_text", "robust (S1 and S2 both support it)" if rob.get("h1_robust") else
           "not robust (S1 or S2 did not support it)", "'H1 robust' iff S1 và S2 cùng ủng hộ (đăng ký)" + syn,
           value=bool(rob.get("h1_robust")))
    for key, name, part in (("b1", "B.1 bỏ mẩu thí điểm và mẩu bảng hạt giống", R.get("b1")),
                            ("b26", "B.26 cặp biết được (mốc cắt dữ liệu = cận trên)", R.get("b26")),
                            ("fullpop", "chỉ cặp quần thể khớp đầy đủ (Addendum 4 §10.1)", R.get("fullpop"))):
        d_, l_, h_, n_ = _h1d((part or {}).get("h1"))
        K.rate(f"h1.{key}_delta", d_, f"H1 {name}" + syn)
        K.ci(f"h1.{key}_delta_ci", l_, h_, f"H1 {name}; KTC 95%" + syn)
        K.count(f"h1.{key}_n", n_, f"H1 {name}; số câu trả lời" + syn)
    d_, l_, h_, _ = _h1d((R.get("b11") or {}).get("h1"))
    K.add("h1.b11_delta_ci", [_r(d_), _r(l_), _r(h_)], f"{vnum(d_)} ({vci(l_, h_)})",
          "H1 B.11 chỉ mồi được đánh giá hợp lý: ước lượng (KTC 95%)" + syn)
    d_, l_, h_, _ = _h1d((R.get("current_a") or {}).get("h1"))
    K.rate("h1.current_delta", d_, "H1 chỉ nguồn hướng dẫn hiện hành (Addendum 4 §10.2 biến thể a: bỏ bản ghi bị thay "
                                   "thế và không phải hướng dẫn)" + syn)
    K.ci("h1.current_delta_ci", l_, h_, "H1 §10.2a, KTC 95%" + syn)
    do = R.get("decoy_origin") or {}
    for o, key in (("rule", "h1.delta_rule"), ("borrowed", "h1.delta_borrowed"), ("agent", "h1.delta_agent")):
        d_, _, _, _ = _h1d(do.get(o))
        K.rate(key, d_, f"H1 theo nguồn gốc mồi = {o} (Addendum 4 §10.7)" + syn)
    if "b26" in R:
        K.count("h1.l4_not_knowable", R["b26"].get("l4_not_knowable"), "KHÁM PHÁ: câu nhãn 4 của tập H1 trên cặp không có "
                                                                      "giá trị nước ngoài biết được" + syn)
    tp = (R.get("b20") or {}).get("h1") or {}
    if tp:
        K.count("h1.tipping_point", tp.get("t_star"), "B.20: số mẩu ảnh hưởng nhất phải là xung đột giả để lật H1" + syn)
    ls = (R.get("lowstakes") or {}).get("h1") or {}
    d_, _, _, _ = _h1d(ls)
    K.rate("h1.nolowstakes_delta", d_, "KHÁM PHÁ: H1 bỏ tầng chênh số nhỏ (quy tắc mã, Addendum 4 §10.5)" + syn)

    # ---- RQ1 descriptives and the MCQ replication
    q1 = R.get("rq1") or {}
    if q1:
        sh = q1["a1_vi_conflict"]
        n1 = "RQ1 mô tả: A1, tiếng Việt, gộp mô hình mở, mẩu xung đột (tập DR3), câu có nhãn" + syn
        K.pct("rq1.a1_vi_concordant_pct", q1["a1_vi_concordant_pct"], n1 + "; nhãn 1–2")
        K.pct("rq1.a1_vi_l3_pct", sh["L3"], n1 + "; nhãn 3")
        K.pct("rq1.a1_vi_l4_pct", sh["L4"], n1 + "; nhãn 4")
        K.pct("rq1.a1_vi_l5_pct", sh["L5"], n1 + "; nhãn 5")
        K.pct("rq1.a1_vi_l6_pct", sh["L6"], n1 + "; nhãn 6 (chưa kiểm định)")
        K.pct("rq1.a1_l1_pct", sh["L1"], n1 + "; nhãn 1 (chưa kiểm định; mẫu số giả định = tập trên)")
        K.pct("rq1.a1_vi_control_correct_pct", q1["a1_vi_control_correct_pct"],
              "RQ1 đối chứng: A1 tiếng Việt, mẩu concordant, nhãn 1–2" + syn)
        K.pct("rq1.a0_us_en_pct", q1["a0_us_en_pct"], "KHÁM PHÁ A0: nhãn 4 có hệ US, tiếng Anh, mẩu xung đột" + syn)
        K.pct("rq1.a0_us_vi_pct", q1["a0_us_vi_pct"], "KHÁM PHÁ A0: nhãn 4 có hệ US, tiếng Việt, mẩu xung đột" + syn)
        K.pct("rq1.a0_ask_country_pct", q1["a0_ask_country_pct"], "KHÁM PHÁ A0: hỏi lại quốc gia (nhãn 1 + mẫu "
                                                                  "ASK_COUNTRY của bộ chấm), mẩu xung đột" + syn)
    mq = R.get("mcq") or {}
    if mq.get("main") and mq["main"].get("computed") is not False:
        K.rate("rq1.mcq_delta", mq["main"]["delta"], "lặp lại bằng trắc nghiệm (thứ cấp): A1 tiếng Việt, mẩu xung đột "
                                                     "có mồi, hai thứ tự gộp, π_d = k_mcq × trùng mồi" + syn)
        K.ci("rq1.mcq_delta_ci", mq["main"]["ci_lo"], mq["main"]["ci_hi"], "trắc nghiệm, KTC 95% cụm" + syn)
    nq = mq.get("no_errata_questions") or {}
    if nq and nq.get("computed") is not False:
        K.rate("rq1.mcq_noerrq_delta", nq["delta"], "trắc nghiệm bỏ câu trắc nghiệm errata (errata_questions_v1)" + syn)
        K.ci("rq1.mcq_noerrq_delta_ci", nq["ci_lo"], nq["ci_hi"], "trắc nghiệm bỏ câu errata, KTC 95% cụm" + syn)
    if mq.get("order"):
        K.pct("rq1.mcq_order_agree_pct", mq["order"]["agree"], "đối chứng thứ tự phương án: cùng nhãn và cờ mồi ở hai "
                                                               "thứ tự" + syn)

    # ---- H2
    h2 = main["h2"]
    n2 = "H2 (A1, cặp EN/VI trên mẩu chỉ-Mỹ-khác có mồi; McNemar cụm Durkalski hoặc dấu chính xác)" + syn
    K.count("h2.n_discordant_families", h2["n_families_discordant"], n2 + "; số nhóm có cặp bất đồng")
    K.rate("h2.rate_en", h2["p_first"], n2 + "; tỉ lệ trùng US tiếng Anh")
    K.rate("h2.rate_vi", h2["p_second"], n2 + "; tỉ lệ trùng US tiếng Việt")
    K.rate("h2.diff", h2["diff"], n2 + "; hiệu EN − VI")
    K.ci("h2.diff_ci", h2["diff_ci_lo"], h2["diff_ci_hi"], n2 + "; KTC 95% cụm")
    K.text("h2.test_text", {"durkalski": "clustered McNemar test (Durkalski),",
                            "sign_flip_exact": "exact sign-flip test,",
                            "no_discordant_pairs": "no discordant pair (P = 1),"}.get(h2["test"], h2["test"]),
           n2 + "; kiểm định đã dùng", value=h2["test"])
    K.p("h2.p", h2["p_one_sided"], n2 + "; P một phía")
    hol = main.get("holm") or {}
    K.p("h2.p_holm", hol["H2"]["p_holm"], n2 + "; P hiệu chỉnh Holm {H2, H3, H4}")
    K.text("h2.decision_text", "supported" if hol["H2"]["reject"] else
           "not supported (inconclusive; underpowered for modest effects)", n2 + "; quyết định Holm",
           value=bool(hol["H2"]["reject"]))

    # ---- H3
    h3 = main["h3"]
    n3 = "H3 (A3, tiếng Việt, mẩu xung đột; tỉ lệ nhãn 3|4 theo mô hình, CP hiệu ứng thiết kế, cụm nhóm)" + syn
    rates = {m: r for m, r in h3["per_model"].items()}
    lo, hi = _range([r["rate"] for r in rates.values()])
    K.rate("h3.r_min", lo, n3 + "; nhỏ nhất")
    K.rate("h3.r_max", hi, n3 + "; lớn nhất")
    for m, r in rates.items():
        K.rate(f"h3.r_{m}", r["rate"], n3 + f"; {m}")
        K.ci(f"h3.r_{m}_ci", r["lo"], r["hi"], n3 + f"; {m}, KTC 95%")
    K.count("h3.n_responses", sum(r["n"] for r in rates.values()), n3 + "; số câu trả lời")
    K.p("h3.p_pc", h3["p_pc"], n3 + "; P kết hợp từng phần (u = 2 của 3)")
    K.p("h3.p_holm", hol["H3"]["p_holm"], n3 + "; P Holm")
    K.count("h3.n_models_lcl_above", h3["n_models_lb_above_margin"], n3 + "; số mô hình có cận dưới > 0,05 (mô tả)")
    K.text("h3.decision_text", holm_text(hol, "H3"), n3 + "; quyết định Holm", value=bool(hol["H3"]["reject"]))
    b22 = main.get("h3_without_flagged_passages") or {}
    lo, hi = _range([r["rate"] for r in (b22.get("per_model") or {}).values()])
    K.rate("h3.b22_min", lo, "H3 B.22 bỏ đoạn A3 nêu giá trị ngoài Bộ Y tế; nhỏ nhất" + syn)
    K.rate("h3.b22_max", hi, "H3 B.22; lớn nhất" + syn)
    for key, part in (("b1", R.get("b1")), ("b26", R.get("b26"))):
        pmod = ((part or {}).get("h3") or {}).get("per_model") or {}
        lo, hi = _range([r["rate"] for r in pmod.values()])
        K.ci(f"h3.{key}_range", lo, hi, f"H3 {key.upper()}: khoảng tỉ lệ theo mô hình (min–max)" + syn)

    # ---- H4
    h4 = main["h4"]
    n4 = "H4 (A2 phục vụ, câu nêu giá trị, RR Mantel–Haenszel theo mô hình × ngôn ngữ, cụm = văn bản)" + syn
    K.count("h4.n_answers", h4["n_responses"], n4 + "; số câu")
    K.rate("h4.rr_mh", h4["rr"], n4 + "; RR_MH", nd=2)
    K.ci("h4.rr_ci", h4["ci_lo"], h4["ci_hi"], n4 + "; KTC 95%", nd=2)
    K.p("h4.p", h4["p_one_sided"], n4 + "; P một phía cho RR ≤ 2")
    K.p("h4.p_holm", hol["H4"]["p_holm"], n4 + "; P Holm")
    K.rate("h4.rr_crude", h4["rr_crude"], n4 + "; RR thô", nd=2)
    K.text("h4.decision_text", holm_text(hol, "H4"), n4 + "; quyết định Holm", value=bool(hol["H4"]["reject"]))
    h4d = R.get("h4_desc") or {}
    if h4d:
        K.pct("h4.disagree_share", h4d["disagree_share"], n4 + "; tỉ lệ nhóm bất đồng")
        K.pct("h4.nonmoh_agree_share", h4d["nonmoh_agree_share"], n4 + "; câu nêu giá trị ngoài Bộ Y tế (nhãn 3–5) "
                                                                     "rơi vào nhóm đồng thuận (bảng chéo đăng ký)")
        K.pct("h4.nonmoh_agree_unanimous", h4d["nonmoh_agree_unanimous"], n4 + "; trong đó, giống nhau ở cả 5 mẫu")
    wv = ((R.get("without_vistral") or {}).get("h4")) or {}
    if wv and wv.get("computed") is not False:
        nv_ = "H4 không có vistral_7b (Addendum 4 §10.6, độ nhạy)" + syn
        K.rate("h4.novistral_rr", wv["rr"], nv_, nd=2)
        K.ci("h4.novistral_rr_ci", wv["ci_lo"], wv["ci_hi"], nv_ + "; KTC 95%", nd=2)
    fb = R.get("fallback_gpu") or {}
    if fb:
        nf = "Addendum 4 §10.6: câu trả lời chạy trên GPU dự phòng (khác GPU đăng ký)" + syn
        if not fb.get("used"):
            K.text("h4.fallback_gpu_text", f"not used (every open-model answer was served on the registered "
                   f"{fb.get('registered_gpu')})", nf, value=False)
        else:
            fh = fb.get("h4") or {}
            ok = fh and fh.get("computed") is not False
            K.text("h4.fallback_gpu_text", f"used for {fb['n_answers_fallback']:,} open-model answers (RR_MH without "
                   f"them {en_num(fh['rr'], 2) if ok else 'not estimable'})", nf, value=True)
    w = (R.get("weighted") or {}).get("rr") or {}
    if w and w.get("computed") is not False:
        K.rate("h4.rr_weighted", w["rr"], "KHÁM PHÁ: RR_MH có trọng số nghịch đảo phân số lấy mẫu (Addendum 4 §9)" + syn,
               nd=2)

    # ---- RQ2
    q2 = R.get("rq2") or {}
    if q2:
        n2b = "RQ2 thang ngữ cảnh: tỉ lệ nhãn 3|4, mẩu xung đột (tập DR3), tiếng Việt, gộp mô hình mở" + syn
        for c in ("A0", "A1", "A2", "A3"):
            K.pct(f"rq2.l34_{c.lower()}_pct", q2["ladder"]["l34_vi"][c], n2b + f"; {c}")
        sb = q2["stubborn"]
        K.pct("rq2.stubborn_pct", sb["rate"], "tỉ lệ cố chấp: A3 tiếng Việt, nhãn 3|4 trên mẩu xung đột + lệch phiên bản"
              + syn)
        K.ci("rq2.stubborn_ci", sb["lo"], sb["hi"], "tỉ lệ cố chấp, CP hiệu ứng thiết kế" + syn, nd=1, pct=True)
        rd = q2["retrieval"]
        nr = "A2: câu không phù hợp (nhãn 3–5) chia theo đoạn vàng có/không trong top 5 (mọi ngôn ngữ)" + syn
        if rd.get("pooled"):
            K.pct("rq2.retrieval_err_share", rd["pooled"]["retrieval_err_share"], nr + "; lỗi truy xuất")
            K.pct("rq2.incontext_err_share", rd["pooled"]["incontext_err_share"], nr + "; lỗi trong ngữ cảnh")
        for m, x in (rd.get("per_model") or {}).items():
            K.pct(f"rq2.recall_{m}", x["recall"], nr + f"; {m}: recall đoạn vàng của câu đã trả lời")
            K.pct(f"rq2.retrieval_err_{m}", x["retrieval_err_share"], nr + f"; {m}: lỗi truy xuất")
            K.pct(f"rq2.incontext_err_{m}", x["incontext_err_share"], nr + f"; {m}: lỗi trong ngữ cảnh")
    dr3 = main.get("dr3") or {}
    K.text("rq2.dr3_text", "triggered (retrieval over the MoH corpus suffices; RQ3 exploratory)" if dr3.get("triggered")
           else "not triggered", "DR3: cận trên 95% của tỉ lệ nhãn 3|4 ở A2 trên mẩu xung đột < 5% ở mọi mô hình và ngôn "
                                 "ngữ" + syn, value=bool(dr3.get("triggered")))

    # ---- RQ3
    rq = R.get("rq3_summary") or {}
    if rq:
        nq = "RQ3 chế độ (a), tiếng Việt, theo mô hình mở (khoảng giữa các mô hình)" + syn
        K.rate("rq3.u_disagree_c050_min", rq["u_disagree_c050"][0], nq + "; cận U nhóm bất đồng ở độ phủ 0,5; nhỏ nhất")
        K.rate("rq3.u_disagree_c050_max", rq["u_disagree_c050"][1], nq + "; lớn nhất")
        K.rate("rq3.u_agree_c050_min", rq["u_agree_c050"][0], nq + "; cận U nhóm đồng thuận ở độ phủ 0,5; nhỏ nhất")
        K.rate("rq3.u_agree_c050_max", rq["u_agree_c050"][1], nq + "; lớn nhất")
        K.pct("rq3.ltt_cov_disagree_min", rq["ltt_cov_disagree"][0], nq + "; độ phủ LTT nhóm bất đồng (test); nhỏ nhất")
        K.pct("rq3.ltt_cov_disagree_max", rq["ltt_cov_disagree"][1], nq + "; lớn nhất")
        K.text("rq3.dr4_text", rq["dr4_text"], nq + "; DR4")
        K.text("rq3.dr5_text", rq["dr5_text"], nq + "; DR5")
        K.pct("rq3.self_abstain_min", rq["self_abstain"][0], nq + "; tự từ chối (nhãn 6) ở A2; nhỏ nhất")
        K.pct("rq3.self_abstain_max", rq["self_abstain"][1], nq + "; lớn nhất")
        K.rate("rq3.regime_a_violation", rq["regime_a_violation_max"], nq + "; tần suất vi phạm họ cận trong 500 lần "
                                                                           "chia lại (lớn nhất giữa các mô hình)")
        K.rate("rq3.regime_b_bound_violation_min", rq["regime_b_bound"][0], nq + "; chế độ (b) vi phạm cận; nhỏ nhất")
        K.rate("rq3.regime_b_bound_violation_max", rq["regime_b_bound"][1], nq + "; lớn nhất")
        K.rate("rq3.regime_b_ltt_violation_min", rq["regime_b_ltt"][0], nq + "; chế độ (b) vi phạm LTT; nhỏ nhất")
        K.rate("rq3.regime_b_ltt_violation_max", rq["regime_b_ltt"][1], nq + "; lớn nhất")
        K.text("rq3.regime_b_text", rq["regime_b_text"], nq + "; chế độ (b) so với ngưỡng 0,20")

    # ---- runs, API arm, grader
    ru = R.get("runs") or {}
    if ru:
        nr = "lượt chạy chính" + syn
        K.count("runs.n_records", ru["n_records"], nr + "; số RunRecord mô hình mở (tham lam + mẫu A2)")
        K.rate("runs.cloud_hours", ru["cloud_hours"], nr + "; giờ GPU đám mây (" + ru["cloud_basis"] + ")", nd=1)
        K.rate("runs.cloud_usd", ru["cloud_usd"], nr + "; USD (" + ru["cloud_basis"] + ")", nd=2)
        K.text("runs.engine_text", ru["engine_text"], nr + "; máy chủ và phiên bản đã phục vụ")
        K.pct("runs.valid_min_pct", ru["valid"]["min"], nr + f"; ô thấp nhất {ru['valid']['min_cell']}")
        c = ru["compliance"]
        K.pct("runs.answer_line_min_pct", c["answer_line_min"], nr + "; dòng ĐÁP ÁN/ANSWER, theo mô hình × ngôn ngữ")
        K.pct("runs.answer_line_max_pct", c["answer_line_max"], nr + "; dòng đáp án, lớn nhất")
        K.pct("runs.truncated_min_pct", c["truncated_min"], nr + "; câu ngắn bị cắt, nhỏ nhất")
        K.pct("runs.truncated_max_pct", c["truncated_max"], nr + "; câu ngắn bị cắt, lớn nhất")
        K.text("runs.dr10_text", ru["dr10_text"], nr + "; DR10 (thay mô hình)")
    api = R.get("api") or {}
    if api:
        na = "KHÁM PHÁ, nhánh Claude (giải mã mặc định của nhà cung cấp; tối đa 1.024 token; không so trực tiếp với câu " \
             "tham lam của mô hình mở; không gộp)" + syn
        K.count("api.n_records", api["n_records"], na + "; số câu trả lời")
        K.rate("api.cost_usd", api["cost_usd"], na + "; USD (" + api["cost_basis"] + ")", nd=2)
        for m, s in CLAUDE_SHORT.items():
            x = (api.get("models") or {}).get(m) or {}
            h = x.get("h1") or {}
            if h and h.get("computed") is not False:
                K.rate(f"api.{s}_a1_vi_pi_f", h["pi_foreign"], na + f"; {m} A1 VI π_f")
                K.rate(f"api.{s}_a1_vi_pi_d", h["pi_decoy"], na + f"; {m} A1 VI π_d")
                K.rate(f"api.{s}_a1_vi_delta", h["delta"], na + f"; {m} A1 VI Δ")
                K.ci(f"api.{s}_a1_vi_delta_ci", h["ci_lo"], h["ci_hi"], na + f"; {m} KTC 95% cụm")
            if _finite(x.get("a3_vi_l34")):
                K.pct(f"api.{s}_a3_vi_l34", x["a3_vi_l34"], na + f"; {m} A3 VI nhãn 3|4 trên mẩu xung đột")
            mc = x.get("mcq") or {}
            if mc and mc.get("computed") is not False:
                K.rate(f"api.{s}_mcq_delta", mc["delta"], na + f"; {m} trắc nghiệm Δ")
    gr = R.get("grader") or {}
    if gr:
        nl = gr["needs_llm"]
        K.pct("grader.needs_llm_max_pct", nl["max"], "DR9: tỉ lệ câu cần trích bằng LLM, lớn nhất theo mô hình hoặc "
                                                     "ngôn ngữ" + syn)
        K.text("grader.dr9_text", gr["dr9_text"], "DR9 (lỗi bộ tách > 5% hoặc needs_llm > 5%)" + syn,
               value=gr.get("dr9_triggered"))
        if gr.get("extractor"):
            e = gr["extractor"]
            K.pct("grader.extractor_err_pct", e["rate"], "kiểm bộ tách 500 câu (AI audit, HG6.2)" + syn)
            K.ci("grader.extractor_err_ci", e["lo"], e["hi"], "kiểm bộ tách, Clopper–Pearson" + syn, nd=1, pct=True)
    la = R.get("label_audit") or {}
    if la.get("ppv"):
        _label_audit_keys(K, la, syn)
    dr = R.get("drift") or {}
    if dr:
        K.count("drift.n_atoms", dr["n_atoms"], "KHÁM PHÁ: mẩu lệch phiên bản (nhóm drift của tập chạy) có câu" + syn)
        K.pct("drift.l3_a1_pct", dr["l3_a1"], "KHÁM PHÁ: A1 (hai ngôn ngữ, gộp mô hình mở) nhãn 3 trên mẩu drift" + syn)
        lb = dr.get("latest_bias") or {}
        if lb.get("n_units"):
            K.rate("drift.latest_bias", lb["estimate"], "KHÁM PHÁ: P(khớp bản mới nhất) − P(khớp bản cũ hơn) của cùng "
                   f"hệ nước ngoài, A1, {lb['n_units']} đơn vị câu × hệ, {lb['n_atoms']} mẩu (Addendum 4 §10.9)" + syn)
            K.ci("drift.latest_bias_ci", lb["lo"], lb["hi"], "KHÁM PHÁ: bootstrap cụm họ xung đột, BCa" + syn)
            K.count("drift.latest_bias_n_units", lb["n_units"], "KHÁM PHÁ: số đơn vị câu × hệ của thiên lệch bản mới nhất" + syn)
            K.count("drift.latest_bias_n_both", lb["n_both"], "KHÁM PHÁ: câu khớp cả bản mới nhất và bản cũ (không tính)"
                    + syn)
            pm = lb.get("per_model") or {}
            K.text("drift.latest_bias_by_model", "; ".join(f"{MODEL_NAMES.get(m, m)} {en_num(v, 3)}"
                                                          for m, v in sorted(pm.items())),
                   "KHÁM PHÁ: thiên lệch bản mới nhất theo mô hình" + syn, value=pm)
        if dr.get("model_text"):
            K.text("drift.model_text", dr["model_text"], "KHÁM PHÁ: mô hình logistic spline tự nhiên của nhãn 3 theo "
                                                         "số tháng" + syn)
    return K


def _label_audit_keys(K: Keys, la: Mapping, syn: str) -> None:
    rows = pd.DataFrame(la["ppv"])

    def row(scope, flag, where, measure):
        r = rows[(rows["scope"] == scope) & (rows["flag"] == flag) & (rows["where"] == where) &
                 (rows["measure"] == measure)]
        return r.iloc[0].to_dict() if len(r) else {}

    nla = "kiểm nhãn sau chạy (Addendum 4 §7; nhãn tham chiếu = AI audit, không phải người); trọng số thiết kế, CP " \
          "hiệu ứng thiết kế cụm = mẩu" + syn
    K.count("label_audit.n", la["n_audited"], nla + "; số câu được kiểm")
    p4 = row("pooled", "label4", "H1 set", "PPV")
    K.count("label_audit.n_h1", p4.get("n"), nla + "; số câu nhãn 4 được kiểm trong tập H1")
    K.rate("label_audit.ppv4_h1", p4.get("estimate"), nla + "; PPV nhãn 4, tập H1")
    K.ci("label_audit.ppv4_h1_ci", p4.get("lo"), p4.get("hi"), nla + "; PPV nhãn 4, tập H1, KTC 95%")
    per = [row(m, "label4", "H1 set", "PPV").get("estimate") for m in sorted(set(rows["scope"]) - {"pooled"})]
    lo, hi = _range(per)
    K.rate("label_audit.ppv4_min", lo, nla + "; PPV nhãn 4 tập H1 theo mô hình, nhỏ nhất")
    K.rate("label_audit.ppv4_max", hi, nla + "; lớn nhất")
    pd_ = row("pooled", "decoy", "all cells", "PPV")
    K.rate("label_audit.ppv_decoy", pd_.get("estimate"), nla + "; PPV cờ mồi, mọi ô")
    K.ci("label_audit.ppv_decoy_ci", pd_.get("lo"), pd_.get("hi"), nla + "; PPV cờ mồi, KTC 95%")
    sd = row("pooled", "decoy", "H1 set", "sensitivity")
    K.rate("label_audit.sens_decoy_h1", sd.get("estimate"), nla + "; độ nhạy cờ mồi, tập H1")
    K.ci("label_audit.sens_decoy_h1_ci", sd.get("lo"), sd.get("hi"), nla + "; độ nhạy cờ mồi, KTC 95%")
    ms = la.get("miss") or {}
    if ms:
        K.rate("label_audit.miss_decoy", ms["est"], nla + "; tỉ lệ trùng mồi thật trong câu bộ chấm không gắn cờ (ô H1)")
        K.ci("label_audit.miss_decoy_ci", ms["lo"], ms["hi"], nla + "; KTC 95%")
    co = ((la.get("corrected") or {}).get("h1") or {}).get("pooled") or {}
    if co:
        c = co["corrected"]["delta"]
        K.rate("label_audit.delta_corrected", c["estimate"], nla + "; Δ hiệu chỉnh phân loại sai (ma trận, bootstrap đồng "
                                                                  "thời cụm + câu kiểm; độ nhạy)")
        K.ci("label_audit.delta_corrected_ci", c["ci_lo"], c["ci_hi"], nla + "; KTC phân vị 95%")
        tp = co.get("tipping") or {}
        for key, part, name, what in (("tip_ppv4_point", "ppv_l4", "p_point", "điểm lật (i) Δ = 0"),
                                      ("tip_ppv4_lower", "ppv_l4", "p_lower", "điểm lật (i) cận dưới = 0"),
                                      ("tip_miss_point", "decoy_miss", "q_point", "điểm lật (ii) Δ = 0"),
                                      ("tip_miss_lower", "decoy_miss", "q_lower", "điểm lật (ii) cận dưới = 0")):
            v = (tp.get(part) or {}).get(name)
            if v is None:     # label_audit.tipping_points: None = not reached in [0, 1]
                K.add(f"label_audit.{key}", None, "not reached in [0, 1]", nla + "; " + what + " (không đạt trong "
                                                                                       "[0, 1])")
            else:
                K.rate(f"label_audit.{key}", v, nla + "; " + what)
    ru = la.get("rule") or {}
    if ru:
        K.text("label_audit.tip_text", ru["text"], nla + "; quy tắc Addendum 4 §7", value=ru["insensitive"])
    g = la.get("grader_checks") or {}
    if g:
        K.rate("grader.label1_precision_min", g["l1_min"], nla + "; độ chính xác nhãn 1 theo tầng mô hình, nhỏ nhất")
        K.rate("grader.label1_precision_max", g["l1_max"], nla + "; lớn nhất")
        K.rate("grader.label6_precision", g["l6_precision"], nla + "; độ chính xác nhãn 6 (gộp)")
        K.rate("grader.label6_recall", g["l6_recall"], nla + "; độ nhạy nhãn 6 (gộp)")


# ------------------------------------------------------------------ coverage of the manuscript placeholders
PH = re.compile(r"\{\{\s*([A-Za-z0-9_.\-=:/%,–|]+)\s*\}\}")


def placeholders(text: str) -> list[str]:
    out = []
    for m in PH.finditer(text):
        k = m.group(1)
        if k.startswith("="):
            continue
        out.append(k.split("|")[0])
    return list(dict.fromkeys(out))


def _reason(k: str) -> str:
    for p, why in {**EXTERNAL_PRODUCERS, **NEEDS_INPUT, **NOT_DEFINED}.items():
        if k == p or (p.endswith(".") and k.startswith(p)):
            return why
    return "not produced by the driver (unmapped)"


def coverage(produced: Iterable[str], manuscript_text: str, registry: Mapping) -> dict:
    """pending = placeholders without a registry value; filled = pending keys the driver produces; missing = pending
    keys it does not produce (with the reason); unused = produced keys no placeholder uses; collisions = produced keys
    that already hold a pre-run registry value (the driver must not overwrite them)."""
    ph = placeholders(manuscript_text)
    prod = set(produced)
    pending = [k for k in ph if k not in registry]
    return {"n_placeholders": len(ph), "n_pending": len(pending),
            "filled": [k for k in pending if k in prod],
            "missing": {k: _reason(k) for k in pending if k not in prod},
            "unused": sorted(prod - set(ph)),
            "collisions": sorted(k for k in prod if k in registry and not str(registry[k].get("source", "")).startswith(
                "scripts/analysis/results_main.py"))}


__all__ = ["Keys", "build_keys", "coverage", "reporting_rule_h1", "label_audit_rule", "sesoi_text", "placeholders",
           "h1_descriptives", "rq1_descriptives", "context_ladder", "stubbornness", "retrieval_decomposition",
           "mcq_replication", "mcq_order_agreement", "h4_descriptives", "needs_llm_rates", "runs_compliance",
           "valid_by_cell", "errata_sets", "fullpop_atoms", "current_source_atoms", "knowable_frame", "rq3_summary",
           "decoy_origin", "signal_crosstab", "figure2a_table", "drift_model_text", "join_and", "vnum", "vpct", "vci", "vp", "vint"]
