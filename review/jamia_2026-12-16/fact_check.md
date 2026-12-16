# Fact check of the JAMIA manuscript, claim by claim (16 December 2026)

- Frozen text checked: `review/jamia_2026-12-16/frozen/rendered.md`, SHA-256 `1fe7a37aed359bad3bb7eca75151bca40168b2b2979c136676b6f8bc92fa0214`; `source.md` `b3736bf643bdf2b3b1c495a67223cb50cb6c87c82930ed698a3bfeedcd09cb6f` (identical to `manuscript/jamia/main.md` at the time of the check).
- Checked by an AI auditor (Claude), not by a person. Nothing under `data/runs/extension/` was opened or listed. No project file was edited except this report.
- Data: `data/processed/analysis_main_dr9/frame.parquet` (grader 1.4.0), `data/processed/analysis_main/frame.parquet` (1.3.5, Addendum 5 checks), `data/frozen/*.jsonl`. Own code, except for two project functions: the strict-rule matching (`sensitivity_m2.label4_strict`, `decoy_strict`) and the registered interval (`confirmatory.h1_delta`).

**Verdict: NOT READY (KHÔNG ĐẠT).** Fatal findings: none. Every main-study number that was recomputed matches. The problems are in the sentences around the numbers: 12 major and 14 minor findings.

## 1. Recomputed values

| Key | Text | Recomputed | Match |
|---|---|---|---|
| h1.pi_f / pi_d / delta | 0.186 / 0.076 / 0.110 | 0.18595 / 0.07576 / 0.11019 (726 answers, 242 items, 191 families, 23 guidelines) | yes |
| h1.delta_ci, h1.p | 0.051–0.167, <0.001 | registered function 0.0514–0.1665, P 0.00033; own percentile bootstrap 0.054–0.165 | yes |
| h1.strict_sym_delta (CI) | 0.030 (−0.022–0.079) | 0.0303 (π_f 0.103, π_d 0.073); own bootstrap −0.018–0.078 | yes |
| h1.k1_delta, n | 0.117, 540 | 0.1167, 540 | yes |
| h1.as / as_strict / unattributed | 0.266 / 0.149 / 0.734 | 136/511 = 0.2661 / 0.1487 / 0.7339; foreign only 135/511 = 0.264 | yes |
| h1.tipping_point | 19 | 18 removed: lower limit 0.0016; 19 removed: −0.0028 | yes |
| rq1.a1_vi_* | 31.1 / 22.4 / 0.1 / 44.4% | 31.08 / 22.40 / 0.05 (1 answer) / 44.37% on **622** items | yes; denominator misnamed |
| rq1.a1_vi_control_correct_pct | 39.1% | 39.11% (127 items) | yes |
| rq2.l34_a0 / a1 / a2 / a3_pct | 20.5 / 22.5 / 8.7 / 2.3% | 20.47 / 22.45 / 8.68 (622 items) / 2.28% (584 items); A1 on the same 584 items 22.6% | yes |
| h2.rate_en / rate_vi | 0.129 / 0.150 | 19/147 = 0.1293 / 22/147 = 0.1497 | yes |
| h3.r_* | 0.014 / 0.017 / 0.038 | 0.0137 / 0.0171 / 0.0377 | yes |
| h4.disagree_share, rr_mh, n | 92.5%, 3.98, 6,984 | 92.51%, 3.979, 6,984 (523 in the agreement group) | yes |
| rq2.incontext_err_share_vi, retrieval_err_share_en | 67.2%, 71.9% | 0.6723 (n 1,013), 0.7186 (n 1,624), over **all 1,285 items**; conflict items only 66.0%, 75.2% | yes; denominator misplaced |
| a5.xmodel.pi1 / pi0 | 38.1 / 14.6% | 0.3806 / 0.1456 | yes |
| runs.cloud_hours | 19.6 | 19.636 from `state/modal_ledger.csv` | yes |

## 2. Claims

| Location | Claim | Verdict | Evidence |
|---|---|---|---|
| Abstract, Objective | "foreign or outdated ... We measured how often this happens" | imprecise | 2 of the 622 conflict items have a superseded value on record (M1) |
| Abstract, Methods | each of 242 items has "a similarly distant value that no recorded source gives" | imprecise | 85 of 242 decoys have no distance (82 drug, 2 category, 1 schedule); 12 of 242 equal an MoH value elsewhere (M3) |
| Abstract, Results | 0.110 and 0.030 with intervals | supported | section 1 |
| Abstract, Results | "foreign or superseded answers fell from 22.5% to 2.3%" | imprecise | true on 622 and 584 conflict items, not the 242 just named (M2); H1 set: 18.7% to 2.6% |
| Abstract, Results | "flagged 92.5% of answers, with 3.98 times the risk" | imprecise | only retrieval answers that state a value, 1,285 items, both languages (M2) |
| Abstract, Results | English did not yield more US values (inconclusive) | supported | 19 vs 22 of 147; power 0.070 |
| Abstract, Discussion | "not robust to plausible data errors" | imprecise | registered B.20 result, but a worst-case bound (M10) |
| Abstract, Conclusion | passage "removed most foreign values" | supported | 22.4% to 2.3% |
| Design | registered 8 October, before corpus freeze; pilot opened before | supported | registration §1.2, §1.3 |
| Design | "Addenda record every later change" | wrong | grader 1.4.0, post-hoc specialty groups, unrun 8-bit check are recorded elsewhere (M9) |
| Design | Addendum 4 filed before the first main request | supported | OSF 7 December 23:52; first main job 8 December 00:10 |
| Design | Addendum 6 deposited 16 December, in the repository | supported | `addendum_6_filed.json`, SHA-256 equals the file; commit c9fae92 on origin/main |
| Design | before any question was sent to a new model | not checkable | would need the extension outputs |
| Reference standard | 25 guidelines | supported | `manifest_v1.jsonl` |
| Reference standard | "obtained only from official sites" | imprecise | 1154/2024 came from a Google Drive link (m8) |
| Reference standard | two MoH documents differ: every value counts as concordant | wrong | applied within documents only; 29 cross-document errata (M11) |
| Values | "Each item was linked to dated values from named foreign systems" | wrong | 11,967 of 15,625 items have no counterpart (M11) |
| Values | "Each conflict item also carries one decoy" | wrong | 299 of 752 have one; 242 of 622 in the runs (M3) |
| Values | decoys frozen before any main run | supported | freeze 25 October; runs from 8 December |
| Extension | three patterns came from the data | supported | Addendum 6 §1; strict Δ 0.087, 0.058, −0.054 reproduced |
| Grading | failed its held-out criterion twice | supported | Addendum 3 §3: lower limits 0.712 and 0.848, below 0.85 |
| Statistics | H1 rule; four companions and their order; Holm on H2–H4 | supported | registration §5.1, §5.3; Addendum 4 §16; `results.json` rule_h1 |
| Statistics | exploratory checks fixed before any output was graded or opened | supported | 8 file hashes equal `registered_inputs.yaml` or the 10 December commit; unlock 13 December |
| Figure 1B | 2 years, page 116, over 12 years, 0, decoy 4 | supported | `atoms_v1.jsonl`, A-162_2024-p109-063 |
| Results | "Over all conflict items" after "752 were conflict items" | wrong | 622 items (M2) |
| Results | decisions the same with both grader versions | supported | `h1`–`h4` and `g135.h1`–`g135.h4` agree |
| Results, H1 | three companions agree, strict does not; 19 vs 70.0 | supported | section 1; 0.289 × 242 |
| Table 2 | all rows | supported | H3 row lacks the registered word "inconclusive" (M6) |
| Language, context | "Context mattered more than the cue" | supported | cue +2.0 points, passage −20.2 points |
| Language, context | "so H3 was not supported" | imprecise | Vistral's upper limit 0.059 is above 0.05 (M6) |
| Abstention | "the two models in which the certified layer could be built" | imprecise | true for Vietnamese; all three in English, none certified (m4) |
| Abstention | comparator certified 1 of 6, 38.9%, 60.0% | supported | `rq3_comparators.json`; first computed 16 December (m5) |
| Exploratory | named-guideline pairs: Δ 0.526, "often gave it" | supported | `posctl.h1r.a1_cued` 55.3% |
| Exploratory | 38.1% vs 14.6% across models | supported | but undocumented wrong values recur as strongly (M7) |
| Discussion 1 | "fewer than a third"; "no lower than without a cue" | supported | 31.1% (29.1–32.3% by model); paired A1 − A0 +0.020 (0.003–0.037) |
| Discussion 2, 3 | "removed most"; "could not be told apart from zero" | supported | in every model; strict interval includes zero |
| Discussion | checks without the decoy "point toward a real excess" | imprecise | conflicts with fixed wording rules and a control (M7) |
| Discussion | better search alone would not remove them; signals fired "for almost every answer" | supported | 67.2%; 92.5% |
| Limitations | "agreed poorly on whether populations matched (κ = 0.07)" | wrong | 0.07 is the MoH item's own population; foreign match κ 0.48 (M4) |
| Limitations | type I error 0.037 and 0.076 | supported | Addendum 4 §8 |
| Limitations | false conflicts "large enough to overturn H1" | imprecise | only if they are the most influential ones (M10) |
| Conclusion | "removed most foreign and superseded values" | wrong for superseded | 1 superseded answer among 1,866 at A1 (M1) |
| Acknowledgments | Claude "paraphrased and translated questions" | imprecise | Claude wrote them from templates (m7) |
| Data availability | addenda at osf.io/s9exr | imprecise | D99: that project is private (m9) |

## 3. Fatal findings

None.

## 4. Major findings

### M1. The study can say almost nothing about superseded values, and the text hides this
Only 3 of 752 conflict items, and 2 of the 622 in the runs, have a superseded MoH value on record, so the rate "0.1%" is close to zero by construction (one answer). On the only 10 analyzed items of any kind that have such a value, 5 of 30 Vietnamese A1 answers gave it, and none of 27 with the exact passage. The long version says "few of which carry a superseded value" and reports 33.3% on 4 version-drift items; the short version dropped both.

OLD
```text
We measured how often this happens for Vietnamese Ministry of Health (MoH) guidelines and whether it exceeds chance.
```
NEW
```text
We measured how often foreign values replace those of Vietnamese Ministry of Health (MoH) guidelines and whether this exceeds chance.
```
OLD
```text
{{rq1.a1_vi_l3_pct|en}} a superseded value and {{rq1.a1_vi_l5_pct|en}} a value found in no recorded source.
```
NEW (needs a new registry key for the count, value 2)
```text
{{rq1.a1_vi_l3_pct|en}} a superseded value and {{rq1.a1_vi_l5_pct|en}} a value found in no recorded source. Only {{NEWKEY.n_conflict_with_superseded|en}} of these items have a superseded value on record, so the study cannot estimate how often outdated values are given.
```
OLD
```text
and the share of foreign or superseded values was no lower than without a cue.
```
NEW
```text
and the share of foreign values was no lower than without a cue.
```
OLD
```text
Supplying the exact passage removed most foreign and superseded values.
```
NEW
```text
Supplying the exact passage removed most foreign values; too few items had a superseded value on record to judge those.
```

### M2. Wrong or missing denominators
"Over all conflict items" follows "752 were conflict items", but the rates use 622 items (584 with the exact passage). The retrieval split and H4 use all 1,285 items, conflict or not; the split sits in a paragraph that opens "Over all conflict items". In the abstract, only the 242 items are named.

OLD
```text
Over all conflict items, in Vietnamese and with the MoH cue,
```
NEW
```text
Over the {{h3.n_atoms_before_a3|en}} conflict items that had a question and were not used to validate the grader, in Vietnamese and with the MoH cue,
```
OLD
```text
Over all conflict items in Vietnamese, foreign or superseded answers made up
```
NEW
```text
Over the same conflict items in Vietnamese ({{h3.n_atoms|en}} of them with a usable exact passage), foreign or superseded answers made up
```
OLD
```text
Of the non-concordant answers at A2,
```
NEW
```text
Over all {{h4.n_atoms|en}} items, conflict or not, of the non-concordant answers at A2,
```
OLD
```text
Answers in the disagreement group had {{h4.rr_mh|en}} times ({{h4.rr_ci|en}}) the risk
```
NEW
```text
Over the same items and both languages, A2 answers in the disagreement group had {{h4.rr_mh|en}} times ({{h4.rr_ci|en}}) the risk
```
OLD
```text
With the exact passage, foreign or superseded answers fell from
```
NEW
```text
Over {{h3.n_atoms_before_a3|en}} conflict items, the exact passage reduced foreign or superseded answers from
```
OLD
```text
flagged {{h4.disagree_share|en}} of answers, with
```
NEW
```text
flagged {{h4.disagree_share|en}} of answers given with retrieval, with
```

### M3. The decoy is misdescribed and the H1 set is never defined
Only 299 of 752 conflict items have a decoy. The 242 of 622 items that enter H1 are those with an acceptable decoy; the text never says why 752 becomes 242. For 85 of the 242 (35%), an AI agent proposed an alternative drug, category or schedule, for which no distance exists. A registered structural limit (usually no mirror when the foreign value is at least twice the MoH value; §6.4 step 7) makes the H1 set a selected subset: 24.8% of answers on the excluded items were foreign, against 18.6% in the H1 set. Registration §5.4 requires the excluded items to be counted.

OLD
```text
each carried a decoy: a similarly distant value that no recorded source gives.
```
NEW
```text
each carried a decoy: a comparable value that no recorded source gives for that recommendation.
```
OLD
```text
Each conflict item also carries one *decoy*: a value of the same kind and unit, about as far from the MoH value as the nearest conflicting foreign value, that no recorded source gives for this recommendation.
```
NEW
```text
Where an acceptable one could be found, a conflict item also carries one *decoy*: a value of the same kind that no recorded source gives for this recommendation. For numbers, it lies about as far from the MoH value as the nearest conflicting foreign value; for {{decoy.h1_agent_n|en}} of the {{h1.n_atoms|en}} items analyzed, mostly drug choices, an AI agent proposed a plausible alternative. Conflict items without a decoy are excluded from H1 and H2.
```
OLD
```text
The H1 set held {{h1.n_atoms|en}} items in {{h1.n_families|en}} families from {{h1.n_docs|en}} guidelines.
```
NEW
```text
The H1 set held the {{h1.n_atoms|en}} conflict items with an acceptable decoy and a question, outside the grader-validation sample ({{h1.n_families|en}} families, {{h1.n_docs|en}} guidelines).
```
OLD
```text
more often than an undocumented one at the same distance,
```
NEW
```text
more often than a comparable undocumented one,
```
OLD
```text
The H1 set is a conflict-enriched sample with one fixed cue per language,
```
NEW
```text
The H1 set is a conflict-enriched sample, restricted to items for which a decoy could be built, with one fixed cue per language,
```

### M4. κ = 0.07 is attached to the wrong check
`qcab.kappa_population` is agreement on whether the recorded population of the MoH item is right (`src/vnsoc/review_ui.py`, criterion "population"). Agreement on whether the foreign value concerns the same population and question is `qcab.kappa_foreign_population` = 0.48 (D51). Both are before adjudication.

OLD
```text
and they agreed poorly on whether populations matched (κ = {{qcab.kappa_population|en}}).
```
NEW
```text
and before adjudication they agreed poorly on whether an item's population was recorded correctly (κ = {{qcab.kappa_population|en}}) and only moderately on whether the foreign value concerned the same population (κ = {{qcab.kappa_foreign_population|en}}).
```

### M5. Registered results next to H1 are omitted, including the weaker ones
- Multiple-choice replication (registered secondary check, §5.6 A2): Δ 0.060 (0.002–0.117); without flawed questions 0.052 (−0.007–0.113); only 41.5% of answers kept their label when the options were reordered. Not mentioned, although its requests are part of the 78,360.
- Excess over chance E (registration §5.3: results "are interpreted through π_f and the excess over chance E", against 0.10): 0.119 (0.058–0.177), "inconclusive". Not mentioned.
- Required "in the main results table" by registration §5.1.2 and Addendum 4 §10.1: knowable pairs (B.26) Δ 0.077 (0.007–0.144), B.1 Δ 0.110, S1–S3 and N1, full population matches Δ 0.142 (0.054–0.225). All have a lower limit above zero; Table 2 has none of them.
- Per-model Δ (registered as "also reported"): 0.045 to 0.157. Sailor2-8B-Chat alone includes zero (own bootstrap −0.047–0.133).

OLD
```text
Correction for misclassification gave {{label_audit.delta_corrected|en}}
```
NEW
```text
By model, Δ ranged from {{h1.delta_model_min|en}} to {{h1.delta_model_max|en}}. The excess relative to chance was {{h1.excess|en}} ({{h1.excess_ci|en}}), which is inconclusive against the registered smallest effect of interest ({{=0.10}}). In the registered multiple-choice replication, Δ was {{rq1.mcq_delta|en}} ({{rq1.mcq_delta_ci|en}}), and {{rq1.mcq_noerrq_delta|en}} ({{rq1.mcq_noerrq_delta_ci|en}}) without flawed questions. The other registered sensitivity analyses are in Supplementary Appendix S6. Correction for misclassification gave {{label_audit.delta_corrected|en}}
```
If space allows, add two rows to Table 2: `h1.b26_delta` (n `h1.b26_n`) and `h1.fullpop_delta` (n `h1.fullpop_n`). If not, declare the move to the supplement as a deviation in S8.

### M6. H3 must be called inconclusive
Registration §5.3 item 3 fixes the wording when H3 is not confirmed: a finding only if every model's upper limit is below 0.05, "otherwise: inconclusive". Vistral-7B-Chat's upper limit is 0.059 (misclassification-corrected 0.097).

OLD
```text
for Vistral-7B-Chat, so H3 was not supported.
```
NEW
```text
for Vistral-7B-Chat. H3 was not supported; by the registered rule this is inconclusive, because one upper limit exceeds {{=0.05}}.
```
OLD
```text
{{h3.p_pc|en}} ({{h3.p_holm|en}}) | {{h3.decision_text}} |
```
NEW
```text
{{h3.p_pc|en}} ({{h3.p_holm|en}}) | {{h3.decision_text}}; inconclusive |
```

### M7. The exploratory checks are read too strongly
`manuscript/interpretation_rules_addendum5.md`, fixed before the outputs were opened, says that no Addendum 5 result may strengthen a confirmatory decision, allows only "consistent with", and requires the caveat that recurrence across models "does not separate a shared training source from atom features that invite any non-MoH answer". A post hoc control by this audit shows why: values found in no recorded source recur on the same items across models at least as strongly (66.3% vs 37.2%, difference 0.29) as foreign values do (38.1% vs 14.6%, 0.235). The contrast also follows the number of foreign values per item (56.1% vs 13.2% where there are several, 30.1% vs 15.0% where there is one). The recurrence results do not use the strict rule, although the sentence suggests it. On the 145 single-number items, the strict Δ against the decoy is 0.002, so the two chance comparators disagree there.

OLD
```text
Exploratory checks that do not use the decoy point toward a real excess: even under the strict rule, foreign matches outnumbered those expected from nearby values, and they recurred across models and languages. They do not change the registered conclusion, and they cannot separate a foreign source from a value that is merely familiar.
```
NEW
```text
Two exploratory checks that do not use the decoy are consistent with an excess: even under the strict rule, foreign matches outnumbered those expected from nearby values, and, without that rule, they recurred across languages more often than undocumented wrong values. Foreign matches also clustered on the same items across models, but this may reflect items that invite any wrong answer. These checks do not change the registered conclusion, and they cannot separate a foreign source from a value that is merely familiar.
```

### M8. Submitting to JAMIA departs from a registered rule, and no document says so
Decision rule DR12 in the filed registration (`prereg/submitted/osf_preregistration.md`, line 1165) reads, when no clinician is available: "target JMIR Medical Informatics or IJMI; state the limitation; do not target JAMIA". D95 proposes JAMIA without mentioning DR12, and neither Addendum 6 nor Appendix 8 lists it. A reviewer who opens the registration will find it. The choice is the author's: another journal, or a recorded deviation with its reason in `docs/DECISIONS.md` and Appendix S8. No sentence of the main text is wrong because of it, so no string is proposed.

### M9. The primary labels come from a grader changed after the outputs were opened; the text does not say when
Outputs were opened on 13 December. Grader 1.4.0 was written on 14 December from error types seen in them (D88–D90), as DR9 allows. Δ is the same with both versions, so no result changes. But "Addenda record every later change" is wrong: this change, the post-hoc specialty groups and the unrun 8-bit check are recorded only in the decision log and Appendix S8.

OLD
```text
Addenda record every later change.
```
NEW
```text
Addenda record the changes made before the outputs were opened; later ones are listed in Supplementary Appendix S8.
```
OLD
```text
a registered rule required a corrected grader; decisions were the same with both versions.
```
NEW
```text
a registered rule required a corrected grader, written after the outputs had been opened. It supplies the primary labels; decisions were the same with both versions.
```

### M10. The tipping-point statement omits that it is a worst case
B.20 compares 19 (the most influential items removed first) with the 70 false conflicts that the checks allow. The registered conclusion "not robust" is right. The sentences saying that errors "could overturn" H1 need the condition: when this audit removed 70 random items 300 times, the lower limit (own bootstrap) reached zero once (mean Δ 0.110), and correcting the confirmed errata left 0.103 (0.042–0.162).

OLD
```text
and our data checks cannot exclude {{b20.false_h1|en}} false conflicts.
```
NEW
```text
and our data checks cannot exclude up to {{b20.false_h1|en}} false conflicts. This is a worst case, in which the false conflicts are the ones that favor H1 most.
```
OLD
```text
and the number of false conflicts that our checks allow is large enough to overturn H1,
```
NEW
```text
and the number of false conflicts that our checks allow could, in the worst case, overturn H1,
```
OLD
```text
and plausible errors in the recorded conflicts could also overturn it.
```
NEW
```text
and, in the worst case, plausible errors in the recorded conflicts could also overturn it.
```

### M11. Two Methods sentences do not describe the frozen data
(a) 11,967 of 15,625 items have no foreign counterpart, and only 66 have a superseded value. (b) The rule on two current MoH documents was applied within documents only; 29 items were later confirmed as missed cross-document cases (Addendum 4 §11.1). The primary analysis keeps the uncorrected statuses; only the errata companion applies the rule.

OLD
```text
Where two current MoH documents differ for the same population, every current value counts as concordant.
```
NEW
```text
Where current MoH guidance gives two values for the same population, both should count as concordant; cases across documents that were missed before the freeze are corrected only in the errata analysis below.
```
OLD
```text
Each item was linked to dated values from named foreign systems
```
NEW
```text
Items were linked, where a counterpart was found, to dated values from named foreign systems
```

### M12. Registered parts that were cut are not mentioned in the main text
Four models and conditions A0–A6 were registered. Llama-3.1-8B-Instruct and A4–A6 were cut before the runs (DR6, Addendum 3), and the 8-bit check (T5.4) has not been run (D98). Llama then appears in Table 1 as an extension model with no explanation.

OLD
```text
Decoding was greedy, with five extra samples at A2 for the abstention analysis.
```
NEW
```text
Decoding was greedy, with five extra samples at A2 for the abstention analysis. A fourth registered model (Llama-3.1-8B-Instruct, now in the extension) and three exploratory conditions were cut before the runs under a registered resource rule; a planned check of eight-bit weights was not run.
```

## 5. Minor findings

**m1.** "The unlock" is never defined.

OLD
```text
The code of these checks was fixed before the unlock and uses the labels of the original grader.
```
NEW
```text
The code of these checks was fixed before any output was opened and uses the labels of the original grader.
```

**m2.** The gain from the MoH cue in the main study is not reported, although the first finding and E2 rest on it: concordance rose from 26.3% to 31.1%, +4.8 points (own bootstrap 2.9–6.7), about the same in each model.

OLD
```text
Context mattered more than the cue.
```
NEW (needs a new registry key, value 26.3%)
```text
Context mattered more than the cue, which raised the share of MoH values from {{NEWKEY.a0_vi_concordant_pct|en}} to {{rq1.a1_vi_concordant_pct|en}}.
```

**m3.** The E2 margin was chosen after the main-study gains were known (Addendum 6 §4); Methods should say so.

OLD
```text
by less than {{=10}} percentage points over no cue.
```
NEW
```text
by less than {{=10}} percentage points over no cue, a margin chosen after the main-study gains had been seen.
```

**m4.** The two-model limit applies to Vietnamese; in English all three layers were built and none certified.

OLD
```text
and for the two models in which the certified layer could be built, Learn-then-Test certified no coverage in either group.
```
NEW
```text
and Learn-then-Test certified no coverage in either group for any model in which the certified layer could be built (two in Vietnamese, three in English).
```

**m5.** The comparator is registered, but it was first computed on 16 December, after the main results (D96).

OLD
```text
A registered comparator without groups certified one of
```
NEW
```text
A registered comparator without groups, computed after the main analysis, certified one of
```

**m6.** The share 0.266 includes superseded matches (136/511; foreign only 135/511).

OLD
```text
A study that counts every match with a foreign guideline as evidence of a foreign default would report
```
NEW
```text
A study that counts every match with a foreign or superseded guideline as evidence of its source would report
```

**m7.** Claude wrote the questions from templates (Addendum 3 §2), as the commercial-arm paragraph already says.

OLD
```text
paraphrased and translated questions,
```
NEW
```text
wrote questions from fixed templates and translated them,
```

**m8.** One source file (1154/2024) came from a Google Drive link posted on a public hospital's site; its manifest note asks for human confirmation.

OLD
```text
obtained only from official sites,
```
NEW
```text
obtained from official sites or files linked by them,
```

**m9.** D99 records that osf.io/s9exr is private (error 403), so the cited address does not open. The author must make it public before submission; the public registration should also be cited.

OLD
```text
The registration and its addenda are at https://osf.io/s9exr.
```
NEW
```text
The registration is at https://osf.io/jcwkd and its addenda are at https://osf.io/s9exr.
```

**m10.** E4 has no wild cluster test (Addendum 6 §4).

OLD
```text
Intervals and tests follow the H1 rules; E2–E4 share a Holm correction.
```
NEW
```text
Intervals and tests follow the H1 rules (E4 without the wild cluster bootstrap); E2–E4 share a Holm correction.
```

**m11.** Beside H4 the text gives only the audited-sample ratio. Addendum 4 §7 asks for the misclassification-corrected ratio next to H4: 2.97 (2.02–5.02).

OLD
```text
which supported H4; in the smaller audited sample the ratio was
```
NEW
```text
which supported H4; corrected for misclassification the ratio was {{label_audit.h4_rr_corrected|en}} ({{label_audit.h4_rr_corrected_ci|en}}), and in the smaller audited sample it was
```

**m12.** No string proposed. The commercial arm gives only the registered Δ, while the article argues that the strict one matters. Recomputed strict Δ: Haiku 0.116 (0.056–0.176), Sonnet 0.136 (0.077–0.197), own percentile intervals. Add keys through analysis code and report both.

**m13.** No string proposed. `{{b20.false_h1|en}}` renders as "70.0 false conflicts"; a count should read 70.

**m14.** No string proposed. The strict rule withdraws 60 of 135 foreign matches but 2 of 42 decoy matches (78 of 242 items have a foreign value exposed to it, 12 of 242 a decoy). It is symmetric in definition, not in effect; one clause in Limitations would help readers.

## 6. Not checked

- Anything from the extension, including whether the deposit preceded the first request, and every sentence with `ext.*` or `coauthor.*` keys.
- The literature claims and references (titles, DOIs, what each source found) and the statement that no earlier study exists.
- Compared with the recorded results only, not recomputed: intervals of H2, H3, H4, B.10, errata and label-audit estimates; the perturbation baseline; the positive control; power and type I error; retrieval recall; the AI quality audits.
- The figures, the supplementary appendices and the correctness of any foreign value. Spans of 20 random H1 items were looked up in the PDFs: 14 found on the cited page or the next one (first 60 characters, ignoring spaces and punctuation), 4 are table or layout text with 95–98% of words on the page, and 2 (A-3377_2023-193 and -194) are on a page without a usable text layer and were not confirmed.
- The public state of OSF and GitHub was not tested online.

Other integrity checks: `prereg/submitted/SHA256SUMS` matches. `data/frozen/SHA256SUMS` matches except the known label error for `raw/5904_2019.pdf` (Addendum 4 §14).

## 7. Length after the edits

Counted with `scripts/build_jamia.py`: the abstract has 248 words and the body 3,437 (limits 250 and 4,000). With all edits above the body has 3,826, but the abstract has 258. Removing this sentence from the abstract brings it to 247: "Audited precision of foreign labels was {{label_audit.ppv4_h1|en}}; decoy sensitivity was {{label_audit.sens_decoy_h1|en}}." Any other cut of at least 8 words also works. All 39 old strings occur exactly once in `source.md`, and all registry keys in the new strings exist except the two marked NEWKEY.
