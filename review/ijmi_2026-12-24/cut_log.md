# Cut log: short manuscript brought to the limits of the journal (24 December 2026)

File shortened: `manuscript/jamia/main.md` (target: International Journal of Medical Informatics, decision D103).
Written by the AI writer of the short manuscript (Claude). No person has checked this log or the shortened text.

## What was asked

Limits reported by Hieu from the journal's guide on 23 December 2026 (GitHub issue #27; recorded in `configs/venue_jamia.yaml`):
abstract 300 words, body 3,000 words, 4 figures, 5 tables, and a summary table of 2 to 4 points per column.
Working target for the body: 2,850 words, so that 150 words stay free for the bracketed extension sentences.
Rule of the task: no result lost or bent; a fact that exists in no other file stays in the article.

## Result

Counts by `scripts/build_jamia.py --check` (placeholders rendered; tables, captions, headings and citations are not counted):

| | Before | After | Limit |
| --- | --- | --- | --- |
| Body words | 3984 | 2849 | 3000 (target 2850) |
| Abstract words | 249 | 249 | 300 |
| Numbered tables | 4 | 4 | 5 |
| Figures | 4 | 4 | 4 |

The abstract, the title, Table 4, Figure 4, the Results paragraph of the extension and every bracketed extension sentence are unchanged.
No placeholder was added, renamed or given a new meaning; no citation key was added.
Of 241 distinct placeholders, 31 left the short text; each of them is in the long version or an appendix (checked by key).
The 51 result keys that appear in no other file than the short manuscript (besides `ext.*`) all remain in it.
Five citation keys are no longer cited in the short text (`nguyen2025vm14k`, `nguyen2026vihermes`, `tran2024vimedaqa`, `turksayar2026cirse`, `zhou2026localization`); they stay in the long version.

## Where the cut content is

The long version and its appendices serve as the supplement. Abbreviations used in the table:

- LV: `manuscript/main.md` (long version), cited by section heading.
- A1: `manuscript/appendix/appendix_1_extended_background_and_discussion.md` (Supplementary Appendix S1).
- A3: `manuscript/appendix/appendix_3_corpus_atoms_questions.md` (S3).
- A4: `manuscript/appendix/appendix_4_models_conditions_runs.md` (S4).
- A5: `manuscript/appendix/appendix_5_grading_and_verification.md` (S5).
- A6: `manuscript/appendix/appendix_6_statistical_analysis_plan.md` (S6).
- A8: `manuscript/appendix/appendix_8_preregistration_and_deviations.md` (S8).

## Cuts and moves

One row per cut, condensation or move (88 rows). "Words saved" is the net change of the counted body for the row:
words of the old passage minus words of the passage that replaced it, by the counting rule of the script.
A passage moved into a table or a caption saves all its words, because the script does not count tables and captions.
A negative value is an addition. The rows add up to 1135 words (3984 minus 2849); the last rows collect small rewordings per section.

| # | Section (origin) | Type | First words of the old passage | Words saved | Where the content is now |
| --- | --- | --- | --- | --- | --- |
| 1 | Background | cut | "A model can state either value with the same ..." | 24 | Framing sentence, no number. The same point: LV, Introduction, paragraph 1, last sentence. |
| 2 | Background | condensed | "in a survey at one medical university in Vietnam, ..." | 7 | Nothing removed. |
| 3 | Background | moved and merged | "Outside medicine, the wrong answers of more accurate models ..." | 15 | Stated once, in the Discussion beside E4 (interpretation rule 3 needs it there). This study is cited only in the short version, so the sentence stays. |
| 4 | Background | cut | "Establishing whose value it was requires care." | 7 | Transition, no fact. Argument in full: LV, Introduction (paragraph on attribution); A1 §1.2. |
| 5 | Background | cut | "a later framework added a chance baseline computed by ..." | 12 | The baseline is still described where it is used (Methods, Main study, with the citation). Background: LV, Introduction; A1 §1.2. |
| 6 | Background | cut | "Clinical studies that describe answers following another country's rule ..." | 28 | LV, Introduction (related work and Table 1) and Discussion, Comparison With Prior Work; A1 §1.1, §2 and §4. The short text now points to Supplementary Appendix S1. |
| 7 | Background | condensed | "We found no clinical study that tests matches between ..." | 6 | Both 'we found no' statements kept with their hedge. The list of Vietnamese resources: LV, Introduction; A1 §1.2. |
| 8 | Methods: Design and registration | merged | "The units of this observational audit are guideline recommendations. ..." | 1 | Nothing removed. |
| 9 | Methods: Design and registration | merged (one sentence on deviations) | "a pilot had been run and opened before that ..." | 2 | Nothing removed; the sentence moved from Main study to Design. Full list: LV, Methods, Preregistration and Deviations; A8 §3; A4 §4. |
| 10 | Methods: Design and registration | moved | "The fourth addendum, filed before the first main-study request, ..." | 22 | Stated once, in Statistical analysis ("filed before the first main-study request"). Corrected at verification: the sentence gives the timing of the addendum, not its date. |
| 11 | Methods: Extension study | moved | "Model files, prompts, code and thresholds were fixed by ..." | 8 | Now in Design and registration, in the sentence on the sixth addendum. Kept: the extension is described in no supplement file. |
| 12 | Methods: Reference standard | merged | "so the study measures fidelity to national guidance, not ..." | 7 | The reason ('may be defensible elsewhere'): LV, Methods, Reference Standard. |
| 13 | Methods: Reference standard | cut | "obtained from official sites or files linked by them," | 9 | LV, Methods, Guideline Corpus and Supersession Chains; A3 §1.1. |
| 14 | Methods: Reference standard | condensed | "Code kept an item only if the value appeared ..." | 2 | Nothing removed. |
| 15 | Methods: Reference standard | cut | "Where current MoH guidance gives two values for the ..." | 33 | The errata analysis itself stays (Statistical analysis; Table 3, row 'Companion: errata corrected'). The rule and the missed cases: LV, Methods, Reference Standard (DR8); A3 §6. |
| 16 | Methods: Foreign values and decoys | cut | "(WHO, US, European, UK and other international bodies)" | 8 | LV, Methods, Foreign and Superseded Counterparts; A3 §3.1. |
| 17 | Methods: Foreign values and decoys | cut | "Answers match within a tolerance: half the smallest gap ..." | 18 | LV, Methods, Foreign and Superseded Counterparts and Rule-Based Grading; A3 §3.2; A5 §1.2. Figure 1B of the short version still shows the tolerance band. |
| 18 | Methods: Foreign values and decoys | cut | "Of the {{h1.n_atoms\|en}} decoys analyzed, {{decoy.h1_rule_n\|en}} mirror the nearest ..." | 31 | A3 §4.2; A6 §13. The number of borrowed decoys stays in the caption of Table 3, where its result is reported. |
| 19 | Methods: Foreign values and decoys | condensed | "If non-concordant answers merely scatter around the MoH value, ..." | 7 | Rationale kept in one clause. |
| 20 | Methods: Foreign values and decoys | cut (caveat kept elsewhere) | "Numeric decoys control roughly for distance, not for how ..." | 16 | The caveat stays in Limitations of the short version ('a model that prefers any value seen in medical text would do the same'). Wording in full: LV, Discussion, Limitations; A1 §3. |
| 21 | Methods: Foreign values and decoys | merged | "Decoys were frozen before any main-study run." | 2 | Nothing removed. |
| 22 | Methods: Main study | moved to Table 1 | "Three open-weight models were run with four-bit weights: Qwen3-8B, ..." | 13 | Model names with their citations: cells of Table 1. Four-bit weights: caption of Table 1 (was already there) and Limitations. 'From fixed templates': LV, Methods, Question Sets; A3 §5.1. |
| 23 | Methods: Main study | condensed | "("According to the current diagnosis and treatment guidelines of ..." | 9 | Verbatim cue: LV, Methods, Conditions; A4 §2 and §6. |
| 24 | Methods: Main study | merged | "*retrieval*, with the top {{=5}} passages of hybrid search ..." | 0 | Nothing removed. I found both facts in no other text file (the prompt templates are in the spreadsheet of Table A4.1), so they stay. |
| 25 | Methods: Main study | cut | "with five extra samples under retrieval for the abstention ..." | 10 | LV, Methods, Decoding and the Request Set; A4 §3. |
| 26 | Methods: Main study | condensed | "Two commercial models (Claude Sonnet {{=5.5}} and Haiku {{=5.5}}) ..." | 8 | Names: Table 1. |
| 27 | Methods: Main study | cut (exploratory positive control, method and result) | "In an exploratory positive control, the MoH cue was ..." | 82 | LV, Methods, Other Analyses, and Results, Exploratory Analyses, Positive Control and Local-Perturbation Baseline; A6 §9. These numbers are in the long text only, not in an appendix table. |
| 28 | Methods: Statistical analysis | moved and condensed | "Exploratory checks, fixed before any output was opened, test ..." | 13 | Now in Methods, Main study. The two checks no longer named: LV, Methods, Other Analyses; A6 §9. |
| 29 | Methods: Extension study | condensed | "After the main analysis, results by model suggested three ..." | 6 | Nothing removed; the sixth addendum is named in Design and registration. |
| 30 | Methods: Extension study | moved | "The items are the same, so the extension tests ..." | 9 | Stated once, in Limitations. |
| 31 | Methods: Extension study | merged | "Nine core models from five developers (Table 1) answer" | 0 | Nothing removed. |
| 32 | Methods: Grading | condensed | "and assigned one label: MoH value, superseded MoH value, ..." | 7 | Label definitions in full: LV, Methods, Rule-Based Grading; A5 §1.1. |
| 33 | Methods: Grading | condensed | "reports this next to the results, and adds an ..." | 3 | Nothing removed (failed validation and label audit stay). |
| 34 | Methods: Verification | moved | "These agents belong to the model family that built ..." | 26 | The caveat is stated once, in Limitations. 'No physician reviewed ...' stays as the first sentence of Verification without clinicians and in the abstract; its repeat in Limitations was dropped. |
| 35 | Methods: Statistical analysis | condensed | "H1 (primary) uses Vietnamese answers with the MoH named. ..." | 13 | Registered wording of H1 kept. The reason for the weight: LV, Methods, H1 (Primary); A6 §2. |
| 36 | Methods: Statistical analysis | condensed | "({{design.bootstrap_b\|en}} draws). H1 is supported only if the lower ..." | 9 | Decision rule kept. Names of the three methods and the number of draws: LV, Methods, H1 (Primary); A6 §2. |
| 37 | Methods: Statistical analysis | moved | "The strict analysis is conservative, because a value taken ..." | 19 | Stated once, in the Discussion, with its reason. Corrected at verification: the long version does not say this; its Methods, H1 (Primary), calls the weighting of decoy matches conservative, not the strict analysis. |
| 38 | Methods: Statistical analysis | cut | "In simulations with the real cluster structure, power at ..." | 21 | LV, Methods, Analysis Sets and Power; A6 §7. The reading that H2 is inconclusive stays in Results and Table 3. |
| 39 | Methods: Statistical analysis | cut (citation moved) | "Certified abstention used Clopper–Pearson bounds and Learn-then-Test [@angelopoulos2025learnthentest] (Supplementary ..." | 10 | The citation now stands in the Results sentence on Learn-then-Test. Method: LV, Methods, Certified Abstention (RQ3); A6 §11. |
| 40 | Methods: Statistical analysis | moved | "Shares by condition have {{design.ci_pct\|en}} cluster-bootstrap intervals; their paired ..." | 16 | Each part now stands with its numbers: 'cluster-bootstrap CI' in the caption of Table 2; the post hoc status of the paired differences in Results; that of the strict Δ by model in the caption of Table 3 (rows marked descriptive). |
| 41 | Methods: Statistical analysis | cut | "Developers have equal weight." | 4 | Stated in the captions of Table 4 and Figure 4. |
| 42 | Results: Items and data quality | cut (numbers in Figure 1A) | "The corpus yielded {{qc.n_atoms\|en}} verified items, of which {{qc.n_conflict\|en}} ..." | 23 | All four counts stay in the article: Figure 1A (items, conflict items, items asked) and the caption of Table 2 (items asked; items with a usable exact passage). Also LV, Results, Corpus, Atoms and Questions. |
| 43 | Results: Items and data quality | cut | "where most errors concerned the population" | 6 | LV, Results, Data Quality; A5 §7. |
| 44 | Results: Items and data quality | cut | "Held-out grader accuracy on conflict items was {{gvs.conflict_acc\|en}} ({{gvs.conflict_lo\|en}}–{{gvs.conflict_hi\|en}})." | 9 | LV, Results, Data Quality; A5 §7 (Table A5.1). The failed validation with overall accuracy, lower limit and required level stays in the caption of Table 3. |
| 45 | Results: Items and data quality | condensed | "In the audit of main-study answers, agreement with the ..." | 6 | Nothing removed (label-audit figures stay). |
| 46 | Results: Answers by condition | cut | "All {{frozen.n_requests\|en}} planned requests were recorded." | 6 | LV, Results, Model Runs; A4 §3. |
| 47 | Results: Answers by condition | cut | "where it found the source passage for {{rag.recall5_en\|en}} of ..." | 15 | LV, Results, RQ2: Context, Retrieval and Stubbornness; A1 §2. |
| 48 | Results: Answers by condition | moved to Table 3 | "Foreign or superseded answers with the exact passage made ..." | 4 | Three new rows of Table 3 ('H3, Qwen3-8B' and so on), same placeholders; the text gives the range and the registered decision. |
| 49 | Results: Answers by condition | moved to Table 3 | "corrected for misclassification, the Vistral-7B-Chat share was {{label_audit.h3_corrected_vistral_7b\|en}} ({{label_audit.h3_corrected_vistral_7b_ci\|en}})" | 9 | New row of Table 3 ('H3, Vistral-7B-Chat, corrected for misclassification'). Also A6 §13. |
| 50 | Results: Answers by condition | moved to the caption of Table 2 | "Each cell of the first three rows has {{ctx.a1_vi.n\|en}} ..." | 19 | The table note is now the second sentence of the caption of Table 2 (the script counted the free-standing note as body text). |
| 51 | Results: Foreign values beyond the decoy | moved to the caption of Figure 3 | "Withdrawing more MoH values (same type of value and ..." | 22 | Caption of Figure 3, part B, which names the two wider steps and, since verification, gives both estimates with their intervals. Corrected at verification: the two results are also in LV, Results, RQ1 (analyses of the reporting rule; both with intervals) and in A1 §2 (both estimates); method: A6 §4. |
| 52 | Results: Foreign values beyond the decoy | cut | "H1 withstood the registered checks on decoy direction, construction ..." | 11 | Table 3 of the short version: caption (decoy checks S1 and S2 agree with H1) and row 'decoy at least as round as the foreign value' (agrees). Also A6 §3 and §13. |
| 53 | Results: Foreign values beyond the decoy | moved to the caption of Table 3 | "by decoy origin, only the interval for the {{decoy.h1_borrowed_n\|en}} ..." | 13 | Caption of Table 3, beside the rows it qualifies. Estimates by decoy origin: A6 §13. |
| 54 | Results: Foreign values beyond the decoy | cut (numbers stay in Table 3) | "The multiple-choice replication gave a smaller Δ, whose interval ..." | 18 | Row 'Multiple-choice replication' of Table 3, unchanged, gives both estimates with their intervals. Text: LV, Results, RQ1; A6 §13. |
| 55 | Results: Foreign values beyond the decoy | moved to Table 3 | "Models differed (Figure 3A). The strict Δ was {{h1m.qwen3_8b.strict_delta\|en}} ..." | 15 | Three new rows of Table 3 ('Strict Δ, Qwen3-8B' and so on), marked descriptive. Also A6 §13 (Table A6.16). |
| 56 | Results: Foreign values beyond the decoy | cut (two of three numbers stay) | "Of the non-concordant answers in the H1 set, {{h1.as\|en}} ..." | 25 | The two shares stay in Table 3 (rows 'Share of non-concordant answers ...') and in the Discussion. The share that matched no recorded value: LV, Results, RQ1, and Discussion, Principal Findings. |
| 57 | Results: Language and abstention | moved to Table 3 | "corrected for misclassification, the ratio was {{label_audit.h4_rr_corrected\|en}} ({{label_audit.h4_rr_corrected_ci\|en}}). The ..." | -2 | New row of Table 3 ('H4, corrected for misclassification'); the text says on which side of two the corrected interval lies. |
| 58 | Results: Language and abstention | moved to Table 3 | "({{label_audit.h4_rr_ref\|en}}, {{label_audit.h4_rr_ref_ci\|en}})" | 2 | New row of Table 3 ('H4, reference-labeled answers alone'); the caveat sentence itself stays in the text. |
| 59 | Results: Language and abstention | condensed | "The signal had little practical value, because it flagged ..." | 17 | Both results kept (no coverage except in the single-group variant, for one model in one language). Detail dropped: 'in either group' and 'for any model in which the layer could be built': LV, Results, RQ3; A6 §11 and §13. |
| 60 | Results: Exploratory checks | cut (strict result kept) | "Against the local-perturbation baseline, {{gtfeng.pooled.n\|en}} foreign matches were expected ..." | 15 | The result without the strict rule: LV, Results, Exploratory Analyses, Positive Control and Local-Perturbation Baseline (long text only). The strict result is in no other file, so it stays. |
| 61 | Results: Exploratory checks | cut | "A foreign or superseded value given with the MoH ..." | 44 | LV, Results, Exploratory Analyses, Persistence and Sharing of Foreign Values; A6 §13. |
| 62 | Results: Exploratory checks | moved to Table 3 | "In the commercial arm, the strict Δ was {{api.sonnet_a1_vi_strict_delta\|en}} ..." | 54 | Two new rows of Table 3, marked exploratory, and the full caveat in the caption of Table 3. The numbers are in no other file, so they stay in the article. |
| 63 | Discussion | moved | "These checks do not change the registered conclusion." | 0 | Now stands with the one exploratory check that is reported. |
| 64 | Discussion | cut (repeat) | "Telling a small model to follow the national authority ..." | 14 | Repeat of the last sentence of the Conclusion and of the abstract's Conclusion; the numbers it introduced stay. |
| 65 | Discussion | cut | "Supplying the text changed this." | 8 | Transition. Corrected at verification: the words 'an upper bound' for the exact passage are in no other file (the two places first named here use 'upper bound' for other quantities), so they were restored in the Discussion. |
| 66 | Discussion | condensed | "The dependence on what counts as foreign matters for ..." | 10 | Nothing removed. |
| 67 | Discussion | cut | "Two exploratory checks that do not use the decoy ..." | 40 | A reading of exploratory results in favor of H1; the strict baseline result itself stays in Results. Results behind it: LV, Results, Exploratory Analyses. |
| 68 | Discussion | condensed | "Our results agree with the neuroradiology study in which ..." | 32 | The study is described in the Background (second paragraph), so the Discussion refers back to it. The differences in design: LV, Discussion, Comparison With Prior Work; A1 §2. |
| 69 | Discussion | cut | "A hospital that considers a small local model should ..." | 63 | The number and its reading: A1 §2. The advice to hospitals is in no other file; it is advice, not a result, and the practice message ('the prompt is the weaker safeguard ...') stays. Listed for the author under 'Judgment calls'. |
| 70 | Discussion | cut | "The audit can be reused with a set of ..." | 31 | LV, Discussion, Reuse for Other National Standards. The release is stated under Data availability of the short version. |
| 71 | Limitations | cut | "A review of the items and pairs by physicians ..." | 16 | LV, Discussion, Limitations. |
| 72 | Limitations | condensed | "Our record of MoH values is incomplete, which favors ..." | 14 | Both directions of bias kept. The recall figure: LV, Methods, Foreign and Superseded Counterparts, and Limitations; A3 §3.3. |
| 73 | Limitations | condensed | "The simulated type I error of the registered H1 ..." | 3 | The registered size and the nominal level stay in the caption of Table 3; the second figure stays in the text. Also LV, Methods, Analysis Sets and Power; A6 §7. |
| 74 | Limitations | cut and merged | "The main study covers three four-bit models; in a ..." | 23 | Both limitations kept. The eight-bit check: LV, Discussion, Limitations; A6 §13; A1 §3. |
| 75 | Limitations | added (required) | "The two named-document cues differ in more than origin: ..." | -42 | New limitation required by manuscript/jamia/interpretation_rules_addendum6.md, section C; placed after the other limitations of the extension. |
| 76 | Conclusion | cut (repeat) | "Asked to follow Vietnamese MoH guidelines, three small open-weight ..." | 14 | 'Fewer than a third' stays in the first sentence of the Discussion; the shares are in the abstract and Table 2. |
| 77 | Conclusion | condensed | "Supplying the exact passage removed most foreign values. Naming ..." | 10 | Same sentence as the abstract's Conclusion. |
| 78 | Objective | wording tightened | other small rewordings in this section (no content removed) | 5 | Not applicable: nothing removed. |
| 79 | Methods: Design and registration | wording tightened | other small rewordings in this section (no content removed) | 1 | Not applicable: nothing removed. |
| 80 | Methods: Foreign values and decoys | wording tightened | other small rewordings in this section (no content removed) | 4 | Not applicable: nothing removed. |
| 81 | Methods: Verification | wording tightened | other small rewordings in this section (no content removed) | -3 | Not applicable: nothing removed. |
| 82 | Methods: Statistical analysis | wording tightened | other small rewordings in this section (no content removed) | 1 | Not applicable: nothing removed. |
| 83 | Results: Items and data quality | wording tightened | other small rewordings in this section (no content removed) | 2 | Not applicable: nothing removed. |
| 84 | Results: Answers by condition | wording tightened | other small rewordings in this section (no content removed) | 1 | Not applicable: nothing removed. |
| 85 | Results: Foreign values beyond the decoy | wording tightened | other small rewordings in this section (no content removed) | 2 | Not applicable: nothing removed. |
| 86 | Discussion | wording tightened | other small rewordings in this section (no content removed) | 8 | Not applicable: nothing removed. |
| 87 | Limitations | wording tightened | other small rewordings in this section (no content removed) | 3 | Not applicable: nothing removed. |
| 88 | Conclusion | wording tightened | other small rewordings in this section (no content removed) | 1 | Not applicable: nothing removed. |

## Changes outside the counted body

These hold the content that left the prose; none adds a number.

- Table 1: the three models of the main study carry their citations (moved from the text).
- Table 2, caption: "cluster-bootstrap CI"; the former note line (answers and items per row) is its second sentence.
- Table 3, caption: "with descriptive and exploratory rows marked"; result by decoy origin; post hoc status of the strict Δ by model; caveat of the commercial arm.
- Table 3, rows: 11 rows added (strict Δ for each of the three open models and the two commercial models; H3 by model, three rows; H3 for Vistral-7B-Chat corrected for misclassification; H4 corrected for misclassification; H4 on reference-labeled answers alone). The H3 row now reads "by model below" where it read "in text, by model". The table has 30 rows (19 before).
- Figure 3, caption, part B: names the two wider, exploratory withdrawal steps and states that they gave small positive excesses.
- New block "SUMMARY POINTS" after the body markers: three points on what was known, three on what the study added, and one bracketed slot for the extension sentence fixed by `manuscript/jamia/interpretation_rules_addendum6.md`. Each point restates a sentence of the Background or the Results. The slot raises the count of open places from 14 to 15.
- Line 1 (header comment): records the shortening and this log.

## Kept although long, and why

- Extension study (Methods 106 words, statistical paragraph 128, Results 84, Table 1, Table 4, Figure 4): the extension is described in no file of the supplement; the long version and the appendices stop at the main study.
- Table 2 and the sentence on superseded values on record: these numbers are in no other file.
- Strict analysis in Results (numbers of foreign and decoy matches withdrawn): these counts are in no other file.
- Data quality (144 words): failed targets, label-audit figures and the corrected grader had to stay.
- Limitations (342 words, 9 fewer than before): every limitation stays, and the required sentence on the two named-document cues added 42 words.
- Statement that no physician took part, the AI audits that replaced human checks, the failed grader validation, and the sentence on deviations: all in the body.
- H4 caveats "in Vietnamese alone, and when abstentions counted as errors": found in no other file.
- Two author notes in brackets count 31 words (Background 20, Ethics 11); the five bracketed extension sentences count 44. They were left as they are.

## Judgment calls for the author

1. Advice to hospitals (row "A hospital that considers ..."): it is in no other file. It is advice and not a result, and the number behind it is in A1 §2, so it was cut; the one-sentence practice message stays. Restoring the first sentence costs about 35 words.
2. Table 3 grew to 30 rows with a long caption. If the journal objects, a fifth table is allowed: the descriptive and exploratory rows by model could form it, with the later table renumbered.
3. Three results now reached only through the pointer to Supplementary Appendix S6 are in the long text but in no appendix: the positive control, the local-perturbation baseline without the strict rule, and the share of non-concordant answers that matched no recorded value. The supplement of the short paper has to carry them.
4. The Supplementary Material section says S6 covers the extension; no appendix does yet.
5. The Conclusion no longer repeats "under a third of answers"; that figure is in the Discussion, the abstract and Table 2.

## Word counts per section, before and after

Counts by the rule of `scripts/build_jamia.py` on the rendered text.

| Section | Before | After | Change |
| --- | --- | --- | --- |
| Background | 383 | 278 | -105 |
| Objective | 84 | 79 | -5 |
| Methods: Design and registration | 140 | 146 | +6 |
| Methods: Reference standard | 103 | 67 | -36 |
| Methods: Foreign values and decoys | 196 | 110 | -86 |
| Methods: Main study | 155 | 109 | -46 |
| Methods: Extension study | 148 | 106 | -42 |
| Methods: Grading | 110 | 85 | -25 |
| Methods: Verification | 82 | 60 | -22 |
| Methods: Statistical analysis | 535 | 375 | -160 |
| Methods: Ethics | 25 | 25 | +0 |
| Results: Items and data quality | 190 | 144 | -46 |
| Results: Answers by condition | 203 | 159 | -44 |
| Results: Foreign values beyond the decoy | 283 | 177 | -106 |
| Results: Language and abstention | 131 | 114 | -17 |
| Results: Exploratory checks | 188 | 24 | -164 |
| Results: Extension | 84 | 84 | +0 |
| Discussion | 484 | 281 | -203 |
| Limitations | 351 | 342 | -9 |
| Conclusion | 109 | 84 | -25 |
| **Body, total** | **3984** | **2849** | **-1135** |

By main heading, as printed by the script: Background and Significance 383 to 278; Objective 84 to 79; Materials and Methods 1494 to 1083; Results 1079 to 702; Discussion with Limitations 835 to 623; Conclusion 109 to 84.

## Cuts made during verification

Added on 24 December 2026 by the AI writer (Claude) that applied the findings of three AI reviewers to the shortened text.
The record of the findings is `review/ijmi_2026-12-24/cut_verify.md`. No person has checked this section or the changed text.
Rows 10, 37, 51 and 65 of the table above were corrected in place (each correction is marked "Corrected at verification").

The net change of the counted body is zero: 2849 words before and after (`scripts/build_jamia.py --check`). The rows of the first table below free 112 words, and the content of the second table uses 112.
"Words saved" follows the rule of the table above, counted on the source text (a placeholder counts as one word).

### New cuts, condensations and moves

| # | Section | Type | First words of the old passage | Words saved | Where the content is now |
| --- | --- | --- | --- | --- | --- |
| V1 | Methods: Main study | moved and condensed | "Exploratory checks of the comparator, fixed before any output ..." | 28 | One sentence in Statistical analysis ("Supplementary Appendix S6 defines their tests and clusters and the exploratory checks", 12 words; the 40-word sentence left Main study). Its other parts are in Table 3: caption (the two checks were fixed before the main-study runs; intervals and P values not adjusted for multiplicity) and rows (what each check does; "proposed in a preprint" with the citation). |
| V2 | Results: Exploratory checks (subsection removed) | moved to Table 3 | "Under the strict rule, the local-perturbation baseline expected ..." | 24 | Table 3, third group, row "The same, strict" under the local-perturbation baseline: expected, observed and P as before, and the excess. "Does not change the registered conclusion": last sentence of Results, Foreign values beyond the decoy, and caption of Table 3. |
| V3 | Results: Foreign values beyond the decoy | replaced | "The strict Δ differed between models (Figure 3A; Table 3)." | -14 | New sentence: "Table 3 adds the strict Δ by model (post hoc; Figure 3A) and two exploratory checks of the comparator; none changes a registered conclusion." The values stay in Table 3 and Figure 3A. The text no longer says that the models differed, because no test compared them. |
| V4 | Methods: Extension study | condensed | "Hypotheses derived from these patterns were therefore registered ..." | 9 | Merged into the sentence before it ("Three post hoc patterns ... prompted the hypotheses registered for other models"). The registration and its timing: Design and registration (sixth addendum). That the hypotheses came from the data: "post hoc" here, Statistical analysis (Extension) and Limitations. The 9 words are the net change of the passage, which also names the patterns more exactly. |
| V5 | Discussion | cut | "For other audits, this dependence matters:" | 6 | Transition. The point for other audits is the next sentence ("We suggest that audits of national guidelines report both figures ..."). |
| V6 | Discussion | condensed | "Evidence on cues is mixed elsewhere: naming the country raised ..." | 45 | "Cue effects measured elsewhere are mixed", with both citations (interpretation rule 3 still met). The descriptions of the two studies are in no supplement file: Addendum 6 §1 (Prior work) says only that this work "points in both directions"; the details are in the notes of `manuscript/references.yaml` and in `review/novelty_steerability_2026-12-16.md`. Listed for the author below. |
| V7 | Discussion | condensed | "to questions about locale-dependent facts ... , with a comparator" | 5 | Nothing lost: the comparator of E4 ("net of the decoy share") is in Statistical analysis (Extension). |
| V8 | Discussion | condensed | "the neuroradiology study described above" | 2 | Nothing removed. |
| V9 | Discussion | replaced | "fewer than a third of answers on conflict items" | 2 | The share itself, by its existing placeholder, with "Vietnamese". The verbal reading left the text because the interval of the share reaches above one third (Table 2). |
| V10 | Background | condensed | "closest work:" | 2 | The closest clinical work is now described in the text (Background, second paragraph). |
| V11 | Methods: Design and registration | reworded | "Deviations declared before any main-study output, among them ..." | 3 | Nothing removed; the resource rule now governs both cuts, as in A8 §3. |

These rows free 112 words. Rewordings that add words to a sentence are listed in `cut_verify.md`, not here; the two that remove a statement are V3 and V9.

### Content that returned to the body

| Section | What returned | Words added |
| --- | --- | --- |
| Background, paragraph 2 | What the closest clinical studies do (rows 5 and 6 of the table above), with four citations | 23 |
| Background, paragraph 3 | Why small open-weight models, and that they are not the chatbots students use (new to the short text; from LV, Introduction) | 22 |
| Discussion, paragraph 1 | "an upper bound" (row 65) | 3 |
| Discussion, paragraph 1 | Share of non-concordant answers with the source passage in context (row 69); the advice to hospitals was not restored | 17 |
| Discussion, paragraph 3 | Reading of H2 against the study of language-driven defaults (row 68 had cut the comparison with prior work) | 25 |
| Discussion, paragraph 2 | "We suggest that" (hedge lost in row 66) | 2 |
| Results, Answers by condition | "all four ... and are descriptive" (row 40) | 4 |
| Results, Language and abstention | No coverage certified in either group (row 59); ratio below two when abstentions count as errors | 5 |
| Other rewordings | Decoy hedge, H1 set, H3 and E4 wording, control items, two limitations, Conclusion | 11 |

### Statements of this log that verification changed

- "The abstract, the title, Table 4, Figure 4, the Results paragraph of the extension and every bracketed extension sentence are unchanged": the abstract now has four edits (249 to 273 words); the registered title stands under the title; the E4 row of Table 4 names the strict share and the mean of two slopes; the extension paragraph of the Results says "changed" where it said "raised" (twice, before any extension answer was graded). The bracketed sentences are unchanged; the slot in the summary block moved to the end of the second point on the right.
- Placeholders: 237 distinct now (241 before the cut, 210 after it). Of the 31 that had left, 15 are back, among them the 10 that no appendix prints. Twelve existing registry keys are new to the short text, all in tables or captions: `gtfeng.pooled.p`, `gtfeng.pooled.strict.e`, `h1.ladder_slot_delta`, `h1.ladder_slot_ci`, `h1.ladder_all_delta`, `h1.ladder_all_ci`, `h1.n_nonconcordant`, `h2.n_discordant_families`, `h2.test_text`, `label_audit.h4_ref_n`, `posctl.h1r.n_responses`, `posctl.n_graded`. No key was invented or given another meaning.
- Citation keys: `zhou2026localization` and `turksayar2026cirse` are cited again; `gupta2025pedllama` and `gualdagea2026quantized` are new to the short text (both in the long version). `nguyen2025vm14k`, `nguyen2026vihermes` and `tran2024vimedaqa` stay uncited.
- Table 3: 35 rows in three groups (30 before), with no "see S6" cell; the three results of judgment call 3 are rows of the table. Judgment call 2 (a fifth table) is still open, and so is judgment call 4, now marked by a bracketed TODO under Supplementary Material (16 open places, 15 before).
- Row 69 ("the practice message stays"): the sentence is now limited to the three models of the main study and carries the share named there. Row 76 and judgment call 5 ("fewer than a third"): see V9.
- Captions hold 643 words outside the count (507 after the cut); the caption of Table 3 has 226.

### Word counts per section after verification

| Section | After the cut | After verification | Change |
| --- | --- | --- | --- |
| Background | 278 | 321 | +43 |
| Objective | 79 | 79 | +0 |
| Methods: Design and registration | 146 | 143 | -3 |
| Methods: Reference standard | 67 | 67 | +0 |
| Methods: Foreign values and decoys | 110 | 112 | +2 |
| Methods: Main study | 109 | 69 | -40 |
| Methods: Extension study | 106 | 97 | -9 |
| Methods: Grading | 85 | 85 | +0 |
| Methods: Verification | 60 | 60 | +0 |
| Methods: Statistical analysis | 375 | 389 | +14 |
| Methods: Ethics | 25 | 25 | +0 |
| Results: Items and data quality | 144 | 144 | +0 |
| Results: Answers by condition | 159 | 165 | +6 |
| Results: Foreign values beyond the decoy | 177 | 191 | +14 |
| Results: Language and abstention | 114 | 119 | +5 |
| Results: Exploratory checks | 24 | 0 | -24 |
| Results: Extension | 84 | 84 | +0 |
| Discussion | 281 | 268 | -13 |
| Limitations | 342 | 346 | +4 |
| Conclusion | 84 | 85 | +1 |
| **Body, total** | **2849** | **2849** | **+0** |

By main heading, as printed by the script: Background and Significance 321; Objective 79; Materials and Methods 1047; Results 703; Discussion with Limitations 614; Conclusion 85. Abstract 273 of 300.

### For the author

1. V6: the descriptions of the two studies of cue effects are now in no file of the article or its supplement. Supplementary Appendix S1 can take them.
2. Table 3 keeps one table in three groups. Splitting it at the group headings gives five tables; that is allowed only if the summary table does not count toward the five (open point 4 of `configs/venue_jamia.yaml`).
3. The extension paragraph of the Results was edited before grading ("raised" to "changed"). If the project wants a decision entry for this, it belongs in `docs/DECISIONS.md`; this step did not write there.
