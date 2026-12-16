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
