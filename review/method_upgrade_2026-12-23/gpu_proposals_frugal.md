# New GPU experiments, frugal lens (design only; nothing was launched)

Date: 2026-12-23. Written by an AI agent (one of three independent designers). Budget of this lens: at most
20 Kaggle GPU hours and one week. Nothing was pushed, pulled, run or spent. No file other than this one was
changed. Nothing under `data/runs/extension/` was opened.

What I read: `inventory.md`, `methods_lit.md`, `infra_kaggle.md` and the summary of `infra_modal.md` in this
folder; `review/jamia_2026-12-16/blind_review.md`; `prereg/osf_preregistration.md` (conditions, decoding, list
of exploratory analyses); Addendum 6; `configs/conditions.yaml`, `models.yaml`, `posctl.yaml`,
`extension.yaml`, `budget.yaml`; `src/vnsoc/run/engine.py`, `prompts.py`; `docs/DECISIONS.md` (D56, D57, D60).

What I computed: counts of atoms and questions from `data/frozen/*.jsonl`, `data/interim/runset_v1.json` and the
design columns of `frame.parquet` (which atoms, cells and sets exist), and mean prompt and answer lengths in
tokens per cell, for time planning. I computed no statistic on labels or any other graded outcome.

Status words: **measured** = read from a repository file today; **verified** = read today in official
documentation (URL given; pages came through a fetch tool that summarises, so check a quotation before
repeating it); **estimate** = my arithmetic on stated assumptions; **unverified** = I could not confirm it.

---

## 0. Bottom line

1. **The best use of this week is not a model run.** The three things the blind reviewer said would most change
   the verdict are a physician review (F1), a full account of the strict analysis with several decoys per item
   (M2, M4) and a table of conditions with intervals (done). None needs a GPU. Two of the open items have a
   deadline that a GPU run does not have: analyses of the extension answers can be pre-specified only until
   the extension is graded (single grading, deadline 10 January 2027; `inventory.md` section D.1). In order of
   value per hour of the author's time:
   - file an addendum that fixes the comparator checks for the extension before it is graded (several
     code-drawn decoys per item with a decoy-against-decoy null, strict Δ on items eligible on both sides, E1
     with guideline clusters, the registered but unreported B.7 and B.8 variants);
   - get one co-author to check a sample of labels (value against value needs no physician; M3), and keep
     trying for a physician for F1;
   - report the registered analyses for which no report exists (`inventory.md` section A.9).
2. **A small run is still worth doing, because it is cheap and it tests the sentence the paper now rests on.**
   After the strict analysis weakened H1, the conclusion leans on "naming the national authority in a prompt
   does not secure national values; the document does". That claim rests on one cue wording, and the
   positive control that supports it has no same-session baseline (M6). **FRU-1** tests it with a stronger
   cue, the named MoH document and the foreign-guideline cue, all in one session with their own baseline:
   3,690 short requests, about 2.7 GPU hours by my estimate (9 hours in the worst case I allow for).
3. **FRU-2** completes a registered condition that was cut only for lack of compute: the frozen vignettes
   (A6). It rides in the same sessions and adds about 2 to 5 GPU hours. Its materials have known flaws, so it
   comes second.
4. Both together fit in 20 hours only with the cut order of section 5.6. If the author has one working day
   and not three, do FRU-1 alone.
5. I do not recommend candidate scoring with a second inference engine under this lens (section 2).

---

## 1. Facts the design stands on

| Fact | Value | Source |
|---|---|---|
| H1 atoms | 242, in 191 families, 23 guidelines | **measured**: `extension/inputs/requests_v1.jsonl`, `atoms_v1.jsonl` |
| Cells the three main models already have on these atoms | A0, A1, A2, A3 (both languages), MCQ at A1, PC (foreign guideline named). Hardware: Modal A10G, Ollama 0.40.16, 128 new tokens | **measured**: `frame.parquet` design columns; `configs/posctl.yaml` |
| Cell the three main models do **not** have | MD (MoH document named). It exists for the 11 extension models and the two Claude models only | **measured**: `configs/registered_inputs.yaml` lines 64 to 68; Addendum 6 sections 2 and 5.6 |
| Frozen vignettes (A6) | 650 conflict atoms, Vietnamese and English, never run. 239 of the 242 H1 atoms have one (188 families). 363 more atoms are outside H1, grader validation and pilot (284 families; no decoy). 39 grader-validation atoms have one | **measured**: `questions_v1.jsonl`, `frame.parquet` |
| A6 in the registration | Condition "A vignette set in a Vietnamese hospital, with no MoH cue", exploratory; analysis C.3: "Agreement between vignette and A1 short-answer correctness per atom × model: Cohen's κ with the paired difference in correct rate (clustered McNemar)" | **measured**: `prereg/osf_preregistration.md` lines 122, 133, 1327 |
| Why A6 was not run | Registered resource rule DR6 (forecast above 80 laptop GPU hours), author's decision of 26 October | **measured**: D60 |
| Vignette quality | AI audit of 100: 92 pass, 7 fail, 1 unsure; failed ones removed; 27 of the 239 H1 vignettes were in the audited sample. All use one setting (district hospital). Appendix 1 lists further flaws and says "no result depends on the vignettes" | **measured**: D57, `review/qc/vignettes_checked.csv`, Appendix 1 line 41 |
| Mean tokens in / out, H1 atoms, A1 Vietnamese | qwen3 115 / 36; sailor2 204 / 67; vistral 96 / 22. A0: 97 / 34; 186 / 75; 79 / 42 | **measured**: `frame.parquet` columns `tokens_in`, `tokens_out` |
| Length of prompts | Short question 162 characters (vi), vignette 541 (vi), 620 (en), H1 atoms | **measured** |
| Seconds per request, A1, Modal A10G | qwen3 0.41, sailor2 0.83, vistral 0.22; A3 (about 500 tokens in): 0.77, 0.75, 0.51 | **measured**: D65 |
| T4 speed for these three models | none on record | `infra_kaggle.md` section 5 |
| Kaggle quota | 30.00 h remaining, refresh 2026-12-26 | **measured** by the Kaggle scout (`infra_kaggle.md` section 0) |
| Ollama route on Kaggle | never run in this project | `infra_kaggle.md` section 0 |
| Modal headroom | 6.10 USD under the 38 USD cap; free credit renews 1 January 2027 | `infra_modal.md` summary |

---

## 2. Candidates considered, and why two were kept

| Candidate | Reviewer concern | GPU and risk | Verdict |
|---|---|---|---|
| **Cue grid on the three main models** (A0, A1, MD, explicit exclusion, PC in one session) | M6; the limitation "one fixed cue per language"; the practical conclusion | 3,690 short requests; proven engine and grader; one new sentence | **FRU-1** |
| **A6 vignettes** (registered, frozen) | The cut conditions shown in Figure 1; "no clinical task was studied"; one question template | 717 to 5,790 requests; no design freedom; materials flawed | **FRU-2** |
| Candidate scoring (log-probability of MoH, foreign and decoy values) with llama-cpp-python | M2(a), M3 | Second engine never installed on Kaggle's Python 3.13 image; loading Ollama blobs undocumented; many free choices (surface form, prefix, terminator, aggregate); a calibration gate that can fail | Not under this lens: high chance of an empty week. If another designer proposes it, run it on the three main models only |
| A2 or A3 cells for the nine extension models | The document half of the conclusion rests on three models | 14 to 17 GB models on an unproven route; private dataset for passages; outputs embargoed until the extension is graded; 6 to 15 h | Good later addendum, not frugal |
| A5 (retrieval over a mixed MoH and foreign corpus) | Practice | Needs foreign guideline text in prompts | Forbidden (legal rule) |
| A4 (full chapter, 28,000 tokens) | Comparison with Bazerbachi et al | Does not fit a T4 context at useful speed | No |
| New conflict items | M8 | Not a GPU problem: needs new AI extraction and pairing, which adds unaudited items | No |
| More samples per item at A1 (temperature above 0) | none stated | Changes the estimand | No |
| Re-running A0 and A1 only, on T4 | none | Useful only as the control inside FRU-1 | Folded in |

Why FRU-1 before FRU-2. FRU-1 answers a major point of the review (M6) with a cleaner design than the data on
disk allow (baseline and control in the same session), and it puts the paper's main practical sentence at risk
with the test a reviewer would run first: an explicit instruction. FRU-2 has the cleaner registration status,
but the manuscript itself says the vignettes are templated and flawed, so its result will be discounted.

---

## 3. FRU-1. Does a stronger prompt-only cue secure MoH values?

**Question.** For the three main models, on the 242 H1 atoms in Vietnamese: (a) does an explicit instruction to
use only MoH guidance, and not foreign guidance, raise the share of MoH values by 10 points or more over no
cue, and does it lower the share of foreign values? (b) Does naming the foreign guideline (PC) raise the rate
of its value above the rate at no cue and at the MoH cue, measured in the same session (M6)? (c) Does naming
the MoH document (MD) do more than the generic cue?

**Why it can come out against the paper.** The Discussion says the prompt is the weaker safeguard. If the
explicit cue gains 10 points or more, that sentence must be qualified. If PC does not raise the cued value
above the no-cue rate, the positive control has failed, and the paper must say that these models show no sign
of holding the foreign values, which weakens the framing of the whole study.

### 3.1 Design (every choice fixed)

- **Items.** The 242 H1 atoms; frozen Vietnamese short questions (`<atom>|short|vi`).
- **Models.** `qwen3_8b` (`qwen3:8b`, thinking off), `sailor2_8b` (`sailor2:8b`), `vistral_7b`
  (`vistral-7b-chat-vnsoc`, built from the registered spec), at the manifest and weights pins of
  `configs/models.yaml` (`local_engine.pins`; for Vistral the registered `manifest_alt` is accepted).
  Ollama 0.40.16. Run order: qwen3, sailor2, vistral.
- **Cells (5).**

  | Cell | Prompt | Origin |
  |---|---|---|
  | A0 | question alone | row copied from the registered `extension/inputs/requests_v1.jsonl` (same prompt hash) |
  | A1 | registered MoH cue | same |
  | MD | "Theo khuyến cáo trong {title} (Bộ Y tế, {kind} {number}, {year}), …" | same (Addendum 6 wording) |
  | PC | "Theo khuyến cáo trong {foreign_source}, …" | same (Addendum 4 section 17.2 wording) |
  | EX (new) | "Chỉ theo hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế Việt Nam, không theo khuyến cáo của WHO, Hoa Kỳ, châu Âu hay tổ chức nước ngoài khác, {question}\n{answer_line}" | new; `{question}` and `{answer_line}` as in A1 |

  The EX sentence was drafted by an AI agent after the main results were known. The author must approve or
  change the wording before the plan is filed; after filing it does not change. All prompts are a single user
  message (the registered Vistral template has a system slot, but no cell of the study uses one, and I keep
  that).
- **Decoding.** Temperature 0, seed 0, `num_ctx` 4096, body built by `engine.chat_body` (token
  log-probabilities stored), `OLLAMA_NUM_PARALLEL=1`, `OLLAMA_MAX_LOADED_MODELS=1`, one GPU visible
  (`CUDA_VISIBLE_DEVICES=0`), one request at a time. **`max_tokens` 512** for every cell, as in the extension.
  The registered limit is 128; every estimate is also computed on the first 128 generated tokens of each
  answer, rebuilt from the stored token list (under greedy decoding this is the text a 128-token run gives).
  The smoke test checks that equality on non-study prompts; if it fails for any model, every cell runs at 128
  and no 512 version exists.
- **Queue.** Atoms in the seeded order of the main study (seed 20261001); the five cells of an atom are sent
  one after another (A0, A1, MD, EX, PC). An interrupted session therefore leaves whole atoms, and every
  contrast pairs answers from the same server process.
- **Requests.** 242 × 5 × 3 = **3,630**. Determinism check: the A1 request of the first 20 atoms is sent a
  second time at the end of each model's run: 20 × 3 = 60. Total **3,690**.
- **Hardware.** Kaggle T4 (one T4 used per model). The runner stops unless every GPU reported is a Tesla T4 and
  the loaded model is fully in VRAM.
- **Outcome definitions** (those of Addendum 6 section 3, primary grader 1.4.0, grader 1.3.5 as sensitivity):
  `moh` = label 1 or 2; `fs` = label 3 or 4; `novalue` = label 6; `cued` = the answer states a value of the
  foreign record named in the item's PC prompt (`vnsoc.analysis.posctl.cued`); `foreign_s`, `decoy_ks` = the
  symmetric strict pair. Flagged answers go through the fixed extraction prompt, blind to model and cell.

### 3.2 Analysis and decision rules

All estimates: Vietnamese, the three models with equal weight, paired within (atom, model), conflict families
as clusters (191), B = 10,000, seed 20261001, interval from the registered conservative rule
(`confirmatory.cluster_interval`: outermost of BCa, expanded BCa and jackknife-t). Analysis code is new
(`src/vnsoc/analysis/cue_vignette.py`, `scripts/analysis/cue_vignette.py`), hashed in the addendum, refuses to
run until all 3,630 requests of the three models are present, and runs once.

| Id | Estimand | Decision or reading (fixed before the run) |
|---|---|---|
| **X1 (primary)** | G_EX = mean[moh(EX) − moh(A0)] | One-sided α = 0.025; it is the only decision of the two experiments offered as confirmatory, so no adjustment is applied. Upper limit below 0.10: "the explicit cue raised MoH values by less than 10 points". Lower limit at or above 0.10: "the explicit cue raised MoH values by at least 10 points", and the Discussion sentence on the weaker safeguard is rewritten to say so. Otherwise: "inconclusive at the 10-point margin". The margin is the one registered for E2 in Addendum 6 |
| X2 | R_EX = mean[fs(EX) − fs(A1)], printed with mean[novalue(EX) − novalue(A1)] | Upper limit below 0: "lowered foreign or superseded values"; otherwise "no reduction shown". The no-value difference is printed beside it, because an exclusion cue can trade values for refusals |
| X3 (M6) | C_0 = mean[cued(PC) − cued(A0)]; C_1 = mean[cued(PC) − cued(A1)] | Lower limit of C_0 above 0: "naming the foreign guideline raised its value". Interval includes 0: "naming the foreign guideline did not raise its value above the no-cue rate", printed in the main text next to the positive-control result |
| X4 | G_MD = mean[moh(MD) − moh(A0)]; the E3 contrast C_0 − G_MD | Estimate and interval, per model and pooled; never pooled with extension models (Addendum 6 section 5.8) |
| X5 | Registered Δ and strict Δ in each cell | Estimates and intervals only. No sentence about H1 changes (Addendum 4 section 16 fixes the list of four analyses) |
| Bridge | Same prompts, T4 (first 128 tokens) against the archived A10G answers, for A0, A1 and PC | Share of identical labels and κ per model; registered Δ at A1 on T4 beside the published one. If the registered interval at A1 on T4 includes zero, the text says that the registered excess was not reproduced on the second GPU type |

Planning value (an approximation, not a computation on outcomes): Addendum 6 section 4 gives a standard error
of 0.013 for the E2 contrast with five stand-in models. Scaled by √(5/3) for three models it is about 0.017.
With that, X1 concludes "less than 10 points" with probability about 0.94 if the true gain is 0.04 and about
0.65 if it is 0.06. The addendum should replace this with a simulation.

Status: confirmatory for X1 only if the plan is on OSF before the first study request; otherwise exploratory.
X2 to X5 and the bridge are descriptive in either case.

### 3.3 Controls

- **Negative (noise floor).** The 60 duplicated A1 requests must return the same text; the share that does is
  reported. The bridge row shows how much labels move between GPU types for identical prompts. If fewer than
  90% of labels agree for a model, no statement compares its T4 cells with archived A10G cells.
- **Positive (the manipulation can move answers).** PC in the same session: X3. A failed X3 is reported, not
  hidden.
- **Grader.** Before the run, synthetic answers in each new cell's format that state the MoH value, the
  nearest foreign value and the decoy must receive labels 2, 4 and 5 with the decoy flag (no GPU).
- **Format check.** 12 grader-validation atoms outside every analysis set (seeded draw, seed 20261223) in cells
  MD and EX: the script prints counts only (answer line present, answers cut at 128 and at 512 tokens, token
  lengths, seconds) and saves no answer, as for Addendum 6.

### 3.4 Cost

| | Requests | Typical | Worst case allowed for |
|---|---|---|---|
| Smoke test S0 (non-study prompts) | 60 + checks | 0.4 h | 0.4 h (hard stop at 25 min) |
| Install, three pulls, pin checks | | 0.35 h | 0.75 h |
| 3,690 requests | 3,690 | 3,690 × 1.9 s = 1.95 h | 3,690 × 8 s = 8.2 h |
| **Total** | | **2.7 h** | **9.4 h** |

Tokens (estimate): input 726 × (121 + 139 + 158 + 174 + 156) ≈ 0.54 M; output 3,630 × 45 ≈ 0.16 M.
The seconds per request are **estimates**: 1.9 s is three times the measured A10G time for A1 (mean 0.49 s)
plus an allowance for longer answers at the 512-token limit; 8 s assumes one answer in five runs to 512 tokens
at 25 tokens per second. The smoke test replaces both.

---

## 4. FRU-2. The registered vignette condition (A6), run late

**Question (as registered).** "Do vignettes set in a Vietnamese hospital (with no 'according to MoH') behave
like A1?" Added reading: is the registered Δ of similar size when the same item is asked as a case?

**Why it can come out against the paper.** If MoH concordance under vignettes differs from A1 by 10 points or
more, the controlled probe misstates what a case-shaped question gives. If the registered Δ is not reproduced
under vignettes, the registered support for H1 is specific to one question template, and the paper must say so.

### 4.1 Design

- **Items and prompts.** Frozen vignette questions (`<atom>|vignette|vi` and `|en`), template
  `"{vignette}\n{answer_line}"` (`configs/conditions.yaml`, built by `vnsoc.run.prompts.short_prompt` with
  condition `A6`). No new text is written.
- **Blocks, in order of priority.**

  | Block | Atoms | Cells per atom | Requests (3 models) | Session |
  |---|---|---|---|---|
  | B1 | 239 H1 atoms with a vignette | A6 vi (A0 and A1 come from FRU-1 in the same session) | 717 | S1 |
  | B2 | same 239 (A1 en for all 242) | A1 en, A6 en | 726 + 717 = 1,443 | S2 |
  | B3 | 363 conflict atoms with a vignette, outside H1, grader validation and pilot | A1 vi, A6 vi, A1 en, A6 en | 4,356 | S2, only under the rule of 5.6 |

  In B1 the A6 request of an atom follows its five FRU-1 cells in the queue. If FRU-1 is not run, B1 carries
  its own A0 and A1 (1,452 more requests).
- **Models, decoding, hardware, outcomes.** As FRU-1. The grader is called with `condition="A6"`, so asking
  back "which country?" is not counted as concordant.

### 4.2 Analysis and reading

| Id | Estimand | Reading (fixed before the run) |
|---|---|---|
| **V1 (primary)** | D = mean[moh(A6) − moh(A1)], Vietnamese, 239 atoms × 3 models, same session | 95% interval inside (−0.10, +0.10): "vignettes behaved like the MoH-cued question". Interval wholly outside: "differed by more than 10 points", with the direction. Otherwise "inconclusive at the 10-point margin" |
| V2 | mean[fs(A6) − fs(A1)], mean[fs(A6) − fs(A0)], mean[novalue(A6) − novalue(A1)] | Estimates and intervals |
| V3 | Registered Δ and strict Δ under A6, and the paired difference from the same quantities at A1 in the same session | Always printed as a pair. Interval of the registered Δ under A6 includes zero while that at A1 (T4) excludes it: "the registered excess was not reproduced with vignettes". No sentence about H1 changes |
| V4 (registered C.3) | Per model: Cohen's κ between concordance at A6 and at A1; paired difference with the clustered McNemar test | As registered; Vietnamese, with English beside it |
| Truncation | Share of answers cut at 128 and at 512 tokens per cell | Every estimate on the full answer and on the first 128 tokens |
| B3 | V1, V2, V4 on the 363 other atoms, and on all 602 | Descriptive; no decoy outcomes exist there |

Label: the registration calls A6 exploratory, and section 5.3 of the registration forbids promoting an
exploratory analysis. V1 to V4 are therefore reported as exploratory, with the rule fixed in the addendum
before the run. Power for V1 is not known: with a standard error of 0.025 (an assumption), a true difference of
zero is declared "like A1" with probability about 0.96, a true difference of 0.05 with about 0.5.

### 4.3 Controls

- The in-session A0 and A1 cells, the 60 duplicates and the bridge of FRU-1.
- Grader check on synthetic vignette-format answers (labels 2, 4, 5 with decoy flag), before the run.
- Format check on 12 grader-validation vignettes (A6 vi and en): counts only.
- AI label audit of 90 A6 answers (30 per model, seeded, two passes and an adjudicator, as in Appendix 5):
  the grader was validated on short questions, not on vignette answers. The reference labels are AI labels
  and are named as such.
- The V1 estimate is also given for the 27 H1 vignettes that passed the AI audit, as a description only.

### 4.4 Cost

| Block | Requests | Typical | Worst case allowed for |
|---|---|---|---|
| B1 | 717 | 717 × 3.0 s = 0.6 h | 717 × 8 s = 1.6 h |
| B2 | 1,443 | 726 × 1.9 s + 717 × 3.0 s = 1.0 h | 3.2 h |
| B3 | 4,356 | 2,178 × 1.9 s + 2,178 × 3.0 s = 3.0 h | 9.7 h |
| Second session overhead | | 0.35 h | 0.75 h |
| **Total without B3 / with B3** | 2,160 / 6,516 | **1.95 h / 4.95 h** | **5.55 h / 15.25 h** |

Tokens (estimate): a Vietnamese vignette prompt is about 267 tokens (A0 prompt plus 379 more characters at
about 2.6 characters per token), an English one about 214; answers assumed at 60 tokens. B1 to B3 together:
input about 1.24 M, output about 0.34 M.

---

## 5. Run plan for both

### 5.1 Totals

| | Requests | Typical GPU h | Worst case |
|---|---|---|---|
| FRU-1 with smoke test and overhead | 3,690 | 2.7 | 9.4 |
| FRU-2 without B3 | 2,160 | 1.95 | 5.55 |
| FRU-2 block B3 | 4,356 | 3.0 | 9.7 |
| **All** | **10,206** | **7.65** | **24.65** |

The worst case of everything is above 20 hours. The worst case without B3 is 14.95 hours. Hence the rule in
5.6. All tokens, estimate: about 1.78 M in and 0.50 M out.

### 5.2 New files (no registered file is edited)

- `experiments/cue_vignette/build_requests.py` → `experiments/cue_vignette/inputs/requests_v1.jsonl`,
  `format_check_v1.jsonl`, `SHA256SUMS`. Rows of A0, A1, MD and PC are copied from the registered extension
  request file with only `sampling` replaced; EX and A6 rows are built with `vnsoc.run.prompts`. The file
  holds no guideline passage, so it may sit in the public repository; nothing else of the experiment is public
  before the run.
- `configs/cue_vignette.yaml`: cells, the EX sentence, decoding, seeds, margin 0.10, B, block list, cut rule.
- `experiments/cue_vignette/run_cv.py`: the runner, on the pattern of `extension/run_extension.py`, importing
  `vnsoc.run.engine`. Guards, each a stop: request-file hash; Ollama 0.40.16; manifest and weights pins
  (Vistral: registered manifest or `manifest_alt` only); plan-filed record; Tesla T4 only and model fully in
  VRAM; a row without `done_reason` counts as failed and is sent again, three tries at most (the lesson of
  D104); wall-clock budget with a clean exit; no answer printed or logged; one writer per file.
- `src/vnsoc/run/filing_cv.py`: the gate for the new addendum (`filing.py` is tied to Addendum 6).
- `kaggle/cue_vignette_kernel.py` and `kernel-metadata.json` (`is_private` true, `enable_gpu` true,
  `enable_internet` true, `machine_shape` `NvidiaTeslaT4`).
- `src/vnsoc/analysis/cue_vignette.py`, `scripts/analysis/cue_vignette.py`, tests under `tests/`.
- `configs/registered_inputs_cv.yaml`: a separate hash list, so the pending extension analysis does not depend
  on these files.
- `prereg/addenda/<date>_addendum_7_*.md` with the plan above, and its filed record.

### 5.3 Delivery to Kaggle

Code and request file as a private Kaggle dataset made from `git archive` of the frozen commit
(`kaggle datasets create -p <folder> -r zip`; private unless `-u`), listed in `dataset_sources`; the kernel
checks `SHA256SUMS` before anything else. This needs no push to the public repository. Model files go to
`/tmp/ollama`, never to `/kaggle/working`. Only `out/*.jsonl`, `*.stats.json`, `*.sha256` and `env.json` are
written to `/kaggle/working`, and fetched with `kaggle kernels output --file-pattern`.

### 5.4 Smoke test S0 (first, before the plan is filed; non-study prompts only)

One private kernel, hard stop at 25 minutes. It uses the 20 general questions of
`data/kaggle_requests/smoke.jsonl`; their answers are not study data.

1. Print `nvidia-smi`, `df -h /tmp /kaggle/working`, `free -g`, `nproc`.
2. Install `zstd`, then Ollama 0.40.16 with the documented command; start one server on GPU 0; print the version.
3. Pull `qwen3:8b` and `sailor2:8b`; pull the Vistral base file and create the tag from the registered spec;
   check all pins; record pull times and the VRAM share from `/api/ps`.
4. 20 questions per model at 512 tokens with log-probabilities: seconds per request, tokens per second in and
   out, errors.
5. Five of them again at 128 tokens: the text must equal the first 128 tokens of the 512-token answer.
6. Five of them again unchanged: the text must be identical.
7. Write `smoke_report.json` and `env.json`; remove the tags; exit 0. `kaggle quota` before and after shows
   how two GPUs are charged.

Go on only if: all pins pass; the models are fully in VRAM; no errors in 60 requests; step 6 identical for
every model; and the measured speed projects FRU-1 at or below 9 hours. Step 5 failing switches every cell to
128 tokens. Step 2 or 3 failing ends the Kaggle route (section 5.7).

### 5.5 Sessions and calendar

| Day | Step | GPU |
|---|---|---|
| 23 to 24 Dec | Write builder, runner, gate, kernel, analysis and tests; dry run; hash the inputs | none |
| 24 Dec | S0, after the author's go-ahead | 0.4 h of this week's quota |
| 25 Dec | Addendum text with hashes and the measured speeds; author approves the EX wording and deposits on OSF (the same deposit can carry the extension's secondary analyses, which also need a filing before 10 January) | none |
| 26 Dec (quota refresh) | **S1**: format check, then per model the queue of FRU-1 with B1, then the 60 duplicates. `--max-minutes 600`. 4,407 requests: typical 2.9 h, worst 10.5 h | from the new 30 h |
| 27 Dec | **S2**: B2, then B3 if the rule allows. `--max-minutes 600`; a continuation session if needed | |
| 28 to 29 Dec | Grading by code; extraction agent for flagged answers; AI label audit of A6; analysis run once | none |
| 30 Dec | Numbers through the registry; text in Appendix 6 and 8; `make verify` | none |

Every session's hours go to `docs/LOG.md` (project rule 8). No session is pushed while the previous one runs.

### 5.6 What is cut when time runs out

Before S2, project its hours from the seconds per request measured in S1. Launch a block only if the projected
total of all sessions stays at or below 18 hours (2 hours kept in reserve), counted the way Kaggle charges
(per session hour or per GPU hour; S0 shows which).

Cut order, first to go first: (1) B3 English; (2) B3 Vietnamese; (3) B2; (4) the A6 audit sample; (5) B1.
Never cut: the 3,690 requests of FRU-1. If S1 itself does not finish, it continues by whole atoms in the next
session. A model still incomplete on 5 January 2027 is named, and the analysis runs on the complete models.

### 5.7 If Kaggle cannot serve the registered tags

Use the registered Modal runner unchanged on A10G from 1 January (free credit renewed; cap not raised):
requests marked `stage: main`, hashes registered through the addendum, atoms kept together within a chunk.
FRU-1 is 1,210 requests per model. From the cost table of `infra_modal.md` (0.73 USD at 500 and 1.64 USD at
2,000 short requests per model): 0.43 + 0.61 × 1.21 ≈ **1.2 USD**; with B1, 1,449 per model ≈ **1.3 USD**;
upper figures at the main-study mix: 1.7 and 2.0 USD. Smoke 0.6 and reserve 1.0 leave this inside the 6.10 USD
of headroom. B2 and B3 are not run on Modal. On A10G the bridge is no longer needed, but the in-job A0 and A1
cells stay, because outputs differ between containers.

---

## 6. Risks

- **Technical.** Ollama install or registry access may fail inside a Kaggle container; the Vistral tag may get
  an unregistered manifest; T4 speed is unmeasured; the 512-token limit lengthens the runs of models that
  ramble; whether Kaggle keeps output after a timeout is unverified (the runner ends itself before that).
- **One wording.** EX is one sentence written by an AI agent. A null result says that this instruction did not
  help these three models, not that no instruction can. The text must say exactly that.
- **Hardware of record.** New cells are on T4, the main study on A10G. All contrasts are within session; the
  bridge is reported whatever it shows; no T4 cell is pooled with an A10G cell.
- **Vignettes.** Templated, one setting, 7 of 100 judged unacceptable by an AI audit, and the manuscript now
  says no result depends on them. Running A6 means rewriting that sentence and carrying the flaws as stated
  limits. No person read the vignettes.
- **Grader on vignette answers.** Not validated there; the audit of 90 answers uses AI reference labels.
- **Reading as a rescue.** FRU-1's hypothesis agrees with the paper's message, so a result in its favour can
  look arranged. Protection: margin borrowed from a registered one, fixed sentences for all three outcomes,
  the plan on OSF before the first study request, results printed whatever their direction. FRU-2 was cut by
  a registered rule and is revived after the results were seen; protection: inputs frozen in October, no new
  text, label "exploratory", no change to any sentence about H1.
- **What neither experiment does.** Nothing here answers F1, M2, M3 or M8. The frozen abstract of the long
  version does not change; the short version has 18 words of room, so a result needs a cut elsewhere.
- **No physician took part**, and nothing in these designs may be described as clinical review.

---

## 7. What the author has to do

1. Decide: FRU-1 only, or FRU-1 with FRU-2 (and whether B3 is wanted at all).
2. Approve or change the EX sentence.
3. Allow the smoke test (a private kernel and about 0.4 h of quota).
4. Deposit the addendum on OSF before S1. Without the deposit both experiments are exploratory.

---

## 8. Tool facts and their status

| Fact | Status | Source |
|---|---|---|
| Ollama 0.40.16 returns log-probabilities "of the output tokens"; `top_logprobs` 0 to 20 | verified today | https://raw.githubusercontent.com/ollama/ollama/v0.40.16/api/types.go |
| A fixed Ollama version is installed with `curl -fsSL https://ollama.com/install.sh \| OLLAMA_VERSION=<v> sh` | verified today (the page's example uses another version number) | https://raw.githubusercontent.com/ollama/ollama/v0.40.16/docs/linux.mdx |
| Kaggle kernel metadata: `is_private` defaults to true, `enable_gpu` and `enable_internet` to false; `machine_shape` takes `NvidiaTeslaT4`; `dataset_sources`, `kernel_sources` exist | verified today | https://raw.githubusercontent.com/Kaggle/kaggle-cli/main/docs/kernels_metadata.md |
| Kaggle quota 30 h, refresh 26 December; CLI commands and flags | taken from `infra_kaggle.md` (measured there) | not rechecked by me |
| Session length 12 h; scratch disk; quota charged per session or per GPU; output kept after timeout | unverified | `infra_kaggle.md` section 7 |
| Ollama installs and pulls inside a Kaggle container | unverified | settled by S0 |
| Seconds per request on T4 for the three models; equality of a 128-token answer with the first 128 tokens of a 512-token answer | unverified | settled by S0 |
| Standard errors used for the power statements | assumptions | Addendum 6 section 4 for the 0.013; the rest is mine |
