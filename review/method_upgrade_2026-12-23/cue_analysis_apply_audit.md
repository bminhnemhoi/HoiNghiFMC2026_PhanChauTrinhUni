# Audit of the fixes applied to the cue-session analysis (24 December 2026)

Written by an AI agent (Claude Fable 5.2, in the role of project statistician). No person has checked this file or
the changes it describes. The cue session has not been run: no model was run, no Kaggle or Modal command was called,
no study question was sent anywhere, `sentences_approved` is still false in `configs/cuespec.yaml`, and
`experiments/cue/plan_filed.json` does not exist. Tests used temporary folders only. Nothing was committed.

Status of this file: FINAL (24 December 2026). Sections 1 to 8 are complete.

Start state: branch `t8/gpu-cue-session`, commit a5b4b6e; the four files of this task were equal to that commit.
SHA-256 of the files as found (scratch copies kept during the work):

| File | SHA-256 as found (first 16) | Lines |
| --- | --- | --- |
| `src/vnsoc/analysis/cuespec.py` | `6352ee43d9bdd024` | 802 |
| `scripts/analysis/cuespec.py` | `d7fdba45eca311b8` | 738 |
| `tests/test_cuespec_analysis.py` | `0e8e55a6e6d3268a` | 1762 |
| `configs/cuespec.yaml` | `da45d17b6526074a` | 198 |

Background. An earlier AI agent was asked to apply the verified fixes of `cue_analysis_verify.md` (brief: first
`agent()` prompt of `scripts/workflows/cue_fix_and_review.js`, items 1 to 8). It was stopped before it reported. Its
scratch folder holds a mutant builder and a log that ends after the identity copy and three runs on the repository
files; no mutant result was ever written (`batchB.jsonl` is empty). So the code was largely in place and the proof
was missing.

## 1. Audit, item by item (state found)

Method: the code was read in full (module, driver, tests, config), then the behaviour was checked with the tests that
exist: the 67 fast tests of `tests/test_cuespec_analysis.py` passed on the files as found (run of 24 December, before
any edit of this audit; the three end-to-end driver tests and the small simulation run were run later, section 6).
One probe was run for the gap named in step 3 of this task (section 3). Line numbers are those of the files as found.

| Item | Part | State found | Evidence (file:line as found; test) | Done now |
| --- | --- | --- | --- | --- |
| 1 | E1 status `exploratory_late_plan`, `DECIDES` | applied | module 165-173; `test_a_late_or_undated_plan_is_not_called_prespecified` | nothing |
| 1 | E1 `wording`: both record kinds compared with the first request, `decides`, lead | applied | module 194-221; same test, `test_plan_record_decides_the_wording` | nothing |
| 1 | E1 / A.10 contiguous cluster sums | applied | module 403-408 (`np.ascontiguousarray`) | nothing |
| 1 | E1 / A.7 bridge: left join, `n_session_only`, threshold needs no session-only pair | applied (and a duplicate stored pair is an error) | module 559-587; `test_bridge_a_model_without_stored_rows_is_below_the_threshold` | nothing |
| 1 | E1 `sentences`: no sequence sentence when `decides` is false | applied | module 638-662; `test_without_a_timely_plan_the_sequence_is_not_read` | nothing |
| 1 | E1 `analyse(decide=...)`: status "estimate only", step 0 | applied | module 665-715; same test | nothing |
| 1 | E1 note: `cue.sequence.step` names both cases of step 0 | applied | driver 389-391; `test_driver_keys_cover_every_placeholder_of_the_fixed_sentences` | nothing |
| 1 | E2 `check_sha(need)`, `load_session(need_sha)` | applied | driver 102-115, 233-246; `test_absent_sha256_file_passes_only_outside_the_real_folders` | nothing |
| 1 | E2 real folders: approval check, fixed number of resamples | applied | driver 495-504; `test_driver_gates_of_the_real_folders` | nothing (test rewritten for step 3, section 3) |
| 1 | E2 `--put` refused unless the plan record is dated before the first request | applied | driver 526-527; same test | nothing |
| 1 | E2 `analyse(..., decide=W["decides"])`; grader 1.3.5 block follows `tested` | applied | driver 593-594 | nothing |
| 1 | A.9 absent `.sha256` must not pass (real folders) | applied | driver 109-112; same tests | nothing |
| 1 | A.9 `--dry-run` writes nothing | applied | driver 530, 553-569; `test_driver_under_a_plan_filed_before_the_session` | nothing |
| 1 | A.9 outcome frames only after the extraction is complete | applied | driver 570-571; `test_session_and_stored_rows_with_one_run_id_stay_apart` (work folder holds the worklist only) | nothing |
| 1 | A.9 docstring command | applied | driver 31-33 | nothing |
| 1 | A.9 last bullet: hash of the index files (`cue_keys_index`, stored bridge inputs) in the plan record | missing | driver 546, 577: read without a hash check | left open: the contract of the plan record lists files of `experiments/cue/inputs/` only (section 8) |
| 2 | Test E4 | applied (runs under both rules) | tests 440-449 | nothing |
| 2 | Test E5 | applied (and the session side) | tests 684-694 | nothing |
| 2 | Test E6 | applied | tests 795-822 | nothing |
| 2 | Block E7 (extraction branch of the end-to-end test); no `if todo:` | applied | tests 1277-1293; `grep "if todo"` finds nothing | nothing |
| 2 | Test E8 | applied (plus: no frame on disk while an answer waits) | tests 1296-1391 | nothing |
| 2 | Tests E9 (three) and the E3 assertion on the level | applied | tests 226-245, 548-558, 697-715, 316-336 | nothing |
| 2 | Expectation change 1 (old lines 138-139) | applied | tests 207-209 | nothing |
| 2 | Expectation change 2 (old line 433) | applied | tests 680-681 | nothing |
| 2 | Mutants m14, m16, m24, m25, m26, d04, d08, d09 shown to fail | missing (never run; only the builder existed in the earlier scratch folder) | earlier scratch log `batchB.jsonl` is empty | done, section 4 |
| 3 | A.8 `px_label_flags`, `px_split` | applied | module 609-635; `test_px_label_flags_on_five_toy_items` | nothing |
| 3 | A.8 keys `cue.px.n_multi_group`, `cue.px.n_shared_group`, `cue.c2.{est,ci,n_pairs}.{single,multi}`, no P, no decision | applied | driver 334-355, 428-441, 544-545, 595 | nothing |
| 3 | A.8 frozen-data test (242, 87, 10) | applied | tests 1547-1563 | nothing |
| 4 | Note 1: `first_request` from the stats; hand-typed time refused in the real folders; no "prespecified" when one model is undated | applied | driver 154-167, 505-507, 519-524; `test_first_request_is_the_earliest_time_of_the_runner_stats` | nothing |
| 4 | Note 2: `cuegate.plan_record` is the one reader; PlanError mapped | applied | module 178-191; `test_the_plan_record_has_one_reader` | `require_plan` added: the one gate (section 3) |
| 4 | Note 2: record `inputs`, `requests_sha256`, stats `plan.record_sha256`, `inputs` compared | partly applied: compared when present; a record without them passed in the real folders | driver 190-230; probe of section 3 | completed, section 3 |
| 4 | Note 3: cut-off answers treated as in the registered extension analysis; count per model and cell, keys `cue.cutoff.<model>` | applied; the comment cites `vnsoc.analysis.extension.outcomes` and I checked that function (lines 105-123: every labelled answer is kept; `truncated` is a column and removes no row) | module 258-277; driver 118-136, 252-255, 442-449; `test_cut_off_answers_are_counted_per_cell_and_kept` | nothing |
| 4 | Note 4: run date from the stats | applied | driver 170-181, 256; same test as note 1 | nothing |
| 5 | `require_guideline_interval: true` as a config value, read by the module, comment above it | applied | config 155-160; module 79-97, 430-458; fixture `rule` (tests 81-88) | nothing |
| 5 | A/A `level: 0.9875` as a config value, comment above it; driver notes print the level in use | applied | config 184-189; module 540-556; driver 89-91, 398-402 | nothing |
| 5 | Tests cover both values of the rule and both levels | applied | fixture `rule` on 9 tests; `test_the_two_author_decisions_are_one_config_line_each`; `test_duplicate_control_level_is_the_level_of_the_config` | checked again by mutants n01 to n03, n12, n14, dr1, dr2 (section 4), by a second run inside the slow driver test (section 2.1) and by a run of the fast tests under the other config values (section 6) |
| 6 | Sub-command `file` | applied | driver 613-698; `test_file_subcommand_refuses_and_writes_nothing`, `test_file_subcommand_writes_the_record_that_runner_and_analysis_accept` | address rule tightened; test rewritten against the contract (section 3) |
| 7 | `grader_identity.py`: the glob skips `data/runs/cue` | applied (also skips `extension`); the file is not in `configs/registered_inputs.yaml` | `scripts/analysis/grader_identity.py` 71-75 | nothing (not a file of this task) |
| 8 | A.11: `|en` on every placeholder, one scale in sentence N | applied in the module; the spec text is not updated | module 131-160; `test_fixed_sentences_keep_the_words_of_the_spec_and_flag_every_number` | strings listed in section 5 |
| - | Finding A.1 part 1 and A.12 (simulation script, its report, spec line 150) | not applied: `scripts/analysis/cuespec_design_sim.py` is as committed (18 size scenarios) | script 54-70; tests 1715 (`== 18`) agrees with the script | not a file of this task and not one of the eight items (it was the next phase of the workflow); see section 8 |
| - | Final runs of the brief on `tests/test_cue_runner.py`, `tests/test_kaggle_smoke.py` | not known | - | not files of this task; another agent is changing the runner now |

## 2. What was done now

Files after this audit (SHA-256, first 16; lines): `src/vnsoc/analysis/cuespec.py` `974cf0dee1eb56ea` (813),
`scripts/analysis/cuespec.py` `c91e7b0c28b0e2b8` (820), `tests/test_cuespec_analysis.py` `01b05809b9c4d49c`
(1977), `configs/cuespec.yaml` `da45d17b6526074a` (198; not edited). All four keep LF line endings.

### 2.1 By step of the task

- Step 1 (audit): the table of section 1. In short: every patch E1 to E9, findings A.7, A.8, A.10 and A.11, the four
  builder notes, the two config values, the sub-command `file` and the glob of `grader_identity.py` were found in the
  code. Three things were not: (a) the proof by mutants (never run); (b) builder note 2, the binding of the session
  to the plan record, was only checked when the record happened to carry the values (section 3); (c) the last bullet
  of A.9 (hash of the index files). Finding A.1 part 1 and A.12 concern files that are not mine (section 8).
- Step 2 (complete): no patch of Appendix E had to be applied again. Added now:
  - the mutant runs (section 4), with two new test blocks for the two mutants that survived;
  - a second run inside `test_driver_under_a_plan_filed_before_the_session` with the OTHER option of both author
    decisions (`cs.decision_config` replaced for that run): the rule printed, the conditions listed, the level of
    the four A/A intervals and the note printed by the driver must follow the config value. Before this, both
    options were covered in the module (`rule` fixture on nine tests, `test_the_two_author_decisions_are_one_config_line_each`,
    `test_duplicate_control_level_is_the_level_of_the_config`) but nothing showed that the DRIVER passes them on
    (mutants dr1 and dr2 of section 4 would have survived);
  - a run of the fast tests in a scratch copy of the repository with the other option of both values written in the
    copy of `configs/cuespec.yaml` (section 6): the test file holds no copy of the option chosen today.
  - `configs/cuespec.yaml` was NOT edited. Its two values are as found, each under the comment
    "AI recommendation of 24 December 2026, awaiting the author's decision before the plan is filed; see
    review/method_upgrade_2026-12-23/cue_analysis_verify.md A.1" (line 155, above `require_guideline_interval: true`,
    line 160) and "... A.2" (line 184, above `level: 0.9875`, line 189). `sentences_approved: false` (line 20) is
    as found.
- Step 3 (contract of the plan record): section 3.
- Step 4 (mutants): section 4.
- Step 5 (final runs): section 6.

### 2.2 Expectations changed on purpose

Every change below is in `tests/test_cuespec_analysis.py`. None was made to let a failing assertion pass on unchanged
behaviour: each follows a change of behaviour of step 3, or removes a dependence on the runner files that another
agent is changing.

| Test | Expectation as found | Expectation now | Why |
| --- | --- | --- | --- |
| `test_plan_record_decides_the_wording`, `test_a_late_or_undated_plan_is_not_called_prespecified` | records with `url`, `filed_at` only (dated January 2027) | records with every key of the contract (helper `_bound`), dated January 2020; same statuses expected | the contract: a record without the bindings is no longer a valid example; a deposit time in the future is refused by the gate |
| `test_the_plan_record_has_one_reader` | `cs.plan_record == cuegate.plan_record` on one OSF record | reader AND gate agree on both kinds; `cs.require_plan` maps `PlanError` to `NotReady`; the gate refuses a record that lacks `plan`/`sha256`, `config_sha256`, the input hashes or the PX assignment, and a time that is not earlier than `now` | step 3: one gate |
| `test_session_files_are_tied_to_the_plan_record` | `check()` with no record returned `{"record_inputs": None, "record_config": None, "stats": {}}`; a record with `url`, `filed_at` only passed with `strict=True` | the result has the new key `record_plan`; with `strict=True` a record of either kind that lacks a binding raises `NotReady` ("lacks ..."); the plan text must be one file under `experiments/cue/`; the bindings of each session entry are compared | step 3 |
| `test_driver_gates_of_the_real_folders` | folder constants pointed at empty temporary folders; `rc.require_approved` replaced by a recorder; a record with `url`, `filed_at` only reached "status: prespecified" and then "NOT READY: request files" | runs in a copy of the folders it reads (approval set in the COPY only), with the record that `file_plan` writes there; a record that lacks a binding, or that the gate refuses, gives exit 2 with "NOT READY" and no estimate; the old sequence (stats that name no record, changed SHA256SUMS, missing output, missing `.sha256`, "requests have no answer") is kept after it | step 3; the old test could not reach the binding check with a real record |
| `test_driver_under_a_plan_filed_before_the_session` | `res["inputs"]["binding"]` without `record_plan` | with `"record_plan": None` (this record names no plan text; the test does not run in the real folders) | new key of `check_binding` |
| `test_file_subcommand_refuses_and_writes_nothing` | addresses refused: not under `https://osf.io/` | also `https://osf.io//` and an address with white space; and a gate that refuses leaves no record and no `.tmp` file | address rule equal to the gate; mutant dx4 |
| `test_file_subcommand_writes_the_record_that_runner_and_analysis_accept` | exact text of the runner's `--gate` output; exact dictionary of `runner.gate_status(root)`; `runner.input_sums(root)` | `cuegate.require_plan(root)` accepts the record (also one second after the deposit, not at its instant); the gate refuses the record without `url`, `filed_at`, `plan`, `sha256`, `inputs` or `config_sha256`; `runner.gate(root) == 0`; `check_binding(..., root=root)` returns `record_plan: "match"` | written against the contract, not against the wording and helper names of the runner, which are changing |

Unchanged on purpose: `test_design_simulation_grid_covers_the_request` still expects 18 size scenarios, because
`scripts/analysis/cuespec_design_sim.py` is as committed (section 8).

## 3. The plan record (step 3)

### 3.1 State found

Probe on the files as found (scratch script `probe_binding_before.py`, temporary folder, no repository file
written): `check_binding(..., strict=True)` returned without an error for an OSF record that lacked `config_sha256`;
that lacked `plan` and `sha256`; that lacked `inputs` and `requests_sha256`; that listed the request file only (no
PX assignment); and for a record that held `url` and `filed_at` only. So in the real folders a run could be labelled
"prespecified" under a record that tied the plan to no file.

### 3.2 State now (line numbers of the files as they are now)

- `src/vnsoc/analysis/cuespec.py` 189-197: `require_plan(root, path=None, now=None)` calls
  `vnsoc.run.cuegate.require_plan` and maps `PlanError` to `NotReady`. The module holds no copy of the rules of the
  gate. `plan_record` (the reader) is as found.
- `scripts/analysis/cuespec.py`:
  - 193-206 `record_gaps(plan, cfg)`: what a record of either kind lacks of: plan text with SHA-256 (`plan`,
    `sha256`), SHA-256 of the request file (`inputs` or `requests_sha256`), SHA-256 of the PX assignment (`inputs`),
    `config_sha256`.
  - 209-224 `check_plan_text(plan, root, strict)`: the plan text has the recorded SHA-256; in the real folders it is
    one file under `experiments/cue/` (no absolute path, no `..`).
  - 227-237 `stats_bindings(st)`: the plan record hash and the input hashes of a stats file, for the file and for
    each entry of `sessions`.
  - 254-310 `check_binding(..., strict=False, config_file=None, root=None)`: in the real folders (`strict`) a record
    with a gap is `NotReady` ("plan record plan_filed.json lacks ...: without them the record does not tie the plan
    to the files that are analysed"); plan text, input files and config are compared with the record; every place
    of a stats file that names a plan record must name the record read now, and every input mapping must be the
    files analysed; in the real folders a stats file must name a record and list both input files. Returns
    `record_plan`, `record_inputs`, `record_config`, `stats` (with `sessions_compared` when session entries carry
    bindings).
  - 595-596 `run()`: in the real folders, when a record exists, `plan = cs.require_plan(ROOT, a.plan_record)`: a
    record that the gate of the runner refuses is NOT READY (exit 2, no estimate). 622: `check_binding(...,
    strict=real)`.
  - 715-716 `file_plan`: the address must be under `https://osf.io/` with a path and without white space (the rule
    of the gate). 754: the record is written only after `cuegate.require_plan` accepted its exact text (as found).
- Order in the real folders: approval, fixed number of resamples, no hand-typed first-request time, reader, "no
  plan record" unless `--exploratory`, gate, stats files present, first request from the stats files, wording,
  `--put` rule, run-once rule, request files, `check_binding(strict)`, outputs with `.sha256`, completeness.

### 3.3 Tests of step 3

`test_the_plan_record_has_one_reader`, `test_session_files_are_tied_to_the_plan_record`,
`test_driver_gates_of_the_real_folders`, `test_file_subcommand_writes_the_record_that_runner_and_analysis_accept`
(the test asked for: `file_plan` writes a record in a temporary root, the key list is exactly `url, filed_at, plan,
sha256, inputs, requests_sha256, config_sha256, recorded_at`, and `vnsoc.run.cuegate.require_plan` accepts it),
`test_file_subcommand_refuses_and_writes_nothing`.

### 3.4 Choices an AI made here, for the author to confirm or change

1. A stats file in which ANY place (the file, or one session entry) names another plan record than the one on disk
   is NOT READY. The runner has a flag `--accept-new-plan-record` that lets a session continue under a changed
   record and keeps both hashes in the stats file. The analysis has no matching flag: such a session is refused
   until the author decides what it may be called. I think this is the safe default; it is not a decision of mine
   to label such a run.
2. A session entry that carries neither a record hash nor input hashes is tolerated when the file or another entry
   carries both. The runner writes both in every session entry, so this case should not occur; requiring them in
   every entry would be stricter.
3. In the real folders a record whose time is not earlier than the current time is refused by the gate (NOT READY).
   Outside the real folders (tests, rehearsals with `--plan-record`) the gate is not asked: the record is read and
   the label follows from the comparison with the first request, as found.
4. With no record and `--exploratory` in the real folders, the record hash of the stats files is "not compared"
   (there is nothing to compare with) and the run is `exploratory_no_plan`. As found.
5. Outside the real folders a record that lacks a binding is still read (values are compared when present). As
   found; the tests of the statistics use such records.

## 4. Mutants

Method. Every mutant is a SCRATCH copy of `src/vnsoc/analysis/cuespec.py` or of `scripts/analysis/cuespec.py` with
one change (builder `mk_mutants.py`: each replacement must match exactly once and the copy must compile). The
repository files were only read. A pytest plugin in the scratch folder (`mutplug.py`) puts the copy in the place of
the module in `sys.modules`, or redirects the loading of the driver file, for one pytest process; the tests are
those of the repository file `tests/test_cuespec_analysis.py`. Controls: the repository files without the plugin
(`repo`) and an identity copy of each file through the plugin (`m00`, `d00`) must pass. Scratch folder:
`C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\cue2\audit\mut\` (builder, plugin, runner, one
folder per mutant); one log per run in `...\audit\logs\`.

The eight mutants that survived in the review report (Appendix D: m14, m16, m24, m25, m26, d04, d08, d09) were
re-created from their description. The task asked for five new ones (three-condition rule, A/A level,
first_request, cut-off treatment, sub-command `file`); I made more, in the groups `rule` (n01, n02, dr1),
`aa_level` (n03, n12, n14, dr2), `first_request` (dn5, dn6, dn11, dn15), `cutoff` (n08, n15, dc1, dc2), `file`
(dn7, dn8, dn16, dn17, dx1 to dx4), and for the work of step 3 and the gates of A.9: `plan` (n04, n05, n09, n13),
`binding` (dg1 to dg9, dn12, dn13), `gates` (dn1 to dn4, dn9, dn10), `bridge` (n06), `px` (n10, n11).

To keep the runs short, a mutant was run against the tests that can see it, not against the whole file:

- D: `-k "(driver or file_subcommand or first_request or absent_sha256 or tied_to_the_plan) and not end_to_end and not plan_filed_before"`
- F: `-k "not end_to_end and not stay_apart and not plan_filed_before and not design_simulation and not null_rejection and not simulated_differences and not reused_bootstrap and not frozen_grader and not label_to_outcome and not px_label_counts and not records_keep and not fast_sign_flip and not sign_flip_uses"`
- G: `-k "label_to_outcome or frozen_grader"`
- P: `-k "plan_filed_before"`
- S: `-k "stay_apart"`

F is the fast tests of the statistics, the wording and the driver; G the two tests through the frozen grader; D the
fast driver tests; P and S one end-to-end driver test each.

Result: 55 mutants, 55 killed, 0 surviving. Two mutants survived their first run and
each got a new test block, after which they were run again:
- dx4 (the sub-command `file` writes the record without asking the gate): new block in
  `test_file_subcommand_refuses_and_writes_nothing` (a gate that refuses: the command exits with "the gate of the
  runner would not accept this record", the gate was asked about the temporary file, no record and no `.tmp` file
  is left).
- dg3 (in the real folders the gate of the runner is not asked): `test_driver_gates_of_the_real_folders` now writes,
  in each case, stats files that name the changed record, and has two records that carry every binding and that
  only the gate refuses (an OSF address without a path; a commit id that is not 40 hex digits); the refusal must
  not be the one of a session under another record nor the one of a missing output.

The module mutants (m.., n..) were run after the edits of step 3 and before the two new blocks above and the second
run of the slow driver test; those later edits added assertions to driver tests only, so a module mutant that was
killed stays killed. The driver mutants of selections P and S, and dg3 and dx4, were run on the test file as it is
now.

| Id | Copy of | From | Group | Change made in the scratch copy | Tests selected: result | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| m00 | module | - | identity | identity copy of the module | F: all selected tests pass | control: must pass |
| d00 | driver | - | identity | identity copy of the driver (ROOT fixed) | F: all selected tests pass; then D: all selected tests pass | control: must pass |
| repo | - | - |  | the repository files, no mutant (control) | F: all selected tests pass; then D: all selected tests pass; then P: all selected tests pass | control: must pass |
| m14 | module | report (Appendix D) | report | family interval dropped from the rule | F: 2 failed: `test_guideline_test_alone_does_not_meet_the_rule` | killed |
| m16 | module | report (Appendix D) | report | guideline interval decides, not the family interval | F: 5 failed: `test_guideline_interval_is_the_third_condition_when_the_config_asks_for_it`, `test_guideline_test_alone_does_not_meet_the_rule`, `test_the_two_author_decisions_are_one_config_line_each` | killed |
| m24 | module | report (Appendix D) | report | bridge drops pairs with a missing label | F: 3 failed: `test_bridge_a_model_without_stored_rows_is_below_the_threshold`, `test_bridge_counts_a_missing_label_as_different_and_keeps_the_pair`, `test_bridge_is_read_per_model_against_the_threshold` | killed |
| m25 | module | report (Appendix D) | report | `value` includes label 6 | G: 1 failed: `test_label_to_outcome_table` | killed |
| m26 | module | report (Appendix D) | report | `novalue` from the wrong column | G: 1 failed: `test_label_to_outcome_table` | killed |
| d04 | driver | report (Appendix D) | report | bridge of the session against itself | S: 1 failed: `test_session_and_stored_rows_with_one_run_id_stay_apart` | killed |
| d08 | driver | report (Appendix D) | report | one extraction mapping for both sides | S: 1 failed: `test_session_and_stored_rows_with_one_run_id_stay_apart` | killed |
| d09 | driver | report (Appendix D) | report | stored extraction reaches the session | S: 1 failed: `test_session_and_stored_rows_with_one_run_id_stay_apart` | killed |
| n01 | module | new | rule | guideline-interval condition ignored although the config asks for it | F: 3 failed: `test_guideline_interval_is_the_third_condition_when_the_config_asks_for_it`, `test_the_two_author_decisions_are_one_config_line_each` | killed |
| n02 | module | new | rule | guideline-interval condition applied although the config says false | F: 3 failed: `test_guideline_interval_is_the_third_condition_when_the_config_asks_for_it`, `test_the_two_author_decisions_are_one_config_line_each` | killed |
| n03 | module | new | aa_level | A/A control ignores the level of the config (always the registered level) | F: 3 failed: `test_driver_keys_cover_every_placeholder_of_the_fixed_sentences`, `test_duplicate_control_level_is_the_level_of_the_config`, `test_the_two_author_decisions_are_one_config_line_each` | killed |
| n04 | module | new | plan | a plan record later than the first request still decides | F: 5 failed: `test_a_late_or_undated_plan_is_not_called_prespecified`, `test_driver_gates_of_the_real_folders`, `test_driver_keys_under_a_deposit_before_the_first_request` ... | killed |
| n05 | module | new | plan | analyse tests the sequence without a timely plan | F: 3 failed: `test_driver_keys_cover_every_placeholder_of_the_fixed_sentences`, `test_driver_keys_under_a_deposit_before_the_first_request`, `test_without_a_timely_plan_the_sequence_is_not_read` | killed |
| n06 | module | new | bridge | bridge: inner join (session pairs without a stored row dropped) | F: 2 failed: `test_bridge_a_model_without_stored_rows_is_below_the_threshold`, `test_bridge_is_read_per_model_against_the_threshold` | killed |
| n08 | module | new | cutoff | cut-off count over all rows, not over the answers in use | F: 1 failed: `test_cut_off_answers_are_counted_per_cell_and_kept` | killed |
| n09 | module | new | plan | sentences of the sequence returned without a timely plan | F: 2 failed: `test_driver_keys_cover_every_placeholder_of_the_fixed_sentences`, `test_without_a_timely_plan_the_sequence_is_not_read` | killed |
| n10 | module | new | px | PX: an item counts as its own neighbour | F: 1 failed: `test_px_label_flags_on_five_toy_items` | killed |
| n11 | module | new | px | PX: multi_group for a label of one group | F: 1 failed: `test_px_label_flags_on_five_toy_items` | killed |
| n12 | module | new | aa_level | versions: the A/A contrasts at the registered level, not at the level of the control | F: 2 failed: `test_driver_keys_cover_every_placeholder_of_the_fixed_sentences`, `test_the_two_author_decisions_are_one_config_line_each` | killed |
| n13 | module | new | plan | require_plan of the analysis only reads the record (the gate is not asked) | F: 2 failed: `test_file_subcommand_writes_the_record_that_runner_and_analysis_accept`, `test_the_plan_record_has_one_reader` | killed |
| n14 | module | new | aa_level | any level is accepted from the config (0.95 and 0.9875 no longer the only values) | F: 1 failed: `test_the_two_author_decisions_are_one_config_line_each` | killed |
| n15 | module | new | cutoff | a reply with an empty stop reason is not counted as cut off | F: 1 failed: `test_cut_off_answers_are_counted_per_cell_and_kept` | killed |
| dc1 | driver | new | cutoff | a cut-off answer counts as no answer | P: 1 failed: `test_driver_under_a_plan_filed_before_the_session` | killed |
| dc2 | driver | new | cutoff | the cut-off count of the stats file is not compared with the output file | P: 1 failed: `test_driver_under_a_plan_filed_before_the_session` | killed |
| dg1 | driver | new | binding | real folders: a record that lacks a binding is not refused by check_binding | D: 1 failed: `test_session_files_are_tied_to_the_plan_record` | killed |
| dg2 | driver | new | binding | the bindings of the sessions are not read (only those of the file) | D: 1 failed: `test_session_files_are_tied_to_the_plan_record` | killed |
| dg3 | driver | new | binding | real folders: the gate of the runner is not asked | D: all selected tests pass; then D: 1 failed: `test_driver_gates_of_the_real_folders` | survived the first run; killed after a new test block |
| dg4 | driver | new | binding | real folders: the plan text may lie outside experiments/cue/ | D: 1 failed: `test_session_files_are_tied_to_the_plan_record` | killed |
| dg5 | driver | new | binding | real folders: a stats file need not list both input files | D: 1 failed: `test_session_files_are_tied_to_the_plan_record` | killed |
| dg6 | driver | new | binding | record_gaps does not ask for the PX assignment | D: 1 failed: `test_session_files_are_tied_to_the_plan_record` | killed |
| dg7 | driver | new | binding | the plan text is not compared with the recorded SHA-256 | D: 2 failed: `test_file_subcommand_writes_the_record_that_runner_and_analysis_accept`, `test_session_files_are_tied_to_the_plan_record` | killed |
| dg8 | driver | new | binding | the input hashes of the stats files are not compared | D: 1 failed: `test_session_files_are_tied_to_the_plan_record` | killed |
| dg9 | driver | new | binding | record_gaps does not ask for config_sha256 | D: 1 failed: `test_session_files_are_tied_to_the_plan_record` | killed |
| dn1 | driver | new | gates | an absent .sha256 passes in the real folders | D: 2 failed: `test_absent_sha256_file_passes_only_outside_the_real_folders`, `test_driver_gates_of_the_real_folders` | killed |
| dn10 | driver | new | gates | real folders: any number of resamples | D: 1 failed: `test_driver_gates_of_the_real_folders` | killed |
| dn11 | driver | new | first_request | real folders: a hand-typed first-request time is accepted | D: 1 failed: `test_driver_gates_of_the_real_folders` | killed |
| dn12 | driver | new | binding | config hash of the plan record not compared | D: 3 failed: `test_driver_gates_of_the_real_folders`, `test_file_subcommand_writes_the_record_that_runner_and_analysis_accept`, `test_session_files_are_tied_to_the_plan_record` | killed |
| dn13 | driver | new | binding | plan record hash of the stats files not compared | D: 2 failed: `test_driver_gates_of_the_real_folders`, `test_session_files_are_tied_to_the_plan_record` | killed |
| dn15 | driver | new | first_request | run date from the file time, not from the stats | P: 1 failed: `test_driver_under_a_plan_filed_before_the_session` | killed |
| dn16 | driver | new | file | sub-command file: the address rule dropped | D: 1 failed: `test_file_subcommand_refuses_and_writes_nothing` | killed |
| dn17 | driver | new | file | sub-command file accepts a time that is not in the past | D: 1 failed: `test_file_subcommand_refuses_and_writes_nothing` | killed |
| dn2 | driver | new | gates | --put without a plan record dated before the first request | D: 1 failed: `test_driver_gates_of_the_real_folders` | killed |
| dn3 | driver | new | gates | --dry-run writes the worklist | P: 1 failed: `test_driver_under_a_plan_filed_before_the_session` | killed |
| dn4 | driver | new | gates | outcome frames written before the extraction is complete | S: 1 failed: `test_session_and_stored_rows_with_one_run_id_stay_apart` | killed |
| dn5 | driver | new | first_request | first request = the latest time of the stats | D: 1 failed: `test_first_request_is_the_earliest_time_of_the_runner_stats` | killed |
| dn6 | driver | new | first_request | first_request_at_note ignored | D: 1 failed: `test_first_request_is_the_earliest_time_of_the_runner_stats` | killed |
| dn7 | driver | new | file | sub-command file overwrites a record | D: 1 failed: `test_file_subcommand_writes_the_record_that_runner_and_analysis_accept` | killed |
| dn8 | driver | new | file | sub-command file without the approval check | D: 1 failed: `test_file_subcommand_refuses_and_writes_nothing` | killed |
| dn9 | driver | new | gates | real folders: approval check dropped | D: 1 failed: `test_driver_gates_of_the_real_folders` | killed |
| dr1 | driver | new | rule | the driver always asks for the guideline interval, whatever the config says | P: 1 failed: `test_driver_under_a_plan_filed_before_the_session` | killed |
| dr2 | driver | new | aa_level | the driver always uses the A/A level 0.9875, whatever the config says | P: 1 failed: `test_driver_under_a_plan_filed_before_the_session` | killed |
| dx1 | driver | new | file | sub-command file writes no config_sha256 | D: 2 failed: `test_driver_gates_of_the_real_folders`, `test_file_subcommand_writes_the_record_that_runner_and_analysis_accept` | killed |
| dx2 | driver | new | file | sub-command file does not list the PX assignment | D: 2 failed: `test_driver_gates_of_the_real_folders`, `test_file_subcommand_writes_the_record_that_runner_and_analysis_accept` | killed |
| dx3 | driver | new | file | sub-command file: the plan text may lie outside experiments/cue/ | D: 1 failed: `test_file_subcommand_refuses_and_writes_nothing` | killed |
| dx4 | driver | new | file | sub-command file writes the record without asking the gate | D: all selected tests pass; then D: 1 failed: `test_file_subcommand_refuses_and_writes_nothing` | survived the first run; killed after a new test block |

## 5. The fixed sentences of the module, as they are now

Taken from `src/vnsoc/analysis/cuespec.py` by reading its source (not typed again). Module SHA-256 now (first 16):
`974cf0dee1eb56ea`. The double braces are registry placeholders; `|en` asks the renderer for the English number
format. No digit of a result is in any of these strings (the "95% CI" of S1 is the level of the design).

- `LEAD` (line 135):

      This is a pre-specified robustness analysis on the items and models of the main study, not independent of the main result.

- `LEAD_NO_PLAN` (line 137):

      This is an exploratory analysis on the items and models of the main study, not independent of the main result.

- `S1` (line 139):

      In one T4 session, naming the foreign guideline raised the share of answers with that guideline's value over no cue ({{cue.c1.est|en}}, 95% CI {{cue.c1.ci|en}}; guideline sign-flip P {{cue.c1.p_gl|en}}).

- `F1` (line 141):

      Naming the foreign guideline did not raise the share of answers with its value over no cue; the positive control failed in this session.

- `S2` (line 143):

      Naming the foreign guideline raised that share more than naming a mismatched foreign guideline, the registered label of an item from another disease group ({{cue.c2.est|en}}, {{cue.c2.ci|en}}), and more than a generic reference to international guidelines ({{cue.c2g.est|en}}, {{cue.c2g.ci|en}}); in these three models the effect of the cue was specific to the named guideline.

- `F2` (line 148):

      The positive control was not shown to be specific to the named guideline: the contrast with {which} did not meet the decision rule.

- `F2_WHICH` (line 150):

      c2: a mismatched named guideline
      c2g: a generic international cue
      both: either control cue

- `SENT_N` (line 151):

      The models gave no value more often under the mismatched cue ({{cue.share.PX.novalue.prop|en}} against {{cue.share.PC.novalue.prop|en}}); on pairs with a value in both cells the difference was {{cue.c2v.est|en}} ({{cue.c2v.ci|en}}).

- `SENT_N_SHARES` (line 154): `[["PX", "novalue"], ["PC", "novalue"]]`

- `F0` (line 155):

      Repeating the no-cue prompt in the same session changed the outcome shares; this session's contrasts are reported as estimates only.

- `SENT_EX` (line 157):

      With this instruction, in these three models, the share of answers with the MoH value was {{cue.share.EX.moh|en}} ({{cue.share.A1.moh|en}} under the MoH cue, {{cue.share.A0.moh|en}} with no cue; {{cue.share.EN.moh|en}} when no foreign body was named); the share with a foreign value was {{cue.share.EX.foreign|en}}, with no value {{cue.share.EX.novalue|en}}.

- `BRIDGE_SAME` (line 161):

      Label agreement with the stored A10G answers was at or above the threshold for every model: session levels may be printed beside stored levels. No level is pooled.

- `BRIDGE_DIFFERENT` (line 163):

      Label agreement with the stored A10G answers was below the threshold for at least one model: the session is a different engine state and only in-session contrasts are read.

- `STATUS_TEXT` (line 165):

      prespecified: The C1 to C2 sequence is reported as pre-specified with a decision rule: the plan was deposited on OSF before the first study request.
      exploratory_plan: The C1 to C2 sequence is reported as exploratory, with a plan fixed in a dated public commit.
      exploratory_no_plan: No plan record exists. Every output of this run is exploratory.
      exploratory_late_plan: The plan record is not shown to be earlier than the first study request. Every output of this run is exploratory.

- `DECIDES` (line 173): `["prespecified", "exploratory_plan"]`


Difference from `cue_session_spec.md` section 9 (lines 133 to 141, not updated, not my file): there no placeholder
carries `|en`, and sentence N uses `{{cue.share.PX.novalue}}` and `{{cue.share.PC.novalue}}` (shares printed as
percent) where the module uses the `.prop` keys (proportions, the scale of the difference printed in the same
sentence). The words are the same; `test_fixed_sentences_keep_the_words_of_the_spec_and_flag_every_number` compares
them after removing the format flags.

## 6. Runs

Windows, Git Bash, `.venv/Scripts/python.exe -B`, `PYTHONUTF8=1 PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1`; pytest
with `-p no:cacheprovider --basetemp <folder under the scratch folder>` (deleted after each run); ruff with
`--no-cache`. `make verify` and the whole test suite were not run (rule of this task). The last lines are copied
from the logs in `C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\cue2\audit\logs\`.

| Run | Tests | Last line | Exit |
| --- | --- | --- | --- |
| Fast tests, files as found, before any edit | `tests/test_cuespec_analysis.py -k "not end_to_end and not stay_apart and not plan_filed_before and not design_simulation_small_run"` | 67 dots, `[100%]` (run with `-q` twice: pytest prints no count line) | 0 |
| Whole file after the edits of step 3 (before the three later test blocks) | `tests/test_cuespec_analysis.py` | 71 dots, `[100%]` (run with `-q` twice) | 0 |
| FINAL: whole file, files as they are now | `tests/test_cuespec_analysis.py` | `71 passed in 2071.59s (0:34:31)` | 0 |
| FINAL: request builder | `tests/test_cuespec_build.py` | `48 passed in 24.55s` | 0 |
| FINAL: registered hashes | `tests/test_runners.py tests/test_grade_dr9.py -k "registered_inputs or registered_grader_unchanged"` | `2 passed, 23 deselected in 0.63s` | 0 |
| Other option of both author decisions (scratch copy of the repository, `require_guideline_interval: false`, `level: 0.95` in the COPY) | `tests/test_cuespec_analysis.py -k F` (selection F of section 4) | `57 passed, 14 deselected in 74.89s (0:01:14)` | 0 |
| FINAL: ruff | `ruff check --no-cache src/vnsoc/analysis/cuespec.py scripts/analysis/cuespec.py tests/test_cuespec_analysis.py` | `All checks passed!` | 0 |

Controls of the mutant runs (repository files without the plugin, identity copies through the plugin): m00 (batch1, exit 0), repo (batch1, exit 0), d00 (batch1, exit 0), d00 (batch2, exit 0), repo (batch3, exit 0), repo (batch4, exit 0).

Files at the start of the final whole-file run (Thu Dec 24 18:38:48 SEAST 2026; SHA-256, first 16): `src/vnsoc/analysis/cuespec.py` `974cf0dee1eb56ea`; `scripts/analysis/cuespec.py` `c91e7b0c28b0e2b8`; `tests/test_cuespec_analysis.py` `01b05809b9c4d49c`; `configs/cuespec.yaml` `da45d17b6526074a`; `src/vnsoc/run/cuegate.py` `0ba9035bb24db9d8`; `experiments/cue/run_cue.py` `a90856f1cea77e81`.
`src/vnsoc/run/cuegate.py` and `experiments/cue/run_cue.py` are the uncommitted working-tree files of another
agent: the tests of the plan record pass against THAT state of the gate (section 7, point 2).

`configs/cuespec.yaml` has the SHA-256 it had when found: it was not edited. `tests/test_cuespec_build.py` line 148
asserts that no cuespec file is listed in `configs/registered_inputs.yaml`; none of the files edited here is a
registered input.

## 7. Needed on the other side

I did not edit `src/vnsoc/run/cuegate.py`, `experiments/cue/run_cue.py`, `kaggle/cue_kernel.py`, their tests or the
spec. The points below are what my three files now rest on, or what I saw and could not change.

1. Names of `vnsoc.run.cuegate` that the analysis module, the driver and my tests call. A rename breaks them:
   `PLAN_RECORD`, `OSF`, `PlanError`, `record_path(root, path=None)`, `plan_record(root, path=None)`,
   `require_plan(root, path=None, now=None)` (called as `require_plan(root, path, now=now)`), `parse_time(s)`,
   `check_inputs(rec, folder, requests_name)`, `label_if_run(rec)`.
2. The strict gate of the contract. `test_the_plan_record_has_one_reader`,
   `test_file_subcommand_writes_the_record_that_runner_and_analysis_accept` and `test_driver_gates_of_the_real_folders`
   expect `cuegate.require_plan` to refuse: no record; a time that is not ISO-8601 with a zone; a time that is not
   earlier than `now`; a record of either kind without `plan` or `sha256`; without `config_sha256`; without the
   SHA-256 of the request file; without the SHA-256 of `px_cues.jsonl`; an OSF address with no path; a commit id
   that is not 40 hex digits. They pass against the working-tree `cuegate.py` of the other agent (SHA-256 at the
   time of my final run: `0ba9035bb24db9d8`). They are expected to fail against the committed `cuegate.py` of a5b4b6e,
   whose `require_plan` did not ask for the bindings (I did not run that combination): the two sides must be
   committed together.
3. Keys of `<model>.stats.json` that the analysis reads: `experiment`, `model_key`, `first_request_at`,
   `first_request_at_note`, `cut_off_in_use`, `sessions[0].started_at`, and `plan.record_sha256` and `inputs` at
   the top level and in every entry of `sessions`. `inputs` must be a mapping {file name: SHA-256} that lists at
   least `requests_v1.jsonl` and `px_cues.jsonl` (names of the input folder). The working-tree runner writes all of
   them (read on 24 December; `run_cue.py` SHA-256 then: `a90856f1cea77e81`).
4. `--accept-new-plan-record` of the runner: a stats file in which one session names another record than the one on
   disk is NOT READY in the analysis (section 3.4, choice 1). The working-tree `experiments/cue/RUNBOOK.md` already
   says so ("refuses a stats file whose sessions do not all name the record on disk"), which is what the code does.
   If the author wants such a session analysed, the plan must say what it is called, and `check_binding` must then
   be changed.
5. Functions of `experiments/cue/run_cue.py` that my tests load: `gate(root)` must return 0 on a root that holds
   the approval, the built input files and the record written by `file_plan`
   (`test_file_subcommand_writes_the_record_that_runner_and_analysis_accept`); `cut_off(row)` must agree with
   `vnsoc.analysis.cuespec.cut_off` on the example rows of `test_cut_off_answers_are_counted_per_cell_and_kept`.
6. What the analysis of the real folders needs back from the session: for each model `<model>.jsonl`,
   `<model>.sha256` and `<model>.stats.json` in `data/runs/cue/raw/`. `--first-request-at` is refused there; the
   working-tree RUNBOOK says the same. One sentence of that RUNBOOK (step 7, on the stats files) can be read as
   "the analysis compares the pins found": it does not. The analysis compares the SHA-256 of the plan record and
   the input hashes, for the file and for every session; the pins are checked by the runner at the start of each
   session and are not read by the analysis.
7. The plan text. `file` takes `experiments/cue/plan_v1.md` by default; that file does not exist yet. Its fixed
   sentences must be the strings of section 5 (with `|en`, and the `.prop` keys in sentence N), not those of
   `cue_session_spec.md` section 9, which nobody updated. The plan text must also state the two author decisions
   as they stand in `configs/cuespec.yaml` on the day of filing, because `config_sha256` binds them.
8. `tests/test_cue_runner.py` and `tests/test_kaggle_smoke.py` were neither edited nor run by me. The first calls
   `vnsoc.analysis.cuespec.plan_record` and `wording`; both are unchanged in behaviour.

## 8. Not done, left open

- Finding A.9, last bullet (SHA-256 of the index files `cue_keys_index` and of the stored bridge inputs in the plan
  record): not done. The contract of the plan record lists the files of `experiments/cue/inputs/` only; adding
  files outside that folder changes the record of both sides and is a decision for the author. Until then a change
  of those index files between filing and analysis is not detected by the record.
- Finding A.1 part 1 and A.12: `scripts/analysis/cuespec_design_sim.py`, its report and `cue_session_spec.md`
  (sections 7 to 9, line 150) are not files of this task and were not changed. The design simulation simulates
  the two-condition rule (sign-flip P and family-cluster interval; line 200 of the script) on 18 size scenarios,
  without the scenarios of finding A.1 (unequal effects with guideline dependence), while the config now holds the
  three-condition rule. `test_design_simulation_grid_covers_the_request` still expects 18 size scenarios. So the
  size and power figures of `cue_design_sim.md` are those of another rule than the one the analysis would apply
  today. This must be redone before the plan is filed.
- Seen, not changed: sentence S1 begins "In one T4 session" and the note of the registry keys says "one T4
  session". The runner can continue a model in a later session and records every session in the stats file; the
  analysis does not read how many sessions a model took. If a model needs more than one session, S1 as fixed would
  say something that is not true. Either the plan words this case, or the driver must refuse the fixed sentence
  then. Not decided here: the wording belongs to the spec and to the author.
- The two config values are AI recommendations. The author has not decided them. Nothing in this audit is a
  decision of the author.
- The branch of the real folders was run on a copy only (approval set in the copy). In the repository it stops at
  "sentences_approved is not true", which is the state today.
- No session data exists. No estimate was computed, no registry key was written (`vnsoc.numbers.put` was never
  called; the five tests that run the driver replace it by a function that fails the test), no figure was made,
  no decision rule of the plan (DR) was applied.
- Nothing was committed. The working tree holds the edits of this audit next to the uncommitted edits of other
  agents.
