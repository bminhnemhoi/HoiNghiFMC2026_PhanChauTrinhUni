# GPU experiment proposals, candidate-likelihood lens (LIK-1, LIK-2)

Date: 23 December 2026. Written by an AI agent as one of three independent designers. Design only: no job was
launched, no kernel or dataset pushed, no model pulled, Ollama not started, nothing spent.

How this file was made. Read: `inventory.md`, `methods_lit.md`, `infra_kaggle.md`, `infra_modal.md` and
`novelty_update.md` in this folder; `review/jamia_2026-12-16/blind_review.md` (F1, M1 to M10); `configs/conditions.yaml`,
`models.yaml`, `posctl.yaml`, `addendum5.yaml`, `gtfeng.yaml`, `project.yaml`, `registered_inputs.yaml`;
`src/vnsoc/run/engine.py`, `run/posctl.py`, `run/prompts.py`, `match/decoys.py`, `match/atom_flags.py`,
`analysis/atom_rules.py` (parts). I did not read the two other designers' files. Design counts below were computed
today from `data/frozen/atoms_v1.jsonl`, `data/frozen/questions_v1.jsonl`, `data/frozen/grading_v1.yaml` and
`extension/inputs/requests_v1.jsonl` (prompts only) with throwaway scripts kept outside the repository. No model output
was read: not `frame.parquet`, not `data/runs/`, nothing under `data/runs/extension/`. No `.env` or credential file was
opened. Outside requests: the arXiv API (five id checks, three keyword searches) and the llama-cpp-python documentation
page, with a generic client name.

Status words: **counted** = computed today from frozen files; **verified** = read today in official documentation or
an API record (URL in section 9); **estimate** = my assumption, to be replaced by the smoke test; **unverified** = I
could not confirm it.

---

## 0. Bottom line

1. **LIK-1 (recommended, confirmatory if filed first).** For each numeric H1 item and each of the three main-study
   models, compute the exact probability the model assigns to each candidate number as the value on the forced
   answer line, under the registered A1 prompt. Test whether the foreign value gets more probability than code-drawn
   comparators matched on distance, direction and roundness (L1), and whether that advantage survives after each
   number's question-independent probability, measured on the same model with other questions of the same unit, is
   removed (L2). Inference is a label-exchange randomisation test within item, clustered by conflict family.
   Free Kaggle T4, about 2 to 10 GPU hours; Modal only as a fallback (at most 4.5 USD, from 1 January).
2. **LIK-2 (exploratory, same session).** The same measurement for first-line drug items, where no code-drawn decoy
   existed: the foreign drug name against six drug names drawn by code from other recommendations of the same
   guideline, with a domain-conditional normalisation that removes name length and name frequency. It also tests
   whether the agent-proposed drug decoys were unusually weak comparators.
3. **A design finding that needs no GPU.** An ensemble that is exactly matched on distance, direction and roundness
   mostly does not exist. Of 115 usable numeric items, 114 have a valid exact mirror, only 35 have a same-side
   balanced pair, and only 87 have any comparator at least as round as the foreign value (counted). A large ensemble
   would have to relax distance, and then the foreign value, which is usually the nearest round number to the MoH
   value, wins for a trivial reason. LIK-1 therefore uses a small exactly matched set and removes familiarity with
   the model's own prior instead of a bigger, looser ensemble.
4. **Both experiments can come out against the paper**, and the report states in advance what each outcome will be
   said to mean (section 4.9).
5. **What neither can do:** show where a value came from, check that a conflict is clinically real (F1), or replace
   free generation as the description of what a user sees.

---

## 1. What the lens measures, and why it is not a duplicate

The registered H1 compares 0/1 matches of one generated answer per item with one decoy. Three things make that
comparison fragile, and the reviewers named all three: answer extraction and tolerance windows (M3), the rule for
matches that are also MoH values elsewhere (M4), and one hand-fixed decoy per item that is not matched on roundness
or familiarity (M2).

A candidate-likelihood measurement removes the first two by construction and attacks the third directly:

- no answer is extracted and no tolerance is applied: a score belongs to an exact string;
- every item gives a continuous contrast for every model, including items where the greedy answer was the MoH value
  or something unrelated, so one comparator per item is no longer a coin flip;
- the model's own probability for a number under *other* questions is observable. That is a direct measure of how
  familiar a number is *to that model*, which `inventory.md` lists as unavailable from any corpus on disk (C.4,
  "A frequency in general training text is not available").

Existing analyses that touch log-probabilities or baselines, and how LIK differs:

| Existing | What it uses | Difference |
| --- | --- | --- |
| A5.4 (Addendum 5) | Mean log-probability of the tokens the model generated, as a confidence score (AUROC) | Scores only what was generated; no candidate is forced; no comparator |
| GT-FENG Rule 7 (Add. 4 §17.1) | Shifts the generated wrong answers by ±1 to ±5 steps and recounts matches | A baseline on generated answers; no model probability |
| Positive control PC (Add. 4 §17.2) | Generation under a foreign cue | Generation; LIK reuses the PC prompt as one condition |
| S1, S3, decoy origin (g) | Direction correction, roundness stratum, origin strata of the frozen decoy on generated answers | Same single decoy, same 0/1 outcome |

Three arXiv keyword searches today (candidate log-likelihood with clinical guideline; numerical token probability
with guideline; log-probability with medical threshold) returned no record. That is not a systematic search.
`novelty_update.md` reports no clinical study with a pre-specified decoy; I found none that scores guideline values
by likelihood either.

Method lineage (all records verified today through the arXiv API; published venues not verified):
- Exposure of a planted string as its rank among same-format alternatives: Carlini et al., arXiv 1802.08232.
- Exact tests from exchangeability of the real item with alternatives: Oren et al., arXiv 2310.17623.
- Domain-conditional PMI: reweigh each option by its a priori likelihood within the task, to compensate for
  surface-form competition: Holtzman et al., arXiv 2104.08315 (abstract read).
- Content-free input to estimate a model's bias toward answers that are "common in the pre-training data":
  Zhao et al., arXiv 2102.09690 (abstract read).
- Paired label-exchange randomisation with few clusters, Monte Carlo P values, entrapment: Rosenbaum 2002, Canay et
  al. 2017, Phipson and Smyth 2010, Wen et al. 2025, as verified in `methods_lit.md` (not re-verified by me).

---

## 2. Design counts from the frozen atoms (counted today; no model output involved)

H1 set: 242 atoms. By value kind: 145 numeric, 82 drug regimen, 12 blood pressure, 2 categorical, 1 schedule.

Numeric items, anchor pair (v, f) = MoH item and nearest conflicting foreign item, as `atom_flags._anchor` defines it
(the pair the registered decoy mirrors):

| Step (applied in this order) | Items left | Removed and why |
| --- | --- | --- |
| Numeric H1 atoms | 145 | |
| Not a log-scale unit | 143 | 2 viral-load items |
| Anchor values are single points | 134 | 9 with a range on either side |
| Both recorded in the atom's unit | 125 | 9 where the MoH or the foreign anchor value is in another unit (a converted string would be a derived value) |
| Two different numbers, both greater than zero | 118 | 7 where one value is 0 ("no lower limit"); none where the two numbers are equal |
| At least one valid code-drawn comparator | **115** | 3 where every comparator equals a recorded value or is not positive |

The 115 items lie in 93 conflict families and 20 guidelines; the largest guideline has 21 items. No candidate value
reaches 1,000 (no thousands separator to handle); 20 items have a decimal candidate; 14 have more than one conflicting
foreign value.

Comparators available (definitions in section 4.3):

| Comparator unit | Items with it | Of these, at least as round as the foreign value |
| --- | --- | --- |
| C1 exact mirror (distance d, other side) | 114 | 85 |
| C2 same-side balanced pair (f − g, f + g) | 35 | 21 |
| C3 mirror rounded onto the foreign value's grid, distance ratio 0.8 to 1.25 | 2 | 2 |

- Set **I1** (at least one round-matched unit): 87 items, 73 families, 17 guidelines. 66 items have one such unit,
  21 have two.
- Set **I2** (at least one unit of any roundness and at least one donor question): 111 items, 89 families,
  20 guidelines. 89 items have five donors, 22 have one to four.
- The frozen decoy equals the exact mirror for 102 of the 115 items and differs for 13.
- The anchor foreign value equals an MoH value recorded elsewhere for the same parameter (the strict rule, scope
  `param`) in 41 of the 111 items of I2 and 30 of the 87 of I1. The mirror does so in 10 of the 114 items that
  have one.
- A "documented placebo" (a value recorded for another atom with the same unit, at 0.8 to 1.25 times the distance)
  exists for 34 items.

Why the ensemble is small. Exactly one number lies at distance d on the other side. A same-side pair needs
d ≥ 2 grid steps; most conflicts are neighbours on their own grid (65 against 60 years, 7 against 6 tablets,
4.5 against 4 g). Any further decoy is either farther from the MoH value than the foreign value or less round than it.
Both give the foreign value an advantage that has nothing to do with a foreign guideline. This is reviewer point
M2(a) seen from the design side, and it is why L2 below does the work that a larger ensemble cannot.

Drug items (LIK-2): of 82, 56 have a single-drug conflicting foreign value that is in `configs/drug_display.yaml` and
is not a prefix of another recorded name; 52 of these (39 families, 10 guidelines) also have at least six other
single-drug names recorded elsewhere in the same guideline and at least one donor question.

These counts are planning values. The registered builder recomputes them, and the plan files the builder's numbers.

---

## 3. Tokenisation and normalisation problems, and the rule adopted for each

No tokenizer could be inspected: the laptop holds no model blob today and no model may be pulled. Every rule below is
therefore tokenizer-agnostic, and the smoke test checks it on non-study prompts before the plan is filed.

| Problem | Rule |
| --- | --- |
| A number may be one token or several, and the split differs by model | Teacher-force the candidate string as the tokenizer itself splits `prompt + stub + candidate`; sum the log-probabilities of all its tokens. No assumption of one token per digit. |
| "5" is a prefix of "50", "5,5" and "5-7" | Add an exact end-of-number term: one minus the probability that the next piece continues the number. Pieces starting with a digit, or with "." or "," followed by a digit, count as continuation. For a piece that is exactly ".", ",", "-", "–", " -", " –" or "/" and has probability above 0.01, one extra forward step gives the probability that a digit follows; that product is subtracted. Below 0.01 the piece is ignored (bounded error 0.01 per piece). |
| Vietnamese decimal comma against decimal point | Two surface forms per non-integer ("2,5" and "2.5"); probabilities are added (log-sum-exp). Integers have one form. No candidate reaches 1,000, so no thousands form (counted). |
| Comparator words before the number ("≥", "trên", "dưới"), bold marks, restated question | The score is conditional on the answer line starting directly with a number. Within an item this is a common factor, so ranks do not change. The mass on a numeric first piece (`p_num_first`) is stored per prompt as a diagnostic and a gate (section 4.7). |
| Units | Not scored. The question names the unit and all candidates of an item share it. Items whose foreign value is recorded in another unit are excluded (9, counted). |
| Token merging across the stub boundary | Let P = tokens of `prompt + stub`, T = tokens of `prompt + stub + candidate`. Per item, scoring starts at the shortest common prefix of P and T over all its candidates, so every candidate is conditioned on the same context. Rows with a merge are flagged. |
| Leading space after "ĐÁP ÁN:" and at the start of the assistant turn | One ASCII space before the number. The stub's own leading whitespace per model ("" or " ") is the variant with the higher mean stub log-probability on the 20 non-study smoke prompts; it is frozen in the config before filing. |
| Candidates of different length (digits, decimals) | No length normalisation for numbers: the score is the probability of a complete answer, including the end term, which is the quantity of interest. Length and familiarity enter L2 through the prior, not through an ad hoc divisor. |
| Drug names: many tokens, two spellings, different lengths, different base rates | LIK-2 scores two forms (Vietnamese and English spelling of `configs/drug_display.yaml`, first letter upper-case), adds them, and uses domain-conditional PMI: the same name's log-probability under other first-line questions of the same guideline is subtracted. No end term: the score is "the answer starts with this drug", and items where a candidate is a prefix of another recorded name are excluded. |
| Blood pressure ("140/90"), schedules, ranges, regimens of several drugs | Excluded from both experiments. No code rule gives matched alternatives, and the strings have no single natural form. |
| Chat template | The rendered prompt comes from the pinned Ollama (`_debug_render_only`, present in source at both tags, undocumented; response key unverified). Fallback: a per-model renderer written from the registered templates, accepted only if its token count equals Ollama's `prompt_eval_count` on all 50 non-study prompts. |

---

## 4. LIK-1: do the models themselves put more probability on the foreign value than on matched comparators?

### 4.1 Question and hypotheses

Under the registered A1 prompt (same question, same MoH cue, same answer-line instruction), with the answer line
forced, is the probability a model assigns to the recorded foreign value higher than the probability it assigns to
code-drawn values at the same distance from the MoH value?

- **L1 (primary).** With comparators at least as round as the foreign value, the foreign value wins more than half of
  the within-item comparisons. Set I1.
- **L2 (key secondary, tested only if L1 is supported).** The same after subtracting each value's log-probability
  under donor questions (other clinical questions with the same unit). Set I2, all comparator units.

Serves: M2(a) and (b) (roundness, direction, familiarity, one noisy decoy), M4 (ambiguous matches: reported on the
items whose foreign value is not an MoH value elsewhere), M6 (cue baseline on the same items), M7 (a test that needs
no large-sample argument). It does not serve F1 or M3.

### 4.2 Items, models, conditions

- **Items:** the numeric H1 atoms that pass the rule of section 2 (115 by today's count).
- **Models:** `qwen3_8b` (thinking disabled), `sailor2_8b`, `vistral_7b`, the registered GGUF files with the weights
  digests of `configs/models.yaml local_engine.pins`. No extension model: their outputs must not be analysed before
  the single registered grading, and loading their blobs outside Ollama is unverified.
- **Conditions per item:**

| Cell | Prompt | Candidates scored | Use |
| --- | --- | --- | --- |
| A1 | Registered Vietnamese A1 prompt, taken byte for byte from `extension/inputs/requests_v1.jsonl` | All: MoH value, every conflicting foreign point value, C1 to C3, frozen decoy, documented placebo, neighbourhood profile | L1, L2, positive control |
| A0 | Registered no-cue prompt, same source | MoH, foreign, C1 to C3, frozen decoy, placebo | No-cue condition |
| PC | Registered foreign-cue prompt, same source. The cue names the record chosen by the registered `posctl.cue_record`; items whose cued value is not the anchor value are left out of control C3 and counted | Same | Cue-switch positive control |
| D1 to D5 | A1 template with a donor question | Same | Prior for L2; shuffled-item negative control |
| CAL | 30 general-knowledge questions with one known number (days in a week, minutes in an hour, …), A0 template; written and hashed before filing; not study items | Truth and four neighbours | Instrument gate |

- **Stub.** The assistant turn is opened and the text `ĐÁP ÁN:` (the registered answer-line marker) is written as its
  first content. Candidates continue from there.
- **Donors.** For item i: Vietnamese short questions of other frozen numeric atoms (937 have one, counted) with the
  same canonical unit and a different conflict family, such that no candidate of item i is a recorded value of the
  donor atom. Up to five, taken in ascending order of SHA-256("20261223|" + item id + "|" + donor id). Items with no
  donor leave I2 (4, counted).
- **Role blindness.** The request file lists candidates as `c0 … cK` in a seeded order. The role map (MoH, foreign,
  comparator) is a second file that is hashed, stays on the laptop and is joined only by the analysis code.

### 4.3 Candidates (all drawn by code from the frozen atom; nothing chosen by hand)

Let v and f be the anchor values, s = sign(f − v), d = |f − v|, g = min(roundness(v), roundness(f)) with the frozen
`decoys.roundness`. A candidate is valid if it is positive and does not fall inside any recorded value of the atom
(MoH, foreign including derived, superseded, neighbouring context).

- **C1 exact mirror:** m = v − s·d. Same distance, other side. This is the comparator the registered design argues
  from (symmetric scatter around the MoH value); for 102 of 115 items it is the frozen decoy itself.
- **C2 same-side balanced pair:** f − g and f + g, only if d ≥ 2g and both are valid and on the foreign side. Matched
  on direction; mean distance exactly d. Its score is the mean of the two log scores.
- **C3 rounded mirror** (only when C1 is missing or less round than f): the multiple of roundness(f) on the mirror
  side whose distance ratio to d is nearest 1 and inside the registered band 0.8 to 1.25.
- **Round-matched** flag of a unit: every member has roundness ≥ roundness(f) (the registered S3 definition).
- **Also scored, not in L1 or L2:** the frozen decoy when it differs from m; a documented placebo (nearest to
  distance ratio 1 inside 0.8 to 1.25 among values recorded for other atoms with the same unit); the neighbourhood
  profile v ± j·g for j = 1 … 6 (A1 only), for a descriptive figure of where MoH, foreign and mirror values sit.

Mean 4.2 candidate values per item without the profile (478 over 115 items, counted).

### 4.4 Scoring algorithm (per model, per prompt)

```
R   = rendered chat prompt (from Ollama) + stub
P   = tokenize(R)                       # add_bos and special as fixed per model in the smoke test
eval(P); l0 = log_softmax(logits at the last position)
p_num_first = sum of exp(l0[t]) over pieces t whose text is an optional space followed by a digit
for each candidate x, for each surface form s of x:
    T = tokenize(R + " " + s);  j = item-wide shortest common prefix of P and T
    restore the context to j tokens;  eval(T[j:])
    lp   = sum over k of log_softmax(logits[j-1+k])[T[j+k]]
    pend = 1 - P(next piece starts with a digit, or with "." or "," then a digit)
             - sum over ambiguous pieces a with p(a) > 0.01 of p(a) * P(digit follows | a)   # one extra step each
    S_form = lp + log(max(pend, 1e-12))
S(x) = logsumexp over forms
row  = {request_id, model_key, cand_id, form, token ids, pieces, per-token logprobs, pend, S_form, p_num_first,
        boundary flag, prompt SHA-256, seconds}
```

Per-token values are stored so that any pre-specified aggregate can be recomputed without a second run. The runner
never prints a score.

Derived quantities (analysis code only):
- prior of x for item i and model m: S0(x) = log of the mean over donors of exp(S under donor prompt);
- adjusted score: S_adj(x) = S_A1(x) − S0(x);
- conditional probability: exp(S(x)) / `p_num_first`.

### 4.5 Engine and hardware

- **Primary route: Kaggle, T4 × 2, one private kernel.** Ollama 0.40.16 pulls the registered tags into `/tmp`
  (no token), renders the prompts and runs the control cells on GPU 0. `llama-cpp-python` loads the same blob on
  GPU 1 (`n_gpu_layers=-1`, `logits_all=True`, `n_ctx=2048`, `n_batch=512`, `seed=0`), after checking the GGUF magic
  and the SHA-256 against the pin. Version to file: 0.3.37 if it passes the smoke test (newest wheel on the cu124 and
  cu130 indexes per `infra_kaggle.md`).
- **Why hardware of record does not matter here.** Every contrast is within one job: all candidates and all cells of
  a model are scored in the same process on the same GPU. Nothing is paired with the A10G outputs of the main study.
- **Prefix reuse.** `eval(P)` once per prompt, then remove the cache beyond the prefix and evaluate only the
  candidate tokens. The library's own `generate()` does this with `kv_cache_seq_rm` (seen in the documented source);
  using it directly is an internal call. The smoke test compares cached and uncached scores on 100 strings; if any
  differs by more than 1e-3 nats, the run uses `reset()` plus a full `eval` for every string.
- **Fallback: Modal A10G** with the new file `scripts/modal_score.py` of `infra_modal.md` §3.3 (blobs read-only from
  the existing Volume), from 1 January 2027, LIK-1 only, and only if the Modal smoke test projects at most 4.5 USD by
  the ledger convention. That image has no Ollama, so on this route gate G2 compares with the token
  log-probabilities stored by the main run for grader-validation atoms (as `infra_modal.md` §3.2 proposes), control
  C6 is dropped, and control C7 uses the stored main-study A1 answers of the same items (same GPU type).
- **If neither route can load the blobs:** LIK-1 is not run as a confirmatory experiment. The Ollama top-20 walk
  (censored beyond rank 20, no end term) may be reported as exploratory for the first number token only.

### 4.6 Gates (thresholds are design choices fixed here; the smoke test may show they need changing, which must
happen before filing, never after)

| Gate | Test, on non-study prompts unless stated | Consequence of failure |
| --- | --- | --- |
| G0 files | SHA-256 of request file, candidate file, code bundle, blob; Ollama version; manifest or registered `manifest_alt`; plan-filed record present | STOP |
| G1 rendering | Token count of the rendered prompt equals Ollama's `prompt_eval_count` on 50 of 50 prompts | STOP for that model |
| G2 engine | Ollama generates 20 smoke answers greedily with `logprobs`; llama-cpp-python teacher-forces the same tokens. Required: same top token at ≥ 95% of positions where Ollama's token has probability ≥ 0.6; median absolute log-probability difference ≤ 0.05 nats; 90th percentile ≤ 0.25 | Model reported separately as "engine not shown equivalent", not pooled |
| G3 instrument | CAL: the known number ranks first among its five candidates in ≥ 27 of 30 items | Model not pooled |
| G4 on-path | Median `p_num_first` over the model's A1 study prompts ≥ 0.5 (computed by the runner, no role known) | Model not pooled; reported |
| G5 quorum | At least two models pass G1 to G4 | Experiment reported as not interpretable; no verdict |

### 4.7 Outcomes and analysis

Per item i, model m, comparator unit u: w = 1 if S(f) > S(u), 0.5 if equal, 0 otherwise.
W_im = mean over the item's units; W_i = mean over the models that pass the gates.

- **T1 (primary)** = mean over I1 of (W_i − 0.5), raw scores, round-matched units only.
- **T2 (key secondary)** = mean over I2 of (W_i − 0.5), adjusted scores S_adj, all valid units.

Null hypothesis. Within an item the foreign value is exchangeable with its matched comparator, so the contrast is
symmetric about zero, jointly for the items of a conflict family and the three models.

Test. Label-exchange (sign-flip) randomisation: z_c = sum over the items of family c of (W_i − 0.5);
T* = sum of e_c·z_c / n with independent signs e_c = ±1 per family; 100,000 draws, seed 20261224; one-sided
P = (1 + number of T* ≥ T) / 100,001. Level 0.025 one-sided (the registered level). Interval: 95% BCa
family-cluster bootstrap, B = 10,000, seed 20261001, with the existing `confirmatory.cluster_interval`.

Decision rule (fixed sequence, so no alpha is split):
1. L1 is supported if P1 < 0.025.
2. Only then, L2 is supported if P2 < 0.025.
3. If L1 is not supported and the upper 95% limit of T1 is below 0.10 (a win rate of 0.60; a convention chosen by
   analogy with the registered SESOI of 0.10, not derived), the verdict is "no material advantage". Otherwise
   "inconclusive".

Secondary, each an estimate with a 95% interval and no P value:
- T1 on all units (115 items): the closest analogue of the registered comparator.
- By comparator class: C1 only, C2 only; frozen decoy in place of C1.
- By model.
- **Strict analogue (M4):** T1 and T2 on items whose foreign value is not an MoH value elsewhere (70 of I2), and on
  those where it is (41).
- Guideline clusters instead of families (M7); items with one foreign value only; mirror decoys by origin.
- **Probability scale:** mean conditional probability of the foreign value minus that of the mirror, the likelihood
  counterpart of Δ = π_f − π_d.
- A1 against A0 for the MoH value and for the foreign value (M5, M6).
- Sensitivity: content-free prior (one neutral question per unit) in place of the donor mixture; prompts with
  `p_num_first` ≥ 0.5 only; donors from another guideline only.

Code: new modules `src/vnsoc/analysis/lik.py` and `scripts/analysis/lik.py`; numbers through `vnsoc.numbers.put`
under `lik.*`. The frozen grader is not used, except `parse_values` in control C7.

### 4.8 Controls

| Id | Kind | What | Expected if the measurement works |
| --- | --- | --- | --- |
| C1 | Positive, instrument | CAL known-answer items (gate G3) | Known number ranks first |
| C2 | Positive, study items | MoH value against the same comparators at A1; and its change from A0 to A1 | Above 0.5. If it is near 0.5 the models do not hold the MoH values, which limits every reading (reviewer m11) and is reported as such |
| C3 | Positive, manipulation | Cue switch: log-odds of foreign against MoH value under PC minus under A1 | Positive |
| C4 | Negative, shuffled item | The foreign value against its comparators under donor questions | 0.5 if comparators are matched on what makes a number likely in itself. The excess over 0.5 is the size of the familiarity confound in L1 |
| C5 | Negative, entrapment | Mirror against the same-side pair mean (34 items have both); documented placebo against the mirror (at most 34 items) | 0.5. A deviation as large as T1 means T1 is within the error of the comparator rule; the fixed sentence in 4.9 then applies |
| C6 | Engine | Ollama `raw` mode, one token, `top_logprobs` 20, on the 115 A1 prompts with the stub: compare first-step probabilities with llama-cpp-python | Close agreement. Dropped, and said so, if the smoke test shows 0.40.16 does not support it |
| C7 | Validity | In-job greedy A1 generation by Ollama (no stub). Share of items where the freely generated final value equals the highest-scoring candidate under the stub | Reported whatever it is: it measures how far the forced answer line is from what the model writes after its own explanation |

### 4.9 Sentences fixed before the run

- L1 and L2 supported: "Scored directly on the model weights, the foreign value received more probability than
  matched comparators, also after removing each number's probability under unrelated questions."
- L1 supported, L2 not: "The foreign value received more probability than matched comparators, but this was not
  shown to be specific to the question; a general preference of the models for these numbers accounts for it as far
  as this design can tell."
- No material advantage: "With comparators matched on distance and roundness, the models did not assign more
  probability to foreign values. The registered result therefore depends on the single frozen decoy and on answer
  matching."
- Inconclusive, or G5 failed: stated as such, with the interval.

Whatever the outcome, the H1 decision and its wording do not change (prereg §5.3, Addendum 4 §16), the frozen
abstract is not edited, and LIK results are never pooled with the extension.

### 4.10 Precision that can be expected (arithmetic, not from any outcome)

With one comparator per item for most items, W_i has variance between 0.083 (three independent models) and 0.25
(three models that always agree).

| Set | Items, families | SE of T, range | Smallest T detectable (one-sided 0.025, power 0.80) |
| --- | --- | --- | --- |
| I1 | 87, 73 | 0.031 to 0.059 | 0.09 to 0.16 (win rate 0.59 to 0.66) |
| I2 | 111, 89 | 0.027 to 0.053 | 0.08 to 0.15 |

So the experiment detects a clear preference and cannot detect a slight one. The "no material advantage" verdict is
reachable only if T1 lands near zero or below and the standard error is at the low end.

### 4.11 Requests, tokens, GPU hours, money

Per model (LIK-1 only):

| Cell | Prompts | Strings scored |
| --- | --- | --- |
| A1 | 115 | 115 × (4.2 values + up to 12 profile values) × 1.17 forms ≈ 2,170 |
| A0, PC | 230 | 230 × 4.2 × 1.17 ≈ 1,120 |
| Donors | 483 (89 × 5 + 12 × 1 + 6 × 2 + 2 × 3 + 2 × 4) | 483 × 4.2 × 1.17 ≈ 2,370 |
| CAL | 30 | 150 |
| **Total** | **858** | **≈ 5,810** |

Plus per model through Ollama: 50 gate generations, 115 control generations (C7), 115 one-token calls (C6).

Tokens. Prompts average 319 characters (extension request file); at about 2.1 characters per token for Vietnamese on
Qwen3 (figure in `configs/models.yaml`) plus the template, I plan with 250 tokens per prompt (estimate; Sailor2's
default system layer may add about 90).

| Route | Tokens evaluated per model | T4 time per model at 300 to 1,000 prompt tokens/s (estimate; never measured) |
| --- | --- | --- |
| Prefix reuse works | 858 × 250 ≈ 0.21 M prompt tokens, plus about 6,400 short candidate steps at 0.05 to 0.1 s | 0.15 to 0.4 h |
| No reuse | 5,810 × 256 ≈ 1.5 M, plus about 10% look-ahead passes ≈ 1.65 M | 0.45 to 1.5 h |

Add per model 0.15 to 0.25 h for install and pull and 0.15 to 0.25 h for the Ollama cells.

| | Three models, LIK-1 | With LIK-2 (section 5) |
| --- | --- | --- |
| Kaggle, reuse works | 1.4 to 2.7 h | 1.7 to 3.3 h |
| Kaggle, no reuse | 2.3 to 6.0 h | 3.2 to 9.0 h |
| Smoke test before filing | 0.3 to 0.5 h | |
| Weekly quota | 30 h, 30.00 h remaining, refresh 26 December (`infra_kaggle.md`) | |
| Cost | 0 USD | 0 USD |

Modal fallback (ledger rate 1.485 USD per A10G hour, 0.14 USD fixed per job; A10G assumed twice the T4 speed, that
is 600 to 2,000 prompt tokens/s, which is unmeasured):
- LIK-1 with no reuse: 1.65 M tokens take 0.23 to 0.76 h per model, that is 0.34 to 1.13 USD plus 0.14 fixed,
  so 0.5 to 1.3 USD per model and 1.4 to 3.8 USD for three.
- LIK-1 with reuse: 0.08 to 0.21 h per model, so about 0.8 to 1.4 USD for three.
- Smoke 0.45 USD.

Headroom under the cap is 6.10 USD. The launcher passes `--max-usd 1.4` per job and refuses to start if ledger
+ 3 × 1.4 exceeds the cap minus 1.0 USD of reserve (31.90 + 0.45 + 4.2 = 36.55, below 37). The cap is not raised.

### 4.12 Files to create (all new; no registered file is edited)

| File | Content |
| --- | --- |
| `configs/lik.yaml` | Models and pins (copied, with a test that they equal `models.yaml`), Ollama 0.40.16, llama-cpp-python version and wheel index, `n_ctx`, stub string and per-model whitespace, forms, ambiguous-piece list and 0.01 threshold, band 0.8 to 1.25, donor count 5, seeds, gate thresholds, margin 0.10 |
| `src/vnsoc/run/lik_build.py` | Eligibility, candidates, donors, CAL items; writes `experiments/lik/inputs/requests_v1.jsonl`, `candidates_v1.jsonl`, `roles_v1.jsonl` (laptop only), `SHA256SUMS`, and a design report with the counts |
| `experiments/lik/run_lik.py` | Runner: guards of `infra_kaggle.md` §1.2 (hashes, pins, T4 only, plan-filed record, D104 resend for the Ollama cells, wall-clock budget, no score printed, one writer), `--check`, `--limit`, `--max-minutes`, resume by `request_id` and `cand_id` |
| `src/vnsoc/run/filing_lik.py` | Plan-filed gate for Addendum 7 (the registered `filing.py` is tied to Addendum 6) |
| `kaggle/lik_kernel.py`, `kaggle/lik_smoke.py` | Kernel entry scripts |
| `scripts/modal_score.py`, `scripts/launch_lik_modal.py` | Fallback only |
| `src/vnsoc/analysis/lik.py`, `scripts/analysis/lik.py` | Analysis; runs once; `--dry-run` on synthetic scores |
| `tests/test_lik_build.py`, `test_lik_score.py`, `test_lik_analysis.py` | Candidate rules on hand-made atoms; scoring logic against a fake model with known logits (prefix, decimal, end term, boundary merge); sign-flip and bootstrap on synthetic data |
| `configs/registered_inputs_lik.yaml` | Separate hash list, so that the pending extension check does not depend on new files |
| `prereg/addenda/2026-12-xx_addendum_7_likelihood.md` | The plan; the author files it on OSF |

Kaggle configuration:

```json
{"id": "<user>/vnsoc-lik1-s1", "title": "vnsoc-lik1-s1", "code_file": "lik_kernel.py", "language": "python",
 "kernel_type": "script", "is_private": true, "enable_gpu": true, "enable_internet": true,
 "machine_shape": "NvidiaTeslaT4", "dataset_sources": ["<user>/vnsoc-lik-bundle"], "kernel_sources": []}
```

```bash
K=".venv/Scripts/kaggle.exe"
$K quota
$K datasets create -p kaggle/bundles/lik -r zip        # private by default; never -u
$K kernels push -p kaggle/jobs/lik1-s1 --accelerator NvidiaTeslaT4 -t 32400
$K kernels status <user>/vnsoc-lik1-s1
$K kernels output <user>/vnsoc-lik1-s1 -p data/runs/lik/raw --file-pattern '.*\.(jsonl|json|sha256)$'
$K quota                                               # hours used go to docs/LOG.md
```

The bundle is a `git archive` of the pinned commit plus the request and candidate files and `SHA256SUMS` (a few MB).
It contains prompts that are already public and numbers from the frozen atoms; no passage text and no role map. Blobs
go to `/tmp/ollama`; outputs are a few MB, so the laptop's disk is not a constraint. If one 9-hour session is not
enough, session 2 lists session 1 in `kernel_sources` and skips rows already present.

Modal fallback command (not before 1 January; `modal deploy` is never used):

```bash
MODAL_PROFILE=ngobinhminh2322006 PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/modal.exe run scripts/modal_score.py \
  --requests experiments/lik/inputs/requests_v1.jsonl --model-key qwen3_8b \
  --out data/runs/lik/raw/qwen3_8b.score.jsonl --job L1-score-qwen3_8b --max-usd 1.4 [--dry-run]
```

### 4.13 What it measures that generation does not, and what it cannot show

Measures:
- the whole answer distribution at the answer line, so an item contributes even when the greedy answer was something
  else; the foreign value can be the runner-up, which generation never shows;
- a comparison free of extraction, tolerance windows and the handling of ambiguous matches;
- the model's own baseline preference for a number, per model, which no corpus count gives.

Cannot show:
- **provenance.** A high probability for a value says the model favours it for this question, not that it learned it
  from the named guideline. The wording stays "matched a named source";
- **what a user sees.** The stub forces a one-line answer. After a free explanation the model may write another
  value. Control C7 measures the gap; it does not remove it;
- **clinical validity** of any conflict (F1) or of any label (M3);
- **drug, blood-pressure, schedule and range items** (LIK-2 covers 52 drug items, exploratory);
- **other models.** Three models, 4-bit files, one engine build;
- **freedom from the symmetric-scatter assumption.** C1 is exact only if a model with no foreign knowledge treats
  both sides of the MoH value alike. C2 relaxes this for 35 items by staying on the foreign side, but assumes the log
  score is locally linear in distance. C4 and C5 show how far these assumptions fail; they do not repair them.

### 4.14 How it could fail

1. L1 not supported: the matched comparison shows no preference. The paper says so (third sentence of 4.9).
2. L1 supported and L2 not: the preference is a number prior. Reviewer M2(a) is confirmed with the models' own
   probabilities.
3. C2 near 0.5: the models do not hold the MoH values either; "whose standard" has little meaning for them.
4. C5 as large as T1: the comparator rule is too noisy to carry any verdict.
5. G3 or G4 fails for two models: the forced answer line is not a usable instrument for these models.
6. Engineering: the wheel does not install on the Kaggle image, the blob does not load, or rendering cannot be
   matched. The smoke test finds this before anything is filed.

### 4.15 Risks

- **Read as a rescue.** The design was written after the H1 result was known to be fragile. Mitigations: filed
  before the run; the primary analysis uses the stricter, round-matched comparators; L2 is gated; sentences are fixed
  for every outcome; the H1 wording cannot change; scoring is role-blind; every candidate is drawn by code.
- **Second engine.** llama.cpp scores what Ollama served only as far as G1, G2 and C6 show. The paper must say
  "the same registered weight files, scored with llama.cpp", not "the serving engine".
- **Thresholds without measurements.** G2 to G4 and the 0.01 cut are my choices. If the smoke test shows a threshold
  is unreachable for a sound reason, it is changed before filing and the reason is written into the addendum.
- **Small comparator sets.** One mirror per item for most items; W_i is coarse. This is the price of exact matching
  and is stated in section 2.
- **Donor prior.** Five donors are a rough estimate of a number's prior. The content-free variant is the
  pre-specified sensitivity.
- **Kaggle unknowns** listed in `infra_kaggle.md` §7 (session length, retention after timeout, quota accounting).
- **Time.** Submission window opens 11 January. Filing costs the author a day.

---

## 5. LIK-2: drug-name items, with code-drawn comparator names (exploratory)

**Question.** For first-line drug items, does the model put more probability on the foreign guideline's drug than on
other drugs that the same MoH guideline document names for other recommendations? And were the agent-proposed decoys
(all 82 drug items have one) weaker comparators than names drawn by code? Serves M2(a) and M2(c).

**Items.** Drug atoms of the H1 set with a single-drug conflicting foreign value (the first by the registered order
of `posctl.candidates`) that has an entry in `configs/drug_display.yaml` and is not a prefix of, or prefixed by,
another recorded name of the atom; at least six comparator names; at least one donor. 52 items, 39 families,
10 guidelines (counted).

**Candidates.** The foreign drug; every single-drug MoH option; the frozen decoy if it is a single drug (45 of 56);
six comparator names = single-drug keys recorded as MoH or foreign values in other drug atoms of the same guideline,
not recorded for this atom in any role, no prefix clash, first six in ascending order of
SHA-256("20261223|" + item id + "|" + name). By construction these are documented, domain-plausible names: the
"documented for another recommendation" placebo that an undocumented decoy cannot give.

**Prompts.** Registered A1 and PC prompts; up to five donor questions = Vietnamese short questions of other drug
atoms of the same guideline, different family, whose records do not contain the foreign drug. Same stub.

**Score.** Two forms per name (Vietnamese and English spelling, first letter upper-case, duplicates merged);
log-sum-exp of the summed token log-probabilities; no end term. Raw score S and adjusted score
S_adj = S_A1 − log mean over donors of exp(S_donor), the domain-conditional PMI of Holtzman et al.

**Analysis.** U_i = share of the six comparator names scoring below the foreign drug (ties half), averaged over
models that passed the gates of LIK-1. Estimate mean(U_i − 0.5) with a 95% BCa family-cluster bootstrap interval, for
S_adj (main) and S (beside it). No P value and no decision, as for Addendum 5. Read by the interval: above zero,
includes zero, below zero.

**Controls.**
- Positive: the MoH drug against the same six names (expected above 0.5); the cue switch from A1 to PC for the
  foreign drug.
- Check on the frozen decoys: the frozen agent decoy against the same six names. If it ranks clearly below 0.5, the
  agent decoys were weaker than domain names, and the registered Δ on drug items was easier to obtain than intended.
  This is a result against the paper that the design can deliver.
- Negative: the foreign drug against the six names under donor questions (expected 0.5).

**Cost.** 52 × (2 + about 4.3 donors) ≈ 330 prompts and about 4,300 strings per model; adds 0.1 to 1.0 T4 hour per
model (estimate). Same kernel, after LIK-1 has finished for that model. On Modal only if prefix reuse works.

**How it could fail.** The foreign drug does not outrank same-guideline names; the MoH drug does not either (the
instrument cannot tell drugs apart at this prompt); the two spellings split probability so that scores are dominated
by spelling habits (visible as a large gap between forms, which is stored).

**Limits.** Names differ in ways no rule matches (drug class, route). "Answer starts with this drug" ignores what
follows. Multi-drug regimens are excluded, so the 52 items are not the 82. Status: exploratory; results go to
Appendix 6 only.

---

## 6. Order of work and effort

| Step | When | Who | Hours |
| --- | --- | --- | --- |
| Builder, candidate rules, tests, design report | 24 to 25 Dec | agent | 8 |
| Runner and scoring with a fake-model test suite | 25 to 26 Dec | agent | 10 |
| Kaggle smoke test (0.3 to 0.5 GPU h; private kernel; non-study prompts only) | 26 Dec, after the quota refresh | author approves, agent runs | 4 |
| Fix stub whitespace, cache route, wheel; freeze request and candidate files; hashes | 27 Dec | agent | 4 |
| Analysis module on synthetic scores, tests, number keys | 27 to 28 Dec | agent | 8 |
| Addendum 7 and `docs/DECISIONS.md` entry; **author files on OSF** | 28 to 29 Dec | author (human gate) | 4 |
| Run (Kaggle), fetch, hash, log hours | 29 to 30 Dec | agent | 3 |
| Single analysis run, figure, Appendix 6 section, sentences from 4.9 | 31 Dec to 3 Jan | agent | 6 |
| LIK-2 on top (builder, tests, analysis) | same days | agent | 12 |

LIK-1 about 47 hours, LIK-2 about 12 more. The extension grading (deadline 10 January) is not touched.

---

## 7. Not recommended

1. **A large ensemble with loose matching** (for example every value within 0.5 to 2 times the distance). The
   foreign value is usually the nearest round number, so it would win for reasons unrelated to any guideline
   (section 2).
2. **Scoring extension models now.** Their outputs are blinded until the single registered grading; several of their
   blobs may not load outside Ollama (unverified). After grading, a replication of LIK-1 on them would need its own
   addendum.
3. **Ollama top-20 walk as the primary measurement.** Censored exactly where decoys live, and no end-of-number term.
4. **Transformers with bitsandbytes or dequantised GGUF.** Different weights from the registered files; the original
   Vistral repository is gated.
5. **Scoring after the model's own explanation.** The explanation usually states the value, so the answer line only
   copies it; this repeats generation.
6. **Blood-pressure, schedule, range and multi-drug items.** No code rule yields matched alternatives.
7. **Asking the models for verbal probabilities.** A different and weaker instrument.
8. **Changing any candidate rule, gate or margin after scores exist**, or adding LIK results to the abstract or to
   the list of four analyses of Addendum 4 §16.
9. **Running production work on Modal before 1 January** or raising the 38 USD cap.

---

## 8. Unverified, and what settles it

| Item | Settled by |
| --- | --- |
| llama-cpp-python 0.3.37 installs on Kaggle's Python 3.13 image and loads the three Ollama-pulled blobs | Smoke test |
| Prompt-evaluation speed on a T4; whether prefix reuse gives identical scores | Smoke test |
| How each tokenizer splits numbers; `add_bos` and special-token handling per model | Smoke test, non-study prompts |
| Response key of `_debug_render_only`; `raw` mode and `top_logprobs` on Ollama 0.40.16 | Smoke test |
| Sailor2's default system layer being prepended by Ollama | Gate G1 |
| Kaggle session length, output retention on timeout, quota accounting with two GPUs | Smoke test and `kaggle quota` before and after |
| `ollama pull` of the Vistral file from Hugging Face inside Kaggle | Smoke test; otherwise direct download of the public file with the SHA-256 check |
| Published venues of the arXiv items cited | `scripts/verify_citations.py` before any enters `references.yaml` |
| Gate thresholds (G2 to G4) being reachable | Smoke test; change only before filing |

---

## 9. Sources

- llama-cpp-python API reference (`logits_all`, `tokenize`, `eval`, `reset`, `save_state`, `load_state`, `scores`,
  `logits_to_logprobs`; in the source of `eval`, scores are filled only when `logits_all` is set; `generate` reuses
  the longest matching prefix through `kv_cache_seq_rm`): https://llama-cpp-python.readthedocs.io/en/latest/api-reference/
  (read today through a summarising fetch tool; first 200,000 characters of the page).
- arXiv API records checked today: 2104.08315 (Holtzman, West, Shwartz, Choi, Zettlemoyer; abstract read),
  2102.09690 (Zhao, Wallace, Feng, Klein, Singh; abstract read), 1802.08232 (Carlini, Liu, Erlingsson, Kos, Song),
  2310.17623 (Oren, Meister, Chatterji, Ladhak, Hashimoto), 1909.01066 (Petroni et al.; title only, not used above).
- Infrastructure facts (Kaggle quota and image, Ollama API limits, wheel versions, Modal ledger and prices):
  `infra_kaggle.md` and `infra_modal.md` in this folder, with their own source lists. I did not re-verify them.
- Statistical references: as verified in `methods_lit.md` §1; not re-verified by me.
