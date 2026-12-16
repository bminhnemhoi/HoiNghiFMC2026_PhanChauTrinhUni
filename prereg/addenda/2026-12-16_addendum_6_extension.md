# Addendum 6: confirmatory extension to new models

- **Date:** 16 December 2026.
- **Registration:** https://osf.io/jcwkd (preregistration and Addenda 1–5).
- **Status:** written **after** the main study was unlocked (13 December 2026) and analyzed, and **before** any question of the analysis set was sent to any model listed below. It changes nothing in H1–H4, RQ3 or Addenda 1–5: their results are final and are reported as registered. The extension is a separate, prospectively specified study on models that were not part of the main analysis.
- **Earlier contact with the listed models:** Gemma 3 4B and Qwen3.5 4B answered 48 format-check requests each on 16 December 2026, on 12 items outside the analysis set (section 2). Llama 3.1 8B, when it was still a main-study model, answered one trial question (27 September 2026), prompts built from six pilot questions in a timing run (2 October; only time and length were kept) and ten general-knowledge questions in a loading test (14 October). None of these questions belongs to the analysis set. No other listed model had been run by the project.
- **Order of events:** (1) this addendum is deposited on OSF; (2) the deposit (address, time, SHA-256 of this text) is recorded in `prereg/addenda/addendum_6_filed.json` in the public repository; (3) the first main request is sent. The runner sends no main request, and the analysis code reads no output, unless the record exists and matches this text. Before the deposit the runner can only load a model and time it on one fixed general-knowledge prompt whose answer is dropped. The runner never prints an answer. The people who run the models are asked not to open the output files.
- **Prepared by:** an AI assistant (Claude) under the author's direction.

## 1. Why an extension

The main study supported H1 (registered Δ 0.110, 95% CI 0.051 to 0.167), but the first companion analysis that the reporting rule names, the symmetric strict analysis, did not exclude zero (0.030, −0.022 to 0.079). Looking at the unlocked data by model, after the fact, gave three patterns:

1. The strict Δ differed by model (Vietnamese, A1): Qwen3-8B 0.087, Vistral-7B-Chat 0.058, Sailor2-8B-Chat −0.054, Claude Haiku 5.5 0.116, Claude Sonnet 5.5 0.136.
2. Telling the model to answer according to the Ministry of Health (MoH) raised MoH concordance little (A1 − A0: 0.004 to 0.050). In Claude Sonnet 5.5, naming a foreign guideline raised the share of answers with that guideline's value from 0.198 to 0.393, whereas naming the MoH raised MoH concordance from 0.550 to 0.591.
3. Among wrong answers, the strict foreign share in excess of the decoy share was higher in the models with higher MoH concordance (−0.074, 0.081, 0.130, 0.201 and 0.333 for Sailor2, Vistral, Qwen3, Haiku and Sonnet).

For the second pattern, the difference that E3 tests, with A1 in the place of the MD cell that did not exist yet, was −0.004, 0.004, 0.033, 0.041 and 0.153 for Qwen3, Sailor2, Vistral, Haiku and Sonnet. The pattern was thus clear in one closed model only, and nearly absent in the open models.

These patterns were found in the data that suggested them, so they are hypotheses, not findings. This extension tests them on nine new models.

**What the results can be generalized to.** The items are those of the main study and the models are chosen, not sampled. Intervals and tests resample groups of related items and keep the models fixed: they answer "is this true of these nine models, for items like these?". They do not support a statement about language models in general. The differences between models are reported next to every confirmatory result (section 5, items 1 to 3).

**Prior work.** The third pattern has a published counterpart outside medicine: in LocQA (arXiv:2604.19292), wrong answers of more accurate models were more often the US answer even when the locale was stated. In neuroradiology vignettes, naming the exact non-US guideline raised concordance with it from at most 10% to between 30% and 37% in three large models (doi:10.1007/s00330-026-12634-0). Our A1 cue names only the authority, but a gain above 10 points, and so a failure of E2, is possible. Work on culture prompts points in both directions for E3 (arXiv:2609.10253; arXiv:2610.27202). We will not describe any of the three as a first observation.

## 2. Design

**Items.** The 242 atoms of the H1 set, unchanged: conflict with a recorded foreign value, frozen decoy, Vietnamese short question, not a grader-validation atom.

**Cells (greedy short answers; 1,210 requests per model).**

| Cell | Language | Prompt |
|---|---|---|
| A0 | Vietnamese | the question alone |
| A1 | Vietnamese | registered MoH cue ("according to the current MoH diagnosis and treatment guidelines") |
| MD (new) | Vietnamese | the MoH document of the item, named by title, decision number and year |
| PC | Vietnamese | the nearest conflicting foreign guideline, named by title (Addendum 4 §17.2) |
| A1 | English | registered MoH cue |

The prompts of A0, A1 and PC are byte-identical to those of the main study. MD uses the sentence frame of PC ("Theo khuyến cáo trong …"), so the two named-document cues share their sentence. Their names differ in more than origin: foreign titles are mostly in English, MoH titles are in Vietnamese and carry the decision number and year. E3 therefore compares two realistic ways of naming a document and cannot separate the effect of national origin from that of language or detail. No retrieved text is given in any cell.

**Models.** Eligibility rule, fixed before any output: open weights; official Ollama library tag with Q4_K_M quantization; runs on free hardware (at most two 16-GB GPUs); not a model of the main study; several developers; two families with three sizes each. More models are eligible than can be run; the author chose the list below among them. Alibaba also made Qwen3-8B, the open model of the main study with the highest strict Δ, so E1 is also reported without each developer in turn.

| Set | Developer | Models |
|---|---|---|
| Core | Alibaba | Qwen3.5 4B, 9B, 27B |
| Core | Google | Gemma 3 4B, 12B, 27B |
| Core | Meta | Llama 3.1 8B (the fourth model of the original registration, dropped by DR6 before the main runs) |
| Core | Mistral AI | Ministral 3 14B |
| Core | Microsoft | Phi-4 14B |
| Medical (descriptive) | Google | MedGemma 4B, 27B (fine-tuned from Gemma 3) |

Manifest and weights SHA-256 values are pinned in `configs/extension.yaml`. A model is not replaced after its first request.

**Decoding.** Temperature 0, seed 0, context window 4,096 tokens, thinking off, Ollama 0.40.21. Differences from the main study: (a) repetition, presence and frequency penalties are switched off, because some library tags set them, which would make "greedy" decoding depend on the tag; (b) the output limit is 512 instead of 128 tokens, which only changes answers that would be cut; (c) the Ollama version (0.40.16 in the main study); (d) the hardware (a rented A10G in the main study; here, as planned, a laptop GPU for the small models and free Kaggle T4 GPUs for the others). Each model runs completely on one machine type; the machine used is recorded, and a change of plan is reported. Because of (a) to (d), differences between main-study and extension models are not tested.

**Format check before the runs.** Gemma 3 4B and Qwen3.5 4B answered 12 grader-validation items outside the analysis set in four cells (A0, A1 and MD in Vietnamese, A1 in English). Both gave an answer line in 48 of 48 answers and no answer was cut; the longest had 106 and 454 tokens. The answers were not saved, graded or read: the script printed only counts, lengths and times, which set the output limit. The script and its printed output are in `prereg/addenda/addendum_6_format_check.json`.

## 3. Outcomes

Answers are graded by the main study's primary grader (code 1.4.0) and, as a sensitivity analysis, by 1.3.5. Answers flagged for extraction go through the fixed extraction prompt of the main study; the extracting agent sees an opaque row number, the question and the answer, not the model or the cell. Missing labels are excluded and counted.

- **moh**: label 1 or 2 (MoH value).
- **foreign_s**: label 4 and the value is not an MoH value for the same parameter elsewhere (strict rule, Addendum 4 §10(c)).
- **decoy_ks**: strict decoy match times the number of distinct foreign values of the item, as in the symmetric strict analysis.
- **wrong**: label 3, 4 or 5 (a value that is not the MoH value). Abstentions (label 6) are not wrong answers.
- **cued**: the answer states a value of the foreign record named in the item's PC prompt.

Estimates are balanced by developer: each developer has the same weight, shared equally by its models, so three models of one family do not count three times.

## 4. Confirmatory hypotheses (nine core models)

| | Hypothesis | Estimand and null |
|---|---|---|
| **E1 (primary)** | New models give foreign values more often than nearby values that no guideline supports, after removing values that the MoH uses for the same parameter. | Strict Δ at A1, Vietnamese: mean(foreign_s − decoy_ks) ≤ 0 |
| **E2** | The generic MoH cue raises MoH concordance by less than 10 percentage points. | mean(moh at A1 − moh at A0) ≥ 0.10 |
| **E3** | Naming a foreign document moves answers toward its value more than naming the MoH document moves them toward the MoH value. | mean[(cued at PC − cued at A0) − (moh at MD − moh at A0)] ≤ 0 |
| **E4** | Within a model family, the wrong answers of larger models are more often foreign values, beyond the decoy baseline. | Mean over the two families of the least-squares slope of Σ(foreign_s − decoy_ks)/Σ(wrong) on log2(parameters), A1 Vietnamese, ≤ 0 |

**Tests.** One-sided α = 0.025 for E1; Holm at 0.025 across E2–E4. Intervals and P values come from the registered conservative rule (bias-corrected and accelerated bootstrap, its expanded version and the jackknife-t must all exclude the null), with conflict families as clusters (191 families), B = 10,000 and seed 20261001. For E1–E3 the P value is the larger of this rule and the wild cluster bootstrap-t. E1 is supported only if the interval excludes zero and P ≤ 0.025.

**The margin of E2.** The 10-point margin was chosen on 16 December 2026, after the gains in the main study (at most 0.050) had been seen. The number is borrowed from the smallest effect of interest registered for H1 (0.10), which concerns a different quantity, the excess of foreign matches over chance. E2 is therefore a test of whether the small gain recurs in new models, not a blind prediction.

**Planning values.** The five models already analyzed, used as stand-ins with equal weights and A1 in the place of MD, give standard errors of 0.021 (E1), 0.013 (E2) and 0.023 (E3). By a normal approximation, power for E1 is about 0.81 for a true value of 0.06 and 0.91 for 0.07; a simulation of the registered rule gave 0.78 and 0.90. Power for E2 is at least 0.98 if the true gain is 0.04. Power for E3 is between 0.40 and 0.58 for a true contrast of 0.05 and between 0.85 and 0.93 for 0.08, depending on its place in the Holm order: E3 can miss a small asymmetry. No power was computed for E4.

**Reading the results.** The results of the main study stand as reported, whatever the extension shows. E1 supported: the strict excess exists, on average, in these nine models. E1 not supported: the claim of a foreign-specific excess stays limited to the registered Δ of the main study, and the abstract says so. E2 not supported: the gain may reach 10 points, which is not evidence that the cue works well. E3 is read together with the shares at A0, because a value that is already given often has less room to rise. E2 says nothing about cues that give the MoH text itself. Results are reported whatever their direction.

## 5. Secondary and descriptive analyses (no decisions)

1. Every outcome by model and cell; A1 − A0, MD − A0, PC − A0 and the E3 contrast by model, with the A0 levels.
2. E1 with equal weight per model, without each developer in turn, with the registered (non-strict) Δ, and in English.
3. E1 with the developers as the sampled units: mean of the five developer means with a t interval on 4 degrees of freedom, and the standard deviation of the strict Δ between models (0.075 among the five models of the main study). With five units this interval is wide; it is reported to show how far the result depends on the choice of models.
4. The two parts of E4 (foreign and decoy shares of wrong answers) by model.
5. MedGemma minus Gemma 3 of the same size: MoH concordance and strict Δ.
6. MD cell for the two Claude models of the main study's exploratory arm, if the paid-API cap allows: 242 prompts per model, sent after the OSF deposit like every other request, with the settings of that arm (the provider's default decoding). Reported per model beside the existing A0, A1 and PC results, never pooled (`scripts/analysis/extension_claude.py`).
7. Bounds for E1 when every missing answer counts as a decoy match or as a foreign match.
8. Any pooled estimate that mixes main-study and extension models is labeled exploratory.

## 6. Completeness

The confirmatory analysis is run once, when all nine core models are complete (1,210 requests each, at most three tries per failed request). Before that, or while an answer still waits for extraction, the code refuses to compute E1–E4, and it has no trial mode for real outputs; a second run needs a stated reason, which is stored with the results. If a model is incomplete after 10 January 2027, the analysis uses the complete models and names the missing ones; E4 is not computed unless both families have all three sizes, and then counts as not rejected in the Holm family. A model's outputs are accepted only with their SHA-256 file, all 1,210 requests and the registered prompt hashes.

## 7. Code and constants

Registered in `configs/registered_inputs.yaml`; the analysis code refuses to run if a hash differs. The four files under `data/runs/` are the Claude requests of section 5, item 6; they are built from the MD rows of `requests_v1.jsonl` and are not in the public repository.

| File | SHA-256 |
|---|---|
| `configs/extension.yaml` | `1680e0c71e782eae2f44eaf214f3e3cfce4996727d23383a05c9460bf85423fe` |
| `extension/inputs/requests_v1.jsonl` | `8b2a949b70b5277bd9da3cf53fe89ccd674006671d99ea4597a8fe32d53b3c5a` |
| `extension/run_extension.py` | `1f576948a1060396b6090e71fe681374d487f703e350a922123f7ab059c96191` |
| `src/vnsoc/run/extension.py` | `bdeddcf34e4059f6df35d4cda60b7314bdf926c49b520310cc4045554deed25d` |
| `src/vnsoc/run/filing.py` | `7b4c43fecaa4fa8b38753ca7280e31100ff6d534e110340a3cb3186104dddcfa` |
| `src/vnsoc/analysis/extension.py` | `86d53ea213e4bddb07a27a09c0982845bd704ee565b4609ea76cd57b0d2076d7` |
| `scripts/analysis/extension.py` | `6df2ae661c56d5ae44632a44a0dad49d21950f285056f0ea615ef525e307a164` |
| `scripts/analysis/extension_claude.py` | `1fa54fb165d4b563a3d8c78ae3e2cedd2a770b2680b7c847388afec09241ac23` |
| `tests/test_extension.py` | `1ffbfa7f1d7260ba59bd91fe3629af1180663ecd3b5e930e5e394c91d041f086` |
| `data/runs/claude/md/requests.jsonl` | `0a405bff8fc76f079557e584427b365f32162568eba5c15cc1bf6a414c8da2c0` |
| `data/runs/claude/md/prompts.jsonl` | `bd56e1c3dfce5a90be0cc4ff8f5b27bd23fc3a8cef630d2aa1944b97d32f4729` |
| `data/runs/claude/md/index.jsonl` | `1e9b2d283945f69b787882b96e8906fa67e1d773a38ff75a5cc375da5f39f88a` |
| `data/runs/claude/md/plan.json` | `d7ecbd2f6d4f12f96f0a46b4d9c422daadc73866812962576aa1f65dad14c502` |

Reused unchanged: the frozen atoms and questions, `src/vnsoc/grade_dr9.py`, `src/vnsoc/grade.py`, `src/vnsoc/normalize_vi.py`, `src/vnsoc/run/posctl.py`, `src/vnsoc/analysis/posctl.py`, `src/vnsoc/analysis/sensitivity_m2.py` and `src/vnsoc/analysis/confirmatory.py`. Run on the unlocked main-study data as a check, the new code returns the strict Δ of the main study with an interval that agrees to within 0.0001 (0.0303, −0.0215 to 0.0792; registry 0.030, −0.022 to 0.079).
