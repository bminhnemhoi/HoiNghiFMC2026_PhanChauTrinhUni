# Modal route for new experiments: infrastructure scout (23 December 2026)

Scope: how a new experiment on the three main-study models can run on Modal without editing registered files and
inside the money that is left. Nothing was launched, pushed, pulled or spent to write this file.

How this file was made. Read-only pass over `scripts/modal_ollama.py`, `src/vnsoc/run/engine.py`,
`scripts/launch_main.py`, `configs/budget.yaml`, `configs/models.yaml`, `configs/registered_inputs.yaml`,
`state/modal_ledger.csv`, decisions D65, D72, D106 and Addendum 4 (sections 1, 5, 14). Two read-only Modal commands
were run with `MODAL_PROFILE=ngobinhminh2322006`: `modal profile list` and `modal billing report` (this month by day,
and 7 to 10 December by hour, both with `--show-resources --json`). Two public manifests and five small text layers
(template, system, params, config; no weights) were read from `registry.ollama.ai` with a generic client name. Tool
facts were checked against the official pages listed in section 7. No file under `data/runs/extension/` was opened,
no statistic was computed on graded outcomes, and no file of the repository other than this one was changed.

Words used: "ledger" = `state/modal_ledger.csv`; "bill" = `modal billing report`; "registered runner" =
`scripts/modal_ollama.py`.

---

## 0. Bottom line

1. **Money.** The ledger stands at 31.90 USD, so 6.10 USD is left under the cap of 38. The workspace has billed
   29.11 USD of its 30 USD December credit (0.89 USD left, shared with the author's other apps); the credit renews on
   1 January 2027. From 1 January the project cap (6.10 USD), not the credit, is the binding limit.
2. **Generation needs no new Modal code.** The registered runner accepts any request file. A new experiment on
   qwen3_8b, sailor2_8b and vistral_7b needs a new request builder and a thin launcher only; the runner file, its
   image and its guards stay byte-identical (SHA-256 `6ec4a554…`, as registered in Addendum 4 section 14).
3. **Candidate scoring cannot be done exactly with the pinned Ollama.** Its documented API returns log-probabilities
   of generated tokens only, with at most 20 alternatives per position (limit read in the current source), and has
   no tokenize or scoring endpoint. An
   approximate stepwise workaround exists (assistant prefill, one token at a time). Exact scoring needs llama.cpp in
   a new image (recommended: `llama-cpp-python`, loading the same registered GGUF blobs from the existing Volume),
   and an equivalence check against the token log-probabilities already stored by the main run.
4. **Cost.** Measured on the A10G: 0.29, 0.57 and 0.23 USD per 1,000 main-study requests (qwen3_8b, sailor2_8b,
   vistral_7b), plus about 0.14 USD fixed per job. After a 0.6 USD smoke allowance and a 1.0 USD reserve, about
   4.5 USD is usable: roughly 6,700 short requests per model, or 3,700 requests per model at the main-study mix.
5. **T4 on Modal has no use here.** It would be cheaper per request only if it were less than 1.45 to 1.86 times
   slower than the A10G, and the faster L4 was already 1.44 to 1.95 times slower. It would also change the hardware
   of record. T4 is free on Kaggle.
6. **Before 1 January: build, test, dry-run and file the plan; run nothing that costs more than a smoke test.**
7. Three facts in the runner are out of date and matter for planning: its GPU prices (A10G 1.10 against 0.99 USD per
   hour now billed), its docstring profile name (`vnsoc`, which no longer authenticates), and the GPU name `A10G`,
   which Modal's current GPU page no longer lists (it lists `A10`).

A correction to the task brief: `scripts/modal_ollama.py` is not listed in `configs/registered_inputs.yaml`. Its hash
is registered in Addendum 4 section 14 (line 228). `extension/run_extension.py` is in the YAML (`1f576948…`). Both
files match their registered hashes today. `src/vnsoc/run/engine.py` (today `c94639ad…`, unchanged since commit
`aaf63b0` of 18 November) is not hash-registered anywhere under `prereg/` or `configs/`, although the runner ships it
into the container at every launch.

---

## 1. What the registered runner does (task a)

### 1.1 Image, Volume, class

| Item | Definition (`scripts/modal_ollama.py`) |
| --- | --- |
| Base | `modal.Image.debian_slim(python_version="3.12")` |
| System packages | `apt_install("curl", "ca-certificates", "zstd")` |
| Engine | `run_commands("curl -fsSL https://ollama.com/install.sh \| OLLAMA_VERSION=<v> sh")`, `<v>` = `configs/models.yaml local_engine.ollama_version` = 0.40.16 |
| Python packages | `pip_install("requests", "pyyaml")` (not version-pinned) |
| Environment | `VNSOC_OLLAMA_VERSION`, `VNSOC_MODAL_GPU` baked into the image |
| Project code | `add_local_python_source("vnsoc")`: the working tree's `src/vnsoc` is added when the container starts, not built into a layer |
| Weights | Volume `vnsoc-ollama-models` at `/root/.ollama` (created if missing; the three models are already in it on the current workspace, LOG 7 December) |
| App and class | `modal.App("vnsoc-ollama")`; `Server` with `gpu=GPU`, `timeout=45*60`, `scaledown_window=240`, one `spec` parameter (JSON: model key, pin, think, num_ctx, Ollama version, parallel) |

Two consequences. The install script and the two pip packages are not content-pinned; what keeps the engine fixed is
Modal's layer cache plus the run-time check of the served version. And because `vnsoc` is shipped at launch,
`engine.chat_body` in the working tree is what the container sends.

### 1.2 Guards

| Guard | Where | Applies to |
| --- | --- | --- |
| Served Ollama version equals the registered one; weights blob SHA-256 (from the `FROM` line of `/api/show`) equals the pin; otherwise no request is served | `Server.start`, `run_chunk`, `main` | every run |
| Served manifest equals the pin or the registered alternative (`manifest_alt`); otherwise stop unless `--accept-manifest` or `--check-only` | `main` | every run |
| Created tag (vistral): served template equals the registered spec | `main` | every run |
| OSF gate HG4.14 done (`engine.require_gate`) | `main` | requests with `"stage": "main"` |
| Date on or after `modal.not_before`; GPU equals `local_engine.modal_gpu`; `parallel == 1`; no `--accept-manifest`; `--max-usd` given; request file and its siblings equal the hashes under `runs:` in `configs/registered_inputs.yaml` | `main` | requests with `"stage": "main"` only |
| Cap: stop before a chunk when ledger total + chunk estimate + idle window would pass `modal.cap_usd` | chunk loop | every run |
| Per-job limit: the same test on the rows of this `--job` against `--max-usd` | chunk loop | when `--max-usd` is given |
| Chunk of at most 500 requests or about 30 minutes; 3 tries per chunk; rows appended after every chunk; resume sends only missing requests, at most 3 attempts per request | chunk loop, `engine.pending` | every run |

HG4.14 and HG4.16 are both `done` in `state/progress.json`. Requests of any other stage pass none of the main-stage
guards: a launcher has to enforce them (section 3.1).

Limits of the guards. The first chunk is estimated from `--sec-per-request` (default 3.0), so a realistic value must
be passed or the run stops early with 6 USD of headroom. The container-start row is written before the cap test. A
`--job` name that was used before carries its old spending into the per-job limit.

### 1.3 Ledger rows

Columns: `time, job, model_key, chunk, n_requests, wall_s, est_usd, cum_usd, note`.

| Row | `chunk` | `est_usd` | Note |
| --- | --- | --- | --- |
| Container start | `start` | seconds of the first remote call × rate | GPU, `nvidia-smi` line, container id |
| Work | 0, 1, 2 … | wall seconds of the chunk × rate; `cum_usd` filled | request file name |
| Failed try | `<n>#fail<k>` | wall seconds × rate | error text (none recorded so far) |
| Idle window | `idle` | 240 s × rate, assumed, not measured | fixed text |

Rate = `GPU_RATES[GPU] / 3600 × 1.35` (A10G 1.10, L4 0.80, T4 0.59 USD per hour; the factor covers CPU and memory).
Every figure is an estimate from wall time measured on the laptop, except the first row (D60), which was copied
from the bill. `cum_usd` is blank on start and idle rows, so the last `cum_usd` (31.7972) is below the true sum
(31.8962); `ledger_total()` uses the sum. The 14 benchmark rows of 18 November before 18:45 have no start or idle
rows (the runner did not write them yet), so that day is under-counted.

### 1.4 GPU type and profile

- GPU: `VNSOC_MODAL_GPU` if set, else `configs/models.yaml local_engine.modal_gpu` (A10G). The value is evaluated
  when the module is imported and baked into the image. Main-stage requests are refused on any other type.
  `launch_main.py` removes the variable from the environment before a main launch.
- Profile: the runner does not choose one. The Modal client uses `MODAL_PROFILE`, else the active profile of the
  machine. `scripts/launch_main.py` and `scripts/bench_r22.py` set `MODAL_PROFILE` from `configs/budget.yaml
  modal.profile` (`ngobinhminh2322006`, D72). `modal profile list` today: nine saved profiles, the active one is
  `ngobinhminh2322006`; two fail authentication, among them the old `vnsoc`. The command example in the runner's
  docstring still says `MODAL_PROFILE=vnsoc`.
- Installed client: `modal` 1.6.2 in `.venv` (Python 3.12.6).

---

## 2. Measured cost (task b)

### 2.1 Ledger, by job type and model

All rows are ledger estimates. "Work" counts chunk rows only; "all" adds start and idle rows.

| Job type | Model | Requests | Wall s | s per request | USD work | USD all | USD per request (work) | USD per 1,000 (work) | USD per 1,000 (all) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Main study T5.2, A10G | qwen3_8b | 26,120 | 18,158.3 | 0.695 | 7.4906 | 7.5928 | 0.000287 | 0.287 | 0.291 |
| Main study T5.2, A10G | sailor2_8b | 26,120 | 35,779.3 | 1.370 | 14.7588 | 14.8691 | 0.000565 | 0.565 | 0.569 |
| Main study T5.2, A10G | vistral_7b | 26,120 | 14,607.7 | 0.559 | 6.0258 | 6.1290 | 0.000231 | 0.231 | 0.235 |
| Main study T5.2, A10G | all three | 78,360 | 68,545.3 | 0.875 | 28.2752 | 28.5909 | 0.000361 | 0.361 | 0.365 |
| Positive control T5.2-PC, A10G (short prompts, 242 each) | qwen3_8b | 242 | 201.7 | 0.833 | 0.0832 | 0.1861 | 0.000344 | 0.344 | 0.769 |
| Positive control T5.2-PC, A10G | sailor2_8b | 242 | 294.3 | 1.216 | 0.1214 | 0.2242 | 0.000502 | 0.502 | 0.926 |
| Positive control T5.2-PC, A10G | vistral_7b | 242 | 138.0 | 0.570 | 0.0569 | 0.1592 | 0.000235 | 0.235 | 0.658 |
| Benchmark 18 Nov, A10G sequential (5 cells × 30) | qwen3_8b / sailor2_8b / vistral_7b | 150 each | 251.0 / 304.4 / 152.8 | 1.67 / 2.03 / 1.02 | 0.1036 / 0.1256 / 0.0630 | no start or idle rows | | 0.691 / 0.837 / 0.420 | |
| Benchmark 18 Nov, L4 sequential (5 cells × 30) | qwen3_8b / sailor2_8b / vistral_7b | 150 each | 383.0 / 366.7 / 230.0 | 2.55 / 2.44 / 1.53 | 0.1149 / 0.1100 / 0.0690 | no start or idle rows | | 0.766 / 0.733 / 0.460 | |
| Workspace smoke D72, A10G (10 requests, weights pulled into the new Volume) | each model | 10 each | 80.1 / 79.0 / 50.9 | | 0.033 / 0.033 / 0.021 | 0.165 / 0.164 / 0.139 | | | 16.5 / 16.4 / 13.9 |
| Equivalence check D60, L4 (bill) | qwen3_8b | 234 | 462.1 | 1.975 | 0.137 | 0.137 | 0.000585 | 0.585 | 0.585 |

Seconds per request across the 53 chunks of each main job (minimum, median, maximum): qwen3_8b 0.56, 0.63, 1.27;
sailor2_8b 0.84, 1.46, 2.11; vistral_7b 0.32, 0.58, 1.13. Cell means of the Addendum 4 benchmark on the A10G, model
load excluded (A1, A2, A2 sample, A3, MCQ): qwen3_8b 0.41, 1.37, 1.47, 0.77, 1.76; sailor2_8b 0.83, 2.08, 1.94,
0.75, 0.97; vistral_7b 0.22, 1.17, 1.16, 0.51, 0.19.

Fixed cost of one job on the A10G, ledger convention: start about 9 s with weights in the Volume (0.004 USD;
45 to 90 s and 0.02 to 0.04 USD when weights had to be pulled), idle row 0.099 USD, and a model load of about 85 to
100 s inside the first chunk (inferred from the positive-control jobs against the benchmark cell means, about
0.04 USD). In all about 0.14 USD per job, which is why 242 requests cost 0.66 to 0.93 USD per 1,000 and 26,120 cost
0.23 to 0.57.

### 2.2 Cumulative estimate and headroom

| Quantity | Value |
| --- | --- |
| Ledger rows | 218 (186 work, 17 start, 15 idle) |
| Requests | 81,470 |
| Wall time | 20.52 h work + 0.12 h start + 1.00 h idle = 21.64 h |
| Ledger total | 31.8962 USD (work 30.2384, start 0.1728, idle 1.4850) |
| By month | October 0.137, November 2.1319, December 29.6273 |
| Cap (`configs/budget.yaml modal.cap_usd`) | 38 |
| **Headroom** | **6.1038 USD** |

### 2.3 Ledger against the bill (new measurement, read-only)

December bill of the workspace, app `vnsoc-ollama`: **28.4095 USD** (A10G 19.8059, CPU 7.2954, memory 1.3031,
egress 0.0051). Ledger for the same days: 29.6273 USD. The ledger is 4.3% above the bill.

| Finding | Evidence |
| --- | --- |
| The A10G is billed at 0.99 USD per hour, not 1.10 | Hours with one busy container (8 Dec 16:00 and 17:00 UTC, 9 Dec 13:00 UTC): A10G 0.99 each; hours with three: 2.97. The pricing page today shows "A10 $0.000275 / sec" |
| CPU and memory add 0.46 USD per busy container-hour (CPU 0.394, memory 0.070), that is 47% of the GPU price, not 35% | Same hours. At the list prices this is about 8.4 physical cores and 8.7 GiB; Modal bills the higher of request and use |
| A busy A10G container costs 1.45 USD per hour; the December average is 1.42 | 1.4536 and 1.4547 in the two full hours; 28.4095 USD over 20.01 billed GPU hours (19.8059 / 0.99) |
| The ledger's time accounting is accurate; its rate (1.485 USD per hour) is 2 to 5% high | Ledger wall hours in December, start and idle rows included: 19.95 h, against 20.01 h billed |
| An interrupted client costs money the ledger does not see | UTC day 8 December (the session that ended when the laptop slept at 01:53 on 9 December): bill 5.23, ledger 4.80, so 0.43 USD (9%) unrecorded. The other two days the ledger was above the bill by 6.6% and 11.8% |

Bill-based cost of the December work: 28.4095 USD for 79,116 requests, 0.359 USD per 1,000.

### 2.4 Free credit

- Workspace bill, 1 to 23 December: 29.1097 USD (this project 28.4095; three other apps of the author 0.7002; last
  charge 20 December). Of the 30 USD monthly free credit (the amount the pricing page gives for the Starter plan;
  the plan of this workspace was not checked), **0.89 USD is left**, for every app of the workspace. Anything above
  it before 1 January is paid by the author.
- Credit renews on 1 January 2027 (30 USD, again shared with the author's other apps).
- Volume storage is not a cost: the pricing page gives 0.09 USD per GiB per month with 1 TiB per month free, and the
  December report has no storage line.

---

## 3. Running something new without editing registered files (task c)

### 3.1 Generation experiment: use the registered runner unchanged

The runner reads any request file with rows `{request_id, model_key, sampling{temperature, max_tokens, seed, top_p},
num_ctx, stage, messages | prompt_hash}` (messages are resolved from a sibling `prompts.jsonl`). The positive control
(Addendum 4 section 17.2) and the Claude named-document cell (Addendum 6 section 5.6) were both added after the first
registration in exactly this way. So a new generation experiment on the three pinned models needs:

1. **A request builder (new module, local Python only)** that writes `data/runs/<exp>/requests/{requests,prompts,
   index}.jsonl` and `plan.json`, in a seeded queue order, grouped by context window as `plan.build_main` does (a
   change of `num_ctx` makes Ollama reload the model).
2. **Registration of those four files** under `runs:` in `configs/registered_inputs.yaml`, recorded in a new addendum
   and in `docs/DECISIONS.md` before the run. That is the registry's own stated procedure, not an edit of a
   registered input. The addendum should also record the hashes of `scripts/modal_ollama.py` (`6ec4a554…`) and
   `src/vnsoc/run/engine.py` (`c94639ad…`), and the git commit, with a clean tree required at launch.
3. **`"stage": "main"` in the requests.** The runner then applies every main-stage guard by itself: A10G only, one
   request in flight, no `--accept-manifest`, `--max-usd` required, request file equal to the registered hashes.
   Outputs go to a new folder (`data/runs/<exp>/raw/`), so no main-study collection step picks them up.
4. **A thin launcher (new file, modelled on `scripts/launch_main.py`)** that checks the registry, sets
   `MODAL_PROFILE` from `configs/budget.yaml`, removes `VNSOC_MODAL_GPU`, refuses when ledger + sum of per-job limits
   exceeds the cap, and starts one `modal run` per model with a fresh job name (`X1-<model>`), `--max-usd`, a
   realistic `--sec-per-request` and `--chunk 200` (a smaller chunk bounds what an interrupted client can lose).

Command form (not run; `--dry-run` starts no container and prints counts, pins and the estimate):

```
MODAL_PROFILE=ngobinhminh2322006 PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/modal.exe run scripts/modal_ollama.py \
  --requests data/runs/<exp>/requests/requests.jsonl --model-key qwen3_8b --out data/runs/<exp>/raw/qwen3_8b.jsonl \
  --job X1-qwen3_8b --max-usd <limit> --sec-per-request <s> --chunk 200 [--dry-run]
```

Design constraints that follow from the hardware record, to be respected by whoever designs the experiment:

- Outputs of sailor2_8b and vistral_7b differed between containers (52.0% and 80.7% of texts identical, labels 97.2%
  and 97.9%, Addendum 4 section 5). A new cell must therefore be compared with a control cell run **in the same
  job**, not with the stored main-study answers of the same prompt.
- The host driver was 610.57.04 in November and 620.70.06 in December; Modal's CUDA page today names 620.70.10. The
  runner records it per container.
- Only models with a pin in `local_engine.pins` can be served. The extension models are pinned for Ollama 0.40.21 in
  `configs/extension.yaml`, which the Modal image (0.40.16) does not serve; they belong to the Kaggle route.

When a new Modal file is needed for generation (for example to add `top_logprobs`, which `chat_body` does not send):
build the body with `engine.chat_body(...)` and add the field in the new file; do not change `engine.py`. Whether
`top_logprobs` leaves the generated text unchanged is unverified (on 18 November `logprobs: true` was shown not to
change 30 of 30 qwen3_8b outputs).

### 3.2 Candidate scoring: what the pinned Ollama can and cannot do

| Question | Answer | Status |
| --- | --- | --- |
| Does Ollama 0.40.16 in the image return per-token log-probabilities of generated tokens? | Yes, 30 of 30 requests, same outputs and speed | measured in this project, 18 November (LOG, job R2-r2-logprobs) |
| Is there a request field for alternatives? | `top_logprobs` (integer), "Number of most likely tokens to return at each token position when logprobs are enabled" | documented (docs.ollama.com/api/chat, openapi.yaml); never used in this repository |
| Maximum of `top_logprobs` | 20 ("top_logprobs must be between 0 and 20") | read in `server/routes.go` on the main branch; not verified for 0.40.16 |
| Is there an endpoint that scores a supplied continuation, echoes prompt log-probabilities, or tokenizes? | No such path in the OpenAPI document (paths listed: generate, chat, embed, tags, ps, show, create, blobs, copy, pull, push, delete, version, and the `/v1` routes) | documented absence |
| Can a partial assistant message be continued (prefill)? | The three registered templates leave a trailing assistant message open: qwen3:8b and sailor2:8b by `{{ if not $last }}<\|im_end\|>`, vistral through the legacy `.Response` path of `template/template.go` | templates read today from the registry (layers `ae370d88…`, `4b01fbe3…`) and from `configs/ollama/vistral-7b-chat-vnsoc.json`; server behaviour on 0.40.16 unverified; not described in the API documentation |

So the pinned engine cannot return the exact log-probability of a forced continuation in one call. Two routes remain.

**Route S1: stepwise forced decoding through Ollama (same image, same engine).** For each candidate string, send the
original messages plus an assistant message holding the candidate prefix, with `num_predict: 1`, `logprobs: true`,
`top_logprobs: 20`, temperature 0, and read the log-probability of the next candidate token among the 20
alternatives; repeat per token. Limits:

- censored: a candidate token outside the top 20 gets a bound, not a value, and low-probability candidates (the
  decoy) are where this bites;
- no control of tokenization (no tokenize endpoint), so the next token has to be matched by string against the
  returned alternatives;
- the full next-token distribution is not available, so the probability that a number ends (rather than continues
  with another digit) cannot be computed exactly;
- for qwen3:8b the prefill context is not the generation context: with `think: false` the template writes
  `<think>\n\n</think>\n\n` only when the last message is not an assistant message, so the prefill has to supply it
  (assistant `thinking` and `content` fields); whether the result is token-identical is unverified;
- one HTTP call per scored token.

S1 is suitable as a same-engine cross-check on a subset, not as the primary measurement.

**Route S2: exact scoring with llama.cpp in a new image (recommended).** The weights are already in the Volume as
plain GGUF blobs (`/root/.ollama/models/blobs/sha256-<weights pin>`), so nothing is downloaded and no Hugging Face
token is needed.

| Choice | Specification | Source |
| --- | --- | --- |
| Library | `llama-cpp-python`, in-process: `Llama(model_path=<blob>, n_gpu_layers=-1, n_ctx=<window>, logits_all=True, seed=0, n_threads=2, verbose=False)`; `tokenize(text: bytes, add_bos, special)`, `eval(tokens)`, the `scores` array of logits, `Llama.logits_to_logprobs` | API reference: `logits_all` "Return logits for all tokens, not just the last token. Must be True for completion to return logprobs." |
| CUDA wheel | `pip_install("llama-cpp-python==<pin>", extra_index_url="https://abetlen.github.io/llama-cpp-python/whl/cu124")`; wheels exist for CUDA 11.8, 12.1 to 12.5, 13.0, 13.2 and Python 3.10 to 3.12 | package documentation; `extra_index_url` is a parameter of `Image.pip_install` in modal 1.6.2 (checked locally) |
| Base image | `modal.Image.from_registry("nvidia/cuda:<12.x>-runtime-ubuntu22.04", add_python="3.12").entrypoint([])`, because `libcudart` "is not installed by default on Modal" | Modal CUDA guide; the exact tag is to be confirmed at build time (unverified) |
| Volume | `modal.Volume.from_name("vnsoc-ollama-models").with_mount_options(read_only=True)` | Modal Volumes guide; method present in modal 1.6.2 |
| Resources | `gpu="A10G"`, `cpu=2.0`, `memory=16384`, `scaledown_window=60`, `timeout=30*60` | `scaledown_window` "defaults to 60 seconds and can be set anywhere between two seconds and sixty minutes" |
| Alternative engine | `llama-server` from the official image (`ghcr.io/ggml-org/llama.cpp:server-…`, binary `/app/llama-server`, `add_python="3.12"`, `.entrypoint([])`): `/tokenize`, `/apply-template`, `/completion` with a token-array prompt, `n_predict`, `n_probs`, `cache_prompt` | llama.cpp server README; Modal example. No maximum of `n_probs` is stated, so exact scoring of rare tokens is unverified; the tag to pin is unverified |

Scoring procedure for one request `{request_id, model_key, messages, num_ctx, candidates: [{cand_id, forms: [...]}]}`:

1. At container start: compute the SHA-256 of the blob and refuse if it differs from the pin; record the library
   version, the wheel hash, `general.architecture` of the GGUF, the `nvidia-smi` line and the container id.
2. Render the prompt string with a small pure function per model, written from the registered templates
   (single user message, as in all 12,030 registered main prompts). Facts to carry over: qwen3:8b appends
   ` /no_think` to the user turn and opens the answer with an empty think block; sailor2:8b has a default system
   layer in its tag (364 bytes, `25e2f939…`) that Ollama is expected to prepend when the request has no system
   message (expected from the Ollama source, unverified on 0.40.16); vistral uses `[INST] … [/INST]`.
3. `P = tokenize(prompt)`; for each surface form `f`: `T = tokenize(prompt + f)`; require `T[:len(P)] == P`, else
   flag the row; `reset()`, `eval(T)`; sum the log-softmax of `scores` over the positions of `f`. The full
   distribution at the position after `f` is available for an end-of-number term if the analysis plan asks for one.
4. Output row (new kind, not a RunRecord): `request_id, model_key, cand_id, form, tokens [[piece, logprob]],
   sum_logprob, n_prompt_tokens, flags, engine, container, seconds`.

**Equivalence gate before any scoring result is used** (S2 is a different engine from the one that produced the
answers; the gate is what allows the sentence "the same registered weights"). On requests of grader-validation
atoms, which are outside every analysis: (i) the number of prompt tokens equals the stored `tokens_in`; (ii) the
most probable first token equals the first generated token stored by the Ollama run; (iii) its log-probability
agrees with the stored `token_logprobs` value within a tolerance fixed in advance. Thresholds and the consequence of
failure (report S2 as a separate engine, or fall back to S1) belong in the filed plan. Loading the qwen3 blob with
the chosen `llama-cpp-python` version is itself unverified until the smoke test.

### 3.3 Skeleton of the new scoring file (not run)

```python
# scripts/modal_score.py: NEW file; nothing in scripts/modal_ollama.py or src/vnsoc/run/engine.py changes
import modal
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
GPU = "A10G"                                     # fixed; no environment override
image = (modal.Image.from_registry("nvidia/cuda:<tag>", add_python="3.12").entrypoint([])
         .pip_install("llama-cpp-python==<pin>",
                      extra_index_url="https://abetlen.github.io/llama-cpp-python/whl/cu124")
         .pip_install("numpy==<pin>", "pyyaml==<pin>")
         .add_local_python_source("vnsoc"))
vol = modal.Volume.from_name("vnsoc-ollama-models")          # must already hold the blobs: no create_if_missing
app = modal.App("vnsoc-score", image=image)                  # own app name: the bill separates it from vnsoc-ollama

@app.cls(gpu=GPU, cpu=2.0, memory=16384, timeout=30 * 60, scaledown_window=60,
         volumes={"/root/.ollama": vol.with_mount_options(read_only=True)})
class Scorer:
    spec: str = modal.parameter()                # same JSON shape as the registered runner's spec
    @modal.enter()
    def load(self): ...                          # sha256(blob) == pin["weights"], then Llama(..., logits_all=True)
    @modal.method()
    def describe(self) -> dict: ...
    @modal.method()
    def score_chunk(self, reqs: list[dict]) -> dict: ...

@app.local_entrypoint()
def main(requests: str, model_key: str, out: str, job: str, max_usd: float, dry_run: bool = False): ...
```

For route S1 the same file would instead restate the six-line image recipe of the registered runner verbatim, with a
unit test that the two expressions are identical. Modal decides on a rebuild from the image definition ("Modal uses
the definition of an Image to determine whether it needs to be rebuilt"), and the run-time checks of version and
weights are the real guarantee. Importing `scripts/modal_ollama.py` inside the container is not recommended: the
module is not shipped to the container and creates a second `modal.App` on import. `app.include(...)` of the
registered app would reuse its `Server` class as is; it exists in modal 1.6.2 but its behaviour here is untested.

### 3.4 Writing to the same ledger

- In the **local entrypoint only**, load the registered runner by path (as `tests/test_runners.py` line 237 does)
  and call its `ledger_add`, `ledger_total`, `job_total`, `cap_usd` and `_spec`. One definition of the columns, one
  cap, one sum.
- Row types as in section 1.3: one `start`, one row per chunk, `#fail` rows, one `idle` row equal to the class's
  `scaledown_window`. Job names with a new prefix (`X1-gen-<model>`, `X2-score-<model>`); the `note` carries the
  request file name and the engine label.
- Rate: keep the registered A10G convention (1.10 × 1.35 = 1.485 USD per hour). It is 2 to 5% above the bill, so the
  cap stays conservative and old and new rows stay comparable. For any other GPU do not use the runner's table: for
  a T4 it gives 0.80 USD per hour, while list price plus the CPU and memory measured on the A10G gives about 1.00.
- Stricter than the registered runner for non-main stages: always require `--max-usd`; refuse `parallel > 1` and any
  GPU override; refuse a request file whose hash is not in the experiment's registry; chunks of at most 200.
- After every job, reconcile with `modal billing report --for today --show-resources` (the app name separates the
  scoring app) and write hours and cost to `docs/LOG.md`, as the project rules require.

### 3.5 Smoke tests (grader-validation atoms only; not study data)

| Test | What it settles | Ledger cost |
| --- | --- | --- |
| S2 load and equivalence gate, 30 requests per model | Does the blob load; do token counts, first tokens and log-probabilities match the stored Ollama values | about 0.15 USD per model, 0.45 for three |
| S1 on one model, 10 requests | Does 0.40.16 return `top_logprobs`; does prefill continue; does qwen3 reproduce its stored first-token log-probability | about 0.15 USD |
| Registered runner `--check-only`, one model | Is the `A10G` name still accepted; is the image served from cache with 0.40.16 | about 0.10 USD (start + idle row); also covered by the first chunk of a real job |

Allow 0.6 USD in all. Whether image builds are billed is unverified.

---

## 4. Recommendation and cost table (task d)

### 4.1 Now (23 to 31 December)

- Spend nothing on production runs: 0.89 USD of free credit is left for the whole workspace.
- Do the free work: request builder, launcher, scoring file, tests, `--dry-run`, and the OSF addendum if the
  experiment is to be confirmatory (it must be filed before the run; a day).
- Optional, only if the author wants the engineering risk removed before the new year: the S2 smoke on one model
  (about 0.15 USD, inside the remaining credit provided no other app of the workspace runs).

### 4.2 From 1 January 2027

- Credit is 30 USD again; the limit is the project cap: 6.10 USD of headroom. Suggested split: smoke 0.6, experiment
  at most 4.5, reserve 1.0 for retries and interruptions. Only the author can change the cap, through a human gate.
- Use Modal for what only Modal provides: the three main-study models on the registered engine and the registered
  GPU type (generation cells with their in-job control, and candidate scoring of the same weights).
- Use Kaggle (free T4) for everything else: extension-type models, anything exploratory or large, and work where
  comparability with the main-study hardware is not claimed. A change of GPU type moved 4 to 5% of labels between
  the L4 and the A10G (Addendum 4 section 5), so main-model answers from a T4 are not interchangeable with A10G
  answers.
- Run each model as its own short job (0.2 to 2.4 A10G hours in the table below) from a machine that stays awake.

### 4.3 Cost of 500, 2,000 and 10,000 requests

A10G columns use measured seconds per request. Each job includes 349 s of fixed time (start 9 s, load 100 s, idle
240 s). "Ledger" = 1.485 USD per hour, the figure that counts against the cap; "bill" = 1.454 USD per busy hour as
measured. **T4 was never measured for these models on Modal**: the two T4 columns are scenarios (2 and 3 times the
A10G seconds) at 1.00 USD per hour (list price 0.54 plus CPU and memory as measured on the A10G); the runner's own
T4 rate would show 21% less.

Short questions without a passage (A0, A1, cue cells; benchmark A1 cell, at most 128 new tokens):

| Model | Requests | A10G hours | A10G USD, ledger | A10G USD, bill | T4 USD if 2× slower | T4 USD if 3× slower |
| --- | --- | --- | --- | --- | --- | --- |
| qwen3_8b (0.41 s) | 500 | 0.15 | 0.23 | 0.22 | 0.21 | 0.27 |
| qwen3_8b | 2,000 | 0.32 | 0.48 | 0.47 | 0.55 | 0.78 |
| qwen3_8b | 10,000 | 1.24 | 1.84 | 1.80 | 2.38 | 3.53 |
| sailor2_8b (0.83 s) | 500 | 0.21 | 0.32 | 0.31 | 0.33 | 0.44 |
| sailor2_8b | 2,000 | 0.56 | 0.83 | 0.81 | 1.02 | 1.49 |
| sailor2_8b | 10,000 | 2.40 | 3.57 | 3.49 | 4.73 | 7.04 |
| vistral_7b (0.22 s) | 500 | 0.13 | 0.19 | 0.19 | 0.16 | 0.19 |
| vistral_7b | 2,000 | 0.22 | 0.33 | 0.32 | 0.34 | 0.47 |
| vistral_7b | 10,000 | 0.71 | 1.05 | 1.03 | 1.32 | 1.94 |
| **all three** | 500 each | | **0.73** | 0.72 | 0.70 | 0.90 |
| **all three** | 2,000 each | | **1.64** | 1.60 | 1.92 | 2.74 |
| **all three** | 10,000 each | | **6.45** | 6.32 | 8.44 | 12.51 |

Main-study mix (A0 to A3 with retrieved passages and the A2 samples; seconds from the T5.2 jobs, loads included):

| Model | Requests | A10G hours | A10G USD, ledger | A10G USD, bill | T4 USD if 2× slower | T4 USD if 3× slower |
| --- | --- | --- | --- | --- | --- | --- |
| qwen3_8b (0.695 s) | 500 / 2,000 / 10,000 | 0.19 / 0.48 / 2.03 | 0.29 / 0.72 / 3.01 | 0.28 / 0.70 / 2.95 | 0.29 / 0.87 / 3.97 | 0.39 / 1.26 / 5.91 |
| sailor2_8b (1.370 s) | 500 / 2,000 / 10,000 | 0.29 / 0.86 / 3.90 | 0.43 / 1.27 / 5.80 | 0.42 / 1.25 / 5.67 | 0.48 / 1.63 / 7.74 | 0.67 / 2.39 / 11.56 |
| vistral_7b (0.559 s) | 500 / 2,000 / 10,000 | 0.17 / 0.41 / 1.65 | 0.26 / 0.61 / 2.45 | 0.25 / 0.59 / 2.40 | 0.25 / 0.72 / 3.22 | 0.33 / 1.03 / 4.77 |
| **all three** | 500 / 2,000 / 10,000 each | | **0.97 / 2.60 / 11.26** | 0.95 / 2.54 / 11.02 | 1.02 / 3.22 / 14.93 | 1.39 / 4.68 / 22.25 |

Long prompts only (A2, window 8,192; 1.37, 2.08 and 1.17 s): all three models cost 1.38, 4.24 and 19.49 USD (ledger)
for 500, 2,000 and 10,000 requests each.

Reading the tables against the money:

- 10,000 short requests on each of the three models (6.45 USD) do not fit under the headroom; 2,000 each (1.64) fit
  three times over. With 4.5 USD: about 6,700 short requests per model, 3,700 at the main-study mix, or 2,100 long
  ones.
- Scoring requests are not measured. One scoring pass evaluates the prompt and a few candidate tokens and generates
  nothing, so the short-question row is an upper bound per (prompt, candidate) pair; the smoke test gives the number.
- T4 on Modal is cheaper per request only if the T4 is less than 1.45 times slower than the A10G (at 1.00 USD per
  hour) or 1.86 times (at the runner's 0.80). The L4, a newer card, was 1.44 to 1.95 times slower.
- A reported, not ledgered, data point: the co-author's seven extension models on Modal `T4:2` cost about 22 USD of
  his own credit for 8,470 requests (D106), with models of 9 to 27 billion parameters.

---

## 5. Risks and open items

| Item | Why it matters | What settles it |
| --- | --- | --- |
| `A10G` is absent from Modal's current GPU list (`A10` is listed) | The registered GPU name is hard-coded in `configs/models.yaml` and in the runner's price table; it was accepted on 9 December | `--check-only` or the first chunk; if refused, a config change needs an addendum |
| Image rebuild | The Ollama install script and two pip packages are not content-pinned | The run-time version and weights checks stop a mismatched engine; a failed start costs about 0.10 USD |
| Laptop sleep or network loss | 0.43 USD went unrecorded on 8 December; `modal run` stops the app when the client disconnects, so `--detach` does not rescue rows held by the local process | Small chunks, short jobs, a machine that stays awake, reconciliation with the bill |
| CPU is a quarter of the bill | About 8.4 physical cores are billed while Ollama generates | Leave as is for generation (comparability); the scoring image sets `cpu=2.0` and `n_threads=2` |
| Other apps on the workspace | The free credit is shared | The author keeps other apps off the workspace during the run, as in December |
| S2 is another engine | A reviewer can ask whether llama.cpp scores what Ollama served | The equivalence gate of section 3.2, with thresholds fixed in the filed plan |
| Prompt rendering by hand | One wrong newline changes every score | Token-count and first-token checks against stored records |
| Registry state | The two library manifests fetched today hash to the pins (`500a1f06…`, `f08f378f…`) | Already checked; the runner checks again at start |

Unverified statements in this file, collected: `top_logprobs` and prefill on Ollama 0.40.16; default-system
prepending for sailor2 on 0.40.16; the `nvidia/cuda` and `llama.cpp:server` tags to pin; the `llama-cpp-python`
version and whether it loads the qwen3 blob; whether `echo=True` returns prompt log-probabilities in its high-level
call; the maximum of `n_probs` in `llama-server`; T4 speed and T4 CPU and memory use on Modal; billing of image
builds; `app.include` with the registered app.

---

## 6. Commands run for this file

```
MODAL_PROFILE=ngobinhminh2322006 .venv/Scripts/modal.exe profile list
MODAL_PROFILE=ngobinhminh2322006 .venv/Scripts/modal.exe billing report --for "this month" --show-resources --json
MODAL_PROFILE=ngobinhminh2322006 .venv/Scripts/modal.exe billing report --start 2026-12-07 --end 2026-12-11 --resolution h --show-resources --json
curl https://registry.ollama.ai/v2/library/{qwen3,sailor2}/manifests/8b        (859 and 854 bytes)
curl https://registry.ollama.ai/v2/library/{qwen3,sailor2}/blobs/sha256:<template | system | params | config>
sha256sum scripts/modal_ollama.py extension/run_extension.py src/vnsoc/run/engine.py
```

Outputs were kept in the session's scratch folder only. Ledger arithmetic was done with a throwaway script on
`state/modal_ledger.csv`; schema counts of the registered request files were read (roles, stages, windows), no
output file.

## 7. Sources (read 23 December 2026)

- Modal pricing (T4 $0.000150, L4 $0.000206, A10 $0.000275 per second; CPU $0.0000131 per core-second; memory
  $0.00000222 per GiB-second; Starter "$30 of compute … per month"; Volumes $0.09 per GiB-month, 1 TiB free):
  https://modal.com/pricing
- Modal GPU types (`T4`, `L4`, `A10`, `L40S`, `A100`, …; fallback lists): https://modal.com/docs/guide/gpu
- Modal images (layer cache, `force_build`, `add_local_*` added at container start):
  https://modal.com/docs/guide/images
- Modal registry images (`from_registry`, `add_python`, entrypoint): https://modal.com/docs/guide/existing-images
- Modal CUDA guide (host driver, `libcudart` not installed, `nvidia/cuda` pattern): https://modal.com/docs/guide/cuda
- Modal Volumes (`with_mount_options(read_only=True)`, commits): https://modal.com/docs/guide/volumes
- Modal apps (ephemeral apps stop when the client exits or disconnects): https://modal.com/docs/guide/apps
- Modal resources (default request 0.125 core and 128 MiB; "charged based on whichever is higher: your request or
  actual usage"): https://modal.com/docs/guide/resources
- Modal scaledown window: https://modal.com/docs/guide/cold-start ; timeouts: https://modal.com/docs/guide/timeouts
- Modal example with the llama.cpp server image: https://modal.com/docs/examples/liquidai_embeddings_server
- Ollama chat API (`logprobs`, `top_logprobs`, response `logprobs`): https://docs.ollama.com/api/chat ; OpenAPI
  document with the list of paths: https://docs.ollama.com/openapi.yaml
- Ollama release that introduced log-probabilities (v0.12.11): https://github.com/ollama/ollama/releases/tag/v0.12.11
- Ollama source, main branch: `top_logprobs` range in
  https://raw.githubusercontent.com/ollama/ollama/main/server/routes.go ; template handling in
  https://raw.githubusercontent.com/ollama/ollama/main/template/template.go
- llama-cpp-python API reference (`logits_all`, `tokenize`, `eval`, `scores`, `logits_to_logprobs`):
  https://llama-cpp-python.readthedocs.io/en/latest/api-reference/ ; installation and CUDA wheels:
  https://llama-cpp-python.readthedocs.io/en/latest/
- llama.cpp server README (`/completion`, `n_probs`, `cache_prompt`, `/tokenize`, `/apply-template`):
  https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md (first 100,000 characters
  read; the OpenAI-compatible section was not reached)
