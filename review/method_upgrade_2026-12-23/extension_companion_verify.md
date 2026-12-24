AI-written report. The two reviewers whose findings are listed here are AI agents, and the fixer who changed the code and wrote this report is an AI agent. No person has checked the findings, the changes or this report.

# Companion of the extension analysis (D108 parts D and G): review findings and what was done

Date: 24 December 2026. Track B, step 3 of the method upgrade of 23 December 2026.

## Scope

Five files, all new and not yet committed: `src/vnsoc/run/filing7.py`, `src/vnsoc/analysis/extension_companion.py`, `scripts/analysis/extension_companion.py`, `tests/test_filing7.py`, `tests/test_extension_companion.py`. Nothing else in the repository was written except this report. No registered file was edited. No model was run, no money was spent, and no file under `data/runs/extension/`, `data/runs/backup_D104/` or `data/runs/extension/claude/raw/` was opened. All numbers used in tests and checks come from synthetic frames.

Findings of the two reviewers that describe the same defect are merged. "A" and "B" give the reviewer and the position in that reviewer's list (A has 13 findings, B has 15). Every major finding was applied in code. Three points need a decision that only the author can take; the code refuses or shows nothing in those cases until the decision is written down. They are listed under "Open decisions for the author".

## Findings

### 1. An interval was exported for each single family (major; A1, B1)

- Where: `keys()`, key `ext.e4.fam.<ladder>.ci`; module docstring; `--n-boot` of the driver.
- Problem: D108 part D fixes the family slope as "descriptive, no interval". An interval on one family reads as a test of that family and is not adjusted for two families.
- Evidence: `manuscript/jamia/interpretation_rules_addendum6.md` line 68, "(descriptive, no interval)"; `docs/DECISIONS.md` line 315, "(mô tả, không khoảng)". Checked: both texts say so.
- Done: the interval is gone everywhere. `per_family_slopes` reads only the estimate, the shares and the counts of the registered `ladder_slope`, and calls it with `n_boot=0`, so no resampling runs. No `lo`, `hi` or P value is computed, stored in `companion.json` or exported. The key and the option `--n-boot` were removed.
- Tests: `test_no_interval_and_no_p_value_for_a_family`, `test_same_cell_and_formula_as_the_registered_call_without_resampling`.

### 2. Family slopes were written whatever E4 showed (major; A2)

- Where: `keys()`, `family_wording()`.
- Problem: the slopes were exported when the registered E4 was not supported, not finite or not computed, and a family was listed as "rising" in those cases. Part D is about a supported E4, and part A forbids describing a direction as a finding otherwise.
- Evidence: the reviewer's synthetic cases; the title of part D ("E4 Supported: ...") and part A, line 44 of the wording file.
- Done: new function `family_display`. The slopes are shown only when the registered E4 was computed, the estimate and every family slope are finite, the stored decision `holm['E4']['reject']` is true, and the share check of finding 4 says "equal". Otherwise every family slope is removed from the registry rows and from `companion.json`, and the status keys give the reason. The per-model shares that stay in `companion.json` are those already stored in `summary.json` by the registered driver. The lists "rising" and "at or below zero" stay empty. This is the reviewer's option (i); it is the reading of part D as written. Option (ii), a table also for an unsupported E4, needs a new sentence from the author.
- Tests: `test_family_slopes_are_shown_only_after_a_supported_e4`, `test_incomplete_family_gives_none_and_nothing_is_shown`, `test_driver_shows_no_family_slope_when_e4_is_not_supported`.

### 3. The check that ties the frame to the registered run compared nothing in two branches (major; A3, B3)

- Where: `consistency()`; the driver's promise to stop when frame and summary disagree.
- Problem: with E4 not computed, or with an undefined slope, the check returned "ok" from flags alone. A frame of another data set was accepted.
- Evidence: the reviewers' swapped-frame runs. The new tests fail when the comparison is taken out again (mutation check below).
- Done: `consistency` now compares stored numbers in every branch. Per model at A1 Vietnamese it compares the number of graded answers, the number without a label and five means with `secondary.per_model[<model>].A1_vi` of the summary. It compares the model lists. When E4 was computed it compares the per-model shares and counts with `E4.shares` and `E4.n_wrong`, also when the slope is undefined. A summary without the per-model block is refused. The result names the checks that failed.
- Tests: `test_consistency_compares_numbers_in_every_branch`, `test_consistency_catches_another_frame`, `test_driver_refuses_a_frame_that_is_not_the_registered_one` (three branches).

### 4. Two readings of the share in part D, and only a console warning when they differ (major; A4, B2)

- Where: `share_check()`; the driver; key `ext.e4.fam.<ladder>.share.<model>`.
- Problem: part D prints `ext.m.<model>.a1_vi.net_of_wrong` (mean of `net_s` over non-concordant answers) and says the slope is computed "from those shares". The registered formula divides the sum of `net_s` over all graded answers by the number of non-concordant answers. The two differ when a strict decoy match sits on an answer that is not non-concordant. The driver then wrote a second share per model and a slope under one reading, and only printed a warning.
- Evidence: checked in the registered code. `src/vnsoc/analysis/extension.py` lines 300 to 307 compute `net_s_of_wrong` on the rows with `wrong == 1`; `ladder_slope` (lines 172 to 198 of the same file) sums over all rows of the cell. Whether the case occurs in the real data is unknown: the extension is not graded.
- Done in code: `share_check` returns a state "equal", "differs" or "unknown", exported as `ext.e4.fam.share_check`. When the state is not "equal", no family slope is shown. The slope under the other reading is no longer computed, and the keys `ext.e4.fam.<ladder>.share.<model>` were removed: the shares of part D are the keys of the registered driver.
- Not done: which reading governs is the author's decision (see below). Until it is written into the Addendum 7 text, a difference means "not shown".
- Tests: `test_share_check_has_three_states`, `test_driver_holds_the_family_slopes_when_the_two_shares_differ`.

### 5. Nothing fixed the companion code after the deposit (major; A5, B4)

- Where: `filing7.require_filed`, the driver's `gates()`.
- Problem: the gate compared the deposit record with the addendum text only. The code could be changed after the deposit and every check would still pass.
- Evidence: no hash list named the three code files; `configs/addendum7.yaml` does not exist. The draft of Addendum 7 (section 1.3 and section 7) describes a list `configs/addendum7.yaml` whose SHA-256 is printed in the addendum text.
- Done: `filing7.listed_hashes` and `filing7.require_hashes` (standard library only). The driver has a new check "hashes" after the deposit record: the addendum text must contain the SHA-256 of `configs/addendum7.yaml`, every file listed there must be unchanged, and four files must be listed: the driver, its analysis module, `filing7.py` and the wording rules. The command `file` runs the same check before it writes the record. `companion.json` records the hashes. The list may use either layout: `path: sha256`, or items with `path` (or `file`) and `sha256`, under any group names.
- Not done, and why: `configs/addendum7.yaml` and the hashes in the addendum text are written at filing, by the track that owns them. The planned module `addendum7_gate.py` does not exist yet; it can call the two functions above, so that one rule exists in one place. One part of finding A5 is out of date: `stored_upgrades_spec_v2.md` (lines 15, 440 and 505) says the deposit record is the one of `filing7` and is written through `filing7.write_record`. There is one writer of the record.
- Tests: `test_code_pin_is_checked`, `test_code_cannot_change_after_the_deposit`, `test_listed_hashes_reads_every_group`, `test_driver_refuses_code_that_changed_after_the_deposit`, `test_driver_records_the_code_it_ran_with`.

### 6. The two grader passes were compared without checking that they cover the same models and answers (major; A6, B13 in part)

- Where: `_pass()`, `g135_table()`.
- Problem: the registered driver checks completeness for `outcomes.parquet` only and computes the second pass on whatever `outcomes_g135.parquet` holds. A "decision differs" sentence could come from a missing model, not from the grader.
- Evidence: checked in `scripts/analysis/extension.py`: completeness at line 196 reads `outcomes.parquet`; lines 207 to 210 compute the second pass without that check; `grade --models` (line 228) can write a subset.
- Done: `g135_table` compares the core models, the missing core models and the number of answers at A1 Vietnamese of the two passes. When they differ the state is "not comparable": no estimate, no decision and no "differs" key is shown, and no sentence is produced. The keys `ext.g135.n_core`, `ext.g135.e1.n` and `ext.g135.e1.n_missing` are exported.
- Tests: `test_g135_passes_on_other_models_or_answers_are_not_comparable`.

### 7. A second run left the keys of the first (major B5; minor A9)

- Where: `keys()`, the driver's loop over the keys.
- Problem: the set of key names depended on the result. The registry never deletes, so a later run left contradictory keys ("not computed" beside an old estimate).
- Done: the key names depend on the design only (the two families, E1 to E4). Every run writes all 42 names; a value that does not apply is written with value null and display "—". The driver also refuses to run when the registry holds a key under its two prefixes that the run would not write.
- Tests: `test_key_names_are_the_same_whatever_the_result`, `test_driver_with_the_real_registry_leaves_no_contradictory_keys` (real `numbers.put`, three runs), `test_driver_never_overwrites_a_key_of_another_source_and_leaves_no_stale_key`.

### 8. `--n-boot` was a free option (minor; A7, B6)

- Problem: the exported family interval changed with it, and nothing tied it to the registered run.
- Done: removed with the interval (finding 1). No exported value depends on a number of resamples or a seed.
- Test: `test_no_interval_and_no_p_value_for_a_family` (the option is refused; the driver source holds neither word).

### 9. One-family call uses another cluster set than the registered call (minor; A8)

- Evidence: correct. `ladder_slope` builds its cluster table from the rows of the models it is given (lines 178 and 179), so a conflict family without a graded answer in one ladder drops out.
- Done: nothing beyond finding 1. The cluster set affects the interval only, and no interval is computed any more. The reviewer's check of `n_clusters` was therefore not added.

### 10. "The registered analysis has run" was inferred from `summary.json` alone; the order of filing was not recorded (minor; A10)

- Done: new check "registry". `results/numbers.json` must hold `ext.n_core` and `ext.e1.supported` written by `scripts/analysis/extension.py`, and they must agree with `summary.json`. `companion.json` records whether Addendum 7 was filed before those keys were generated. When it was not, or when this cannot be told (unreadable time, or the registered analysis was run again), every key note says so and the driver prints a warning. A time of deposit in the future is refused (finding 17).
- Tests: `test_driver_needs_the_keys_of_the_registered_driver`, `test_driver_says_when_the_addendum_was_filed_after_the_registered_results`.

### 11. The sentence followed the unrounded slope; the fixed sentence assumes two families (minor; A11, B12)

- Done: the sign is that of the printed slope (three decimals), as part C does for E3. A slope that prints as 0,000 counts as "at or below zero". The sentence is produced only with exactly two families and exactly one at or below zero. Both at or below zero gives "no_fixed_sentence" with no text, because part D has no sentence for it. Another number of families is an error.
- Needs one line in the Addendum 7 text (author): that the printed slope decides.
- Test: `test_family_wording_follows_the_printed_slope` (boundary at plus and minus 0.0004 and 0.0006).

### 12. File name and address checks of `filing7` (minor; A12, B11)

- Problem: an Addendum 7 file whose name contains "addendum_6" is also counted by the registered gate of Addendum 6, which then stops the registered study. Drafts and unrelated names were accepted, the pattern followed the case rules of the file system, and addresses without a project id or with control characters were accepted.
- Evidence: checked: `src/vnsoc/run/filing.py` line 22 uses the pattern `*addendum_6*.md`.
- Done: the name must be `<YYYY-MM-DD>_addendum_7[_<words>].md`, compared exactly. Any other file with "addendum_7" in its name counts as a second candidate and is refused. A name that contains "addendum_6" is refused with the reason. Folders are ignored. The address must be `https://osf.io/<letters and digits>` with printable ASCII after it.
- Tests: `test_refuses_a_file_name_that_is_not_the_fixed_form`, `test_file_names_that_are_accepted`, `test_refuses_an_addendum_7_name_that_the_addendum_6_gate_would_count`, `test_refuses_a_non_osf_address` (eight new cases), `test_osf_addresses_that_are_accepted`.

### 13. An unknown share was reported as a difference (minor; A13)

- Done: three states (finding 4). The warning is printed only for a difference above the tolerance.
- Test: `test_share_check_has_three_states`, `test_family_without_a_non_concordant_answer_is_undefined`.

### 14. `companion.json` was written before the keys; printing could fail on a console without UTF-8 (minor; B7)

- Done: the old `companion.json` is removed, the keys are stored, and only then the file is written under a temporary name and renamed. A failure while storing is a named refusal that says how many keys were stored. The file therefore exists only when every key of its run was stored. Printing replaces characters the console cannot show.
- Tests: `test_driver_stores_the_keys_before_it_writes_the_file`, `test_driver_prints_on_a_console_without_the_characters`.

### 15. Malformed inputs ended in a traceback (minor; B8)

- Done: every check of the driver turns an unreadable or malformed input into a refusal under the name of the check. In `filing7`, only regular files count as addendum texts, and a record that is not UTF-8 is a refusal.
- Tests: `test_driver_names_the_check_for_a_malformed_input` (24 malformed files and a frame without a needed column), `test_record_that_is_not_utf8_is_a_refusal_not_a_crash`.

### 16. An empty registered list passed the check of the registered inputs (minor; B9)

- Done: the driver also requires the five registered files of the extension (`scripts/analysis/extension.py`, `src/vnsoc/analysis/extension.py`, `src/vnsoc/run/filing.py`, `src/vnsoc/run/extension.py`, `configs/extension.yaml`) to be in the list.
- Test: `test_driver_needs_the_registered_extension_code_in_the_registered_list`.

### 17. The time of deposit was checked for form only, and the form depended on the Python version (minor; B10, A10 in part)

- Done: the form `YYYY-MM-DDTHH:MM[:SS[.ffffff]]` with `Z` or `±HH:MM` is matched before the standard parser is called. A time later than now is refused, and a time earlier than the deposit of Addendum 6 is refused when that record can be read. Both checks run when the record is written and when it is read.
- Not run: Python 3.10 itself. The claim about version differences rests on the Python documentation, as in the review.
- Tests: `test_refuses_a_time_without_offset_or_not_in_the_strict_form` (11 new cases), `test_refuses_a_time_of_deposit_in_the_future`, `test_refuses_a_time_of_deposit_before_addendum_6`, `test_equal_times_in_two_forms_are_the_same_instant`.

### 18. Stored decisions were coerced with `bool()`; a hypothesis not computed under one grader got the fixed sentence (minor; B13)

- Done: a stored decision that is not a JSON boolean is refused in both passes and for E4. With finding 6, a hypothesis that is not computed in one pass only can no longer occur in a comparable table.
- Not done: a third sentence for a hypothesis that is computed but not finite under the earlier grader only. The existing rule of 16 December ("counts as not supported") is used, and the statement carries `defined: false`. A new sentence is the author's to write.
- Tests: `test_g135_decision_must_be_a_json_boolean`, `test_wording_of_part_g`.

### 19. A family without a graded answer in the cell made the one-family call crash (minor; B14)

- Done: such a family is returned as "undefined", as the registered call on both families returns an undefined E4.
- Test: `test_family_without_a_graded_answer_in_the_cell_is_undefined`.

### 20. No test used the real `numbers.put` (minor; B15)

- Done: one test copies the driver into the throw-away root, loads it from there and runs it three times with the real `numbers.put`. The recorded source is `scripts/analysis/extension_companion.py`, the registered keys are untouched, and the second run is accepted.
- Test: `test_driver_with_the_real_registry_leaves_no_contradictory_keys`.

## Open decisions for the author

These belong in the text of Addendum 7 and must be settled before `extension.py results` runs. A code change after the hashes are written into `configs/addendum7.yaml` would be a deviation.

1. Which share governs part D when the two readings differ (finding 4). At present nothing is shown in that case, so part D could not be reported as written. Both reviewers call the registered formula the consistent choice. If the author chooses it, `family_display` needs a small change and the share that the slope uses needs its own key, before the hashes are computed.
2. Whether the family table is also shown when E4 is not supported (finding 2). At present it is not.
3. That the printed slope decides the sentence of part D (finding 11), and that the two grader passes are compared only when they cover the same models and answers (finding 6). The code does this now; the text does not say it yet.
4. Optional: a sentence for a hypothesis that is not finite under the earlier grader only (finding 18).

Section 6.1 of the draft of Addendum 7 describes the companion in one sentence and section 7 lists its five files. The draft was not edited here; it belongs to another agent.

## Final key list

Source of every key: `scripts/analysis/extension_companion.py`. The names are fixed by the design of `configs/extension.yaml` (families `qwen35` and `gemma3`); 42 names, the same on every run.

Part D, descriptive, outside the Addendum 6 registration ("khám phá"), 8 keys:

- `ext.e4.fam.status`: "shown" or "not shown"; the value holds the reason (`shown`, `e4_not_computed`, `e4_undefined`, `e4_not_supported`, `shares_differ`, `shares_unknown`)
- `ext.e4.fam.share_check`: "equal", "differs" or "unknown"
- `ext.e4.fam.qwen35.status`, `ext.e4.fam.gemma3.status`: "shown" or "not shown"
- `ext.e4.fam.qwen35.est`, `ext.e4.fam.gemma3.est`: slope per doubling of parameters, three decimals, or "—"
- `ext.e4.fam.qwen35.n_models`, `ext.e4.fam.gemma3.n_models`: number of models, or "—"

Part G, copied from `summary.json`, 34 keys:

- `ext.g135.status`: "computed", "not computed" (no second pass) or "not comparable"
- `ext.g135.n_core`, `ext.g135.n_differ`, `ext.g135.e1.n`, `ext.g135.e1.n_missing`
- for each of `e1`, `e2`, `e3`, `e4`: `ext.g135.<e>.status` ("computed", "not computed" or "not shown"), `.est`, `.ci`, `.p`, `.supported` ("yes", "no" or "—"), `.differs` ("yes", "no" or "—")
- for `e2`, `e3`, `e4`: `ext.g135.<e>.p_holm`
- `ext.g135.e2.gain`, `ext.g135.e2.gain_ci`

Removed since the reviewed version: `ext.e4.fam.<ladder>.ci`, `ext.e4.fam.<ladder>.share.<model>`. No key carries a P value or a decision for a single family.

## Tests and checks

- `tests/test_extension_companion.py`: 45 passed (40 test functions). `tests/test_filing7.py`: 76 passed (23 test functions). Together 121 passed, 0 failed, 0 skipped. Before this step the two files held 51 tests.
- Registered-hash tests inside these files (`test_registered_extension_code_is_unchanged`, `test_registered_gate_of_addendum_6_is_unchanged`): passed. `engine.verify_registered('analysis')`: 29 files unchanged. The group "runs" was not checked; no file of it was touched.
- `ruff check` (version 0.16.9, project rules) on the five files: all checks passed. All five files have LF line endings and no line over 120 characters.
- Mutation check, in a scratch copy only: 28 changes that each bring back one reviewed defect (for example the family interval, slopes shown after an unsupported E4, the cell comparison removed, the hash check removed, the key set made to depend on the result, the time checked by the standard parser only). Each made at least one of the named tests fail: 28 of 28. Script and output: `C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\companion_fix\mutate.py`, `C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\companion_fix\mutate_out_final.txt`.
- End-to-end run of the command, in a scratch copy with the real design and a synthetic frame (`C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\companion_fix\e2e.py`): refusal without a record; a dry run left `numbers.json` byte-identical; a real run wrote 42 keys under the driver's source and changed no other key; a second run gave a byte-identical `companion.json`; after the stored E4 decision was flipped, the same 42 names were rewritten and the family values became "—"; a run without `PYTHONUTF8` ended with exit code 0; a frame of another data set was refused under "consistency".
- In the real repository, `results --dry-run` was refused under "addendum7" with exit code 1, and `file` (run once with a placeholder address to confirm the refusal) was refused under "file" because no Addendum 7 text exists. Nothing was written by either; the list of `git status` was the same before and after.
- SHA-256 of the five files when this report was written (first 16 digits): `filing7.py` aad1cd40b4aa2afc; `src/vnsoc/analysis/extension_companion.py` f62a47ce4c0dd0ae; `scripts/analysis/extension_companion.py` 828afdcc8e0580ec; `tests/test_extension_companion.py` ecbdf861a6c8d150; `tests/test_filing7.py` deaa6dd781b4c155.

## Not checked

- Real extension data: the extension is not graded, and its outputs stay blinded. Whether the two share readings differ in practice is unknown.
- The gate against the real `configs/addendum7.yaml` and the final text of Addendum 7: neither exists yet. The layout of the hash list is not fixed by any plan file; the code accepts the two layouts named in finding 5.
- The full test suite, `make verify` and any manuscript build were not run, as instructed. `tests/test_extension.py`, `tests/test_runners.py` and `tests/test_grade_dr9.py` were not re-run; none of the files they import was changed.
- Only Python 3.12 on Windows was used.
- During this step `scripts/analysis/grader_identity.py` and `state/HUMAN_TODO.md` appeared as modified in `git status`. Neither was changed here.
