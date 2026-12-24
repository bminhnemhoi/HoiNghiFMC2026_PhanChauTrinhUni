# Cue session: runbook

AI-written, 24 December 2026; revised the same day after the independent review
([`cue_runner_review.md`](../../review/method_upgrade_2026-12-23/cue_runner_review.md); what was changed:
[`cue_runner_fix.md`](../../review/method_upgrade_2026-12-23/cue_runner_fix.md)). No person has checked this file.

**The cue session has not been run.** No cue kernel was pushed, no model was run for it, no study question was sent.
The code below was tested with fake servers only (`tests/test_cue_runner.py`: a fake server object, and a small HTTP
server on 127.0.0.1). The kernel itself has not run on a GPU. What is not verified is listed at the end.

Design: [`review/method_upgrade_2026-12-23/cue_session_spec.md`](../../review/method_upgrade_2026-12-23/cue_session_spec.md).
Request files: [`README.md`](README.md). Runner: `run_cue.py`. Kernel: `kaggle/cue_kernel.py`. Plan gate: `src/vnsoc/run/cuegate.py`.

## Who may do what

- **Only the author** approves the three new sentences (step 1), files the plan and writes `plan_filed.json` (step 2),
  deletes anything on Kaggle, and decides on `--accept-new-plan-record`. No agent sets `sentences_approved`, and no
  agent creates `plan_filed.json`.
- **The author, or an assistant on the author's explicit instruction in the chat**, runs every command that contacts
  Kaggle (steps 4 to 8 and the section on a session with requests left; each is marked at the step). They use the
  author's account and quota. A push with `--mode run` sends the study questions to a Kaggle machine and cannot be
  taken back.
- Kaggle items stay private. Never add `-u` or `--public` to any command.
- Everything else (offline checks, the bundle, rendering, reading reports) may be done by an assistant.
- No study question is sent before the plan is on record: the runner refuses (gate (b) below), and so does
  `render-cue --mode run`.

## What one session costs (estimate, before the run)

| | |
| --- | --- |
| Requests | 6,534 (3 models x 2,178), at most 128 new tokens each |
| Time per request | 0.53 to 0.62 s for a short answer; about 3.3 to 4.1 s for an answer that uses all 128 tokens (34.5, 31.4 and 38.5 tokens/s with long answers; Kaggle T4, 23 December 2026, non-study prompts; figures as quoted in the review) |
| Time per model | about 0.4 hours if every answer is short; about 2.0 to 2.5 hours if every answer is cut at 128 tokens |
| Session | GPU 0 runs two models one after the other: up to about 4.7 hours of generation if every answer is cut, before pulling and loading the models. The kernel stops itself after 330 minutes (5.5 hours); what is left then is continued by the next session |
| Quota | up to about 5.5 session hours of the 30 weekly GPU hours per session (the smoke test was charged per session hour: 11.3 minutes, 0.19 hours). Cost 0 USD |

The `check` kernel of step 5 gives a measured speed per model (`hours_if_every_answer_is_cut`) before the run.

## 0. Shell

```bash
cd "d:/phan chau trinh _ y khoa"
export PYTHONUTF8=1 PYTHONPATH=src
PY=.venv/Scripts/python.exe
K=.venv/Scripts/kaggle.exe
KUSER=<Kaggle user name>
B=<an empty folder OUTSIDE the repository, for the bundle only>
```

## 1. AUTHOR ONLY: approve the three new sentences

Read GI, EX and EN in `configs/cuespec.yaml` (`new_sentences`).

- No change: set `sentences_approved: true` in that file.
- A change: edit the sentence, then rebuild and check the request files, then set `sentences_approved: true`.

```bash
$PY -m vnsoc.run.cuespec build            # only after a changed sentence: new request file, new SHA-256 values
$PY -m vnsoc.run.cuespec build --check
$PY -m pytest tests/test_cuespec_build.py -p no:cacheprovider
```

The runner checks the tie itself: every GI, EX and EN prompt of the request file must start with its sentence as
written in `configs/cuespec.yaml` and end with the registered answer line (242 of 242 rows per cell). A sentence
that was edited without a rebuild is a `STOP`.

Do this step before step 2: the plan record stores the SHA-256 of `configs/cuespec.yaml` as the file is when the
record is written. Any later change of that file, the approval flag included, makes the gate refuse the record.

## 2. AUTHOR ONLY: file the plan and write `experiments/cue/plan_filed.json`

1. Put the plan text in the repository as ONE file under `experiments/cue/` (the default name is
   `experiments/cue/plan_v1.md`). A folder, a path outside `experiments/cue/` (for example under `docs/`, `prereg/`,
   `review/` or `manuscript/`) and the record itself are refused by the gate and by the bundle.
2. Deposit that text on OSF. Only an OSF deposit can give the label "pre-specified".
3. Write the record with the author's command. It refuses unless the sentences are approved and the gate of the
   runner accepts the record, and it never writes over an existing record:

```bash
$PY scripts/analysis/cuespec.py file --url https://osf.io/<address of the deposited file> \
    --filed-at <time of the deposit as OSF shows it, ISO-8601 with zone, for example 2027-01-04T10:00:00+07:00> \
    --plan experiments/cue/plan_v1.md
```

The record it writes:

```json
{
 "url": "https://osf.io/<address of the deposited file>",
 "filed_at": "<time of the deposit, with zone>",
 "plan": "experiments/cue/plan_v1.md",
 "sha256": "<SHA-256 of the plan text>",
 "inputs": {"requests_v1.jsonl": "<SHA-256>", "px_cues.jsonl": "<SHA-256>", "SHA256SUMS": "<SHA-256>"},
 "requests_sha256": "<the value of requests_v1.jsonl again>",
 "config_sha256": "<SHA-256 of configs/cuespec.yaml>",
 "recorded_at": "<when the record was written>"
}
```

The gate of the runner requires, and compares with the files: `url` (a path after `https://osf.io/`), `filed_at`
(ISO-8601 with a zone, earlier than the moment the runner starts), `plan` with `sha256`, the SHA-256 of
`requests_v1.jsonl` and of `px_cues.jsonl` in `inputs`, and `config_sha256`. A record that lacks one of them is
refused. `requests_sha256` must equal the entry of `inputs` when it is there; `recorded_at` is not compared.

A commit record in place of an OSF deposit is the author's decision and is written by hand; the analysis then labels
the run exploratory. It has `"commit": "<40 hex digits>"` and `"committed_at": "<time with zone>"` in place of `url`
and `filed_at`, and the same `plan`, `sha256`, `inputs`, `requests_sha256` and `config_sha256`. The values:

```bash
sha256sum experiments/cue/plan_v1.md configs/cuespec.yaml experiments/cue/inputs/requests_v1.jsonl experiments/cue/inputs/px_cues.jsonl
```

## 3. Check the gates, commit

```bash
$PY experiments/cue/run_cue.py --gate      # (a) approval, (b) plan record, (c) request files and hashes; contacts no server
$PY -m pytest tests/test_cue_runner.py tests/test_kaggle_smoke.py -p no:cacheprovider
git add configs/cuespec.yaml experiments/cue kaggle/cue_kernel.py kaggle/smoke_t4.py scripts/kaggle_t4.py \
    scripts/analysis/cuespec.py src/vnsoc/run/cuegate.py src/vnsoc/analysis/cuespec.py \
    tests/test_cue_runner.py tests/test_kaggle_smoke.py tests/test_cuespec_analysis.py
git status --short                         # anything else the tests import must be in the commit too
git commit -m "Cue session: sentences approved, plan record, runner and kernel"
```

`--gate` prints one line that starts with `gates passed:`, or it ends with `STOP: ...`. The tests do not depend on
this step: they pass before and after the approval (in the approved state one test, which checks that the untouched
repository sends nothing, is skipped). The bundle is built from this commit, never from the working tree. Nothing
has to be pushed to GitHub for the run.

## 4. Bundle and new dataset version (the Kaggle commands: author, or on the author's instruction in the chat)

```bash
$PY scripts/kaggle_t4.py bundle --out "$B" --user "$KUSER"     # prints commit, file count and hashes; contacts nothing
$K quota                                                        # GPU hours before
$K datasets version -p "$B" -m "commit <first 10 digits of the commit>"     # private; never -u
$K datasets status "$KUSER/vnsoc-bundle"                        # wait for "ready"
```

The bundle holds `src/vnsoc`, five files of `configs/` (`cuespec.yaml`, `models.yaml`, `conditions.yaml`,
`posctl.yaml`, `ollama/vistral-7b-chat-vnsoc.json`: the ones the runner and the smoke kernel read), the three
non-study prompt files of the smoke test, `kaggle/smoke_partb.py`, the request files, the runner, the plan record
and the plan text. `bundle` refuses any file that holds an e-mail address, and a plan path that is not one file
under `experiments/cue/`.

**Earlier versions of the dataset.** The versions of `vnsoc-bundle` uploaded on 23 December 2026 for the smoke test
were built from the whole `configs/` folder and still hold `configs/project.yaml`, which has the authors' e-mail
addresses. They are private, and a new version does not remove them. Only the author can delete them (on the Kaggle
site; the option `-d` of `datasets version` asks Kaggle to delete the old versions, which was not tried here).

## 5. Check kernel: no study question (author, or on the author's instruction in the chat)

```bash
$PY scripts/kaggle_t4.py render-cue --bundle "$B" --user "$KUSER" --mode check     # writes kaggle/jobs/vnsoc-cue-t4/
$K kernels push -p kaggle/jobs/vnsoc-cue-t4 --accelerator NvidiaTeslaT4 -t 3000
$K kernels status "$KUSER/vnsoc-cue-t4"                          # every 10 to 15 minutes, not more often
$K kernels output "$KUSER/vnsoc-cue-t4" -p data/runs/cue/check --file-pattern '.*\.json$'
```

Read `session.json`. Go on only if all of this holds:

- `exit_code` is 0, `errors` is empty and `steps.bundle.value.sums_ok` is true;
- for each of the three models `models.<model>.check.ok` is true, and in its `value`: `gpu_ok` and `on_gpu` are true,
  `pins.manifest_is` is `registered` (`manifest_alt` for `vistral_7b`), and `gates.approved`, `gates.plan` and
  `gates.plan_inputs` are all `ok`. `plan_inputs` says `ok` only when the SHA-256 of the request file, of the PX
  assignment and of `configs/cuespec.yaml` are all listed in the record and equal to the files in the bundle;
  `not listed: ...` names a value the record lacks (nothing was compared for it), `STOP: ...` a value that differs;
- the three `hours_if_every_answer_is_cut` values fit the session (GPU 0 runs two models one after the other).

The kernel exits with code 1 (Kaggle then shows an error) when a step failed or a model was not checked;
`exit_reason` says why.

## 6. Run kernel: the study questions (author, or on the author's explicit instruction in the chat)

```bash
$PY scripts/kaggle_t4.py render-cue --bundle "$B" --user "$KUSER" --mode run       # refused without approval and plan
$K kernels status "$KUSER/vnsoc-cue-t4"                          # the check kernel must have ended
$K kernels push -p kaggle/jobs/vnsoc-cue-t4 --accelerator NvidiaTeslaT4 -t 20700   # 345 min; the kernel stops at 330
$K kernels status "$KUSER/vnsoc-cue-t4"
```

`render-cue --mode run` refuses unless the bundle holds `sentences_approved: true` and the plan record, and the
bundle's own runner passes `--gate`. On Kaggle the runner runs the gates again and also checks the engine, the model
and the GPU before the first study request.

How the kernel ends:

- exit code 0: every model is complete, or the only reason a model is not complete is the time limit (the next
  session continues, see below);
- exit code 1 (Kaggle shows an error): a step failed, the runner refused, a model stopped after five failed requests
  in a row, or requests were given up. `session.json` is written before the exit and `exit_reason` says why.

**Not verified:** whether Kaggle lets the files of a kernel that exits with code 1 be fetched. If it does not, the
rows such a session wrote are lost, and the kernel log is the only record (step names, counts, times, `STOP` lines
and the exit reason; the answer rows are not printed). The author may want to settle this before the run: a private
kernel that writes one file and exits with code 1 would show it and sends no study question.

## 7. Fetch the output (author, or on the author's instruction in the chat)

```bash
mkdir -p data/runs/cue/raw
$K kernels output "$KUSER/vnsoc-cue-t4" -p data/runs/cue/raw --file-pattern '.*\.(jsonl|json|sha256)$'
(cd data/runs/cue/raw && sha256sum -c qwen3_8b.sha256 sailor2_8b.sha256 vistral_7b.sha256)
```

`data/runs/` is git-ignored: the answers are never committed. If the files arrive in a subfolder `out/`, move them
up; the analysis expects `data/runs/cue/raw/<model>.jsonl`. Do not open the `.jsonl` files by hand. Read
`session.json`:

- `exit_code` 0 and `complete` true and, per model in `counts`: `ok` = `requests` = 2178, `left` 0, `gave_up` 0,
  `cut_off_in_use` 0, and no `stale_stats` (that key means the runner was killed and its counters are old);
- `first_request_at`: the time of the first study request of the session. Nothing has to be typed for the analysis:
  it reads the time itself from the three `<model>.stats.json` files (the earliest value), and it refuses a
  hand-typed `--first-request-at` in the real folders. Keep the `.stats.json` files beside the `.jsonl` files: each
  also holds, for the file and for every session, the SHA-256 of the plan record the runner read, the input hashes
  and the pins found, which the analysis compares with the record and the files on disk.

## 8. Log the GPU hours (the Kaggle command: author, or on the author's instruction in the chat)

```bash
$K quota                                                        # GPU hours after
```

Add one line to `docs/LOG.md`: date, kernel and version, commit, minutes of run time, GPU hours (after minus
before), answers per model, cost 0 USD.

## If a session ends with requests left (author, or on the author's instruction in the chat)

`counts.<model>.left` above 0 means the time limit or five failed requests in a row ended that model early. A new
session continues from the stored rows; a finished model is not sent again; `first_request_at` stays.

```bash
# (A) attach the earlier kernel's output. Not tested on Kaggle: where such output is mounted is not verified.
$PY scripts/kaggle_t4.py render-cue --bundle "$B" --user "$KUSER" --mode run --slug vnsoc-cue-t4-s2 --resume-kernel "$KUSER/vnsoc-cue-t4"

# (B) depends on nothing untested: the fetched files as a private dataset.
RESUME_DIR=<an empty folder OUTSIDE the repository>
cp data/runs/cue/raw/*.jsonl data/runs/cue/raw/*.stats.json "$RESUME_DIR"/
printf '{"title": "vnsoc-cue-state", "id": "%s/vnsoc-cue-state", "licenses": [{"name": "other"}]}\n' "$KUSER" > "$RESUME_DIR/dataset-metadata.json"
$K datasets create -p "$RESUME_DIR"                              # private is the default; never -u or --public
$K datasets status "$KUSER/vnsoc-cue-state"                      # wait for "ready"
$PY scripts/kaggle_t4.py render-cue --bundle "$B" --user "$KUSER" --mode run --slug vnsoc-cue-t4-s2 --resume-dataset "$KUSER/vnsoc-cue-state"

$K kernels push -p kaggle/jobs/vnsoc-cue-t4-s2 --accelerator NvidiaTeslaT4 -t 20700
```

For a third session the dataset gets a new version (`$K datasets version -p "$RESUME_DIR" -m "after session 2"`) and
the kernel a new `--slug`. `steps.resume.value` in the new `session.json` shows which earlier files were copied
(named by dataset or kernel folder and file, never with the account name). Among several earlier files of a model
the kernel takes an output of this runner first (a stats file beside it, rows with `cell`), then the longest; if the
runner refuses that file as not of this session, the kernel takes the next one
(`models.<model>.run.value.restore_again`). Never push a session while the previous one is still running.

The plan record must not change between sessions. The runner stores the SHA-256 of the record in every session entry
of the stats file and refuses to continue under another record. The flag `--accept-new-plan-record` of `run_cue.py`
is the author's decision; the kernel never passes it, and the analysis reads every value and refuses a stats file
whose sessions do not all name the record on disk.

## What the runner refuses (each is a `STOP`, nothing is sent)

- (a) Sentences not approved.
- (b) No plan record, or one that is not valid or not complete, for an OSF deposit and for a commit alike: an OSF
  address with nothing after `https://osf.io/`; a commit id that is not 40 hex digits; a time without a zone or not
  earlier than now; `plan` or `sha256` missing; a plan text that is not one file under `experiments/cue/` or has
  another SHA-256; no SHA-256 listed for the request file or the PX assignment; no `config_sha256`.
- (c) A request file that differs from `SHA256SUMS`, has another shape or count, or whose GI, EX and EN prompts are
  not built from the sentences of `configs/cuespec.yaml`; an input file or a `configs/cuespec.yaml` that differs from
  the value in the plan record.
- (d) Another Ollama version, manifest, weights or template.
- (e) A GPU that is not a Tesla T4, or a model not entirely on the GPU.
- (f) An output file with an unreadable line or with a row that is not of this session (request id, prompt hash,
  model, cell, block, decoding options and engine label must all agree with the request file and the pins: the ids
  and prompts of A0, A1 and PC are also those of the stored main-study runs); a stats file that cannot be read; a
  plan record other than the one the first session read.
- `--limit` below 1 and `--max-minutes` at or below 0.

`run()` itself sends nothing without the pass that the gate sequence (a) to (e) returns (`pass_gates`); code that
imports the runner cannot reach the request loop another way.

## Tries

A request is tried three times at most. A try is a request that got an HTTP reply: an answer, an error reply, or an
answer that the server cut off without a reason (decision D104; it stays in the file as the server gave it and the
request is sent again). A failure with no HTTP reply at all (connection refused, reset or timed out; `error` starts
with `no reply:`) is stored but is not one of the three tries, so a dead server cannot use up the tries of requests
the model never saw; a request with six such failures is given up. After five failed requests in a row, of any kind,
the session ends. `gave_up` (a list of request ids in the stats file, a count in `session.json`) and `cut_off_in_use`
name the requests that still have no complete answer.

Exit code of `run_cue.py`: 0 every request has a complete answer; 2 nothing is left to send but some requests have
no complete answer; 3 the session stopped with requests left; 1 with `STOP: ...` a check failed.

## Not verified

- The kernel has never run on Kaggle or on any GPU. The runner has never talked to a real Ollama server.
- Whether Kaggle keeps the output files of a kernel that exits with code 1 (step 6).
- Where Kaggle mounts the output of a kernel attached as a source (resume route A).
- That the runner writes its stats when the kernel ends it at the time budget: the kernel sends SIGTERM and the
  runner has a handler for it, but the tests ran on Windows, which has no SIGTERM (there the runner is killed and the
  next session marks its entry "no end recorded").
- What `datasets version -d` removes on Kaggle.
