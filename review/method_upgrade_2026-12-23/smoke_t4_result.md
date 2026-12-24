# Kaggle T4 smoke test: result of 23 December 2026

AI-written. Numbers are read from the kernel's own report (`data/runs/kaggle/vnsoc-smoke-t4/smoke_report.json`, not in the repository; SHA-256 `9b7aa4e94866ecda385501de8489ec57c22771689f6f429ac774de6fa1ff6e53`). No person checked them. No study question was sent: the kernel used 20 smoke prompts, 30 known-number calibration prompts and 10 long-writing prompts (`data/kaggle_requests/`), all tested against the 5,038 frozen questions.

## Run

| | |
| --- | --- |
| Kernel | private script kernel `vnsoc-smoke-t4`, version 1, from `kaggle/smoke_t4.py` at commit `1eb89fb` |
| Code | private dataset `vnsoc-bundle` (123 files, built by `scripts/kaggle_t4.py bundle`); archive and inner `SHA256SUMS` equal the values fixed in the kernel |
| Machine | 2 x Tesla T4 (15,360 MiB), driver 580.178.04, CUDA 13.0, Ubuntu 24.04, Python 3.13.16, 4 CPU cores, 31 GB RAM |
| Time | pushed 21:55 (UTC+7), about 30 minutes in the queue, 11.3 minutes of run time, status `COMPLETE`, no failed step |
| Quota | 0.19 GPU hours (0.00 of 30.00 before, 0.19 of 30.00 after; refresh 26 December 2026). Cost 0 USD |

## Part A: the registered engine (Ollama 0.40.16) on Kaggle

| | qwen3_8b | sailor2_8b | vistral_7b |
| --- | --- | --- | --- |
| Version, weights, template equal the pins | yes | yes | yes |
| Manifest | registered value | registered value | registered `manifest_alt` |
| Pull (or pull and create), seconds | 55 | 42 | 68 |
| Fully on one T4 (`size == size_vram`) | yes | yes | yes |
| Output speed, tokens per second (short answers) | 39.0 | 36.6 | 48.2 |
| Median seconds per short request | 0.62 | 0.56 | 0.53 |
| Same prompt sent twice in a row: identical text | 4 of 5 | 4 of 5 | 5 of 5 |
| Same prompts in reversed order: identical text | 19 of 20 | 20 of 20 | 19 of 20 |
| Log-probability difference between the two passes, median / 90th percentile / maximum | 0.0000 / 0.0012 / 0.329 | 0.0000 / 0.0001 / 0.083 | 0.0013 / 0.0204 / 0.068 |
| 128-token answer equals the first 128 tokens of the 256-token answer | 3 of 10 | 2 of 10 | 2 of 10 |
| Rendered prompt returned by `_debug_render_only` | 20 of 20 | 20 of 20 | 20 of 20 |
| Raw generation on the rendered prompt equals the chat answer | 4 of 5 | 5 of 5 | 5 of 5 |
| Top 20 alternatives returned for a forced first step | yes | yes | yes |

Installing Ollama took 27 seconds. Two servers ran at once, one per GPU, each with `OLLAMA_NUM_PARALLEL=1` and `OLLAMA_MAX_LOADED_MODELS=1`, as in the registered Modal runner.

### What this means for the cue session

- **Route.** The registered engine, tags, weights and templates run on Kaggle T4 at no cost. The cue session (2,178 requests per model) needs no Modal money.
- **Time.** A request with a short answer takes about 0.6 seconds, a request cut at 128 tokens about 3.5 seconds. The worst case is about 2.1 hours per model. With two models on GPU 0 and one on GPU 1, one session of at most about 4.5 hours is enough (limit 12 hours; 29.8 quota hours left this week).
- **Repeat stability is not perfect.** At temperature 0 and seed 0 the same prompt gave another text in 2 of 15 immediate repeats and in 2 of 60 reordered repeats. The duplicate cell A0b of the cue session measures this in the session itself. Contrasts between cells must be read against that A/A difference, as the fixed design already requires.
- **Token limits are not interchangeable.** An answer generated with a 128-token limit was the prefix of the answer generated with a 256-token limit in only 7 of 30 long prompts. Answers produced under different limits cannot be compared token by token. The cue session uses 128 tokens in every cell, the MD cell included, so this does not touch its contrasts. It does mean the session's MD answers are not expected to equal a truncation of the 512-token MD answers of the extension study.

## Part B: candidate scoring with llama-cpp-python on the same weights

The wheel `llama-cpp-python==0.3.37` from the `cu132` index installed in 67 seconds and offloaded every layer to the GPU for all three models. It loaded the GGUF blob that Ollama had pulled (SHA-256 equal to the pin).

| | qwen3_8b | sailor2_8b | vistral_7b |
| --- | --- | --- | --- |
| Token count of the rendered prompt equals Ollama's `prompt_eval_count` | 20 of 20 | 20 of 20 | 20 of 20 (with BOS) |
| Answers compared token by token | 20 | 17 (3 skipped) | 20 |
| Teacher-forced log-probability against Ollama's, absolute difference: median | 0.00000014 | 0.00021 | 0.0017 |
| 90th percentile | 0.0015 | 0.029 | 0.027 |
| maximum | 0.413 | 0.165 | 0.111 |
| Ollama's token is the top token of llama-cpp | 0.9975 | 0.9935 | 0.9955 |
| the same, where Ollama's probability is at least 0.6 | 1.000 | 1.000 | 1.000 |
| First forced step after the stub: same top token as Ollama | 10 of 10 | 10 of 10 | 10 of 10 |
| First forced step: absolute difference over the top five, median / maximum | 0.302 / 1.027 | 0.067 / 0.261 | 0.037 / 0.238 |
| Calibration: the true number ranked first among five | 30 of 30 | 30 of 30 | 29 of 30 |
| Probability that the first generated piece starts a number, median / minimum | 1.000 / 1.000 | 0.973 / 0.417 | 0.972 / 0.378 |
| Seconds per scored string | 0.11 | 0.20 | 0.08 |

Reading:

- The scorer reproduces the engine. The differences in teacher-forced log-probabilities are of the size of the engine's own repeat noise (Part A) at the median and at the 90th percentile.
- One weak point: for qwen3_8b the first step after the forced stub differs more (median 0.30 over the top five alternatives), although the top token is the same in 10 of 10 prompts. The stub "ĐÁP ÁN:" is an unlikely continuation for this model after its empty thinking block (mean log-probability of the stub about -19), so the comparison is made far from the model's usual path. A candidate-scoring experiment would have to report qwen3_8b with this caveat or score it without the stub.
- The three sailor2_8b answers skipped in the token comparison had a token count that did not match the generated text one to one; they are counted, not hidden.
- The pass or fail thresholds for the token-by-token comparison were to be fixed from these numbers (feasibility judge, point 8). No threshold was applied by the kernel beyond the token-count check, which passed for the three models.

## Decisions this result supports

1. **Cue session: Kaggle T4, no Modal spending.** The Modal fallback launcher is not needed unless a later Kaggle session fails.
2. **Candidate scoring (LIK-1): technically possible on Kaggle.** Whether to run it is the author's decision (exploratory only, by the judges' ruling; decision due 27 December 2026).
3. **No study question may be sent** before the three new sentences are approved by the author and the plan is on record (OSF deposit for the pre-specified contrasts).
