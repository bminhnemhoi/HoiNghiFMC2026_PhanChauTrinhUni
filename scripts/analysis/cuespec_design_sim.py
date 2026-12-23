"""Design simulation of the decision rule of the cue session (review/method_upgrade_2026-12-23/cue_session_spec.md
section 7; analysis code: vnsoc.analysis.cuespec). STRUCTURE ONLY: the conflict families and guidelines of the 242 H1
atoms come from the frozen per-atom table; no model output is read and no answer is simulated from one.

One simulated contrast = 3 models x 242 items = 726 paired differences d in {-1, 0, +1} (cuespec.sim_draw):
P(d != 0) = the discordance rate, P(d = +1) - P(d = -1) = the true difference; one standard normal latent value per
pair with two thresholds; the latent value has a guideline component (variance share `share_gl`), and in the 'nested'
set also a family component (0.1) and an item component shared by the three models (0.3). Every replicate goes through
cuespec.estimate, the code of the analysis: confirmatory.cluster_interval as registered (B = 10,000, seed 20261001,
conservative rule) and the exact sign-flip P over guideline clusters. The sign-flip P is counted by
cuespec.sign_flip_fast (same value, no 2^23 enumeration); the first --verify replicates of every scenario are checked
against confirmatory.sign_flip_exact through cuespec.sign_flip.

Reported per scenario: rejection rate of the rule (both parts), of each part alone, and of a guideline-cluster interval
alone (comparator). Size scenarios have a true difference of 0. The rule 'holds its size' in a scenario when its
rejection rate is at most 0.025 + 2 Monte Carlo standard errors.

  PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/cuespec_design_sim.py --workers 10
  ... cuespec_design_sim.py --put          # also writes the registry keys cue.design.* from the saved JSON
Output: results/cue/design_sim.json and review/method_upgrade_2026-12-23/cue_design_sim.md.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):      # one thread per worker process
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import datetime as dt  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from vnsoc import numbers  # noqa: E402
from vnsoc.analysis import cuespec as cs  # noqa: E402

OUT = ROOT / "results" / "cue" / "design_sim.json"
MD = ROOT / "review" / "method_upgrade_2026-12-23" / "cue_design_sim.md"
BASE_SEED = 20261223
DELTAS = (0.03, 0.05, 0.08, 0.10)
DISCS = (0.10, 0.20)
SHARES_GL = (0.0, 0.1, 0.2, 0.3)
SETS = {"plain": {"share_fam": 0.0, "share_item": 0.0},       # pairs independent given the guideline component
        "nested": {"share_fam": 0.1, "share_item": 0.3}}      # items of a family alike; three models alike on an item
# Nulls with UNEQUAL guideline effects (cuespec.sim_het_delta): the item-weighted difference is exactly 0, but the
# `n_largest` largest guidelines have the difference -neg and all the others a positive one. Pairs are independent.
HET = {"het1": {"n_largest": 1, "neg": 0.10}, "het5": {"n_largest": 5, "neg": 0.15}}
HET_DISC = 0.20
NESTED_POWER_GL = (0.0, 0.1)                                  # power in the nested set: these guideline shares only
RATES = ("rule", "part_sign_flip", "part_family", "guideline_interval")


def scenarios() -> list[dict]:
    """Fixed order (the order gives the seeds): size scenarios, then power scenarios."""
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
    for i, sc in enumerate(out):
        sc["index"] = i
        sc["name"] = f"{sc['kind']}.{sc['set']}.d{round(100 * sc['disc']):02d}.gl{round(10 * sc['share_gl']):02d}" + (
            f".e{round(100 * sc['delta']):02d}" if sc["kind"] == "power" else "")
    return out


# ------------------------------------------------------------------ speed: the bootstrap weights are drawn once
_REAL_RNG = np.random.default_rng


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


# ------------------------------------------------------------------ workers
_S: dict = {}
_N_BOOT = cs.N_BOOT
_MEMO = True


def _init(S: dict, n_boot: int, memo: bool = True) -> None:
    global _S, _N_BOOT, _MEMO
    _S, _N_BOOT, _MEMO = S, n_boot, memo
    np.random.default_rng = _memo_rng if memo else _REAL_RNG


def _same(a, b) -> bool:
    return a == b or (isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b))


def _job(job: tuple) -> dict:
    """One replicate. With check: the replicate is computed again with the registered functions untouched (real
    generator, confirmatory.sign_flip_exact) and every number must be equal, bit for bit."""
    sc, seed, check = job
    if sc.get("het"):                                   # one true difference per pair, item-weighted mean 0
        sc = dict(sc, delta=cs.sim_het_delta(_S, **sc["het"]))
    r = cs.sim_replicate(_S, sc, seed, n_boot=_N_BOOT)
    if check:
        np.random.default_rng = _REAL_RNG
        try:
            ref = cs.sim_replicate(_S, sc, seed, n_boot=_N_BOOT, flip=cs.sign_flip)
        finally:
            np.random.default_rng = _memo_rng if _MEMO else _REAL_RNG
        r["check_equal"] = all(_same(r[k], ref[k]) for k in ref)
    return r


def summarise(sc: dict, rows: list[dict]) -> dict:
    n = len(rows)
    out = {k: sc[k] for k in ("name", "kind", "set", "delta", "disc", "share_gl", "share_fam", "share_item")}
    if sc.get("het"):
        out["het"] = sc["het"]
    out["reps"] = n
    for k in RATES:
        r = sum(bool(x[k]) for x in rows) / n
        out[k] = r
        out[k + "_mcse"] = math.sqrt(r * (1 - r) / n)
    out["est_mean"] = sum(x["est"] for x in rows) / n
    out["nonzero_guidelines_mean"] = sum(x["k"] for x in rows) / n
    chk = [x["check_equal"] for x in rows if "check_equal" in x]
    out["checked_against_registered"] = len(chk)
    out["checked_all_equal"] = bool(all(chk))
    if sc["kind"] == "size":
        out["size_limit"] = cs.ALPHA + 2 * math.sqrt(cs.ALPHA * (1 - cs.ALPHA) / n)
        out["holds_size"] = bool(out["rule"] <= out["size_limit"])
    return out


def structure() -> tuple[dict, dict]:
    """The frozen cluster structure of the H1 atoms (per-atom table only) and its counts."""
    from vnsoc.analysis.build_frame import load_frozen
    from vnsoc.run.posctl import h1_atom_ids

    fz = load_frozen()
    ids = h1_atom_ids(fz)
    S = cs.sim_structure(fz.meta, ids)
    import pandas as pd

    span = pd.DataFrame({"f": S["family_code"], "g": S["guideline_code"]}).groupby("f")["g"].nunique()
    info = {"n_items": S["n_items"], "n_models": S["n_models"], "n_pairs": int(len(S["item"])),
            "n_families": S["n_families"], "n_guidelines": S["n_guidelines"], "guideline_sizes": S["guideline_sizes"],
            "families_in_more_than_one_guideline": int((span > 1).sum())}
    return S, info


def simulate(a) -> dict:
    S, info = structure()
    scs = [s for s in scenarios() if not a.only or any(s["name"].startswith(p) for p in a.only)]
    res = {"generated": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
           "command": "PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/cuespec_design_sim.py "
                      + " ".join(a.argv),
           "what": "design simulation; cluster structure of the H1 atoms only; no model output read",
           "structure": info, "n_boot": a.n_boot, "base_seed": BASE_SEED, "alpha_one_sided": cs.ALPHA,
           "seed_rule": "base_seed + 100000 * scenario index + replicate",
           "rule": "rejects = (exact sign-flip P over guideline clusters < 0.025) and (lower limit of the registered "
                   "conservative family-cluster interval > 0)",
           "latent_model": "d = +1 if z > t_hi, -1 if z < t_lo, else 0; z standard normal = sqrt(share_gl) * guideline "
                           "+ sqrt(share_fam) * family + sqrt(share_item) * item + sqrt(rest) * pair",
           "sets": SETS, "scenarios": []}
    res["bootstrap_weights"] = ("drawn once per number of clusters and reused (same matrix as every call of the "
                                "registered function draws)" if not a.no_memo else "drawn in every call")
    t0 = time.time()

    def pool():
        from concurrent.futures import ProcessPoolExecutor

        return ProcessPoolExecutor(max_workers=a.workers, initializer=_init, initargs=(S, a.n_boot, not a.no_memo))

    ex = pool() if a.workers > 1 else None
    _init(S, a.n_boot, not a.no_memo)
    try:
        for sc in scs:
            reps = a.reps_size if sc["kind"] == "size" else a.reps_power
            jobs = [(sc, BASE_SEED + 100000 * sc["index"] + r, r < a.verify) for r in range(reps)]
            rows = None
            for _ in range(2):                    # a replicate depends on its seed only: a broken pool is rebuilt
                if ex is None:
                    break
                try:
                    rows = list(ex.map(_job, jobs, chunksize=20))
                    break
                except Exception as e:  # noqa: BLE001
                    print(f"worker pool failed ({type(e).__name__}); scenario {sc['name']} is run again", flush=True)
                    ex.shutdown(wait=False, cancel_futures=True)
                    ex = pool()
            if rows is None:
                rows = [_job(j) for j in jobs]
            res["scenarios"].append(summarise(sc, rows))
            x = res["scenarios"][-1]
            print(f"[{time.time() - t0:7.0f} s] {x['name']:28s} reps {x['reps']:5d}  rule {x['rule']:.4f}  "
                  f"sign-flip {x['part_sign_flip']:.4f}  family {x['part_family']:.4f}", flush=True)
            _save(res, a.out)
    finally:
        if ex:
            ex.shutdown()
        np.random.default_rng = _REAL_RNG
    size = [x for x in res["scenarios"] if x["kind"] == "size"]
    if size:
        res["size_max"] = max(x["rule"] for x in size)
        res["holds_size_everywhere"] = bool(all(x["holds_size"] for x in size))
    res["all_checks_equal"] = bool(all(x["checked_all_equal"] for x in res["scenarios"]))
    res["seconds"] = round(time.time() - t0, 1)
    _save(res, a.out)
    return res


def _save(res: dict, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(json.dumps(res, ensure_ascii=False, indent=1).encode("utf-8"))


# ------------------------------------------------------------------ report
def _f(x, nd=3) -> str:
    return f"{x:.{nd}f}"


def report(res: dict) -> str:
    st, sc = res["structure"], res["scenarios"]
    size = [x for x in sc if x["kind"] == "size"]
    power = [x for x in sc if x["kind"] == "power"]
    L = ["# Cue session: design simulation of the decision rule", "",
         f"AI-written. Generated {res['generated']} by `scripts/analysis/cuespec_design_sim.py`. "
         "Structure only: no model output was read and no session exists.", "",
         "## Command", "", "```", res["command"], "```", "",
         f"Run time {res.get('seconds', 0):.0f} s. Numbers: `results/cue/design_sim.json`.", "",
         "## What was simulated", "",
         f"- Real cluster structure of the H1 set: {st['n_items']} items, {st['n_families']} conflict families, "
         f"{st['n_guidelines']} guidelines with {st['guideline_sizes']} items; "
         f"{st['families_in_more_than_one_guideline']} families hold items of more than one guideline. "
         f"{st['n_models']} models, so {st['n_pairs']} paired differences per contrast.",
         "- One contrast per replicate: d in {-1, 0, +1} per (model, item). P(d != 0) is the discordance rate. "
         "P(d = +1) - P(d = -1) is the true difference.",
         "- Dependence: one standard normal latent value per pair with two thresholds. `share_gl` is the share of its "
         "variance that all pairs of a guideline have in common. Set `plain`: nothing else is shared. Set `nested`: "
         f"also a family share of {SETS['nested']['share_fam']} and an item share of {SETS['nested']['share_item']} "
         "(the three models answer one item alike).",
         f"- The rule, as in the analysis code (`vnsoc.analysis.cuespec.estimate`): {res['rule']}. "
         f"Interval: `confirmatory.cluster_interval`, B = {res['n_boot']}, seed 20261001, as registered.",
         "- Two shortcuts for speed, neither changes a number. The sign-flip P is counted by a meet-in-the-middle "
         "method that gives the value of `confirmatory.sign_flip_exact`. The bootstrap weight matrix of "
         "`cluster_interval` depends only on the seed, the number of clusters and B, so it is drawn once and reused. "
         f"Check: {sum(x['checked_against_registered'] for x in sc)} replicates (the first of every scenario) were "
         "computed a second time with the registered functions untouched; estimate, both interval limits and P were "
         + ("equal bit for bit in all of them." if res.get("all_checks_equal") else "NOT all equal (see the JSON)."),
         f"- Seeds: {res['seed_rule']}, base seed {res['base_seed']}.", "",
         "## Size", "",
         "Rejection rates at a true difference of 0. `Limit` = 0.025 + 2 Monte Carlo standard errors of a true rate "
         "of 0.025. `Holds size` = the rate of the rule is at or below the limit.", ""]
    head = ["| Set | Discordance | share_gl | Replicates | Rule | Sign-flip part alone | Family-interval part alone | "
            "Guideline interval alone | Limit | Holds size |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]

    def row(x):
        return (f"| {x['set']} | {_f(x['disc'], 2)} | {_f(x['share_gl'], 1)} | {x['reps']} | {_f(x['rule'], 4)} | "
                f"{_f(x['part_sign_flip'], 4)} | {_f(x['part_family'], 4)} | {_f(x['guideline_interval'], 4)} | "
                f"{_f(x['size_limit'], 4)} | {'yes' if x['holds_size'] else 'NO'} |")

    def verdict(xs, what):
        bad = [x["name"] for x in xs if not x["holds_size"]]
        top = max(x["rule"] for x in xs)
        if bad:
            return (f"**The rule does NOT hold its size {what}: {len(bad)} of {len(xs)} scenarios are above the limit "
                    f"({', '.join(bad)}).** Largest rejection rate of the rule: {_f(top, 4)} (nominal 0.025).")
        return (f"**The rule held its size {what}: {len(xs)} of {len(xs)} scenarios at or below the limit.** Largest "
                f"rejection rate of the rule: {_f(top, 4)} (nominal 0.025).")

    sym, het = [x for x in size if "het" not in x], [x for x in size if "het" in x]
    if sym:
        L += ["### Every guideline has a true difference of 0", ""] + head + [row(x) for x in sym] + [
            "", verdict(sym, "when every guideline has a true difference of 0"), ""]
        fam = [x for x in sym if x["part_family"] > x["size_limit"]]
        L += [f"The family-interval part alone was above the limit in {len(fam)} of {len(sym)} of these scenarios "
              f"(largest rate {_f(max(x['part_family'] for x in sym), 4)}). It does not protect against dependence at "
              "the guideline level; the sign-flip part does.", ""]
    if het:
        L += ["### Unequal guideline effects, item-weighted difference 0", "",
              "The estimand of a contrast is the item-weighted mean difference. Here it is exactly 0, but the "
              "guidelines differ: the largest guidelines have a negative difference and all the others a positive one "
              "(pairs independent, discordance " + _f(HET_DISC, 2) + "). The sign-flip statistic weights the "
              "guidelines equally, so it sees mostly positive guidelines.", ""]
        for x in het:
            L.append(f"- `{x['set']}`: the {x['het']['n_largest']} largest guideline(s) at -{_f(x['het']['neg'], 2)}, "
                     "the others at the positive value that makes the item-weighted mean 0.")
        L += [""] + head + [row(x) for x in het] + ["", verdict(het, "under unequal guideline effects"), "",
              "In such a case the sign-flip part gives little protection, and the rejection rate of the rule can rise "
              "to that of the family-interval part alone.", ""]
    L += ["## Power", "",
          "Rejection rates of the rule and of its two parts.", "",
          "| Set | Discordance | share_gl | True difference | Replicates | Rule | Sign-flip part alone | "
          "Family-interval part alone | Guideline interval alone |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for x in power:
        L.append(f"| {x['set']} | {_f(x['disc'], 2)} | {_f(x['share_gl'], 1)} | {_f(x['delta'], 2)} | {x['reps']} | "
                 f"{_f(x['rule'], 3)} | {_f(x['part_sign_flip'], 3)} | {_f(x['part_family'], 3)} | "
                 f"{_f(x['guideline_interval'], 3)} |")
    for s, gl, title in (("plain", 0.0, "no shared component (set plain, share_gl 0)"),
                         ("nested", 0.1, "family and item components and a guideline share of 0.1 (set nested)")):
        L += ["", f"### Power of the rule (both parts): {title}", "",
              "| Discordance | " + " | ".join(f"difference {_f(d, 2)}" for d in DELTAS) + " |",
              "| --- |" + " --- |" * len(DELTAS)]
        for disc in DISCS:
            cells = []
            for d in DELTAS:
                x = next((y for y in power if y["set"] == s and y["share_gl"] == gl and y["disc"] == disc
                          and y["delta"] == d), None)
                cells.append("not run" if x is None else _f(x["rule"], 3))
            L.append(f"| {_f(disc, 2)} | " + " | ".join(cells) + " |")
    L += ["", "## Reading and limits", "",
          "- The sign-flip statistic is the unweighted sum of the guideline means. A guideline with one item weighs as "
          "much as the guideline with 49 items. This costs power: compare the column of the rule with the column of "
          "the family-interval part alone.",
          "- The two parts test different things. The sign-flip part tests that the guideline means are symmetric "
          "about zero. The family-interval part tests the item-weighted mean. They agree when every guideline has the "
          "same true difference; the section on unequal guideline effects shows a case where they do not.",
          "- The sentence 'specific to the named guideline' needs C2 and C2g together. Its probability is at most the "
          "smaller of the two single powers in this table. It was not simulated: the dependence between the two "
          "contrasts is unknown.",
          "- The true differences, discordance rates and variance shares are a grid, not estimates. No value of this "
          "session is known.",
          "- The latent model is one choice among many.",
          "- Model outputs, the grader and missing answers play no part in this simulation.", ""]
    return "\n".join(L)


def keys(res: dict) -> list[tuple]:
    note = ("cue session, DESIGN SIMULATION on the cluster structure of the H1 atoms (no model output); "
            f"B = {res['n_boot']}; ")
    out = [("cue.design.size_max", round(res["size_max"], 4), _f(res["size_max"], 3).replace(".", ","),
            note + "largest rejection rate of the rule at a true difference of 0")]
    for x in res["scenarios"]:
        k = f"cue.design.{x['name']}"
        out.append((k, round(x["rule"], 4), _f(x["rule"], 3).replace(".", ","),
                    note + f"{x['kind']} of the rule: discordance {x['disc']}, guideline share {x['share_gl']}, set "
                           f"{x['set']}, true difference {x['delta']}, {x['reps']} replicates"))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="cuespec_design_sim")
    ap.add_argument("--reps-size", type=int, default=5000)
    ap.add_argument("--reps-power", type=int, default=2000)
    ap.add_argument("--n-boot", type=int, default=cs.N_BOOT)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--verify", type=int, default=2,
                    help="replicates per scenario computed a second time with the registered functions untouched")
    ap.add_argument("--no-memo", action="store_true", help="draw the bootstrap weights in every call (slow)")
    ap.add_argument("--only", nargs="*", help="scenario name prefixes (for a partial run; not for the report)")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--md", type=Path, default=MD)
    ap.add_argument("--put", action="store_true", help="write the keys cue.design.* from the saved JSON, nothing else")
    a = ap.parse_args(argv)
    a.argv = list(sys.argv[1:] if argv is None else argv)
    if a.put:
        res = json.loads(a.out.read_text(encoding="utf-8"))
        if a.out.resolve() != OUT.resolve() or res.get("n_boot") != cs.N_BOOT or "size_max" not in res:
            raise SystemExit("--put needs the complete saved simulation with the fixed number of resamples")
        for k, v, disp, note in keys(res):
            print(f"  {k} = {disp}")
            numbers.put(k, v, disp, note=note)
        return 0
    if a.only and (a.out.resolve() == OUT.resolve() or a.md.resolve() == MD.resolve()):
        raise SystemExit("a partial run (--only) must name its own --out and --md")
    res = simulate(a)
    a.md.parent.mkdir(parents=True, exist_ok=True)
    a.md.write_bytes(report(res).encode("utf-8"))
    print(f"size: largest rejection rate of the rule {res.get('size_max')}; holds its size everywhere: "
          f"{res.get('holds_size_everywhere')}; fast count equal to the registered function: {res['all_checks_equal']}")
    print(f"{a.out}\n{a.md}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
