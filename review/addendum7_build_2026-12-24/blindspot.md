# Addendum 7 build: module `blindspot` (S5, the blind-spot test)

24 December 2026. Written by an AI agent (Claude). No person has checked this report or the code it describes.
Where this report says "checked" or "tested", an automated test or a command of the agent did it.

Plan: `review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md`, section S5, section 0 and "Order of work".
Addendum draft: `review/method_upgrade_2026-12-23/addendum7_draft_stored.md`, sections 1.3, 2.0, 2.3, 2.4, 4.0, 4.5
and 7. Where the two differ the addendum governs. Addendum 7 is a draft; it is not filed.

**No result exists.** The two commands were not run on any answer frame: the gate refuses them (there is no filing
record), and the agent read no row of an answer frame or of model output. Every number in this report is a count of
frozen atoms, a count of keys or tests, a design constant of the addendum, or a value that was already in the
registry. Numbers that came from the synthetic frames of the factory are not results and none is given as one.

## 1. Files

| File | What it is | State |
|---|---|---|
| `src/vnsoc/analysis/blindspot.py` | functions only; no gate, no `put`, no file read | new, 967 lines |
| `scripts/analysis/blindspot.py` | the commands `main` and `extension` | new, 156 lines |
| `tests/test_blindspot.py` | 44 test functions, 87 cases, synthetic frames only | new, 1,090 lines |
| `review/addendum7_build_2026-12-24/blindspot.md` | this report | new |

Nothing that existed before was changed. Nothing was committed. The gate, the factory, the fixtures, the registered
files, the plan and the addendum draft were not edited. No file was created in `configs/`, `prereg/` or `results/`.

## 2. Commands and options

```
PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe -B scripts/analysis/blindspot.py main
PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe -B scripts/analysis/blindspot.py extension [--rerun "REASON"]
```

| Command | First statement | Reads | Writes | Options |
|---|---|---|---|---|
| `main` | `g = gate.require_filed(root)` | frozen frame (`gate.read_frame(g, "frozen")`), main frame (`gate.read_frame(g, "main")`), the keys `a5.lang.*` of `results/numbers.json`, the frozen atoms (`build_frame.load_frozen()`), `configs/addendum5.yaml` | `results/addendum7/blindspot_main.json`; 201 keys `bs.*` | none |
| `extension` | `g = gate.extension_gate(OUT_EXT, a.rerun, root)` | `results/extension/summary.json` (through the gate: `core_models`, `confirmatory.E1.supported`), the graded tables (`gate.read_frame(g, "extension")`, `gate.read_frame(g, "outcomes")`), the frozen atoms, `configs/addendum5.yaml`, `configs/extension.yaml` (developers) | `results/extension/blindspot.json` (with `run_once`); 226 keys `ext.bs.*` for the nine core models and five developers (the number of keys depends only on the models and their developers) | `--rerun REASON` |

- Neither command has an option, an environment variable or a default that changes the number of resamples. Both pass
  `bootstrap_b` (10,000) and `boot_seed` (20261001) of `configs/addendum5.yaml`; `blindspot.check_config` refuses a
  config in which these, `small_cluster_min` (20), `ci_level` (0.95), the block `a57` or `a54.decoy_min` (10) differ
  from what section 2.3 states.
- Both commands check the registered files they rest on (`src/vnsoc/analysis/addendum5.py`, `configs/addendum5.yaml`,
  `src/vnsoc/analysis/extension.py`, `configs/extension.yaml`) with `vnsoc.run.engine.verify_registered` before a frame
  is read.
- `main` writes nothing unless C_u on the frozen frame reproduces all 20 keys `a5.lang.*` to 0.001
  (`blindspot.NotReproduced` otherwise). A missing key counts as not reproduced.
- `extension` raises `blindspot.Mismatch`, before anything is written, when `summary.json` holds no E1 verdict, when a
  model of E1 has no row in the graded table, or when the strict flags computed here differ from
  `outcomes.foreign_s` / `outcomes.decoy_ks` of the registered grading step.
- `extension` prints the fixed sentence, the J sentence and, where they apply, the two lines of "What would count
  against the article" under the heading `COUNTS AGAINST THE ARTICLE`. A result against the article is written to the
  output and the registry like any other.
- `gate.Refused` is not caught inside the commands; only the `__main__` block turns it into the exit message.

## 3. Clause of the plan or addendum -> function -> test

"A" = addendum draft, "P" = plan. Functions are in `vnsoc.analysis.blindspot` unless a driver is named. Tests are in
`tests/test_blindspot.py`.

| Clause | Function or constant | Test |
|---|---|---|
| A 2.3 Estimands: pairs (model, item) on the H1 items at A1; ρ_g; C_u = ρ_doc − ρ_undoc; C_d = ρ_strict − ρ_decoy; J = ρ_moh − ρ_doc | `status_frame`, `pair_frame`, `analysed`, `shares`, `CONTRASTS`, `contrast`, `contrasts` | `test_pairs_groups_and_shares_equal_the_planted_ones`, `test_contrasts_equal_the_planted_differences_of_shares`, `test_config_is_the_block_the_addendum_states` |
| A 2.3 Pairs: status `analysed` of `persistence_status`, unchanged, with the block `a57` | `A57_BLOCK`, `check_config`, `status_frame` | `test_config_is_the_block_the_addendum_states`, `test_pairs_groups_and_shares_equal_the_planted_ones` |
| A 2.3 Groups by the Vietnamese answer: doc = 3 or 4; undoc = 5; moh = 1 or 2 | `with_groups` (and the check against the groups of `persistence_status`) | `test_pairs_groups_and_shares_equal_the_planted_ones`, `test_groups_must_be_those_of_persistence_status` |
| A 2.3 strict = label 4 and `label4_strict` true; decoy = label 5 with `decoy_match` and `decoy_strict` true | `strict_flags`, `with_groups` | `test_strict_flags_come_from_the_registered_functions_and_are_merged_on_model_and_item`, `test_a_decoy_match_that_states_an_moh_value_of_elsewhere_is_not_a_decoy_pair`, `test_no_answer_is_in_two_groups_of_one_contrast` |
| A 2.3 Decoy matches with label 3 or 4 are left out and counted | `with_groups` (`decoy_l34`), row 3 | `test_pairs_groups_and_shares_equal_the_planted_ones`, `test_no_answer_is_in_two_groups_of_one_contrast` |
| A 2.3 No answer is in two groups of one contrast | `with_groups` (raises `Mismatch`) | `test_no_answer_is_in_two_groups_of_one_contrast` |
| A 2.3 Flags from the greedy short rows, merged on (model, atom_id) | `strict_flags`, `with_groups` | `test_strict_flags_come_from_the_registered_functions_and_are_merged_on_model_and_item`, `test_groups_must_be_those_of_persistence_status` (a pair is counted once) |
| A 2.3 Data and A 2.0 "Models and grader": the models that E1 uses; the tables of the registered grading step | driver `cmd_extension` (`g["summary"]["core_models"]`), `extension_frame`, `check_outcomes` | `test_extension_command_refusals_in_the_fixed_order`, `test_extension_command_runs_once_and_writes_the_rows_and_sentences` |
| A 2.3 Functions, unchanged: one call of `paired_diff_ci(cl, kept × g1, g1, kept × g0, g0, B, seed, min_clusters)` per contrast, with B, seed and m of `configs/addendum5.yaml` | `contrast`, `resamples`, `check_config` | `test_interval_is_one_call_of_the_addendum5_function_on_all_analysed_pairs` (family, guideline), `test_config_is_the_block_the_addendum_states` |
| A 2.3 Interval rule: the Addendum 5 BCa interval on cluster sums, not the conservative rule, "and the table says so" | `contrast`, `RULE_BCA`, `RULE_NOT_CONSERVATIVE`, `_rule`, `table_layout` | `test_the_rule_is_bca_of_addendum5_not_the_conservative_rule`, `test_analysis_holds_every_row_with_its_label_and_interval_rule`, `test_table_layout_names_frame_label_and_rule_of_each_row` |
| A 2.3 Governing row: family clusters; companion row: guideline clusters | `contrast(by=...)`, `analysis` (`governing`, `companion`), `ROLE` | `test_interval_is_one_call_of_the_addendum5_function_on_all_analysed_pairs`, `test_analysis_holds_every_row_with_its_label_and_interval_rule` |
| A 2.3 `an` holds all analysed pairs, not only those of the two groups; below 20 clusters the method differs | `contrast` | `test_clusters_are_those_of_all_analysed_pairs_not_of_the_two_groups`, `test_fewer_than_twenty_clusters_switch_the_registered_function_to_t` |
| A 2.3 "With guideline clusters, the interval included zero." | `CLAUSE_GUIDELINE`, `sentences` | `test_sentences_with_tag_and_conditional_clauses`, `test_fixed_text_is_in_the_addendum_draft` |
| A 2.3 Minimum for C_d: at least 10 decoy pairs; below it "not estimated (n pairs)" and the sentence fixed for that case | `DECOY_MIN`, `contrasts`, `not_estimated_n`, `contrast_sentence` | `test_c_d_needs_at_least_ten_decoy_pairs` (9 against 10 pairs), `test_keys_of_a_contrast_that_is_not_estimated`, `test_every_branch_of_the_fixed_sentence` |
| A 2.3 Exact 95% interval of ρ_decoy at the minimum: 0.31 wide (10 of 10: 0.69 to 1.00), 0.63 wide (5 of 10: 0.19 to 0.81) | `exact_interval`, `minimum_statement`, `MINIMUM_STATED`, `MINIMUM_NOTE` | `test_exact_binomial_widths_are_those_the_addendum_states` |
| A 2.3 Decision: "No decision." | `DECISION` | `test_fixed_text_is_in_the_addendum_draft`, `test_e1_not_supported_clause_and_what_counts_against_the_article` |
| A 2.3 Fixed sentences: both; one above and the other including zero; one above and the other below; C_d not estimated (recurred or did not recur); neither | `S_BOTH`, `S_ONE_ZERO`, `S_ONE_BELOW`, `S_NOT_ESTIMATED`, `S_NEITHER`, `contrast_sentence` | `test_every_branch_of_the_fixed_sentence` (12 pairs of states), `test_fixed_text_is_in_the_addendum_draft` |
| A 2.3 Each sentence ends with the tag "(pre-specified in Addendum 7; not independent of the main results)" | `TAG_EXT`, `tagged` | `test_sentences_with_tag_and_conditional_clauses`, `test_extension_command_runs_once_and_writes_the_rows_and_sentences` |
| A 2.3 and A 2.0 "Nine" is replaced by the number of models analysed | `number_word` | `test_no_sentence_without_c_u_and_number_words`, `test_extension_command_runs_once_and_writes_the_rows_and_sentences` (three models) |
| A 2.3 J: "at most a weak signal" only if the interval includes 0 and its upper limit is below 0.10; "a signal" only if the lower limit is above 0; otherwise the interval alone | `S_J`, `J_WEAK_UPPER`, `j_sentence` | `test_j_sentence_rules` |
| A 2.3 "For the three main models the registry gives J on the frozen frame as ..." | `J_REGISTRY`, `reproduce_a57` (`j.from_registry`) | `test_a57_reproduction_compares_every_key_to_the_tolerance`, `test_fixed_text_is_in_the_addendum_draft` |
| A 2.3 Barred: "replicated", "confirmed", "first", any link to the RQ3 result | `BARRED`, `_checked` | `test_no_sentence_holds_a_barred_word_or_a_link_to_rq3` |
| A 2.3 and A 2.4 If E1 is not supported: "E1 was not supported; this result does not change that." | `CLAUSE_E1`, `sentences`; driver reads `confirmatory.E1.supported` | `test_e1_not_supported_clause_and_what_counts_against_the_article`, `test_extension_command_refusals_in_the_fixed_order` (no verdict), `test_extension_command_runs_once_and_writes_the_rows_and_sentences` |
| A 2.3 "The difference varied between developers." | `CLAUSE_DEVELOPERS`, `sentences`, `by_developer` | `test_sentences_with_tag_and_conditional_clauses` |
| A 2.3 What would count against the article | `AGAINST_NEITHER`, `AGAINST_J`, `sentences` (`counts_against_the_article`), driver print | `test_e1_not_supported_clause_and_what_counts_against_the_article` |
| A 2.3 Supplementary table: nine rows in this order, no sentence of its own | `SUPPLEMENTARY`, `analysis` (`supplementary`, `supplementary_rows`), `table_layout` | `test_supplementary_table_has_nine_rows_in_the_order_of_the_addendum`, `test_analysis_holds_every_row_with_its_label_and_interval_rule` |
| Row 1: by developer, pooled pairs, a developer with an empty group left out and named, t on developers minus 1 | `by_developer`, `t_on_developers`, `RULE_DEVELOPERS` | `test_row1_developer_value_is_the_contrast_on_the_pooled_pairs_of_its_models`, `test_row1_t_interval_and_left_out_developers` |
| Row 2: pairs excluded, by reason and group | `excluded` | `test_row2_pairs_excluded_by_reason_and_group` |
| Row 3: decoy matches with label 3 or 4 left out (count) | `with_groups` (`decoy_l34`), `analysis` | `test_pairs_groups_and_shares_equal_the_planted_ones`, `test_analysis_holds_every_row_with_its_label_and_interval_rule` |
| Row 4: an English answer without a value counted as changed | `no_value_as_changed` | `test_row4_an_english_answer_without_a_value_counts_as_changed`, `test_row4_adds_a_pair_only_under_every_clause_of_its_rule` |
| Row 5: English to Vietnamese; row 6: A0 to A1; groups and flags by the answer the pair starts from | `STEPS`, `pair_frame(step=...)`, `_variant` | `test_rows5_and_6_groups_and_flags_follow_the_answer_the_pair_starts_from` (two cases), `test_config_is_the_block_the_addendum_states` |
| Row 7: by value kind (num, bp, schedule, drugs, cat), sizes, two shares, contrast, no interval, "not estimated" for an empty group | `KINDS`, `by_value_kind`, `NOT_ESTIMATED`, `RULE_NONE` | `test_row7_by_value_kind_has_no_interval_and_names_an_empty_group` |
| Row 8: `addendum5.a54` on a config copy with `set: in_h1` and the models analysed; "not applicable" | `config_copy`, `confidence`, `NOT_APPLICABLE` | `test_row8_a54_on_a_config_copy_with_the_h1_set_and_the_models_analysed` |
| Row 9: `addendum5.a58` on a config copy with the models analysed | `config_copy`, `cooccurrence` | `test_row9_a58_on_a_config_copy_with_the_models_analysed` |
| A 2.3 "The contrast is named C, not B." | `DEFINITION`, the key stems `c_u`, `c_d` | `test_supplementary_table_has_nine_rows_in_the_order_of_the_addendum`, `test_other_fixed_words_are_in_the_addendum_draft` |
| A 2.3 Place: Table A6.22 with the line of section 2.0 under it | `TABLE`, `TABLE_NOTE`, `table_layout` | `test_fixed_text_is_in_the_addendum_draft`, `test_table_layout_names_frame_label_and_rule_of_each_row` |
| A 2.0 Verbs: "was above zero", "was not distinguishable from zero", "was below zero" | `VERBS`, `state` | `test_states_and_verbs` |
| A 2.0 Label "pre-specified, not independent of the main results" | `LABEL_EXT`, `LABEL` | `test_analysis_holds_every_row_with_its_label_and_interval_rule`, `test_key_names_and_counts`, `test_extension_command_runs_once_and_writes_the_rows_and_sentences` |
| A 2.0 "Every table row names its interval rule" | `_rule`, `table_layout` | `test_table_layout_names_frame_label_and_rule_of_each_row` |
| A 2.0 and A 1.3 Each driver runs once, after E1 to E4; a second run needs a stated reason, stored with the results | driver `cmd_extension`: `gate.extension_gate(OUT_EXT, a.rerun, root)`, `"run_once": g["run_once"]` | `test_extension_command_runs_once_and_writes_the_rows_and_sentences`, `test_extension_command_refusals_in_the_fixed_order`, `test_commands_call_the_gate_first_and_have_no_option_for_the_resamples` |
| A 4.0 Label "exploratory, post hoc"; every command that reads the main frame is gated | `LABEL_MAIN`; driver `cmd_main`: `gate.require_filed(root)` | `test_main_command_is_refused_without_the_filing_record`, `test_main_command_reproduces_a57_then_writes_the_main_model_rows`, `test_key_names_and_counts` |
| A 4.5 Frames: rows on the main frame (grader 1.4.0); C_u on the frozen frame reproduces the `a5.lang.*` keys to 0.001; the table names the frame of each row | `reproduce_a57`, `require_a57`, `a57_keys`, `A57_TOL`, `FRAME`, `STATUS_A57`, `LABEL_A57`; driver `cmd_main` | `test_a57_reproduction_compares_every_key_to_the_tolerance` (0.0009 passes, 0.0011 fails), `test_main_command_reproduces_a57_then_writes_the_main_model_rows`, `test_main_command_writes_nothing_when_a57_is_not_reproduced` (shifted, missing, none), `test_table_layout_names_frame_label_and_rule_of_each_row` |
| A 4.5 and A 1.1 The point value of J for these models was knowable before this plan | `J_KNOWN`, `J_REGISTRY`, key `bs.frozen.j` | `test_a57_reproduction_compares_every_key_to_the_tolerance`, `test_table_layout_names_frame_label_and_rule_of_each_row` |
| A 4.5 Functions and interval rule of section 2.3 with the three main models, also in the config copies of rows 8 and 9; keys `bs.*`; no sentence | `analysis(kind="main")`, `main_developers`, `config_copy`, `build_keys`, `key_names` | `test_analysis_holds_every_row_with_its_label_and_interval_rule`, `test_key_names_and_counts`, `test_main_command_reproduces_a57_then_writes_the_main_model_rows` |
| P S5 "New files": keys `ext.bs.*`, `bs.*` | `PREFIX`, `build_keys`, `key_names` | `test_key_names_and_counts` (201, 202 and 226 names), `test_other_fixed_words_are_in_the_addendum_draft` |
| Builder rules: the gate first in every command; no option for the resamples; functions only in the module | drivers `cmd_main`, `cmd_extension` | `test_commands_call_the_gate_first_and_have_no_option_for_the_resamples` |
| Builder rules: no test writes the real registry, the hash list, the record or an output of the repository | fixture `repository_untouched`, helper `_root` | every test (autouse), `test_the_registry_of_the_tests_keeps_the_caller_rule` |

## 4. Registry keys

No key was written. The names are fixed by `blindspot.key_names(kind, models, developer)` before any answer is read
and `build_keys` writes exactly these (tested). Prefix `ext.bs` (extension) and `bs` (main models).

| Family (after the prefix) | Content |
|---|---|
| `.label`, `.n_models`, `.n_pairs`, `.n_analysed`, `.n_clusters`, `.gl.n_clusters` | label of every row; counts; family and guideline clusters of the analysed pairs |
| `.n_<g>`, `.rho_<g>` for g in moh, doc, undoc, strict, decoy | group size and share |
| `.<c>`, `.<c>_ci`, `.<c>_verb`, `.gl.<c>_ci` for c in c_u, c_d, j | governing row (family clusters), its verb, and the companion interval (guideline clusters) |
| `.dev.<c>`, `.dev.<c>_ci`, `.dev.<c>_n`, `.dev.<c>_left_out`, `.dev.<developer>.<c>` for c in c_u, c_d | row 1 |
| `.excl.<reason>.<n, moh, doc, undoc, strict, decoy, none>` for reason in missing, no_value, no_parsed | row 2 |
| `.n_decoy_l34` | row 3 |
| `.noval.n_added`, `.noval.n_analysed`, `.noval.<c>`, `.noval.<c>_ci` | row 4 |
| `.envi.n_analysed`, `.envi.<c>`, `.envi.<c>_ci`; `.a0a1.*` likewise | rows 5 and 6 |
| `.kind.<kind>.n_<g>`, `.kind.<kind>.rho_<g>`, `.kind.<kind>.c_u`, `.kind.<kind>.c_d` | row 7 (g in doc, undoc, strict, decoy) |
| `.conf.n_rows`, `.conf.n_with_logprob`, `.conf.missing_l1` to `_l5`, `.conf.auroc_f`, `_u`, `_d` with `_ci`, `.conf.<model>.auroc_*` | row 8 |
| `.xmodel.*` and `.xmodel.en.*` (21 each) | row 9 |
| `ext.bs.branch`, `ext.bs.sentence`, `ext.bs.j_branch`, `ext.bs.j_sentence` | extension only: the fixed sentences with tag and clauses |
| `bs.frozen.j` | main only: point value of J on the frozen frame |

Counts of names: 201 `bs.*` for the three main models; 226 `ext.bs.*` for nine core models of five developers; 202
for three models of two developers (the synthetic case of the tests). A contrast that is not estimated keeps its keys:
the point key holds the display ("not estimated (n pairs)"), the interval key "—", the verb key "not estimated".
The frozen-frame C_u row of Table A6.22 uses the existing keys `a5.lang.diff` and `a5.lang.diff_ci`; no new key
repeats them.

## 5. Differences between the plan and the addendum, defects of either, and what was built

Each entry says what the text leaves open or states in two ways, and what the code does. A code comment cites the
section at each of these places. None of them was settled by a person.

1. **Line under Table A6.22: three wordings.** A 2.0: "The intervals of this section are 95% intervals, one per row,
   not adjusted for the eight rows and seven companion intervals. No row carries a decision." P S5 "Place": "The
   intervals are 95% intervals, one per row, not adjusted for the number of rows and companion intervals. No row
   carries a decision." A 2.3 "Place" points to "the line of section 2.0". Built: the wording of A 2.0 (`TABLE_NOTE`).
   Under a table "of this section" reads oddly, and the main-model rows of the same table belong to section 4, which
   the count "eight rows and seven companion intervals" does not cover.
2. **Where the tag stands.** "Each ends '(pre-specified in Addendum 7; not independent of the main results)'" does
   not say whether the tag comes before or after the full stop. Built: `sentence (tag).` (`tagged`).
3. **Order of the clauses and the J sentence.** Built: sentence with tag, then the guideline clause, then the
   developers clause, then the E1 clause. A 2.3 says "the sentence of this section is followed by" the E1 clause
   (singular); the section has two sentences (the contrast sentence and the J sentence). Built: the E1 clause follows
   each of the two when it is printed.
4. **Guideline clause with two contrasts.** The clause has no subject ("With guideline clusters, the interval included
   zero."). With both contrasts above zero and only one guideline interval including zero, the reader cannot tell
   which. Built: one clause if any contrast whose family interval is above zero has a guideline interval that is not;
   the contrasts concerned are stored in the output (`clause_guideline_for`), not in the sentence. A 2.0 counts the
   guideline interval of J among the companion intervals "each with a conditional clause", so the clause also follows
   the J sentence "a signal" when the guideline interval of J is not above zero.
5. **"Includes zero" for the clauses.** P and A say the guideline interval "is not" above zero in one place and
   "included zero" in the clause; the developers rule says "includes zero". Built: the clause is printed when the
   interval is not above zero (it includes zero or lies below it). No developers clause when there is no t interval
   (fewer than two developers with both groups).
6. **A 2.4 "no companion clause is added" when E1 is not supported.** Read as the companion clause of sections 2.2
   and 6.3 (the one reporting rule added to the E1 sentence). Built: when E1 is not supported, the sentence of section
   2.3 keeps its own conditional clauses (guideline, developers) and is followed by the E1 clause. The other reading
   would remove a caveat from the sentence; the author decides.
7. **No fixed sentence when C_u cannot be estimated** (an empty doc or undoc group). Built: no sentence; the key
   `ext.bs.sentence` then holds an empty display and `ext.bs.branch` holds `c_u_not_estimated`.
8. **No fixed display when there are at least 10 decoy pairs but no strict pair.** Built: C_d is "not estimated (no
   strict pair)" and the sentence is the one for "C_d not estimated".
9. **Minimum for C_d in the supplementary rows.** The text counts the 10 decoy pairs once. Built: rows 4, 5 and 6
   apply the minimum to their own pairs; rows 1 and 7 print C_d only when C_d is estimated on all pairs.
10. **Row 1 for the main models.** `configs/models.yaml` names no developer. Built: each main model stands for itself
    (three values, t on two degrees of freedom) (`main_developers`). A 4.5 says only "the three main models in the
    place of the core models".
11. **Row 2 "by reason and group".** Reason: the status of `persistence_status` (missing, no_value, no_parsed). Group:
    by the label of the answer the pair starts from (moh, doc, undoc, with strict as part of doc and decoy as part of
    undoc, and `none` for label 6 or no label). `persistence_status` gives no group to an excluded pair, so the
    grouping by label is this module's.
12. **Rows 4 to 6: interval.** "Groups and calls as in the governing rows": built with family clusters only; no
    guideline companion for these rows.
13. **Row 8, P against A.** P: "`models` = the models analysed (extension: the core models analysed; main study: the
    three main models)"; A 2.3: "the core models analysed", A 4.5 adds the main models. Same content. Built: the
    models analysed. Per-model AUROC keys are written as well ("not applicable" for a model without a recorded
    log-probability; "not estimated" for a model without a pair).
14. **Row 9.** The values per pair of models that `addendum5.a58` returns are in the output file only, not in the
    registry; the pooled Vietnamese and English cells are keys.
15. **Frozen-frame rows of Table A6.22.** The C_u row on the frozen frame uses the existing keys `a5.lang.diff` and
    `a5.lang.diff_ci`; its label is "registered A5.7 value" (a phrase of A 4.5, not a label that the draft fixes).
    `bs.frozen.j` is a new key for a value that the registry already implied (`a5.lang.rho_moh` minus
    `a5.lang.rho_doc`); it is labelled "exploratory, post hoc".
16. **Exact binomial interval.** Implemented (`exact_interval`, Clopper-Pearson) and used only to recompute the two
    widths that A 2.3 states. No exact interval of the observed ρ_decoy is printed: the text fixes no such field.
17. **`level`.** The call that the text writes has no `level` argument. Built: `level=ci_level` of
    `configs/addendum5.yaml` (0.95, the default of `paired_diff_ci`), checked by `check_config`.
18. **Resamples: plan against the interface of this build.** `INTERFACE.md`, rule 13, says a driver passes
    `confirmatory.N_BOOT` and `confirmatory.BOOT_SEED`; P S5 and A 2.3 name `bootstrap_b` and `boot_seed` of
    `configs/addendum5.yaml`. Built: the config values, as the addendum says; a test asserts that they equal the two
    constants.
19. **A check that neither text asks for.** `check_outcomes`: the strict flags computed here must equal
    `outcomes.foreign_s` and `outcomes.decoy_ks > 0` of the registered grading step on the three cells the rows start
    from. The extension command therefore reads `outcomes.parquet` as well as `frame.parquet`. It can only stop the
    command; it changes no number.
20. **Output files.** Neither text names them. Built: `results/addendum7/blindspot_main.json` and
    `results/extension/blindspot.json`.
21. **Sentence keys and number formats.** `ext.bs.j_sentence` contains the design constant "0.10" of the fixed
    sentence. A manuscript must use `{{ext.bs.sentence}}` and `{{ext.bs.j_sentence}}` without a format filter that
    rewrites decimal separators.
22. **One model.** With one model analysed the fixed sentence would read "In one further models". Not handled: the
    addendum fixes the plural.
23. **Files the commands depend on that carry no hash.** `src/vnsoc/analysis/sensitivity_m2.py`, `atom_rules.py`,
    `confirmatory.py`, `build_frame.py`, `results_main.py` and `src/vnsoc/numbers.py`. A 7 names the first five as
    "used unchanged" and leaves to the author whether they enter `configs/addendum7.yaml`. The commands pass no
    `need=` to the gate.
24. **Citations.** P S5 names two arXiv items to be used only after `scripts/verify_citations.py` passes. The module
    cites nothing and the agent contacted no outside service.

## 6. Open author questions that touch the module, and the default built

| Question of the plan | Default built |
|---|---|
| 13, "S5 frames": main-model rows on the grader 1.4.0 frame, A5.7 reproduced on the frozen frame, C_u on the main frame labelled post hoc. "Confirm." | Built as the plan states. `main` reads both frames; nothing is written unless the frozen-frame C_u reproduces the 20 keys `a5.lang.*` to 0.001. |
| 21, rows 4 to 7 of the supplementary table "kept with definitions instead of being dropped" | Kept, with the definitions of A 2.3. Dropping a row later means removing its entry of `SUPPLEMENTARY`, its function call in `analysis` and its keys in `build_keys` and `key_names`. |
| A 7, last bracket: whether files "used unchanged" without a registered hash enter the hash list | Not decided here; see entry 23 above. |
| A 2.4 against A 2.3: whether "no companion clause is added" covers the clauses of section 2.3 | Entry 6 above: the clauses of section 2.3 stay. |

## 7. What was run on real atoms, and its counts against the plan's

Script (scratch, not in the repository):
`C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\a7\blindspot\real_atoms.py`. It loads the frozen
atoms with `a7.frozen()`, lets the factory draw **synthetic** answers to the real H1 items (`a7.extension_tables`,
`a7.main_frame`), and runs `check_outcomes`, `analysis`, `build_keys` and `table_layout` on them with 1,000 resamples.
No model answer was read. It printed counts only; no estimate from it is reported anywhere.

| Count | Found | Plan or addendum |
|---|---|---|
| H1 items | 242 | 242 (A 2.3) |
| Guidelines of the H1 items | 23 | 23 (A 2.0) |
| Conflict families of the H1 items | 191 | not stated in S5 |
| `value_kind` of the H1 items | num 145, drugs 82, bp 12, cat 2, schedule 1 | the five levels of row 7 |
| Pairs, nine core models | 2,178 = 9 × 242 | follows from the two numbers |
| Pairs, three main models | 726 = 3 × 242 | equals the registry key `a5.lang.n_pairs` (726) |
| Answers on which the strict flags were compared with the registered `extension.outcomes` | 6,534 = 9 × 242 × 3 cells; all agree | not in the plan (entry 19) |
| Keys, extension, nine models | 226; names equal `key_names` | |
| Keys, main models | 201; names equal `key_names` | |
| Rows of the table layout | 15 (extension); 17 (main, with the two frozen-frame rows) | |

**Warning for row 7.** Among the 242 items, `schedule` has one item and `cat` two. With nine models these levels hold
at most 9 and 18 pairs before any exclusion, and with three models at most 3 and 6. Their lines will often be "not
estimated", and a printed contrast there rests on very few pairs. The row prints no interval by design.

## 8. Mutants

62 mutants, each one change of `src/vnsoc/analysis/blindspot.py` or `scripts/analysis/blindspot.py`, applied to a
scratch mirror of the repository (`mirror_a`, `mirror_b` under the scratch folder; the repository was not changed),
one at a time. Runner: `C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\a7\blindspot\mutants.py`;
logs `mutants.jsonl` and `mutants_extra.jsonl` beside it. Each run: the whole test file with `--maxfail=3`. The
unchanged mirrors passed first (the module file of each mirror was the one imported).

First run, against the test file as it then was (85 cases): **59 caught, 3 survived**. Each survivor got a new test
or new assertions; the three were run again against the final file (87 cases) and are caught. The other 59 were not
run again: the final file differs from the earlier one only by the added test functions and assertions.

| Survivor | Why it survived | New test |
|---|---|---|
| is3: decoy group without `decoy_strict` | in the planted frames every label 5 decoy match was strict | `test_a_decoy_match_that_states_an_moh_value_of_elsewhere_is_not_a_decoy_pair` |
| l4: frozen-frame row labelled "exploratory, post hoc" | the label of the reproduction block was not asserted | assertions in `test_a57_reproduction_compares_every_key_to_the_tolerance` and `test_main_command_reproduces_a57_then_writes_the_main_model_rows` |
| r10: row 4 without the clause on the English label | with the registered `persistence_status` the clause follows from the status, so no frame made by the registered functions can show the difference | `test_row4_adds_a_pair_only_under_every_clause_of_its_rule` (pairs written by hand, one per clause) |

"Caught by" names up to three failing tests (the run stops after three).

| Id | Kind | File | Change | First run | Caught by |
|---|---|---|---|---|---|
| is1 | item set | module | strict group = every label 4 answer (strict flag ignored) | caught | `test_contrasts_equal_the_planted_differences_of_shares`, `test_interval_is_one_call_of_the_addendum5_function_on_all_analysed_pairs`, `test_pairs_groups_and_shares_equal_the_planted_ones` |
| is2 | item set | module | decoy group takes decoy matches of any label | caught | `test_no_answer_is_in_two_groups_of_one_contrast`, `test_pairs_groups_and_shares_equal_the_planted_ones`, `test_strict_flags_come_from_the_registered_functions_and_are_merged_on_model_and_item` |
| is3 | item set | module | decoy group without the strict decoy rule | SURVIVED; caught after the new test | `test_a_decoy_match_that_states_an_moh_value_of_elsewhere_is_not_a_decoy_pair` |
| is4 | item set | module | pairs without a value enter the analysis | caught | `test_contrasts_equal_the_planted_differences_of_shares`, `test_interval_is_one_call_of_the_addendum5_function_on_all_analysed_pairs`, `test_pairs_groups_and_shares_equal_the_planted_ones` |
| is5 | item set | module | pairs on the H2 items instead of the H1 items | caught | `test_no_answer_is_in_two_groups_of_one_contrast`, `test_pairs_groups_and_shares_equal_the_planted_ones`, `test_strict_flags_come_from_the_registered_functions_and_are_merged_on_model_and_item` |
| w1 | weight | module | row 4: added pairs counted as kept | caught | `test_row4_an_english_answer_without_a_value_counts_as_changed` |
| w2 | weight | module | second share not weighted by kept | caught | `test_contrasts_equal_the_planted_differences_of_shares`, `test_interval_is_one_call_of_the_addendum5_function_on_all_analysed_pairs` |
| w3 | weight | module | share over all analysed pairs instead of the pairs of the group | caught | `test_a57_reproduction_compares_every_key_to_the_tolerance`, `test_main_command_reproduces_a57_then_writes_the_main_model_rows`, `test_pairs_groups_and_shares_equal_the_planted_ones` |
| s1 | sign | module | C_u reversed | caught | `test_config_is_the_block_the_addendum_states`, `test_contrasts_equal_the_planted_differences_of_shares`, `test_interval_is_one_call_of_the_addendum5_function_on_all_analysed_pairs` |
| s2 | sign | module | J reversed | caught | `test_config_is_the_block_the_addendum_states`, `test_contrasts_equal_the_planted_differences_of_shares` |
| s3 | sign | module | row 7: sum instead of difference | caught | `test_row7_by_value_kind_has_no_interval_and_names_an_empty_group` |
| s4 | sign | module | row 1: developer value reversed | caught | `test_extension_command_runs_once_and_writes_the_rows_and_sentences`, `test_row1_developer_value_is_the_contrast_on_the_pooled_pairs_of_its_models` |
| s5 | sign | module | J on the frozen frame reversed | caught | `test_a57_reproduction_compares_every_key_to_the_tolerance`, `test_main_command_reproduces_a57_then_writes_the_main_model_rows` |
| i1 | interval rule | module | governing row on guideline clusters, companion row on families | caught | `test_analysis_holds_every_row_with_its_label_and_interval_rule`, `test_main_command_reproduces_a57_then_writes_the_main_model_rows` |
| i2 | interval rule | module | 90% interval | caught | `test_interval_is_one_call_of_the_addendum5_function_on_all_analysed_pairs`, `test_the_rule_is_bca_of_addendum5_not_the_conservative_rule` |
| i3 | interval rule | module | no switch to t below 20 clusters | caught | `test_fewer_than_twenty_clusters_switch_the_registered_function_to_t` |
| i4 | interval rule | module | clusters of the pairs of the two groups only | caught | `test_clusters_are_those_of_all_analysed_pairs_not_of_the_two_groups`, `test_interval_is_one_call_of_the_addendum5_function_on_all_analysed_pairs` |
| i5 | interval rule | module | exact binomial interval with the whole alpha in each tail | caught | `test_exact_binomial_widths_are_those_the_addendum_states` |
| i6 | interval rule | module | row 1: t on developers degrees of freedom instead of developers minus 1 | caught | `test_row1_developer_value_is_the_contrast_on_the_pooled_pairs_of_its_models`, `test_row1_t_interval_and_left_out_developers` |
| i7 | interval rule | module | an interval that starts at 0 read as above zero | caught | `test_extension_command_runs_once_and_writes_the_rows_and_sentences`, `test_j_sentence_rules`, `test_states_and_verbs` |
| i8 | interval rule | module | a tenth of the registered resamples | caught | `test_config_is_the_block_the_addendum_states`, `test_extension_command_runs_once_and_writes_the_rows_and_sentences`, `test_main_command_reproduces_a57_then_writes_the_main_model_rows` |
| i9 | interval rule | module | another seed | caught | `test_config_is_the_block_the_addendum_states`, `test_main_command_reproduces_a57_then_writes_the_main_model_rows` |
| l1 | label | module | labels of the extension rows and of the main rows exchanged | caught | `test_analysis_holds_every_row_with_its_label_and_interval_rule`, `test_key_names_and_counts`, `test_other_fixed_words_are_in_the_addendum_draft` |
| l2 | label | module | E1 clause printed when E1 IS supported | caught | `test_e1_not_supported_clause_and_what_counts_against_the_article`, `test_extension_command_runs_once_and_writes_the_rows_and_sentences`, `test_sentences_with_tag_and_conditional_clauses` |
| l3 | label | module | main-model keys lose the mark KHÁM PHÁ | caught | `test_key_names_and_counts`, `test_main_command_reproduces_a57_then_writes_the_main_model_rows` |
| l4 | label | module | frozen-frame row labelled as a post hoc row | SURVIVED; caught after the new test | `test_a57_reproduction_compares_every_key_to_the_tolerance`, `test_main_command_reproduces_a57_then_writes_the_main_model_rows` |
| g1 | gate call | driver | the run-once rule defeated by a default reason | caught | `test_commands_call_the_gate_first_and_have_no_option_for_the_resamples`, `test_extension_command_runs_once_and_writes_the_rows_and_sentences` |
| g2 | gate call | driver | main: the gate is no longer the first statement | caught | `test_commands_call_the_gate_first_and_have_no_option_for_the_resamples` |
| g3 | gate call | driver | main: the A5.7 reproduction assertion dropped | caught | `test_main_command_writes_nothing_when_a57_is_not_reproduced` |
| g4 | gate call | driver | main: reproduction computed on the main frame | caught | `test_main_command_reproduces_a57_then_writes_the_main_model_rows` |
| g5 | gate call | driver | extension: the strict flags are no longer compared with the outcomes table | caught | `test_extension_command_refusals_in_the_fixed_order` |
| g6 | gate call | driver | extension: the reason of a rerun is not stored | caught | `test_extension_command_runs_once_and_writes_the_rows_and_sentences` |
| g7 | gate call | driver | extension: all core models of the config instead of the models that E1 used | caught | `test_extension_command_runs_once_and_writes_the_rows_and_sentences` |
| k1 | key name | module | prefix of the extension keys | caught | `test_key_names_and_counts`, `test_keys_of_a_contrast_that_is_not_estimated`, `test_other_fixed_words_are_in_the_addendum_draft` |
| k2 | key name | module | one key renamed | caught | `test_key_names_and_counts`, `test_keys_of_a_contrast_that_is_not_estimated`, `test_main_command_reproduces_a57_then_writes_the_main_model_rows` |
| k3 | key name | module | the verb keys are not written | caught | `test_key_names_and_counts`, `test_keys_of_a_contrast_that_is_not_estimated`, `test_main_command_reproduces_a57_then_writes_the_main_model_rows` |
| k4 | key name | module | the governing keys hold the companion (guideline) rows | caught | `test_key_names_and_counts`, `test_main_command_reproduces_a57_then_writes_the_main_model_rows` |
| t1 | sentence | module | a word added to a fixed sentence | caught | `test_every_branch_of_the_fixed_sentence`, `test_fixed_text_is_in_the_addendum_draft`, `test_other_fixed_words_are_in_the_addendum_draft` |
| t2 | sentence | module | the two one-contrast sentences exchanged | caught | `test_every_branch_of_the_fixed_sentence` |
| t3 | sentence | module | tag after the full stop | caught | `test_every_branch_of_the_fixed_sentence` |
| t4 | sentence | module | number word off by one | caught | `test_every_branch_of_the_fixed_sentence` |
| t5 | sentence | module | weak signal with an upper limit equal to 0.10 | caught | `test_j_sentence_rules` |
| t6 | sentence | module | guideline clause only when the guideline interval is below zero | caught | `test_sentences_with_tag_and_conditional_clauses` |
| t7 | sentence | module | developers clause never printed | caught | `test_sentences_with_tag_and_conditional_clauses` |
| t8 | sentence | module | a barred word allowed | caught | `test_no_sentence_holds_a_barred_word_or_a_link_to_rq3` |
| t9 | sentence | module | 'recurred' printed whatever the interval of C_u | caught | `test_every_branch_of_the_fixed_sentence` |
| t10 | sentence | module | E1 clause missing from the J sentence | caught | `test_e1_not_supported_clause_and_what_counts_against_the_article`, `test_extension_command_runs_once_and_writes_the_rows_and_sentences` |
| r1 | minimum | module | C_d needs more than 10 decoy pairs | caught | `test_c_d_needs_at_least_ten_decoy_pairs` |
| r15 | minimum | module | the number of decoy pairs is not printed | caught | `test_c_d_needs_at_least_ten_decoy_pairs`, `test_keys_of_a_contrast_that_is_not_estimated` |
| r2 | tolerance | module | A5.7 reproduction tolerance ten times wider | caught | `test_a57_reproduction_compares_every_key_to_the_tolerance`, `test_main_command_writes_nothing_when_a57_is_not_reproduced`, `test_other_fixed_words_are_in_the_addendum_draft` |
| r14 | tolerance | module | a registry key that is missing counts as reproduced | caught | `test_a57_reproduction_compares_every_key_to_the_tolerance`, `test_main_command_writes_nothing_when_a57_is_not_reproduced` |
| r3 | row | module | row 5 computed in the direction of the governing rows | caught | `test_analysis_holds_every_row_with_its_label_and_interval_rule`, `test_config_is_the_block_the_addendum_states`, `test_rows5_and_6_groups_and_flags_follow_the_answer_the_pair_starts_from` |
| r4 | row | module | row 6 from A1 to A1 | caught | `test_analysis_holds_every_row_with_its_label_and_interval_rule`, `test_config_is_the_block_the_addendum_states`, `test_rows5_and_6_groups_and_flags_follow_the_answer_the_pair_starts_from` |
| r5 | row | module | row 1: a developer with one empty group is not left out | caught | `test_row1_t_interval_and_left_out_developers` |
| r6 | row | module | row 8 on the item set of the Addendum 5 config | caught | `test_row8_a54_on_a_config_copy_with_the_h1_set_and_the_models_analysed` |
| r7 | row | module | rows 8 and 9 on the models of the Addendum 5 config | caught | `test_extension_command_runs_once_and_writes_the_rows_and_sentences`, `test_row8_a54_on_a_config_copy_with_the_h1_set_and_the_models_analysed`, `test_row9_a58_on_a_config_copy_with_the_models_analysed` |
| r8 | row | module | row 3 counts label 5 decoy matches | caught | `test_analysis_holds_every_row_with_its_label_and_interval_rule`, `test_no_answer_is_in_two_groups_of_one_contrast`, `test_pairs_groups_and_shares_equal_the_planted_ones` |
| r9 | row | module | row 2: no count of pairs without a group | caught | `test_analysis_holds_every_row_with_its_label_and_interval_rule`, `test_row2_pairs_excluded_by_reason_and_group` |
| r10 | row | module | row 4: every pair without a value is added | SURVIVED; caught after the new test | `test_row4_adds_a_pair_only_under_every_clause_of_its_rule` |
| r11 | row | module | strict-flag comparison never fails | caught | `test_extension_command_refusals_in_the_fixed_order` |
| r12 | row | module | a model of E1 without rows is dropped silently | caught | `test_extension_command_refusals_in_the_fixed_order` |
| r13 | row | module | row 7 prints C_d although C_d is not estimated | caught | `test_row7_by_value_kind_has_no_interval_and_names_an_empty_group` |

By kind: item set 5; weight 3; sign 5; interval rule 9; label 4; gate call 7; key name 4; sentence 10; minimum 2; tolerance 2; row 11. Total 62: 59 caught in the first run, 3 survived and are caught now.

## 9. Tests

`tests/test_blindspot.py`: 44 test functions, 87 cases, all on synthetic frames (answers planted by the test file on
`a7.small_frozen`, and the frames of the factory). What they hold to a known answer:

- Pairs, statuses, the five groups and their shares against an independent count of the planted answers
  (`expected`), for the governing direction and for rows 5 and 6; items outside the H1 set are not counted.
- C_u, C_d and J against the planted differences of shares; the interval against one independent call of
  `addendum5.paired_diff_ci` on all analysed pairs (family and guideline clusters), and for C_u against
  `addendum5.persistence_cell`; not the conservative `confirmatory.cluster_interval`; the registered switch to t below
  20 clusters.
- The minimum of ten decoy pairs (9 pairs: "not estimated (9 pairs)"; 10 pairs: estimated) and the exact binomial
  limits and widths that the addendum states (10 of 10: 0.69 to 1.00, width 0.31; 5 of 10: 0.19 to 0.81, width 0.63).
- Rows 1 to 9, each against planted counts or against the registered function called directly.
- Every fixed sentence, verb, label, clause, table name, table line and row title against the draft file (line
  breaks normalised, nothing else); every branch of the sentence rule (12 pairs of states); the J rule at its limits
  (0.099, 0.10, a lower limit of exactly 0); the tag; the three conditional clauses; barred words.
- Labels: "exploratory, post hoc" on every main row and in the note of every `bs.*` key (with "KHÁM PHÁ");
  "pre-specified, not independent of the main results" on every extension row and key; "registered A5.7 value" on the
  frozen-frame row.
- Key names and counts (201, 202, 226), equal to what `build_keys` writes; the keys of a contrast that is not
  estimated; the table layout (15 and 17 rows, each with frame, label and interval rule).
- The A5.7 reproduction at the tolerance (a shift of 0.0009 passes, 0.0011 fails), a missing key, and a main frame
  that does not reproduce the keys.
- Gate refusals, each in a throw-away root: `main` without the filing record; `main` when A5.7 is not reproduced
  (three cases; nothing written); `extension` without the record (also when `summary.json` is missing as well: the
  record is asked first), without `summary.json`, without an E1 verdict, with a model of E1 that has no rows, with a
  tampered outcomes table; `extension` a second time (refused, output and registry unchanged), with an empty reason
  (refused), with a reason (runs; the reason and the SHA-256 of the replaced output are stored).
- A degenerate synthetic case with a known answer through the whole extension command (every doc, strict and MoH
  pair recurs, no undoc or decoy pair does): C_u = 1, C_d = 1, J = 0, the exact sentence text with "three" models and
  the E1 clause.
- The driver source: the gate call is the first statement of each command, `numbers.put` appears once, no option
  for the resamples exists, and the module imports nothing that reads a file.
- No test writes the real registry: an autouse fixture compares `a7.real_registry_sha256()` and the existence of
  the hash list, the amendments file, the filing record and the two outputs before and after every test.

## 10. Missing in the foundation

1. **The temporary registry is slow for a command with many keys.** `a7.temp_registry` installs a `put` that calls
   `inspect.stack()` (with source context) and reads and rewrites the whole registry file for every key. Measured once
   here, on a machine that other processes were using: about 40 ms per key for `inspect.stack()` under pytest (about
   8 ms in a plain process) and about 16 ms per key for reading the file. One command of this module puts 201 to 226
   keys, and the two command tests that write keys took 15 to 23 seconds together. What the tests of this module do
   instead (inside the test file, helper `_root`):
   `a7.temp_registry(monkeypatch, root)` is installed first, so `numbers.paths` and any `put` imported by name can
   reach only the throw-away root; on top of it `numbers.put` is replaced by a function that keeps the same rule (the
   caller must be analysis code; its file is recorded as the source) and holds the keys in memory;
   `registry_of(root)` gives the registry file of the root together with these keys.
   `test_the_registry_of_the_tests_keeps_the_caller_rule` checks the rule. This is a stand-in for the factory's
   function, not the function itself: rule 8 of `INTERFACE.md` asks for `a7.temp_registry` "in every test that can
   reach a put", which holds, but the factory's own `put` is not the one that records the keys of these tests.
   Wanted from the owner of the factory: a `put` that reads the caller with `sys._getframe` or `inspect.stack(0)` and
   keeps the registry in memory between keys, writing the file once per key at most.
2. **No frame of the factory holds a label 5 decoy match that is not decoy-strict.** Mutant is3 survived for that
   reason. The new test builds such an answer by hand (the value of an ambiguous item of `a7.small_frozen` under
   label 5 with `decoy_match` true). A rate for it in `a7.draw` would let every module test the symmetric strict rule.
3. **Import time.** The virtual environment has no bytecode cache for pandas and scipy and every run uses `-B`, so
   each pytest process spends 7 to 17 seconds on imports before the first test (measured with `-X importtime`, the
   higher value while other processes used the machine). The test file that takes about 20 seconds on a quiet machine
   took 43 to 54 seconds while other processes ran, and 90 seconds when two copies ran side by side at such a time.
   This is outside the module.

## 11. Checks that were run, and what each showed

| Check | Result |
|---|---|
| `pytest tests/test_blindspot.py -p no:cacheprovider --basetemp <scratch>` (final) | pass; last line below |
| `ruff check --no-cache` on the three files (final) | pass; last line below |
| First full run of the test file | 83 passed, 1 failed: an assertion of the test for row 4 was too strong (it asked every one of three shares to fall; one group had no added pair). The test was corrected; the module was not at fault |
| Runs of the test file while other processes used the machine | pass each time; 43 to 54 seconds |
| Unchanged mirrors before the mutants | pass (85, later 87 cases) |
| 62 mutants | 59 caught; 3 survived, then caught by new tests (section 8) |
| Functions on synthetic answers to the 242 real items | ran; counts in section 7 |
| Line ends and encoding of the four files | LF, UTF-8, no byte-order mark |
| `git status` | the three code files are new and untracked; nothing committed |
| `main` and `extension` on real frames | not run (not allowed before filing; the gate refuses) |

Last line of pytest: `87 passed in 19.94s`

Last line of ruff: `All checks passed!`

## 12. Not done

- Neither command was run on a real frame. No registry key `bs.*` or `ext.bs.*` exists; no result, no table with
  numbers and no figure exists. The A5.7 reproduction on the real frozen frame has never been tried: the tests show
  that the assertion works on synthetic frames, not that the real frame reproduces the 20 keys.
- The run time of the commands on the real frames was not measured. On synthetic answers to the 242 real items
  with 1,000 resamples the scratch script of section 7 took 36.5 seconds in all, 17 of them for loading the atoms and
  building the strict index.
- Table A6.22 itself (Markdown for Appendix 6) is not written; `table_layout` gives its rows with the keys of each
  cell, and the manuscript is not this module's.
- The SHA-256 of the three files for section 7 of the addendum was not computed (`hashes --write` is the author's
  step, at filing). Any later edit of these files changes the hashes.
- The 24 entries of section 5 and the four questions of section 6 are open: each is a default of the agent.
- The two arXiv items of P S5 were not verified and are not used.
- The 59 mutants caught in the first run were not run again against the final test file.
- No person has reviewed the code, the tests or this report.
