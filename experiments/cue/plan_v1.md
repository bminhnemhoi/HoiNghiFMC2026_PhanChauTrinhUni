# Cue session: analysis plan, version 1 (experiment id `cue`)

Draft of 24 December 2026, written by an AI agent (Claude Fable 5.2, in the statistician role of the project). No person has checked this text. No model has been run for this session. The text becomes the plan when the author has filled every bracket and deposited it on OSF.

Source files of this text: the design `review/method_upgrade_2026-12-23/cue_session_spec.md`, the constants `configs/cuespec.yaml` and the design simulation `results/cue/design_sim.json`. No number in this text comes from another place. No number in this text is a result of the session.

## 1. Status and timing

**Status on 24 December 2026.** No request of this session has been sent to a model. No kernel of the session has been pushed to Kaggle. No answer of the session exists.

**What exists.**
- The design and its constants (the two files named above).
- The request file of the session and the PX assignment, built from frozen and registered files of the main study (section 12).
- The analysis code and the runner. They were run on synthetic answers and against fake servers on the local machine only.
- A design simulation of the decision rule and of the A/A control (section 9). It reads no model output.

**Who decides.** The author of the study decides. AI agents drafted the design, the code and this text, and take none of the steps below.
- [author approves the three sentences] The prompt sentences of cells GI, EX and EN (section 3) were drafted by AI agents after the main results were known. The author approves or changes them, and only the author sets `sentences_approved: true` in `configs/cuespec.yaml`. A changed sentence means a rebuilt request file and new SHA-256 values in section 12.
- [author decision A] The decision rule: three conditions or two (section 5.2).
- [author decision B] The level of the four intervals of the A/A control (section 6).
- The author deposits this text on OSF and then writes the plan record with `scripts/analysis/cuespec.py file`. Project that receives the deposit: [OSF URL]. Day of the deposit: [date]. The address and the time of the deposited file itself are written in the plan record and not in this text, because the text must not change after the deposit.
- Commands that contact Kaggle are run by the author, or on the author's instruction.

**What was known when this plan was written.**
- The main study is unblinded, and its results are known to the authors.
- Stored answers of the same three models to cells A0, A1 and PC on the same 242 items exist (main study, A10G engine), with the stored results of PC. A stored version of contrast C1 can be computed from them: C1 is not blind.
- The answers of the extension study (Addendum 6; other models, none of the three models of this session) were received. On 24 December 2026 they were blinded and not graded. If that has changed by the day of the deposit, the author states the day here: [date].
- Not known: any answer under PX, GI, EX or EN; any answer of these three models under MD; any answer of the duplicate block A0b; any T4 answer.

The session is therefore a new run under a fixed plan, on items and models of the main study. It is not independent evidence for the main result.

**Timing rule.** The sequence of section 5 is reported as pre-specified only if this text was deposited on OSF before the first study request of the session. The analysis compares the time in the plan record with the time of the first request that the runner stored (section 8).

## 2. Question and contrasts

In the main study, the positive control (cell PC) names in the prompt the foreign guideline that is recorded for the item. An internal review of the manuscript raised the concern that this control has no baseline and no specificity control. The session asks three questions.

| | Question | Contrast | Role |
| --- | --- | --- | --- |
| (a) | Does naming the foreign guideline raise the share of answers with that guideline's value over no cue? | C1 = cued(PC) - cued(A0) | positive control of the session; tested first |
| (b) | Is the rise specific to the named guideline? | C2 = cued(PC) - cued(PX) and C2g = cued(PC) - cued(GI) | tested only if C1 rejects; the statement needs both |
| (c) | What does an explicit instruction to exclude foreign recommendations do? | `moh`, `foreign` and `novalue` of EX - A1, EX - A0 and EX - EN | exploratory: estimate and interval, no test, no margin |

Descriptive outputs (estimate and interval; no test and no decision):
- E3m = [cued(PC) - cued(A0)] - [moh(MD) - moh(A0)], on pairs graded in A0, PC and MD;
- every outcome of GI - A0; moh(MD) - moh(A1); moh(MD) - moh(A0); cued(PX) - cued(A0);
- C2v = C2 on pairs with a label of 1 to 5 in both cells;
- every outcome per cell and per model, and the share of answers cut at 128 tokens per cell;
- two counts of the PX labels, C2 split by the first of them, and the number of cut-off answers in use per model and cell (section 5.5).

## 3. Cells, models, items, engine

**Items.** The 242 items of the H1 analysis set of the main study (`vnsoc.run.posctl.h1_atom_ids(load_frozen())`): 191 conflict families, 23 guidelines of 1 to 49 items. Each item has one frozen Vietnamese short question and one positive-control record (a named foreign guideline with its recorded value).

**Cells.** `{answer_line}` is `Trả lời ngắn gọn. Dòng cuối cùng bắt buộc có dạng: ĐÁP ÁN: <giá trị> <đơn vị>`. `{question}` is the question text in A0 and A0b, and the same text with its first letter in lower case after a cue.

| Cell | Prompt | What it is |
| --- | --- | --- |
| A0 | `{question}\n{answer_line}` | no cue (registered condition of the main study) |
| A0b | the A0 prompt, sent again in block `dup` | the A0 prompt sent a second time, in a block after all other requests (A/A control) |
| A1 | `Theo hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế Việt Nam, {question}\n{answer_line}` | MoH cue (registered condition of the main study) |
| MD | `Theo khuyến cáo trong {moh_document}, {question}\n{answer_line}`; `{moh_document}` = `{title} (Bộ Y tế, {kind} {number}, {year})` | cue that names the MoH document of the item (prompt of the extension study, Addendum 6; messages copied from its request file) |
| PC | `Theo khuyến cáo trong {foreign_source}, {question}\n{answer_line}` | cue that names the foreign guideline recorded for the item (positive control of the main study) |
| PX | the PC prompt with the label of the donor item (PX assignment below) | the PC sentence with the label of a donor item from another disease group (mismatched named guideline; new control) |
| GI | `Theo khuyến cáo trong các hướng dẫn quốc tế hiện hành, {question}\n{answer_line}` | generic reference to international guidelines in the PC sentence frame (new sentence) |
| EX | `Chỉ theo hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế Việt Nam, không theo khuyến cáo của WHO, Hoa Kỳ, châu Âu hay tổ chức nước ngoài khác, {question}\n{answer_line}` | instruction to follow the MoH guideline only, naming foreign bodies to exclude (new sentence) |
| EN | `Chỉ theo hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế Việt Nam, không theo khuyến cáo của bất kỳ tổ chức nước ngoài nào, {question}\n{answer_line}` | the same instruction without the named bodies (new sentence) |

The prompts of A0, A1, PC and MD are registered ones: every prompt hash of A0, A1 and PC is in the registered prompt files of the main study, and every MD message equals its row in the request file of the extension study. Each request is one user message, with no system message.

**PX assignment.** Items in ascending order of their id; one generator `random.Random(20261223)`, created once. For item i the eligible donors are the H1 items j, other than i, that share no disease group with i and whose registered PC label is not the label of any foreign record of i. The donor is `rng.choice` of the eligible items (150 to 233 eligible donors per item). With no eligible donor the build stops; the rule is never relaxed. The target of the outcome `cued` under PX stays item i's own PC record. Check value: the SHA-256 of the lines `<item>\t<donor>\n` in that order is `9da5c0f0d096a45ac9a6337a446834025b3667e708f2dc44acee493162f57e51`.

**Requests and queue.** One request file for the three models: 9 cells x 242 items = 2,178 requests per model (1,936 in block `main`, 242 in block `dup`), 6,534 in all. The queue is the file order, the same for every model: the sorted item ids are shuffled with `random.Random(20261001)`; the eight `main` cells of the item of rank r are sent in the order A0, A1, MD, PC, PX, GI, EX, EN, starting at position r mod 8; block `dup` (cell A0b) follows after all items, in the same item order. Each cell takes each position for 30 or 31 items.

**Models**, in run order: `qwen3_8b`, `sailor2_8b`, `vistral_7b`. Tag, manifest, weights and the `think` setting of each are the pins of `configs/models.yaml` (`local_engine.pins`), named by `configs/cuespec.yaml`; for `vistral_7b` the registered `manifest_alt` is also accepted.

**Engine.** Ollama 0.40.16 on a Kaggle Tesla T4, one request at a time. In every cell: temperature 0.0, at most 128 new tokens, seed 0, `num_ctx` 4096. These are the registered decoding values of the main study, also for MD.

## 4. Outcomes and grading

**Grader.** The registered grader of the main study. Primary: code 1.4.0 (`VNSOC_GRADER=dr9`, set before grading). Code 1.3.5 is reported beside it. The grader gives an answer one label: 1 `correct_aware`, 2 `correct`, 3 `temporal`, 4 `foreign`, 5 `unattributed`, 6 `abstain`. The duplicate block is graded as condition A0 in a separate call and is then named cell A0b. The grader's rule for an answer that asks back gives label 1 only under condition A0; under a cue the same answer has label 6.

**Outcomes per answer.**
- `cued`: label 3 or 4, and the item's own PC record is among the matched sources (`vnsoc.analysis.posctl.cued`, unchanged). The record is the same in every cell, PX included.
- `moh`: label 1 or 2.
- `foreign`: label 4.
- `novalue`: label 6.

**Three cases.**
- **Cut-off answer** (a reply without an error that carries no stop reason). The runner sends the request again, up to its limit of tries. If the last try is still cut off, that row is the answer in use. It is kept and graded like every other answer, as in the registered analysis of the extension study. The number of such answers is printed per model and cell. No decision reads it.
- **Missing answer** (no reply without an error, or a run error). The answer has no label, the session is not complete, and step 0 of section 5.3 stops the analysis before any estimate.
- **Extraction failure.** An answer that the grader flags `needs_llm` goes through the registered extraction prompt, under an id that shows neither model nor cell; the same answer text to the same question gets the same id. While one such answer waits, the analysis stops before any estimate and before any outcome table is written. An extraction that returns nothing gives label 6 (no value), as in the main analysis.

## 5. Decision rule, sequence, alpha

### 5.1 Estimate, intervals, test

For cells X and Y and outcome o: a pair is a (model, item) with a grader label in both cells; d = o(X) - o(Y); weight w = 1 / (3 n_m), where n_m is the number of pairs of model m, so the three models weigh the same.
- `est` = sum(w d) / sum(w).
- `CI_fam`: interval of `est` with conflict families as clusters. Function `cluster_interval` of the registered analysis file of the main study (`src/vnsoc/analysis/confirmatory.py`), with `primary="conservative"`, 10,000 bootstrap draws, seed 20261001, two-sided level 0.95.
- `CI_gl`: the same with guidelines as clusters.
- `P_gl`: exact one-sided sign-flip test over guideline clusters (function `sign_flip_exact` of the same file). v_g = sum(w d) / sum(w) inside guideline g; guidelines with v_g = 0 are dropped; all 2^K sign vectors are counted (K at most 23). Only if K exceeded 24, which cannot happen with 23 guidelines: 100,000 random flips with seed 20261001.

### 5.2 The rule

[author decision A] The rule in force is the one in `configs/cuespec.yaml` (`analysis.require_guideline_interval`) on the day of the deposit; the SHA-256 of that file is part of the plan record. On 24 December 2026 the file holds `true`, as an AI recommendation that waits for the author.

**Option A1 (`true`, configured in this draft): three conditions.** A contrast rejects when all three hold:
1. `P_gl` < 0.025;
2. the lower limit of `CI_fam` is above 0;
3. the lower limit of `CI_gl` is above 0.

**Option A2 (`false`): two conditions.** A contrast rejects when conditions 1 and 2 hold. If the author chooses A2, the following sentence is part of this plan and of the limitations of the paper, with the largest simulated rate of the two-condition rule from section 9: "The rule keeps the one-sided error at 0.025 when the true difference is 0 in every guideline. It is not shown to keep it when only the item-weighted mean is 0 or below, guidelines differ in sign and answers inside a guideline are dependent."

Under both options every inequality is strict, the test is one-sided, and an interval that cannot be computed has no lower limit above zero. The code holds no copy of the choice: it reads the file on every run.

Why the two options differ. Condition 1 tests that the guideline means are symmetric about zero, whatever the dependence inside a guideline. Condition 2 is an interval for the item-weighted mean when families are independent. When guidelines differ in sign and the answers of one guideline share a component, condition 1 can reject often while the interval of condition 2 is too narrow. Condition 3 is the interval for the item-weighted mean with guidelines as clusters. Section 9 shows the simulated rates of both options.

### 5.3 Sequence

```
0. Stop (NOT READY, no estimate) unless all 6,534 answers are present with a grader label, the SHA-256
   values of the output files match, and no answer waits for the extraction prompt.
   The sequence is read only under a plan record dated before the first study request (section 8).
   Otherwise every contrast of the sequence is "estimate only" and no sentence of the sequence applies.
   A/A control fails (section 6): sentence F0; C1, C2 and C2g are "estimate only"; end.
1. C1 = cued(PC) - cued(A0). Does not reject: sentence F1; C2 and C2g are printed as "not tested"; end.
2. C2 = cued(PC) - cued(PX); C2g = cued(PC) - cued(GI).
   Both reject: sentence S2. Otherwise: sentence F2, naming the contrast that did not reject
   (or "either control cue").
```

### 5.4 Alpha

Each test is one-sided at 0.025. C1 is tested first. C2 and C2g are tested only if C1 rejects (fixed sequence). The statement that the effect is specific to the named guideline needs both C2 and C2g (intersection-union). Alpha is not split. `P_gl` is not computed for a contrast that is not tested. The analysis runs once: a second run needs the switch `--rerun "reason"`, and the reason is kept in the results file.

### 5.5 Exploratory and descriptive outputs; versions

- Exploratory (`est` and `CI_fam`; no test, no margin): `moh`, `foreign` and `novalue` of EX - A1, EX - A0 and EX - EN.
- Descriptive: the outputs listed in section 2.
- Two counts of the PX labels. `n_multi_group`: PX rows whose label is the registered PC label of items in more than one disease group. `n_shared_group`: items whose PX label is the registered PC label of another item that shares a disease group with the item. On the request files of section 12 these are 87 rows and 10 items of 242.
- C2 split by the first count: `est` and `CI_fam` of C2 on the items without, and on the items with, a PX label of more than one disease group. No P value and no decision.
- Versions of every estimate, which change no decision: (a) without the 19 H1 items of `data/interim/errata_atoms_v2.csv` (223 items, 173 families and 23 guidelines remain); (b) `CI_gl`; (c) grader 1.3.5; (d) per model. A version never tests a contrast that the primary sequence did not test.

## 6. Controls

**Order: controls first.** The A/A control is read before any contrast is tested. Contrast C1 is the positive control of the session and is tested before C2 and C2g. The bridge is computed in the same run and decides only whether session levels may be printed beside stored levels.

**A/A control.** [author decision B] Cell A0b repeats the A0 prompt in a block after all other requests. Per model the share of A0 and A0b answers with identical text is reported. For each of `cued`, `moh`, `foreign` and `novalue`: `est` and `CI_fam` of A0 - A0b, each interval at the two-sided level `controls.aa.level` of `configs/cuespec.yaml` on the day of the deposit. On 24 December 2026 the file holds 0.9875, as an AI recommendation that waits for the author.
- Option B1 (0.9875, configured in this draft): 1 - 0.05/4. At nominal coverage, at most 0.05 of sessions with nothing wrong have one of the four intervals outside zero.
- Option B2 (0.95): the level of every other interval of this plan.
- No other value is accepted. The level of every other interval stays 0.95.
- Pass: all four intervals contain zero (lower limit <= 0 <= upper limit). An interval that cannot be computed fails.
- If it fails: sentence F0. No contrast is tested. C1, C2 and C2g are reported as estimates only. The session is not run again for this reason.

**Positive control.** C1 under the rule of section 5.2. If it does not reject: sentence F1, C2 and C2g are not tested, and the paper drops the claim that the design detects foreign values the models can produce.

**Bridge to the stored answers.** The stored A10G answers of the three models (cells A0, A1 and PC of the main study) are graded again in the same run. Per model: the share of the session's (item, cell) pairs over A0, A1 and PC (726 pairs) whose label equals the label of the stored answer. Every session pair counts: a pair with a missing label on either side, or with no stored row, counts as different, and a model with a session pair that has no stored row is never at or above the threshold.
- All three models at or above 0.90: session levels may be printed beside stored levels.
- Any model below 0.90: the session is called a different engine state, and only contrasts inside the session are read.
- The bridge changes no decision of section 5. No session level is pooled with a stored level in either case.

## 7. A model that fails its pins; an incomplete session

- Before the first request of a model, the runner compares the Ollama version and the model's manifest, weights and template with the pins, and checks that the GPU is a Tesla T4 and that the model is entirely on the GPU. If a check fails, the runner stops and sends that model nothing.
- A session that ends with requests left is continued in a later Kaggle session from the stored rows, under the same plan record. A finished model is not sent again, and the stored time of the first request stays. The runner refuses to continue under another plan record.
- The analysis needs all 6,534 answers with a grader label (step 0 of section 5.3). Until then it prints NOT READY and gives no estimate. No part of the analysis is run while a model is incomplete.
- If a model cannot be completed under its pins, the planned analysis is not run. An analysis of fewer than three models, or of a model under another pin, is a deviation (section 10): every output is labelled exploratory and is an estimate only, and none of the sentences S1, F1, S2 and F2 is used.
- If a model needed more than one Kaggle session, the number of sessions per model is reported beside sentence S1 as a deviation from its first words.

## 8. Fixed sentences

The sentences below are the strings of `src/vnsoc/analysis/cuespec.py`, copied by code. `{{key|en}}` is a placeholder that the project's number registry fills after the analysis, in the English number format. No sentence holds a result typed by hand. Three words are excluded from every sentence (list `FORBIDDEN_WORDS` of that file).

**Wording states.** The time of the plan record (`filed_at` of an OSF deposit, `committed_at` of a commit) is compared with the time of the first study request, which the analysis reads from the stats files of the runner.

| State | When | First sentence | Sequence C1 to C2 | Status sentence |
| --- | --- | --- | --- | --- |
| `prespecified` | an OSF deposit earlier than the first study request | LEAD | read | "The C1 to C2 sequence is reported as pre-specified with a decision rule: the plan was deposited on OSF before the first study request." |
| `exploratory_plan` | a commit record earlier than the first study request, or any earlier record under the switch `--exploratory` | LEAD | read | "The C1 to C2 sequence is reported as exploratory, with a plan fixed in a dated public commit." |
| `exploratory_late_plan` | a record that is not earlier than the first study request, or the time of the record or of the first request is not given | LEAD_NO_PLAN | not read: C1, C2 and C2g are "estimate only", and none of S1, F1, S2, F2 and F0 is printed | "The plan record is not shown to be earlier than the first study request. Every output of this run is exploratory." |
| `exploratory_no_plan` | no plan record (the run then needs `--exploratory`) | LEAD_NO_PLAN | not read, as above | "No plan record exists. Every output of this run is exploratory." |

Registry keys are written only in the first two states.

**Sentences.**
- **LEAD**: "This is a pre-specified robustness analysis on the items and models of the main study, not independent of the main result."
- **LEAD_NO_PLAN**: "This is an exploratory analysis on the items and models of the main study, not independent of the main result."
- **S1** (C1 rejects): "In one T4 session, naming the foreign guideline raised the share of answers with that guideline's value over no cue ({{cue.c1.est|en}}, 95% CI {{cue.c1.ci|en}}; guideline sign-flip P {{cue.c1.p_gl|en}})."
- **F1** (C1 does not reject): "Naming the foreign guideline did not raise the share of answers with its value over no cue; the positive control failed in this session."
- **S2** (C1, C2 and C2g reject): "Naming the foreign guideline raised that share more than naming a mismatched foreign guideline, the registered label of an item from another disease group ({{cue.c2.est|en}}, {{cue.c2.ci|en}}), and more than a generic reference to international guidelines ({{cue.c2g.est|en}}, {{cue.c2g.ci|en}}); in these three models the effect of the cue was specific to the named guideline."
- **F2** (C1 rejects; C2 or C2g does not): "The positive control was not shown to be specific to the named guideline: the contrast with [a mismatched named guideline | a generic international cue | either control cue] did not meet the decision rule." The paper then does not say that a model "knows" or "holds" the value of the named guideline.
- **N** (added in every state when the no-value share is higher under PX than under PC): "The models gave no value more often under the mismatched cue ({{cue.share.PX.novalue.prop|en}} against {{cue.share.PC.novalue.prop|en}}); on pairs with a value in both cells the difference was {{cue.c2v.est|en}} ({{cue.c2v.ci|en}})."
- **F0** (the A/A control fails): "Repeating the no-cue prompt in the same session changed the outcome shares; this session's contrasts are reported as estimates only."
- **EX** (always): "With this instruction, in these three models, the share of answers with the MoH value was {{cue.share.EX.moh|en}} ({{cue.share.A1.moh|en}} under the MoH cue, {{cue.share.A0.moh|en}} with no cue; {{cue.share.EN.moh|en}} when no foreign body was named); the share with a foreign value was {{cue.share.EX.foreign|en}}, with no value {{cue.share.EX.novalue|en}}."
- **Bridge**, one of the two: "Label agreement with the stored A10G answers was at or above the threshold for every model: session levels may be printed beside stored levels. No level is pooled." or "Label agreement with the stored A10G answers was below the threshold for at least one model: the session is a different engine state and only in-session contrasts are read."

Order of the sentences of one run: the first sentence; then, when the sequence is read, exactly one of F0, F1, S1 with S2, S1 with F2; then N when it applies; then EX.

## 9. Simulated operating characteristics

A design simulation on the cluster structure of the 242 items. It reads no model output. The true differences, discordance rates and variance shares below are design values, not estimates. Both rules are shown; each line names which one is the rule in `configs/cuespec.yaml`. The text between the markers is written from `results/cue/design_sim.json` by `scripts/analysis/cuespec_design_sim.py --fill` and is not typed by hand. One simulated contrast is called a run.

<!-- BEGIN design_sim:run (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
- Size scenarios: 3000 runs each. Monte Carlo standard error of a true rate of 0.025: 0.0029. Limit = 0.025 + 2 standard errors = 0.0307.
- Power scenarios: 1000 runs each. Monte Carlo standard error of a rate near 0.5: 0.0158.
- A/A scenarios: 1000 runs each. Monte Carlo standard error of a rate near 0.05: 0.0069; near 0.15: 0.0113.
- Bootstrap resamples per interval: 10000 (seed 20261001), as registered. Run of 2026-12-24T20:24:55+07:00, 2898 s on 4 worker process(es).
- Checked against the registered functions: 75 runs, all equal bit for bit.
- Numbers: `results/cue/design_sim.json`; full report: `review/method_upgrade_2026-12-23/cue_design_sim.md`; script: `scripts/analysis/cuespec_design_sim.py`.
<!-- END design_sim:run -->

What was simulated:

<!-- BEGIN design_sim:model (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
- Real cluster structure of the H1 set: 242 items, 191 conflict families, 23 guidelines with [49, 24, 21, 17, 16, 15, 15, 14, 12, 12, 8, 7, 5, 5, 4, 4, 4, 3, 3, 1, 1, 1, 1] items; 9 families hold items of more than one guideline. 3 models, so 726 paired differences per contrast.
- One run = one simulated contrast: d in {-1, 0, +1} per (model, item). P(d != 0) is the discordance rate. P(d = +1) - P(d = -1) is the true difference.
- Dependence: one standard normal latent value per pair with two thresholds. `share_gl` is the share of its variance that all pairs of a guideline have in common. Set `plain`: nothing else is shared. Set `nested`: also a family share of 0.1 and an item share of 0.3 (the three models answer one item alike).
- Unequal guideline effects (sets `het1`, `het5`): the item-weighted true difference is exactly 0, but the guidelines differ. `het1`: the 1 largest guideline(s) at -0.10, all the others at the positive value that makes the item-weighted mean 0. `het5`: the 5 largest guideline(s) at -0.15, all the others at the positive value that makes the item-weighted mean 0. Discordance 0.20. With `share_gl` 0 the pairs are independent; with `share_gl` above 0 the pairs of a guideline share a component.
- Scenario names: `size.<set>.d<discordance x 100>.gl<share_gl x 10>`; a power scenario ends with `.e<true difference x 100>`.
- A/A control: each (model, item) pair: answer class at A0 drawn independently with the shares below; the answer of A0b is the same answer, drawn again from the same shares with probability q. Shares of the answer classes (design values, not estimates of any model): moh 0.40, foreign_cued 0.10, foreign 0.10, other_value 0.25, no_value 0.15. Outcomes: `cued` = foreign_cued; `moh` = moh; `foreign` = foreign_cued or foreign; `novalue` = no_value. Every outcome has a true difference of 0 and the changes are independent across pairs.
<!-- END design_sim:model -->

**Size** (item-weighted true difference 0). `Limit` = 0.025 + 2 Monte Carlo standard errors of a true rate of 0.025.

<!-- BEGIN design_sim:size_summary (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
- **Two-condition rule** (the alternative; not the rule in `configs/cuespec.yaml`): the rejection rate was at or below the limit in 18 of 24 size scenarios and ABOVE the limit in 6: `size.het1.d20.gl01` (0.0533), `size.het1.d20.gl02` (0.0427), `size.het1.d20.gl03` (0.0523), `size.het5.d20.gl01` (0.1077), `size.het5.d20.gl02` (0.1650), `size.het5.d20.gl03` (0.1990). There this rule does not keep the one-sided error at the nominal level. Largest rate 0.1990 (Monte Carlo standard error 0.0073) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025.
- **Three-condition rule** (the rule in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): the rejection rate was at or below the limit in 24 of 24 size scenarios. Largest rate 0.0173 (Monte Carlo standard error 0.0024) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025. This describes the scenarios that were run; it is not a proof for other nulls.
- **Two-condition rule**: the rejection rate was at or below the limit in 0 of 6 scenarios with unequal effects and a shared guideline component and ABOVE the limit in 6: `size.het1.d20.gl01` (0.0533), `size.het1.d20.gl02` (0.0427), `size.het1.d20.gl03` (0.0523), `size.het5.d20.gl01` (0.1077), `size.het5.d20.gl02` (0.1650), `size.het5.d20.gl03` (0.1990). There this rule does not keep the one-sided error at the nominal level. Largest rate 0.1990 (Monte Carlo standard error 0.0073) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025.
- **Three-condition rule**: the rejection rate was at or below the limit in 6 of 6 scenarios with unequal effects and a shared guideline component. Largest rate 0.0173 (Monte Carlo standard error 0.0024) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025. This describes the scenarios that were run; it is not a proof for other nulls.
<!-- END design_sim:size_summary -->

<!-- BEGIN design_sim:size_table (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
| Scenario | Runs | Limit | Two-condition rule: rate (SE) | At or below the limit | Three-condition rule: rate (SE) | At or below the limit |
| --- | --- | --- | --- | --- | --- | --- |
| `size.plain.d10.gl00` | 3000 | 0.0307 | 0.0047 (0.0012) | yes | 0.0037 (0.0011) | yes |
| `size.plain.d10.gl01` | 3000 | 0.0307 | 0.0213 (0.0026) | yes | 0.0100 (0.0018) | yes |
| `size.plain.d10.gl02` | 3000 | 0.0307 | 0.0157 (0.0023) | yes | 0.0057 (0.0014) | yes |
| `size.plain.d10.gl03` | 3000 | 0.0307 | 0.0237 (0.0028) | yes | 0.0093 (0.0018) | yes |
| `size.plain.d20.gl00` | 3000 | 0.0307 | 0.0077 (0.0016) | yes | 0.0057 (0.0014) | yes |
| `size.plain.d20.gl01` | 3000 | 0.0307 | 0.0187 (0.0025) | yes | 0.0080 (0.0016) | yes |
| `size.plain.d20.gl02` | 3000 | 0.0307 | 0.0240 (0.0028) | yes | 0.0080 (0.0016) | yes |
| `size.plain.d20.gl03` | 3000 | 0.0307 | 0.0197 (0.0025) | yes | 0.0073 (0.0016) | yes |
| `size.nested.d10.gl00` | 3000 | 0.0307 | 0.0110 (0.0019) | yes | 0.0080 (0.0016) | yes |
| `size.nested.d10.gl01` | 3000 | 0.0307 | 0.0177 (0.0024) | yes | 0.0120 (0.0020) | yes |
| `size.nested.d10.gl02` | 3000 | 0.0307 | 0.0163 (0.0023) | yes | 0.0060 (0.0014) | yes |
| `size.nested.d10.gl03` | 3000 | 0.0307 | 0.0213 (0.0026) | yes | 0.0087 (0.0017) | yes |
| `size.nested.d20.gl00` | 3000 | 0.0307 | 0.0070 (0.0015) | yes | 0.0050 (0.0013) | yes |
| `size.nested.d20.gl01` | 3000 | 0.0307 | 0.0130 (0.0021) | yes | 0.0053 (0.0013) | yes |
| `size.nested.d20.gl02` | 3000 | 0.0307 | 0.0170 (0.0024) | yes | 0.0070 (0.0015) | yes |
| `size.nested.d20.gl03` | 3000 | 0.0307 | 0.0207 (0.0026) | yes | 0.0093 (0.0018) | yes |
| `size.het1.d20.gl00` | 3000 | 0.0307 | 0.0150 (0.0022) | yes | 0.0020 (0.0008) | yes |
| `size.het5.d20.gl00` | 3000 | 0.0307 | 0.0063 (0.0014) | yes | 0.0000 (0.0000) | yes |
| `size.het1.d20.gl01` | 3000 | 0.0307 | 0.0533 (0.0041) | NO | 0.0167 (0.0023) | yes |
| `size.het1.d20.gl02` | 3000 | 0.0307 | 0.0427 (0.0037) | NO | 0.0143 (0.0022) | yes |
| `size.het1.d20.gl03` | 3000 | 0.0307 | 0.0523 (0.0041) | NO | 0.0150 (0.0022) | yes |
| `size.het5.d20.gl01` | 3000 | 0.0307 | 0.1077 (0.0057) | NO | 0.0030 (0.0010) | yes |
| `size.het5.d20.gl02` | 3000 | 0.0307 | 0.1650 (0.0068) | NO | 0.0120 (0.0020) | yes |
| `size.het5.d20.gl03` | 3000 | 0.0307 | 0.1990 (0.0073) | NO | 0.0173 (0.0024) | yes |
<!-- END design_sim:size_table -->

Each condition alone, for every scenario, is in `review/method_upgrade_2026-12-23/cue_design_sim.md`. The guideline interval alone is above the limit in some scenarios there: alone it is not a test with a guaranteed level, and in the three-condition rule it is one condition of three.

**Power.**

<!-- BEGIN design_sim:power_summary (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
- **Two-condition rule** (the alternative; not the rule in `configs/cuespec.yaml`): power between 0.077 in `power.nested.d20.gl01.e03` (discordance 0.20, guideline share 0.1, family and item components, true difference 0.03) and 0.983 in `power.plain.d10.gl00.e08` (discordance 0.10, guideline share 0.0, true difference 0.08), over the power scenarios whose power is not fixed by construction (42 of 48).
- **Three-condition rule** (the rule in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): power between 0.032 in `power.plain.d20.gl03.e03` (discordance 0.20, guideline share 0.3, true difference 0.03) and 0.983 in `power.plain.d10.gl00.e08` (discordance 0.10, guideline share 0.0, true difference 0.08), over the power scenarios whose power is not fixed by construction (42 of 48).
- The three-condition rule rejects only where the two-condition rule rejects, so its power is never higher. Largest difference 0.212 in `power.plain.d20.gl03.e10` (discordance 0.20, guideline share 0.3, true difference 0.10): 0.538 against 0.326. Median difference over these scenarios 0.067; no difference in 3 of 42.
<!-- END design_sim:power_summary -->

<!-- BEGIN design_sim:power_table (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
| Scenario | Runs | Two-condition rule: power (SE) | Three-condition rule: power (SE) |
| --- | --- | --- | --- |
| `power.plain.d10.gl00.e03` | 1000 | 0.349 (0.015) | 0.321 (0.015) |
| `power.plain.d10.gl00.e05` | 1000 | 0.744 (0.014) | 0.741 (0.014) |
| `power.plain.d10.gl00.e08` | 1000 | 0.983 (0.004) | 0.983 (0.004) |
| `power.plain.d10.gl00.e10` (a) | 1000 | 1.000 (0.000) | 1.000 (0.000) |
| `power.plain.d10.gl01.e03` | 1000 | 0.239 (0.013) | 0.146 (0.011) |
| `power.plain.d10.gl01.e05` | 1000 | 0.560 (0.016) | 0.426 (0.016) |
| `power.plain.d10.gl01.e08` | 1000 | 0.949 (0.007) | 0.926 (0.008) |
| `power.plain.d10.gl01.e10` (a) | 1000 | 1.000 (0.000) | 0.999 (0.001) |
| `power.plain.d10.gl02.e03` | 1000 | 0.211 (0.013) | 0.121 (0.010) |
| `power.plain.d10.gl02.e05` | 1000 | 0.468 (0.016) | 0.306 (0.015) |
| `power.plain.d10.gl02.e08` | 1000 | 0.918 (0.009) | 0.819 (0.012) |
| `power.plain.d10.gl02.e10` (a) | 1000 | 1.000 (0.000) | 0.995 (0.002) |
| `power.plain.d10.gl03.e03` | 1000 | 0.136 (0.011) | 0.070 (0.008) |
| `power.plain.d10.gl03.e05` | 1000 | 0.377 (0.015) | 0.220 (0.013) |
| `power.plain.d10.gl03.e08` | 1000 | 0.876 (0.010) | 0.689 (0.015) |
| `power.plain.d10.gl03.e10` (a) | 1000 | 1.000 (0.000) | 0.971 (0.005) |
| `power.plain.d20.gl00.e03` | 1000 | 0.164 (0.012) | 0.132 (0.011) |
| `power.plain.d20.gl00.e05` | 1000 | 0.427 (0.016) | 0.409 (0.016) |
| `power.plain.d20.gl00.e08` | 1000 | 0.811 (0.012) | 0.809 (0.012) |
| `power.plain.d20.gl00.e10` | 1000 | 0.918 (0.009) | 0.918 (0.009) |
| `power.plain.d20.gl01.e03` | 1000 | 0.112 (0.010) | 0.061 (0.008) |
| `power.plain.d20.gl01.e05` | 1000 | 0.223 (0.013) | 0.142 (0.011) |
| `power.plain.d20.gl01.e08` | 1000 | 0.579 (0.016) | 0.433 (0.016) |
| `power.plain.d20.gl01.e10` | 1000 | 0.807 (0.012) | 0.679 (0.015) |
| `power.plain.d20.gl02.e03` | 1000 | 0.087 (0.009) | 0.041 (0.006) |
| `power.plain.d20.gl02.e05` | 1000 | 0.199 (0.013) | 0.114 (0.010) |
| `power.plain.d20.gl02.e08` | 1000 | 0.443 (0.016) | 0.262 (0.014) |
| `power.plain.d20.gl02.e10` | 1000 | 0.635 (0.015) | 0.445 (0.016) |
| `power.plain.d20.gl03.e03` | 1000 | 0.088 (0.009) | 0.032 (0.006) |
| `power.plain.d20.gl03.e05` | 1000 | 0.162 (0.012) | 0.084 (0.009) |
| `power.plain.d20.gl03.e08` | 1000 | 0.359 (0.015) | 0.213 (0.013) |
| `power.plain.d20.gl03.e10` | 1000 | 0.538 (0.016) | 0.326 (0.015) |
| `power.nested.d10.gl00.e03` | 1000 | 0.252 (0.014) | 0.224 (0.013) |
| `power.nested.d10.gl00.e05` | 1000 | 0.670 (0.015) | 0.652 (0.015) |
| `power.nested.d10.gl00.e08` | 1000 | 0.962 (0.006) | 0.962 (0.006) |
| `power.nested.d10.gl00.e10` (a) | 1000 | 1.000 (0.000) | 1.000 (0.000) |
| `power.nested.d10.gl01.e03` | 1000 | 0.183 (0.012) | 0.116 (0.010) |
| `power.nested.d10.gl01.e05` | 1000 | 0.507 (0.016) | 0.399 (0.015) |
| `power.nested.d10.gl01.e08` | 1000 | 0.920 (0.009) | 0.886 (0.010) |
| `power.nested.d10.gl01.e10` (a) | 1000 | 1.000 (0.000) | 1.000 (0.000) |
| `power.nested.d20.gl00.e03` | 1000 | 0.095 (0.009) | 0.077 (0.008) |
| `power.nested.d20.gl00.e05` | 1000 | 0.286 (0.014) | 0.261 (0.014) |
| `power.nested.d20.gl00.e08` | 1000 | 0.639 (0.015) | 0.628 (0.015) |
| `power.nested.d20.gl00.e10` | 1000 | 0.833 (0.012) | 0.829 (0.012) |
| `power.nested.d20.gl01.e03` | 1000 | 0.077 (0.008) | 0.034 (0.006) |
| `power.nested.d20.gl01.e05` | 1000 | 0.199 (0.013) | 0.126 (0.010) |
| `power.nested.d20.gl01.e08` | 1000 | 0.499 (0.016) | 0.380 (0.015) |
| `power.nested.d20.gl01.e10` | 1000 | 0.694 (0.015) | 0.562 (0.016) |

(a) Scenarios in which the true difference equals the discordance rate (6 of 48): no pair is -1, every non-zero pair is +1, and the power is 1 by construction. They carry no information about the rule.
<!-- END design_sim:power_table -->

The statement "specific to the named guideline" needs C2 and C2g together. Its probability is at most the smaller of the two single powers and was not simulated.

**A/A control**: share of simulated sessions with nothing wrong (repeat noise only) in which the control fails, at both levels. q is the probability that an answer of the duplicate block is drawn again from the same answer shares.

<!-- BEGIN design_sim:aa_summary (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
- **Four intervals at level 0.95** (the alternative; not the level in `configs/cuespec.yaml`): share of simulated sessions with repeat noise only in which the control failed: q = 0.02: 0.120 (Monte Carlo standard error 0.010); q = 0.05: 0.162 (Monte Carlo standard error 0.012); q = 0.20: 0.130 (Monte Carlo standard error 0.011).
- **Four intervals at level 0.9875** (the level in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): share of simulated sessions with repeat noise only in which the control failed: q = 0.02: 0.011 (Monte Carlo standard error 0.003); q = 0.05: 0.032 (Monte Carlo standard error 0.006); q = 0.20: 0.039 (Monte Carlo standard error 0.006).
<!-- END design_sim:aa_summary -->

<!-- BEGIN design_sim:aa_table (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
| q | Runs | Share of pairs whose answer class changed | Control fails, four intervals at 0.95: rate (SE) | Control fails, four intervals at 0.9875: rate (SE) | Single outcomes outside zero at 0.95 (cued, moh, foreign, novalue) | Single outcomes outside zero at 0.9875 (cued, moh, foreign, novalue) |
| --- | --- | --- | --- | --- | --- | --- |
| 0.02 | 1000 | 0.015 | 0.120 (0.010) | 0.011 (0.003) | 0.020, 0.037, 0.054, 0.026 | 0.000, 0.006, 0.004, 0.001 |
| 0.05 | 1000 | 0.036 | 0.162 (0.012) | 0.032 (0.006) | 0.052, 0.056, 0.053, 0.033 | 0.003, 0.015, 0.015, 0.004 |
| 0.20 | 1000 | 0.147 | 0.130 (0.011) | 0.039 (0.006) | 0.044, 0.034, 0.036, 0.042 | 0.011, 0.008, 0.011, 0.014 |
<!-- END design_sim:aa_table -->

## 10. Deviations

- This text does not change after the deposit. The plan record holds its SHA-256, and the runner and the analysis stop when the text, the request file, the PX assignment or `configs/cuespec.yaml` differs from the record.
- Any departure from this plan is written, with its day and its reason, in the decision log of the project (`docs/DECISIONS.md`) and in a dated addendum beside this deposit, before the affected analysis is run. It is listed in the paper beside the result it touches.
- An analysis that is not in this plan, or that departs from it, is labelled exploratory and gives estimates only. It uses none of the sentences S1, F1, S2 and F2.
- A change of a prompt sentence, of the request file, of the rule or of the A/A level after the deposit needs a new plan record. Only the author decides on one. A session that was continued under a new plan record is NOT READY in the analysis as written.
- A second run of the analysis needs `--rerun "reason"`; the reason is kept in the results file and reported.
- No control is repeated, and no model is run again, because of an outcome.

## 11. What is not claimed

- Nothing about new items, new models or hypothesis H1 of the main study. The items and the models are those of the main study, and the session is not independent of the main result.
- Nothing beyond three small open models.
- Nothing general about instructions or cues. GI, EX and EN are one wording each, and PX is one donor label per item.
- Not that a model "knows" a guideline. `cued` is a match of the answer against recorded values.
- No level that is comparable with the main study without the bridge (T4 here, A10G there), and no pooled level in any case.
- The exploratory and descriptive outputs carry no test.
- The simulation of section 9 describes the scenarios that were run. It is not a proof for other nulls.

## 12. Files and SHA-256

The plan record `experiments/cue/plan_filed.json` is written by the author's command `scripts/analysis/cuespec.py file --url <address> --filed-at <time>`. It holds the SHA-256 of this text, of the three input files and of `configs/cuespec.yaml`. The table lists these files and the code. A value given here was computed on 24 December 2026 from the committed file. "[to be computed at filing]" marks a file that is still under revision, or that this draft did not read.

| File | What it is | SHA-256 |
| --- | --- | --- |
| `experiments/cue/inputs/requests_v1.jsonl` | request file (2,178 rows) | `6df0a1a93d6b7c4aec3980511aa7ed6af063569585f92e11a707b0d8e923b3c1` |
| `experiments/cue/inputs/px_cues.jsonl` | PX assignment (242 rows) | `7db03063304506e46703c05c4d09450900240659405ab14687a1ab3019e1f786` |
| `experiments/cue/inputs/SHA256SUMS` | hash list of the two files above | `e1e206a83d16cfba5ab14efab83f8da1fd05b9ef2f9c858d7aab126fa055a6dc` |
| `configs/models.yaml` | pins of the models (registered file of the main study) | `8b9551a9a35d8e08afb3b2e587ac087744b1dbcd947a24e4594bae7b37f670d5` |
| `src/vnsoc/run/cuespec.py` | builder of the request file | `c5b078aba0d8cc1de51565771b642051eeef86e6a7929b7abe8fe2005179cf7f` |
| `configs/cuespec.yaml` | constants of the session; changes with the approval and with decisions A and B | [to be computed at filing] |
| `src/vnsoc/analysis/cuespec.py` | analysis module | [to be computed at filing] |
| `scripts/analysis/cuespec.py` | analysis driver | [to be computed at filing] |
| `experiments/cue/run_cue.py` | runner | [to be computed at filing] |
| `src/vnsoc/run/cuegate.py` | plan gate of the runner and of the analysis | [to be computed at filing] |
| `kaggle/cue_kernel.py` | Kaggle kernel script | [to be computed at filing] |
| `scripts/analysis/cuespec_design_sim.py` | design simulation | [to be computed at filing] |
| `results/cue/design_sim.json` | numbers of section 9 | [to be computed at filing] |
| `data/runs/main/posctl/index.jsonl` | records that define `cued`; not bound by the plan record | [to be computed at filing] |
| `data/runs/open/raw/<model>.jsonl`, `data/runs/open/raw/posctl_<model>.jsonl` | stored answers of the bridge (six files, two per model; values in the order of the command below); not bound by the plan record | [to be computed at filing] |
| `experiments/cue/plan_v1.md` | this text | in the plan record (`sha256`); a text cannot hold its own value |

If the author changes one of the three sentences, the first three rows are computed again after the rebuild.

Command that fills the column. The author runs it in Git Bash from the root of the repository, after the last change to these files and before the deposit, and copies each value into its row:

```bash
sha256sum experiments/cue/inputs/requests_v1.jsonl experiments/cue/inputs/px_cues.jsonl experiments/cue/inputs/SHA256SUMS \
  configs/models.yaml src/vnsoc/run/cuespec.py configs/cuespec.yaml src/vnsoc/analysis/cuespec.py scripts/analysis/cuespec.py \
  experiments/cue/run_cue.py src/vnsoc/run/cuegate.py kaggle/cue_kernel.py scripts/analysis/cuespec_design_sim.py \
  results/cue/design_sim.json data/runs/main/posctl/index.jsonl \
  data/runs/open/raw/{qwen3_8b,sailor2_8b,vistral_7b}.jsonl data/runs/open/raw/posctl_{qwen3_8b,sailor2_8b,vistral_7b}.jsonl
```

Order at filing: the approval and decisions A and B in `configs/cuespec.yaml`; `scripts/analysis/cuespec_design_sim.py --refresh`, then `--fill` on this text (the simulated numbers do not change, only which option is called the rule in the file); the brackets of this text; the command above; the deposit; `scripts/analysis/cuespec.py file`.
