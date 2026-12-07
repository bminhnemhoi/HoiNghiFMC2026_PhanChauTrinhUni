# Draft addendum section: GT-FENG Rule 7 local-perturbation baseline (exploratory)

Drafted 7 December 2026 by the AI assistant, for the author to review and include in the next addendum before the first main-study request. Not yet registered. Source request: review/premain_2026-11-27/rev_novelty.md item 7(a). Design notes: review/gtfeng_rule7_2026-11-27.md (G1–G14).

## Section text (≤ 300 words)

**Exploratory analysis: local-perturbation baseline (GT-FENG Rule 7).** Exploratory; fixed before the first main-study request; it changes no hypothesis, analysis set, decision rule or reporting rule of H1–H4.

*Definitions* (Feng 2026, §4.2, Rule 7 [@feng2026gtfeng]). Population: wrong answers (labels 3–5) to the A1 Vietnamese short questions of the H1 set that state exactly one numeric or blood-pressure value, per registered open model and pooled.
- O: wrong answers grounded in a family F.
- Each wrong answer A is replaced by the nearby values A + i, i in a fixed set I.
- N: sum over wrong answers of the share of nearby values grounded in F; E = O − N.
- p: share of P random perturbations (one increment per answer) with at least O grounded answers.

*Fixed choices.*
- Matching: the frozen grader with each atom's frozen tolerance.
- F = {foreign} (primary): matches a recorded foreign value and no superseded MoH value (label 4 for a single-valued answer). Secondary: {superseded}, {foreign, superseded}. Decoys are not documented values.
- I = {±1s, …, ±5s}, s = 2 × the atom's tolerance; log10 for viral load; both blood-pressure components together; comparators kept.
- Dropped: nearby values matching the MoH value set; values ≤ 0 when every recorded value is positive. No definition shift is known. Answers left without an increment are excluded and counted.
- Uniform draws; P = 10,000; seed 20261207.
- Our addition: percentile bootstrap over conflict families (B = 10,000; none below 20 clusters) for O, N, E.
- Sensitivities: strict label 4 (parameter scope); exact matching (tolerance 0); step = the answer's 1-2-5 roundness.

*Outputs.* Per cell: answers analysed, O, N, E with intervals, p, and O and N divided by all H1 responses, beside π_f, π_d and Δ.

## Implementation (not part of the section text)

Registry keys `gtfeng.*`. Code and constants: src/vnsoc/analysis/gtfeng.py, scripts/analysis/gtfeng.py, configs/gtfeng.yaml. SHA-256 at drafting (recompute when registering):
- configs/gtfeng.yaml: 5a2f82d8d179830e373b9d92ba8054ecae10ea27d66c0835042bc21d2e546c91
- src/vnsoc/analysis/gtfeng.py: 3a07108b0f1c1cf7130ecd1d0cb63d5ae96a5c974a320b42f03e8d84673feddb

## Sentences for manuscript Methods (Exploratory Analyses)

As an exploratory check of the decoy baseline, we computed the local-perturbation baseline of GT-FENG Rule 7 [@feng2026gtfeng] on the wrong single-valued numeric answers of the H1 set. Each wrong answer was replaced by nearby values, from one to {{=5}} steps of {{=2}} times the atom's matching tolerance on either side, and nearby values matching the MoH value were dropped. The expected number of foreign-matching answers N, the summed share of nearby values that match a recorded foreign value, was then compared with the observed number O (E = O − N). The P value is the share of {{=10000}} random perturbations (one step per answer; seed {{=20261207}}) in which at least O answers matched. Intervals come from {{design.bootstrap_b|en}} resamples of conflict families. This analysis was specified before the main runs and does not change H1.

Results template (after the runs): "Of {{gtfeng.pooled.n_items|en}} wrong single-valued answers, {{gtfeng.pooled.o|en}} matched a recorded foreign value. Nearby values predicted {{gtfeng.pooled.n|en}} matches (E = {{gtfeng.pooled.e|en}}; {{design.ci_pct|en}} CI {{gtfeng.pooled.e_ci|en}}; P={{gtfeng.pooled.p|en}}). Δ was {{h1.delta|en}}."
