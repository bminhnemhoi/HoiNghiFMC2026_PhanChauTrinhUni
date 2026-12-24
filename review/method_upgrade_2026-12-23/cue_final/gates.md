An AI agent (Claude Fable 5.2, reviewer "gates") wrote this report on 24 to 25 December 2026; no person has checked it.

# Cue session, final check of the gates

Question: can a study question leave this machine, or can a session produce rows that the analysis accepts, without
every condition the design requires?

Short answer. I found no flag, environment variable, default argument, exception handler or ordering in
`experiments/cue/run_cue.py`, `src/vnsoc/run/cuegate.py`, `kaggle/cue_kernel.py` or `scripts/kaggle_t4.py` that sends a
study question without approval, a valid and complete plan record, request files equal to the record, and the engine
and GPU checks. Three things are weaker than the texts say, and each can be closed before the plan is filed:
the pins themselves (`configs/models.yaml`) are bound to nothing (G1); the RUNBOOK leaves out the filing order that
the plan text requires, and the `file` command accepts the draft with every bracket open (G2); two parts of gate (c)
can be removed from the runner without any test failing (G3). Four minor points follow (G4 to G7).

Nothing was sent to a model or to an outside service. No Kaggle, Modal or Ollama command was run. Nothing in the
repository was changed except this file. `sentences_approved` was set to true and a plan record was written only in
copies under the scratch folder.

## 1. What I checked and how

All runs were made in the scratch folder
`C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\cuefinal\gates\`, in two clones of the repository
(`git clone --no-hardlinks`, branch `t8/gpu-cue-session`) on which the modified and untracked files of the working tree
under `src/`, `scripts/`, `tests/`, `kaggle/`, `experiments/`, `configs/` were copied (49 files; the unit files were
compared byte for byte with the working tree). Python 3.12.6 of the project's virtual environment, `PYTHONPATH` set
to the clone's `src`.

| What | How | Result |
| --- | --- | --- |
| Baseline of the tests | `pytest tests/test_cue_runner.py tests/test_kaggle_smoke.py` in the clone | 148 passed, 1 skipped (127 s) |
| Code paths that send a request | read every sender (search for `/api/chat`, `/api/generate`) in `src`, `scripts`, `kaggle`, `experiments`, `extension` | section 2 |
| Forged plan records | `forge.py`: 52 records, each through `run_cue.gate` and through the analysis side (`cuespec.require_plan` and `check_binding(strict=True)` of the driver) | 37 refused by both, 15 accepted by both, 0 where the two sides differ (section 3) |
| Resume and failure | `resume.py`: eight scenarios on 27 requests with the fake server of the tests; one child process killed with `os._exit` | section 4 |
| Bundle and kernel | built the bundle from a scratch commit, listed it, searched the bundle paths of the working tree for e-mail addresses, key-shaped strings, the Kaggle user name and the author's name; read the stored smoke report for the mount layout | section 5 |
| RUNBOOK | steps 1 to 6 and the resume renders in a scratch clone (approval, `build --check`, `file`, `--gate`, tests, `git add` list, commit, `bundle`, `render-cue` check and run); Kaggle commands not run | section 6 |
| Tests that cannot fail | `mutate.py`, `mutate2.py`: 47 mutants of gate conditions, each against a `-k` selection of the two test files; a control run without a mutant passed | 45 killed, 2 survive (section 7) |

A first mutant run was invalid (the temporary folder of pytest did not exist, so every test errored); it was thrown
away and repeated. The numbers above are from the valid run.

## 2. Code paths that build or send a request

| Path | What it can send | Gate before it |
| --- | --- | --- |
| `run_cue.py` study run (`main`, lines 731 to 734) | study requests | `pass_gates` (423 to 442): (a) approval, (b) `cuegate.require_plan`, (c) `check_inputs` with the record, then server, (d) pins, (e) GPU and load; `run` refuses anything that is not a `GatePass` (541) and rows the gates did not verify (551); (f) output file and record continuity (558 to 575) |
| `run_cue.py --check` (715 to 730) | one fixed general-knowledge prompt (`PROBE`) | none needed; it never enters `run`. Verified by reading and by `test_check_sends_exactly_one_non_study_prompt` |
| `run_cue.py --gate`, `--list` | nothing | no server object is made |
| `cue_kernel.py` mode `check` | the runner's `--check` only | `runner_cmd` raises for a study run unless `MODE == "run"` (326 to 328); mutants M17 and N30 killed |
| `cue_kernel.py` mode `run` | the runner's study run | the runner's own gates on Kaggle; `render-cue --mode run` runs the bundle's `--gate` first (mutants M18, M31, N31 killed) |
| `cue_kernel.py` `lane`, unload (526) | `/api/generate` with `keep_alive: 0`, no prompt | none needed |
| `kaggle/smoke_t4.py` | the three prompt files of `data/kaggle_requests/` | not a study path: none of the 60 rows equals or contains a prompt or question of the cue request file (checked by string comparison) |
| `vnsoc.run.ollama_local`, `scripts/modal_ollama.py` with `--requests experiments/cue/inputs/requests_v1.jsonl` | would be an ungated path | both filter `r["model_key"] == model_key`; the cue rows have no `model_key` key (keys read from the file), so both stop with `KeyError` before any request. By reading only, not run. This protection is an accident of the row format, not a gate |

Other things tried: `VNSOC_ROOT` and `CLAUDE_PROJECT_DIR` pointing at an approved copy while the runner of an
unapproved copy runs `--gate`: still `STOP: configs/cuespec.yaml sentences_approved is not true` (the runner passes its
own root everywhere). The only override flag is `--accept-new-plan-record` (a known open point).

## 3. Forged plan records

Refused by the runner AND by the analysis side (37): no time zone; date only; `filed_at` or `committed_at` in the
future; wrong SHA-256 of the plan text, of the request file, of the PX assignment, of the config; missing `filed_at`,
`plan`, `sha256`, `inputs`, `config_sha256`; `inputs` without the PX assignment; `https://osf.io/` with nothing after
it; look-alike host; `http://`; upper-case host; a space in the address; commit id of 39, 41 or 7 digits or 40
non-hex characters; plan text under `review/`, with `..`, with backslashes, absolute, a folder, or the record itself;
upper-case hashes; a number as time; an absent input file; `inputs` as a list; `requests_sha256` that disagrees; a
file with a byte-order mark; a JSON list.

Accepted by both (15): the two complete records; a record without `requests_sha256` (the value is in `inputs`); a
time with `Z` or in basic format (Kaggle ran Python 3.13.16 on 23 December, so the reading is the same there); a time
one second ago; a record with both kinds of keys (read as OSF); a plan text in a sub-folder of `experiments/cue/`;
and seven that I report as G5: three addresses that name no deposit, the request file named as the plan text, and
three Windows-only spellings of the plan path.

I found no record that one side accepts and the other refuses. Both sides call the same function
(`cuegate.require_plan`), and the strict checks of the driver (`record_gaps`, `check_plan_text`) ask for nothing more.

## 4. Resume and failure (fake server, 27 requests)

| Scenario | Outcome |
| --- | --- |
| Process killed at request 11 (`os._exit`), torn last line added by hand, then resumed | 10 rows on disk; the resume cut the torn line, sent 17, ended with 27 rows, one complete answer per request; the killed entry is marked `no end recorded`, `rows_written` 10; `first_request_at` unchanged. Nothing lost, nothing twice |
| A row copied by hand into the file | accepted silently (G7) |
| Dead server | session ends after 5 failures, nothing given up. After SIX dead sessions the first five requests are given up for good, and a healthy session ends with `complete: false`, `no_answer: 5`. This is the documented rule (six failures without a reply); the analysis is then NOT READY for ever. By design, reported here so that the author knows the cost |
| One prompt cut off three times (it is the A0 and the A0b request) | 3 rows per request, `gave_up` 2, `cut_off_in_use` 2, `complete: false`, hash file written. As documented |
| Second session under another plan record | `STOP: ... the plan record now has SHA-256 ..., the first session read ...`; with the flag both hashes are in the stats file |
| Stats file lost between sessions, record changed | continued without a stop (G4) |
| Request file and `SHA256SUMS` changed together between sessions | `STOP: request file: ...: prompt_hash` |
| `configs/models.yaml` changed between sessions | gates passed, session continued (G1) |

## 5. Bundle and kernel

- Bundle built in scratch from a commit made with the `git add` list of RUNBOOK step 3: 118 files: 103 of
  `src/vnsoc/` (all Python files), the five config files, three files of `data/kaggle_requests/`, the three files of
  `experiments/cue/inputs/`, `run_cue.py`, `plan_filed.json`, `plan_v1.md`, `kaggle/smoke_partb.py`, `SHA256SUMS`.
  Nothing from the folders of frozen data, model outputs, project state, reviews, manuscript, docs or prereg.
- In the bundle paths of the working tree: no e-mail-shaped string, no key-shaped string (prefixes of the common API
  key formats and a 32-hex `key` field), no line with the Kaggle user name (read from the local smoke job, not
  printed) or with the author's name or git user. The request rows have the keys `request_id, question_id, atom_id,
  condition, language, format, messages, prompt_hash, sampling, num_ctx, cell, block`: no recorded value, no answer
  key. The git attributes file says `* -text` and `core.autocrlf` is false, so the bytes of the commit are the bytes
  that were hashed.
- Private: `kernel-metadata.json` of every render had `"is_private": true` (check, run, both resume forms); the
  kernel, the helper and the RUNBOOK hold no flag that makes an item open to others, only the warnings against it;
  mutant M20 killed.
- Account name in the report: the stored smoke report of 23 December shows the mount layout
  `/kaggle/input/datasets/<user>/vnsoc-bundle/vnsoc_bundle.tgz`. With that layout `short()` gives
  `vnsoc-bundle/vnsoc_bundle.tgz` and `scrub()` gives `/kaggle/input/.../vnsoc_bundle.tgz`. Mutants M24 and N19 killed.
  The kernel LOG is still not scrubbed (already listed as open in `cue_runner_fix.md`).
- `dataset-metadata.json` and `kaggle/jobs/<job>/bundle.json` name the account, as they must; the job folders are
  git-ignored.

## 6. RUNBOOK, followed in order in a scratch clone

- Before step 1: `--gate` and `file` both refuse (not approved). `--list` works.
- Step 1: `build --check` reports the three files "equal to the rebuilt bytes" (the comparison with the main-study
  request files was "not checked (file absent)" in the clone).
- Step 2: `file` wrote the record; a second call was refused ("a plan record is never overwritten"). See G2.
- Step 3: `--gate` printed `gates passed: ...`. The two test files: 147 passed, 2 skipped in the approved state (the
  skipped ones: the test of the untouched repository, as the RUNBOOK says, and the Windows-only `nvidia-smi` stub).
  The `git add` list is enough for the bundle: the bundle's own runner passed `--gate`.
- Step 4: `bundle` worked. Steps 5 and 6: `render-cue --mode check` and `--mode run` worked; the run render is
  refused after a later commit (G6). Resume renders worked and list the earlier kernel or dataset as a source.
- The flags the RUNBOOK uses exist in the installed Kaggle CLI 2.2.4 (`--accelerator`, `-t` in seconds,
  `--file-pattern`, `quota`, `-d`): read in the CLI source, not run.

## 7. Mutants

47 mutants, one condition each: approval; time zone; future time; plan text hash; plan folder; input hashes; config
hash; OSF path; commit id; record required; manifest; template; version and weights; GPU (three forms); model on the
GPU; gate pass and its seal; rows not verified; foreign rows, engine label, decoding options, unreadable lines;
record continuity (two forms); `first_request_at` on disk first; row count; sentence tie; kernel check mode (two
forms); kernel bundle hashes; report paths (two forms); render gate (three forms); template and bundle commit;
e-mail check; forbidden paths; private flag; plan text pulled by the bundle. 45 were killed by a failing assertion.
Two survive (G3).

## Findings

### G1 (major): the pins are compared with a file that nothing binds, and the `think` switch is recorded nowhere

Where: `experiments/cue/run_cue.py` 307 to 337 (`model_of`, `check_model`), 366 to 369 (`body`), 584 to 588 (session
entry); `src/vnsoc/run/cuegate.py` 114 to 161 and 217 to 226; `scripts/analysis/cuespec.py` 97 to 101 and 255 to 311;
`experiments/cue/plan_v1.md` lines 75, 165 and 372.

Claim: gate (d) compares the server with `configs/models.yaml` as that file is at run time. The plan record binds the
plan text, the request files and `configs/cuespec.yaml`, not `configs/models.yaml`; the file is not in
`configs/registered_inputs.yaml` either. The plan text prints its SHA-256 (line 372, `8b9551a9...`, equal to the file
today), but neither the runner nor the analysis compares it. A change of that file after filing (another tag,
weights or manifest, one more `manifest_alt`, or the `think` value of Qwen3) passes every gate. The `think` value
is sent in the request body but is stored neither in a row nor in the stats file, so a session run with thinking
switched on cannot be told from one without. The analysis reads the pins from the laptop's `models.yaml` for the
version label and never compares the `pins` or the `gpu` that the runner stored.

Evidence: `resume.py` scenario 8, in a scratch root with approval and a complete record: four requests sent, then
`think: false` changed to `think: true` in `configs/models.yaml`, nothing else. Output:
`models.yaml changed (think true) after the record: gates PASSED and the session continued; complete True | think sent
in this session: ['True'] | 'think' in a stored row: False | 'think' in the stats file: False`.
A plausible way to get there: the check kernel reports a manifest that is not the registered one (`manifest_alt`
exists because this happened on Modal), somebody adds the new digest to `models.yaml`, commits and builds the bundle
again. No gate notices that the file is no longer the one whose hash the deposited plan prints.

Proposed fix (before filing, while no record exists): let `file` write `models_sha256` (SHA-256 of
`configs/models.yaml`) into the record; require it in `cuegate.require_plan`, compare it in `check_bindings` and in
`check_binding` of the driver; store `think` and that hash in every session entry; let the analysis compare the
stored `pins` with `models.yaml`. A smaller form: put the expected SHA-256 of `models.yaml` into `configs/cuespec.yaml`
(already bound by `config_sha256`) and let `cuespec.check_config` or the runner compare it.

### G2 (major): the RUNBOOK leaves out the filing order of the plan text, and `file` records a plan text with every bracket open

Where: `experiments/cue/RUNBOOK.md` steps 1 and 2 (lines 51 to 112); `experiments/cue/plan_v1.md` line 3 ("The text
becomes the plan when the author has filled every bracket") and line 398 ("Order at filing"); `scripts/analysis/cuespec.py`
697 to 764 (`file_plan`).

Claim: the plan text and spec section 12.1 give this order: approval AND decisions A and B in `configs/cuespec.yaml`;
`cuespec_design_sim.py --refresh`, then `--fill`; the brackets of the text; the hash command; the deposit; `file`.
The RUNBOOK, which calls itself the commands in order, has only: approve the sentences, put the text in the folder,
deposit, `file`. It does not mention decisions A and B, `--refresh`, `--fill`, the brackets or the hash table (word
counts in the RUNBOOK: `refresh` 0, `fill` 0, `bracket` 0, `design_sim` 0, `decision B` 0). Step 1 says the config must
be final before step 2 only for the approval flag. `file` checks the path and the hash of the text, not its content.
An author who follows the RUNBOOK deposits and records the draft: the rule in force is then called "an AI
recommendation that awaits the author's decision" in the deposited text, and eleven hash cells read
"[to be computed at filing]", among them the one of `configs/cuespec.yaml`, so the public text does not pin the
constants. After the run this cannot be repaired without a new record, which makes the session exploratory.
(Which option the author takes for A and B is not the point here; the point is that nothing makes the author take
them before the record freezes the file.)

Evidence: in the scratch clone, with the plan text exactly as it is in the working tree (19 placeholders: 11
"[to be computed at filing]", 1 "[OSF URL]", 2 "[date]", 2 "[author decision A]", 2 "[author decision B]",
1 "[author approves the three sentences]"), after only setting the flag:
`scripts/analysis/cuespec.py file --url https://osf.io/abcde/files/osfstorage/0123456789abcdef --filed-at 2026-12-20T10:00:00+07:00 --plan experiments/cue/plan_v1.md`
printed `written: experiments/cue/plan_filed.json (osf record; a run that starts now can be labelled prespecified)`,
and `run_cue.py --gate` printed `gates passed: ...`.

Proposed fix: copy the order of plan line 398 into RUNBOOK steps 1 and 2 (decisions A and B named, with the two
config keys; `--refresh`; `--fill`; brackets; hash command; deposit; `file`). Let `file` refuse a plan text that
still holds "[to be computed at filing]", "[OSF URL]", "[date]" or "[author decision", and run the `--check-fill` of
the simulation script on it.

### G3 (major): two parts of gate (c) can be removed from the runner and no test fails

Where: `experiments/cue/run_cue.py` 172 to 175 (`check_inputs`); `tests/test_cue_runner.py`.

Claim: the runner's docstring lists for (c): `cuespec.check_config`, `cuespec.load` (SHA256SUMS), row shape, counts.
(1) Without the loop `for r in rows: cuespec.validate_row(r, root)` every test still passes. That loop is the only
place where the runner checks that each row has the registered decoding (`sampling`, `num_ctx`) and one user message
with the right prompt hash; `engine.chat_body` takes the decoding from the row. A request file with other decoding
values and consistent hashes in `SHA256SUMS` and in a hand-written record is not shown by any test to be refused.
(2) With `cuespec.load` replaced by a plain read of the request file (no comparison with `SHA256SUMS`) every test
still passes. In a study run the record's hashes cover the same two files, so the effect is limited to `--check`,
which reports "request rows verified" with no record.
(3) `cuespec.check_config` removed: no refusal test fails (19 of 19 in the selection pass); the mutant is killed only
by `test_the_bundle_alone_is_enough_for_the_runner`, which compares the modules and files the runner loads.

Evidence: mutants M27 and M32, each: the `-k` selection (18 and 19 tests) passed; the whole two test files with M27,
M32 and N33 applied together: `1 failed, 147 passed, 1 skipped`, the failure being
`test_the_bundle_alone_is_enough_for_the_runner`; that test alone against M27: `1 passed`; against M32: `1 passed`;
against N33: failed. The whole files were not run against M27 alone and M32 alone (time limit); the statement rests
on the combined run plus the single runs of the one failing test.

Proposed fix: three tests on a scratch root. (i) A request file in which one row has `max_tokens` 512 (and one with
`num_ctx` 8192), `SHA256SUMS` and the record rewritten to match: `pass_gates`, `--gate` and `--check` must end with
`STOP: request file`. (ii) A request file changed without `SHA256SUMS`: `--check` must stop. (iii) A config whose
`engine.ollama_version` or `sampling` differs from the registered value: must stop.

### G4 (minor): a session continues an output file whose stats file is missing, and the pre-specified label is then lost for good

Where: `experiments/cue/run_cue.py` 558, 569 to 575, 580 to 581; `kaggle/cue_kernel.py` 395 to 405 (`take`).

Claim: when `<model>.jsonl` holds rows and `<model>.stats.json` is absent, the runner does not stop. The check "the
plan record is the one the first session read" has nothing to compare and is skipped; the new stats file lists one
session and one record hash, so the earlier session leaves no trace; `first_request_at` is null with a note. The
analysis then reads the whole session as `exploratory_late_plan` (nothing decided). The kernel copies an earlier
output without its stats file and starts the runner (`stats_file: false` in the report). A stop would cost nothing
and would let the author restore the stats file from the earlier output.

Evidence: `resume.py` scenario 6: four requests under record `89417793`, stats file deleted, record changed, next
session: `CONTINUED: complete=True first_request_at=None note='unknown: the output file held rows before any time was
recorded' sessions=1`. Then `first_request` of the driver returns `None`, `wording` gives `exploratory_late_plan`,
`decides: False`, and `stats_bindings` lists only `d96fb89f` (the new record).

Proposed fix: `STOP` when the output file has rows and there is no stats file, with the instruction to restore it;
an author's flag to go on undated if the file is truly gone.

### G5 (minor): the gate accepts some records that the author's command or the bundle would not

Where: `src/vnsoc/run/cuegate.py` 131 to 133 and 97 to 111; `scripts/analysis/cuespec.py` 716.

Claim and evidence (`forge.py`, runner and analysis both `ACCEPT`): `url` `https://osf.io//`, `https://osf.io/?` and
`https://osf.io/#` pass ("a path must follow" is tested by length only; `file_plan` strips slashes and refuses the
first). `plan` may be any file under `experiments/cue/`, for example the request file itself with its hash. On
Windows only, `experiments/cue/PLAN_V1.MD`, `plan_v1.md.` and `plan_v1.md ` (trailing space) pass the laptop gate and
the analysis, because Windows opens the same file; git answers `exists on disk, but not in 'HEAD'` for the first two
(the third was not tried in git), so the bundle builder refuses and nothing reaches Kaggle. No request can be sent
because of these, but RUNBOOK step 3 would say "gates passed" for a record that step 4 refuses, and the analysis
would accept an address that names no deposit.

Proposed fix: in `require_plan` use the test of `file_plan` and ask for at least one letter or digit after
`https://osf.io/`; compare `plan` with the exact names in the folder listing.

### G6 (minor): RUNBOOK step 6 and the resume renders stop after any later commit, and the RUNBOOK does not say what to do

Where: `experiments/cue/RUNBOOK.md` lines 176, 234, 242 and 224; `scripts/kaggle_t4.py` 192 to 193 and 296 to 301.

Claim: `render-cue` stamps the kernel with `HEAD` and refuses a bundle built from another commit. Any commit between
`bundle` and a render makes the command of the RUNBOOK fail as written. Step 8 itself asks for a line in
`docs/LOG.md`, and the project commits after every task, so the resume render of a second session is the likely
place. The failure is safe; the RUNBOOK names neither `--commit` nor a new `bundle`.

Evidence: scratch clone, bundle built from `96495a3`, one more commit of `docs/LOG.md`, then the step 6 command:
`BundleError: the bundle was built from 96495a3ea4, the kernel is stamped deddbb8d85`. With
`--commit 96495a3ea40ab3bded9975a6bfc70f42e26243d8` it rendered. A new `bundle` from the new `HEAD` gave the same inner
hash list (`sums_sha256 7065a214...`), so it also works without a new dataset version when no bundled file changed.

Proposed fix: one sentence at step 6 and in the resume section: render with `--commit <the commit that bundle
printed>`; or put that hint into the error message.

### G7 (minor): a second complete answer for one request is accepted without a word

Where: `experiments/cue/run_cue.py` 472 to 496 (`foreign_rows`); `scripts/analysis/cuespec.py` 121 to 140 (`complete_rows`).

Claim: the runner cannot write two complete answers for one request, so such a file was joined or edited by hand.
Neither side notices: the runner continues and writes the hash file over it; the analysis takes the last complete
answer. The row is not counted twice.

Evidence: `resume.py` scenario 2: one stored row copied to the end of the file after five requests, then the session
completed: `accepted; complete=True ok=27 requests=27 | rows in file 28 | ids with 2 ok rows 1 | sha256 file written
True`. Driver functions on that file: `complete_rows raised nothing; rows 28 -> records 27 for 27 requests`.

Proposed fix: in (f) and in `complete_rows`, refuse a file in which one request id has more than one answer without
an error and with a `done_reason`.

## Not checked

- Anything on Kaggle or on a GPU: the kernel, the mount of a kernel attached as a source, whether output of a kernel
  that exits with code 1 can be fetched, SIGTERM. No Kaggle command was run, not even its help text (the CLI reads
  the account's key file when it starts); the flags were read in the installed source.
- The real `Server` class against an Ollama server (only the test with the HTTP server on 127.0.0.1, in the baseline).
- `tests/test_cuespec_analysis.py` and `tests/test_cuespec_build.py` were not run; the analysis side was exercised
  only through `require_plan`, `check_binding`, `first_request`, `wording`, `complete_rows` and `records` called from
  my scripts. No mutant of the analysis code was made.
- The whole two test files against each surviving mutant alone (see G3).
- The cost table of the RUNBOOK (speeds, hours) and the statement about the e-mail addresses in the old dataset
  versions.
- The generic runners with the cue request file were read, not run (the `KeyError` in section 2 is by reading).
- Whether the fetch command of Kaggle puts the files in a sub-folder `out/` (the stored smoke output lies flat).
- The content of the kernel log as Kaggle writes it, and the value of `KAGGLE_CONTAINER_NAME` in a new session (in the
  stored smoke report it does not hold the account name).
- No blinded answer file was opened, listed or computed on, and no backup folder.
- My compute for this task was about 27 minutes, a little above the 25 asked for (the machine was loaded and the
  whole-file test runs took 3 to 4 minutes each).

Scratch evidence kept: `forge.py`, `forge.log`, `resume.py`, `resume.log`, `mutate.py`, `mutate.log`, `mutate2.py`,
`mutate2.log`, `combined.log`, `walk_tests.log`, `base_run.log` in the scratch folder named above (temporary; a reboot
or cleanup can remove them).
