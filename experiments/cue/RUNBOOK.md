# Cue session: runbook

AI-written, 24 December 2026. **Nothing was pushed to Kaggle, no model was run, no study question was sent.**
The code below was tested with a fake server only (`tests/test_cue_runner.py`). The kernel itself has not run on a GPU.

Design: [`review/method_upgrade_2026-12-23/cue_session_spec.md`](../../review/method_upgrade_2026-12-23/cue_session_spec.md).
Request files: [`README.md`](README.md). Runner: `run_cue.py`. Kernel: `kaggle/cue_kernel.py`. Plan gate: `src/vnsoc/run/cuegate.py`.

## Who may do what

- **Only the author** approves the three new sentences (step 1) and files the plan and writes `plan_filed.json` (step 2).
  No agent sets `sentences_approved`, and no agent creates `plan_filed.json`.
- Every command that contacts Kaggle uses the author's account and quota. A push with `--mode run` sends the study
  questions to a Kaggle machine and cannot be taken back: it is done by the author, or on the author's explicit
  instruction in the chat. Kaggle items stay private. Never add `-u` or `--public`.
- Everything else (offline checks, bundle, rendering, reading reports) may be done by an assistant.

## What one session costs (estimate, before the run)

| | |
| --- | --- |
| Requests | 6,534 (3 models x 2,178), at most 128 new tokens each: at most 836,352 new tokens |
| Time per model | about 0.4 hours if every answer is short, about 2.1 hours if every answer is cut at 128 tokens (0.53 to 0.62 s and about 3.5 s per request, measured on Kaggle T4 on 23 December 2026 with non-study prompts) |
| Session | at most about 4.5 hours (two models on GPU 0, one on GPU 1); the kernel stops itself after 330 minutes |
| Quota | at most about 4.5 to 5.5 of the 30 weekly GPU hours (the smoke test was charged per session hour: 11.3 minutes, 0.19 hours). Cost 0 USD |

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
$PY -m pytest tests/test_cuespec_build.py -q -p no:cacheprovider
```

## 2. AUTHOR ONLY: file the plan and write `experiments/cue/plan_filed.json`

1. Put the plan text in the repository under `experiments/cue/` (for example `experiments/cue/plan_v1.md`).
   A text under `review/` or `manuscript/` cannot be used here: the bundle refuses those folders.
2. Deposit that text on OSF (for the label "pre-specified"), or push it in a public commit (the analysis then labels
   the run exploratory).
3. Write `experiments/cue/plan_filed.json`. OSF deposit:

```json
{
 "url": "https://osf.io/<address of the deposited file>",
 "filed_at": "<time of the deposit as OSF shows it, with zone, for example 2027-01-04T03:10:00+00:00>",
 "plan": "experiments/cue/<plan text>",
 "sha256": "<SHA-256 of the plan text>",
 "inputs": {"requests_v1.jsonl": "<first value of inputs/SHA256SUMS>", "px_cues.jsonl": "<second value>"}
}
```

   Public commit instead of OSF: `{"commit": "<40 hex digits>", "committed_at": "<time with zone>"}` plus the same
   optional keys.

```bash
sha256sum experiments/cue/<plan text>
cat experiments/cue/inputs/SHA256SUMS
```

`filed_at` must be ISO-8601 with a time zone and earlier than the first study request. The runner refuses a deposit
time that is missing its zone or is not in the past.

## 3. Check the gates, commit

```bash
$PY experiments/cue/run_cue.py --gate      # approval, plan record, request files; contacts no server
$PY -m pytest tests/test_cue_runner.py tests/test_kaggle_smoke.py -q -p no:cacheprovider
git add configs/cuespec.yaml experiments/cue kaggle/cue_kernel.py scripts/kaggle_t4.py src/vnsoc/run/cuegate.py tests/test_cue_runner.py
git commit -m "Cue session: sentences approved, plan record, runner and kernel"
```

The bundle is built from this commit, never from the working tree. Nothing has to be pushed to GitHub for the run.

## 4. Bundle and new dataset version

```bash
$PY scripts/kaggle_t4.py bundle --out "$B" --user "$KUSER"     # prints commit, file count and hashes; contacts nothing
$K quota                                                        # GPU hours before
$K datasets version -p "$B" -m "commit <first 10 digits of the commit>"     # private; never -u
$K datasets status "$KUSER/vnsoc-bundle"                        # wait for "ready"
```

## 5. Check kernel: no study question

```bash
$PY scripts/kaggle_t4.py render-cue --bundle "$B" --user "$KUSER" --mode check     # writes kaggle/jobs/vnsoc-cue-t4/
$K kernels push -p kaggle/jobs/vnsoc-cue-t4 --accelerator NvidiaTeslaT4 -t 3000
$K kernels status "$KUSER/vnsoc-cue-t4"                          # every 10 to 15 minutes, not more often
$K kernels output "$KUSER/vnsoc-cue-t4" -p data/runs/cue/check --file-pattern '.*\.json$'
```

Read `session.json`. Go on only if all of this holds:

- `errors` is empty and `steps.bundle.value.sums_ok` is true;
- for each of the three models `models.<model>.check.ok` is true, and in its `value`: `gpu_ok` and `on_gpu` are true,
  `pins.manifest_is` is `registered` (`manifest_alt` for `vistral_7b`), `gates.approved`, `gates.plan` and
  `gates.plan_inputs` are `ok` (`plan_inputs` is there only when the plan record is valid; it says whether the hashes
  the record lists are those of the files in the bundle);
- the three `hours_if_every_answer_is_cut` values fit the session (GPU 0 runs two models one after the other).

## 6. Run kernel: the study questions

```bash
$PY scripts/kaggle_t4.py render-cue --bundle "$B" --user "$KUSER" --mode run       # refused without approval and plan
$K kernels status "$KUSER/vnsoc-cue-t4"                          # the check kernel must have ended
$K kernels push -p kaggle/jobs/vnsoc-cue-t4 --accelerator NvidiaTeslaT4 -t 20700   # 345 min; the kernel stops at 330
$K kernels status "$KUSER/vnsoc-cue-t4"
```

`render-cue --mode run` refuses unless the bundle holds `sentences_approved: true` and the plan record, and the
bundle's own runner passes `--gate`. On Kaggle the runner checks again and also checks the engine, the model and the
GPU before the first study request.

## 7. Fetch the output

```bash
mkdir -p data/runs/cue/raw
$K kernels output "$KUSER/vnsoc-cue-t4" -p data/runs/cue/raw --file-pattern '.*\.(jsonl|json|sha256)$'
(cd data/runs/cue/raw && sha256sum -c qwen3_8b.sha256 sailor2_8b.sha256 vistral_7b.sha256)
```

`data/runs/` is git-ignored: the answers are never committed. If the files arrive in a subfolder `out/`, move them
up; the analysis expects `data/runs/cue/raw/<model>.jsonl`. Do not open the `.jsonl` files by hand. Read
`session.json`:

- `complete` true and, per model in `counts`: `ok` = `requests` = 2178, `left` 0, `gave_up` 0, `cut_off_in_use` 0;
- `first_request_at`: the time of the first study request of the session. The analysis needs it
  (`scripts/analysis/cuespec.py --first-request-at <that value>`).

## 8. Log the GPU hours

```bash
$K quota                                                        # GPU hours after
```

Add one line to `docs/LOG.md`: date, kernel and version, commit, minutes of run time, GPU hours (after minus
before), answers per model, cost 0 USD.

## If a session ends with requests left

`counts.<model>.left` above 0 means the time limit or five failed requests in a row ended that model early. A new
session continues from the stored rows; a finished model is not sent again; `first_request_at` stays.

```bash
# (A) attach the earlier kernel's output. Not tested on Kaggle: where such output is mounted is not verified.
$PY scripts/kaggle_t4.py render-cue --bundle "$B" --user "$KUSER" --mode run --slug vnsoc-cue-t4-s2 --resume-kernel "$KUSER/vnsoc-cue-t4"
# (B) depends on nothing untested: upload the fetched .jsonl and .stats.json files as a private dataset, then
$PY scripts/kaggle_t4.py render-cue --bundle "$B" --user "$KUSER" --mode run --slug vnsoc-cue-t4-s2 --resume-dataset "$KUSER/<dataset>"
$K kernels push -p kaggle/jobs/vnsoc-cue-t4-s2 --accelerator NvidiaTeslaT4 -t 20700
```

`steps.resume.value` in the new `session.json` shows which earlier files were copied. Never push a session while
the previous one is still running.

## What the runner refuses (each is a `STOP`, nothing is sent)

Sentences not approved; no plan record, or one that is not valid; a request file that differs from `SHA256SUMS` or
from the hashes in the plan record; another Ollama version, manifest, weights or template; a GPU that is not a
Tesla T4, or a model not entirely on the GPU; an output file with rows of another request file.

A request is tried three times at most. An answer that the server cut off without a reason (decision D104) counts as
a failed try and stays in the file as the server gave it. `gave_up` and `cut_off_in_use` in the stats file count the
requests that still have no complete answer after three tries.
