"""Companion of the registered extension analysis (Addendum 6; wording rules of decision D108, parts D and G;
gate: Addendum 7, vnsoc.run.filing7). Pure functions; the driver is scripts/analysis/extension_companion.py.
Written by an AI agent on 24 December 2026 and revised by an AI agent the same day after a review by two AI agents
(review/method_upgrade_2026-12-23/extension_companion_verify.md); no person has checked this code.

Nothing here takes or changes a decision. E1 to E4 are decided by the registered code (vnsoc.analysis.extension,
scripts/analysis/extension.py), which is imported and never edited; this module only adds two displays that the
registered driver does not export:

  per_family_slopes   D108 part D: the registered E4 statistic is the mean of one slope per model family. Each family's
                      slope is the `estimate` of the registered `ladder_slope` on the cell that `confirmatory()` uses
                      for E4, called with that single family and without resampling. DESCRIPTIVE, outside the
                      Addendum 6 registration ("khám phá"): part D fixes the slope as 'descriptive, no interval', so
                      no interval and no P value is computed, stored or exported, and no decision is taken on a family
  frame_cells         per model at A1 Vietnamese: counts and five simple means of the outcomes frame
  consistency         ties the outcomes frame to the summary of the registered driver before anything is exported:
                      the models, the per-model counts and means of `frame_cells` against the stored
                      secondary.per_model[<model>].A1_vi, and E4 (computed exactly when every family is complete; the
                      per-model shares and counts; the mean of the family slopes). No branch passes without a number
                      being compared
  share_check         D108 part D prints `ext.m.<model>.a1_vi.net_of_wrong` (mean of net_s over non-concordant
                      answers); the registered slope uses sum(net_s over ALL graded answers) / sum(wrong). The two
                      differ when a strict decoy match sits on an answer that is not 'wrong'. State 'equal' |
                      'differs' | 'unknown'; the slope under the other reading is never computed
  family_display      what may be shown. The family slopes are shown ONLY when the registered E4 is supported (part D
                      is about a supported E4; part A forbids describing a direction as a finding otherwise), every
                      slope is defined, and the two readings of the share are equal. Otherwise no family value is
                      kept in the output: 'not shown' with the reason
  family_wording      which fixed sentence of part D applies. The sign is that of the PRINTED slope (three decimals),
                      as part C does for E3, so that the number and the sentence cannot disagree
  g135_table          D108 part G: E1 to E4 under the earlier grader (1.3.5), COPIED from the block
                      'confirmatory_g135' that the registered driver wrote to results/extension/summary.json, beside
                      the registered pass; nothing is recomputed. Decisions are the stored fields the registered
                      driver itself reads (E1['supported'], holm[<E>]['reject']) and must be JSON booleans. The two
                      passes are compared only when they cover the same core models and the same number of answers at
                      A1 Vietnamese; otherwise 'not comparable' and no decision is set beside the other
  wording             which fixed sentence of part G applies (identifiers and lists, no number)
  keys                registry rows, same collector (results_main.Keys) and formats as the registered `keys_from`

Open points that only the author can settle, in the text of Addendum 7 and before `extension.py results` runs: whether
the family table is also shown when E4 is not supported (it is not, here); which share governs part D when the two
readings differ (nothing is shown, here); whether the printed or the unrounded slope decides the sentence (the printed
one, here); a sentence for a hypothesis that is not computed or not finite under one grader only (the existing rule
'counts as not supported' is used, and the statement carries 'defined': false).

Registry keys (every name; <ladder> is a key of design()['ladders'], <e> one of e1, e2, e3, e4). The SAME names are
written on every run, whatever the result: a value that does not apply is written with the empty display '—', so that
a later run never leaves a key of an earlier one. None starts like a key of the registered `keys_from` (ext.n_core,
ext.e<n>.<leaf>, ext.m.*, ext.s.*, ext.pair.*): the two prefixes are ext.e4.fam. and ext.g135.
  ext.e4.fam.status                  'shown' | 'not shown' (value: the reason)
  ext.e4.fam.share_check             'equal' | 'differs' | 'unknown': the two readings of the per-model share
  ext.e4.fam.<ladder>.status         'shown' | 'not shown' (value: the reason)
  ext.e4.fam.<ladder>.est            slope of the family per doubling of parameters (3 decimals, as ext.e4.est)
  ext.e4.fam.<ladder>.n_models       number of models of the family
  ext.g135.status                    'computed' | 'not computed' (no second pass in summary.json) | 'not comparable'
  ext.g135.n_core                    number of core models in the pass of grader 1.3.5
  ext.g135.n_differ                  number of hypotheses whose decision differs between the two grader passes
  ext.g135.e1.n                      E1 under grader 1.3.5: number of graded answers
  ext.g135.e1.n_missing              E1 under grader 1.3.5: number of answers without a label
  ext.g135.<e>.status                'computed' | 'not computed' | 'not shown'
  ext.g135.<e>.est                   estimate under grader 1.3.5
  ext.g135.<e>.ci                    95% interval under grader 1.3.5
  ext.g135.<e>.p                     one-sided P under grader 1.3.5
  ext.g135.<e>.p_holm                Holm-adjusted P under grader 1.3.5 (e2, e3, e4 only)
  ext.g135.<e>.supported             'yes' | 'no': the stored decision under grader 1.3.5
  ext.g135.<e>.differs               'yes' | 'no': the decision differs from the registered pass (grader 1.4.0)
  ext.g135.e2.gain                   E2 under grader 1.3.5: gain in MoH concordance, A1 - A0
  ext.g135.e2.gain_ci                its 95% interval
"""
from __future__ import annotations

import math
import re
from collections.abc import Mapping

import numpy as np
import pandas as pd

from vnsoc.analysis import extension as ax
from vnsoc.analysis.results_main import Keys

HYPOTHESES = ("E1", "E2", "E3", "E4")
PREFIXES = ("ext.e4.fam.", "ext.g135.")
KEY_NAMES = (
    "ext.e4.fam.status", "ext.e4.fam.share_check", "ext.e4.fam.<ladder>.status", "ext.e4.fam.<ladder>.est",
    "ext.e4.fam.<ladder>.n_models",
    "ext.g135.status", "ext.g135.n_core", "ext.g135.n_differ", "ext.g135.e1.n", "ext.g135.e1.n_missing",
    "ext.g135.<e>.status", "ext.g135.<e>.est", "ext.g135.<e>.ci", "ext.g135.<e>.p", "ext.g135.<e>.p_holm",
    "ext.g135.<e>.supported", "ext.g135.<e>.differs", "ext.g135.e2.gain", "ext.g135.e2.gain_ci")
NAME = re.compile(r"[A-Za-z0-9_\-]+")
EMPTY = "—"                                         # the registry's display of a value that does not apply
SLOPE_DECIMALS = 3                                  # decimals of ext.e4.est in the registered `keys_from` (Keys.rate)
CELL_MEANS = ("moh", "foreign", "foreign_s", "abstain", "cued")
NOTE_D = "KHÁM PHÁ, mô tả (D108 mục D; Addendum 7; không khoảng, không P, không kết luận cho từng họ); "
NOTE_G = "Bộ chấm 1.3.5 (D108 mục G; chép từ summary.json của driver đã đăng ký, không tính lại); "
G_SENTENCE = "Under the earlier grader, {hypothesis} was {decision}."        # D108 part G, the fixed sentence
D_SENTENCE = "The rise came from one of the two model families; in the other, the share did not rise."   # part D
TOL = 1e-9
REASONS = {
    "shown": "hiển thị (E4 được ủng hộ theo driver đã đăng ký)",
    "e4_not_computed": "không hiển thị: E4 không tính được vì thiếu mô hình của một họ",
    "e4_undefined": "không hiển thị: E4 hoặc độ dốc của một họ không xác định",
    "e4_not_supported": "không hiển thị: E4 không được ủng hộ, D108 mục D chỉ áp dụng khi E4 được ủng hộ",
    "shares_differ": "không hiển thị: tỉ lệ mà công thức đã đăng ký dùng khác tỉ lệ in ở "
                     "ext.m.<model>.a1_vi.net_of_wrong; cần quyết định của tác giả ghi trong Addendum 7",
    "shares_unknown": "không hiển thị: không so được hai cách tính tỉ lệ",
    "incomplete": "không hiển thị: họ thiếu mô hình",
    "undefined": "không hiển thị: độ dốc của họ không xác định",
}


def _finite(x) -> bool:
    return isinstance(x, (int, float, np.integer, np.floating)) and not isinstance(x, bool) and math.isfinite(x)


def _num(x):
    return float(x) if _finite(x) else None


def _decision(x, where: str) -> bool:
    """A stored decision; anything but a JSON boolean is refused (never coerced)."""
    if not isinstance(x, bool):
        raise ValueError(f"{where}: kết luận đã lưu không phải true/false: {x!r}")
    return x


def printed(x: float) -> float:
    """The slope as the registry prints it (Keys.rate: three decimals); its sign decides the sentence of part D."""
    return float(f"{float(x):.{SLOPE_DECIMALS}f}")


# ------------------------------------------------------------------ D108 part D: one slope per family
def per_family_slopes(d: pd.DataFrame, D: Mapping) -> dict:
    """{ladder: {estimate, n_models, models, params_b, shares, n_wrong, n_rows}}: the registered `ladder_slope` with
    one family at a time. Values in memory for `consistency`; what is shown is decided by `family_display`.

    Cell as in `extension.confirmatory` for E4: graded answers of the core models present in `d` at A1, Vietnamese;
    registered defaults num='net_s', den='wrong'. Only the ladders argument differs: one family. The call uses
    n_boot=0: the estimate, the shares and the counts do not depend on resampling, and the interval and P value that
    the registered function also returns are not read. With every family complete, the mean of the estimates is the
    registered E4 estimate.

    DESCRIPTIVE DISPLAY ONLY (D108 part D: 'descriptive, no interval'; outside the Addendum 6 registration): no
    interval, no P value, no decision on a single family. E4 is decided by the registered driver alone.

    A family that is not complete in `d`: estimate None, reason 'incomplete' (the registered code then does not
    compute E4 at all). A complete family whose slope is not finite (no graded answer of the family in the cell, a
    model without a non-concordant answer, or a one-model family): estimate None, reason 'undefined'. 'models' is in
    order of size."""
    present = set(d["model"].unique())
    core = [m for m in D["core"] if m in present]
    a1_all = ax.cell(d, "A1", "vi", core)
    a1 = a1_all[a1_all["graded"]]
    out: dict[str, dict] = {}
    for name, full in D["ladders"].items():
        lad = {m: v for m, v in full.items() if m in present}
        row = {"estimate": None, "n_models": len(lad),
               "models": sorted(lad, key=lambda m: (float(lad[m]), m)),
               "params_b": {m: float(v) for m, v in lad.items()}}
        if len(lad) != len(full):
            out[name] = row | {"reason": "incomplete", "missing": [m for m in full if m not in present]}
            continue
        if not a1["model"].isin(list(lad)).any():            # the registered call on both families gives NaN here
            out[name] = row | {"reason": "undefined", "n_rows": 0, "shares": {m: None for m in lad},
                               "n_wrong": {m: 0 for m in lad}}
            continue
        r = ax.ladder_slope(a1, {name: lad}, n_boot=0)
        row |= {"n_rows": int(r["n_rows"]), "shares": {m: _num(v) for m, v in r["shares"].items()},
                "n_wrong": {m: int(v) for m, v in r["n_wrong"].items()}}
        if _finite(r["estimate"]):
            row["estimate"] = float(r["estimate"])
        else:
            row["reason"] = "undefined"
        out[name] = row
    return out


def frame_cells(d: pd.DataFrame, D: Mapping) -> dict:
    """{model: {n, n_missing, moh, foreign, foreign_s, abstain, cued}} at A1 Vietnamese for every model of the design
    present in `d`: graded answers, answers without a label, and the means over the graded answers. These are the
    fields that the registered `secondary` stores under per_model[<model>]['A1_vi']; they are compared, not exported."""
    present = set(d["model"].unique())
    out = {}
    for m in D["all"]:
        if m not in present:
            continue
        c = ax.cell(d, "A1", "vi", [m])
        g = c[c["graded"]]
        out[m] = {"n": int(len(g)), "n_missing": int(len(c) - len(g)),
                  **{k: (float(g[k].mean()) if len(g) else None) for k in CELL_MEANS}}
    return out


def consistency(d: pd.DataFrame, D: Mapping, fam: Mapping[str, Mapping], C: Mapping, S: Mapping,
                tol: float = TOL) -> dict:
    """The outcomes frame against what the registered driver stored (`C` = summary['confirmatory'], `S` =
    summary['secondary']). 'ok' False means the frame or the design is not the one of the registered analysis, and
    nothing may be exported. Every check compares stored numbers; 'problems' names the checks that failed:

      no_secondary  the summary holds no per-model block, so the frame cannot be tied to it
      models        the models of the design in the frame are not those of secondary.per_model
      core_models   the core models in the frame are not confirmatory.core_models
      cells         per model at A1 Vietnamese: n, n_missing or one of five means differs from the stored value
      e4_state      E4 is stored as computed although a family is incomplete in the frame, or the reverse
      shares        (E4 computed) a per-model share differs from E4.shares, or is defined on one side only
      n_wrong       (E4 computed) a per-model count of non-concordant answers differs from E4.n_wrong
      estimate      (E4 computed) the mean of the family slopes differs from the E4 estimate, or one is undefined
                    and the other is not"""
    problems: list[str] = []
    present = set(d["model"].unique())
    cells = frame_cells(d, D)
    stored = S.get("per_model") if isinstance(S, Mapping) else None
    if not isinstance(stored, Mapping) or not stored:
        problems.append("no_secondary")
        stored = {}
    if set(cells) != set(stored):
        problems.append("models")
    core = [m for m in D["core"] if m in present]
    if core != list(C.get("core_models") or []):
        problems.append("core_models")
    bad, max_cell = False, 0.0
    for m, x in cells.items():
        y = stored.get(m)
        y = y.get("A1_vi") if isinstance(y, Mapping) else None
        if not isinstance(y, Mapping):                       # the registered code stores no cell without a graded row
            bad = bad or x["n"] != 0 or m not in stored
            continue
        if x["n"] == 0 or x["n"] != y.get("n") or x["n_missing"] != y.get("n_missing"):
            bad = True
            continue
        for k in CELL_MEANS:
            if _finite(y.get(k)) and x[k] is not None:
                max_cell = max(max_cell, abs(x[k] - float(y[k])))
            else:
                bad = True
    if bad or max_cell > tol:
        problems.append("cells")
    e4 = C["E4"]
    reg_computed = e4.get("computed") is not False
    complete = all(r.get("reason") != "incomplete" for r in fam.values())
    out = {"models_in_frame": list(cells), "core_models_in_frame": core, "max_cell_diff": float(max_cell),
           "registered_computed": reg_computed, "families_complete": complete,
           "registered_e4": _num(e4.get("estimate")), "mean_of_families": None, "abs_diff": None,
           "max_share_diff": None}
    if reg_computed != complete:
        problems.append("e4_state")
    elif reg_computed:
        used = {m: v for r in fam.values() for m, v in r["shares"].items()}
        wrong = {m: v for r in fam.values() for m, v in r["n_wrong"].items()}
        reg_shares, reg_wrong = e4.get("shares"), e4.get("n_wrong")
        if not isinstance(reg_shares, Mapping) or set(reg_shares) != set(used):
            problems.append("shares")
        else:
            diffs = [math.inf if (v is None) != (_num(reg_shares[m]) is None) else
                     0.0 if v is None else abs(v - float(reg_shares[m])) for m, v in used.items()]
            out["max_share_diff"] = float(max(diffs))
            if out["max_share_diff"] > tol:
                problems.append("shares")
        if not isinstance(reg_wrong, Mapping) or any(reg_wrong.get(m) != n for m, n in wrong.items()):
            problems.append("n_wrong")
        ests = [r["estimate"] for r in fam.values()]
        if any(x is None for x in ests) or out["registered_e4"] is None:
            if not (any(x is None for x in ests) and out["registered_e4"] is None):
                problems.append("estimate")
        else:
            mean = float(sum(ests) / len(ests))
            out |= {"mean_of_families": mean, "abs_diff": abs(mean - out["registered_e4"])}
            if out["abs_diff"] > tol:
                problems.append("estimate")
    return out | {"problems": problems, "ok": not problems}


def share_check(fam: Mapping[str, Mapping], S: Mapping, tol: float = TOL) -> dict:
    """D108 part D against the registered formula (`S` = summary['secondary']).

    Part D prints, per model, `ext.m.<model>.a1_vi.net_of_wrong` = per_model[<model>]['A1_vi']['net_s_of_wrong']:
    the mean of net_s over the non-concordant (label 3-5) answers. The registered slope uses
    sum(net_s over all graded answers) / sum(wrong). The numerators differ by the strict decoy matches that sit on
    answers which are not 'wrong' (the grader's decoy flag is set per stated value, whatever the label).

    'state': 'differs' when a model's two shares differ by more than `tol`; else 'unknown' when a share is not
    defined on one side (a family that is incomplete, a model without a non-concordant answer); else 'equal'.
    Per model: both shares and their difference. The slope under the printed-share reading is NOT computed: which
    reading governs when they differ is the author's decision, to be fixed in Addendum 7 before the data are seen."""
    per = (S.get("per_model") if isinstance(S, Mapping) else None) or {}
    models, diffs = {}, []
    for name, r in fam.items():
        for m in r["models"]:
            x = (per.get(m) or {}).get("A1_vi") or {}
            p = _num((x.get("net_s_of_wrong") or {}).get("estimate"))
            u = (r.get("shares") or {}).get(m)
            dif = None if p is None or u is None else abs(p - u)
            models[m] = {"ladder": name, "used_by_slope": u, "printed": p, "abs_diff": dif}
            diffs.append(dif)
    known = [x for x in diffs if x is not None]
    worst = float(max(known)) if known else None
    incomplete = any(r.get("reason") == "incomplete" for r in fam.values())
    state = ("differs" if known and worst > tol else
             "unknown" if incomplete or not diffs or len(known) != len(diffs) else "equal")
    return {"state": state, "per_model": models, "max_abs_diff": worst, "tolerance": tol}


def family_display(fam: Mapping[str, Mapping], C: Mapping, shares: Mapping) -> dict:
    """What of the family slopes is shown: {'shown', 'reason', 'families': {ladder: row}}.

    Shown only when ALL hold; otherwise no family value is kept (estimate None in every row):
      the registered E4 was computed and every family is complete            else 'e4_not_computed'
      the registered E4 estimate and every family slope are finite           else 'e4_undefined'
      the registered decision holm['E4']['reject'] is true                   else 'e4_not_supported'
      the two readings of the per-model share are equal (`share_check`)      else 'shares_differ' | 'shares_unknown'
    The decision is read, never derived: this function holds no threshold."""
    e4 = C["E4"]
    supported = _decision(C["holm"]["E4"]["reject"], "E4, lượt đã đăng ký")
    if e4.get("computed") is False or any(r.get("reason") == "incomplete" for r in fam.values()):
        reason = "e4_not_computed"
    elif _num(e4.get("estimate")) is None or any(r["estimate"] is None for r in fam.values()):
        reason = "e4_undefined"
    elif not supported:
        reason = "e4_not_supported"
    elif shares["state"] != "equal":
        reason = "shares_differ" if shares["state"] == "differs" else "shares_unknown"
    else:
        reason = "shown"
    shown = reason == "shown"
    rows = {}
    for name, r in fam.items():
        row = {"shown": shown, "reason": "shown" if shown else (r.get("reason") or reason),
               "estimate": r["estimate"] if shown else None,
               "printed": printed(r["estimate"]) if shown else None,
               "n_models": r["n_models"] if shown else None, "models": list(r["models"]),
               "params_b": dict(r["params_b"])}
        if shown:
            row |= {"shares": dict(r["shares"]), "n_wrong": dict(r["n_wrong"]), "n_rows": r["n_rows"]}
        if r.get("missing"):
            row["missing"] = list(r["missing"])
        rows[name] = row
    return {"shown": shown, "reason": reason, "e4_supported": supported, "families": rows}


def family_wording(view: Mapping) -> dict:
    """D108 part D: the extra sentence after a supported E4. `view` is the output of `family_display`; when nothing
    is shown, nothing is said and both lists stay empty. The sign of a family is that of its PRINTED slope (three
    decimals): a slope that prints as 0,000 counts as 'at or below zero'. Exactly one family at or below zero: the
    fixed sentence. Both: 'no_fixed_sentence' (part D has no sentence for it; text None). Identifiers and lists."""
    out = {"rule": "D108.D", "applies": bool(view["shown"]), "reason": view["reason"], "sign_of": "printed slope",
           "rising": [], "at_or_below_zero": [], "sentence": "none", "text": None}
    if not view["shown"]:
        return out
    fams = view["families"]
    if len(fams) != 2:
        raise ValueError(f"D108 mục D nói về hai họ mô hình; thiết kế có {len(fams)} họ")
    out["rising"] = [k for k, r in fams.items() if r["printed"] > 0]
    out["at_or_below_zero"] = [k for k in fams if k not in out["rising"]]
    if len(out["at_or_below_zero"]) == 1:
        out |= {"sentence": "rise_from_one_family", "text": D_SENTENCE}
    elif len(out["at_or_below_zero"]) == 2:
        out["sentence"] = "no_fixed_sentence"
    return out


# ------------------------------------------------------------------ D108 part G: the earlier grader
def _pass(C: Mapping, k: str, where: str) -> dict:
    """One hypothesis of one grader pass, copied from a block written by `extension.confirmatory`. The decision is
    the stored field the registered `keys_from` reads: E1['supported'] for E1, holm[<E>]['reject'] for E2 to E4 (a
    hypothesis that was not computed has P = 1 in the Holm block and is therefore stored as not rejected)."""
    e = C[k]
    computed = e.get("computed") is not False
    row = {"computed": computed, "estimate": _num(e.get("estimate")) if computed else None,
           "lo": _num(e.get("lo")) if computed else None, "hi": _num(e.get("hi")) if computed else None,
           "p": _num(e.get("p_one_sided")), "p_holm": None if k == "E1" else _num(C["holm"][k]["p_holm"]),
           "supported": _decision(e["supported"] if k == "E1" else C["holm"][k]["reject"], f"{k}, {where}")}
    if not computed:
        row["reason"] = str(e.get("reason"))
    if k == "E2" and computed:
        row |= {"gain": _num(e.get("gain")), "gain_lo": _num(e.get("gain_lo")), "gain_hi": _num(e.get("gain_hi"))}
    return row


def coverage(C: Mapping) -> dict:
    """Which models and how many answers a grader pass covers (fields stored by `extension.confirmatory`)."""
    e1 = C["E1"]
    return {"core_models": list(C["core_models"]), "core_models_missing": list(C["core_models_missing"]),
            "n_core": len(C["core_models"]), "e1_n": int(e1["n_rows"]),
            "e1_n_missing": int(e1["missing"]["n_missing"]), "a1_vi_rows": int(e1["missing"]["n_rows"])}


def g135_table(summary: Mapping) -> dict:
    """{'state', 'coverage', 'rows'}. state 'not computed': the summary has no second pass (rows None).
    'not comparable': the two passes do not cover the same core models, or not the same number of answers at A1
    Vietnamese (graded or not); rows None, so that no decision of one pass is set beside the other. 'computed': one
    row per hypothesis, {'hypothesis', 'g140': registered pass, 'g135': earlier grader, 'differs'}; each pass holds
    estimate, lo, hi, p, p_holm, supported. Everything is copied from summary['confirmatory'] and
    summary['confirmatory_g135']."""
    G = summary.get("confirmatory_g135")
    if not G:
        return {"state": "not computed", "coverage": None, "rows": None}
    C = summary["confirmatory"]
    cov = {"g140": coverage(C), "g135": coverage(G)}
    same = all(cov["g140"][k] == cov["g135"][k] for k in ("core_models", "core_models_missing", "a1_vi_rows"))
    if not same:
        return {"state": "not comparable", "coverage": cov, "rows": None}
    rows = []
    for k in HYPOTHESES:
        a, b = _pass(C, k, "bộ chấm 1.4.0"), _pass(G, k, "bộ chấm 1.3.5")
        rows.append({"hypothesis": k, "g140": a, "g135": b, "differs": a["supported"] != b["supported"]})
    return {"state": "computed", "coverage": cov, "rows": rows}


def wording(g: Mapping) -> dict:
    """D108 part G: 'no_decision_differs' (no sentence is added) or 'decision_differs' with, per hypothesis, the
    decision under the earlier grader that fills the fixed sentence. 'second_pass_absent' or
    'second_pass_not_comparable' when there is no table: then no sentence compares the graders. A statement carries
    'defined' False when the hypothesis was not computed or not finite under the earlier grader; by the rule fixed on
    16 December 2026 for E4 it 'counts as not supported'."""
    if g["rows"] is None:
        absent = g["state"] == "not computed"
        return {"rule": "D108.G", "sentence": "second_pass_absent" if absent else "second_pass_not_comparable",
                "differs": [], "statements": []}
    st = [{"hypothesis": r["hypothesis"], "decision": "supported" if r["g135"]["supported"] else "not supported",
           "defined": bool(r["g135"]["computed"] and r["g135"]["estimate"] is not None)}
          for r in g["rows"] if r["differs"]]
    for s in st:
        s["text"] = G_SENTENCE.format(hypothesis=s["hypothesis"], decision=s["decision"])
    return {"rule": "D108.G", "sentence": "decision_differs" if st else "no_decision_differs",
            "differs": [s["hypothesis"] for s in st], "statements": st}


# ------------------------------------------------------------------ registry rows
def keys(view: Mapping, shares: Mapping, g: Mapping, order_note: str = "") -> Keys:
    """Registry rows of both displays (names: module docstring). Collector and formats are those of the registered
    `keys_from`: rate (3 decimals), ci, p, count, text. The set of names depends on the design only (the ladders and
    E1 to E4), never on the result: a value that does not apply is written with value None and display '—'.
    `order_note` is put into every note (the driver uses it when Addendum 7 was not filed before the registered
    results)."""
    K = Keys()
    nd, ng = NOTE_D + order_note, NOTE_G + order_note

    def empty(key: str, note: str) -> None:
        K.add(key, None, EMPTY, note)

    for name, r in view["families"].items():
        if not NAME.fullmatch(name) or not all(NAME.fullmatch(m) for m in r["models"]):
            raise ValueError(f"tên họ hoặc tên mô hình không dùng được trong khóa: {name}, {r['models']}")
    K.text("ext.e4.fam.status", "shown" if view["shown"] else "not shown", nd + REASONS[view["reason"]],
           value=view["reason"])
    K.text("ext.e4.fam.share_check", shares["state"], nd + "tỉ lệ mà công thức đã đăng ký dùng so với tỉ lệ in ở "
           "ext.m.<model>.a1_vi.net_of_wrong (equal | differs | unknown)")
    for name, r in view["families"].items():
        b = f"ext.e4.fam.{name}"
        K.text(f"{b}.status", "shown" if r["shown"] else "not shown", nd + f"họ {name}: {REASONS[r['reason']]}",
               value=r["reason"])
        if r["shown"]:
            K.rate(f"{b}.est", r["estimate"], nd + f"họ {name}: độ dốc mỗi lần gấp đôi tham số (công thức E4 đã "
                   "đăng ký, một họ)", nd=SLOPE_DECIMALS)
            K.count(f"{b}.n_models", r["n_models"], nd + f"họ {name}: số mô hình")
        else:
            empty(f"{b}.est", nd + f"họ {name}: {REASONS[r['reason']]}")
            empty(f"{b}.n_models", nd + f"họ {name}: {REASONS[r['reason']]}")
    state = g["state"]
    why = {"computed": "hai lượt chấm cùng mô hình và cùng số câu ở A1 tiếng Việt",
           "not computed": "summary.json không có lượt chấm thứ hai",
           "not comparable": "hai lượt chấm không cùng mô hình hoặc không cùng số câu ở A1 tiếng Việt: không so kết "
                             "luận, không in ước lượng"}[state]
    K.text("ext.g135.status", state, ng + why)
    cov = (g.get("coverage") or {}).get("g135") or {}
    K.count("ext.g135.n_core", cov.get("n_core"), ng + "số mô hình trong E1–E3 của lượt chấm này")
    rows = {r["hypothesis"]: r for r in g["rows"] or []}
    if rows:
        K.count("ext.g135.n_differ", sum(bool(r["differs"]) for r in rows.values()),
                ng + "số giả thuyết có kết luận khác nhau giữa hai lượt chấm")
    else:
        empty("ext.g135.n_differ", ng + why)
    K.count("ext.g135.e1.n", cov.get("e1_n"), ng + "E1: số câu chấm được")
    K.count("ext.g135.e1.n_missing", cov.get("e1_n_missing"), ng + "E1: số câu thiếu nhãn")
    for k in HYPOTHESES:
        b = f"ext.g135.{k.lower()}"
        row = rows.get(k)
        x = row["g135"] if row else None
        leaves = ["est", "ci", "p"] + ([] if k == "E1" else ["p_holm"]) + (["gain", "gain_ci"] if k == "E2" else [])
        if x is None:
            K.text(f"{b}.status", "not shown", ng + f"{k}: {why}")
            for leaf in [*leaves, "supported", "differs"]:
                empty(f"{b}.{leaf}", ng + f"{k}: {why}")
            continue
        if x["computed"]:
            K.text(f"{b}.status", "computed", ng + f"{k}: đã tính")
            K.rate(f"{b}.est", x["estimate"], ng + f"{k}: ước lượng")
            K.ci(f"{b}.ci", x["lo"], x["hi"], ng + f"{k}: khoảng 95% (quy tắc thận trọng)")
            K.p(f"{b}.p", x["p"], ng + f"{k}: P một phía")
            if k != "E1":
                K.p(f"{b}.p_holm", x["p_holm"], ng + f"{k}: P hiệu chỉnh Holm (E2–E4)")
            if k == "E2":
                K.rate(f"{b}.gain", x["gain"], ng + "E2: mức tăng tỉ lệ theo Bộ Y tế, A1 − A0")
                K.ci(f"{b}.gain_ci", x["gain_lo"], x["gain_hi"], ng + "E2: khoảng 95% của mức tăng")
        else:
            K.text(f"{b}.status", "not computed", ng + f"{k}: {x.get('reason')}")
            for leaf in leaves:
                empty(f"{b}.{leaf}", ng + f"{k}: không tính được ({x.get('reason')})")
        K.text(f"{b}.supported", "yes" if x["supported"] else "no", ng + f"{k}: kết luận đã lưu")
        K.text(f"{b}.differs", "yes" if row["differs"] else "no",
               ng + f"{k}: kết luận khác lượt đã đăng ký (bộ chấm 1.4.0)")
    bad = [k for k in K.rows if not k.startswith(PREFIXES)]
    if bad:
        raise ValueError(f"khóa ngoài hai tiền tố {PREFIXES}: {bad}")
    return K
