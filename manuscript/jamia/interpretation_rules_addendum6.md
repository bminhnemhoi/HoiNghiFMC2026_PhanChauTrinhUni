<!-- How the results of Addendum 6 (extension study) are worded, written on 16 December 2026, before any main request of the extension was sent to a model and before any extension output was opened. The decisions themselves come from Addendum 6 §4; this file only fixes the sentences, so that the wording is chosen by the result and not after seeing it. A later change is a deviation: record it in docs/DECISIONS.md and report it. -->

# Wording Rules for the Extension Study (Fixed Before the Runs)

## General Rules

1. The decision of each hypothesis is the one written by `scripts/analysis/extension.py results` (keys `ext.e1.supported` to `ext.e4.supported`). No sentence overrides it.
2. Each sentence below is followed by its estimate and interval. "Trend" and "tended to" are never used for an interval that includes the null.
3. None of the results is called a first observation: E4 has a published counterpart outside medicine [@morlan2026locqa], and cue effects have been measured before [@bazerbachi2026cultural; @arif2026culture; @arora2026disco].
4. The extension reuses the items of the main study, and its models are chosen, not sampled. Its intervals describe the analyzed models with the uncertainty that comes from the items. Sentences are therefore about "these nine models" (or the number analyzed), never about LLMs in general, and the standard deviation between models and the estimate with developers as units (`ext.s.sd_models`, `ext.s.e1_between_developers`) are reported beside E1.
5. The result of H1 in the main study keeps its registered wording whatever E1 shows.

## Sentences

| Hypothesis | Supported | Not supported |
|---|---|---|
| E1 | "On average over nine further models, foreign values exceeded the decoy after values that the MoH uses elsewhere were withdrawn. The strict result of the main study stands as reported." If the interval with developers as units includes zero, add: "The excess varied between developers, and the models tested do not show that it would recur in others." | Interval includes zero: "The strict excess was not distinguishable from zero in the new models either; the claim of a foreign-specific excess stays limited to the registered analysis of the main study." Upper limit below zero: "In the new models, the decoy was matched more often than foreign values under the strict rule, against E1." |
| E2 | "Adding the MoH cue raised concordance by less than ten percentage points, a margin chosen after the small gains of the main study had been seen." | "A gain of ten percentage points or more from the MoH cue could not be excluded." If the lower limit of the gain is above the margin: "The MoH cue raised concordance by more than the registered margin, against E2." |
| E3 | "Naming a foreign guideline moved answers toward its value more than naming the MoH document moved them toward the MoH value." Always with both base rates at A0. | Interval includes zero: "The two named-document cues did not differ measurably in their effect." Upper limit below zero: "Naming the MoH document had the larger effect, against E3." |
| E4 | "Within the two model families, the non-concordant answers of larger models were more often foreign values, net of the decoy." | Interval includes zero: "Within the two model families, the net foreign share of non-concordant answers did not change measurably with size." Upper limit below zero: "The net foreign share fell with size, against E4." Not computed: "E4 could not be computed because a family was incomplete, and counts as not supported." |

## Sentence for the Abstract and the Conclusion

- **E1 supported:** "In nine further models, the strict excess was above zero." (Use the number of models analyzed.)
- **E1 not supported:** "In further models, the strict excess was again not distinguishable from zero."
- E4 enters the abstract only if E1 and E4 are both supported. E2 and E3 stay in the Results and the Discussion.

## What Would Change the Message of the Article

- **E1 and E4 supported:** the Discussion may say that larger models reduce non-concordance without removing its foreign component, and must give MoH concordance by size beside it.
- **E1 supported with a wide spread between models:** the Discussion leads with the spread (which models show the excess), not with the mean.
- **E1 not supported:** the method (a decoy and a strict rule fixed in advance) and the effect of the exact passage become the main messages, and the Discussion states that simpler counting would have reported a foreign default.
- **E2 not supported because the gain is large:** the sentence "the prompt is the weaker safeguard" is limited to the three models of the main study.

<!-- Additions of 24 December 2026 (docs/DECISIONS.md, D108), written after a review by Trong Hieu Ngo (issue #27, 23 December 2026; AI-assisted, checked against the analysis code at commit 01b4dbf with synthetic data only). At that time the raw outputs of the extension models existed ungraded; for the four models run on the laptop, code had decoded every row and used its request id, its error and done_reason fields and whether an answer was present (re-send of cut-off answers, D104); no answer text had been displayed, parsed or graded, and the receipt check of prompt hashes had not been run (corrected in D113). The sentences of the sections above stay as written unless a point below says "replaces". -->

## Additions Made Before Grading (Decision D108)

The rules above left some outcomes without a sentence. The additions below close them. They change no decision: each decision still comes from the registered driver.

### A. An Interval That Excludes Zero Without Support

- **E1.** E1 needs both the interval and the P value, as registered. If the interval is above zero but the P value is above the threshold: "The interval of the strict excess excluded zero, but the registered test did not reach its threshold; E1 is not supported, and the claim of a foreign-specific excess stays limited to the registered analysis of the main study."
- **E2, E3, E4.** The decision is the Holm decision (`ext.e2.supported` to `ext.e4.supported`). If the unadjusted interval lies on the side of the hypothesis but the Holm-adjusted P value is above the threshold: "The estimate was in the direction of the hypothesis and its unadjusted interval excluded zero, but it did not pass the registered correction for three hypotheses; the hypothesis is not supported." The estimate, the interval and both P values follow. No sentence then describes the direction as a finding.

### B. E2 Supported: the Sentence Follows the Interval of the Gain

This replaces the single "Supported" sentence of E2. The gain and its interval are `ext.e2.gain` and `ext.e2.gain_ci`.

- Interval of the gain above zero: "Adding the MoH cue raised concordance by less than ten percentage points, a margin chosen after the small gains of the main study had been seen."
- Interval of the gain includes zero: "Adding the MoH cue did not change concordance measurably, and a gain of ten percentage points or more was excluded. The margin was chosen after the small gains of the main study had been seen."
- Interval of the gain below zero: "Adding the MoH cue lowered concordance, and a gain of ten percentage points or more was excluded. The margin was chosen after the small gains of the main study had been seen."

A supported E2 is never worded as evidence that the cue works or fails as a safeguard beyond these models.

### C. E3 Supported: the Sentence Follows the Two Shifts

E3 is a difference of two shifts (`ext.e3.pull_foreign` and `ext.e3.pull_moh`), and it can be above zero for more than one reason. This replaces the single "Supported" sentence of E3. The signs are those of the two printed estimates; both base rates at A0 are always given.

- Both shifts above zero, or the MoH shift equal to zero: "Naming a foreign guideline moved answers toward its value more than naming the MoH document moved them toward the MoH value."
- Foreign shift above zero and MoH shift below zero: "Naming a foreign guideline moved answers toward its value, whereas naming the MoH document did not move answers toward the MoH value, whose share fell. The registered contrast reflects both changes."
- Foreign shift at or below zero: "The registered contrast was above zero only because the share of MoH values fell when the MoH document was named; naming a foreign guideline did not move answers toward its value."

Whatever E3 shows, the Limitations of the article state: "The two named-document cues differ in more than origin: foreign titles are mostly in English, and MoH titles are in Vietnamese with the decision number and year. The contrast cannot separate national origin from the language or the detail of the title."

### D. E4 Supported: the Two Model Families Are Shown Separately

The registered statistic is the mean of two slopes, one per family. The supported sentence is always followed by the net foreign share of non-concordant answers of every model of both families, in order of size (`ext.m.<model>.a1_vi.net_of_wrong`), and by the slope of each family computed from those shares with the registered formula (descriptive, no interval). If the slope of one family is at or below zero, add: "The rise came from one of the two model families; in the other, the share did not rise." and name the families.

### E. Abstract and Conclusion

- **E1 supported** (replaces the sentence above): "On average over nine further models, the strict excess was above zero." (Use the number of models analyzed.)
- **E1 not supported, interval includes zero:** as above.
- **E1 not supported, upper limit below zero:** "In further models, the decoy was matched more often than foreign values under the strict rule."
- **E1 not supported, interval above zero without the P value:** "In further models, the strict excess did not pass the registered test."

### F. "A Wide Spread Between Models"

The spread is called wide when the interval with developers as units (`ext.s.e1_between_developers_ci`) includes zero. This is the condition that already adds the second sentence to a supported E1.

### G. Results Under the Earlier Grader

The registered driver computes E1 to E4 a second time with the frozen grader of the main registration. These results are reported as a table in the supplement. If the decision of a hypothesis differs between the two graders, the Results add one sentence: "Under the earlier grader, [hypothesis] was [supported | not supported]." The numbers are copied from the summary written by the registered driver; none is recomputed.
