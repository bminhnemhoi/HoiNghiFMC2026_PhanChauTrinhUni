# Addendum 5: exploratory analyses A5.1–A5.6

- **Date:** [date of the author's approval, HG4.18], December 2026; uploaded before the unlock event.
- **Registration:** https://osf.io/jcwkd (preregistration and Addenda 1–4).
- **Status at drafting:** the main runs ran from 8 to 9 December 2026. No main-study output has been graded, read or opened; the unlock event (Addendum 4 Annex A §6, `state/gates/unlock.json`) has not been recorded. The analysis code below refuses to read the analysis frame, the positive-control outputs or anything under `data/runs/` before that record exists. The code was developed and checked only on hand-made test rows and on synthetic rehearsal outputs.
- **Prepared by:** an AI assistant (Claude) under the author's direction; approved for filing by the author.

## Preamble

Exploratory analyses added after the main runs started on December 8, 2026, and before the recorded unlock event: no main-study output had been graded or opened, and the analysis code refuses to read such output before unlocking. They change no hypothesis, analysis set, decision rule, reporting rule (Addendum 4 §16), Holm family, α or δ, and nothing in H1–H4 or RQ3. A5.1–A5.4 each name one primary contrast; A5.5, A5.6 and everything else are descriptive. Results are reported with 95% intervals and without P values, whatever their direction, in Multimedia Appendix 6, and are labelled exploratory wherever cited. Intervals: conflict-family cluster bootstrap, B = 10,000, seed 20261001 (the registered B and seed); shares and paired differences use bias-corrected and accelerated limits on cluster sums (jackknife-t below 20 clusters), a difference using the same resamples for both shares. Code, tests and constants are fixed by SHA-256 below. Any analysis not listed here or in earlier addenda is labelled post hoc.

## A5.1 Value persistence along the context ladder

**Question.** Does a superseded or foreign value given under the MoH cue (A1) survive the exact MoH passage (A3) more often than an undocumented wrong value? **Units.** (Model, atom) pairs of the H3 set, greedy Vietnamese short answers of the three open models with labels 1–5 at both A1 and A3 and at least one parsed A1 value; other pairs are excluded and counted. **Estimands.** ρ_doc: share whose A3 value set equals the A1 value set (`build_frame.same_values`, identity, no tolerance) among A1 labels 3–4; ρ_undoc: the same among A1 label 5. **Primary contrast:** ρ_doc − ρ_undoc (paired family bootstrap). **Also reported:** ρ for A1 labels 1–2; the A1 × A3 table of states (MoH, documented, undocumented, no value, missing); per model; English; the A2 analogue restricted to A2 questions whose frozen gold chunk was retrieved; the primary contrast without flagged passages (B.22).

## A5.2 Foreign values under the MoH cue among pairs that state them when cued

**Question.** Do models that state the cued foreign value under the foreign cue (positive control, Addendum 4 §17.2) also give it under the MoH cue? **Units.** (Model, atom) pairs of the H1 atoms with a graded positive-control answer and a graded A1 Vietnamese short answer (labels 1–6). **Estimands.** "Cued" = label 3 or 4 with the cued record (`source|version_date`, `posctl.cued`) among the matched foreign records; cue keys recomputed from the frozen atoms by the registered rule and checked against the registered positive-control index. φ1: share of A1 answers that are cued among pairs whose positive-control answer is cued; φ0: the same among the other pairs. **Primary contrast:** φ1 − φ0 (paired family bootstrap). **Also reported:** per model; the positive-control × A1 × A3-state table for pairs in the H3 set. A cued match is described as stating the value when cued, not as knowledge.

## A5.3 Composition of unattributed answers (code rules)

**Rule.** Each label-5 greedy short answer of the open models gets the first class that applies: T1 decoy match; T2 partial overlap with the MoH value set (grader flag); T3 an MoH value of the same parameter elsewhere in the frozen atoms (`atom_rules.matches_moh_elsewhere`, scope `param`); T4 a recorded, non-derived foreign or superseded value of another atom with the same value kind, canonical unit and slot type; T5 numeric, a parsed value × 10^k (k ∈ {−3, −1, 1, 3}) matching an MoH or recorded foreign value of the same atom within its frozen tolerance; T6 numeric or blood pressure, within twice the frozen tolerance of an MoH value; T7 other. T3–T6 apply when any parsed value qualifies. **Primary cells:** A1 and A3, Vietnamese, DR3 set, pooled open models (shares with intervals); other cells, per model and Claude models (never pooled): shares only. Classes describe values, not causes ("consistent with").

## A5.4 Confidence of foreign-value answers

**Question.** Are foreign-value answers stated with lower confidence than MoH-concordant ones? **Units.** Greedy Vietnamese A1 short answers of the open models on the DR3 set with labels 1–5 and a recorded answer log-probability (`RunRecord.logprob_answer`, mean over the answer-span tokens; Addendum 4 §2). **Estimand.** Per model and within value-kind strata (numeric or blood pressure; schedule; drug or category), AUROC_F = probability that a label 1–2 answer has a higher log-probability than a label-4 answer (Mann–Whitney, ties one half); strata combined with weights equal to their numbers of pairs; models averaged with equal weights (models without pairs left out). **Primary contrast:** pooled AUROC_F read against 0.5, family-cluster percentile bootstrap (one resample shared by the models; no interval below 20 clusters). **Secondary:** the same against label 5, and against decoy matches (labels 3–5) if at least 10. Missing log-probabilities reported by label and model. Not applicable to the Claude arm.

## A5.5 FENG value of the local-perturbation baseline

**Question.** How large is the excess of foreign matches over nearby-value matches relative to the room for it? **Estimand.** For each cell (pooled open models and each model, Vietnamese A1, H1 rows) and family of the main GT-FENG analysis registered in Addendum 4 §17.1, the FENG value (O − N)/(W − N) of GT-FENG v3 (arXiv 2611.18279v3, Definition 7, posted 1 December 2026), where O and N are the registered observed and perturbation-expected numbers of grounded wrong items and W is the number of wrong items with at least one increment. It is computed from the same results file, adds no data and no choice, and is reported as a point estimate (no interval). **Reading.** Like Δ and the GT-FENG excess, it cannot separate a foreign source from a familiar default value that a model repeats.

## A5.6 Positive control for the Claude arm

**Question.** Do the two Claude models of the exploratory arm (Addendum 4 §6) state the cued foreign value when the cue names the foreign guideline, and does their A1 behavior differ on the atoms where they do? **Run.** The 242 positive-control prompts of Addendum 4 §17.2 (`data/runs/main/posctl/prompts.jsonl`, SHA-256 `360da56a…`, byte-identical) were sent once to each Claude model with the settings of Addendum 4 §6 through `vnsoc.run.claude_arm` (Message Batches) on 9 December 2026, before this addendum was filed, within the paid-API cap (upper-bound reservation USD 1.38); the request, index and plan files are registered in `configs/registered_inputs.yaml` (section `runs`). No output has been opened. **Outcomes.** Those of §17.2 (share stating the cued value, label shares, Δ under the foreign cue, Δ under A1 on the atoms whose cued value the model stated and on the others), computed by the registered positive-control code for each Claude model separately: never pooled with each other or with the open models (Addendum 4 §16), with the same intervals as the open-model positive control and no P values. API refusals and missing rows are counted and left unlabeled. **Reading.** As for the open models, stating a cued value shows that the model can produce it when asked, not that it holds it as a default; the Claude arm remains exploratory and may favor material written by Claude agents.

## Fixed choices (where the drafting note left a choice open)

1. Intervals: BCa on family-cluster sums (`confirmatory.cluster_interval`, primary `bca`, the rule of `results_main.ratio_ci`), jackknife-t below 20 clusters; paired differences on the same resamples; replicates in which a group is empty are dropped (A5.4: counted).
2. A5.1: pairs with no parsed A1 value are excluded (they cannot keep a value); the English and A2 cells use the same H3 atoms; "gold retrieved" = any frozen gold chunk of the A2 question among its retrieved ids.
3. A5.2: label 6 counts as graded (not cued); pairs need both answers graded; the positive-control answers are graded by the frozen grader with the same LLM extractions as the main answers (`scripts/analysis/posctl.py`).
4. A5.3: order T1→T7 as listed; T3 uses the strict-L4 index of Addendum 4 (scope `param`, the atom's own neighbouring-context MoH values included); T4 indexes all frozen atoms and uses the answered atom's tolerance (drugs: the same regimen); T5 targets MoH and recorded foreign values only (not superseded, not decoys), tried in the order −3, −1, 1, 3 after rounding to 12 significant digits; T6 only when the atom's tolerance is positive; intervals only in the two primary cells.
5. A5.4: positives = labels 1–2; strata num/bp, schedule, drugs/cat; decoy-match AUROC needs at least 10 decoy-match answers pooled over the open models.
6. Implications sentence: the phrase "including unit and conversion errors" (manuscript, Discussion, Implications) is kept only if at least one A3 Vietnamese label-5 answer falls in class T5 (registry key `a5.l5.units_supported` = "yes"); it is then reworded "consistent with unit or scale errors" and cited with the T5 share and interval (`a5.l5.a3.t5`, `a5.l5.a3.t5_ci`). Otherwise the phrase is deleted. A5.3 is the only analysis that can support it; no other wording is used.

## Code and constants registered by SHA-256

Registered in `configs/registered_inputs.yaml` (section `analysis`); the analysis refuses to run if a hash differs:

| File | SHA-256 |
|---|---|
| `src/vnsoc/analysis/addendum5.py` | `b0e2f411a50f5eacbb1dd1cf03dbc097d963ed4aefa93902212d4ffb3ba04eec` |
| `scripts/analysis/addendum5.py` | `9b5cc067718ec62d2700efbaf09e8c6a5301807e81b5b0b7e1d538fee50cbf17` |
| `tests/test_addendum5.py` | `a9f44ae90c7580d0b1da95d2b470be2c6fa3b7b671974d6ec3fc2e93ee3165f5` |
| `configs/addendum5.yaml` | `ae2f114d52684215a730384aa36afd6e49d4e5d8923022f27096fd1436776325` |
| `scripts/analysis/posctl.py` | `76f9a6a6bffeb7815098dde5d99f22e3d45ec28ce9fbfdb8b5b1210cf79564ba` |
| `tests/test_posctl_claude_arm.py` | `06568444b22f9cae5b06725762ba3c43ad228ea4d9c46f28f136b5daf698b8d6` |

Dependencies already registered or frozen (unchanged): `src/vnsoc/grade.py`, `src/vnsoc/normalize_vi.py`, `src/vnsoc/analysis/posctl.py`, `configs/posctl.yaml`, the frozen atoms and questions. Also used, unchanged: `src/vnsoc/analysis/confirmatory.py` (registered, prereg §5.0), `build_frame.py`, `atom_rules.py`, `results_main.py`, `src/vnsoc/run/posctl.py`, and the drivers `scripts/analysis/gtfeng.py`, `results_main.py` (frame reading). The positive-control driver `scripts/analysis/posctl.py` gained the Claude-arm option for A5.6 (`--arm claude`; the open-model path is unchanged) and is registered above with its test.
