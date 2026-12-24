# Method upgrades from the statistical inference lens (23 December 2026)

Designer: project statistician role (an AI model, Claude). One of three independent designers. Lens: how the
paper draws inferences from the decoy comparison, not how the comparator is built.

Everything below is a design. Nothing was run on model answers.

## 0. What was and was not done

- **No outcome statistic was computed.** `frame.parquet` was not opened. `data/runs/extension/` and `.env`
  were not opened. No file in the repository was changed except this one.
- **Registry: no number was written.** No `vnsoc.numbers.put()` call was made, because nothing was estimated.
  Each proposal lists the keys it would create.
- **Read:** the registration (§4.3, §5.6), Addenda 4, 5 and 6, the blind review, the inventory and the methods
  literature report, and the analysis code (`confirmatory.py`, `sensitivity_m2.py`, `atom_rules.py`,
  `extension.py`, `decoys.py`, `atom_flags.py`, `grade.py`, `power_addendum4.py`, `analysis_sets.py`).
- **Already-reported values** were read from `results/numbers.json` (keys `h1.*`, `size.*`, `power.h1*`,
  `strict4.*`, `decoy.*`, `b20.*`). Where I do arithmetic on them, I say so.
- **Design counts from the frozen atoms only** (three throwaway scripts outside the repository, reading
  `data/frozen/` and the grader-validation lists through `build_frame.load_frozen(verify=False)`). These are
  properties of the items, not of any answer. They are in section 1.
- **References:** 17 records were checked today against the Crossref or arXiv API (section 8). What I say a paper
  shows comes from my prior knowledge unless marked otherwise, and must be checked against the paper before it is
  cited.
- **Decision rules applied:** DR12 (no physician took part; no proposal implies one). DR9 as used by
  Addendum 6 §3 (grader 1.4.0 primary, 1.3.5 as a sensitivity analysis). No other DR is triggered by a design.

## 1. Design facts that bind every proposal (atoms only)

These were counted from `data/frozen/atoms_v1.jsonl` and the H1 set definition. No answer was read.

**1.1 The H1 set.** 242 atoms, 191 families, 23 guidelines. Value kinds: 145 numeric, 12 blood pressure,
82 drugs, 2 category, 1 schedule. Decoy rules: 107 arithmetic mirror, 3 geometric mirror, 3 far mirror,
44 borrowed, 85 agent-proposed. Foreign values per atom: 180 atoms have one, 40 have two, 22 have three to twelve
(357 conflicting foreign values in all).

**1.2 Several matched-distance decoys per item cannot exist under the frozen tolerance.**
In 155 of the 157 numeric and blood-pressure H1 atoms, the frozen tolerance is exactly half the gap between the
MoH value and the nearest conflicting foreign value. A match window is therefore as wide as that gap. The
registered distance band for a decoy (0.8 to 1.25 times the gap, `decoys.BAND`) is 0.45 gaps wide. Two values
inside it always share a match window. Only 1 of the 157 atoms has room for two distinguishable decoys on one
side.

Consequence: on stored answers, the mirror is the only undocumented value at the foreign value's distance.
Any further code-drawn decoy sits at another distance, where chance hits are not equally likely, or overlaps the
frozen decoy and is the same target. "K decoys per item, averaged" (review M2b; methods literature report §1)
is therefore not available as a like-for-like comparator. Values at other distances are what the registered
local-perturbation baseline (Addendum 4 §17.1) already uses.

**1.3 Ambiguity under the registered strict rule (scope "same parameter").**

| | Atoms |
| --- | --- |
| A conflicting foreign value equals an MoH value elsewhere | 78 (83 of the 357 foreign values) |
| The decoy equals an MoH value elsewhere | 12 |
| Both | 9 |
| Either ("ambiguous items") | 81 (69 families, 20 guidelines) |
| Neither ("clean items") | 161 (129 families, 20 guidelines) |

The 78 and 12 reproduce Addendum 4 §10.3. Clean items by kind: 93 numeric, 8 blood pressure, 58 drugs,
1 category, 1 schedule. Seven families have atoms on both sides. 11 of the 19 H1 errata atoms are clean items.

**1.4 Mirror pairs.** 110 numeric or blood-pressure atoms have an arithmetic or geometric mirror decoy
(88 families, 20 guidelines; 97 have one foreign value). The distance ratio is exactly 1 in 107 and at most
1.221. In 77 of them neither the mirrored foreign value nor the decoy equals an MoH value elsewhere ("clean
mirror pairs": 61 families, 19 guidelines; 67 with one foreign value; 9 errata atoms; 58 with a decoy as round
as the foreign value).

**1.5 Clusters.** Atoms per guideline in the H1 set: 49, 24, 21, 17, 16, 15, 15, 14, 12, 12, 8, 7, 5, 5, 4,
4, 4, 3, 3, 1, 1, 1, 1. Nine families span more than one guideline. Blocks closed under both family and
guideline number 15, and one holds 105 atoms, so they are of little use. Assigning each family to its
alphabetically first guideline gives 22 blocks (largest 47 atoms; 12 atoms move); 20 blocks for the mirror
pairs; 18 for the clean mirror pairs (22, 7, 6, 5, 5, 5, 4, 4, 3, 3, 2, 2, 2, 2, 2, 1, 1, 1).

**1.6 Gaps in what is registered for the extension.**
- Addendum 4 §16 lets the paper say "H1 supported" only if four companion analyses agree: guideline clusters,
  strict, errata-corrected, one foreign value. E1 is the strict estimate. Addendum 6 §5 lists no guideline-cluster,
  no errata-corrected and no one-foreign-value companion for E1, although the extension uses the same 242 atoms,
  including the 15 that leave conflict once known errors are corrected.
- I found no simulated size for the E1 rule (keyword search of Addendum 6, `docs/DECISIONS.md` and the analysis
  code). Addendum 6 §4 reports power only. The H1 rule's simulated size was 0.037, and 0.076 under
  guideline-level dependence (`size.h1`, `size.h1_gl`).
- `results.json` holds the asymmetric strict estimate (`strict.strict`: strict foreign matches, registered
  decoy matches), but no registry key or manuscript sentence uses it. The opposite corner (registered foreign
  matches, strict decoy matches) is computed nowhere.

## 2. Summary of the three proposals

| Id | What | Answers | Timing | Hours |
| --- | --- | --- | --- | --- |
| INF-1 | Identification region for the foreign excess: sharp bounds over all allocations of ambiguous matches, one interval, the clean-item estimate, and the share of ambiguous matches that must be foreign | M4; the abstract's "depends on that analysis choice" | Post hoc for the main study; pre-specified for the extension | 12 |
| INF-2 | Inference whose size is known: size of the E1 rule simulated before grading; the three missing companions of E1; an exact randomization test on the clean mirror pairs | M7; part of M4 and M2b | Simulation before any data; rest as INF-1 | 18 |
| INF-3 | Items and developers both treated as sampled: two-way interval for E1 and the standard error that more models cannot reduce | M8 | Pre-specified for the extension | 7 |

Order is by value. INF-1 is the one I would do if only one is done.

None of them can replace a physician's check of the conflicts (F1), a person-checked label sample (M3) or new
conflict items (M8). None separates "foreign value" from "familiar number" (M2a).

---

## INF-1. Identification region for the foreign excess

### Concern answered

M4 in full: "strict Δ is closer to a lower bound than to a better estimate"; "report … the number ineligible on
each side, and Δ restricted to pairs eligible on both sides"; "Figure 2B contradicts what the reader takes from
the text". It also replaces the conclusion "the evidence depends on that analysis choice" with one estimand.

### What is new compared with the inventory

- The registered analyses are two interior points: registered Δ (every ambiguous match counts) and symmetric
  strict Δ (none counts, on both sides). Neither is a bound. The symmetric strict Δ withdraws decoy matches as
  well as foreign ones, so widening the scope does not move it in one direction. The wider rungs of the ladder
  had intervals above zero while the "same parameter" rung did not, which the reviewer found contradictory.
- New: the two corners as sharp bounds, which are nested (a wider scope can only widen the region); one
  interval for the partially identified excess; the clean-item estimate, which no analysis computes; the
  breakdown share.
- The lower corner exists in `results.json` but is not reported. The upper corner is new.

### Estimand

For answer r in the H1 cell (MoH cue, Vietnamese, short, greedy), with the registered indicators F_r (label 4)
and D_r (decoy match) and the registered strict flags of Addendum 4 §10.3 (scope "same parameter"):

- a^F_r = 1 if F_r = 1 and an answered value equals an MoH value of the same parameter elsewhere
  ("ambiguous foreign match"); F^s_r = F_r − a^F_r.
- a^D_r = 1 if D_r = 1 and an answered value equals such an MoH value; D^s_r = D_r − a^D_r.

An allocation g assigns each ambiguous match to "counts" or "does not count". The excess under g is
Δ(g) = [Σ(F^s + g^F·a^F) − Σ k·(D^s + g^D·a^D)] / N. The target is Δ* = Δ(g*) for the unknown true allocation.
Without assumptions the data say only that

Δ* ∈ [Δ_L, Δ_U], Δ_L = Σ(F^s − k·D)/N, Δ_U = Σ(F − k·D^s)/N.

The bounds are sharp: each is reached by one allocation. By construction Δ_L ≤ symmetric strict Δ ≤ Δ_U and
Δ_L ≤ registered Δ ≤ Δ_U.

Three quantities are reported.

1. The region [Δ_L, Δ_U] with a 95% interval that covers Δ* (Imbens and Manski).
2. The clean-item excess Δ_C: the strict Δ on the 161 atoms where no foreign value and no decoy is ambiguous.
   It equals Δ* under one stated assumption: the excess does not differ between clean and ambiguous items.
3. The breakdown share λ*: the smallest share λ of ambiguous foreign matches that must count as foreign for the
   lower confidence limit of Σ(F^s + λ·a^F − k·D)/N to exceed zero.

### Algorithm (every choice fixed)

New files only: `src/vnsoc/analysis/idregion.py`, `scripts/analysis/idregion.py`, `configs/idregion.yaml`,
`tests/test_idregion.py`. They import the registered modules unchanged.

1. **Rows.** Main study: `build_frame.confirmatory_frame` then `confirmatory._h1_set` (three open models, A1,
   Vietnamese), frame `analysis_main_dr9` (grader 1.4.0). Sensitivity: the 1.3.5 frame. Extension: the E1 rows
   of `extension.outcomes` (nine core models, graded answers).
2. **Flags.** `sensitivity_m2.label4_strict` and `decoy_strict` with scope `param` and the frozen drug tables.
   For the extension the four columns already exist: `foreign`, `foreign_s`, `decoy_k`, `decoy_ks`.
3. **Check.** The code must reproduce `h1.delta` and `h1.strict_sym_delta` to 0.0001 and the atom counts
   78, 12, 9 and 161 of section 1.3. It stops otherwise.
4. **Corners.** Δ_L and Δ_U from sums over conflict families. Extension: developer-balanced weights exactly as
   `extension.balanced` (model weight divided by the model's graded rows).
5. **Standard errors.** Delete-one-family jackknife, the formula of `confirmatory._jackknife_t`.
6. **Interval for Δ\*.** [Δ_L − c·se_L, Δ_U + c·se_U], with c the root of
   Φ(c + (Δ_U − Δ_L)/max(se_L, se_U)) − Φ(−c) = 0.95, found by bisection on [1.6449, 1.9600] to 1e-10.
7. **Sign statement.** "Above zero for every allocation" only if the registered rule rejects for Δ_L (one-sided
   0.025; `cluster_interval` conservative rule and wild cluster bootstrap; B = 10,000; seed 20261001) with
   families as clusters and again with guidelines as clusters. The interval of step 6 is never used for this,
   because its multiplier falls to 1.645 when the region is wide.
8. **Clean-item excess.** `h1_delta` on the 161 clean atoms with the strict relabelling of
   `sensitivity_m2._strict_frame`, registered rule, families; then guidelines. Reported with the number of
   atoms, families and answers, and the number of matches the answer-level strict rule still withdraws on
   these atoms on each side. One companion: the same without the errata atoms that leave conflict.
9. **Breakdown share.** λ on the grid 0, 0.01, …, 1. For each λ the registered rule (same seed, so the same
   resamples) on Σ(F^s + λ·a^F − k·D)/N. λ*_point = smallest λ with estimate > 0. λ*_95 = smallest λ from which
   the lower limit is > 0 at every larger grid value. Decoy side held at its worst case.
10. **Wider scopes.** Δ_L and Δ_U with the interval of step 6 for the scopes `slot` and `all`, shown as nested
    regions in the place of the ladder's symmetric rungs. No sentence is attached.
11. **Per model.** A table of the same quantities per model, no sentence (Addendum 6 §5.1 style).

Fixed sentences (interval only; verbs "was", "stayed", "included"):

- If step 7 holds: "However the ambiguous matches were allocated, the excess stayed above zero (region L to U;
  95% interval a to b)."
- Otherwise: "Depending on how ambiguous matches were allocated, the excess was between L and U (95% interval
  a to b, which included zero). Its lower limit was above zero only if at least λ\*_95 of the ambiguous foreign
  matches counted as foreign."
- Always: "On the 161 items with no ambiguous value on either side, the strict excess was X (a to b)."

Registry keys: `idr.lower`, `idr.upper`, `idr.ci`, `idr.lower_rule_ci`, `idr.lower_rule_ci_gl`,
`idr.n_amb_foreign`, `idr.n_amb_decoy`, `idr.clean.delta`, `idr.clean.ci`, `idr.clean.ci_gl`, `idr.clean.n_atoms`,
`idr.clean.n`, `idr.clean.wd_foreign`, `idr.clean.wd_decoy`, `idr.clean.noerrata_delta`, `idr.clean.noerrata_ci`,
`idr.lambda_point`, `idr.lambda_95`, `idr.slot.*`, `idr.all.*`, `idr.sentence`; the same under `ext.idr.*`.

### Data

`data/processed/analysis_main_dr9/frame.parquet` (columns `label`, `decoy_match`, `parsed`, `k_foreign`,
`conflict_family`, `guideline`, `atom_id`, `model`, `condition`, `language`, `format`);
`data/frozen/atoms_v1.jsonl`; `data/interim/errata_atoms_v2.csv`. Extension: the graded frame that the
registered analysis builds. No new model run.

### Assumptions

- The strict rule finds the ambiguous matches. It matches parameters by name and can miss differently worded
  ones (Addendum 4 §10.3), so the true region may be wider. Step 10 shows how much wider it could be.
- The interval of step 6 needs approximately normal corner estimates with consistent standard errors and an
  upper corner that is never below the lower one. The last holds by construction. The first is doubtful for the
  same reason that the registered rule over-rejects (skew from k-weighted decoy matches), which is why step 7
  uses the registered rule and guideline clusters.
- Δ_C equals Δ* only if clean and ambiguous items have the same excess. This cannot be tested. Ambiguous items
  are those whose foreign value the MoH also uses, which may make it more familiar.
- Decoys that are in fact unrecorded foreign values (record recall 38.9%) are a further ambiguity that this
  region does not include. It would raise the upper bound.

### How it could come out against the paper

- Main study. Δ_C at or below zero, or with an interval including zero, would mean that the registered excess
  is not shown where it can be measured cleanly. λ\*_95 near 1 would mean that the registered result needs almost
  every ambiguous match to be foreign.
- In the other direction: Δ_C with a lower limit above zero, or a small λ\*_95, would support an excess that the
  strict analysis hides.
- Extension. A lower-corner interval that includes zero while E1 is supported would add the second fixed
  sentence beside "E1 supported". A lower corner above zero would be the strongest result the design allows.

**Foreseeable part, stated plainly.** For the three main models the two corners follow by arithmetic from
registry values already published: about (75 − 55)/726 = 0.028 and (135 − 53)/726 = 0.113. The lower corner is
below the symmetric strict estimate (0.030; −0.022 to 0.079), so step 7 will fail for the main study and the
second sentence will apply. For the main study the region is therefore a restatement, not a blind test. What is
not foreseeable there is Δ_C and λ\*. For the extension nothing is foreseeable.

### Forking risk

Low. The ambiguity rule, scope, clusters, seed and B are the registered ones. The clean-item set is fixed by the
atoms. One companion (errata). The grid for λ is fixed. No stratum is chosen after seeing results. Risk that
remains: Δ_C on 161 atoms is one more estimate beside four companions, and a favourable Δ_C could be over-read;
the fixed sentences and the label "post hoc" limit that. It cannot enter the frozen abstract of the long version
or the list of four in Addendum 4 §16.

### Timing, effort, place

- Timing: both. Post hoc and exploratory for the main study. Pre-specified for the extension if the code and
  this text are hashed and filed before grading; then a secondary analysis with no decision (it sits beside
  Addendum 6 §5 item 2, which already registers the non-strict Δ).
- Effort: about 12 hours (code and tests 6, extension path 2, keys and Appendix text 3, figure panel 1).
- Place. Long version: Methods, 60 words after the strict rule; Results, 90 words in "Analyses of the reporting
  rule"; Figure 2B gains a panel with nested regions (the ladder stays, as §16 requires); Appendix 6 new §14,
  about 300 words and one table; Appendix 8 §3 one line. Short version: no room; supplement only, unless the
  author cuts 25 words elsewhere for the first clause of the second sentence.

### What it does not fix

F1: a false conflict stays a false conflict under every allocation. M2a: a clean item still compares a
documented value with an undocumented one. M3: the labels are the grader's.

---

## INF-2. Inference whose size is known

### Concern answered

M7: "the registered test is anticonservative … E1 uses the same rule, so the extension starts with a known
inflation"; "report E1 with guideline-level clusters". Also M4 ("pairs eligible on both sides") and M2b ("items
with several foreign values multiply one 0/1 decoy result").

### What is new compared with the inventory

- The main study reports guideline clusters (B.10) and the one-foreign-value subset beside H1, with simulated
  sizes. E1 has neither, and no simulated size (section 1.6).
- The registered wild cluster test flips the sign of F − k·D. For k above 1 that quantity is skewed under the
  null (many +1, few −k), so sign symmetry fails by construction. The simulated sizes agree: 0.037 with the real
  k, 0.019 with every k set to 1.
- New: a contrast that is symmetric by design, tested exactly. It refines registered analysis B.7 (index-target
  version), which has not been run (inventory A.9). Run B.7 as registered first; that completes the
  registration and is not counted here.

### Estimand

Part A. The probability that each rule rejects when its null is true, under the frozen item structure and the
extension's nine models.

Part B. E1's estimand (strict Δ, developer-balanced) under three changes, one at a time: guidelines as
clusters; the 180 atoms with one foreign value; the 227 atoms left after errata correction.

Part C. On the 77 clean mirror pairs: Δ_pair = P(answer matches the mirrored foreign value) − P(answer matches
its mirror decoy). Null: the two are equal because non-concordant answers scatter symmetrically around the MoH
value. The foreign value and the decoy are one to one, equally far from the MoH value (ratio 1.000 to 1.221),
and neither is an MoH value elsewhere. No k-weight enters.

### Algorithm (every choice fixed)

New files: `src/vnsoc/analysis/size_extension.py`, `src/vnsoc/analysis/cleanpair.py`, their drivers under
`scripts/analysis/`, `configs/cleanpair.yaml`, tests.

**Part A: size, before any extension answer is graded. Needs no model output.**

1. Generator: `power_addendum4.simulate_real` with the frozen structure, effect `null`, the nine core models in
   the order of `configs/extension.yaml`, developer weights from `extension.weights`. Only the A1 Vietnamese
   rows of the 242 H1 atoms are used.
2. Scenarios, 2,000 replicates each, B = 10,000 inside each replicate:
   - `null_family`: dependence within families (seeds 20261223 + i);
   - `null_guideline`: dependence within guidelines (seeds 20271223 + i);
   - `null_shared`: as `null_family`, then with probability 0.5 per atom every model copies the first model's
     outcome (seeds 20281223 + i). The 0.5 is arbitrary and is stated as such.
   - `modest` (registered modest effect, 500 replicates, seeds 20291223 + i) for power.
3. Rules scored in every replicate: R0 the E1 rule as registered (`extension.balanced`, families); R1 the same
   with guidelines; R2 the same on atoms with one foreign value; R3 the exact test of Part C on the 77 atoms
   (given a foreign match, the mirrored value is the one matched with probability 1/k); R4 the two-way interval
   of INF-3 excluding zero.
4. Output: rejection rate at one-sided 0.025 with an exact binomial interval. A rule is "at its nominal level"
   if the rate is at most 0.0318 (0.025 plus 1.96 Monte Carlo standard errors for 2,000 replicates).
5. The simulation works on labels. It does not model the strict relabelling, which changes rates, not
   structure. This is stated.
6. The table is written into the addendum before grading and printed in Appendix 6 §12 whatever it shows. If
   R0 exceeds 0.0318 in any scenario, its size is stated next to E1, as Addendum 4 §8 did for H1.

**Part B: the companions of E1 (extension only).**

7. `extension.balanced` on the E1 rows with (a) guideline in the place of family; (b) atoms with
   `k_foreign` = 1; (c) atoms not in `results_main.errata_sets(...)["leaving"]`. Registered rule, B, seed.
8. Fixed sentence, in the order of Addendum 4 §16: "The strict excess in the new models was above zero in all
   three companion analyses", or "… was not above zero when [guidelines were the resampling unit | items with
   known errors were corrected | only items with one foreign value were used]" naming the first that fails.
   The decision and the fixed sentences of Addendum 6 do not change. The companions can qualify E1; they can
   never rescue it.

**Part C: exact test on the clean mirror pairs (main study post hoc; extension pre-specified).**

9. Items: H1 atoms with `value_kind` in {num, bp}, `decoy_rule` in {mirror_arith, mirror_geom}, and neither the
   mirrored foreign value (`atom_flags._anchor`) nor the decoy equal to an MoH value elsewhere
   (`analysis_sets._nearest_hit`, `_decoy_hit`, scope `param`). The code must find 77 atoms, and must confirm
   that the anchor item and the first item of `atom_flags.conflicting_items` are the same for all 110 mirror
   atoms. Secondary set: all 110 mirror pairs.
10. Per answer (A1, Vietnamese, short, greedy, graded): X = 1 if any parsed value (`build_frame.value_from_repr`)
    matches the mirrored foreign value by `grade.matches(...)[0]`; D = `decoy_match`. Both whatever the label,
    which is the registered definition of D (registration §4.3).
11. Weights: 1 in the main study; developer-balanced in the extension.
12. Blocks: each family goes to the alphabetically first guideline among its H1 atoms (18 blocks for the 77
    atoms; 20 for the 110).
13. Statistic T = Σ_b z_b with z_b = Σ w·(X − D) in block b. Estimate Δ_pair = T/Σw. Also the counts ΣX, ΣD.
14. P value: one-sided, exact. All 2^18 (or 2^20) sign vectors are enumerated; P = share with Σ ε_b z_b ≥ T.
    No seed is needed.
15. Interval for Δ_pair: delete-one-block jackknife-t (what `cluster_interval` returns below 20 clusters).
16. Fixed sentence: "On the 77 items whose foreign value and decoy are mirror images around the MoH value and
    are not MoH values elsewhere, answers matched the foreign value in x and the decoy in y of n (difference d,
    95% interval a to b; exact one-sided P = p under symmetric scatter)." Labelled exploratory and unadjusted in
    the main study.

Registry keys: `size.e1.*` (per scenario and rule), `ext.c.gl.*`, `ext.c.k1.*`, `ext.c.errata.*`,
`ext.c.sentence`, `cp.n_atoms`, `cp.n`, `cp.x`, `cp.d`, `cp.delta`, `cp.ci`, `cp.p`, `cp.all.*`; `ext.cp.*`.

### Data

Part A: frozen atoms, `configs/extension.yaml`. Part B: the graded extension frame. Part C: `frame.parquet`
(`parsed`, `decoy_match`, `atom_id`, `model`, cell columns) and the atoms; later the graded extension frame.
No new model run.

### Assumptions

- Part A is only as good as its generator. It uses the registered one, plus one arbitrary dependence setting.
- Part C is exact if blocks are independent and, within a block, the joint distribution of answers is unchanged
  when every answer is reflected around its MoH value. Twelve atoms sit in a block that is not their own
  guideline, so guideline-level dependence across blocks is not fully removed; Part A measures what that costs.
- Reflection symmetry is the registered null in words ("merely scatters around the MoH value"). It fails if
  answers lean to one side or prefer the rounder of two values (58 of the 77 decoys are as round as the foreign
  value). The test then rejects without any foreign pull. The registered S1 and S3 analyses address those two.

### How it could come out against the paper

- Part A: a size of the E1 rule above 0.0318 must be printed next to E1. A size at the nominal level removes
  the objection.
- Part B: any companion with a lower limit at or below zero adds the qualifying sentence to a supported E1.
- Part C: P above 0.025 on the clean pairs, in the main study or the extension, would mean that the cleanest
  comparison the design contains does not show an excess. P at or below 0.025 would support one where k-weights,
  ambiguity and bootstrap approximations play no part.

### Forking risk

Low for Parts A and B: the scenarios, rules and order are fixed here and Part A is finished before data exist.
Moderate for Part C in the main study: it is one more test on a subset, chosen after the main results were
known, and its power there is low (231 answers). The subset is fixed by atom properties alone, there is one
primary set and one secondary set, and the result is reported whatever it is. The registered S2 analysis
(arithmetic mirrors, 107 atoms) is its nearest neighbour and already gave 0.128 (0.027 to 0.219); the reader
must be told that Part C is not independent of it.

### Timing, effort, place

- Timing: both. Part A before any grading. Part B extension only. Part C post hoc for the main study and
  pre-specified for the extension.
- Effort: about 18 hours (simulation and tests 8, of which machine time about 2; companions 3; clean-pair code
  and tests 5; text and keys 2).
- Place. Long version: Appendix 6 §12 (size table, 150 words); Table 4 one row for Part C; Methods 40 words.
  Short version: Table 4 one row "E1, guideline clusters" and the fixed sentence (about 20 words, needs an equal
  cut); the rest in the supplement.

### What it does not fix

It shows whether the test misleads, not whether the comparator does. A valid test of "documented value versus
its undocumented mirror" is still that comparison (M2a). F1 and M3 are untouched. The 85 drug items have no
mirror and stay outside Part C.

---

## INF-3. Items and developers both treated as sampled

### Concern answered

M8: "new models on the same 242 items replicate across models, not across items"; "more models will narrow
the interval only if they err independently"; "no power or smallest detectable effect".

### What is new compared with the inventory

Addendum 6 registers two intervals for E1. The family-cluster interval treats items as sampled and models as
fixed. The developers-as-units interval (§5 item 3) treats developers as sampled, but all developers answer the
same items, so the item-to-item variance cancels out of the spread between developers and is missing from it.
Neither interval covers both sources. New: the interval that does, and the part of the variance that no
further model can remove.

### Estimand

θ = the developer-balanced strict Δ of E1. With e_r = ω_r·(y_r − θ̂), y_r = `net_s`, ω_r the E1 weight of
answer r scaled to sum to 1:

- V_F = C/(C−1) · Σ_f (Σ_{r∈f} e_r)², families f, C = 191;
- V_D = G/(G−1) · Σ_g (Σ_{r∈g} e_r)², developers g, G = 5 (this equals the squared standard error of the
  registered developers-as-units estimate);
- V_FD = K/(K−1) · Σ_{f,g} (Σ_{r∈f∩g} e_r)², the K non-empty family-by-developer cells;
- V_2 = max(V_F + V_D − V_FD, V_F, V_D).

Reported: θ̂ ± t(0.975; G−1)·√V_2; the floor SE_∞ = √max(V_F − V_FD, 0); the smallest excess detectable with
80% power at one-sided 0.025 at that floor, 2.802·SE_∞; and the number of developers G′ at which
2.802·√(max(V_F − V_FD, 0) + V_D·G/G′) falls to 0.06, the planning value of Addendum 6 §4, or "not reachable".

### Algorithm (every choice fixed)

New files `src/vnsoc/analysis/twoway.py`, `scripts/analysis/twoway.py`, tests.

1. Rows: the graded E1 rows of the nine core models (`extension.cell(d, "A1", "vi", core)`), weights from
   `extension.weights`. Developers as in `configs/extension.yaml` (Alibaba 3 models, Google 3, Meta 1,
   Mistral AI 1, Microsoft 1).
2. Compute the four variances above. No resampling, so no seed.
3. Check: √V_D must equal the registered developers-as-units standard error to 1e-9, and θ̂ must equal
   `ext.e1.est`.
4. If a core model is missing at the deadline, G and the weights follow the models present, as Addendum 6 §6
   prescribes for E1; the missing model is named.
5. Fixed sentences: "Treating both items and developers as sampled, the strict excess was X (95% interval
   a to b; 4 degrees of freedom)." "With these 242 items, further models could not bring the standard error
   below S."
6. Not applied to the three main models (three developers give 2 degrees of freedom). A pooled twelve-model
   version would be exploratory under Addendum 6 §5.8 and is not proposed.

Registry keys: `ext.tw.est`, `ext.tw.ci`, `ext.tw.se_items`, `ext.tw.se_developers`, `ext.tw.se_cells`,
`ext.tw.se`, `ext.tw.floor_se`, `ext.tw.floor_mde`, `ext.tw.g_needed`.

### Data

The graded extension frame (`net_s`, `model`, `conflict_family`, `atom_id`). No new model run.

### Assumptions

- Developers are treated as a sample from a population of developers, and families as a sample of conflicts.
  Neither was sampled: the author chose the models, and the items come from 23 guidelines. The interval says
  what such sampling would imply; it is descriptive.
- With five developers the variance between them is poorly estimated. The t reference with 4 degrees of
  freedom is the convention the registration already uses for developers; multiway cluster variances are not
  reliable with so few clusters, which is stated.
- Guideline-level dependence is ignored here (families are the item unit, as in E1).

### How it could come out against the paper

- A two-way interval that includes zero while E1 is supported: the excess is shown for these nine models, not
  for models like them. From the planning values of Addendum 6 (item standard error 0.021; standard deviation
  between models 0.075) my arithmetic gives a half-width of about 0.10 to 0.11, so this is the likely outcome
  and should be said in advance.
- A floor above 0.021, or a detectable excess at the floor above 0.06, would mean that the extension could not
  have settled the question however many models were run.
- In the other direction, a two-way interval above zero would support a wider claim than the paper makes. The
  E1 sentence would still not change.

### Forking risk

Very low. One estimand, one formula, no tuning constant except 0.06, which Addendum 6 already contains.

### Timing, effort, place

- Timing: pre-specify for the extension.
- Effort: about 7 hours.
- Place. Short version: inside the existing Table 4 row "E1, developers as units" (two numbers) and one
  sentence in the Limitations in exchange for the current sentence on replication across models. Long version:
  Appendix 6, 120 words.

### What it does not fix

It measures the limit of the extension; it does not lift it. New items would. F1, M2 and M3 are untouched.

---

## 5. What suits a new addendum fixed before the extension is graded

All three, as secondary analyses with no decision, in new hashed files, run after the registered E1–E4 run:

1. INF-2 Part A, completed and written into the addendum itself (it needs no answer).
2. INF-2 Part B with its fixed sentence.
3. INF-1 steps 4 to 11 on the E1 rows.
4. INF-2 Part C on the E1 rows.
5. INF-3.

The addendum must say that these rules were written with the main-study results known, that they change
nothing in E1–E4 or their fixed sentences, and that for the three main models the same analyses are post hoc.
Filing on OSF is the author's action and must precede grading (deadline for completeness: 10 January 2027).

## 6. Considered and not recommended

| Idea | Why not |
| --- | --- |
| Several code-drawn decoys per item at the foreign value's distance, averaged, with a decoy-against-decoy null | Not constructible on stored answers: in 155 of 157 numeric items the tolerance leaves room for one distinguishable decoy in the registered band (section 1.2). Decoys at other distances repeat the registered perturbation baseline. |
| Specification curve with a joint permutation test | The strict and registered estimates are bounds of one quantity, not interchangeable specifications, and should not be pooled into a median. The joint test needs a "forced null" by sign flipping, which is invalid here when k exceeds 1. For the main study nearly every cell is already known, so the list of specifications could not be chosen blind. Table 4 and Figure 2B already show the fixed analyses. |
| Probabilistic bias analysis beside the tipping point | If false conflicts are drawn at random among the items, removing them leaves the expected Δ unchanged and only widens the interval, so the output would look reassuring by construction. The parameter that matters is how much likelier false conflicts are among items with foreign matches, and no independent data exist for it. The priors would come from AI audits that agreed poorly on population match (κ = 0.07). Acceptable only as a curve of the worst-case and random-removal Δ against the number of false conflicts, without probabilities; that is a figure for B.20, not a new method. |
| Exact test with blocks closed under both family and guideline | 15 blocks, one with 105 of 242 atoms (section 1.5): almost no power. |
| Mixed model with crossed random effects for items and models | Few events per model, many modelling choices, convergence risk, and the registered analyses are design-based. INF-3 gives the same decomposition by moments with no choice to make. |
| Correcting Δ with prediction-powered inference | Needs labels checked by a person; none exist (D107). With AI reference labels it has the same limit as the current correction. |
| Re-weighting to replace the k-weight | Any new weight is a new estimand chosen after the results. The registered unscaled version, the one-foreign-value subset and Part C already bracket it. |

## 7. Statistician's notes for the workflow

- **Result table:** none. Nothing was estimated, by rule 3 of this workflow. Keys to be created are listed per
  proposal; none exists yet in `results/numbers.json` (prefixes `idr`, `cp`, `size.e1`, `ext.idr`, `ext.cp`,
  `ext.c`, `ext.tw` are free).
- **Registered analyses still to run first** (inventory A.9): B.7 index-target and single-valued decoy count,
  B.8 family-weighted Δ, B.15 components of the interval rule. They bear on M2b and M7 and are completions of
  the registration, not proposals.
- **Assumption warnings.**
  1. The registered H1 rule, and therefore E1, over-rejects when items have several foreign values (0.037) and
     more so under guideline-level dependence (0.076). Any normal-theory interval built on the same sums
     inherits this, including the interval of INF-1 step 6.
  2. One guideline holds 20% of the H1 atoms and nine families cross guidelines. No choice of cluster removes
     both dependencies.
  3. Every label is the rule-based grader's, checked only against AI reference labels.
  4. All three proposals take the conflicts as true. Up to 70 of 242 could be false by the project's own bound.
  5. Main-study analyses designed now are post hoc. The author knows the main results, and so do I for the
     registry values listed in section 0.

## 8. References checked today

Existence, title, authors and year were confirmed through the Crossref REST API or the arXiv API on
23 December 2026 with a generic client name. None is in `manuscript/references.yaml` except the 2008 paper.
What each paper is used for comes from my prior knowledge and must be checked against the text.

| Reference | Id | Used for |
| --- | --- | --- |
| Horowitz, Manski. Identification and robustness with contaminated and corrupted data. Econometrica 1995;63(2):281 | 10.2307/2951627 | Worst-case bounds when some observations are of unknown type (INF-1) |
| Horowitz, Manski. Nonparametric analysis of randomized experiments with missing covariate and outcome data. J Am Stat Assoc 2000;95(449):77-84 | 10.1080/01621459.2000.10473902 | Same |
| Imbens, Manski. Confidence intervals for partially identified parameters. Econometrica 2004;72(6):1845-1857 | 10.1111/j.1468-0262.2004.00555.x | Interval of INF-1 step 6 |
| Stoye. More on confidence intervals for partially identified parameters. Econometrica 2009;77(4):1299-1315 | 10.3982/ECTA7347 (author field empty in Crossref) | Condition under which that interval is valid; check the lemma before citing |
| Kreider, Pepper. Disability and employment. J Am Stat Assoc 2007;102(478):432-441 | 10.1198/016214506000000997 | Bounds as a function of an assumed share |
| Masten, Poirier. Inference on breakdown frontiers. Quant Econ 2020;11(1):41-111 | 10.3982/QE1288 | Breakdown share |
| Kline, Santos. Sensitivity to missing data assumptions. Quant Econ 2013;4(2):231-267 | 10.3982/QE176 | Same |
| Rosenbaum. Observational Studies, 2nd ed. Springer 2002 | 10.1007/978-1-4757-3692-2 | Randomization inference for pairs |
| Canay, Romano, Shaikh. Randomization tests under an approximate symmetry assumption. Econometrica 2017;85(3):1013-1030 | 10.3982/ECTA13081 | Sign-flip tests with few clusters |
| Hemerik, Goeman. Exact testing with random permutations. TEST 27(4):811-825 (Crossref date 2017) | 10.1007/s11749-017-0571-1 | Exactness of sign-flip tests |
| Cameron, Gelbach, Miller. Bootstrap-based improvements for inference with clustered errors. Rev Econ Stat 2008;90(3):414-427 | 10.1162/rest.90.3.414 (cited: `cameron2008wildcluster`) | The registered wild cluster test |
| MacKinnon, Nielsen, Webb. Cluster-robust inference: a guide to empirical practice. J Econom 2023;232(2):272-299 | 10.1016/j.jeconom.2022.04.001 | Few and unequal clusters |
| Cameron, Gelbach, Miller. Robust inference with multiway clustering. J Bus Econ Stat 2011;29(2):238-249 | 10.1198/jbes.2010.07136 | Two-way variance of INF-3 |
| Owen. The pigeonhole bootstrap. Ann Appl Stat 2007;1(2):386-411 | 10.1214/07-AOAS122 | Crossed random effects |
| Menzel. Bootstrap with cluster-dependence in two or more dimensions. Econometrica 2021;89(5):2143-2188 | 10.3982/ECTA15383 | Same |
| Brennan. Generalizability Theory. Springer 2001 | 10.1007/978-1-4757-3456-0 | Projection to more models |
| Miller. Adding error bars to evals: a statistical approach to language model evaluations. 2024 | arXiv 2411.00640 | Clustered errors in model evaluation |
