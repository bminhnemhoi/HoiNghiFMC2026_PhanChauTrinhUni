An AI agent (Claude Fable 5.2, refuter "refute_analysis") wrote this report on 25 December 2026. No person has checked it.

# Cue session, final check: attempt to refute the findings AN-1 to AN-13 of the reviewer "analysis"

Reviewed report: `review/method_upgrade_2026-12-23/cue_final/analysis.md`. My task was to try to refute each finding by opening the files and rebuilding the evidence myself.

Nothing was sent to a model or to an outside service. No file of the repository was changed; this report is the only file I created in it. No git command that writes was run. The folders with blinded answers were not opened. Scratch folder (scripts, logs): `C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\cuefinal\refute_analysis\`.

## Result in short

- All 13 findings hold: none is refuted. The facts of each one reproduced, or (for the runs I could not afford) follow from the test assertions that I read line by line.
- I rate AN-1 lower than the reviewer: minor, not blocker. The behaviour is real, but it is what spec sections 7.3, 8 and 9 and plan sections 5.3, 6 and 8 say in so many words, no result or decision is wrong and no sentence is false. It is a choice about the plan text for the author. Under the wording of the reviewer's own brief ("a sentence that reports an estimate from a session whose control failed") the fact pattern is met; the two ratings differ only in that.
- AN-2 (sentence F1 states that there was no rise) is the one finding that needs a change of a fixed sentence before the plan is filed. I keep it at major.
- AN-3 to AN-7 are gaps in the tests. In every case the code is right as it stands today (read line by line). I keep them at major because the brief counts a test that cannot fail as major, and because AN-2 and AN-11 ask for edits of exactly the code these tests do not pin.
- I found no new defect. Two notes are at the end.

## What I ran and how

1. **Own synthetic sessions** (`states.py`, `an2.py`, `frame_fn.py`): my own frame builder (22 guidelines, 104 items, one family across two guidelines), the repository module and the repository driver loaded read-only. Used for AN-1, AN-2, AN-10, AN-11, AN-12.
2. **Own mutant harness** (`inproc.py`, `rplug.py`): the source of the module or of the driver is read from the repository, edited in memory and compiled under its original path; no copy is written and a cached `.pyc` cannot be used. The test module is loaded anew for every mutant. I took the exact replacement texts of the mutants from the reviewer's `mk_mutants.py` so that I test the same change; the loading mechanism is mine. Each run records whether the tests were bound to the edited module (true in every run below).
   Controls of the harness:
   - module, unedited, 62 tests of the file (everything except the three end-to-end tests, the design-simulation tests and the test of the real folders): 62 passed;
   - module with `EX_AGAINST["ex_a0"] = "A1"`, `-k constants_mirror`: 1 failed (twice: in its own process and in the multi-mutant process), and the unedited module directly afterwards in the same process: 1 passed;
   - driver with the key `cue.status` renamed, `-k driver_keys_cover`: 1 failed (`assert 'cue.status' in ...`).
3. **Tie count** (`ties.py`) for AN-9.
4. **Reading**: every assertion of the tests named in AN-3, AN-4, AN-7 and AN-8, the driver lines named in the findings, `src/vnsoc/grade_dr9.py` (what grader 1.4.0 changes), spec sections 7 to 12, plan sections 5 to 12.
5. **Sentence comparison** (`plan_sent.py`): the 19 sentence strings of the module (parsed from the source) are in the spec and in the plan word for word today.

Mutant runs of mine (all in `logs/inproc.jsonl`):

| Mutant | Change | Tests selected | Result |
| --- | --- | --- | --- |
| s05 | the entry with id F0 carries the text of F1 | `failed_duplicate or fixed_sentences` (5 tests) | 5 passed: survived |
| c01 | family key joined with the guideline key | `estimate_equals` (2 tests) | 2 passed: survived |
| z03 | `novalue` left out of the A/A pass rule | `duplicate_control_level or failed_duplicate or small_duplicate or identical_duplicate` (5 tests) | 5 passed: survived |
| c02 | cell shares with guideline clusters | `cell_shares` (1 test) | 1 passed: survived |
| e05 | cell shares with seed + 1 | `cell_shares` (1 test) | 1 passed: survived |
| e06 | moh(MD) - moh(A1) computed against A0 | `contrast_table or constants_mirror` (2 tests) | 2 passed: survived |
| e07 | GI - A0 computed as GI - A1 | `contrast_table or constants_mirror` (2 tests) | 2 passed: survived |

Not rerun by me, for lack of compute (see the last section): d05, d06, d07, z01, r02, s02 and the seven driver mutants of AN-7. For these my verdict rests on reading the assertions; each section says so.

## AN-1. After a failed control the fixed sentences still report estimates

**Verdict: CONFIRMED as a description of what the code and the texts do. Rating after check: minor (the reviewer: blocker).**

What I ran: `states.py`, OSF record dated before the first request, A0b shifted in four guidelines, three-condition rule and A/A level of the config (true, 0.9875).
What I saw: `status prespecified`, `aa passed False`, `step 0`, `tested []`, sentences `LEAD, F0, N, EX`. `keys_from` of the repository driver on that result: `cue.c1.decision = estimate only`, `cue.c1.p_gl = not tested`, `cue.c1.est = 0,574`, `cue.c1.ci = 0,506–0,635`, `cue.c1.ci.gl = 0,503–0,654`, `cue.c2.est = 0,535`, `cue.c2.ci = 0,467–0,596`, `cue.c2v.est = 0,514`, `cue.c2v.ci = 0,447–0,581`, `cue.sequence.sentences = LEAD, F0, N, EX`. The driver refuses `--put` only when the wording state does not decide (`scripts/analysis/cuespec.py:609`), so these keys can be written in this state.
Positive control failed (`an2.py`, see AN-2): sentences `LEAD, F1, N, EX`; C2 `not tested`, P not computed; sentence N would print C2v 0.451 with the interval 0.276 to 0.618.

Why I do not rate it a blocker. Code, spec and plan agree, and the texts say it openly: step 0 "C1, C2, C2g are 'estimate only'", F0 itself "this session's contrasts are reported as estimates only", N "added in every state", EX "always". No estimate is wrong, no decision is taken, no P value is computed, and no sentence is false in that state. Spec 12.2 point 3 already hands the consequence of a failed A/A control to the author. One detail of the reviewer's claim is weaker than stated: S1 could not be filled meaningfully after F0, because its key `cue.c1.p_gl` holds the text "not tested"; S2 has no P placeholder and could be filled, but only by printing a sentence that `cue.sequence.sentences` does not list.
What remains real: after F0 or F1, sentence N prints a 95% interval for C2v, a version of a contrast that the sequence did not test, and a reader can take an interval that excludes zero for a test.

Smallest correct fix: one sentence in spec section 9 and plan section 8, for example "After F0 or F1, N and EX are descriptive; the interval in N is not read as a test of C2." The author decides whether to go further.
On the reviewer's two options: option (a) (print neither N nor EX after F0 and write no contrast key) contradicts the second half of F0 as fixed ("are reported as estimates only"), so F0 would have to be reworded as well, and it changes tests that require the contrast keys. Option (b) (drop `.ci` keys whenever C2 was not tested) breaks `test_driver_keys_cover_every_placeholder_of_the_fixed_sentences`, which requires `cue.c1.ci` and `cue.px_a0.ci` in a state without a test. Both are possible but neither is small.

## AN-2. F1 says "did not raise" where the result is only that the rule was not met

**Verdict: CONFIRMED. Rating after check: major.**

What I ran: `an2.py`: one guideline of 30 items with cued at A0 in about half of the pairs and never at PC, 21 guidelines of 2 items with cued at PC and never at A0; `cs.analyse(..., require_gl=True)` and `require_gl=False`.
What I saw, three conditions: C1 estimate 0.4259, family interval 0.1802 to 0.6621, P 4.77e-07 over 22 guidelines, guideline interval -0.7462 to 1.5981, parts `sign_flip True, family True, guideline False`, status `does not reject`, sentences `LEAD, F1, N, EX`, and the text of F1 as quoted by the reviewer. Two conditions on the same frame: `rejects`, sentences `LEAD, S1, S2, N, EX`. So the same data print "did not raise" under one option of decision A and "raised" under the other.
The power numbers the reviewer cites are in the spec table: three-condition rule, true differences 0.03 and 0.05, lowest 0.032 (`power.plain.d20.gl03.e03`), highest 0.741 (`power.plain.d10.gl00.e05`).
F2 is worded "was not shown ... did not meet the decision rule" (module line 148), so the two failure sentences are not worded alike.

Smallest correct fix: the reviewer's wording, in the module (`F1`), spec section 9 and plan section 8. One correction to the fix note: the test compares the module with the spec only (`tests/test_cuespec_analysis.py:190-192`); nothing compares the plan text with the module (finding P4 of the reviewer "plan"). The plan line must be changed by hand and checked by eye, or by `plan_sent.py` in my scratch folder.

## AN-3. No test checks that a sentence id carries its own text

**Verdict: CONFIRMED. Rating after check: major (test gap; `sentences()` is right as read, lines 652-669).**

What I ran: mutant s05 with `-k "failed_duplicate or fixed_sentences"`: 5 passed (both parameters of `test_failed_duplicate_control_means_estimates_only`, the two `fixed_sentences` tests and `test_driver_keys_cover_...`).
What I read: the only places where the text of a returned sentence is compared are line 593 (F2), lines 612, 1032, 1413, 1658 and 1704 (the first sentence) and line 617 (EX). The texts of S1, S2, F1, F0 and N of a run are compared nowhere; lines 158-191 compare the constants with the spec.
The gap matters now because AN-2 and AN-11 change sentence constants before filing.

Smallest correct fix: the reviewer's (compare `{s["id"]: s["text"]}` with the constants in the sequence tests). It breaks nothing.

## AN-4. The values of most registry keys are not checked

**Verdict: CONFIRMED by reading every assertion that touches these keys; the three mutants were not rerun by me. Rating after check: major.**

What I ran: only the control (driver with `cue.status` renamed: `test_driver_keys_cover_...` fails), which shows that my harness reaches the driver.
What I read: a search of the test file for `ci.gl`, `.noerr` and the per-model contrast keys gives lines 979 (the note of `cue.aa.cued.ci.noerr`), 1001-1006 (the keys exist), 1021 (`cue.c2.p_gl.noerr` is the text "not tested") and 1012 (a key that must not exist). No assertion reads a value of `cue.<contrast>.ci.gl`, of a `.noerr` contrast key or of `cue.<contrast>.est.<model>`. The end-to-end tests read printed lines of `cue.c1.est`, `cue.c1.decision`, `cue.c1.p_gl`, `cue.status`, `cue.px.n_multi_group` and `cue.cutoff.*` only (lines 1405-1430, 1660-1665, 1704).
Why d06 cannot be caught at line 979 or 1021 either: with the primary contrasts written under `.noerr`, the note carries the same A/A level, and `c2` of the primary analysis is also untested when the gate fails.
The driver lines themselves are right as read (448, 489, 495).

Smallest correct fix: the reviewer's. `Keys.ci` stores `[round(lo), round(hi)]` as the value, so the comparison is direct.

## AN-5. The family cluster is tested only where families lie inside one guideline; the interval of the cell shares is not tested

**Verdict: CONFIRMED. Rating after check: major.**

What I ran: c01 with `-k estimate_equals`: 2 passed. c02 and e05 with `-k cell_shares`: 1 passed each.
What I read: `_frame` names families `f{g}-{i//2}` (line 63), so every family lies in one guideline and the changed key gives the same clusters in the same order; the other frames of the file (lines 679, 705, 2004) do not go through `contrast`. `test_cell_shares_weight_models_equally` asserts `lo < est < hi` and nothing else about the interval (line 493).
The count "9 families across guidelines, 242 items, 191 families, 23 guidelines" I read from `results/cue/design_sim.json` (`structure`); I did not recompute it from the frozen atoms.
`cuespec.py:514` is right as read (`cf.cluster_key(p, "family")`).

Smallest correct fix: a new test with its own small frame in which one family holds items of two guidelines, asserting `n_clusters` and the limits against `cf.cluster_interval` on sums keyed by the family alone; and in the cell-share test the limits against `cf.cluster_interval` with `cf.BOOT_SEED`. The reviewer's wording "give `_frame` one family with items of two guidelines" would change the frame of almost every test of the file (for example the count at line 417); use an optional argument or a separate frame.

## AN-6. The tests pass when the A/A control reads three of its four outcomes

**Verdict: CONFIRMED (z03 rerun; z01 not rerun). Rating after check: major.**

What I ran: z03 (`novalue` left out) with the reviewer's selection: 5 passed.
What I read: in `_frame` `foreign` is `float(cued)` (line 65) and the tests that change A0b change `cued` and `foreign` together and set `moh` and `novalue` to 0 (lines 370-371, 636-637); the assertions name `cued` only (lines 380, 623). No test moves one outcome alone.
`cuespec.py:566` is right as read.

Smallest correct fix: the reviewer's (one parametrized test over the four outcomes; one single-family call that must fail).

## AN-7. No driver test tells grader 1.4.0 from 1.3.5, nor pins the driver's seed, alpha or bridge threshold

**Verdict: CONFIRMED by reading, as the reviewer did; no mutant was run by me either. Rating after check: major.**

What I read:
- `src/vnsoc/grade_dr9.py` lines 1-56: grader 1.4.0 is grader 1.3.5 with exactly two changes: an answer line WITHOUT a value that abstains in the words "not stated in the source", and the handling of a citation line (SOURCE / NGUỒN). Every hand-written answer of the three end-to-end tests is "ĐÁP ÁN: value unit", or one of three sentences without an answer line and without a citation line (lines 1375-1376, 1446, 1488, 1501-1502, 1604-1605). Neither change can touch such an answer, so the two outcome frames are equal in these tests and a driver that swaps them (d01, d02, d08x, g04) gives the same results. This is stronger than the reviewer's argument from line 1416.
- `res["graders"]` is built from the constant `GRADERS` (driver line 682), whatever frame was analysed.
- A search of the test file for `boot_seed`, `alpha_one_sided` and `bridge_g135` finds lines 128 and 2251 (the config and the design simulation) and line 954 (where a helper builds the key); no driver result is asserted on them.
- In the only end-to-end test that tests a contrast (line 1563), 8 guidelines all have the difference 1, so P is 1/256 at alpha 0.025 and at 0.05, and every interval is a point: neither alpha nor the seed can show.
- In the driver tests bridge agreement is 1.0 (line 1414) or 0.0 (line 1552), or the bridge is skipped: a threshold of 0.5 gives the same answers as 0.90. (The tests of `cs.bridge` itself, lines 718-762, do use values near the threshold, but they call the function with its default and not through the driver.)
The driver lines are right as read (666, 669, 673-678): primary is `dr9` (1.4.0), the seed and alpha come from the config, the threshold from `controls.bridge.min_label_agreement`.

Smallest correct fix: the reviewer's. For the answer that the two graders label differently, an answer line without a value in the wording of change 1 (for example "ĐÁP ÁN: không được nêu trong tài liệu") is label 6 under 1.4.0 only.

## AN-8. Four smaller surviving mutants

**Verdict: CONFIRMED (e06, e07 rerun on the two table tests; r02 and s02 by reading). Rating after check: minor.**

What I ran: e06 and e07 with `-k "contrast_table or constants_mirror"`: 2 passed each.
What I read: `md_a1.moh` and `gi_a0.*` appear in the tests as names only (lines 147-148, 1004). `md_a0.moh` is pinned through `e3m` (line 443), `md_a1.moh` is not.
r02, one addition: lines 1689-1690 of the third end-to-end test do assert `require_guideline_interval` of the `noerr` contrasts, but only for the option that the config does NOT hold. With the config as it stands (`true`) the other option is `false`, which is what the mutant writes, so the mutant passes. If the author chooses option A2, the same line would catch it. The gap exists for the configured option.
s02: the only assertion about N is the equivalence at line 551; it cannot tell `>` from `>=` unless the two shares are exactly equal. Not rerun.

Smallest correct fix: the reviewer's.

## AN-9. The tie rule of the registered interval is mostly not in effect

**Verdict: CONFIRMED. Rating after check: minor.**

What I ran: `ties.py`, my own complete synthetic session (104 items, 58 families, 22 guidelines), 10,000 resamples with seed 20261001. For each contrast I counted the resamples that equal the estimate (a) exactly, by integer cross-multiplication, (b) with the module's sums (weights 1/(3 n_m)), (c) with integer sums.
What I saw:

| Contrast, cluster | Exact ties | Counted with the module's sums | With integer sums | Limits, module against integer sums |
| --- | --- | --- | --- | --- |
| c1, family | 62 | 4 | 62 | lower 0.509615 / 0.510000, upper 0.635341 / 0.636054 |
| c1, guideline | 7 | 2 | 7 | upper 0.651376 / 0.651515 |
| c2g, family | 55 | 3 | 55 | equal to 6 decimals |
| px_a0, family | 196 | 63 | 196 | upper 0.063492 / 0.063973 |
| gi_a0.moh, family | 156 | 46 | 156 | equal to 6 decimals |

No decision differed. The differences are in the fourth decimal, as the reviewer says.

Smallest correct fix: the second option, one sentence in the plan (limits are those of the pinned environment and can differ in the third or fourth decimal elsewhere). The first option (other weights) is not small: `sim_replicate` goes through `estimate` and `model_weights`, so the stored design simulation (2,898 s on 4 workers) would no longer be the simulation of the code that is filed and would have to be run again, and `test_estimate_equals_an_independent_computation` compares the limits with its own 1/(3 n_m) sums at 1e-12.

## AN-10. Plan section 7 describes an analysis of fewer than three models; the code has no such state

**Verdict: CONFIRMED. Rating after check: minor.**

What I ran: `cs.analyse` on a frame of two models: with the default models `NotReady`; with `models=[two], decide=True` the sentences `LEAD, S1, S2, N, EX`, with "three models" in S2 and in EX.
What I read: the driver takes the models from the config (line 590) and has no switch; under a record a missing output file and a changed config hash are both NOT READY.
The plan calls this case a deviation (sections 7 and 10) and does not say that the code can do it; what it promises about the labels ("every output is labelled exploratory and is an estimate only") is not what the code would print without a change. It overlaps finding P5 of the reviewer "plan".

Smallest correct fix: the reviewer's second option, one sentence in plan section 7 (such an analysis needs a code change that is recorded as a deviation). A new driver switch is an untested code path added just before filing.

## AN-11. An OSF record run with `--exploratory` is described as a commit

**Verdict: CONFIRMED. Rating after check: minor.**

What I ran: `cs.wording(OSF record of 4 January, first request 5 January, exploratory=True)`.
What I saw: `exploratory_plan | run with --exploratory | The C1 to C2 sequence is reported as exploratory, with a plan fixed in a dated public commit.`
The sentence goes to `results.json` (`wording.text`); the registry key `cue.status` holds the state name and its note the reason, which are right.

Smallest correct fix: the reviewer's neutral wording, in `STATUS_TEXT`, the spec table of section 9 and the plan table of section 8 together.

## AN-12. In the two states without `--put`, N and EX hold placeholders that no key fills

**Verdict: CONFIRMED. Rating after check: minor.**

What I ran: `cs.analyse` under a late record and under no record.
What I saw: both give `LEAD` (the text of LEAD_NO_PLAN), `N`, `EX`, with 10 placeholders in N and EX. The driver refuses `--put` in both states (line 609).

Smallest correct fix: the text option (spec section 9 and plan section 8 say that in these two states no sentence of the session is printed in the paper). I advise against the other option (allow `--put` under another prefix): it loosens a gate that earlier audits asked for and that `test_driver_refuses_without_a_plan_record` pins.

## AN-13. A rerun overwrites the results file; only the last reason is kept

**Verdict: CONFIRMED by reading. Rating after check: minor.**

What I read: `final.write_bytes(...)` (line 689) replaces `results.json`; `"rerun": a.rerun` (line 682) is one string; `--rerun` takes one value (line 795). Plan line 350 says "the reason is kept in the results file and reported", which is true for the last run only. `results/cue/results.json` is not git-ignored, so a commit between two runs would keep the first result, but nothing asks for one.

Smallest correct fix: the reviewer's (keep the earlier file under a dated name and a list of reasons and times).

## New findings

None.

Two notes that are not findings:
- AN-2, fix note: "the test compares the three" is not right; a test compares the module with the spec, none compares the plan. The gap is finding P4 of the reviewer "plan". Today the 19 sentence strings of the module are in both texts word for word (`plan_sent.py`).
- The guideline-cluster interval of the registered rule can lie outside the range of a difference of two shares (-0.746 to 1.598 in my AN-2 frame; the jackknife-t part with 22 clusters). `cue.<contrast>.ci.gl` would print such limits. This is a property of the interval rule registered for the main study, not a defect of this unit.

## What I did not check

- Mutants d05, d06, d07, z01, r02, s02 and the seven driver mutants of AN-7 were not rerun. The verdicts on AN-4 and AN-7, and on the r02 and s02 parts of AN-8, rest on reading the assertions.
- The widened selections I had planned (each surviving mutant against every test that reads the changed line) were not run. For s05, c01, z03, c02, e05, e06 and e07 the survival is shown for the tests in the table above and argued by reading for the rest of the file.
- The closing control of the last mutant batch (the module change that must fail) was not run; each run of that batch records that the tests were bound to the edited module.
- The whole test file was not run. The three end-to-end tests, the design-simulation tests and the test of the real folders were not run by me in any form.
- The cluster counts of the real items were read from `results/cue/design_sim.json`, not recomputed.
- The reviewer's own recomputation (section 2 of the reviewed report) and the reviewer's key list (section 5) were not repeated.
- Earlier reports: I searched them for one phrase only (whether the plan-text comparison gap was already listed); I did not read them.

## To disclose

- Compute: about 35 to 40 minutes of process time, more than the 25 minutes asked. The unedited control over 62 tests alone took 15 minutes 22 seconds on the shared machine (887 s of test time), and one driver test later took 165 s. I stopped the mutant runs when this became clear; that is why the list above is long.
- One command (a script that failed at once, followed by `cat`) did not return within the tool's 300 s limit and was moved to the background by the tool; it ended by itself.
- I listed the reviewer's scratch folder and read three scripts in it (`mutplug.py`, `mk_mutants.py`, `run_mutants.py`) to take the exact texts of the mutants. I ran none of them.
