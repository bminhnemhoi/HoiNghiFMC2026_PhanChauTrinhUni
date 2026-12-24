# Stored-answer upgrades S1 to S7: the fixed plan

23 December 2026. Written by an AI agent; no person has checked it. Counts come from frozen atoms and audit files. No statistic was computed on any answer.

## 0. Rules for all seven

- Main-study analyses S1, S3, S4, S6 are post hoc. Label: "exploratory, post hoc". They change no registered decision, title or contribution.
- Reporting follows Addendum 5: interval, no P value, fixed verbs ("was above zero", "was not distinguishable from zero", "was below zero").
- "Registered interval": `confirmatory.cluster_interval(primary="conservative")`, `src/vnsoc/analysis/confirmatory.py` l.243. Outermost limits of BCa, expanded BCa and jackknife-t; 10,000 resamples; seed 20261001; conflict-family clusters. "Guideline clusters": the same call on the 23 guidelines.
- Hash-registered files are imported, never edited. New hashes go into a new `configs/addendum7.yaml`, because `configs/registered_inputs.yaml` is itself registered.
- Gate: new `src/vnsoc/analysis/addendum7_gate.py`. Every extension driver stops unless `prereg/addenda/addendum_7_filed.json` exists and matches the addendum text and the hash list. `src/vnsoc/run/filing.py` is registered and tied to Addendum 6; it is not edited.
- Extension drivers read only the graded tables that the registered step `scripts/analysis/extension.py grade` (l.98) writes to `data/processed/analysis_extension/`. Nothing reads `data/runs/extension/`.
- Main frame: `data/processed/analysis_main_dr9/frame.parquet`. Atoms: `build_frame.load_frozen` (l.273).
- Module names below are under `src/vnsoc/analysis/` unless a path is given. Each new module has a driver of the same name under `scripts/analysis/` and a test `tests/test_<name>.py`.
- Appendix 6 gets a new §14 with tables from A6.18. Appendix 8 §3 gets one new item per analysis.

## S1. Strict rule as a partition (MEA-3)

**Estimand.** For each part P in {clean, ambiguous}: Δ_P = mean over items i in P and models m of [F_im − k_i·D_im], A1 Vietnamese. F is a strict foreign match, D a strict decoy match. Main study: three open models. Extension: the developer-balanced mean over nine core models, as in E1.

**Partition (atoms only).** An item is ambiguous if any of its foreign values or its decoy equals an MoH value of the same parameter elsewhere (`atom_rules.STRICT_PRIMARY`, l.195). Clean: 161 items, 129 families, 20 guidelines. Ambiguous: 81 items, 69 families, 20 guidelines. Seven families lie in both parts.

**Handicap, to be stated (methods item 3).** The rule flags 83 foreign values but decoys with a weight sum of only 13. Under random answers at rate p per value, the expected strict Δ is −0.289p on all 242 items (274 unflagged foreign values against 344 weighted decoys), 0 on clean items and −0.864p on ambiguous items. In 59 items every foreign value is flagged; 51 of them keep their decoy and can only contribute zero or less.

**Inputs and functions.** Flags: `atom_rules.moh_value_index` (l.249), `foreign_matches_moh_elsewhere` (l.372), `matches_moh_elsewhere` (l.331). Main: frame columns `atom_id`, `model`, `label`, `decoy_match`, `k_foreign`, `conflict_family`, `guideline`, `in_h1`; `sensitivity_m2._strict_frame` (l.88); `confirmatory.h1_delta` (l.342). Extension: rows of `outcomes.parquet` (`foreign_s`, `decoy_ks`) per part, passed to `extension.balanced` (l.152).

**Status.** Main study: post hoc. Extension: pre-specified only if Addendum 7 is filed.

**Clusters and interval.** The governing estimate is Δ on the 161 clean items, family clusters, registered interval (editor, item 8). Beside it: guideline clusters, and the errata-corrected set (153 clean, 74 ambiguous). Simulated power for the clean part at the modest effect is printed beside (methods item 9), from the S2 code. Both parts are always printed. No part is preferred. No interval for clean minus ambiguous.

**Fixed sentences**, one per part:
- Lower limit above 0: "On the N items where the strict rule [cannot | can] withdraw a match, the excess was above zero (Δ; interval)."
- Interval includes 0: "… was not distinguishable from zero."
- Upper limit below 0: "… was below zero."
- Added when the family interval is above zero and a companion is not: "With [guideline clusters | the errata applied], the interval included zero."
- Always with the ambiguous part: "On these items the rule lowers the expected excess of random answers below zero."

**Against the paper.** If the clean part is not distinguishable from zero, the handicap does not explain the weak strict result, and the text must say so.

**Judges.** Placement follows novelty item 6. INF-1 corner rows are not added (editor followed).

**New files.** `strict_partition.py`; `data/interim/addendum7/strict_partition_v1.csv` (hashed). Keys `sp.*`, `ext.sp.*`. Tests: counts and factors; the response-weighted mean of the two parts reproduces the registered strict Δ (0.030) to 0.001.

**Place.** Appendix 6 Table A6.18, "Δ by item properties known before the runs". Long version: one pointer sentence after l.296. Short version: two rows in Table 4 beside E1 (tables are not counted).

## S2. Size of the E1 rule and its missing companions (INF-2, parts A and B)

### Part A. Size, simulated before grading

**Estimand.** size(rule, null) = P(lower limit above 0 | null). Reported as a rate with its exact binomial interval.

**Inputs.** Frozen atoms only. `power_addendum4.structure_from_meta` (l.81), `subset_struct` (l.115), `simulate_real` (l.125) with the nine core models of `configs/extension.yaml`. The registered generator writes labels only, so it cannot apply the strict rule (methods item 4, novelty item 3). New code adds the strict flags of S1 to each simulated answer and calls `extension.balanced`.

**Nulls.** N1, scatter: foreign and decoy rates both 0.05; expected strict E1 is −0.0145. N2, boundary: decoy rate 0.05 and the generator's foreign parameter 0.0700, so that the expected strict E1 is 0. Each null runs with `gen_cluster="family"` and `"guideline"`. Power uses `MODEST` (l.40): 0.10 and 0.05.

**Rules sized.** E1 as registered; its three companions of Part B; the clean-part row of S1.

**Settings.** 2,000 replicates per null cell, 500 per power cell. Seed base 20261223. Bootstrap draws per replicate as in `power_addendum4.py`; the table prints the number and the measured machine time.

**Fixed wording.** The table title says what is sized: "Rate at which the rule declares an excess when [null]". Never "at nominal level". Interval includes 0.025: "not distinguishable from 0.025 with 2,000 replicates". Interval above 0.025: "the rule declared an excess too often under [null]", and this sentence is printed beside E1. Interval below: "conservative under [null]".

**Against the paper.** A size above 0.025 qualifies a favourable E1. Under N1 the rule is conservative by construction; the simulated power is printed. E1 itself is not changed.

**New files.** `size_extension.py`. Keys `size.e1.*`. Tests: the simulated mean strict E1 equals −0.289p under N1 and 0 under N2 within Monte Carlo error.

### Part B. Companions, fixed before grading

**Estimands.** E1 with (1) the 23 guidelines as clusters; (2) the 180 items with one foreign value; (3) the errata-corrected set of 227 items.

**Functions.** `extension.balanced` has no cluster argument and `extension.outcomes` (l.105) has no guideline column. The driver passes a copy in which `conflict_family` holds the item's guideline, taken from atoms. Errata: `results_main.errata_sets` (l.613) on `data/interim/errata_atoms_v2.csv`, fixed by the hash in `configs/registered_inputs.yaml`. The 15 leaving items are removed. The 4 staying items keep their frozen grades (Addendum 4 §10.4).

**Interval.** Registered interval. All three are printed (novelty item 4).

**Fixed sentences.** If the E1 lower limit is above 0 and any companion's is not, this follows the E1 sentence wherever it is printed, the short abstract included: "With [guideline clusters | one foreign value per item | the errata applied], the interval included zero." The registered E1 to E4 sentences are unchanged. Companions can qualify E1, never rescue it. The addendum states that companion 2 keeps the handicap: 57 of its 180 items have their only foreign value flagged.

**New files.** `e1_companions.py`. Keys `ext.c.*`. Test: the wrapper, fed the registered outcomes of the main frame, reproduces `h1.b10_delta` 0.110 (0.054 to 0.172) to 0.001.

**Place.** Addendum 7; Appendix 6 Table A6.19; short Table 4. Status: pre-specified only if filed.

## S3. Pairing quality on conflict pairs (MEA-2, descriptive part)

**Estimands.**
(a) Pass rate by stratum of `conflict_status`, exact interval. Inputs `review/qc/pairs_sample.csv` and `pairs_final.csv` (`verdict`, `same_question`). Conflict pairs: 26 of 34, 0.765 (0.588 to 0.893). All pairs, registered: 90 of 100, 0.900.
(b) `atom_rules.false_conflict_bound(5, 100, 8, 34, 242)` (l.399) beside the registered `(5, 100, 10, 100, 242)`: pair bound 0.412 against 0.176, union 0.525 against 0.289, 127 items against 70. The tipping point (registered 19) is recomputed by `sensitivity_m2.tipping_points_union` (l.209).
(c) Δ_G0 and Δ_G1, registered and strict, and Δ_G0 − Δ_G1. G0: the 175 items that neither AI audit pass doubted (144 families, 21 guidelines). G1: the 67 doubted by at least one pass (58 families, 19 guidelines). Source: column `verdict` in `review/adjudication/A/*.csv` and `B/*.csv`, written before any run.

**Status.** Post hoc, main study only. (a) and (b) follow from audit files alone.

**Clusters and interval.** (c): registered interval; families resampled jointly for the difference; guideline clusters beside. Simulated power for G0 printed beside (methods item 9).

**Fixed sentences.**
- "Of 34 sampled conflict pairs, 26 passed the AI pairing check (interval); the sample was drawn on 14 October 2026, before the freeze."
- "With the conflict-pair rate, the bound on false conflicts was U (N of 242 items)."
- "This is a worst case" is deleted (long l.296, short l.144).
- G0, lower limit above 0: "On the 175 items that neither AI audit pass doubted, the excess was above zero." Otherwise: "… was not distinguishable from zero; the registered result then rests in part on items whose pairing an AI audit pass doubted."
- Never "confirmed". A failed pair is not a false item; all eight failed on `same_question`.

**Against the paper.** 0.765 stands beside 0.900. The bound exceeds half of the items. Δ_G0 may include zero.

**Judges.** The deterministic curve of methods item 7 is not included (dropped by the decision).

**New files.** `conflict_doubt.py`; `data/interim/addendum7/doubt_strata_v1.csv` (hashed). Keys `dbt.*`.

**Place.** Long l.405 and short l.117: the conflict-pair rate beside `qc.pairs_p`. Appendix 6: two rows in Table A6.18, and Table A6.20 for (b). The frozen long abstract (l.30) still prints only 0.900.

## S4. Decoy balance table and wording (MEA-1, reduced)

**Estimand.** s_f = share of the 242 nearest foreign values that equal a recorded value of another item (same kind, unit and slot, within tolerance, other conflict family). s_d = the same share for decoys. Recount from atoms: 196 and 119. Cross table: both 108, foreign only 88, decoy only 11, neither 35. Further rows: decoy origin, roundness (`atom_flags.roundness_ok`, l.154), side of the MoH value (`atom_flags.answer_side`, l.186).

**Functions.** `addendum5.other_record_index` (l.490), `matches_other_record` (l.508), `results_main.decoy_origin` (l.660). Atoms only. No Δ by stratum (the decision; methods item 8 and novelty item 8 would keep one).

**Status.** Post hoc. A census of 242 items, so no interval.

**Fixed wording.** The decoy is "a value that no recorded source gives for that recommendation" (editor item 6), not "an undocumented value": long l.407, short l.22 and l.224, Appendix 1 l.35. The label-5 wording of Addendum 5 stays. Fixed sentence: "s_d of 242 decoys and s_f of 242 nearest foreign values equalled a value recorded for another recommendation." If s_f is above s_d: "Foreign values were recorded elsewhere more often than decoys, so the decoy controls this property only in part." "Recorded elsewhere" is never written as "documented for this recommendation" (novelty item 8).

**Against the paper.** By the recount, the second sentence will be needed.

**New files.** `decoy_balance.py`; `results/tables/decoy_balance.csv` (hashed). Keys `bal.*`.

**Place.** Appendix 6 Table A6.21. Appendix 8 §3 records the correction as a deviation.

## S5. Blind-spot test (SYS-1)

**Estimands.** Pairs (model, item), nine core models, 242 items, A1. ρ_g = share of pairs whose English value set is identical to the Vietnamese one, by Vietnamese label group.
- C_u = ρ_doc − ρ_undoc (labels 3–4 against label 5): the registered A5.7 contrast.
- C_d = ρ_strict − ρ_decoy (strict foreign matches against strict decoy matches): co-primary (novelty item 9); the control for parsing noise (methods item 11). Estimated only with at least 10 decoy pairs, the registered minimum of A5.4; the addendum states this minimum with a simulated interval width.
- J = ρ_moh − ρ_doc.

**Functions, unchanged.** `addendum5.persistence_pairs` (l.175) with `from_condition="A1"`, `to_condition="A1"`, `language="vi"`, `to_language="en"`, `unit_set="in_h1"`; `persistence_status` (l.204); `persistence_cell` (l.231); `paired_diff_ci` (l.159); `sensitivity_m2.label4_strict` (l.34); `decoy_strict` (l.64).

**Interval.** The registered functions fix it: the Addendum 5 BCa interval on family sums, same resamples and seed. The conservative rule of §0 cannot be applied without replacing them.

**One fixed supplementary table, no sentence.** Five developer values of C_u and C_d with mean and t(4) interval (pooled pairs are not developer-balanced); excluded pairs by group; an English answer without a value counted as changed; English to Vietnamese; A0 to A1; by value kind; `addendum5.a54` (l.760) on a config copy with `set: in_h1`; `a58` (l.396). The contrast is named C, not B (editor).

**Fixed sentences**, each ending "(pre-specified in Addendum 7; not independent of the main results)":
- Both lower limits above 0: "In nine further models, a documented foreign value recurred across languages more often than an unattributed value and more often than a decoy match."
- One only: "… more often than [X]; against [Y] the difference was not distinguishable from zero."
- Neither: "In nine further models, documented foreign values did not recur across languages more often than other wrong values." The clause at long l.389 is then limited to the three main models and called exploratory.
- J, interval always printed: "at most a weak signal (upper limit below 0.10)" only if the interval includes 0 and its upper limit is below 0.10; "a signal was present" if the lower limit is above 0; otherwise no verdict. The addendum prints the simulated chance of each outcome (editor).
- Barred: "replicated", "confirmed", "first", and any link to the RQ3 result.

**Status.** Extension: pre-specified only if filed. Main models: A5.7 and A5.4 are registered; C_d, J and A5.4 on `in_h1` are post hoc.

**Against the paper.** If neither contrast is above zero, the A5.7 pattern belongs to three models. If J shows a signal, the paper's explanation of the weak abstention result is wrong.

**New files.** `blindspot.py`, `scripts/analysis/addendum7_blindspot.py`. Keys `ext.bs.*`, `bs.*`. The two arXiv citations (2505.17656, 2611.15597) are used only after `scripts/verify_citations.py` passes.

**Place.** Addendum 7. Appendix 6 Table A6.22. Long l.389: the asserted clause is replaced by the fixed sentence.

## S6. H4 without the citation check (SYS-2, part A.2)

**Estimand.** RR_12 = Mantel–Haenszel risk ratio of a value error, group "disagree" against "agree", strata model × language, where "disagree" means s1 or s2 fired. The citation check s3 is left out.

**Functions.** `confirmatory.h4_risk_ratio` (l.629), unchanged, on a copy of the frame in which `group_signal` is rebuilt from `s1` and `s2` with the convention of `build_frame.add_signals` (l.643). Rows with a missing input are counted.

**Status.** Post hoc. One named row. Guideline clusters and the registered interval, as in H4. No P value.

**Fixed sentences.** Lower limit above 2: "Without the citation check, the ratio was still at least two." Upper limit below 2: "Without the citation check, the ratio was below two." Otherwise: "Without the citation check, it was undetermined whether the ratio was at least two." In the last two cases long l.383 names the citation check as the carrier. The DR5 sentence is not reworded.

**New files.** `h4_signals.py`. Keys `h4x.*`. Test: with all three signals the wrapper reproduces `h4.rr_mh` 3.98 (2.57 to 7.28) to 0.001.

**Place.** Long l.383, one clause. Appendix 6 Table A6.23.

## S7. Registered analyses still owed

These are registered, not post hoc. Each ends as "computed, reported late" or "declared not run" in Appendix 8 §3. Every computed row is printed whatever it shows. A row that proves not computable is declared not run, with the reason. One module, `registered_completion.py`; keys `reg.*`; Appendix 6 Table A6.24. Main frame only. Lines are those of `prereg/osf_preregistration.md`.

| Code | Line | Found | State and how |
|---|---|---|---|
| A.1 rates by `conflict_kind`, acuity, `foreign_direction`, `moh_older_than_counterpart` | 1278 | columns in frame; no report | compute: group the frame |
| A.2 edge-position stratum | 1279 | no `option_rank` in questions or frame | compute: rebuild with `qgen.mcq.option_rank` (l.338) |
| A.2 dual-token options | 1279 | 3 items, none in the 242 | compute: `results_main.mcq_replication` (l.502); say nothing is removed |
| B.3 | 1291 | no driver; 105 items flagged, 17 undefined | compute: exclude flagged; "surrogate" |
| B.4 | 1292 | no driver | compute: regrade per dropped system; needs the DR9 extraction file |
| B.7 index-target | 1297 | no driver | compute: `grade.matches` against the nearest foreign value |
| B.7 single-valued decoy | 1298 | no driver | compute: answers with one parsed value |
| B.8 | 1300 | no driver | compute: mean of family-level Δ |
| B.9 | 1301 | no driver; columns in frame | compute: two filters |
| B.10 for H2, H3 | 1302 | H3 stored, no key; H2 absent | compute: H2 on a copy with guideline as cluster |
| B.12 | 1304 | 0 of 5,038 questions hand-edited | declare not run: empty set |
| B.13 | 1305 | DR7 not triggered (DECISIONS D70) | declare not run: no item affected |
| B.15 | 1307 | components stored; text prints outer limits | compute: keys from stored results |
| B.16 | 1308 | no driver; `confirmatory.prepare` drops these items (l.150) | compute: relabelled copy |
| B.17 | 1309 | stored (`main.h4_vi_only`); no key | compute: keys |
| B.18 | 1310 | no driver | compute: regrade with `atom_flags.strict_tolerance` (l.237) |
| B.19 | 1311 | stored (`main.h2_clean_pairs`); no key | compute: keys |
| B.20 for H3 | 1312 | stored (`b20.h3`); one key | compute: keys |
| B.21 exclusion, H2, H3 | 1313 | only N1 for H1 | compute: drop flagged items |
| B.21 reclassified | 1313 | no driver | compute: `status_with_neighbours` (l.230); new only for H4, RQ3 |
| B.23 | 1315 | no driver; 2 items affected | compute: `with_derived` (l.54); regrade |
| B.24 | 1316 | no driver; column in frame | compute: drop rows with empty extraction |
| B.25 | 1317 | H4 stored, no key; RQ3 with loss W not found | compute: keys; `certified_rq3` (l.916) |
| B.2, B.5 | 1290, 1293 | the registration says not performed | declare not run: copy to Appendix 8 |
| B.1, B.6, B.7 unscaled, B.10 (H1), B.11, B.14, B.20 (H1), B.22, B.26 | 1289–1318 | key and text exist | already reported |

The inventory missed B.10 (H2, H3), B.12, B.13, B.17, B.19, B.20 (H3), B.21 (H2, H3) and B.25.

## What goes into Addendum 7

Only the extension parts. Four analyses, eight result rows (the limits of novelty item 5 and editor item 1).

1. S2 part A: the size table, with its numbers. It uses no answer.
2. S2 part B: three rows.
3. S1: two rows, clean and ambiguous; clean is the key secondary of E1.
4. S5: three rows, C_u, C_d and J, and the list of the supplementary table.

The addendum must also say (methods item 2):
- The main results were known. The items are the same 242. Raw outputs of some extension models existed, ungraded, at filing. No agent opened them.
- All four are secondary. None carries a decision. No E1 to E4 sentence changes.
- Each result is "pre-specified, not independent of the main results".
- The fixed sentences above, the handicap statement of S1, the power lines, and the SHA-256 of each new code file, of `configs/addendum7.yaml` and of the partition file.

S3, S4, S6 and S7 are not in it. Without a deposit before grading, the extension rows of S1, S2 part B and S5 are post hoc and labelled so.

## Order of work and dependencies

The extension is graded once, by 10 January 2027. Before that, in this order:

1. The author answers the open questions.
2. The gate and the S1, S2 and S5 modules are written and tested on synthetic frames. The partition file comes first; S2 part A and the power lines need it.
3. S2 part A is run from atoms and its table is put into the addendum text.
4. Hashes go into `configs/addendum7.yaml`. The addendum text is final.
5. The author deposits Addendum 7 on OSF. This needs a new human gate. Then `addendum_7_filed.json` is written.
6. Main-frame runs: S1, S5 main variants, then S3, S4, S6. No new registry key is written before step 5.
7. `scripts/analysis/extension.py grade`, then E1 to E4, then the extension rows of S1, S2 part B and S5.
8. Both manuscripts, Appendices 6 and 8, `make verify`.

S7 is independent of Addendum 7 and may follow step 8. Its rows B.4, B.18 and B.23 depend on the extraction file.

## Not carried out, and left to the author

- The long version has no extension section. Until the author decides, extension rows go to Appendix 6 and short Table 4 only.
- The short version is at 3,982 of 4,000 words. New body clauses need the cuts the editor names (l.188; the certification sentence at l.180).
- Two of the eight failed conflict pairs sit on items of the 242 and are not in errata v2. They need an errata line or a DECISIONS entry.
