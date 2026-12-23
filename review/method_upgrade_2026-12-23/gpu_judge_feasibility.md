```yaml
reviewer: rev-feasibility
milestone: M4            # method-upgrade round after M4 (folder review/method_upgrade_2026-12-23); design review by an AI agent; nothing was launched, pushed, pulled or spent
recommendation: major
scores: {importance: 6, novelty: 6, rigor: 6, feasibility: 5, q1_likelihood: 4, fit: 7}
fatal_flaws: []
required_changes:
  - {id: 1, severity: major, where: "all Kaggle routes (REP-2, FRU-1, FRU-2, LIK-1, LIK-2); infra_kaggle.md section 6, step 11", what: "Run the two-part smoke test described below before any plan is frozen or filed. Deliver the code the way the real run will (private dataset, not a git clone), make the Vistral create step mandatory instead of 'if time remains', and take every T4 time and the format check from it.", acceptance: "smoke_report.json and env.json fetched with kaggle kernels output; every item of part A true; kaggle quota before and after written to docs/LOG.md"}
  - {id: 2, severity: major, where: "REP-1 section 2.3; LIK-1 section 4.11; REP-2 section 3.3; FRU section 5.7", what: "The four plans claim 11.65 USD of Modal against 6.10 USD of headroom. Write one allocation: check-only 0.10, REP-1 job limits at most 3.85, reserve 1.00, at most 1.15 for one fallback. Remove the LIK-1 Modal fallback (4.65) while REP-1 is planned.", acceptance: "Addendum 7 holds one table whose rows sum to at most 6.10 USD; the launcher refuses when ledger plus job limits plus reserve exceeds 38 (unit test)"}
  - {id: 3, severity: major, where: "REP-2 and FRU-1 (both run A0, A1, MD, PC on the same 242 atoms and 3 models); REP-1 cell V0 and FRU-2 block B1; three different files named Addendum 7; filing_lik.py, filing_rep.py, filing_cv.py", what: "Merge the duplicates: one cue grid (the REP-2 cells plus EX as a secondary cell), one vignette experiment (REP-1), one Addendum 7, one filing-gate module, one Kaggle generation runner, one separate hash list.", acceptance: "a single runner and a single gate module in the tree; every cell appears once in Addendum 7; FRU-2 blocks B2 and B3 named there as not run"}
  - {id: 4, severity: major, where: "delivery sections of all three proposal files (git archive of a pinned commit); Modal --out", what: "Drive D: has 844 MB free and a full git archive of HEAD is 229 MB. Build a path-limited bundle (src, configs, runner, inputs: 2.5 MB) outside D:, and write Modal outputs where at least 5 GB is free, because rows and ledger lines are written locally after each billed chunk.", acceptance: "bundle of at most 10 MB with SHA256SUMS; df shows at least 5 GB free on the output drive before a job starts"}
  - {id: 5, severity: major, where: "REP-1 section 2.4 (launcher); scripts/modal_ollama.py lines 34 and 245 to 257; configs/budget.yaml line 18", what: "The registered runner would start a stage-main job today: not_before is 2026-12-01 and its gate is HG4.14, not Addendum 7. The new launcher must refuse before 2027-01-01 and without the Addendum 7 record, and must run --check-only first, because GPU_RATES is keyed by A10G while Modal's GPU page lists A10 only.", acceptance: "launcher tests for both refusals; a check-only ledger row dated on or after 1 January before the first chunk"}
  - {id: 6, severity: minor, where: "REP-1 sections 2.2 and 2.3", what: "Recompute the worst case and the per-job limits for the output limit that the format check chooses (the table assumes 128 tokens); state how T4 format-check counts become A10G seconds; cut block B; keep the sampled block last and secondary.", acceptance: "plan.json holds the chosen limit, seconds per request by a stated formula, and limits whose sum is at most 3.85 USD with the worst case below each limit"}
  - {id: 7, severity: major, where: "FRU sections 5.5 and 5.6 (--max-minutes 600); LIK-1 section 4.12 (-t 32400)", what: "The session cap (9 or 12 hours, sources disagree) and output retention after a timeout are unverified. Let a session end itself after 8 hours at most, and run one model per session when the projection exceeds 5 hours.", acceptance: "config shows max-minutes of at most 480; a CPU-only kernel with -t 120 that writes a file and then sleeps records whether output survives a timeout (uses no GPU quota)"}
  - {id: 8, severity: major, where: "LIK-1 sections 4.5 and 4.6", what: "Score with reset plus a full eval per string (no internal kv-cache call; the quota allows it). Install llama-cpp-python==0.3.37 with --only-binary=:all: and keep the wheel and its SHA-256 in the private bundle. Assert GPU offload. Fix the G1 and G2 thresholds from smoke numbers, with Ollama's own repeat differences as the noise floor, or make G2 report-only. Add the case 'Ollama fails on Kaggle, llama.cpp works'. Stop LIK-1 if part B has not passed by 27 December.", acceptance: "part B numbers quoted in the addendum; env.json has the wheel hash and the VRAM used; fake-model tests pass; a dated go or no-go line in docs/DECISIONS.md"}
  - {id: 9, severity: minor, where: "FRU-1 section 3.1 (decoding) and section 5.4 step 5; src/vnsoc/run/engine.py line 89", what: "engine.token_logprobs keeps the token text and drops Ollama's bytes field, so a 128-token answer cannot be rebuilt byte for byte from a 512-token one; and the 20 smoke questions are trivia answered in a few tokens, so the equality check is empty. Either run every cell at the registered 128 tokens, or let the new runner store bytes and test on answers longer than 128 tokens.", acceptance: "at least 10 check answers per model with eval_count above 128 and all rebuilt texts byte-equal; or the config shows 128 in every cell"}
  - {id: 10, severity: minor, where: "REP-2 section 3.4 (one MD, one GI and one PX prompt in the smoke test)", what: "One prompt per new cell is not a format check. Use at least 12 grader-validation atoms per model for MD, GI, PX and EX at 128 tokens, counts only.", acceptance: "a counts file without answer text giving the cut share and the answer-line share per cell and model, cited in Addendum 7"}
  - {id: 11, severity: minor, where: "all new runners (env.json); REP-1 section 2.4 (registration)", what: "Record per session the Kaggle image id, the SHA-256 of the ollama binary, the wheel file name and hash, the llama.cpp build string, the GPU driver and the git commit; refuse study requests when the Python or CUDA major version differs from the smoke record. Put request hashes under runs: only, and analysis-code hashes in a separate list: build_frame.py line 290 verifies the whole analysis group, so new lines there tie the pending extension analysis to the new files.", acceptance: "env.json per session with these fields; the analysis group of configs/registered_inputs.yaml unchanged"}
  - {id: 12, severity: major, where: "calendars of the three proposal files (filing on 25 or 28 to 29 December)", what: "The filing dates leave no slack after a smoke test. Fix one deposit date no later than 2 January and keep the single grading of the extension (10 January) ahead of every new experiment.", acceptance: "dates of smoke test, deposit, runs and analysis written in Addendum 7; extension grading not later than 10 January"}
# Sources read on 23 December 2026 (through a fetch tool that summarises pages):
#   https://abetlen.github.io/llama-cpp-python/whl/cu130/llama-cpp-python/   newest version 0.3.37; file names py3-none-manylinux_2_35_x86_64
#   https://pypi.org/pypi/llama-cpp-python/json                              info.version 0.3.38, requires_python >=3.8
#   https://raw.githubusercontent.com/Kaggle/docker-python/main/Dockerfile.tmpl   python3.13 paths; Colab image release 20261027
#   https://raw.githubusercontent.com/ollama/ollama/v0.40.16/api/types.go    logprobs of output tokens, top_logprobs 0-20, bytes, _debug_render_only, _debug_info.rendered_template
#   https://modal.com/docs/guide/gpu                                          lists A10; no A10G
# Unverified: the Ollama engine per tag (fs/ggml/ggml.go returned 404 at tag v0.40.16; 'Qwen3 on Ollama's engine since 0.12.1' is a web-search summary);
#   Kaggle session cap, output retention and quota accounting (no official page could be read).
```

## Verdict

Run REP-1 and REP-2 (with the EX cell of FRU-1 added). Keep LIK-1 only if part B of the smoke test passes by 27 December. Drop LIK-2 and FRU-2. No flaw is fatal, but read together the six plans claim the same money and the same days several times.

## Arithmetic

I recomputed every count, hour and USD figure; all totals reproduce. Checked in files: ledger 31.8962 USD in 218 rows (`state/modal_ledger.csv`), cap 38 (`configs/budget.yaml:17`), headroom 6.10; 239 of 242 H1 atoms have a Vietnamese vignette; the registered hashes of both runners match.

Not holding:

- Modal is claimed four times: REP-1 3.85 plus 0.5 format check, LIK fallback 4.65, REP-2 fallback 1.45, FRU-1 fallback 1.2. Sum 11.65 USD against 6.10.
- REP-1's worst case assumes a 128-token cap, while its own rule may choose 256 or 512. The sailor2 limit (1.55) is 0.02 above that worst case (1.53), and sailor2 was cut in up to 28.2% of sampled answers (`docs/LOG.md:307`).
- LIK-1 plans 250 tokens per prompt; the measured A1 means in `gpu_proposals_frugal.md` section 1 are 115, 204 and 96. Scoring without prefix reuse therefore fits the quota.

## Money, GPU hours, schedule

Modal: 31.90 of 38 USD; the main run took 19.63 A10G hours (`docs/LOG.md:307`). Paid API: 32.31 of 40 USD (`state/budget_ledger.csv`); unused here. Kaggle: 30.00 h remain until 26 December, so a smoke test is free now. Of DR6's triggers, only one-week-late binds. Critical path: smoke test, format check, one OSF deposit (one author day), runs 1 to 3 January, one analysis, extension grading 10 January, submission 11 to 24 January. Proposed work: 157 hours for six designs, about 105 for the three I rank.

## Scores (1 to 5; validity risk 5 = worst)

| Id | Value | Reviewer impact | Validity risk | Feasibility | Verdict |
| --- | --- | --- | --- | --- | --- |
| REP-1 | 4 | 3 | 3 | 4 | modify, rank 1 |
| REP-2 | 3 | 3 | 2 | 3 | modify, rank 2 |
| LIK-1 | 4 | 4 | 4 | 2 | modify, rank 3, conditional |
| FRU-1 | 3 | 3 | 3 | 3 | fold EX into REP-2 |
| FRU-2 | 2 | 2 | 3 | 3 | drop |
| LIK-2 | 2 | 2 | 4 | 2 | drop |

## Most likely failure by route

- **Kaggle with Ollama (REP-2, FRU).** A session that ends by timeout and saves nothing: sources give 9 or 12 hours for the cap, retention is unverified, and FRU sets `--max-minutes 600`. Second: the Vistral tag gets a manifest equal to neither registered value.
- **Kaggle with llama-cpp-python (LIK).** A CPU-only library: PyPI's newest release is 0.3.38, the cu130 wheel index stops at 0.3.37 (both read today), so an unpinned install compiles the source package without CUDA. Second: gates G1 and G2 fail for qwen3, which Ollama has served with its own engine since 0.12.1 (search result; not confirmed at tag 0.40.16).
- **Modal, registered runner (REP-1).** The runner accepts a launch today (`not_before: 2026-12-01`), when 0.89 USD of credit is left, and its gate is HG4.14, not Addendum 7 (`engine.py:26`). Its price table is keyed by `A10G` (`scripts/modal_ollama.py:34`); Modal's GPU page lists `A10` only.
- **Laptop.** D: has 844 MB free. A full `git archive HEAD` is 229 MB; the needed paths are 2.5 MB.

## First smoke test

One private script kernel, T4 x2, internet on, `-t 1800`, self-end at 20 minutes, non-study prompts only, code from a private dataset.

Part A must show: two Tesla T4; bundle hashes equal; Ollama reports 0.40.16; `qwen3:8b` pulled without a token with manifest `500a1f06` and weights `a3de86cd`, fully in VRAM; 20 of 20 answers with `done_reason`, 5 of 5 repeats identical; tokens per second in and out (the 20 smoke answers are a few tokens long, so study time is projected from these rates); Vistral created from the registered spec with weights `d7a2da04`, equal template, manifest named; report fetched, kernel private, `kaggle quota` before and after.

Part B, for LIK-1 only: wheel 0.3.37 installed with `--only-binary=:all:`; the qwen3 blob loaded with over 4 GB on the GPU; `_debug_info.rendered_template` returned, its token count equal to `prompt_eval_count` on 20 of 20; teacher-forced log-probabilities beside Ollama's own repeat differences; prompt speed.

## Reproducibility

Seeds are fixed (0, 20261001, 20261223, 20261224) and `engine.sample_seed` separates cells. Missing from every plan: the hash of the Ollama binary, the wheel hash and the Kaggle image id.

## Not verified

Kaggle session cap, output retention and quota accounting for two GPUs; whether Modal still accepts `A10G`; which engine Ollama 0.40.16 uses per tag; any T4 speed. Web pages were read through a summarising fetch tool.
