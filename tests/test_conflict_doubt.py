"""Tests of S3 of Addendum 7 (vnsoc.analysis.conflict_doubt, scripts/analysis/conflict_doubt.py): pairing quality on
conflict pairs and the excess by AI-audit doubt. Addendum draft, sections 4.0 and 4.2; plan, section S3.
Written by an AI agent (Claude) on 24 December 2026; no person has checked this code.

Every frame here is synthetic (tests/addendum7_frames.py): answers are planted so that each estimand is known by
construction. The only real inputs are the audit files and the frozen atoms, which hold no model answer. No test
writes the registry, the hash list, the filing record or an official output of the repository.
"""
from __future__ import annotations

import ast
import csv
import inspect
import io
import json
import re
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy.stats import beta

import addendum7_frames as a7
from vnsoc import grade as G
from vnsoc.analysis import addendum7_gate as gate
from vnsoc.analysis import atom_rules as ar
from vnsoc.analysis import build_frame as bf
from vnsoc.analysis import confirmatory as cf
from vnsoc.analysis import conflict_doubt as cd
from vnsoc.analysis import sensitivity_m2 as sm
from vnsoc.run import filing7

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "review" / "method_upgrade_2026-12-23" / "addendum7_draft_stored.md"
MODULE, DRIVER, _ = gate.module_files("conflict_doubt")
frozen_data = pytest.mark.skipif(not a7.have_frozen(), reason="cần dữ liệu đóng băng")
N_ITEMS, N_FAMILIES, N_GUIDELINES = 120, 40, 30
A1VI = ("A1", "vi", "short")
CELLS = (A1VI, ("A1", "en", "short"), ("A0", "vi", "short"))      # H1 reads the first; the others must not count
B = 300                                                         # resamples in tests; the registered number is 10,000
WORDS = {8: "eight", 9: "Nine"}
OUTPUTS = (cd.STRATA_FILE, "results/tables/conflict_doubt_audit.json", "results/tables/conflict_doubt.json",
           "results/tables/conflict_doubt_delta.csv", "results/tables/conflict_doubt_bound.csv")
GUARDED = (gate.HASH_LIST, gate.AMENDMENTS, gate.RECORD, "/".join(a7.REGISTRY), *OUTPUTS)


def draft() -> str:
    return DRAFT.read_bytes().decode("utf-8").replace("\r\n", "\n")          # line breaks only


def section(text: str, start: str, end: str) -> str:
    return text[text.index(start):text.index(end)]


@pytest.fixture(autouse=True)
def repository_files_untouched():
    """No test creates or changes the registry, the hash list, the filing record or an official output file."""
    def state():
        return {f: (filing7.sha256(ROOT / f) if (ROOT / f).is_file() else None) for f in GUARDED}

    before = state()
    yield
    assert state() == before


# ------------------------------------------------------------------ the synthetic world
@pytest.fixture(scope="module")
def small():
    return a7.small_frozen(n_items=N_ITEMS, n_families=N_FAMILIES, n_guidelines=N_GUIDELINES, seed=3)


def guideline_number(fz, aid: str) -> int:
    return int(fz.atoms[aid]["guideline"].rsplit("-", 1)[1])


DOUBTED = (("pass", "unsure"), ("unsure", "pass"), ("pass", "fail"), ("fail", "pass"), ("unsure", "unsure"),
           ("unsure", "fail"), ("fail", "unsure"), ("fail", "fail"))


def planted_strata(fz) -> list[dict]:
    """G1 = the items of the first eight guidelines (so that G1 has fewer than 20 guideline clusters and G0 has 22),
    with the eight doubted pairs of verdicts in turn; G0 = the others, (pass, pass). Built by hand, not by
    conflict_doubt.doubt_strata."""
    rows, j = [], 0
    for a in sorted(a7.item_ids(fz, "h1")):
        if guideline_number(fz, a) < 8:
            va, vb = DOUBTED[j % len(DOUBTED)]
            j += 1
            rows.append({"atom_id": a, "stratum": "G1", "verdict_a": va, "verdict_b": vb})
        else:
            rows.append({"atom_id": a, "stratum": "G0", "verdict_a": "pass", "verdict_b": "pass"})
    return rows


def planted_frame(fz, foreign, decoy, seed: int = 11) -> pd.DataFrame:
    """Answers known by construction: every model states a conflicting foreign value on the items of `foreign` and
    the decoy on the items of `decoy`, at A1 in Vietnamese; another value on every other item. No MoH answer, no
    abstention, no failed request. The English A1 cell and the A0 cell hold other answers."""
    return a7.main_frame(fz=fz, cells=CELLS, seed=seed, foreign={a: 1.0 for a in foreign},
                         decoy={a: 1.0 for a in decoy}, moh=0.0, superseded=0.0, abstain=0.0, error=0.0, pending=0.0,
                         truncated=0.0)


def expected_delta(fz, items, foreign, decoy) -> float:
    """(items with a foreign answer − sum of k_i over items with a decoy answer) / items: every model answers alike."""
    items = set(items)
    return (len(items & set(foreign)) - sum(fz.atoms[a]["k_foreign"] for a in items & set(decoy))) / len(items)


class World:
    """One planted main frame with its strata and the answers known by construction."""

    def __init__(self, fz, foreign, decoy, seed=11):
        self.fz, self.rows = fz, planted_strata(fz)
        self.items = {s: [r["atom_id"] for r in self.rows if r["stratum"] == s] for s in ("G0", "G1")}
        self.foreign, self.decoy = sorted(foreign(self.items)), sorted(decoy(self.items))
        self.frame = planted_frame(fz, self.foreign, self.decoy, seed)
        self.conf = bf.confirmatory_frame(self.frame)
        self.index = ar.moh_value_index(fz.atoms.values(), scope=ar.STRICT_PRIMARY, drugs=fz.synonyms,
                                        combos=fz.combos)
        self.delta = {s: expected_delta(fz, self.items[s], self.foreign, self.decoy) for s in ("G0", "G1")}

    def h1(self) -> pd.DataFrame:
        """The A1 Vietnamese short answers of the main models, selected here without the code under test."""
        d = self.frame
        return d[d["model"].isin(a7.MAIN_MODELS) & d["condition"].eq("A1") & d["language"].eq("vi")
                 & d["format"].eq("short")]

    def strict_delta(self, s: str) -> tuple[float, int]:
        """The strict Δ of a stratum, counted here: a foreign answer is withdrawn when it states the nearer foreign
        value (1.5 x the MoH value) on an item whose family has that value as an MoH value elsewhere."""
        d = self.h1()
        d = d[d["atom_id"].isin(self.items[s])]
        total, withdrawn = 0.0, 0
        for r in d.itertuples():
            atom = self.fz.atoms[r.atom_id]
            ambiguous = f"S-E-{r.atom_id[2:]}" in self.fz.atoms
            if r.label == 4:
                near = bf.value_from_repr(r.parsed[0]).lo == 1.5 * atom["vn"][0]["lo"]
                if ambiguous and near:
                    withdrawn += 1
                else:
                    total += 1.0
            if bool(r.decoy_match):
                total -= atom["k_foreign"]
        return total / len(d), withdrawn


@pytest.fixture(scope="module")
def w1(small):
    """G0: two items in three with a foreign answer, a few decoys; G1: no foreign answer, a decoy on every other
    item. Δ_G0 is far above zero and Δ_G1 far below."""
    return World(small,
                 foreign=lambda it: [a for i, a in enumerate(it["G0"]) if i % 3 != 2],
                 decoy=lambda it: [a for i, a in enumerate(it["G0"]) if i % 12 == 2]
                 + [a for i, a in enumerate(it["G1"]) if i % 2 == 0])


@pytest.fixture(scope="module")
def w2(small):
    """G0: one foreign answer and one decoy with k = 1, so Δ_G0 is exactly zero; G1: a foreign answer on three
    items in four."""
    def one_each(it):
        k1 = [a for a in it["G0"] if small.atoms[a]["k_foreign"] == 1]
        return k1[:1], k1[5:6]

    return World(small, foreign=lambda it: one_each(it)[0] + [a for i, a in enumerate(it["G1"]) if i % 4 != 3],
                 decoy=lambda it: one_each(it)[1], seed=12)


# ------------------------------------------------------------------ synthetic audit files with known counts
def write_csv(path: Path, columns, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(columns)
    w.writerows(rows)
    path.write_bytes(buf.getvalue().encode("utf-8"))


def write_audit(root: Path, fz, rows) -> None:
    """Audit files of the plan's layout under `root`. Pairs: 30 conflict pairs, 27 passed, the three failures on
    `same_question`; ten of the 30 on H1 items, nine of them passed; 30 concordant pairs, 29 passed, the failure on
    `foreign_value`. Extraction sample: 40 conflict items with two errors, 20 random items with five. Verdicts of
    the two passes: those of `rows`, split over two files per pass, with items outside H1 beside them."""
    h1 = sorted(a7.item_ids(fz, "h1"))
    sample, final = [], []
    for i in range(30):
        atom = h1[i] if i < 10 else f"X-{i:03d}"
        failed = i in (2, 12, 22)
        sample.append((atom, f"R-{i:03d}", "conflict"))
        final.append((atom, f"R-{i:03d}", "fail" if failed else "pass", "pass", "fail" if failed else "pass"))
    for i in range(30):
        sample.append((f"Y-{i:03d}", f"Q-{i:03d}", "concordant"))
        final.append((f"Y-{i:03d}", f"Q-{i:03d}", "pass", "fail" if i == 7 else "pass", "fail" if i == 7 else "pass"))
    write_csv(root / cd.PAIRS_SAMPLE, ("atom_id", "record_id", "conflict_status"), sample)
    write_csv(root / cd.PAIRS_FINAL, ("atom_id", "record_id", "same_question", "foreign_value", "verdict"),
              reversed(final))                                   # another order than the sample, as the real files
    ext = [("conflict", f"E-{i:03d}", "fail" if i < 2 else "pass") for i in range(40)]
    ext += [("random", f"F-{i:03d}", "fail" if i < 5 else "pass") for i in range(20)]
    write_csv(root / cd.EXTRACTION_SAMPLE, ("stratum", "atom_id"), [(s, a) for s, a, _ in ext])
    write_csv(root / cd.EXTRACTION_FINAL, ("atom_id", "verdict"), [(a, v) for _, a, v in ext])
    half = len(rows) // 2
    for folder, col in ((cd.PASS_A, "verdict_a"), (cd.PASS_B, "verdict_b")):
        extra = [("Z-001", "fail"), ("Z-002", "unsure")]         # items outside H1 are in the files too
        write_csv(root / folder / "conf__01.csv", ("atom_id", "verdict"),
                  [(r["atom_id"], r[col]) for r in rows[:half]] + extra[:1])
        write_csv(root / folder / "conf__02.csv", ("atom_id", "verdict"),
                  [(r["atom_id"], r[col]) for r in rows[half:]] + extra[1:])


def exact(k: int, n: int) -> tuple[float, float]:
    """Two-sided exact binomial 95% limits, written out here (not the function under test)."""
    return (0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1)),
            1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k)))


def upper(k: int, n: int) -> float:
    return 1.0 if k >= n else float(beta.ppf(0.975, k + 1, n - k))


def synthetic_stated() -> dict:
    """What the files of write_audit and the strata of planted_strata give, worked out by hand."""
    lo, hi = exact(27, 30)
    u_e, u_c, u_r = upper(2, 40), upper(3, 30), upper(4, 60)
    return {
        "n_items": N_ITEMS,
        "pairs.conflict.k": 27, "pairs.conflict.n": 30, "pairs.conflict.p": "0.900",
        "pairs.conflict.lo": f"{lo:.3f}", "pairs.conflict.hi": f"{hi:.3f}",
        "pairs.all.k": 56, "pairs.all.n": 60, "pairs.all.p": f"{56 / 60:.3f}",
        "pairs.conflict_h1.n": 10, "pairs.conflict_h1.k": 9,
        "pairs.conflict.n_fail": 3, "pairs.conflict.n_fail_same_question": 3,
        "bound.conflict_pair.args": (2, 40, 3, 30, N_ITEMS), "bound.registered.args": (2, 40, 4, 60, N_ITEMS),
        "bound.conflict_pair.u_pairs": f"{u_c:.3f}", "bound.registered.u_pairs": f"{u_r:.3f}",
        "bound.conflict_pair.u_union": f"{u_e + u_c:.3f}", "bound.registered.u_union": f"{u_e + u_r:.3f}",
        "bound.conflict_pair.n": round((u_e + u_c) * N_ITEMS), "bound.registered.n": round((u_e + u_r) * N_ITEMS),
        "strata.g0.n_items": 88, "strata.g0.n_families": 40, "strata.g0.n_guidelines": 22,
        "strata.g1.n_items": 32, "strata.g1.n_families": 32, "strata.g1.n_guidelines": 8,
        "strata.fail_only.g0": 100, "strata.fail_only.g1": 20,
    }


def size_table(count: int = 321, replicates: int = 500) -> str:
    return ("cell,replicates,count,true_delta\n26,500,300,0.05\n28,2000,40,\n"
            f"29,{replicates},{count},0.05\n")


# ------------------------------------------------------------------ fixed text against the addendum draft
def test_fixed_sentences_verbs_and_labels_are_those_of_the_draft():
    text = draft()
    s40 = section(text, "### 4.0 Rules for all rows of this section", "### 4.1 ")
    s42 = section(text, "### 4.2 Pairing quality on conflict pairs (S3)", "### 4.3 ")
    s20 = section(text, "### 2.0 Rules for all rows of this section", "### 2.1 ")
    S = cd.STATED
    pairs = cd.SENT_PAIRS.format(n=S["pairs.conflict.n"], k=S["pairs.conflict.k"], p=S["pairs.conflict.p"],
                                 lo=S["pairs.conflict.lo"], hi=S["pairs.conflict.hi"], n_on=S["pairs.conflict_h1.n"],
                                 n_items=S["n_items"], k_on=S["pairs.conflict_h1.k"])
    assert f'- "{pairs}"\n' in s42
    assert f'- "{cd.SENT_BOUND.format(u="U", n="N", n_items=S["n_items"])}" For the recomputed tipping point' in s42
    g = cd.SENT_G.format(n=f'[{S["strata.g0.n_items"]} | {S["strata.g1.n_items"]}]',
                         who=f'[{cd.WHO["G0"]} | {cd.WHO["G1"]}]', verb="[" + " | ".join(cd.VERBS.values()) + "]",
                         delta="Δ", interval="interval")
    assert f'one sentence each, with three branches: "{g}" Lower limit above 0; interval includes 0; upper limit ' \
           'below 0.\n' in s42
    assert f'- After the G0 sentence, when its lower limit is not above 0: "{cd.SENT_G0_ADDED}"\n' in s42
    assert f'- Both G sentences end "{cd.TAG_G}".\n' in s42
    assert f"Table A6.20 prints {cd.TABLE_BOUND_NOTE}; no sentence beyond the bound sentence." in s42
    assert "Verdict `" + "` or `".join(cd.DOUBT) + "` in pass A or pass B." in s42
    assert f'Every row of this section is labelled "{cd.LABEL}".' in s40
    assert f'when printed in running text, ends "{cd.TAG}" or with the longer tag that its subsection fixes' in s40
    assert cd.TAG == f"({cd.LABEL})" and cd.TAG_G.startswith(f"({cd.LABEL}; ")
    assert "This addendum fixes the verbs: " + ", ".join(f'"{v}"' for v in cd.VERBS.values()) + "." in s20
    assert list(cd.VERBS) == ["above", "includes", "below"]
    assert f"with {cd.N_BOOT:,} resamples, seed {cd.BOOT_SEED} and conflict families as clusters" in s20
    assert (cd.N_BOOT, cd.BOOT_SEED) == (cf.N_BOOT, cf.BOOT_SEED) == (10_000, 20261001)
    assert cf.PRIMARY_RULE == "conservative" and '`confirmatory.cluster_interval(primary="conservative")`' in s20
    assert f"`{cd.STRATA_FILE}`, fixed by its SHA-256" in s42 and "registry keys `dbt.*`" in s42
    assert cd.MAIN_FRAME == gate.FRAMES["main"] and f"Main frame: `{cd.MAIN_FRAME}` (grader 1.4.0)" in s40
    assert f"`{cd.PAIRS_SAMPLE}` and `{Path(cd.PAIRS_FINAL).name}` (`verdict`, `same_question`)" in s42
    assert f"`{cd.PASS_A}/*.csv` and `{Path(cd.PASS_B).name}/*.csv`" in s42
    assert set(cd.NEED) <= set(gate.listed_files())               # both data files are in section 7


def test_no_result_digit_is_typed_in_a_sentence_and_confirmed_is_never_used():
    for s in (cd.SENT_PAIRS, cd.SENT_BOUND, cd.SENT_G, cd.SENT_G0_ADDED, cd.TAG, cd.TAG_G, *cd.VERBS.values(),
              *cd.WHO.values(), cd.LABEL, *cd.RULES.values(), cd.EXACT):
        assert "confirmed" not in s.lower()
        # no digit but the date the sample was drawn and the name of the hypothesis
        assert re.findall(r"\d+", s.replace("14 October 2026", "").replace("H1 answers", "")) == []
    assert "pre-specified" not in cd.LABEL and "E1" not in cd.TAG_G          # S3 has no extension row


def test_stated_numbers_are_the_numbers_of_the_draft():
    text, S = draft(), cd.STATED
    s42 = section(text, "### 4.2 Pairing quality on conflict pairs (S3)", "### 4.3 ")
    assert (f"Conflict pairs: {S['pairs.conflict.k']} of {S['pairs.conflict.n']}, {S['pairs.conflict.p']} "
            f"({S['pairs.conflict.lo']} to {S['pairs.conflict.hi']}). All pairs, as registered: {S['pairs.all.k']} of "
            f"{S['pairs.all.n']}, {S['pairs.all.p']}. {WORDS[S['pairs.conflict_h1.n']]} of the "
            f"{S['pairs.conflict.n']} sit on the {S['n_items']} items; {S['pairs.conflict_h1.k']} of them passed.") in s42
    new, reg = S["bound.conflict_pair.args"], S["bound.registered.args"]
    assert (f"`atom_rules.false_conflict_bound({', '.join(map(str, new))})` beside the registered "
            f"`({', '.join(map(str, reg))})`: pair bound {S['bound.conflict_pair.u_pairs']} against "
            f"{S['bound.registered.u_pairs']}, union {S['bound.conflict_pair.u_union']} against "
            f"{S['bound.registered.u_union']}, {S['bound.conflict_pair.n']} items against "
            f"{S['bound.registered.n']}.") in s42
    assert f"The tipping point (registered value {S['tipping.registered']}) is recomputed by " \
           "`sensitivity_m2.tipping_points_union`; this call reads the main frame and is gated." in s42
    assert (f"G0: the {S['strata.g0.n_items']} items that neither AI audit pass doubted "
            f"({S['strata.g0.n_families']} families, {S['strata.g0.n_guidelines']} guidelines). G1: the "
            f"{S['strata.g1.n_items']} items doubted by at least one pass ({S['strata.g1.n_families']} families, "
            f"{S['strata.g1.n_guidelines']} guidelines).") in s42
    assert (f"With `fail` alone the strata would be {S['strata.fail_only.g0']} and {S['strata.fail_only.g1']}; that "
            "version is not used.") in s42
    assert f"all {WORDS[S['pairs.conflict.n_fail']]} failed pairs failed on `same_question`" in s42
    assert f"G1 has {S['strata.g1.n_guidelines']} guidelines, below `MIN_CLUSTERS_BCA` = {cf.MIN_CLUSTERS_BCA}" in s42
    assert new[2:4] == (S["pairs.conflict.n_fail"], S["pairs.conflict.n"]) and new[4] == reg[4] == S["n_items"]
    assert reg[2:4] == (S["pairs.all.n"] - S["pairs.all.k"], S["pairs.all.n"]) and new[:2] == reg[:2]
    assert S["strata.g0.n_items"] + S["strata.g1.n_items"] == S["n_items"]
    assert S["strata.fail_only.g0"] + S["strata.fail_only.g1"] == S["n_items"]
    assert (f"| {cd.G0_POWER_CELL} | Section 4.2, stratum G0, three main models | three | "
            f"{S['strata.g0.n_items']} | power, modest effect (true Δ 0.0500) | 0.10 | 0.05 | "
            f"{cd.G0_POWER_REPLICATES} |") in text


# ------------------------------------------------------------------ part (a)
def test_pair_rates_by_stratum_with_the_exact_interval(small, tmp_path):
    write_audit(tmp_path, small, planted_strata(small))
    h1 = a7.item_ids(small, "h1")
    r = cd.pair_rates(cd.read_csv(tmp_path / cd.PAIRS_SAMPLE), cd.read_csv(tmp_path / cd.PAIRS_FINAL), h1)
    assert list(r["strata"]) == ["conflict", "concordant"]
    c, o = r["strata"]["conflict"], r["strata"]["concordant"]
    assert (c["k"], c["n"], c["n_fail"], c["n_fail_same_question"]) == (27, 30, 3, 3) and c["p"] == 0.9
    assert (c["lo"], c["hi"]) == pytest.approx(exact(27, 30), abs=1e-12) and c["interval_rule"] == "exact binomial"
    assert (o["k"], o["n"], o["n_fail"], o["n_fail_same_question"]) == (29, 30, 1, 0)
    assert (o["lo"], o["hi"]) == pytest.approx(exact(29, 30), abs=1e-12)
    assert (r["all"]["k"], r["all"]["n"]) == (56, 60) and r["all"]["p"] == pytest.approx(56 / 60)
    assert (r["conflict_h1"]["n"], r["conflict_h1"]["k"]) == (10, 9)
    assert r["failed_conflict_pairs"] == sorted([f"{sorted(h1)[2]}|R-002", "X-012|R-012", "X-022|R-022"])
    # the H1 count is of conflict pairs only: a concordant pair on an H1 item does not enter it
    sample = cd.read_csv(tmp_path / cd.PAIRS_SAMPLE)
    sample[-1] = {**sample[-1], "atom_id": sorted(h1)[50]}
    final = [{**x, "atom_id": sorted(h1)[50]} if x["record_id"] == sample[-1]["record_id"] else x
             for x in cd.read_csv(tmp_path / cd.PAIRS_FINAL)]
    assert cd.pair_rates(sample, final, h1)["conflict_h1"] == r["conflict_h1"]


def test_pair_rates_refuses_files_that_do_not_hold_the_same_pairs():
    sample = [{"atom_id": "a", "record_id": "r1", "conflict_status": "conflict"},
              {"atom_id": "b", "record_id": "r2", "conflict_status": "concordant"}]
    final = [{"atom_id": "a", "record_id": "r1", "verdict": "pass", "same_question": "pass"},
             {"atom_id": "b", "record_id": "r2", "verdict": "fail", "same_question": "pass"}]
    assert cd.pair_rates(sample, final, [])["all"]["k"] == 1
    for bad_sample, bad_final in (
            (sample + sample[:1], final),                                            # a pair listed twice
            (sample, final[:1] + [{**final[1], "record_id": "r9"}]),                 # another pair
            (sample, [final[0], {**final[1], "verdict": "unsure"}]),                 # a verdict outside pass / fail
            ([{**sample[0], "conflict_status": "concordant"}, sample[1]], final),    # no conflict stratum
            ([{**sample[0], "conflict_status": "odd"}, sample[1]], final),           # an unknown stratum
            ([{"atom_id": "a", "record_id": "r1"}], final[:1])):                     # a missing column
        with pytest.raises(ValueError):
            cd.pair_rates(bad_sample, bad_final, [])


# ------------------------------------------------------------------ part (b), the bounds
def test_bounds_put_both_inputs_on_the_conflict_stratum(small, tmp_path):
    write_audit(tmp_path, small, planted_strata(small))
    ke, ne = cd.extraction_inputs(cd.read_csv(tmp_path / cd.EXTRACTION_FINAL),
                                  cd.read_csv(tmp_path / cd.EXTRACTION_SAMPLE))
    assert (ke, ne) == (2, 40)                                    # the conflict stratum only: not 7 of 60
    A = cd.audit_pairs(tmp_path, a7.item_ids(small, "h1"))
    new, reg = A["bounds"]["conflict_pair"], A["bounds"]["registered"]
    assert new["args"] == [2, 40, 3, 30, N_ITEMS] and reg["args"] == [2, 40, 4, 60, N_ITEMS]
    u_e, u_c, u_r = upper(2, 40), upper(3, 30), upper(4, 60)
    assert new["u_extraction"] == reg["u_extraction"] == pytest.approx(u_e, abs=1e-12)
    assert new["u_pairs"] == pytest.approx(u_c, abs=1e-12) and reg["u_pairs"] == pytest.approx(u_r, abs=1e-12)
    assert new["u_union"] == pytest.approx(u_e + u_c, abs=1e-12) and new["u_union"] < 1
    assert new["false_conflicts"] == pytest.approx((u_e + u_c) * N_ITEMS, abs=1e-9)
    assert new["false_conflicts_n"] == round((u_e + u_c) * N_ITEMS) > reg["false_conflicts_n"]
    assert new == {"args": new["args"], "false_conflicts_n": new["false_conflicts_n"],
                   **ar.false_conflict_bound(2, 40, 3, 30, N_ITEMS)}               # the registered function, unchanged
    assert set(A["inputs"]) == {cd.PAIRS_SAMPLE, cd.PAIRS_FINAL, cd.EXTRACTION_SAMPLE, cd.EXTRACTION_FINAL}
    assert A["inputs"][cd.PAIRS_FINAL] == filing7.sha256(tmp_path / cd.PAIRS_FINAL)
    (tmp_path / cd.EXTRACTION_FINAL).unlink()
    with pytest.raises(FileNotFoundError, match="extraction2_final"):
        cd.audit_pairs(tmp_path, a7.item_ids(small, "h1"))


# ------------------------------------------------------------------ part (c), the strata
@pytest.mark.parametrize("va", cd.VERDICTS)
@pytest.mark.parametrize("vb", cd.VERDICTS)
def test_an_item_is_doubted_when_either_pass_gave_unsure_or_fail(va, vb):
    rows = cd.doubt_strata(["b", "a"], {"a": va, "b": "pass", "z": "fail"}, {"a": vb, "b": "pass"})
    assert [r["atom_id"] for r in rows] == ["a", "b"]             # sorted; an item outside H1 is not a row
    assert rows[0] == {"atom_id": "a", "stratum": "G0" if (va, vb) == ("pass", "pass") else "G1", "verdict_a": va,
                       "verdict_b": vb}
    assert rows[1]["stratum"] == "G0"


def test_strata_from_the_two_passes_and_their_counts(small, tmp_path):
    rows = planted_strata(small)
    write_audit(tmp_path, small, rows)
    va, vb = cd.read_verdicts(tmp_path / cd.PASS_A), cd.read_verdicts(tmp_path / cd.PASS_B)
    assert len(va) == len(vb) == N_ITEMS + 2 and va["Z-001"] == "fail"
    got = cd.doubt_strata(a7.item_ids(small, "h1"), va, vb)
    assert got == rows
    c = cd.strata_counts(got, small.meta)
    assert c["n_items"] == N_ITEMS
    assert c["G0"] == {"n_items": 88, "n_families": 40, "n_guidelines": 22}
    assert c["G1"] == {"n_items": 32, "n_families": 32, "n_guidelines": 8}
    assert c["fail_only"] == {"G0": 100, "G1": 20, "used": False}
    assert cd.stratum_items(got) == {s: [r["atom_id"] for r in rows if r["stratum"] == s] for s in ("G0", "G1")}
    with pytest.raises(ValueError):                               # an H1 item without a verdict in pass B
        cd.doubt_strata(a7.item_ids(small, "h1"), va, {k: v for k, v in vb.items() if k != rows[0]["atom_id"]})
    with pytest.raises(ValueError):                               # not exactly the H1 items
        cd.strata_counts(got[1:], small.meta)
    with pytest.raises(ValueError):
        cd.strata_counts([*got, {"atom_id": "S-E-000", "stratum": "G0", "verdict_a": "pass", "verdict_b": "pass"}],
                         small.meta)


def test_read_verdicts_refuses_a_second_verdict_and_an_unknown_one(tmp_path):
    write_csv(tmp_path / "A" / "x__01.csv", ("atom_id", "verdict"), [("a", "pass"), ("b", "unsure")])
    write_csv(tmp_path / "A" / "x__02.csv", ("atom_id", "verdict"), [("c", "fail")])
    assert cd.read_verdicts(tmp_path / "A") == {"a": "pass", "b": "unsure", "c": "fail"}
    write_csv(tmp_path / "B" / "x__01.csv", ("atom_id", "verdict"), [("a", "pass")])
    write_csv(tmp_path / "B" / "x__02.csv", ("atom_id", "verdict"), [("a", "fail")])
    with pytest.raises(ValueError):
        cd.read_verdicts(tmp_path / "B")
    write_csv(tmp_path / "C" / "x__01.csv", ("atom_id", "verdict"), [("a", "maybe")])
    with pytest.raises(ValueError):
        cd.read_verdicts(tmp_path / "C")
    (tmp_path / "D").mkdir()
    with pytest.raises(FileNotFoundError):
        cd.read_verdicts(tmp_path / "D")


def test_strata_file_layout_and_what_its_reader_refuses(small):
    rows = planted_strata(small)
    data = cd.strata_csv(rows)
    lines = data.decode("utf-8").split("\n")
    assert b"\r" not in data and data.endswith(b"\n") and not data.startswith(b"\xef\xbb\xbf")
    assert lines[0] == "atom_id,stratum,verdict_a,verdict_b" == ",".join(cd.STRATA_COLUMNS)
    assert len(lines) == N_ITEMS + 2 and lines[1] == ",".join(rows[0][c] for c in cd.STRATA_COLUMNS)
    assert lines[1] == "S-000,G1,pass,unsure" and lines[3] == "S-002,G0,pass,pass" and lines[-1] == ""
    assert cd.read_strata(data) == rows

    def edited(i, **kw):
        return cd.strata_csv([{**r, **kw} if j == i else r for j, r in enumerate(rows)])

    g0, g1 = (next(i for i, r in enumerate(rows) if r["stratum"] == s) for s in ("G0", "G1"))
    for bad in (data.replace(b"atom_id,stratum", b"atom_id,group"),            # another header
                cd.strata_csv(rows + rows[-1:]),                                 # an item twice
                cd.strata_csv(rows[::-1]),                                       # not sorted
                edited(g0, stratum="G1"),                                        # doubted without a doubting verdict
                edited(g1, stratum="G0"),                                        # a doubting verdict, not doubted
                edited(g0, verdict_b="unsure"),                                  # the same, the other way round
                edited(g0, verdict_a="maybe"), edited(g0, stratum="G2"), b"atom_id,stratum,verdict_a,verdict_b\n"):
        with pytest.raises(ValueError):
            cd.read_strata(bad)


def test_check_stated_reports_every_difference():
    view = {"a": 1, "b": "0.500", "c": (1, 2), "d": 4}
    assert cd.check_stated(view, {"a": 1, "b": "0.500", "c": (1, 2), "d": 4, "unused": 9}) == []
    assert cd.check_stated(view, {"a": 2, "b": "0.50", "c": (1, 2)}) == [
        {"name": "a", "stated": 2, "found": 1}, {"name": "b", "stated": "0.50", "found": "0.500"},
        {"name": "d", "stated": None, "found": 4}]                # a count the text does not state is reported too


@frozen_data
def test_the_real_audit_files_give_the_counts_of_the_addendum(tmp_path, capsys, monkeypatch):
    """Audit files and frozen atoms only: no answer is read. The counts are those the addendum prints."""
    fz = a7.frozen()
    A = cd.audit(ROOT, fz.meta)
    view = cd.stated_view(A["pairs"], A["bounds"], A["strata"])
    assert cd.check_stated(view) == [] and set(view) == set(cd.STATED) - {"tipping.registered"}
    assert A["strata"]["G0"] == {"n_items": 175, "n_families": 144, "n_guidelines": 21}
    assert A["strata"]["G1"] == {"n_items": 67, "n_families": 58, "n_guidelines": 19}
    assert A["bounds"]["conflict_pair"]["false_conflicts_n"] == A["bounds"]["conflict_pair"]["false_conflicts_ceiling"]
    assert len(A["inputs"]) == 4 + 27 + 27 and len(A["strata_rows"]) == 242
    # the open point of section 4.2: the two failed conflict pairs that sit on H1 items are the two it names
    on_h1 = set(A["pairs"]["conflict_h1"]["pairs"]) & set(A["pairs"]["failed_conflict_pairs"])
    assert on_h1 == {"A-1019_2025-111|F-resp_infection-183", "A-3610_2015-p001-021|F-acute_infect_tox-252"}
    assert "A-1019_2025-111 with record F-resp_infection-183, and A-3610_2015-p001-021 with F-acute_infect_tox-252" \
        in draft()
    drv = a7.load_driver("conflict_doubt")
    a7.temp_registry(monkeypatch, tmp_path / "registry")          # a key of this command would land here, not in
    assert drv.main(["audit", "--out", str(tmp_path / "out")], root=ROOT, fz=fz) == 0     # the real registry
    assert a7.read_registry(tmp_path / "registry") == {}          # and the command writes none
    out = capsys.readouterr().out
    assert "29/29" in out and "LỆCH" not in out
    assert cd.read_strata(tmp_path / "out" / "doubt_strata_v1.csv") == A["strata_rows"]
    j = json.loads((tmp_path / "out" / "conflict_doubt_audit.json").read_text(encoding="utf-8"))
    assert j["stated"] == {"reproduced": True, "differences": [], "found": json.loads(json.dumps(cd.plain(view)))}
    assert j["label"] == cd.LABEL and "strata_rows" not in j and "gate" not in j


# ------------------------------------------------------------------ part (c), the excess
def test_registered_delta_of_each_stratum_is_the_planted_one(w1):
    for s in ("G0", "G1"):
        r = cd.stratum_delta(w1.conf, w1.items[s], n_boot=B)
        assert r["delta"] == pytest.approx(w1.delta[s], abs=1e-12)
        assert r["n_items"] == len(w1.items[s]) and r["n_answers"] == 3 * len(w1.items[s])
        ref = cf.h1_delta(w1.conf[w1.conf["atom_id"].isin(w1.items[s])], B, cf.BOOT_SEED,
                          models=list(a7.MAIN_MODELS))
        assert (r["lo"], r["hi"], r["method"]) == (ref["ci_lo"], ref["ci_hi"], "conservative")
        assert r["lo"] == min(v["lo"] for v in ref["variants"].values())          # the outermost limits
        assert r["hi"] == max(v["hi"] for v in ref["variants"].values())
        assert r["rule"] == cd.RULES["conservative"] and (r["n_boot"], r["seed"]) == (B, cf.BOOT_SEED)
    assert w1.delta["G0"] > 0.5 and w1.delta["G1"] < -0.5         # the planted contrast is not a trivial one
    # the decoy is weighted by k_i: the planted value differs from the unweighted one
    unweighted = -sum(a in w1.decoy for a in w1.items["G1"]) / len(w1.items["G1"])
    assert abs(w1.delta["G1"] - unweighted) > 0.05
    assert cd.stratum_delta(w1.conf, w1.items["G0"], n_boot=B)["n_clusters"] == 40
    assert cd.stratum_delta(w1.conf, w1.items["G1"], n_boot=B)["n_clusters"] == 32


def test_guideline_clusters_name_the_method_they_get(w1):
    g0 = cd.stratum_delta(w1.conf, w1.items["G0"], n_boot=B, cluster_by="guideline")
    g1 = cd.stratum_delta(w1.conf, w1.items["G1"], n_boot=B, cluster_by="guideline")
    assert (g0["n_clusters"], g0["method"], g0["rule"]) == (22, "conservative", "registered interval (conservative)")
    assert (g1["n_clusters"], g1["method"], g1["rule"]) == (8, "t_small", "small-sample t interval")
    assert g1["n_clusters"] < cf.MIN_CLUSTERS_BCA <= g0["n_clusters"] and g1["n_boot"] == 0
    fam = cd.stratum_delta(w1.conf, w1.items["G1"], n_boot=B)
    assert g1["delta"] == fam["delta"] and (g1["lo"], g1["hi"]) != (fam["lo"], fam["hi"])
    assert "small-sample t interval" in draft()


def test_strict_delta_withdraws_what_equals_an_moh_value_elsewhere(w1):
    alt = cd.strict_frame(w1.conf, w1.fz.atoms, w1.index)
    for s in ("G0", "G1"):
        want, withdrawn = w1.strict_delta(s)
        got = cd.stratum_delta(alt, w1.items[s], n_boot=B)
        assert got["delta"] == pytest.approx(want, abs=1e-12)
        if s == "G0":
            assert withdrawn > 20 and want < w1.delta[s] - 0.05   # the rule bites, and not on everything
            assert got["delta"] > 0.1
        else:
            assert withdrawn == 0 and want == pytest.approx(w1.delta[s])           # no foreign answer to withdraw
    assert w1.conf["label"].eq(4).sum() > alt["label"].eq(4).sum() > 0
    assert alt["decoy_match"].astype("boolean").fillna(False).sum() == \
        w1.conf["decoy_match"].astype("boolean").fillna(False).sum()               # no synthetic decoy is flagged


def test_strict_delta_withdraws_a_decoy_that_equals_an_moh_value_elsewhere():
    """The strict Δ is the symmetric one: here no foreign value is flagged, and the decoy of ten items equals an MoH
    value of the same parameter elsewhere."""
    fz = a7.small_frozen(n_items=40, n_families=40, n_guidelines=22, seed=5, share_ambiguous=0.0)
    ids = sorted(a7.item_ids(fz, "h1"))
    for a in ids[:10]:
        atom = fz.atoms[a]
        e = {"atom_id": f"S-D-{a[2:]}", "guideline": "S-GL-elsewhere", "slot_type": "dose", "value_kind": "num",
             "unit": "mg", "intervention": atom["intervention"], "disease": "synthetic disease elsewhere",
             "vn": [dict(atom["decoy"][0])], "pilot": False, "foreign": [], "moh_neighbour": [],
             "conflict_status": "no_counterpart"}
        e["tolerance"] = G.compute_tolerance(e)
        fz.atoms[e["atom_id"]] = e
    foreign, decoy = ids[20:30], ids[:20]
    conf = bf.confirmatory_frame(planted_frame(fz, foreign, decoy, seed=21))
    index = ar.moh_value_index(fz.atoms.values(), scope=ar.STRICT_PRIMARY, drugs=fz.synonyms, combos=fz.combos)
    k = {a: fz.atoms[a]["k_foreign"] for a in ids}
    registered = (10 - sum(k[a] for a in decoy)) / 40
    strict = (10 - sum(k[a] for a in decoy[10:])) / 40                              # ten decoy matches withdrawn
    assert cd.stratum_delta(conf, ids, n_boot=B)["delta"] == pytest.approx(registered, abs=1e-12)
    alt = cd.strict_frame(conf, fz.atoms, index)
    assert cd.stratum_delta(alt, ids, n_boot=B)["delta"] == pytest.approx(strict, abs=1e-12)
    assert strict > registered + 0.2


def joint_sums(w: World) -> np.ndarray:
    """Per conflict family, the six sums of the difference, built here from the raw rows."""
    d = w.h1()
    d = d[d["label"].notna()]
    f = d["label"].eq(4).astype(float)
    kd = d["k_foreign"].astype(float) * d["decoy_match"].astype("boolean").fillna(False).astype(float)
    cols = {}
    for j, s in enumerate(("G0", "G1")):
        m = d["atom_id"].isin(w.items[s]).astype(float)
        cols |= {f"n{j}": m, f"f{j}": f * m, f"kd{j}": kd * m}
    return pd.DataFrame(cols).groupby(d["conflict_family"].to_numpy(), sort=True).sum().to_numpy()


def test_difference_resamples_the_families_of_both_strata_jointly(w1):
    r = cd.difference(w1.conf, w1.items["G0"], w1.items["G1"], n_boot=B)
    assert r["delta"] == pytest.approx(w1.delta["G0"] - w1.delta["G1"], abs=1e-12) and r["delta"] > 1.0
    M = joint_sums(w1)
    assert M.shape == (40, 6) and r["n_clusters"] == 40 and r["n_clusters_in_both"] == 32
    assert r["n_answers"] == 3 * N_ITEMS

    def stat(S):
        return (S[..., 1] - S[..., 2]) / S[..., 0] - (S[..., 4] - S[..., 5]) / S[..., 3]

    ref = cf.cluster_interval(M, stat, n_boot=B, seed=cf.BOOT_SEED, primary="conservative")
    assert (r["lo"], r["hi"]) == pytest.approx((ref["lo"], ref["hi"]), abs=1e-12)
    assert (r["method"], r["rule"]) == ("conservative", cd.RULES["conservative"])
    assert r["lo"] == pytest.approx(min(v["lo"] for v in ref["variants"].values()), abs=1e-12)
    back = cd.difference(w1.conf, w1.items["G1"], w1.items["G0"], n_boot=B)
    assert back["delta"] == pytest.approx(-r["delta"], abs=1e-12)                 # G0 minus G1, not the reverse
    # joint resampling is not two independent intervals: the families that lie in both strata are drawn once
    lone = [cd.stratum_delta(w1.conf, w1.items[s], n_boot=B) for s in ("G0", "G1")]
    assert (r["lo"], r["hi"]) != pytest.approx((lone[0]["lo"] - lone[1]["hi"], lone[0]["hi"] - lone[1]["lo"]))
    with pytest.raises(ValueError):
        cd.difference(w1.conf, w1.items["G0"], w1.items["G1"] + w1.items["G0"][:1], n_boot=B)


@pytest.mark.parametrize("lo, hi, key", [(0.01, 0.2, "above"), (1e-9, 0.2, "above"), (0.0, 0.2, "includes"),
                                         (-0.1, 0.2, "includes"), (-0.2, 0.0, "includes"), (0.0, 0.0, "includes"),
                                         (-0.2, -1e-9, "below"), (-0.2, -0.01, "below")])
def test_the_verb_follows_the_limits(lo, hi, key):
    assert cd.verb_key(lo, hi) == key
    assert cd.VERBS[key] == {"above": "was above zero", "includes": "was not distinguishable from zero",
                             "below": "was below zero"}[key]


def test_no_verb_without_an_interval():
    for lo, hi in ((float("nan"), 0.1), (0.1, float("nan")), (float("-inf"), 0.2)):
        with pytest.raises(ValueError):
            cd.verb_key(lo, hi)


def test_deltas_has_every_row_and_checks_the_item_sets(w1, w2, res1, res2):
    D = res1["delta"]                                   # cd.deltas(w1.conf, w1.items, atoms, index, n_boot=B)
    assert D["models"] == sorted(a7.MAIN_MODELS)
    for s in ("G0", "G1"):
        assert set(D[s]) == {"registered", "guideline", "strict", "verb", "n_items_without_answer"}
        assert D[s]["registered"] == cd.stratum_delta(w1.conf, w1.items[s], n_boot=B)
        assert D[s]["guideline"] == cd.stratum_delta(w1.conf, w1.items[s], n_boot=B, cluster_by="guideline")
        assert D[s]["strict"]["delta"] == pytest.approx(w1.strict_delta(s)[0], abs=1e-12)
        assert D[s]["strict"]["clusters"] == "family" and D[s]["n_items_without_answer"] == 0
    assert (D["G0"]["verb"], D["G1"]["verb"], D["g0_rests_on_doubted"]) == ("above", "below", False)
    assert D["difference"] == cd.difference(w1.conf, w1.items["G0"], w1.items["G1"], n_boot=B)
    assert D["whole_set"]["delta"] == pytest.approx(expected_delta(w1.fz, sum(w1.items.values(), []), w1.foreign,
                                                                   w1.decoy), abs=1e-12)
    assert D["whole_set"]["n_items"] == N_ITEMS and D["whole_set"]["n_answers"] == 3 * N_ITEMS
    # Δ_G0 exactly zero: the interval includes zero, and the registered result then rests on doubted items
    D2 = res2["delta"]
    assert w2.delta["G0"] == 0.0 and D2["G0"]["registered"]["delta"] == pytest.approx(0.0, abs=1e-12)
    assert D2["G0"]["registered"]["lo"] < 0 < D2["G0"]["registered"]["hi"]
    assert (D2["G0"]["verb"], D2["G1"]["verb"], D2["g0_rests_on_doubted"]) == ("includes", "above", True)
    # "when its lower limit is not above 0": a G0 that lies below zero gets the added sentence as well
    D3 = cd.deltas(w1.conf, {"G0": w1.items["G1"], "G1": w1.items["G0"]}, w1.fz.atoms, w1.index, n_boot=B)
    assert (D3["G0"]["verb"], D3["g0_rests_on_doubted"]) == ("below", True)
    assert D3["difference"]["delta"] == pytest.approx(-D["difference"]["delta"], abs=1e-12)
    # an H1 answer on an item that the strata file does not hold stops the run
    with pytest.raises(ValueError):
        cd.deltas(w1.conf, {"G0": w1.items["G0"][1:], "G1": w1.items["G1"]}, w1.fz.atoms, w1.index, n_boot=B)
    # an item of the strata without any answer is counted, not an error
    less = w1.conf[~w1.conf["atom_id"].eq(w1.items["G1"][0])]
    assert cd.deltas(less, w1.items, w1.fz.atoms, w1.index, n_boot=B)["G1"]["n_items_without_answer"] == 1


def test_only_main_models_and_vietnamese_a1_answers_count(w1):
    """The frame holds rows of a model of the exploratory arm, English A1 answers and A0 answers; none may enter."""
    assert set(w1.frame["model"]) > set(a7.MAIN_MODELS) and set(w1.frame["language"]) == {"vi", "en"}
    with_api = w1.frame[~w1.frame["grader_validation"].astype(bool)]
    r = cd.stratum_delta(with_api, w1.items["G0"], models=list(a7.MAIN_MODELS), n_boot=B)
    assert r["n_answers"] == 3 * len(w1.items["G0"]) and r["delta"] == pytest.approx(w1.delta["G0"], abs=1e-12)
    en = w1.frame[w1.frame["language"].eq("en") & w1.frame["model"].isin(a7.MAIN_MODELS)]
    assert en["label"].eq(4).mean() != w1.h1()["label"].eq(4).mean()             # the other cells do differ


# ------------------------------------------------------------------ part (b), the tipping point
def test_tipping_point_is_the_registered_one_beside_both_plausible_numbers(w1, small, tmp_path, monkeypatch):
    write_audit(tmp_path, small, w1.rows)
    bound = cd.audit_pairs(tmp_path, a7.item_ids(small, "h1"))["bounds"]
    T = cd.tipping(w1.conf, bound, n_boot=B)
    ms = list(a7.MAIN_MODELS)
    ref = sm.tipping_points_union(w1.conf, bound_h1=bound["conflict_pair"], models=ms, n_boot=B, seed=cf.BOOT_SEED)
    assert T["t_star"] == ref["h1"]["t_star"] and T["n_conflict_items"] == N_ITEMS
    assert T["plausible"] == {"registered": bound["registered"]["false_conflicts"],
                              "conflict_pair": bound["conflict_pair"]["false_conflicts"]}
    assert T["plausible_n"] == {"registered": bound["registered"]["false_conflicts_n"],
                                "conflict_pair": bound["conflict_pair"]["false_conflicts_n"]}
    assert T["plausible"]["conflict_pair"] > T["plausible"]["registered"]
    assert set(T) == {"t_star", "n_conflict_items", "plausible", "plausible_n", "n_boot", "seed"}   # no verdict
    # what t* means, checked here: the items with a foreign answer from every model rank first (ties by id);
    # without the first t* - 1 of them H1 is still supported, without the first t* it is not
    order = sorted(w1.foreign) + sorted(set(sum(w1.items.values(), [])) - set(w1.foreign) - set(w1.decoy))
    t = T["t_star"]
    assert 1 < t <= len(w1.foreign)

    def supported(n):
        return cf.h1_delta(w1.conf[~w1.conf["atom_id"].isin(order[:n])], B, cf.BOOT_SEED, models=ms)["confirmed"]

    assert supported(t - 1) and not supported(t)
    # by construction: without any foreign answer nothing is supported, so t* = 0
    none = w1.conf.copy()
    none.loc[none["label"].eq(4), "label"] = 5.0
    assert cd.tipping(none, bound, n_boot=B)["t_star"] == 0
    # the call is the one section 4.2 (b) names: the union function, with the conflict-pair bound (t* itself does
    # not depend on the bound, so only the call can show which bound was passed)
    seen, registered = {}, sm.tipping_points_union

    def spy(conf, **kw):
        seen.update(kw)
        return registered(conf, **kw)

    monkeypatch.setattr(sm, "tipping_points_union", spy)
    assert cd.tipping(w1.conf, bound, n_boot=B) == T
    assert seen["bound_h1"] is bound["conflict_pair"] and seen["bound_h1"] is not bound["registered"]
    assert (seen["n_boot"], seen["seed"], seen["models"]) == (B, cf.BOOT_SEED, sorted(a7.MAIN_MODELS))


# ------------------------------------------------------------------ the power line of the size table
def test_power_of_g0_is_cell_29_of_the_size_table():
    rows = list(csv.DictReader(io.StringIO(size_table())))
    p = cd.g0_power(rows)
    lo, hi = exact(321, 500)
    assert p == {"cell": 29, "count": 321, "replicates": 500, "rate": 0.642, "lo": pytest.approx(lo, abs=1e-12),
                 "hi": pytest.approx(hi, abs=1e-12), "true_delta": 0.05, "interval_rule": "exact binomial"}
    for bad in (size_table().replace("29,", "30,"),                                  # no line of the cell
                size_table() + "29,500,1,0.05\n",                                    # two lines
                size_table(replicates=2000), size_table(count=501),                  # another design; too many
                size_table().replace("29,500,321,0.05", "29,500,321,"),              # no true Δ
                size_table().replace("29,500,321,0.05", "29,500,32.5,0.05")):        # not a count
        with pytest.raises(cd.Stopped):
            cd.g0_power(list(csv.DictReader(io.StringIO(bad))))
    with pytest.raises(ValueError):
        cd.g0_power(list(csv.DictReader(io.StringIO("cell,rate\n29,0.6\n"))))


# ------------------------------------------------------------------ sentences, tables, keys
def result(w: World, small, tmp_path) -> dict:
    write_audit(tmp_path, small, w.rows)
    A = cd.audit_pairs(tmp_path, a7.item_ids(small, "h1"))
    D = cd.deltas(w.conf, w.items, w.fz.atoms, w.index, n_boot=B)
    return {"pairs": A["pairs"], "bounds": A["bounds"], "strata": cd.strata_counts(w.rows, small.meta),
            "power": cd.g0_power(list(csv.DictReader(io.StringIO(size_table())))), "delta": D,
            "tipping": cd.tipping(w.conf, A["bounds"], n_boot=B)}


@pytest.fixture(scope="module")
def res1(w1, small, tmp_path_factory):
    """Everything the delta command computes, on the first world; computed once and only read by the tests."""
    return result(w1, small, tmp_path_factory.mktemp("res1"))


@pytest.fixture(scope="module")
def res2(w2, small, tmp_path_factory):
    return result(w2, small, tmp_path_factory.mktemp("res2"))


PLACEHOLDER = re.compile(r"\{\{([a-z0-9_.]+)(\|en)?\}\}")


def test_sentences_take_numbers_only_from_registry_keys(res1, res2):
    names = set(cd.keys(res1).rows)
    s1, s2 = cd.sentences(res1["delta"]), cd.sentences(res2["delta"])
    assert set(s1) == {"pairs", "bound", "g0", "g1", "g0_added"} and set(cd.sentences()) == {"pairs", "bound"}
    assert cd.sentences()["pairs"] == s1["pairs"] and s1["g0_added"] is None
    for s in (s1, s2):
        for name, x in s.items():
            if x is None:
                continue
            for t in (x["text"], x["running_text"]):
                used = [m.group(1) for m in PLACEHOLDER.finditer(t)]
                assert set(used) <= names                                       # every number is a key that exists
                assert bool(used) is (name != "g0_added")                       # the added sentence has no number
                rest = PLACEHOLDER.sub("", t).replace("14 October 2026", "").replace("H1 answers", "")
                assert re.findall(r"\d", rest) == [] and "{" not in rest         # no digit is typed
            assert x["running_text"].endswith(").") and x["text"].endswith(".")
    assert s1["pairs"]["text"] == (
        "Of {{dbt.pairs.conflict.n}} sampled conflict pairs, {{dbt.pairs.conflict.k}} passed the AI pairing check "
        "({{dbt.pairs.conflict.rate|en}}; {{dbt.pairs.conflict.lo|en}} to {{dbt.pairs.conflict.hi|en}}). The sample was "
        "drawn on 14 October 2026, before the freeze, from all conflict pairs; {{dbt.pairs.conflict_h1.n}} of the "
        "{{dbt.pairs.conflict.n}} sit on the {{dbt.n_items}} items ({{dbt.pairs.conflict_h1.k}} passed).")
    assert s1["pairs"]["running_text"] == s1["pairs"]["text"][:-1] + " (exploratory, post hoc)."
    assert s1["bound"]["running_text"] == ("With the conflict-pair rate, the bound on false conflicts was "
                                           "{{dbt.b20.u_union|en}} ({{dbt.b20.false_h1_n}} of {{dbt.n_items}} items) "
                                           "(exploratory, post hoc).")
    tag = " (exploratory, post hoc; a subset of the H1 answers; not independent evidence)."
    assert s1["g0"]["running_text"] == ("On the {{dbt.g0.n_items}} items that neither AI audit pass doubted, the "
                                        "excess was above zero ({{dbt.g0.delta|en}}; {{dbt.g0.ci|en}})" + tag)
    assert s1["g1"]["running_text"] == ("On the {{dbt.g1.n_items}} items that at least one AI audit pass doubted, "
                                        "the excess was below zero ({{dbt.g1.delta|en}}; {{dbt.g1.ci|en}})" + tag)
    assert (s1["g0"]["branch"], s1["g1"]["branch"]) == ("above", "below")
    assert "the excess was not distinguishable from zero (" in s2["g0"]["text"] and s2["g1"]["branch"] == "above"
    assert s2["g0_added"] == {"text": cd.SENT_G0_ADDED,
                              "running_text": cd.SENT_G0_ADDED[:-1] + " (exploratory, post hoc)."}


def test_tables_name_the_interval_rule_and_carry_the_label(w1, res1):
    res = res1
    rows = cd.table_delta(res)
    assert all(tuple(r) == cd.DELTA_COLUMNS for r in rows)
    assert [(r["row"], r["quantity"], r["clusters"], r["sentence"]) for r in rows] == [
        ("G0", "registered Δ", "conflict families", "yes"), ("G0", "registered Δ", "guidelines", "no"),
        ("G0", "strict Δ", "conflict families", "no"),
        ("G1", "registered Δ", "conflict families", "yes"), ("G1", "registered Δ", "guidelines", "no"),
        ("G1", "strict Δ", "conflict families", "no"),
        ("G0 − G1", "registered Δ", "conflict families, resampled jointly", "no")]
    assert all(r["label"] == "exploratory, post hoc" and r["interval_rule"] in cd.RULES.values() for r in rows)
    assert [r["interval_rule"] for r in rows] == [cd.RULES[k] for k in ("conservative", "conservative",
                                                                        "conservative", "conservative", "t_small",
                                                                        "conservative", "conservative")]
    assert rows[0]["estimate"] == pytest.approx(w1.delta["G0"]) and rows[3]["estimate"] == pytest.approx(w1.delta["G1"])
    assert rows[6]["estimate"] == pytest.approx(w1.delta["G0"] - w1.delta["G1"])
    assert (rows[0]["n_items"], rows[0]["n_families"], rows[0]["n_guidelines"]) == (88, 40, 22)
    assert (rows[3]["n_items"], rows[4]["n_clusters"], rows[6]["n_items"]) == (32, 8, N_ITEMS)
    assert [(r["power"], r["power_true_delta"]) for r in rows] == [(0.642, 0.05)] + [("", "")] * 6   # beside G0 only
    assert rows[0]["items"] == cd.WHO["G0"] and rows[3]["items"] == cd.WHO["G1"]
    bound = cd.table_bound(res)
    assert all(tuple(r) == cd.BOUND_COLUMNS and r["label"] == cd.LABEL for r in bound)
    assert [r["bound"] for r in bound] == ["registered bound", "conflict-pair bound"]
    assert [(r["pair_errors"], r["pairs_checked"]) for r in bound] == [(4, 60), (3, 30)]
    assert bound[0]["t_star"] == bound[1]["t_star"] == res["tipping"]["t_star"]
    assert bound[1]["plausible_n"] == res["bounds"]["conflict_pair"]["false_conflicts_n"]
    assert "robust" not in cd.BOUND_COLUMNS                       # no verdict beyond t* and the two numbers
    assert {r["interval_rule"] for r in bound} == {cd.BOUND_RULE} and "exact binomial" in cd.BOUND_RULE
    text = cd.csv_bytes(rows, cd.DELTA_COLUMNS)
    assert b"\r" not in text and text.decode("utf-8").split("\n")[0] == ",".join(cd.DELTA_COLUMNS)
    assert len(list(csv.DictReader(io.StringIO(text.decode("utf-8"))))) == 7


KEY_NAMES = sorted(
    ["dbt.n_items", "dbt.pairs.conflict.n_fail", "dbt.pairs.conflict.n_fail_same_question",
     "dbt.pairs.conflict_h1.n", "dbt.pairs.conflict_h1.k", "dbt.b20.k_extract", "dbt.b20.n_extract",
     "dbt.b20.k_pair", "dbt.b20.n_pair", "dbt.b20.u_pairs", "dbt.b20.u_union", "dbt.b20.false_h1",
     "dbt.b20.false_h1_n", "dbt.b20.t_star", "dbt.diff.delta", "dbt.diff.ci", "dbt.diff.rule", "dbt.diff.n_clusters",
     "dbt.g0.rests", "dbt.g0.power", "dbt.g0.power_ci", "dbt.g0.power_true_delta", "dbt.g0.power_replicates"]
    + [f"dbt.pairs.{p}.{x}" for p in ("conflict", "concordant") for x in ("k", "n", "rate", "lo", "hi")]
    + [f"dbt.{s}.{x}" for s in ("g0", "g1") for x in (
        "n_items", "n_families", "n_guidelines", "delta", "ci", "rule", "n_clusters", "n_answers", "verb", "gl.ci",
        "gl.rule", "gl.n_clusters", "strict.delta", "strict.ci", "strict.rule")]
    + ["dbt.fail_only.g0.n_items", "dbt.fail_only.g1.n_items"])


def test_keys_have_the_fixed_names_and_the_label(w1, res1, res2):
    res = res1
    K = cd.keys(res).rows
    assert sorted(K) == KEY_NAMES and len(K) == 65 and all(k.startswith("dbt.") for k in K)
    assert sorted(cd.keys(res2).rows) == KEY_NAMES                                 # the same names on every run
    assert all("exploratory, post hoc" in note and "KHÁM PHÁ" in note for _, _, note in K.values())
    assert all("pre-specified" not in note for _, _, note in K.values())
    assert K["dbt.n_items"][:2] == (N_ITEMS, "120")
    assert K["dbt.pairs.conflict.k"][0] == 27 and K["dbt.pairs.conflict.n"][0] == 30
    assert K["dbt.pairs.conflict.rate"][:2] == (0.9, "0,900") and K["dbt.pairs.concordant.k"][0] == 29
    assert K["dbt.pairs.concordant.rate"][0] == round(29 / 30, 4)
    # 95% interval and no P value (Addendum 5); no count of guidelines for the sampled pairs
    assert not [k for k in K if k.endswith((".p", ".p_one_sided")) or ("pairs" in k and "guideline" in k)]
    assert "p_one_sided" not in json.dumps(cd.plain(res)) and "robust" not in json.dumps(cd.plain(res))
    lo, hi = exact(27, 30)
    assert K["dbt.pairs.conflict.lo"][:2] == (round(lo, 4), f"{lo:.3f}".replace(".", ","))
    assert K["dbt.pairs.conflict.hi"][0] == round(hi, 4) and "exact binomial" in K["dbt.pairs.conflict.hi"][2]
    assert (K["dbt.pairs.conflict_h1.n"][0], K["dbt.pairs.conflict_h1.k"][0]) == (10, 9)
    assert (K["dbt.pairs.conflict.n_fail"][0], K["dbt.pairs.conflict.n_fail_same_question"][0]) == (3, 3)
    assert [K[f"dbt.b20.{x}"][0] for x in ("k_extract", "n_extract", "k_pair", "n_pair")] == [2, 40, 3, 30]
    b = res["bounds"]["conflict_pair"]
    assert K["dbt.b20.u_pairs"][0] == round(upper(3, 30), 4) and K["dbt.b20.u_union"][0] == round(b["u_union"], 4)
    assert K["dbt.b20.false_h1"][0] == round(b["false_conflicts"], 2)
    assert K["dbt.b20.false_h1_n"][0] == round(b["false_conflicts"]) and K["dbt.b20.t_star"][0] == res["tipping"]["t_star"]
    for s in ("G0", "G1"):
        k, d = s.lower(), res["delta"][s]
        assert K[f"dbt.{k}.delta"][0] == round(w1.delta[s], 4)
        assert K[f"dbt.{k}.ci"][0] == [round(d["registered"]["lo"], 4), round(d["registered"]["hi"], 4)]
        assert K[f"dbt.{k}.gl.ci"][0] == [round(d["guideline"]["lo"], 4), round(d["guideline"]["hi"], 4)]
        assert K[f"dbt.{k}.strict.delta"][0] == round(w1.strict_delta(s)[0], 4)
        assert K[f"dbt.{k}.n_answers"][0] == 3 * len(w1.items[s]) and K[f"dbt.{k}.n_items"][0] == len(w1.items[s])
        assert K[f"dbt.{k}.rule"][:2] == ("conservative", "registered interval (conservative)")
    assert K["dbt.g0.verb"][:2] == ("above", "was above zero") and K["dbt.g1.verb"][1] == "was below zero"
    assert K["dbt.g1.gl.rule"][:2] == ("t_small", "small-sample t interval") and K["dbt.g1.gl.n_clusters"][0] == 8
    assert (K["dbt.g0.n_families"][0], K["dbt.g0.n_guidelines"][0], K["dbt.g1.n_families"][0]) == (40, 22, 32)
    assert (K["dbt.fail_only.g0.n_items"][0], K["dbt.fail_only.g1.n_items"][0]) == (100, 20)
    assert K["dbt.diff.delta"][0] == round(w1.delta["G0"] - w1.delta["G1"], 4) and K["dbt.diff.n_clusters"][0] == 40
    assert K["dbt.g0.rests"][:2] == (False, "no")
    assert K["dbt.g0.power"][:2] == (0.642, "0,642") and K["dbt.g0.power_true_delta"][1] == "0,0500"
    assert K["dbt.g0.power_replicates"][0] == 500
    K2 = cd.keys(res2).rows
    assert K2["dbt.g0.rests"][:2] == (True, "yes") and K2["dbt.g0.verb"][0] == "includes"
    listed = re.findall(r"^  (dbt\.[^\n]+?)\s{2,}", cd.__doc__, flags=re.M)        # the names in the module text
    assert len(listed) >= 14


# ------------------------------------------------------------------ the commands
@pytest.fixture
def drv():
    return a7.load_driver("conflict_doubt")


def test_driver_has_the_two_commands_and_no_option_for_the_resamples(drv, tmp_path):
    for argv in (["delta", "--n-boot", "50"], ["delta", "--seed", "1"], ["delta", "--out", "x"], ["main"],
                 ["extension"], ["audit", "--n-boot", "5"], []):
        with pytest.raises(SystemExit) as e:
            drv.main(argv, root=tmp_path)
        assert e.value.code == 2
    src = inspect.getsource(drv) + inspect.getsource(cd)                   # the code that is running
    assert "read_parquet" not in src and "caller=" not in src and "from vnsoc.numbers" not in src


def test_gate_is_the_first_line_of_the_command_that_reads_answers_and_writes_keys(drv):
    tree = ast.parse(inspect.getsource(drv))
    fns = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    first = fns["cmd_delta"].body[0]
    assert ast.unparse(first) == "g = gate.require_filed(root, need=cd.NEED)"

    def calls(fn):
        return {ast.unparse(n.func) for n in ast.walk(fn) if isinstance(n, ast.Call)}

    assert {"numbers.put", "gate.read_frame"} <= calls(fns["cmd_delta"])
    for name, fn in fns.items():
        if name != "cmd_delta":
            assert not ({"numbers.put", "gate.read_frame", "gate.require_filed"} & calls(fn)), name
    module = ast.parse(inspect.getsource(cd))                                    # the module makes no registry call
    assert not [n for n in ast.walk(module) if isinstance(n, ast.Attribute) and n.attr in ("put", "read_frame")]
    imported = {a.name for n in ast.walk(module) if isinstance(n, ast.Import) for a in n.names}
    imported |= {f"{n.module}.{a.name}" for n in ast.walk(module) if isinstance(n, ast.ImportFrom) for a in n.names}
    assert not [m for m in imported if "numbers" in m or "addendum7_gate" in m]
    assert cd.NEED == (cd.STRATA_FILE, cd.SIZE_TABLE)


def test_audit_command_writes_the_strata_file_and_no_key(drv, small, tmp_path, monkeypatch, capsys):
    """No gate: the command reads audit files and atoms only. It runs in a root without any record."""
    root, rows = tmp_path / "root", planted_strata(small)
    write_audit(root, small, rows)
    a7.temp_registry(monkeypatch, root)
    before = a7.real_registry_sha256()
    assert not (root / gate.RECORD).exists()
    assert drv.main(["audit"], root=root, fz=small, stated=synthetic_stated()) == 0
    out = capsys.readouterr().out
    assert "29/29" in out and "LỆCH" not in out
    assert (root / cd.STRATA_FILE).read_bytes() == cd.strata_csv(rows)
    j = json.loads((root / "results/tables/conflict_doubt_audit.json").read_text(encoding="utf-8"))
    assert j["stated"]["reproduced"] is True and j["label"] == "exploratory, post hoc" and "AI agent" in j["written_by"]
    assert j["strata"]["G0"]["n_items"] == 88 and j["pairs"]["strata"]["conflict"]["k"] == 27
    assert j["strata_file"] == {"path": cd.STRATA_FILE, "sha256": filing7.sha256(root / cd.STRATA_FILE),
                                "n_rows": N_ITEMS, "columns": list(cd.STRATA_COLUMNS)}
    assert set(j["sentences"]) == {"pairs", "bound"} and len(j["inputs"]) == 8
    assert a7.read_registry(root) == {} and a7.real_registry_sha256() == before
    first = (root / "results/tables/conflict_doubt_audit.json").read_bytes()
    assert drv.main(["audit"], root=root, fz=small, stated=synthetic_stated()) == 0          # the same bytes again
    assert (root / "results/tables/conflict_doubt_audit.json").read_bytes() == first
    # an existing strata file with other content is never replaced
    other = cd.strata_csv(rows[:-1])
    (root / cd.STRATA_FILE).write_bytes(other)
    assert drv.main(["audit"], root=root, fz=small, stated=synthetic_stated()) == 1
    assert (root / cd.STRATA_FILE).read_bytes() == other and "KHÔNG GHI" in capsys.readouterr().out


def test_audit_command_stops_when_a_count_differs_from_the_addendum(drv, small, tmp_path, capsys):
    root = tmp_path / "root"
    write_audit(root, small, planted_strata(small))
    wrong = {**synthetic_stated(), "pairs.conflict.k": 26, "strata.g1.n_guidelines": 9}
    assert drv.main(["audit"], root=root, fz=small, stated=wrong) == 1
    out = capsys.readouterr().out
    assert out.count("LỆCH so với Addendum 7") == 2 and "pairs.conflict.k" in out and "strata.g1.n_guidelines" in out
    assert not (root / cd.STRATA_FILE).exists() and not (root / "results").exists()
    # with --out the files are written for inspection, and the exit status still says that a count differs
    assert drv.main(["audit", "--out", str(tmp_path / "look")], root=root, fz=small, stated=wrong) == 1
    j = json.loads((tmp_path / "look" / "conflict_doubt_audit.json").read_text(encoding="utf-8"))
    assert j["stated"]["reproduced"] is False and len(j["stated"]["differences"]) == 2
    assert (tmp_path / "look" / "doubt_strata_v1.csv").is_file() and not (root / cd.STRATA_FILE).exists()
    # the stated numbers of the addendum are the default: the synthetic files do not give them
    assert drv.main(["audit", "--out", str(tmp_path / "look2")], root=root, fz=small) == 1
    # a missing audit file is named
    (root / cd.PAIRS_FINAL).unlink()
    with pytest.raises(FileNotFoundError, match="pairs_final"):
        drv.main(["audit"], root=root, fz=small, stated=synthetic_stated())


def make_root(path: Path, w: World, drv, *, filed: bool = True, strata: bytes | None = None,
              size: str | None = None, with_size: bool = True, **kw) -> Path:
    """A throw-away root in which the gate passes for conflict_doubt, with the strata file and the size table in
    the hash list, the planted main frame and the synthetic audit files. The module and the driver are the files
    that are running. `kw`: more arguments of addendum7_frames.make_root (a frozen frame, registry entries)."""
    files = {MODULE: Path(cd.__file__), DRIVER: Path(drv.__file__),
             cd.STRATA_FILE: cd.strata_csv(w.rows) if strata is None else strata}
    if with_size:
        files[cd.SIZE_TABLE] = size_table() if size is None else size
    root = a7.make_root(path, modules=["conflict_doubt"], files=files, main=w.frame, filed=filed, **kw)
    write_audit(root, w.fz, w.rows)
    return root


def test_delta_command_refuses_without_the_filing_record(drv, w1, tmp_path, monkeypatch):
    before = a7.real_registry_sha256()
    monkeypatch.setattr(cf, "N_BOOT", B)
    closed = make_root(tmp_path / "closed", w1, drv, filed=False)
    a7.temp_registry(monkeypatch, closed)
    with pytest.raises(gate.Refused) as e:
        drv.main(["delta"], root=closed, fz=w1.fz, stated=synthetic_stated())
    assert e.value.gate == "filed" and a7.read_registry(closed) == {}
    assert not (closed / "results" / "tables" / "conflict_doubt.json").exists()
    assert a7.real_registry_sha256() == before


def test_delta_command_writes_the_rows_and_the_keys(drv, w1, w2, tmp_path, monkeypatch, capsys):
    before = a7.real_registry_sha256()
    monkeypatch.setattr(cf, "N_BOOT", B)
    # the frame of the earlier grader lies beside the main frame with other answers: it must not be the one read
    root = make_root(tmp_path / "filed", w1, drv, frozen_main=w2.frame)
    a7.temp_registry(monkeypatch, root)
    stated = {**synthetic_stated(), "tipping.registered": 19}
    assert drv.main(["delta"], root=root, fz=w1.fz, stated=stated) == 0
    out = capsys.readouterr().out
    reg = a7.read_registry(root)
    assert sorted(reg) == KEY_NAMES and a7.real_registry_sha256() == before
    assert {e["source"] for e in reg.values()} == {DRIVER}
    assert all("exploratory, post hoc" in e["note"] for e in reg.values())
    assert reg["dbt.g0.delta"]["value"] == round(w1.delta["G0"], 4)
    assert reg["dbt.g1.delta"]["value"] == round(w1.delta["G1"], 4)
    assert reg["dbt.g0.strict.delta"]["value"] == round(w1.strict_delta("G0")[0], 4)
    assert reg["dbt.diff.delta"]["value"] == round(w1.delta["G0"] - w1.delta["G1"], 4)
    assert reg["dbt.g0.n_answers"]["value"] == 3 * 88 and reg["dbt.g1.n_answers"]["value"] == 3 * 32   # main models
    assert reg["dbt.g1.gl.rule"]["display"] == "small-sample t interval" and reg["dbt.pairs.conflict.k"]["value"] == 27
    assert reg["dbt.g0.power"]["value"] == 0.642 and reg["dbt.n_items"]["value"] == N_ITEMS
    j = json.loads((root / "results/tables/conflict_doubt.json").read_text(encoding="utf-8"))
    assert j["label"] == j["caption_label"] == "exploratory, post hoc" and j["decision"] == "none"
    assert (j["n_boot"], j["seed"]) == (B, cf.BOOT_SEED) and j["frame"]["path"] == gate.FRAMES["main"]
    assert j["gate"]["callers"] == ["conflict_doubt"] and set(cd.NEED) <= set(j["gate"]["code"])
    assert j["keys"] == list(cd.keys(j).rows) and sorted(j["keys"]) == KEY_NAMES
    assert j["delta"]["models"] == sorted(a7.MAIN_MODELS) and j["delta"]["G0"]["verb"] == "above"
    assert j["inputs"][cd.STRATA_FILE] == filing7.sha256(root / cd.STRATA_FILE)
    assert j["tipping"]["stated_registered"] == 19 and j["tipping"]["reproduces_stated"] is (j["tipping"]["t_star"] == 19)
    assert ("CẢNH BÁO" in out) is (j["tipping"]["t_star"] != 19)
    assert j["sentences"]["g0"]["running_text"].endswith(cd.TAG_G + ".") and j["sentences"]["g0_added"] is None
    text = json.dumps(j, ensure_ascii=False)                      # main-study rows only: no extension label or clause
    assert "pre-specified" not in text and "E1 was not supported" not in text and "p_one_sided" not in text
    assert j["tables"]["bound_prints"] == cd.TABLE_BOUND_NOTE and len(j["tables"]["delta"]) == 7
    rows = list(csv.DictReader(io.StringIO((root / "results/tables/conflict_doubt_delta.csv").read_text("utf-8"))))
    assert len(rows) == 7 and float(rows[0]["estimate"]) == pytest.approx(w1.delta["G0"])
    assert {r["label"] for r in rows} == {"exploratory, post hoc"}
    bound = list(csv.DictReader(io.StringIO((root / "results/tables/conflict_doubt_bound.csv").read_text("utf-8"))))
    assert [r["bound"] for r in bound] == ["registered bound", "conflict-pair bound"]
    assert "Đã ghi" in out and "65 khóa dbt.*" in out
    assert j["checks"] == {k: {"registry": None, "this_run": j["checks"][k]["this_run"], "same": None}
                           for k in ("h1.delta", "h1.strict_sym_delta", "h1.tipping_point")}


def test_delta_command_compares_the_whole_set_with_the_reported_keys(drv, w1, tmp_path, monkeypatch, capsys):
    """A guard on the frame: the Δ of the whole H1 set beside the reported key. A difference is a warning."""
    monkeypatch.setattr(cf, "N_BOOT", B)
    whole = round(expected_delta(w1.fz, sum(w1.items.values(), []), w1.foreign, w1.decoy), 4)
    entries = {"h1.delta": a7.registry_entry(whole, "x"), "h1.strict_sym_delta": a7.registry_entry(0.0303, "0,030")}
    root = make_root(tmp_path / "root", w1, drv, registry=entries)
    shutil.rmtree(root / cd.PASS_A)                 # part (c) reads the filed strata file, never the two passes again
    shutil.rmtree(root / cd.PASS_B)
    a7.temp_registry(monkeypatch, root)
    assert drv.main(["delta"], root=root, fz=w1.fz, stated=synthetic_stated()) == 0
    out = capsys.readouterr().out
    j = json.loads((root / "results/tables/conflict_doubt.json").read_text(encoding="utf-8"))
    assert j["checks"]["h1.delta"] == {"registry": whole, "this_run": whole, "same": True}
    assert j["checks"]["h1.strict_sym_delta"]["same"] is False and j["checks"]["h1.tipping_point"]["same"] is None
    assert out.count("CẢNH BÁO") == 1 and "h1.strict_sym_delta" in out
    reg = a7.read_registry(root)
    assert sorted(set(reg) - set(entries)) == KEY_NAMES and reg["h1.delta"] == entries["h1.delta"]   # nothing replaced
    assert (reg["dbt.g0.n_items"]["value"], reg["dbt.g1.n_items"]["value"]) == (88, 32)
    assert len(j["inputs"]) == 4 + 2                # the four QC files, the strata file and the size table


def test_delta_command_needs_the_filed_strata_file_and_size_table(drv, w1, tmp_path, monkeypatch):
    monkeypatch.setattr(cf, "N_BOOT", B)
    stated = synthetic_stated()
    changed = make_root(tmp_path / "changed", w1, drv)
    a7.temp_registry(monkeypatch, changed)
    rows = [dict(r) for r in w1.rows]
    rows[0] = {**rows[0], "stratum": "G1", "verdict_a": "fail"}                    # one item moved after filing
    (changed / cd.STRATA_FILE).write_bytes(cd.strata_csv(rows))
    with pytest.raises(gate.Refused) as e:
        drv.main(["delta"], root=changed, fz=w1.fz, stated=stated)
    assert e.value.gate == "hashes" and a7.read_registry(changed) == {}
    unlisted = make_root(tmp_path / "unlisted", w1, drv, with_size=False)          # the size table is not listed
    a7.temp_registry(monkeypatch, unlisted)
    (unlisted / cd.SIZE_TABLE).parent.mkdir(parents=True, exist_ok=True)
    (unlisted / cd.SIZE_TABLE).write_bytes(size_table().encode("utf-8"))
    with pytest.raises(gate.Refused) as e:
        drv.main(["delta"], root=unlisted, fz=w1.fz, stated=stated)
    assert e.value.gate == "hashes" and a7.read_registry(unlisted) == {}
    noframe = make_root(tmp_path / "noframe", w1, drv)
    a7.temp_registry(monkeypatch, noframe)
    (noframe / gate.FRAMES["main"]).unlink()
    with pytest.raises(gate.Refused) as e:
        drv.main(["delta"], root=noframe, fz=w1.fz, stated=stated)
    assert e.value.gate == "frame" and a7.read_registry(noframe) == {}
    pinned = make_root(tmp_path / "pinned", w1, drv)                               # the module changed after filing
    a7.temp_registry(monkeypatch, pinned)
    with (pinned / MODULE).open("ab") as f:
        f.write(b"\n# changed after filing\n")
    with pytest.raises(gate.Refused) as e:
        drv.main(["delta"], root=pinned, fz=w1.fz, stated=stated)
    assert e.value.gate == "hashes" and a7.read_registry(pinned) == {}
    amended = make_root(tmp_path / "amended", w1, drv, amendments=[{"file": MODULE, "reason": "no hash given"}])
    a7.temp_registry(monkeypatch, amended)                                         # an amendment without its fields
    with pytest.raises(gate.Refused) as e:
        drv.main(["delta"], root=amended, fz=w1.fz, stated=stated)
    assert e.value.gate == "amendments" and a7.read_registry(amended) == {}
    assert not list(tmp_path.glob("*/results/tables/conflict_doubt*"))             # a refused run writes no file


def test_delta_command_stops_when_the_files_no_longer_give_the_stated_counts(drv, w1, tmp_path, monkeypatch):
    monkeypatch.setattr(cf, "N_BOOT", B)
    root = make_root(tmp_path / "root", w1, drv)
    a7.temp_registry(monkeypatch, root)
    with pytest.raises(cd.Stopped, match="pairs.conflict.k"):                      # the addendum states 26 of 34
        drv.main(["delta"], root=root, fz=w1.fz)
    with pytest.raises(cd.Stopped, match="strata.g0.n_families"):
        drv.main(["delta"], root=root, fz=w1.fz, stated={**synthetic_stated(), "strata.g0.n_families": 39})
    assert a7.read_registry(root) == {} and not (root / "results/tables/conflict_doubt.json").exists()
    # a size table without the line of G0 stops the command as well
    bad = make_root(tmp_path / "bad", w1, drv, size="cell,replicates,count,true_delta\n26,500,300,0.05\n")
    a7.temp_registry(monkeypatch, bad)
    with pytest.raises(cd.Stopped):
        drv.main(["delta"], root=bad, fz=w1.fz, stated=synthetic_stated())
    assert a7.read_registry(bad) == {}


def test_only_the_registered_resamples_run_in_the_repository_itself(drv, w1, tmp_path, monkeypatch):
    """A test root may run with fewer resamples; the folder that vnsoc.paths calls the repository may not."""
    root = make_root(tmp_path / "root", w1, drv)
    a7.temp_registry(monkeypatch, root)
    assert drv._resamples(root) == (10_000, 20261001)
    monkeypatch.setattr(cf, "N_BOOT", B)
    assert drv._resamples(root) == (B, 20261001)
    monkeypatch.setenv("VNSOC_ROOT", str(root))                   # now this root IS the repository for vnsoc.paths
    with pytest.raises(cd.Stopped):
        drv.main(["delta"], root=root, fz=w1.fz, stated=synthetic_stated())
    assert a7.read_registry(root) == {}
    monkeypatch.setattr(cf, "N_BOOT", 10_000)
    monkeypatch.setattr(cf, "BOOT_SEED", 7)
    with pytest.raises(cd.Stopped):
        drv._resamples(root)
