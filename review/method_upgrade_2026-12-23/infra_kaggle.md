# Kaggle route for a new experiment (design only; nothing was launched)

Date: 2026-12-23. Scope: how a NEW experiment (generation, candidate scoring, or both) can run on Kaggle T4 x2 from this laptop through the CLI, privately and resumably, without editing any hash-registered file. Written by an AI agent. No kernel was pushed, no dataset created, no model pulled, no Ollama started, nothing under `data/runs/extension/` opened, no statistic computed on `frame.parquet`.

How to read the status words: **verified** = read today in official documentation or source (URL given); **measured** = a number in a repository file or printed by a read-only command today; **unverified** = I could not confirm it; **estimate** = my inference, to be replaced by the smoke test in section 6.

Caution on quotations: web pages were read through a fetch tool that returns a summary of the page. Text in quotation marks is what that tool returned as the page's wording; check the URL before repeating any of it verbatim in a manuscript or addendum.

---

## 0. Five findings that change the plan

1. **The Ollama route has never run on Kaggle in this project.** The task brief calls it proven on "Kaggle-class T4". The record says otherwise: D106 (`docs/DECISIONS.md` line 313) states the seven large extension models ran on **Modal `T4:2`**, not Kaggle; T0.4 (Kaggle smoke) and T4.9/HG5.0 were dropped on 27/9 (`docs/LOG.md` lines 54 to 58); `kaggle kernels list --mine` today shows 8 kernels and 2 datasets, none of this project. What is proven: Ollama 0.40.21 + registered tags + `extension/run_extension.py` on 2 x Tesla T4 (Modal) and on the laptop. What is not proven: everything Kaggle-specific (install script inside a Kaggle container, outbound access to the Ollama registry, scratch disk size, behaviour on timeout). A smoke test is required before any plan is filed.
2. **Remaining quota is known, not unknown.** CLI 2.2.4 has a `quota` command. Output today: `GPU used 0.00h, remaining 30.00h, total 30.00h, refreshAt 2026-12-26T00:00:00` (TPU 20 h). **measured**
3. **Kaggle's GPU image is now Python 3.13 on Ubuntu 24.04**, built on a Colab runtime image dated 2026-10-27 (**verified**, `Dockerfile.tmpl`, URL in section 4). The CUDA version of that exact image is **unverified**; the current Colab GPU package list shows CUDA toolkit 13.0 with `nvcc` installed and `torch==2.14.1+cu130`. This matters for every route that installs a CUDA binary.
4. **Ollama (pinned versions 0.40.16 and 0.40.21) cannot score a forced continuation exactly.** Its API returns log-probabilities "of the output tokens" only, with at most 20 alternatives per position (**verified** in `api/types.go` at both tags). Exact candidate scoring needs a second engine reading the same GGUF blob.
5. **All three main-study models can be fetched without a Hugging Face token.** `qwen3:8b` and `sailor2:8b` are Ollama library tags; `hf.co/uonlp/Vistral-7B-Chat-gguf` is public and not gated (**verified** today through the Hugging Face API: `gated: false`), while the original `Viet-Mistral/Vistral-7B-Chat` is `gated: "manual"` (**verified**).

---

## 1. The existing route and what a new runner needs (task a)

### 1.1 What exists

| File | What it does | Hash-registered? |
|---|---|---|
| `extension/run_extension.py` | Runs one extension model against a local Ollama server: checks request file SHA-256, Ollama version, manifest and weights digests; refuses study requests until `prereg/addenda/addendum_6_filed.json` matches the addendum text; `--check` mode sends one general-knowledge prompt only; appends one JSON row per request; resumes; never prints an answer | Yes (Addendum 6 section 7; `configs/registered_inputs.yaml`). Do not edit. |
| `src/vnsoc/run/filing.py` | The OSF-deposit gate, hard-wired to Addendum 6 (`RECORD = "addendum_6_filed.json"`, glob `*addendum_6*.md`) | Yes. Do not edit. |
| `configs/extension.yaml` | 11 tags with manifest and weights SHA-256, Ollama 0.40.21, greedy sampling, penalties off, `num_ctx` 4096, `max_tokens` 512 | Yes. Do not edit. |
| `extension/kaggle_extension.ipynb` | Notebook for the Kaggle web UI: installs `zstd`, installs Ollama with `curl -fsSL https://ollama.com/install.sh \| OLLAMA_VERSION=0.40.21 sh`, `git clone --depth 1` of the public repository (branch tip, **not pinned to a commit**; prints the hash), starts `ollama serve` with `OLLAMA_MODELS=/tmp/ollama`, copies earlier outputs from `/kaggle/input/**`, runs the runner per model with `--pull` and `--max-minutes`, removes each tag after use, zips `out/` | No |
| `src/vnsoc/run/engine.py` | Builds the `/api/chat` body (`chat_body`: `stream false`, temperature, `num_predict`, seed, `num_ctx`, `top_p`, optional `think`, `logprobs: true`), reads token log-probabilities, resume helpers (`repair_tail`, `read_rows`, `pending`, `dedupe`), pin checks (`check_pins`, `weights_from_modelfile`, `manifest_info`), `file_sha256` | Not in `configs/registered_inputs.yaml`; imported by registered runners, so treat as read-only and import it |
| `src/vnsoc/run/kaggle_jobs.py` + `kaggle/runner_template.py` + `kaggle/specs/smoke.json` | Early vLLM route (AWQ weights from Hugging Face, one vLLM process per GPU). Renders `kaggle/jobs/<id>/run.py` + `kernel-metadata.json`, then `kaggle kernels push/status/output`. No trace of a run (T0.4 dropped; no `vnsoc-*` kernel in the account). Uses Hugging Face AWQ weights, not the registered GGUF, and needs `HF_TOKEN` for gated models | No. `push`, `status`, `fetch` are reusable; `render` is tied to the vLLM template. `username()` reads `~/.kaggle/kaggle.json` or `KAGGLE_USERNAME`; pass `"user"` in the spec instead |

Two facts about pins that a new runner must respect:
- Main-study tags are pinned to **Ollama 0.40.16** (`configs/models.yaml`, `local_engine`), extension tags to **0.40.21**. One kernel session installs one version, so the two model sets need separate sessions.
- `vistral-7b-chat-vnsoc` is created inside the container by `POST /api/create` from `configs/ollama/vistral-7b-chat-vnsoc.json` after pulling `hf.co/uonlp/Vistral-7B-Chat-gguf:Q4_0`. The manifest then differs from the laptop's (D65 item 7); the registered alternative is `manifest_alt` `4b59c7da…`. `engine.check_pins` does not know `manifest_alt`; the new runner must accept exactly the registered manifest or the registered alternative, check weights `d7a2da04…` and the template, and stop otherwise.

### 1.2 What a new runner file needs

New files only (names are proposals; none exists):

- `experiments/<exp>/run_<exp>.py`, the runner, importing `vnsoc.run.engine`.
- `experiments/<exp>/inputs/requests_v1.jsonl` and `SHA256SUMS`.
- `configs/<exp>.yaml`: models (tag, manifest, weights, `think`), Ollama version, sampling, penalties, `num_ctx`, queue seed; for scoring also the scoring engine and its exact version, the wheel index, the calibration tolerance and the token-boundary rule.
- A new gate module (for example `src/vnsoc/run/filing_<exp>.py`) with the logic of `filing.py` for the new plan; `filing.py` itself cannot be reused because it is hard-wired to Addendum 6 and registered.
- A separate hash list (`configs/registered_inputs_<exp>.yaml` or a table in the new addendum). Adding lines to `configs/registered_inputs.yaml` would make the pending extension analysis (`verify_registered("analysis")`) depend on the new files; a separate file avoids that coupling.
- `kaggle/<exp>_kernel.py`, the kernel entry script.

**Inputs.** `--model`, `--mode {generate,score}`, `--out`, `--url`, `--pull`, `--check`, `--limit`, `--max-minutes`. Request rows keep the proven shape (`question_id`, `atom_id`, `condition`, `language`, `format`, `messages`, `prompt_hash`, `sampling`, `num_ctx`). Scoring rows add an ordered candidate list with role-blind ids (`c0`…`cK`); the role map (MoH, foreign, decoy) stays in a separate file that the runner never reads.

**Guards** (each is a `STOP`, none is a warning):
1. Request file SHA-256 equals the registered value.
2. Ollama version, manifest and weights digest equal the pins (with the `manifest_alt` rule above).
3. No study request before the plan record exists and matches the plan text (OSF address for a confirmatory run; a frozen-plan record with commit hash for an exploratory one). `--check` works before that and sends only the fixed general-knowledge probe.
4. Hardware: every GPU reported by `nvidia-smi` is a Tesla T4; `/api/ps` shows `size_vram / size = 1` for the loaded tag. D63 suspected that a changing GPU/CPU layer split made laptop outputs differ between loads, and D65 measured that the GPU type changes greedy outputs (L4 against A10G: greedy labels equal in 111 of 116). Consequence for design: **all cells of a new comparison must be produced on the same GPU type**; new T4 outputs must not be paired with the A10G outputs of the main study without a bridging check written into the plan.
5. D104 built in: a row with no error and no `done_reason` counts as failed and is sent again (at most three tries in total). The extension needed a separate script for this.
6. A wall-clock budget (`--max-minutes`, default 600) ends the run cleanly with exit code 0. Whether Kaggle keeps `/kaggle/working` when a batch run times out or is cancelled is **unverified**; the comment in `kaggle/runner_template.py` ("a timeout still leaves partial output") is an untested assumption.
7. The runner never prints or logs an answer or a candidate score.
8. Scoring mode only: the GGUF path comes from the `FROM` line of `/api/show`; the file starts with the bytes `GGUF`; its SHA-256 equals the pinned weights digest; the scoring library version equals the pinned one; the calibration gate of section 2.3 passes. If it fails, stop and use the fallback named in the plan.
9. One writer per output file. Hieu's Modal run had two containers appending to one file (D106). On Kaggle each session has its own `/kaggle/working`, so the risk is in merging: merge by `request_id` with `engine.dedupe`, and never push a session while `kaggle kernels status` of the previous one says running.

**Outputs** (flat files in `/kaggle/working/out/`, nothing else in `/kaggle/working`):
- `<model>.<mode>.jsonl`: generation rows as in the extension (`request_id`, `outputs`, `tokens_in`, `tokens_out`, `prompt_hash`, `error`, `token_logprobs`, `done_reason`, `options`, `seconds`, `engine`); request `top_logprobs: 20` as well if the plan wants first-token alternatives. Scoring rows: one per (request, candidate) with candidate id, token ids, token strings, per-token log-probabilities, their sum, the SHA-256 of the rendered prompt, and a flag when tokenisation merged across the prompt/candidate boundary. Storing per-token values lets any pre-registered aggregate (sum, mean, first token) be computed later without a second run.
- `<model>.<mode>.stats.json` (sessions list, as now), `<model>.<mode>.sha256` when complete.
- `env.json`: GPU names and driver, Python, CUDA libraries found, Ollama version, scoring library version and wheel file name, git commit, kernel slug.
- Model blobs go to `/tmp/ollama` (`OLLAMA_MODELS`), never to `/kaggle/working`: that folder is saved as kernel output (20 GB) and `kaggle kernels output` downloads all of it; drive D: has about 1 GB free (**measured** today: 1003 MB).

**Resume.** At start copy `/kaggle/input/**/out/*.jsonl` and `*.stats.json` into `/kaggle/working/out/` when absent (as the notebook does), then `engine.repair_tail`, `engine.read_rows`, `engine.pending(max_attempts=3)`. Sessions are chained in one of two ways:
- (A) each session is a new private kernel `vnsoc-<exp>-s<k>` whose `kernel_sources` lists the earlier session kernels (`kernel_sources` is a documented metadata field; the mount path under `/kaggle/input/` is **unverified**, hence the recursive glob);
- (B) fetch outputs to the laptop, upload them as a new version of a private dataset `vnsoc-<exp>-state` (`kaggle datasets version`), mount it in the next session.
(A) needs no laptop round trip; (B) depends on nothing unverified. Use (A), keep (B) as the documented alternative, and fetch after every session in both cases.

**Two GPUs.** "If the model will entirely fit on any single GPU, Ollama will load the model on that GPU"; a larger one "will be spread across all the available GPUs" (**verified**, Ollama FAQ at tag v0.40.21). The three main models (4.1 to 5.2 GB) each fit one T4. Two servers, one per GPU (`CUDA_VISIBLE_DEVICES=0` with `OLLAMA_HOST=127.0.0.1:11434`, `CUDA_VISIBLE_DEVICES=1` with `:11435`), each serving one model with one request at a time, halve wall-clock time and keep the rule of D65 (sequential requests, one GPU type). This layout is untested.

### 1.3 How the kernel gets code and request files

| | Public repository at a pinned commit | Private Kaggle dataset |
|---|---|---|
| How | `git clone <repo> /tmp/repo && git -C /tmp/repo checkout <40-hex commit>` (a shallow fetch by hash would be faster; I did not check that GitHub allows it); kernel prints the commit and checks the request-file SHA-256 against a value written in the kernel script | `kaggle datasets create -p <folder> -r zip` (private by default; never pass `-u`); bundle = `git archive` of the pinned commit + request file + `SHA256SUMS`; kernel metadata lists it in `dataset_sources`; kernel checks the hashes |
| Proven | The clone step is in the notebook (unpinned there). Whether the Modal T4 sessions cloned the repository or mounted a local copy is not stated in the files I read | Not used in this project |
| Needs | A push to the public repository before the run; pushing is the author's decision (CLAUDE.md) | Upload, then wait for `kaggle datasets status`; the kernel mounts the latest version, so the hash check is mandatory |
| What becomes public | Runner, config and request file | Nothing |

What may be public: prompts built from the frozen questions without passages (the extension's `requests_v1.jsonl` is already tracked and public: 1,210 rows, mean 319 and at most 589 characters per prompt) and candidate values taken from `data/frozen/atoms_v1.jsonl` (tracked; values, citations and locations only). What may **not** be public: any request file whose prompts quote guideline passages (the A2 and A3 prompts; `data/interim/passages.jsonl`, `data/processed/rag/*` and `data/runs/**` are git-ignored for this reason), `data/processed/analysis_main*/` (raw outputs), every model output of the new experiment, and the role map of candidates if blinding of the scorer is wanted.

Recommendation: code from the public repository at a pinned commit; the request file from the repository when it contains no passage text, otherwise from a private dataset. The smoke test needs neither a push nor a dataset: its script is the kernel's own `code_file`, and it clones the public repository at commit `99b8035d4ec5fd282bb2e05d6b18f22b5470dfa8` (the local `origin/main` reference, dated 16 December; it contains `engine.py`, `configs/models.yaml` with the pins, the Vistral spec and the 20 rows of `data/kaggle_requests/smoke.jsonl`; checked with `git cat-file` today, not against GitHub itself).

---

## 2. Candidate scoring on a T4 with the same registered GGUF weights (task b)

Requirement: for a prompt P and a candidate string C, the sum over C's tokens of log p(token | P, earlier tokens of C), from the registered Q4_K_M or Q4_0 file.

| Route | Verdict | Evidence |
|---|---|---|
| **Ollama API, pinned versions** | **Does not work for exact scoring; works as a censored approximation** | `Logprobs`: "whether to return log probabilities of the output tokens". `TopLogprobs`: "Valid values are 0-20." `Raw` (generate only): "no formatting will be applied to the prompt". Same text at tags v0.40.16 and v0.40.21: https://raw.githubusercontent.com/ollama/ollama/v0.40.21/api/types.go and …/v0.40.16/api/types.go. The OpenAPI file at v0.40.21 lists no tokenize or detokenize path and describes `logprobs` as "for the generated tokens": https://raw.githubusercontent.com/ollama/ollama/v0.40.21/docs/openapi.yaml. `docs.ollama.com` did not resolve from this machine today, so the hosted pages were not read. |
| **llama-cpp-python, CUDA wheel** | **Works in principle; installation on today's Kaggle image and loading of the Ollama blob are uncertain until the smoke test** | Constructor `logits_all`: "Return logits for all tokens, not just the last token. Must be True for completion to return logprobs."; `tokenize(text, add_bos, special)`, `eval(tokens)`, static `logits_to_logprobs`, and `_scores` returning `self.scores[: self.n_tokens, :]`: https://llama-cpp-python.readthedocs.io/en/latest/api-reference/ . Wheels: `pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/<cuda-version>` with `cu118, cu121 … cu125, cu130, cu132`; "Python Version is 3.10, 3.11 or 3.12"; CUDA 13 wheels need "compute capability … 7.5 or newer" (T4 is 7.5); source build `CMAKE_ARGS="-DGGML_CUDA=on" pip install llama-cpp-python`: https://github.com/abetlen/llama-cpp-python . Newest wheel on the cu124 and cu130 indexes: `llama_cpp_python-0.3.37-py3-none-manylinux_2_35_x86_64.whl` (https://abetlen.github.io/llama-cpp-python/whl/cu130/llama-cpp-python/). |
| **llama.cpp server `/completion` with `n_probs`** | **Works as a step-wise approximation (top-N per forced step); no prompt-token scoring** | `n_probs`: "If greater than 0, the response also contains the probabilities of top N tokens for each generated token"; `prompt` accepts strings or token arrays; `cache_prompt`; `/tokenize` (`add_special`, `parse_special`, `with_pieces`), `/detokenize`, `/apply-template`. No option returns log-probabilities of prompt tokens and no upper bound of `n_probs` is documented: https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md . Prebuilt Linux CUDA binaries exist in build b13368: `llama-b13368-bin-ubuntu-cuda-12.8-x64.tar.gz`, `…-cuda-13.5-x64.tar.gz` and matching `cudart-…` archives: https://github.com/ggml-org/llama.cpp/releases . |
| **Transformers, bitsandbytes 4-bit** | **Runs, but does not meet the requirement** | NF4/FP4 is a different quantisation from Q4_K_M and Q4_0, so the weights are not the registered ones: https://huggingface.co/docs/transformers/quantization/bitsandbytes . `Viet-Mistral/Vistral-7B-Chat` is gated (`"manual"`, https://huggingface.co/api/models/Viet-Mistral/Vistral-7B-Chat), so it needs a token that only the author can attach in the web UI. |
| **Transformers, `gguf_file=`** | **Uncertain; not recommended** | Outside Qwen3.5 the "legacy loader … always dequantizes": https://huggingface.co/docs/transformers/gguf . The dequantised 7 to 8B model is a dense fp16 or fp32 model (about 15 GB or more), which does not fit one T4; whether the legacy loader accepts the Qwen3 architecture key is unverified. |

### 2.1 Primary: llama-cpp-python on the blob that Ollama pulled

Why: exact teacher-forced log-probabilities for every candidate token, one forward pass per candidate, same weights file with a hash check, no token needed.

Sketch (API names as documented; `scores` is the array behind the documented `_scores` property):

```python
from llama_cpp import Llama
llm = Llama(model_path=blob, n_gpu_layers=-1, n_ctx=4096, logits_all=True, seed=0, verbose=False)
P = llm.tokenize(prompt.encode("utf-8"), add_bos=ADD_BOS, special=True)
F = llm.tokenize((prompt + cand).encode("utf-8"), add_bos=ADD_BOS, special=True)
j = common_prefix_len(P, F)                 # boundary rule fixed in the plan
llm.reset(); llm.eval(F)
lp = Llama.logits_to_logprobs(llm.scores[j - 1:len(F) - 1])   # row i predicts token i + 1
per_token = [float(lp[t, F[j + t]]) for t in range(len(F) - j)]
```

Loading the blob: Ollama stores weights under `$OLLAMA_MODELS/blobs/sha256-<hex>`; `/api/show` returns a modelfile whose `FROM` line names that file, and `engine.weights_from_modelfile` already extracts the digest. For Vistral the same file can also be downloaded directly (public repository, file `ggml-vistral-7B-chat-q4_0.gguf`) and checked against `d7a2da04…`.

Uncertain points, each settled by the smoke test:
- **Install.** The wheels are tagged `py3-none`, so pip should accept them on Python 3.13, but the README names only 3.10 to 3.12. The wheel must match the CUDA runtime libraries present in the image (cu130 if the image has CUDA 13, otherwise a cu12x wheel plus the matching runtime). Fallbacks in order: a Python 3.12 virtual environment; a source build (`nvcc` is in the current Colab GPU package list; build time unknown); the prebuilt `llama-server`.
- **Blob compatibility.** That upstream llama.cpp loads the blobs Ollama pulls is expected for `qwen3:8b`, `sailor2:8b` and the Vistral file (a llama.cpp-made GGUF of January 2024) but not documented anywhere I found. For newer extension tags (Gemma 3, Qwen3.5, Ministral 3, MedGemma) it is **unverified**.
- **Same numbers as Ollama?** Unverified which inference engine Ollama 0.40.x uses for each tag (bundled llama.cpp or its own engine); the source file I looked for was not at the path I tried. Bit-identical logits are not expected even with the same engine (D66 item 1: two A10G containers gave identical text for 52.0% of sailor2 and 80.7% of vistral answers).
- **Memory.** With `logits_all=True` the library keeps a logits array of `n_ctx x n_vocab` float32 values as far as I remember its source (not re-read today); that would be about 2.5 GB of RAM for a 4096 window and a 152k vocabulary (arithmetic, not measured).

### 2.2 The prompt string must come from Ollama

Ollama renders chat messages with its own template (Go template in the tag's layers; for Vistral the registered `[INST] {{ .Prompt }} [/INST]`; for Qwen3 the `think: false` switch). The scoring engine must receive exactly that string. Both pinned versions carry an undocumented request field `_debug_render_only`: "a debug option that, when set to true, returns the rendered template instead of calling the model" (`api/types.go`, both tags; struct `DebugInfo` with `rendered_template`). The JSON key under which the response returns it is unverified. Using the GGUF's built-in chat template instead would silently change the prompt for Vistral and possibly Qwen3; do not.

### 2.3 Calibration gate (non-study prompts only, fixed before the run)

For each model, on the 20 general Vietnamese questions of `data/kaggle_requests/smoke.jsonl` (tracked, "not study items"): generate greedily through Ollama with `logprobs: true`; score the same output tokens through llama-cpp-python from the rendered prompt; require (i) the same first token at every position where Ollama's top-1 margin is clear and (ii) an absolute difference in per-token log-probability within a tolerance written in the plan before the run (the tolerance itself is a design choice for the author; I give none because no measurement exists). Report the observed differences whatever they are. A model that fails goes to the fallback, and the paper says so.

### 2.4 Fallback: Ollama raw mode, one forced step at a time, top 20

`POST /api/generate` with `raw: true`, `prompt` = rendered prompt + answer prefix + the candidate's earlier text, `options.num_predict: 1`, temperature 0, seed 0, `logprobs: true`, `top_logprobs: 20`. Each call gives the 20 most likely next tokens with text and bytes; the candidate's next piece is matched by bytes. If it is not among the 20, its log-probability is only bounded above by the 20th value and the step is recorded as censored.

- For: the registered engine, version and weights of the main study; nothing new to install; survives every failure mode of 2.1 (install, blob format, template, engine mismatch).
- Against: censored beyond rank 20; no tokeniser endpoint, so multi-token candidates need a walk over token strings; several small requests per candidate (cost unknown, see section 5); raw-mode equivalence with `/api/chat` must be checked first (same first token and log-probability on the smoke prompts).

`llama-server` is a second fallback only for the case "the wheel does not install": it shares upstream llama.cpp with 2.1, so it does not help when the blob or the numbers are the problem.

### 2.5 Choices the plan must fix before any scoring run (infrastructure side)

Answer prefix placed before the candidate; candidate surface form (number format, unit, language); whether a terminator is scored ("5" is a prefix of "50", so an unterminated score includes mass of longer numbers); the token-boundary rule; aggregate (sum of log-probabilities as primary, others as sensitivity); candidate order (role-blind, seeded); `ADD_BOS` per model; `n_ctx`; scoring library version and wheel hash; calibration tolerance; the fallback and when it applies. Scoring an extension model produces new outputs of that model: under rule 4 they must not be analysed before the single registered grading of the extension, so the first scoring experiment should use the three main-study models only, or seal extension outputs by hash.

---

## 3. Kaggle limits and CLI commands (task c)

| Limit | Value | Status and source |
|---|---|---|
| Session length | 12 h for CPU and GPU sessions, 9 h for TPU | Official page https://www.kaggle.com/docs/notebooks is rendered by JavaScript and returned no text to my fetch; wording seen only through a search-engine summary of that page. Treat as **unverified against the page** |
| Weekly GPU quota | 30.00 h total, 30.00 h remaining, refresh 2026-12-26T00:00:00 | **measured** today with `kaggle quota` |
| Saved disk | 20 GB in `/kaggle/working`; other scratch space is not saved | Same caveat as session length |
| Scratch disk size (`/tmp`) | unknown | **unverified**; the smoke test prints `df -h` |
| RAM, CPU cores | unknown | **unverified** (secondary sources only) |
| Internet | Off by default in kernel metadata (`enable_internet` defaults to false) | **verified**, https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels_metadata.md . Phone verification as a precondition is stated in `extension/README.md`; official text not read |
| Privacy | `is_private` defaults to true; datasets are private unless `-u` | **verified**, same page and `kaggle datasets create -h` |
| Accelerator | `NvidiaTeslaT4` is listed as GPU T4 x2, the default GPU | **verified**, https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md |
| Image | Python 3.13 (paths `python3.13` in the file); Colab runtime `release-colab-external-images_20261027-060057_RC00`; Ubuntu 24.04 inferred from a package comment and from the Colab 2026.10 runtime table | **verified** except the Ubuntu inference, https://github.com/Kaggle/docker-python/blob/main/Dockerfile.tmpl |
| CUDA in the image | Colab GPU list today: toolkit 13.0, `cuda-nvcc-13-0`, `torch==2.14.1+cu130`, glibc 2.39 | https://github.com/googlecolab/backend-info (`pip-freeze.gpu.txt`, `apt-list-gpu.txt`). That list may be newer than the image Kaggle pins: **unverified for Kaggle** |
| Simultaneous GPU sessions | unknown | **unverified**; design for one session at a time |
| Output kept after timeout or cancel | unknown | **unverified**; the runner ends itself |
| Quota charged per session-hour or per GPU-hour | unknown | **unverified**; read `kaggle quota` before and after the smoke test |

Commands (CLI 2.2.4 at `.venv/Scripts/kaggle.exe`; flags read from its own `-h` output today; 2.2.6 is available, and the online page mentions `--no-run`, which 2.2.4's help does not show):

```bash
K=".venv/Scripts/kaggle.exe"
$K quota                                              # remaining GPU hours, before
# optional private bundle
$K datasets init    -p kaggle/bundles/<exp>           # writes dataset-metadata.json to edit
$K datasets create  -p kaggle/bundles/<exp> -r zip    # private by default; never -u
$K datasets status  <user>/vnsoc-<exp>-bundle
$K datasets version -p kaggle/bundles/<exp> -r zip -m "commit <sha>"
# kernel folder: the script + kernel-metadata.json
$K kernels push   -p kaggle/jobs/<job> --accelerator NvidiaTeslaT4 -t 39600
$K kernels status <user>/vnsoc-<job>
$K kernels logs   <user>/vnsoc-<job>                  # -f follows the live log
$K kernels files  <user>/vnsoc-<job> --format json    # sizes before downloading
$K kernels output <user>/vnsoc-<job> -p <dest> --file-pattern '.*\.(jsonl|json|sha256)$'
$K kernels pull   <user>/vnsoc-<job> -m -p <tmp>      # read back metadata, confirm is_private
$K quota                                              # after: hours used go to docs/LOG.md (CLAUDE.md rule 8)
```

`kernel-metadata.json` (all fields documented on the metadata page):

```json
{"id": "<user>/vnsoc-<job>", "title": "vnsoc-<job>", "code_file": "run.py", "language": "python",
 "kernel_type": "script", "is_private": true, "enable_gpu": true, "enable_internet": true,
 "machine_shape": "NvidiaTeslaT4", "dataset_sources": [], "kernel_sources": [],
 "competition_sources": [], "model_sources": []}
```

`kaggle/jobs/*/` is already git-ignored. The project path contains spaces; quote it. `delete` commands exist for kernels and datasets and are not part of this design.

---

## 4. Version facts used above

| Item | Value | Source |
|---|---|---|
| Install a fixed Ollama version | `curl -fsSL https://ollama.com/install.sh \| OLLAMA_VERSION=<v> sh`; manual archive is `ollama-linux-amd64.tar.zst` | https://raw.githubusercontent.com/ollama/ollama/v0.40.21/docs/linux.mdx . The page does not say `zstd` is needed; the notebook installs it |
| Model folder | default `/usr/share/ollama/.ollama/models`; `OLLAMA_MODELS` changes it | https://raw.githubusercontent.com/ollama/ollama/v0.40.21/docs/faq.mdx |
| Default context | "4096 tokens", `num_ctx` per request | same |
| Ollama template rendering of a trailing assistant message | depends on the template; nothing in `template/template.go` special-cases it | https://raw.githubusercontent.com/ollama/ollama/v0.40.21/template/template.go . So assistant prefill through `/api/chat` is not a safe way to force a prefix; use `raw` |
| llama-cpp-python newest wheel | 0.3.37 | wheel index pages above |
| llama.cpp build with Linux CUDA binaries | b13368 | releases page above |
| Kaggle CLI | 2.2.4 installed, 2.2.6 latest | CLI banner today |

---

## 5. Throughput (task d)

No measurement on Kaggle exists. No T4 measurement exists for the three main-study models. What is on record, outside the blinded folder:

| Where | Engine | What | Number | Source |
|---|---|---|---|---|
| Modal 2 x T4 | Ollama 0.40.21 | one 128-token general prompt (`--check`) | tokens/s: qwen35_9b 35.8; ministral3_14b 24.8; gemma3_12b 21.9; phi4_14b 21.4; medgemma_27b 13.0; gemma3_27b 12.9; qwen35_27b 4.2 | `git show 0421a30:review/hieu/issue20/README.md` (branch `origin/hieu/…`, not on this branch) |
| Modal 2 x T4 | same | real runs of 1,210 requests | qwen35_27b about 9 s per request; phi4_14b about 15 s per request; the one-prompt estimate was wrong by about a factor of two in both directions | same file |
| Modal L4 | Ollama 0.40.16 | s per request, A1 short answers (mean output 30, 62, 22 tokens) | qwen3 0.69; sailor2 1.38; vistral 0.43. With a 2,400-token prompt (A2): 1.98; 3.08; 1.69 | `review/runs/throughput_modal_2026-11-18_trimmed.json`; D65 |
| Modal A10G | same | relative to L4 | 0.51 to 0.69 x the L4 time | D65 |
| Laptop RTX 4050 | Ollama 0.40.21 | 4B models | 52 tokens/s | `docs/HANDOFF.md` line 676 |
| Laptop RTX 4050 | Ollama 0.40.8 | qwen3:8b, 234 requests | 12.4 tokens/s (model larger than free VRAM) | `docs/LOG.md` line 131 |

**Estimates** (to be replaced by the smoke test):
- Generation, 7 to 8B Q4 model on one T4: about 25 to 40 tokens/s, anchored on the 9B measurement; with 20 to 60 output tokens that is about 1 to 3 s per request, so 1,210 requests take roughly 0.3 to 1.0 h per model plus about 10 min of install and pull. Three main models: plan 3.5 h in sequence, about 2 h with one model per GPU. A 512-token cap lengthens this for models that ramble (sailor2 hit the 128 cap in 4 and 5 of 30 A2 answers on L4).
- Candidate scoring with llama-cpp-python: one pass over a 150 to 400-token prompt plus a few candidate tokens. Prompt speed on T4 is not recorded anywhere; if it is near 1,000 tokens/s a pass costs 0.2 to 0.4 s, and 1,210 prompts x 8 candidates take about 0.5 to 1.1 h per model without reuse of the prompt cache. This is a guess with no measurement behind it.
- Ollama top-20 fallback: several one-token requests per candidate; a few hours per model is plausible; unknown.
- Against the quota: smoke 0.3 to 0.5 h, generation up to 3.5 h, scoring up to 3.5 h, about 7.5 h of the 30 h available this week, if quota is charged per session-hour.

---

## 6. Proposed smoke test (10 to 20 minutes, one private kernel, no study question)

Not launched. It needs the author's go-ahead because it uses GPU quota (about 0.3 h) and creates a private kernel. It sends only the fixed probe of `run_extension.py` and the 20 general questions of `data/kaggle_requests/smoke.jsonl`; outputs of those are not study data.

1. Print `nvidia-smi`, `python -V`, `nvcc --version`, `ldconfig -p | grep -E "cudart|cublas"`, `df -h /tmp /kaggle/working`, `free -g`, `nproc`.
2. `apt-get install zstd`; install Ollama 0.40.16 with the documented command; start one server per GPU; print `/api/version`.
3. Clone the public repository at the pinned commit; `pip install requests pyyaml`.
4. Pull `qwen3:8b`; check manifest and weights with `engine.check_pins`; record pull time, `/api/ps` VRAM share, blob size.
5. Generation: 20 smoke questions, greedy, `logprobs: true`, `top_logprobs: 20`; record tokens/s out (`eval_count / eval_duration`), tokens/s in (`prompt_eval_count / prompt_eval_duration`) and seconds per request.
6. Send one request with `_debug_render_only: true`; record the response keys and the SHA-256 of the rendered prompt.
7. Raw-mode check: `/api/generate` with `raw: true` and the rendered prompt, one token; compare token and log-probability with step 5.
8. `pip install llama-cpp-python==0.3.37` from the wheel index that matches the CUDA major version found in step 1; record wheel file name, import result and whether GPU offload is reported.
9. Load the Ollama blob (`GGUF` magic and SHA-256 checked first) with `n_gpu_layers=-1, logits_all=True, n_ctx=4096`; record success and load time.
10. Calibration: teacher-force the outputs of step 5; record the distribution of absolute log-probability differences and argmax agreement; record passes per second.
11. If time remains, repeat steps 4 to 10 for `sailor2:8b` and for Vistral (pull `hf.co/uonlp/Vistral-7B-Chat-gguf:Q4_0`, `POST /api/create` from the registered spec, compare the manifest with `manifest_alt`).
12. Write `smoke_report.json` and `env.json` to `/kaggle/working/out/`, remove tags, exit 0. On the laptop: `kaggle quota` before and after; hours into `docs/LOG.md`.

Stop rule for the test itself: a hard `--max-minutes 25`; no retry loop; any failed step is written to the report and the script continues to the next independent step.

Outcomes that decide the route: step 2 or 4 fails → Kaggle cannot serve the registered tags and the experiment belongs on Modal (after 1 January, within the cap); steps 8 to 10 pass → primary scoring route; step 8 or 9 fails but 6 and 7 pass → Ollama top-20 fallback; 6 or 7 fails as well → no candidate scoring on these weights from Kaggle, generation only.

---

## 7. What I did not verify

- Kaggle's official limits page (JavaScript only); session length and disk figures come from a search summary of it.
- The CUDA version, driver, RAM, cores and scratch disk of the exact Kaggle image.
- Whether the Ollama install script and registry pulls work inside a Kaggle container.
- Whether llama-cpp-python 0.3.37 installs on Python 3.13 and loads Ollama-pulled blobs.
- Which inference engine Ollama 0.40.x uses per tag, and the response key of `_debug_render_only`.
- Whether a kernel may list its own earlier output as a source, the mount path of kernel sources, output retention after timeout, quota accounting with two GPUs, and the number of simultaneous GPU sessions.
- `docs.ollama.com` (DNS failure from this machine); the same facts were read from the Ollama repository at the two pinned tags instead.
