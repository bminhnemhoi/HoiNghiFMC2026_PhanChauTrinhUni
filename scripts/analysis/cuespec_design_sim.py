"""Design simulation of the cue session: the decision rule under BOTH rules, and the A/A control
(review/method_upgrade_2026-12-23/cue_session_spec.md sections 7 and 8; analysis code: vnsoc.analysis.cuespec).
Written by an AI agent. STRUCTURE ONLY: the conflict families and guidelines of the 242 H1 atoms come from the frozen
per-atom table; no model output is read and no answer is simulated from one.

Part 1, the decision rule. One simulated contrast = 3 models x 242 items = 726 paired differences d in {-1, 0, +1}
(cuespec.sim_draw): P(d != 0) = the discordance rate, P(d = +1) - P(d = -1) = the true difference; one standard normal
latent value per pair with two thresholds; the latent value has a guideline component (variance share `share_gl`), and
in the 'nested' set also a family component (0.1) and an item component shared by the three models (0.3). Every
replicate goes through cuespec.estimate, the code of the analysis, ONCE PER RULE: require_gl=False is the
two-condition rule (sign-flip P over guideline clusters and family-cluster interval), require_gl=True the
three-condition rule (also the guideline-cluster interval). The decision counted here is the value `rejects` that this
function returns, and the parts are its `rule_parts`: this script holds no copy of the rule. Which of the two is the
configured rule is read from configs/cuespec.yaml (cuespec.decision_config: analysis.require_guideline_interval).
Size scenarios have an item-weighted true difference of 0. `Limit` = 0.025 + 2 Monte Carlo standard errors of a true
rate of 0.025; a rate is reported as 'at or below the limit' or 'above the limit', nothing more.

Part 2, the A/A control (cuespec.aa_control; reviewer's model of finding A.2 of cue_analysis_verify.md). Every (model,
item) pair has an answer at A0 in one of five classes, drawn independently with the shares AA_SHARES (design values,
not estimates). The answer of the duplicate block A0b is the same answer, except that with probability q it is drawn
again from the same shares. Every outcome then has a true difference of 0. Counted: how often the control fails (at
least one of the four family intervals of A0 - A0b misses zero) at each of the two levels the config may name
(cuespec.AA_LEVELS); the configured one is read from the config (controls.aa.level).

Shortcuts for speed, none changes a number: (1) the sign-flip P is counted by cuespec.sign_flip_fast (the value of
confirmatory.sign_flip_exact, no 2^23 enumeration); (2) the bootstrap weight matrix of confirmatory.cluster_interval
depends only on the seed, the number of clusters and B, so it is drawn once and reused; (3) the two calls of
cuespec.estimate of one replicate ask for the same two intervals, so the second call gets the stored result of the
first. The first --verify replicates of every scenario are computed a second time with the registered functions
untouched (real generator, real cluster_interval, confirmatory.sign_flip_exact) and must be equal bit for bit.

Seeds (fixed): contrast scenarios BASE_SEED + 100000 * scenario index + replicate (the six scenarios with unequal
effects AND guideline dependence are appended last, so the 66 scenarios of the run of 23 December 2026 keep their
index and their draws); A/A scenarios BASE_SEED + 100000 * (1000 + index of q) + replicate. Bootstrap: the registered
seed and B of cuespec (B = 10,000, seed 20261001), in every call.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/cuespec_design_sim.py --workers 4
  ... cuespec_design_sim.py --refresh      # no simulation: the report is written again from the saved JSON; if the
                                           # author changed a decision in configs/cuespec.yaml, the JSON is labelled
                                           # again first (which rule and which A/A level are the configured ones)
  ... cuespec_design_sim.py --fill review/method_upgrade_2026-12-23/cue_session_spec.md experiments/cue/plan_v1.md
                                           # writes the blocks between the design_sim markers of these files
  ... cuespec_design_sim.py --check-fill <the same files>     # exit 1 unless every block equals the saved JSON
  ... cuespec_design_sim.py --put          # writes the registry keys cue.design.* from the saved JSON, nothing else
Output: results/cue/design_sim.json and review/method_upgrade_2026-12-23/cue_design_sim.md (written from the JSON).
In the texts this script writes, one simulated contrast or session is called a 'run' (in the code: a replicate).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):      # one thread per worker process
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import datetime as dt  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import re  # noqa: E402
import statistics  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections.abc import Mapping  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import confirmatory as cf  # noqa: E402
from vnsoc.analysis import cuespec as cs  # noqa: E402

OUT = ROOT / "results" / "cue" / "design_sim.json"
MD = ROOT / "review" / "method_upgrade_2026-12-23" / "cue_design_sim.md"
CONFIG = ROOT / "configs" / "cuespec.yaml"
BASE_SEED = 20261223
SEED_STEP = 100000                                            # replicates per scenario must stay below this
DELTAS = (0.03, 0.05, 0.08, 0.10)
DISCS = (0.10, 0.20)
SHARES_GL = (0.0, 0.1, 0.2, 0.3)
SETS = {"plain": {"share_fam": 0.0, "share_item": 0.0},       # pairs independent given the guideline component
        "nested": {"share_fam": 0.1, "share_item": 0.3}}      # items of a family alike; three models alike on an item
# Nulls with UNEQUAL guideline effects (cuespec.sim_het_delta): the item-weighted difference is exactly 0, but the
# `n_largest` largest guidelines have the difference -neg and all the others a positive one. With share_gl 0 the pairs
# are independent; with share_gl above 0 the pairs of a guideline share a component.
HET = {"het1": {"n_largest": 1, "neg": 0.10}, "het5": {"n_largest": 5, "neg": 0.15}}
HET_DISC = 0.20
NESTED_POWER_GL = (0.0, 0.1)                                  # power in the nested set: these guideline shares only
# The two rules. The value is the argument `require_gl` of cuespec.estimate; the rule itself is in that function.
RULES = {"two": False, "three": True}
RULE_NAME = {"two": "two-condition rule", "three": "three-condition rule"}
PARTS = {"part_sign_flip": "sign_flip", "part_family": "family", "guideline_interval": "guideline"}   # rule_parts keys
PART_NAME = {"part_sign_flip": "sign-flip part alone", "part_family": "family-interval part alone",
             "guideline_interval": "guideline interval alone"}
RATES = tuple(f"rule_{k}" for k in RULES) + tuple(PARTS)
DRAW_KEYS = ("delta", "disc", "share_gl", "share_fam", "share_item")
# A/A control: probability that an answer of the duplicate block is drawn again (finding A.2), and the shares of the
# five answer classes at A0. The shares are DESIGN VALUES chosen for this simulation, not estimates of any model.
AA_QS = (0.02, 0.05, 0.20)
AA_CLASSES = ("moh", "foreign_cued", "foreign", "other_value", "no_value")
AA_SHARES = (0.40, 0.10, 0.10, 0.25, 0.15)
AA_IS = {"cued": ("foreign_cued",), "moh": ("moh",), "foreign": ("foreign_cued", "foreign"), "novalue": ("no_value",)}
AA_SEED_OFFSET = 1000                                         # A/A seeds start above every contrast scenario
AWAITING = "awaiting the author's decision"                   # words of the comment above an undecided config value


def scenarios() -> list[dict]:
    """Fixed order (the order gives the seeds): the 18 size and 48 power scenarios of 23 December 2026, then the six
    size scenarios with unequal guideline effects AND guideline dependence (finding A.1)."""
    out = []
    for s, extra in SETS.items():
        for disc in DISCS:
            for gl in SHARES_GL:
                out.append({"kind": "size", "set": s, "delta": 0.0, "disc": disc, "share_gl": gl, **extra})
    for s, het in HET.items():
        out.append({"kind": "size", "set": s, "delta": 0.0, "disc": HET_DISC, "share_gl": 0.0, "share_fam": 0.0,
                    "share_item": 0.0, "het": dict(het)})
    for s, extra in SETS.items():
        for disc in DISCS:
            for gl in (SHARES_GL if s == "plain" else NESTED_POWER_GL):
                for delta in DELTAS:
                    out.append({"kind": "power", "set": s, "delta": delta, "disc": disc, "share_gl": gl, **extra})
    for s, het in HET.items():                        # appended last: the scenarios above keep their index and seeds
        for gl in SHARES_GL[1:]:
            out.append({"kind": "size", "set": s, "delta": 0.0, "disc": HET_DISC, "share_gl": gl, "share_fam": 0.0,
                        "share_item": 0.0, "het": dict(het)})
    for i, sc in enumerate(out):
        sc["index"] = i
        sc["name"] = f"{sc['kind']}.{sc['set']}.d{round(100 * sc['disc']):02d}.gl{round(10 * sc['share_gl']):02d}" + (
            f".e{round(100 * sc['delta']):02d}" if sc["kind"] == "power" else "")
    return out


def aa_scenarios() -> list[dict]:
    return [{"name": f"aa.q{round(100 * q):02d}", "q": q, "index": i} for i, q in enumerate(AA_QS)]


def _lv(level: float) -> str:
    return f"{float(level):g}"


# ------------------------------------------------------------------ speed: two memos that change no number
_REAL_RNG = np.random.default_rng
_REAL_INTERVAL = cf.cluster_interval


class _MemoRng:
    """Stands in for numpy.random.default_rng(BOOT_SEED) inside confirmatory.cluster_interval. The first draw of that
    function is rng.multinomial(C, p, size=B); it depends only on the seed, C and B, so every replicate with the same
    number of clusters gets the same matrix. The matrix is drawn once by the real generator and reused (about five
    sixths of the run time of the function is this draw). Any other use goes to a real generator, unchanged."""
    cache: dict = {}

    def __init__(self, seed):
        self._seed, self._g = seed, None

    def _gen(self):
        if self._g is None:
            self._g = _REAL_RNG(self._seed)
        return self._g

    def multinomial(self, n, pvals, size=None):
        if self._g is not None or not isinstance(size, int):
            return self._gen().multinomial(n, pvals, size=size)
        key = (self._seed, int(n), np.asarray(pvals, dtype=float).tobytes(), size)
        if key not in self.cache:
            W = _REAL_RNG(self._seed).multinomial(n, pvals, size=size)
            W.setflags(write=False)
            self.cache[key] = W
        return self.cache[key]

    def __getattr__(self, name):
        return getattr(self._gen(), name)


def _memo_rng(seed=None):
    return _MemoRng(seed) if seed == cs.BOOT_SEED else _REAL_RNG(seed)


_INTERVALS: dict = {}


def _memo_interval(M, stat, **kw):
    """Stands in for confirmatory.cluster_interval. The function is deterministic in (M, stat, keyword arguments), and
    the two calls of cuespec.estimate of one replicate (one per rule) ask for the same family and guideline intervals:
    the second call gets the stored result. At most four results are kept."""
    M = np.asarray(M, dtype=float)
    key = (M.shape, M.tobytes(), stat, tuple(sorted(kw.items())))
    if key not in _INTERVALS:
        if len(_INTERVALS) >= 4:
            _INTERVALS.clear()
        _INTERVALS[key] = _REAL_INTERVAL(M, stat, **kw)
    return _INTERVALS[key]


def _patch(on: bool) -> None:
    np.random.default_rng = _memo_rng if on else _REAL_RNG
    cf.cluster_interval = _memo_interval if on else _REAL_INTERVAL
    _INTERVALS.clear()


# ------------------------------------------------------------------ one replicate
def replicate(S: Mapping, scenario: Mapping, seed: int, *, n_boot: int = cs.N_BOOT, flip=cs.sign_flip_fast) -> dict:
    """One simulated contrast, decided under both rules by cuespec.estimate (`rejects`), with the parts that function
    reports (`rule_parts`). Same draw as cuespec.sim_replicate for the same scenario and seed."""
    y = cs.sim_draw(np.random.default_rng(seed), S, **{k: scenario[k] for k in DRAW_KEYS if k in scenario})
    out, r = {}, None
    for name, need in RULES.items():
        r = cs.estimate(S["model"], y, S["family"], S["guideline"], test=True, n_boot=n_boot, flip=flip,
                        require_gl=need)
        if r["require_guideline_interval"] is not need:
            raise RuntimeError("cuespec.estimate did not apply the rule that was asked for")
        out[f"rule_{name}"] = bool(r["rejects"])
    out |= {k: bool(r["rule_parts"][p]) for k, p in PARTS.items()}
    return out | {"est": r["est"], "p_gl": r["p_gl"], "fam_lo": r["lo"], "fam_hi": r["hi"], "gl_lo": r["gl"]["lo"],
                  "gl_hi": r["gl"]["hi"], "k": r["k_nonzero_guidelines"]}


def aa_frame(S: Mapping, q: float, rng: np.random.Generator):
    """Outcome rows of the cells A0 and A0b (the columns cuespec.aa_control reads), the number of pairs whose answer
    class changed and the number of answers drawn again."""
    import pandas as pd

    base = S["aa_base"]
    n, p = len(base["atom_id"]), np.asarray(AA_SHARES, dtype=float)
    first = rng.choice(len(p), size=n, p=p)
    again = rng.random(n) < q
    second = np.where(again, rng.choice(len(p), size=n, p=p), first)
    parts = []
    for cell, lab in (("A0", first), (cs.DUP, second)):
        cols = {o: np.isin(lab, [AA_CLASSES.index(c) for c in AA_IS[o]]).astype(float) for o in cs.OUTCOMES}
        parts.append(pd.DataFrame({**base, "cell": cell, "graded": True, **cols, "value": 1.0 - cols["novalue"]}))
    return pd.concat(parts, ignore_index=True), int(np.sum(first != second)), int(again.sum())


def aa_replicate(S: Mapping, q: float, seed: int, *, n_boot: int = cs.N_BOOT) -> dict:
    """One simulated session with repeat noise only, through cuespec.aa_control at each level of cuespec.AA_LEVELS."""
    d, changed, again = aa_frame(S, q, np.random.default_rng(seed))
    out = {"changed": changed, "again": again}
    for lv in cs.AA_LEVELS:
        r = cs.aa_control(d, n_boot=n_boot, level=lv)
        if r["level"] != lv:
            raise RuntimeError("cuespec.aa_control did not use the level that was asked for")
        out[_lv(lv)] = {"fail": not r["passed"], "outside": sorted(r["outside_zero"]),
                        "limits": [[r["contrasts"][o][k] for k in ("est", "lo", "hi")] for o in cs.OUTCOMES]}
    return out


# ------------------------------------------------------------------ workers
_S: dict = {}
_N_BOOT = cs.N_BOOT
_MEMO = True


def _init(S: dict, n_boot: int, memo: bool = True) -> None:
    global _S, _N_BOOT, _MEMO
    _S, _N_BOOT, _MEMO = S, n_boot, memo
    _patch(memo)


def _same(a, b) -> bool:
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    return a == b or (isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b))


def _job(job: tuple) -> dict:
    """One replicate. With check: the replicate is computed again with the registered functions untouched (real
    generator, real cluster_interval, confirmatory.sign_flip_exact) and every number must be equal, bit for bit."""
    kind, sc, seed, check = job
    if kind == "aa":
        def run(**kw):
            return aa_replicate(_S, sc["q"], seed, n_boot=_N_BOOT)
    else:
        if sc.get("het"):                               # one true difference per pair, item-weighted mean 0
            sc = dict(sc, delta=cs.sim_het_delta(_S, **sc["het"]))

        def run(**kw):
            return replicate(_S, sc, seed, n_boot=_N_BOOT, **kw)
    r = run()
    if check:
        _patch(False)
        try:
            ref = run() if kind == "aa" else run(flip=cs.sign_flip)
        finally:
            _patch(_MEMO)
        r["check_equal"] = _same({k: v for k, v in r.items() if k != "check_equal"}, ref)
    return r


def _rate(rows: list, pick) -> tuple[float, float]:
    n = len(rows)
    r = sum(bool(pick(x)) for x in rows) / n
    return r, math.sqrt(r * (1 - r) / n)


def summarise(sc: dict, rows: list[dict]) -> dict:
    n = len(rows)
    out = {k: sc[k] for k in ("name", "kind", "set", "delta", "disc", "share_gl", "share_fam", "share_item")}
    if sc.get("het"):
        out["het"] = sc["het"]
    out["reps"] = n
    for k in RATES:
        out[k], out[k + "_mcse"] = _rate(rows, lambda x, k=k: x[k])
    out["est_mean"] = sum(x["est"] for x in rows) / n
    out["nonzero_guidelines_mean"] = sum(x["k"] for x in rows) / n
    chk = [x["check_equal"] for x in rows if "check_equal" in x]
    out["checked_against_registered"] = len(chk)
    out["checked_all_equal"] = bool(all(chk))
    if sc["kind"] == "size":
        out["size_limit"] = cs.ALPHA + 2 * math.sqrt(cs.ALPHA * (1 - cs.ALPHA) / n)
        out["within_limit"] = {k: bool(out[k] <= out["size_limit"]) for k in RATES}
    else:                                 # every non-zero pair is +1 when the difference equals the discordance
        out["power_one_by_construction"] = bool(abs(sc["delta"] - sc["disc"]) < 1e-12)
    return out


def summarise_aa(sc: dict, rows: list[dict], n_pairs: int) -> dict:
    n = len(rows)
    out = {"name": sc["name"], "kind": "aa", "q": sc["q"], "reps": n,
           "changed_share_mean": sum(x["changed"] for x in rows) / (n * n_pairs),
           "drawn_again_share_mean": sum(x["again"] for x in rows) / (n * n_pairs), "levels": {}}
    for lv in map(_lv, cs.AA_LEVELS):
        f, se = _rate(rows, lambda x, lv=lv: x[lv]["fail"])
        out["levels"][lv] = {"fail": f, "fail_mcse": se,
                             "outside": {o: _rate(rows, lambda x, lv=lv, o=o: o in x[lv]["outside"])[0]
                                         for o in cs.OUTCOMES}}
    chk = [x["check_equal"] for x in rows if "check_equal" in x]
    out["checked_against_registered"] = len(chk)
    out["checked_all_equal"] = bool(all(chk))
    return out


# ------------------------------------------------------------------ config and structure
def config_state() -> dict:
    """The two values of configs/cuespec.yaml that the author decides (cuespec.decision_config), whether the comment
    above each still says that it awaits the author's decision, and the SHA-256 of the file."""
    dc = cs.decision_config()
    raw = CONFIG.read_bytes()
    lines = raw.decode("utf-8").splitlines()

    def awaiting(start: str) -> bool:
        i = next((n for n, ln in enumerate(lines) if ln.startswith(start)), None)
        above = []
        while i and lines[i - 1].lstrip().startswith("#"):
            i -= 1
            above.append(lines[i])
        return any(AWAITING in ln for ln in above)

    need = bool(dc["require_guideline_interval"])
    return {"file": "configs/cuespec.yaml", "sha256": hashlib.sha256(raw).hexdigest(),
            "require_guideline_interval": need, "configured_rule": next(k for k, v in RULES.items() if v is need),
            "aa_level": float(dc["aa_level"]), "configured_aa_level": _lv(dc["aa_level"]),
            "awaiting_author": {"rule": awaiting("  require_guideline_interval:"), "aa_level": awaiting("    level:")}}


def config_is_current(res: dict) -> bool:
    now, was = config_state(), res.get("config") or {}
    return all(now[k] == was.get(k) for k in ("require_guideline_interval", "aa_level", "awaiting_author"))


def aa_base(S: Mapping, meta, ids) -> dict:
    """Per (model, item) pair, in the order of `S`: the columns of an outcome frame that do not depend on the answer."""
    m, i = meta.loc[list(ids)], S["item"]
    return {"model": np.asarray(cs.MODELS, dtype=object)[np.asarray(S["model"]).astype(int)],
            "atom_id": np.asarray(list(ids), dtype=object)[i],
            "conflict_family": m["conflict_family"].to_numpy(dtype=object)[i],
            "guideline": m["guideline"].to_numpy(dtype=object)[i]}


def structure() -> tuple[dict, dict]:
    """The frozen cluster structure of the H1 atoms (per-atom table only) and its counts."""
    from vnsoc.analysis.build_frame import load_frozen
    from vnsoc.run.posctl import h1_atom_ids

    fz = load_frozen()
    ids = list(h1_atom_ids(fz))
    S = dict(cs.sim_structure(fz.meta, ids))
    S["aa_base"] = aa_base(S, fz.meta, ids)
    import pandas as pd

    span = pd.DataFrame({"f": S["family_code"], "g": S["guideline_code"]}).groupby("f")["g"].nunique()
    info = {"n_items": S["n_items"], "n_models": S["n_models"], "n_pairs": int(len(S["item"])),
            "n_families": S["n_families"], "n_guidelines": S["n_guidelines"], "guideline_sizes": S["guideline_sizes"],
            "families_in_more_than_one_guideline": int((span > 1).sum())}
    return S, info


# ------------------------------------------------------------------ summary (every count of the report)
def _top(xs: list[dict], k: str) -> dict:
    if not xs:
        return {"n_within": 0, "above": [], "max": None, "max_at": None, "max_mcse": None}
    top = max(xs, key=lambda x: x[k])
    above = [x["name"] for x in xs if not x["within_limit"][k]]
    return {"n_within": len(xs) - len(above), "above": above, "max": top[k], "max_at": top["name"],
            "max_mcse": top[k + "_mcse"]}


def summary(scs: list[dict]) -> dict:
    size = [x for x in scs if x["kind"] == "size"]
    power = [x for x in scs if x["kind"] == "power"]
    groups = {"all": size, "equal": [x for x in size if "het" not in x], "unequal": [x for x in size if "het" in x],
              "unequal_independent": [x for x in size if "het" in x and x["share_gl"] == 0],
              "unequal_dependent": [x for x in size if "het" in x and x["share_gl"] > 0]}
    out = {"n_size": len(size), "n_power": len(power),
           "size": {g: {"n": len(xs), **{k: _top(xs, k) for k in RATES}} for g, xs in groups.items()}}
    free = [x for x in power if not x["power_one_by_construction"]]
    P = {"n": len(power), "n_by_construction": len(power) - len(free), "n_free": len(free)}
    if free:
        for rule in RULES:
            k = f"rule_{rule}"
            lo, hi = min(free, key=lambda x: x[k]), max(free, key=lambda x: x[k])
            P[rule] = {"min": lo[k], "min_at": lo["name"], "max": hi[k], "max_at": hi["name"]}
        loss = [x["rule_two"] - x["rule_three"] for x in free]
        worst = max(free, key=lambda x: x["rule_two"] - x["rule_three"])
        P["loss"] = {"max": max(loss), "max_at": worst["name"], "two_at": worst["rule_two"],
                     "three_at": worst["rule_three"], "median": statistics.median(loss),
                     "n_zero": sum(v == 0 for v in loss)}
    out["power"] = P
    return out


def finish(res: dict) -> dict:
    """Derived values of a result: summary, Monte Carlo errors of the replicate counts used, completeness."""
    scs, aas = res["scenarios"], (res.get("aa") or {}).get("scenarios", [])
    res["summary"] = summary(scs)
    a = res["alpha_one_sided"]

    def reps(kind):
        return sorted({x["reps"] for x in scs if x["kind"] == kind})

    mc = {"size_reps": reps("size"), "power_reps": reps("power"), "aa_reps": sorted({x["reps"] for x in aas})}
    if mc["size_reps"]:
        n = min(mc["size_reps"])
        mc |= {"size_se_at_alpha": math.sqrt(a * (1 - a) / n), "size_limit": a + 2 * math.sqrt(a * (1 - a) / n)}
    if mc["power_reps"]:
        mc["power_se_at_half"] = math.sqrt(0.25 / min(mc["power_reps"]))
    if mc["aa_reps"]:
        n = min(mc["aa_reps"])
        mc |= {"aa_se_at_005": math.sqrt(0.05 * 0.95 / n), "aa_se_at_015": math.sqrt(0.15 * 0.85 / n)}
    res["monte_carlo"] = mc
    res["all_checks_equal"] = bool(all(x["checked_all_equal"] for x in scs + aas))
    res["checked_replicates"] = sum(x["checked_against_registered"] for x in scs + aas)
    res["complete"] = bool(res.get("n_boot") == cs.N_BOOT
                           and [x["name"] for x in scs] == [s["name"] for s in scenarios()]
                           and [x["name"] for x in aas] == [s["name"] for s in aa_scenarios()])
    return res


# ------------------------------------------------------------------ the run
def skeleton(info: dict, *, n_boot: int, argv=(), workers: int = 1, verify: int = 0, memo: bool = True) -> dict:
    """A result without scenarios: what was fixed before the first replicate."""
    return {"generated": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
            "command": "PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/cuespec_design_sim.py "
                       + " ".join(argv),
            "what": "design simulation; cluster structure of the H1 atoms only; no model output read",
            "written_by": "an AI agent; no person has checked the script or its output",
            "structure": info, "n_boot": n_boot, "boot_seed": cs.BOOT_SEED, "base_seed": BASE_SEED,
            "alpha_one_sided": cs.ALPHA, "ci_level": cf.CI_LEVEL, "workers": workers, "verify": verify,
            "seed_rule": f"base_seed + {SEED_STEP} * scenario index + run index",
            "rules": {k: {"require_guideline_interval": v, "conditions": cs.rule_conditions(v)}
                      for k, v in RULES.items()},
            "decision_function": "vnsoc.analysis.cuespec.estimate(test=True, require_gl=<rule>)['rejects']",
            "config": config_state(),
            "latent_model": "d = +1 if z > t_hi, -1 if z < t_lo, else 0; z standard normal = sqrt(share_gl) * "
                            "guideline + sqrt(share_fam) * family + sqrt(share_item) * item + sqrt(rest) * pair",
            "sets": SETS, "het": HET, "het_disc": HET_DISC, "scenarios": [],
            "aa": {"function": "vnsoc.analysis.cuespec.aa_control(level=<level>)['passed']",
                   "model": "each (model, item) pair: answer class at A0 drawn independently with the shares below; "
                            "the answer of A0b is the same answer, drawn again from the same shares with probability q",
                   "classes": dict(zip(AA_CLASSES, AA_SHARES)),
                   "outcome_classes": {k: list(v) for k, v in AA_IS.items()},
                   "levels": [_lv(x) for x in cs.AA_LEVELS],
                   "seed_rule": f"base_seed + {SEED_STEP} * ({AA_SEED_OFFSET} + index of q) + run index",
                   "scenarios": []},
            "bootstrap_weights": ("drawn once per number of clusters and reused (same matrix as every call of the "
                                  "registered function draws)" if memo else "drawn in every call")}


def simulate(a) -> dict:
    if max(a.reps_size, a.reps_power, a.reps_aa) >= SEED_STEP:
        raise SystemExit(f"at most {SEED_STEP - 1} replicates per scenario (seed rule)")
    S, info = structure()

    def wanted(name):
        return not a.only or any(name.startswith(p) for p in a.only)

    scs = [s for s in scenarios() if wanted(s["name"])]
    aas = [s for s in aa_scenarios() if wanted(s["name"])]
    res = skeleton(info, n_boot=a.n_boot, argv=a.argv, workers=a.workers, verify=a.verify, memo=not a.no_memo)
    t0 = time.time()

    def pool():
        from concurrent.futures import ProcessPoolExecutor

        return ProcessPoolExecutor(max_workers=a.workers, initializer=_init, initargs=(S, a.n_boot, not a.no_memo))

    ex = pool() if a.workers > 1 else None
    _init(S, a.n_boot, not a.no_memo)

    def run_jobs(jobs, name, chunk):
        nonlocal ex
        for _ in range(2):                        # a replicate depends on its seed only: a broken pool is rebuilt
            if ex is None:
                break
            try:
                return list(ex.map(_job, jobs, chunksize=chunk))
            except Exception as e:  # noqa: BLE001
                print(f"worker pool failed ({type(e).__name__}); scenario {name} is run again", flush=True)
                ex.shutdown(wait=False, cancel_futures=True)
                ex = pool()
        return [_job(j) for j in jobs]

    try:
        for sc in scs:
            reps = a.reps_size if sc["kind"] == "size" else a.reps_power
            jobs = [("contrast", sc, BASE_SEED + SEED_STEP * sc["index"] + r, r < a.verify) for r in range(reps)]
            x = summarise(sc, run_jobs(jobs, sc["name"], 20))
            res["scenarios"].append(x)
            print(f"[{time.time() - t0:7.0f} s] {x['name']:28s} reps {x['reps']:5d}  two {x['rule_two']:.4f}  three "
                  f"{x['rule_three']:.4f}  sign-flip {x['part_sign_flip']:.4f}  family {x['part_family']:.4f}  "
                  f"guideline {x['guideline_interval']:.4f}", flush=True)
            _save(res, a.out)
        for sc in aas:
            jobs = [("aa", sc, BASE_SEED + SEED_STEP * (AA_SEED_OFFSET + sc["index"]) + r, r < a.verify)
                    for r in range(a.reps_aa)]
            x = summarise_aa(sc, run_jobs(jobs, sc["name"], 4), info["n_pairs"])
            res["aa"]["scenarios"].append(x)
            print(f"[{time.time() - t0:7.0f} s] {x['name']:28s} reps {x['reps']:5d}  "
                  + "  ".join(f"fails at {lv} {y['fail']:.4f}" for lv, y in x["levels"].items()), flush=True)
            _save(res, a.out)
    finally:
        if ex:
            ex.shutdown()
        _patch(False)
    res["seconds"] = round(time.time() - t0, 1)
    _save(finish(res), a.out)
    return res


def _save(res: dict, out: Path) -> None:
    """Written to a temporary file and moved: a reader never sees half a file while a run saves after a scenario."""
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    tmp.write_bytes(json.dumps(res, ensure_ascii=False, indent=1).encode("utf-8"))
    for attempt in range(20):                 # Windows: a reader can lock the target for a moment
        try:
            os.replace(tmp, out)
            return
        except PermissionError:
            if attempt == 19:
                raise
            time.sleep(0.25)


# ------------------------------------------------------------------ text (every number comes from the result)
def _f(x, nd=3) -> str:
    return f"{x:.{nd}f}"


def _where(x: dict) -> str:
    """A scenario in words, from its fields."""
    if x.get("het"):
        dep = "pairs independent" if x["share_gl"] == 0 else f"guideline share {_f(x['share_gl'], 1)}"
        return f"`{x['name']}` (unequal guideline effects `{x['set']}`, {dep})"
    s = f"`{x['name']}` (discordance {_f(x['disc'], 2)}, guideline share {_f(x['share_gl'], 1)}"
    s += "" if x["set"] == "plain" else ", family and item components"
    return s + (f", true difference {_f(x['delta'], 2)})" if x["kind"] == "power" else ")")


def _role(res: dict, rule: str) -> str:
    c = res["config"]
    if c["configured_rule"] != rule:
        return "the alternative; not the rule in `configs/cuespec.yaml`"
    return "the rule in `configs/cuespec.yaml`" + (
        ", there as an AI recommendation that awaits the author's decision" if c["awaiting_author"]["rule"] else "")


def _aa_role(res: dict, lv: str) -> str:
    c = res["config"]
    if c["configured_aa_level"] != lv:
        return "the alternative; not the level in `configs/cuespec.yaml`"
    return "the level in `configs/cuespec.yaml`" + (
        ", there as an AI recommendation that awaits the author's decision" if c["awaiting_author"]["aa_level"] else "")


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def size_lines(res: dict, group: str = "all", what: str = "size scenarios", role: bool = True) -> list[str]:
    """One statement per rule: in how many scenarios the rate is at or below the limit, which are above, the largest
    rate and where. A rule is never said to keep its error rate where a scenario is above the limit."""
    S, by = res["summary"]["size"][group], {x["name"]: x for x in res["scenarios"]}
    if not S["n"]:
        return []
    out = []
    for rule in RULES:
        k = f"rule_{rule}"
        t = S[k]
        head = f"**{_cap(RULE_NAME[rule])}**" + (f" ({_role(res, rule)})" if role else "") + ": the rejection rate was "
        top = (f"Largest rate {_f(t['max'], 4)} (Monte Carlo standard error {_f(t['max_mcse'], 4)}) in "
               f"{_where(by[t['max_at']])}; nominal {_f(res['alpha_one_sided'], 3)}.")
        if t["above"]:
            names = ", ".join(f"`{n}` ({_f(by[n][k], 4)})" for n in t["above"])
            out.append(head + f"at or below the limit in {t['n_within']} of {S['n']} {what} and ABOVE the limit in "
                       f"{len(t['above'])}: {names}. There this rule does not keep the one-sided error at the nominal "
                       "level. " + top)
        else:
            out.append(head + f"at or below the limit in {t['n_within']} of {S['n']} {what}. " + top
                       + " This describes the scenarios that were run; it is not a proof for other nulls.")
    return out


def part_lines(res: dict, group: str = "all", what: str = "size scenarios") -> list[str]:
    S, by = res["summary"]["size"][group], {x["name"]: x for x in res["scenarios"]}
    if not S["n"]:
        return []
    out = []
    for k, name in PART_NAME.items():
        t = S[k]
        out.append(f"{_cap(name)}: above the limit in {len(t['above'])} of {S['n']} {what}; largest rate "
                   f"{_f(t['max'], 4)} in {_where(by[t['max_at']])}.")
    return out


def power_lines(res: dict) -> list[str]:
    P, by = res["summary"]["power"], {x["name"]: x for x in res["scenarios"]}
    if not P.get("n_free"):
        return []
    out = []
    for rule in RULES:
        t = P[rule]
        out.append(f"**{_cap(RULE_NAME[rule])}** ({_role(res, rule)}): power between {_f(t['min'], 3)} in "
                   f"{_where(by[t['min_at']])} and {_f(t['max'], 3)} in {_where(by[t['max_at']])}, over the power "
                   f"scenarios whose power is not fixed by construction ({P['n_free']} of {P['n']}).")
    L = P["loss"]
    out.append("The three-condition rule rejects only where the two-condition rule rejects, so its power is never "
               f"higher. Largest difference {_f(L['max'], 3)} in {_where(by[L['max_at']])}: {_f(L['two_at'], 3)} "
               f"against {_f(L['three_at'], 3)}. Median difference over these scenarios {_f(L['median'], 3)}; no "
               f"difference in {L['n_zero']} of {P['n_free']}.")
    return out


def aa_lines(res: dict) -> list[str]:
    A = res.get("aa") or {}
    if not A.get("scenarios"):
        return []
    out = []
    for lv in A["levels"]:
        rates = "; ".join(f"q = {_f(x['q'], 2)}: {_f(x['levels'][lv]['fail'], 3)} (Monte Carlo standard error "
                          f"{_f(x['levels'][lv]['fail_mcse'], 3)})" for x in A["scenarios"])
        out.append(f"**Four intervals at level {lv}** ({_aa_role(res, lv)}): share of simulated sessions with repeat "
                   f"noise only in which the control failed: {rates}.")
    return out


def run_lines(res: dict) -> list[str]:
    mc, out = res["monte_carlo"], []
    if mc["size_reps"]:
        out.append(f"Size scenarios: {_reps(mc['size_reps'])} runs each. Monte Carlo standard error of a true "
                   f"rate of {_f(res['alpha_one_sided'], 3)}: {_f(mc['size_se_at_alpha'], 4)}. Limit = "
                   f"{_f(res['alpha_one_sided'], 3)} + 2 standard errors = {_f(mc['size_limit'], 4)}.")
    if mc["power_reps"]:
        out.append(f"Power scenarios: {_reps(mc['power_reps'])} runs each. Monte Carlo standard error of a rate "
                   f"near 0.5: {_f(mc['power_se_at_half'], 4)}.")
    if mc["aa_reps"]:
        out.append(f"A/A scenarios: {_reps(mc['aa_reps'])} runs each. Monte Carlo standard error of a rate near "
                   f"0.05: {_f(mc['aa_se_at_005'], 4)}; near 0.15: {_f(mc['aa_se_at_015'], 4)}.")
    out.append(f"Bootstrap resamples per interval: {res['n_boot']} (seed {res['boot_seed']}), as registered. "
               f"Run of {res['generated']}, {res.get('seconds', 0):.0f} s on {res.get('workers', 1)} worker "
               "process(es).")
    return out


def _reps(v: list) -> str:
    return str(v[0]) if len(v) == 1 else f"{v[0]} to {v[-1]}"


def model_lines(res: dict) -> list[str]:
    st, A = res["structure"], res.get("aa") or {}
    sets, het = res.get("sets", SETS), res.get("het", HET)
    out = [f"Real cluster structure of the H1 set: {st['n_items']} items, {st['n_families']} conflict families, "
           f"{st['n_guidelines']} guidelines with {st['guideline_sizes']} items; "
           f"{st['families_in_more_than_one_guideline']} families hold items of more than one guideline. "
           f"{st['n_models']} models, so {st['n_pairs']} paired differences per contrast.",
           "One run = one simulated contrast: d in {-1, 0, +1} per (model, item). P(d != 0) is the discordance rate. "
           "P(d = +1) - P(d = -1) is the true difference.",
           "Dependence: one standard normal latent value per pair with two thresholds. `share_gl` is the share of its "
           "variance that all pairs of a guideline have in common. Set `plain`: nothing else is shared. Set `nested`: "
           f"also a family share of {sets['nested']['share_fam']} and an item share of {sets['nested']['share_item']} "
           "(the three models answer one item alike).",
           "Unequal guideline effects (sets " + ", ".join(f"`{k}`" for k in het) + "): the item-weighted true "
           "difference is exactly 0, but the guidelines differ. "
           + " ".join(f"`{k}`: the {v['n_largest']} largest guideline(s) at -{_f(v['neg'], 2)}, all the others at the "
                      "positive value that makes the item-weighted mean 0." for k, v in het.items())
           + f" Discordance {_f(res.get('het_disc', HET_DISC), 2)}. With `share_gl` 0 the pairs are independent; with "
           "`share_gl` above 0 the pairs of a guideline share a component.",
           "Scenario names: `size.<set>.d<discordance x 100>.gl<share_gl x 10>`; a power scenario ends with "
           "`.e<true difference x 100>`."]
    if A.get("scenarios"):
        cl = ", ".join(f"{k} {_f(v, 2)}" for k, v in A["classes"].items())
        out.append(f"A/A control: {A['model']}. Shares of the answer classes (design values, not estimates of any "
                   f"model): {cl}. Outcomes: " + "; ".join(f"`{o}` = {' or '.join(c)}" for o, c in
                                                            A["outcome_classes"].items())
                   + ". Every outcome has a true difference of 0 and the changes are independent across pairs.")
    return out


def _mark(x: dict, rule: str) -> str:
    return "yes" if x["within_limit"][f"rule_{rule}"] else "NO"


def size_table(res: dict, rows: list[dict] | None = None, parts: bool = False) -> list[str]:
    rows = [x for x in res["scenarios"] if x["kind"] == "size"] if rows is None else rows
    head = "| Scenario | Runs | Limit | " + " | ".join(
        f"{_cap(RULE_NAME[r])}: rate (SE) | At or below the limit" for r in RULES)
    head += (" | " + " | ".join(_cap(n) for n in PART_NAME.values()) if parts else "") + " |"
    L = [head, "| --- |" + " --- |" * (head.count("|") - 2)]
    for x in rows:
        s = f"| `{x['name']}` | {x['reps']} | {_f(x['size_limit'], 4)} | " + " | ".join(
            f"{_f(x[f'rule_{r}'], 4)} ({_f(x[f'rule_{r}_mcse'], 4)}) | {_mark(x, r)}" for r in RULES)
        L.append(s + (" | " + " | ".join(_f(x[k], 4) for k in PART_NAME) if parts else "") + " |")
    return L


def power_table(res: dict, parts: bool = False) -> list[str]:
    rows = [x for x in res["scenarios"] if x["kind"] == "power"]
    head = "| Scenario | Runs | " + " | ".join(f"{_cap(RULE_NAME[r])}: power (SE)" for r in RULES)
    head += (" | " + " | ".join(_cap(n) for n in PART_NAME.values()) if parts else "") + " |"
    L = [head, "| --- |" + " --- |" * (head.count("|") - 2)]
    for x in rows:
        a = " (a)" if x["power_one_by_construction"] else ""
        s = f"| `{x['name']}`{a} | {x['reps']} | " + " | ".join(
            f"{_f(x[f'rule_{r}'], 3)} ({_f(x[f'rule_{r}_mcse'], 3)})" for r in RULES)
        L.append(s + (" | " + " | ".join(_f(x[k], 3) for k in PART_NAME) if parts else "") + " |")
    n = sum(x["power_one_by_construction"] for x in rows)
    if n:
        L += ["", f"(a) Scenarios in which the true difference equals the discordance rate ({n} of {len(rows)}): no "
                  "pair is -1, every non-zero pair is +1, and the power is 1 by construction. They carry no "
                  "information about the rule."]
    return L


def aa_table(res: dict) -> list[str]:
    A = res.get("aa") or {}
    if not A.get("scenarios"):
        return ["No A/A scenario was run."]
    head = "| q | Runs | Share of pairs whose answer class changed | " + " | ".join(
        f"Control fails, four intervals at {lv}: rate (SE)" for lv in A["levels"]) + " | " + " | ".join(
        f"Single outcomes outside zero at {lv} (" + ", ".join(cs.OUTCOMES) + ")" for lv in A["levels"]) + " |"
    L = [head, "| --- |" + " --- |" * (head.count("|") - 2)]
    for x in A["scenarios"]:
        L.append(f"| {_f(x['q'], 2)} | {x['reps']} | {_f(x['changed_share_mean'], 3)} | " + " | ".join(
            f"{_f(x['levels'][lv]['fail'], 3)} ({_f(x['levels'][lv]['fail_mcse'], 3)})" for lv in A["levels"])
                 + " | " + " | ".join(", ".join(_f(x["levels"][lv]["outside"][o], 3) for o in cs.OUTCOMES)
                                      for lv in A["levels"]) + " |")
    return L


def _bullets(lines: list[str]) -> list[str]:
    return [f"- {x}" for x in lines]


def _rules_lines(res: dict) -> list[str]:
    return [f"{_cap(RULE_NAME[k])} ({_role(res, k)}): a contrast rejects when all of these hold: "
            + "; ".join(v["conditions"]) + "." for k, v in res["rules"].items()]


def report(res: dict) -> str:
    sc, S = res["scenarios"], res["summary"]["size"]
    size = [x for x in sc if x["kind"] == "size"]
    power = [x for x in sc if x["kind"] == "power"]
    L = ["# Cue session: design simulation of the decision rule (both rules) and of the A/A control", "",
         f"AI-written: the script and this text were written by an AI agent, and no person has checked them. Generated "
         f"{res['generated']} by `scripts/analysis/cuespec_design_sim.py`; this file is written from "
         "`results/cue/design_sim.json` and holds no number that is not in that file. Structure only: no model output "
         "was read and no session exists.", "",
         "## Command", "", "```", res["command"], "```", ""]
    if res.get("relabelled"):
        L += [f"Labelled again from `configs/cuespec.yaml` on {res['relabelled']} (`--refresh`; no new simulation).",
              ""]
    L += ["## The two rules", ""] + _bullets(_rules_lines(res)) + [
        "",
        f"`alpha` is {_f(res['alpha_one_sided'], 3)}, one-sided. The decision counted in this file is the value "
        f"`rejects` of `{res['decision_function']}`, the code of the analysis; the script holds no copy of the rule. "
        "Which rule is filed is the author's decision (spec section 12, decision A).", "",
        "## What was simulated", ""] + _bullets(model_lines(res)) + [
        "- Interval: `confirmatory.cluster_interval`, registered conservative rule, "
        f"B = {res['n_boot']}, seed {res['boot_seed']}, as registered.",
        "- Three shortcuts for speed, none changes a number. The sign-flip P is counted by a meet-in-the-middle "
        "method that gives the value of `confirmatory.sign_flip_exact`. The bootstrap weight matrix of "
        "`cluster_interval` depends only on the seed, the number of clusters and B, so it is drawn once and reused. "
        "The two calls of `estimate` of one run (one per rule) ask for the same intervals, so the second call "
        f"gets the stored result. Check: {res['checked_replicates']} runs (the first {res.get('verify', '')} of "
        "every scenario, A/A scenarios included) were "
        "computed a second time with the registered functions untouched; every decision, estimate, interval limit and "
        "P was " + ("equal bit for bit in all of them." if res.get("all_checks_equal") else "NOT equal in all of them "
                                                                                           "(see the JSON)."),
        f"- Seeds: contrast scenarios {res['seed_rule']}; A/A scenarios {res['aa']['seed_rule']}; base seed "
        f"{res['base_seed']}.", "",
        "## Runs and Monte Carlo error", ""] + _bullets(run_lines(res)) + [""]
    L += ["## Size", "",
          "Rejection rates when the item-weighted true difference is 0. `Limit` = "
          f"{_f(res['alpha_one_sided'], 3)} + 2 Monte Carlo standard errors of a true rate of "
          f"{_f(res['alpha_one_sided'], 3)}. `SE` = Monte Carlo standard error of the rate shown.", ""]
    L += _bullets(size_lines(res)) + [""]
    for g, title, what in (("equal", "Every guideline has a true difference of 0", "scenarios with equal effects"),
                           ("unequal", "Unequal guideline effects, item-weighted difference 0",
                            "scenarios with unequal effects")):
        rows = [x for x in size if ("het" in x) == (g == "unequal")]
        if not rows:
            continue
        L += [f"### {title}", ""]
        if g == "unequal":
            L += ["The estimand of a contrast is the item-weighted mean difference. Here it is exactly 0, but the "
                  "guidelines differ: the largest guidelines have a negative difference and all the others a positive "
                  "one (discordance " + _f(res.get("het_disc", HET_DISC), 2) + "; pairs independent at share_gl 0, a "
                  "shared guideline component otherwise). The sign-flip statistic weights the guidelines equally, so "
                  "it sees mostly positive guidelines; with a shared guideline component the family interval is too "
                  "narrow at the same time.", ""]
        L += size_table(res, rows, parts=True) + [""] + _bullets(size_lines(res, g, what, role=False)) + _bullets(
            part_lines(res, g, what)) + [""]
        if g == "unequal":
            for h, hw in (("unequal_independent", "scenarios with unequal effects and independent pairs"),
                          ("unequal_dependent", "scenarios with unequal effects and a shared guideline component")):
                if S[h]["n"]:
                    L += [f"Of these, the {hw}:", ""] + _bullets(size_lines(res, h, hw, role=False)) + [""]
    L += ["## Power", ""] + _bullets(power_lines(res)) + ["", "Every power scenario:", ""] + power_table(res, True)
    for s, gl, title in (("plain", 0.0, "no shared component (set plain, share_gl 0)"),
                         ("nested", 0.1, "family and item components and a guideline share of 0.1 (set nested)")):
        for rule in RULES:
            L += ["", f"### Power of the {RULE_NAME[rule]}: {title}", "",
                  "| Discordance | " + " | ".join(f"difference {_f(d, 2)}" for d in DELTAS) + " |",
                  "| --- |" + " --- |" * len(DELTAS)]
            for disc in DISCS:
                cells = []
                for d in DELTAS:
                    x = next((y for y in power if y["set"] == s and y["share_gl"] == gl and y["disc"] == disc
                              and y["delta"] == d), None)
                    cells.append("not run" if x is None else _f(x[f"rule_{rule}"], 3)
                                 + (" (a)" if x["power_one_by_construction"] else ""))
                L.append(f"| {_f(disc, 2)} | " + " | ".join(cells) + " |")
    L += ["", "## A/A control", "",
          "Share of simulated sessions with nothing wrong (repeat noise only) in which the control fails, that is, at "
          "least one of the four family intervals of A0 - A0b misses zero. A failed control ends the fixed sequence "
          "(sentence F0), and the analysis runs once.", ""] + _bullets(aa_lines(res)) + [""] + aa_table(res)
    L += ["", "## Reading and limits", "",
          "- A rate at or below its limit is not a proof that a rule keeps its error rate in that scenario: the limit "
          "allows two Monte Carlo standard errors, and it is not adjusted for the number of scenarios. A rate above "
          "the limit in one scenario can be chance when it is close to the limit; the tables give every rate with its "
          "standard error.",
          "- The scenarios are a grid of nulls, not all nulls. The six scenarios with unequal effects and a shared "
          "guideline component were added because an independent check found the two-condition rule above its "
          "nominal level there (`cue_analysis_verify.md`, finding A.1).",
          "- The sign-flip statistic is the unweighted sum of the guideline means. A guideline with one item weighs as "
          "much as the guideline with 49 items. The sign-flip part tests that the guideline means are symmetric about "
          "zero; the two interval parts test the item-weighted mean. They agree when every guideline has the same "
          "true difference.",
          "- The guideline-cluster interval has 23 clusters of very unequal size. Alone it is not a test with a "
          "guaranteed level (see its column); in the three-condition rule it is one condition of three.",
          "- The sentence 'specific to the named guideline' needs C2 and C2g together. Its probability is at most the "
          "smaller of the two single powers. It was not simulated: the dependence between the two contrasts is "
          "unknown.",
          "- The true differences, discordance rates, variance shares and answer-class shares are design values, not "
          "estimates. No value of this session is known.",
          "- The A/A model has one set of answer-class shares and independent changes. With few changed answers the "
          "intervals are discrete, so the failure rates depend on the shares; repeat noise that is shared inside an "
          "item or a guideline was not simulated.",
          "- The latent model is one choice among many.",
          "- Model outputs, the grader and missing answers play no part in this simulation.", ""]
    return "\n".join(L)


# ------------------------------------------------------------------ blocks for the spec and the plan text
BEGIN = ("<!-- BEGIN design_sim:{name} (written from results/cue/design_sim.json by "
         "scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->")
END = "<!-- END design_sim:{name} -->"
_BLOCK = re.compile(r"(<!-- BEGIN design_sim:([a-z_]+) [^\n]*?-->)\r?\n.*?(<!-- END design_sim:\2 -->)", re.S)


def blocks(res: dict) -> dict[str, str]:
    """Named pieces of text for the spec and the plan, every number from the result."""
    out = {
        "run": _bullets(run_lines(res) + [
            f"Checked against the registered functions: {res['checked_replicates']} runs, "
            + ("all equal bit for bit." if res.get("all_checks_equal") else "NOT all equal."),
            "Numbers: `results/cue/design_sim.json`; full report: "
            "`review/method_upgrade_2026-12-23/cue_design_sim.md`; script: `scripts/analysis/cuespec_design_sim.py`."]),
        "model": _bullets(model_lines(res)),
        "size_summary": _bullets(size_lines(res) + size_lines(
            res, "unequal_dependent", "scenarios with unequal effects and a shared guideline component", role=False)),
        "size_table": size_table(res),
        "power_summary": _bullets(power_lines(res)),
        "power_table": power_table(res),
        "aa_summary": _bullets(aa_lines(res)),
        "aa_table": aa_table(res),
    }
    return {k: "\n".join(v) for k, v in out.items()}


def fill_text(text: str, blk: Mapping[str, str]) -> tuple[str, list[str]]:
    """`text` with every marked block replaced by its piece of `blk` (line ends of the text kept), and the names."""
    nl, found = ("\r\n" if "\r\n" in text else "\n"), []

    def sub(m):
        name = m.group(2)
        if name not in blk:
            raise SystemExit(f"unknown block design_sim:{name}")
        found.append(name)
        return m.group(1) + nl + blk[name].replace("\n", nl) + nl + m.group(3)

    return _BLOCK.sub(sub, text), found


def keys(res: dict) -> list[tuple]:
    note = ("cue session, DESIGN SIMULATION on the cluster structure of the H1 atoms (no model output); "
            f"B = {res['n_boot']}; ")
    c, S = res["config"], res["summary"]

    def vi(x, nd=3):
        return _f(x, nd).replace(".", ",")

    out = [("cue.design.rule", c["configured_rule"], RULE_NAME[c["configured_rule"]],
            note + "rule named by configs/cuespec.yaml when the simulation was labelled"),
           ("cue.design.n_size", S["n_size"], str(S["n_size"]), note + "size scenarios"),
           ("cue.design.n_power", S["n_power"], str(S["n_power"]), note + "power scenarios")]
    for rule in RULES:
        k, t = f"rule_{rule}", S["size"]["all"][f"rule_{rule}"]
        out += [(f"cue.design.{rule}.size_max", round(t["max"], 4), vi(t["max"]),
                 note + f"{RULE_NAME[rule]}: largest rejection rate at a true difference of 0 (scenario "
                        f"{t['max_at']})"),
                (f"cue.design.{rule}.size_within", t["n_within"], str(t["n_within"]),
                 note + f"{RULE_NAME[rule]}: size scenarios with a rejection rate at or below 0.025 + 2 Monte Carlo "
                        "standard errors")]
        for x in res["scenarios"]:
            out.append((f"cue.design.{rule}.{x['name']}", round(x[k], 4), vi(x[k]),
                        note + f"{x['kind']} of the {RULE_NAME[rule]}: discordance {x['disc']}, guideline share "
                               f"{x['share_gl']}, set {x['set']}, true difference {x['delta']}, {x['reps']} "
                               "simulation runs"))
    for x in res["aa"]["scenarios"]:
        for lv, y in x["levels"].items():
            out.append((f"cue.design.aa.l{lv.split('.')[-1]}.q{round(100 * x['q']):02d}", round(y["fail"], 4),
                        vi(y["fail"]), note + f"A/A control, four intervals at level {lv}: share of simulated sessions "
                        f"with repeat noise only (q = {x['q']}) in which the control fails, {x['reps']} runs"))
    return out


def _saved(a, why: str) -> dict:
    if not a.out.exists():
        raise SystemExit(f"{why} needs the saved simulation {a.out}")
    res = json.loads(a.out.read_text(encoding="utf-8"))
    if a.out.resolve() == OUT.resolve() and not res.get("complete"):
        raise SystemExit(f"{why} needs the complete saved simulation with the fixed number of resamples")
    return res


def main(argv=None) -> int:  # noqa: C901
    ap = argparse.ArgumentParser(prog="cuespec_design_sim")
    ap.add_argument("--reps-size", type=int, default=5000)
    ap.add_argument("--reps-power", type=int, default=2000)
    ap.add_argument("--reps-aa", type=int, default=2000)
    ap.add_argument("--n-boot", type=int, default=cs.N_BOOT)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--verify", type=int, default=1,
                    help="replicates per scenario computed a second time with the registered functions untouched")
    ap.add_argument("--no-memo", action="store_true", help="no shortcut: weights and intervals in every call (slow)")
    ap.add_argument("--only", nargs="*", help="scenario name prefixes (for a partial run; not for the report)")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--md", type=Path, default=MD)
    ap.add_argument("--put", action="store_true", help="write the keys cue.design.* from the saved JSON, nothing else")
    ap.add_argument("--refresh", action="store_true", help="no simulation: label the saved JSON again from "
                    "configs/cuespec.yaml and write the report again")
    ap.add_argument("--fill", nargs="+", type=Path, metavar="FILE", help="write the design_sim blocks of these files "
                    "from the saved JSON")
    ap.add_argument("--check-fill", nargs="+", type=Path, metavar="FILE", help="exit 1 unless every design_sim block "
                    "of these files equals the saved JSON")
    a = ap.parse_args(argv)
    a.argv = list(sys.argv[1:] if argv is None else argv)
    if sum(bool(x) for x in (a.put, a.refresh, a.fill, a.check_fill)) > 1:
        raise SystemExit("one of --put, --refresh, --fill, --check-fill at a time")
    if a.refresh:
        res = _saved(a, "--refresh")
        if not config_is_current(res):
            res["config"] = config_state()
            res["relabelled"] = dt.datetime.now().astimezone().isoformat(timespec="seconds")
        _save(finish(res), a.out)
        a.md.write_bytes(report(res).encode("utf-8"))
        print(f"configured: rule {res['config']['configured_rule']}, A/A level "
              f"{res['config']['configured_aa_level']}; labelled again: {res.get('relabelled', 'no, nothing changed')}"
              f"\n{a.out}\n{a.md}")
        return 0
    if a.put or a.fill or a.check_fill:
        res = _saved(a, "--put, --fill and --check-fill")
        if not config_is_current(res):
            raise SystemExit("the saved simulation names another configured rule or A/A level than "
                             "configs/cuespec.yaml does now: run --refresh first")
    if a.put:
        if a.out.resolve() != OUT.resolve():
            raise SystemExit("--put needs the complete saved simulation with the fixed number of resamples")
        for k, v, disp, note in keys(res):
            print(f"  {k} = {disp}")
            numbers.put(k, v, disp, note=note)
        return 0
    if a.fill or a.check_fill:
        blk, bad = blocks(res), []
        for p in a.fill or a.check_fill:
            old = p.read_bytes().decode("utf-8")
            new, found = fill_text(old, blk)
            if not found:
                raise SystemExit(f"{p}: no design_sim block marker")
            if a.fill and new != old:
                p.write_bytes(new.encode("utf-8"))
            if a.check_fill and new != old:
                bad.append(str(p))
            print(f"{p}: {len(found)} blocks ({', '.join(found)})" + ("" if new == old else
                                                                      ", written" if a.fill else ", DIFFERENT"))
        if bad:
            print("blocks that do not equal the saved JSON: " + ", ".join(bad))
        return 1 if bad else 0
    if a.only and (a.out.resolve() == OUT.resolve() or a.md.resolve() == MD.resolve()):
        raise SystemExit("a partial run (--only) must name its own --out and --md")
    res = simulate(a)
    a.md.parent.mkdir(parents=True, exist_ok=True)
    a.md.write_bytes(report(res).encode("utf-8"))
    for line in size_lines(res) + aa_lines(res):
        print(line)
    print(f"fast count and memos equal to the registered functions: {res['all_checks_equal']}; complete: "
          f"{res['complete']}")
    print(f"{a.out}\n{a.md}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
