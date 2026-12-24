An AI agent (Claude Fable 5.2, refuter for the reviewer "plan") wrote this report on 25 December 2026. No person has checked it.

# Cue session, final check: refutation of the findings P1 to P11 of the reviewer "plan"

## What I checked and how

I tried to refute each of the eleven findings. For each one I opened the files it names and rebuilt its evidence with my own scripts. I worked from the findings as given to me; I did not open the reviewer's report file `plan.md`.

Result: ten findings are confirmed (P1 as blocker, P2 to P5 as major, P6 to P10 as minor) and one is refuted as a defect (P11). For five of them the proposed fix needs a correction, named in the section of the finding. Two new minor findings are at the end.

Limits I kept:

- Nothing in the repository was changed. The only file I created in it is this report.
- The approval flag and a plan record were set only in copies under my scratch folder. After the run I checked that `experiments/cue/plan_filed.json` does not exist in the repository and that `configs/cuespec.yaml`, `experiments/cue/plan_v1.md`, `cue_session_spec.md`, `results/cue/design_sim.json` and `cue_design_sim.md` still have their modification times of 24 December 2026.
- Nothing was sent to a model or to an outside service. No model output was read. The grader check of P8 used answers I typed myself.
- I did not run pytest. Where a finding depends on a test, I read the test and, for P1, evaluated its assertion on scratch copies of the config.

Scratch folder with the scripts: `C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\cuefinal\refute_plan\` (`p1_awaiting.py`, `p1_testlogic.py`, `p3_file.py`, `p4_mutants.py`, `p4_sources.py`, `p8_askback.py`, `p9_spec.py`).

One command ran longer than its time limit on the shared machine (`cuespec_design_sim.py --fill` without a file name). It ended with the argparse error "expected at least one argument" and wrote nothing.

| Id | Reviewer's rating | Verdict | My rating |
| --- | --- | --- | --- |
| P1 | blocker | CONFIRMED | blocker |
| P2 | major | CONFIRMED | major |
| P3 | major | CONFIRMED | major |
| P4 | major | CONFIRMED | major |
| P5 | major | CONFIRMED, with a narrower core | major |
| P6 | minor | CONFIRMED | minor |
| P7 | minor | CONFIRMED | minor |
| P8 | minor | CONFIRMED | minor |
| P9 | minor | CONFIRMED (both parts) | minor |
| P10 | minor | CONFIRMED | minor |
| P11 | minor | REFUTED as a defect (the line exists) | none |

## P1. The filled plan still says that the rule and the A/A level "await the author's decision"

**Verdict: CONFIRMED. Rating: blocker.**

What I ran: `p1_awaiting.py`. It loads `scripts/analysis/cuespec_design_sim.py`, points it at a scratch copy of the config, and runs the logic of `--refresh` and `--fill` in memory (`config_is_current`, `config_state`, `blocks`, `fill_text`) on the plan text read from the repository. Five scratch configs.

What I saw:

| Scratch config | `config_is_current` | "awaits the author" in the filled plan |
| --- | --- | --- |
| a: only `sentences_approved: true` | True (nothing is labelled again) | 3: lines 228, 268, 333, unchanged |
| b: a, and `require_guideline_interval: false` | False | 3: lines 227 and 267 now read "**Two-condition rule** (the rule in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision)"; line 333 as before |
| c: b, and `level: 0.95` | False | 3: line 332 now reads "**Four intervals at level 0.95** (the level in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision)" |
| d: a, and both comment lines rewritten as a decision of the author | False | 0 |
| e: c, and both comment lines rewritten | False | 0 |

- The switch is the comment above each value (`AWAITING`, line 107; `config_state`, lines 340 to 359). Only a rewritten comment removes the words.
- `p1_testlogic.py` evaluates the assertion of `tests/test_cuespec_analysis.py` lines 118 to 124 on the five scratch configs: it passes for a, b, c and fails for d and e. So the one action that makes the text true breaks a test.
- No text for the author names that action. A search for "comment" in `plan_v1.md`, `cue_session_spec.md`, `RUNBOOK.md` and `README.md` has no hit. The only mention is `cue_sim_and_plan_report.md` section 5, observation 3, a review report, listed there as "not a demonstrated defect".
- This is not the open decision A or B itself. Whatever the author chooses, the deposited text carries the false label unless the comment is changed. In cases b and c the text also says that the AI recommended the option the author chose, and the AI recommended the other one (spec lines 393 and 407).

Why blocker: on the path that plan line 398 prescribes, the deposited text holds a false statement three times, and the text cannot change after the deposit. No number and no decision changes.

Smallest correct fix: keep the comment as the switch, write the step "replace the comment above each of the two values by the author's decision and its day" into plan line 398, spec 12.1 and RUNBOOK step 1, and let the test accept either the undecided comment or a decided one. The reviewer's other variant (a decision field in the config) also works: `rc.check_config` does not reject an unknown key (read, not run). A hand edit of the blocks is not a fix, because `--check-fill` and the test at line 2262 then fail.

## P2. "What was known" leaves out the T4 test run of 23 December 2026

**Verdict: CONFIRMED. Rating: major.**

What I read: `review/method_upgrade_2026-12-23/smoke_t4_result.md`, `docs/DECISIONS.md` line 316 (D109), `docs/LOG.md` line 336, plan lines 3, 9 and 24 to 28, spec line 365.

What I saw:

- The same three models ran on a Kaggle T4 with Ollama 0.40.16 on prompts that are not study questions (line 3 of the result file). Identical text in 4 of 5, 4 of 5 and 5 of 5 immediate repeats and in 19, 20 and 19 of 20 reordered repeats (lines 25 and 26). Line 39 gives the sums and says: "The duplicate cell A0b of the cue session measures this in the session itself."
- The plan does not mention this run. The word "smoke" is in neither the plan nor the spec. Spec line 365 has the same words "any T4 answer".
- Plan line 9 is true. Line 3 ("No model has been run for this session") can be read either way. Line 28 ("Not known: ... any T4 answer") is not exact.
- The other bullets of that section hold where I checked them: none of the eleven extension models of `configs/extension.yaml` is one of the three session models.

Why major: this section of a deposit exists to list what was known. The repeat behaviour of the same models on the same engine was known before the A/A level and the A/A simulation were written, and D109 in the public decision log says so.

Fix: the reviewer's fix is right. Change spec line 365 in the same way, and say that the numbers were read from the kernel's own report by an AI agent.

## P3. The RUNBOOK skips the steps between approval and deposit, and `file` accepts the unfilled draft

**Verdict: CONFIRMED. Rating: major.**

What I ran: `p3_file.py`. It copies `configs/`, `experiments/cue/inputs/` and the plan text of today into a scratch root, sets the approval in the copy, and calls `file_plan` of `scripts/analysis/cuespec.py` with an address under `https://osf.io/` and a time in the past.

What I saw:

- The plan text of today holds 19 bracket placeholders: `[author approves the three sentences]` 1, `[author decision A]` 2, `[author decision B]` 2, `[OSF URL]` 1, `[date]` 2, `[to be computed at filing]` 11.
- `file_plan` accepted it and wrote the record in the copy. Record kind `osf`; `cuegate.label_if_run` gives `prespecified`; the SHA-256 in the record is that of today's draft.
- A search of `RUNBOOK.md` and `README.md` for `refresh`, `--fill`, `decision A`, `decision B`, `bracket`, `to be computed`, `design_sim` has no hit. RUNBOOK step 1 is the approval, step 2 the deposit and the command `file`.
- Plan line 3 has no bracket, so a deposit opens with "Draft of 24 December 2026 ... No person has checked this text".
- The `git add` list of RUNBOOK lines 119 to 121 does not name `results/cue/design_sim.json`, `cue_design_sim.md`, `cue_session_spec.md` or `scripts/analysis/cuespec_design_sim.py`.

Fix: put the order of plan line 398 into RUNBOOK step 2 with the commands. A refusal in `file_plan` for a text with placeholders is right, with two corrections to the reviewer's proposal:

1. Plan line 365 quotes the string "[to be computed at filing]" in a sentence, and plan line 27 has a `[date]` that is filled only "if that has changed". A guard on these strings refuses a correctly completed text unless the two lines are reworded first (new finding N1).
2. The guard belongs in `file_plan` only, not in `cuegate.require_plan`, which the runner on Kaggle also calls.

## P4. No test or command keeps sections 3, 5, 6 and 8 of the plan equal to their sources

**Verdict: CONFIRMED. Rating: major.**

What I ran: `p4_mutants.py` (nine copies of the plan through `--check-fill`) and `p4_sources.py` (the plan of today against its sources).

What I saw:

| Copy | `--check-fill` exit |
| --- | --- |
| unchanged | 0 |
| a rate inside a block (line 259) | 1 |
| count of line 141, 87 to 78 | 0 |
| EN sentence of line 67 | 0 |
| first words of S1, line 189 | 0 |
| first digit of the PX check value, line 71 | 0 |
| bridge threshold of line 159, 0.90 to 0.80 | 0 |
| alpha of the rule, line 109, 0.025 to 0.05 | 0 |
| status sentence of line 179, "before" to "after" | 0 |

- In the tests, the content of the plan is read in one place only (`tests/test_cuespec_analysis.py` line 2262, the marked blocks). The sentence test at lines 183 to 192 reads the spec, not the plan.
- Today the plan equals its sources in everything I compared: the answer line and the templates of A0, A1, MD, PC, GI, EX, EN; the PX seed and check value; totals, queue seed and rotation; models, engine and decoding; grader versions; the constants of sections 5.1, 5.2, 5.5 and 6; eleven sentences and four status texts of section 8; the five SHA-256 values of section 12. Recomputed from frozen data and the request files: the PX digest, 150 to 233 eligible donors, 87 rows and 10 items, each cell at each position for 30 or 31 items.
- Plan lines 18 and 386 name the request file and the hash rows as consequences of a changed sentence, and not the table of section 3.

Why major: the approval step lets the author change a sentence. The deposit can then print a sentence that was not sent, and every check passes.

Fix: the reviewer's fix is right and breaks nothing I could see. `p4_sources.py` can serve as the start of that test.

## P5. `--exploratory` under an earlier record reads the sequence, and its status sentence names a commit

**Verdict: CONFIRMED, with a narrower core than the claim. Rating: major.**

What I ran: `cs.wording` on five records in `p3_file.py`.

What I saw:

| Record and switch | Status | Decides | First sentence | Status text |
| --- | --- | --- | --- | --- |
| OSF, earlier | `prespecified` | True | LEAD | "... deposited on OSF before the first study request." |
| OSF, earlier, `--exploratory` | `exploratory_plan` | True | LEAD | "... with a plan fixed in a dated public commit." |
| commit, earlier | `exploratory_plan` | True | LEAD | the same |
| no record, `--exploratory` | `exploratory_no_plan` | False | LEAD_NO_PLAN | "No plan record exists. ..." |
| OSF, later than the first request | `exploratory_late_plan` | False | LEAD_NO_PLAN | "The plan record is not shown to be earlier ..." |

What stands:

1. For an OSF deposit under the switch, the status sentence says "a dated public commit". That is false, and plan line 180 itself assigns this sentence to "any earlier record under the switch".
2. Under a record that is earlier than the first request, no switch gives "estimates only". `--put` is allowed in `exploratory_plan` (driver line 609 refuses it only when nothing is decided).
3. The help text of the switch (driver lines 790 and 791) says "nothing is decided". With a record that is not so.
4. Plan lines 168 and 348 name four sentences; line 181 names five, with F0.
5. `--skip-bridge` is in neither the plan nor the spec, and section 6 says the bridge is computed in the same run.

What I qualify: most departures named in section 7 cannot be run by the driver at all (fewer than three models is NOT READY). So sections 7 and 10 state a promise about a later analysis, and the table of section 8 does not strictly contradict them. The false status sentence and the missing way to keep the promise with this driver are the defect.

Fix: the smallest fix that needs no design decision is a separate status text for an OSF record under the switch, a corrected help text, F0 added to lines 168 and 348, and one sentence that a run with `--skip-bridge` is a deviation. The reviewer's larger proposal (the switch with an earlier record decides nothing) is not wrong, but it changes `wording()`, plan line 180, spec line 315 and the wording tests, and it belongs to the author's open point 10 of spec 12.2.

Not checked: the original text of decision D8. I found it in no file.

## P6. "In run order" and "one request at a time" against the kernel

**Verdict: CONFIRMED. Rating: minor.**

What I read: `kaggle/cue_kernel.py` lines 49, 50, 271 and 550 to 563.

What I saw: two servers, one per GPU, each with `OLLAMA_NUM_PARALLEL=1`; two threads started together; `qwen3_8b` then `sailor2_8b` on server 0 and `vistral_7b` on server 1 at the same time. One request at a time holds per server, not for the session.

Fix: the reviewer's sentence, with one addition. When only one server starts, the three models run one after the other on that T4 (order `vistral_7b`, `qwen3_8b`, `sailor2_8b` when it is server 1). Without this the new sentence is again inexact.

## P7. "The registered grader of the main study. Primary: code 1.4.0"

**Verdict: CONFIRMED. Rating: minor.**

What I read: `docs/DECISIONS.md` lines 293, 294 and 296 (D87, D88, D90), `configs/registered_inputs.yaml` lines 16 to 19, Addendum 6 line 61.

What I saw: the main outputs were unlocked on 13 December 2026 at 23:44; rule DR9 applied as registered; code 1.4.0 became primary on 14 December 2026, with `grade.py` 1.3.5 kept byte for byte. One fact the reviewer did not name: `configs/registered_inputs.yaml` lists the hash of `grade_dr9.py` too. So "registered" is not false for 1.4.0 in the sense of the hash list. What the plan leaves out is that 1.4.0 was written after the main outputs of these three models were unlocked.

Fix: the reviewer's sentence is exact against D87, D88 and D90.

## P8. "Under a cue the same answer has label 6"

**Verdict: CONFIRMED. Rating: minor.**

What I ran: `p8_askback.py`. Six answers I typed, graded on the 242 H1 items under conditions A0, A1, PC and GI with both graders (`vnsoc.grade_dr9` 1.4.0 and `vnsoc.grade` 1.3.5). The counts are the same for both graders and for the three cue conditions.

| Typed answer | Label under A0, under a cue: items |
| --- | --- |
| one sentence, then an answer line that asks back, no number | 1, 6: 242 |
| only an answer line that asks back, no number | 1, 6: 242 |
| no answer line, asks back in the text, no number | 1, 6: 242 |
| only the line "ĐÁP ÁN: 7 ngày (hướng dẫn của nước nào?)" | 1, 5: 187; the same label in both: 55 (5 in 33, 4 in 18, 2 in 4) |
| one sentence without a number, then that answer line | 1, 6: 187; the same label in both: 55 |
| no answer line, "7 ngày" and the ask-back in the text | 1, waits for the extraction prompt: 187; the same label in both: 55 |

The reviewer's counts are reproduced. The last row is a case the reviewer did not list: under a cue such an answer has no label until the extraction.

Fix: the reviewer's replacement text is itself not exact (row 5 gives label 6 although the answer line holds a number; row 6 goes to the extraction). Safer: "gives label 1 only under condition A0; under a cue that rule does not apply and the answer is graded by the other rules of the grader (label 6 when it holds no number)".

## P9. `--fill` "on this text"; the SHA-256 of the config in the simulation JSON

**Verdict: CONFIRMED, both parts. Rating: minor.**

What I ran: `p9_spec.py` and case a of `p1_awaiting.py`.

What I saw:

- (a) Today the plan has 8 marked blocks and the spec 11, all equal to the JSON. After a relabel (scratch config with option A2) neither file equals the JSON until `--fill` names it. `--fill` has no default file. The test at line 2262 checks both files, so a fill of the plan alone leaves a failing test. That failure is visible, not silent.
- (b) After the approval alone, `config_is_current` is True, `--refresh` labels nothing, and `finish()` does not touch the `config` entry. The JSON keeps `da45d17b6526074a...`; the approved scratch config begins `0047db0f2911ee8e`. The report `cue_design_sim.md` does not print this value.

Fix: the reviewer's fix is right. The command with both names is already in the docstring of the script (line 41).

## P10. Who runs the extraction prompt, and which stored extraction files the bridge gets

**Verdict: CONFIRMED. Rating: minor.**

What I read: plan lines 92 and 158, spec line 417, `cs.bridge`, the driver options `--extracted` and `--stored-extracted`.

What I saw: the plan has no bracket and no sentence for either point. `--stored-extracted` has no default. In `cs.bridge` a pair with a missing label on either side is not "same". So a run with and a run without the stored extraction files can give different agreement against the 0.90 threshold. The underlying open point is spec 12.2 point 7, so the author knows it from the spec; the deposit would not carry it.

Fix: the reviewer's fix is right.

## P11. A local path in RUNBOOK line 43

**Verdict: REFUTED as a defect. Rating: none.**

The line exists as quoted. It is not a privacy defect:

- the same folder path is in 106 tracked files of the working tree and in 97 files of `origin/main`, the published supplement prompts among them (`git grep`);
- it holds no user name;
- my search of the four texts for e-mail addresses, account names, token patterns and user folders has no hit.

Replacing the line by a placeholder does no harm and removes no exposure.

## New findings

**N1 (minor). Two placeholders cannot be "filled" as plan line 3 demands.** Plan line 27: "If that has changed by the day of the deposit, the author states the day here: [date]" has nothing to fill when nothing changed. Plan line 365 quotes the string "[to be computed at filing]" inside a sentence that stays in the deposit. The guard proposed for P3 would refuse a correctly completed text. Fix: give line 27 a fixed alternative ("not changed" or a day) and reword line 365 without the bracket string.

**N2 (minor). The kernel and the runner run on a GPU for the first time after the deposit that lists their SHA-256.** RUNBOOK step 2 is the deposit and step 5 the check kernel, which is read as passed only when `gates.plan` is `ok`. RUNBOOK line 295 (section "Not verified") says that the kernel has never run on Kaggle or on any GPU and that the runner has never talked to a real Ollama server. Plan lines 377 to 379 put the SHA-256 of `run_cue.py`, `cuegate.py` and `cue_kernel.py` into the deposit, and line 346 says the text does not change. If the check kernel shows a fault in one of these files, the deposit lists a file that did not run the session, and section 10 asks for a dated addendum. `render_cue` refuses only mode `run` without approval and record (`scripts/kaggle_t4.py` line 262), so a check kernel before the deposit looks possible; it sends no study question. Not checked: whether `bundle` builds without a plan record. Fix: one line in the RUNBOOK and in plan line 398 that a check kernel is run before the hash table is filled.

## What I did not check

- The simulated numbers of section 9, the runner, the gates and the kernel beyond the lines named above.
- The reports `gates.md` and `simulation.md` of the other reviewers, and the reviewer's own file `plan.md`. N1 and N2 may be listed there.
- The raw report of the T4 test kernel (not in the repository). I read only `smoke_t4_result.md`.
- The original text of decision D8.
- Any test run with pytest.
- Whether the registered extraction prompt of the main study names a model.
