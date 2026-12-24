AI-written verification report. The reviewer is an AI model in the role of methods and statistics reviewer; no person has checked this report or the code it covers.

```yaml
reviewer: rev-methods (AI)
milestone: "method_upgrade_2026-12-23, cue session, analysis code (not a milestone gate M1-M4)"
recommendation: major            # verdict in the words of the task: pass_with_fixes
scores: {importance: null, novelty: null, rigor: 6, feasibility: 9, q1_likelihood: null, fit: null}   # 1-10; null = not assessed, this is a code verification
fatal_flaws: []
required_changes:
  - {id: 1, severity: major, where: "scripts/analysis/cuespec_design_sim.py:53-55, 61-80, 321-331; cue_design_sim.md lines 51-65; cue_session_spec.md section 7 and 12.5", what: "The size claim covers no scenario with unequal guideline effects AND guideline dependence; there the rule rejects in 0.05 to 0.21 at nominal 0.025. Add the six scenarios; then the author either states the null the rule controls or adds CI_gl.lo > 0 to the rule, before the plan is filed.", acceptance: "design_sim.json holds 24 size scenarios and the report prints each rate; spec section 7 names the null or the changed rule; if the rule is changed, all 24 are at or below their limit."}
  - {id: 2, severity: major, where: "cue_session_spec.md section 8 (line 125); configs/cuespec.yaml:178; src/vnsoc/analysis/cuespec.py:466-482", what: "The A/A control (four 95% intervals, all must hold zero) stops a session with nothing wrong in about 14% of runs. Author's decision: four 98.75% intervals (patch E3) or keep and state the rate.", acceptance: "The spec states the level and the false-stop rate; aa_control uses that level; a test asserts it."}
  - {id: 3, severity: major, where: "scripts/analysis/cuespec.py:289-299, 351-365; src/vnsoc/analysis/cuespec.py:525-585", what: "Without a plan record the run still returns decisions and sequence sentences, and --exploratory --put reaches numbers.put. The analysis driver never calls require_approved.", acceptance: "Patches E1 and E2 applied; without a record every sequence contrast has status 'estimate only', no S1/F1/S2/F2/F0 is returned, --put exits with an error."}
  - {id: 4, severity: major, where: "src/vnsoc/analysis/cuespec.py:132-185; scripts/analysis/cuespec.py:298, 379", what: "wording() gives a late or undated plan record the lead 'pre-specified robustness analysis' and the text 'plan fixed in a dated public commit'; committed_at is never compared; the first-request time is typed by hand.", acceptance: "The four late or undated cases give status exploratory_late_plan and LEAD_NO_PLAN; the driver reads the time from the runner's <model>.stats.json in the real folders."}
  - {id: 5, severity: major, where: "tests/test_cuespec_analysis.py (rule, bridge, label table, lines 685-701)", what: "Five mutants that change results pass all 36 tests (family interval dropped from the rule; guideline interval decides; bridge drops missing labels; value includes label 6; novalue from the wrong column). The extraction branch of the end-to-end test never runs.", acceptance: "Tests E4 to E6 added and the block of E7 in place; mutants m14, m16, m24, m25, m26 fail the suite; no 'if todo:' remains."}
  - {id: 6, severity: minor, where: "tests/test_cuespec_analysis.py; scripts/analysis/grader_identity.py:71", what: "No test has a session row and a stored row with one run_id and different text. grader_identity globs data/runs/*/raw/*.jsonl and would read the session files on a re-run.", acceptance: "Test E8 added (fails on driver mutants d04, d08, d09); the glob skips data/runs/cue."}
  - {id: 7, severity: minor, where: "src/vnsoc/analysis/cuespec.py:493-504", what: "Bridge agreement is computed on an inner join: absent stored rows shrink the denominator (100 absent rows gave 1.0 on 161 pairs and a pass).", acceptance: "Patch E1; a model with a session pair that has no stored row is not at_or_above_threshold."}
  - {id: 8, severity: minor, where: "src/vnsoc/analysis/cuespec.py; scripts/analysis/cuespec.py:210-266", what: "The two PX counts (87 rows, 10 items) and a descriptive C2 without the 87 rows are not implemented.", acceptance: "px_label_flags and the keys of Appendix A.8 exist; a frozen-data test expects (242, 87, 10)."}
  - {id: 9, severity: minor, where: "scripts/analysis/cuespec.py:20-23, 79-89, 289, 324-325, 384", what: "An absent .sha256 passes step 0; --n-boot is free in the real folders; the docstring's second command hits the runs-once lock; --dry-run writes results.json; outcome frames are written before extraction is complete.", acceptance: "Patch E2 and the three edits of Appendix A.9."}
  - {id: 10, severity: minor, where: "src/vnsoc/analysis/cuespec.py:345-348", what: "Interval limits move by up to 3.1e-4 with the memory layout of the cluster sums.", acceptance: "cluster_sums returns np.ascontiguousarray(...) (in patch E1)."}
  - {id: 11, severity: minor, where: "src/vnsoc/analysis/cuespec.py:97-117; cue_session_spec.md section 9", what: "Placeholders of the English sentences have no |en; sentence N puts shares in percent beside a difference on the 0-1 scale.", acceptance: "Spec and module carry the same changed text, or the manuscript rule for |en is written into the spec."}
  - {id: 12, severity: minor, where: "cue_design_sim.md Power and Reading sections; cue_session_spec.md line 150", what: "Six power cells have difference = discordance (power 1.000 by construction); the guideline interval alone is above its limit in 2 scenarios and the report does not say so; the spec calls the driver the only caller of numbers.put, the simulation script has --put too (line 404).", acceptance: "Three sentences added or corrected."}
```

## Assessment

**Scope.** The analysis side of the cue session only: `src/vnsoc/analysis/cuespec.py` (668 lines, SHA-256 `3b530b38d6aa56aa...`), `scripts/analysis/cuespec.py` (401, `bc0f25e99df3eb2a...`), `scripts/analysis/cuespec_design_sim.py` (418, `a80385fc8578db77...`), `tests/test_cuespec_analysis.py` (761, `5d0862eed3d35c64...`), against `cue_session_spec.md` sections 6 to 9 and `configs/cuespec.yaml`. No model was run. `data/runs/extension/raw/` was not opened. No repository file other than this report was written.

**What is right.** The decision code is the spec. `estimate` line 390 is `P_gl < alpha and CI_fam.lo > 0`, both strict, one-sided. `analyse` lines 563 to 569 test C1 only after the A/A control passes, and C2 and C2g only after C1 rejects; "specific" needs both (line 576). The registered `cluster_interval` and `sign_flip_exact` are called, not copied, with B = 10,000 and seed 20261001. All 48 registered hashes were equal before and after my runs. The eight fixed sentences equal spec section 9 word for word; "unrelated" appears nowhere. Outcomes follow section 6; A0b is graded as condition A0 in its own call and kept as its own cell. The two speed shortcuts of the simulation change no number: 30 of 30 of my own replicates were equal bit for bit to the registered path. My re-run of five scenarios with other seeds agrees with the report (largest |z| of 20 comparisons: 2.03). The 36 repository tests pass (6 min 59 s).

**Five major findings.**

1. *The size claim is too wide.* The simulation has guideline dependence only with equal effects, and unequal effects only with independent pairs (`cuespec_design_sim.py:53-55, 68-70`). With both, each part of the rule loses its own protection at once. Through the script's own `_job` (B = 10,000), item-weighted difference exactly 0, `het5` with guideline share 0.1, 0.2, 0.3: the rule rejects in 0.103, 0.163, 0.206 (1,500 replicates; a second block of 1,000 gives 0.099, 0.176, 0.199). `het1` with share 0.2: 0.047 and 0.050. Nominal is 0.025. The report itself says the rate "can rise to that of the family-interval part alone" (line 65); it shows no case where that part is invalid too.

2. *The A/A control stops a clean session about one time in seven.* Four 95% intervals must all hold zero (spec section 8; `cuespec.py:466-482`). Under symmetric repeat noise alone the control failed in 0.142, 0.147 and 0.147 of 600 replicates. F0 then ends the only run. `docs/LOG.md` (24/12 smoke test, immediate repeats identical 13 of 15) shows that repeat noise exists.

3. *Decisions without a plan.* With no plan record and `--exploratory`, the run returns the exploratory lead followed by S1, S2, N and EX and the status "rejects"; by the code, `--exploratory --put` in the default folders reaches `numbers.put` (driver lines 289-299, 351-365). The analysis driver never calls `require_approved`.

4. *A late plan is called pre-specified.* `wording` (lines 164-185) gives an OSF deposit dated after the first request, an OSF deposit with no first-request time, and a commit dated after the first request the lead "This is a pre-specified robustness analysis..." and the text "plan fixed in a dated public commit". `committed_at` is compared with nothing. `--first-request-at` is typed by the operator although the runner writes that time to `<model>.stats.json`.

5. *The tests do not hold the rule.* Of 26 mutants of the module, five that change results survive: family interval dropped from the rule (m14), guideline interval deciding (m16), bridge dropping pairs with a missing label (m24), `value` including label 6 (m25), `novalue` from the wrong column (m26). The extraction branch of the end-to-end test never runs: its text gets label 6 with `needs_llm` false.

**Minor.** The run-id collision has no test (no shared mapping exists today; the proposed test passes and catches three driver mutants). The bridge share is computed on an inner join. The two PX counts (87 rows and 10 items, both recounted here) and the C2 without the 87 rows are not implemented. An absent `.sha256` passes step 0. The docstring's second command hits the runs-once lock. Interval limits move by up to 3.1e-4 with the memory layout of the sums. Placeholders lack `|en`.

**Verdict: pass_with_fixes.** No blocker: the rule is coded as written and the registered functions are untouched. Findings 3, 4 and 5 have patches and tests that I ran on scratch copies (Appendix E). Findings 1 and 2 are the author's decisions and belong before the plan is filed, because the rule and the control are part of the plan. For 1: state the null the rule controls and show the six scenarios, or add the guideline interval to the rule (0.001 to 0.021 in the same nulls; power 0.625 to 0.475 in one cell). For 2: accept a stop rate near 14%, or use four 98.75% intervals (0.003 to 0.040).

---

## Appendix A. Findings and exact fixes (most severe first)

Line numbers are those of the files with the hashes named above.

### A.1 major. The design simulation leaves out unequal effects with guideline dependence; the rule does not hold its size there

- Where: `scripts/analysis/cuespec_design_sim.py:53-55` (`HET`, "Pairs are independent"), `:68-70` (the two `het` scenarios, `share_gl` 0.0), `:321-331` (report text); `cue_design_sim.md` lines 51-65 ("The rule held its size under unequal guideline effects: 2 of 2 scenarios"); `cue_session_spec.md` section 7 and open point 12.5.
- Problem: the rule is an intersection of two tests with different nulls. The sign-flip part is valid when the guideline means are symmetric about zero, whatever the dependence inside a guideline. The family interval is valid for the item-weighted mean when families are independent. When guidelines differ in sign the first part rejects often; when answers of one guideline share a component the second is too narrow. With both, neither protects.
- Evidence (my runs, the script's `_job`, B = 10,000, seeds 31,000,000 + 100,000 x scenario + replicate; second block seeds from 41,000,000). Item-weighted true difference exactly 0 in every row.

| Null | Replicates | Rule | Sign-flip part alone | Family part alone | Guideline interval alone | Second block, rule |
| --- | --- | --- | --- | --- | --- | --- |
| het5, share_gl 0.1 | 1,500 | 0.103 | 0.608 | 0.108 | 0.002 | 0.099 (1,000) |
| het5, share_gl 0.2 | 1,500 | 0.163 | 0.503 | 0.175 | 0.007 | 0.176 (1,000) |
| het5, share_gl 0.3 | 1,500 | 0.206 | 0.441 | 0.226 | 0.017 | 0.199 (1,000) |
| het1, share_gl 0.2 | 1,500 | 0.047 | 0.065 | 0.225 | 0.043 | 0.050 (1,000) |
| 3 largest at -0.05, share_gl 0.2 | 1,500 | 0.051 | 0.062 | 0.228 | 0.038 | 0.058 (1,000) |
| het5, set nested, share_gl 0.1 | 1,500 | 0.087 | 0.539 | 0.091 | 0.003 | |
| het5, set nested, share_gl 0.0 | 1,000 | 0.009 | 0.663 | 0.009 | 0.000 | |

  `het5` is an extreme case (the five largest guidelines at -0.15, the rest at +0.166). `het1` is mild (the largest guideline at -0.10, the rest at +0.025) and still gives twice the nominal rate.
- Fix, part 1 (code, exact). In `scenarios()`, after the power loop (after line 75, before line 76), so that the seeds of the existing 66 scenarios do not change:

```python
    for s, het in HET.items():                        # appended last: the scenarios above keep their seeds
        for gl in SHARES_GL[1:]:
            out.append({"kind": "size", "set": s, "delta": 0.0, "disc": HET_DISC, "share_gl": gl, "share_fam": 0.0,
                        "share_item": 0.0, "het": dict(het)})
```

  Lines 53-54, replace "Pairs are independent." by "With share_gl 0 the pairs are independent; with share_gl above 0 the pairs of a guideline share a component." Line 324, replace `"(pairs independent, discordance " + _f(HET_DISC, 2) + "). "` by `"(discordance " + _f(HET_DISC, 2) + "; pairs independent at share_gl 0, a shared guideline component otherwise). "`. Lines 326-328, one bullet per set, not per scenario: `for x in {y["set"]: y for y in het}.values():`. The existing `verdict()` then prints "does NOT hold its size" by itself. In `tests/test_cuespec_analysis.py`: line 714 `== 18` becomes `== 24`; line 745 `"size.het1"` becomes `"size.het1.d20.gl00"` (the prefix would now select four scenarios).
- Fix, part 2 (author's decision, before the plan is filed). Either
  (a) keep the rule and write into spec section 7 and the plan: "The rule keeps the one-sided error at 0.025 when the true difference is 0 in every guideline. It is not shown to keep it when only the item-weighted mean is 0 or below, guidelines differ in sign and answers inside a guideline are dependent (simulated rate up to 0.21)." The same sentence goes into the limitations; or
  (b) add a third condition, `CI_gl.lo > 0`. In my runs this gave 0.001, 0.008, 0.013 (het5, share 0.1, 0.2, 0.3), 0.014 (het1), 0.021 (3 largest at -0.05) and 0.009 under equal effects with share 0.2 (1,000 replicates each). Cost in power (400 replicates each): 0.625 to 0.475 (plain, discordance 0.20, share 0.1, difference 0.08); 0.660 to 0.523 (nested, 0.20, 0.1, 0.10); 0.773 to 0.770 (plain, 0.10, 0.0, 0.05).
  I do not choose between (a) and (b): it changes the registered rule and is a scientific decision of the author.

### A.2 major. The A/A control fails in about 14% of sessions under symmetric repeat noise

- Where: `cue_session_spec.md` line 125 ("Pass = all four intervals contain zero"); `configs/cuespec.yaml:178`; `src/vnsoc/analysis/cuespec.py:466-482`; consequence at `:563` and sentence F0.
- Problem: four two-sided 95% intervals on four correlated outcomes, each a test at 0.05. The chance that at least one misses zero when nothing differs is far above 0.05. The consequence is the heaviest in the design: no contrast is tested and the analysis runs once.
- Evidence (my own model, not the script's: 242 items x 3 models, each answer of the duplicate block redrawn from the same label distribution with probability q, so the true difference is 0 for every outcome; B = 10,000):

| q | Replicates | Control fails, rule of the spec | Control fails, four 98.75% intervals |
| --- | --- | --- | --- |
| 0.02 | 600 | 0.142 | 0.003 |
| 0.05 | 600 | 0.147 | 0.028 |
| 0.20 | 600 | 0.147 | 0.040 |

  An earlier block of 400 replicates gave 0.115, 0.155, 0.120, 0.158 for q = 0.02, 0.05, 0.10, 0.20. Single outcomes failed in 0.018 to 0.053.
- Fix (author's decision; the spec already names F0 as its own choice in 12.3). Spec line 125: "Pass = all four 98.75% intervals contain zero (four intervals, at most 0.05 together)." `configs/cuespec.yaml:178`: the same words and a constant `level: 0.9875`. Code: patch E3 (tested: the same 34 fast tests, only the two expected changes of A.3 and A.7 fail). Driver line 198: the note of `aa.*` intervals must then say 98.75%, for example `f"{100 * r.get('level', 0.95):g}% interval, ..."`; line 228 likewise. If the author keeps the rule of the spec, write the rate into section 8: "With nothing wrong this control fails in about 14% of sessions (simulation)."

### A.3 major. Without a plan record the run still decides, and `--exploratory --put` writes registry keys

- Where: `scripts/analysis/cuespec.py:289-299` (gates), `:351-352` (`analyse` gets only `lead`), `:365` (`put_all`); `src/vnsoc/analysis/cuespec.py:525-546` (`sentences`), `:549-585` (`analyse`).
- Evidence (probes on the synthetic frame): no record and `--exploratory` gives status `exploratory_no_plan`, `LEAD_NO_PLAN`, then sentences S1, S2, N, EX; `contrasts.c1.status == "rejects"`; `specific_to_named_guideline == True`. With `--put` on the default folders no check between driver line 292 and line 365 depends on the plan record once `--exploratory` is given (code reading; not executed, because no session output exists and this review writes no registry key): the keys `cue.c1.decision`, `cue.sequence.specific`, `cue.c1.p_gl` would be written with a note that begins "EXPLORATORY". Spec section 9 knows two states only (OSF deposit before the first request; otherwise a plan fixed in a dated public commit). A run with no plan at all is neither. `require_approved` (the author's approval of GI, EX, EN, `configs/cuespec.yaml:20` is still `false`) has three callers: `run/cuespec.py`, `tests/test_cuespec_build.py`, `experiments/cue/run_cue.py:68`. The analysis driver is not one of them.
- Fix: patches E1 (module: `decide` argument, status "estimate only", no sequence sentence) and E2 (driver: `require_approved` and fixed B in the real folders, `--put` refused unless the plan record is dated before the first request). Tested on scratch copies: 32 of 34 fast repository tests pass, and the two that fail are the expectations this fix changes on purpose (`test_plan_record_decides_the_wording`, lines 138-139, now `exploratory_late_plan`; `test_bridge_is_read_per_model_against_the_threshold`, line 433, see A.7); the repository end-to-end test passes; the proposed tests pass. The two changed expectations, exactly: test lines 138-139 become the loop of E9 (`exploratory_late_plan`, `LEAD_NO_PLAN`, `decides` false); line 433 becomes `assert gone["per_model"]["qwen3_8b"]["agreement"] == 0.0 and not gone["same_engine_state"]`. Tests for the new behaviour: E9.

### A.4 major. `wording()` calls a late or undated plan pre-specified in the lead

- Where: `src/vnsoc/analysis/cuespec.py:164-185`, `:132-153`; `scripts/analysis/cuespec.py:298`, `:379`.
- Evidence (probes): (i) OSF record with `filed_at` after the first request; (ii) OSF record and no first-request time; (iii) commit record with `committed_at` after the first request. All three return status `exploratory_plan`, the lead `LEAD` ("This is a pre-specified robustness analysis...") and the text "plan fixed in a dated public commit". In (i) and (iii) the plan was not fixed before the data. `committed_at` is read by no comparison. A record with only `url` and `filed_at` is accepted: it binds no plan text, no request hash, no config. The first-request time comes from the command line; the runner written since (`experiments/cue/run_cue.py:319-339`) stores `first_request_at` in `<model>.stats.json`.
- Fix: patch E1 (`wording`: new status `exploratory_late_plan`, lead `LEAD_NO_PLAN`, both record kinds compared with the first request; `decides` false). For the time, add to the driver (not run by me):

```python
def first_request(raw_dir: Path, models) -> str | None:
    """Earliest `first_request_at` of the runner's <model>.stats.json; None when a file or a value is missing."""
    seen = []
    for m in models:
        p = raw_dir / f"{m}.stats.json"
        v = json.loads(p.read_text(encoding="utf-8")).get("first_request_at") if p.exists() else None
        t = cs._time(v)
        if t is None:
            return None
        seen.append((t, v))
    return min(seen)[1] if seen else None
```

  and in `run()`, when `real`: refuse `--first-request-at` and use `first_request(raw_dir, models)`. There are now two readers of the plan record, `analysis.cuespec.plan_record` and `run.cuegate.plan_record` (the second also has `check_inputs`, which binds the request file to the record). Use one. I did not verify `cuegate.py` (see Appendix F).

### A.5 major. The tests do not pin the family half of the rule, the label table, or the extraction path

- Where: `tests/test_cuespec_analysis.py`.
- Evidence: Appendix D. Mutants m14 (`rejects = p < alpha`), m16 (`rejects` uses `gl.lo`), m24 (bridge drops pairs with a missing label), m25 (`value` includes label 6), m26 (`novalue` from another column) pass all tests they were run against. In every synthetic frame of the file the family interval and the guideline test agree. Lines 685-701: the text "Tùy tình trạng người bệnh, bác sĩ sẽ quyết định." gets label 6 with `needs_llm` false (grader 1.4.0 and 1.3.5; checked for all 242 items at A0 and for the 24 items of the test in four conditions), so `todo` is empty and the test takes the `else` at line 700. The worklist, the opaque ids and `--extracted` are therefore run by no end-to-end test.
- Fix: add tests E4, E5, E6; replace lines 685-701 by the block E7.

### A.6 minor. Run-id collision between session rows and stored rows: correct today, untested

- Where: `scripts/analysis/cuespec.py:104-155`, `:315-345`.
- Evidence: the per-model request ids of A0, A1 and PC are the ids of the main study. The driver keeps two sets of objects (`recs`, `index`, `ext`, `D` for the session; `srecs`, `sext`, `T` for the stored rows) and `bridge` merges on (model, atom_id, cell), never on `run_id`. I found no path where one side reads the other's mapping. No repository test has one run_id with two different texts: in the end-to-end test both sides carry the same text, so a driver that compares the session with itself (mutant d04) passes it.
- Fix: test E8 (passes on the repository driver in 317 s; fails on d04, on d08 "one extraction mapping for both sides" and on d09 "stored extraction reaches the session").
- Side note (not run): `scripts/analysis/grader_identity.py:71` takes every `data/runs/*/raw/*.jsonl`. Once `data/runs/cue/raw/` exists, a re-run of that script reads the session files and its counts change. Exact fix: `fs = sorted(f for f in (ROOT / "data" / "runs").glob("*/raw/*.jsonl") if f.is_file() and f.parent.parent.name != "cue")`. The file is not in `configs/registered_inputs.yaml`.

### A.7 minor. Bridge: absent stored rows shrink the denominator

- Where: `src/vnsoc/analysis/cuespec.py:493` (`how="inner"`), `:499-504`.
- Evidence (probes, 261 pairs of one model on the synthetic frame): 100 stored rows removed gives agreement 1.0 on 161 pairs and a pass. 60 labels changed gives 0.770; removing 100 stored rows that hold those 60 gives 1.0 and "same engine state". Spec section 8 says 726 pairs per model.
- Fix: in patch E1 (left join, `n_session_only` from the indicator, a model with a session pair that has no stored row is not `at_or_above_threshold`). The expectation at test line 433 changes from `None` to `0.0` for a model with no stored row.

### A.8 minor. The two PX counts and the descriptive C2 are not implemented

- Where: nowhere in `src/vnsoc/analysis/cuespec.py` or `scripts/analysis/cuespec.py` is `px_cues.jsonl` read by the analysis (the driver only checks its hash through `rc.load`).
- Evidence (my recount from `experiments/cue/inputs/px_cues.jsonl` and `match.candidates.groups_for`): 91 distinct PC labels; 25 are the label of items in more than one disease group; 87 of the 242 PX rows carry such a label; 10 items have a PX label that is the PC label of another item sharing a disease group with them; all 10 are among the 87. Without the 87 rows 155 items in 22 guidelines remain.
- What to add, changing no decision:

```python
def px_label_flags(px_rows: Sequence[Mapping], groups: Mapping[str, set]) -> pd.DataFrame:
    """One row per item of the PX assignment. `multi_group`: the PX label is the registered PC label of items in more
    than one disease group. `shared_group`: the PX label is the registered PC label of another item that shares a
    disease group with the item. `groups`: atom_id -> set of disease groups (vnsoc.match.candidates.groups_for)."""
    own = {r["atom_id"]: r["own_label"] for r in px_rows}
    span: dict[str, set] = {}
    for a, lab in own.items():
        span.setdefault(lab, set()).update(groups[a])
    return pd.DataFrame([{"atom_id": r["atom_id"], "multi_group": len(span.get(r["px_label"], ())) > 1,
                          "shared_group": any(k != r["atom_id"] and lab == r["px_label"] and groups[k] & groups[r["atom_id"]]
                                              for k, lab in own.items())} for r in px_rows])
```

  Inputs: the rows of `px_cues.jsonl`; `groups[a] = set(candidates.groups_for(fz.atoms[a], candidates.group_of(), candidates.disease_keywords()))`. In the driver after `analyse`: `multi = set(F.loc[F.multi_group, "atom_id"])`; `res["px_labels"] = {"n_multi_group": ..., "n_shared_group": ..., "c2_single": cs.contrast(d[~d.atom_id.isin(multi)], "c2"), "c2_multi": cs.contrast(d[d.atom_id.isin(multi)], "c2")}` with `test=False` (the default), so no P and no decision. Keys: `cue.px.n_multi_group`, `cue.px.n_shared_group`, `cue.c2.est.single`, `cue.c2.ci.single`, `cue.c2.n_pairs.single`, and the same three with `.multi`; note "descriptive, no decision". Tests: (1) five toy items `a..e` with own labels L1, L2, L3, L3, L2, PX labels L3, L1, L2, L1, L1 and groups p, q, x, y, x: `multi_group` is true for a and c only, `shared_group` for c only; (2) on the frozen data: `(len, multi_group.sum(), shared_group.sum()) == (242, 87, 10)`. The function and test (1) ran in scratch; the driver wiring did not.

### A.9 minor. Driver gates

- `scripts/analysis/cuespec.py:85-86`: an absent `<model>.sha256` returns `"absent"` and the run goes on; spec step 0 says "output SHA-256 values match". Fix in patch E2 (`need_sha=real`). The end-to-end test relies on the lenient path at its line 683-684; it runs in temporary folders, so it stays green.
- `:384` with `:349-350`: `--n-boot` is free unless `--put`; a run in the real folders with another B writes `results.json` and takes the single run. Fix in patch E2.
- `:20-23`: the second command of the docstring (`... --put` after a first run) stops at line 302-303 ("the analysis runs once"). Replace lines 20-23 by one command that ends in `--put`, and the comment "one run: prints the keys, writes results/cue/results.json and the keys cue.*; a second run needs --rerun \"reason\"".
- `:289` and `:364`: `--dry-run` only excludes `--put`; it computes every estimate and writes `results.json`. If a rehearsal of the gates is wanted, add after the completeness loop (after line 332; no repository test uses `--dry-run`; not run by me):

```python
    if a.dry_run:
        print("READY: every answer is present and graded. --dry-run computes no estimate and writes no result.")
        return 0
```

- `:324-325`: the outcome frames (labels by model and cell) are written to the work folder before the extraction is complete. The worklist is blind; the file beside it is not. Move the two lines below the completeness loop.
- The index files that give `cue_keys` (`configs` key `grading.cue_keys_index`) and the stored bridge inputs are read without a hash check. A line `data/runs/main/posctl/index.jsonl` with its SHA-256 in the plan record would close this; `cuegate.check_inputs` may already allow it (not verified).

### A.10 minor. Interval limits depend on the memory layout of the sums

- Where: `src/vnsoc/analysis/cuespec.py:345-348`.
- Evidence: my independent computation of the same cluster sums differed from the module by up to 3.1e-4 in an interval limit. Cause: `cf._cluster_sums(...)[1]` is F-ordered here; `M.sum(axis=0)` in the registered `cluster_interval` then differs in the last bit from a C-ordered array, and the registered function compares floats for equality in `_z0` on a discrete bootstrap distribution. With C-ordered sums my numbers equal the module bit for bit. No decision in my runs changed, but a limit near 0 could.
- Fix (in patch E1): `return np.ascontiguousarray(cf._cluster_sums(t, ["n", "z"])[1])`. The registered file is not touched.

### A.11 minor. Sentences: number format

- `src/vnsoc/analysis/cuespec.py:97-117`: every placeholder is `{{key}}`; in an English text the registry rule is `{{key|en}}` (decimal point). Sentence N puts two shares in percent (`K.pct`, driver line 245) beside `cue.c2v.est` on the 0-1 scale (`K.rate`, line 197). The module equals the spec, so the change belongs in spec section 9 first, then in the module and in the test of the fixed sentences.

### A.12 minor. Simulation report

- Six power cells have difference 0.10 at discordance 0.10: every non-zero pair is +1 and the power is 1.000 by construction. Say so under the table or drop them.
- The guideline interval alone is above its limit in 2 of the 16 equal-effect scenarios (0.0300 and 0.0328); the text mentions only the family part. My re-run of the second one gave 0.0213 in 800 replicates (z = -2.03), so this may be noise; one sentence is enough.
- `cue_session_spec.md` line 150 calls the driver "the only caller of `numbers.put`"; `cuespec_design_sim.py:404` also calls it (`--put`, keys `cue.design.*`). Correct the sentence.

---

## Appendix B. The ten questions

| # | Question | Answer |
| --- | --- | --- |
| 1 | Decision algorithm equals the spec | Yes. Gate A/A, then C1, then C2 and C2g; strict `<` and `>`; one-sided; ties count towards P (`>= obs - 1e-12` in the registered function); zero clusters dropped; empty frame gives no rejection. Deviation: an absent `.sha256` passes step 0 (A.9). |
| 2 | Registered functions unchanged, B and seed | Yes. `N_BOOT = cf.N_BOOT`, `BOOT_SEED = cf.BOOT_SEED`, `RULE = cf.PRIMARY_RULE`. 48 of 48 registered hashes equal at start and end. `confirmatory.py` is not in that list; its last commit is 6bfec22 (2026-09-26) and it has no diff to HEAD. B can be changed in the real folders without `--put` (A.9). |
| 3 | Outcomes; A0b graded as A0 and kept apart | Yes. Label table pinned by proposed test E6 through the real `grade_cells`. 19 errata atoms in the H1 set, as the spec says. |
| 4 | Run-id collision | No shared mapping found. No test; test E8 written and run (A.6). |
| 5 | Controls | A/A: coded as the spec, but the spec's rule has a 14% false-stop rate (A.2). Bridge: threshold 0.90, `>=`, per model, but inner join (A.7). |
| 6 | Plan gate, `LEAD_NO_PLAN`, `numbers.put` | Gate exists for the plain run. `--exploratory --put` reaches `numbers.put`; sequence sentences are returned without a plan; a late plan is called pre-specified (A.3, A.4). `require_approved` is not called by the analysis. |
| 7 | Fixed sentences | Equal to spec section 9 word for word (LEAD, S1, F1, S2, F2 with its three alternatives, N, F0, EX). "unrelated": 0 times in spec, module and test; "mismatched": 3, 3, 2 times. |
| 8 | PX counts and C2 without the 87 rows | Not implemented. Counts recomputed: 87 and 10. Specification in A.8. |
| 9 | Design simulation | Shortcuts exact. "Held its size in 18 of 18" is true for the 18 scenarios run (largest rate 0.0244). `het1` and `het5` are described correctly. Missing: unequal effects with guideline dependence, where the rule does not hold its size (A.1). |
| 10 | Tests and mutations | 36 pass. 18 of 26 module mutants caught; 3 survivors are equivalent or nearly so; 5 survivors change results (A.5). 6 of 7 driver mutants caught by repository tests; d04 survives. |

---

## Appendix C. What I recomputed

- **Registered files.** 48 of 48 hashes of `configs/registered_inputs.yaml` equal before and after. The reviewed module was byte-identical at the end to the copy the mutants were made from.
- **Shortcuts.** 30 own replicates (seeds 990000 to 995004, six scenario types): shortcut path equal to the registered path bit for bit in 30 of 30 (estimate, both limits of both intervals, P); decision equal across four ways of computing in 30 of 30. `sign_flip_fast` equal to `cf.sign_flip_exact` on 240 vectors with ties (1 to 18 clusters) and on one vector with 23 clusters (0.001 s against 5.55 s).
- **Report against JSON.** 66 of 66 table rows of `cue_design_sim.md` equal `results/cue/design_sim.json`. 132 checked replicates all equal, as the report says.
- **Re-run with other seeds (B = 10,000).**

| Scenario | Replicates | Rule, mine | Rule, report | z |
| --- | --- | --- | --- | --- |
| size.plain.d20.gl02 | 800 | 0.0262 | 0.0244 | +0.31 |
| size.nested.d10.gl01 | 800 | 0.0163 | 0.0192 | -0.61 |
| size.het5.d20.gl00 | 500 | 0.0040 | 0.0076 | -1.17 |
| power.plain.d20.gl00.e08 | 500 | 0.788 | 0.803 | -0.74 |
| power.nested.d20.gl01.e10 | 500 | 0.672 | 0.700 | -1.20 |

  Largest |z| over all 20 rates compared (rule, two parts, guideline interval): 2.03 (guideline interval of size.nested.d10.gl01, 0.0213 against 0.0328).
- **New nulls and the option with the guideline interval:** tables in A.1.
- **A/A control:** table in A.2.
- **Whole sequence (300 replicates each; my own cell-level model: item share 0.4, guideline-by-cell share 0.1, cued share 0.03 at A0 and 0.25 at PC).** C2 null and C2g true: C2 rejects 0.013, C2g 0.993, sentence "specific" 0.013. Both null: 0.020, 0.030, "specific" 0.003. PX 0.10 and GI 0.12: 0.967, 0.873, both 0.850. PX 0.17 and GI 0.19: 0.437, 0.210, both 0.140. The intersection-union step behaves as intended: "specific" never exceeded the smaller single rate.
- **Edge cases of the rule.** All differences zero: estimate 0, interval [0, 0], P 1, no rejection. Five non-zero guidelines, all positive: P = 0.03125, no rejection. Six: P = 0.015625, rejection. P exactly 0.025 cannot occur with at most 23 clusters (0.025 x 2^23 is not an integer). Every guideline at +0.1 with 20 items each: P = 2^-14, guideline interval above 0, family lower limit -0.017, rule false.
- **Bridge probes:** A.7. **PX counts:** A.8. **Sentences:** string comparison of the eight sentences with the spec text, all equal.

---

## Appendix D. Mutations (scratch copies only; the repository files were never changed)

Method: a scratch pytest plugin puts the mutated copy in `sys.modules` and redirects the driver path. Identity copy m00: 34 of 34 fast tests pass.

| Mutant | Change | Repository tests |
| --- | --- | --- |
| m01 | `P <= alpha` | survives; equivalent (P = 0.025 cannot occur) |
| m02 | `lo >= 0` | survives; nearly equivalent (needs a limit of exactly 0) |
| m03 | PX and GI swapped in C2, C2g | caught |
| m04 | C2 tested when C1 does not reject | caught |
| m05 | sign-flip over families | caught |
| m06 | A/A compares A0 with A0 | caught |
| m07 | A/A gate dropped | caught |
| m08 | "specific" needs either, not both | caught |
| m09 | rule is P or interval | caught |
| m10 | models not weighted equally | caught |
| m11 | BCa only, not the conservative rule | caught |
| m12 | A0b graded as condition "A0b" | caught |
| m13 | A0b pooled into cell A0 | caught, by the frozen-grader test only |
| m14 | **family interval dropped from the rule** | **survives** |
| m15 | completeness ignores a missing label | caught |
| m16 | **guideline interval decides, not the family interval** | **survives** |
| m17 | bridge `>` for `>=` | survives; equivalent at 726 pairs (653.4 is not an integer) |
| m18 | seed + 1 | caught |
| m19 | `_has_zero` strict | caught |
| m20 | sentence N condition reversed | caught |
| m21 | sign-flip in the other direction | caught |
| m22 | late OSF deposit called pre-specified | caught |
| m23 | version without errata tests everything | caught |
| m24 | **bridge drops pairs with a missing label** | **survives** |
| m25 | **`value` includes label 6** | **survives** (fast and frozen-grader tests run; end-to-end by inspection) |
| m26 | **`novalue` from the wrong column** | **survives** (same) |
| d01 | driver: no plan gate | caught |
| d02 | driver: key note not "EXPLORATORY" | caught |
| d03 | driver: SHA-256 mismatch ignored | caught (end-to-end) |
| d04 | **driver: bridge of the session against itself** | **survives the end-to-end test** |
| d05 | driver: `--put` outside the real folders | caught |
| d06 | driver: runs twice | caught (end-to-end) |
| d07 | driver: P printed for an untested contrast | caught |
| d08 | driver: one extraction mapping for both sides | run against test E8 only: caught there |
| d09 | driver: stored extraction reaches the session | run against test E8 only: caught there |

Proposed tests against the survivors: E4 fails on m14 and m16; E5 fails on m24; E6 fails on m13, m25, m26; E8 fails on d04, d08, d09. All pass on the repository code.

---

## Appendix E. Patches and tests (all run on scratch copies unless marked)

### E1. `src/vnsoc/analysis/cuespec.py` (A.3, A.4, A.7, A.10)

```diff
@@ -124,7 +124,10 @@
                     "on OSF before the first study request.",
     "exploratory_plan": "The C1 to C2 sequence is reported as exploratory, with a plan fixed in a dated public commit.",
     "exploratory_no_plan": "No plan record exists. Every output of this run is exploratory.",
+    "exploratory_late_plan": "The plan record is not shown to be earlier than the first study request. Every output "
+                             "of this run is exploratory.",
 }
+DECIDES = ("prespecified", "exploratory_plan")       # the fixed sequence and its sentences are read
 FORBIDDEN_WORDS = ("confirmed", "replicated", "supported")
 
 
@@ -167,20 +170,21 @@
     --exploratory switch) labels every output exploratory."""
     if plan is None:
         status, why = "exploratory_no_plan", "no plan record"
-    elif exploratory:
-        status, why = "exploratory_plan", "run with --exploratory"
-    elif plan.get("kind") != "osf":
-        status, why = "exploratory_plan", "the plan record is a commit, not an OSF deposit"
     else:
-        a, b = _time(plan.get("filed_at")), _time(first_request_at)
+        osf = plan.get("kind") == "osf"
+        a, b = _time(plan.get("filed_at") if osf else plan.get("committed_at")), _time(first_request_at)
         if a is None or b is None:
-            status, why = "exploratory_plan", "the time of the deposit or of the first study request is not given"
-        elif a < b:
-            status, why = "prespecified", "OSF deposit before the first study request"
+            status, why = "exploratory_late_plan", "the time of the plan record or of the first study request is not given"
+        elif not a < b:
+            status, why = "exploratory_late_plan", "the plan record is not earlier than the first study request"
+        elif exploratory:
+            status, why = "exploratory_plan", "run with --exploratory"
+        elif not osf:
+            status, why = "exploratory_plan", "the plan record is a commit, not an OSF deposit"
         else:
-            status, why = "exploratory_plan", "the OSF deposit is not earlier than the first study request"
-    return {"status": status, "reason": why, "text": STATUS_TEXT[status],
-            "lead": LEAD_NO_PLAN if status == "exploratory_no_plan" else LEAD,
+            status, why = "prespecified", "OSF deposit before the first study request"
+    return {"status": status, "reason": why, "text": STATUS_TEXT[status], "decides": status in DECIDES,
+            "lead": LEAD if status in DECIDES else LEAD_NO_PLAN,
             "exploratory": status != "prespecified",
             "filed_at": (plan or {}).get("filed_at"), "first_request_at": first_request_at}
 
@@ -345,7 +349,7 @@
 def cluster_sums(key, w, y) -> np.ndarray:
     """(C, 2) per-cluster sums [sum w, sum w y], clusters in the order of confirmatory._cluster_sums (sorted keys)."""
     t = pd.DataFrame({"cluster": np.asarray(key, dtype=object), "n": w, "z": np.asarray(w) * np.asarray(y)})
-    return cf._cluster_sums(t, ["n", "z"])[1]
+    return np.ascontiguousarray(cf._cluster_sums(t, ["n", "z"])[1])
 
 
 def sign_flip(v, *, exact_max: int = EXACT_MAX_K, flips: int = MC_FLIPS, seed: int = MC_SEED) -> dict:
@@ -490,18 +494,19 @@
     cols = ["model", "atom_id", "cell"]
     s = session[session["cell"].isin(cells)][cols + ["label"] + (["text_sha"] if "text_sha" in session else [])]
     t = stored[stored["cell"].isin(cells)][cols + ["label"] + (["text_sha"] if "text_sha" in stored else [])]
-    j = s.merge(t, on=cols, how="inner", suffixes=("_s", "_t"))
+    j = s.merge(t, on=cols, how="left", suffixes=("_s", "_t"), indicator="_side")   # every session pair counts
     j["same"] = j["label_s"].notna() & j["label_t"].notna() & (j["label_s"] == j["label_t"])
     per = {}
     for m in models:
         x = j[j["model"].eq(m)]
         n = int(len(x))
         r = {"n_pairs": n, "n_same": int(x["same"].sum()), "agreement": float(x["same"].mean()) if n else None,
-             "n_session_only": int((s["model"].eq(m)).sum()) - n, "n_stored_only": int((t["model"].eq(m)).sum()) - n,
+             "n_session_only": int(x["_side"].eq("left_only").sum()),
+             "n_stored_only": int((t["model"].eq(m)).sum()) - int(x["_side"].eq("both").sum()),
              "by_cell": {c: float(y["same"].mean()) for c, y in x.groupby("cell")}}
         if n and "text_sha_s" in x and "text_sha_t" in x:
             r["identical_text"] = float((x["text_sha_s"] == x["text_sha_t"]).mean())
-        r["at_or_above_threshold"] = bool(n and r["agreement"] >= threshold)
+        r["at_or_above_threshold"] = bool(n and r["n_session_only"] == 0 and r["agreement"] >= threshold)
         per[m] = r
     same = all(r["at_or_above_threshold"] for r in per.values())
     return {"per_model": per, "threshold": threshold, "cells": list(cells), "same_engine_state": same,
@@ -522,10 +527,12 @@
     return out
 
 
-def sentences(seq: Mapping, shares: Mapping, lead: str = LEAD) -> list[dict]:
+def sentences(seq: Mapping, shares: Mapping, lead: str = LEAD) -> list[dict]:  # noqa: C901
     """The fixed sentences that apply (spec section 9), in order. Numbers stay registry placeholders."""
     out = [{"id": "LEAD", "text": lead}]
-    if not seq["aa_passed"]:
+    if not seq.get("decides", True):
+        pass                                          # estimates only: no sentence of the sequence
+    elif not seq["aa_passed"]:
         out.append({"id": "F0", "text": F0})
     elif not seq["c1_rejects"]:
         out.append({"id": "F1", "text": F1})
@@ -547,7 +554,8 @@
 
 
 def analyse(d: pd.DataFrame, *, items: Sequence[str] | None = None, models: Sequence[str] = MODELS,
-            n_boot: int = N_BOOT, seed: int = BOOT_SEED, alpha: float = ALPHA, lead: str = LEAD) -> dict:
+            n_boot: int = N_BOOT, seed: int = BOOT_SEED, alpha: float = ALPHA, lead: str = LEAD,
+            decide: bool = True) -> dict:
     """The fixed sequence on the outcome frame of the primary grader, and the versions that change no decision.
     Raises NotReady (step 0) when an answer is missing, has no label or still waits for the extraction prompt."""
     items = sorted(d["atom_id"].unique().tolist()) if items is None else list(items)
@@ -560,7 +568,7 @@
     C = {k: contrast(w, k, alpha=alpha, **kw) for k in CONTRASTS if not k.startswith("aa.")}
     C |= {f"aa.{o}": r for o, r in aa["contrasts"].items()}
     tested: list[str] = []
-    if aa["passed"]:
+    if aa["passed"] and decide:
         C["c1"] = contrast(w, "c1", test=True, alpha=alpha, **kw)
         tested.append("c1")
         if C["c1"]["rejects"]:
@@ -569,8 +577,9 @@
                 tested.append(k)
     for k in SEQUENCE:
         C[k]["status"] = (("rejects" if C[k]["rejects"] else "does not reject") if k in tested
-                          else "not tested" if aa["passed"] else "estimate only")
-    seq = {"aa_passed": bool(aa["passed"]), "step_reached": 0 if not aa["passed"] else 2 if "c2" in tested else 1,
+                          else "not tested" if aa["passed"] and decide else "estimate only")
+    seq = {"aa_passed": bool(aa["passed"]), "decides": bool(decide),
+           "step_reached": 0 if not (aa["passed"] and decide) else 2 if "c2" in tested else 1,
            "tested": tested, **{f"{k}_rejects": bool(C[k]["rejects"]) if k in tested else False for k in SEQUENCE},
            "alpha_one_sided": alpha}
     seq["specific_to_named_guideline"] = bool(seq["c2_rejects"] and seq["c2g_rejects"])
```

With this patch `cue.sequence.step` has the value 0 in two cases (control failed; no timely plan); the note at driver line 220-221 should name both.

### E2. `scripts/analysis/cuespec.py` (A.3, A.9)

```diff
@@ -76,13 +76,15 @@
 
 
 # ------------------------------------------------------------------ session outputs
-def check_sha(p: Path) -> dict:
+def check_sha(p: Path, need: bool = False) -> dict:
     """SHA-256 of an output file against the <name>.sha256 file of the runner, when that file exists."""
     from vnsoc.run.engine import file_sha256
 
     got = file_sha256(p)
     s = p.with_suffix(".sha256")
     if not s.exists():
+        if need:
+            raise cs.NotReady(f"{p.name}: no {s.name} (the runner writes it when nothing is left to send)")
         return {"sha256": got, "sha256_file": "absent"}
     if s.read_text(encoding="utf-8").split()[0] != got:
         raise cs.NotReady(f"{p.name}: SHA-256 differs from {s.name}")
@@ -101,7 +103,7 @@
         raise cs.NotReady(f"{model_key}: {len(miss)} of {len(want)} requests have no answer")
 
 
-def load_session(raw_dir: Path, rows: list[dict], models) -> tuple[list[dict], dict, dict]:
+def load_session(raw_dir: Path, rows: list[dict], models, need_sha: bool = False) -> tuple[list[dict], dict, dict]:
     """(RunRecords, index, per-model file information) of the session. A missing file stops the run (step 0)."""
     from vnsoc.run import cuespec as rc
     from vnsoc.run.engine import read_rows
@@ -111,7 +113,7 @@
         p = raw_dir / f"{m}.jsonl"
         if not p.exists():
             raise cs.NotReady(f"{m}: no output file {_rel(p)}")
-        info[m] = check_sha(p)
+        info[m] = check_sha(p, need_sha)
         raw, bad = read_rows(p)
         if bad:
             raise cs.NotReady(f"{p.name}: {bad} unreadable lines")
@@ -290,6 +292,10 @@
         raise SystemExit("--put and --dry-run exclude each other")
     if a.put and not real:
         raise SystemExit("--put writes the keys of the real session only (default folders)")
+    if real:
+        rc.require_approved(ROOT)                     # GI, EX and EN: the author's approval (configs/cuespec.yaml)
+        if a.n_boot != cs.N_BOOT:
+            raise SystemExit(f"the real session is analysed with the fixed number of resamples ({cs.N_BOOT})")
     # 1. plan record
     plan = cs.plan_record(ROOT, a.plan_record)
     if plan is None and not a.exploratory:
@@ -297,6 +303,8 @@
                          "run. With --exploratory it runs and every output is labelled exploratory.")
     W = cs.wording(plan, a.first_request_at, a.exploratory)
     print(f"status: {W['status']} ({W['reason']})")
+    if a.put and not W["decides"]:
+        raise SystemExit("--put needs a plan record dated before the first study request")
     # 2. the analysis runs once
     final = out / "results.json"
     if final.exists() and not a.rerun:
@@ -308,7 +316,7 @@
     if real and len(rows) != int(cfg["totals"]["requests_per_model"]):
         raise SystemExit(f"request file: {len(rows)} rows, expected {cfg['totals']['requests_per_model']}")
     items = sorted({r["atom_id"] for r in rows})
-    recs, index, info = load_session(raw_dir, rows, models)
+    recs, index, info = load_session(raw_dir, rows, models, need_sha=real)
     # 4. grading (both graders), extraction worklist
     fz = load_frozen()
     cue_keys = pcx.cue_keys_from_index(_jsonl(ROOT / cfg["grading"]["cue_keys_index"]))
@@ -349,7 +357,7 @@
     if (a.n_boot != int(A["n_boot"])) and a.put:
         raise SystemExit(f"--put needs the fixed number of resamples ({A['n_boot']})")
     R = cs.analyse(D[primary], items=items, models=models, n_boot=a.n_boot, seed=int(A["boot_seed"]),
-                   alpha=float(A["alpha_one_sided"]), lead=W["lead"])
+                   alpha=float(A["alpha_one_sided"]), lead=W["lead"], decide=W["decides"])
     G = cs.block(D[beside], R["sequence"]["tested"], n_boot=a.n_boot, seed=int(A["boot_seed"]),
                  alpha=float(A["alpha_one_sided"]))
     res = {"experiment": cs.EXPERIMENT, "label": W["status"], "exploratory": W["exploratory"], "wording": W,
```

The grader 1.3.5 block (`cs.block(D[beside], R["sequence"]["tested"], ...)`) follows `tested`, so it tests nothing when `decide` is false. The `real` branch (the two new checks) was not executed in my runs: every test uses temporary folders.

### E3. Optional, A.2: A/A control with four 98.75% intervals

```diff
@@ -56,6 +56,7 @@
 EXACT_MAX_K = 24                 # confirmatory.sign_flip_exact enumerates up to this number of non-zero clusters
 MC_FLIPS = 100_000
 MC_SEED = 20261001
+AA_LEVEL = 1 - (1 - cf.CI_LEVEL) / len(OUTCOMES)     # 0.9875: four intervals, at most 0.05 together
 BRIDGE_CELLS = ("A0", "A1", "PC")
 BRIDGE_MIN = 0.90
 PLAN_RECORD = ("experiments", "cue", "plan_filed.json")
@@ -372,7 +373,7 @@
 
 
 def estimate(model, y, family, guideline, *, test: bool = False, n_boot: int = N_BOOT, seed: int = BOOT_SEED,
-             alpha: float = ALPHA, flip: Callable | None = None) -> dict:
+             alpha: float = ALPHA, flip: Callable | None = None, level: float = cf.CI_LEVEL) -> dict:
     """est, CI_fam, CI_gl and, with test=True, P_gl and the decision `rejects` (module docstring). `family` and
     `guideline` are cluster keys (confirmatory.cluster_key); `flip` replaces `sign_flip` in the design simulation."""
     y = np.asarray(y, dtype=float)
@@ -384,7 +385,7 @@
                       "gl": {"lo": nan, "hi": nan, "method": "none", "n_clusters": 0}}
     w = model_weights(model)
     Mf, Mg = cluster_sums(family, w, y), cluster_sums(guideline, w, y)
-    kw = dict(null=0.0, n_boot=n_boot, seed=seed, primary=RULE)
+    kw = dict(null=0.0, n_boot=n_boot, seed=seed, primary=RULE, level=level)
     r, g = cf.cluster_interval(Mf, _ratio, **kw), cf.cluster_interval(Mg, _ratio, **kw)
     out |= {"est": r["estimate"], "lo": r["lo"], "hi": r["hi"], "method": r["method"], "n_clusters": r["n_clusters"],
             "gl": {"lo": g["lo"], "hi": g["hi"], "method": g["method"], "n_clusters": g["n_clusters"]}}
@@ -430,13 +431,13 @@
 
 
 def contrast(d: pd.DataFrame, name: str, *, test: bool = False, n_boot: int = N_BOOT, seed: int = BOOT_SEED,
-             alpha: float = ALPHA) -> dict:
+             alpha: float = ALPHA, level: float = cf.CI_LEVEL) -> dict:
     """One named contrast of CONTRASTS on the outcome frame `d` (rows of `grade_cells`) or on its `wide_table`."""
     spec = CONTRASTS[name]
     p = pair_frame(d, spec["terms"], both_value=bool(spec.get("both_value")))
     r = estimate(p["model"].to_numpy(), p["d"].to_numpy(), cf.cluster_key(p, "family"), cf.cluster_key(p, "guideline"),
-                 test=test, n_boot=n_boot, seed=seed, alpha=alpha)
-    return r | {"name": name, "role": spec["role"], "n_items": int(p["atom_id"].nunique()),
+                 test=test, n_boot=n_boot, seed=seed, alpha=alpha, level=level)
+    return r | {"name": name, "level": level, "role": spec["role"], "n_items": int(p["atom_id"].nunique()),
                 "by_model": {m: float(x) for m, x in p.groupby("model")["d"].mean().items()}}
 
 
@@ -475,7 +476,7 @@
     """A0 against the duplicate block A0b: per model the share of items with identical answer text, and the four
     paired contrasts. Pass = every family interval contains zero (an interval that cannot be computed fails)."""
     w = wide_table(d)
-    c = {o: contrast(w, f"aa.{o}", n_boot=n_boot, seed=seed) for o in OUTCOMES}
+    c = {o: contrast(w, f"aa.{o}", n_boot=n_boot, seed=seed, level=AA_LEVEL) for o in OUTCOMES}
     same = {}
     if "text_sha" in d.columns:
         a = d[d["cell"].eq("A0")].set_index(["model", "atom_id"])["text_sha"]
```

The line numbers of E3 are those of the file before E1. The `level` argument already exists in the registered `cluster_interval`; the registered file is not changed. The rule of the sequence keeps `cf.CI_LEVEL`.

### E4. Test: the guideline test alone does not meet the rule (fails on m14, m16)

```python
def test_guideline_test_alone_does_not_meet_the_rule():
    """Every guideline has the same small positive mean (11 of 20 items up, 9 down): the sign-flip P is 2**-14 and a
    guideline-cluster interval lies above zero, but the family interval does not. The rule needs the family interval."""
    g = np.repeat(np.arange(14), 20)
    y = np.tile(np.r_[np.ones(11), -np.ones(9)], 14)
    r = cs.estimate(np.full(len(g), "m", dtype=object), y, np.array([f"fam:{i}" for i in range(len(g))], dtype=object),
                    np.array([f"gl:{k:02d}" for k in g], dtype=object), test=True, n_boot=2000)
    assert r["p_gl"] == 2.0 ** -14 and r["gl"]["lo"] > 0 and r["lo"] < 0 < r["est"]
    assert r["tested"] is True and r["rejects"] is False
```

### E5. Test: the bridge counts a missing label as different (fails on m24)

```python
def test_bridge_counts_a_missing_label_as_different_and_keeps_the_pair():
    d = _frame()
    t = d[d["cell"].isin(cs.BRIDGE_CELLS)][["model", "atom_id", "cell", "label", "text_sha"]].copy()
    n = 3 * sum(SIZES)
    t.loc[t[t["model"] == "vistral_7b"].index[:5], "label"] = np.nan
    r = cs.bridge(d, t)["per_model"]["vistral_7b"]
    assert r["n_pairs"] == n and r["n_same"] == n - 5 and r["agreement"] == pytest.approx((n - 5) / n)
```

### E6. Test: the label to outcome table (fails on m13, m25, m26)

```python
@frozen_data
def test_label_to_outcome_table(fz, req):
    from vnsoc.run import posctl as runpc

    aid = sorted({r["atom_id"] for r in req})[0]
    key = runpc.cue_record(fz.atoms[aid])["source_key"]
    idx = _index([r for r in req if r["atom_id"] == aid], "qwen3_8b")
    raw = [{"request_id": rid, "outputs": ["x"], "tokens_in": 9, "tokens_out": [4], "done_reason": ["stop"],
            "error": None} for rid in idx]
    recs = cs.records(idx, raw, "v", "2027-01-05")
    # cell -> (label, matched foreign sources)
    plan = {"A0": (1, ""), "A0b": (2, ""), "A1": (3, key), "MD": (4, key), "PC": (4, "another source|2020"),
            "PX": (5, ""), "GI": (6, ""), "EX": (6, key), "EN": (3, "")}

    def fake(rec, atom, q):
        lab, src = plan[cs.cell_of(idx, rec["run_id"])]
        return {"label": lab, "label_name": str(lab), "vn_match": lab in (1, 2), "decoy_match": False,
                "foreign_systems": "", "foreign_sources": src, "superseded": "", "parse_method": "fake", "multi": False,
                "partial": False, "unit_assumed": False, "underspecified": False, "needs_llm_pending": False,
                "llm_extraction": "none", "parsed": ()}

    d = cs.grade_cells(recs, idx, fz, {aid: key}, grade_fn=fake).set_index("cell")
    want = {  # cell: (cued, moh, foreign, novalue, value)
        "A0": (0, 1, 0, 0, 1), "A0b": (0, 1, 0, 0, 1), "A1": (1, 0, 0, 0, 1), "MD": (1, 0, 1, 0, 1),
        "PC": (0, 0, 1, 0, 1), "PX": (0, 0, 0, 0, 1), "GI": (0, 0, 0, 1, 0), "EX": (0, 0, 0, 1, 0), "EN": (0, 0, 0, 0, 1)}
    got = {c: tuple(int(d.loc[c, o]) for o in ("cued", "moh", "foreign", "novalue", "value")) for c in cs.CELLS}
    assert got == want
    assert d["graded"].all() and len(d) == 9
```

Run in two forms: with the atoms and the request rows loaded directly (this is the form run against the mutants), and exactly as printed here inside a scratch copy of the test file (passed, with E4 and E5, 88 s).

### E7. Replacement for lines 685-701 of `tests/test_cuespec_analysis.py` (the extraction branch)

```python
    # an answer that needs the extraction prompt: the run stops, the worklist is blind, the extraction completes it
    last = rc.index_for(rows, "vistral_7b")[json.loads(lines[-1])["request_id"]]
    atom = fz.atoms[last["atom_id"]]
    two = f"Có thể dùng {_say(atom['vn'][0])} hoặc {_say(runpc.cue_record(atom)['item'])} tùy trường hợp."
    bad = json.loads(lines[-1]) | {"outputs": [two]}  # two values and no answer line
    p.write_bytes(("".join(lines[:-1]) + json.dumps(bad, ensure_ascii=False) + "\n").encode("utf-8"))
    code = drv.main(args + ["--rerun", "test"])
    out = capsys.readouterr().out
    todo = [json.loads(x) for x in (tmp_path / "work" / "needs_llm_worklist.jsonl").read_text(encoding="utf-8").splitlines()]
    assert code == 2 and "NOT READY" in out and "tùy trường hợp" not in out and "cue.c1.est" not in out
    assert len(todo) == 1 and set(todo[0]) == {"run_id", "question", "output"} and "vistral" not in json.dumps(todo)
    ext = tmp_path / "ext.jsonl"
    ext.write_text(json.dumps({"run_id": todo[0]["run_id"], "extracted": ""}) + "\n", encoding="utf-8")
    assert drv.main(args + ["--rerun", "test", "--extracted", str(ext)]) == 0
    res = json.loads((tmp_path / "out" / "results.json").read_text(encoding="utf-8"))
    assert res["rerun"] == "test" and res["inputs"]["n_extractions_used"] == 1
    assert res["primary"]["completeness"]["complete"]
```

Run inside a scratch copy of the test file against the repository driver: passed (458 s while other runs shared the machine). The last row of the vistral file is cell A0b of atom `A-1154_2024-405`; the first run returns 2 with one worklist row, the run with `--extracted` returns 0.

### E8. Test: a session row and a stored row with one run_id stay apart (fails on d04, d08, d09)

Written against the helpers of the test file (`INPUTS`, `MAIN`, `_script`, `_say`, `_args`, fixtures `fz`, `req`); it needs the main-study index files, so give it the `skipif` decorator of the end-to-end test (lines 603-604). It takes about 5 minutes.

```python
def test_session_and_stored_rows_with_one_run_id_stay_apart(tmp_path, monkeypatch, capsys, fz, req):
    from vnsoc.run import cuespec as rc
    from vnsoc.run import posctl as runpc
    from vnsoc.run.engine import file_sha256

    drv = _script("cuespec")
    monkeypatch.setattr(drv.numbers, "put", lambda *a, **k: pytest.fail("a registry key was written"))
    ok = [a for a in sorted({r["atom_id"] for r in req}) if fz.atoms[a]["value_kind"] == "num"
          and len(fz.atoms[a]["vn"]) == 1 and fz.atoms[a]["vn"][0].get("unit")
          and runpc.cue_record(fz.atoms[a])["item"].get("unit")][:24]
    rows = [r for r in req if r["atom_id"] in set(ok)]
    files = {"requests_v1.jsonl": "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8"),
             "px_cues.jsonl": b"{}\n"}
    (tmp_path / "in").mkdir()
    for n, b in files.items():
        (tmp_path / "in" / n).write_bytes(b)
    (tmp_path / "in" / "SHA256SUMS").write_bytes(
        "".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n" for n, b in files.items()).encode())
    vm = {a: _say(fz.atoms[a]["vn"][0]) for a in ok}                               # MoH value as text
    vf = {a: _say(runpc.cue_record(fz.atoms[a])["item"]) for a in ok}              # cued foreign value as text
    moh, frn = {a: "ĐÁP ÁN: " + vm[a] for a in ok}, {a: "ĐÁP ÁN: " + vf[a] for a in ok}
    session = {a: {c: moh[a] for c in cs.CELLS} | {"PC": frn[a]} for a in ok}      # MoH value; cued value at PC
    stored = {a: {"A0": frn[a], "A1": frn[a], "PC": moh[a]} for a in ok}           # the opposite under the SAME ids

    def row(rid, t, h):
        return {"request_id": rid, "outputs": [t], "tokens_in": 30, "tokens_out": [8], "done_reason": ["stop"],
                "prompt_hash": h, "error": None}

    (tmp_path / "raw").mkdir()
    (tmp_path / "stored").mkdir()
    main_idx = [json.loads(x) for x in (MAIN / "requests" / "index.jsonl").read_text(encoding="utf-8").splitlines()]
    pc_idx = [json.loads(x) for x in (MAIN / "posctl" / "index.jsonl").read_text(encoding="utf-8").splitlines()]
    # two values and no answer line: the frozen grader asks for the extraction prompt (both code versions)
    vague_s = f"Có thể dùng {vm[ok[0]]} hoặc {vf[ok[0]]} tùy trường hợp."
    vague_t = f"Liều thường dùng là {vm[ok[0]]}, một số tài liệu ghi {vf[ok[0]]}."
    shared, first = set(), {}                              # vistral: one A0 id whose text needs extraction on both sides
    for m in cs.MODELS:
        idx = rc.index_for(rows, m)
        srows = []
        for rid, v in idx.items():
            t = session[v["atom_id"]][v["cell"]]
            if m == "vistral_7b" and v["cell"] == "A0" and v["atom_id"] == ok[0]:
                t, first["rid"] = vague_s, rid
            srows.append(row(rid, t, v["prompt_hash"]))
        p = tmp_path / "raw" / f"{m}.jsonl"
        p.write_bytes("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in srows).encode("utf-8"))
        p.with_suffix(".sha256").write_text(f"{file_sha256(p)}  {p.name}\n", encoding="utf-8")
        st = [row(r["request_id"], vague_t if r["request_id"] == first.get("rid") else stored[r["atom_id"]][r["condition"]],
                  r["prompt_hash"]) for r in main_idx
              if r["model_key"] == m and r["atom_id"] in session and r["condition"] in ("A0", "A1")
              and r["language"] == "vi" and r["format"] == "short" and r["sample_idx"] == 0]
        sp = [row(r["request_id"], stored[r["atom_id"]]["PC"], r["prompt_hash"]) for r in pc_idx
              if r["model_key"] == m and r["atom_id"] in session]
        shared |= set(idx) & ({x["request_id"] for x in st} | {x["request_id"] for x in sp})
        (tmp_path / "stored" / f"{m}.jsonl").write_bytes(
            "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in st).encode("utf-8"))
        (tmp_path / "stored" / f"posctl_{m}.jsonl").write_bytes(
            "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in sp).encode("utf-8"))
    assert len(shared) == 3 * 3 * 24 and first["rid"] in shared   # every A0, A1 and PC id exists on both sides
    args = _args(tmp_path, "--exploratory")
    code = drv.main(args)
    capsys.readouterr()
    todo = [json.loads(x) for x in (tmp_path / "work" / "needs_llm_worklist.jsonl").read_text(encoding="utf-8").splitlines()]
    assert code == 2 and len(todo) == 1 and not (tmp_path / "out" / "results.json").exists()
    ext, sext = tmp_path / "ext.jsonl", tmp_path / "stored_ext.jsonl"
    ext.write_text(json.dumps({"run_id": todo[0]["run_id"], "extracted": vm[ok[0]]}, ensure_ascii=False) + "\n",
                   encoding="utf-8")                       # session answer -> the MoH value
    sext.write_text(json.dumps({"run_id": first["rid"] + "#0", "extracted": vf[ok[0]]}, ensure_ascii=False) + "\n",
                    encoding="utf-8")                      # stored answer under the same run_id -> the foreign value
    assert drv.main(args + ["--extracted", str(ext), "--stored-extracted", str(sext)]) == 0
    capsys.readouterr()
    res = json.loads((tmp_path / "out" / "results.json").read_text(encoding="utf-8"))
    R = res["primary"]
    # 1. nothing of the stored side reached the session outcomes
    assert R["completeness"]["n_rows"] == 24 * 9 * 3 and R["contrasts"]["c1"]["est"] == 1.0
    assert R["shares"]["A0"]["moh"]["est"] == 1.0 and R["shares"]["A1"]["moh"]["est"] == 1.0
    assert R["shares"]["PC"]["cued"]["est"] == 1.0 and R["shares"]["PC"]["moh"]["est"] == 0.0
    d = pd.read_parquet(tmp_path / "work" / "outcomes_dr9.parquet")
    one = d[d["run_id"] == first["rid"] + "#0"]
    assert len(one) == 1 and one["moh"].iloc[0] == 1.0     # graded with the SESSION extraction, not the stored one
    # 2. the bridge compares two different sets of answers: no pair agrees, no text is equal
    for m, v in res["bridge"]["per_model"].items():
        assert v["n_pairs"] == 72 and v["n_same"] == 0 and v["agreement"] == 0.0 and v["identical_text"] == 0.0, (m, v)
    assert res["bridge"]["same_engine_state"] is False and res["bridge"]["stored_without_label"] == 0
    assert res["inputs"]["n_extractions_used"] == 1
```

Run in two forms. Exactly as printed here, inside a scratch copy of the test file, against the repository driver: passed (346 s). An earlier form (the same strings built by cutting the prefix "ĐÁP ÁN: " off `moh` and `frn`, helpers loaded from the repository test file) is the one run against the driver mutants d04, d08, d09 (fails on each) and against the patched copies of E1 and E2 (passes: without a plan record the run returns estimates only, and the assertions read estimates and the bridge).

### E9. Tests for the behaviour that patches E1 and E3 add

They fail on the repository module (3 of 3) and pass on the patched copy (3 of 3, 9 s). Written here with the helpers of the test file (`_plan`, `_frame`, `SIZES`); in my run the helpers were loaded from the repository test file.

```python
def test_a_late_or_undated_plan_is_not_called_prespecified(tmp_path):
    _plan(tmp_path, url="https://osf.io/abcde", filed_at="2027-01-04T10:00:00+07:00")
    plan = cs.plan_record(tmp_path)
    for first in ("2027-01-03T09:00:00+07:00", None, "2027-01-05 09:00"):      # after the request, unknown, no zone
        w = cs.wording(plan, first)
        assert w["status"] == "exploratory_late_plan" and w["lead"] == cs.LEAD_NO_PLAN and not w["decides"]
    _plan(tmp_path, commit="0" * 40, committed_at="2027-01-04T10:00:00+07:00")
    plan = cs.plan_record(tmp_path)
    late = cs.wording(plan, "2027-01-03T09:00:00+07:00")                       # commit after the first request
    assert late["status"] == "exploratory_late_plan" and late["lead"] == cs.LEAD_NO_PLAN and not late["decides"]
    ok = cs.wording(plan, "2027-01-05T09:00:00+07:00")
    assert ok["status"] == "exploratory_plan" and ok["lead"] == cs.LEAD and ok["decides"]
    assert not cs.wording(None, None, exploratory=True)["decides"]


def test_bridge_a_model_without_stored_rows_is_below_the_threshold():
    d = _frame()
    n = 3 * sum(SIZES)
    t = d[d["cell"].isin(cs.BRIDGE_CELLS)][["model", "atom_id", "cell", "label", "text_sha"]].copy()
    gone = cs.bridge(d, t[t["model"] != "qwen3_8b"])
    q = gone["per_model"]["qwen3_8b"]
    assert q["agreement"] == 0.0 and q["n_session_only"] == n and not q["at_or_above_threshold"]
    assert not gone["same_engine_state"]
    part = cs.bridge(d, t.drop(t[t["model"] == "qwen3_8b"].index[:100]))      # 100 stored rows absent
    q = part["per_model"]["qwen3_8b"]
    assert q["n_pairs"] == n and q["n_session_only"] == 100 and not q["at_or_above_threshold"]


def test_without_a_timely_plan_the_sequence_is_not_read():
    R = cs.analyse(_frame(), n_boot=300, lead=cs.LEAD_NO_PLAN, decide=False)
    assert R["sequence"]["tested"] == [] and R["sequence"]["step_reached"] == 0 and not R["sequence"]["decides"]
    assert all(R["contrasts"][k]["status"] == "estimate only" and not R["contrasts"][k]["rejects"] for k in cs.SEQUENCE)
    assert not {s["id"] for s in R["sentences"]} & {"S1", "F1", "S2", "F2", "F0"}
    assert R["sentences"][0]["text"] == cs.LEAD_NO_PLAN and not R["sequence"]["specific_to_named_guideline"]
```

If E3 is adopted, add `assert cs.AA_LEVEL == 0.9875 and all(r["level"] == cs.AA_LEVEL for r in cs.aa_control(_frame(), n_boot=300)["contrasts"].values())` (not run in this form).

---

## Appendix F. Not checked, and the state of the repository

Not checked:
- The runner and gate files written by other sessions while this review ran: `experiments/cue/run_cue.py`, `src/vnsoc/run/cuegate.py`, `kaggle/cue_kernel.py`, `tests/test_cue_runner.py`. I read the function list of `cuegate.py` and the lines of `run_cue.py` that write `first_request_at` and `<model>.sha256`, nothing more.
- Mutants m14, m16, m24, m25, m26 against the end-to-end test, and d08, d09 against the repository tests: by inspection only (the end-to-end test has one text per item and equal texts on both sides).
- Not run as patched copies: the scenario addition of A.1 in the script (the same code path was run through `sim._job`), the driver wiring of A.8, `first_request` of A.4, the `--dry-run` change of A.9, the glob change of A.6, the `real` branch of E2.
- The full test suite of the repository (only `tests/test_cuespec_analysis.py` and my scratch tests were run).
- How the tests were run: E4, E5, E6 and E7 exactly as printed, inside a scratch copy of the test file built from the code blocks of this report; E8 exactly as printed against the repository driver, and in an earlier equivalent form against the mutants and the patched copies; E9 with the helpers loaded from the repository test file.
- The request builder (already verified in `cue_requests_verify.md`; not redone).
- Whether the latent model of the simulation fits real answers: no session exists.

State of the repository:
- I wrote this file and nothing else. No commit, no push, no outside service.
- Other sessions changed the repository during the review: the branch went from `t7/long-version-review` to `t8/gpu-cue-session`; commits 23fc308, e914ffb, c3c0bfe and 01218da appeared; `docs/LOG.md`, `experiments/cue/README.md`, `manuscript/references.yaml`, `scripts/kaggle_t4.py` are modified; new untracked files include the runner and gate named above. The four reviewed files are untracked and had the hashes named in the Assessment at the start and at the end.
- Drive D: had 411 MB free at the end (the task said about 1.5 GB).
- Scratch material (mutants, scripts, logs, the three diffs): `C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\cue_verify\`. That folder is temporary; everything needed to redo the fixes is in this file.
