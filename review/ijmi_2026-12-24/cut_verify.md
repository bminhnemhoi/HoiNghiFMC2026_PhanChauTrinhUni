# Verification of the cut of 24 December 2026: findings and what was done

Written on 24 December 2026 by an AI agent (Claude, writer role). No person has checked this record, the findings or the changed text.

**Input.** Three AI reviewers (Claude) read the short manuscript `manuscript/jamia/main.md` after it had been cut from 3,984 to 2,849 body words (log: `review/ijmi_2026-12-24/cut_log.md`). Lens 1 compared the cut text with the committed text sentence by sentence and audited the placeholders; lens 2 checked statistics and registration; lens 3 read as a handling editor. They returned 47 findings: 1 blocker, 15 major, 31 minor. Each finding was checked against the committed text (`git show HEAD:manuscript/jamia/main.md`), the long version (`manuscript/main.md`), the appendices and `results/numbers.json` before anything was changed.

**Rules of the fix.** Every blocker and major finding is applied unless it is wrong; a minor finding is applied when it costs no words or saves words; the body stays at or below 2,850 words; no placeholder is added, renamed or given another meaning; no result digit is typed. Where findings conflict, the order is: correctness of a registered result, a limitation, reproducibility pointers, readability.

**Result.** Body 2,849 words before and after. Line numbers below are those of `manuscript/jamia/main.md` after verification (268 lines, CRLF). Every cut made to pay for a fix is logged in `cut_log.md`, section "Cuts made during verification" (rows V1 to V11).

| Severity | Findings | Applied | Applied in another form | Partly applied | Not applied |
| --- | --- | --- | --- | --- | --- |
| Blocker | 1 | 1 | 0 | 0 | 0 |
| Major | 15 | 9 | 3 | 1 | 2 (supplement files, outside this step) |
| Minor | 31 | 17 | 2 | 10 | 2 |

No finding was judged wrong as a whole. Five statements inside findings were not followed because a check contradicted them: L2-6 (count for the corrected H4 row), L2-1 (caption sentence on the grader of the exploratory rows), L3-3 (H4 "not interpreted at all"), L3-15 (optional abstract sentence) and L3-16 (2) (colon that would make a list exhaustive). Each is explained in its section.

## Lens 1: sentence-level comparison and placeholders

### L1-1 (blocker): Results, Answers by condition, line 118
- **Problem.** After the cut, "these paired differences were computed after the results were known" covered only the two retrieval differences; the two differences for the MoH cue, printed with intervals, had no post hoc label, and "descriptive" was gone (decision D101).
- **Evidence.** Committed Methods sentence covered all paired differences. The notes of `ctx.diff_a1_a0_vi.moh`, `ctx.diff_a1_a0_vi.fs`, `ctx.diff_a2_a1_vi.moh` and `ctx.diff_a2_a1_en.moh` in the registry all say descriptive, computed after the results were known. Confirmed.
- **Done.** Applied as proposed: "; all four paired differences were computed after the results were known and are descriptive." (+4 words).

### L1-2 (major): Discussion, paragraph 1, line 214
- **Problem.** The hedge "an upper bound" for the exact passage was dropped, and the two places the cut log named for it do not hold it.
- **Evidence.** Search of the long version and all appendices: no statement that the exact passage is an upper bound. Confirmed.
- **Done.** Restored: "and the exact passage, an upper bound, left few foreign values" (+3). Row 65 of the cut log corrected.

### L1-3 (major): Conclusion, line 230
- **Problem.** "supplying its text mostly did" widened the claim to retrieval, where the MoH share in English is under half (`ctx.a2_en.moh`, Table 2).
- **Evidence.** Confirmed in the registry: "mostly" holds for the exact passage in both languages, not for every text condition.
- **Done.** "supplying the exact passage mostly did" in the Conclusion (+1) and in the abstract (line 31).

### L1-4 (major): results that were in no supplement file (positive control, baseline, unattributed share)
- **Problem.** Ten placeholders removed by the cut are printed in no appendix, so the pointer to S6 was not true for them; two commercial-arm rows of Table 3 said "see S6" although appendix 6 sends the reader to the main text.
- **Evidence.** Grep by key over `manuscript/appendix/`: no `posctl.*` result key, no `gtfeng.pooled.*` key, no `h1.unattributed_share`. Confirmed.
- **Done, in another form.** The proposed fix edits `manuscript/appendix/appendix_6_statistical_analysis_plan.md`, which is not a file of this step, so the results were put where the reader of the short article finds them: Table 3, third group, lines 173 and 179 to 182 (all ten keys are back, each with its count). The pointer in the Methods to S6 for these results is gone (V1). The two commercial rows read "—". The paragraph that lens 1 drafted for appendix 6 §13 stays valid for the supplement build (all its keys exist).

### L1-5 (minor): Results, Language and abstention, line 192
- **Problem.** "The interval stayed above two after correction for misclassification" was a new verbal reading, true by a small margin only (`label_audit.h4_rr_corrected_ci`).
- **Evidence.** Neither the committed text nor the long version makes this reading. Confirmed.
- **Done.** The reading is removed; the sentence points to the row: "(corrected ratio: Table 3)". Merged with L2-4.

### L1-6 (minor): Results, Language and abstention, line 192
- **Problem.** The negative result of the certified layer was only implied by "only".
- **Evidence.** Long version line 345: Learn-then-Test "certified no coverage for either model in either group"; the variant without groups certified one model-language pair.
- **Done.** "certified no abstention threshold in either group; a registered variant without groups, computed later, certified one for one model in one language (Supplementary Appendix S6)" (+5). The groups are the agreement and disagreement groups defined for H4 in the Methods.

### L1-7 (minor): Discussion, paragraph 2, line 216
- **Problem.** "Audits ... should report" turned a suggestion into a norm.
- **Done.** Restored "We suggest that audits of national guidelines report both figures ..." (+2), paid by V5.

### L1-8 (minor): Methods, decoys, line 59
- **Problem.** The hedge "roughly for distance" on the comparator of the primary analysis was gone.
- **Evidence.** The other half of the caveat (familiarity) is in Limitations, line 224.
- **Done, minimum variant.** "its match rate estimates roughly how often an answer hits a comparable value by chance" (+1). The long variant (+9) did not fit.

### L1-9 (minor): population of the local-perturbation baseline
- **Problem.** The one exploratory result kept in the text named no population.
- **Done, in another form.** The Methods sentence the fix would amend was removed (V1). The population is in the row label of Table 3, line 181 ("among non-concordant single-value numeric answers of the H1 set"), with the count `gtfeng.pooled.n_items` in both baseline rows. Checked before using the count in the strict row: `results/gtfeng_dry_run/results.json` gives the same number of answers for the strict run as for the main run.

### L1-10 (minor): populations and a definition lost from captions and rows
- **Problem.** (1) attributable shares not said to be on the H1 set; (2) no reason why the last row of Table 2 has fewer items; (3) "tolerance" undefined.
- **Done.** (1) Row label, line 170: "in the H1 set". (2) Table 2 caption, line 122: "items with a usable exact passage". (3) Figure 1 caption, line 108: tolerance defined and "an answer matches a value within this tolerance". 0 body words.

### L1-11 (minor): readings and caveats that can return in cells and captions
- **Problem.** Six items: reading of the multiple-choice replication; multiplicity note; post hoc status of the commercial rows; grader accuracy on conflict items; "known errata" unexplained; Table 2 not labeled descriptive.
- **Done.** (1) Line 168: "smaller than H1; ... (...; includes zero) without flawed questions". (2) Caption, line 141: the rows of the third group "test no hypothesis and change no registered conclusion; their intervals and P values are not adjusted for multiplicity". (3) Caption: "The strict Δ by model, in the open models and in the commercial arm, was computed after the results were known." (4) Caption: accuracy on conflict items with `gvs.conflict_acc`, `gvs.conflict_lo`, `gvs.conflict_hi`. (5) Row label, line 150: "(among them, cases in which another current MoH document also gives the foreign value; missed before the freeze)", from the committed Methods sentence and appendix 3 §6. A first wording said "most often"; it was withdrawn, because this type (`errata.n_dr8`) is the largest among the errata but not a majority of `errata.n_atoms`. (6) Table 2 caption: "descriptive share of answers (... cluster-bootstrap CI), computed after the results were known". 0 body words.

### L1-12 (minor): Discussion, practice sentence, line 214
- **Problem.** The share of non-concordant retrieval answers that had the source passage in context was the caveat on the practice sentence, and it was cut; the advice to hospitals was cut too.
- **Done, partly.** The caveat is back inside the practice sentence with its placeholder (`rq2.incontext_err_share_vi`), see L3-4. The advice to hospitals was not restored: lens 3 advises against it (a study without clinicians should not instruct hospitals), and it costs 34 words.

### L1-13 (minor): three compressions
- **Done, partly.** (2) Limitations, line 226: "The study covers one country and the main study three four-bit models" (+2). (3) Limitations, line 222: "so builder and auditor may share errors" (wording of L3-17, +2).
- **Not applied.** (1) "whose units are guideline recommendations" (+2): costs words; "audit of guideline recommendations" (line 51) still names the unit.

### L1-14 (minor): summary points, left column
- **Done.** Point 1 says "large models"; point 3 says "counting every wrong answer that equaled another state's value" (lines 239 and 241). Outside the body count.

### L1-15 (minor): three wrong statements in the cut log
- **Done.** Rows 37, 51 and 65 of `cut_log.md` corrected in place, each marked "Corrected at verification".

## Lens 2: statistics and registration

### L2-1 (major): exploratory checks, Methods pointer and Results stub
- **Problem.** The S6 pointer reached the method but no result; the one exploratory check left in the body was the one that favors an excess under the strict rule, without population or test.
- **Evidence.** As L1-4. Confirmed.
- **Done, in another form (Option A without a fifth table).** The rows proposed for a new table stand in the third group of Table 3 (lines 169 to 182): share matching no recorded value, positive control (two rows), baseline with and without the strict rule, each with count, estimate, interval or P where a key exists. The Results subsection "Main study: exploratory checks" is removed (V2) and the Methods sentence moved (V1). A fifth table was not made: see L3-7.
- **Not followed.** The proposed caption sentence "Exploratory rows use the labels of the frozen grader" is true only for the two checks of the comparator; the commercial rows use the corrected grader. The caption says: "The two exploratory checks of the comparator ... were fixed before the main-study runs and use the labels of the earlier grader." "Before the main-study runs" replaces "before any output was opened" because pilot outputs had been opened earlier (appendix 6, line 62).
- **Needs a registry key.** The interval of the strict baseline excess (there is no `gtfeng.pooled.strict.e_ci`); the cell reads "—".

### L2-2 (major): Supplementary Appendix S6 defers to the long version
- **Problem.** Appendix 6 sends the reader to the long version's main text for what the short text now sends to S6 (draws and seed for H1, the three-way rule for the excess, the unweighted decoy rate, the H2 test, the extension).
- **Evidence.** Appendix 6, lines 6, 84 and 177; no appendix has an extension section. Confirmed.
- **Not applied in this step.** The fix is in the supplement files, which this step does not name. Done at no body cost: the H2 test and the number of discordant families are in Table 3 (line 153, `h2.test_text`, `h2.n_discordant_families`); the number of bootstrap draws is in the Table 3 caption (`design.bootstrap_b`); the Methods point to S6 for the tests and clusters of H2 to H4 (line 98); a bracketed TODO under Supplementary Material (line 258) says the appendices are still those of the long version. The body option (+10 words) was not taken. Open for the author: items (a) to (d) of the finding.

### L2-3 (major): post hoc results without their label
- **Done.** (a) As L1-1 (lens 1's wording, which names all four differences; no S6 pointer, because S6 does not hold them). (b) The sentence "The strict Δ differed between models" is replaced by "Table 3 adds the strict Δ by model (post hoc; Figure 3A) and two exploratory checks of the comparator; none changes a registered conclusion." (line 139, V3); the text no longer asserts a difference that no test compared. (c) Table 2 caption labeled descriptive and computed after the results were known.

### L2-4 (major): H4 with abstentions counted as errors, line 192
- **Problem.** The sentence said the interval reached below two; the ratio itself is below two.
- **Evidence.** `results/main_dr9/results.json`, fields `main.h4_crude_W` and `main.h4_mh_W` (both estimates below two), `main.h4_vi_only` (estimate above two, lower limit below). Registration line 1022: reported, not decisive. Confirmed.
- **Done.** "On the reference-labeled answers alone and in Vietnamese alone, the interval reached below two; when abstentions counted as errors, the ratio itself was below two (corrected ratio: Table 3)." (+5 with L1-6).
- **Needs a registry key.** The three secondary ratios with their intervals; no digit was typed.

### L2-5 (major): extension carrier sentence fixes a sign, line 196
- **Problem.** "raised ... by" would contradict a rule-chosen sentence if a shift is negative or zero (interpretation rules, section C).
- **Done.** "raised" is "changed" in both clauses. No placeholder added or removed; no bracketed sentence touched. The edit was made before any extension answer was graded; whether it needs an entry in `docs/DECISIONS.md` is for the author (this step did not write there).

### L2-6 (minor): Table 3, commercial rows and "see S6" cells
- **Done.** Caption and readings as proposed ("exploratory; post hoc; not a test of H1", lines 177 and 178). Answers cells: `h1.n_nonconcordant` for the attributable shares, `h1.n_atoms` items for the strict Δ by open model, `h3.n_atoms` items for the H3 rows by model, `label_audit.h4_ref_n` for the reference-labeled H4 row, "—" for the commercial and multiple-choice rows. No "see S6" cell remains; the caption says what a dash means.
- **Not followed.** `h4.n_answers` for the row "H4, corrected for misclassification": the stored corrected analysis has another number of answers than `h4.n_answers`, so the cell reads "—".
- **Needs a registry key.** Answer counts for the multiple-choice replication, the two commercial rows, "H3, Vistral-7B-Chat, corrected" and "H4, corrected".

### L2-7 (minor): H2 to H4 without test, cluster or pointer, line 98
- **Done.** "Supplementary Appendix S6 defines their tests and clusters and the exploratory checks." (+12, the same sentence that carries V1); "of Vietnamese answers" in H3 (+1). The optional "with the MoH named" for H2 is in the row label of Table 3 (line 153), at no body cost.

### L2-8 (minor): E4 and equal weights, line 100
- **Done, partly.** "the strict foreign share" (+1); Table 4, E4 cell: "Mean of the two family slopes: change in net strict foreign share of non-concordant answers per doubling of size" (Addendum 6 §4; no placeholder changed).
- **Not applied.** "Developers have equal weight." in the body (+4): costs words; the statement stands in the captions of Table 4 and Figure 4.

### L2-9 (minor): summary points omit H2, H3 and H4
- **Done.** The right column has a point for the two unsupported hypotheses (line 241) and one for the data-quality caveat (line 242); the extension slot moved to the end of the second point (still one occurrence). H4 is not in the summary (four points is the limit).

### L2-10 (minor): three caveats lost their wording
- **Done.** Multiple-choice reading (line 168); corrected Vistral-7B-Chat row: "AI reference labels; estimate above {{=0.05}}, lower limit below" (line 158); "an upper bound" (L1-2).

### L2-11 (minor): numbers without denominator or method
- **Done, partly.** Line 120: "of Vietnamese answers with the MoH named were concordant" (+1).
- **Needs a registry key.** The three intervals by decoy origin (the caption claims that only one includes zero; lens 2 confirmed it from stored results; appendix 6 prints the estimates only).
- **Not applied.** "(methods: Supplementary Appendix S5)" in Items and data quality (+4): costs words.

### L2-12 (minor): Figure 3 caption and cut-log row 51
- **Done.** Caption, line 186: the two exploratory steps "gave {{h1.ladder_slot_delta|en}} ({{h1.ladder_slot_ci|en}}) and {{h1.ladder_all_delta|en}} ({{h1.ladder_all_ci|en}})". Row 51 of the cut log corrected.

### L2-13 (minor): Table 3, row "Full population matches only"
- **Problem.** Addendum 4 §10(1) requires the AI-audited share of partial pairs that compare a different clinical concept beside this row.
- **Not applied: needs a registry key.** The share and its interval have no key (`errata.n_pair_concept` is a count of errata items of that type, not the audited share). Predates the cut.

## Lens 3: handling editor

### L3-1 (major): Background, novelty claim rests on a pointer
- **Problem.** The sentence that said what the closest clinical studies do was cut; two of them were cited for other points only.
- **Evidence.** Appendix 1, lines 11 and 15. Confirmed.
- **Done.** Line 39: "Clinical studies of foreign or outdated answers give examples or shares [...]; one benchmark sets an outdated option beside two distractors without comparing them [...]." Parenthesis in line 41 shortened to "(searches last updated in December 2026; Supplementary Appendix S1)" (V10). The sentence adds 23 words; with V10 the net is +21. All four keys are in `manuscript/references.yaml` with status ok.

### L3-2 (major): the supplement is that of the long version
- **Problem.** Appendix names, cross-references, vocabulary and the TRIPOD-LLM checklist follow the long version; no appendix covers the extension.
- **Evidence.** `manuscript/tripod_llm_checklist.md`, line 1; appendix 1, lines 3, 15 and 21; appendix 6, line 114. Confirmed.
- **Not applied in this step.** Supplement files are not files of this step. Done: a bracketed TODO under Supplementary Material (line 258; open places 15 to 16), and the three results that no appendix prints are in Table 3 (L1-4). Open for the author: the build list of the finding.

### L3-3 (major): Discussion, paragraph 3, line 218
- **Problem.** Eighty-nine words on three non-medical studies while H2 and H4 were not interpreted in the Discussion.
- **Done, partly.** Paragraph replaced: the reading of H2 against the study of language-driven defaults is back ("it neither replicates nor contradicts them", wording of appendix 1, line 19); the study of locale-dependent facts is one sentence; "Cue effects measured elsewhere are mixed" keeps both citations, so interpretation rule 3 is still met (V6, V7).
- **Not followed.** The proposed sentence on H4 was left out. The statement that H4 is not interpreted holds for the Discussion only: its practical reading is in the Results, line 192 ("The signal had little practical value: it flagged ..."), and in the abstract; the proposed sentence would repeat that sentence with the same placeholder at a cost of 13 words. The optional addition to the sentence on the neuroradiology study (+14) did not fit. For the author: whether the reading of H4 should move from the Results to the Discussion.
- **Note.** The descriptions of the two cue studies are now in no file of the article or its supplement (cut log, V6).

### L3-4 (major): practice claim, lines 214, 230 and 31
- **Problem.** Every bound on the "document" half of the message had been cut; "For practice" generalized from three models; "fewer than a third" rested on an interval that reaches above one third.
- **Evidence.** Registry: `ctx.a2_vi.moh`, `ctx.a2_en.moh`, `ctx.a3_vi.moh`, `ctx.a3_en.moh`, `ctx.a1_vi.moh_ci`. Confirmed.
- **Done.** (a) "In these three models, the prompt was the weaker safeguard and the document the stronger, although {{rq2.incontext_err_share_vi|en}} of non-concordant Vietnamese answers with retrieval (all items) had the source passage in context." (b) "an upper bound". (c) "the exact passage" in Conclusion and abstract. (d) "{{ctx.a1_vi.moh|en}} of Vietnamese answers on conflict items gave the MoH value" replaces "fewer than a third" (V9). The advice to hospitals stays out. The sentence is now limited to the three main-study models before the extension is graded, which is what interpretation rule line 33 asks for in one outcome; the author should check that this does not pre-empt the rule in the other outcomes.

### L3-5 (major): superseded values promised by the title, abstract line 27
- **Problem.** Title and abstract promised a result on superseded values that the article says it cannot give.
- **Done.** Abstract Results: "Superseded values could not be assessed: only {{ctx.n_superseded_on_record|en}} of the recommendations asked had one on record." Existing placeholder; abstract 273 of 300 words.

### L3-6 (major): why small open-weight models, line 41
- **Problem.** No reason for the model class, and nothing said that these are not the tools the surveyed students use.
- **Evidence.** Long version, line 69. Both keys in `references.yaml` with status ok.
- **Done.** "Institutions that cannot send queries off site can run small open-weight models on premises [@gupta2025pedllama; @gualdagea2026quantized]; these are not the chatbots many students use." (+22). It stands after the bracketed TODO so that "this claim" in the TODO still means the novelty claim.

### L3-7 (major): Table 3 unreadable as the main display
- **Problem.** Title "Registered results" over rows that are post hoc or exploratory; fifteen "see S6" cells; a long caption; "decoy checks S1 and S2" collides with the appendix names.
- **Done, as the fallback of the finding.** The split into two tables has a condition that cannot be met today: whether the summary table counts toward the five tables is unconfirmed (`configs/venue_jamia.yaml`, open point 4). One table is kept, with three group-heading rows (lines 145, 162, 169): registered tests and the analyses that qualify each decision; registered sensitivity analyses and replication of H1; descriptive, post hoc and exploratory results. Title: "Results of the main study". "The checks on decoy direction and on mirror decoys alone" replaces "S1 and S2". No "see S6" cell remains.
- **Not followed.** No Status column: the registered rows of the same table need the P column, the group heading and the Reading column carry the status of every other row, and a seventh column would not fit the page.
- **Left open.** The caption grew from 139 to 226 words (it took the definitions that make the rows readable). If captions count, or if the table may be split, the author decides; the group headings are the split points.

### L3-8 (minor): certified abstention terms, line 192
- **Done, partly.** "single-group variant" is gone ("a registered variant without groups"); "either group" now has an antecedent (the disagreement group of H4); the negative result is explicit (L1-6).
- **Not applied.** The proposed sentence (+8) and a Methods sentence on the certified layer: cost words. Learn-then-Test is still named only in the Results, with its citation and the pointer to S6.

### L3-9 (minor): exploratory checks, placement and stub
- **Done (the variant that saves 24 words).** Stub subsection removed, its three placeholders in the row "The same, strict" (line 182) with the excess; the Methods sentence is one clause in Statistical analysis (line 98); "does not change a registered conclusion" is in line 139 and in the caption. Table 3 is cited there, not in the Methods, to keep the order of first citation.

### L3-10 (minor): "foreign" undefined; tolerance
- **Done, partly.** Tolerance defined in the Figure 1 caption (L1-10).
- **Not applied.** The list of foreign sources "(WHO, US, European, UK and other international bodies)" (+8): costs words. The systems are listed in the long version (Table 1, line 57) and in appendix 3 (line 50). For the author when the extension sentences are known to fit.

### L3-11 (minor): grader failure reported only in a caption
- **Not applied.** The sentence in "Items and data quality" costs 11 words. The caption keeps the figures and now adds the accuracy on conflict items; the Methods (line 86) and the Limitations (line 222) state the failure in the body. The finding's concern stands and is larger now: captions hold 643 words (507 after the cut).

### L3-12 (minor): "The strict Δ differed between models", line 139
- **Done, in another form.** The claim of a difference is removed and the post hoc label is in the sentence (L2-3 b). The range by model is not printed in the text (+6); the three values are rows of Table 3 and marks of Figure 3A.

### L3-13 (minor): Extension study, rationale, line 67
- **Done, partly.** (a) to (c): "Three post hoc patterns in the main results by model prompted the hypotheses registered for other models: the strict excess varied between models, the MoH cue raised the share of MoH values little, and models with more MoH values gave foreign values in more of their non-concordant answers." (V4). The reading of the third pattern was checked against Addendum 6 §1 and agrees with it.
- **Not applied.** (d) A pointer to where the third pattern is shown by model, or "(not shown)": there is no such table in the supplement today, and "(not shown)" costs two words where one is free. For the author.

### L3-14 (minor): summary points, format and length
- **Done, partly.** Second point on the left shortened; the long right-hand point split in two; a point that no clinician checked the reference data added (line 242).
- **Not applied.** One row with a bullet list in each cell: a pipe table cannot hold a list in a cell, and a grid table breaks when the placeholders are rendered; the comment above the block says so and asks for bullet lists at typesetting. Plainer wording for "reproducible substitutions" and "the asked state's own records": conflicts with L1-14, which asks that the point repeat the Background sentence; the wording of the Background was kept. Cell lengths now (script rule): left 27, 18, 42; right 37, 60 (46 without the extension slot), 33, 30.

### L3-15 (minor): abstract, two telegraphic sentences, lines 23 and 27
- **Done.** "we measured how often this happens, whether it exceeds chance, and what reduces it."; "Disagreement between a model's answers signaled risk but flagged {{h4.disagree_share|en}} of answers."
- **Not followed.** The optional sentence "{{h1.pi_d|en}} [of answers matched] the decoy": π_d is a weighted share (each decoy match multiplied by the item's number of foreign values, line 94), so the sentence would misstate it.

### L3-16 (minor): five ambiguous places in the Methods
- **Done.** (1) Line 59: "the conflict items that had a usable question and an acceptable decoy and had not served to validate the grader" (+1). (2) Line 51: two sentences, "Addenda record the deviations declared before any main-study output, among them ... Supplementary Appendix S8 lists every change, including later ones." (V11). (4) Line 67: "two medical fine-tunes of Gemma, reported descriptively (Table 1)".
- **Not followed.** In (2) the proposed colon would make the two named deviations the whole list; "among them" was kept because appendix 8 lists more.
- **Not applied.** (3) the tense of the grader sentence (+2) and (5) the decoy defined in the Objective (+6): cost words. The abstract defines the decoy.

### L3-17 (minor): four phrases in Limitations, Discussion and Results
- **Done.** (1) "so builder and auditor may share errors" (line 222). (3) The transition "For other audits, this dependence matters:" is cut (V5), so no pronoun reaches over the extension bracket. (4) "so many non-concordant answers reflect missing knowledge" (line 120).
- **Not applied.** (2) "values that a model did take from a foreign guideline" (+4): costs words; the sentence keeps its hedge ("the truth may lie between").

### L3-18 (minor): registered title
- **Done.** Lines 5 and 6 copied from the long version (title page, outside the body). The second line keeps the internal wording "human gate HGM2"; the author may reword it before submission.

### L3-19 (minor): cut log, rows 10 and 51
- **Done.** Both rows corrected in place. The Figure 3 caption gives the two values with intervals (L2-12), so it needs no pointer to S1.

## Needs a registry key (no digit was typed)

1. H4, secondary analyses: the ratio in Vietnamese only and the two ratios with abstentions counted as errors, each with its interval (fields `main.h4_vi_only`, `main.h4_crude_W`, `main.h4_mh_W` of `results/main_dr9/results.json`). For S6 §13 or rows of Table 3.
2. The three intervals of Δ by decoy origin (the Table 3 caption makes a claim about them).
3. The AI-audited share of partial pairs that compare a different clinical concept, with its interval (Addendum 4 §10(1)), for the row "Full population matches only".
4. Answer counts for five rows of Table 3 that read "—": multiple-choice replication; strict Δ of the two commercial models; "H3, Vistral-7B-Chat, corrected for misclassification"; "H4, corrected for misclassification".
5. The interval of the strict excess of the local-perturbation baseline.

## Open questions for the author

1. Does the summary table count toward the five tables or the 3,000 words, and do captions count? Captions hold 643 words; the caption of Table 3 has 226. The answer decides whether Table 3 is split at its group headings.
2. The supplement of the short article has to be built (L2-2, L3-2): names S1 to S8, cross-references, a glossary line, the TRIPOD-LLM checklist mapped to the short headings, an extension section in S6 with the table that rule G of the interpretation rules requires, the H1 details, the unweighted decoy rate.
3. The descriptions of the two cue studies (`arif2026culture`, `arora2026disco`) are in no file of the article or its supplement; S1 can take them.
4. Three edits touch extension text before grading: "raised" to "changed" twice (line 196), "strict" in the E4 sentence (line 100) and the E4 cell of Table 4. They follow Addendum 6 and the interpretation rules; an entry in `docs/DECISIONS.md` is the author's decision.
5. The practice sentence is limited to the three main-study models now (L3-4); check it against interpretation rule line 33 once the extension is graded.
6. Minor findings not applied for lack of words, in the order I would restore them if the extension sentences leave room: grader accuracy in the Results (+11), list of foreign sources (+8), "Developers have equal weight." (+4), "(methods: Supplementary Appendix S5)" (+4), decoy defined in the Objective (+6), "values that a model did take" (+4), the unit of analysis (+2), tense of the grader sentence (+2).
7. Where the third pattern behind E4 is shown by model (L3-13 d), and whether the reading of H4 moves to the Discussion (L3-3).
8. The second line under the title names "human gate HGM2" (internal wording).
9. Open before the cut and still open: the reading of Nguyen and Nguyen (ICIIT 2026) for the novelty claim, ethics exemption, ORCID iDs, funding, CRediT roles, the journal's policy on AI use, the Zenodo DOI, the postal address.

## Final counts

`scripts/build_jamia.py --check` (exit 0): body words 2849 / 3000; abstract words 273 / 300; tables 4 / 5; figures 4 / 4; Background and Significance 321; Objective 79; Materials and Methods 1047; Results 703; Discussion 614; Conclusion 85; placeholders without a value 29; open places (bracketed TODO or sentence awaiting a result) 16.

`python -m vnsoc.numbers verify` (exit 1, as before the fix): 34 issues, all of them `ext.*` placeholders in `manuscript/jamia/main.md`; 1997 numbers in the registry; no hand-typed number reported.

| Section | After the cut | After verification |
| --- | --- | --- |
| Background | 278 | 321 |
| Objective | 79 | 79 |
| Methods: Design and registration | 146 | 143 |
| Methods: Reference standard | 67 | 67 |
| Methods: Foreign values and decoys | 110 | 112 |
| Methods: Main study | 109 | 69 |
| Methods: Extension study | 106 | 97 |
| Methods: Grading | 85 | 85 |
| Methods: Verification without clinicians | 60 | 60 |
| Methods: Statistical analysis | 375 | 389 |
| Methods: Ethics | 25 | 25 |
| Results: Items and data quality | 144 | 144 |
| Results: Answers by condition | 159 | 165 |
| Results: Foreign values beyond the decoy | 177 | 191 |
| Results: Language and abstention | 114 | 119 |
| Results: Exploratory checks (removed) | 24 | 0 |
| Results: Extension | 84 | 84 |
| Discussion | 281 | 268 |
| Limitations | 342 | 346 |
| Conclusion | 84 | 85 |
| **Body** | **2849** | **2849** |

Outside the count: captions 643 words (Table 1, 15; Figure 1, 131; Table 2, 52; Figure 2, 27; Table 3, 226; Figure 3, 98; Table 4, 12; Figure 4, 82); Table 3 has 35 data rows in three groups; the summary block has three points on the left and four on the right.

Placeholders: 237 distinct keys (241 in the committed text, 210 after the cut). Fifteen of the 31 that the cut removed are back; twelve existing registry keys are new to the short text, all in tables or captions (list in `cut_log.md`). Unfilled: 29 distinct `ext.*` keys in 34 places, the same as before the fix. No key was added, renamed or given another meaning.

Citations: 26 keys cited, all in `manuscript/references.yaml`. Three carry the status "needs_human_check" from before this step: `moh2024tb`, `who2024tpt`, `nguyen2023vistral`. The keys cited again or new to the short text (`epstein2026ausclinbench`, `zhou2026localization`, `turksayar2026cirse`, `guan2026temporal`, `gupta2025pedllama`, `gualdagea2026quantized`, `wang2026jurisdictional`) have the status ok in `manuscript/citations_verified.json`.

## Not done in this step

- `scripts/verify_citations.py` was not run (it calls outside services, which this step forbids); the statuses above are those already stored.
- `make verify` and the test suite were not run (forbidden in this step); only the two checks above were run.
- No supplement file was edited (`manuscript/appendix/`, `manuscript/tripod_llm_checklist.md`).
- Nothing was committed or pushed. No model was run. No file of extension answers was opened.
- Protected content was not cut: every registered result, limitation, deviation statement, the statement that no physician reviewed the data, the statement on AI verification, the D108 limitation sentence and every bracketed extension sentence are in the text (one slot moved inside the summary block; none was reworded).
