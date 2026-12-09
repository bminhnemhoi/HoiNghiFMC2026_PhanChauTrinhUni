<!-- Interpretation rules for the exploratory analyses of the fifth addendum (A5.1–A5.8), fixed on 10 December 2026 after the
OSF upload of that addendum and BEFORE the unlock event: no main-study output had been graded or opened (D86). Written so
that the wording of every A5 result is chosen by its interval, not after seeing it. Audience: the authors and any
reviewer checking that the wording follows the rule. Keys are those written by scripts/analysis/addendum5.py and
scripts/analysis/posctl.py --arm claude. A change after the unlock event is a deviation, recorded in docs/DECISIONS.md
and reported as such. -->

# Interpretation Rules for Addendum {{=5}} (Fixed Before Unlock)

## General Rules

1. Every A5 result is exploratory. It is reported with its estimate and {{design.ci_pct|en}} interval and without a P value, in Multimedia Appendix 6. The main text cites only the sentences below, each labeled exploratory.
2. A contrast is read against zero, and an AUROC against one half, by its {{design.ci_pct|en}} interval only. Three cases:
   - **Positive:** the lower limit is above zero (AUROC: above one half).
   - **Negative:** the upper limit is below zero (AUROC: below one half).
   - **Inconclusive:** the interval contains zero (AUROC: one half).
   - **Not estimable:** the code returns no estimate, for example because a group is empty. Report the counts and write "could not be estimated (n = …)".
3. The words "shows", "demonstrates" and "confirms" are never used for an A5 result. Use "was higher", "was lower", or "did not differ measurably" with the interval, and "is consistent with" for an interpretation.
4. A per-model or English result is reported only next to the pooled Vietnamese primary result, never instead of it. If a model's direction differs from the pooled direction, say so in Multimedia Appendix 6.
5. The point estimate of an inconclusive contrast is not described as a tendency ("trend", "suggests").

## Sentence for Each Primary Contrast

| Analysis | Primary key | Positive | Inconclusive | Negative |
|---|---|---|---|---|
| A5.1 persistence A1→A3 | `a5.persist.diff` | "A foreign or superseded value given under the MoH cue was kept with the exact passage more often than an undocumented wrong value" | "…was kept with the exact passage about as often as an undocumented wrong value (the interval included zero)" | "…was kept with the exact passage less often than an undocumented wrong value" |
| A5.7 persistence VI→EN | `a5.lang.diff` | "…reappeared in English more often than an undocumented wrong value" | "…reappeared in English about as often as an undocumented wrong value (the interval included zero)" | "…reappeared in English less often than an undocumented wrong value" |
| A5.8 co-occurrence across models | `a5.xmodel.cooc_diff` | "When one open model gave a foreign value for an atom, another open model gave a foreign value for that atom more often than when the first model did not" | "…not measurably more often…" | "…less often…" |
| A5.2 positive-control conditional | `a5.cond.diff` | "Models that stated a foreign value when the foreign guideline was named gave it under the MoH cue more often than models that did not" | "…not measurably more often…" | "…less often…" |
| A5.4 confidence | `a5.conf.auroc_f` | (above one half) "Foreign-value answers carried lower answer log-probabilities than MoH-concordant answers" | "Answer log-probabilities did not separate foreign-value answers from MoH-concordant answers" | (below one half) "Foreign-value answers carried higher answer log-probabilities than MoH-concordant answers" |

A5.3 is worded only by the sixth of the addendum's fixed choices: the unit-error clause is kept if and only if `a5.l5.units_supported` is "yes". A5.5 and A5.6 are descriptive and are reported as numbers without an interpretive verb. A5.6 may be compared with the open models' positive control only as "higher" or "lower", with no claim about the cause.

## Combined Sentence (Results, "Persistence and Sharing of Foreign Values"; Discussion)

The sentence "Foreign values thus behaved less like random errors than undocumented values did: they persisted across context and language and recurred across models from three developers" is kept only if A5.1, A5.7 and A5.8 are all positive. Otherwise:

- **Two of the three positive:** name the two, and state that the third was inconclusive or negative. For example: "Foreign values persisted across context and language more often than undocumented values; whether they recur across models could not be shown (A5.8 inconclusive)." No overall claim that foreign values are stored defaults.
- **One or none positive:** "These exploratory analyses did not show that foreign values behave differently from undocumented wrong values", followed by the results.
- **Any of the three not estimable:** state it, and apply the rule above to the others.

In the Discussion, an all-positive result may be described as "consistent with foreign values being held as defaults rather than produced at random". It never proves a training-data source. The A5.8 reading in the addendum applies: co-occurrence does not separate a shared training source from atom features that invite any non-MoH answer.

## What Does Not Change

- The confirmatory decisions (H1–H4) and their wording follow Textbox {{=3}} and Addendum {{=4}} §16 only. No A5 result can strengthen, weaken or reword a confirmatory decision. The abstract cites no A5 result unless the word limit allows one sentence. That sentence is then the combined sentence above, labeled exploratory.
