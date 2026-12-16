# Review round 2 of the short manuscript (frozen copy)

**This is an AI check, not a human review.** It was made by a Claude agent on 16 December 2026, on `frozen/source.md`, `frozen/rendered.md` and the three figures. The agent belongs to the model family that built the data, so its errors may be correlated with the errors it looks for. The earlier reports (`blind_review.md`, `fact_check.md`, `citations.md`) were not opened.

**Counts:** 1 critical, 9 major, 10 minor findings. Every registry number I could recompute agrees with the text; the findings concern wording, omitted registered results and method descriptions.

**Length.** By the rule of `scripts/build_jamia.py` the rendered frozen copy has 3,948 body and 249 abstract words. With the critical and major replacements the body is about 4,008 words; with every replacement about 4,059; with every replacement and the five cuts under 'Cuts' (needed to stay within 4,000) about 3,994. The abstract stays at 249. Table rows and captions are not counted.

Every old string occurs exactly once in `source.md` (checked by code), the replacements do not overlap, and every registry key in them exists.

## 1. [critical] The abstract omits the two grader measures that a registered rule requires it to state

**Location:** Abstract, Results. **Change in words:** +0.

**Evidence:** Addendum 4 §7: if the lower 95% limit of the PPV of the foreign label on the H1 set, or of the decoy-flag sensitivity, is below 0.85, the corrected H1 estimate goes into the main table *and the abstract states the PPV and the sensitivity*. `label_audit.ppv4_h1_ci` = 0.817–0.957, so the rule is triggered (`results.json` label_audit.rule.ppv_condition = true). DECISIONS D91 records this consequence, and the long manuscript's abstract complies. The other edits pay for the added words.

Old:
```text
Two hypotheses were not supported (inconclusive): more US values in English than Vietnamese (
```
New:
```text
Positive predictive value of foreign labels was {{label_audit.ppv4_h1|en}}; decoy-flag sensitivity, {{label_audit.sens_decoy_h1|en}}. Two hypotheses were unsupported (inconclusive): more US values in English (
```

Old:
```text
answers despite the exact passage (highest model:
```
New:
```text
answers with the exact passage (highest:
```

Old:
```text
Language models may give foreign guideline values even when asked to follow national guidance.
```
New:
```text
Language models told to follow national guidance may give foreign values.
```

Old:
```text
with no cue, the MoH named, retrieved passages or the exact passage.
```
New:
```text
with no cue, the MoH named, retrieval or the exact passage.
```

Old:
```text
are counted, and errors in the reference data could overturn it.
```
New:
```text
are counted, and reference-data errors could overturn it.
```

## 2. [major] The type of extraction error is stated for the wrong sample

**Location:** Results, Items and data quality. **Change in words:** +4.

**Evidence:** `review/qc/extraction2_final.csv` joined to the strata: in the 100 conflict items, 5 failed, 4 on the value and 1 on the population. The population errors belong to the random stratum (12 failed, 11 on the population). The random stratum's precision, 0.880 (0.800–0.936), is the weakest audit figure and is not reported, although Addendum 2 §3.4 promises both measurements by stratum.

Old:
```text
for conflict items, most errors concerning the scope of the population.
```
New:
```text
for conflict items and {{qc.extraction2_random_p|en}} ({{qc.extraction2_random_lo|en}}–{{qc.extraction2_random_hi|en}}) for random items, where most errors concerned the population.
```

## 3. [major] H4: only the corrected estimate that clears the threshold of 2 is reported

**Location:** Results, Language and abstention. **Change in words:** +21.

**Evidence:** `results.json`: on the 269 audited answers with AI reference labels, the ratio is 2.23 (1.20–4.75; `label_audit.h4_rr_ref`), an analysis Addendum 4 §7 also requires. Vietnamese answers only (B.17): 2.91 (1.69–5.03). Abstentions counted as errors (B.25 and §5.1.5; Mantel–Haenszel): 1.75 (1.25–2.45). In all three the lower limit is below the registered ratio of 2. D93 says this limitation is stated in the text; this version does not state it. The H4 decision itself is correct.

Old:
```text
corrected for misclassification, the ratio was {{label_audit.h4_rr_corrected|en}} ({{label_audit.h4_rr_corrected_ci|en}}).
```
New:
```text
corrected for misclassification, the ratio was {{label_audit.h4_rr_corrected|en}} ({{label_audit.h4_rr_corrected_ci|en}}). The interval reached below two on the reference-labeled answers alone ({{label_audit.h4_rr_ref|en}}, {{label_audit.h4_rr_ref_ci|en}}), in Vietnamese alone, and when abstentions counted as errors.
```

## 4. [major] H3: the corrected estimate, which passes 5% for one model, is omitted

**Location:** Results, Answers by condition. **Change in words:** +9.

**Evidence:** Addendum 4 §7: corrected estimates are shown next to H1, H3 and H4. For Vistral-7B-Chat the corrected share is 0.056 (0.026–0.097), above the 0.05 margin, against 0.038 uncorrected (`label_audit.h3_corrected_vistral_7b`). The corrected shares of the other two models are lower (0.011 and 0.010). The reading (inconclusive) does not change.

Old:
```text
because one upper limit exceeds {{=0.05}}.
```
New:
```text
because one upper limit exceeds {{=0.05}}; corrected for misclassification, the Vistral-7B-Chat share was {{label_audit.h3_corrected_vistral_7b|en}} ({{label_audit.h3_corrected_vistral_7b_ci|en}}).
```

## 5. [major] The registered effect size of H1 and its reading against the smallest effect of interest are missing

**Location:** Results, Foreign values beyond the decoy; Table 3. **Change in words:** +13.

**Evidence:** Registration §5.3: H1 is expected to be supported, so the results are interpreted through π_f and the excess over chance E, read against 0.10; §1.1 lists an uninterpreted H1 'support' among the things not to be claimed. E = 0.119 (0.058–0.177) (`h1.excess`, recomputed); the lower limit is below 0.10 and the upper above it, so `h1.sesoi_text` = inconclusive. Neither E nor this reading appears anywhere in the text. The table row costs no body words.

Old:
```text
The registered rule therefore supported H1 (Table 3).
```
New:
```text
The registered rule therefore supported H1, but whether the excess reaches the registered smallest effect of interest is inconclusive (Table 3).
```

Old:
```text
| Companion: guideline-level clusters |
```
New:
```text
| H1 as excess over chance, (π_f − π_d)/(1 − π_d) | {{h1.n_responses|en}} | {{h1.excess|en}} | {{h1.excess_ci|en}} | — | inconclusive against the registered smallest effect of interest ({{=0.10}}) |
| Companion: guideline-level clusters |
```

## 6. [major] The decoy construction is described incompletely

**Location:** Methods, Foreign values, conflict items and decoys. **Change in words:** +2.

**Evidence:** Frozen `decoy_rule` of the 242 items: 113 mirrors (107 arithmetic, 3 geometric, 3 far), 44 *borrowed*, that is, a foreign value of another recommendation (registration §6.4 step 8), and 85 proposed by an agent. The 44 (18%) are not mentioned. 'About as far' also fails for 20 of the 157 numeric and blood-pressure decoys: the distance ratio lies outside 0.8–1.25 for 17 borrowed and 3 far mirrors (range 0.5–5.2). Drug decoys have no distance.

Old:
```text
For numbers, it lies about as far from the MoH value as the nearest conflicting foreign value; for {{decoy.h1_agent_n|en}} of the {{h1.n_atoms|en}} items analyzed, mostly drug choices, an AI agent proposed a plausible alternative.
```
New:
```text
Of the {{h1.n_atoms|en}} decoys analyzed, {{decoy.h1_rule_n|en}} mirror the nearest conflicting foreign value across the MoH value, {{decoy.h1_borrowed_n|en}} are foreign values borrowed from another recommendation, and {{decoy.h1_agent_n|en}}, mostly drug choices, were proposed by an AI agent.
```

Old:
```text
The decoy controls for distance, not for
```
New:
```text
Numeric decoys control roughly for distance, not for
```

## 7. [major] 'H1 withstood the registered checks on the decoys' is broader than the results

**Location:** Results, Foreign values beyond the decoy. **Change in words:** +3.

**Evidence:** S1 (0.133, 0.046–0.210), S2 (0.128, 0.027–0.219), S3 and B.11 hold. Addendum 4 §10.7 also registered H1 by decoy origin: mirrors 0.127 (0.029–0.213), agent-proposed 0.094 (0.021–0.172), borrowed 0.098 (−0.085 to 0.279) (`results.json` decoy_origin). The borrowed stratum is small (44 items), but its interval includes zero.

Old:
```text
H1 withstood the registered checks on the decoys, including the restriction to decoys at least as round as the foreign value.
```
New:
```text
H1 withstood the registered checks on decoy direction, construction and roundness; by decoy origin, only the interval for the {{decoy.h1_borrowed_n|en}} borrowed decoys included zero.
```

## 8. [major] The 'five comparators … only one certified any' sentence is inaccurate

**Location:** Results, Language and abstention. **Change in words:** -2.

**Evidence:** `results/main_dr9/rq3_comparators.json` and D96: two of the five (no abstention; agreement only) have no certification step and were already in the main results, so 'computed after the main analysis' is true of three only. A third, conformal risk control, met its own 0.10 target in all six model–language pairs while answering 44%–81% of questions, though it controls the joint loss and not the risk among answers given. A fourth, specialty groups, used groups assigned after grading. The true statement concerns single-group Learn-then-Test: certified for Sailor2-8B-Chat in Vietnamese only.

Old:
```text
, and of five registered comparators, computed after the main analysis, only one certified any, for one model and language (Supplementary Appendix S6).
```
New:
```text
; the registered single-group variant, computed later, did so for one model in one language only (all comparators: Supplementary Appendix S6).
```

## 9. [major] Table 3 lacks an analysis that was registered for the main table

**Location:** Table 3. **Change in words:** +0.

**Evidence:** Addendum 4 §10.1: H1 restricted to full population matches is 'reported in the main results table next to the main estimate (not only in the supplement)', with the audited share of partial pairs that compare another concept (8 of 60, §11.3). Result: 0.142 (0.054–0.225), 330 answers (`h1.fullpop_*`). Nothing in the text says that it was moved. The 8 of 60 has no registry key that I could find; add one before quoting it.

Old:
```text
| Sensitivity: without pilot items |
```
New:
```text
| Sensitivity: full population matches only | {{h1.fullpop_n|en}} | {{h1.fullpop_delta|en}} | {{h1.fullpop_delta_ci|en}} | — | agrees |
| Sensitivity: without pilot items |
```

## 10. [major] 'Before any study question was sent to a new model' is not literally true

**Location:** Methods, Design and registration; Extension study. **Change in words:** +10.

**Evidence:** Addendum 6, 'Earlier contact' and §2: before the deposit, Gemma 3 4B and Qwen3.5 4B each answered 48 format-check requests on 12 of the study's grader-validation items, and Llama-3.1-8B had answered trial and pilot questions. The addendum's own wording is 'any question of the analysis set'. The order itself is confirmed: OSF 15:09:13, public record 15:13:02, first request 15:13:15 (D99, D100).

Old:
```text
in the project repository, before any study question was sent to a new model.
```
New:
```text
in the project repository, before any question of the analysis set was sent to a new model (earlier format checks used other items).
```

Old:
```text
were fixed by checksum before the first study question was sent.
```
New:
```text
were fixed by checksum before the first of these questions was sent.
```

## 11. [minor] The H1 rule omits the wild cluster bootstrap, which the extension paragraph then names without explanation

**Location:** Methods, Statistical analysis. **Change in words:** +10.

**Evidence:** Registration §5.1.1: the P value is the largest of four, including the wild cluster bootstrap-t. The reported interval takes the lowest lower and the highest upper limit of the three methods (here 0.0514 from the expanded BCa and 0.1665 from the jackknife-t), so it is not 'the widest interval' of any one method.

Old:
```text
and the one-sided P value is at most {{design.alpha_one_sided|en}}; the widest interval is reported.
```
New:
```text
and the one-sided P value, the largest of these methods and a wild cluster bootstrap, is at most {{design.alpha_one_sided|en}}; the outermost limits are reported.
```

## 12. [minor] The conclusion reads as if absence of an excess had been shown

**Location:** Conclusion. **Change in words:** +5.

**Evidence:** Strict Δ = 0.030 (−0.022 to 0.079): not distinguishable from zero, not shown to be zero. The Discussion words it correctly.

Old:
```text
but not after values that the MoH uses elsewhere were withdrawn;
```
New:
```text
but an excess could not be shown after values that the MoH uses elsewhere were withdrawn;
```

## 13. [minor] The exploratory checks use the other grader version

**Location:** Results, Items and data quality. **Change in words:** +7.

**Evidence:** D91: positive control, perturbation baseline and recurrence analyses (`posctl.*`, `gtfeng.*`, `a5.*`) were computed on labels of the frozen grader 1.3.5, not on the corrected 1.4.0. I recomputed the recurrence results on 1.4.0 labels and they are identical (0.528 vs 0.266; 0.381 vs 0.146).

Old:
```text
It supplies the primary labels; decisions were the same with both versions.
```
New:
```text
It supplies the primary labels, but not those of the exploratory checks; decisions were the same with both versions.
```

## 14. [minor] Registered statements that belong next to H1 are only in the Limitations

**Location:** Table 3 caption (captions are not counted). **Change in words:** +0.

**Evidence:** Registration §3.1 item 7: the failed grader validation is reported 'prominently next to every confirmatory result' (accuracy 0.905, lower limit 0.848 against 0.85; the text gives only the conflict stratum, not the criterion that failed). Addendum 4 §8(i): the simulated size 0.037 is stated next to H1.

Old:
```text
**Table 3.** Registered results of the main study.
```
New:
```text
**Table 3.** Registered results of the main study. The grader failed its registered validation (accuracy {{gv.acc|en}}, lower limit {{gv.lo|en}}; required {{design.gv_lcl_min|en}}). The simulated type I error of the H1 rule was {{size.h1|en}} against a nominal {{design.alpha_one_sided|en}}.
```

## 15. [minor] 53 conflict items are excluded for a reason that is not given; the figure says "current"

**Location:** Figure 1 (box 4) and caption. **Change in words:** +0.

**Evidence:** 752 conflict items → 699 eligible (duplicates of another item, or a guideline that contradicts itself: 12 and 42 in Addendum 2 §2, one item carrying both flags) → 662 with a question → 622 after removing 40 validation items. All 752 come from current guidelines, so 'current' explains nothing. In `scripts/analysis/figures_jamia.py` line 40, replace `current, with a usable question,\nnot used to validate the grader` with `not duplicate or contradictory, usable\nquestion, not used to validate the grader`.

Old:
```text
(A) Number of items at each step.
```
New:
```text
(A) Number of items at each step; conflict items that repeat another item, or on which one guideline contradicts itself, were not asked.
```

## 16. [minor] The definition of a conflict item is not the registered one

**Location:** Methods, Foreign values, conflict items and decoys. **Change in words:** +7.

**Evidence:** Registration §6.2: any foreign value with a gap above 0 from the MoH set qualifies, and it must be distinguishable from superseded values and the decoy. The tolerance is half the smallest such gap, so 'beyond a tolerance' is always true and adds nothing; its real use is matching answers.

Old:
```text
outside the MoH value set, beyond a tolerance computed by code (half the smallest gap between the MoH value and any other recorded value).
```
New:
```text
outside the MoH value set and distinguishable from superseded values and the decoy. Answers match within a tolerance: half the smallest gap between the MoH value and any other recorded value.
```

## 17. [minor] H2's item set is not defined ('49 eligible items')

**Location:** Methods, Statistical analysis. **Change in words:** +7.

**Evidence:** Registration §4.3: US-unique items, where the US value is distinguishable from every other recorded value.

Old:
```text
H2 states that English questions yield more US values than Vietnamese ones;
```
New:
```text
H2 states that, on items with a distinct US value, English questions yield more US values than Vietnamese ones;
```

## 18. [minor] The exact-passage prompt does not name the MoH

**Location:** Methods, Main study. **Change in words:** +5.

**Evidence:** Registration §6.6: the A3 prompt is 'Excerpt from Decision 2760/QĐ-BYT (2023), section …'. Only the retrieval prompt contains 'Ministry of Health'.

Old:
```text
The last two also name the MoH.
```
New:
```text
Retrieval prompts also name the MoH; exact-passage prompts cite the decision number.
```

## 19. [minor] The patterns and the registered hypotheses are not the same, and a term is used before it is defined

**Location:** Methods, Extension study. **Change in words:** +8.

**Evidence:** E1 tests a strict Δ above zero, not that models differ; E4 tests model size, not concordance (Addendum 6 §§1, 4). 'Concordant' is defined only later, under Grading.

Old:
```text
Because these patterns came from the data, we registered them as hypotheses for models
```
New:
```text
Because these patterns came from the data, we registered hypotheses derived from them for models
```

Old:
```text
the MoH cue raised concordance little, and wrong answers of the more concordant models were more often foreign.
```
New:
```text
the MoH cue raised the share of MoH values little, and models with a higher share gave foreign values in more of their other answers.
```

## 20. [minor] The interval for Vistral-7B-Chat includes zero but prints as 0.000

**Location:** Results, Foreign values beyond the decoy. **Change in words:** +2.

**Evidence:** `h1m.vistral_7b.strict_delta_ci` = −0.0003 to 0.1164. In print it looks as if it stops at zero.

Old:
```text
({{h1m.vistral_7b.strict_delta_ci|en}}) for Vistral-7B-Chat and
```
New:
```text
({{h1m.vistral_7b.strict_delta_ci|en}}, including zero) for Vistral-7B-Chat and
```

## Cuts

Five cuts that pay for the additions. The first repeats 'most influential'; the second is advice that no result supports; the third repeats Table 2 and Figure 2; the fourth repeats the Background; the fifth is the least related of the cited comparisons. If the fifth is used, the reference drops out of the list unless it is cited in the supplement.

Old:
```text
This is a worst case, in which the false conflicts are the ones that favor H1 most.
```
New:
```text
This is a worst case.
```

Old:
```text
The cited page should be shown with the answer.
```
New:
```text
(delete)
```

Old:
```text
With the exact passage, {{ctx.a3_vi.moh|en}} of Vietnamese answers gave the MoH value.
```
New:
```text
(delete)
```

Old:
```text
The same problem was shown for US state policy [@feng2026rightnumber].
```
New:
```text
(delete)
```

Old:
```text
In US-centered and international versions of the same clinical cases, Gemini models scored higher on the US version even with the region stated [@bergamaschi2026scalable].
```
New:
```text
(delete)
```
## Notes without a replacement string

- **Abstract, "flagged 92.5%"**: of what is not said (it is 92.5% of answers with retrieval that state a value). Adding "of answers" brings the abstract to 251 words, so one more word pair must go.
- **Abstract, "a comparable undocumented value"**: for 44 items the decoy is documented, but for another recommendation. Finding 6 corrects this in the Methods.
- **Extension, Results and Table 4**: Addendum 6 §4–5 and general rule 4 of `interpretation_rules_addendum6.md` require the spread between models and the estimate with developers as units beside E1 (`ext.s.sd_models`, `ext.s.e1_between_developers`). The template has no slot for them. Add a Table 4 row now, before the results are seen.
- **Table 3**: the registration (§§5.1.2, 5.1.4) also places these in the main results table: S1 and S2, the attributable shares with intervals (0.266, 0.214–0.322; strict 0.149, 0.109–0.198; chance-corrected 0.159, 0.075–0.232), and H3 without pilot items and on knowable pairs. Either add rows, which cost no body words, or list the move to the supplement as a deviation in S8.
- **"Wrong answers"** is still used in the decoy paragraph, the exploratory checks and the Discussion, after the text says such answers are called non-concordant, "not wrong". The registration (§1.1) forbids "wrong" for labels 3–5.
- **Retrieval rates** (41.9% and 82.8%) are over all 1,409 questions per language, not the conflict items of that paragraph. On conflict items they are 42.9% and 82.8%, so nothing changes.
- **Data availability**: D99 records that the OSF project s9exr, cited for the addenda, was private (error 403 without login) on 16 December. The authors must open it before submission.

## Checked and found correct

Recomputed with my own code from `frame.parquet` and the frozen files:

- Flow: 15,625 items; 752 conflict items; 622 asked; 584 with an exact passage; H1 set 242 items, 191 families, 23 guidelines; 25 current guidelines; 2 asked conflict items with a superseded value; 120 validation items excluded.
- Table 2: all 16 shares and the denominators 1,866 and 1,752. Figure 2 labels agree with them.
- Paired differences 4.8, 2.0, 39.8 and 16.7 points. My percentile bootstrap intervals agree with the printed ones to within about 0.3 points.
- H1: π_f 0.186, π_d 0.076, Δ 0.110; 135 foreign and 42 decoy matches; my percentile interval 0.055–0.166 (registered rule 0.051–0.167).
- H2: 0.129 vs 0.150, 147 pairs, 49 items. H4: ratio 3.98, 6,984 answers, 92.5% flagged.
- Attributable share 0.266 and unattributed 0.734; control items 39.1%; 67.2% of Vietnamese non-concordant retrieval answers with the passage in the context (n = 1,013).
- Recurrence across languages (0.528 − 0.266 = 0.261) and across models (38.1% vs 14.6%); retrieval hit rates 41.9% and 82.8%.

Compared with stored results, not recomputed:

- Strict, errata, one-foreign-value, guideline-cluster, pilot, knowable, roundness and neighbor analyses; the ladder in Figure 3B; strict Δ by model and for the commercial arm; H3 shares and intervals; Holm P values; tipping point 19 against 70; label-audit measures; multiple-choice replication; perturbation baseline; positive control; power (0.594, 0.070) and size (0.037, 0.076); κ values 0.48 and 0.07; "decisions were the same with both versions" of the grader.

Methods, timing and wording rules:

- Registration on 8 October, before the corpus freeze on 15 October; Addenda 2–4 uploaded on 7 December, before the first main answers (8 December); Addendum 5 uploaded on 10 December, before unlocking on 13 December; Addendum 6 deposited on 16 December before the first request.
- H1's k-weighting, clusters, 10,000 draws; the four companions and their order; the strict rule applied to foreign and decoy matches; the H3 and H4 definitions; the resource rule that cut Llama and three conditions; E1–E4, the equal developer weights, the E2 margin chosen after the gains were seen, and E4 without the wild bootstrap.
- Registration §5.3 and Addendum 4 §16: the abstract does not say "H1 supported", names the dependence on the strict analysis, gives estimates and intervals for the unsupported hypotheses and calls them inconclusive; the attributable share always comes with its strict counterpart; "robust" is not claimed for H1; no commercial result is in the abstract; the title is the registered one. The exception is finding 1.
- Figures 1B, 2 and 3 agree with their captions and with the text.

## Could not check

- `data/runs/extension/` (blinded; not opened), so nothing about the extension's outputs.
- Claims about cited papers (checked separately, as instructed) and the current state of osf.io pages; filing times come from the stored OSF receipts in `state/gates/`.
- Whether individual MoH, foreign or decoy values are right against the source documents, and any clinical judgement. A physician has not reviewed them.
- The registered interval rule itself was not reimplemented; my intervals are simple percentile bootstraps for H1, the paired differences and H4.
- The content of the supplement as a whole; only the passages needed for a finding were opened.
