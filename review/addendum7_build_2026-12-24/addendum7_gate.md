# Foundation of the Addendum 7 build: gate, schema fixtures, frame factory

24 December 2026. Written by an AI agent (Claude). No person has checked this report or the code it describes.

Plan: `review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md` (section 0). Addendum draft:
`review/method_upgrade_2026-12-23/addendum7_draft_stored.md` (sections 1.3, 1.4, 2.0 and 7). Where they differ the
addendum governs; section 3 of this report lists each difference and what was built. How the other builders use the
result: `review/addendum7_build_2026-12-24/INTERFACE.md`.

## 1. What exists

| File | Content |
|---|---|
| `src/vnsoc/analysis/addendum7_gate.py` | the gate (`require_filed`, `require_summary`, `run_once`, `extension_gate`, `read_frame`), amendments, the file list of section 7 (`FILES`), the commands `hashes` and `check`. No registry call |
| `tests/test_addendum7_gate.py` | 37 test functions, 44 cases (42 passed, 2 skipped: they wait for the graded extension tables) |
| `tests/addendum7_frames.py` | frame factory: `main_frame`, `frozen_frame`, `extension_tables`, `small_frozen`, `make_root`, `temp_registry` and helpers |
| `tests/fixtures/addendum7/main_frame_schema.json`, `frozen_frame_schema.json` | columns and types of the two main-study frames, taken with `pyarrow.parquet.read_schema` (footer only; no row read) |
| `tests/fixtures/addendum7/extension_schema.json` | columns and types of the two extension tables, derived from the registered code on synthetic answers, with a note per column |
| `review/addendum7_build_2026-12-24/INTERFACE.md` | names, signatures, two examples that the test file runs as printed, value domains with code lines, rules |

Nothing that existed before was edited. `configs/addendum7.yaml` was not written. No filing record was created. No
commit was made. No answer of a model was read: the two main frames were opened with `read_schema` only, and every
frame in a test is synthetic.

## 2. Clause, function, test

Tests are in `tests/test_addendum7_gate.py`.

| Clause | Function | Test |
|---|---|---|
| Plan §0 "Gate"; addendum 1.3 "Gate": the gate calls `filing7.require_filed` | `require_filed` (check 1, gate name `filed`) | `test_gate_refuses_without_the_record_and_passes_with_it` |
| Same: then `filing7.require_hashes` with the hash list of `configs/addendum7.yaml` | `require_filed` (checks 3 and 5), `read_hash_list` | `test_a_listed_file_that_changed_is_refused_even_when_not_needed` |
| Same: "with the calling module, its driver and the gate as `need`" | `_callers` (the gate reads the call stack; a caller cannot leave its files out), `module_files` | `test_the_caller_is_read_from_the_stack`, `test_a_module_missing_from_the_list_is_refused`, `test_every_analysis_file_on_the_stack_is_needed` |
| Task: data files of a command | `require_filed(need=...)` | `test_need_adds_the_data_files_of_a_command` |
| Not in either text (addition, section 3 item 4): the code that runs is the pinned code | `_running` | `test_the_running_code_must_be_the_pinned_code` |
| Plan §0 "Amendments"; addendum 1.3 "Amendments", section 7 first paragraph: the amended hash in the place of the old one; the entry is printed | `load_amendments`, `effective_hashes`, `require_filed` | `test_an_amended_hash_is_accepted_and_the_entry_is_printed` |
| Same: six fields (file, old SHA-256, new SHA-256, DECISIONS number, reason, date) | `AMENDMENT_FIELDS`, `load_amendments` | `test_an_amendment_with_a_missing_field_is_refused` (six cases), `test_names_and_rules_of_the_gate_are_those_of_the_draft` |
| Task: an old hash that is not the listed one, or a file that is not listed, is refused | `effective_hashes` | `test_an_amendment_of_another_hash_or_of_an_unlisted_file_is_refused` |
| "This file is not in the hash list" | `read_hash_list`, `listed_files` | `test_a_hash_list_that_holds_the_amendments_file_is_refused`, `test_hash_list_is_written_in_the_layout_filing7_reads` |
| Plan §0; addendum 1.3 "Run once, checked by code": refused unless `results/extension/summary.json` exists | `require_summary`, `core_models` | `test_require_summary` |
| Same: refused when the output exists unless `--rerun REASON`; the reason is stored in the output | `run_once` | `test_run_once` |
| Task: one helper, the three checks in the fixed order filed, summary, once | `extension_gate` | `test_extension_gate_checks_filed_then_summary_then_once` |
| Plan §0: "every command ... that reads an answer frame ... calls this gate first" | `read_frame` (needs the object the gate returned), `FRAMES` | `test_make_root_opens_the_gate_and_holds_the_frames` |
| Addendum 2.0: the models that E1 uses and the primary grader | `core_models`, `FRAMES` (the two tables of the primary grader only) | `test_extension_gate_checks_filed_then_summary_then_once`, `test_names_and_rules_of_the_gate_are_those_of_the_draft` |
| Plan §0: "No module of this plan writes a registry key before the filing record exists" (the gate itself writes none) | no `vnsoc.numbers` in the module | `test_gate_makes_no_registry_call` |
| Addendum section 7, the four tables | `FILES`, `listed_files` | `test_files_constant_equals_the_tables_of_the_draft` |
| Addendum 1.3 point 2: the SHA-256 of each file of section 7 goes to `configs/addendum7.yaml` | `hash_list_text`, `write_hash_list`, command `hashes [--write]` | `test_hash_list_is_written_in_the_layout_filing7_reads` |
| Task: `hashes` refuses when a listed file is missing | `hash_list_text` | `test_hashes_refuses_when_a_listed_file_is_missing` |
| Task: no overwrite once the filing record exists | `write_hash_list` | `test_hash_list_is_not_written_again_after_the_filing_record` |
| Task: `check` verifies the list against the files and prints each mismatch | `check`, command `check` | `test_check_prints_each_mismatch`, `test_check_reads_the_record_and_the_amendments` |
| Plan §0: tests take column names and types from the real tables through `pyarrow.parquet.read_schema` | fixtures; `a7.schema_of` | `test_schema_fixture_equals_the_real_file` (two cases), `test_main_and_frozen_fixtures_have_the_same_columns` |
| Task: the extension schema derived from the registered code | `a7.derive_extension_schema` | `test_extension_fixture_is_what_the_registered_code_writes`, `test_real_extension_table_has_the_fixture_columns_once_it_exists` (skipped until the tables exist) |
| Task: synthetic frames with exactly these schemas | `a7.main_frame`, `a7.frozen_frame`, `a7.extension_tables`, `a7.small_frozen` | `test_main_frame_has_the_fixture_schema`, `test_extension_tables_have_the_fixture_schema`, `test_main_frame_on_the_real_items`, `test_small_set_has_the_structure_of_the_item_set` |
| Task: value domains from code and configs; seed and effect sizes | `a7.draw` | `test_value_domains_of_the_main_frame`, `test_synthetic_answers_follow_the_planted_rates`, `test_registered_functions_run_on_the_synthetic_main_frame` |
| Task: a temporary root that passes the gate, and a variant without the record | `a7.make_root` | `test_make_root_opens_the_gate_and_holds_the_frames`, `test_make_root_copies_the_real_files_of_a_module` |
| Rule: no test writes the real registry | `a7.temp_registry`, `a7.real_registry_sha256`; the fixture `repository_files_untouched` around every test | `test_temp_registry_never_reaches_the_real_registry` |
| Task: INTERFACE.md with two examples | sections 2 and 3 of INTERFACE.md | `test_the_examples_of_the_interface_file_run` |

## 3. Differences between plan and addendum, defects of either, and what was built

None of these was settled silently. Items 2, 8, 9, 10, 11 and 14 need a decision of the author before the filing day.

1. **The hash list in its own table.** Section 7 of the addendum lists `configs/addendum7.yaml` in its first table,
   with a SHA-256 cell. A file cannot hold its own SHA-256. Built: `FILES` holds the row, so that the constant equals
   the table; `listed_files()` and the written list leave it out. Its SHA-256 is the one in the last line of
   section 7, which `filing7.require_hashes` looks for in the text.
2. **The three rows of `registered_completion`.** Section 7 says "if the module is written by then; otherwise the
   hash of the plan record in `docs/DECISIONS.md`". A list of files cannot hold that alternative. Built: `hashes`
   refuses while any of the 38 files is missing, these three included, so the list cannot be written before the S7
   module exists. If S7 were written after filing, its commands that write keys would be refused: its files would not
   be listed, and an amendment cannot add a file. The author decides: S7 is written before filing (what the code
   assumes), or the three rows leave `FILES` and the table.
3. **Who is the caller.** Both texts say "the calling module, its driver and the gate". Built stricter: the gate
   itself finds every file `src/vnsoc/analysis/<name>.py` and `scripts/analysis/<name>.py` on the call stack and
   needs the module and the driver of each, plus the gate. A caller passes no name. `caller=` exists for the tests of
   the gate only and can only add names.
4. **Running code.** Neither text has it. Added: when the root is not the folder the code runs from, each analysis
   file that runs must still have the listed SHA-256. In the repository this adds nothing to `require_hashes`.
5. **Reading a frame.** The texts ask that a command calls the gate before it reads an answer frame. Added:
   `read_frame` gives a frame only for the object that the gate returned, and an extension table only after
   `extension_gate`. `FRAMES` names the four files. The code cannot stop a driver that calls `pd.read_parquet`
   directly; INTERFACE.md forbids it.
6. **The summary.** The texts say "unless `results/extension/summary.json` exists". Built stricter: the file must be
   JSON with the blocks `confirmatory` and `secondary` (as the companion driver of D108 asks), and `extension_gate`
   also needs a non-empty `confirmatory.core_models`, because every extension row uses that list.
7. **Run once.** The texts ask that the reason is stored in the output. `run_once` returns a block with the reason,
   the SHA-256 of the output that the run replaces and the reasons of the runs before it; the command stores it.
   Storing it is the command's part and is in INTERFACE.md, not enforced by the gate.
8. **"An amendment repairs code."** The sentence that an amendment does not change an estimand, an item set, an
   interval rule, a printed field or a fixed sentence is not enforced: code cannot tell a repair from such a change.
   An entry for a listed CSV file of an item set or for the plan file is accepted like one for a `.py` file. The gate
   does not check that the DECISIONS number exists in `docs/DECISIONS.md` or that the date follows the filing day.
   Added without being asked: a second entry for a file must start from the new hash of the first; new must differ
   from old. The author decides whether amendments are limited to code files (open question 21).
9. **A file forgotten in section 7 cannot be added after filing.** The list is not written again once the record
   exists, and an amendment needs a listed file. Neither text says how a missing file would be pinned later. Nothing
   built for it.
10. **Test support is not pinned.** `tests/addendum7_frames.py` and `tests/fixtures/addendum7/*.json` are imported by
    every listed test and are not in the tables of section 7. The bracket of section 7 for the author covers the
    "reused unchanged" list only. Built by default: not listed. Adding them means editing `FILES` and the table of the
    draft together (a test compares the two).
11. **The bracket of section 7** ("whether the files of the last list that carry no registered hash are added"):
    default built: not added.
12. **Types "from the real tables".** Plan §0 and addendum 1.3 say the tests take column names and types from the
    real tables that exist. The extension tables do not exist, so their fixture is derived, not read. Two findings:
    the registered step writes them with `frame.to_parquet(path)` (`scripts/analysis/extension.py` l.116, l.117),
    not as the main frame is written, so the pandas types of the grade flags differ from the main frame; and the
    types of 13 frame columns depend on the rows (whether a request failed, whether an answer waits for extraction).
    The fixture records both variants and says which columns. The frame keeps the 98 column names of the main frame.
13. **Two graders in the extension folder.** Addendum 2.0 names "the tables `frame.parquet` and `outcomes.parquet`".
    The registered step also writes `frame_g135.parquet` and `outcomes_g135.parquet` when run with the earlier grader
    (l.115). `FRAMES` holds the two primary tables only, so `read_frame` cannot give a row of grader 1.3.5.
14. **The draft is what the tests read.** The tests of this module compare constants with the draft file. The filed
    text will be another file (`prereg/addenda/<date>_addendum_7*.md`), and the draft is not in the hash list. If the
    filed tables differ from the draft, the tests do not see it. `check` ties the text to the list only through the
    SHA-256 of the list; it does not compare the SHA-256 column of the tables in the text with the list.
15. **Two classes named `Refused`.** `gate.Refused` is a `filing7.NotFiled7` (a `RuntimeError`) with the attribute
    `gate`; the companion driver of D108 has its own `Refused(SystemExit)`. A builder imports the one of the gate.
16. **Cost of the strict rule in tests.** `atom_rules.moh_value_index` over the frozen atoms took 13 to 16 seconds
    here, and `label4_strict`, `decoy_strict` and `extension.outcomes` each build it when no index is passed. With a
    60-second limit per test file this matters to every builder. Offered: `a7.strict_index(fz)` (once per process)
    and `a7.small_frozen()` (instant).

## 4. Open questions of the plan that touch this module, and the default built

| Question | Default built |
|---|---|
| 1. One Addendum 7 text | One text: `filing7` accepts exactly one file `prereg/addenda/*addendum_7*.md`, and the gate uses it unchanged. Nothing was built for several texts |
| 2. File or not | File: every gated command is refused until the record exists. No switch runs a command without the record; addendum 1.4 asks for a DECISIONS record before any such change |
| 13. S5 frames | Both frames are readable behind the gate: `FRAMES["main"]` (grader 1.4.0) and `FRAMES["frozen"]` (grader 1.3.5) |
| 14. The human gate of the deposit | Not touched: `state/progress.json` changes only through `scripts/vs`, and it is not a file of this task |
| 17. `scripts/analysis/grader_identity.py` | Not touched. The gate cannot stop a script that does not call it |
| 21. The amendments sentence | The sentence stands and is not enforced by code (section 3 item 8) |

## 5. Commands and options

```
python -m vnsoc.analysis.addendum7_gate hashes [--write] [--root DIR]
python -m vnsoc.analysis.addendum7_gate check [--root DIR]
```

- `hashes` prints the hash list for the files as they are and writes nothing. It refuses while a file of section 7
  is missing and names each. `--write` writes `configs/addendum7.yaml` in the layout that `filing7.listed_hashes`
  reads (a group per table, then `path: "sha256"`), with LF line ends and the same bytes for the same files. Once the
  filing record exists nothing is written: the same list is reported as unchanged, another list is refused.
- `check` prints one line per mismatch and the number of mismatches; exit status 1 when there is one. It needs no
  record and reads no answer frame.
- `--root DIR` points both at another root; it is for tests.
- The module has no other command and no option that skips a check.

Run in the repository on 24 December 2026, both read-only:

- `check` printed `LỆCH: configs/addendum7.yaml: chưa có danh sách băm` and `1 chỗ lệch`; exit status 1.
- `hashes` refused: 29 of the 38 files are missing (the 24 files of the eight modules and the five computed files);
  exit status 1. Nothing was written.

## 6. What was run on real data, and the counts against the plan

No command of the plan's table belongs to this module, so nothing was written under the scratch folder through
`--out`. What touched real files:

- **Frozen atoms and questions** (`build_frame.load_frozen(verify=False)`, no answer). H1 items: 242, in 191 conflict
  families and 23 guidelines. The plan gives 242 items and 23 guidelines; its partition gives 129 and 69 families with
  seven in both parts, which is 191. Conflicting foreign values of the 242 items (the sum of `k_foreign`): 357; the
  plan gives 83 flagged and 274 unflagged, which is 357. Value kinds: 145 `num`, 82 `drugs`, 12 `bp`, 2 `cat`,
  1 `schedule`. H4 items: 1,285. Atoms of the run set: 1,446. A test fixes 242, 1,285 and 1,446.
- **Footers of the two main frames** (`pyarrow.parquet.read_schema`): 98 columns each, the same names and types in
  both. No row was read.
- **Synthetic answers on the real items**: a main frame of 6,456 rows (three main models in eight short cells, the
  A3 cells on the 229 items that have a passage, and 726 rows of the exploratory arm) and extension rows of the
  eleven models were drawn and passed through `build_frame.build_frame` and the registered `extension.grade`. The
  registered `h1_delta`, `h4_risk_ratio`, `label4_strict`, `decoy_strict`, `addendum5.persistence_pairs` and
  `extension.outcomes` ran on them, to see that the frames are of the kind this code takes. The numbers are
  synthetic and are not reported anywhere.
- **The extension schema**: derived on eight H1 items for the fixture, and once more on all 242; the two agree. A
  test repeats both.

Not opened: any file under `data/runs/`, `data/processed/grades_v1.parquet`, the rows of either main frame, `.env`.
`data/processed/analysis_extension/` does not exist.

## 7. Tests and lint

Commands (Git Bash, `PYTHONUTF8=1 PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1`):

```
.venv/Scripts/python.exe -B -m pytest -p no:cacheprovider --basetemp <scratch>/pt tests/test_addendum7_gate.py tests/test_filing7.py
.venv/Scripts/python.exe -B -m ruff check --no-cache src/vnsoc/analysis/addendum7_gate.py tests/addendum7_frames.py tests/test_addendum7_gate.py
```

- Last line of pytest for the two files together: `118 passed, 2 skipped in 34.95s`
- `tests/test_addendum7_gate.py` alone: `42 passed, 2 skipped in 36.84s` (limit: 60 seconds; 27 to 37 seconds in four runs, on a machine that other agents were using)
- Last line of ruff: `All checks passed!`

The two skipped cases are `test_real_extension_table_has_the_fixture_columns_once_it_exists` (frame and outcomes):
the tables do not exist before grading. The whole test suite and `make verify` were not run, as instructed.

Failures met while writing the tests, and what was done:

- A test wrote a copy of a driver with `Path.write_text`, which on Windows changed the line ends and so the SHA-256;
  the gate refused it, correctly. The test now writes bytes. The rule is in INTERFACE.md (section 7, item 14).
- In the invented item set the planted ambiguity was drawn per item, but the strict rule works on the parameter,
  which the items of a family share; 114 items were flagged instead of the planted share. It is now drawn per family.
- In the invented set `moh_older_than_counterpart` was empty and had no type in the written table. The invented
  guidelines now have issue dates.
- A test of the temporary registry expected a refusal where the real function accepts the call (a driver inside the
  root). The test was wrong and was corrected; it now shows both the accepted call and the refused one.
- Two assertions said that the repository has no hash list and no filing record. They would have failed after the
  filing day, with the test file pinned. They were replaced by a guard around every test: the hash list, the
  amendments file, the filing record and the registry of the repository are the same before and after.

## 8. Not done

- `configs/addendum7.yaml` is not written (instructed; 29 files are missing anyway).
- No fixture for `samples.parquet`: no module of S1 to S6 reads it by the plan.
- The extension fixture is derived, not read. It can be confirmed only when the registered grading step has written
  the tables; the test for that is in place and skipped until then. It compares names always, and types where the
  fixture does not say that they depend on the rows.
- `check` does not compare the SHA-256 cells of the tables in the addendum text with the list (section 3 item 14).
- Nothing enforces that an amendment only repairs code (section 3 item 8), and nothing adds a file to the list after
  filing (item 9).
- The gate cannot see a driver that reads a frame with `pd.read_parquet` or calls `numbers.put` without calling the
  gate. Each builder's own test shows the refusal for each command, as the plan asks.
- The decisions of section 3 (items 2, 8, 9, 10, 11 and 14) and the questions of section 4 are open for the author.
- No entry was written in `docs/DECISIONS.md` or `docs/LOG.md` (not files of this task), and nothing was committed.
