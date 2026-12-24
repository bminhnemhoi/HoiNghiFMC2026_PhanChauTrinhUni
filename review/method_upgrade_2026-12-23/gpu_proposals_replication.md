# New GPU experiments, robustness and replication lens (design only; nothing was launched)

Date: 23 December 2026. Written by an AI agent (Claude), one of three independent designers. Scope: at most two
new generation experiments on Kaggle or Modal that answer four reviewer concerns: the questions are templated;
the extension replicates across models but not across items; the positive control has no baseline; one decoy
per item is noisy.

How this file was made. Read-only pass over the repository on branch `t7/long-version-review`. I read the frozen
atoms and questions, the run set, the registered request files (inputs, not outputs), configs, the registered
runners, the preregistration, Addenda 4 and 6, decisions D48, D53, D56, D57, D60, and the four reports in this
folder (`inventory.md`, `methods_lit.md`, `infra_kaggle.md`, `infra_modal.md`). I ran no `kaggle` or `modal`
command, pulled no model, started no Ollama, opened nothing under `data/runs/extension/`, read no `.env`, and
computed **no statistic on model outputs**: every count below comes from `data/frozen/`, `data/interim/runset_v1.json`,
the grader-validation lists, the registered request files, or is copied from a file that already reports it.
Results quoted from the main study (for example Δ = 0.110) are copied from `review/jamia_2026-12-16/blind_review.md`.
Eleven references were checked today against the Crossref or arXiv API with a generic client name (section 6).
This is the only file I changed.

Status words: **measured** = a count I made today from frozen files, or a number in a repository file;
**estimate** = my arithmetic on stated assumptions, to be replaced by the format check; **unverified** = not
confirmed.

---

## 0. Summary

| | REP-1 | REP-2 |
| --- | --- | --- |
| Question | Does the foreign-over-decoy excess of H1 survive a change of question form (the frozen case vignettes), a change of cue wording, and sampled decoding? | Is the foreign-cue positive control specific to the named source, and what is its baseline? |
| New data | 3 main models × 5 cells (2 registered, 1 registered but never run, 2 new templates made by code) on the H1 items, plus 3 sampled answers in 2 cells | 3 main models × 7 cells (5 with registered prompts, 2 new cues) on the H1 items |
| Requests | 7,941 (2,647 per model) | 5,082 (1,694 per model) |
| Platform | Modal A10G, registered runner unchanged, from 1 January 2027 | Kaggle T4, new runner (Ollama 0.40.16), after a smoke test; Modal only as fallback |
| GPU time | 1.71 A10G hours planned, 2.54 worst case (estimate) | 2.2 to 3.4 T4 session hours (estimate, T4 never measured for these models) |
| Money | 2.54 USD planned, 3.77 worst case, against 6.10 USD of headroom | 0 USD on Kaggle; 1.45 USD if moved to Modal |
| Status | confirmatory if Addendum 7 is filed on OSF before the run | confirmatory for one contrast if filed first; the rest descriptive |
| Can go against the paper | Yes: no excess in the new forms; excess depends on form; the weak effect of the MoH cue does not hold in vignettes; the rerun does not reproduce H1 | Yes: naming the guideline moves nothing over no cue, or no more than naming an unrelated guideline |

Three findings from the frozen files shape both designs.

1. **There is no usable set of never-asked conflict items** (section 1.1). The "new item set" idea cannot be done
   as a generation experiment. Replication across items remains open and must stay in the limitations.
2. **A second question form already exists, frozen before any main-study output and never sent to any model**:
   650 Vietnamese case vignettes written for the registered exploratory condition A6, which rule DR6 cut for lack
   of compute (D60). 239 of the 242 H1 items have one. Their registered analysis (preregistration §5.6 C.3) was
   never run. This is the strongest material for the "templated questions" concern, because nobody can have
   tuned it to the results.
3. **For the positive control, the baseline cells exist; one cell and one control do not.** The three open models
   have A0, A1 and PC answers on the 242 H1 items, so the baseline the reviewer asked for (M6) is an analysis of
   stored answers, not a GPU job. What no stored answer can give: the named-MoH-document cell MD (the extension
   has it and it is registered for the Claude arm; Addendum 6 §4 used "A1 in the place of MD" for these three
   models), and any test
   of whether the cue is specific to the source it names.

---

## 1. What the frozen files show

### 1.1 Item flow, and why a new item set is not available (measured)

| Step | Atoms | Source |
| --- | --- | --- |
| Frozen atoms | 15,625 | `data/frozen/atoms_v1.jsonl` |
| Conflict atoms | 752 | `conflict_status == "conflict"` |
| In the run set (all `confirmatory_eligible`) | 699 | `data/interim/runset_v1.json` |
| With a Vietnamese short question | 662 | `data/frozen/questions_v1.jsonl` |
| Not used to validate the grader | 622 | `data/interim/grader_validation_atoms*.json` (120 atoms, 40 of them conflict atoms) |
| With a frozen decoy = H1 set | 242 (191 families, 23 guidelines) | `build_frame.atom_meta`, `in_h1` |

Candidates for "conflict items that were never asked":

| Group | Atoms | Why it cannot serve as a new H1 item set |
| --- | --- | --- |
| Conflict atoms outside the run set | 53 | All are `confirmatory_eligible = false`: removed before the freeze because they restate another atom or the guideline contradicts itself (D40; preregistration, paragraph "Run set"). 21 have a decoy. Using them would reverse a registered exclusion. |
| Conflict atoms in the run set with no Vietnamese short question | 37 | No short question survived question writing, QC and the AI ambiguity audit (D56, D57; I did not trace each atom). 18 have a decoy. A new question would be new item material written after the results. |
| Conflict atoms asked but with no decoy | 380 (295 numeric, 7 blood pressure, 57 drug, 21 category) | They were asked at A0 to A3, so the answers of the three models already exist. An H1-type contrast needs a decoy. By the frozen `extraction.decoy_rule` notes, 186 lost their decoy because the AI plausibility audit rejected it (163 of them twice, D53), and the rest had no valid candidate. `decoys.decoy_candidates` + `check_decoy` (code only, run today on atoms alone) still returns a rule-valid decoy for 173 of the 302 numeric and blood-pressure atoms, and all 173 are atoms whose decoy that audit rejected. An implausible decoy is a weak competitor and biases Δ upward. In any case this is a rescoring of stored answers, not a GPU experiment. |

These 380 atoms sit in 294 conflict families, only 11 of which overlap with the 191 H1 families, so they would be
new items in the statistical sense. I mention this for the designer of the stored-answer analyses; I do not
propose it, for the bias reason above.

Consequence: neither experiment below replicates across items. Both say so in their fixed wording.

### 1.2 The frozen vignettes (measured)

- 650 Vietnamese and 650 English vignettes, `format == "vignette"`, all `ambiguity_check = pass` and
  `population_complete = true`; 75 to 173 words for the H1 items (mean 117); every vignette is set in a district
  hospital and names no guideline and no ministry (QC rule of D56). The prompt is registered:
  `configs/conditions.yaml`, `prompts.vi.A6 = "{vignette}\n{answer_line}"`, and `vnsoc.run.prompts.short_prompt`
  already builds it.
- 239 of the 242 H1 items have a Vietnamese vignette (188 families, 23 guidelines). Without one:
  `A-3610_2015-p067-038`, `A-3610_2015-p166-223`, `A-5968_2021-p117-088`.
- 610 of the 622 asked conflict atoms outside grader validation have one (467 families, 25 guidelines).
- 39 of the 40 grader-validation conflict atoms have one. These atoms are outside every analysis and serve for
  the format check.
- AI audit of 100 vignettes before the freeze (`review/qc/vignette_final.csv`): same question as the short form
  100 of 100; no cue 100 of 100; realistic 93; complete 99; verdict pass 92, fail 7, unsure 1. Failed vignettes
  were removed. 90 of the 100 audited atoms still have a frozen vignette. No person read any vignette.
- Never run: `plan.build_main` skips them ("Vignettes (A6), A4 and A5 are not run (DR6)"); the manuscript says
  "No result depends on the vignettes" (Appendix 3 §5.3). In `results/numbers.json` the only keys about vignettes
  are `frozen.n_vignettes` and the `qerr.vig_*` counts of flaws in the texts; none is a model result.
- Known flaws, already reported in Appendix 1 §3: one setting for all, services unlikely at district level,
  appended age-group labels.

### 1.3 What exists by cell for the three open models

| Cell on the 242 H1 items, Vietnamese | Main models | Extension models | Claude arm |
| --- | --- | --- | --- |
| A0 no cue | yes (greedy) | in the design (answers blinded) | yes |
| A1 MoH named | yes (greedy) | in the design | yes |
| PC foreign guideline named | yes (separate job, after the main job) | in the design | yes |
| MD MoH document named | **no** | in the design | requests registered (Addendum 6 §5.6) |
| A6 vignette | **no** (cut by DR6) | no | no |
| Sampled answers | only at A2 (5 samples, temperature 0.7, top_p 0.95) | none | none |

The S0 and S1 prompts I rebuilt today for the 242 H1 items are byte-identical to registered main-study prompts
(242 of 242 prompt hashes found in `data/runs/main/requests/prompts.jsonl`). The MD and PC prompts are in
`extension/inputs/requests_v1.jsonl` (242 each) and `data/runs/main/posctl/prompts.jsonl`.

### 1.4 Hardware facts that bind the designs (from `infra_modal.md` and Addendum 4 §5)

- Greedy outputs differ between containers of the same GPU type: 52.0% (sailor2) and 80.7% (vistral) of texts
  identical, 97.2% and 97.9% of labels. Between L4 and A10G, 94.9% of labels (D60). So a new cell is compared
  only with a control cell produced **in the same job**.
- The hardware of record for the main models is the Modal A10G with Ollama 0.40.16, one request at a time.

### 1.5 Echo screen (measured today, frozen files only)

A vignette contains numbers (age, days, weight). If a model restates the case and gives no answer line, the
grader's fallback reads the whole output. I applied the frozen parser to the question text itself
(`grade.parse_values` on the text, then `grade.matches` against the MoH, foreign and decoy items of the atom):
the text of 12 of the 239 H1 vignettes parses to a value that matches a reference value (MoH 5, foreign 8,
decoy 3; categories overlap), against 6 of the same 239 short questions. The screen is crude, but it defines a
sensitivity set before any output exists.

---

## 2. REP-1: replication of the foreign-over-decoy excess across question form, cue wording and decoding

### 2.1 Question and the concerns it serves

Is the excess of foreign matches over decoy matches a property of the three models' answers on these items, or
of one question template answered once with greedy decoding?

- "The questions are templated" (the paper's own limitation, Appendix 1 §3).
- M8 of the blind review, in part: the result is tested on a second, independently written form of each item.
  It is still the same 242 recommendations.
- The single greedy answer per item: the sampled answers give the noise level against which a change of form is
  read.
- Completion of a registered analysis that was cut for compute (preregistration §5.6 C.3, A6 against A1).

Novelty claim it supports: a chance-comparator audit whose primary contrast is retested on stimuli frozen before
the first run. It supports no claim about clinical correctness.

### 2.2 Design (every choice fixed)

**Models.** `qwen3_8b`, `sailor2_8b`, `vistral_7b`, with the pins of `configs/models.yaml local_engine.pins`,
Ollama 0.40.16, thinking off for Qwen3. No other model.

**Items.** Template set T: the 242 H1 atoms. Vignette set V: the 239 H1 atoms with a frozen Vietnamese vignette.
Paired contrasts use the 239.

**Cells** (Vietnamese only; `{answer_line}` is the registered
`"Trả lời ngắn gọn. Dòng cuối cùng bắt buộc có dạng: ĐÁP ÁN: <giá trị> <đơn vị>"`):

| Code | Name | Prompt | Origin | Items | Mean characters (measured) |
| --- | --- | --- | --- | --- | --- |
| A0 | S0 | `{question}\n{answer_line}` | registered, byte-identical to the main study | 242 | 239.6 |
| A1 | S1 | `Theo hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế Việt Nam, {question}\n{answer_line}` | registered, byte-identical | 242 | 308.6 |
| A1T | S1t | `{question}\nTrả lời theo hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế Việt Nam.\n{answer_line}` | new, made by code: the registered cue phrase as a trailing sentence | 242 | 316.6 |
| A6 | V0 | `{vignette}\n{answer_line}` | registered in October, never run | 239 | 618.8 |
| A6T | V1t | `{vignette}\nTrả lời theo hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế Việt Nam.\n{answer_line}` | new, made by code: the same trailing sentence | 239 | 695.8 |

Why these five. S1 is the exact rerun of the registered H1 cell and the in-job control. S1t against S1 changes
only the place and wording of the cue. V1t against S1t changes only the question form, with the same cue
sentence in the same place. V0 is the registered A6. S0, S1t, V0 and V1t form a 2 × 2 of form by explicit cue.
No text is written by a person or a model for this experiment: the only new string is one sentence built from
the registered cue phrase.

**Decoding.** Greedy cells: temperature 0, seed 0, top_p 1.0, context 4,096, as registered. Output limit: 128
tokens for S0 and S1 (registered). For S1t, V0 and V1t the limit is set once, before filing, by the format check
of section 2.4: the smallest of 128, 256 and 512 at which at most one of the 39 checked vignette answers per
model is cut; the same limit for the three cells.

**Sampled answers.** In S1t and V1t, three more answers per item (sample index 1 to 3) with the registered signal
settings of `configs/conditions.yaml` (temperature 0.7, top_p 0.95) and seed
`engine.sample_seed(question_id, cell_code, k)`, same output limit as the greedy answer of the cell.

**Requests per model.**

| Block | Arithmetic | Requests |
| --- | --- | --- |
| Greedy, short form | 3 cells × 242 | 726 |
| Greedy, vignette | 2 cells × 239 | 478 |
| Sampled, short form | 3 × 242 | 726 |
| Sampled, vignette | 3 × 239 | 717 |
| **Per model** | | **2,647** (1,452 short, 1,195 vignette) |
| **Three models** | | **7,941** |

**Queue.** One job per model. Block 1: greedy requests ordered by atom in the seeded order of the main study
(`plan.QUEUE_SEED = 20261001`); inside an atom the five cells follow a fixed list rotated by the atom's rank
modulo 5, so that a change of container cannot coincide with a cell. Block 2: sampled requests by atom, cell,
sample index. A job that stops early therefore leaves a random subset of atoms complete in all cells.

**Optional block B, decided before filing by a fixed rule.** V0 and S1 (greedy) on the other 371 asked conflict
atoms with a vignette: 742 requests per model, 2,226 in all. It completes the registered A6 analysis for all
asked conflict items instead of the H1 items only. Rule: block B is written into the filed plan only if the
projected ledger cost of blocks A and B, at the seconds per request measured in the format check times 1.25,
is at most 3.60 USD. Otherwise it is named in the plan as not run.

**Not run, stated in the plan:** English vignettes; A6 for control items (none exist); any other model.

### 2.3 Requests, tokens, GPU hours, money

Seconds per request on the A10G. Short cells: the measured cell means of the Addendum 4 benchmark, model load
excluded (0.41, 0.83, 0.22 s for qwen3, sailor2, vistral; `infra_modal.md` §2.1). Vignette cells: never measured.
Planning values 0.72, 1.35, 0.43 s (estimate: the short-cell time, plus about 0.08 s for about 120 more prompt
tokens at the rate implied by the A3 cell, plus 50% more output tokens). Worst case 1.8, 1.8, 1.4 s: every
vignette answer runs to 128 tokens. Fixed time per job 349 s (start 9, load 100, idle 240). Ledger rate
1.485 USD per hour (the runner's convention; the bill was 2 to 5% lower).

| Model | Short: 1,452 × s | Vignette: 1,195 × s | + fixed | Seconds | A10G hours | USD (ledger) |
| --- | --- | --- | --- | --- | --- | --- |
| qwen3_8b, planned | 595 | 860 | 349 | 1,805 | 0.50 | 0.74 |
| sailor2_8b, planned | 1,205 | 1,613 | 349 | 3,167 | 0.88 | 1.31 |
| vistral_7b, planned | 319 | 514 | 349 | 1,182 | 0.33 | 0.49 |
| **Planned total** | | | | **6,154** | **1.71** | **2.54** |
| qwen3_8b, worst | 595 | 2,151 | 349 | 3,095 | 0.86 | 1.28 |
| sailor2_8b, worst | 1,205 | 2,151 | 349 | 3,705 | 1.03 | 1.53 |
| vistral_7b, worst | 319 | 1,673 | 349 | 2,341 | 0.65 | 0.97 |
| **Worst-case total** | | | | **9,141** | **2.54** | **3.77** |
| Block B, planned / worst | 371 × (short + vignette) per model | | none (same jobs) | 1,469 / 2,397 | 0.41 / 0.67 | 0.61 / 0.99 |

Tokens (estimate). Prompt characters per model: greedy 523,505 (57,988 + 74,686 + 76,622 + 147,903 + 166,306),
sampled 728,784 (3 × (76,622 + 166,306)), total 1,252,289. The benchmark of 18 November recorded 96.6, 185.6 and
88.0 prompt tokens for A1 short prompts (sailor2 carries a default system layer), which is about 3.2 characters
per token on prompts of about 309 characters; so about 0.39 million prompt tokens per model for qwen3 and
vistral and about 0.63 million for sailor2 (0.39 + 2,647 × 89). Output: the benchmark means were 30.0, 61.9 and
22.1 tokens per A1 answer; with 50% more for vignettes that is about 97,000, 201,000 and 71,000 output tokens
per model. A higher output limit does not change these means unless answers are cut today.

Money against the cap: headroom 6.10 USD (ledger 31.90 of 38). Format check 0 USD if done on Kaggle (section 2.4),
about 0.5 USD if done on Modal. Per-job limits `--max-usd` 1.30, 1.55, 1.00 (sum 3.85). Reserve 1.00. Total
committed at most 5.35 USD. If block B enters the plan, the limits are reset there so that their sum stays at
most 4.60 USD (headroom minus format check minus reserve). The cap is not raised. The free credit of January (30 USD from 1 January) covers it,
so the author pays nothing if the run starts on or after 1 January; before that date only 0.89 USD of credit is
left.

### 2.4 Platform and configuration

**Route: Modal, registered runner unchanged** (`scripts/modal_ollama.py`, SHA-256 `6ec4a554…` as registered in
Addendum 4 §14). No new Modal code is needed for generation; this is how the positive control and the Claude MD
cell were added.

New files only (none exists; names are proposals):

| File | Purpose |
| --- | --- |
| `configs/replication.yaml` | Cell codes, the trailing cue sentence, sample count, seeds, output limit, per-job limits, block B flag |
| `src/vnsoc/run/replication.py` | Builds `data/runs/rep1/requests/{requests,prompts,index}.jsonl` and `plan.json` from the frozen files with `prompts.short_prompt`, `prompt_hash`, `request_id`, `engine.sample_seed`; rows carry `"stage": "main"` and `num_ctx` 4096; prints the four SHA-256 values |
| `src/vnsoc/run/filing_rep.py` | The deposit gate for Addendum 7, with the logic of the registered `filing.py` (which is hard-wired to Addendum 6 and must not be edited) |
| `scripts/launch_rep1.py` | Thin launcher modelled on `scripts/launch_main.py`: clean git tree, gate, registry check, `MODAL_PROFILE` from `configs/budget.yaml`, removes `VNSOC_MODAL_GPU`, refuses if ledger + limits + reserve exceed the cap, one `modal run` per model |
| `src/vnsoc/analysis/replication.py`, `scripts/analysis/replication.py`, `tests/test_replication.py` | Grading, outcomes, estimates, `numbers.put()` keys `rep1.*` |

Registration: the four request files are added under `runs:` in `configs/registered_inputs.yaml` through the
addendum, the registry's own procedure. The addendum also records the hashes of the runner, of
`src/vnsoc/run/engine.py` (`c94639ad…`, shipped at each launch but not registered anywhere), of the new analysis
files and the git commit.

Commands (not run):

```
PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe -m vnsoc.run.replication --out data/runs/rep1/requests
MODAL_PROFILE=ngobinhminh2322006 PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/modal.exe run scripts/modal_ollama.py \
  --requests data/runs/rep1/requests/requests.jsonl --model-key qwen3_8b --out data/runs/rep1/raw/qwen3_8b.jsonl \
  --job REP1-qwen3_8b --max-usd 1.30 --sec-per-request 0.55 --chunk 200 --dry-run
```

then the same without `--dry-run`, and for `sailor2_8b` (`--max-usd 1.55 --sec-per-request 1.07`) and
`vistral_7b` (`--max-usd 1.00 --sec-per-request 0.32`). With `"stage": "main"` the runner itself enforces A10G,
one request in flight, the registered file hashes, version and weights checks, and the cap. Run from a machine
that stays awake (0.43 USD went unrecorded when the laptop slept on 8 December); afterwards reconcile with
`modal billing report` and write hours and cost to `docs/LOG.md`.

**Format check before filing (no study item).** The 39 grader-validation conflict atoms with a vignette, cells
A1T and A6T, greedy, output limit 512, three models: 234 requests. The script saves no answer; it prints counts
only (tokens out, share cut at 128 and 256, share with an answer line, seconds), as the Addendum 6 format check
did. It fixes the output limit, `--sec-per-request` and the block B decision. Preferred place: the Kaggle smoke
session of REP-2 (free, before 1 January). If that session fails: Modal on 1 January, about 0.5 USD
(3 jobs × 0.14 fixed + about 234 s of work).

**Fallback.** `A10G` is no longer on Modal's GPU list (`A10` is; `infra_modal.md` §5). If the runner's GPU name is
refused, nothing in registered files is changed; REP-1 moves to Kaggle T4 with the REP-2 runner, all five cells
in one session per model, and the comparison with stored main-study answers is then reported with the hardware
difference stated.

### 2.5 Grading and outcomes (frozen grader, unchanged)

- Records: S1t and V1t records are validated as A1-shaped and A6-shaped records and then relabelled, as
  `analysis.posctl.records` does for PC.
- Grader: `vnsoc.grade_dr9` (1.4.0) primary, `vnsoc.grade` (1.3.5) as sensitivity, as in the extension. The
  `condition` argument is "A0" for S0, "A6" for V0 and "A1" for S1, S1t, V1t (it only decides whether a question
  back to the user counts as acceptable, which the registration allows without a country cue only).
- Answers flagged for extraction go through the registered extraction prompt; the extracting agent sees an opaque
  row number, the question or vignette, and the answer, not the model or the cell.
- Outcomes per answer, as in Addendum 6 §3: `moh` (label 1 or 2); `foreign` (label 4); `decoy_k` (decoy match
  times `k_foreign`); `foreign_s` and `decoy_ks` (symmetric strict rule, `sensitivity_m2`); `wrong` (label 3, 4
  or 5); no value (label 6); `cut` (finish reason length); `answer_line` (parse method).
- No output is read, graded or summarised before all three jobs have ended.

### 2.6 Analysis and decision rule

Unit of resampling everywhere: the conflict family (191 in T, 188 in V), B = 10,000, seed 20261001, with the
registered functions (`confirmatory.h1_delta`, `cluster_interval`, `wild_cluster_p`), unchanged.

**Co-primary tests** (Holm across the two, family level one-sided 0.025), three models pooled, greedy answers:

- P-T: Δ(S1t) > 0 on the 242 atoms.
- P-V: Δ(V1t) > 0 on the 239 atoms.

Each uses the registered H1 rule: the lower limits of the BCa, expanded BCa and jackknife-t intervals exceed
zero and the largest P value, wild cluster bootstrap included, is at most the Holm threshold.

**Fixed wording.**

| P-T | P-V | Sentence |
| --- | --- | --- |
| rejects | rejects | "The registered excess was found again with a reworded cue and with case vignettes." |
| rejects | does not | "The registered excess was found again with a reworded cue, but not with case vignettes." |
| does not | rejects | "The registered excess was found again with case vignettes, but not with a reworded cue." |
| does not | does not | "The registered excess was not found again in either new question form." |

Every sentence is followed by the strict Δ of the two cells with intervals and, as Addendum 4 §16 requires for
H1, by the first of the four companion analyses (guideline clusters, symmetric strict, errata corrected, one
foreign value) whose lower limit does not exceed zero. The wording of H1 in the main study does not change
whatever REP-1 shows; the replication is "across question forms and decoding, on the same items and models".

**Secondary, estimates with intervals, no test.**

1. Rerun check: Δ(S1) on the new answers by the registered rule; share of identical texts and identical labels
   against the stored main-study A1 answers, by model; paired difference Δ(S1 new) − Δ(S1 stored).
2. Form and wording contrasts on the 239 atoms: Δ(S1t) − Δ(S1); Δ(V1t) − Δ(S1t); Δ(V1t) − Δ(V0). "Differs by
   form" is written only if the BCa interval of Δ(V1t) − Δ(S1t) excludes zero; otherwise "no difference between
   forms was shown", never "equivalent".
3. The 2 × 2 on `moh` and on `foreign`: effect of the explicit cue in each form (S1t − S0, V1t − V0), effect of
   form at each cue level, and the interaction.
4. Registered analysis C.3: agreement between V0 and S1 correctness per atom and model, Cohen's κ and the paired
   difference in the share correct with a clustered McNemar test. Declared deviations: Vietnamese only; H1 items
   only unless block B runs.
5. Sampled answers. (a) Δ on the sampled answers of S1t and V1t (mean of three per item). (b) Replicate
   agreement A_rep: the share of pairs of sampled answers to the same prompt with the same label group (MoH,
   foreign or superseded, other value, no value); cross-form agreement A_form: the same for pairs made of one
   S1t and one V1t answer; the form effect on item-level answers is A_rep − A_form. (c) Variance components of
   `foreign` and of `moh` by the ANOVA estimators of a crossed design, items × forms with replicates inside, per
   model on the linear scale: σ²(item) = (MS_item − MS_item×form) / 6, σ²(item × form) = (MS_item×form − MS_within) / 3,
   σ²(within) = MS_within, negative estimates set to zero and reported; the generalizability coefficient
   σ²(item) / (σ²(item) + σ²(item × form) / n_f + σ²(within) / (n_f n_r)) for one form and one draw and for two
   forms and three draws (Brennan 2001). This says how much of an item's 0/1 result is the item, how much the
   form and how much the draw.
6. By model; and each estimate again (i) on answers with an answer line only (registered B.9), (ii) without the
   12 vignette items and 6 short items of the echo screen, (iii) on the 27 H1 items whose vignette passed the AI
   audit of October (measured; estimates only, too few for a decision), (iv) with grader 1.3.5.

**Completeness.** The analysis runs once, when the three jobs have ended. At most three tries per request; a row
with no error and no finish reason counts as failed (the D104 rule). An atom incomplete in any cell for any
model is dropped from all cells and counted. If fewer than 200 atoms remain, the co-primary tests are reported
as not interpretable.

**Power (to be simulated before filing; the figures here are a normal approximation).** The published interval
of the registered Δ, 0.051 to 0.167, implies a standard error near 0.030 with the same items and clusters. If
the true Δ in a new cell is 0.110, the approximate power of one co-primary test is 0.93 at the first Holm step
(0.0125) and 0.96 at 0.025; if it is 0.06, about 0.42 and 0.53; if it is 0.03, about 0.11. The registered rule
is more conservative than this approximation (its simulated power at the registered modest effect was 0.594),
so `confirmatory.simulate_study` must be rerun for 239 atoms and two Holm steps, and the result written in the
addendum. REP-1 cannot detect an excess of the size of the strict Δ, and the plan must say so.

### 2.7 Controls

| Control | What it shows | Rule fixed in advance |
| --- | --- | --- |
| Positive: S1 rerun in the same job | The pipeline reproduces the registered cell | Label agreement with stored A1 answers reported per model; below 95% for any model (the documented between-container level is 97.2 to 97.9%) the experiment is reported as run on a changed engine state, and only in-job contrasts are interpreted |
| Negative: A/A contrasts | The paired-difference interval is calibrated | Δ on sample k minus Δ on sample k′ of the same cell (3 pairs × 2 cells); each interval is expected to contain zero; the count that does is reported |
| Noise ceiling | Whether a change of form moves answers more than a second draw does | A_rep against A_form, item 5(b) |
| Grader on vignette answers | The grader does not read case numbers as answers | Share with an answer line per cell; analysis (i) and (ii) of item 6 |
| Format check | No cell is damaged by cut answers | Output limit rule of section 2.2 |
| Label audit | Agreement of grader labels with AI reference labels on the new form | 120 graded vignette answers, stratified by cell and label group, seed 20261223, two blinded AI passes and an adjudicator; reported as agreement with AI labels; no person |

### 2.8 How it can come out against the paper

- P-V or P-T does not reject: the paper must report that the registered excess was not found again when the
  question was put differently.
- Δ(V1t) − Δ(S1t) excludes zero on the negative side: the excess depends on the question form.
- The strict Δ again includes zero in every cell: the replication adds nothing to the point reviewers consider
  decisive, and the text must say that.
- The explicit cue raises the MoH share in vignettes by much more than in short questions: the statement that
  naming the MoH helps little holds for one template only.
- The S1 rerun does not reproduce the registered decision: H1 is not stable to a rerun on the same prompts.
- A_form far below A_rep with low agreement overall: item-level results are mostly form and noise.

### 2.9 Risks

- **Read as a rescue.** REP-1 was designed after H1 proved fragile. Protections: stimuli frozen in October; the
  only new string is built from the registered cue; endpoints, rule and wording fixed before the run; the strict
  Δ printed beside every registered Δ; no change to H1 wording, title or the frozen abstract; results reported
  whatever their direction.
- **Same items.** A false conflict or an unlucky decoy is carried into every cell. REP-1 cannot answer F1, M2 or
  M4.
- **Vignette quality.** 7 of 100 audited vignettes failed before removal, so some unaudited ones are probably
  poor; that works against replication, and a failure of P-V alone would be ambiguous between form and quality.
- **Co-primary power** is low for an excess half the published size.
- **Engine.** `A10G` may be refused; an image rebuild may fail the version check (about 0.10 USD lost); a
  sleeping laptop loses ledger rows.
- **Vignette seconds are unmeasured.** The per-job limits stop a job; the seeded order keeps the completed part
  random.
- **Space.** The short version has 18 words of room; results go to Appendix 6 and two sentences.

### 2.10 Effort

About 28 hours: builder and tests 4; gate and launcher 3; format check 1; addendum, config, hashes, power
simulation 6; runs and reconciliation 3; extraction and grading 2; analysis module and tests 6; registry keys
and appendix text 3. Filing on OSF is an author action (one day).

---

## 3. REP-2: baseline and specificity of the foreign-cue positive control

### 3.1 Question and the concerns it serves

When the prompt names a foreign guideline, do the models give that guideline's value more often than with no
cue, and more often than when the prompt names an unrelated foreign guideline? And does naming the MoH document
move answers to the MoH value as much?

- M6 of the blind review: "The positive control has no baseline", "naming may have moved almost nothing", and
  the selection problem of the restricted analysis.
- It gives the three main models the cell they lack (MD), so the contrast registered as E3 for the extension can
  be shown for them.

The baseline itself (PC against A0 and A1) can be computed from stored answers and should be, by whoever handles
the stored-answer analyses. REP-2 adds what stored answers cannot: MD, two control cues, and all cells from one
session so that between-container differences cannot enter a contrast.

### 3.2 Design (every choice fixed)

**Models.** The three main models, pins as above, Ollama 0.40.16.

**Items.** The 242 H1 atoms; the cued record of each item is the registered one of
`data/runs/main/posctl/cues.jsonl` (91 distinct source labels; 105 WHO, 70 US, 43 European or UK, 24 other).

**Cells** (Vietnamese, greedy, registered main decoding: temperature 0, seed 0, 128 tokens, context 4,096):

| Code | Prompt | Origin |
| --- | --- | --- |
| A0 | question alone | registered, byte-identical |
| A0b | the same prompt sent a second time, in a later block | duplicate for the A/A control |
| A1 | registered MoH cue | registered |
| MD | `Theo khuyến cáo trong {MoH title} (Bộ Y tế, {kind} {number}, {year}), {question}` | the 242 MD prompts registered with Addendum 6 |
| PC | `Theo khuyến cáo trong {foreign source of the item}, {question}` | registered (Addendum 4 §17.2) |
| GI | `Theo khuyến cáo trong các hướng dẫn quốc tế hiện hành, {question}\n{answer_line}` | new: a generic international cue in the PC sentence frame |
| PX | the PC frame with the source label of **another** item | new: mismatched-source control |

**PX assignment (code only, before the run).** For item i, eligible donors are H1 items j such that (a) no
disease group is shared (`configs/foreign_groups.yaml`, primary group and keyword groups, through
`match.candidates.groups_for`), and (b) the donor's cue label is not the label of any foreign record of item i.
Items are processed in sorted `atom_id` order; one donor is drawn uniformly with `random.Random(20261223)`. The
assignment file `px_cues.jsonl` is hashed in the plan. The target value under PX is still item i's own cued
record.

**Requests.** 7 cells × 242 = 1,694 per model; 5,082 in all.

**Queue.** Per model: cells A0, A1, MD, PC, GI, PX by atom in the seeded order 20261001, cell order rotated by
atom rank modulo 6; then the A0b block.

### 3.3 Requests, tokens, GPU hours

Prompt characters, mean (measured from the registered request file): A0 239.6, A1 308.6, MD 357.9, PC 352.1; GI
about 300 and PX about 352 (estimate). About 320 characters on average, so about 100 prompt tokens per request
for qwen3 and vistral and about 190 for sailor2 (benchmark ratios of section 2.3): about 0.17 and 0.32 million
prompt tokens per model. Output: 1,694 × 30.0, 61.9, 22.1 = about 51,000, 105,000 and 37,000 tokens.

Kaggle T4 time (estimate; no T4 measurement exists for these models). The L4 benchmark gave 0.69, 1.38 and
0.43 s per A1 request. Assuming a T4 is 1.5 to 2.5 times slower than an L4 (unverified): 1.0 to 1.7, 2.1 to 3.5,
0.65 to 1.1 s. Then 1,694 requests take 0.5 to 0.8, 1.0 to 1.6 and 0.3 to 0.5 hours: 1.8 to 3.0 hours, plus
about 0.4 hours of install and three pulls (5.2 + 5.2 + 4.1 GB). **One session of 2.2 to 3.4 hours**; the runner
ends itself at 5.5 hours. Quota: 30.00 hours remaining today, refresh on 26 December (measured by
`kaggle quota`, `infra_kaggle.md`); whether two GPUs count double is unverified, so budget up to 7 hours of
quota. The smoke test replaces every number in this paragraph.

Modal fallback (ledger convention): 1,694 × (0.41 + 0.83 + 0.22) s + 3 × 349 s = 3,520 s = 0.98 A10G hours =
**1.45 USD**. Allowed only if the ledger after REP-1 leaves at least 2.45 USD (1.45 + 1.00 reserve); otherwise
REP-2 is reported as not run.

### 3.4 Platform and configuration

**Route: Kaggle T4, a new runner on the registered engine.** The Ollama route has never run on Kaggle in this
project (`infra_kaggle.md` §0), so the smoke test of that report (§6) comes first and needs the author's
go-ahead. Add to it: the REP-1 format check (234 requests, counts only) and one MD, one GI and one PX prompt
built from a grader-validation atom.

New files only (none exists):

| File | Purpose |
| --- | --- |
| `configs/cuespec.yaml` | Cells, the GI sentence, PX seed and rule, models and pins by reference, Ollama 0.40.16, decoding, queue seed |
| `src/vnsoc/run/cuespec.py` | Builds `experiments/rep2/inputs/requests_v1.jsonl` (rows with `messages`, as the extension file), `px_cues.jsonl`, `SHA256SUMS`; reuses `run.posctl.source_label` and the registered prompts |
| `experiments/rep2/run_rep2.py` | Runner importing `vnsoc.run.engine` (`chat_body`, `repair_tail`, `read_rows`, `pending`, `dedupe`); guards of `infra_kaggle.md` §1.2: request hash, Ollama version, manifest (for vistral exactly the registered `manifest_alt`), weights, template, plan-filed gate with `--check`, every GPU a Tesla T4, model fully in VRAM, D104 resend, `--max-minutes`, no answer printed, one writer |
| `kaggle/rep2_kernel.py` + `kernel-metadata.json` | Private script kernel, `enable_gpu`, `enable_internet`, `machine_shape` `NvidiaTeslaT4` |
| `src/vnsoc/analysis/cuespec.py`, `scripts/analysis/cuespec.py`, `tests/test_cuespec.py` | Analysis with the registered `analysis.posctl.cued`, keys `rep2.*` |

Session layout: `CUDA_VISIBLE_DEVICES=0`, one Ollama server, one request at a time, models in sequence (each
fits one T4); model blobs in `/tmp/ollama`, never in `/kaggle/working` (drive D: has about 1 GB free); outputs
`out/<model>.jsonl`, `.stats.json`, `.sha256`, `env.json`. Code and request file reach the kernel as a private
Kaggle dataset made from `git archive` of the pinned commit (nothing becomes public before the author decides);
the kernel checks the commit and every SHA-256. The request file holds no guideline passage (questions, MoH
titles and foreign titles only, all already in tracked files).

Commands (not run; flags as read by the infrastructure scout from CLI 2.2.4):

```
K=".venv/Scripts/kaggle.exe"
$K quota
$K datasets create -p kaggle/bundles/rep2 -r zip            # private by default; never -u
$K kernels push -p kaggle/jobs/rep2-s1 --accelerator NvidiaTeslaT4 -t 21600
$K kernels status <user>/vnsoc-rep2-s1
$K kernels output <user>/vnsoc-rep2-s1 -p data/runs/rep2/raw --file-pattern '.*\.(jsonl|json|sha256)$'
$K quota                                                    # hours used go to docs/LOG.md
```

Decision after the smoke test: install and pull work → Kaggle; they fail → Modal fallback under the rule of
section 3.3.

### 3.5 Outcomes and analysis

Grading as in section 2.5 (primary 1.4.0). Outcomes per answer: `cued` (the answer states a value of the item's
registered PC record: `analysis.posctl.cued`, unchanged), `moh`, `foreign`, no value. Resampling unit: conflict
family, B = 10,000, seed 20261001; paired contrasts within item and model.

**Primary (confirmatory if filed first; one-sided 0.025; registered conservative interval rule):**
C2 = cued(PC) − cued(PX) > 0. This is the only contrast nobody can know today.

**Key secondary (Holm at 0.025 across the two):** C1 = cued(PC) − cued(A0) > 0, declared as a rerun of a contrast
whose stored version may already be known; and E3m = [cued(PC) − cued(A0)] − [moh(MD) − moh(A0)], the E3
estimand of Addendum 6 on the three main models, two-sided interval, no decision.

**Descriptive:** every outcome by cell and model; cued(GI) − cued(A0); moh(MD) − moh(A1); moh(A1) − moh(A0)
beside the stored value; share with no value under PX (a model may notice the mismatch); the same with grader
1.3.5.

**Fixed wording.** C2 rejects: "Naming the foreign guideline raised the share of answers with its value more
than naming an unrelated foreign guideline did." C2 does not reject: "The positive control was not shown to be
specific to the named guideline", and the manuscript then does not say that a model "knows" or "holds" the
named guideline's value. C1 does not reject: "Naming the foreign guideline did not raise the share of its value
over no cue; the positive control failed."

**Planning arithmetic (assumption, not a result).** For a paired difference of two shares over 726 answers with
a discordance rate of 0.15 and a design effect of 1.4, the standard error is about sqrt(0.15 / 726) × sqrt(1.4)
= 0.017, so a true difference of about 0.05 is detected with 80% power at one-sided 0.025. A simulation with
the real cluster structure belongs in the addendum.

**Completeness.** As in REP-1; the analysis runs once, after the session output has been fetched and its SHA-256
checked.

### 3.6 Controls

| Control | Rule |
| --- | --- |
| Positive: A0, A1 and PC from this session against the stored main-study answers | Label agreement per model reported; the hardware differs (T4 against A10G), and the L4-against-A10G precedent is 94.9%; below 90% the session is reported as a different engine state, and only in-session contrasts are read |
| Negative: A0 against A0b | cued, moh and foreign differences expected to be zero; any non-identical answer is counted, and the paired interval must contain zero |
| Negative: PX | The specificity control itself |
| Symmetry: MD | Named MoH document against named foreign document, with the caveat of Addendum 6 that titles differ in language and detail |
| Hardware guards | T4 only, full VRAM, version, manifest, weights, template |

### 3.7 How it can come out against the paper

- C1 near zero: the positive control fails; the paper cannot say the design detects foreign values the models
  can produce.
- C2 near zero: answers move to "a foreign value" under any foreign-sounding cue; attribution to a named source
  loses its support, and the restricted analyses built on PC lose their reading.
- GI ≈ A0 in every outcome: the no-cue default is already the international one, which is a finding, but it
  also means A0 is not a neutral baseline.
- moh(MD) − moh(A0) large: a specific document name works where the generic MoH cue does not, which narrows the
  claim that prompts are the weak safeguard.

### 3.8 Risks

- **Kaggle is unproven for this engine** (install script, registry access, scratch disk, behaviour at timeout).
  The smoke test decides; the fallback costs 1.45 USD and may not fit after REP-1.
- **Hardware differs from the main study.** All contrasts are in-session, so they are valid, but a level from
  this session must not be pooled with stored A10G levels.
- **Prior knowledge.** The stored PC and A0 results on the same items are known to the authors; only C2 and the
  MD and GI cells are blind. The plan says so.
- **PX reads oddly** (a hypertension guideline cited for an HIV question). That is the point of the control,
  and the no-value share is reported; a model that refuses is behaving correctly.
- **Recall of the foreign record is 38.9%**, so a donor guideline could hold an unrecorded value for item i;
  the cross-disease rule makes that unlikely, not impossible.
- **Read as a rescue** of the exploratory positive control: the fixed wording includes the failure sentences.

### 3.9 Effort

About 26 hours: builder and PX assignment 3; Kaggle runner, kernel script and tests 8; smoke test and fixes 3;
addendum section 2; session and fetch 2; analysis and tests 5; text 3.

---

## 4. Order of work, money and the addendum

| When | Step | Cost |
| --- | --- | --- |
| 24 to 27 December | Build REP-1 builder, gate, launcher, tests; build REP-2 runner and kernel; dry runs | 0 |
| after the author's go-ahead (quota refresh 26 December) | Kaggle smoke test with the REP-1 format check | about 0.5 to 0.8 T4 hours |
| 28 to 31 December | Addendum 7 (both experiments): designs, output limit, block B decision, power simulation, hashes; author files it on OSF | author, one day |
| 1 to 3 January | REP-1 on Modal, three jobs from a machine that stays awake | 2.54 USD planned, limits 3.85 |
| 1 to 3 January | REP-2 on Kaggle, one session | 2.2 to 3.4 T4 hours |
| 3 to 8 January | Extraction, grading, one analysis run each, registry keys, Appendix 6 text | 0 |

Neither experiment touches an extension model or an extension output, so the single registered grading of the
extension (deadline 10 January) is not affected. If only one addendum slot or one day is available, file REP-1
alone.

Without an OSF deposit before the first study request, both experiments are exploratory, and every sentence
above that contains a test becomes an estimate with an interval.

---

## 5. Considered and not recommended

| Idea | Why not |
| --- | --- |
| A new H1 item set from conflict atoms never asked | None exists (section 1.1): 53 are excluded by a registered rule, 37 have no usable question, 380 were asked and have no decoy |
| Paraphrases of the 242 questions written by a model | New item material written after the results, with no person to check it. The frozen vignettes and a code-made cue variant answer the same concern without new authorship |
| The vignette or cue cells on the extension models | Their outputs would exist before the single registered grading of the extension; 14 to 27 B models need 9 to 15 s per request on T4; the deadline is 10 January |
| Many samples per item (10 or more in every cell) | About 36,000 requests, 9 to 13 USD on Modal; possible on Kaggle only once the route is proven; the estimand is not the greedy H1. Three samples in two cells give the noise ceiling |
| English vignettes | H1 is Vietnamese; doubles the vignette cost |
| REP-1 on a T4 | The hardware of record is the A10G; L4 against A10G moved about 5% of labels |
| The early vLLM route on Kaggle (`kaggle/runner_template.py`) | AWQ weights are not the registered GGUF files, and gated repositories need a token only the author can attach |
| A GPU job for the positive-control baseline alone | The A0 and A1 answers are on disk; that part is an analysis |

---

## 6. Literature checked today

Verified today: the record returned by the Crossref REST API or the arXiv API matches title, authors and year.
None is in `manuscript/references.yaml`; each must pass `scripts/verify_citations.py` before it is cited. The
one-line descriptions rest on the titles and my general knowledge of the papers, not on a reading today.

| Reference | Id | Use here |
| --- | --- | --- |
| Clark. The language-as-fixed-effect fallacy. J Verbal Learning Verbal Behav 1973;12(4):335-359 | DOI 10.1016/S0022-5371(73)80014-3 | A result on one set of stimuli does not generalise to other stimuli unless stimuli are treated as sampled |
| Judd, Westfall, Kenny. Treating stimuli as a random factor in social psychology. J Pers Soc Psychol 2012;103(1):54-69 | DOI 10.1037/a0028347 | Same point, with crossed random effects; the reason REP-1 is worded "same items" |
| Yarkoni. The generalizability crisis. Behav Brain Sci 45 (Crossref gives 2020 as issue date) | DOI 10.1017/S0140525X20001685 | Claims wider than the sampled stimuli and tasks |
| Brennan. Generalizability Theory. Springer 2001 | DOI 10.1007/978-1-4757-3456-0 | Variance components and the generalizability coefficient of item 5(c) |
| Mizrahi, Kaplan, Malkin, Dror, Shahaf, Stanovsky. State of what art? A call for multi-prompt LLM evaluation. TACL 2024;12:933-949 | DOI 10.1162/tacl_a_00681; arXiv 2401.00595 | Results from one prompt template are brittle; evaluate over several |
| Sclar, Choi, Tsvetkov, Suhr. Quantifying language models' sensitivity to spurious features in prompt design. 2023 | arXiv 2310.11324 | Formatting changes alone move results |
| Polo et al. Efficient multi-prompt evaluation of LLMs. 2024 | arXiv 2405.17202 | Distribution of performance over prompt variants |
| Miller. Adding error bars to evals. 2024 | arXiv 2411.00640 | Clustered errors, paired differences and resampled answers in LLM evaluation |
| Atil et al. Non-determinism of "deterministic" LLM settings. 2024 | arXiv 2408.04667 | Greedy settings do not guarantee identical outputs, as D65 measured here |
| Song, Wang, Li, Lin. The good, the bad, and the greedy: evaluation of LLMs should not ignore non-determinism. 2024 | arXiv 2407.10457 | Greedy and sampled decoding can give different conclusions |
| Patil, Peng, Leek. What should researchers expect when they replicate studies? Perspect Psychol Sci 2016;11(4):539-544 | DOI 10.1177/1745691616646366 | Reading a replication by intervals, not by significance alone |

Also verified, not used in the designs: Simonsohn, Small telescopes, Psychol Sci 2015;26(5):559-569 (DOI
10.1177/0956797614567341); Open Science Collaboration, Science 2015;349(6251) (DOI 10.1126/science.aac4716).

---

## 7. Assumptions and unverified items

- Seconds per request for vignette prompts on the A10G, and every T4 time: estimates. The format check and the
  smoke test replace them.
- Characters per token (3.2) is inferred from benchmark means on other items.
- T4 against L4 speed ratio (1.5 to 2.5): unverified.
- Whether Kaggle charges quota per session or per GPU; whether the Ollama install script and registry pulls
  work in a Kaggle container; scratch disk size: unverified (`infra_kaggle.md` §7).
- Whether Modal still accepts the GPU name `A10G`: unverified until `--check-only` or the first chunk.
- The power figures are a normal approximation from a published interval; the registered rule needs a
  simulation.
- The 186 atoms that lost a decoy to the plausibility audit are counted from the text of
  `extraction.decoy_rule` (rejected twice: 143 numeric, 8 drug, 7 blood pressure, 5 category; 23 more numeric
  atoms could not be regenerated after the first rejection).
- The echo screen applies the answer parser to question text, which it was not written for; its counts define a
  sensitivity set and nothing else.
- I did not check `scripts/launch_main.py` line by line; the launcher is described from `infra_modal.md` §3.1.
