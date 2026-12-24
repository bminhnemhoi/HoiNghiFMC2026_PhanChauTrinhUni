# Addendum 7 build: module `conflict_doubt` (S3; addendum section 4.2)

24 December 2026. Written by an AI agent (Claude). No person has checked this file or the code it describes.
Where this file says "checked", "verified" or "reproduced", it means: by this agent, with the command or test named.

STATUS: built and tested on synthetic frames. No result on real answers was computed. The registry holds no key of
this module. One incident during the mutation runs put one key into the real registry for about 100 seconds; it was
removed and the file is again the committed one (section 8).

Texts: plan `review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md` (section 0, section S3, "Order of work and
dependencies", open questions); addendum draft `review/method_upgrade_2026-12-23/addendum7_draft_stored.md`
(sections 1.3, 4.0, 4.2, 7; section 3 for the size table). Where they differ the addendum governs.

## 1. Files

| File | Content |
|---|---|
| `src/vnsoc/analysis/conflict_doubt.py` | functions and constants only; no command line; no registry call; no gate call |
| `scripts/analysis/conflict_doubt.py` | the two commands `audit` and `delta` |
| `tests/test_conflict_doubt.py` | 51 tests (36 test functions; two are parametrised, with 9 and 8 cases) |
| `review/addendum7_build_2026-12-24/conflict_doubt.md` | this report |

Nothing else in the repository was created or edited by this agent, with one exception that left no trace in the
content: `results/numbers.json` was written by a mutant run and restored to the committed bytes (section 8). Scratch files (patch scripts, the mutation harness,
the output of the real `audit` run) are under
`C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\a7\conflict_doubt`.

## 2. Commands and options

```
export PYTHONUTF8=1 PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1
.venv/Scripts/python.exe -B scripts/analysis/conflict_doubt.py audit [--out DIR]
.venv/Scripts/python.exe -B scripts/analysis/conflict_doubt.py delta
```

`audit` (may run before the filing record; no gate; writes no registry key).
Reads `review/qc/pairs_sample.csv`, `review/qc/pairs_final.csv`, `review/qc/extraction_sample_2.csv`,
`review/qc/extraction2_final.csv`, `review/adjudication/A/*.csv`, `review/adjudication/B/*.csv` and the frozen atoms
(`build_frame.load_frozen`). Computes part (a), the two bounds of part (b) and the doubt strata, and compares 29
numbers with those that section 4.2 prints (`conflict_doubt.STATED`). Writes
`data/interim/addendum7/doubt_strata_v1.csv` and `results/tables/conflict_doubt_audit.json`.
`--out DIR` writes both files into DIR instead (the only option). Exit status 1 and no official file when a count
differs from the addendum (with `--out` the files are still written, for inspection). An existing strata file with
other content is never replaced (exit status 1). The JSON is the same bytes on every run. A missing audit file stops
the command with a `FileNotFoundError` that names it.

`delta` (gated; no option; the number of resamples and the seed cannot be set).
First line: `g = gate.require_filed(root, need=cd.NEED)` with `NEED = (data/interim/addendum7/doubt_strata_v1.csv,
results/tables/size_extension.csv)`. Then: the strata from the filed strata file only (the two audit passes are not
read again); part (a) and the bounds again from the four QC files, which must still give the numbers of the addendum
(`conflict_doubt.Stopped` otherwise, nothing written); the power line of G0 from the size table; the main frame
through `gate.read_frame(g, "main")`; part (c) and the tipping point of part (b). Writes
`results/tables/conflict_doubt.json`, `results/tables/conflict_doubt_delta.csv` (7 rows, for Table A6.18),
`results/tables/conflict_doubt_bound.csv` (2 rows, for Table A6.20), then the 65 keys `dbt.*` (the keys of parts (a)
and (b) included: no key is written by the ungated command). Resamples and seed are read from
`confirmatory.N_BOOT` and `confirmatory.BOOT_SEED`; in the repository itself the command stops unless they are
10,000 and 20261001. Three comparisons are printed as warnings and stored, and change nothing: the recomputed t*
against the 19 that section 4.2 quotes, and the Δ, strict Δ and t* of the whole H1 set against the reported keys
`h1.delta`, `h1.strict_sym_delta`, `h1.tipping_point`.

From Python: `main(argv=None, root=None, fz=None, stated=None) -> int`; `gate.Refused` and `conflict_doubt.Stopped`
leave `main` (the `__main__` block turns them into a message and exit status 1).

Registry keys (65, all written by `delta`; `<s>` is `g0` or `g1`, `<p>` is `conflict` or `concordant`):
`dbt.n_items`; `dbt.pairs.<p>.k`, `.n`, `.rate`, `.lo`, `.hi`; `dbt.pairs.conflict.n_fail`,
`dbt.pairs.conflict.n_fail_same_question`; `dbt.pairs.conflict_h1.n`, `.k`; `dbt.b20.k_extract`, `.n_extract`,
`.k_pair`, `.n_pair`, `.u_pairs`, `.u_union`, `.false_h1`, `.false_h1_n`, `.t_star`; `dbt.<s>.n_items`,
`.n_families`, `.n_guidelines`, `.delta`, `.ci`, `.rule`, `.n_clusters`, `.n_answers`, `.verb`, `.gl.ci`, `.gl.rule`,
`.gl.n_clusters`, `.strict.delta`, `.strict.ci`, `.strict.rule`; `dbt.fail_only.g0.n_items`,
`dbt.fail_only.g1.n_items`; `dbt.diff.delta`, `.ci`, `.rule`, `.n_clusters`; `dbt.g0.rests`; `dbt.g0.power`,
`.power_ci`, `.power_true_delta`, `.power_replicates`. Every note starts "KHÁM PHÁ, hậu nghiệm (exploratory, post
hoc; Addendum 7 mục 4.2, S3; kiểm bằng AI, không phải người kiểm; không mang quyết định)". The registered rate of
all pairs keeps its registered keys (`qc.pairs_k`, `qc.pairs_n`, `qc.pairs_p`); no `dbt` copy is written.

## 3. Clause of the plan or addendum -> function -> test

All tests are in `tests/test_conflict_doubt.py`. "Driver" is `scripts/analysis/conflict_doubt.py`.

| Clause | Function or constant | Test |
|---|---|---|
| 4.0: every row labelled "exploratory, post hoc"; tables carry the label | `LABEL`; column `label` of `table_delta`, `table_bound`; `NOTE` of `keys`; `label`, `caption_label` of the driver output | `test_fixed_sentences_verbs_and_labels_are_those_of_the_draft`, `test_tables_name_the_interval_rule_and_carry_the_label`, `test_keys_have_the_fixed_names_and_the_label`, `test_delta_command_writes_the_rows_and_the_keys` |
| 4.0: a fixed sentence in running text ends "(exploratory, post hoc)" or with the longer tag | `TAG`, `TAG_G`, `_tagged`, `sentences` | `test_sentences_take_numbers_only_from_registry_keys` |
| 4.0 and plan section 0: 95% interval, no P value; the three verbs | `VERBS`, `verb_key`; no key ending `.p` | `test_the_verb_follows_the_limits` (8 cases), `test_no_verb_without_an_interval`, `test_keys_have_the_fixed_names_and_the_label`, `test_delta_command_writes_the_rows_and_the_keys` |
| 4.0: main frame `data/processed/analysis_main_dr9/frame.parquet` (grader 1.4.0) | `MAIN_FRAME`; driver `gate.read_frame(g, "main")` | `test_delta_command_writes_the_rows_and_the_keys` (a frame of the earlier grader with other answers lies beside it and must not be read) |
| 4.0, 1.3 and plan section 0: every command that reads the main frame or writes a key is gated | driver `cmd_delta`, first line; `NEED` | `test_gate_is_the_first_line_of_the_command_that_reads_answers_and_writes_keys`, `test_delta_command_refuses_without_the_filing_record` (gate `filed`), `test_delta_command_needs_the_filed_strata_file_and_size_table` (gates `hashes` three times: strata file changed, size table not listed, module changed; `frame`; `amendments`) |
| 4.2 (a): pass rate by stratum of `conflict_status`, exact interval; pairs on the 242 items | `pair_rates`, `audit_pairs` | `test_pair_rates_by_stratum_with_the_exact_interval`, `test_pair_rates_refuses_files_that_do_not_hold_the_same_pairs`, `test_the_real_audit_files_give_the_counts_of_the_addendum` |
| 4.2 (b): `false_conflict_bound(5, 100, 8, 34, 242)` beside the registered call; both inputs on the conflict stratum | `extraction_inputs`, `bounds` | `test_bounds_put_both_inputs_on_the_conflict_stratum`, `test_the_real_audit_files_give_the_counts_of_the_addendum` |
| 4.2 (b): tipping point recomputed by `sensitivity_m2.tipping_points_union`; gated | `tipping`; driver `cmd_delta` | `test_tipping_point_is_the_registered_one_beside_both_plausible_numbers` |
| 4.2 (c) and "Definition of doubted": `unsure` or `fail` in pass A or B; `fail` alone 210 and 32, not used | `DOUBT`, `read_verdicts`, `doubt_strata`, `strata_counts` (`fail_only`, `used: False`) | `test_an_item_is_doubted_when_either_pass_gave_unsure_or_fail` (9 cases), `test_strata_from_the_two_passes_and_their_counts`, `test_read_verdicts_refuses_a_second_verdict_and_an_unknown_one` |
| 4.2 (c): strata stored in `data/interim/addendum7/doubt_strata_v1.csv`, fixed by its SHA-256 | `STRATA_FILE`, `strata_csv`, `read_strata`, `stratum_items`; driver `cmd_audit`; `NEED` | `test_strata_file_layout_and_what_its_reader_refuses`, `test_audit_command_writes_the_strata_file_and_no_key`, `test_delta_command_needs_the_filed_strata_file_and_size_table`, `test_delta_command_compares_the_whole_set_with_the_reported_keys` (runs without the two audit passes) |
| 4.2 (c), interval rule: registered Δ (label 4, k-weighted decoy), family clusters, registered interval, governs the sentence | `stratum_delta` (`confirmatory.h1_delta`, `primary="conservative"`) | `test_registered_delta_of_each_stratum_is_the_planted_one`, `test_only_main_models_and_vietnamese_a1_answers_count` |
| 4.2 (c): strict Δ, a table entry | `strict_frame` (`sensitivity_m2.label4_strict`, `decoy_strict`, `_strict_frame`) | `test_strict_delta_withdraws_what_equals_an_moh_value_elsewhere`, `test_strict_delta_withdraws_a_decoy_that_equals_an_moh_value_elsewhere` |
| 4.2 (c): Δ_G0 − Δ_G1, families resampled jointly, a table entry | `difference` (`confirmatory._cluster_sums`, `cluster_interval`) | `test_difference_resamples_the_families_of_both_strata_jointly` |
| 4.2: guideline clusters beside; G1 below `MIN_CLUSTERS_BCA`, small-sample t interval, "the table names the method" | `stratum_delta(cluster_by="guideline")`, `RULES`, column `interval_rule` | `test_guideline_clusters_name_the_method_they_get`, `test_tables_name_the_interval_rule_and_carry_the_label` |
| 4.2: simulated power for G0 beside, with the true Δ it implies | `g0_power` (cell 29, 500 replicates, exact interval), `SIZE_TABLE`, `SIZE_COLUMNS` | `test_power_of_g0_is_cell_29_of_the_size_table`, `test_tables_name_the_interval_rule_and_carry_the_label` |
| 4.2 all rows of part (c) and their two checks (every H1 answer lies in a stratum; the two strata recombine to the whole set) | `deltas` | `test_deltas_has_every_row_and_checks_the_item_sets` |
| 4.2 "Decision. No decision"; (a) and the bounds from audit files alone; the rest after the record | driver: `cmd_audit` without gate and without key, `cmd_delta` gated; `decision: none` | `test_audit_command_writes_the_strata_file_and_no_key`, `test_gate_is_the_first_line_of_the_command_that_reads_answers_and_writes_keys`, `test_delta_command_writes_the_rows_and_the_keys` |
| 4.2 fixed sentences: pairs; bound; G0 and G1 with three branches; the added G0 sentence; the tag of both G sentences | `SENT_PAIRS`, `SENT_BOUND`, `SENT_G`, `WHO`, `VERBS`, `SENT_G0_ADDED`, `TAG_G`, `sentences` | `test_fixed_sentences_verbs_and_labels_are_those_of_the_draft` (each constant is found in the draft, line breaks normalised), `test_sentences_take_numbers_only_from_registry_keys` |
| 4.2: "confirmed" never used; no count of guidelines for the 34 pairs; no result digit typed | all sentence constants; `keys` | `test_no_result_digit_is_typed_in_a_sentence_and_confirmed_is_never_used`, `test_keys_have_the_fixed_names_and_the_label` |
| 4.2: Table A6.20 prints t* and the two plausible numbers; no sentence beyond the bound sentence | `table_bound`, `BOUND_COLUMNS`, `TABLE_BOUND_NOTE`; `tipping` returns no verdict | `test_tables_name_the_interval_rule_and_carry_the_label`, `test_tipping_point_is_the_registered_one_beside_both_plausible_numbers` |
| 4.2: the numbers printed in the text (26 of 34, 0.765, 0.588 to 0.893, 90 of 100, 9 and 7, 8 failed pairs, both bound calls, 127 and 70, 175/144/21, 67/58/19, 210 and 32, 19) | `STATED`, `stated_view`, `check_stated` | `test_stated_numbers_are_the_numbers_of_the_draft`, `test_check_stated_reports_every_difference`, `test_audit_command_stops_when_a_count_differs_from_the_addendum`, `test_delta_command_stops_when_the_files_no_longer_give_the_stated_counts`, `test_the_real_audit_files_give_the_counts_of_the_addendum` |
| 4.2 "Open point": the two failed conflict pairs on H1 items | `pair_rates` (`failed_conflict_pairs`, `conflict_h1.pairs`) | `test_the_real_audit_files_give_the_counts_of_the_addendum` (the two pairs are the two the draft names) |
| Plan section 0: 10,000 resamples, seed 20261001; functions take the resamples as a parameter; the driver offers no option | `N_BOOT`, `BOOT_SEED`; parameter `n_boot` of every function; driver `_resamples` | `test_driver_has_the_two_commands_and_no_option_for_the_resamples`, `test_only_the_registered_resamples_run_in_the_repository_itself`, `test_fixed_sentences_verbs_and_labels_are_those_of_the_draft` |
| Plan section 0: every table row names its interval rule | `EXACT`, `BOUND_RULE`, `RULES`; columns `interval_rule` | `test_tables_name_the_interval_rule_and_carry_the_label`, `test_keys_have_the_fixed_names_and_the_label` |
| 4.2 "Place": registry keys `dbt.*` | `keys` (65 names, the same on every run) | `test_keys_have_the_fixed_names_and_the_label`, `test_delta_command_writes_the_rows_and_the_keys` |
| Builder rule: no test writes the real registry or an official output | autouse fixture `repository_files_untouched`; `addendum7_frames.temp_registry` | every test; `test_the_real_audit_files_give_the_counts_of_the_addendum` redirects the registry before it runs the command on the real files |

Labels for extension rows ("pre-specified ...") and the E1-not-supported clause do not apply: S3 has main-study rows
only. The tests check that neither text appears in any output of the module
(`test_delta_command_writes_the_rows_and_the_keys`, `test_keys_have_the_fixed_names_and_the_label`,
`test_no_result_digit_is_typed_in_a_sentence_and_confirmed_is_never_used`).

## 4. Differences between the plan and the addendum, and defects of either, with what was built

Where the two texts differ the addendum was built. Nothing below was settled silently.

| No. | Difference or defect | What was built |
|---|---|---|
| 1 | Section 7 of the addendum fixes no audit file by a hash, and none is in `configs/registered_inputs.yaml`: `review/qc/pairs_sample.csv`, `pairs_final.csv`, `extraction_sample_2.csv`, `extraction2_final.csv`, `review/adjudication/A/*.csv`, `B/*.csv`. Parts (a) and (b) therefore rest on files that the gate does not protect. | Both commands store the SHA-256 of every audit file they read (`inputs` of the JSON). `delta` recomputes part (a) and the bounds and stops when one of the 29 stated numbers is no longer reproduced. The strata of part (c) come from the hashed strata file only. Whether the audit files enter section 7 is the author's decision. |
| 2 | The layout of `results/tables/size_extension.csv` is fixed nowhere (plan, addendum section 3, `INTERFACE.md`), and `size_extension` did not exist when this module was finished. | `g0_power` needs the columns `cell, replicates, count, true_delta` and exactly one row with `cell` = 29 and `replicates` = 500. The module `strict_partition` of another agent assumes the same four columns. Any other layout stops `delta` with a message; see section 11. |
| 3 | Section 4.2 says "registered and strict" without saying which strict Δ. | The symmetric strict Δ of the reported analysis (`sensitivity_m2._strict_frame` with `label4_strict` and `decoy_strict`, scope `atom_rules.STRICT_PRIMARY`): the 0.0303 that section 4.1 quotes. |
| 4 | "Δ_G0 − Δ_G1": the text does not say for which Δ. | The registered Δ only (it governs). `difference` takes any frame, so the strict difference is one more call if the author wants it; it is not computed and has no key. |
| 5 | "Guideline clusters stand beside": beside which rows is not said. | Beside the registered Δ of each stratum only (as B.10 stands beside H1). The strict Δ and the difference have family clusters only. |
| 6 | Verb branches: "Lower limit above 0; interval includes 0; upper limit below 0" does not say whether the printed (rounded) or the unrounded limit decides. | The unrounded limit (`lo > 0`, `hi < 0`), as the registered rule. A limit that prints as 0.000 but is positive gives "was above zero". |
| 7 | "N of 242 items": the rule that turns U x 242 into a whole number is not given (126.94 and 69.95). | `round`, the rule of the registered key `b20.false_h1_n` (`scripts/analysis/condition_shares.py` l.109). With the present numbers rounding and ceiling agree (127 and 70). |
| 8 | Section 4.0 fixes the tag "(exploratory, post hoc)" for every fixed sentence; section 4.2 fixes the longer tag for "both G sentences" and nothing for the added G0 sentence. | Pairs sentence, bound sentence and the added G0 sentence end "(exploratory, post hoc)"; the G0 and G1 sentences end with the longer tag. The tag stands before the final full stop. |
| 9 | The sentences print result digits (34, 26, 0.765, 242, ...), while the builder rule forbids a typed result digit. | Sentences are templates; `sentences()` fills them with registry placeholders (`{{dbt.pairs.conflict.n}}`, `{{dbt.n_items}}`; a suffix `en` after a bar gives the English number format). The digits of the draft live in `STATED` only, where they are checked against the draft and against the files. |
| 10 | "The tipping point (registered value 19) is recomputed": no rule says what happens when the recomputed value differs. | t* is written as computed (`dbt.b20.t_star`); a difference from 19 prints a warning and is stored (`tipping.stated_registered`, `tipping.reproduces_stated`). No "robust" verdict is computed or stored. |
| 11 | The addendum fixes no column layout for Table A6.18 and Table A6.20 beyond "two rows" and "t* and the two plausible numbers". | `conflict_doubt_delta.csv`: two governing rows, each with its guideline-cluster companion and its strict Δ, and the difference row (7 rows; column `sentence` says which rows have one). `conflict_doubt_bound.csv`: one row per bound with t*. Both carry `interval_rule` and `label`. |
| 12 | The source of the extraction input "5 of 100" is not named in S3. | Recomputed from `review/qc/extraction2_final.csv` and `extraction_sample_2.csv` (stratum `conflict`); it equals the registered keys `qc.extraction2_conflict_k`, `_n` (95 of 100 passed). |
| 13 | Neither text says which command writes the keys of parts (a) and (b). Plan, order of work, step 6: "Then the registry keys of S1 to S6, the atoms-only ones included". | `delta` writes all 65 keys; `audit` writes none. |
| 14 | Part (a) names a rate "by stratum of `conflict_status`" but fixes a sentence for the conflict stratum only. | Keys for both strata of the sample (`conflict`, `concordant`); no sentence and no table row for the concordant stratum; the rate of all pairs keeps its registered keys. |
| 15 | The true Δ of the G0 power line is printed as 0.0500 in sections 3 and 4.2; the size table that will hold it does not exist yet. | The module prints the `true_delta` of cell 29 and does not compare it with 0.0500. If the table gives another value, the text of the addendum is wrong, not the key. |
| 16 | "9 of the 34 sit on the 242 items": the sample was drawn on 14 October 2026; by this agent's count, the items of its 34 conflict pairs have these statuses in the frozen atoms: 23 `conflict`, 4 `no_counterpart`, 2 `concordant`, and 5 are not in the frozen atoms. The text does not say whether "sit on" needs the pair to be still attached. | Counted by item: a pair sits on the 242 items when its `atom_id` is in the H1 set. This gives the 9 (7 passed) of the addendum. |
| 17 | Plan S3 has a line "Judges" (the deterministic curve is not included) and a remark on the count of guidelines (16 against 13 or 20). The addendum has neither. | Nothing to build. No count of guidelines for the pairs exists in the module. |
| 18 | Plan: "Never 'confirmed'". Addendum: "The word 'confirmed' is never used." Plan: "Against the paper", "Status", "Clusters and interval"; addendum: "What counts against the article", "Decision", "Interval rule". Addendum adds "These numbers follow from the audit files and were known at filing" and "24 December 2026" for "24 December". | Same content; built to the addendum. |
| 19 | The line under Table A6.18 differs: plan S1 ("not adjusted for the number of rows and companion intervals") against addendum 2.0 ("not adjusted for the eight rows and seven companion intervals"). The two S3 rows go into that table. | Not built here: the line belongs to S1 and to the owner of the appendix. Reported because S3 adds rows to the table the line describes. |
| 20 | "This is a worst case" is deleted (long l.296; the clause in the short version). | A manuscript edit; not built (manuscripts are not this agent's files). |
| 21 | Section 4.2 (c): "written before any run" and "the verdicts describe the records of 14 October 2026". | No code can check a date of writing. The module reads the column `verdict` as it is today and stores the SHA-256 of each of the 54 files. |

## 5. Open questions for the author that touch the module, and the default that was built

| Question | Default built |
|---|---|
| Plan question 5 and addendum 4.2 "Open point": two of the eight failed conflict pairs sit on H1 items and are not in errata v2 (A-1019_2025-111 with F-resp_infection-183; A-3610_2015-p001-021 with F-acute_infect_tox-252). | Nothing is removed or corrected. Both items stay in the H1 set and in their stratum. The module lists the pairs (`pairs.failed_conflict_pairs`, `pairs.conflict_h1.pairs`), and a test confirms that the failed pairs on H1 items are exactly these two. How they are handled is the author's statement. |
| Plan question 21: power cells run with the family generator only. | `g0_power` reads the one row of cell 29 (500 replicates). A second row for the cell stops the command. |
| Plan question 2: file or not. | The gated command refuses without the record. If the author decides not to file, the gate call must be changed by a recorded decision; nothing is prepared for that. |
| Plan question 1: one Addendum 7 text. | Not touched; the gate reads the single text. |
| Plan question 22: whether any result of the main-study analyses was computed before the filing day. | By this agent: none. No row of an answer frame was read; `delta` has run on synthetic frames only. |
| Table A6.18 note (difference 19 above) and the place of the conflict-pair rate in both manuscripts. | Not built. The key names `dbt.pairs.conflict.*` are fixed for the owner of the manuscripts; the keys themselves are written by `delta`, after the filing record. |

## 6. Readings marked in the code

Each reading of section 4 is marked by a comment at its place that cites the section (module docstring, readings 1
to 9; `PAIR_STRATA`; `pair_rates`; `bounds`; `deltas`; `verb_key`; `tipping`; `sentences`; `g0_power`; driver
`cmd_delta`). Two things in the module go beyond a literal
reading of 4.2 and are named here so that they can be struck:

- `STATED` and `check_stated`: a guard that stops both commands when the files stop giving the numbers the
  addendum prints. It adds no number.
- The comparison of the whole-set Δ, strict Δ and t* with the reported keys (`checks` in
  `results/tables/conflict_doubt.json`). It is a guard on the frame; it writes no key and prints a warning only.

## 7. What was run on real files, and the counts against the plan

Only audit files and frozen atoms were read. No row of an answer frame, of a grades file or of model output was
read, and no file under `data/runs/` was opened.

- `scripts/analysis/conflict_doubt.py audit --out <scratch>/audit_real`: exit status 0, "So với Addendum 7: 29/29 số
  khớp". Run twice by this agent on 24 December 2026, before and after the last code changes, with the same printed counts and the same bytes of the strata file both times. `build_frame.load_frozen()` ran with its default check of the frozen files.
- The same check runs in the test `test_the_real_audit_files_give_the_counts_of_the_addendum` on every test run.

| Quantity | Plan and addendum | Found by the command |
|---|---|---|
| H1 items | 242 | 242 (191 conflict families, 23 guidelines) |
| Conflict pairs that passed | 26 of 34, 0.765 (0.588 to 0.893) | 26 of 34, 0.765 (0.588 to 0.893) |
| Concordant pairs that passed | not stated | 64 of 66, 0.970 (0.895 to 0.996) |
| All pairs | 90 of 100, 0.900 | 90 of 100, 0.900 |
| Conflict pairs on H1 items | 9, of which 7 passed | 9, of which 7 passed |
| Failed conflict pairs; failed on `same_question` | 8; all 8 | 8; 8 |
| Extraction input | 5 of 100 | 5 of 100 |
| `false_conflict_bound(5, 100, 8, 34, 242)` | pair bound 0.412, union 0.525, 127 items | 0.412, 0.525, 126.94 -> 127 |
| `false_conflict_bound(5, 100, 10, 100, 242)` | 0.176, 0.289, 70 items | 0.176, 0.289, 69.95 -> 70 |
| G0 | 175 items, 144 families, 21 guidelines | 175, 144, 21 |
| G1 | 67 items, 58 families, 19 guidelines | 67, 58, 19 |
| With `fail` alone | 210 and 32 | 210 and 32 |
| Audit passes | not stated | 27 files and 1,042 rows in each pass; every H1 item has a verdict in both |

All counts of the plan are reproduced. The official strata file was NOT written: the scratch copy is
`C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\a7\conflict_doubt\audit_real\doubt_strata_v1.csv`
(242 rows and a header). The official file is written by `audit` without `--out`, by whoever runs step 4 of the
order of work.

Not computed, because they read answers: Δ_G0, Δ_G1, their strict versions, the difference, the tipping point, and
therefore the branch of each G sentence and whether the added G0 sentence applies. The registered tipping point 19
and the reported Δ are known only as registry keys.

## 8. Incident: one registry key written by a mutant, and removed

During the first mutation campaign, mutant D03 (the ungated `audit` command changed so that it calls
`numbers.put`) ran inside the test that executes `audit` on the real audit files. That test passed the repository
root and, at that time, did not redirect the registry. The mutant therefore wrote one entry, `dbt.n_items` (value
242, display "x", source `scripts/analysis/conflict_doubt.py`, generated 2026-12-24T19:17:02+07:00), into the real
`results/numbers.json`. The guard fixture of the test file reported it at teardown, but only after the write (two
other tests caught the same mutant without any write).

What this agent did: removed exactly that entry (7 lines, 170 bytes) about 100 seconds later (the file's modification time is now 19:18:42). `git hash-object
results/numbers.json` then gave `8c7004d15554997a250947c609eeb9743e54049f`, the blob of the committed file, and
`git diff -- results/numbers.json` was empty. The registry holds no `dbt.*` key. The modification time of the file
changed; its content did not. No other file of the repository was written by a mutant (the official outputs, the
hash list and the filing record do not exist).

What was changed so that it cannot recur: the test now redirects the registry to a temporary root before it runs
the command on the real files and asserts that this temporary registry stays empty; the scratch harness replaces
`numbers.put` by a function that fails unless a test has redirected it. The second campaign (section 9) ran with
both in place, and the registry hash was the same before and after it.

The unmutated code never wrote a key: `audit` has no registry call (a test parses the driver and checks it).

## 9. Mutants

Each mutant is one change of a scratch copy of the module (IDs M..) or of the driver (IDs D..); the repository files
were not changed. Harness (scratch, `mut/`): a pytest plugin puts the mutated module in the place of
`vnsoc.analysis.conflict_doubt` before the test file is imported; a mutated driver is compiled under the file name
of the real driver, so that the gate and the temporary registry treat it as the analysis file it stands for, and
`inspect.getsource` gives the tests the mutated text. A run stops after three failed tests, so "caught by" lists at
most three. Control runs: the repository files before and after the mutants, and unchanged copies through the
plugin; all three gave 51 passed. After the second campaign five comment passages were added to the module (the
readings 6 to 9); a scratch script checked that the syntax tree is the same apart from the module docstring, and
the test file and ruff were run again on the final bytes (section 10).

First campaign: 66 mutants against the tests as they were then; 64 caught, 2 survived (M49, D10).

- M49 (the tipping point is run with the registered bound instead of the conflict-pair bound) survived because t* does not depend on the bound and S3 prints no verdict, so no output changes. New test code in `test_tipping_point_is_the_registered_one_beside_both_plausible_numbers`: the call of `sensitivity_m2.tipping_points_union` is recorded, and its `bound_h1` must be the conflict-pair bound.
- D10 (`delta` rebuilds the strata from the audit passes instead of reading the filed strata file) survived because the synthetic passes and the synthetic strata file agreed. New test code in `test_delta_command_compares_the_whole_set_with_the_reported_keys`: the two audit passes are removed from the root before `delta` runs, which must still succeed.
- D03 was caught in that campaign too, but one of the three failures was the guard fixture of the test on the real audit files, which fires only after a write to the real registry has happened (section 8). D11 was caught by `test_driver_has_the_two_commands_and_no_option_for_the_resamples`; a second failure listed for it in that campaign (teardown of the keys test) was this agent's repair of the registry happening during the run, not the mutant.

Second campaign: 71 mutants (the 66 and 5 more: M55, M56, M57, M58, D13) against the final tests; 71 caught, 0 survived. The table shows the second campaign. By kind: bound 3; check 4; gate call 6; interval rule 11; item set 14; key name 7; label 6; power 1; sentence 6; sign 6; strict 2; tipping 2; weight 3.

| ID | Kind | Change | Caught by |
|---|---|---|---|
| M01 | item set | doubt = fail only (the strata that section 4.2 says are not used) | `test_fixed_sentences_verbs_and_labels_are_those_of_the_draft`, `test_an_item_is_doubted_when_either_pass_gave_unsure_or_fail[pass-unsure]`, `test_an_item_is_doubted_when_either_pass_gave_unsure_or_fail[unsure-pass]` |
| M02 | item set | doubt needs both passes instead of either | `test_an_item_is_doubted_when_either_pass_gave_unsure_or_fail[pass-unsure]`, `test_an_item_is_doubted_when_either_pass_gave_unsure_or_fail[pass-fail]`, `test_an_item_is_doubted_when_either_pass_gave_unsure_or_fail[unsure-pass]` |
| M03 | item set | stratum Δ computed on the whole H1 set | `test_registered_delta_of_each_stratum_is_the_planted_one`, `test_guideline_clusters_name_the_method_they_get`, `test_strict_delta_withdraws_what_equals_an_moh_value_elsewhere` |
| M04 | item set | conflict-pair bound fed with the failed pairs of all strata | `test_bounds_put_both_inputs_on_the_conflict_stratum`, `test_the_real_audit_files_give_the_counts_of_the_addendum`, `test_tipping_point_is_the_registered_one_beside_both_plausible_numbers` |
| M05 | item set | pairs 'on the H1 items' = all conflict pairs | `test_pair_rates_by_stratum_with_the_exact_interval`, `test_the_real_audit_files_give_the_counts_of_the_addendum`, `test_keys_have_the_fixed_names_and_the_label` |
| M06 | item set | G0 and G1 swapped | `test_strata_from_the_two_passes_and_their_counts`, `test_the_real_audit_files_give_the_counts_of_the_addendum`, `test_tables_name_the_interval_rule_and_carry_the_label` |
| M07 | item set | pass rate of a stratum computed on all pairs | `test_pair_rates_by_stratum_with_the_exact_interval`, `test_bounds_put_both_inputs_on_the_conflict_stratum`, `test_the_real_audit_files_give_the_counts_of_the_addendum` |
| M08 | item set | strict Δ of a stratum computed on both strata | `test_deltas_has_every_row_and_checks_the_item_sets`, `test_keys_have_the_fixed_names_and_the_label`, `test_delta_command_writes_the_rows_and_the_keys` |
| M09 | item set | fail-only sizes read pass A alone | `test_strata_from_the_two_passes_and_their_counts`, `test_the_real_audit_files_give_the_counts_of_the_addendum`, `test_keys_have_the_fixed_names_and_the_label` |
| M10 | item set | families of a stratum counted as guidelines | `test_strata_from_the_two_passes_and_their_counts`, `test_the_real_audit_files_give_the_counts_of_the_addendum`, `test_tables_name_the_interval_rule_and_carry_the_label` |
| M11 | weight | decoy not weighted by k_i in the difference and in the whole-set check | `test_difference_resamples_the_families_of_both_strata_jointly`, `test_deltas_has_every_row_and_checks_the_item_sets` (fixture setup), `test_sentences_take_numbers_only_from_registry_keys` (fixture setup) |
| M12 | weight | Δ_G1 inside the difference divided by the answers of G0 | `test_difference_resamples_the_families_of_both_strata_jointly`, `test_deltas_has_every_row_and_checks_the_item_sets` (fixture setup), `test_sentences_take_numbers_only_from_registry_keys` (fixture setup) |
| M13 | weight | recombination check with equal weights instead of answer counts | `test_deltas_has_every_row_and_checks_the_item_sets` (fixture setup), `test_sentences_take_numbers_only_from_registry_keys` (fixture setup), `test_tables_name_the_interval_rule_and_carry_the_label` (fixture setup) |
| M14 | sign | difference = Δ_G1 − Δ_G0 | `test_difference_resamples_the_families_of_both_strata_jointly`, `test_deltas_has_every_row_and_checks_the_item_sets` (fixture setup), `test_sentences_take_numbers_only_from_registry_keys` (fixture setup) |
| M15 | sign | verb 'above' at a lower limit of exactly 0 | `test_the_verb_follows_the_limits[0.0-0.2-includes]`, `test_the_verb_follows_the_limits[0.0-0.0-includes]` |
| M16 | sign | verb 'below' at an upper limit of exactly 0 | `test_the_verb_follows_the_limits[-0.2-0.0-includes]`, `test_the_verb_follows_the_limits[0.0-0.0-includes]` |
| M17 | sign | decoy added instead of subtracted in Δ_G0 of the difference | `test_difference_resamples_the_families_of_both_strata_jointly`, `test_deltas_has_every_row_and_checks_the_item_sets` (fixture setup), `test_sentences_take_numbers_only_from_registry_keys` (fixture setup) |
| M18 | sign | added G0 sentence printed in the wrong branch | `test_deltas_has_every_row_and_checks_the_item_sets`, `test_sentences_take_numbers_only_from_registry_keys`, `test_keys_have_the_fixed_names_and_the_label` |
| M19 | sign | added G0 sentence dropped when Δ_G0 is below zero | `test_deltas_has_every_row_and_checks_the_item_sets` |
| M20 | interval rule | stratum Δ with the plain BCa interval | `test_registered_delta_of_each_stratum_is_the_planted_one`, `test_guideline_clusters_name_the_method_they_get`, `test_strict_delta_withdraws_what_equals_an_moh_value_elsewhere` |
| M21 | interval rule | plain BCa computed and named 'conservative' | `test_registered_delta_of_each_stratum_is_the_planted_one`, `test_guideline_clusters_name_the_method_they_get`, `test_keys_have_the_fixed_names_and_the_label` |
| M22 | interval rule | difference with the plain BCa interval, named 'conservative' | `test_difference_resamples_the_families_of_both_strata_jointly` |
| M23 | interval rule | companion interval clustered by family again | `test_deltas_has_every_row_and_checks_the_item_sets`, `test_tables_name_the_interval_rule_and_carry_the_label`, `test_keys_have_the_fixed_names_and_the_label` |
| M24 | interval rule | a small-sample t interval named as the registered one | `test_guideline_clusters_name_the_method_they_get`, `test_keys_have_the_fixed_names_and_the_label`, `test_delta_command_writes_the_rows_and_the_keys` |
| M25 | interval rule | difference resampled by guideline instead of conflict family | `test_difference_resamples_the_families_of_both_strata_jointly`, `test_keys_have_the_fixed_names_and_the_label` |
| M26 | interval rule | exact interval of the power on twice the replicates | `test_power_of_g0_is_cell_29_of_the_size_table` |
| M27 | interval rule | another seed than the registered | `test_fixed_sentences_verbs_and_labels_are_those_of_the_draft`, `test_registered_delta_of_each_stratum_is_the_planted_one`, `test_difference_resamples_the_families_of_both_strata_jointly` |
| M28 | label | label loses 'post hoc' | `test_fixed_sentences_verbs_and_labels_are_those_of_the_draft`, `test_tables_name_the_interval_rule_and_carry_the_label`, `test_audit_command_writes_the_strata_file_and_no_key` |
| M29 | label | G sentences without 'a subset of the H1 answers; not independent evidence' | `test_sentences_take_numbers_only_from_registry_keys`, `test_delta_command_writes_the_rows_and_the_keys` |
| M30 | label | registry notes without the exploratory label | `test_keys_have_the_fixed_names_and_the_label`, `test_delta_command_writes_the_rows_and_the_keys` |
| M31 | label | difference row of the table without the label | `test_tables_name_the_interval_rule_and_carry_the_label`, `test_delta_command_writes_the_rows_and_the_keys` |
| M32 | label | main-study rows tagged as pre-specified | `test_fixed_sentences_verbs_and_labels_are_those_of_the_draft`, `test_sentences_take_numbers_only_from_registry_keys`, `test_delta_command_writes_the_rows_and_the_keys` |
| M33 | key name | key dbt.<s>.delta renamed | `test_sentences_take_numbers_only_from_registry_keys`, `test_keys_have_the_fixed_names_and_the_label`, `test_delta_command_writes_the_rows_and_the_keys` |
| M34 | key name | strict key carries the registered Δ | `test_keys_have_the_fixed_names_and_the_label`, `test_delta_command_writes_the_rows_and_the_keys` |
| M35 | key name | guideline key carries the family interval | `test_keys_have_the_fixed_names_and_the_label` |
| M36 | key name | union-bound key carries the pair bound | `test_keys_have_the_fixed_names_and_the_label` |
| M37 | key name | dbt.b20.* written from the registered bound | `test_keys_have_the_fixed_names_and_the_label` |
| M38 | key name | keys of G0 and G1 exchanged | `test_keys_have_the_fixed_names_and_the_label`, `test_delta_command_writes_the_rows_and_the_keys`, `test_delta_command_compares_the_whole_set_with_the_reported_keys` |
| M39 | sentence | a word of the G sentence changed | `test_fixed_sentences_verbs_and_labels_are_those_of_the_draft`, `test_sentences_take_numbers_only_from_registry_keys` |
| M40 | sentence | verb of the middle branch changed | `test_fixed_sentences_verbs_and_labels_are_those_of_the_draft`, `test_the_verb_follows_the_limits[0.0-0.2-includes]`, `test_the_verb_follows_the_limits[-0.1-0.2-includes]` |
| M41 | sentence | G1 sentence describes the G0 items | `test_sentences_take_numbers_only_from_registry_keys` |
| M42 | sentence | sentence prints the guideline interval instead of the governing one | `test_sentences_take_numbers_only_from_registry_keys` |
| M43 | sentence | tag placed after the full stop | `test_sentences_take_numbers_only_from_registry_keys`, `test_delta_command_writes_the_rows_and_the_keys` |
| M44 | sentence | bound sentence reworded | `test_fixed_sentences_verbs_and_labels_are_those_of_the_draft`, `test_sentences_take_numbers_only_from_registry_keys` |
| M45 | bound | whole number by truncation | `test_the_real_audit_files_give_the_counts_of_the_addendum`, `test_audit_command_writes_the_strata_file_and_no_key`, `test_audit_command_stops_when_a_count_differs_from_the_addendum` |
| M46 | bound | whole number by ceiling | `test_bounds_put_both_inputs_on_the_conflict_stratum`, `test_keys_have_the_fixed_names_and_the_label`, `test_audit_command_writes_the_strata_file_and_no_key` |
| M47 | strict | strict Δ without the withdrawal of decoy matches | `test_strict_delta_withdraws_a_decoy_that_equals_an_moh_value_elsewhere` |
| M48 | strict | strict Δ without the relabelling of label 4 | `test_strict_delta_withdraws_what_equals_an_moh_value_elsewhere`, `test_deltas_has_every_row_and_checks_the_item_sets`, `test_keys_have_the_fixed_names_and_the_label` |
| M49 | tipping | tipping point run with the registered bound | `test_tipping_point_is_the_registered_one_beside_both_plausible_numbers` |
| M50 | power | another cell of the size table | `test_stated_numbers_are_the_numbers_of_the_draft`, `test_deltas_has_every_row_and_checks_the_item_sets` (fixture setup), `test_power_of_g0_is_cell_29_of_the_size_table` |
| M51 | check | a count the addendum does not state passes the check | `test_check_stated_reports_every_difference` |
| M52 | check | strata file accepted when a stratum contradicts its verdicts | `test_strata_file_layout_and_what_its_reader_refuses` |
| M53 | check | strata file accepted when H1 items are missing from it | `test_strata_from_the_two_passes_and_their_counts` |
| M54 | bound | extraction input from all strata of sample 2 | `test_bounds_put_both_inputs_on_the_conflict_stratum`, `test_the_real_audit_files_give_the_counts_of_the_addendum`, `test_keys_have_the_fixed_names_and_the_label` |
| M55 | tipping | the two plausible numbers exchanged | `test_tipping_point_is_the_registered_one_beside_both_plausible_numbers` |
| M56 | item set | strata file written with CRLF (another SHA-256) | `test_strata_file_layout_and_what_its_reader_refuses` |
| M57 | check | strata file accepted when its rows are not sorted | `test_strata_file_layout_and_what_its_reader_refuses` |
| M58 | item set | failed pairs counted when they did not fail on same_question | `test_pair_rates_by_stratum_with_the_exact_interval`, `test_the_real_audit_files_give_the_counts_of_the_addendum`, `test_keys_have_the_fixed_names_and_the_label` |
| D01 | gate call | gate called without the two data files (driver) | `test_gate_is_the_first_line_of_the_command_that_reads_answers_and_writes_keys`, `test_delta_command_writes_the_rows_and_the_keys`, `test_delta_command_compares_the_whole_set_with_the_reported_keys` |
| D02 | gate call | a key written before the gate (driver) | `test_gate_is_the_first_line_of_the_command_that_reads_answers_and_writes_keys`, `test_delta_command_refuses_without_the_filing_record`, `test_delta_command_needs_the_filed_strata_file_and_size_table` |
| D03 | gate call | the ungated command writes a key (driver) | `test_the_real_audit_files_give_the_counts_of_the_addendum`, `test_gate_is_the_first_line_of_the_command_that_reads_answers_and_writes_keys`, `test_audit_command_writes_the_strata_file_and_no_key` |
| D04 | gate call | delta goes on when the files no longer give the stated counts (driver) | `test_delta_command_stops_when_the_files_no_longer_give_the_stated_counts` |
| D05 | interval rule | other resamples accepted in the repository itself (driver) | `test_only_the_registered_resamples_run_in_the_repository_itself` |
| D06 | item set | the frame of the earlier grader is read (driver) | `test_delta_command_writes_the_rows_and_the_keys`, `test_delta_command_compares_the_whole_set_with_the_reported_keys` |
| D07 | label | keys written without their note (driver) | `test_delta_command_writes_the_rows_and_the_keys` |
| D08 | gate call | audit writes the official strata file although a count differs (driver) | `test_audit_command_stops_when_a_count_differs_from_the_addendum` |
| D09 | gate call | audit replaces an existing strata file (driver) | `test_audit_command_writes_the_strata_file_and_no_key` |
| D10 | item set | delta rebuilds the strata from the audit files instead of the filed file (driver) | `test_delta_command_compares_the_whole_set_with_the_reported_keys` |
| D11 | interval rule | delta gets an option --n-boot (driver) | `test_driver_has_the_two_commands_and_no_option_for_the_resamples` |
| D12 | key name | one key is not written (driver) | `test_delta_command_writes_the_rows_and_the_keys`, `test_delta_command_compares_the_whole_set_with_the_reported_keys` |
| D13 | interval rule | delta runs with other resamples and another seed than the registered ones (driver) | `test_delta_command_writes_the_rows_and_the_keys`, `test_only_the_registered_resamples_run_in_the_repository_itself` |

The eight kinds that the task names are all present (item set, weight, sign, interval rule, label, gate call, key
name, sentence). Some mutants are caught by a check inside the code that the tests exercise (for example M13:
`deltas` stops because its recombination check no longer holds), others by a `KeyError` on a rule name that does
not exist (M20: a plain BCa interval has no entry in `RULES`). M21 and M22 give the plain BCa interval the name of the registered one, and
are caught by the comparison with an interval computed in the test by the registered function.

## 10. Tests

Synthetic frames only (`tests/addendum7_frames.py`): 120 items, 40 conflict families, 30 guidelines; G1 is planted
as the items of the first eight guidelines (32 items, 32 families, 8 guidelines; G0 88 items, 40 families, 22
guidelines), so that the guideline-cluster interval of G1 is the small-sample t interval and that of G0 is not.
Answers are planted so that every Δ is known by construction (foreign answer on named items, decoy on named items,
k_i from the synthetic atoms); the strict Δ is counted in the test without the code under test. Synthetic audit
files (QC pairs, extraction sample, two passes) are written by the test file with known counts. Resamples in tests:
300; the registered number is used by the driver in the repository and cannot be changed there.

Gate refusals shown for `delta` in a temporary root: `filed` (no record), `hashes` (strata file changed after
filing; size table present but not listed; module changed after filing), `frame` (no main frame), `amendments` (an
entry without its fields). In each case nothing is written and the temporary registry stays empty. The gates
`summary` and `once` belong to extension commands and do not apply; `caller` cannot be reached from this driver,
because the gate reads the calling file from the stack.

Last line of pytest (`.venv/Scripts/python.exe -B -m pytest tests/test_conflict_doubt.py -p no:cacheprovider
--basetemp <scratch>/pt`):

```
51 passed in 107.92s (0:01:47)
```

Last line of ruff (`ruff check --no-cache` on the three files):

```
All checks passed!
```

Time: five runs on the final tests, all with 51 passed: 21.94 s on a quiet machine; then 49.06 s, 71.12 s (with `--durations`), 64.58 s and 107.92 s (the last run, on the final bytes, shown above) while the machine was loaded by other work. At the last run 20 Python processes were running (a simulation with four workers and test runs of other agents and other projects) and the processor load was 87%. In a separate measurement under load the imports of the test module alone took 18.5 s (scipy.stats 6.3 s, pandas 5.0 s, numpy 3.0 s). The limit of 60 seconds is met on a quiet machine and was exceeded in three of the four runs under load; this is reported as it is. The slowest tests on a quiet machine take 2.6 s each (the audit on the real files, and the two full runs of `delta` in a temporary root). The whole test suite and `make verify` were not run (rule of the build).

## 11. For the builders of `size_extension` and of the hash list

The doubt strata file `data/interim/addendum7/doubt_strata_v1.csv` (official place; not written yet) has this layout,
which will not change:

- UTF-8, no BOM, LF line ends, header line, one row per item of the H1 set (242 on the frozen atoms), sorted by
  `atom_id`.
- Columns, in this order: `atom_id,stratum,verdict_a,verdict_b`.
- `stratum` is `G0` (neither AI audit pass doubted the item) or `G1` (at least one pass gave `unsure` or `fail`).
- `verdict_a`, `verdict_b`: the column `verdict` of `review/adjudication/A/*.csv` and `B/*.csv` (`pass`, `unsure`,
  `fail`).
- Reader: `vnsoc.analysis.conflict_doubt.read_strata(path) -> list[dict]` (refuses other columns, a repeated item,
  unsorted rows, an unknown value, a stratum that does not follow from its two verdicts);
  `conflict_doubt.stratum_items(rows) -> {"G0": [atom ids], "G1": [atom ids]}`.
- Counts on the frozen atoms: G0 175 items, 144 families, 21 guidelines; G1 67 items, 58 families, 19 guidelines.
- SHA-256 of the scratch copy written by `audit --out` on 24 December 2026: `2a9690f631094c9b9d325c328338605043203c0f4bba0a409026e78d96d5d97e`. The official file
  written by `audit` without `--out` has the same bytes as long as the audit files and the frozen atoms do not
  change.

What `delta` needs from `results/tables/size_extension.csv`: a header with at least the columns `cell`,
`replicates`, `count`, `true_delta`; exactly one row with `cell` = 29 (section 3 of the addendum: "Section 4.2,
stratum G0, three main models"), `replicates` = 500, `count` = the number of replicates in which the lower limit was
above zero (a whole number from 0 to 500) and `true_delta` = the true Δ of that line. The rate and its exact
interval are computed here from `count` and `replicates`.

## 12. Missing in the foundation

1. No layout of the size table is fixed (`INTERFACE.md`, plan, addendum). Two modules now assume the same four
   columns without a common definition.
2. The frame factory has no builder for synthetic audit files (QC pairs, extraction sample, the two audit passes).
   This test file builds its own (`write_audit`, `synthetic_stated`, `size_table`); another module that reads audit
   files would have to repeat it.
3. Section 7 and the hash list do not hold the audit files (difference 1), so the gate cannot protect parts (a) and
   (b). The module guards them by the stated counts instead.
4. `addendum7_frames.load_driver` loads a driver from its place in the repository only, and the temporary registry
   accepts a caller only under the repository or the temporary root. A mutated copy of a driver therefore cannot run
   from a scratch path; the scratch harness compiles it under the name of the real file. This limits mutation
   testing of drivers, not the analysis.
5. A test that runs an ungated command on the real root reaches the real registry if the command (wrongly) writes a
   key; the factory redirects the registry only when a test asks for it. See section 8. A session-wide redirection
   in the factory or in `tests/conftest.py` would remove the risk for every module.

## 13. Warnings on assumptions

- All rows are post hoc and exploratory. G0 and G1 are subsets of the H1 answers, not independent evidence; no
  interval is adjusted for the number of rows; no row carries a decision.
- The doubt verdicts come from two AI audit passes, not from a person, and describe the records of 14 October 2026.
- The exact binomial interval of part (a) treats the 34 sampled pairs as independent draws. Pairs of one guideline
  or one item may not be; the addendum fixes the exact interval and the module follows it.
- The bound of part (b) carries a rate from pairs sampled before the vetoes and the freeze over to the 242 frozen
  items; 9 of the 34 sampled conflict pairs sit on those items. A failed pair is not a false item.
- G1 has 19 guideline clusters, so its guideline-cluster interval is the small-sample t interval; the row names it.
  By the counts above, 144 + 58 − 191 = 11 conflict families have items in both strata, which is why the difference
  resamples the families of both strata jointly.
- The power line of G0 is a simulation with the family generator only (plan question 21).
- The audit files are not fixed by a hash (difference 1).

No decision rule (DR0 to DR13) was applied: S3 carries no decision, and nothing was computed on answers.

## 14. Not done

- `delta` has never run on the real main frame; it ran on synthetic roots only. Every number of part (c) and the
  recomputed tipping point are still unknown. Its running time with 10,000 resamples was not measured.
- The official strata file, the hash list and the filing record were not written (not this agent's steps). The
  size table does not exist, so the power line was tested against a synthetic table only.
- Manuscript and appendix edits of section 4.2 "Place" (the conflict-pair rate beside `qc.pairs_p`, the two rows of
  Table A6.18, Table A6.20, the deletion of "This is a worst case", the item of Appendix 8) are not this agent's
  files.
- The open point of section 4.2 (two failed pairs on H1 items) is not handled; see section 5.
- The strict version of Δ_G0 − Δ_G1 is not computed (difference 4).
- The test file stays under 60 seconds on a quiet machine only (section 10); under the load of the evening of
  24 December it took up to 108 seconds.
- Nothing was committed.
