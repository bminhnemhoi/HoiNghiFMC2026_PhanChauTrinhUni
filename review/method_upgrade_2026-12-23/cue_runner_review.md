# Independent review of the cue-session runner and Kaggle kernel (24 December 2026)

Written by an AI agent (integrity-auditor role, model Claude Fable 5.2); saved here from the workflow journal by another AI agent. No person has checked it.

Verdict: **fail**. 14 findings. **None is applied yet**: the step that was to apply them stopped at a usage limit. The runner has never been used; it refuses to send a study question while `configs/cuespec.yaml` says `sentences_approved: false` and no plan record exists.

Apply every blocker and major finding, with a test each, before any `render-cue --mode run`.

## 1. major: experiments/cue/run_cue.py

- Where: check_inputs lines 100-117 (line 113), gate_status lines 135-140, gate lines 144-151; src/vnsoc/run/cuegate.py input_hashes/check_inputs lines 101-125
- Problem: Gate (c) compares the request file with the plan record only for the hashes the record happens to list. A record with no `inputs` (or one that lists only px_cues.jsonl) opens the gate for any self-consistent request file, and `--gate` / `gates.plan_inputs` still print ok. The key `config_sha256`, which the analysis helper (`scripts/analysis/cuespec.py file`) writes and the analysis enforces, is ignored by the runner, so a session can be sent under a configs/cuespec.yaml that the analysis will then refuse.
- Evidence: Scratch run (exp_gates.py, exp_gates2.py): record {url, filed_at} only; first prompt of requests_v1.jsonl changed, prompt_hash recomputed, SHA256SUMS rewritten -> `--gate` returned 0, study run returned 3 with 2 study requests sent, changed_prompt_was_sent = true. Record listing px_cues.jsonl only -> same, changed prompt sent. gate_status for both: plan_inputs 'ok'. exp_cfg.py: record with config_sha256 = 64 zeros -> `--gate` 0, 2 study requests sent. scripts/analysis/cuespec.py lines 210-213 raise NotReady on that same mismatch after the session.
- Fix: For a study run and for `--gate`, require the record to list the SHA-256 of requests_v1.jsonl (via `inputs` or `requests_sha256`) and of px_cues.jsonl; refuse otherwise. If the record has `config_sha256`, refuse unless configs/cuespec.yaml has it. In gate_status report 'not listed' instead of 'ok' when nothing was compared. Add tests for a record without hashes, a partial list and a wrong config hash.

## 2. major: experiments/cue/run_cue.py

- Where: check_inputs lines 100-117 (gate a is line 479, gate c line 481)
- Problem: Gate (a) approves the three sentences as written in configs/cuespec.yaml, but nothing checks that the GI, EX and EN prompts in the request file are built from those sentences. If a sentence is edited in the YAML and approved without a rebuild, the runner sends the old, unapproved wording.
- Evidence: Scratch run (exp_gates.py case D): EN template edited in a scratch copy of cuespec.yaml (required ending kept), sentences_approved true, plan record with the correct input hashes -> `--gate` returned 0; study run with --limit 40 sent 40 requests, 5 of them EN, 0 of 5 starting with the approved sentence. The check is feasible without the frozen questions: in the real file 242 of 242 rows of each of GI, EX, EN start with the text of `template_vi` before `{question}`.
- Fix: In run_cue.check_inputs (the committed builder need not change): for every cell with source new_sentence, require each row's prompt to start with the template text before `{question}` and to end with the answer line of configs/conditions.yaml; STOP otherwise. Add a test with an edited template.

## 3. major: src/vnsoc/run/cuegate.py

- Where: plan_record lines 56-61, require_plan lines 85-92
- Problem: A commit-type record is accepted with any two non-empty values: no check that `commit` looks like a commit id, that `committed_at` is a time with a zone, or that it is earlier than now. Gate (b) therefore opens for a record that does not show the plan came before the first study request, and the analysis labels the session `exploratory_plan` all the same.
- Evidence: Scratch run (exp_gates.py case C, exp_gates2.py): {commit: 40 zeros, committed_at: year 2999}, {commit: 'x', committed_at: 'tomorrow'} and {commit: 'x', committed_at: 'x'} each -> run returned 3 with 1 study request sent (--limit 1), label_if_run 'exploratory_plan'. vnsoc.analysis.cuespec.wording gives status 'exploratory_plan' for all three. Also accepted: url 'https://osf.io/' with no path; `plan` named without `sha256` and the file absent.
- Fix: In require_plan apply the OSF time rule to `committed_at` (ISO-8601 with zone, earlier than now), require `commit` to be 40 hex digits, require a non-empty path after https://osf.io/, and require `plan` + `sha256` together for a study run. Extend PLAN_CASES with these records.

## 4. major: experiments/cue/run_cue.py

- Where: foreign_rows lines 318-321, used at line 341
- Problem: An output file is checked by request id and prompt hash only. The ids of the cells A0, A1 and PC are identical to ids of the stored main-study and positive-control runs (same builder, same prompts), so rows of another run (other engine, other decoding, other hardware, no `cell`) are continued as answers of this session and the model is reported complete.
- Evidence: exp_resume2.py: of the cue ids, 726 (A0) + 726 (A1) are ids in data/runs/main/requests/index.jsonl and 726 (PC) are ids in data/runs/main/posctl/index.jsonl (ids only were read). Six rows with those ids and prompt hashes, engine label 'ollama 0.39.0 ... (A10G)', options temperature 0.7 / seed 99 / num_predict 512 and no `cell` key, placed in <out>/qwen3_8b.jsonl -> run() raised nothing, sent 12 of 18 requests, returned complete = true and wrote .sha256. Ids inside the session are sound: 6,534 ids, 6,534 distinct; A0 vs A0b 0 collisions in 242 pairs.
- Fix: In foreign_rows also require model_key, `cell`, `block` and `options` to equal the request's values and the row's `engine` label to carry the registered Ollama version and tag; refuse the file otherwise. Add a test with rows that keep id and prompt hash but differ in those fields.

## 5. major: scripts/kaggle_t4.py

- Where: BUNDLE_PATHS line 34 (entry "configs"), FORBIDDEN lines 44-45
- Problem: The bundle packs the whole configs/ folder, 22 files. configs/project.yaml holds the authors block with three e-mail addresses. The claim that no e-mail enters the bundle is false, and the same folder was in the bundle already uploaded for the smoke test.
- Evidence: Bundle built in scratch from a copy of the bundle paths: 134 files; 'e-mail addresses in configs/project.yaml: 3 distinct' (lines 64, 70, 75 of that file). The stored smoke report names bundle commit 1eb89fbcdd with 123 files; BUNDLE_PATHS at that commit contains "configs" and project.yaml at that commit has 3 e-mail lines. The runner opens only cuespec.yaml, models.yaml, conditions.yaml, posctl.yaml and configs/ollama/*.json (the test's own audit list). No token, key or password pattern was found in the bundle paths; no file under data/runs, data/frozen, review, manuscript, results, state.
- Fix: Replace "configs" by the files the runner and the smoke kernel read, add a check in check_paths that refuses any bundled file containing an e-mail pattern, and add a test. The author should decide whether to delete the old private dataset versions that hold project.yaml.

## 6. major: kaggle/cue_kernel.py

- Where: main lines 418-464 (returns 0 at 426, 432, 464), entry lines 467-476, lines 479-480
- Problem: The kernel always exits with code 0. A failed step, a refused run and a fatal error are written to session.json, but Kaggle will show the kernel as complete. The claim 'a failure writes session.json and exits non-zero' holds only for its first half.
- Evidence: extra/test_review_extra.py: with find_bundle raising, entry() returned None with no SystemExit, session.json has errors ['bundle'] and ended_at; with an unknown mode, entry() returned None, session.json has fatal 'RuntimeError: unknown mode' and ended_at. Nothing after entry() calls sys.exit. kaggle/smoke_t4.py behaves the same.
- Fix: End with sys.exit(1) when REPORT has `fatal` or a non-empty `errors` list, or in mode run when `complete` is false for a reason other than the time limit, after session.json is saved. Add a test on the exit code. If exit 0 is intended, say so in the docstring and in the RUNBOOK.

## 7. major: tests/test_cue_runner.py

- Where: test_render_cue_check_then_run_refusals lines 968-994; experiments/cue/RUNBOOK.md step 3 line 86
- Problem: The RUNBOOK tells the author to run this test file after approving the sentences and writing the plan record. In that state one test fails, because it assumes the repository's configs/cuespec.yaml is not approved. The procedure stops at a red test just before the commit the bundle is built from.
- Evidence: exp_step3.py, scratch copy with sentences_approved true and a valid plan record committed: `run_cue.py --gate` returned 0; pytest tests/test_cue_runner.py -> '1 failed, 60 passed, 1 skipped'; failure at line 988: expected 'sentences_approved is not true', got 'mode run refused: experiments/cue/plan_filed.json is not in commit ...'.
- Fix: In the test, set the flag to false in the temporary repository right after bundle_repo() (the helper _approve(repo, False) exists) and commit, so the test does not depend on the state of the repository. Re-run the file in an approved scratch copy as part of the fix.

## 8. minor: experiments/cue/RUNBOOK.md

- Where: lines 146-147 (step 7); lines 93-127 (steps 4-6); lines 166-167 (resume B); lines 22-24 (cost table); line 87 (git add)
- Problem: (1) Step 7 gives `scripts/analysis/cuespec.py --first-request-at <value>`; the analysis script refuses that flag in the real folders and reads the time from the stats files. (2) Steps 4, 5 and 6 contact Kaggle but carry no author mark at the step; only the header section says who may push. (3) Resume route B needs a new private dataset and gives no command for it. (4) 'about 3.5 s per request' and 'at most about 4.5 hours' use the short-prompt speed; the long-answer speeds in the smoke report are lower. (5) The git add list omits src/vnsoc/analysis/cuespec.py, which tests/test_cue_runner.py imports. (6) The record template calls `inputs` optional (see the first finding). (7) scripts/analysis/cuespec.py now has an author-only `file` command that writes the record; the RUNBOOK does not mention it.
- Evidence: scripts/analysis/cuespec.py lines 505-507: SystemExit '--first-request-at is refused in the real folders'. Smoke report prefix_rule speeds 34.5, 31.4 and 38.5 tokens/s give 3.3 to 4.1 s per 128-token answer, about 4.7 hours for the two models of GPU 0 before loading (still inside the 330-minute stop). All other commands and flags exist: run_cue.py --gate/--check/--model/--out/--limit/--max-minutes; kaggle_t4.py bundle and render-cue flags; kaggle 2.2.4 has quota, datasets version -p -m, datasets status, kernels push -p -t --accelerator, kernels status, kernels output -p --file-pattern. Nothing tells the reader to make an item public or to run before the plan is on record.
- Fix: Replace the step 7 sentence with what the analysis does. Mark steps 4, 5 and 6 at the step as 'author, or on the author's instruction in the chat'. Add the dataset command for route B (private by default; never -u). Correct the time estimate. Add the analysis module to the commit list or drop the test's dependency. Make `inputs` required in the template.

## 9. minor: tests/test_cue_runner.py

- Where: whole file (62 tests)
- Problem: Coverage gaps shown by surviving mutants. The real HTTP class Server and the real gpu_names() are never exercised (every test replaces them); done_reason 'length' is never used; the five-failures-in-a-row rule is tested with errors only; the kernel's kill timer, its 'less than five minutes left' guard and its unknown-mode guard are untested.
- Evidence: 26 mutants on scratch copies, each run against the scratch copy of the test file. First batch (gate order, resume, kernel guard), 21 mutants: 17 killed, 4 survived: R1 cut-off answers not counted towards five failures in a row; R4 an answer with done_reason length treated as cut off and sent again; K3 unknown-mode guard removed from kernel main; K4 run_model starts with under five minutes left. Extra batch, 5 mutants: R8 killed; survived: S1 Server.share always 1.0; S2 Server.chat posts to /api/generate; S3 gpu_names always answers Tesla T4; K9 the kernel's kill timer never fires. Killed: G1 (a)/(b) swapped, G2 server before gates, G3 probe before pins, G4 inputs not compared with the record, G6 and G7 deposit-time rule, R2, R3, R5, R6, R7, K1, K2, K5, K6, K7, K8.
- Fix: Add a test that runs main() against a small HTTP server on localhost through the real Server class (version, tags, show, ps, chat, pull, create); a test of gpu_names with a stub nvidia-smi on PATH; a 'length' answer that must not be sent again; five cut-off answers in a row; run_model with little time left; call() with a runner that outlives its time.

## 10. minor: kaggle/cue_kernel.py

- Where: find_bundle lines 162-163 and 195-196; restore line 355
- Problem: session.json records paths under /kaggle/input, which contain the Kaggle account name. The claim that no account name is written to a file does not hold for the kernel output (private, fetched into the git-ignored data/runs/).
- Evidence: The stored smoke report (same find_bundle; the test requires the two functions to be identical) holds the account name 3 times, in steps.bundle.value.inputs ('datasets/<account>/vnsoc-bundle/...'). restore() records `from` the same way; the test itself expects 'datasets/someone/state/qwen3_8b.jsonl'. kaggle/jobs/*/ (kernel-metadata.json, bundle.json with <user>/<slug>) is git-ignored.
- Fix: Record only the last path components (dataset or kernel name and file) in `inputs`, in the mismatch message and in restore's `from`. The guard-function equality test then needs the same change in kaggle/smoke_t4.py.

## 11. minor: experiments/cue/run_cue.py

- Where: run lines 344-363 (stats), 393-407 (tries)
- Problem: (1) Provenance is kept per file, not per session: plan record hash, input hashes and pins of an earlier session are overwritten by the next one; a session entry holds only counters. (2) A killed session leaves a stale entry. (3) A connection failure costs a try like a model error, so three sessions against a dead server lose five requests for good.
- Evidence: exp_resume2.py: session 1 under a commit record, record replaced, session 2 -> stats plan.kind 'osf' with the new record_sha256, the first hash nowhere in the file, first_request_at kept. Killed at request 60 of 72: 59 rows on disk, stats ok 50, session sent 50, ended_at null; after resume sessions report 50 + 13 sent for 72 rows. Three dead-server sessions then a healthy one: 13 of 18 complete, gave_up 5 (cells A0, A1, MD, PC, PX of the first atom), left 0, .sha256 written, complete false, and a further healthy session sends 0.
- Fix: Store plan record hash, input hashes and found pins inside each session entry, and refuse to continue when the record hash differs from the one of the first session unless a flag says so. Write the stats in a finally block. Do not count a failure with no HTTP reply as one of the three tries, or document a reset rule.

## 12. minor: experiments/cue/run_cue.py

- Where: lines 375 and 377; run line 331; lines 340-344
- Problem: (1) `--limit 0` and `--max-minutes 0` mean 'no limit'. (2) run() has no gate of its own: any caller that imports the module and calls run() sends study rows without (a) to (e); only main() holds the gates. (3) A stored line that is valid JSON but not a row object, or a broken stats file, ends in a traceback and not in a STOP (nothing is sent).
- Evidence: exp_gates.py case E on a ready scratch root: `--limit 0` -> returned 0 with 2,178 study requests sent; `--limit -5` -> 0 sent. Tests and the bundle driver call R.run directly with a fake server. exp_resume2.py: file holding '123' -> AttributeError, 0 sent; stats file '{not json' -> JSONDecodeError, 0 sent.
- Fix: Refuse --limit below 1 and --max-minutes at or below 0 in main (or test `is not None`). Pass a token from main() into run() that only the gate sequence creates, so run() refuses without it. Turn the two tracebacks into STOP lines.

## 13. minor: kaggle/cue_kernel.py

- Where: restore lines 336-357 (line 350); run_model lines 388-398; main lines 454-459
- Problem: (1) restore copies the candidate with the most lines without looking at it; if that file is not an output of this session the runner refuses it and the correct shorter candidate is not tried, so that model cannot continue in that session. (2) counts, first_request_at and complete are added to session.json only at the end; a kernel stopped by Kaggle's own time limit leaves a report without them. (3) A runner killed by the timer leaves stats up to 24 requests old, and counts_of reports those.
- Evidence: extra/test_review_extra.py: two candidates (9 real rows with stats; 50 foreign lines) -> picked the 50-line file, stats_copied false, runner 'STOP: qwen3_8b.jsonl: 0 unreadable lines, 50 rows of another request file'. Time budget itself held: with 40, 14, 12.9, 4 and 2 minutes left run_model gave --max-minutes 32.0 / kill after 2220 s, 6.0 / 660 s, and 'not started' for the last three.
- Fix: In restore, prefer candidates that have a stats file beside them and whose first row carries `cell`; on a runner refusal fall back to the next candidate. Write counts after every model. Have counts_of count from the row file's line count when the last session has no ended_at.

## 14. minor: scripts/kaggle_t4.py

- Where: default_paths lines 83-96 (line 95)
- Problem: The plan path taken from the committed record is appended to the bundle paths if it exists in the commit, also when it is a folder. docs/ and prereg/ are not forbidden prefixes, so a record with plan 'docs' packs that whole folder into the dataset.
- Evidence: exp_bundle.py, scratch repository with docs/HANDOFF.md and docs/LOG.md stand-ins and a record {..., plan: 'docs'}: bundle built, files_under_docs = ['docs/HANDOFF.md', 'docs/LOG.md']. A plan under review/ or manuscript/ is refused (existing test).
- Fix: Accept the plan path only if it is a single file in the commit (git cat-file -t gives 'blob') under experiments/cue/, and add docs/ and prereg/ to FORBIDDEN unless they are meant to travel.

## Checked

AI-written review (Claude, an AI agent). No person checked anything in it. Read-only: nothing was written in the repository; no model was run; no Kaggle or Modal command was called; the only network traffic was to a fake server on 127.0.0.1. All experiments ran on byte-identical scratch copies (SHA-256 of run_cue.py, cuegate.py, cue_kernel.py, kaggle_t4.py and test_cue_runner.py compared at the end). experiments/cue/plan_filed.json and prereg/addenda/addendum_7_filed.json still do not exist; sentences_approved is still false.

Why 'fail': seven stated claims or documented steps are false as written (findings 1 to 7). The central property did hold in every attempt, so the fixes are local.

Claim 1, held: no study row before approval and a plan record, and none in check mode.
- Flags --check, --gate, --limit, --max-minutes, --pull in combinations: --check on a fully ready root sent 1 general prompt and 0 study rows in each of three flag sets.
- VNSOC_ROOT and CLAUDE_PROJECT_DIR pointing at a ready root while the runner's root is not approved: STOP, 0 sent.
- Real command line against the fake HTTP server on this laptop (no T4): gates (a) to (d) passed, STOP at (e) 'runs on Tesla T4 only', 0 chat calls; --gate made 0 HTTP calls.
- Kernel in mode check with every gate open: 3 general prompts, 0 study rows, only session.json written. Kernel with one GPU: three models in sequence on server 0, each with its own check and gates.
- Not held: the binding to the plan record, to the approved sentences and the commit-record rules (findings 1 to 3).

Claim 2, mostly held.
- 300 random multi-session simulations (errors, cut-offs, exceptions, kills, --limit, truncated tails): 0 violations of: at most three failed tries, at most one complete answer per request, no row after the complete answer, stored bytes always a prefix of the later file, first_request_at stable, .sha256 present exactly when nothing is left and never stale.
- Real process kill over HTTP after about 400 requests, then resume: 2,178 rows, 2,178 distinct ids in request-list order, 1 request received twice by the server (the one in flight at the kill), 0 lost.
- Ids: 6,534 distinct across the three models; A0 and A0b never collide.
- Not held: refusal of rows from another run (finding 4).

Claim 3, held.
- Every body the fake server received had options {temperature 0.0, num_predict 128, seed 0, num_ctx 4096, top_p 1.0}, keys model/messages/stream/options/logprobs plus think=false for qwen3 only; equal to configs/cuespec.yaml and engine.chat_body.
- Seen from the server side, first_request_at was already in the stats file on disk when the first study request arrived, and the probe came first.
- Stats hold plan.record_sha256, inputs equal to SHA256SUMS, ollama, manifest, manifest_is, weights, template_ok, probe.
- vistral over HTTP: pull of the base tag, create from the registered spec, manifest_alt accepted, one general prompt.

Claim 4, partly held.
- No -u, --public or isPrivate anywhere; is_private true in kernel metadata and not overridable by render-cue; kaggle/jobs/*/ and data/runs/ are git-ignored.
- Bundle: no data/runs, data/frozen, review, manuscript, results or state file; the request file, PX labels and three non-study prompt files only; no credential pattern.
- Time budget bounded (see the kernel finding).
- Not held: e-mail addresses in the bundle, account name in session.json, exit code (findings 5, 6 and the account-name finding).

Claim 5. `pytest tests/test_cue_runner.py tests/test_kaggle_smoke.py` in the repository: last line '74 passed in 86.59s (0:01:26)' (62 + 12). 26 mutants: 18 killed, 8 survived (R1, R4, K3, K4, K9, S1, S2, S3; listed in the tests finding).

Claim 6. Every RUNBOOK command and flag exists (kaggle client 2.2.4 read from its source, not run). Exceptions: step 3's test command fails after approval, and step 7's --first-request-at is refused by the analysis.

Scripts and result files are in C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\cue_runner_review (harness.py, fake_ollama.py, exp_gates.py, exp_gates2.py, exp_cfg.py, exp_resume.py, exp_resume_b.py, exp_resume2.py, exp_http.py, exp_http1.py, exp_bundle.py, exp_step3.py, mutants.py, mutants2.py, mutants_result.json, mutants_result2.json, extra\test_review_extra.py, extra_results.jsonl). A re-run needs the subfolders roots and out removed first; the scratch mirror `base` is still there.

## Not checked

- Nothing was run on Kaggle or on a GPU: Ollama 0.40.16 behaviour, where Kaggle mounts an attached kernel output (resume route A), the real nvidia-smi output on T4 x2, and Kaggle's exit-code handling are untested. The fake server always answered at once; no real 900-second time-out was exercised.
- The kernel's call() kill timer was read, not executed (its minimum wait is 60 s); mutant K9 shows no test covers it.
- The bundle content was scanned for e-mail and credential patterns and for forbidden folders. src/vnsoc (103 files) and the other configs were not read line by line for foreign guideline passages or personal names.
- The analysis files (src/vnsoc/analysis/cuespec.py, scripts/analysis/cuespec.py, tests/test_cuespec_analysis.py) were outside this step. I read only the parts that meet the runner: plan_record, wording, check_binding, the `file` command, --first-request-at. They are under revision, so those observations describe their state at about 03:20 on 24 December.
- No blinded answer file was opened. From data/runs/main/requests/index.jsonl and data/runs/main/posctl/index.jsonl only the request_id field was read.
- The quota statement of the RUNBOOK (30 weekly GPU hours, charge per session hour) was not checked against Kaggle.
- The generic audit list of my role prompt (results/numbers.json recomputation, span checks in PDFs, citations, data/frozen SHA256SUMS, prereg match, manuscript number verification, foreign text in released data) was not part of this step and was not done. No review/audit_<date>.md was written, because this step is read-only.
- Changes in the repository during the review that did not come from my commands: configs/cuespec.yaml gained analysis keys at 02:47 (sentences_approved still false), scripts/analysis/grader_identity.py changed, and the time line of state/HUMAN_TODO.md was regenerated at 03:22. One of my early commands was stopped by the project's delete-protection hook because it combined `rm` on a scratch file with repository paths; it deleted nothing. Later deletions touched only my own scratch folder.
