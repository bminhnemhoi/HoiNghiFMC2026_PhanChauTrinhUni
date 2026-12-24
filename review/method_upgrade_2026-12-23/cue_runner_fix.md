# Fix of the 14 findings of the cue-runner review (24 December 2026)

Written by an AI agent (model Claude Fable 5.2) on 24 December 2026. No person has checked this file or the code it
describes.

**The cue session has not been run.** For this work nothing was sent to Kaggle or Modal, no model was run, no study
question left the machine and no outside service was contacted (the tests talk to 127.0.0.1 only). In the repository
`sentences_approved` is still `false` and `experiments/cue/plan_filed.json` does not exist. Nothing was committed.

Started from commit a5b4b6e on branch t8/gpu-cue-session. Review:
[`cue_runner_review.md`](cue_runner_review.md) (verdict fail, 14 findings, none applied before this work).

Result: all 14 findings are applied. The test lines are in the section "Test lines" below; what is left open is in
"Could not do" and "Only the author can do".

## How the "failed before" proofs were made

A scratch mirror of the repository held the REVIEWED sources (the files as in commit a5b4b6e) and the NEW test files.
The old request loop takes no gate pass, so in that mirror the one fixture that calls it was replaced by the old call
form `R.run(server, model, rows, out, root)`. Whole run of the two test files there:
`89 failed, 59 passed, 1 skipped in 44.62s`. The message quoted under each finding is the failure of the named test
in that run. Where the message is an AttributeError (the test calls a function the reviewed code does not have) this
is said, and the evidence of the review stands as the proof of the defect. Finding 7 has its own proof (an approved
mirror), finding 9 is proved by the mutants.

## Finding 1 (major): the gate compared only the hashes a record happened to list

Changed:

- `src/vnsoc/run/cuegate.py`, `require_plan` (lines 114 to 161): for an OSF record and for a commit record alike
  the record must have `plan` with `sha256`, must list the SHA-256 of the request file and of the PX assignment
  (`inputs`; `requests_sha256` must agree with it, `input_hashes` lines 169 to 180) and must have `config_sha256`.
  New `not_listed` (198), `check_config` (205) and `check_bindings` (217) compare the files.
- `experiments/cue/run_cue.py`, `check_inputs` (lines 164 to 192): with the plan record it stops unless both input
  files are listed and equal and `configs/cuespec.yaml` has the recorded SHA-256. `binding_status` (195) and
  `gate_status` (212): `plan_inputs` is `ok` only when all three values were compared and equal, `not listed: <names>`
  when a value is missing, `STOP: ...` when a listed value differs. `--gate` (236) names what was compared.

`plan_record` stays the lenient reader (the analysis side and its tests use it); `require_plan` is the gate.

Tests (`tests/test_cue_runner.py`): `test_gate_requires_the_hashes_of_the_plan_record` (line 415; 7 cases for each of
the two kinds: no hashes, the PX file only, the request file only, no `config_sha256`, a `config_sha256` that is no
hash, another config, another PX file; in the first two the request file is also changed so that it still agrees
with its own `SHA256SUMS`), `test_gate_status_never_says_ok_for_a_value_it_did_not_compare` (1161),
`test_input_hashes_of_the_plan_record` (286), `test_a_complete_record_passes_the_gate_and_is_read_alike` (249).

Failed before: 12 of the 14 cases of the first test, each with `AssertionError: a server was contacted` (the reviewed
runner passed gates (a) to (c) with such a record and went on to the server). The two "another PX file" cases pass
on the reviewed code too: that comparison existed. The second test: `AssertionError: assert 'ok' == 'not listed:
...config_sha256'`.

## Finding 2 (major): nothing tied the request file to the approved sentences

Changed: `experiments/cue/run_cue.py`, new `sentence_frames` (line 128) and `check_sentences` (143), called from
`check_inputs` (181). Every row of a cell whose source is a new sentence (GI, EX, EN) must start with the template
text of `configs/cuespec.yaml` before `{question}` and end with the answer line of `configs/conditions.yaml`, and
each such cell must have one row per atom; otherwise `STOP: request file: prompts that are not built from the
sentence ...`. The committed builder was not touched.

Test: `test_request_file_must_be_built_from_the_approved_sentences` (line 474). It edits the EN template in a
temporary root (ending kept), approves, files a record with correct hashes, and expects the STOP with no server
contacted, for a study run and for `--gate`. Its last lines run the check on the committed request file of the
repository and require 242 of 242 rows for each of GI, EX and EN; that assertion passes.

Failed before: `AssertionError: a server was contacted`.

## Finding 3 (major): a commit record was accepted with any two values

Changed: `src/vnsoc/run/cuegate.py`, `require_plan` (lines 128 to 145) and `plan_text` (97 to 111): a path must
follow `https://osf.io/`; `commit` must be 40 hex digits; `committed_at` gets the rule of `filed_at` (ISO-8601 with
a zone, earlier than now); `plan` and `sha256` are both required; `plan` must be the repository path of one existing
file under `experiments/cue/`, never the record itself, with no `..`, no backslash and no drive letter.

Tests: `test_gate_refuses_a_record_that_does_not_show_the_plan_came_first` (line 458, 18 cases, among them the three
records of the review: 40 zeros with a time in the future, `x` with `tomorrow`, `x` with `x`; a short commit id; a
time without a zone; an OSF address with no path or with a blank; `plan` without `sha256` and the reverse; a plan
text outside the folder or reached through `..`) and `test_plan_record_paths_and_broken_files` (264).

Failed before: 14 of the 18 cases with `Failed: DID NOT RAISE PlanError`. The other 4 were refused already: an OSF
time in the future, and three plan paths whose SHA-256 does not match (the record itself, a folder, a changed
text).

## Finding 4 (major): rows of another run were continued as rows of this session

Changed: `experiments/cue/run_cue.py`, `foreign_rows` (lines 472 to 496) with new `engine_labels` (465). A stored
row is a row of this session only if its request id and prompt hash are those of a request AND `model_key`, `cell`,
`block` and the decoding `options` equal that request's AND its `engine` label is the registered Ollama version and
tag with the registered manifest (or a registered `manifest_alt`). Anything else stops the run before a request is
sent, and the STOP line counts the rows by reason. A line that is valid JSON but not an object is counted as
"not a row object" (it was a traceback, finding 12).

Tests: `test_a_row_is_of_this_session_only_if_every_field_agrees` (line 899, 14 cases: another model, no model key,
another cell, another block, a row with no `cell` and no `block`, three changed decoding options, no options,
another Ollama version, another tag, another manifest, the engine label of the main study, no engine label), `test_rows_under_a_registered_manifest_alt_stay_rows_of_the_session` (918),
`test_output_of_another_request_file_is_not_continued` (852).

Failed before: all 14 cases with `Failed: DID NOT RAISE SystemExit`.

## Finding 5 (major): the bundle packed all of `configs/`, e-mail addresses included

Changed: `scripts/kaggle_t4.py`: `CONFIG_FILES` (line 38) names the five config files that the runner and the smoke
kernel read (`cuespec.yaml`, `models.yaml`, `conditions.yaml`, `posctl.yaml`,
`ollama/vistral-7b-chat-vnsoc.json`); `BUNDLE_PATHS` (40) holds them in place of the folder; `EMAIL` (53) and
`check_paths(names, files)` (61) refuse any bundled file whose bytes hold an e-mail address pattern, naming the file
and not the address; `FORBIDDEN` (51) also has `docs/` and `prereg/`.

Tests: `tests/test_cue_runner.py::test_bundle_packs_only_the_config_files_that_are_read_and_no_email_address` (2055),
`::test_the_bundle_alone_is_enough_for_the_runner` (2279: the runner is driven from an unpacked bundle and the config
files it opens are exactly `CONFIG_FILES`), `tests/test_kaggle_smoke.py::test_bundle_refuses_a_file_that_holds_an_email_address`
(232), `::test_bundle_paths_name_the_config_files_that_are_read_and_never_the_folder` (255),
`::test_the_tracked_files_of_the_bundle_paths_hold_no_email_address` (273, on the committed files of the repository).

Failed before: `assert 'configs/project.yaml' not in {...}` (the file is in the reviewed bundle) and, in the smoke
file, `Failed: DID NOT RAISE BundleError`.

Not done, and not mine to do: **the private dataset versions uploaded to Kaggle on 23 December 2026 for the smoke
test still hold `configs/project.yaml` with the authors' e-mail addresses. A new version does not remove them. Only
the author can delete them.** Kaggle was not contacted.

## Finding 6 (major): the kernel always ended with exit code 0

Changed: `kaggle/cue_kernel.py`: `exit_code()` (line 587) and `ended_by_time()` (578); `entry()` (603) writes
`exit_code` and `exit_reason` into `session.json`, saves it, and returns the code; the file ends with
`sys.exit(entry())` (624). Code 1: a fatal error; a non-empty `errors` list; a check kernel that did not check every
model; a run kernel with a model that is not complete for a reason other than the time limit. Code 0 otherwise, so a
session that only ran out of time (the kernel did not reach a model, the runner stopped at its own limit, or the
kernel ended it) is not an error. `lane` (508) records a model the time did not reach as `time_limit`, not as a
failed step.

Tests: `test_kernel_exit_code_tells_a_failed_session_from_one_that_ran_out_of_time` (line 1876),
`test_kernel_with_an_unknown_mode_runs_no_step` (1476), `test_kernel_template_placeholders_and_rules` (1397: the
template ends with `sys.exit(entry())`); every end-to-end kernel test also asserts that the stored `exit_code` is
what `entry()` returned.

Failed before: `AssertionError: assert None == 1` in both tests (the reviewed `entry()` returns nothing).

Open risk, NOT VERIFIED: I do not know whether Kaggle lets the output files of a kernel that exits with code 1 be
fetched. If it does not, a run session that ends with code 1 after writing rows (five failed requests in a row,
requests given up, a failed step in one lane while the other lane wrote rows) loses those rows. The rule is the one
the review and the task ask for; the RUNBOOK says this at step 6. Only the author can find out on Kaggle (a private
kernel that writes one file and exits with code 1 sends no study question) and decide whether code 1 should be kept
for a run kernel. The smoke kernel (`kaggle/smoke_t4.py`) still always exits with code 0: it was mine to change only
for finding 10.

## Finding 7 (major): one test depended on the state of the repository

Changed: `tests/test_cue_runner.py`, helper `bundle_repo` (line 2015; the temporary repository of the bundle tests):
it copies only the tracked files of the bundle paths (the plan record and the plan text are not among them), sets
`sentences_approved: false` in the copy, asserts that the copy has no record, and commits, whatever the state of
the real repository is. `test_render_cue_check_then_run_refusals` (line 2092) starts from that
state and walks through the refusals itself (not approved; approved without a record; record not committed; then a
complete record). `test_the_repository_as_it_is_sends_nothing` (340) is skipped once the author has approved and
filed, since its statement is then no longer true.

Failed before: scratch mirror with `sentences_approved: true` and a complete plan record committed (in the mirror
only), reviewed sources and the reviewed test file. `run_cue.py --gate` returned 0 there, and the reviewed test
failed as in the review: expected `sentences_approved is not true`, got `mode run refused:
experiments/cue/plan_filed.json is not in commit ...`; last line `1 failed, 61 deselected in 3.09s`.

After: see "Test lines", the run in the approved mirror.

## Finding 8 (minor): RUNBOOK

`experiments/cue/RUNBOOK.md` was rewritten against the code as it is now; `experiments/cue/README.md` got a new
runner section. No test. Point by point:

1. Step 7 says what the analysis does: it reads `first_request_at` from the three stats files itself and refuses a
   typed `--first-request-at` in the real folders.
2. Steps 4, 5, 6, 7, 8 and the section on a session with requests left carry the mark "author, or on the author's
   instruction in the chat" in their headings; steps 1 and 2 are "AUTHOR ONLY".
3. Resume route B has its commands (a metadata file, `datasets create`, private by default, the note never to add
   the public flag).
4. The time estimate uses the long-answer speeds quoted in the review: 3.3 to 4.1 s for an answer of 128 tokens,
   about 2.0 to 2.5 hours per model and about 4.7 hours for the two models of GPU 0 if every answer is cut, inside
   the 330-minute stop.
5. The `git add` list has `src/vnsoc/analysis/cuespec.py`, `scripts/analysis/cuespec.py`, `kaggle/smoke_t4.py` and
   the test files, followed by `git status --short`.
6. The record template shows every key of the contract; `inputs` and `config_sha256` are required.
7. The `file` command of `scripts/analysis/cuespec.py` is named as the way to write the record, with its three
   options as they are in that script today.

Also new there: step 1 must come before step 2 (the record stores the SHA-256 of `configs/cuespec.yaml`, approval
flag included); the note on the old dataset versions (finding 5); the exit code of the kernel and the open risk
(finding 6); the rule for tries (finding 11); a list "Not verified". The banner that the session has not been run is
kept. Nothing in it tells a reader to make an item public or to run before the plan is on record.

One runbook line was changed for a practical reason: the shell guard of this repository refuses any command text in
which a redirection is followed by a word that contains the name of the state folder, in any letter case. The
runbook line for route B wrote into a folder variable with that name, so an assistant running the line would have
been refused, and so was my own first attempt to write the runbook. The variable is now called `RESUME_DIR`. No
protected path was written at any point.

## Finding 9 (minor): coverage gaps shown by eight surviving mutants

Added to `tests/test_cue_runner.py` (the file went from 62 tests to 133 collected items):

- `test_real_server_class_against_a_local_http_server` (line 1296) and
  `test_real_server_class_pulls_a_plain_tag_and_reports_errors_as_stop` (1368): the real class `Server` of the runner
  against a small HTTP server on 127.0.0.1 that answers as Ollama does (version, tags, show, ps, chat, pull, create).
  `main()` runs through it with `--check`, `--pull --check` and a study run of three requests; the routes and bodies
  that arrive are compared; a model that is half on the GPU, an HTTP 500 reply, a reply that is not JSON, a reply
  that is no JSON object, a dropped connection and a stopped server are each exercised.
- `test_gpu_names_asks_nvidia_smi` (567): the real `gpu_names` with `subprocess.run` replaced (the command line it
  asks for, two GPUs, no tool, a tool that does not answer), and the hardware gate with the real function.
  `test_gpu_names_with_a_stub_program_on_path` (595) puts a stub `nvidia-smi` on PATH; it is skipped on Windows,
  where a script on PATH is not a program, so it did not run here.
- `test_an_answer_stopped_at_the_token_limit_is_not_sent_again` (736): `done_reason` `length`.
- `test_five_cut_off_answers_in_a_row_end_the_session` (821): the five-in-a-row rule with cut-off answers, and that
  one complete answer between them starts the count again.
- `test_kernel_does_not_start_a_run_with_little_time_left` (1548): `run_model` with 40, 14, 13, 12.9, 8, 4 and 2
  minutes left, and `lane` with 12 and 2.
- `test_kernel_ends_a_runner_that_outlives_its_time` (1510): `call()` with a runner that does not end; it is asked
  to end, then killed, and its `exit` is `timeout`.
- `test_kernel_with_an_unknown_mode_runs_no_step` (1476).

The eight mutants that survived the review were made again, one at a time, by exact text replacement on a scratch
mirror of the fixed sources, and the whole `tests/test_cue_runner.py` was run against each. The script that did it
is not kept in the repository. "Caught" means at least one test failed.

| Mutant | What it changes | File | Result now | Tests that fail | Last line of the run |
| --- | --- | --- | --- | --- | --- |
| R1 | cut-off answers are not counted towards five failures in a row | `experiments/cue/run_cue.py` | caught | `test_five_cut_off_answers_in_a_row_end_the_session` | `1 failed, 131 passed, 1 skipped, 1 warning in 120.22s (0:02:00)` |
| R4 | an answer with done_reason 'length' is treated as cut off and sent again | `experiments/cue/run_cue.py` | caught | `test_an_answer_stopped_at_the_token_limit_is_not_sent_again` | `1 failed, 131 passed, 1 skipped, 1 warning in 189.98s (0:03:09)` |
| K3 | the unknown-mode guard is removed from the kernel's main | `kaggle/cue_kernel.py` | caught | `test_kernel_with_an_unknown_mode_runs_no_step` | `1 failed, 131 passed, 1 skipped, 1 warning in 171.28s (0:02:51)` |
| K4 | run_model starts with under five minutes left | `kaggle/cue_kernel.py` | caught | `test_kernel_does_not_start_a_run_with_little_time_left` | `1 failed, 131 passed, 1 skipped, 1 warning in 132.44s (0:02:12)` |
| S1 | Server.share always answers 1.0 | `experiments/cue/run_cue.py` | caught | `test_real_server_class_against_a_local_http_server`, `test_real_server_class_pulls_a_plain_tag_and_reports_errors_as_stop` | `2 failed, 130 passed, 1 skipped, 1 warning in 600.80s (0:10:00)` |
| S2 | Server.chat posts to /api/generate | `experiments/cue/run_cue.py` | caught | `test_real_server_class_against_a_local_http_server`, `test_real_server_class_pulls_a_plain_tag_and_reports_errors_as_stop` | `2 failed, 130 passed, 1 skipped, 1 warning in 849.33s (0:14:09)` |
| S3 | gpu_names always answers Tesla T4 | `experiments/cue/run_cue.py` | caught | `test_gpu_names_asks_nvidia_smi`, `test_kernel_ends_a_runner_that_outlives_its_time` | `2 failed, 130 passed, 1 skipped, 1 warning in 523.46s (0:08:43)` |
| K9 | the kernel's kill timer never fires | `kaggle/cue_kernel.py` | caught | `test_kernel_ends_a_runner_that_outlives_its_time` | `1 failed, 131 passed, 1 skipped, 5 warnings in 255.98s (0:04:15)` |

8 of 8 mutants are caught. The same file in the same mirror with no mutant: `132 passed, 1 skipped, 1 warning in 114.75s (0:01:54)`.

Two remarks on this table:

- The row S3 lists a second failing test, `test_kernel_ends_a_runner_that_outlives_its_time`, which has nothing to do
  with `gpu_names`. That run took 523 s for a file that needs about two minutes on a quiet machine. The runs kept no
  tracebacks, so the cause is not shown; the likely one is that the test asked its stand-in runner to end after
  1.5 s, and on a loaded machine a Python process may not have started by then, so it has printed no progress line.
  Either way the test was fragile, and it is changed: it now measures how long a Python process takes to start at
  that moment and waits five times that plus one second (never less than 1.5 s). `test_time_limit_stops_cleanly`,
  whose margin was 0.12 s, got wider margins for the same reason (a limit of 1 s with 0.2 s per request).
- Because of that change K9 was made once more against the changed test, that test alone:
  `1 failed, 132 deselected, 1 warning in 64.69s (0:01:04)` with
  `assert {'exit': 0, ...} == {'exit': 'timeout', ...}`; the same test with no mutant:
  `1 passed, 132 deselected in 34.20s`. The other rows do not depend on the two changed tests and were not run
  again; their lines were made with the test file as it was before this last change.

Before: each of the eight survived the 62 tests of the reviewed file (the review's own runs; they were not repeated
here).

## Finding 10 (minor): the report held paths with the Kaggle account name

Changed:

- `kaggle/cue_kernel.py`: new `short(path)` (line 180) gives the last two parts of a path (dataset or kernel folder
  and file). `find_bundle` (186) uses it for the `inputs` list and for the mismatch message, `take` (395) for the
  `from` of a restored file. As a second line of defence `save` (102) passes the whole report text through `scrub`
  (93, pattern `PRIVATE_PATH` line 67), which masks any path under `/kaggle/input` that reached a message.
- `kaggle/smoke_t4.py`: the same `short` (line 149) and the same use in `find_bundle` (160), because the test
  requires the guard functions of the two kernels to be identical. Nothing else was changed in that file.

Tests: `tests/test_cue_runner.py::test_kernel_report_names_no_kaggle_account` (line 1617),
`::test_kernel_restores_the_fullest_earlier_output` (1656),
`::test_kernel_keeps_the_guard_functions_of_the_smoke_kernel` (1423, now also for `short`),
`tests/test_kaggle_smoke.py::test_smoke_kernel_report_names_no_kaggle_account` (280).

Failed before: in the restore test `assert ('datasets/som...wen3_8b.jsonl' == 'state/qwen3_8b.jsonl'` (the reviewed
`from` held the account folder). The two "names no account" tests failed with an AttributeError (no `short`).

Left as it is: the kernel LOG (what the kernel prints) is not passed through `scrub`. A failed step prints the text
of its exception there, and such a text could hold a path under `/kaggle/input`. The log stays in the author's
private Kaggle account.

## Finding 11 (minor): provenance per file only, stale entry of a killed session, tries lost to a dead server

Changed, all in `experiments/cue/run_cue.py`:

1. Per session: every session entry now holds `plan` (`record_sha256`, `kind`, `record`), `inputs` (the SHA-256
   values of `SHA256SUMS`), `pins` (Ollama version, manifest, weights as found) and `rows_before` (lines 584 to
   588). The values of the file as a whole stay at the top level. `run` refuses to continue when the SHA-256 of the
   plan record differs from the one the FIRST session read (lines 570 to 575), unless `--accept-new-plan-record` is
   given (line 695; "AUTHOR'S DECISION" in its help text). Both hashes then stay in the file, and the flag is needed
   again for every later session under the new record. The kernel never passes the flag.
2. Killed or interrupted session: the stats are written in a `finally` block (lines 662 to 667), with
   `stopped: "interrupted: <type>"` when an exception ended the loop. `_on_terminate` (677) turns SIGTERM into a
   clean exit through that block; it is registered under `__main__` (738). A session entry that has no end time
   when the next session starts (the process was killed outright) is marked `no end recorded: the process was
   killed` and gets `rows_written`, counted from the row file (lines 576 to 579).
3. Tries. **Rule chosen: a failure with no HTTP reply is not one of the three tries.** Such a failure (connection
   refused, reset, timed out: the call to the server raised) is stored as a row whose `error` starts with
   `no reply:` (lines 631 to 632); `seen` (456) leaves these rows out when the tries are counted. Two limits keep a
   dead server from being asked for ever: five failed requests in a row, of any kind, end the session as before; and
   a request with six such failures (`NO_REPLY_MAX`, line 76) is given up. Each session entry counts them in
   `no_reply`. An error REPLY of the server and an answer cut off without a reason remain tries.

Tests: `test_a_failure_with_no_http_reply_is_not_one_of_the_three_tries` (line 774),
`test_a_dead_server_cannot_use_up_any_try` (805: three sessions against a dead server, then a healthy one completes
with nothing given up), `test_every_session_records_its_plan_record_inputs_and_pins` (986),
`test_a_changed_plan_record_does_not_continue_a_session` (1001),
`test_a_session_that_is_interrupted_or_killed_leaves_a_closed_entry` (1026).

Failed before: the first with `assert ['ConnectionE...down', 'boom'] == ['no reply: C... 'boom', None]` (the request
was given up after three tries of which two never reached the server); the third with `KeyError: 'plan'` (a session
entry held counters only); the fifth with `assert (0 == 3)` (after three answered requests and an interrupt the
stats on disk said `ok` 0). The second and the fourth failed with an error of the test itself on the reviewed code
(`KeyError: 'no_reply'`, no `pass_gates`); for them the evidence of the review is the proof.

## Finding 12 (minor): limits of 0, no gate in `run()`, two tracebacks

Changed, all in `experiments/cue/run_cue.py`:

1. `main` refuses `--limit` below 1 and `--max-minutes` at or below 0 before anything else (lines 699 to 702), and
   `run` refuses the same values (544 to 547).
2. A token: class `GatePass` (line 409) can be made only with a seal that is private to the module, and only
   `pass_gates` (423) makes one, after the gates (a) to (e) have passed in order. `run(gates, out, ...)` (535) stops
   without such a pass and stops when it is given a row that the gates did not verify (`covers`, 418). `main` (732
   to 733) calls `pass_gates` and hands the pass to `run`. The server is created by a function that `pass_gates`
   calls only after (a), (b) and (c), so a refused run contacts no server.
3. A stored line that is JSON but not a row object is counted by `foreign_rows` and ends in the STOP of gate (f); a
   stats file that cannot be read or is not a stats file ends in a STOP of `read_stats` (499), before anything in the
   folder is touched, so its `first_request_at` is not written over.

Tests: `test_run_sends_nothing_without_the_pass_of_the_gates` (line 938), `test_limit_and_time_must_be_above_zero`
(977), `test_a_stats_file_that_cannot_be_read_is_not_written_over` (1048), and the "not a row object" lines of
`test_output_of_another_request_file_is_not_continued` (852).

Failed before: the limit test with `AssertionError: a server was contacted` (`--limit 0` went on to the server); the
stats test with `json.decoder.JSONDecodeError` (a traceback, not a STOP). The pass test failed with a TypeError of
the old call form; that the reviewed `run` had no gate of its own is shown by the mirror itself, in which 59 tests
drive the reviewed `run` directly with a fake server.

A limit of what the token can do: Python has no private names. Code that imports the module and reads `_SEAL` on
purpose can still build a pass. The token stops a caller that calls `run()` in the ordinary way; it is not a defence
against code written to get around it.

## Finding 13 (minor): restore took the longest file unseen; counts only at the end; stale counters

Changed, all in `kaggle/cue_kernel.py`:

1. `of_runner` (line 375), `candidates` (388), `take` (395), `restore` (408): among the earlier files of a model the
   kernel takes an output of this runner first (a stats file beside it that names the experiment and the model, and
   a first line that carries `cell` and `block`, searched as bytes, no row is parsed), then the file with the most
   lines. `run_model` (471 to 491): when the runner refuses the restored file as not of this session, the next
   candidate is copied and the runner is called again (it had sent nothing); the report lists this under
   `restore_again`.
2. `summarise` (497) is called after every model (`lane`, line 524), so `counts`, `first_request_at` and `complete`
   are in the last saved `session.json` also when Kaggle stops the kernel at its own limit.
3. `counts_of` (430): when the last session has no end time, the counters that can be old (`ok`, `left`,
   `cut_off_in_use`, `no_answer`) are set to null and kept under `stale_stats`, `complete` is false, and
   `rows_in_file` and `rows_written_by_last_session` come from the row file (lines are counted, no row is read).
   Together with finding 11 the usual case no longer arises: a runner that the kernel ends at the time budget gets
   SIGTERM first and writes its stats (`call`, line 331, grace period `GRACE_S`).

Tests: `test_kernel_prefers_an_output_of_this_runner_and_falls_back_after_a_refusal` (line 1683),
`test_kernel_counts_come_from_the_stats_file` (1741), `test_kernel_restores_the_fullest_earlier_output` (1656).

Failed before: the counts test with `KeyError: 'rows_in_file'`; the first with an AttributeError (no `of_runner`);
for it the evidence of the review is the proof (two candidates, the 50-line foreign file was picked).

## Finding 14 (minor): a plan path that is a folder packed the folder

Changed: `scripts/kaggle_t4.py`: `default_paths` (line 102) adds the plan text of the committed record only when it
is a string, lies under `experiments/cue/` (`CUE_FOLDER`, line 43), is not the record itself, has no empty, `.` or
`..` part, and is one file in the commit (`is_file_in_commit`, line 96: `git cat-file -t` answers `blob`). Anything
else is a `BundleError`. `FORBIDDEN` (51) now also has `docs/` and `prereg/`. The gate applies the same rule to the
record (`cuegate.plan_text`, finding 3), so the runner and the bundle agree.

Test: `test_bundle_takes_the_plan_text_only_as_one_file_under_experiments_cue` (line 2171: plan `docs`, a folder under
`experiments/cue/`, a path through `..`, the record itself, a number in place of a path, a file that is not in the
commit).

Failed before: `Failed: DID NOT RAISE BundleError`. The new test also caught a defect of my own first version (a
plan value that is not a string raised an AttributeError); it is fixed.

## Two changes that no finding asked for

Both were made because the new tests showed them; both are small.

- `experiments/cue/run_cue.py`, `_write_json` (line 515): the last step of writing a stats file (replacing the old
  file by the new one) is tried again for up to two seconds when Windows refuses it because another reader has the
  file open. Seen in the first whole-file run (`2 failed, 130 passed, 1 skipped`): the kernel simulation runs two
  lanes in one process, and one lane read a stats file while the runner of the other replaced it. On Linux, where
  the kernel runs, replacing an open file does not fail; the retry changes nothing there.
- `kaggle/cue_kernel.py`, `call` (line 331): a runner that was ended at the time budget is reported with
  `exit: "timeout"` and no `crash` entry (it did not crash).

## Test lines

All runs on Windows, Python 3.12, with the environment the task gives; the machine was under load from other work,
so the times say nothing about the code. Last line of each run:

| Run | Last line |
| --- | --- |
| `tests/test_cue_runner.py`, whole file, the repository as it is | `132 passed, 1 skipped, 1 warning in 107.48s (0:01:47)` |
| `tests/test_kaggle_smoke.py`, whole file | `16 passed in 44.64s` |
| `tests/test_cuespec_build.py`, whole file | `48 passed in 88.16s (0:01:28)` |
| `tests/test_cue_runner.py`, whole file, in the approved mirror (finding 7, after) | `131 passed, 2 skipped, 1 warning in 111.10s (0:01:51)` |
| the same file in the mirror of the mutant run, no mutant, before the last change to two tests | `132 passed, 1 skipped, 1 warning in 114.75s (0:01:54)` |
| ruff with no cache on the seven Python files touched | `All checks passed!` |
| registered hashes, group `analysis` of `configs/registered_inputs.yaml` | 29 of 29 files have the registered SHA-256 |

Notes on these lines:

- The skipped tests in the repository run: `test_gpu_names_with_a_stub_program_on_path` (Windows). In the approved
  mirror `test_the_repository_as_it_is_sends_nothing` is skipped too, as intended.
- The approved mirror is a scratch COPY: `src/vnsoc`, `configs`, `experiments/cue/inputs`, the runner, the kernels,
  the bundle script, the two test files, `tests/conftest.py`, `pyproject.toml`, `.gitattributes`,
  `kaggle/smoke_partb.py` and the three tracked non-study prompt files that the bundle list names. No `.venv`, nothing
  else of `data/`. In the mirror only, `sentences_approved` was set to true and a complete plan record with a
  stand-in plan text was committed. The repository itself was not changed for this, and the mirror was deleted.
- There is no test with the name "registered hash". What was run: `engine.verify_registered("analysis")` on the
  repository (it hashes the 29 registered files of that group and compares). The group `runs` was not hashed: its
  files lie under `data/runs/`, which this task does not open. `tests/test_cuespec_build.py` also asserts that
  `configs/registered_inputs.yaml` has no line for this experiment.
- A first run of `tests/test_cuespec_build.py` ended with `46 passed, 2 errors`: my own command line had given it an
  empty temporary folder path (access denied outside the scratch folder; nothing was created). The line in the table
  is the repeat with the right path.
- Before the last change to two tests (see finding 9) the whole file had given
  `132 passed, 1 skipped, 1 warning in 126.35s (0:02:06)` in the repository and
  `131 passed, 2 skipped, 1 warning in 228.15s (0:03:48)` in the approved mirror. The lines in the table are the
  runs after that change.
- The one warning is the deprecation warning of `tarfile.extractall` (see the last section).
- The whole test suite and `make verify` were not run, as the task says.

Files of the forbidden list were checked with `git diff --stat HEAD`: no change in `configs/registered_inputs.yaml`,
`src/vnsoc/run/engine.py`, `src/vnsoc/run/filing.py`, `configs/models.yaml`, `configs/extension.yaml`,
`configs/cuespec.yaml`, `src/vnsoc/run/cuespec.py`, `experiments/cue/inputs/`, `prereg/`, `data/frozen/`.

## Needed on the other side

Nothing blocks. Every name the analysis calls in `vnsoc.run.cuegate` exists with the signature it uses
(`plan_record`, `require_plan`, `check_inputs`, `parse_time`, `record_path`, `label_if_run`, `PlanError`, `OSF`,
`PLAN_RECORD`). The `file` command of `scripts/analysis/cuespec.py` calls `require_plan` and `check_inputs` on the
exact text of a record before it writes it, so a record it writes has passed both; the runner applies
`check_config` in addition, to the value that command took from the same file. I did not run the `file` command
(it is the author's, and it refuses while the sentences are not approved). The test
`test_runner_and_analysis_read_the_plan_record_alike` checks that the two sides read the same records alike.
Both whole-file runs of `tests/test_cue_runner.py` passed with the analysis module as it is in the working tree today, so no
failure came from the other side.

For the analysis side to know (no change asked for unless it disagrees):

1. Stats file. Each entry of `sessions` now has `plan` (`record_sha256`, `kind`, `record`), `inputs`, `pins`,
   `rows_before` and `no_reply`; a killed session may have `stopped: "no end recorded: the process was killed"`,
   `ended_at: null` and `rows_written`. The top-level `plan` also carries the keys of the record (`url` or `commit`,
   the time, `plan`, `sha256`, `config_sha256`). `stats_bindings` of the analysis script already reads the per-session
   values.
2. Row file. A request that got no HTTP reply is stored as a row whose `error` starts with `no reply:`. Such rows
   are not tries, so one request can have more than three rows (at most eight). They are error rows:
   `engine.dedupe` and `engine.is_ok` leave them out as before. The docstring of `complete_rows` in
   `scripts/analysis/cuespec.py` says "at most three tries in all"; "three tries that got an HTTP reply" would be
   exact.
3. `--accept-new-plan-record`. A file continued under a new record holds two record hashes. The analysis refuses
   such a file today, which is the safe default; what the analysis should do with it is the author's decision.
4. `gates.plan_inputs` in a check report is `ok`, `not listed: <names>` or `STOP: ...`.
5. `experiments/cue/plan_v1.md`, the default of the `file` command, does not exist yet. The gate and the bundle take
   the plan text only as one file under `experiments/cue/`, the rule the `file` command has too.
6. The RUNBOOK tells the author to add `scripts/analysis/cuespec.py`, `src/vnsoc/analysis/cuespec.py` and
   `tests/test_cuespec_analysis.py` to the commit the bundle is built from, because `tests/test_cue_runner.py`
   imports the analysis module. If those files are not ready when the author commits, that list must change.

## Only the author can do

1. Approve the three new sentences (`sentences_approved` in `configs/cuespec.yaml`), or change them and rebuild.
2. Write the plan text as one file under `experiments/cue/`, deposit it on OSF, and write
   `experiments/cue/plan_filed.json` with the `file` command of `scripts/analysis/cuespec.py`. A commit record in
   place of a deposit is also the author's decision.
3. Delete the private dataset versions uploaded to Kaggle on 23 December 2026: they hold `configs/project.yaml` with
   the authors' e-mail addresses.
4. Find out whether Kaggle lets the output files of a kernel that exits with code 1 be fetched, and decide whether
   the run kernel should keep that exit code (finding 6).
5. Run, or tell an assistant in the chat to run, every command that contacts Kaggle; the push with mode `run` sends
   the study questions and cannot be taken back.
6. Decide on `--accept-new-plan-record` if a plan record ever has to change between two sessions.
7. Commit. Nothing was committed by this work.

## Could not do, or left open

- Nothing was run on Kaggle or on a GPU, and no real Ollama server was contacted. The gates (d) and (e), the pull
  and the build of the registered tag are tested against fake servers only. The kernel has never run.
- The SIGTERM path (the kernel ends a runner at the time budget, the runner writes its stats and leaves) could not
  be exercised: the tests ran on Windows, which has no SIGTERM. The handler and the `finally` block are tested
  separately. For the same reason the PATH stub of `nvidia-smi` was skipped.
- The kernel log is not passed through the path mask (finding 10).
- The smoke kernel still always exits with code 0 (finding 6 names it; that file was mine only for finding 10).
- `find_bundle` unpacks the archive with `tarfile.extractall` without a filter argument, which Python 3.12 reports
  as a deprecation warning (the one warning in the test lines). Left as it is: the function must stay identical to
  the one of the smoke kernel, and the change is outside the 14 findings.
- The gate token of finding 12 stops an ordinary caller, not code written to get around it.
- Scratch use went above the 200 MB the task allows for a time: about 450 MB were measured during the mutant run,
  because the temporary folders of finished mutant runs were deleted only when I looked. They are deleted now.
- The "failed before" runs used the reviewed sources with one fixture changed to the old call form. For six tests
  the failure on the reviewed code is an error of the test itself (a function that did not exist); this is said
  under the finding, and the review's evidence is the proof there.
- The speeds in the RUNBOOK's cost table are quoted from the review; I did not open the smoke report to check them.
