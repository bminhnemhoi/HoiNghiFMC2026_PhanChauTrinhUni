# Method upgrades from the measurement-validity lens (designer 3 of 3, 23 December 2026)

Question for this lens: what does the single frozen decoy measure, what does it not measure, and what can the
stored answers still tell us about label error and false conflicts?

Status of everything proposed here: POST HOC and exploratory for the three main-study models. An analysis whose
code, panel file and strata are hashed and filed as a new addendum before `scripts/analysis/extension.py` grades
the extension answers would count as pre-specified for the extension models (secondary, no decision). Filing on
OSF is an author action.

## 0. What I read, what I ran, what I did not do

- Read: `inventory.md`, `methods_lit.md`, the blind review (F1, M1 to M10), Addendum 6, prereg §5.6, and the code that
  a rescoring must reuse (`src/vnsoc/match/decoys.py`, `match/atom_flags.py`, the matching part of `grade.py`,
  `grade_dr9.py`, `analysis/confirmatory.py` H1 and B.20, `sensitivity_m2.py`, `atom_rules.py`, `analysis_sets.py`,
  `addendum5.py` A5.3, `extension.py`, the docstring of `label_audit.py`). Registry keys already reported
  (`h1.*`, `b20.*`, `strict4.*`, `decoy.*`, `qcab.*`, `label_audit.*`) were read from `results/numbers.json`.
- Ran: read-only feasibility scripts kept outside the repository. They read the frozen atoms, the set flag `in_h1`,
  and audit files under `review/adjudication/` and `review/qc/`. They read no label, no parsed answer and no raw
  output. Every count in section 1 is a property of the items or of the audits, not of model answers.
- Did not: compute any statistic on model outputs; open `data/runs/extension/`; read `.env`; change any file other
  than this one. `docs/LOG.md` shows as modified by a session hook, not by me.
- References: each one cited below was returned today by the Crossref or arXiv API (generic client name) with
  matching title, authors and year. Descriptions of what a paper does come from my prior knowledge unless the
  sibling report `methods_lit.md` marks them "abs".

## 1. Five facts from the atoms and the audit files that shape the designs

None of these uses a model answer. Counts are for the 242 atoms of the H1 set. They come from prototype code and
must be recomputed by the registered driver before they enter a manuscript (numbers go through `vnsoc.numbers.put`).

**Fact 1. At matched distance and roundness the code-made decoy is essentially unique.** Of the 157 numeric or
blood-pressure atoms, the arithmetic mirror of the nearest foreign value coincides with the registered decoy in 130.
The next lattice points sit at twice the foreign distance (opposite side: admissible in 127 atoms; foreign side: 101;
both: 81). Nearer values cannot exist, because the tolerance is half the smallest gap and `check_decoy` keeps a decoy
at least two tolerances from every recorded value. So the reviewer's request "several eligible decoys per item"
(M2b) cannot be met by averaging: every additional numeric decoy is farther away or less round, and averaging such
values would lower the chance baseline and favor the paper. The 82 drug atoms have no code-made alternative at all.

**Fact 2. Half of the registered decoys are values that the foreign record holds for another recommendation.**
Using the A5.3 index (`addendum5.other_record_index`: recorded foreign or superseded values of other atoms with the
same value kind, unit and slot type, matched within the answered atom's frozen tolerance), and ignoring atoms of the
same conflict family:

| | nearest conflicting foreign value | registered decoy |
| --- | --- | --- |
| recorded for another recommendation, all 242 | 196 (81%) | 119 (49%) |
| numeric and blood pressure, 157 | 132 | 107 |
| drugs, 82 | 63 | 12 |
| equals an MoH value of the same parameter elsewhere (scope `param`) | 67 nearest, 78 any | 12 |

Cross-table (foreign, decoy): both recorded elsewhere 108 atoms (80 families, 19 guidelines); neither 35; foreign only
88 (72 families, 18 guidelines); decoy only 11. By decoy origin: 60 of 107 arithmetic mirrors, 43 of 44 borrowed and
12 of 85 agent decoys are recorded elsewhere. Two consequences. (a) The text "an undocumented value" (short
abstract l.22; long l.407 "matches to undocumented values") is wrong for about half of the decoys, not only for the
44 borrowed ones. (b) M2(a) is testable on stored answers: 143 atoms are balanced on this property, 88 are not.

**Fact 3. The strict rule splits the H1 set 161 to 81.** 161 atoms (129 families, 20 guidelines) have no conflicting
foreign value and no decoy equal to an MoH value of the same parameter elsewhere; 81 atoms (69 families, 20
guidelines) have at least one (78 on the foreign side, 12 on the decoy side, 9 on both). In 59 of the 81, every
conflicting foreign value is flagged. Seven families have atoms in both parts. This is the partition that M4 asks
for ("Δ restricted to pairs eligible on both sides"), and it needs atoms only.

**Fact 4. A pre-run doubt score exists for every H1 atom.** `review/adjudication/A` and `B` hold the verdicts of two
blinded AI passes on all 1,042 conflict atoms, dated 14 October 2026, before the atom freeze and before any run. For
the H1 atoms: both passes "pass" 175 atoms (144 families, 21 guidelines); at least one "fail" or "unsure" 67 atoms
(58 families, 19 guidelines; one pass 49, both 18). On the criterion `foreign_population` alone: 181 and 61. All 242
were passed by the AI referee afterwards, so the final verdict is constant and useless as a covariate; the
pre-referee disagreement is not.

**Fact 5. The reported pairing precision of 0.900 is an all-pairs figure.** In the matching QC (100 attached pairs,
`review/qc/pairs_sample.csv` and `pairs_final.csv`), 66 pairs sat on concordant atoms (2 failed) and 34 on conflict
atoms (8 failed, all on the criterion "same question"). For conflict atoms the precision in that sample is 26/34 =
0.765 (exact 95% interval 0.588 to 0.893). The registered B.20 input uses 10/100 (upper limit 0.176). With the
conflict stratum the same formula gives an upper limit of 0.412 for pair error, a union bound of 0.525, and about
127 of 242 plausible false conflicts instead of 70.0, against a tipping point of 19. By doubt score, failures were
2 of 18 pairs where both passes had passed the atom and 6 of 16 where at least one had not. Caveats: small numbers;
a failed pair does not always make the conflict false (the atom may keep another valid conflicting record); the
B.20 input is registered and stays as it is. One item for the author to check: atom `A-1019_2025-111` (in the H1
set) still carries record `F-resp_infection-183`, which the QC referee failed as a different question, with a
conflicting value, and it is not in `errata_atoms_v2.csv`. I did not verify whether the atom was edited afterwards.

## 2. Prerequisite, not a proposal

The inventory (A.9) lists registered analyses with no report. Three bear on this lens and should be run exactly as
registered and declared in Appendix 8 before any new analysis is shown: B.7 second variant (index-target Δ: the
answer matches the nearest conflicting foreign value, against the unscaled decoy flag), B.7 third variant
(single-valued decoy answers only) and B.8 (family-weighted Δ). B.9 (answer-line responses only; without
`unit_assumed`) and B.18 (exact-match grading) are the registered answers to "do the labels depend on parsing".
MEA-1 reuses the index-target outcome of B.7 as its target indicator.

## 3. Conventions shared by the three proposals

- Frames. Main study: `data/processed/analysis_main_dr9/frame.parquet`, grader 1.4.0, greedy short answers
  (`temperature` 0, `sample_idx` 0, `format` short), three open models pooled; the two Claude models separately,
  never pooled. Extension: the frame built by the registered `extension.grade`, nine core models, developer-balanced
  weights (`extension.weights`, `extension.balanced`).
- Cells. Primary: A1 Vietnamese. Secondary: A0 Vietnamese and A1 English. Extension: also MD; the PC cell is excluded
  because its cue names the foreign guideline.
- Rescoring path. Parsed values come from the stored column `parsed` through `build_frame.value_from_repr`. A hit on
  any value u is `grade.classify_value(val, dict(atom, decoy=[u]), fz.synonyms, fz.combos)["decoy"]` for any parsed
  value, which is the registered decoy rule applied to u. `atom["tolerance"]` is never recomputed. Grader 1.4.0
  differs from 1.3.5 only in how the answer span is found, so this path is the same for both.
- Resampling unit: the conflict family (`confirmatory.cluster_key(by="family")`, 191 in the H1 set), B = 10,000,
  seed 20261001, registered conservative rule of `confirmatory.cluster_interval` for every ratio of cluster sums. The
  same estimate with guideline clusters (23) is printed beside it. New random draws use seed 20261223.
- Reporting. Estimate with 95% interval, no P value, fixed sentences chosen by the interval only (Addendum 5 rules).
  No result enters the long abstract, the title, the list of four analyses of Addendum 4 §16 or any decision.
- Code. New files only (`src/vnsoc/analysis/placebo_panel.py`, `conflict_doubt.py`, `strict_partition.py`, drivers
  under `scripts/analysis/`, `configs/placebo_panel.yaml`, tests). Hash-registered files are imported, never edited.
  Every list built from atoms (panel, strata) is written to `data/interim/` with its SHA-256 before any outcome is
  read, and the outcome driver refuses to run if a hash differs.

---

## MEA-1. A panel of code-built negative-control values, balanced on measured familiarity, with a conditional choice model

**Concern answered.** M2(a) roundness, direction and familiarity; M2(b) one decoy per item and k-weighting; M2(d)
decoys that are real foreign values; part of M6 (a familiar number explains recurrence). It also corrects the
"undocumented value" wording (round-2 note).

**Idea.** The decoy is a negative control: it should share every reason for being answered except being the foreign
value of this recommendation (Lipsitch et al 2010). Fact 2 shows one such reason is unbalanced and measurable: being
a value recorded for another recommendation. Instead of drawing more decoys of the same kind, give every candidate
value of an item the same measured properties and compare the foreign value with placebo values that share them.
This is target-decoy competition (Elias and Gygi 2007) with the entrapment logic of Wen et al 2025: the comparator is
itself put to a test it can fail.

**Estimands.**
1. Δ_bal: the index-target excess mean(T − D) on the atoms where the nearest foreign value and the registered decoy
   have the same "recorded elsewhere" status (143 atoms; the 108 where both are recorded elsewhere are shown apart).
   T = 1 if the answer is label 4 and a parsed value matches the nearest conflicting foreign value; D = stored
   `decoy_match`. Beside it: the same on the 88 atoms where only the foreign value is recorded elsewhere, and the
   difference between the two strata.
2. Δ_X (drug, category and schedule atoms): mean(T − X̄), where X̄ is the mean hit on up to three regimens that the
   foreign record gives for another recommendation of the same disease and slot type (73 of 82 drug atoms have one).
3. OR_T = exp(γ): among single-valued non-concordant answers that land on any cell of the item's panel, the odds of
   landing on the recommendation's own foreign value relative to a placebo cell with the same distance, side,
   roundness, "recorded elsewhere" status and "MoH value elsewhere" status.
Descriptive: a balance table; the hit rate of placebo cells that are recorded elsewhere against those that are not
(the familiarity premium, measured on placebo values only); the hit rate by lattice position (distance decay and
side asymmetry on placebo values only).

**Algorithm.**
1. Panel, from frozen atoms only. For each H1 atom, in this order: (i) every conflicting foreign item
   (`atom_flags.conflicting_items`); (ii) the registered decoy; (iii) numeric and blood-pressure atoms: lattice
   values c_m = c_v + m(c_f − c_v) for m = −1, −2, +2, with the width of the foreign item, where (v, f) is the anchor
   pair of `atom_flags._anchor`; per component for blood pressure; geometric (c_v(c_f/c_v)^m) when
   `grade.log_scale(atom)`; no rounding; (iv) other kinds: class X, non-derived foreign items of other frozen atoms
   with the same value kind, slot type, unit and `disease` string (casefolded), in a permutation drawn by
   `numpy.random.default_rng(20261223)` over candidates sorted by (atom_id, record order), first three admissible;
   (v) class M, items of `atom_rules.moh_value_index(scope="param")` under the atom's own key that belong to other
   atoms, nearest in |log2 distance ratio| first for numeric kinds and seeded order otherwise, first three
   admissible. Admissible means: `decoys.check_decoy(dict(atom, decoy=[u]))` returns no problem; u is
   distinguishable from every cell already in the panel (gap ≥ 2 × the decoy-free tolerance for numeric kinds, gap
   > 0 otherwise); finite positive distance for numeric kinds; for drugs, the leaf set of u is neither a subset nor a
   superset of any recorded regimen of the atom. A parsed value can therefore hit at most one cell.
2. Cell covariates, by code, for targets and placebos alike: `doc` (recorded as a foreign or superseded value of
   another atom outside the atom's conflict family; A5.3 index and matching rule); `moh` (equals an MoH value of the
   same parameter elsewhere; `atom_rules.matches_moh_elsewhere`, scope `param`); `ld` = log2(distance from the MoH
   set / distance of the anchor foreign value), 0 for non-numeric kinds; `side` = +1 on the foreign side, −1 on the
   other, 0 for non-numeric kinds (projection of `atom_flags.answer_side`); `rnd` = 1 if `item_roundness(cell)` ≥
   `item_roundness(anchor foreign)`, 1 when undefined.
3. Freeze `data/interim/placebo_panel_v1.jsonl` and its SHA-256. Print the balance table (foreign value against
   registered decoy, by decoy origin: `rnd`, `side`, distance ratio, `doc`, `moh`). This step reads no answer.
4. Identity check. Rescoring the registered decoy through the new path must reproduce the stored `decoy_match`.
   Rows that differ are excluded and counted; if they exceed 1% of a cell's rows the run stops and reports.
5. Estimand 1: strata from `doc` of the anchor foreign value and of the registered decoy; y = T − D per answer;
   ratio of family sums; registered interval rule. The difference between strata uses joint family resampling and a
   BCa interval. The registered k-weighted Δ in the same strata is printed beside it.
6. Estimand 2: y = T − (1/K) Σ hit(X_u) on atoms with at least one class-X cell.
7. Estimand 3: units are answers with label 3, 4 or 5 and exactly one parsed value that hit a panel cell.
   Conditional logit over the cells of the item: η = γ·target + β1·doc + β2·moh + β3·ld + β4·side + β5·rnd.
   Maximum likelihood (own weighted likelihood, `scipy.optimize`, checked against
   `statsmodels` `ConditionalLogit` in the unweighted case). Interval: percentile over 2,000 family resamples with
   refitting, seed 20261223. Fitted only with at least 60 landing answers (10 per parameter); if it does not
   converge or a coefficient exceeds 10 in absolute value, the reduced model (target, doc, moh) is fitted and named;
   if that fails, nothing is reported for estimand 3 and this is stated.
8. One sensitivity analysis for estimands 1 and 2: answers with exactly one parsed value and label 3 to 5 only (the
   logic of registered B.7, third variant). One for estimand 3: numeric and blood-pressure atoms only.
9. Fixed sentences. Interval of Δ_bal above zero: "the excess over the decoy was also present where the decoy was as
   often a value recorded for another recommendation as the foreign value". Interval includes zero: "the excess was
   not shown once foreign value and decoy were balanced on this property". The same pattern for Δ_X and for OR_T
   against 1. No sentence uses "shows", "confirms" or "robust".

**Data.** `data/frozen/atoms_v1.jsonl`; frame columns `atom_id`, `model`, `condition`, `language`, `format`,
`temperature`, `sample_idx`, `label`, `decoy_match`, `parsed`, `conflict_family`, `guideline`, `k_foreign`. No new
model run. Extension: the same columns of the registered extension frame.

**Assumptions.** (a) "Recorded for another recommendation in this project's foreign record" is a proxy for
familiarity; the record recovered 38.9% of known foreign values, so some `doc` = 0 cells are documented in fact,
which biases β1 toward zero and γ upward. (b) Estimand 3 assumes independence of irrelevant alternatives and effects
linear in the logit; it is model-based and secondary. (c) Lattice values at twice the distance are less likely
answers; they enter only through `ld`, never as an average baseline. (d) Strata select atoms; their composition is
shown.

**What would count against the paper.** Δ_bal with an interval that includes zero while the unbalanced stratum
carries the excess; a familiarity premium among placebo cells as large as the registered Δ; OR_T with an interval
that includes 1. Each would say that the registered excess is not separable from "a number seen in guidelines".
The opposite results would say that the excess is tied to the recommendation. Both are reported.

**Forking risk and its limits.** Many choices exist (lattice positions, class sizes, covariate coding). They are
fixed above from the registered rule family (mirror and far mirror, `BAND`, `check_decoy`, scope `param`, the A5.3
index), not from answers. The panel is hashed before any answer is read. Three estimands, one sensitivity each, no
selection of a best one, no multiplicity adjustment (stated). The existing rows S1, S3 and decoy origin stay.

**What it does not fix.** Frequency in training text cannot be measured. Drug atoms have no lattice. No analysis of
this kind checks that a conflict is a real conflict (F1).

**Timing.** Both. The panel and strata depend on atoms only, so the same files serve the extension.

**Effort.** About 36 hours: panel builder and tests 10; rescoring and identity check 5; strata contrasts 5; choice
model and bootstrap 8; balance table, keys and Appendix table 5; addendum text 3.

**Where reported.** Long version: Methods, decoy paragraph, two sentences with the balance shares (about 60 words);
Results, "Other robustness", three sentences (about 90 words); Limitations l.407, two sentences rewritten at equal
length; Appendix 6, new §14 with a balance table and a results table (about 500 words); Appendix 8 §3 as post hoc.
Short version: supplement only; one word-neutral replacement of the sentence at l.58 ("Numeric decoys control roughly
for distance…") by the two shares of Fact 2.

**References (verified).** Lipsitch, Tchetgen Tchetgen, Cohen 2010, doi:10.1097/ede.0b013e3181d61eeb. Elias, Gygi
2007, doi:10.1038/nmeth1019. Keich, Tamura, Noble, J Proteome Res 18(2):585-593, doi:10.1021/acs.jproteome.8b00802.
Keich, Noble 2018, doi:10.1080/01621459.2017.1375931. Wen et al 2025, doi:10.1038/s41592-025-02719-x. Sofer et al
2016, doi:10.1214/16-sts558. Train, Discrete Choice Methods with Simulation, doi:10.1017/CBO9780511805271 (Crossref
gives year 2001; edition year to check). Razeghi et al 2022, arXiv:2202.07206. Ansari 2026, arXiv:2610.36178.

---

## MEA-2. False conflicts: Δ by pre-run audit doubt, and a probabilistic bias analysis with stratum-specific error

**Concern answered.** F1 as an interim answer only; m4 ("70.0 false conflicts"); the dependence between audit and
builder raised in M3, for the pairing step.

**Idea.** B.20 asks how many of the most favorable atoms must be false. It does not ask which atoms are likely to be
false. Fact 4 gives a covariate fixed before any run that marks the atoms two blinded AI passes did not both accept,
and Fact 5 says pair failures were more frequent there. So (a) estimate Δ separately where the auditors agreed and
where they did not, and (b) replace the single worst case by a distribution of Δ under the error rates the audits
measured, with one explicit parameter for errors that favor H1 (Fox, Lash, Greenland 2005; Lash et al 2014; the
parameter plays the role of Γ in Rosenbaum 1987).

**Estimands.**
1. Δ_G0, Δ_G1 and Δ_G1 − Δ_G0, where G0 = atoms that both pre-referee passes passed (175) and G1 = the others (67);
   registered k-weighted Δ and symmetric strict Δ.
2. The simulation distribution of Δ when each atom is a false conflict with a probability drawn from the audit
   counts, for Γ = 1, 2, 4, 8, where Γ multiplies the odds of being false for atoms that push Δ up.
3. Descriptive, from audit files only: pairing precision by conflict status and by doubt score; the B.20 comparison
   repeated with the conflict-stratum pair error, beside the registered one.

**Algorithm.**
1. Doubt score d = number of the two passes in `review/adjudication/A/*.csv` and `B/*.csv` whose `verdict` is not
   "pass". G0: d = 0; G1: d ≥ 1. All 242 H1 atoms must be found, otherwise stop. Write the strata file with its hash.
   One alternative stratifier is printed beside it: `foreign_population` not "pass" in either pass (61 atoms).
2. Estimand 1 with `confirmatory.h1_delta` on each stratum (family clusters, registered rule) and
   `sensitivity_m2._strict_frame` for the strict version; the difference by joint family resampling, BCa interval.
3. Estimand 3: cross-table of `pairs_final.csv` verdicts by `conflict_status` of `pairs_sample.csv` and by d; exact
   intervals; `atom_rules.false_conflict_bound` called a second time with the conflict-stratum counts.
4. Estimand 2. Prior set P0 (the registered inputs in probabilistic form): pair error q ~ Beta(10.5, 90.5) for every
   atom. Prior set P1 (stratum-specific): q_G0 ~ Beta(2.5, 16.5), q_G1 ~ Beta(6.5, 10.5), from 2/18 and 6/16.
   Extraction error e ~ Beta(5.5, 95.5) from 5/100 in both sets. Jeffreys priors throughout. In each of R = 10,000
   iterations per prior set and Γ (`default_rng([20261223, prior, Γ index])`): draw q and e; p_g = 1 − (1 − q_g)(1 −
   e); give atom i the odds o_g·Γ^{s_i}, where s_i = 1 if its B.20 contribution Σ_models(F − k·D) is positive and o_g
   is solved by bisection so that the mean probability in stratum g equals p_g; draw false-conflict indicators;
   remove those atoms (as B.20 does); draw one multinomial family resample; compute the registered Δ and the strict
   Δ. Report the median, the 2.5th and 97.5th percentiles and the share of iterations with Δ ≤ 0, and the smallest Γ
   of the grid at which the 2.5th percentile is at or below zero.
5. Fixed sentences. "Among the items that both blinded AI passes had accepted, Δ was …". If the interval of Δ_G0
   includes zero: "the excess was not shown on these items". For the simulation: "with pair and extraction error at
   the audited rates and unrelated to the answers, the simulation interval of Δ was …; it included zero from Γ = …".
   B.20 keeps its registered wording.

**Data.** `review/adjudication/A`, `B`; `review/qc/pairs_sample.csv`, `pairs_final.csv`, `extraction2_final.csv`
(counts already in the registry as `b20.*`); frame columns `label`, `decoy_match`, `k_foreign`, `parsed`, cluster
columns. No new model run.

**Assumptions.** The doubt score is a proxy made by AI; two AI passes can both pass a false conflict, and with κ =
0.07 on the population criterion their agreement is weak evidence. A failed pair is treated as a false atom, which
overstates error for atoms with another valid conflicting record. The Beta priors rest on 34 pairs. The analysis
propagates measured error, not error shared by builder and auditors (Wacholder et al 1993).

**What would count against the paper.** Δ_G0 with an interval that includes zero while Δ_G1 is larger; a simulation
interval that includes zero already at Γ = 1 under P1. Either says the registered Δ may rest on doubtful pairs. A
positive Δ_G0 and an interval above zero up to Γ = 4 would say the opposite. Fact 5 already goes against the paper
and has to be reported whatever the outcome analysis gives.

**Forking risk and its limits.** One stratifier fixed in advance, one alternative shown beside it; two prior sets,
both fixed from counts on file; a four-point grid for Γ, all four shown; no tuning to outcomes because strata and
priors are written and hashed before the outcome step. The registered B.20 row is not replaced.

**What it does not fix.** F1. Only physicians reviewing the pairs can say which conflicts are real. This analysis
says how far the estimate depends on the pairs that the project's own audits doubted.

**Timing.** Both. Strata and priors are properties of the 242 atoms; for the extension the same steps apply to the
developer-balanced strict Δ of E1 as a secondary analysis.

**Effort.** About 20 hours: strata and audit cross-tables 4; stratified Δ 3; simulation and tests 9; keys, table,
text 4.

**Where reported.** Long version: Results l.296, two sentences after the B.20 sentence (about 70 words);
Limitations l.405, the conflict-stratum precision beside 0.900 (about 30 words; the abstract figure is frozen and
stays); Appendix 6 §14, one table; Appendix 3 or 5, the audit cross-table; Appendix 8 §3. Short version: l.117
could carry the conflict-stratum precision only if about 12 words are freed; otherwise supplement.

**References (verified).** Fox, Lash, Greenland 2005, doi:10.1093/ije/dyi184. Lash et al 2014,
doi:10.1093/ije/dyu149. Greenland 2005, doi:10.1111/j.1467-985x.2004.00349.x. Rosenbaum 1987,
doi:10.1093/biomet/74.1.13. VanderWeele, Ding 2017, doi:10.7326/m16-2607. Wacholder, Armstrong, Hartge 1993,
doi:10.1093/oxfordjournals.aje.a116627.

---

## MEA-3. The strict rule as a partition: Δ where neither side is ambiguous, and where one is

**Concern answered.** M4 ("report … Δ restricted to pairs eligible on both sides"; "strict Δ is closer to a lower
bound"), and the sentence of the abstract "the evidence depends on that analysis choice".

**Idea.** The symmetric strict analysis keeps all 726 answers in the denominator and sets withdrawn matches to zero.
The reported counts show its effect is one-sided: 60 foreign matches withdrawn, 2 decoy matches. Fact 3 gives a
partition known before any run. On the 161 "eligible" atoms the strict rule withdraws nothing except tolerance-edge
cases, so the registered and the strict Δ nearly coincide there and neither is a bound. On the 81 "ambiguous" atoms
the two differ by construction. Reporting Δ in each part says where the registered excess comes from.

**Estimands.** Δ_E and Δ_A (registered and symmetric strict), with π_f, π_d, the answers withdrawn on each side in
each part, and Δ_A − Δ_E. Identity shown: the answer-weighted mean of Δ_E and Δ_A equals the overall Δ. Descriptive:
on flagged atoms with a class-M cell of the MEA-1 panel (19 atoms in my prototype), the hit rate of the foreign value
that is also an MoH value elsewhere against MoH-elsewhere values that no foreign record gives.

**Algorithm.**
1. Index `atom_rules.moh_value_index(fz.atoms.values(), scope="param", drugs=fz.synonyms, combos=fz.combos)`.
   Atom is E if `foreign_matches_moh_elsewhere(atom, idx)` is empty and `analysis_sets._decoy_hit(atom, idx)` is
   false; otherwise A. Write the partition with its hash and a composition table (value kind, slot type, guideline,
   decoy origin, k = 1), which reads no answer.
2. `confirmatory.h1_delta` and the symmetric strict frame of `sensitivity_m2` on each part; family clusters,
   registered rule; guideline clusters beside. Difference by joint family resampling (seven families span both
   parts), BCa interval.
3. Class-M contrast: counts only; an interval only if at least 30 atoms contribute.
4. Fixed sentences. Interval of Δ_E above zero: "on items where neither value coincides with an MoH value used
   elsewhere, foreign values were matched more often than decoys". Interval includes zero: "the excess over the decoy
   was not shown on items free of this ambiguity". The ladder figure and the four analyses of Addendum 4 §16 are
   unchanged.

**Data.** Frozen atoms; frame columns as for H1. No new model run.

**Assumptions.** The partition selects atoms, and E atoms may differ from A atoms in topic and value kind (the
composition table shows it). Scope `param` is the registered primary scope; the wider scopes are not used.

**What would count against the paper.** Δ_E with an interval that includes zero: the registered excess would then
rest on the atoms where a foreign match cannot be told from an MoH value of another context. A positive Δ_E would
say the strict result near zero reflects dilution by those atoms.

**Forking risk and its limits.** One partition, one scope, both parts always reported, no choice of a preferred part.

**What it does not fix.** On the 81 ambiguous atoms no analysis of the answer can decide whether the model gave a
foreign value or an MoH value from elsewhere. It does not address F1.

**Timing.** Both. For the extension: E1 on the E atoms and the registered Δ on the A atoms, developer-balanced, as
secondary analyses beside Addendum 6 §5 item 2.

**Effort.** About 8 hours.

**Where reported.** Long version: Results l.294, two sentences (about 60 words); Appendix 6 §14, one table; short
version: one clause at l.142 only if about 20 words are freed, else supplement; a row beside E1 in the extension
table.

**References (verified).** Lipsitch et al 2010 (as above) for the class-M contrast. Kreider, Pepper 2007,
doi:10.1198/016214506000000997, if the text describes the strict estimate as a bound.

---

## 4. Suited to an addendum fixed before the extension is graded

| Item | Fixed from | Applies to the extension as |
| --- | --- | --- |
| MEA-1 panel file, strata by `doc`, estimands 1 to 3 | atoms only | secondary, A1 Vietnamese, developer-balanced; A0, MD and English beside |
| MEA-2 doubt strata, prior sets, Γ grid | atoms and audit files | secondary on the strict Δ of E1 |
| MEA-3 partition E and A | atoms only | E1 on E atoms; registered Δ on A atoms |
| B.7 second and third variant, B.8 | registered text | the same variants of E1, as further secondaries |

The addendum would list the new code files and data files with their SHA-256, the fixed sentences, and the statement
that the rules were written after the main-study results were known. It adds no decision and does not touch E1 to E4.
The author has to file it on OSF before the extension answers are graded and before 10 January 2027.

## 5. Considered and not recommended

1. **Averaging many code-drawn decoys at relaxed distance or roundness.** Fact 1: the matched candidate is unique;
   farther or less round values lower the baseline and favor the paper.
2. **Decoy-against-decoy "empirical null" from exchangeable draws.** Its mean is zero by construction; it measures
   draw noise and cannot fail. MEA-1 uses contrasts between classes of placebo values instead.
3. **Counting how often a value appears in the running text of the MoH corpus.** No code exists, tokenization and
   unit choices are many, and frequency in training text stays unmeasured. The two atom-level indexes are used.
4. **A new correction for label error without a person.** A latent-class model on the two AI passes needs their
   errors to be independent of the grader's, which is the point in doubt; re-labeling by another model adds a third
   dependent reader; restating the correction as prediction-powered inference renames the same estimator. The
   reported tipping point (the predictive value of label 4 would have to fall to 0.495 against an audited 0.903)
   already says what a shared-error bound would say. Run B.9 and B.18 as registered; only a person closes M3.
5. **Short-answer against multiple-choice agreement as a validity check of labels.** Format effects cannot be told
   from label error, the extension has no multiple-choice arm, and A5.7 already covers the idea across languages.
6. **A difference-in-differences on the lattice as a headline estimate.** Hits at twice the distance are sparse and
   the answer depends on the scale (Sofer et al 2016); the lattice profile stays descriptive.
7. **Likelihood ranking of MoH, foreign and decoy values, or a passage with a planted decoy.** Both need new runs.
8. **Any change of a registered decoy, tolerance or status, or adding an analysis to the four of Addendum 4 §16.**
   Forbidden by the registration.

## 6. Limits of this design step

- Counts in section 1 come from prototype scripts, not from tested project code. The registered driver must
  reproduce them; small differences are possible where insertion order matters (class M).
- I did not read every appendix table, so a result I call unreported may exist in a table I did not open; the
  inventory has the same limit.
- The item about atom `A-1019_2025-111` is a pointer for the author, not a verified error.
- No physician took part in the study, and nothing here should be worded as if one had.
