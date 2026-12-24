# Addendum 7 build: module `e1_companions` (S2 part B, companions of E1)

24 December 2026. Written by an AI agent (Claude). No person has checked this report, the code or the tests it
describes. Where the report says "checked" or "verified", the check was a program run by this agent.

Status: BUILT AND TESTED ON SYNTHETIC FRAMES. No result was computed on real answers. No registry key was written.
Addendum 7 is a draft that is not filed; nothing here may be reported as a result.

## 1. Files of this task

| File | Content |
|---|---|
| `src/vnsoc/analysis/e1_companions.py` | functions and fixed text; no command line, no gate call, no registry call |
| `scripts/analysis/e1_companions.py` | commands `sets` and `extension` |
| `tests/test_e1_companions.py` | 52 tests: 31 test functions, and one more with 21 cases (one fixed text each); synthetic frames only, plus one test on the frozen atoms (no answer) |
| `review/addendum7_build_2026-12-24/e1_companions.md` | this report |

Nothing else in the repository was created or edited by this agent. `git status` shows the three code files as
untracked and no change to `results/numbers.json`. All four files are UTF-8 with LF line ends (checked by a byte
count). No commit was made.

What this agent read: the plan (section 0, S2, "What goes into Addendum 7", "Order of work", the open questions), the
addendum draft (sections 1 to 3, 6, 7), `INTERFACE.md`, the code that the module and the driver import
(`extension.py`, `confirmatory.py`, `results_main.py`, `build_frame.py`, `atom_rules.py`), the gate, the frame
factory, `configs/extension.yaml`, `configs/registered_inputs.yaml`, and six entries of `results/numbers.json`.
It read the frozen atoms and the errata file through the `sets` command. It read no row of an answer frame, of
`grades_v1.parquet` or of anything under `data/runs/`.

## 2. What the module computes

E1 of Addendum 6 is the developer-balanced mean of (strict foreign match minus k times strict decoy match) over the
graded Vietnamese A1 answers of the core models, with conflict families as clusters. A companion repeats that call
with one thing changed. The module imports `extension.cell`, `extension.weights`, `extension.balanced` and
`extension.design`; it copies none of them.

| Row label (addendum, section 3) | Key segment | Item set | Clusters | Interval rule named in the row |
|---|---|---|---|---|
| Companion 1, guideline clusters | `guideline` | every item of the H1 set (column `c1_guideline_clusters`) | guidelines (a copy of the rows in which `conflict_family` holds the item's guideline) | registered interval, `conservative` |
| Companion 2, one foreign value | `one_value` | items with `k_foreign == 1` (column `c2_one_foreign_value`) | conflict families | registered interval, `conservative` |
| Companion 3, errata-corrected | `errata` | items that are not `leaving` in `results_main.errata_sets` (column `c3_errata_corrected`); the staying items are kept with the grades of the outcomes table | conflict families | registered interval, `conservative` |

Interval of every row: `extension.balanced(..., primary="conservative")`, which calls
`confirmatory.cluster_interval(primary="conservative")`; the driver passes `confirmatory.N_BOOT` (10,000) and
`confirmatory.BOOT_SEED` (20261001) and has no option for either. When the registered function falls back (fewer than
20 clusters, or all resamples equal) the row names the fall-back: `jackknife-t (fewer than 20 clusters)` or
`jackknife-t (resamples all equal)`. The P values that `extension.balanced` returns are dropped; no row, no key and
no field of the output file holds a P value. No row has a field "supported" and no row enters any decision.

## 3. Clause of the plan or addendum -> function -> test

"A" is the addendum draft `review/method_upgrade_2026-12-23/addendum7_draft_stored.md`; "P" is the plan
`review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md`. Functions without a prefix are in the module; `cmd_*`
are in the driver. Tests are in `tests/test_e1_companions.py`.

| Clause | Function or constant | Test |
|---|---|---|
| A 2.2, P S2 B "Estimands": E1 with (1) the guidelines as clusters, (2) the items with one foreign value, (3) the errata-corrected set | `COMPANIONS`, `companions`, `estimate`, `e1_rows`, `outcome` | `test_estimates_equal_the_planted_developer_balanced_means`, `test_each_item_set_by_construction` |
| A 2.2 "Data": the rows of `outcomes.parquet` that E1 uses, restricted to the item set of each companion | `e1_rows` (through `extension.cell`), `set_ids`, `tie_to_e1` | `test_estimates_equal_the_planted_developer_balanced_means`, `test_rows_are_tied_to_e1_of_the_summary` |
| A 2.2 "Data": errata file; the leaving items are removed; the staying items keep their grades | `companion_sets` (calls `results_main.errata_sets`), `ERRATA`, `ERRATA_RULE` | `test_sets_of_the_invented_items`, `test_each_item_set_by_construction`, `test_sets_on_the_frozen_atoms_give_the_counts_of_the_addendum` |
| A 2.2 "Data", A 7: the item sets are stored in `data/interim/addendum7/companion_sets_v1.csv`, fixed by its SHA-256 | `SETS`, `sets_csv`, `read_sets`, `validate_sets`; `cmd_sets`; `need=[ec.SETS]` in `cmd_extension` | `test_sets_file_is_stable_and_validated`, `test_sets_command_reads_atoms_only_and_writes_no_key`, `test_extension_needs_the_pinned_code_and_sets_file` |
| A 2.2 "Functions": a copy in which `conflict_family` holds the item's guideline, taken from the frozen atoms | `with_guideline_clusters`, `guideline_map`, `estimate(clusters="guideline")` | `test_interval_is_the_registered_rule_on_the_clusters_of_the_row`, `test_estimates_equal_the_planted_developer_balanced_means` (22 guidelines as clusters) |
| A 2.2: check before the deposit, on a synthetic frame: the wrapper equals `confirmatory.h1_delta(cluster_by="guideline")` | `h1_guideline_wrapper` | `test_wrapper_equals_h1_delta_with_guideline_clusters` (estimate and both limits to 1e-12, 22 clusters) |
| A 2.2: the check on the main frame (`h1.b10_delta` and its interval, to 0.001) is an assertion at the start of the gated command | `check_b10`, `CheckFailed`, `B10_KEY`, `B10_CI_KEY`, `B10_TOL`; step (1) of `cmd_extension` | `test_check_against_the_stored_key`, `test_extension_starts_with_the_check_on_the_main_frame` |
| A 2.2 "That number was already reported; the run showed no new one." | `CHECK_NOTE` (stored in the block `check_b10` of the output) | `test_fixed_text_is_in_the_addendum_draft`, `test_extension_end_to_end` |
| A 2.2 "Interval rule": the registered interval (conservative rule); A 2.0: every table row names its interval rule; all three companions are printed | `PRIMARY`, `INTERVAL_RULE`, `RULES`, field `interval_rule` of each row, key `ext.c.<name>.rule` | `test_constants_are_those_of_the_registered_code`, `test_interval_is_the_registered_rule_on_the_clusters_of_the_row`, `test_a_fallback_of_the_registered_interval_is_named_and_a_missing_interval_stops` |
| A 2.0: 10,000 resamples, seed 20261001; rule for builders: the driver uses the registered number and offers no option | `cmd_extension` passes `cf.N_BOOT`, `cf.BOOT_SEED` in its three calls | `test_driver_has_no_option_for_the_resamples_and_calls_the_gate_first`, `test_extension_end_to_end` |
| A 2.0: models are `core_models` of `extension.confirmatory`; primary grader tables only | `cmd_extension` (`g["summary"]["core_models"]`, `gate.read_frame(g, "outcomes")`), `extension.weights` | `test_extension_end_to_end`, `test_extension_with_eight_models`, `test_driver_has_no_option_for_the_resamples_and_calls_the_gate_first` (no word `g135` in either file) |
| A 2.0: fewer than nine models: the sentences use that number and the size table is labelled "computed for nine models" | `SIZE_LABEL`, fields `n_models`, `n_models_design`, `size_table_label` | `test_fewer_than_nine_models`, `test_extension_with_eight_models` |
| A 2.0, A 1.3: each driver runs once, after E1 to E4; a second run needs a stated reason, stored with the results | `gate.extension_gate(ec.OUT, a.rerun, root, need=[ec.SETS])`, first statement of `cmd_extension` | `test_extension_needs_the_summary_and_runs_once` |
| A 1.3, rule for builders: no key and no answer frame before the filing record; pinned code and files | the same gate call; `gate.read_frame` for both frames | `test_extension_needs_the_filing_record`, `test_extension_needs_the_pinned_code_and_sets_file`, `test_driver_has_no_option_for_the_resamples_and_calls_the_gate_first` |
| A 2.0: 95% interval, no P value; the verbs | `_row` (drops the P values), `VERBS`, `reading`, key `ext.c.<name>.reading` | `test_estimates_equal_the_planted_developer_balanced_means`, `test_reading_uses_the_fixed_verbs`, `test_extension_end_to_end` (no `"p_` in the output file) |
| A 2.0: each result is labelled "pre-specified, not independent of the main results" | `LABEL`; field `label` of the result and of each row; every registry note | `test_labels_notes_and_the_verdict_on_e1`, `test_extension_end_to_end` |
| A 2.0: the line on unadjusted intervals, printed under Table A6.19 | `UNADJUSTED`, `table()["under_the_table"]` | `test_fixed_text_is_in_the_addendum_draft`, `test_fixed_text_stands_in_the_section_that_fixes_it`, `test_key_names_and_table` |
| A 2.2 "Decision": no decision; A 2.0, A 2.4: E1 is decided by the registered driver and by nothing else | `e1_verdict` (reads `summary.json` and the key `ext.e1.supported`; computes nothing) | `test_verdict_is_the_registered_one`, `test_labels_notes_and_the_verdict_on_e1` |
| A 2.2 fixed sentence 1: the clause, its joining rule, the two examples | `CLAUSE_FORM`, `CLAUSE_EXAMPLES`, `PHRASES`, `clause_text`, `companion_clause`, key `ext.c.clause` | `test_clause_joins_the_names_in_the_fixed_order` (all seven sets of names, every input order), `test_clause_follows_the_registered_verdict_and_the_lower_limits` (all eight patterns), `test_extension_when_e1_is_not_supported_or_a_companion_is_not_above_zero` |
| A 2.2 fixed sentence 2: E1 supported and three lower limits above 0: no companion sentence | `companion_clause` | `test_clause_follows_the_registered_verdict_and_the_lower_limits`, `test_extension_end_to_end` |
| A 2.2 fixed sentence 3, A 2.4: E1 not supported: no clause, also when the E1 interval is above zero and the registered test is not passed; the rows are followed by "E1 was not supported; this row does not change that." | `NOT_SUPPORTED`, field `note` of each row, field `row_note`, key `ext.c.row_note` | `test_labels_notes_and_the_verdict_on_e1`, `test_extension_when_e1_is_not_supported_or_a_companion_is_not_above_zero` (cases b and c) |
| A 2.2: "Companions can qualify E1. They can never rescue it." | `QUALIFY`, `statements()["qualify"]` | `test_fixed_text_is_in_the_addendum_draft`, `test_key_names_and_table` |
| A 2.2: companion 2 keeps the handicap (items whose only foreign value is flagged) | `HANDICAP`, column `n_foreign_flagged`, `counts()["n_only_flagged"]`, key `ext.c.one_value.n_only_flagged` | `test_a_value_of_the_items_own_neighbouring_context_is_flagged`, `test_sets_of_the_invented_items`, `test_sets_on_the_frozen_atoms_give_the_counts_of_the_addendum` |
| A 2.2 "Place": Appendix 6, Table A6.19, part b; Table 4 of the short version | `PLACE`, `TABLE_COLUMNS`, `table()` (every result is a registry placeholder) | `test_key_names_and_table` |
| A 2.2: registry keys `ext.c.*` | `PREFIX`, `key_names()` (29 names), `keys()` | `test_key_names_and_table`, `test_extension_end_to_end` |
| P "Order of work": `e1_companions.py sets` reads the frozen atoms and the errata file, may run before the filing record, writes CSV only | `cmd_sets` | `test_sets_command_reads_atoms_only_and_writes_no_key`, `test_sets_command_loads_the_frozen_atoms_with_their_checks` |
| A 1.1: the items are the same items of the H1 set | `companion_sets` (rows: `in_h1` of the per-atom table), `SAME_ITEMS` | `test_sets_of_the_invented_items`, `test_sets_on_the_frozen_atoms_give_the_counts_of_the_addendum` |
| A 6.3: the companion clause is recorded as a deviation in `docs/DECISIONS.md` | no code; see section 6 below | none |

Labels. The module has extension rows only, so the label of every row is "pre-specified, not independent of the main
results". It has no main-study row, hence no row labelled post hoc or exploratory. The block `check_b10` is not a
row: it reproduces a number that is already in the registry and writes no key.

## 4. Commands and options

```
export PYTHONUTF8=1 PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1
.venv/Scripts/python.exe -B scripts/analysis/e1_companions.py sets [--out PATH]
.venv/Scripts/python.exe -B scripts/analysis/e1_companions.py extension [--rerun "REASON"]
```

`sets` (atoms only; may run before the filing record). Loads the frozen atoms with `build_frame.load_frozen()` (which
checks the frozen files and the registered inputs, the errata file included), builds the sets table, prints its
counts, and compares them with the counts that the addendum prints (`ADDENDUM_COUNTS`). When a count differs it
writes nothing and returns 1. Otherwise it writes `data/interim/addendum7/companion_sets_v1.csv`, or the file named
by `--out`, and prints the SHA-256 of the bytes. It calls no gate, reads no answer and writes no registry key. Most
of its time is the strict index of the MoH values (about 17 seconds for the same work inside the test file).

`extension` (gated; once). Order of its steps:

1. `gate.extension_gate(ec.OUT, a.rerun, root, need=[ec.SETS])`: the filing record, the pinned code and the pinned
   sets file, `results/extension/summary.json`, and no earlier output unless `--rerun REASON`.
2. The check on the main frame: `h1_guideline_wrapper` on `gate.read_frame(g, "main")`, then `check_b10` against the
   registry keys `h1.b10_delta` and `h1.b10_delta_ci`. A `CheckFailed` stops the command before any extension table
   is read.
3. `verify_registered("analysis", None, ("configs/extension.yaml", "src/vnsoc/analysis/extension.py"))`.
4. `e1_verdict`: `confirmatory.E1.supported` of `summary.json` must agree with the registry key `ext.e1.supported`
   written by `scripts/analysis/extension.py`.
5. `gate.read_frame(g, "outcomes")`; `tie_to_e1`: the rows give back the estimate and the three counts of E1 in
   `summary.json`.
6. `companions`; the output file `results/extension/e1_companions.json`; then the 29 keys.

`--rerun REASON` is its only option. There is no option for the resamples, the seed, a dry run or the gate.
`main(argv=None, root=None, fz=None, errata=None, expected=None)`: `root`, `fz`, `errata` and `expected` exist for
tests in a throw-away root.

Sets file, one row per item of the H1 set, sorted by `atom_id`, UTF-8, LF. Columns: `atom_id`, `guideline`,
`conflict_family`, `k_foreign`, `n_foreign_flagged`, `errata` (`leaving`, `staying` or empty),
`c1_guideline_clusters`, `c2_one_foreign_value`, `c3_errata_corrected` (1 or 0). Another module reads it with
`e1_companions.read_sets(path)`, which validates it, and takes a set with `e1_companions.set_ids(sets, companion)`.

Registry keys (29; none is written yet):

| Keys | Content |
|---|---|
| `ext.c.guideline.est`, `ext.c.one_value.est`, `ext.c.errata.est` | estimate of the row |
| `ext.c.<name>.ci` | 95% interval of the row |
| `ext.c.<name>.n`, `.n_items`, `.n_clusters` | graded answers, items with a graded answer, clusters |
| `ext.c.<name>.n_set` | items of the set in the sets file |
| `ext.c.<name>.rule` | the interval rule of the row |
| `ext.c.<name>.reading` | the fixed verb for the interval |
| `ext.c.errata.n_leaving`, `ext.c.errata.n_staying`, `ext.c.one_value.n_only_flagged` | counts of the sets file |
| `ext.c.clause` | the clause that follows the E1 sentence; empty when there is none |
| `ext.c.row_note` | "E1 was not supported; this row does not change that." or empty |

Keys that must exist in the registry before `extension` runs: `h1.b10_delta`, `h1.b10_delta_ci` (both exist) and
`ext.e1.supported` (does not exist yet; the registered driver writes it).

## 5. Differences between the plan and the addendum, defects of either, and what was built

The addendum governs. None of the points below was settled silently.

1. **Line under Table A6.19.** The plan prints "The intervals are 95% intervals, one per row, not adjusted for the
   number of rows and companion intervals. No row carries a decision." The addendum (section 2.0) prints "The
   intervals of this section are 95% intervals, one per row, not adjusted for the eight rows and seven companion
   intervals. No row carries a decision." Built: the addendum's sentence (`UNADJUSTED`). Its words "of this section"
   refer to a section of the addendum and read oddly under a table of Appendix 6; the author may want to fix the
   wording before filing.
2. **"Companions can qualify E1".** The plan: "Companions can qualify E1, never rescue it." The addendum: "Companions
   can qualify E1. They can never rescue it." Built: the addendum's (`QUALIFY`).
3. **The sentence on the one earlier run of the check.** The plan attributes it to "the methods reviewer" and says
   it "reveals no new one"; the addendum says "An AI agent that reviewed the plan" and "That number was already
   reported; the run showed no new one." Built: the addendum's last sentence as the stored note (`CHECK_NOTE`).
4. **Defect of the addendum: "three rows with a fixed sentence" in section 2.2.** Section 2.0 counts three rows of
   section 2.2 with a fixed sentence. Section 2.2 gives no sentence per row: it gives one conditional clause and one
   suffix for the table. Built: the fixed verb of section 2.0 for each row (key `ext.c.<name>.reading`), the single
   clause and the suffix. No sentence per row was invented.
5. **Defect of both texts: "included zero".** The condition of the clause is "the lower limit is not above 0". The
   wording is "the interval included zero". For a companion whose whole interval lies below zero the wording is
   false. Built as written; the output names such rows in the field `below_zero`, and the command prints a warning
   that tells the operator to report it to the author. The clause text itself is not changed.
6. **Step at which the counts of the sets file become keys.** The plan (step 6) writes the keys of the atoms-only
   commands with the main-frame runs. This module has no main-frame command, and `sets` may write no key, so the four
   counts (`n_set`, `n_leaving`, `n_staying`, `n_only_flagged`) are written by `extension`, at step 7. Until then the
   handicap sentence has no keys to print its two numbers from.
7. **Not fixed by either text; reading taken (marked `READING` in the code).**
   a. The layout of the sets file (columns in section 4 above). `size_extension` depends on it.
   b. The name of the output file, `results/extension/e1_companions.json`.
   c. The names of the 29 keys after the prefix `ext.c`.
   d. The columns of Table A6.19, part b (`TABLE_COLUMNS`: Row, Items, Clusters, Graded answers, Δ, interval,
      Interval rule, Reading, Status, Note).
   e. The names of the two fall-back rules of the registered interval.
   f. The clause for the pairs (1, 2) and (2, 3): the addendum prints the pair (1, 3) and the triple only; the two
      other pairs follow the same joining rule.
   g. A companion without a finite interval stops the command with `Inconsistent`; it is not called "included zero".
   h. Weights inside a restricted set: the same call as E1 on the restricted rows, so each developer keeps the same
      total weight in every companion and a model's weight is spread over its graded answers of that set.
   i. "The staying items keep their frozen grades": the module takes the grades of `outcomes.parquet` as they are and
      regrades nothing.
8. **Checks added beyond the text.** They stop the command and change no estimate; the author may strike any of them.
   a. `tie_to_e1`: the rows read here give back the estimate (to 1e-9), the graded answers, the items and the clusters
      of E1 in `summary.json`.
   b. `e1_verdict`: `summary.json` and the registry key `ext.e1.supported` must agree, and the key must come from
      `scripts/analysis/extension.py`.
   c. `verify_registered` on `configs/extension.yaml` and `src/vnsoc/analysis/extension.py`.
   d. `sets` writes no file when its counts differ from those the addendum prints.
   e. An item of E1 that the sets file lacks stops the command.
9. **Placeholder for "the 23 guidelines".** `statements()` fills the count of guidelines from
   `ext.c.guideline.n_clusters`, the number of guidelines with a graded answer. It equals the count of the sets file
   only when every guideline has a graded answer. A separate key for the count of the sets file was not added.
10. **Label when the addendum is not filed (A 1.4, plan question 2).** The module has one label, the pre-specified
    one, and the gate refuses without the record. Code cannot tell whether the deposit came before the grading. If
    the author decides not to file, `LABEL` and the gate call must be changed by hand after the entry in
    `docs/DECISIONS.md`, and the hashes of the module change with it.

## 6. Open questions of the author that touch this module, and the default built

| Question | Default built |
|---|---|
| Plan question 1 (one Addendum 7 text) | The tests compare the fixed text with `review/method_upgrade_2026-12-23/addendum7_draft_stored.md` and find sections by their headings ("### 2.0 Rules for all rows of this section", "### 2.2 Companions of E1", "### 2.4 No analysis of this addendum can rescue E1"). If the filed text is another file or renumbers these sections, the constant `DRAFT` and the three headings in the test file must follow, and the hash of the test file changes. |
| Plan question 2 (file or not) | Filing is assumed: the gate refuses without the record and the label is the pre-specified one (point 10 above). |
| Plan question 3 (the long version has no extension section) | `PLACE` is the addendum's: Appendix 6, Table A6.19, part b, and Table 4 of the short version. Nothing is prepared for the long version. |
| Addendum 6.3, bracket "[decision number, date]" | Not filled. A search of `docs/DECISIONS.md` for "companion clause" and "included zero" found no entry. The entry is needed before filing; this agent may not edit `docs/`. |
| Plan question 21 (choices of the revising agent) | Does not change this module. The sets file that `size_extension` reads has the layout of section 4. |

## 7. Run on the real frozen atoms

Command `sets` with `--out` under the scratch folder (it reads no answer). The official file
`data/interim/addendum7/companion_sets_v1.csv` was NOT written; the folder `data/interim/addendum7/` does not exist.

| Count | Computed | Printed in the addendum |
|---|---|---|
| items of the H1 set (`n_h1`) | 242 | 242 |
| guidelines (`n_guidelines`) | 23 | 23 |
| items with one foreign value (`n_one_value`) | 180 | 180 |
| errata-corrected set (`n_errata`) | 227 | 227 |
| leaving items (`n_leaving`) | 15 | 15 |
| staying items (`n_staying`) | 4 | 4 |
| items of companion 2 whose only foreign value is flagged (`n_only_flagged`) | 57 | 57 |
| conflict families of the H1 set | 191 | not printed in the draft (registry key `h1.n_families` = 191) |
| conflict families of companion 2 | 141 | not printed |
| conflict families of companion 3 | 176 | not printed |

Exit code 0. Output: `C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\a7\e1_companions\real\companion_sets_v1.csv`,
242 rows and a header, SHA-256 `aac0c25a63341966f38aca075699bcfefbf776dfce4ae9f0c114197b12294585`. A second count
of that file with a different tool (awk) gave the same numbers. The scratch file is a check only: the file that the
hash list pins is the one that `sets` writes without `--out` at step 4 of the plan. The run took 4 minutes 36 seconds
because other processes loaded the machine.

The same counts are asserted by `test_sets_on_the_frozen_atoms_give_the_counts_of_the_addendum`, which skips when the
frozen data are absent.

## 8. Mutants

48 mutants of the module and the driver, each applied to a scratch copy of the code
(`C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\a7\e1_companions\mut\tree`), never to the
repository. Each run: `pytest tests/test_e1_companions.py -x` in the copy. 48 of 48 were killed;
none survived. After the run the copies were byte-identical to the repository files (`cmp`) and the unchanged copy
passed (51 passed, 1 skipped).

Limits of this evidence. The copy holds no frozen data, so the test on the real atoms is skipped there and no kill
rests on it. With `-x` the test named is the first that fails in file order; it is not always the most specific one.
Three first failures are coarse: `gate_sets_not_pinned` fails on a `KeyError` at the stored hash (the variant
`gate_sets_not_pinned_quiet` removes that side effect and is killed by the test of the pinned file); `key_prefix`
fails first in the test that looks for `ext.c.*` in section 2.2 of the draft; `key_none_written` fails first in the
comparison of the key set after a passing run.

Two tests were added while the mutants were being written, because this agent judged that the test file as it
then stood would not catch them: `test_a_value_of_the_items_own_neighbouring_context_is_flagged` (for
`flag_exclude_self`) and `test_extension_checks_the_registered_inputs_it_uses` (for `gate_registered_unchecked`).
That judgement came from reading the tests; the earlier test file was not run against the two mutants, so no
survivor was observed. No mutant survived the test file as it stands.

| Mutant | Kind | Change | First failing test |
|---|---|---|---|
| `set_not_restricted` (module) | item set | every companion uses all rows of E1 (no restriction to its item set) | `test_estimates_equal_the_planted_developer_balanced_means` |
| `set_c2_all_items` (module) | item set | companion 2 takes items with one or two foreign values (set and validation both changed) | `test_sets_of_the_invented_items` |
| `set_c2_file_only` (module) | item set | the column of companion 2 is 1 for every item | `test_sets_of_the_invented_items` |
| `set_errata_swapped` (module) | item set | leaving and staying items swapped | `test_sets_of_the_invented_items` |
| `set_errata_drops_staying` (module) | item set | companion 3 removes the staying items too | `test_sets_of_the_invented_items` |
| `flag_exclude_self` (module) | item set | the flag count ignores the item's own neighbouring context (`exclude_self=True`) | `test_a_value_of_the_items_own_neighbouring_context_is_flagged` |
| `rows_keep_ungraded` (module) | item set | ungraded answers are kept | `test_estimates_equal_the_planted_developer_balanced_means` |
| `rows_english` (module) | item set | the English A1 cell instead of the Vietnamese one | `test_estimates_equal_the_planted_developer_balanced_means` |
| `stray_check_disabled` (module) | item set | an item of E1 that the sets file lacks no longer stops the run | `test_fewer_than_nine_models` |
| `weight_equal_models` (module) | weight | every model the same weight instead of the developer-balanced weights | `test_estimates_equal_the_planted_developer_balanced_means` |
| `weight_h1_wrapper` (module) | weight | the wrapper of the check gives every model weight 1 instead of its number of rows | `test_wrapper_equals_h1_delta_with_guideline_clusters` |
| `sign_plus` (module) | sign | outcome: foreign plus decoy | `test_estimates_equal_the_planted_developer_balanced_means` |
| `sign_reversed` (module) | sign | outcome: decoy minus foreign | `test_estimates_equal_the_planted_developer_balanced_means` |
| `sign_limit` (module) | sign | `lower_above_zero` true for a lower limit equal to 0 | `test_each_item_set_by_construction` |
| `rule_bca` (module) | interval rule | `primary="bca"` in `estimate` | `test_estimates_equal_the_planted_developer_balanced_means` |
| `rule_constant` (module) | interval rule | `PRIMARY = "jackknife_t"` | `test_constants_are_those_of_the_registered_code` |
| `rule_family_clusters` (module) | interval rule | companion 1 keeps the conflict families as clusters | `test_estimates_equal_the_planted_developer_balanced_means` |
| `rule_no_interval` (module) | interval rule | a row without a finite interval is not stopped | `test_a_fallback_of_the_registered_interval_is_named_and_a_missing_interval_stops` |
| `resamples_2000` (driver) | interval rule | the driver passes 2,000 resamples to `companions` | `test_extension_end_to_end` |
| `seed_other` (driver) | interval rule | the driver passes seed 1 to `companions` | `test_extension_end_to_end` |
| `label_post_hoc` (module) | label | `LABEL = "exploratory, post hoc"` | `test_fixed_text_stands_in_the_section_that_fixes_it` |
| `label_note_never` (module) | label | the sentence for an unsupported E1 never follows a row | `test_labels_notes_and_the_verdict_on_e1` |
| `label_size_table` (module) | label | the size table is labelled "computed for nine models" also with nine models | `test_fewer_than_nine_models` |
| `label_verbs_swapped` (module) | label | the verbs "was below zero" and "was not distinguishable from zero" swapped | `test_reading_uses_the_fixed_verbs` |
| `label_p_value_kept` (module) | label | each row keeps a P value | `test_estimates_equal_the_planted_developer_balanced_means` |
| `gate_filed_only` (driver) | gate call | `gate.require_filed` instead of `gate.extension_gate` (no summary, no run-once) | `test_extension_needs_the_filing_record` |
| `gate_rerun_always` (driver) | gate call | a rerun reason is always passed to the gate | `test_extension_needs_the_summary_and_runs_once` |
| `gate_sets_not_pinned` (driver) | gate call | `need=[ec.SETS]` removed | `test_extension_needs_the_filing_record` |
| `gate_table_before_check` (driver) | gate call | the outcomes table is read before the check on the main frame | `test_extension_starts_with_the_check_on_the_main_frame` |
| `gate_sets_writes_a_key` (driver) | gate call | `sets` writes a registry key | `test_sets_command_reads_atoms_only_and_writes_no_key` |
| `gate_sets_counts_ignored` (driver) | gate call | `sets` writes the file although a count differs from the addendum | `test_sets_command_reads_atoms_only_and_writes_no_key` |
| `gate_frozen_unverified` (driver) | gate call | `build_frame.load_frozen(verify=False)` | `test_sets_command_loads_the_frozen_atoms_with_their_checks` |
| `gate_registered_unchecked` (driver) | gate call | the call of `verify_registered` removed | `test_extension_checks_the_registered_inputs_it_uses` |
| `check_disabled` (module) | gate call | the check against `h1.b10_delta` never fails | `test_check_against_the_stored_key` |
| `check_tolerance` (module) | gate call | tolerance of the check 0.010 instead of 0.001 | `test_constants_are_those_of_the_registered_code` |
| `tie_disabled` (module) | gate call | the tie to E1 of `summary.json` never fails | `test_rows_are_tied_to_e1_of_the_summary` |
| `verdict_any_source` (module) | gate call | `ext.e1.supported` accepted from any source | `test_verdict_is_the_registered_one` |
| `verdict_registry_ignored` (module) | gate call | a registry verdict that contradicts `summary.json` is accepted | `test_verdict_is_the_registered_one` |
| `verdict_always_supported` (driver) | gate call | the driver passes `e1_supported=True` | `test_extension_when_e1_is_not_supported_or_a_companion_is_not_above_zero` |
| `gate_sets_not_pinned_quiet` (driver) | gate call | `need=[ec.SETS]` removed and the stored hash taken from the file itself | `test_extension_needs_the_pinned_code_and_sets_file` |
| `key_prefix` (module) | key name | `PREFIX = "ext.k"` | `test_fixed_text_stands_in_the_section_that_fixes_it` |
| `key_one_renamed` (module) | key name | key `.n_set` renamed `.n_universe` | `test_key_names_and_table` |
| `key_none_written` (driver) | key name | no key is written | `test_extension_needs_the_filing_record` |
| `sentence_not_supported` (module) | sentence | "... this row does not change it." | `test_fixed_text_is_in_the_addendum_draft` |
| `sentence_joiner` (module) | sentence | names joined with " and " instead of " and with " | `test_clause_joins_the_names_in_the_fixed_order` |
| `sentence_clause_rescues` (module) | sentence | the clause is built also when E1 is not supported | `test_clause_follows_the_registered_verdict_and_the_lower_limits` |
| `sentence_under_table` (module) | sentence | the line under the table in the plan's wording | `test_fixed_text_is_in_the_addendum_draft` |
| `sentence_clause_order` (module) | sentence | names joined in the order of the input | `test_clause_joins_the_names_in_the_fixed_order` |

Count by kind: item set 9, weight 2, sign 3, interval rule 6, label 5, gate call 15, key name 3, sentence 5.

## 9. Last lines of the final runs

```
pytest tests/test_e1_companions.py -p no:cacheprovider --basetemp <scratch>/pt
52 passed in 45.94s

ruff check --no-cache src/vnsoc/analysis/e1_companions.py scripts/analysis/e1_companions.py tests/test_e1_companions.py
All checks passed!
```

Time. Wall time of the final run, interpreter start included: 53 seconds; the run before it: 56 seconds. About twenty
other Python processes were running on the machine during both. An earlier run of 50 tests under heavier load took
68 seconds. The test on the real atoms takes 17 of those seconds (the strict index). The file is under the limit of
60 seconds with a small margin; on a loaded machine it can exceed it.

The whole test suite and `make verify` were not run (rule of this build). Whether any other test of the repository
lists analysis modules or drivers and now meets these three new files is therefore not known.

## 10. Warnings on assumptions

- The three companions use the same answers as E1. They are not independent of E1 or of each other, and the seven
  companion intervals and eight rows of section 2 are not adjusted for their number.
- Companion 1 has at most 23 clusters. The conservative rule takes the outermost limits of BCa, expanded BCa and
  jackknife-t; with so few clusters its coverage is not known from this build. Below 20 clusters the registered
  function gives jackknife-t only, and the row says so.
- Companions 2 and 3 have fewer clusters than E1 (141 and 176 conflict families on the frozen atoms, against 191).
- The developer-balanced weights are those of E1 applied to the restricted rows: a developer with few graded answers
  in a set gets more weight per answer.
- The check against `h1.b10_delta` holds only because `extension.balanced` divides a model's weight by its number of
  rows; the wrapper passes each model's row count, so every answer weighs the same. This was shown on a synthetic
  frame to 1e-12, not on the main frame.
- The main frame of the check is the one the gate serves, `data/processed/analysis_main_dr9/frame.parquet`
  (grader 1.4.0). The choice is the gate's, not this module's. This agent did not run the check on that frame.
- No decision rule (DR) of the plan of the project is applied by this module, and the module takes no decision.

## 11. Not done

- No result on real answers: `extension` was never run outside throw-away roots with synthetic frames, and the check
  against `h1.b10_delta` was not run on the main frame by this agent.
- The official sets file was not written; no key was written; `hashes --write` was not run; `configs/addendum7.yaml`,
  `configs/addendum7_amendments.yaml` and the filing record were not created.
- No entry in `docs/DECISIONS.md` for the companion clause (addendum 6.3).
- No manuscript text and no Table A6.19: `table()` and `statements()` hold the layout and the sentences with registry
  placeholders for the agent that owns the manuscripts.
- No commit.

## 12. Missing in the foundation

Nothing that blocked this module. One note: `a7.summary_stub` holds no number of E1, as its docstring says, so the
tests that need the E1 block call the registered `extension.confirmatory` on the synthetic outcomes table (200
resamples) and plant the verdict.
