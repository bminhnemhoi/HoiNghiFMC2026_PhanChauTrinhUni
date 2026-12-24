# size_extension: build report (S2 part A of Addendum 7; power lines of S1 and S3)

Written by an AI agent (Claude) on 24 December 2026. No person has checked the code, the tests or this report.
No model answer was read. No registry key was written. No official file of the repository was written.

Files of this module (the only files this agent created or edited):

- `src/vnsoc/analysis/size_extension.py` (functions; no command line) - imported below as `se`
- `scripts/analysis/size_extension.py` (commands `simulate`, `table`, `keys`) - below `drv`
- `tests/test_size_extension.py` (44 tests by default, 3 more switched off by default)
- `review/addendum7_build_2026-12-24/size_extension.md` (this report)

Plan: `review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md` (section 0; "S2, Part A"; "Order of work").
Addendum draft: `review/method_upgrade_2026-12-23/addendum7_draft_stored.md` (section 3; section 7).

## 1. Status in one paragraph

The module, its driver and its tests are built. The design computed from the real frozen atoms equals every number
that section 3 of the addendum prints (no difference). The registered simulation (48,000 simulated studies, B =
10,000) was NOT run: it needs about 8.1 process-hours on this machine, about 2.0 hours with four undisturbed
processes, which is over the 45 minutes allowed here. A reduced run (5 % of the replicates, B unchanged) was run
into the scratch folder as a check of the code; its file says in every row that it is not the table of Addendum 7.
`results/tables/size_extension.csv` does not exist, and the brackets of the table of section 3 are still open.

## 2. Clause of the plan or addendum -> function -> test

"A" is section 3 of the addendum draft, "P" the plan. Tests are in `tests/test_size_extension.py`.

| Clause | Function | Test |
|---|---|---|
| A "What is sized": E1 size = P(lo > 0 and p_one_sided <= 0.025), the registered decision; interval-only rate beside it | `se.e1_decision`, `se.fired`, `se.evaluate` (fields `fired`, `above`), `se.summarise` (`count`, `count_interval_only`) | `test_events_and_the_registered_decision_on_e1` (the source line of `extension.confirmatory` and its verdict on synthetic tables), `test_summarise_counts_rates_and_exact_intervals` |
| A companions and clean part: lo > 0; ambiguous part: hi < 0 | `se.LINES` (field `event`), `se.fired` | `test_events_and_the_registered_decision_on_e1`, `test_extension_lines_call_the_registered_estimator` |
| A "Each rate is reported with its exact binomial interval" | `se.summarise`, `se.rate_text` (both call `qc_summary.cp`) | `test_summarise_counts_rates_and_exact_intervals` (against `scipy.stats.binomtest`) |
| A "Inputs": frozen atoms, the partition, companion sets and doubt strata files; no model answer | `drv._read_inputs`, `se.item_table`, `se.check_structure`, `se.design` | `test_item_table_holds_the_three_files`, `test_inconsistent_inputs_stop`, `test_keys_command_starts_with_the_gate` (no answer frame is named in either file) |
| A "Simulator, fixed": label 4 counts with probability u_i/k_i; decoy_ks = k_i if the decoy is unflagged; models in the order of the config | `se.context`, `se.strict_flags`, `se.extension_outcome` | `test_strict_draw_follows_the_fixed_code_path` (against a row-by-row loop), `test_generator_moments_under_random_answers` |
| A "Code path, fixed": full structure simulated, A1 Vietnamese rows of the item set kept afterwards, `z = default_rng([seed, 1]).random(len(df))` before any row is dropped | `se.simulate_cell`, `se.effect` | `test_strict_draw_follows_the_fixed_code_path`, `test_generator_gets_the_parameters_of_the_cell` |
| A `extension.balanced(rows, foreign_s - decoy_ks, extension.weights(core, developer), n_boot, seed)`; companion 1 on a copy with the guideline as cluster | `se.evaluate` | `test_extension_lines_call_the_registered_estimator` |
| A "Main-study lines": `MODELS_M3`, relabelling of `sensitivity_m2._strict_frame`, `confirmatory.h1_delta`; G0 with the registered labels | `se.main_frame`, `se.evaluate` | `test_main_study_lines_use_the_registered_relabelling_and_h1`, `test_generator_moments_of_the_main_study_lines` |
| A "Nulls": each rule at its own boundary, computed from the files and used unrounded; N1 "interior null"; both generators | `se.raw_delta`, `se.foreign_at`, `se.design`, `se.STATED`, `se.stated_differences` | `test_expected_delta_equals_the_enumeration`, `test_boundary_and_planning_parameter`, `test_stated_numbers_are_compared`, `test_design_has_the_thirty_cells`; on the real atoms `test_slow_design_on_the_frozen_atoms_gives_the_numbers_of_the_addendum` |
| A model multipliers: weighted mean 1.09 (nine), 1.00 (three) | `se.multipliers`, `se.multiplier` | `test_model_multipliers_and_their_weighted_mean` |
| A "Power cells": `MODEST`; the true Δ each line implies; the cell at a true strict E1 of 0.06; family generator only, "not run" | `se.design`, `se.scenario_text`, `se.heading`, `se.NOT_RUN` | `test_design_has_the_thirty_cells`, `test_boundary_and_planning_parameter`, `test_power_cell_declares_an_excess_far_more_often` |
| A "Rules sized": nine lines | `se.LINES`, `se.LAYOUT` | `test_table_layout_is_the_table_of_section_3`, `test_lines_agree_with_the_modules_that_read_the_table` |
| A "Settings": 2,000 and 500 replicates, B = 10,000, seed = 20261223 + 100000 x cell + replicate, cell numbering | `se.REGISTERED`, `se.seed_of`, `se.replicates_of`, `se.jobs` | `test_settings_seeds_and_jobs`, `test_cells_are_numbered_as_in_the_first_column`, `test_design_numbers_in_the_fixed_text_are_the_settings`, `test_no_option_changes_the_number_of_resamples` |
| A "Fixed wording": title, [null] texts, headings, three sentences, never "at nominal level" | constants `se.TITLE`, `se.NULL_TEXT`, `se.HEAD_BELOW`, `se.HEAD_POWER`, `se.SENT_INCLUDES`, `se.SENT_ABOVE`, `se.SENT_BELOW`; `se.verdict`, `se.sentence` | `test_fixed_text_is_in_the_addendum_draft`, `test_no_text_of_the_module_says_nominal_level`, `test_sentences_follow_the_exact_interval_against_the_level` |
| A "printed beside E1 only for the E1 rule at 0.06995" | `se.summarise` (column `beside_e1`), `se.TOO_OFTEN_KEY` | `test_sentences_follow_the_exact_interval_against_the_level`, `test_registry_rows_of_a_registered_table` |
| A and P "Tests of the simulator": mean within 3 MCSE; "A failed test stops the run; no table is written" | `se.summarise` (`mean_estimate`, `mcse`, `mean_within_3_mcse`), `se.failed_checks`, `drv.cmd_simulate` | `test_simulator_check_stops_on_a_null_cell_only`, `test_simulate_stops_without_a_table_when_a_check_fails`; the generator against known moments: `test_generator_moments_under_random_answers` (f x p x sum of w rho), `test_generator_moments_of_the_main_study_lines` |
| Task: a null scenario rejects near the level on a small run | `se.replicate` | `test_null_scenario_rejects_near_the_level` (240 studies at the boundary of E1 on an invented structure); longer: `test_slow_null_cells_of_the_toy_with_more_replicates` |
| A table of section 3 (19 rows, 10 columns), the line below it, the closing count | `se.addendum_rows`, `se.markdown_lines`, `se.below_table`, `se.closing`, `se.addendum_markdown` | `test_table_layout_is_the_table_of_section_3`, `test_filled_table_has_the_layout_of_section_3`, `test_plan_table_has_the_same_cells_items_and_replicates` |
| A "Commitment": output `results/tables/size_extension.csv`, fixed by its SHA-256 | `se.table_csv`, `se.read_table`, `se.check_rows`, `drv.cmd_simulate` | `test_csv_round_trip_and_checks`, `test_official_table_is_written_once_and_never_replaced`, `test_files_are_those_of_section_7_and_the_gate_knows_them` |
| A and P keys `size.e1.*`; P section 0: no key before the filing record, the gate is called first | `se.keys`, `se.key_names`, `drv.cmd_keys` | `test_keys_refuses_without_the_filing_record`, `test_keys_command_starts_with_the_gate`, `test_keys_writes_the_registry_after_filing`, `test_keys_refuses_a_table_that_is_not_the_filed_registered_one`, `test_registry_rows_of_a_registered_table` |
| P "Order of work": `size_extension.py simulate` reads atoms, config and the three files; may run before filing | `drv.cmd_simulate` | `test_simulate_writes_a_check_table_and_no_key`, `test_simulate_refusals` |
| A sections 2.1, 4.1, 4.2: S1 and S3 print lines of this table | columns `cell`, `replicates`, `count`, `true_delta` of the CSV | `test_modules_that_read_the_table_find_their_lines` (through `strict_partition.size_lines` and `conflict_doubt.g0_power`) |

## 3. Differences between the plan and the addendum, and defects of either

Where the two differ the addendum was built. Nothing was settled silently.

1. Row labels. Plan: "S1, clean part", "S1, ambiguous part: interval below zero", "S1 main study, clean part", "S1 main
   study, ambiguous part: interval below zero", "S3, stratum G0". Addendum: "Section 2.1, clean part", "Section 2.1,
   ambiguous part, nine core models: interval below zero", "Section 4.1, clean part, three main models", "Section
   4.1, ambiguous part, three main models: interval below zero", "Section 4.2, stratum G0, three main models". Built:
   the addendum's.
2. Columns. The plan's table has 6 columns and puts the boundary value into the scenario cell. The addendum's has 10
   (separate "Foreign parameter", "Decoy rate" and one column per generator). Built: the addendum's.
3. Below the table the addendum adds "date of the run [date]" and the sentence "In the lines for the ambiguous part,
   X is the count with the family generator."; the plan has only the three notes. Built: the addendum's.
4. The addendum writes "Interval below 0.025"; the plan "Interval below". Same meaning.
5. Defect of the addendum, section 7: `data/interim/addendum7/doubt_strata_v1.csv` is listed as used in section 4.2
   only. Section 3 uses it too (the G0 line). The `keys` command pins it through the gate.
6. Defect of both: the file is "the table" in the text, but two other modules need one row per cell.
   `strict_partition.size_lines` and `conflict_doubt.g0_power` read the CSV by cell number and need exactly one row
   per cell with the columns `cell`, `replicates`, `count`, `true_delta`. Built: the CSV has 30 rows (one per cell)
   and 40 columns; the 19 rows and 10 columns of section 3 are derived from it (`se.addendum_rows`, command
   `table`) and tested against the draft. This departs from the wording "exactly the rows and columns of section 3"
   for the file, not for the printed table.
7. Defect of both: the stop rule has no provision for a false stop. The check "within 3 MCSE" is applied to the 22
   null cells; with a correct simulator at least one of 22 independent cells fails with a probability of about 6 %.
   Neither text says what follows (new seeds would be a deviation). Built: the run stops, writes no table, keeps
   the replicates in the checkpoint and tells the author; no option overrides it.
8. Scope of that check. The addendum names "E1 under N1" and "each rule at its own boundary". Built: every null cell
   (both generators, the N1 cells of the companions and the two ambiguous lines as well), each against the
   expectation the design computes. Power cells are compared and printed but do not stop the run.
9. "Tests of the simulator, run before the table": built as checks of the run's own replicates, made before the
   table is written, not as a separate earlier run.
10. "This sentence is printed beside E1 only for the E1 rule at 0.06995": the text does not say which generator.
    Both cells 0 (family) and 1 (guideline) are the E1 rule at 0.06995. Built: either cell prints it; the column
    `beside_e1` says which, and the key `size.e1.registered.boundary.too_often` is "yes" if either does. The author
    should settle this before the table is computed (see the caution in section 7).
11. The sentence of an E1 cell follows the size (the registered decision), not the interval-only rate. The lines for
    the ambiguous part and the power lines carry no sentence. A check of the code carries none either, because the
    sentences name 2,000 replicates.
12. Main-study lines: the addendum writes `simulate_real(seed, struct, effect, ...)` without defining `effect`.
    Built: `{"pi_foreign": f, "pi_decoy": 0.05}`, as for the extension lines. A test shows that the label-4 and
    decoy-match columns of the A1 Vietnamese rows are the same as with `power_addendum4.MODEST` and
    `confirmatory.NULL_EFFECT`, so no number of the table depends on this.
13. "Machine time" is not defined. Built: the sum over the replicates of the seconds each took in its process
    (process-hours), not the wall time.
14. The registered code the simulation calls without a registered hash (`power_addendum4.py`, `confirmatory.py`,
    `sensitivity_m2.py`, `qc_summary.py`): the addendum leaves to the author whether they enter
    `configs/addendum7.yaml`. The fingerprint column of the table records the SHA-256 of each of them, of the three
    input files, of the frozen structure and of the library versions; `keys` does not recompute it (section 9).
15. The CSV holds the machine seconds and the time stamps of the run, so a second full run gives other bytes although
    the counts are reproduced exactly (seeds). The driver therefore never replaces an official table whose content
    differs; the table is fixed by its SHA-256 once.
16. Names that neither text fixes: the commands `keys` and `table`, the options of `simulate`, and the key names
    under `size.e1.*` (listed by `se.key_names()`).
17. Noted, not this module: the line under Table A6.19 reads "not adjusted for the number of rows and companion
    intervals" in the plan and "not adjusted for the eight rows and seven companion intervals" in the addendum.

## 4. Open questions of the author that touch this module, and the default built

- Question 21 (power cells with the family generator only): built as the plan's default. Eight power cells, family
  generator; the guideline column of a power line prints "not run".
- Question 2 (file or not): the simulation and its table do not depend on it; the command `keys` does. Without a
  filing record no `size.e1.*` key can be written.
- Step 4 of "Order of work" (the table is computed before the addendum is filed): not done by this agent, see
  section 7. Questions 1 and 14 (one addendum text, the human gate of the deposit) change nothing in this module.

## 5. Commands and options

All through `.venv/Scripts/python.exe -B scripts/analysis/size_extension.py`.

- `simulate [--workers N] [--out FILE] [--inputs DIR] [--check FRACTION] [--dry-run]`. Not gated; writes no registry
  key; reads no answer. Reads the frozen atoms (`build_frame.load_frozen`), `configs/extension.yaml` and the three
  input files `data/interim/addendum7/strict_partition_v1.csv`, `companion_sets_v1.csv`, `doubt_strata_v1.csv`.
  Without options: the registered settings, table to `results/tables/size_extension.csv`, finished replicates to
  `logs/addendum7/size_extension_reps.jsonl` (a stopped run continues from there).
  `--workers` 1 to 4 (default 2). `--out`: write the table elsewhere. `--inputs`: take the three files by name from
  a folder (needs `--out`). `--check 0.05`: a check of the code with that fraction of the replicates and B
  unchanged (needs `--out`; every row says "check of the code: not the table of Addendum 7"). `--dry-run`: print the
  design and compare it with the numbers of section 3; simulate and write nothing. No option changes B, the seeds
  or the number of replicates of the registered run. Exit 1 and no table: the design differs from a number of
  section 3; a null cell fails the 3 MCSE check; an official table with other content exists.
- `table [--table FILE]`: prints the table of section 3 (19 rows, 10 columns, the line below, the sentences) from the
  CSV. Not named in the plan.
- `keys`: first line `gate.require_filed(root, need=[results/tables/size_extension.csv, the three input files])`.
  Then: the table must be the one with the registered settings, its simulator checks passed, and it must agree with
  the design computed from the filed input files and with the numbers of section 3. Writes the keys `size.e1.*` and
  `results/tables/size_extension_keys.json`.

Seeds: replicate seed = 20261223 + 100000 x cell + replicate (cells and replicates from 0), also the bootstrap
seed; strict draw `numpy.random.default_rng([seed, 1])`.

## 6. What was run on the real frozen atoms, and the counts against the plan's

Atoms only; every output went to the scratch folder
`C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\a7\size_extension`.

1. The three input files, with the commands of the modules that own them and `--out` (each exit 0):
   `inputs\strict_partition_v1.csv` (SHA-256 032af24e...33a40), `inputs\companion_sets_v1.csv` (aac0c25a...4585),
   `inputs\doubt_strata_v1.csv` (2a9690f6...d97e).
2. `simulate --dry-run --inputs ...\inputs --out ...`: exit 0, no difference from section 3.

| Quantity | Computed from the atoms | Plan and addendum |
|---|---|---|
| Items: E1 and companion 1; companion 2; companion 3; clean; ambiguous; G0 | 242; 180; 227; 161; 81; 175 | the same |
| Boundary parameter: E1 and companion 1; companion 2; companion 3; clean | 0.069951; 0.068699; 0.069411; 0.050000 | 0.06995; 0.06870; 0.06941; 0.05000 |
| Weighted mean of the model multipliers: nine core models; three main models | 1.0900; 1.0000 | 1.09; 1.00 |
| Expected strict E1 under N1 (before the multipliers) | -0.015764 (-0.014463) | -0.0158 (-0.0145) |
| True strict Δ at the modest effect: 242; one-value; errata-corrected; clean | 0.023744; 0.023314; 0.024593; 0.054500 | 0.0237; 0.0233; 0.0246; 0.0545 |
| Foreign parameter for a true strict E1 of 0.06 | 0.145883 | 0.14588 |
| Expected strict Δ of the ambiguous part under N1: nine models; three models | -0.047099; -0.043210 | -0.0471; -0.0432 |
| True Δ of the main-study power lines: clean part; stratum G0 | 0.050000; 0.050000 | 0.0500; 0.0500 |
| Cells; replicates | 30 (22 null, 8 power); 48,000 | the same |

The same comparison runs in `test_slow_design_on_the_frozen_atoms_gives_the_numbers_of_the_addendum`.

## 7. Time of the full simulation, and the reduced run

- Reduced run: `simulate --check 0.05 --workers 2 --inputs ...\inputs --out ...\check\size_extension_check_v1.csv`.
  100 replicates per null cell and 25 per power cell, B = 10,000: 2,400 simulated studies in 743 seconds with two
  processes (24.4 process-minutes), exit 0. Every cell had its mean within 3 MCSE of its expectation (the largest
  distance 2.6 MCSE, cell 22). All 2,400 intervals came from the registered "conservative" rule. A second call
  after the last code change took every replicate from the checkpoint and wrote the same bytes (SHA-256
  83ccf617...eaec3), so the file belongs to the code as delivered.
- From its seconds per replicate (0.25 to 1.6 by cell, measured while other programs used the machine): the
  registered settings need about 8.1 process-hours, about 2.0 hours with four undisturbed processes, longer on a
  machine as busy as during the measurement. That is over 45 minutes, so the full simulation was not run.
- The reduced file is a check of the code. Its numbers are not results and belong in no text. One thing in it is
  worth the author's attention before the registered run, as a caution only: with the guideline generator the
  rules that cluster by conflict family fired in clearly more than 2.5 % of the 100 studies at their boundaries
  (the E1 rule in 10, the clean part in 19, companion 3 in 15), while companion 1, which clusters by guideline, did
  not (4). If the registered run shows the same, the fixed sentence "the rule declared an excess too often when
  [null]" is printed, and by the reading of difference 10 it is printed beside E1. The addendum already says what
  that does: "A size above 0.025 qualifies a favourable E1."

## 8. Tests

- Last line of pytest (`tests/test_size_extension.py`, default): `44 passed, 3 skipped in 33.58s`.
- Last line of ruff on the three files: `All checks passed!`
- Switched off by default (about 90 seconds together; all three passed once):
  `VNSOC_A7_SLOW=1 .venv/Scripts/python.exe -B -m pytest tests/test_size_extension.py -p no:cacheprovider -k slow`.
  They are the design on the real frozen atoms, 600 studies in each of three null cells of the invented structure,
  and two worker processes against one.
- Default tests use an invented item set (90 items, 45 families, 21 guidelines) and invented or freshly simulated
  replicates. No test reads an answer; no test writes the real registry (its SHA-256 is compared before and after).
- Mutants: 53 changes of the module or the driver, each applied to a scratch copy of the code (never the
  repository): 53 caught, 0 survived. By kind: strict draw 7, decision 7, scenario 7, design 3, simulator check 3,
  table 9, key 2, gate 5, driver 10. List and first failing test of each:
  `...\size_extension\mut\results.json`, runner `...\size_extension\mut\run_mutants.py`.

## 9. Not done

1. The registered simulation: `results/tables/size_extension.csv` does not exist; the brackets of section 3 and
   part a of Table A6.19 are open. To produce it, once the three input files are at their places:
   `simulate --workers 4` (about 2 hours; a stopped run continues), then `table`.
2. The three input files were not written to `data/interim/addendum7/` (by instruction); the registered run reads
   them there.
3. No `size.e1.*` key exists. `keys` ran only in temporary roots of the tests.
4. `keys` does not recompute the fingerprint of the run. It relies on the SHA-256 of the table and of the three
   input files in the hash list; the registered code the simulation calls is pinned only if the author enters it
   (difference 14).
5. The reading of difference 10 (which generator prints the sentence beside E1) is not settled.
6. Nothing was committed. The hash list, the filing record, the gate, the factory and the fixtures were not touched.

## 10. Missing in the foundation

Nothing that stopped the build. Two points for the owner of the foundation:

- `vnsoc.paths.project_root()` follows the environment variables `VNSOC_ROOT` and `CLAUDE_PROJECT_DIR` before the
  place of the code. A copy of the code run from another folder therefore works on the repository unless
  `VNSOC_ROOT` is set. The mutant runner of this module sets it; other runners should too.
- `strict_partition.read_size_table` reads the CSV with the default float parser of pandas, which is not exact in
  the last digit (a true Δ of 0.05449999999999998 came back as 0.0544999999999999). No printed digit is affected.
