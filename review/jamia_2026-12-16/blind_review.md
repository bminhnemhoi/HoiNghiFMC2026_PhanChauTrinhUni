# External review for JAMIA (Research and Applications)

Manuscript: "Whose Standard of Care? Foreign and Superseded Guideline Values in the Answers of Small Open-Weight Language Models..."
Read: `frozen/rendered.md` and figures 1 to 3. No other project file was opened. The reviewer is an AI model (Claude), not a physician or a human editor, and belongs to the model family that built and audited the items, so it shares the correlated-error risk raised in M3.
Where I inferred something from the arithmetic in the text or by eye from a figure, I say so; the authors must check it against their data.

---

## Step 1. Cold read (title and abstract only)

**Message as I understood it.** Small open-weight models told to follow Vietnamese Ministry of Health (MoH) guidelines still give foreign guideline values, apparently more often than chance, but that excess shrinks to something indistinguishable from zero under a stricter count. Giving the model the exact passage removes most foreign values; naming the authority does not help.

**Terms used without explanation**
- "MoH cue", "retrieval", "the exact passage" (passage of what?)
- "similarly distant" (from what?)
- "without values the MoH uses elsewhere" (elsewhere in what?)
- "Audited precision of foreign labels", "decoy sensitivity" (sensitivity of what to what?)
- "superseded" (appears in the results, not in the objective)
- "label-free disagreement signal" (disagreement between what?), "flagged"
- "strict excess" (the word "strict" has not been introduced)
- "plausible data errors"

**Questions it leaves**
1. What share of answers gave the MoH value? This is the first thing a reader wants and the abstract never says it.
2. What was the rate with no cue? The conclusion is about the cue, but no comparison for it is given.
3. Is "22.5% to 2.3%" measured on the 242 recommendations? The abstract implies so. The body says it is not.
4. If the excess is 0.110 under one count and 0.030 under another, which one do the authors believe?
5. Why mention a signal that flags 92.5% of answers?
6. How often were superseded values given? The title promises them.

**Does the body deliver?** Partly.
- It delivers the decoy test, the fragility of its result and the effect of the passage, and it is unusually candid.
- It does not deliver on superseded values: 0.1% of answers, without the number of items that could have shown one.
- It does not say how often answers were right with no cue, with retrieval or with the passage.
- The abstract describes one item set (242); half of its results come from another.

---

## Step 2. Review

### Summary

The authors extract single checkable values from 25 current MoH guidelines, link them to values in foreign guidelines and superseded MoH documents, and ask three 7–8B models for the value under four conditions. The new element is a decoy fixed before the runs, meant to estimate how often a wrong answer would hit a foreign value by coincidence. The registered primary contrast is positive (0.110). It falls to 0.030, with an interval that includes zero, when values the MoH uses elsewhere are not counted, and it would not survive the number of false conflicts the authors' own checks allow. Supplying the passage cuts foreign values to 2.3%. A registered extension to nine models, on the same items, is running.

### Strengths

1. The question is right for informatics: not "how often is the model wrong" but "whose value did it give instead".
2. A chance comparator frozen before the runs is a real improvement over counting matches.
3. The wording rule for discordant analyses was fixed in advance and then obeyed at the authors' cost. Few papers do this.
4. Failed quality criteria are reported in the main text, not hidden.
5. The absence of clinicians is stated plainly, including for the co-authors.
6. The extension is labeled as prompted by the data, was registered before the runs and has sentences chosen by fixed rules.
7. The 0.266 versus 0.149 comparison is a useful, transferable lesson about measurement.

### Weaknesses

#### Fatal (the paper cannot be accepted until these are resolved)

**F1. Nobody with clinical competence has checked that the conflicts are conflicts.**
- Location: "No physician reviewed the items, foreign values, decoys, questions or grades." and, only in Limitations, "they agreed poorly on whether populations matched (κ = 0.07)".
- Why it matters: the primary outcome exists only if the MoH value and the foreign value apply to the same patients. The agents that judged this agreed barely above chance, so the pairing precision of 0.900 rests on a judgment the paper itself shows to be unreliable. The paper then says 19 false conflicts could overturn H1 and 70.0 cannot be excluded. It is therefore allowed to claim a measurement method and a description of model output, not a finding about foreign standards of care.
- Smallest fix: **new work.** Two physicians independently review the 242 pairs, blinded to model output, for same population, same parameter and clinically meaningful difference; then rerun H1 and E1 on the confirmed pairs. If all 242 are not possible, review the most influential conflicts plus a random sample.
- Interim fix: **rewriting.** Put κ = 0.07 next to the 0.900 in Results, with the raw percent agreement, because κ can be low when nearly all pairs are rated "match".

This is fatal for a clinical claim and major for a methods claim. Everything else can be repaired from existing data.

#### Major

**M1. The H1 set is never defined, and the denominators change silently.**
- Location: "The corpus yielded 15,625 verified items, of which 752 were conflict items. The H1 set held 242 items in 191 families from 23 guidelines."
- The Methods define a conflict item and say "Each conflict item also carries one decoy". Nothing says how 752 became 242. This is the primary analysis set of a registered study.
- The set behind "Over all conflict items" also looks smaller than 752. Table 2 gives n = 1,752 for H3, which is 584 items for each of three models (my arithmetic).
- "Of non-concordant answers, 0.266 matched a named foreign or superseded source" does not say which set. The percentages for all conflict items, given just before it, imply about 0.34 (22.5 of 66.9). A reader will think one of the two is wrong.
- The abstract ties every result to 242 recommendations although "22.5% to 2.3%" comes from the larger set.
- Smallest fix: **rewriting plus a count from existing data.** One sentence of selection rule, a flow line 15,625 → items with a foreign value → 752 → asked → 242 with the reason at each step, and a unit for "n" in Table 2.

**M2. The decoy does not measure chance alone.**
- Location: "If a model merely scatters around the MoH value, it should hit the decoy about as often as a foreign value."
- (a) The decoy is matched on kind, unit and distance. Nothing is said about roundness, direction or how familiar the number is as a clinical value. Foreign values are by construction values that appear in medical text; decoys by construction are not. Δ therefore tests "documented versus undocumented value". The Limitations admit this ("a model that prefers any value seen in medical text would behave in the same way"), but the Methods sentence and the phrase "exceeds chance" in the abstract do not.
- (b) One decoy per item is a noisy estimate, and the distance is matched only to the nearest foreign value. Items with several foreign values multiply one 0/1 decoy result by that number.
- (c) The Methods do not say who chose the decoys. The Acknowledgments say Claude proposed "some decoys".
- (d) The record of foreign values recovered 38.9% of known values, so some decoys may be real foreign values. This lowers Δ, and the reader should be told.
- Smallest fix: **rewriting** of the claim ("more often than an undocumented value at the same distance"), plus **analysis on existing data**: compare decoys and foreign values on roundness, direction and frequency in the MoH corpus, and repeat Δ with several eligible decoys per item drawn by code and scored on the stored answers. Label it exploratory.

**M3. AI built the items, AI audited them, and AI produced the reference labels that correct the grader.**
- Location: "Two blinded passes of Claude agents and an AI adjudicator replaced checks that the protocol had assigned to people."
- Intervals such as 0.903 (0.817–0.957) show sampling error only, not shared error between builder and judge. The misclassification-corrected Δ of 0.120 inherits the same problem, so it is not an independent correction.
- Smallest fix: **rewriting** ("agreement with AI reference labels", not "precision" or "sensitivity", at first use), plus **modest new work**: a person checks a random sample of label assignments. Comparing a value in an answer with a recorded value needs no physician, so the student co-authors can do this; the returned files mentioned in the bracket would serve.

**M4. The strict analysis is not explained well enough to carry the conclusion, and the extension inherits it.**
- Location: "the *symmetric strict* analysis, which withdraws foreign and decoy matches equal to an MoH value of the same parameter elsewhere".
- In Table 2, n stays at 726. So withdrawn matches seem to be scored as zero while their items stay in the denominator (my reading). If so, the strict Δ shrinks mechanically. A withdrawn match is ambiguous, not shown to be non-foreign, so strict Δ is closer to a lower bound than to a better estimate.
- The paper does not report the strict π_f and π_d or how many foreign and decoy values the rule makes ineligible. If it removes many foreign values and few decoys, "symmetric" refers to the rule, not to its effect.
- Figure 2B contradicts what the reader takes from the text. Two still wider exclusions give intervals that exclude zero (by eye about 0.03 and 0.02). The text never mentions them.
- Smallest fix: **analysis on existing data.** Report strict π_f and π_d, the number of ineligible values on each side, and Δ restricted to pairs eligible on both sides; describe Figure 2B in Results. State why E1 uses the strict Δ, and report the registered Δ beside E1.

**M5. The main practical result has no interval, no correctness rate and a thin comparison.**
- Location: "foreign or superseded answers made up 20.5% without a cue, 22.5% with the MoH cue, 8.7% with retrieval and 2.3% with the exact passage".
- The abstract's conclusion rests on these contrasts, yet no interval is given for any of them or for the cue effect.
- The share of answers giving the MoH value is reported only with the cue. A reader cannot tell whether foreign values were replaced by right answers or by other wrong ones. Figure 3 suggests that 5% to 13% of Vietnamese answers remain unattributed with the exact passage.
- The exact passage contains the answer. This condition tests reading, and is an upper bound, not an intervention a hospital can deploy.
- The text does not say whether the retrieval and passage prompts also named the MoH.
- Smallest fix: **analysis on existing data.** Add a small table with MoH value, foreign, superseded, unattributed and no value for A0 to A3, each with a cluster interval, plus the paired differences A1−A0, A2−A1 and A3−A1. To stay within four tables, move Table 4 to the supplement, since Figure 4 shows most of it.

**M6. The exploratory checks are read too favorably.**
- Location: "When the foreign guideline was named, the open models stated its value in 20.9%".
- The "positive control" has no baseline in the text. In the H1 set the models gave a foreign value in 0.186 of answers when asked for the MoH value. If naming the foreign guideline gives 20.9%, naming may have moved almost nothing. That would be a failed positive control: the models may not hold the foreign value at all.
- "On the pairs of model and item where they did, Δ under the MoH cue was 0.526" selects on the outcome. A model that ignores the cue gives the same answer to both prompts, so selecting foreign answers under one prompt yields foreign answers under the other. "Models that held a foreign value" is not shown.
- Recurrence across models (38.1% vs 14.6%) is also what item difficulty or a familiar round number would produce.
- The local-perturbation baseline perturbs wrong answers and so includes implausible values. Beating it is easier than beating the decoy. It should not be used to soften the strict result.
- Smallest fix: **analysis on existing data** (rate of the same foreign value without a cue and with the MoH cue, for the same items) and **rewriting** of the interpretation.

**M7. The registered test is anticonservative, and this appears only in Limitations.**
- Location: "The simulated type I error of the registered H1 rule was above its nominal level of 0.025: 0.037 as registered and 0.076 if items depend on each other within whole guidelines."
- E1 uses the same rule ("Intervals and tests follow the H1 rules"), so the extension starts with a known inflation.
- "power at the registered modest effect was 0.594 for H1 and 0.070 for H2" gives no effect size. A test with power 0.070 cannot inform anyone, and n = 147 suggests about 49 items (my arithmetic).
- Smallest fix: **rewriting** (move the type I error to Methods, give the effect sizes), plus **analysis on existing data**: report E1 with guideline-level clusters beside the registered interval.

**M8. The extension cannot settle what the main study left open, and the text does not say so.**
- Handling so far is honest: reuse of items, data-driven hypotheses and no pooling are all stated.
- New models on the same 242 items replicate across models, not across items. Any false conflict or unlucky decoy is carried over in full.
- More models will narrow the interval only if they err independently, and the paper's own recurrence result says they do not. The strict interval in the main study has a half-width of about 0.05. An E1 interval that includes zero would be uninformative, and the paper gives no power or smallest detectable effect for E1 to E4.
- The models are not fully "outside the main study". Qwen3.5 succeeds Qwen3. To my knowledge Sailor2 was built from Qwen2.5 and Vistral from Mistral, whose developers also appear in the extension. Table 1 should name base models.
- E4 fits a slope through six models in two families. It describes those families, not scaling.
- The 10-point margin of E2 is not justified.
- Smallest fix: **rewriting** now (replication across models, not items; expected precision; reason for the margin), before results are known if possible. A small set of new conflict items would be the proper **new work**.

**M9. The title promises superseded values and the results contain almost none.**
- Location: "22.4% a foreign value, 0.1% a superseded value".
- Figure 1 says 66 of 15,625 atoms carry a superseded value. A rate of 0.1% over all conflict items is meaningless without the number of asked items that had one.
- If the registered title must stay, say in Results and Discussion that the study gives essentially no information on superseded values. Title and text also say "small" while the extension goes to 27 billion parameters.
- Smallest fix: **a count from existing data, and rewriting.**

**M10. The commercial arm is reported selectively and is circular.**
- Location: "the registered Δ was 0.202 (0.134–0.271) for Claude Sonnet 5.5 and 0.202 (0.130–0.274) for Claude Haiku 5.5".
- Only the registered Δ is given, after the paper has argued that it must be read with the strict one.
- Claude also proposed the foreign values and some decoys. An item enters the set partly because Claude knew a foreign value for it. The text mentions only that Claude wrote the questions.
- Smallest fix: **analysis on existing data** (strict Δ) and one sentence; or move the arm to the supplement.

#### Minor

- **m1. H4 is partly built into its definition.** One trigger is "no cited passage contains the value"; a value absent from the MoH passages is unlikely to be the MoH value. The signal flags 92.5% of answers. Shorten this part, and move the certification sentence ("certified one of 6 model–language pairs... in 60.0% of redrawn splits") to the supplement: neither the risk level nor the splits are explained.
- **m2. H3 is phrased so that the good result reads as failure.** Say directly that the interval lay below 0.05 for two models and included it for Vistral. Table 2 should show the intervals, not "in text".
- **m3. Known errors.** The errata analysis has 681 answers instead of 726, which suggests 15 of 242 items were dropped for known errors (my arithmetic). State what was wrong and when it was found.
- **m4. "70.0 false conflicts" is unexplained** and should be an integer. It looks like the sum of the two lower confidence limits applied to 242 items; say how it was obtained.
- **m5. Interval method.** Three methods are required to agree; the text does not say which one is printed.
- **m6. Same figure twice.** 38.9% is both the recall of foreign values and the share of questions answered by the certified system. Please verify that one was not copied.
- **m7. Illustrative item.** The foreign value is "no lower limit", recorded as 0; the US and the 2020 WHO values equal the MoH value; the tolerance of 1 year makes "1" and "3" concordant. It shows a WHO update rather than a foreign standard. The choice by rule is good, but add a second, ordinary example (a dose or a threshold) in the supplement.
- **m8. English questions.** The foreign share under the MoH cue looks slightly higher in English in all three models (Figure 2A), although US values are not. State this so that H2 is not read as "language does not matter".
- **m9. Retrieval.** "better search alone would not remove them" is right but one-sided. 17.2% of Vietnamese questions lacked the source passage and gave 32.8% of non-concordant answers, so a missing passage roughly doubled the risk if both figures share a denominator. The figure 67.2% should appear in Results before the Discussion uses it.
- **m10. Multiplicity of exploratory results.** One sentence should say that exploratory P values and intervals are unadjusted.
- **m11. Significance.** On control items only 39.1% of answers were concordant. The models mostly do not know the values, which limits what "whose standard" can mean for them. This belongs in the Discussion as well as Results.
- **m12. Foreign versions.** Say whether foreign values had to be current or could also come from older foreign guidelines.

### Practical recommendations

The sentence "the prompt is the weaker safeguard and the document the stronger one" is useful and supported. "A hospital that deploys a small local model should invest in retrieval" goes too far: no hospital, user or clinical task was studied, and the strongest figure comes from an exact passage that was handed to the model. The advice to measure two things separately (was the passage found, was it followed) is the best practical sentence in the paper. The teaching suggestion has no evidence behind it; keep it to one clause or drop it.

### Can the methods be reproduced from the text?

Not from the main text alone; I cannot judge the supplement. Missing: selection of the H1 set; how the foreign values were collected; the tolerance rule (even one line); the retriever and its index; whether A2 and A3 named the MoH; inference software; temperature of the five samples; which Claude model did the extraction and audits; audit sampling; number of bootstrap draws; a breakdown of the 78,360 requests. One sentence each on the H1 set, foreign values, tolerance and retriever belongs in the main text.

### Jargon load, and where the reader gets lost

Four code systems run in parallel: A0–A3, H1–H4, E1–E4 and, in the figures, L1–L6, plus DR6, RQ1–RQ4, N1 and k_i. Two readings of Δ, three names for one analysis ("symmetric strict", "strict rule", "strict analysis"), π_f and π_d come on top. Suggestions:
- Use words for conditions in running text: "no cue", "MoH named", "retrieval", "exact passage". Keep A0–A3 for Methods and tables.
- Use one name, "strict", after one full definition.
- Give H2–H4 and E1–E4 a short name at each use ("H3, residual deviation with the passage").
- Remove L-codes, DR6, RQ, N1 and "atoms" from the figures.

I got lost at three points: (1) the H1 paragraph of "Statistical analysis", where seven ideas follow one another; (2) the second half of the second paragraph of the main results, from "Nor was H1 robust"; (3) the paragraph on abstention.

---

## Step 3. Language and form

### Exact replacements

Numbers are unchanged; R2 adds two figures that the body already reports (31.1% and 20.5%). Items marked CHECK contain a fact the authors must confirm.

**Abstract**

The three paragraphs below replace the current ones as wholes, so that the abstract stays within 250 words. They drop the audited precision and decoy sensitivity, which nobody can interpret in an abstract, and the warning signal, which flags nearly every answer. They add the rate with no cue and the share of MoH values, and separate the 242 items from the larger set.

R1
OLD: **Materials and Methods:** In this preregistered audit, 242 recommendations on which a named foreign guideline differs from the MoH guideline each carried a decoy: a similarly distant value that no recorded source gives. Three open-weight models (7–8 billion parameters) answered with an MoH cue, retrieval or the exact passage. The primary hypothesis was that foreign matches exceed decoy matches. A registered extension tests {{ext.n_core|en}} other models (4–27 billion). Code and artificial intelligence, not clinicians, checked reference values and labels.
NEW: **Materials and Methods:** In this preregistered audit, three open-weight models (7–8 billion parameters) answered with no cue, the MoH named, retrieved passages or the exact passage. In the primary analysis, 242 recommendations on which a named foreign guideline differs from the MoH guideline each carried a decoy: an undocumented value about as far from the MoH value. An extension tests {{ext.n_core|en}} other models (4–27 billion) on the same items. Code and artificial intelligence, not clinicians, checked values and labels.

R2 (CHECK that "all conflict items" names the right set; see M1)
OLD: **Results:** Foreign matches exceeded decoy matches by 0.110 (95% CI 0.051–0.167), but by 0.030 (−0.022 – 0.079) without values the MoH uses elsewhere. Audited precision of foreign labels was 0.903; decoy sensitivity was 1.000. With the exact passage, foreign or superseded answers fell from 22.5% to 2.3%. English questions did not yield more US values (inconclusive). A label-free disagreement signal flagged 92.5% of answers, with 3.98 times the risk of a non-MoH value. In the extension, the strict excess was {{ext.e1.est|en}} ({{ext.e1.ci|en}}).
NEW: **Results:** With the MoH named, foreign matches exceeded decoy matches by 0.110 (95% CI 0.051 to 0.167), but by 0.030 (−0.022 to 0.079) without values the MoH uses elsewhere. Across all conflict items in Vietnamese, 31.1% of answers with the MoH named gave its value. Foreign or superseded values made up 20.5% with no cue, 22.5% with the MoH named and 2.3% with the exact passage. English questions did not yield more US values (inconclusive). In the extension, the stricter excess was {{ext.e1.est|en}} ({{ext.e1.ci|en}}).

R3
OLD: **Discussion:** Evidence for a foreign-specific excess in the three models depends on how values the MoH uses elsewhere are treated, and is not robust to plausible data errors. [One sentence on the extension, by the fixed rules.]
NEW: **Discussion:** The excess depends on how values the MoH uses elsewhere are counted, and errors in the recorded conflicts could overturn it. [One sentence on the extension, by the fixed rules.]

(R4 to R8 are not used.)

**Background and objective**

R9
OLD: This risk is documented. When no jurisdiction is stated,
NEW: When no jurisdiction is stated,

R10
OLD: For US Medicaid thresholds, crediting every wrong answer that equaled another state's value gave three to five times more reproducible substitutions than checking the asked state's own records first [@feng2026rightnumber];
NEW: In a study of US Medicaid thresholds, counting every wrong answer that equaled another state's value gave three to five times as many apparent substitutions as first checking whether the asked state itself used that value [@feng2026rightnumber];

R11
OLD: and whether a label-free disagreement signal can support abstention.
NEW: and whether disagreement between a model's own answers can show when it should not answer.

**Methods**

R12 (the claim the decoy can carry)
OLD: If a model merely scatters around the MoH value, it should hit the decoy about as often as a foreign value.
NEW: If wrong answers merely scatter around the MoH value, they should hit the decoy about as often as a foreign value. The decoy controls for distance, not for how familiar a number is in medical text.

R13 (CHECK that only the decoy share is weighted, as the legend of Figure 2 suggests)
OLD: With π_f the share of answers labeled foreign and π_d the share matching the decoy, weighted by the number of distinct foreign values of the item, H1 states that Δ = π_f − π_d > 0.
NEW: Let π_f be the share of answers labeled foreign and π_d the share matching the decoy. Because an item can have several foreign values but only one decoy, each decoy match is multiplied by the item's number of distinct foreign values. H1 states that Δ = π_f − π_d > 0.

R14
OLD: the *symmetric strict* analysis, which withdraws foreign and decoy matches equal to an MoH value of the same parameter elsewhere; corrected errata; and items with one foreign value.
NEW: the *strict* analysis, in which a foreign or decoy match does not count if the MoH gives that value for the same parameter elsewhere, such as for another population; items with known errors corrected; and items with one foreign value.

R15
OLD: H3, that with the exact passage the rate of foreign or superseded answers stays above 0.05 in at least two models;
NEW: H3, that even with the exact passage more than 0.05 of answers are foreign or superseded in at least two models;

R16
OLD: Because these patterns came from the data, we registered them as hypotheses for models outside the main study.
NEW: Because these patterns came from the data, we registered them as hypotheses for models outside the main study. The items are the same, so the extension tests whether the patterns hold across models, not across items.

**Results**

R17
OLD: Quality, as judged by AI audits, fell short of several registered targets.
NEW: In AI audits, data quality fell short of several registered targets.

R18
OLD: Nor was H1 robust to extraction and pairing error: by a registered rule, it would be overturned if the 19 most influential conflicts were false, and our data checks cannot exclude 70.0 false conflicts.
NEW: Nor was H1 robust to errors in extraction and pairing. Under a registered rule, it would be overturned if the 19 most influential conflicts were false, and our checks cannot exclude as many as 70.0 false conflicts.

R19
OLD: Correction for misclassification gave 0.120 (0.066–0.177), and H1 was not shown to be insensitive to grader error.
NEW: Correction for misclassification gave 0.120 (0.066–0.177), but the registered check could not show that H1 withstands grader error.

R20 (CHECK the set)
OLD: Of non-concordant answers, 0.266 matched a named foreign or superseded source, 0.149 in the strict analysis, and 0.734 matched none.
NEW: Of the non-concordant answers in the H1 set, 0.266 matched a named foreign or superseded source (0.149 in the strict analysis) and 0.734 matched none.

R21 (no interval is given for the comparison)
OLD: Context mattered more than the cue. Over all conflict items in Vietnamese,
NEW: Over all conflict items in Vietnamese,

R22
OLD: The signal had little practical value, because it flagged 92.5% of answers, and for the two models in which the certified layer could be built, Learn-then-Test certified no coverage in either group. A registered comparator without groups certified one of 6 model–language pairs (Sailor2-8B-Chat (Vietnamese), 38.9% of questions answered), in 60.0% of redrawn splits (Supplementary Appendix S6).
NEW: The signal had little practical value, because it flagged 92.5% of answers. Certified abstention built on it allowed no answers in either group for the two models in which it could be built (Supplementary Appendix S6).

R23
OLD: models that held a foreign value often gave it when asked for the MoH value.
NEW: on these pairs, selected because the foreign value was given, the model often gave the same value when asked for the MoH value.

R24
OLD: are single samples at the provider's default decoding, on questions written by Claude agents, and are not directly comparable with the open models.
NEW: are single samples at the provider's default decoding. Claude agents also wrote the questions and proposed the foreign values, so these results are not directly comparable with those of the open models.

**Discussion and conclusion**

R25
OLD: Three findings stand out. First, telling a small model
NEW: Telling a small model

R26 (goes with R25)
OLD: Second, supplying the exact passage removed most of those values. Third, whether the foreign values exceed chance depends on what counts as foreign.
NEW: Supplying the exact passage removed most of those values. Whether foreign values exceed the decoy rate depends on what counts as foreign.

R27 (goes with R25; the findings are no longer numbered)
OLD: The third finding is a warning about method as much as a result about models.
NEW: The dependence on what counts as foreign matters for other audits too.

R28 (0.266 includes superseded values)
OLD: A study that counts every match with a foreign guideline as evidence of a foreign default would report 0.266 of non-concordant answers as attributable; the strict analysis gives 0.149.
NEW: A study that counts every match with a foreign or superseded guideline would attribute 0.266 of non-concordant answers to such a source; the strict analysis gives 0.149.

R29
OLD: Exploratory checks that do not use the decoy point toward a real excess:
NEW: Exploratory checks that do not use the decoy are compatible with an excess:

R30
OLD: A hospital that deploys a small local model should invest in retrieval over current national documents and measure two things: whether the right passage is found, and whether the answer then follows it.
NEW: A hospital that considers a small local model should test it with retrieval over current national documents and measure two things: whether the right passage is found, and whether the answer then follows it.

R31
OLD: Until national text is supplied and checked, a prompt that names the national authority should not be taken as a guarantee that the answer follows it.
NEW: Naming the national authority in a prompt does not guarantee that the answer follows its guidelines.

R32 (ranges that start with a negative number; apply throughout, also in the tables)
OLD: Δ fell to 0.030 (−0.022 – 0.079).
NEW: Δ fell to 0.030 (−0.022 to 0.079).

### Terms used for two things

- **Conflict item**: the larger set and, in the abstract, the 242.
- **Excess**: over the decoy and over local perturbation. Name the comparator each time.
- **Source**: recorded source, foreign source, source passage, source guideline. Use "recorded guideline" for the first and "MoH passage" for the third.
- **Concordant / correct**: the text avoids "wrong" on principle, then writes "wrong answers", "wrong numeric answers" and, in Figure 2, "correct". Choose one.
- **Items / atoms**: text versus figures.
- **Precision**: correctness of extraction, of pairing and of labels. Name the object each time.

### Over- and underclaiming

- Over: "exceeds chance" (abstract) and "exceed chance" (Discussion); "held a foreign value"; "point toward a real excess"; "should invest".
- Under: H3. With the passage, two models were below the registered 0.05 with their whole interval; this can be said.
- Right as written: "could not be told apart from zero"; "this is inconclusive"; "attribution is by value".

### Prose

Mostly plain and readable. A few formulaic openers ("This risk is documented.", "Three findings stand out.", "The audit can be reused.") can go. Several sentences stack semicolons; the H1 paragraph of "Statistical analysis" should become two paragraphs or a short list.

### Number density

The paragraph that begins "In the H1 set, π_f was 0.186" repeats Table 2. Keep Δ, the strict Δ and the 19-versus-70.0 comparison in the text. "Items and data quality" reports six proportions with intervals in one paragraph; a small supplementary table and two figures in the text would serve better. The paragraph on local perturbation and recurrence has about 20 numbers for exploratory checks; halve it.

### Figures

**Figure 1.** Panel A is a text list with arrows and takes two thirds of the page. The third line of three boxes sits almost on the lower border. It shows "DR6", "A4–A6 not run", "RQ1–RQ3 (RQ4 not run)" and "atoms", none of which the text explains; readers will ask what was dropped. Redraw it as a compact flow with the counts 15,625 → 752 → 242, and shrink it. Panel B is the best explanation of the design in the paper: make it larger, replace "L2/L3/L4" with words, and explain the tolerance band in the caption. At print size the current text will be small because the figure is so tall.

**Figure 2.**
- The caption describes panel C, but the image has only A and B. Either the file is out of date or the caption is ahead of it. This must be fixed before submission.
- The decoy line in panel A misleads. It sits at about 0.02 to 0.05, while the text gives π_d = 0.076. The likely reason is that the line is averaged over all asked conflict items and only the H1 set counts toward it (0.076 × 242 / 584 is about 0.03, close to the plotted Vietnamese mean). A reader comparing the orange block with the line sees an excess of about 0.2, not 0.110. Plot the H1 set only, or drop the line.
- The line also crosses the blue segment, not the foreign one.
- "k_i-weighted", "π_f", "N1", "slot type" and "Strict L4" are unexplained. The legend lists L1 and L3, which cannot be seen.
- Order is EN then VI here, VI then EN in Figure 3.
- Panel B is called exploratory in its title and caption, but it contains the registered primary and strict results. Mark those two.

**Figure 3.** Clear shape, no overlapping labels, usable in print. A0–A3 need words under the axis. The caption does not define them. No intervals. Superseded values are in the legend but cannot be seen; say so in the caption. The MoH-value share is missing; stacking to 1.0 would answer the main open question (M5). The language panels could be halved.

**Color.** The blue/orange/yellow palette works for color-blind readers. In grayscale the yellow is very pale against white; add a thin outline.

**Spelling.** "catalogued" and "neighbour" in the figures are British; the text is American.

### Keep as it is

- The isoniazid–rifapentine opening and the last sentence of the first paragraph.
- "the study measures fidelity to national guidance, not medical correctness".
- "No physician reviewed the items, foreign values, decoys, questions or grades."
- The paragraph "Attribution is by value."
- "Its models were chosen, not sampled, so its intervals describe these models and not LLMs in general."
- The Table 2 row that shows the strict interval including zero.
- The bracketed rule-chosen sentences: keep the rules public in the supplement.

### Form

By my count the abstract has 251 words with the bracketed extension sentence still to be written, so it is over the limit. With R1 to R3 it has 247, bracketed sentence included; filled-in values and the final extension sentence must fit in what is left. The main text is about 3,600 words without captions, which leaves room for the extension and for the sentences requested above. Four tables and four figures are within the limits. The [TODO] fields (address, ethics, funding, Zenodo DOI, roles) must be closed.

---

## Step 4. Recommendation

**Major revision.** I would not reject: the question matters, the comparator is an advance, and the reporting is more honest than most of what I see. I could not accept it either, because the primary result is undone by the paper's own checks and nobody with clinical training has looked at the items.

**What would most change my mind**
1. Physician review of the 242 pairs, blinded to model output, with H1 and E1 rerun on the confirmed pairs (new work).
2. A full account of the strict analysis: eligibility on both sides, strict π_f and π_d, several decoys per item (existing data).
3. A shift of weight toward what the data support: MoH value, foreign and other answers under the four conditions, with intervals, a defined item flow and one consistent denominator (existing data).

**Would an editor send it to review?** It could go either way, and I would not call it likely in its present form. Against it: a primary result that its own companion analysis undoes, no clinicians, Claude as builder, judge and test subject, three small models, one country, and an abstract a general informatics reader cannot follow. For it: national guidelines are a topical and under-studied problem, the decoy is new and easy to explain, and the registration is serious. Completed extension results, a clear abstract and even a partial physician review would move it to "send". Without any physician review I would expect a real risk of rejection at the desk, however good the statistics are.
