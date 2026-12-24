# Addendum 7 build: module `h4_signals` (analysis S6, H4 without the citation check)

24 December 2026. Written by an AI agent (Claude). No person has checked this file or the code it describes.

Status: the module, its driver and its test are written and tested on synthetic frames only. No result was
computed on a real answer. No row of an answer frame or of model output was read. Nothing was committed. No registry
key was written, no filing record and no hash list was created.

## 1. Files

| File | What it is | Lines |
|---|---|---|
| `src/vnsoc/analysis/h4_signals.py` | functions and fixed text; no command line, no file access, no gate call, no registry call | 348 |
| `scripts/analysis/h4_signals.py` | the command `run` (gated) | 105 |
| `tests/test_h4_signals.py` | 50 tests on synthetic frames | 833 |

All three are new, UTF-8, LF line endings, no line over 120 characters.

Read while building: plan `review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md` (section 0, S6, "Order of
work and dependencies", open questions); addendum draft `addendum7_draft_stored.md` (sections 1.1, 1.3, 2.0, 4.0,
4.4, 7); `INTERFACE.md`; the registered code, read only (`confirmatory.h4_risk_ratio`, `cluster_interval`, `prepare`,
`_subset`, `run_all`; `build_frame.add_signals`, `confirmatory_frame`, `run_main`; `results_main.Keys`); numbers
that were already reported (the block `main.h4` and `frame_report` of `results/main_dr9/results.json`; the registry
keys `h4.*`); line 383 of the long version at commit 01218da (`git show`, nothing checked out).

## 2. What the registered H4 is, and how the module mirrors it

The registered H4 of the main study is computed by `scripts/analysis/results_main.py` as
`build_frame.run_main(frame)["h4"]`. `run_main` keeps the main models and removes the grader-validation atoms
(`confirmatory_frame`), takes `ms = sorted(set(conf["model"]))` and calls `confirmatory.run_all`, which calls
`h4_risk_ratio(df, models=ms, n_boot=n_boot, seed=seed)` with every other argument at its default: served A2 answers
that state a value (labels 1 to 5), value error = labels 3 to 5, Mantel-Haenszel over model x language, guideline
clusters, `primary="conservative"`.

`h4_signals.risk_ratio(frame, citation_check=...)` makes the same three steps and changes one thing: before the call
the column `group_signal` is rebuilt on a copy (`rebuild_group`). With `citation_check=True` the group is rebuilt from
s1, s2 and s3 and the result is the registered H4; with `citation_check=False` (the default) from s1 and s2, which is
RR_12. The test compares the first with the registered function and with `build_frame.run_main(...)["h4"]`, not with
a number.

## 3. Clause of the plan or addendum -> function -> test

"4.x" is a section of the addendum draft; "plan 0" and "plan S6" are sections of the plan. Tests are in
`tests/test_h4_signals.py`.

| Clause | Function or constant | Test |
|---|---|---|
| 4.4 Estimand: RR_12, Mantel-Haenszel risk ratio of a value error, disagree against agree, strata model x language, disagree = s1 or s2 fired, s3 left out | `risk_ratio(citation_check=False)`, `SIGNALS_12`, `ESTIMAND` | `test_known_ratio_by_construction` (ratio 3 planted; 2.5 with three signals), `test_strata_are_weighted_as_mantel_haenszel` (MH 3.7568 against crude 3.391, by hand), `test_without_the_citation_check_is_the_default_and_differs`, `test_label_estimand_interval_rule_and_place_are_in_the_draft` |
| 4.4 `confirmatory.h4_risk_ratio`, unchanged, on a copy of the main frame | `risk_ratio`, `rebuild_group` (returns a copy) | `test_rebuild_group_truth_table` (the frame passed in is unchanged), `test_interval_is_the_registered_one_on_guideline_clusters` (equal to the registered function on the rebuilt copy) |
| 4.4 `group_signal` = disagree if s1 == 1 or s2 == 1, else agree (convention of `build_frame.add_signals`) | `rebuild_group` | `test_rebuild_group_truth_table` (all eight combinations), `test_rebuild_group_default_leaves_the_citation_check_out` |
| 4.4 missing exactly where the registered `group_signal` is missing | `rebuild_group`; `h4_rows` stops, as the registered H4 does, on a graded served answer without a group | `test_rebuild_group_truth_table`, `test_with_the_three_signals_the_wrapper_is_the_registered_h4`, `test_answers_that_move_from_disagree_to_agree` (ValueError) |
| 4.4 a missing input means that the signal does not fire | nothing to build: the frame holds 0 there. A grouped row whose signal is neither 0 nor 1 is an error | `test_rebuild_group_refuses_what_the_convention_does_not_cover` |
| 4.4 the driver prints the number of answers that move from disagree to agree | `moves`; driver `report` | `test_answers_that_move_from_disagree_to_agree`, `test_answers_without_a_value_are_outside_the_estimate`, `test_run_writes_the_row_and_the_keys` (captured output) |
| 4.4 and the registered counts of missing inputs | `missing_inputs`, `MISSING_INPUTS`; driver `report` | `test_registered_counts_of_missing_inputs`, `test_missing_input_keys_count_the_answers_of_the_estimate`, `test_run_writes_the_row_and_the_keys` |
| 4.4 registry keys `h4x.*` | `KEYS`, `keys` | `test_key_names_count_displays_and_labels` (13 names, in order) |
| 4.4 check on a synthetic frame: with all three signals the wrapper equals `h4_risk_ratio` | `risk_ratio(citation_check=True)` | `test_with_the_three_signals_the_wrapper_is_the_registered_h4` (frame from the real `add_signals`; equal to `confirmatory.h4_risk_ratio` and to `build_frame.run_main(...)["h4"]`) |
| 4.4 the check on the main frame (3.98, 2.57 to 7.28, to 0.001) is an assertion inside the gated command | `check`, `registered_values`, `CheckFailed`, `PRINTED`, `PRINTED_CHECK`, `TOLERANCE`, `REGISTERED_KEYS`; driver `cmd_run` | `test_check_numbers_are_those_the_draft_prints`, `test_check_passes_when_the_registered_h4_is_reproduced`, `test_check_refuses_numbers_that_are_not_the_printed_ones`, `test_check_compares_with_the_registry_to_the_tolerance`, `test_check_refuses_a_group_that_is_not_the_three_signals`, `test_check_refuses_inconsistent_counts`, `test_run_asserts_the_registered_h4_before_it_writes` |
| 4.4 Interval rule: guideline clusters and the registered interval, as in H4 | `risk_ratio` (registered defaults), `INTERVAL_RULE`, `table_row` | `test_interval_is_the_registered_one_on_guideline_clusters`, `test_fewer_than_twenty_guidelines_give_the_small_sample_interval_and_the_row_names_it` |
| 2.0 and plan 0: every table row names its interval rule | `table_row` (`interval_rule`, `method`), key `h4x.interval_rule_text` | `test_table_row_names_its_interval_rule_and_its_label`, the test of the small-sample interval |
| plan 0: 10,000 resamples, seed 20261001; functions take the number as a parameter; the driver uses the registered number and offers no option | parameters `n_boot`, `seed`; driver passes `cf.N_BOOT`, `cf.BOOT_SEED` | `test_interval_is_the_registered_one_on_guideline_clusters`, `test_analyse_keeps_no_p_value_and_no_decision` (defaults), `test_run_writes_the_row_and_the_keys` (10,000 and 20261001 in the output), `test_the_command_offers_no_option`, `test_the_gate_is_the_first_line_and_the_only_door_to_frame_and_registry` (the call in the source) |
| task: the module holds functions only (no command line, no file access, no gate call, no registry call) | imports of the module: `math`, `collections.abc`, `numpy`, `pandas`, `build_frame`, `confirmatory`, `results_main` | `test_the_module_reads_no_file_and_writes_no_key` |
| 4.4 No P value | `without_p`, `analyse` | `test_analyse_keeps_no_p_value_and_no_decision`, `test_document_layout`, `test_key_names_count_displays_and_labels`, `test_run_writes_the_row_and_the_keys` (file and printed text) |
| 4.4 One named row; place: Appendix 6, Table A6.23 | `table_row`, `TITLE`, `TABLE`, `document` | `test_table_row_names_its_interval_rule_and_its_label`, `test_document_layout` |
| 4.4 Decision: no decision; the DR5 sentence is not reworded | nothing is built: no decision field, no decision key, no DR sentence | `test_analyse_keeps_no_p_value_and_no_decision`, `test_key_names_count_displays_and_labels` |
| 4.4 Fixed sentences (three) and the clause of the long version (first sentence, or one of two clauses) | `SENTENCES`, `CLAUSES`, `verdict` | `test_fixed_sentences_and_their_rules_are_in_the_draft` (each sentence with the rule that precedes it in the draft), `test_verdict_rule` (12 cases, a limit equal to 2 included), `test_each_branch_of_the_sentence_rule_is_reached`, `test_the_sentence_follows_the_interval_of_rr12_not_of_the_registered_ratio` |
| 4.4 no other statement about the citation check is made | the module holds five fixed strings and builds no other sentence | `test_fixed_sentences_and_their_rules_are_in_the_draft` |
| 4.0 every row is labelled "exploratory, post hoc"; tables carry the label in the caption | `LABEL`, `table_row["label"]`, `document["table"]["caption_label"]`, `NOTE`, key `h4x.label_text` | `test_label_estimand_interval_rule_and_place_are_in_the_draft`, `test_table_row_names_its_interval_rule_and_its_label`, `test_document_layout`, `test_key_names_count_displays_and_labels`, `test_s6_has_main_study_rows_only_and_one_label` |
| 4.0 a fixed sentence printed in running text ends "(exploratory, post hoc)" | `TAG`, `running_text`; keys `h4x.sentence_text`, `h4x.clause_text` | `test_running_text_ends_with_the_tag_and_keeps_the_sentence`, `test_each_branch_of_the_sentence_rule_is_reached` |
| 4.0 main frame `data/processed/analysis_main_dr9/frame.parquet` | `FRAME = "main"`, `COLUMNS`; driver `gate.read_frame(g, hs.FRAME, ...)` | `test_the_columns_the_command_reads_are_enough` |
| 4.0, 1.3, plan 0: every command that reads the main frame is gated; no registry key before the record | driver `cmd_run`: first line `g = gate.require_filed(root)` | `test_run_needs_the_filing_record` (gate `filed`), `test_run_is_refused_when_the_pinned_code_changed_or_the_frame_is_missing` (gates `hashes`, `frame`), `test_the_gate_is_the_first_line_and_the_only_door_to_frame_and_registry` |
| item set of the registered H4: main models, grader-validation atoms removed, indistinguishable atoms removed, served A2 short answers, answers that state a value | `risk_ratio`, `h4_rows` (the registered `confirmatory_frame`, `prepare`, `_subset`) | `test_item_set_main_models_without_grader_validation_and_indistinguishable_items`, `test_answers_without_a_value_are_outside_the_estimate`; every planted frame also holds served answers of the exploratory arm, all planted wrong |
| results enter sentences through registry keys; no result digit in a sentence | text keys; sentences hold no digit | `test_fixed_sentences_and_their_rules_are_in_the_draft` |
| no test writes the real registry | fixture `real_registry_untouched` (every test), `a7.temp_registry` | whole file |

Labels asked of every builder. S6 has main-study rows only, so the label is "exploratory, post hoc" everywhere. The
label of extension rows ("pre-specified, not independent of the main results") and the clause "E1 was not supported"
do not apply; `test_s6_has_main_study_rows_only_and_one_label` checks that neither is in the module or the driver.

## 4. Command and options

```
PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/analysis/h4_signals.py run
```

`run` has no option. In order: (1) `gate.require_filed(root)`; (2) `gate.read_frame(g, "main", columns=COLUMNS)`, 23
columns; (3) `h4_signals.analyse(frame, n_boot=cf.N_BOOT, seed=cf.BOOT_SEED)`; (4) `h4_signals.check(res, registry)`,
which raises `CheckFailed` and then nothing is written; (5) `results/tables/h4_signals.json` (gate block, both
results without P values, moves, missing inputs, sentence, clause, the row of Table A6.23, the keys); (6) the 13
registry keys; (7) the printed fields. A second run gives the same file and the same keys. Exit status 1 on a
refusal or a failed assertion. `main(argv=None, root=None)`; a test passes `root=`.

In the repository today the command is refused: `TỪ CHỐI [filed]: Addendum 7 chưa có bản ghi nộp OSF ...`, exit
status 1 (run once, after checking that neither the record nor the hash list exists; nothing was read or written).

### Registry keys (none written; no value exists)

| Key | Content | Display |
|---|---|---|
| `h4x.rr_mh` | RR_12 | two decimals, format of `h4.rr_mh` |
| `h4x.rr_ci` | 95% interval | `lo–hi`, two decimals, format of `h4.rr_ci` |
| `h4x.n_answers` | answers that state a value, in the estimate | integer |
| `h4x.n_disagree`, `h4x.n_agree` | group sizes with disagree = s1 or s2 | integer |
| `h4x.n_clusters` | guideline clusters | integer |
| `h4x.n_moved` | answers of the estimate that move from disagree to agree | integer |
| `h4x.n_s1_input_missing`, `h4x.n_s2_input_missing` | answers of the estimate whose s1 or s2 input is missing | integer |
| `h4x.interval_rule_text` | "Guideline clusters and the registered interval, as in H4"; value = the method the registered function returned | text |
| `h4x.label_text` | "exploratory, post hoc" | text |
| `h4x.sentence_text` | the fixed sentence in its running-text form; value = above, below or undetermined | text |
| `h4x.clause_text` | the clause of the long version in its running-text form | text |

Every note starts "KHÁM PHÁ, hậu nghiệm (exploratory, post hoc; Addendum 7 mục 4.4, S6)". No key holds a P value or
a decision.

## 5. Differences between plan and addendum, defects of either, and what was built

The addendum governs. None of these is settled silently; each needs a line in `docs/DECISIONS.md` (not mine to edit).

1. **The check on the main frame cannot hold as typed (both texts).** "(3.98, 2.57 to 7.28, to 0.001)" gives numbers
   with two decimals and a tolerance of 0.001. The registered values are 3.9791, 2.5735 and 7.2831 (registry
   `h4.rr_mh`, `h4.rr_ci`); 2.5735 is 0.0035 from 2.57. An assertion written as typed would refuse the real run.
   Built: two assertions. (a) The recomputed estimate and limits show 3.98, 2.57 and 7.28 at two decimals. (b) They
   agree to 0.001 with the registry keys `h4.rr_mh` and `h4.rr_ci` written by `scripts/analysis/results_main.py`.
   Section 4.5 words its check this way ("asserts that it reproduces the `a5.lang.*` keys to 0.001"), and the check
   of section 2.2 prints three decimals. The text of 4.4 should name the two keys or print four decimals.
2. **"Guideline clusters" are 25 here, not 23 (both texts).** Section 2.0 of the addendum and section 0 of the plan
   define guideline clusters as "the same call with the 23 guidelines as clusters". 23 is the count on the 242 H1
   items. The H4 set has 1,285 items in 25 guidelines (frozen atoms; registry `h4.n_docs` = 25; stored block
   `n_clusters` = 25). Built: `cluster_by="guideline"` exactly as the registered H4; the row prints the number of
   clusters it had.
3. **Estimand wording.** Plan: `"disagree" means s1 or s2 fired`. Addendum: `"disagree" means that signal s1 or signal
   s2 fired`. Same meaning. Built: the addendum's words (`ESTIMAND`).
4. **"Decision. No decision."** is in the addendum only; the plan has "Status. Post hoc. ..." and puts "The DR5
   sentence is not reworded" at the end of the fixed sentences. No conflict. Built: no decision field or key.
5. **Place of the tag (addendum 4.0, plan 0).** A sentence in running text "ends" with the tag; neither text says on
   which side of the full stop. Built: inside the sentence, before its full stop ("... at least two (exploratory,
   post hoc)."), which is what the modules `strict_partition`, `conflict_doubt`, `decoy_balance` and `blindspot`
   built. Both text keys hold this form, the clause of the long version included.
6. **Which answers "move" and where missing inputs are counted (both texts).** Neither says on which answers. Built:
   the answers of the estimate (served A2 answers of the main models that state a value), which are the answers the
   row counts; these go to the keys. The counts over all served answers that the registered H4 takes (label 6
   included) are printed and stored beside them. The registered frame report counts missing inputs over every A2
   row of the frame (2 and 0 in `results/main_dr9/results.json`), a third population; the command does not read
   that file.
7. **Layout of Table A6.23 (both texts).** Fixed: one named row, its interval rule, the label in the caption.
   Nothing else. Built: `table_row` with the fields listed in the test; the table itself belongs to the owner of
   Appendix 6.
8. **Output file (both texts).** Neither names one for S6. Built: `results/tables/h4_signals.json`. It is written
   after filing and is not in section 7.
9. **A limit equal to 2, or a limit that cannot be computed.** The texts say "above 2", "below 2", "otherwise".
   Built literally: a limit equal to 2 gives "undetermined", and so does an interval that could not be computed.
10. **A grouped answer whose signal is not 0 or 1.** The texts give "else agree". `add_signals` never writes such a
    row. Built: an error (`ValueError`), not a silent "agree".
11. **Order of work, step 6: "Main-frame runs ... Then the registry keys of S1 to S6".** The table of commands has one
    command for S6, so `run` writes its keys itself, after its assertions, in the same call.

## 6. Open questions of the author that touch this module

- **Question 1 (one Addendum 7 text) and question 2 (file or not).** Default built: the command is gated on the
  filing record of `vnsoc.run.filing7` and nothing else. If the author decides not to file, the gate is not removed
  here; the plan asks for a recorded decision first.
- **Question 22 (statements only the author can make), part "whether any result of the main-study analyses was
  computed before the filing day".** This build computed none: no command of this module ran on the real frame.
- **Bracket of section 7 ("The author decides whether the files of the last list that carry no registered hash are
  added").** It touches this module directly, see section 7 below.
- **Question 14 (the human gate for the deposit does not exist yet in `state/progress.json`).** It touches every
  gated command, this one included. Nothing was built for it: this agent does not edit `state/`.
- No other open question (3 to 13, 15 to 21) names S6.

## 7. What the command depends on that section 7 of the addendum does not pin

Reported as INTERFACE rule 10 asks.

- `results/numbers.json`, keys `h4.rr_mh` and `h4.rr_ci` (source `scripts/analysis/results_main.py`). They cannot be
  in a hash list, because the file changes with every key. Without them the command refuses.
- The main frame `data/processed/analysis_main_dr9/frame.parquet`. No hash of it is in the addendum. The assertion
  against the registered H4 covers the columns H4 uses, to 0.001, and nothing else.
- `src/vnsoc/analysis/confirmatory.py`, `build_frame.py` and `results_main.py` (display helpers `Keys`, `vnum`,
  `vci`, `vint`), imported unchanged. They are in the list "also used unchanged" of section 7, without a hash. The
  command does not call `build_frame.load_frozen`, so nothing checks them at run time except the same assertion.

## 8. What was run on real atoms

S6 has no command that the plan marks "yes": its only command reads the main frame and is gated. Nothing was written
to the repository or to a scratch output. One count was taken from the frozen atoms (`a7.frozen().meta`, no answer),
to check point 2 above:

| Count | Plan or registry | Found |
|---|---|---|
| H1 items, guidelines | 242, 23 (plan section 0; addendum 2.0) | 242, 23 |
| H4 items, guidelines | 1,285, 25 (registry `h4.n_atoms`, `h4.n_docs`) | 1,285, 25 |

## 9. Missing in the foundation

Nothing blocked the work. Built inside `tests/test_h4_signals.py`, because the factory has no equivalent:

- `plant(base, plans)`: overwrites signals, registered group and labels of the served A2 answers of a drawn frame,
  so that every H4 count is known by construction; `served(...)` selects such answers.
- `registered(frame)`: the registered H4 of a synthetic frame by the registered functions.
- The factory returns the frame without the report of `add_signals`, so the counts of missing inputs are planted in
  the columns `s1_input_missing` and `s2_input_missing`.

The driver has its own short reader of the registry of the root (`registry(root)`); the drivers `e1_companions`,
`blindspot` and `conflict_doubt` each read the same file in their own lines. A shared reader would belong to the
foundation.

## 10. Mutants

69 mutants, each made on a scratch mirror
(`C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\a7\h4_signals\mirror`, a copy of `src/vnsoc`,
`configs`, the factory, the fixtures, the draft and the three files), never in the repository. Runner:
`...\a7\h4_signals\mutants.py`; results: `mutants.json`, `mutants.log`, `mutants2.log` in the same folder. The
unmutated mirror passes. Each mutant is one run of the test file that stops at the first failure
(`pytest -x`), so the table names the first test that fails, not every test that would.

Three runs. First: M01 to M34 and D01 to D09, 43 mutants, all caught. Second: M35 to M54 and D10 to D12, 23
mutants, 22 caught and one survivor, M52 (the sentence chosen by the interval of the three-signal ratio instead of
that of RR_12): the three planted cases of that time had the same verdict for both intervals. New test:
`test_the_sentence_follows_the_interval_of_rr12_not_of_the_registered_ratio`. Third, with the new test in place:
M52 again, now caught, and three more mutants of the sentence rule, M55 to M57, all caught. Total: 69 mutants, 69
caught. The 65 mutants caught in the first two runs were not run again after the test was added; the test file only
gained a test.

| Mutant | Kind | File | First test that fails |
|---|---|---|---|
| M01 | item set: `confirmatory_frame` dropped in `risk_ratio` | module | `test_with_the_three_signals_the_wrapper_is_the_registered_h4` |
| M02 | item set: `confirmatory_frame` dropped in `h4_rows` | module | `test_item_set_main_models_without_grader_validation_and_indistinguishable_items` |
| M03 | item set: moves counted on all served answers | module | `test_answers_without_a_value_are_outside_the_estimate` |
| M04 | weight: `estimator="crude"` | module | `test_with_the_three_signals_the_wrapper_is_the_registered_h4` |
| M05 | weight: `loss="W"` | module | same |
| M06 | sign: agree and disagree swapped | module | `test_rebuild_group_truth_table` |
| M07 | sign: `lo < bound` | module | `test_verdict_rule[2.01-5.0-above]` |
| M08 | sign: `hi > bound` | module | `test_verdict_rule[2.0-5.0-undetermined]` |
| M09 | sign: `lo >= bound` | module | `test_verdict_rule[2.0-5.0-undetermined]` |
| M10 | interval rule: `cluster_by="family"` | module | `test_with_the_three_signals_the_wrapper_is_the_registered_h4` |
| M11 | interval rule: `primary="bca"` | module | same |
| M12 | interval rule: resamples not passed on | module | same |
| M13 | interval rule: seed not passed on | module | `test_interval_is_the_registered_one_on_guideline_clusters` |
| M14 | label: "exploratory" | module | `test_label_estimand_interval_rule_and_place_are_in_the_draft` |
| M15 | label: tag "(post hoc)" | module | same |
| M16 | key name: `h4x.rr_ci` renamed everywhere | module | `test_key_names_count_displays_and_labels` |
| M17 | key name: `h4x.n_moved` renamed in `keys` | module | same |
| M18 | sentence: "still" removed | module | `test_fixed_sentences_and_their_rules_are_in_the_draft` |
| M19 | sentence: the two clauses swapped | module | same |
| M20 | estimand: s3 in the place of s2 | module | `test_rebuild_group_truth_table` |
| M21 | estimand: missing group filled with agree | module | same |
| M22 | check: tolerance times ten | module | `test_check_compares_with_the_registry_to_the_tolerance` |
| M23 | check: printed numbers not compared | module | `test_check_refuses_numbers_that_are_not_the_printed_ones` |
| M24 | check: group comparison off | module | `test_check_refuses_a_group_that_is_not_the_three_signals` |
| M25 | no P value: P kept | module | `test_analyse_keeps_no_p_value_and_no_decision` |
| M26 | sign: direction of the move | module | `test_item_set_main_models_without_grader_validation_and_indistinguishable_items` |
| M27 | printed field: missing inputs count 0 instead of 1 | module | `test_registered_counts_of_missing_inputs` |
| M28 | sentence: tag after the full stop | module | `test_running_text_ends_with_the_tag_and_keeps_the_sentence` |
| M29 | printed field: moved taken from the answers without a value | module | `test_table_row_names_its_interval_rule_and_its_label` |
| M30 | printed field: missing inputs of all served answers in the key | module | `test_missing_input_keys_count_the_answers_of_the_estimate` |
| M31 | estimand: switch inverted | module | `test_with_the_three_signals_the_wrapper_is_the_registered_h4` |
| M32 | check: source of the registry key not checked | module | `test_check_compares_with_the_registry_to_the_tolerance` |
| M33 | estimand: any signal value fires | module | `test_rebuild_group_truth_table` |
| M34 | check: agree-to-disagree not checked | module | `test_check_refuses_a_group_that_is_not_the_three_signals` |
| M35 | printed field: missing inputs not limited to the estimate | module | `test_registered_counts_of_missing_inputs` |
| M36 | check: `or` to `and` in the group sizes | module | `test_check_refuses_inconsistent_counts` |
| M37 | estimand: signal values not validated | module | `test_rebuild_group_refuses_what_the_convention_does_not_cover` |
| M38 | sign: `hi <= bound` | module | `test_verdict_rule[0.5-2.0-undetermined]` |
| M39 | check: `TOLERANCE = 0.01` | module | `test_check_numbers_are_those_the_draft_prints` |
| M40 | check: printed lower limit 2.58 | module | same |
| M41 | check: another registry key | module | same |
| M42 | item set: frame "frozen" | module | `test_the_columns_the_command_reads_are_enough` |
| M43 | item set: `grader_validation` not read | module | same |
| M44 | key display: three decimals | module | `test_key_names_count_displays_and_labels` |
| M45 | estimand: missing group on a served answer accepted | module | `test_answers_that_move_from_disagree_to_agree` |
| M46 | interval rule: the row names the method only | module | `test_fewer_than_twenty_guidelines_give_the_small_sample_interval_and_the_row_names_it` |
| M47 | label: empty caption label | module | `test_document_layout` |
| M48 | label: tag in the label key | module | `test_key_names_count_displays_and_labels` |
| M49 | check: answers of the estimate not compared | module | `test_check_refuses_inconsistent_counts` |
| M50 | printed field: group check on the wrong pair | module | `test_answers_without_a_value_are_outside_the_estimate` |
| M51 | estimand: default of the switch | module | `test_without_the_citation_check_is_the_default_and_differs` |
| M52 | sentence: chosen by the three-signal interval | module | survived the first run; now `test_the_sentence_follows_the_interval_of_rr12_not_of_the_registered_ratio` |
| M53 | no P value: P kept in the interval components | module | `test_analyse_keeps_no_p_value_and_no_decision` |
| M54 | estimand: group values not validated | module | `test_rebuild_group_refuses_what_the_convention_does_not_cover` |
| M55 | sentence: clause = sentence | module | `test_each_branch_of_the_sentence_rule_is_reached` |
| M56 | sentence: clause key holds the sentence | module | same |
| M57 | sign: limits swapped | module | same |
| D01 | gate call: gate and `read_frame` replaced by a direct read | driver | `test_run_needs_the_filing_record` |
| D02 | gate call: a key written before the gate | driver | same |
| D03 | gate call: `caller=` passed by hand | driver | `test_the_gate_is_the_first_line_and_the_only_door_to_frame_and_registry` |
| D04 | interval rule: 200 resamples in the driver | driver | `test_run_writes_the_row_and_the_keys` |
| D05 | check skipped | driver | `test_run_asserts_the_registered_h4_before_it_writes` |
| D06 | `numbers.put` without `root=g.root` | driver | `test_the_gate_is_the_first_line_and_the_only_door_to_frame_and_registry` |
| D07 | frame "frozen" | driver | `test_run_writes_the_row_and_the_keys` |
| D08 | keys written before the check | driver | `test_run_asserts_the_registered_h4_before_it_writes` |
| D09 | an option `--n-boot` | driver | `test_the_command_offers_no_option` |
| D10 | gate block left out of the output | driver | `test_run_writes_the_row_and_the_keys` |
| D11 | printed fields left out | driver | same |
| D12 | label left out of the printed header | driver | same |

Two mutants are caught by the test that reads the source of the driver and not by a test that runs the command:
D03 (`caller=` passed by hand) and D06 (`numbers.put` without `root=`). In both runs the 47 tests before the source
test passed, every test that runs the command among them. The behaviour of these two lines is therefore guarded
by the source test alone.

## 11. Last lines

```
pytest tests/test_h4_signals.py -p no:cacheprovider --basetemp <scratch>/pt
50 passed in 15.35s

ruff check --no-cache src/vnsoc/analysis/h4_signals.py scripts/analysis/h4_signals.py tests/test_h4_signals.py
All checks passed!
```

Both were run again after this report was written; the three files had not changed. The time depends on the other
agents on the machine: six runs of the whole file in the repository took 15, 16, 23, 33, 72 and 152 seconds (the
runs of 23 and 152 seconds on the 49 tests that existed before the survivor test). The two longest are above
the limit of 60 seconds; they were taken while the mutant runs or other agents' tests were going.

## 12. Notes on the build itself

- One shell command that wrote the driver through a heredoc was stopped by the project hook `guard_bash.py`: its
  pattern for deletions matched the text `import results_main as rm` followed later by `results/numbers.json`.
  Nothing was being deleted. The driver, the test file and this report were written with the file-writing tool
  instead.
- The gated command was called once in the repository, after checking that neither the filing record nor the hash
  list exists, to show the refusal (section 4).

## 13. Not done

- The real run. It needs the filing record, the hash list `configs/addendum7.yaml` with the final hashes of the
  three files, and the main frame. No value of any `h4x.*` key exists.
- Table A6.23 of Appendix 6 and the clause in the long version (owner of the manuscripts).
- The entries in `docs/DECISIONS.md` for the differences of section 5 (this agent does not edit `docs/`).
- The corrections of the two texts that section 5 points to (points 1 and 2): this agent edits neither the plan nor
  the addendum draft.
- No extension row: S6 has none.
