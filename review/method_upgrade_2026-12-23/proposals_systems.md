# Method upgrade proposals: selective prediction and practical use (SYS lens)

Date: 23 December 2026. Designer: AI assistant (Claude), one of three independent designers. Lens: why certified
abstention was "not useful", and how to make the A0–A3 result more informative.

## 0. What was read, and what was not done

- Read: `review/method_upgrade_2026-12-23/inventory.md`, `methods_lit.md`, `novelty_update.md` (sections on RQ3);
  `manuscript/main.md` (RQ3 methods l.240–242, RQ2/RQ3 results l.321–349, Discussion l.383–399);
  `manuscript/jamia/main.md` l.99, l.121, l.180, l.216; `prereg/osf_preregistration.md` §3.3 (l.597–616), §4.3,
  §5.1.7 (l.1031–1098), §5.6 (l.1272–1320); Addenda 5 and 6; `review/jamia_2026-12-16/blind_review.md`
  (cold-read question 5, M5, m1, m9, practical recommendations); `review/novelty_ceiling_2026-12-08.md` §4;
  code `src/vnsoc/ltt.py`, `confirmatory.py` (RQ3 functions l.743–1050, `h4_risk_ratio` l.629), `rq3_comparators.py`,
  `addendum5.py` (A5.1, A5.4, A5.7, A5.8), `build_frame.py` (signals, `make_cited_fn`), `results_main.py`
  (`retrieval_decomposition` l.478), `extension.py` and its driver.
- Read as already-reported results only: `results/numbers.json` (keys `rq3.*`, `rq3cmp.*`, `h4.*`, `rq2.*`, `rag.*`,
  `ctx.*`, `a5.*`) and `results/main_dr9/results.json` (blocks `rq3`, `h4`, `rq2`, `crosstab`).
- Not done: no statistic was computed on model outputs; `frame.parquet` was not opened; nothing under
  `data/runs/extension/` or `data/processed/analysis_extension/` was opened; `.env` was not read; nothing in the
  repository was changed except this file.
- Outside requests: arXiv API and Crossref API only, to check that references exist (list in section 6). No
  author name or project detail was sent.
- Disclosure that matters for SYS-2: I read the reported RQ3 bounds before writing it. They already suggest its
  likely verdict for some cells (section 3.6). Every threshold in SYS-2 is taken from the registration, not from
  those numbers.

All three proposals are post hoc for the main study and must be labelled exploratory. They follow the rules of
Addendum 5: intervals only, no P values, fixed reading rules, results reported whatever their direction. None can
change a registered decision, the title or the contributions. No physician took part in the study and none of the
proposals needs or implies one.

## 1. Summary

| Id | What | Answers | Timing | Hours |
| --- | --- | --- | --- | --- |
| SYS-1 | Blind-spot test: do label-free signals (answer changes across language or cue; token confidence) see documented foreign values as well as undocumented ones? Fixed in a new addendum before any extension answer is graded | Novelty claim N5 ("stands, narrowly"); the untested clause at long l.389; cold-read question 5; part of M6 and M8 | Pre-specified for the nine extension models; four added variants are post hoc on the main models | 6 |
| SYS-2 | Why certification failed: signal anatomy (which signal makes 92.5%), then a 2 × 2 of ceilings (oracle or registered score × unlimited or actual calibration sample), required sample size and required signal quality | Cold-read question 5; m1; the DR5 sentence in both Discussions | Post hoc, main only | 12 |
| SYS-3 | Retrieval ladder on the same pairs: exact split of the A2 shortfall into "passage not found" and "passage found but not followed", effect of a miss against no retrieval, and what the model did instead (kept its closed-book value, took a value from the retrieved text, other) | m9; M5; the practical sentence at short l.216 | Post hoc, main only | 8 |

The three share one argument. SYS-1 asks whether the signals can see the error the paper is about. SYS-2 asks whether
the certificate failed because of the signals or because of the sample. SYS-3 asks where retrieval loses the MoH
value. Each can come out against the current text.

Why SYS-1 is first: it is the only idea in this lens that can use the one opportunity (code fixed before the
extension is graded), its code already exists and is hash-registered, and its main-study origin (A5.4, A5.7) was
itself registered before unlock.

---

## 2. SYS-1. Blind-spot test of label-free signals, pre-specified for the extension

### 2.1 Problem

The Discussion (long l.389) says that agreement between a model's answers "carries no information when a model is
unanimously wrong, as with a consistent foreign default". The sentence rests on two citations, not on a test. The
reviewer asked why a signal that flags 92.5% of answers is mentioned at all (cold-read question 5), and the novelty
report rates claim N5 as "stands, narrowly".

Two exploratory analyses registered before unlock already point at a specific mechanism in the three main models
(reported numbers, grader 1.3.5):

- A5.7, value kept from the Vietnamese to the English answer (A1, H1 atoms): documented non-MoH values 0.528,
  MoH values 0.554, undocumented values 0.266; ρ_doc − ρ_undoc = 0.261 (0.145 to 0.366).
- A5.4, token log-probability: AUROC of MoH answers against foreign-value answers 0.503 (0.459 to 0.548); against
  unattributed answers 0.546 (0.511 to 0.580).

Read as abstention signals, both say the same thing: a flag built on instability or low confidence fires on
undocumented non-MoH values but treats a documented foreign value like a correct answer. This is the distinction
between arbitrary errors and systematic ones: semantic-entropy methods are stated to detect "a subset of
hallucinations—confabulations—which are arbitrary and incorrect generations" (Farquhar et al 2024, abstract). The
paper can turn that into a tested statement about jurisdictional errors, with its own undocumented values and decoy
as the comparison. In the main study this is exploratory. In the extension it can be pre-specified.

The extension has no retrieval cell, no repeated samples and no A2 answers, so the RQ3 score itself does not exist
there. What exists for all nine core models on the 242 H1 atoms: A0 and A1 in Vietnamese, A1 in English, and token
log-probabilities (`extension/run_extension.py` l.166 records them). Signal s2 of RQ3 is a language difference at
A2; the test below uses the same difference at A1.

### 2.2 Estimands

Units: (model, atom) pairs, nine core extension models × 242 H1 atoms, greedy short answers under the MoH cue (A1)
in Vietnamese and English, both with labels 1–5, at least one parsed Vietnamese value (the exclusions of A5.7,
counted). Groups by the Vietnamese label: MoH (1–2), documented (3–4), undocumented (5). "Kept" = the English
value set is identical to the Vietnamese one (`build_frame.same_values`, no tolerance).

- ρ_g = share kept in group g. A flag "the answer changed" has sensitivity 1 − ρ_doc for documented values,
  1 − ρ_undoc for undocumented values and false-alarm rate 1 − ρ_moh.
- Primary contrast: B = ρ_doc − ρ_undoc (equal to the flag's sensitivity for undocumented values minus its
  sensitivity for documented values). Same estimand and code as the primary contrast of A5.7.
- Key secondary: J_doc = ρ_moh − ρ_doc (the flag's sensitivity for documented values minus its false-alarm rate;
  zero means the flag cannot rank a documented foreign value above a correct answer).
- Companion always shown (strict): documented = label 4 that is a strict foreign match
  (`sensitivity_m2.label4_strict`, the rule of E1); label 3 and non-strict label 4 leave the documented group and
  are counted.
- Placebo: ρ_decoy, the share kept among answers whose Vietnamese value is a strict decoy match
  (`sensitivity_m2.decoy_strict`); contrast ρ_doc(strict) − ρ_decoy. Reported only with at least 10 such pairs
  (the registered minimum of A5.4, reused so that no new threshold is chosen). Reason: an unattributed answer may
  fail to recur only because it is a messy value; a decoy match is a clean recorded value that no source gives.
- Sensitivity: pairs whose Vietnamese answer has exactly one parsed value.
- Secondary signals, same quantities: (a) cue step, A0 to A1 in Vietnamese, grouped by the A0 label; (b) token
  log-probability at A1 Vietnamese: AUROC of labels 1–2 against label 4 and against label 5, with the strata and
  tie rule of A5.4; (c) co-occurrence across model pairs, π1 − π0 of A5.8, with 36 pairs.

### 2.3 Algorithm (every choice fixed)

1. Write Addendum 7 and deposit it on OSF before any extension answer is graded or opened (author action). The new
   driver refuses to run unless `prereg/addenda/addendum_7_filed.json` exists and matches the text, using the
   mechanism of `vnsoc.run.filing`.
2. New files only: `configs/addendum7.yaml`, `src/vnsoc/analysis/blindspot.py`,
   `scripts/analysis/addendum7_blindspot.py`, `tests/test_blindspot.py`, each listed with its SHA-256 in the
   addendum. `addendum5.py`, `sensitivity_m2.py`, `confirmatory.py` and `build_frame.py` are called unchanged.
3. Input: the graded frames that the registered step `scripts/analysis/extension.py grade` writes
   (`data/processed/analysis_extension/frame.parquet`, grader 1.4.0, primary; `frame_g135.parquet`, sensitivity,
   as in Addendum 6 §3). The driver checks that the atoms are the 242 registered H1 atoms and that every row has
   `in_h1` true. It runs after the E1–E4 step and reads the frame only.
4. Pairs: `addendum5.persistence_pairs(frame, from_condition="A1", to_condition="A1", language="vi",
   to_language="en", models=<nine core models>, unit_set="in_h1")`; status with
   `persistence_status` and the A5.7 settings (value labels 1–5, documented 3–4, undocumented 5).
5. Primary: `persistence_cell` gives ρ_doc, ρ_undoc, ρ_moh and B with the bias-corrected and accelerated interval
   on conflict-family cluster sums (B = 10,000, seed 20261001; jackknife-t below 20 clusters), one resample for
   both shares.
6. J_doc: `paired_diff_ci(clusters, kept·moh, moh, kept·doc, doc)` with the same B and seed.
7. Strict companion, decoy placebo, single-value sensitivity: the same two calls on the subsets of 2.2.
8. Cue step: step 4 with `from_condition="A0"`, `to_condition="A1"`, both Vietnamese.
9. Log-probability: `addendum5.a54` with condition A1, set `in_h1`, positives labels 1–2, the registered strata,
   tie weight 0.5; missing log-probabilities counted by model and label; a model without any pair is left out and
   named (the A5.4 rule).
10. Cross-model: `addendum5.a58` on the nine core models.
11. Dependence on the choice of models: the primary contrast without each developer in turn (five reruns) and per
    model (point estimates only). MedGemma models: per model, descriptive, never pooled.
12. Reading rules, written into the addendum with fixed sentences:
    - B "replicated" if the lower limit of its 95% interval is above 0 in the nine core models; otherwise "not
      replicated".
    - J_doc "no detectable signal for documented values" if its interval includes 0 and its upper limit is below
      0.10; "signal present" if its lower limit is above 0; otherwise "inconclusive". The margin 0.10 is the
      registered smallest effect of interest of H1, the same borrowed number as the E2 margin; the addendum must say
      that it was chosen for this reason and after the main-study values had been seen.
    - No P value; not in any Holm family; E1–E4 sentences are unaffected.
13. After the deposit, the same code is run once on the main frame (three open models, `in_h1`). A5.7 and A5.4
    are already registered there; J_doc, the strict companion, the decoy placebo and the single-value sensitivity
    are post hoc on the main models and are labelled so.

Planning value for the addendum (from reported numbers, to be confirmed by the author): the A5.7 interval implies
a standard error of about 0.057 with three models (normal approximation). Nine models on the same 191 families
should not give a larger one if the new models behave like the old ones. At 0.057 the chance that the lower limit
clears zero is above 0.99 for a true B of 0.26 and about 0.75 for 0.15. These are rough values; the addendum
should replace them by a simulation of the registered interval rule, as Addendum 6 did for E1.

### 2.4 What would count against the paper

- B not replicated (interval includes zero or is negative): the pattern of A5.7 belongs to three models. The clause
  at long l.389 must then be limited to them and called exploratory, and no blind spot may be claimed.
- J_doc "signal present" and close to the same quantity for undocumented values: instability does flag foreign
  values. The paper's explanation of the weak abstention result would then be wrong, and the cause would be the
  base rate and the sample (SYS-2).
- In the other direction (B replicated, J_doc with no detectable signal, strict companion agreeing): the paper gains
  a pre-specified, replicated statement that label-free instability and confidence signals miss documented foreign
  values while catching undocumented ones.
- If the strict companion or the decoy placebo disagree with the primary contrast, the text says so in the same
  sentence, as Addendum 4 §16 does for H1.

### 2.5 Assumptions and limits

- Hypothesis formed after seeing A5.4 and A5.7 on the main models, like E1–E4. The language step was made primary
  knowing that it showed the clearer contrast. Both facts go into the addendum.
- "Documented" means a value in the AI-built foreign store. A false conflict or a wrong pairing is counted as
  documented. No physician checked the conflicts (F1); this analysis does not repair that.
- Conflict items only. On items where guidelines agree, a stable answer is the right behaviour, so nothing here
  gives a deployable risk.
- A1 without retrieval; RQ3's signals were computed at A2. The link to RQ3 is by kind of signal, not by cell.
- Same 242 items as the main study: replication across models, not items (M8 stays open).
- Identity of value sets without tolerance is brittle for multi-value answers; the single-value sensitivity and
  the decoy placebo are there for that reason.
- Labels come from the rule-based grader (1.4.0; A5.4 and A5.7 on the main models used 1.3.5, so the main-study
  numbers printed beside the extension must name their grader).

### 2.6 Forking risk

Low. One primary contrast; estimand, labels, sets, seeds and B identical to A5.7; hash-registered functions called
unchanged; reading rules fixed; deposited before grading. Remaining risk: four secondary signals and three
variants are reported together. The design limits this by fixing the list, printing all of it in one table, and
allowing only the primary contrast and J_doc to be mentioned in the main text.

### 2.7 Where reported

- Addendum 7: about 600 words.
- Long version: Results, registered extension, 2–3 sentences (about 70 words); Discussion, abstention paragraph,
  replace the asserted clause by the result (about 40 words, net change near zero); Multimedia Appendix 6, one
  table (rows: nine models, pooled, leave-one-developer-out; columns: ρ_moh, ρ_doc, ρ_undoc, B, J_doc, AUROCs).
- Short version (3,982 of 4,000 words): one clause of at most 20 words in exchange for an existing clause at l.186,
  or Supplementary Appendix S6 only.

---

## 3. SYS-2. Why certification failed: signal anatomy and feasibility decomposition

### 3.1 Problem

Three facts are reported and not explained:

1. 92.5% of served value-stating answers fell in the disagreement group (6,461 of 6,984). The registration planned
   for 25% (prereg l.597).
2. Learn-then-Test certified no coverage in the disagreement group of either computed model, so DR5 declared the
   layer not useful.
3. Yet the registered bounds show low empirical risk at reduced coverage, the single-group comparator certified one
   model–language pair, and conformal risk control met its own target in all six pairs while answering 44% to 81%
   (`rq3cmp.*`).

The reviewer's objections are that the signal is partly built into the outcome (m1: "no cited passage contains the
value") and that a flag on 92.5% of answers has no use (cold-read question 5). Both Discussions currently say the
signal's "practical use was limited" (long l.383) or it "had little practical value" (short l.180). Whether the
failure came from the signals, from the score, or from the size of the calibration sample is not stated. The
registration itself warned that certification "is reachable only for large groups" (l.612).

No new selector, threshold, α or certificate is proposed. The registered verdicts stand and are printed first. The
project decided on 8 December not to add certificate variants after the runs (`novelty_ceiling` §4); this proposal
respects that: it explains the registered result.

### 3.2 Part A: signal anatomy (H4 and the 92.5%)

Population: the registered H4 set (served A2 greedy answers that state a value, three open models, both languages,
registered exclusions; grader 1.4.0).

- A.1 Firing, label-free: share of answers with s1, s2, s3 fired and each of the eight patterns, by model and
  language; counts of missing inputs (`s1_input_missing`, `s2_input_missing`).
- A.2 Leave-signals-out H4: for each S in {s1}, {s2}, {s3}, {s1 or s2}, {s1 or s3}, {s2 or s3} and the registered
  union, the flagged share and the Mantel–Haenszel risk ratio from `confirmatory.h4_risk_ratio` called unchanged on
  a copy of the frame whose `group_signal` is "disagree" if any signal in S fired (strata model × language,
  guideline clusters, registered interval rule, B = 10,000, seed 20261001, registered zero correction, primary loss
  only). All seven rows in one table; none is called best.
  Named row: {s1 or s2}, the rule without the citation check, because that is objection m1.
  Reading rule: "the ratio holds without the citation check" if the lower limit is above 2; "does not hold" if the
  upper limit is below 2; otherwise "undetermined".
- A.3 Sensitivity by kind of error, conflict atoms (`in_dr3`), Vietnamese primary and English secondary: for each
  signal and the union, the share fired among MoH answers (labels 1–2), documented non-MoH answers (3–4) and
  undocumented ones (5), with conflict-family intervals (`addendum5.share_ci`, `paired_diff_ci`), and the
  difference undocumented minus documented. This is the A2 counterpart of SYS-1 for the main models.
- A.4 What s1 measures: the 2 × 2 table of (A1 concordant or not) × (A2 concordant or not) for served answers, with
  the share of s1 firings in each cell, and the share of the disagreement group made of answers that were
  non-concordant at A1 and concordant at A2. With concordance of 31% under the MoH cue and 71% with retrieval
  (Vietnamese, conflict atoms, reported), s1 must fire on a large share of answers that retrieval corrected.

### 3.3 Part B: feasibility decomposition

Cells (all reported, none selected): view D, the disagreement group with its registered α (DR4), for Qwen3-8B and
Sailor2-8B-Chat in Vietnamese and English (four cells); view S, one group as in
`rq3_comparators.single_group_ltt`, for all three models in both languages (six cells). Vistral-7B-Chat has no
two-group layer in the registered split, so it appears in view S only. Score, split, error definition, grids, δ and
α are the registered ones (`confirmatory.rq3_scores`, column `split`, `ltt.make_grids`, δ = 0.10 shared over G
groups, α from DR4). "Pool" = calibration and test atoms of the cell (the reference set of the registered violation
check).

For each cell, four coverages at risk level α:

| | Unlimited calibration data | Actual calibration sample |
| --- | --- | --- |
| Oracle score (ranks every MoH answer above every non-MoH answer) | c1 | c2 |
| Registered score | c3 | c4 (registered result) |

- c1 = min{1, (1 − μ)/(1 − α)}, μ = pool risk at full coverage. No selector of any kind can answer more at risk α
  (with 0/1 loss this is the bound of Kotte 2026: abstain on at least (μ − α)/(1 − α)). Interval: the exact 95%
  Clopper–Pearson interval of μ mapped through the formula.
- c2 = (n − k + m*)/n on the calibration split, where n and k are the answered and wrong calibration answers of
  the cell and m* is the largest m in 0..k with BinomCDF(m; n − k + m, α) ≤ δ/G (0 if even m = 0 fails). This is
  the most the registered binomial test could certify with a perfect score. Deterministic.
- c3: on the registered grid of the cell, scanned from strict to lenient as the registered procedure does, the pool
  coverage at the last threshold before the pool selective risk first exceeds α (0 if the first threshold already
  exceeds it). Also c3′, the largest pool coverage at any grid threshold with pool risk ≤ α; c3′ − c3 isolates the
  effect of starting the fixed sequence at the top 15%. Intervals: percentile, 10,000 resamples of the pool answers
  of the cell (atoms, one answer each), seed 20261001, thresholds and score held fixed.
- c4: registered certified coverage on the test split.

Verdict per cell, fixed in advance, printed after the registered DR5 verdict:

- "signal-limited" if the upper limit of c3 is below 0.30 (the DR5 threshold): no calibration sample of any size
  would have certified useful coverage with this score;
- "sample-limited" if the lower limit of c3 is at least 0.30 and c4 is below 0.30;
- "undetermined" otherwise.

Required sample: with the pool of the cell taken as the population, draw calibration samples of size r × n
(r = 1, 2, 4, 8, 16) with replacement, run `ltt.ltt_thresholds` with the registered grid, α and δ/G, and record
whether the pool coverage at the certified threshold is at least 0.30. 2,000 draws per r, seed 20261001. Report the
certification probability at each r and the smallest r with probability ≥ 0.80. Uncertainty: repeat on 200
resampled pools with 500 draws each, percentile limits. The registered α of the cell is kept at every r (DR4 is
not re-applied to hypothetical sizes).

First step of the sequence (design fact from counts only): the number answered at the first grid threshold on the
calibration split, the largest error count that passes the binomial test there, and the true risk at which that
step passes with probability 0.80. Hand illustration to be recomputed by code: with 376 calibration answers the
first step tests about 56; at α = 0.10 and level 0.05 it passes with at most one error, which needs a true risk
near 1.5% among the most confident 15%, in a group whose base risk is 17% to 34% (reported).

Required signal quality: equal-variance binormal score with AUROC A and error prevalence μ; A in 0.55, 0.60, …,
0.95; μ in 0.10, 0.15, …, 0.60; reference and calibration sizes of the cell; 2,000 replicates per point,
seed 20261001; probability that the registered procedure certifies population coverage ≥ 0.30. The frontier is the
smallest A with probability ≥ 0.80 at each μ. The observed point of each cell is (pool risk, Mann–Whitney AUROC of
the registered score on the pool) with a percentile interval from the same resamples as c3. The binormal model is a
translation into a familiar scale and is labelled as model-based.

### 3.4 What would count against the paper

- A.2: if the ratio "does not hold" or is "undetermined" without the citation check, the support for H4 rests on a
  signal that is partly definitional. The registered decision stands, but the sentence "the label-free
  disagreement signal identified answers whose risk … was at least twice" (long l.383) must name the citation check
  as its carrier. H4 is one of the two supported hypotheses, so this costs the paper something.
- Part B: if cells are "sample-limited", then "practical use was limited" and "had little practical value"
  misdescribe the result: the score did separate a low-risk subset and the study was too small to certify it. If
  the first-step calculation shows that no realistic score could have passed at these group sizes, the DR5 test
  could hardly have come out positive, and RQ3 answers less than the Objective promises ("whether certified
  abstention is useful"). Both readings weaken a stated conclusion.
- If cells are "signal-limited", the current wording is confirmed and gains a reason.
- The cells can differ; the table is reported whole.

### 3.5 Assumptions and limits

- Risk is risk under grader labels. The grader failed its held-out validation and its audit is an AI audit
  (`liu2026certified` applies to every number here).
- The pool is a finite, conflict-enriched run set (Addendum 4 §9); nothing transfers to new guidelines (regime b
  was not acceptable for Qwen3-8B).
- c3 picks a threshold on the pool, so it is mildly optimistic; the sequential form and the interval limit this.
- The required-sample projection is a plug-in; it is planning information for a future study, not a guarantee.
- A.4 uses labels, so it explains s1; it is not a deployable rule.
- An unread article bears on this topic and must be read before submission: Liu J et al, Inf Process Manag 2027,
  doi:10.1016/j.ipm.2026.105393 (title only).

### 3.6 Forking risk, and what I already know

Moderate, limited by design. Seven signal subsets and ten cells are a multiverse, so the design reports all of them
in two fixed tables, names one row (A.2) and one rule (the verdict) in advance, and takes every threshold from the
registration (0.30 from DR5, α from DR4, δ/G, grids, split, score, B, seed) or from convention (probability 0.80,
also the planning power of Addendum 6; multipliers in powers of two).

I read the reported bounds before writing this. For the Vietnamese disagreement groups they show, at the 25% level,
6 errors in 115 calibration answers (Qwen3-8B) and 5 in 112 (Sailor2-8B-Chat), with pool risks of 0.079 and 0.061.
The registration's own table (l.603–612) says about 203 answered items are needed at a true risk of 5%. I therefore
expect "sample-limited" for those two cells and "signal-limited" or "undetermined" for English and for
Vistral-7B-Chat. This expectation is recorded so that the verdict rule cannot be adjusted later.

### 3.7 Where reported

- Long version: Results, RQ3, one paragraph headed as post hoc (about 110 words); Discussion, reword the sentence
  on practical use by the verdict (fixed alternatives, same length); Multimedia Appendix 6, two tables (signal
  subsets; the 2 × 2 per cell with required sample) and one figure (frontier with observed points).
- Short version: exchange the sentence "The signal had little practical value, because it flagged … of answers"
  (l.180) for one of equal length that states the verdict; everything else in Supplementary Appendix S6.

---

## 4. SYS-3. Retrieval ladder on the same pairs: found, followed, or prior kept

### 4.1 Problem

The registered decomposition (`results_main.retrieval_decomposition`) reports which share of non-concordant A2
answers occurred with and without the gold chunk. That is a share of errors; it mixes how often retrieval misses
with what a miss does. The reviewer notes that the Discussion sentence built on it is one-sided and that the two
figures need a common denominator (m9), that the exact passage is an upper bound and not something a hospital can
deploy (M5), and that "was the passage found, was it followed" is the best practical sentence in the paper. A5.1
has an A2 analogue restricted to pairs with the gold chunk retrieved (ρ_doc 0.094 against ρ_undoc 0.014), which
shows persistence but not where the A2 shortfall sits.

New here, beyond those two analyses: conditional rates with intervals on one denominator; an exact split of the gap
between retrieval and the exact passage on the same pairs; the effect of a miss against no retrieval; and a code
classification of what the model did instead.

### 4.2 Estimands

Set R1 (the registered decomposition set): A2 greedy short answers of the three open models, graded,
indistinguishable atoms excluded; by language. H = 1 if any frozen gold chunk of the question is among
`retrieved_ids` (the registered rule).

1. P(H = 1); P(E | H = 1) and P(E | H = 0) with E = labels 3–5 over all graded answers; their ratio; the same for
   label 6.

Set R2: (model, atom) pairs of the H3 set (`in_h3`) with graded greedy short answers at A1, A2 and A3 in the same
language; Vietnamese primary, English secondary; pairs with an ungraded answer excluded and counted. M = 1 for
labels 1–2.

2. Shortfall against the exact passage, an exact identity over the pairs:
   S = mean(M_A3 − M_A2) = S_search + S_read, with S_search = mean[(1 − H)(M_A3 − M_A2)] (pairs whose gold chunk
   was not retrieved) and S_read = mean[H (M_A3 − M_A2)] (pairs whose gold chunk was in the context). Reported: S,
   both parts, the share S_read/S, and the conditional means E[M_A3 − M_A2 | H].
3. Effect of retrieval against the MoH cue alone, by H: D_hit = E[M_A2 − M_A1 | H = 1] and
   D_miss = E[M_A2 − M_A1 | H = 0]. D_miss below zero means that passages without the gold chunk made answers worse
   than no passages; near zero, that the model fell back on its closed-book answer; above zero, that near-miss
   passages still helped.
4. For A2 answers with labels 3–5 in R2, one class each, first that applies:
   K, kept its closed-book value: the A2 value set is identical to the A1 value set (`same_values`);
   C, took a value from the retrieved text: at least one parsed A2 value is contained
   (`build_frame._contained`) in the values that the frozen grader's reader finds in any of the five retrieved
   chunks (the reading step of `make_cited_fn`, applied to all `retrieved_ids` instead of the cited ones);
   O, neither.
   Table: H (hit, miss) × label group (3–4 documented, 5 undocumented) × class. Named quantity: of all A2 answers
   with a documented non-MoH value, the shares in four cells: miss; hit and K; hit and C; hit and O.

### 4.3 Algorithm (every choice fixed)

1. New files only: `src/vnsoc/analysis/retrieval_ladder.py`, `scripts/analysis/retrieval_ladder.py`,
   `tests/test_retrieval_ladder.py`, `configs/retrieval_ladder.yaml`. Input:
   `data/processed/analysis_main_dr9/frame.parquet` (grader 1.4.0), `data/frozen/questions_v1.jsonl`
   (`gold_chunk_ids`), `data/processed/rag/chunks.jsonl` through `build_frame.load_chunk_texts`.
2. Build R1 and R2 as defined; count exclusions.
3. Intervals: conflict-family clusters (guideline for atoms without a family, `confirmatory.cluster_key`), bias-
   corrected and accelerated limits on cluster sums through `confirmatory.cluster_interval` (primary "bca",
   B = 10,000, seed 20261001; jackknife-t below 20 clusters); differences and the two parts of S on the same
   resamples.
4. Pooled over the three models with the pairs as rows, and per model (point estimates and intervals for
   estimands 1–3; point estimates only for the classes of 4).
5. Class C reads chunk text with `grade.parse_values(text, atom, "vi", synonyms, combos)` exactly as
   `make_cited_fn` does; a missing chunk text is an error, not a skip.
6. No test, no P value. Fixed reading sentences: "most of the shortfall sat in pairs whose passage was not found"
   if the interval of S_read/S lies below 0.5; "in pairs whose passage was found" if it lies above 0.5; "split
   between the two" otherwise. D_miss is described as "worse", "no different" or "better" than no retrieval
   by whether its interval lies below, includes or lies above zero.
7. Keys through `vnsoc.numbers.put()` under a new prefix (`ladder.*`), described as post hoc.

### 4.4 What would count against the paper

- S_read/S below 0.5 in Vietnamese: most of the gap to the exact passage is a search problem. The sentence "so
  better search alone would not remove them" (short l.216) would then mislead and must change.
- S_read/S above 0.5: finding the passage is not enough. "The document is the stronger safeguard" then needs the
  qualifier that a passage among five was followed less often than a passage alone, and the exact-passage figure
  is shown to be optimistic for deployment (M5), with a size.
- D_miss below zero, most relevant in English where the gold chunk was retrieved for 42% of questions: retrieval
  that misses is worse than none. This qualifies the practical advice to test a model "with retrieval over current
  national documents".
- Class C dominant among documented non-MoH answers with a hit: the residual foreign values under retrieval come
  from the MoH text shown to the model, not from a default the model keeps. That contradicts the reading of the
  A2 residue as persistence and points to neighbouring values in the passages.
- Class K dominant: supports persistence of the closed-book value.

### 4.5 Assumptions and limits

- H is defined by frozen gold chunk identifiers. A non-gold chunk can contain the MoH value, so a miss is not the
  same as "value absent"; class C and D_miss show part of this.
- A3 differs from a hit at A2 by more than the number of passages: the exact-passage prompt cites the decision
  number. S_read cannot separate dilution from wording.
- Stratifying by H is observational. Differences on the same pair remove item difficulty from estimands 2 and 3,
  but what a perfect retriever would achieve is not identified; the exact passage only bounds it from above.
- Documented non-MoH answers at A2 are few (8.7% of 1,866 Vietnamese answers on conflict atoms, reported), so the
  four cells of estimand 4 will have wide intervals. English has more.
- One retriever, one index, three models of 7–8 billion parameters. No user, hospital or clinical task.
- Labels and the gold chunks were made by code and AI. No physician checked them (F1).

### 4.6 Forking risk

Low to moderate. Four blocks of estimands, but outcome (MoH share as in Table 2), sets (`in_h3`, the registered
decomposition set), hit rule (registered), class order and interval rule are fixed here, and there is no test.
The one new operational definition is class C; it reuses the reader of signal s3 and is fixed before any count.

### 4.7 Where reported

- Long version: Results, RQ2, "Retrieval versus in-context errors": two sentences (about 60 words) and two columns
  added to Table 5 (risk with and without the gold chunk); Multimedia Appendix 6, one table.
- Short version: exchange the last sentence of l.216 for one of equal length carrying the conditional rates or the
  split; the rest in Supplementary Appendix S6.

---

## 5. Considered and not recommended

| Idea | Why not |
| --- | --- |
| Foreign-value flagger from the reference table with a certified precision | With the table one already holds the MoH value, so serving it dominates flagging. The flagger's precision is the positive predictive value of label 4, already audited (against AI reference labels); a certificate on it would certify agreement with an AI audit and would rest on conflicts no physician confirmed (F1). Removing every foreign match would also leave most non-MoH answers: with retrieval in Vietnamese the reported shares are 8.7% foreign or superseded against 18.1% other (ratio of two reported figures, no new analysis). |
| New or tuned selectors on the main data (extra features, other α, isotonic or conformal variants, a "best" signal subset) | Tuning on the test data until something certifies. It dilutes the registered bounds, and the project decided against it on 8 December (`novelty_ceiling` §4). SYS-2 A.2 reports all subsets and names none as best for this reason. |
| Score-stratified risk transfer (Ye et al, arXiv 2612.33482) as a leave-guideline-out comparator, pre-specified for the extension | The extension has no A2 answer and no repeated sample, so the RQ3 score does not exist for those models. On the main models it would be one more certificate after the fact. Only the abstract was read. |
| "Same answer under the MoH cue and the foreign cue" as an abstention signal | On items where guidelines agree, an unchanged answer is correct, so the flag needs the conflict status and is not deployable. E3 and A5.2 already measure movement under cues. |
| Majority vote across models as a selector, with a risk–coverage curve | The extension holds conflict items only, so no deployable risk follows; the informative part (do models agree on foreign values) is the A5.8 replication inside SYS-1. |
| Certificates recomputed on audit-corrected labels | 269 audited answers; the reference labels are AI labels; the certificate would inherit both problems. |
| Harm-weighted selective risk | Needs a physician's harm ratings (registered B.5); none exists. |
| RQ3 for the commercial arm | No log-probabilities and no repeated samples for those models. |

## 6. References checked today

Each identifier below was returned by the arXiv or Crossref API on 23 December 2026 with matching title, authors
and year. "abs" = abstract read through the API; "title" = existence and title only. None has been added to
`manuscript/references.yaml` (not allowed in this workflow), so each still has to pass
`scripts/verify_citations.py` before use.

| Reference | Id | Read | Used in |
| --- | --- | --- | --- |
| Farquhar S, Kossen J, Kuhn L, Gal Y. Detecting hallucinations in large language models using semantic entropy. Nature 2024;630:625–630 | doi:10.1038/s41586-024-07421-0 | abs | SYS-1 |
| Kuhn L, Gal Y, Farquhar S. Semantic Uncertainty: Linguistic Invariances for Uncertainty Estimation in Natural Language Generation. 2023 | arXiv 2302.09664 | abs | SYS-1 |
| Hanley JA, McNeil BJ. The meaning and use of the area under a receiver operating characteristic (ROC) curve. Radiology 1982;143:29–36 | doi:10.1148/radiology.143.1.7063747 | title | SYS-1, SYS-2 |
| Kotte V. When Can Risk Control Certify LLM Outputs? Feasibility under Abstention Budgets. 2026 (v3; single author, not peer reviewed) | arXiv 2606.29054 | abs | SYS-2 |
| Geifman Y, El-Yaniv R. Selective Classification for Deep Neural Networks. 2017 | arXiv 1705.08500 | abs | SYS-2 |
| Chow CK. On optimum recognition error and reject tradeoff. IEEE Trans Inf Theory 1970;16:41–46 | doi:10.1109/TIT.1970.1054406 | title | SYS-2 |
| Angelopoulos AN, Bates S, Candès EJ, Jordan MI, Lei L. Learn then Test. 2021 (already `angelopoulos2025learnthentest`) | arXiv 2110.01052 | abs | SYS-2 |
| Bates S, Angelopoulos A, Lei L, Malik J, Jordan M. Distribution-free, Risk-controlling Prediction Sets. J ACM 2021;68(6) | doi:10.1145/3478535 | title | SYS-2 |
| Liu J, Qiao D, Zhang Y, Chen X. Marginal risk control does not imply within-question safety. Inf Process Manag 2027;64(4):105393 | doi:10.1016/j.ipm.2026.105393 | title; must be read before any citation | SYS-2 |
| Kitagawa EM. Components of a Difference Between Two Rates. J Am Stat Assoc 1955;50:1168–1194 | doi:10.1080/01621459.1955.10501299 | title | SYS-3 |
| Chen J, Lin H, Han X, Sun L. Benchmarking Large Language Models in Retrieval-Augmented Generation. 2023 (AAAI 2024 per the arXiv comment) | arXiv 2309.01431 | abs | SYS-3 |
| Yoran O, Wolfson T, Ram O, Berant J. Making Retrieval-Augmented Language Models Robust to Irrelevant Context. 2023 | arXiv 2310.01558 | abs | SYS-3 |
| Cuconasu F et al. The Power of Noise: Redefining Retrieval for RAG Systems. SIGIR 2024:719–729 | doi:10.1145/3626772.3657834 | abs | SYS-3 |
| Longpre S et al. Entity-Based Knowledge Conflicts in Question Answering. EMNLP 2021:7052–7063 | doi:10.18653/v1/2021.emnlp-main.565 | title | SYS-3 |

Unverified statements: that no earlier study pre-specified a contrast between documented and undocumented errors
for abstention signals rests only on the searches of the Understand phase; I did not search for it again.

## 7. What none of these fixes

- F1: no physician has confirmed that the conflicts are conflicts. Every analysis above inherits the AI-built
  foreign store, the AI audits and the rule-based grader.
- M3: no label was checked by a person.
- M8: the extension uses the same items.
- The certified layer remains "not useful" by the registered criterion, whatever SYS-2 shows.
- Author actions needed: deposit Addendum 7 on OSF before the extension is graded (SYS-1); decide whether the
  reworded Discussion sentences are acceptable under Addendum 4 §16; read Liu et al 2027.
