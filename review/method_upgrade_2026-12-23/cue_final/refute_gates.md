An AI agent (Claude Fable 5.2, refuter "refute_gates") wrote this report on 25 December 2026; no person has checked it.

# Cue session, final check: attempt to refute the findings of the reviewer "gates"

Task: for each finding G1 to G7 of `review/method_upgrade_2026-12-23/cue_final/gates.md`, open the files it names,
rebuild its evidence, and decide whether the defect is real.

Result: all seven findings were reproduced. I refuted none. I would rate one lower than the reviewer did (G3: minor,
not major). Three need a qualification (G1, G2, G5), and three proposed fixes need a caution (G1, G2, G5). I found no
separate defect that the reviewer missed; one observation about the order of the RUNBOOK is in the last section.

| Id | Verdict | Reviewer's rating | My rating after the check |
| --- | --- | --- | --- |
| G1 | CONFIRMED | major | major |
| G2 | CONFIRMED | major | major |
| G3 | CONFIRMED | major | minor |
| G4 | CONFIRMED | minor | minor |
| G5 | CONFIRMED | minor | minor |
| G6 | CONFIRMED | minor | minor |
| G7 | CONFIRMED | minor | minor |

Nothing was sent to a model or to an outside service. No Kaggle, Modal or Ollama command was run. Nothing in the
repository was changed except this file. `sentences_approved` was set to true, plan records were written and commits
were made only in copies under the scratch folder.

## What I checked and how

- I read the code and texts first: `experiments/cue/run_cue.py`, `src/vnsoc/run/cuegate.py`,
  `scripts/analysis/cuespec.py`, `scripts/kaggle_t4.py`, parts of `kaggle/cue_kernel.py`, `src/vnsoc/run/cuespec.py`,
  `src/vnsoc/run/engine.py`, `configs/cuespec.yaml`, `configs/models.yaml`, `configs/registered_inputs.yaml`,
  `experiments/cue/RUNBOOK.md`, `experiments/cue/plan_v1.md`, spec section 12. I opened the earlier reports only
  afterwards, with keyword searches; none of them lists G1 to G7 as open.
- Scratch folder: `C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\cuefinal\refute_gates\`.
  It holds a clone of the repository (`git clone --no-hardlinks`, commit `1989536`). The fifteen unit files I compared
  are byte for byte those of the working tree. The unit files are committed in `HEAD`; `git status` shows no change
  for them.
- `repro.py` (my own script) builds scratch roots with the helpers of `tests/test_cue_runner.py` (`_ready`,
  `make_root`, `FakeServer`: a server object in the same process, no network) and runs the runner and the analysis
  driver of the clone on them. Each session uses 27 requests (three items).
- One pytest run of `tests/test_cue_runner.py` in the clone with two mutants applied (G3).
- One run of `scripts/kaggle_t4.py bundle` and `render-cue` in the clone (G6). These commands contact nothing.

## G1: the pins are compared with a file that nothing binds; `think` is recorded nowhere

Verdict: CONFIRMED, major, with one qualification.

What I ran (`repro.py G1`, four scratch roots, model `qwen3_8b`):

- G1a, the reviewer's scenario. Four requests sent, then `think: false}` changed to `think: true}` in the pin of
  `qwen3_8b` in `configs/models.yaml` of the scratch root, nothing else. Output:
  `models.yaml sha256 before/after: 8b9551a9a35d 247188768d56`; `--gate after the change: ACCEPT`;
  `session 2 CONTINUED: complete True | think sent session 1: ['False'] | think sent session 2: ['True'] | 'think' key
  in any stored row: False | 'think' in stats text: False`; analysis side (`require_plan` and
  `check_binding(strict=True)` of the driver): `ACCEPT`.
- G1b. Manifest and weights of the pin replaced before the first request, and a server that serves the new values:
  `--gate: ACCEPT`, the session completed, the analysis side accepted.
- G1d. One more `manifest_alt` added for `qwen3_8b` between two sessions, and a server that serves it in session 2:
  the session continued and completed; the file then holds rows with two engine labels; `manifest_is` per session is
  `['registered', 'manifest_alt']`; the analysis side accepted.
- G1c, the qualification. The registered manifest REPLACED between two sessions is refused by step (f):
  `STOP: qwen3_8b.jsonl: 0 unreadable lines, 4 rows of another request file or another run (4 another engine, tag or
  manifest)`. So "a change after filing passes every gate" holds for a change before the first request, for one more
  `manifest_alt` at any time and for `think` at any time. It does not hold for a replaced manifest or tag in the
  middle of a model's output.

What I read:

- The record written by `file_plan` has the keys `url, filed_at, plan, sha256, inputs, requests_sha256,
  config_sha256, recorded_at`. `configs/models.yaml` is not among them and is not in `configs/registered_inputs.yaml`.
- In the tracked files of the clone the value `8b9551a9...` occurs only in `experiments/cue/plan_v1.md` line 372
  (`git grep`). No code compares it.
- In `scripts/analysis/cuespec.py` the words pins, weights, manifest, gpu, think and models.yaml occur only at lines
  100 and 101 (`_version`, a label). `src/vnsoc/analysis/cuespec.py` has none of them.
- A stored row has the keys `block, cell, done_reason, engine, error, model_key, options, outputs, prompt_hash,
  request_id, seconds, token_logprobs, tokens_in, tokens_out`. A session entry stores `pins` (`ollama, manifest,
  manifest_is, weights, template_ok`). Neither holds `think`.

Two things lower the damage but do not close the gap. The kernel report `session.json` stores the commit and the hash
list of the bundle (`kaggle/cue_kernel.py` lines 64 and 65), so a person can look up which `models.yaml` ran on
Kaggle; the analysis does not read that file. The manifest and weights that were served are stored per session, so a
person can compare them by hand. For `think` there is only the first of these two trails.

Why I keep "major". The RUNBOOK files the plan in step 2 and verifies the pins on Kaggle for the first time in step 5.
If the check kernel reports a manifest that is not registered, the natural repair is an edit of `models.yaml` after
the deposit. No gate notices it, and the analysis can still label the session pre-specified.

Fix. The reviewer's direction is right. Caution on the form: `configs/models.yaml` is read by about thirty modules
and scripts of the project (API models, Modal, the main runners). A hash of the whole file makes the runner and the
analysis refuse after any later edit of an unrelated section, and the record is never overwritten. The smallest fix
that is safe: bind the values that gate (d) reads (the three pins with tag, manifest, weights, `think`,
`manifest_alt`, `create_from`, and `ollama_version`) as one hash or as plain values in the plan record, compare them
in the runner and in `check_binding`, and write `think` into every session entry. If the whole-file hash is chosen
instead, the author should know that `models.yaml` is then frozen until the analysis has run.

## G2: the RUNBOOK leaves out the filing order; `file` records a plan text with every bracket open

Verdict: CONFIRMED, major.

What I ran (`repro.py G2`): a scratch root with the approval flag set, the plan text copied as it is in the working
tree, then the author's command through `main(["file", ...], root=<scratch root>)` with the address and time of the
reviewer, then `run_cue.py --gate` on that root. Output:
`placeholders in the plan text: 19 {'[author approves the three sentences]': 1, '[author decision A]': 2,
'[author decision B]': 2, '[OSF URL]': 1, '[date]': 2, '[to be computed at filing]': 11}`;
`file: exit 0 | written: experiments/cue/plan_filed.json (osf record; a run that starts now can be labelled
prespecified)`; `--gate: gates passed: ...`.

Counts in `experiments/cue/RUNBOOK.md` (grep): `refresh` 0, `fill` 0, `bracket` 0, `design_sim` 0, `decision B` 0,
`--commit` 0. A case-blind search for "decision A" finds one line, which is "the author's decision and is written by
hand" (line 106), not decision A. The order is in `plan_v1.md` line 398 and in spec section 12.1; the RUNBOOK has
neither.

One small correction: the marker "[to be computed at filing]" occurs 11 times, but only 10 are table cells (lines
374 to 383). The eleventh is the sentence of line 365 that explains the marker.

This is not one of the known open decisions. The finding is not which option the author takes for A and B; it is
that the command sequence the author is given never asks for them, and that the command accepts the draft.

Fix. Copy the order of plan line 398 into RUNBOOK steps 1 and 2: yes. A bracket test inside `file`: yes, with two
cautions. (1) Line 365 of the plan text quotes the marker "[to be computed at filing]" in a sentence, and line 27
holds a conditional "[date]" ("If that has changed by the day of the deposit, the author states the day here");
both sentences must be reworded or removed in the final text, or the test refuses a text that is complete.
(2) Do not call `--check-fill` from inside `file`: the tests of `file` and every scratch root use a stand-in plan
text, and `--plan` may name another file. Keep `--check-fill` as a RUNBOOK command before the deposit.

## G3: two parts of gate (c) can be removed from the runner and no test fails

Verdict: CONFIRMED as a gap in the tests; my rating is minor, not major.

What I ran: in the scratch clone I replaced lines 173 to 175 of `experiments/cue/run_cue.py`
(`rows = cuespec.load(folder, root)` and the loop `for r in rows: cuespec.validate_row(r, root)`) by a plain read of
the request file, which is the reviewer's M27 and M32 together, without N33. Then the whole file
`tests/test_cue_runner.py`: `132 passed, 1 skipped, 1 warning in 2137.34s (0:35:37)`. No test failed. This closes
the gap the reviewer left for this file (the mutants alone against the whole file); it is still one combined run,
not two single runs. `tests/test_kaggle_smoke.py` was not run: it does not load the runner. The word `validate_row`
does not occur in `tests/test_cue_runner.py`. The runner was restored afterwards (`cmp` with the working tree: equal).

I also checked the unchanged code on one row of the request file: `validate_row` accepts the registered row and
raises `ValueError` for `max_tokens 512` and for `num_ctx 8192`; `engine.chat_body` on such a row gives
`{'num_predict': 512, 'num_ctx': 8192}`. So the loop is a real check and the only one in the runner for the decoding
of a row.

Why minor. The gate as written works. What is missing is a test. A changed row would also need a rewritten
`SHA256SUMS` and a plan record with the new hash, and the command that writes the record runs `validate_row` itself
(`scripts/analysis/cuespec.py` lines 741 and 742). The rating list calls "a test that cannot fail" major; this is a
condition without a test. It matters when the runner is edited again for G1, G4 or G7, so the tests should come
with those edits.

Not rechecked: the other 45 mutants, and N33 (`check_config` removed), which the reviewer reports as killed.

Fix. The three tests the reviewer proposes are right and break nothing.

## G4: a session continues an output file whose stats file is missing

Verdict: CONFIRMED, minor.

What I ran (`repro.py G4`): four requests under one record, stats file deleted, `recorded_at` of the record changed
(another SHA-256, still valid), next session. Output:
`session 1: first_request_at set: True | record 89417793`;
`CONTINUED: complete True | study requests sent now 23 | first_request_at None | note unknown: the output file held
rows before any time was recorded | sessions 1 | record hashes in stats ['68222d64']`;
`driver: first_request -> None | wording status exploratory_late_plan | decides False`; analysis side `ACCEPT`.
Control with the stats file kept: `STOP: qwen3_8b.stats.json: the plan record now has SHA-256 68222d64ae37, the first
session read 89417793afc0 ...`.

By reading only: `take` in `kaggle/cue_kernel.py` (lines 395 to 405) copies the stats file only when it exists and
reports `stats_file: false`; the kernel then starts the runner.

Continuing undated is a tested choice (`test_first_request_at_is_never_invented`), and the outcome errs on the safe
side (exploratory). The finding still stands: the missing file also switches off the check that the record is the
one the first session read, and the pre-specified label cannot come back.

Fix. A STOP with the instruction to restore the stats file is right. With it, change
`test_first_request_at_is_never_invented`, which asserts the opposite, and keep the reading of
`first_request_at_note` in the driver. The new STOP must not hold the words "rows of another request file or another
run": the kernel takes the next candidate file when it sees them.

## G5: the gate accepts some records that the author's command or the bundle would not

Verdict: CONFIRMED, minor, with one qualification.

What I ran (`repro.py G5`): nine records on one scratch root, each through `gate_approved`, `gate_plan` and
`cuegate.check_bindings`, and through the analysis side; the full `--gate` for three of them. Accepted by both
sides: `https://osf.io//`, `https://osf.io/?`, `https://osf.io/#`, the request file named as the plan text with its
hash, `experiments/cue/PLAN_V1.MD`, `plan_v1.md.` and `plan_v1.md` with a trailing space. The full `--gate` printed
`ACCEPT` for `https://osf.io/?`, for the request file as plan text and for `PLAN_V1.MD`. Controls: the complete
record is accepted, `https://osf.io/` is refused by both sides.

Git in the clone, for all three Windows spellings, the trailing space included (the reviewer had not tried it):
`fatal: path '...' exists on disk, but not in 'HEAD'`. The bundle builder asks git in the same way
(`is_file_in_commit`), so it refuses them.

Qualification: the author's own command accepts two of the three addresses. `file_plan` on a scratch root:
`https://osf.io// -> REFUSE`, `https://osf.io/? -> ACCEPT`, `https://osf.io/# -> ACCEPT`. So "step 3 says gates
passed for a record that step 4 refuses" is true for the three Windows spellings only. The addresses and the request
file as plan text pass the bundle too.

Fix. "Use the same test as `file_plan`" is not enough: that test accepts `?` and `#`. Put one rule (at least one
letter or digit in the path after `https://osf.io/`) into `cuegate.require_plan` and use it in `file_plan` too. The
exact-name comparison for the plan path is right.

## G6: `render-cue` stops after any later commit, and the RUNBOOK does not say what to do

Verdict: CONFIRMED, minor.

What I ran in the scratch clone: `scripts/kaggle_t4.py bundle --out <scratch>/bundle --user someuser` (commit
`1989536a01`, 124 files), then one line added to `docs/LOG.md` and committed, then
`render-cue --bundle ... --user someuser --mode check`:
`BundleError: the bundle was built from 1989536a01, the kernel is stamped e334cf2d51`. With
`--commit 1989536a01bcad1f9bb37397ad52b9b49a11aa3c` it wrote `kaggle/jobs/vnsoc-cue-t4`. I used mode `check`, because
mode `run` needs approval and a record in the commit; the refusal is the same line of `render`
(`scripts/kaggle_t4.py` lines 192 and 193) for both modes. `--commit` occurs 0 times in the RUNBOOK.

My bundle has 124 files and the reviewer's 118, because my clone is at commit `1989536`, which has 111 files under
`src/vnsoc`, and the reviewer's at the commit before it, which has 103; the reviewer's bundle also held the record
and the plan text. The unit files do not differ between the two commits.

Not rechecked: that a new bundle from the new `HEAD` has the same inner hash list.

Fix. The reviewer's sentence is right, and `--commit <the commit that bundle printed>` is the better of the two
forms: the kernel is then stamped with the commit of the dataset that is already uploaded.

## G7: a second complete answer for one request is accepted without a word

Verdict: CONFIRMED, minor.

What I ran (`repro.py G7`): five requests, then one row added by hand at the end of the file, then the session
completed; two variants.

- An identical copy of the first stored row: `runner ACCEPTED: complete True ok 27 requests 27 | rows in file 28 |
  ids with 2 complete rows 1 | sha256 file written True`; driver: `complete_rows raised nothing; rows 28 -> records
  27 for 27 requests`.
- The same row with another answer text (a made-up text, no model output): the same lines, and the answer in use for
  that request is the hand-added row. `engine.dedupe` keeps the last row without an error, and the runner writes the
  `.sha256` file over the edited file.

Fix. The reviewer's rule is right and safe: a request the runner has answered is never sent again, cut-off rows have
no `done_reason`, and A0 and A0b have different request ids.

## Observation that is not in the reviewer's report (not a separate finding)

`experiments/cue/RUNBOOK.md` files the plan in step 2 (line 71) and runs the check kernel, the first comparison of
the pins on Kaggle, in step 5 (line 151). `--check` and `render-cue --mode check` need neither the approval nor the
plan record (docstring of `run_cue.py` lines 32 and 33; my G6 run rendered a check kernel from a clone without
approval and without a record). A check kernel before the deposit would show a pin mismatch while `models.yaml` and
the plan text can still be changed. The pins matched on Kaggle on 23 December (`smoke_t4_result.md` line 20), so this
is a precaution. I did not show a failure, and I did not run a kernel.

## What went wrong on my side

- Time. My commands took about 44 minutes of wall-clock time, above the 25 asked for. The pytest run of G3 alone
  took 35 minutes 37 seconds on the loaded machine (the reviewer's run of two test files took 127 seconds). I did
  not stop it, because a stopped run would have given no result for G3.
- One search went wider than intended. To look for the value `8b9551a9` I started `grep -r` from the root of the
  repository, limited to files ending in `.py`, `.yaml`, `.json` and `.md`. It did not finish in 120 seconds and I
  stopped it. A recursive search walks every folder, so it may have entered the folders of blinded answers and
  opened files with those four endings there, to look for that one string. I do not know how far it got. I did not
  read its output, and nothing from it is in this report. I repeated the search with `git grep` in the clone, which
  reads tracked files only.

## Not checked

- Anything on Kaggle, on a GPU or against a real Ollama server.
- The kernel's `take` and `restore` were read, not run (G4).
- The other 45 mutants of the reviewer, N33, and the reviewer's sections 2, 5 and 6 (senders, bundle content,
  RUNBOOK walk) beyond what G1 to G7 needed.
- `tests/test_cuespec_analysis.py`, `tests/test_cuespec_build.py` and `tests/test_kaggle_smoke.py` were not run.
- The full `--gate` for six of the nine records of G5 (for those, the plan gate and `check_bindings` only).
- No blinded answer file was opened on purpose; see the search above for the one doubt.

Scratch evidence kept (temporary): `repro.py`, `g1.log`, `g2457.log`, `m27m32.log`, `g3_row.log`, `g6.log` in the
scratch folder named above.
