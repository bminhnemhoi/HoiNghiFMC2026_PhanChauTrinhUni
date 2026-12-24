"""H4 without the citation check: analysis S6 of the stored-answer plan, a post hoc and exploratory analysis of the
main study (Addendum 7).

Plan: review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md, sections 0 and S6. Addendum draft:
review/method_upgrade_2026-12-23/addendum7_draft_stored.md, sections 4.0 and 4.4; where the two differ the addendum
governs. Written by an AI agent (Claude) on 24 December 2026; no person has checked this code.

Estimand (4.4). RR_12 = Mantel-Haenszel risk ratio of a value error, group "disagree" against "agree", strata
model x language, where "disagree" means that signal s1 or signal s2 fired; the citation check s3 is left out. It is
confirmatory.h4_risk_ratio, unchanged, on a copy of the main frame in which `group_signal` is rebuilt with the
convention of build_frame.add_signals: disagree if s1 == 1 or s2 == 1, else agree, and missing exactly where the
registered `group_signal` is missing. Interval: guideline clusters and the registered interval, as in H4. No P value,
no decision, one named row (Appendix 6, Table A6.23), label "exploratory, post hoc".

  rebuild_group(frame, signals)       the copy of the frame with the rebuilt group
  risk_ratio(frame, citation_check)   the registered H4 call (build_frame.run_main -> confirmatory.run_all) on that
                                      copy; with citation_check=True the group is rebuilt from the three signals and
                                      the result is the registered H4 itself
  h4_rows(frame)                      the served answers that the registered H4 takes, before its loss
  moves(frame)                        answers that move from disagree to agree when s3 is left out
  missing_inputs(frame)               the registered counts of missing inputs on the same answers
  verdict, SENTENCES, CLAUSES         the fixed sentences of 4.4 and the rule that chooses one
  analyse(frame, n_boot, seed)        all of the above as one dict; no P value is kept
  check(res, registry)                the assertions of the gated command: the wrapper with the three signals
                                      reproduces the registered H4 on the frame; raises CheckFailed
  table_row, keys, document           the row of Table A6.23, the registry rows h4x.*, the JSON output

This module reads no file, calls no gate and writes no registry key. The driver scripts/analysis/h4_signals.py
does, after addendum7_gate.require_filed. Functions take the number of resamples as a parameter; the driver passes
confirmatory.N_BOOT and confirmatory.BOOT_SEED and offers no option to change them.
"""
from __future__ import annotations

import math
from collections.abc import Iterable, Mapping

import numpy as np
import pandas as pd

from vnsoc.analysis import build_frame as bf
from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import results_main as rm

SECTION = "4.4"                                    # of the addendum; S6 of the plan
FRAME = "main"                                     # addendum7_gate.FRAMES: analysis_main_dr9/frame.parquet (4.0)
SIGNALS = ("s1", "s2", "s3")                       # build_frame.add_signals: the registered group
SIGNALS_12 = ("s1", "s2")                          # 4.4: the citation check s3 is left out
MISSING_INPUTS = {"s1": "s1_input_missing", "s2": "s2_input_missing"}       # build_frame.add_signals
# the columns the command reads: those of the registered estimators, of build_frame.confirmatory_frame and the signals
COLUMNS = (*cf.REQUIRED, "temperature", "sample_idx", "grader_validation", "group_signal", *SIGNALS,
           *MISSING_INPUTS.values())

# ------------------------------------------------------------------ fixed text, copied from the addendum draft
# (tests/test_h4_signals.py checks that the draft contains each of these strings)
LABEL = "exploratory, post hoc"                    # 4.0: every row of section 4
TAG = "(exploratory, post hoc)"                    # 4.0: end of a fixed sentence printed in running text
TITLE = "H4 without the citation check"            # 4.4, heading: the name of the one row
TABLE = "A6.23"                                    # 4.4, "Place"
ESTIMAND = ('RR_12 = Mantel–Haenszel risk ratio of a value error, group "disagree" against "agree", strata model × '
            'language, where "disagree" means that signal s1 or signal s2 fired.')
INTERVAL_RULE = "Guideline clusters and the registered interval, as in H4"
VERDICTS = ("above", "below", "undetermined")      # lower limit above 2; upper limit below 2; otherwise
SENTENCES = {
    "above": "Without the citation check, the ratio was still at least two.",
    "below": "Without the citation check, the ratio was below two.",
    "undetermined": "Without the citation check, it was undetermined whether the ratio was at least two.",
}
# the clause of the long version: the first sentence when the lower limit is above 2, else one of two fixed clauses
CLAUSES = {
    "above": SENTENCES["above"],
    "below": "The registered ratio of at least two depended on the citation check.",
    "undetermined": "Without the citation check, the data did not show a ratio of at least two.",
}

# ------------------------------------------------------------------ the check on the main frame (4.4)
# "The check on the main frame (3.98, 2.57 to 7.28, to 0.001) is an assertion inside the gated command."
# The three numbers are printed with two decimals, so they cannot be met to 0.001 as typed (the stored limits are
# 2.5735 and 7.2831). Reading built here, the closest to the checks of sections 4.1 and 4.5, which compare with a
# registered number to 0.001: the recomputed H4 (a) shows the three printed numbers at two decimals and (b) agrees
# to 0.001 with the registry keys that hold the registered H4. Listed in the report as a defect of the text.
PRINTED_CHECK = "(3.98, 2.57 to 7.28, to 0.001)"
PRINTED = {"rr": 3.98, "ci_lo": 2.57, "ci_hi": 7.28}
TOLERANCE = 0.001
REGISTERED_KEYS = {"rr": "h4.rr_mh", "ci": "h4.rr_ci"}
REGISTERED_SOURCE = "scripts/analysis/results_main.py"

# ------------------------------------------------------------------ registry keys
KEYS = ("h4x.rr_mh", "h4x.rr_ci", "h4x.n_answers", "h4x.n_disagree", "h4x.n_agree", "h4x.n_clusters",
        "h4x.n_moved", "h4x.n_s1_input_missing", "h4x.n_s2_input_missing", "h4x.interval_rule_text",
        "h4x.label_text", "h4x.sentence_text", "h4x.clause_text")
NOTE = ("KHÁM PHÁ, hậu nghiệm (exploratory, post hoc; Addendum 7 mục 4.4, S6): H4 không có kiểm tra trích dẫn; nhóm "
        "bất đồng = s1 hoặc s2 (bỏ s3); A2 phục vụ, câu nêu giá trị, RR Mantel–Haenszel theo mô hình × ngôn ngữ, "
        "cụm = văn bản, khoảng đã đăng ký; không có giá trị P, không có quyết định")
_NOT_REPORTED = ("p_one_sided", "confirmed_unadjusted", "bound")     # 4.4: no P value, no decision


class CheckFailed(AssertionError):
    """An assertion of the gated command does not hold; the command writes nothing."""


# ------------------------------------------------------------------ the group
def rebuild_group(frame: pd.DataFrame, signals: Iterable[str] = SIGNALS_12) -> pd.DataFrame:
    """A copy of `frame` in which `group_signal` is rebuilt from `signals` with the convention of
    build_frame.add_signals (l.697): 'disagree' if one of the signals is 1, else 'agree'. The group is missing
    exactly where the registered `group_signal` is missing (the served answer has no grade). A missing input does
    not fire its signal: there the frame holds 0, not a missing value. A row that has a group but whose signal is
    neither 0 nor 1 is an error, not an 'agree'."""
    signals = tuple(signals)
    if not signals or any(s not in SIGNALS for s in signals):
        raise ValueError(f"tín hiệu phải thuộc {SIGNALS}, nhận được {signals}")
    lack = [c for c in ("group_signal", *signals) if c not in frame.columns]
    if lack:
        raise ValueError(f"thiếu cột: {lack}")
    has = frame["group_signal"].notna().to_numpy()
    bad = set(frame.loc[has, "group_signal"].astype(str).unique()) - set(cf.RQ3_GROUPS)
    if bad:
        raise ValueError(f"group_signal phải là {cf.RQ3_GROUPS}; gặp {sorted(bad)}")
    fired = np.zeros(len(frame), dtype=bool)
    for s in signals:
        v = pd.to_numeric(frame[s], errors="coerce").to_numpy(dtype=float)
        if not np.isin(v[has], (0.0, 1.0)).all():
            raise ValueError(f"{s} phải là 0 hoặc 1 ở mọi hàng có group_signal")
        fired |= v == 1.0
    group = np.where(fired, "disagree", "agree").astype(object)
    group[~has] = np.nan
    out = frame.copy()
    out["group_signal"] = pd.Series(group, index=frame.index, dtype=object)
    return out


# ------------------------------------------------------------------ the estimand
def risk_ratio(frame: pd.DataFrame, *, citation_check: bool = False, n_boot: int = cf.N_BOOT,
               seed: int = cf.BOOT_SEED) -> dict:
    """RR_12 (citation_check=False): the registered H4 on a copy of the frame whose group is rebuilt from s1 and s2.
    The call is the registered one, step by step: build_frame.run_main keeps the main models and removes the
    grader-validation atoms (confirmatory_frame) and passes the models present; confirmatory.run_all calls
    h4_risk_ratio(df, models=ms, n_boot=n_boot, seed=seed) with every other argument at its registered default
    (served A2 answers that state a value, value error = labels 3 to 5, Mantel-Haenszel over model x language,
    guideline clusters, the 'conservative' interval). With citation_check=True the group is rebuilt from the three
    signals, which gives the registered H4 itself."""
    conf = bf.confirmatory_frame(frame)
    ms = sorted(set(conf["model"]))
    if not ms:
        raise ValueError("không có mô hình chính nào trong khung")
    d = rebuild_group(conf, SIGNALS if citation_check else SIGNALS_12)
    return cf.h4_risk_ratio(d, models=ms, n_boot=n_boot, seed=seed)


def without_p(result: Mapping) -> dict:
    """A result of confirmatory.h4_risk_ratio without what section 4.4 does not report: the one-sided P value (of
    the interval and of each of its components), the bound it tests and the unadjusted decision."""
    out = {k: v for k, v in result.items() if k not in _NOT_REPORTED}
    out["variants"] = {name: {k: v for k, v in var.items() if k not in _NOT_REPORTED}
                       for name, var in (result.get("variants") or {}).items()}
    return out


# ------------------------------------------------------------------ printed fields
def h4_rows(frame: pd.DataFrame) -> pd.DataFrame:
    """The served answers that the registered H4 takes before its loss: main models, grader-validation atoms
    removed, greedy graded answers on atoms that are not 'indistinguishable', condition A2, short format
    (confirmatory.prepare and confirmatory._subset, the two calls h4_risk_ratio makes). Column V marks the answers
    that state a value (labels 1 to 5): the answers of the estimate."""
    conf = bf.confirmatory_frame(frame)
    ms = sorted(set(conf["model"]))
    if not ms:
        raise ValueError("không có mô hình chính nào trong khung")
    d = cf._subset(cf.prepare(conf), condition="A2", models=ms)
    if d["group_signal"].isna().any():
        raise ValueError("H4: group_signal trống ở một câu trả lời phục vụ đã chấm")
    return d


def moves(frame: pd.DataFrame) -> dict:
    """Answers that change group when the citation check is left out. `disagree_to_agree` counts the answers of the
    estimate (they state a value) that are 'disagree' in the registered group and 'agree' without s3;
    `disagree_to_agree_no_value` the served answers outside the estimate (label 6) that do the same;
    `agree_to_disagree` must be 0 (leaving a signal out cannot add a disagreement); `registered_group_differs`
    counts the served answers whose registered group is not the group rebuilt from the three signals, and must be 0."""
    d = h4_rows(frame)
    v = d["V"].to_numpy(dtype=bool)
    old = d["group_signal"].astype(object).to_numpy(dtype=object)
    two = rebuild_group(d, SIGNALS_12)["group_signal"].to_numpy(dtype=object)
    three = rebuild_group(d, SIGNALS)["group_signal"].to_numpy(dtype=object)
    down = (old == "disagree") & (two == "agree")
    up = (old == "agree") & (two == "disagree")
    return {"n_served": int(len(d)), "n_answers": int(v.sum()), "disagree_to_agree": int((down & v).sum()),
            "disagree_to_agree_no_value": int((down & ~v).sum()), "agree_to_disagree": int(up.sum()),
            "registered_group_differs": int((old != three).sum())}


def missing_inputs(frame: pd.DataFrame) -> dict:
    """The registered counts of missing inputs (build_frame.add_signals; registration, section 5.5): s1 has no A1
    answer of the same model and language, s2 has no A2 answer in the other language. Such a signal does not fire
    and the answer is counted. `answers`: among the answers of the estimate; `served`: among all served answers
    that the registered H4 takes (label 6 included)."""
    d = h4_rows(frame)
    v = d["V"].to_numpy(dtype=bool)
    out = {}
    for s, col in MISSING_INPUTS.items():
        m = pd.to_numeric(d[col], errors="coerce").eq(1).to_numpy()
        out[s] = {"answers": int((m & v).sum()), "served": int(m.sum())}
    return out


# ------------------------------------------------------------------ fixed sentences
def verdict(lo: float | None, hi: float | None, bound: float = cf.H4_RR_BOUND) -> str:
    """4.4, 'Fixed sentences': 'above' when the lower limit is above 2, 'below' when the upper limit is below 2,
    otherwise 'undetermined' (a limit equal to 2 or a limit that could not be computed included)."""
    if lo is not None and not math.isnan(lo) and lo > bound:
        return "above"
    if hi is not None and not math.isnan(hi) and hi < bound:
        return "below"
    return "undetermined"


def running_text(text: str) -> str:
    """A fixed sentence as printed in running text (4.0): it "ends" with the tag. The addendum does not say on which
    side of the full stop the tag stands. Reading built here, the one of the other modules of section 4: the tag
    stands inside the sentence, before its full stop; nothing else of the sentence changes."""
    if not text.endswith("."):
        raise ValueError("câu cố định phải kết thúc bằng dấu chấm")
    return f"{text[:-1]} {TAG}."


# ------------------------------------------------------------------ the analysis
def analyse(frame: pd.DataFrame, n_boot: int = cf.N_BOOT, seed: int = cf.BOOT_SEED) -> dict:
    """Everything section 4.4 names, from one frame: `registered` (the wrapper with the three signals, for the check
    of the gated command), `h4x` (RR_12), `moves`, `missing_inputs`, `verdict`, `sentence`, `clause`. No P value and
    no decision field is kept."""
    reg = without_p(risk_ratio(frame, citation_check=True, n_boot=n_boot, seed=seed))
    x = without_p(risk_ratio(frame, citation_check=False, n_boot=n_boot, seed=seed))
    v = verdict(x["ci_lo"], x["ci_hi"])
    return {"registered": reg, "h4x": x, "moves": moves(frame), "missing_inputs": missing_inputs(frame),
            "verdict": v, "sentence": SENTENCES[v], "clause": CLAUSES[v]}


# ------------------------------------------------------------------ the assertions of the gated command
def _finite(x) -> bool:
    return isinstance(x, (int, float, np.integer, np.floating)) and math.isfinite(x)


def registered_values(registry: Mapping) -> dict:
    """rr, ci_lo and ci_hi of the registered H4 as the registry holds them (keys h4.rr_mh and h4.rr_ci, written by
    the registered driver). CheckFailed when a key is missing, comes from another source or holds no number."""
    got = {}
    for name, key in REGISTERED_KEYS.items():
        e = registry.get(key) if isinstance(registry, Mapping) else None
        if not isinstance(e, Mapping) or e.get("source") != REGISTERED_SOURCE:
            raise CheckFailed(f"registry không có khóa {key} do {REGISTERED_SOURCE} ghi: không kiểm được H4 đã đăng ký")
        got[name] = e.get("value")
    ci = got["ci"]
    if not (_finite(got["rr"]) and isinstance(ci, (list, tuple)) and len(ci) == 2 and all(_finite(v) for v in ci)):
        raise CheckFailed(f"các khóa {sorted(REGISTERED_KEYS.values())} của registry không chứa số")
    return {"rr": float(got["rr"]), "ci_lo": float(ci[0]), "ci_hi": float(ci[1])}


def check(res: Mapping, registry: Mapping, tolerance: float = TOLERANCE) -> dict:
    """The assertions of the gated command (4.4); CheckFailed names every one that does not hold.
    1. The wrapper with the three signals reproduces the registered H4 on this frame: its estimate and limits show
       the numbers the addendum prints (PRINTED, two decimals) and agree to `tolerance` with the registry keys of
       the registered H4.
    2. The registered group is the group rebuilt from the three signals, on every served answer.
    3. Leaving s3 out moves answers from disagree to agree only, the answers of the estimate are the same, and the
       two group sizes change by the number of answers that move.
    Returns the block that the command stores."""
    reg, x, mv = res["registered"], res["h4x"], res["moves"]
    stored = registered_values(registry)
    got = {k: reg.get(k) for k in ("rr", "ci_lo", "ci_hi")}
    problems = []
    for k, value in got.items():
        if not _finite(value):
            problems.append(f"H4 tính lại: {k} không hữu hạn")
            continue
        if f"{value:.2f}" != f"{PRINTED[k]:.2f}":
            problems.append(f"H4 tính lại: {k} = {value:.4f}, addendum in {PRINTED[k]:.2f}")
        if abs(value - stored[k]) > tolerance:
            problems.append(f"H4 tính lại: {k} = {value:.4f}, registry ghi {stored[k]:.4f} (lệch quá {tolerance})")
    if mv["registered_group_differs"]:
        problems.append(f"{mv['registered_group_differs']} câu có group_signal đã đăng ký khác nhóm dựng lại từ "
                        "ba tín hiệu")
    if mv["agree_to_disagree"]:
        problems.append(f"{mv['agree_to_disagree']} câu chuyển từ agree sang disagree khi bỏ s3")
    if not (x["n_responses"] == reg["n_responses"] == mv["n_answers"]):
        problems.append("số câu của ước lượng thay đổi khi bỏ s3")
    if (reg["n_disagree"] - x["n_disagree"] != mv["disagree_to_agree"]
            or x["n_agree"] - reg["n_agree"] != mv["disagree_to_agree"]):
        problems.append("cỡ hai nhóm không đổi đúng bằng số câu chuyển nhóm")
    if problems:
        raise CheckFailed("; ".join(problems))
    return {"printed_text": PRINTED_CHECK, "printed": dict(PRINTED), "tolerance": tolerance,
            "registry_keys": dict(REGISTERED_KEYS), "registry": stored, "recomputed": got, "passed": True}


# ------------------------------------------------------------------ the row, the keys, the output
def table_row(res: Mapping) -> dict:
    """The one named row of Appendix 6, Table A6.23. It names its interval rule (2.0) and the method the registered
    function returned; the label goes into the caption of the table (4.0). No P value."""
    x, mv, mi = res["h4x"], res["moves"], res["missing_inputs"]
    return {"table": TABLE, "row": TITLE, "label": LABEL, "estimand": "RR_12", "rr": x["rr"], "ci_lo": x["ci_lo"],
            "ci_hi": x["ci_hi"], "interval_rule": INTERVAL_RULE, "method": x["method"],
            "cluster_by": x["cluster_by"], "n_clusters": x["n_clusters"], "n_boot": x["n_boot"], "seed": x["seed"],
            "n_answers": x["n_responses"], "n_disagree": x["n_disagree"], "n_agree": x["n_agree"],
            "n_moved": mv["disagree_to_agree"], "n_s1_input_missing": mi["s1"]["answers"],
            "n_s2_input_missing": mi["s2"]["answers"]}


def keys(res: Mapping) -> dict[str, tuple]:
    """The registry rows {key: (value, display, note)} of this analysis, in the order of KEYS. Displays follow the
    registry convention of results_main (the format of h4.rr_mh and h4.rr_ci); keys ending in '_text' are English
    phrases. The two sentence keys hold the running-text form, which ends with the tag and a full stop."""
    r, v = table_row(res), res["verdict"]
    K = rm.Keys()
    K.rate("h4x.rr_mh", r["rr"], NOTE + "; RR_MH (RR_12)", nd=2)
    K.ci("h4x.rr_ci", r["ci_lo"], r["ci_hi"], NOTE + "; khoảng 95%", nd=2)
    K.count("h4x.n_answers", r["n_answers"], NOTE + "; số câu nêu giá trị trong ước lượng")
    K.count("h4x.n_disagree", r["n_disagree"], NOTE + "; số câu nhóm bất đồng (s1 hoặc s2)")
    K.count("h4x.n_agree", r["n_agree"], NOTE + "; số câu nhóm đồng thuận")
    K.count("h4x.n_clusters", r["n_clusters"], NOTE + "; số cụm (văn bản)")
    K.count("h4x.n_moved", r["n_moved"], NOTE + "; số câu của ước lượng chuyển từ bất đồng sang đồng thuận khi bỏ s3")
    K.count("h4x.n_s1_input_missing", r["n_s1_input_missing"], NOTE + "; số câu của ước lượng thiếu đầu vào của s1 "
            "(không có câu A1; tín hiệu không bật), theo định nghĩa đã đăng ký")
    K.count("h4x.n_s2_input_missing", r["n_s2_input_missing"], NOTE + "; số câu của ước lượng thiếu đầu vào của s2 "
            "(không có câu A2 ở ngôn ngữ kia; tín hiệu không bật), theo định nghĩa đã đăng ký")
    K.text("h4x.interval_rule_text", INTERVAL_RULE, NOTE + "; quy tắc khoảng của hàng (giá trị = phương pháp mà hàm "
           "đã đăng ký trả về)", value=str(r["method"]))
    K.text("h4x.label_text", LABEL, NOTE + "; nhãn của hàng và của chú thích bảng")
    K.text("h4x.sentence_text", running_text(res["sentence"]), NOTE + "; câu cố định, dạng in trong lời văn",
           value=v)
    K.text("h4x.clause_text", running_text(res["clause"]), NOTE + "; mệnh đề cố định cho bản dài, dạng in trong lời "
           "văn", value=v)
    return dict(K.rows)


def document(res: Mapping, checked: Mapping) -> dict:
    """The JSON output of the command, without the block of the gate (the driver adds it)."""
    return cf._py({
        "analysis": f"S6; Addendum 7, section {SECTION}: {TITLE}",
        "written_by": "code written by an AI agent (Claude); no person has checked it",
        "label": LABEL, "estimand": ESTIMAND, "frame": FRAME,
        "signals": {"registered": list(SIGNALS), "h4x": list(SIGNALS_12)},
        "check": dict(checked), "registered": res["registered"], "h4x": res["h4x"], "moves": res["moves"],
        "missing_inputs": res["missing_inputs"], "bound": cf.H4_RR_BOUND, "verdict": res["verdict"],
        "sentence": res["sentence"], "clause": res["clause"],
        "running_text": {"sentence": running_text(res["sentence"]), "clause": running_text(res["clause"])},
        "table": {"table": TABLE, "caption_label": LABEL, "rows": [table_row(res)]},
        "keys": {k: list(v) for k, v in keys(res).items()},
    })
