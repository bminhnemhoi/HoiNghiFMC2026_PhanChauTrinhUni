# Build report: analysis S1 of Addendum 7, module `strict_partition`

Written by an AI agent (Claude) on 24 December 2026. No person has checked this report, the code or the tests.
Addendum 7 is a draft and is not filed. No result was computed on real answers: no row of an answer frame and no
file under `data/runs/` was read, no registry key was written, and no official output file was written.

Texts followed: the plan `review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md` (section 0, S1, "Order of
work and dependencies", open questions) and the addendum draft
`review/method_upgrade_2026-12-23/addendum7_draft_stored.md` (sections 1.3, 2.0, 2.1, 2.4, 4.0, 4.1). Where they
differ the addendum was built and the difference is listed in section 3.

## 1. Files

| File | Content |
|---|---|
| `src/vnsoc/analysis/strict_partition.py` | functions and fixed text; no command line; no `numbers.put` |
| `scripts/analysis/strict_partition.py` | commands `partition`, `main`, `extension` |
| `tests/test_strict_partition.py` | 31 tests, synthetic frames only (one test reads the frozen atoms) |
| `review/addendum7_build_2026-12-24/strict_partition.md` | this report |

Nothing else in the repository was created or changed. Scratch folder:
`C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\a7\strict_partition` (about 3 MB; pytest folders deleted).

## 2. Clause of the plan or addendum -> function -> test

Test names are those of `tests/test_strict_partition.py` without the prefix `test_`.

| Clause | Function or constant | Test |
|---|---|---|
| 1.3 Gate: every command that reads an answer frame or writes a key calls the gate first | `cmd_main`: first line `g = gate.require_filed(root, need=sp.NEED)`; `cmd_extension`: first line `g = gate.extension_gate(OUT_EXTENSION, a.rerun, root, need=sp.NEED)`; frames only through `gate.read_frame` | `main_command_gate_output_and_keys` (refusals `filed`, `hashes`), `extension_command_gate_once_and_keys` (`filed`), `extension_command_e1_supported_and_refusals_of_the_module` (`hashes`), `module_has_no_command_line_and_the_gate_is_the_first_line` |
| 1.3 Run once: refused without `results/extension/summary.json`; refused when the output exists unless `--rerun REASON`; the reason is stored | `gate.extension_gate`; output fields `run_once`, `gate` | `extension_command_gate_once_and_keys` (refusals `summary`, `once`; the reason and the earlier run in the second output) |
| Plan, order of work: `partition` reads no answer frame, needs no record, writes no key | `cmd_partition` | `partition_command_needs_no_record_and_writes_no_key`, `module_has_no_command_line_and_the_gate_is_the_first_line` |
| 2.1 Partition: ambiguous if any conflicting foreign value or the decoy equals an MoH value of the same parameter elsewhere; `exclude_self=False` | `build_index`, `item_flags`, `partition`, `EXCLUDE_SELF` | `partition_of_invented_items_is_the_one_built_in`, `partition_uses_the_default_exclude_self`, `partition_needs_the_registered_scope` |
| 2.1 Counts 161/129/20 and 81/69/20, seven families in both parts, errata sets 153 and 74; "a test fixes 161 and 81" | `counts`, `STATED`, `stated_differences`, `errata_leaving` | `real_atoms_give_the_counts_of_the_addendum`, `counts_and_handicap_of_a_table_written_by_hand`, `stated_differences_names_each_count`, `stated_numbers_and_the_handicap_statement_are_those_of_the_draft` |
| 2.1 Partition file `data/interim/addendum7/strict_partition_v1.csv`, fixed by SHA-256 | `PARTITION`, `COLUMNS`, `partition_text`, `read_partition`, `check_table`, `same_partition` | `partition_file_round_trip_and_refusals`, `partition_command_needs_no_record_and_writes_no_key`, `main_command_writes_nothing_when_a_check_fails` |
| 2.1 Handicap of the rule (83, 13, 274, 344; factors of p; 59, 51) | `handicap`, `handicap_statement`, `HANDICAP_STATEMENT` | `counts_and_handicap_of_a_table_written_by_hand`, `real_atoms_give_the_counts_of_the_addendum`, `stated_numbers_and_the_handicap_statement_are_those_of_the_draft` |
| 2.1 Estimand, extension: developer-balanced mean of `foreign_s - decoy_ks` over E1's core models, `extension.balanced` once per part | `extension_study`, `_balanced`, `e1_rows`, `e1_tie` | `extension_study_gives_the_planted_developer_balanced_delta`, `extension_rows_are_tied_to_the_registered_e1` |
| 4.1 Estimand, main study: three open models, `sensitivity_m2._strict_frame`, `confirmatory.h1_delta` | `main_study`, `strict_frame`, `h1_cell`, `_h1` | `main_study_gives_the_planted_delta_of_each_part`, `main_study_is_the_registered_strict_analysis_on_the_whole_set` |
| 2.0 Registered interval: `cluster_interval(primary="conservative")`, 10,000 resamples, seed 20261001; no option to change them | `_h1`, `_balanced`; the driver passes `cf.N_BOOT`, `cf.BOOT_SEED` | the two planted tests (limits compared with a separate call of `cf.cluster_interval`, and shown to differ from plain BCa), `main_command_gate_output_and_keys`, `extension_command_gate_once_and_keys` (stored 10,000 and 20261001; `--n-boot`, `--seed` rejected) |
| 2.0 Every table row names its interval rule | `rule_name`, `RULES`, `CLUSTERS`; row fields `interval_rule`; keys `*.rule`, `*.rule_guideline`, `*.errata.rule` | `rule_names`, `small_parts_name_the_small_sample_rule`, `registry_keys_names_and_values` |
| 2.1 Beside each part, without a sentence: guideline clusters; the errata-corrected set | row fields `guideline`, `errata` | the two planted tests (guideline limits, errata item set, Delta and limits) |
| 2.1 Both parts always together; neither called key, primary or governing; no interval for clean minus ambiguous; no decision | `PARTS`, `table_rows` (refuses one part or another order), `decision: None` | `rows_labels_and_the_e1_clause` |
| 2.1 The driver prints the matches withdrawn on clean items | `main_study` (`wf`, `wd`), `extension_study`, `_show_rows`; keys `*.clean.withdrawn_*` | `main_study_gives_the_planted_delta_of_each_part` (5 and 4 planted; answers of other cells and answers that are not greedy are not counted), `extension_study_gives_the_planted_developer_balanced_delta` |
| 2.1 and 4.1 Simulated power beside the clean part, with the true strict Delta; X of the ambiguous part from the size table, guideline count beside | `SIZE_TABLE`, `SIZE_CELLS`, `SIZE_COLUMNS`, `SIZE_REPLICATES`, `read_size_table`, `size_lines`; row fields `power`, `random_x` | `size_lines_reads_the_cells_by_number`, `size_table_lines_are_those_of_the_draft`, `registry_keys_names_and_values` |
| 2.0 Verbs | `VERBS`, `verdict` | `verdict_at_the_limits`, `fixed_sentences_labels_and_table_are_in_the_draft` |
| 2.1 Fixed sentences, one per part; conditional clause; handicap sentence; random-answer sentence; unfavourable sentence | `SENTENCE`, `WHICH`, `CLAUSE_ONE`, `CLAUSE_BOTH`, `COMPANION_NAMES`, `SENTENCE_HANDICAP`, `SENTENCE_RANDOM`, `SENTENCE_UNFAVOURABLE`, `companion_clause`, `part_sentences` | `fixed_sentences_labels_and_table_are_in_the_draft`, `companion_clause_has_three_forms_and_needs_a_family_interval_above_zero`, `sentences_of_each_part_and_outcome` (both studies) |
| 2.1 and 4.1 Every sentence ends with the subset tag (E1; H1) | `TAG`, `SUBSET_OF`, `tagged` | `sentences_of_each_part_and_outcome`, `fixed_sentences_labels_and_table_are_in_the_draft` |
| Results enter sentences only through registry keys | `_ph` (placeholders `{{key|en}}`) | `sentences_of_each_part_and_outcome` (no digit outside a placeholder), `registry_keys_names_and_values` (every placeholder is a key) |
| 2.0 Label of extension rows; 4.0 label of main-study rows | `LABEL_EXTENSION`, `LABEL_MAIN`, `LABELS` | `rows_labels_and_the_e1_clause`, `fixed_sentences_labels_and_table_are_in_the_draft`, the command tests |
| 2.1 No rescue; 2.4: if E1 is not supported, placement limit and the note after the clean row | `NO_RESCUE_PLACEMENT`, `NOTE_E1_NOT_SUPPORTED`, `table_rows(e1_supported=...)` | `rows_labels_and_the_e1_clause`, `extension_command_gate_once_and_keys` (not supported), `extension_command_e1_supported_and_refusals_of_the_module` (supported) |
| 2.0 Models: `core_models` of E1; fewer than nine: size table labelled "computed for nine models" | `extension_study(core=..., n_core_design=...)`, `SIZE_LABEL_FEWER`; the driver passes `g["summary"]["core_models"]` | `extension_with_fewer_models_labels_the_size_lines`, `extension_command_e1_supported_and_refusals_of_the_module` (eight models through the command) |
| 4.1 Recombination check: response-weighted mean of the two parts equals the registered strict Delta to 0.001, inside the gated command | `recombine`, `check_recombination`, `registered_value`, `RECOMBINATION_KEY`, `RECOMBINATION_TOL` | `recombination_check`, `main_command_writes_nothing_when_a_check_fails`, `stated_numbers_and_the_handicap_statement_are_those_of_the_draft` |
| 4.1 Main-study sentences: table rows, one pointer sentence, nowhere else | `MAIN_PLACEMENT` | `rows_labels_and_the_e1_clause`, `main_command_gate_output_and_keys` |
| 2.1 Place: Table A6.18, title, line of section 2.0 under it | `TABLE`, `TABLE_TITLE`, `TABLE_LINE`, `table_block` | `fixed_sentences_labels_and_table_are_in_the_draft`, `rows_labels_and_the_e1_clause` |
| Keys `sp.*` and `ext.sp.*` | `PREFIX`, `registry_rows` | `registry_keys_names_and_values` (51 and 32 names, values, labels in the notes), the command tests (the keys written and their source) |

Every fixed sentence, verb, label, tag, table name and title is one constant, and a test finds it in the draft
(line breaks normalised, nothing else).

## 3. Differences between the plan and the addendum, defects of either, and what was built

1. **Line under Table A6.18.** Plan (S1, Place): "The intervals are 95% intervals, one per row, not adjusted for the
   number of rows and companion intervals. No row carries a decision." Addendum 2.0: "The intervals of this section
   are 95% intervals, one per row, not adjusted for the eight rows and seven companion intervals. No row carries a
   decision." Built: the addendum line (`TABLE_LINE`).
2. **Defect of the addendum: that line does not count the rows of section 4.** Table A6.18 also holds the two
   main-study rows of section 4.1, each with two companion intervals, and two rows of section 4.2. "Eight rows and
   seven companion intervals" counts section 2 only. The same line is stored with the main-study rows, as fixed;
   the author may want a line that covers the whole table.
3. **`partition` reads more than "frozen atoms".** The plan table says `partition` reads frozen atoms. The
   errata-corrected counts (153 clean, 74 ambiguous) need `data/interim/errata_atoms_v2.csv`, a registered input
   with no answer in it. Built: `partition` reads it through `results_main.errata_sets` and stores a column
   `errata_leaves`; the gated commands take the errata set from the hashed partition file and do not read the
   errata file again. The same set is held by `data/interim/addendum7/companion_sets_v1.csv` of `e1_companions`
   (227 items); the two files must agree and no code checks that.
4. **The registered strict Delta is named by its value only.** Both texts say "the registered strict Δ, 0.0303".
   Built: the command reads registry key `h1.strict_sym_delta` (written by `scripts/analysis/results_main.py`), and a
   test checks that this key holds 0.0303 today. The command also checks that the two parts hold every item and
   every answer of the whole-set strict analysis and that their weighted mean equals the whole-set estimate.
5. **Forms "… was not distinguishable from zero." and "… was below zero."** Both texts give them with an ellipsis.
   Built: the first sentence with the verb replaced; "(Δ; interval)" is kept.
6. **Place of the tag.** "Every sentence of this section ends ..." Built: the tag stands before the final full stop
   of every sentence, the conditional clause, the handicap sentence, the random-answer sentence and the
   unfavourable sentence included. For the main study the tag is the longer one of section 4.1, not
   "(exploratory, post hoc)"; the label is stored with the table block.
7. **Section 2.4, "no companion clause is added".** It is not said whether this covers the conditional clause of
   the companion intervals of section 2.1 or only the companion clause of section 2.2. Built: the clause of
   section 2.1 is printed whatever E1 shows, because it can only weaken a sentence of S1; dropping it when E1 is not
   supported would leave "was above zero" unqualified. A test fixes this reading; the other one is a one-line
   change in `part_sentences`.
8. **No wording for two cases.** A companion interval that lies wholly below zero while the family interval is
   above zero, and an interval that could not be computed. Built: no clause and no sentence; the row carries a
   note that says so.
9. **The size table has no fixed layout, and its module does not exist yet.** Neither text fixes the columns of
   `results/tables/size_extension.csv`; no file `size_extension.py` was in the repository when this report was
   written. Built: `size_lines` needs the columns `cell`, `replicates`, `count`, `true_delta`, exactly one line for
   each of the cells 23 to 28 of the table in section 3 (23: clean part, nine models, power; 24 and 25: ambiguous
   part, nine models, family and guideline generator; 26, 27 and 28: the same for the three main models), 500
   replicates on a power line and 2,000 on the others. If the builder of `size_extension` chooses other names,
   `SIZE_COLUMNS` and `size_lines` must follow before the hashes are taken. The power and X are also copied into
   keys of S1 (`*.clean.power`, `*.clean.power_true_delta`, `*.ambiguous.random_x`,
   `*.ambiguous.random_x_guideline`); they may repeat keys `size.e1.*`.
10. **"The sentences use that number".** No sentence of S1 holds a number of models. Built: key `ext.sp.n_models`,
    and the label "computed for nine models" on the power line and on X when fewer than nine models are analysed.
11. **The label "pre-specified" is not checked against the order of events.** The code prints it whenever the gate
    passes. Whether the deposit came before the grading (section 1.4) is the author's statement; if it did not,
    the label constant must change through a deviation record.
12. **N of the sentence.** Built: the items of the part that have an answer in the analysis (`<prefix>.<part>.n_items`).
    The counts of the partition file are separate keys (`sp.atoms.*`).
13. **Rows of the withdrawn count.** The texts say "the number of matches withdrawn on clean items" without naming
    the rows. Built: main study, the greedy A1 Vietnamese short answers of the three models (the rows that
    `confirmatory.h1_delta` keeps); extension, the graded A1 Vietnamese rows of the core models, a foreign match
    with `foreign == 1` and `foreign_s == 0`, a decoy match with `decoy_k > 0` and `decoy_ks == 0`.
14. **Item set of the main study.** The texts list the column `in_h1`; the registered `h1_delta` takes conflict
    items with a decoy. The command stops if the two parts do not hold exactly the items of that analysis.
15. **Checks that no text asks for** (each stops a run; none changes an estimand): the rows of the extension must
    be those of E1 (`n_rows` and `estimate` of the E1 block of `summary.json`, to 1e-9); the partition file must
    equal the partition computed again from the frozen atoms; every main model must have rows; every item of E1
    must be in the partition file; `partition` does not write its official file when a count differs from the
    addendum, does not overwrite a different file, and returns status 1 in both cases.
16. **Not fixed by either text, chosen here:** the columns of the partition file (`atom_id`, `part`, `k_foreign`,
    `n_foreign_flagged`, `decoy_flagged`, `conflict_family`, `guideline`, `errata_leaves`; flags as 0 or 1; LF; rows
    in the order of the ids); the output files `results/tables/strict_partition_main.json` and
    `results/extension/strict_partition.json`; the key names after the prefixes; the fields of a row of
    Table A6.18. The pointer sentence of the long version has no fixed wording and was not written.

## 4. Open questions of the author that touch S1, and the default built

| Question of the plan | Default built |
|---|---|
| 2. File or not | The gated commands refuse without the filing record. The path "not filed" of section 1.4 was not built; it needs the author's decision in `docs/DECISIONS.md` first, and then the extension label changes. |
| 3. The long version has no extension section | The rows are data for Appendix 6 and for Table 4 of the short version only; no manuscript text was written. |
| 21. Power cells with the family generator only | The power of the clean part is read from one cell (family generator). X is the family count; the guideline count stands beside it. |
| 1. One Addendum 7 text | Not touched; the gate decides. |
| 22. Statements only the author can make | None is made by the code or by this report. |

## 5. Commands and options

    python scripts/analysis/strict_partition.py partition [--out FILE]
    python scripts/analysis/strict_partition.py main
    python scripts/analysis/strict_partition.py extension [--rerun REASON]

| Command | Gate | Reads | Writes |
|---|---|---|---|
| `partition` | none | frozen atoms, `data/interim/errata_atoms_v2.csv` | `data/interim/addendum7/strict_partition_v1.csv` or the file of `--out`; no key |
| `main` | `require_filed`, `need` = partition file and size table | main frame, frozen atoms, partition file, size table, registry key `h1.strict_sym_delta` | `results/tables/strict_partition_main.json`, then 51 keys `sp.*` |
| `extension` | `extension_gate` (record, `summary.json`, once), same `need` | `outcomes.parquet`, partition file, size table, `summary.json`, `configs/extension.yaml` | `results/extension/strict_partition.json`, then 32 keys `ext.sp.*` |

There is no option for the number of resamples or the seed. `partition` prints each difference from the counts of
the addendum on a line that starts with `LỆCH so với Addendum 7:` and returns 1; it then writes only to `--out`.

Keys of the main study (51): `sp.atoms.n_items`; `sp.atoms.<part>.{n_items, n_families, n_guidelines,
n_items_errata}`; `sp.atoms.n_families_both`; `sp.atoms.{n_foreign_flagged, n_foreign_unflagged,
decoy_weight_flagged, decoy_weight_unflagged, n_all_flagged, n_all_flagged_keep_decoy}`;
`sp.atoms.factor_{all, clean, ambiguous}`; `sp.n_models`; for each part `sp.<part>.{n_items, n_answers, delta, ci,
rule, verdict, ci_guideline, rule_guideline, errata.n_items, errata.delta, errata.ci, errata.rule}`;
`sp.clean.{withdrawn_total, withdrawn_foreign, withdrawn_decoy, power, power_true_delta}`;
`sp.ambiguous.{random_x, random_x_guideline}`. Keys of the extension (32): the same names under `ext.sp.` without
the `atoms` keys. `<part>` is `clean` or `ambiguous`. No key holds a value yet.

## 6. What was run on the real frozen atoms

Only `partition`, which reads no answer, with `--out` under the scratch folder:
`C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\a7\strict_partition\real\strict_partition_v1.csv`
(242 rows; SHA-256 `032af24e742d41361c627bdedced32b50112f1b22b742136be8a9405e4933a40`; this is not the official file
and its hash is not a filed hash). Exit status 0: no difference from the addendum.

| Quantity | Computed | Plan and addendum |
|---|---|---|
| H1 set | 242 items, 191 families, 23 guidelines | 242 items |
| Clean | 161 items, 129 families, 20 guidelines; 153 after the errata | 161, 129, 20; 153 |
| Ambiguous | 81 items, 69 families, 20 guidelines; 74 after the errata | 81, 69, 20; 74 |
| Families in both parts | 7 | seven |
| Foreign values flagged; not flagged | 83; 274 (of 357) | 83; 274 |
| Decoy weight flagged; not flagged | 13; 344 | 13; 344 |
| Factor of p: all, clean, ambiguous | −0.2893 (−70/242); 0; −0.8642 (−70/81) | −0.289; 0; −0.864 |
| Items with every foreign value flagged; of these with their decoy kept | 59; 51 | 59; 51 |
| Ambiguous items with `exclude_self=True` | 53 | 53 (plan only) |

Also checked on the atoms: the handicap paragraph of the addendum, filled with the computed numbers, is found in
the draft word for word; the decoy flags are those of the registered `analysis_sets._decoy_hit` (12 items); 78 items
have a flagged foreign value; both counts equal the registry keys `strict4.n_h1_param` and
`strict4.n_h1_decoy_param`, which were reported before. The test `real_atoms_give_the_counts_of_the_addendum`
repeats all of this and writes only into the temporary folder of pytest.

## 7. Mutants

71 mutants of the module and of the driver were made as scratch copies under
`C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\a7\strict_partition\mut\copies`, each by one
exact text replacement (two for the BCa mutants and for the decoy flag). A scratch pytest plugin loads a copy in
the place of the module or of the driver, compiled under the file name of the repository so that the gate and the
registry see the caller they expect; no file of the repository is changed. Each mutant ran against the whole test
file (the test on the real atoms only for mutants of the partition and for the unchanged copies). The unchanged
copies pass all 31 tests through the plugin.

Result: all 71 mutants are caught. In the first run of 68 mutants 66 were caught and two survived (`all_conditions_main`, `missing_main_model_accepted`); a test was added for each (answers of other cells that the strict rule withdraws are planted on clean items and must not be counted; the refusal for a missing main model is matched by its message), and both are caught now. Looking at the first survivor showed a defect of the module, not only of the tests: the count of withdrawn matches of the main study took in answers that are not greedy (a second sample, or a temperature above 0), which the registered `confirmatory.prepare` drops. `h1_cell` now keeps the greedy answers only, the test frame holds both kinds of such answers, and three mutants were added for that filter. 15 mutants (every mutant on the path of the main study, the three new ones included) and the unchanged copies were run again against the final files; the other 56 results are from the first run, before that last change, which touched only `h1_cell` and the planted main frame of the tests. None of those results rests on the changed lines.

By kind: item set 12; weight 4; sign 4; interval rule 7; label 7; gate call 5; key name 4; sentence 8; check 9; driver 11. The eight kinds that the task names are all there: an item set (for example `exclude_self_true`, `decoy_flag_ignored`, `parts_swapped_main`), a weight (`equal_model_weights`, `recombine_by_items`), a sign (`plus_decoy_ext`, `verdict_lower_limit_ge`), an interval rule (`bca_named_conservative_main`, `guideline_row_by_family_ext`), a label (`labels_swapped`, `e1_note_when_supported`), a gate call (`main_gate_needs_no_data_file`, `extension_runs_twice`, `extension_without_summary_gate`), a key name (`extension_prefix`, `key_renamed`) and a sentence (`sentence_wording`, `tag_on_first_sentence_only`). The exact replacement of each mutant is in `C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\a7\strict_partition\mut\run_mutants.py`; the results are in `results_first_run.json`, `results.json` and the three logs of the same folder.

| # | Mutant | Kind | Caught by (number of failing tests; names) |
|---|---|---|---|
| 1 | `exclude_self_true` (module; first run) | item set | 6: `main_study_gives_the_planted_delta_of_each_part`, `partition_of_invented_items_is_the_one_built_in`, `partition_uses_the_default_exclude_self`, `real_atoms_give_the_counts_of_the_addendum`, `recombination_check`, `registry_keys_names_and_values`. |
| 2 | `decoy_flag_ignored` (module; first run) | item set | 3: `counts_and_handicap_of_a_table_written_by_hand`, `partition_of_invented_items_is_the_one_built_in`, `real_atoms_give_the_counts_of_the_addendum`. |
| 3 | `errata_items_kept_main` (module; final files) | item set | 1: `main_study_gives_the_planted_delta_of_each_part`. |
| 4 | `errata_items_kept_ext` (module; first run) | item set | 1: `extension_study_gives_the_planted_developer_balanced_delta`. |
| 5 | `parts_swapped_main` (module; final files) | item set | 2: `main_study_gives_the_planted_delta_of_each_part`, `registry_keys_names_and_values`. |
| 6 | `parts_swapped_ext` (module; first run) | item set | 1: `extension_study_gives_the_planted_developer_balanced_delta`. |
| 7 | `ungraded_answers_kept` (module; first run) | item set | 6: `extension_command_e1_supported_and_refusals_of_the_module`, `extension_command_gate_once_and_keys`, `extension_rows_are_tied_to_the_registered_e1`, `extension_study_gives_the_planted_developer_balanced_delta`, `extension_with_fewer_models_labels_the_size_lines`, `registry_keys_names_and_values`. |
| 8 | `english_cell` (module; first run) | item set | 6: `extension_command_e1_supported_and_refusals_of_the_module`, `extension_command_gate_once_and_keys`, `extension_rows_are_tied_to_the_registered_e1`, `extension_study_gives_the_planted_developer_balanced_delta`, `extension_with_fewer_models_labels_the_size_lines`, `registry_keys_names_and_values`. |
| 9 | `all_conditions_main` (module; final files) | item set | 2: `main_study_gives_the_planted_delta_of_each_part`, `registry_keys_names_and_values`. Survived the first run; caught after a test was added. |
| 10 | `both_languages_main` (module; final files) | item set | 2: `main_study_gives_the_planted_delta_of_each_part`, `registry_keys_names_and_values`. Added after the first run. |
| 11 | `warm_answers_kept_main` (module; final files) | item set | 2: `main_study_gives_the_planted_delta_of_each_part`, `registry_keys_names_and_values`. Added after the first run. |
| 12 | `second_samples_kept_main` (module; final files) | item set | 2: `main_study_gives_the_planted_delta_of_each_part`, `registry_keys_names_and_values`. Added after the first run. |
| 13 | `recombine_by_items` (module; final files) | weight | 4: `main_command_gate_output_and_keys`, `main_command_writes_nothing_when_a_check_fails`, `main_study_is_the_registered_strict_analysis_on_the_whole_set`, `recombination_check`. |
| 14 | `equal_model_weights` (module; first run) | weight | 6: `extension_command_e1_supported_and_refusals_of_the_module`, `extension_command_gate_once_and_keys`, `extension_rows_are_tied_to_the_registered_e1`, `extension_study_gives_the_planted_developer_balanced_delta`, `extension_with_fewer_models_labels_the_size_lines`, `registry_keys_names_and_values`. |
| 15 | `decoy_weight_one_ext` (module; first run) | weight | 1: `extension_study_gives_the_planted_developer_balanced_delta`. |
| 16 | `handicap_decoy_unweighted` (module; first run) | weight | 1: `counts_and_handicap_of_a_table_written_by_hand`. |
| 17 | `plus_decoy_ext` (module; first run) | sign | 1: `extension_study_gives_the_planted_developer_balanced_delta`. |
| 18 | `verdict_lower_limit_ge` (module; first run) | sign | 1: `verdict_at_the_limits`. |
| 19 | `verdict_upper_limit_le` (module; first run) | sign | 1: `verdict_at_the_limits`. |
| 20 | `handicap_sign` (module; first run) | sign | 2: `counts_and_handicap_of_a_table_written_by_hand`, `main_command_gate_output_and_keys`. |
| 21 | `bca_named_conservative_main` (module; final files) | interval rule | 3: `main_study_gives_the_planted_delta_of_each_part`, `main_study_is_the_registered_strict_analysis_on_the_whole_set`, `small_parts_name_the_small_sample_rule`. |
| 22 | `bca_named_conservative_ext` (module; first run) | interval rule | 1: `extension_study_gives_the_planted_developer_balanced_delta`. |
| 23 | `guideline_row_by_family_main` (module; final files) | interval rule | 2: `main_study_gives_the_planted_delta_of_each_part`, `small_parts_name_the_small_sample_rule`. |
| 24 | `guideline_row_by_family_ext` (module; first run) | interval rule | 1: `extension_study_gives_the_planted_developer_balanced_delta`. |
| 25 | `seed_shift_main` (module; final files) | interval rule | 2: `main_study_gives_the_planted_delta_of_each_part`, `main_study_is_the_registered_strict_analysis_on_the_whole_set`. |
| 26 | `resamples_fixed_ext` (module; first run) | interval rule | 1: `extension_study_gives_the_planted_developer_balanced_delta`. |
| 27 | `small_sample_rule_not_named` (module; first run) | interval rule | 2: `rule_names`, `small_parts_name_the_small_sample_rule`. |
| 28 | `labels_swapped` (module; first run) | label | 5: `extension_command_gate_once_and_keys`, `fixed_sentences_labels_and_table_are_in_the_draft`, `main_command_gate_output_and_keys`, `registry_keys_names_and_values`, `rows_labels_and_the_e1_clause`. |
| 29 | `main_result_label_prespecified` (module; final files) | label | 2: `main_command_gate_output_and_keys`, `main_study_gives_the_planted_delta_of_each_part`. |
| 30 | `e1_note_when_supported` (module; first run) | label | 4: `extension_command_e1_supported_and_refusals_of_the_module`, `extension_command_gate_once_and_keys`, `extension_with_fewer_models_labels_the_size_lines`, `rows_labels_and_the_e1_clause`. |
| 31 | `e1_note_on_both_rows` (module; first run) | label | 3: `extension_command_gate_once_and_keys`, `extension_with_fewer_models_labels_the_size_lines`, `rows_labels_and_the_e1_clause`. |
| 32 | `no_rescue_placement_dropped` (module; first run) | label | 2: `extension_command_gate_once_and_keys`, `rows_labels_and_the_e1_clause`. |
| 33 | `fewer_models_label_dropped` (module; first run) | label | 2: `extension_command_e1_supported_and_refusals_of_the_module`, `extension_with_fewer_models_labels_the_size_lines`. |
| 34 | `e1_verdict_ignored` (module; first run) | label | 2: `extension_command_gate_once_and_keys`, `extension_with_fewer_models_labels_the_size_lines`. |
| 35 | `main_gate_needs_no_data_file` (driver; first run) | gate call | 1: `main_command_gate_output_and_keys`. |
| 36 | `extension_gate_needs_no_data_file` (driver; first run) | gate call | 1: `extension_command_e1_supported_and_refusals_of_the_module`. |
| 37 | `extension_runs_twice` (driver; first run) | gate call | 1: `extension_command_gate_once_and_keys`. |
| 38 | `extension_without_summary_gate` (driver; first run) | gate call | 2: `extension_command_e1_supported_and_refusals_of_the_module`, `extension_command_gate_once_and_keys`. |
| 39 | `main_refusal_swallowed` (driver; first run) | gate call | 1: `main_command_gate_output_and_keys`. |
| 40 | `extension_prefix` (module; first run) | key name | 5: `extension_command_e1_supported_and_refusals_of_the_module`, `extension_command_gate_once_and_keys`, `extension_with_fewer_models_labels_the_size_lines`, `fixed_sentences_labels_and_table_are_in_the_draft`, `registry_keys_names_and_values`. |
| 41 | `key_renamed` (module; first run) | key name | 3: `extension_command_gate_once_and_keys`, `main_command_gate_output_and_keys`, `registry_keys_names_and_values`. |
| 42 | `key_holds_errata_delta` (module; first run) | key name | 3: `extension_command_gate_once_and_keys`, `main_command_gate_output_and_keys`, `registry_keys_names_and_values`. |
| 43 | `x_key_holds_guideline_count` (module; first run) | key name | 1: `registry_keys_names_and_values`. |
| 44 | `sentence_wording` (module; first run) | sentence | 3: `fixed_sentences_labels_and_table_are_in_the_draft`, `sentences_of_each_part_and_outcome[extension]`, `sentences_of_each_part_and_outcome[main study]`. |
| 45 | `verb_wording` (module; first run) | sentence | 3: `fixed_sentences_labels_and_table_are_in_the_draft`, `sentences_of_each_part_and_outcome[extension]`, `sentences_of_each_part_and_outcome[main study]`. |
| 46 | `unfavourable_on_wrong_part` (module; first run) | sentence | 2: `sentences_of_each_part_and_outcome[extension]`, `sentences_of_each_part_and_outcome[main study]`. |
| 47 | `random_sentence_when_not_below` (module; first run) | sentence | 2: `sentences_of_each_part_and_outcome[extension]`, `sentences_of_each_part_and_outcome[main study]`. |
| 48 | `tag_on_first_sentence_only` (module; first run) | sentence | 2: `sentences_of_each_part_and_outcome[extension]`, `sentences_of_each_part_and_outcome[main study]`. |
| 49 | `clause_without_family_above` (module; first run) | sentence | 3: `companion_clause_has_three_forms_and_needs_a_family_interval_above_zero`, `sentences_of_each_part_and_outcome[extension]`, `sentences_of_each_part_and_outcome[main study]`. |
| 50 | `which_swapped` (module; first run) | sentence | 1: `fixed_sentences_labels_and_table_are_in_the_draft`. |
| 51 | `subset_tag_swapped` (module; first run) | sentence | 2: `fixed_sentences_labels_and_table_are_in_the_draft`, `rows_labels_and_the_e1_clause`. |
| 52 | `recombination_tolerance` (module; final files) | check | 4: `main_command_writes_nothing_when_a_check_fails`, `main_study_gives_the_planted_delta_of_each_part`, `recombination_check`, `stated_numbers_and_the_handicap_statement_are_those_of_the_draft`. |
| 53 | `recombination_cover_unchecked` (module; final files) | check | 1: `recombination_check`. |
| 54 | `withdrawn_on_ambiguous_main` (module; final files) | check | 2: `main_study_gives_the_planted_delta_of_each_part`, `registry_keys_names_and_values`. |
| 55 | `withdrawn_on_ambiguous_ext` (module; first run) | check | 1: `extension_study_gives_the_planted_developer_balanced_delta`. |
| 56 | `e1_tie_off` (module; first run) | check | 1: `extension_rows_are_tied_to_the_registered_e1`. |
| 57 | `size_cells_swapped` (module; first run) | check | 5: `extension_command_gate_once_and_keys`, `registry_keys_names_and_values`, `rows_labels_and_the_e1_clause`, `size_lines_reads_the_cells_by_number`, `size_table_lines_are_those_of_the_draft`. |
| 58 | `stated_count_changed` (module; first run) | check | 2: `real_atoms_give_the_counts_of_the_addendum`, `stated_numbers_and_the_handicap_statement_are_those_of_the_draft`. |
| 59 | `missing_main_model_accepted` (module; final files) | check | 1: `main_study_is_the_registered_strict_analysis_on_the_whole_set`. Survived the first run; caught after a test was added. |
| 60 | `items_outside_partition_accepted` (module; first run) | check | 1: `extension_rows_are_tied_to_the_registered_e1`. |
| 61 | `driver_resamples_main` (driver; first run) | driver | 1: `main_command_gate_output_and_keys`. |
| 62 | `driver_seed_ext` (driver; first run) | driver | 1: `extension_command_gate_once_and_keys`. |
| 63 | `partition_written_despite_differences` (driver; first run) | driver | 1: `partition_command_needs_no_record_and_writes_no_key`. |
| 64 | `partition_overwrites` (driver; first run) | driver | 1: `partition_command_needs_no_record_and_writes_no_key`. |
| 65 | `partition_status_zero` (driver; first run) | driver | 1: `partition_command_needs_no_record_and_writes_no_key`. |
| 66 | `design_core_instead_of_summary` (driver; first run) | driver | 1: `extension_command_e1_supported_and_refusals_of_the_module`. |
| 67 | `partition_file_not_checked` (driver; first run) | driver | 1: `main_command_writes_nothing_when_a_check_fails`. |
| 68 | `size_lines_of_other_study` (driver; first run) | driver | 2: `main_command_gate_output_and_keys`, `main_command_writes_nothing_when_a_check_fails`. |
| 69 | `rerun_reason_not_stored` (driver; first run) | driver | 1: `extension_command_gate_once_and_keys`. |
| 70 | `e1_verdict_forced_in_driver` (driver; first run) | driver | 1: `extension_command_gate_once_and_keys`. |
| 71 | `keys_without_output_file` (driver; first run) | driver | 1: `main_command_gate_output_and_keys`. |

The test `module_has_no_command_line_and_the_gate_is_the_first_line` reads the files of the repository, so it cannot
see a scratch mutant; every gate mutant above was caught by a test that runs the command.

## 8. Missing in the foundation

Nothing in the foundation was edited. What S1 needed and built in its own test file:

- `summary_stub` holds only `E1: {supported}`. S1 ties its rows to E1 through `estimate` and `n_rows`; the test
  file computes that block with the registered `extension.balanced` (`e1_block`, `summary_for`).
- `small_frozen` has no item whose decoy equals an MoH value elsewhere and no item that is flagged only by its own
  neighbouring-context value. The test file adds one of each (`_elsewhere` and the fixture `world`).
- The factory draws answers at random; it cannot plant an answer. The test file plants main-frame answers
  (`plant_main`, with answers of other cells and answers that are not greedy) and outcome rows (`plant_outcomes`).
- There is no fixture and no stated layout for `results/tables/size_extension.csv` (section 3, point 9); the test
  file writes its own (`size_text`).
- Cost, not a gap: the registry stand-in of `temp_registry` inspects the call stack at every `put`, and the strict
  index of the frozen atoms takes most of the time of the test on real atoms.

## 9. Last lines

    pytest:  31 passed in 130.48s (0:02:10)
    ruff:    All checks passed!

Commands: `.venv/Scripts/python.exe -B -m pytest tests/test_strict_partition.py -p no:cacheprovider --basetemp
<scratch>` and `.venv/Scripts/python.exe -B -m ruff check --no-cache` on the three files. The three files have LF
line ends and no carriage return (counted byte by byte).

**Time.** The limit of 60 seconds was not shown. Every run of the whole file was made while other agents loaded the machine, and the time followed that load: 130 s in the last run (the line above), 147 s and 130 s before it, and about 65 s of wall time in the quietest run, which was made with an earlier version of the test file, before the last tests were added (the test on real atoms 26 s, all other tests together about 25 s, the rest start-up; the summary line of that run was not printed). The test on the real atoms takes 26 to 53 s by itself, nearly all of it in `a7.frozen()` and in the registered strict index of the 15,625 frozen atoms, which the foundation builds once per process. On a quiet machine the file should need about 50 s; this agent could not measure that.

## 10. Not done

- No result exists. `main` and `extension` have never run on real frames; they cannot run before the filing record.
- The official partition file was not written and no hash was taken; `configs/addendum7.yaml`,
  `configs/addendum7_amendments.yaml` and the filing record were not created.
- The reader of the size table rests on an assumed layout (section 3, point 9). It must be checked against
  `size_extension.py` when that module exists.
- No manuscript text: the pointer sentence of the long version, the rows of Table 4 of the short version and
  Table A6.18 itself belong to the agent that owns the manuscripts.
- The path of section 1.4 (the addendum is not filed) was not built.
- Mutants: 56 of the 71 results are from the run before the last change of `h1_cell` (section 7). They were not run again because each run took one to two minutes on the loaded machine.
- `make verify` and the whole test suite were not run, as instructed. Nothing was committed.
