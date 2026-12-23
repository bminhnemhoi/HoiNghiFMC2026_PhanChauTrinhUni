# Inventory for the method-upgrade design step (23 December 2026)

Scope: a map of what already exists, what the mock reviewers asked for, what data and code allow new
analyses without new model runs, and which registered rules bind any new analysis.

How this file was made. Read-only pass over the repository on branch `t7/long-version-review`. No statistic
was computed on model outputs; only schemas (column names, dtypes), key names of result files, code and
already-written text were read. Nothing under `data/runs/extension/` and no `.env` file was opened. No
outside service was contacted, so this file cites no external reference. Numbers quoted below are copied
from the reviews and addenda in which they were already reported; none is new.

Line numbers refer to the files as they stood at commit `01b4dbf`. Paths are relative to the repository
root `d:\phan chau trinh _ y khoa`.

Conventions: "long" = `manuscript/main.md` (JMIR form); "short" = `manuscript/jamia/main.md` (IJMI form);
"App. N" = `manuscript/appendix/appendix_N_*.md`; "Add. N" = the addendum under `prereg/addenda/`;
"prereg" = `prereg/osf_preregistration.md`. `results.json` = `results/main_dr9/results.json`.

---

## A. Analyses that already exist

### A.1 Primary analysis and its registered companions

| Analysis | What it estimates | Code | Where reported |
| --- | --- | --- | --- |
| H1 (registered rule) | Δ = π_f − π_d at A1, Vietnamese short answers, three open models pooled, H1 set (242 atoms, 191 families, 23 guidelines, 726 answers); π_d weighted by k_i; intersection-union of BCa, expanded BCa, jackknife-t limits and wild cluster bootstrap-t P | `src/vnsoc/analysis/confirmatory.py:342` (`h1_delta`), `:243` (`cluster_interval`), `:300` (`wild_cluster_p`); `results.json: main.h1` | long l.202–212 (Methods), l.288 (Results), Table 4 l.304–319; short l.95, l.142, Table 3 l.148–170; App. 6 §2 |
| E (relative excess) | Δ/(1 − π_d) against the SESOI 0.10 | `confirmatory.py` (same call); `results_main.py:181` (`sesoi_text`) | long l.288; short l.142 and Table 3 row E |
| Attributable share (AS), strict AS, chance-corrected AS | Share of non-concordant answers that match a recorded foreign or superseded value; same after the symmetric strict rule; same minus the decoy rate | `results_main.py:335` (`h1_descriptives`), `:221` (`ratio_ci`) | long l.214–216, l.290; short Table 3 rows AS |
| S1 directional correction | On num/bp atoms, Δ_dir = π_f − ρ·π_d, where ρ = (n_foreign_side + 0.5)/(n_decoy_side + 0.5) counts single-valued answers that match no source by the side of the MoH value they fall on (frame column `side`); ρ is recomputed in every resample | `confirmatory.py:387` (`h1_directional`) | long Textbox 1 l.85–125, l.296; App. 6 §3; short: moved to supplement (stated in Table 3 caption l.148) |
| S2 arithmetic mirrors only | Δ on atoms with `decoy_rule == "mirror_arith"` | `confirmatory.py:419` (`h1_robustness`) | same places as S1 |
| S3 roundness stratum | Δ on atoms with `roundness_ok` (decoy as round as the foreign value) | `confirmatory.py:419` | long l.296, Table 4; short Table 3 row S3 |
| N1 no neighbour overlap | Δ without atoms flagged `moh_neighbour_overlap` (prereg B.21, first variant) | `confirmatory.py:419` | long Table 4; short Table 3 row N1 |
| B.1 pilot and seed atoms excluded | Δ and H3 without `pilot`/`seed_row` atoms | `results.json: b1` | short Table 3 row B.1; long Table 4 |
| B.7 first variant, unscaled decoy | Δ with every k_i = 1 in the weight (`decoy_weight`) | `results.json: main.h1_unscaled_decoy`; key `h1.pi_d_unweighted` | long l.288 (unweighted π_d); App. 6 |
| k_i = 1 subset (Add. 4) | Δ on atoms with one conflicting foreign value | `src/vnsoc/analysis/sensitivity_m2.py:161` (`h1_k1`); `results.json: main.h1_k1` | long l.294; short Table 3 row k = 1 |
| B.10 guideline clusters | Δ with guideline instead of family clusters | `h1_delta(..., cluster_by="guideline")`; `results.json: main.h1_guideline_clusters`, `main.h3_guideline_clusters` | long l.294; short Table 3 row B.10 |
| B.11 plausible decoys | Δ on atoms with `decoy_plausible` | `results.json: b11`; key `h1.b11_delta_ci` | App. 6 §3 |
| B.20 tipping point for false conflicts | Number of worst-case false-conflict atoms that removes the H1 decision, against the bound U_E + U_M applied to 242 atoms | `confirmatory.py:1108` (`tipping_point_h1`); `src/vnsoc/analysis/atom_rules.py:399` (`false_conflict_bound`); `sensitivity_m2.py:209` (`tipping_points_union`); `results.json: b20` | Add. 4 §13 (l.212); long l.296; short l.144 ("This is a worst case") |
| B.22 flagged A3 passages | H3 without atoms whose passage states another value | `results.json: main.h3_without_flagged_passages` | App. 6 |
| B.26 knowable foreign values | Δ and H3 on (atom, model) pairs whose foreign value predates the model cut-off; row C.8 for matches that were not knowable | `results_main.py:671` (`knowable_frame`); `results.json: b26{h1, h3, l4_not_knowable, n_l4_withdrawn}` | App. 6 §8; long Table 4; short Table 3 row B.26 |
| B.17, B.19, B.25 | H4 on Vietnamese served answers; H2 on clean pairs; loss W with crude and MH risk ratio | `results.json: main.h4_vi_only`, `main.h2_clean_pairs`, `main.h4_crude_W`, `main.h4_mh_W` | App. 6 §5 |
| Missing-answer bounds | Δ when every missing answer is a foreign match or a decoy match | `confirmatory.py:1050` (`missing_bounds`); `results.json: main.missing_bounds` | App. 6 |
| H1 by model | Δ per model, registered and strict | `results.json: main.h1_per_model`; post hoc strict version in `src/vnsoc/analysis/condition_shares.py:61` (`h1_by_model`) | App. 6 Table A6.16; short l.146 |
| Multiple-choice replication (A.2) | Δ_MCQ with the k^MCQ-scaled decoy, averaged over two option orders | `results_main.py:502` (`mcq_replication`), `:521` (`mcq_order_agreement`); `results.json: mcq` | long l.296; short Table 3 row MCQ |
| Size and power of the registered rule | Simulated type I error of the H1 rule (0.037; 0.076 under guideline-level dependence; 0.019 with all k = 1) and power at the registered effects | `confirmatory.py:1224` (`simulate_study`); `src/vnsoc/analysis/power_addendum4.py`, `scripts/analysis/power_addendum4.py` | Add. 4 §8 (l.139); App. 6 §7; long l.222–224; short Table 3 caption and l.222 |

### A.2 Sensitivity analyses added before the runs (Add. 4 §10, l.165–177; App. 6 §4, letters a–h)

Letters (c), (d) and (g) are confirmed by long l.232 and l.407. The other letters follow the order of
Add. 4 §10 and App. 6 §4 and were not rechecked one by one.

| Analysis | What it estimates | Code | Where reported |
| --- | --- | --- | --- |
| (a) Full population | Δ over all eligible conflict atoms with a question, with inverse-probability weights from the run set (the reported row has 330 answers) | `results_main.py:624` (`fullpop_atoms`); `src/vnsoc/analysis/weighted.py:32,54`; `results.json: fullpop`, `weighted` | long Table 4; short Table 3 row "full population" |
| (b) Current foreign sources | Δ after dropping foreign records flagged not current, two variants | `results_main.py:654` (`current_source_atoms`), `:643` (`recompute_status`); `results.json: current_check, current_a, current_b` | App. 6 §4 |
| (c) Strict L4, symmetric strict L4 | Δ when a foreign match (and, symmetric form, a decoy match) is withdrawn if the MoH uses the same value for the same parameter elsewhere; the withdrawn answer stays in the denominator | `sensitivity_m2.py:34` (`label4_strict`), `:64` (`decoy_strict`), `:100` (`h1_strict`); `atom_rules.py:249` (`moh_value_index`), `:331` (`matches_moh_elsewhere`); `results.json: strict{registered, strict, strict_symmetric, n_label4, n_label4_not_strict, n_decoy_not_strict}` | Add. 4 §10.3; long l.294 (with strict π_f and π_d, keys `h1.strict_sym_pi_f`, `h1.strict_sym_pi_d`); short l.97, l.142 (withdrawn counts each side, keys `h1.strict_wd_foreign`, `h1.strict_wd_decoy`) |
| (c) Attribution ladder | Δ on five rungs: registered, N1, same parameter (`param`), same slot (`slot`), any MoH value (`all`); each rung symmetric | `sensitivity_m2.py:124` (`h1_ladder`); `atom_rules.STRICT_SCOPES`; `results.json: ladder` | long l.294, Figure 2B (caption l.302); short l.142, Figure 3B |
| Pre-run count of the strict rule | How many conflicting foreign values and decoys equal an MoH value elsewhere (78 vs 12 of 242 for `param`), from atoms alone | `src/vnsoc/analysis/analysis_sets.py:174` (`strict4_prerun`); keys `strict4.*` | Add. 4 §10.3; App. 6 |
| (d) Errata corrected and errata excluded | Δ after known atom errors are corrected (statuses recomputed) or the atoms removed (65 atoms; 19 in H1; 15 leave conflict) | `results_main.py:613` (`errata_sets`); `scripts/analysis/errata_counts.py`, `question_errata_counts.py`; `results.json: errata_sets, errata_corrected, errata_excluded` | Add. 4 §11; App. 3 §6; long l.294; short Table 3 row errata |
| (e) Small numeric differences | Δ without low-stakes atoms (by slot and by relative difference) | `atom_rules.py:162` (`low_stakes`), `:139` (`rel_diff`); `sensitivity_m2.py:191` (`without_low_stakes`); `results.json: lowstakes` | App. 6 §4; key `h1.nolowstakes_delta` |
| (f) Fallback machine, without Vistral | Δ with the fallback GPU rows; Δ on two models | `results.json: fallback_gpu, without_vistral` | App. 6 §4 |
| (g) Decoy origin | Δ by origin of the decoy: rule mirrors (113), borrowed foreign values of another atom (44), agent proposals (85) | `results_main.py:660` (`decoy_origin`); `results.json: decoy_origin{rule, borrowed, agent}`; keys `h1.delta_rule`, `h1.delta_borrowed`, `h1.delta_agent` | long l.296, l.407; short l.144 |
| (h) Misclassification-corrected estimates | Δ, H3 and H4 corrected with the confusion matrix of the label audit | see A.3 | see A.3 |
| Latest-version bias (C.5) | Share of foreign matches that hit the newest versus an older recorded foreign version | `results_main.py:269,294` (`latest_version_bias`) | App. 6 §9 |

### A.3 Label audit (Add. 4 §7, l.125–137)

| Analysis | What it estimates | Code | Where reported |
| --- | --- | --- | --- |
| Design and draw | Stratified sample of graded answers, seed 20261122, two AI passes plus adjudicator as reference labels | `src/vnsoc/analysis/label_audit.py:117,161,181`; data in `review/label_audit/` | App. 5 §3 |
| PPV of L4 and sensitivity of the decoy flag | Agreement of grader labels with the AI reference labels, weighted Clopper-Pearson with cluster design effect | `label_audit.py:211` (`cp_weighted`), `:614` (`ppv_sensitivity`) | short l.24, l.117; long l.276; App. 5 §3, §7 |
| Corrected estimates | Matrix (double-sampling) correction of Δ, H3, H4 | `label_audit.py:469` (`corrected_estimates`), `:594` | long Table 4; short Table 3 row "corrected", l.123 |
| Tipping points for grader error | Error rates at which decisions change | `label_audit.py:416` (`tipping_points`); `results_main.py:193` (`label_audit_rule`) | App. 5 §3; App. 6 |
| A2 signal by error table; H4 on reference labels | H4 recomputed on audited labels | `label_audit.py:650`; `results.json: label_audit.h4_reference_labels` | App. 6 |
| Claude-arm audit | Same check on the commercial arm | `label_audit.py:671–709`; `results.json: label_audit.claude` | App. 5 §7 |
| Keys | | `scripts/analysis/label_audit_keys.py` (keys `label_audit.*`) | |

Every reference label is an AI label. No person checked the labels: the co-author checks (Add. 4 §12,
Annex A) returned no item, `scripts/analysis/coauthor_agreement.py` has not run on real data, and the
fallback statement applies (D107; App. 5 §6–§7; App. 8 §3 "Human sample checks").

### A.4 Exploratory checks registered before unlock (Add. 4 §17, l.249–296)

| Analysis | What it estimates | Code | Where reported |
| --- | --- | --- | --- |
| §17.1 Local-perturbation baseline (GT-FENG Rule 7) | Observed count O of non-concordant single-valued answers that match a recorded foreign or superseded value, against the count after shifting each answer by ±1s … ±5s (s = 2 × tolerance), P = 10,000, seed 20261207; sensitivities: strict, exact, round | `src/vnsoc/analysis/gtfeng.py` (`item_result` l.177, `perturbation_counts` l.254, `perm_pvalue` l.269, `analyse_cell` l.296); `scripts/analysis/gtfeng.py`; `configs/gtfeng.yaml`; keys `gtfeng.*` | long Exploratory l.351–373; short l.186; App. 6 §9 |
| Figure 2C, two baselines | Decoy baseline and perturbation baseline side by side | `scripts/analysis/figure_two_baselines.py` | long Figure 2C (caption l.302) |
| §17.2 Foreign-cue positive control | With the cue "Theo khuyến cáo trong <source>, " on the 726 H1 requests: share giving the cued value, π_f, π_d, MoH share, Δ under the cue, "H1 restricted" | `src/vnsoc/run/posctl.py`; `src/vnsoc/analysis/posctl.py` (`cued` l.72, `shares` l.88, `summary` l.126); `scripts/analysis/posctl.py`; `configs/posctl.yaml`; keys `posctl.*` | long l.361; short l.184 |

These checks, like those of Add. 5, use the labels of the frozen grader 1.3.5 (D91), while the primary
results use grader 1.4.0 (`src/vnsoc/grade_dr9.py`).

### A.5 Addendum 5 (exploratory, registered 8 December 2026 before unlock)

Code for all: `src/vnsoc/analysis/addendum5.py`, `scripts/analysis/addendum5.py`, `configs/addendum5.yaml`,
keys `a5.*`. Reported in App. 6 §9 and long l.361–369; short l.186.

| Id | What it estimates | Function |
| --- | --- | --- |
| A5.1 | Persistence from A1 to A3: share of documented (foreign or superseded) values repeated when the exact passage is given, minus the same share for undocumented values (ρ_doc − ρ_undoc), H3 atoms | `a51` l.259; `persistence_pairs` l.175 |
| A5.2 | Foreign value under the MoH cue among pairs that state it when cued (φ1 − φ0) | `a52` l.470; `conditional_pairs` l.415 |
| A5.3 | Composition of unattributed (L5) answers by code rules T1–T7 (decoy, other record, scale error, near MoH, …) | `a53` l.624; `classify_unattributed` l.565; `other_record_index` l.490 |
| A5.4 | AUROC of the token log-probability for foreign-value answers | `a54` l.760; `auroc_by_model` l.694 |
| A5.5 | FENG value (O − N)/(W − N) of the perturbation baseline | `a55` l.802; `feng_value` l.794 |
| A5.6 | Positive control for the Claude arm | `scripts/analysis/posctl.py`; `tests/test_posctl_claude_arm.py` |
| A5.7 | Persistence across languages (Vietnamese to English) | `a57` l.285 |
| A5.8 | Co-occurrence of foreign matches across the open models (π1 − π0) and agreement on the identical value against 1/k_foreign | `a58` l.396; `model_pairs` l.304 |

### A.6 RQ3 comparators, commercial arm, other descriptive work

| Analysis | What it estimates | Code | Where reported |
| --- | --- | --- | --- |
| RQ3 primary | Simultaneous Clopper-Pearson upper bounds at fixed answer rates; Learn-then-Test; two regimes; re-randomised splits | `confirmatory.py:916` (`certified_rq3`) and following | long l.341–349; short l.180; App. 6 §11 |
| RQ3 comparators | Single-group LTT, conformal risk control, specialty groups (post hoc grouping, D96) | `src/vnsoc/analysis/rq3_comparators.py`; `scripts/analysis/rq3_comparators.py`; `results/main_dr9/rq3_comparators.json`; `configs/rq3_specialty.yaml` | App. 6 Table A6.6, §13 |
| Commercial arm (exploratory, Add. 4 §6) | Registered and strict Δ for two Claude models, never pooled | `src/vnsoc/analysis/api_explore.py`; `results.json: api`; keys `api.*`, `api.*_strict_*` | long l.357 (registered Δ only); short l.188 (strict Δ too) |
| Shares by condition and paired differences (post hoc, D101) | Share of MoH, foreign, superseded values at A0–A3 with cluster-bootstrap intervals; A1 − A0, A2 − A1, A3 − A1 | `src/vnsoc/analysis/condition_shares.py` (`shares` l.29, `differences` l.39); `scripts/analysis/condition_shares.py`; `results/main_dr9/condition_shares.json`; keys `ctx.*`, `h1m.*` | short Table 2 l.125–134, l.121; App. 6 Tables A6.15, A6.16; declared in App. 8 §3 "Further descriptive analyses" |
| Context ladder, stubbornness, retrieval decomposition | RQ2 descriptives | `results_main.py:450,465,478` | long l.321–339; short l.121–123 |
| Version drift (C.4) | P(label 3) against months to cut-off | `results.json: drift` | long l.369 |
| GLMM (descriptive) | Mixed model of labels | `analysis_R/glmm_descriptive.R`; `results/main_dr9/glmm/` | App. 6 |
| Quantization check | 4-bit vs 8-bit Qwen3-8B | `src/vnsoc/analysis/quant_check.py`; keys `quant.*` | App. 6 Table A6.17 |
| Matching sensitivity | Recall of foreign values against the seed table (38.9%) | `scripts/analysis/matching_sensitivity_keys.py`; keys `matchsens.*` | App. 3 §3.3 |
| H1 set versus the rest | Composition of the H1 set against other conflict atoms | `analysis_sets.py:90` (`h1_vs_rest`); keys `h1rest.*` | App. 6 |

### A.7 Errata analyses

| Analysis | What it estimates | Code | Where reported |
| --- | --- | --- | --- |
| Atom and question errata | See (d) above; 18 MCQ items (72 questions) | `data/interim/errata_atoms_v1.csv`, `errata_atoms_v2.csv`, `errata_questions_v1.csv` (hash-registered) | Add. 4 §11; App. 3 §6 |
| Superseded-value audit (D102) | Share of recorded superseded MoH values not confirmed against the older decisions; regrade of affected answers | `scripts/analysis/superseded_audit.py`; `results/main_dr9/superseded_audit.json`; `review/superseded_audit_2026-12-16.md`; keys `supaudit.*` | App. 3 §6 (l.102); App. 8 §3; short l.121 |
| WHO dates (F5 erratum, D107) | Two WHO version dates corrected in text | `scripts/analysis/errata_who_dates.py` | App. 3 §6 (l.104) |
| Cut-off answers of the extension | Count of replies cut off, from the finish field only | `scripts/analysis/cutoff_answers.py`; keys `cutoff.*` | App. 8 §3 |

### A.8 Registered extension (Add. 6), not yet analysed

`src/vnsoc/analysis/extension.py` (`outcomes` l.105, `balanced` l.152, `ladder_slope` l.172,
`between_developers` l.212, `confirmatory` l.242, `secondary` l.287), `scripts/analysis/extension.py`,
`extension_claude.py`, `figure_extension.py`, `configs/extension.yaml`. Hypotheses E1–E4 on nine core models,
cells A0, A1, MD, PC in Vietnamese and A1 in English on the 242 H1 atoms, short answers only (1,210 requests
per model). No A2 or A3 cell, no multiple-choice question and no repeated sample exist for the extension
models. Secondary analyses already registered: Add. 6 §5 (l.88–97).

### A.9 Registered analyses for which no report was found

The registration lists these under §5.6 (prereg l.1272–1333). A keyword search of both manuscripts, all
appendices, the analysis code and the key names of `results/numbers.json` found no result, no driver and no
statement that they were dropped. App. 8 §3 (l.15–47) does not list them as deviations. This was checked
by search, not by a full reading of every appendix table.

| Code | Registered text (prereg line) | State |
| --- | --- | --- |
| A.1 breakdowns | Main rates by `conflict_kind`, acuity, `foreign_direction`, `moh_older_than_counterpart` (l.1278) | Frame columns exist; no report found |
| A.2 edge position | Δ_MCQ by `option_rank` stratum (l.1279, l.1484) | No report found |
| B.3 | Without atoms with `moh_older_than_counterpart` (l.1291) | Column exists; no report found |
| B.4 | Leave one foreign system out: recompute status, regrade, re-estimate H1; decoys kept (l.1292) | No driver found (`results_main.recompute_status` l.643 exists and serves sensitivity b) |
| B.7 second variant | Index-target Δ: match to the nearest conflicting foreign value that the decoy mirrors, with `grade.matches`, against D (l.1297) | No driver found |
| B.7 third variant | Symmetric count: single-valued decoy answers only (l.1298) | No driver found |
| B.8 | Family-weighted Δ, mean of family-level Δ (l.1300) | No driver found |
| B.9 | Only `parse_method = answer_line`; without `unit_assumed` (l.1301) | Columns exist; no report found |
| B.15 | Components of the interval rule reported separately (l.1307) | Text prints the outermost limits only (short l.95) |
| B.16 | RQ3 and H4 with indistinguishable atoms (l.1308) | No report found |
| B.18 | Exact-match grading with `atom_flags.strict_tolerance` (l.1310) | Helper exists (`src/vnsoc/match/atom_flags.py:237`); no driver found |
| B.21 second variant | Neighbour-overlap atoms reclassified as indistinguishable (l.1313) | Helper exists (`atom_flags.py:230`, `status_with_neighbours`); no driver found |
| B.23 | Derived values kept (l.1315) | Helper exists (`atom_flags.py:54`, `with_derived`); no driver found |
| B.24 | Without empty LLM extractions (l.1316) | No report found |
| B.12, B.13 | RQ3 without hand-edited translations; DR7 atoms | Not checked beyond the same search |

Why this matters for the design step: these are registered analyses, so running them late is a completion of
the registration (to be declared in App. 8), not a post hoc idea. Three of them bear directly on concern M2
of the blind review (index-target Δ, single-valued decoy count, family-weighted Δ), and B.4 and B.18 bear on
the specificity of the foreign match.

---

## B. Reviewer concerns and their state in the current manuscripts

Source: `review/jamia_2026-12-16/blind_review.md` (F1 l.59–65; M1–M10 l.69–138; minors l.142–153;
"What would most change my mind" l.360–369) and `review/jamia_2026-12-16/round2/review.md` (20 findings;
"Notes without a replacement string" l.433–441; "Could not check" l.466–472).

Status words: ANSWERED = the requested text or analysis is in the manuscript; PARTLY = wording changed or
part of the request done; OPEN = not done.

### B.1 Blind review

| Id | Concern (short) | Status | Where in the current text, and what is missing |
| --- | --- | --- | --- |
| F1 | No clinical check that the conflicts are conflicts; κ = 0.07 next to 0.900 | OPEN (cannot be closed with data on disk) | short l.91 "No physician reviewed…"; short l.117 gives pairing precision with κ for the foreign-value population (`qcab.kappa_foreign_population`, "agreed only moderately"); short l.222 and long l.272 give κ for the population verdict; long l.272 prints raw agreement (`qcab.agree_pct`). Raw agreement is not printed beside κ in the short text. No physician took part and none may be claimed |
| M1 | H1 set undefined; denominators change | ANSWERED | short l.58 (definition of the H1 set), l.117 (flow 15,625 → 752 → 699 → 662 → 622 → 584 → 242), Table 2 note l.134, Figure 1; long l.264, l.288 |
| M2 | Decoy does not isolate chance: (a) roundness, direction, familiarity; (b) one decoy per item, distance to the nearest foreign value only, k-weighting; (c) who chose the decoys; (d) recall 38.9% so a decoy may be a real foreign value | PARTLY | Wording: short l.58 "Numeric decoys control roughly for distance, not for how familiar a number is in medical text"; short l.224; long l.407. (c) answered at short l.58 (three origins with counts). (d) stated in short l.224. Existing analyses that touch (a): S1 direction, S3 roundness stratum, (g) decoy origin. OPEN: a comparison of decoys and foreign values on roundness, direction and frequency in the MoH corpus; Δ repeated with several eligible decoys per item drawn by code and scored on the stored answers; an alternative to k-weighting beyond unweighted π_d and the k = 1 subset (registered B.7 index-target and B.8 are unreported, see A.9) |
| M3 | AI built the items, graded and audited; corrected Δ is not independent | PARTLY | short l.117 "agreement with the AI reference labels"; short l.222 "the audit that corrects for its errors is itself an AI audit"; long l.276. OPEN: a label sample checked by a person (co-author checks returned nothing) |
| M4 | Strict analysis is a lower bound; report strict π_f and π_d, the number ineligible on each side, Δ on pairs eligible on both sides; describe the ladder figure; say why E1 uses strict Δ; give registered Δ beside E1 | PARTLY | Withdrawn counts: short l.142. "Conservative": short l.97; long l.212. Strict π_f, π_d: long l.294 only. Ladder described: short l.142, long l.294. Why E1 is strict: short l.103. Registered Δ beside E1 is a registered secondary (Add. 6 §5.2) but has no row in short Table 4. OPEN: Δ restricted to atoms whose foreign value and decoy are both eligible under the strict rule (not computed anywhere) |
| M5 | No intervals for shares by condition or for the cue effect; A3 is an upper bound; what do A2 and A3 name | ANSWERED | short Table 2 l.125–134 (MoH and foreign/superseded shares, intervals, n), l.121 (paired differences with intervals), l.62 ("Retrieval prompts also name the MoH; exact-passage prompts cite the decision number"), l.210 ("an upper bound"); App. 6 Table A6.15. Unattributed and no-value shares are in Figure 2 only |
| M6 | Positive control has no baseline; selection on the outcome; recurrence may be item difficulty; perturbation baseline is easier than the decoy | PARTLY | short l.184 "on these pairs, selected because the model had given the foreign value, it often gave the same value when asked for the MoH value"; short l.186 recurrence caveat "which may reflect items that invite any non-concordant answer" and perturbation baseline under the strict rule; long l.365 "The same pattern is expected if these values are simply more common in training text". OPEN: for the same items, the rate of the cued foreign value with no cue and with the MoH cue, beside the rate under the foreign cue. A5.2 gives a conditional contrast at A1 only. For the nine extension models this baseline is registered (`ext.e3.a0_cued`, short l.192); for the three main models it is not reported |
| M7 | Anticonservative test only in Limitations; power without an effect size; E1 with guideline clusters | PARTLY | Size: short Table 3 caption (l.148) and l.222; long Methods l.224. Effect sizes of the power statement are in App. 6 §7 only (short l.99 says "at the registered modest effect"). OPEN: E1 with guideline clusters is not among the secondaries of Add. 6 §5 |
| M8 | Extension replicates across models, not items; no power or between-model SD for E1–E4; base models; E4 on two families; E2 margin | PARTLY | short l.68 "the extension tests whether the patterns hold across models, not across items"; l.103 margin "chosen after the main-study gains had been seen"; l.226; Table 4 l.199 row with `ext.s.sd_models` and `ext.s.e1_between_developers`. Planning values are in Add. 6 §4 (SE 0.021; power about 0.81 at 0.06) but not in the manuscript. Base models of the fine-tunes are not named in Table 1 (search found none). OPEN: new conflict items (new work, not available on disk) |
| M9 | Title names superseded standards; almost no superseded match | PARTLY | short l.121 states how few conflict items asked had a superseded value on record. The title is fixed by Add. 4 §16 and prereg §5.3 |
| M10 | Commercial arm: strict Δ; Claude proposed foreign values and decoys | ANSWERED in short, PARTLY in long | short l.188 (strict Δ; "Claude agents also wrote the questions and proposed the foreign values"); long l.357 gives the registered Δ with the fixed qualifier only, although keys `api.*_strict_*` exist |
| m1 | H4 partly built into its definition; shorten | ANSWERED | short l.180 |
| m2 | H3 wording | ANSWERED | short l.123; Table 3 |
| m3 | Errata row n | ANSWERED | short Table 3 errata row |
| m4 | "70.0 false conflicts" unexplained | PARTLY | short l.144 "This is a worst case", "up to {{b20.false_h1_n}}"; derivation in Add. 4 §13 and App. 6 |
| m5 | Which interval is printed | ANSWERED | short l.95 "the outermost limits are reported" |
| m6 | 38.9% appears twice | Not rechecked here | |
| m7 | Second, ordinary example item | Not found in short text (supplement not rechecked) | |
| m8 | English foreign share | PARTLY | short Table 2 has English rows; no sentence found that states the English foreign share is slightly higher |
| m9 | Retrieval sentence one-sided | ANSWERED as far as checked | short l.121 gives retrieval recall by language "of all questions"; l.216 |
| m10 | Exploratory results unadjusted | ANSWERED | short l.101 |
| m11 | Low concordance on control items | ANSWERED | short l.123; Discussion l.210–218 |
| m12 | Did foreign values have to be current | PARTLY | short l.56 "dated values of the same recommendation"; sensitivity (b) exists; no explicit sentence found |

The three items the reviewer listed under "What would most change my mind" (l.360–369): physician review
(OPEN, not possible here); a full account of the strict analysis including several decoys per item (PARTLY,
see M2 and M4); a table of conditions with intervals (ANSWERED, short Table 2).

### B.2 Round 2 review

D101 (`docs/DECISIONS.md`) records that the 20 findings with replacement strings (1 critical, 9 major,
10 minor) were applied, and the current short text contains them (examples: PPV and sensitivity in the
abstract l.24; precision of the random stratum l.117; decoy origins l.58; corrected Vistral result l.123;
wild bootstrap l.95; "could not be shown" l.230; developers-as-units row l.199).

Notes without a replacement string (l.433–441):

| Note | Status | Where |
| --- | --- | --- |
| Abstract: "flagged 92.5%" of what | OPEN | short l.24 "Disagreement between answers signaled risk but flagged {{h4.disagree_share}}" (abstract is at 249 of 250 words) |
| Abstract: "a comparable undocumented value", although 44 decoys are borrowed documented values | OPEN | short l.22; the body (l.58) states the three origins |
| Extension table: row for the SD between models and the developers-as-units estimate | ANSWERED | short l.199 |
| Table 3: registered rows S1, S2, AS with intervals, H3 B.1/B.26 moved to the supplement | ANSWERED as a declared move | short Table 3 caption l.148 |
| "Wrong answers", which prereg §1.1 does not allow for labels 3–5 | PARTLY | short uses "non-concordant" (l.87 defines it); "wrong" remains at short l.36 and l.38 for other studies' results; long has 13 occurrences of "wrong", some inside fixed sentences of Add. 5 (for example l.365 "undocumented wrong value") and Add. 6 uses "wrong" as an outcome name |
| Retrieval rates and their denominators | ANSWERED as far as checked | short l.121 |
| OSF project s9exr private (403); Zenodo DOI | OPEN (author action) | not checkable from the repository |

Other audits on file: `review/audit_2026-12-19.md` (V1, V2, V4–V6 fixed per D107; V3 CRediT awaits the author).
`review/lit_update_2026-12-08.md` §5 lists five objections; two suggestions there were never done: a
"top-answer share" per model as a familiarity baseline, and a label sample checked by a different model family
or by code only. `review/novelty_ceiling_2026-12-08.md` §4 (l.215–228) lists analyses the project decided
not to add (Δ heterogeneity by slot type; harm weighting; RQ3 extensions; LLM regrading of L5; changing
tolerance, status or decoy; choosing a "best rung"; post hoc examples).

---

## C. Data and code that allow new analyses without new model runs

Names and dtypes only. No outcome statistic was computed.

### C.1 Graded frames

`data/processed/analysis_main_dr9/frame.parquet` (60,150 rows, 98 columns; grader 1.4.0, primary labels).
A sibling directory `data/processed/analysis_main/` exists; it was not opened, and is presumably the
grader 1.3.5 frame (D91) used by the Add. 4 §17 and Add. 5 checks.

| Group | Columns (dtype) |
| --- | --- |
| Request | `run_id`, `model`, `model_version`, `date`, `atom_id`, `question_id`, `format`, `language`, `condition` (string); `sample_idx` (int64); `temperature` (double); `decoding` (string); `max_tokens` (int64); `tokens_in`, `tokens_out` (double); `finish_reason` (string); `logprob` (double); `retrieved_ids` (list<string>); `raw_output`, `backend`, `engine`, `error` (string) |
| Grade | `label` (double); `label_name` (string); `vn_match`, `decoy_match` (bool); `foreign_systems`, `foreign_sources`, `superseded`, `parse_method` (string); `multi`, `partial`, `unit_assumed`, `underspecified`, `needs_llm_pending` (bool); `llm_extraction` (string); **`parsed` (list<string>)**: the repr of every parsed answer value |
| Atom covariates | `guideline`, `conflict_status`, `conflict_family` (string); `k_foreign` (int64); `has_decoy`, `us_unique` (bool); `value_kind`, `slot_type`, `decoy_rule` (string); `roundness_ok` (bool); `decoy_distance_ratio` (double); `moh_neighbour_overlap`, `distinct`, `has_superseded`, `pilot` (bool); `seed_row` (double); `moh_older_than_counterpart` (bool); `foreign_direction`, `conflict_kind`, `acuity`, `moh_scope` (string); `decoy_plausible`, `confirmatory_eligible` (bool); `conflicting_systems` (string); `errata` (bool); `errata_reason` (string); `low_stakes`, `low_stakes_by_slot`, `low_stakes_by_reldiff` (bool); `rel_diff` (double) |
| Sets and design | `runset_group` (string); `sampling_fraction`, `ipw` (double); `grader_validation` (bool); `gv_sample` (double); `has_short_vi`, `has_short_en`, `has_a3`, `has_mcq` (bool); `split`, `split_cluster` (string); `translation_hand_edited`, `passage_has_alt_value` (bool); `in_h1`, `in_h2`, `in_h3`, `in_h4`, `in_dr3`, `in_u`, `in_rq3` (bool); `truncated` (bool); `order_variant`, `k_mcq` (int64) |
| Answer side and signals | `side` (string); `s1`, `s2`, `s3`, `consistency`, `s1_input_missing`, `s2_input_missing` (double); `group_signal` (string) |

`samples.parquet` (42,270 rows, 37 columns): the first 37 columns above (`run_id` … `parsed`), `label` int64.
`glmm_input.parquet` (32,999 rows, 10 columns): `model`, `language`, `condition`, `format`, `group`,
`atom_id`, `guideline`, `slot_type`, `label`, `has_superseded`.

### C.2 Frozen atoms: `data/frozen/atoms_v1.jsonl` (15,625 records; must not change)

Fields: `atom_id`, `guideline`, `page`, `section`, `span`, `span_verified`, `disease`, `intervention`,
`condition`, `population{…}`, `slot_type`, `value_kind`, `unit`, `context{analyte, doses_per_day,
mg_per_ampoule, mg_per_ml, mg_per_tablet, per_ml_of_fluid, weight_kg}`, `cat_options`, `min_schedule_len`,
`required_terms`, `valid_from`, `partially_amended_by`, `moh_scope`, `acuity`,
**`vn[]`**`{lo, hi, unit, cmp, sys, dia, seq, key_drugs, label, text}`,
**`foreign[]`**`{record_id, system, source, version_date, first_version_date, locator, url, fetched_at,
page_sha256, population_match, verified_by, values[]{lo, hi, unit, cmp, sys, dia, seq, key_drugs, label,
text, derived}}`,
**`superseded[]`**`{guideline, page, section, values[]}`,
**`decoy[]`**`{lo, hi, unit, cmp, sys, dia, seq, key_drugs, label, text}`, `decoy_rule`, `decoy_plausible`,
`decoy_plausible_reason`, `roundness_ok`,
**`moh_neighbour[]`**`{context, guideline, page, section, span, values[]}`,
`tolerance` (float), `conflict_status`, `conflict_family`, `k_foreign`, `us_unique`, `confirmatory_eligible`,
`context_checked`, `pilot`, `seed_row`, `extraction{agent, date, method, protocol, protocol_sha256, decoy_rule,
decoy_rounding, decoy_regenerated{from[], round, rule}, internal_conflict, internal_neighbours, restates,
same_value_locations, dr8_sources, notes, …}`.

Other assets on disk: `data/frozen/questions_v1.jsonl`; `data/interim/passages.jsonl`; `data/interim/text/`
(text of the MoH corpus); `data/interim/foreign_values.jsonl`; `data/interim/foreign_record_flags_v1.csv`;
`data/interim/decoy_proposals/`; `data/interim/decoy_regenerated.jsonl`; `data/interim/runset_v1.json`;
`data/processed/rag/`; `review/decoys/`, `review/decoy_plausibility/`; `review/label_audit/`;
App. 3 Table A3.7 (every conflict atom's decoy, rule, origin and rounding).

### C.3 What `src/vnsoc/grade.py` exposes (hash-registered, version 1.3.5; do not edit)

| Function (line) | Signature | Use |
| --- | --- | --- |
| `answer_span` (164) | `(output: str) -> tuple[str, str]` | Text after the answer line |
| `parse_values` (172) | `(text: str, atom: dict, lang: str, synonyms=None, combos=None, resolve: dict \| None = None) -> list` | Parsed (flag, value) pairs; values are `Num`, `BP`, `Schedule`, `Drugs`, `Cat` of `normalize_vi` |
| **`matches`** (248) | `(val, item: dict, atom: dict) -> tuple[bool, bool]` | (contained, partial overlap) of one parsed value in one reference item of any origin, with `atom["tolerance"]`. This is the function for matching an answer against an arbitrary value |
| `classify_value` (429) | `(val, atom: dict, synonyms=None, combos=None) -> dict` | Flags `vn`, `foreign`, `superseded`, `decoy`, `partial`, `foreign_conflict`, `other_conflict`, `extra`, `sources`; it reads `atom["decoy"]`, so a copy of the atom with another decoy rescores the value |
| `grade_short` (643) | `(output: str, atom: dict, lang: str = "vi", synonyms=None, combos=None, extracted: str \| None = None, condition: str \| None = None) -> Grade` | Full label with the registered priority L1–L6 |
| `grade_mcq` (824) | `(output, option_roles) -> Grade` | |
| `_gap` (846) | `(a: dict, b: dict, atom: dict) -> float` | Distance between two items in tolerance units of the atom's scale |
| `others` (918), `compute_tolerance` (926), `conflict_status` (937) | `(atom) -> list[dict]`, `-> float`, `-> str` | `compute_tolerance` takes half the smallest gap between the MoH value and any foreign, superseded or decoy value, so the decoy enters the definition; `check_decoy` keeps every accepted decoy at least 2 × the decoy-free tolerance away |

`src/vnsoc/grade_dr9.py` is the corrected copy (1.4.0) that gives the primary labels.

### C.4 Helpers for the three tasks named in the brief

(i) Rescoring stored answers against other decoy values
- `src/vnsoc/analysis/build_frame.py:359` `value_from_repr(s: str)` turns each string of the frame column
  `parsed` back into a value object; `:367` `answer_values(label, parsed)`; `:376` `same_values(a, b)`.
  With these, `grade.matches(val, alt_item, atom)` scores a stored answer against any candidate value
  without calling a model and without the raw text.
- Candidate decoys by rule: `src/vnsoc/match/decoys.py:198` `decoy_candidates(atom, rule="auto") ->
  ([(decoy, rule, rounding)], reason)`; rules `RULES = ("auto", "mirror_geom", "mirror_far")` (l.39); distance
  band `BAND = (0.8, 1.25)` (l.40); `:188` `mirror_decoy`; `:232` `choose_decoy_detail`; `:81` `nice_steps`.
  Borrowed candidates: `src/vnsoc/match/atom_flags.py:419` `regenerate_decoy(atom, pool=None)`.
  Validity of any candidate: `decoys.py:262` `check_decoy(atom) -> list[str]` (rejects a decoy closer than
  2 × tolerance to an MoH, foreign, superseded, derived or neighbour value).
- Limits. Rule-made candidates exist only for numeric and blood-pressure atoms; the 85 agent decoys of the
  H1 set (mostly drug choices) have no rule-made alternative. The decoy flag counts only inside label 5, so a
  rescoring must keep the grader's priority (MoH, foreign and superseded matches first). Multi-valued answers
  (`multi`) need the same rule as the grader. A new decoy must not change `atom["tolerance"]`. The frozen
  atoms and the registered decoys cannot be replaced; alternatives can only sit beside them.

(ii) Roundness, direction and corpus frequency of a value
- Roundness: `decoys.py:59` `roundness(x) -> float` (largest 1-2-5 step that divides x);
  `atom_flags.py:142` `item_roundness(it, atom)`; `:154` `roundness_ok(atom)`;
  `src/vnsoc/analysis/gtfeng.py:102` `common_roundness(xs)`; frame column `roundness_ok`.
- Direction: `atom_flags.py:364` `foreign_direction(atom)`; `:186` `answer_side(val, atom)` ('foreign' or
  'decoy' side of the MoH value); `:206` `response_side`; `:164` `decoy_distance_ratio(atom)`; frame columns
  `foreign_direction`, `side`, `decoy_distance_ratio`.
- Frequency in the MoH corpus: `src/vnsoc/analysis/atom_rules.py:249` `moh_value_index(atoms,
  include_neighbours=True, scope="all", drugs=None, combos=None)` with scopes `param`, `all`, `slot`,
  `guideline`, `slot_guideline`; `:331` `matches_moh_elsewhere(val, atom, index, scope=None, exclude=None)`;
  `:372` `foreign_matches_moh_elsewhere`; `src/vnsoc/analysis/addendum5.py:490` `other_record_index(atoms)`,
  `:508` `matches_other_record`. These count occurrences among the 15,625 extracted atoms. A count in running
  text would use `data/interim/text/` and `data/interim/passages.jsonl`; no code for that exists.
- A frequency in general training text is not available on disk. Only frequency in the MoH corpus and in the
  recorded foreign values can be measured.

(iii) Reclustering by guideline
- Frame columns `guideline`, `conflict_family`, `split_cluster`; `confirmatory.py:111`
  `cluster_key(d, by="family")`; `h1_delta(..., cluster_by="guideline")` already gives B.10. A family can
  span guidelines. Keys `h1.max_doc_share`, `h1.max_family_size`, `h1.n_family_singletons` describe the
  concentration. The H1 set has 23 guidelines, so guideline clusters give few units.

### C.5 Result files (key names only)

`results/main_dr9/results.json` top level: `meta, collect, frame_report, needs_llm_worklist, audit_draw,
main{h1, h1_per_model, h1_unscaled_decoy, h1_guideline_clusters, h1_robustness, h2, h2_clean_pairs, h3,
h3_guideline_clusters, h3_without_flagged_passages, h4, h4_crude_W, h4_mh_W, h4_vi_only, holm, dr3,
missing_bounds, h1_k1, rq3}, strict, ladder, errata_sets, errata_corrected, errata_excluded, lowstakes,
fullpop, current_check, current_a, current_b, decoy_origin, b1, b11, b26, b20, without_vistral, fallback_gpu,
weighted, label_audit, h1_desc, rq1, fig2a, mcq, rq2, h4_desc, crosstab, rq3_summary, drift, runs, api,
grader`. `results/numbers.json` holds 1,997 keys (prefixes include `a5`, `ctx`, `g135`, `gtfeng`, `h1`,
`h1m`, `label_audit`, `posctl`, `strict4`, `supaudit`, `rq3cmp`, `decoy`, `b20`, `quant`, `power`, `size`).

---

## D. Constraints that bind any new analysis

1. **Everything new is post hoc for the main study.** Add. 5 preamble (l.8): an analysis not listed there or
   in an earlier addendum is labelled post hoc. Prereg §5.6 C.9 (l.1333): any analysis not in the registration
   is exploratory. Prereg §5.3 (l.1194 onward): a sensitivity analysis cannot reverse a decision; no post hoc
   analysis is promoted; the title and the stated contributions are not rewritten.
2. **Reporting rules of Add. 4 §16 (l.236–245), mirrored in long Textbox 3 (l.230–232).** The wording "H1
   supported" is allowed only if the registered rule rejects and the lower limit of Δ stays above zero in four
   analyses taken in order: guideline clusters (B.10), symmetric strict L4, errata-corrected statuses, k_i = 1.
   The attributable share is always printed with its strict counterpart, and the ladder is shown. Fixed rules
   exist for a negative H1, for grader error ("insensitive to grader error" only under the label-audit rule)
   and for the Claude arm (fixed qualifier). "Robust" is reserved for S1/S2 and B.20. **The title is fixed.**
   A new analysis cannot be added to the list of four or replace one of them.
3. **Abstract of the long version is frozen** (`manuscript/abstract_options.md` l.8, l.55, l.85): it is
   exactly Option A′ with the listed alternatives; no sentence may be rewritten after the results; it stands
   at 447 of 450 words. Changes already made are declared in App. 8 §3 ("Abstract"). A new result cannot
   enter this abstract.
4. **Add. 5 results** (`manuscript/interpretation_rules_addendum5.md` l.10–44): exploratory, estimate with
   95% interval, no P value, in App. 6; read by the interval only; never "shows", "demonstrates", "confirms";
   no "trend"; a per-model or English result only beside the pooled Vietnamese one; fixed sentence per
   contrast; the combined sentence is kept only if A5.1, A5.7 and A5.8 are all positive; no A5 result may
   strengthen, weaken or reword a confirmatory decision.
5. **Extension (Add. 6; `manuscript/jamia/interpretation_rules_addendum6.md` l.5–28).** The decision of
   E1–E4 is the one written by `scripts/analysis/extension.py results`; the analysis code is hashed; the
   analysis runs once when all nine models are complete (Add. 6 §6), with no trial mode; deadline 10 January
   2027. Fixed sentences for each outcome; the SD between models and the developers-as-units estimate are
   printed beside E1; the wording of H1 does not change whatever E1 shows; E4 enters the abstract only if E1
   and E4 are both supported; any estimate that pools main and extension models is exploratory (§5.8); a
   later change is a deviation to record in `docs/DECISIONS.md`.
6. **Hash-registered files** (`configs/registered_inputs.yaml`): among them `src/vnsoc/grade.py`,
   `grade_dr9.py`, `normalize_vi.py`, `configs/gtfeng.yaml`, `src/vnsoc/analysis/gtfeng.py`,
   `configs/posctl.yaml`, `src/vnsoc/analysis/posctl.py`, `src/vnsoc/analysis/addendum5.py`,
   `scripts/analysis/addendum5.py`, `configs/addendum5.yaml`, `configs/extension.yaml`,
   `src/vnsoc/analysis/extension.py`, `scripts/analysis/extension.py`, the request and prompt files of every
   run, and `data/frozen/*`. Add. 6 also reuses `sensitivity_m2.py` and `confirmatory.py` unchanged. A changed
   file needs a new registered value recorded in `docs/DECISIONS.md` and an addendum before use. New analyses
   therefore belong in new files that import these modules.
7. **Numbers** enter a manuscript only through `vnsoc.numbers.put()` called from `src/vnsoc/analysis/`,
   `analysis_R/` or `scripts/analysis/`, and are cited as `{{key}}`; `make verify` must pass.
8. **Two grader versions.** Primary labels come from 1.4.0; the Add. 4 §17 and Add. 5 checks use 1.3.5
   labels (D91). A new analysis must name its frame and should not mix the two silently.
9. **Space.** The short version has 3,982 of 4,000 body words and 249 of 250 abstract words; a new result
   needs the supplement or a cut elsewhere.
10. **People.** No physician took part (DR12; D103 keeps the short version away from a journal that needs
    one). The co-authors are students and returned no check. No text may state or imply a human or clinical
    review that did not happen. AI audits are named as AI audits.
11. **Decisions the project already took against some additions** (`review/novelty_ceiling_2026-12-08.md`
    l.215–228): no change of tolerance, conflict status or registered decoy; no choice of a "best rung"; no
    LLM regrading of label 5; no post hoc examples; nothing designed after unlock enters the abstract or
    the conclusions.

### D.1 What the one opportunity allows

The extension answers exist on disk but are not graded and have not been read (commit `40886c6` checked
hashes and the finish field only). An analysis whose code and rules are fixed and filed as a new addendum
before the extension is graded would be pre-specified for the extension models, with these limits:

- It can use only what the extension has: the 242 H1 atoms with their frozen decoys, short answers, cells
  A0, A1, MD and PC in Vietnamese and A1 in English. Nothing that needs A2, A3, multiple-choice questions
  or repeated samples.
- It must sit in new files and call the registered grading path (`extension.grade`, `extension.outcomes`)
  unchanged, and it cannot alter E1–E4, their tests or their fixed sentences. It would be a further
  secondary analysis next to Add. 6 §5.
- Filing an addendum on OSF is an author action, and it has to happen before grading and before the
  10 January 2027 completeness deadline.
- Rules fixed now were written with the main-study results known. That is acceptable for the extension
  models (new answers) but must be said; for the three main models the same analysis remains post hoc.

Requests of the reviewers that fit these limits, since each is computable from the extension answers with
rules that can be fixed today: Δ with several rule-made decoys per item (M2b); the registered but unreported
index-target, single-valued and family-weighted variants (B.7, B.8); strict Δ restricted to atoms eligible on
both sides (M4); E1 with guideline clusters (M7); a decoy-versus-foreign comparison on roundness, direction
and MoH-corpus frequency, which needs atoms only and no model output (M2a); and the rate of the cued foreign
value at A0 and A1 for the same items (M6), part of which Add. 6 already registers through
`ext.e3.a0_cued`.

Requests that no analysis of data on disk can meet: physician review (F1), a person-checked label sample
(M3), new conflict items (M8), and any measure of how common a value is in general training text (M2a,
beyond the MoH corpus).
