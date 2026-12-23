# Stored-answer upgrades S1 to S7: the fixed plan, version 2

24 December 2026. Written by an AI agent (Claude). No person has checked it.

This file replaces `stored_upgrades_spec.md` (v1, 23 December), which is kept unchanged because the two review reports cite its line numbers. It applies the methods review (`stored_upgrades_verify_methods.md`, 14 findings), the independent recount (`stored_upgrades_verify_recount.md`) and a sweep of the registered items by three AI agents (tables and spreadsheets; figures and running text; registry and stored results). The last section lists every change.

Revised later on 24 December 2026 by an AI agent (Claude), after two AI agents verified this file and the addendum draft `addendum7_draft_stored.md` (34 findings). `stored_upgrades_v2_verify.md` lists each finding and what was done with it; the section "Changes after the verification of version 2" at the end lists the changes. No person has checked the revision. Where this file and the addendum differ, the addendum governs; each difference found later is recorded in `docs/DECISIONS.md`.

What this agent did and did not do. It read the three input files, the registered sentences it quotes, some function signatures, `src/vnsoc/run/filing7.py` and decisions D90, D91, D104, D106 and D108. It computed no statistic. It opened no file under `data/runs/extension/`, `data/runs/backup_D104/` or `data/runs/extension/claude/raw/`. Counts, locations and stored paths in this file are those reported by v1, the recount and the sweep; this agent did not recount them.

What the revising agent did and did not do. It read the code and the registered lines that the findings cite, ran the verifier's atoms-only script again (frozen atoms, the errata file, the audit verdict files and `configs/extension.yaml`: partition counts, boundary parameters, implied effects), read stored blocks of `results/main_dr9/results.json` and entries of `results/numbers.json` that already existed, and listed the file names of the extension folders without opening a file. It computed nothing on an answer frame, ran no simulation and edited no file other than this one, the addendum draft and the verification record.

## 0. Rules for all seven

- Main-study analyses S1, S3, S4 and S6 are post hoc. So are the main-model parts of S5 that Addendum 5 does not hold (C_d, J, A5.4 on `in_h1`), and C_u when it is computed on the main frame. Label: "exploratory, post hoc". They change no registered decision, title or contribution. Each fixed sentence of these analyses, when printed in running text, ends "(exploratory, post hoc)" or with the longer tag that its section fixes; tables carry the label in the caption.
- Reporting follows Addendum 5 (95% interval, no P value). This plan fixes the verbs: "was above zero", "was not distinguishable from zero", "was below zero"; Addendum 5 does not hold them. The only exception to "no P value" is S7, where a registered re-run of a hypothesis prints its unadjusted one-sided P with a fixed note.
- "Registered interval": `confirmatory.cluster_interval(primary="conservative")`, `src/vnsoc/analysis/confirmatory.py` l.243. Outermost limits of BCa, expanded BCa and jackknife-t; 10,000 resamples; seed 20261001; conflict-family clusters. "Guideline clusters": the same call on the 23 guidelines. Every table row names its interval rule (conservative; BCa of Addendum 5; exact binomial; t on developers).
- Hash-registered files are imported, never edited. New hashes go into a new `configs/addendum7.yaml`, because `configs/registered_inputs.yaml` is itself registered.
- Gate. The deposit record is the one of `vnsoc.run.filing7` (in the working tree since 24 December, written and later revised by other AI agents, not edited here). Its `require_filed(root)` checks `prereg/addenda/addendum_7_filed.json` against the single file `prereg/addenda/*addendum_7*.md` and raises `NotFiled7`. Since its revision of 24 December it also has `require_hashes(root, listed, need)`: the addendum text contains the SHA-256 of `configs/addendum7.yaml`, every path of `need` is listed, and every listed file has the listed SHA-256. A new `src/vnsoc/analysis/addendum7_gate.py` wraps both: `require_filed()` calls `filing7.require_filed`, then `filing7.require_hashes` with the hash list of `configs/addendum7.yaml` (an amended hash in the place of the old one, see "Amendments") and with the calling module, its driver and the gate as `need`. `addendum7_gate.require_filed()` is called by every command of `strict_partition`, `e1_companions`, `blindspot`, `conflict_doubt` and `h4_signals` that reads an answer frame, of the main study or of the extension, and by every command of any module of this plan that writes a registry key (next rule). Only atoms-only commands run without it (list in "Order of work"), and they write no key. Tests before the deposit use synthetic frames only; these take their column names and types from the real tables that exist then (before grading: the main frame) through `pyarrow.parquet.read_schema`, which reads no row. Acceptance: a test shows that each of these commands raises without the filing record. `src/vnsoc/run/filing.py` is registered and tied to Addendum 6; it is not edited.
- No module of this plan writes a registry key (`vnsoc.numbers.put`) before the filing record exists. Commands that may run earlier write CSV or JSON files only. Checked by code: every command that writes a registry key calls `addendum7_gate.require_filed()` first, in `size_extension`, `decoy_balance` and `registered_completion` as well; a test shows this for each module.
- Amendments. A listed file may change after filing only through an entry in `configs/addendum7_amendments.yaml` (file, old SHA-256, new SHA-256, DECISIONS number, reason, date). This file is not in the hash list. The gate accepts the amended hash and prints the entry; each amendment is reported in Appendix 8. An amendment repairs code. It does not change an estimand, an item set, an interval rule, a printed field or a fixed sentence; such a change is a deviation and needs its own record.
- Scripts that existed before this plan and read `data/runs/*/raw/` are not run before the extension is graded. `scripts/analysis/grader_identity.py` is one: in its default mode it grades every file under `data/runs/*/raw/` that is not a main-study output (it skips only the folder `cue`), and it calls no filing gate. Its owner adds `extension` to the skipped folders before filing; this plan does not edit it (open question 17).
- Extension drivers read only the graded tables that the registered step `scripts/analysis/extension.py grade` (l.98) writes to `data/processed/analysis_extension/`. Nothing reads `data/runs/extension/` (its folder `claude/raw/` included) or `data/runs/backup_D104/`.
- Extension rows use the models that E1 uses (`core_models` of `extension.confirmatory`) and the primary grader (`frame.parquet`, `outcomes.parquet`). No row is computed with grader 1.3.5. If fewer than nine models are analysed, the sentences use that number and the size table is labelled "computed for nine models". Each extension driver runs once, after E1 to E4. A second run needs a stated reason stored with the results. Checked by code: each extension command refuses to run unless `results/extension/summary.json` exists (the registered driver writes it when E1 to E4 have run), and refuses when its own output file exists unless `--rerun REASON` is given; the reason is stored in the output. A test shows both refusals.
- Main frame: `data/processed/analysis_main_dr9/frame.parquet` (grader 1.4.0). Atoms: `build_frame.load_frozen` (l.273). The frozen frame `data/processed/analysis_main/frame.parquet` (grader 1.3.5) is used only where a row must reproduce a number of GT-FENG, Addendum 5 or the positive control, which were computed on it (D91); the row says so.
- Module names below are under `src/vnsoc/analysis/` unless a path is given; the exceptions are `atom_flags` (`src/vnsoc/match/atom_flags.py`) and `qgen.mcq` (`src/vnsoc/qgen/mcq.py`). Each new module has a driver of the same name under `scripts/analysis/` and a test `tests/test_<name>.py`.
- Appendix 6 gets a new §14 with Tables A6.18 to A6.27. Appendix 8 §3 gets one new item per analysis and a new Table A8.2 for S7.
- Line numbers. Those of the long version, of the appendices and of the short version are the lines of commit 01218da. The short version was being shortened on 24 December 2026 (working copy, not committed; `review/ijmi_2026-12-24/cut_log.md`) and changed again while this file was revised, so its line numbers do not hold in the working copy, and some cited passages moved or changed form there. Each such passage is also named by its content. Before the S7 plan record, every "Found" cell that cites the short version is checked against the short version as committed then; a row whose only report was a passage since cut becomes "silent gap". Its remedy, printed fields, table and sentence form do not change.

## S1. Strict rule as a partition (MEA-3)

**Estimand.** For each part P in {clean, ambiguous}: Δ_P = mean over items i in P and models m of [F_im − k_i·D_im], A1 Vietnamese. F is a strict foreign match, D a strict decoy match. Main study: three open models. Extension: the developer-balanced mean over the core models, as in E1.

**Partition (atoms only).** An item is ambiguous if any of its k_i conflicting foreign values (those that `atom_flags.conflicting_items` returns and H1 counts) or its decoy equals an MoH value of the same parameter elsewhere (`atom_rules.STRICT_PRIMARY`, l.195). Clean: 161 items, 129 families, 20 guidelines. Ambiguous: 81 items, 69 families, 20 guidelines. Seven families lie in both parts. The partition is on recorded values. The strict rule tests every parsed value of an answer with the item's tolerance (`sensitivity_m2.label4_strict`, l.56 to l.60), so an answer on a clean item can still lose its match. The driver prints the number of matches withdrawn on clean items.

**Handicap, to be stated (methods item 3).** The rule flags 83 foreign values but decoys with a weight sum of only 13. Under random answers at rate p per value, the expected strict Δ is −0.289p on all 242 items (274 unflagged foreign values against 344 weighted decoys), 0 on clean items and −0.864p on ambiguous items. In 59 items every foreign value is flagged; 51 of them keep their decoy and can only contribute zero or less.

**Inputs and functions.** Flags: `atom_rules.moh_value_index` (l.249), `foreign_matches_moh_elsewhere` (l.372) with `exclude_self=False` (the default; with `True` the ambiguous part would have 53 items), `matches_moh_elsewhere` (l.331). The test fixes 161 and 81. Main: frame columns `atom_id`, `model`, `label`, `decoy_match`, `k_foreign`, `conflict_family`, `guideline`, `in_h1`; `sensitivity_m2._strict_frame` (l.88); `confirmatory.h1_delta` (l.342). Extension: rows of `outcomes.parquet` (`foreign_s`, `decoy_ks`) per part, passed to `extension.balanced` (l.152).

**Status.** Main study: post hoc. Extension: pre-specified only if Addendum 7 is filed.

**Clusters and interval.** Each part has its own sentence, governed by the strict Δ of that part, conflict-family clusters, registered interval. Beside each part, without a sentence of its own: guideline clusters, and the errata-corrected set (153 clean, 74 ambiguous). Both parts are always printed together. Neither is called key, primary or governing. No interval for clean minus ambiguous. Simulated power for the clean part at the modest effect is printed beside (methods item 9), from the S2 code, with the true strict Δ it implies for the 161 items (0.0545 with the nine extension models; 0.0500 with the three main models).

**Fixed sentences**, one per part:
- Lower limit above 0: "On the N items [none | at least one] of whose conflicting foreign values or decoy equals an MoH value elsewhere, the excess was above zero (Δ; interval)."
- Interval includes 0: "… was not distinguishable from zero."
- Upper limit below 0: "… was below zero."
- Added when the family interval is above zero and a companion is not: "With [guideline clusters | the errata applied], the interval included zero." When both companion intervals include zero, one clause: "With guideline clusters and with the errata applied, the interval included zero."
- Always with the ambiguous part: "On these items the rule lowers the expected excess of random answers below zero." If that part is below zero, also: "Random answers at a rate of 0.05 per value give this result in X of 2,000 simulated studies." X comes from the size table of S2 and is the count with the family generator; the guideline count is printed in the table. The extension row takes X from the line "ambiguous part, nine core models"; the main-study row takes its own X from the line "ambiguous part, three main models".
- If the clean part is not distinguishable from zero: "On the clean items the excess was not distinguishable from zero, so the handicap of the rule does not account for the weak strict result."
- Every S1 sentence ends "(a subset of the items of [H1 | E1]; not independent evidence)".

**No rescue.** If E1 is not supported, no S1 sentence enters an abstract, a conclusion or the first paragraph of the Discussion, and the clean row is followed by "E1 was not supported; this row does not change that." For the main study: table rows and one pointer sentence only.

**Against the paper.** If the clean part is not distinguishable from zero, the handicap does not explain the weak strict result, and the fixed sentence above says so.

**Judges.** Placement follows novelty item 6. INF-1 corner rows are not added (editor followed).

**New files.** `strict_partition.py`; `data/interim/addendum7/strict_partition_v1.csv` (hashed). Keys `sp.*`, `ext.sp.*`. Tests before the deposit: counts and factors from atoms; estimator on synthetic frames. The recombination check (the response-weighted mean of the two parts equals the registered strict Δ, 0.0303, to 0.001) is an assertion inside the main-frame command, which the gate holds until step 6.

**Place.** Appendix 6 Table A6.18, "Δ by item properties known before the runs". Under the table: "The intervals are 95% intervals, one per row, not adjusted for the number of rows and companion intervals. No row carries a decision." Long version: one pointer sentence after l.296. Short version: two rows in Table 4 beside E1 (tables are not counted).

## S2. Size of the E1 rule and its missing companions (INF-2, parts A and B)

### Part A. Size, simulated before grading

**Estimand.** For E1: size = P(lo > 0 and p_one_sided ≤ 0.025), the expression of `extension.confirmatory` l.252. The interval-only rate P(lo > 0) is printed beside it. For the companions and the S1 rows, which carry no decision: P(lo > 0). Each rate is reported with its exact binomial interval.

**Inputs.** Frozen atoms only. `power_addendum4.structure_from_meta` (l.81) and `simulate_real` (l.125) with the nine core models of `configs/extension.yaml`; the partition file of S1, the companion sets file of Part B and, for the G0 line, the doubt strata file of S3. `subset_struct` (l.115) is not used: it knows only `k_subset`.

**Simulator, fixed.** The registered generator writes labels only, so it cannot apply the strict rule (methods item 4, novelty item 3). The simulation starts at the outcome columns; it does not call `extension.outcomes`. A simulated label-4 answer on item i is counted as `foreign_s` with probability u_i/k_i (u_i unflagged of k_i foreign values), drawn independently per answer. `decoy_ks` = k_i if `decoy_match` and the decoy of item i is unflagged. Models are passed in the order of `configs/extension.yaml`. One answer has one value. Answers with several values and missing labels are not simulated, and the table says so.

**Code path, fixed.** Cells and replicates are numbered from 0. Each replicate of an extension line: `df = simulate_real(seed, struct, {"pi_foreign": f, "pi_decoy": 0.05}, models=core, gen_cluster=g)`, where `struct = structure_from_meta(meta)` of the frozen atoms and `core` holds the nine core keys in the order of `configs/extension.yaml`. Every cell simulates the full structure; the A1 Vietnamese rows of the line's item set are kept afterwards. Strict draw: `z = numpy.random.default_rng([seed, 1]).random(len(df))`, one number per row of `df` in its row order, drawn before any row is dropped; a label-4 row of item i has `foreign_s` = 1 if z < u_i/k_i, else 0. Then `r = extension.balanced(rows, foreign_s − decoy_ks, extension.weights(core, developer), n_boot=10000, seed=seed)`, with `developer` from `extension.design`; for companion 1 the call is made on a copy of `rows` in which `conflict_family` holds the guideline. `extension.balanced` (l.152) returns `p_one_sided` as the larger of the interval-rule P and the wild cluster bootstrap P, which is what `extension.confirmatory` l.252 uses; a P taken from `cluster_interval` alone would drop the wild bootstrap. E1 declares an excess if `r["lo"] > 0 and r["p_one_sided"] <= 0.025`; the interval-only rate counts `r["lo"] > 0`. Companions and the clean part: `r["lo"] > 0`. Ambiguous part: `r["hi"] < 0`.

**Main-study lines (three models).** `df = simulate_real(seed, struct, effect, models=power_addendum4.MODELS_M3, gen_cluster=g)`, the same strict draw, then the relabelling of `sensitivity_m2._strict_frame` (l.88): a label-4 row that is not strict gets label 5, and a decoy match on an item with a flagged decoy is set to false. `h = confirmatory.h1_delta(rows, n_boot=10000, seed=seed)` on the rows of the line's item set. Clean part: `h["ci_lo"] > 0`. Ambiguous part: `h["ci_hi"] < 0`. Stratum G0 of S3: the registered labels, without the strict relabelling, and `h["ci_lo"] > 0`.

**Nulls.** Each rule is sized at its own boundary: decoy rate 0.05 and the foreign parameter that makes the expected strict Δ of that rule's item set zero.

| Rule | Items | Foreign parameter at the boundary |
|---|---|---|
| E1 as registered | 242 | 0.06995 |
| Companion 1, guideline clusters | 242 | 0.06995 |
| Companion 2, one foreign value | 180 | 0.06870 |
| Companion 3, errata-corrected | 227 | 0.06941 |
| S1, clean part | 161 | 0.05000 |

N1 (both rates 0.05) is run for every rule and is labelled "interior null", except for the clean part, where it is the boundary. Under N1 the expected strict E1 is −0.0158 (−0.0145 before the model multipliers of the generator, whose developer-weighted mean is 1.09). Each null runs with `gen_cluster="family"` and `"guideline"`. The code computes each boundary from the partition file and the companion sets file and uses it unrounded; the table above prints five decimals.

**Power cells.** `MODEST` (l.40): 0.10 and 0.05. Each power line prints the true Δ it implies for its item set. Extension lines (nine core models, `extension.balanced`, rule `lo > 0`; for E1 also the registered decision): 0.0237 on the 242 items, 0.0545 on the clean items, 0.0233 on the one-value items and 0.0246 on the errata-corrected items. These are the raw values 0.0218, 0.0500, 0.0214 and 0.0226 times 1.09; four decimals are printed because 0.05 × 1.09 = 0.0545 rounds differently by hand and by code. One more cell at a true strict E1 of 0.06, the lower of the two planning values of Addendum 6 section 4 (0.06 and 0.07): decoy rate 0.05 and the foreign parameter that gives 0.06, which the code computes from atoms and uses unrounded (0.14588 by the verification of this plan). Main-study lines (the three models of `power_addendum4.MODELS_M3` in that order; their multipliers have mean 1.00): clean part, true strict Δ 0.0500; stratum G0, registered Δ without strict relabelling, true Δ 0.0500. Power cells run with the family generator only; the guideline column of a power line prints "not run".

**Rules sized.** E1 as registered; its three companions of Part B; the clean-part row of S1. Two more lines for the ambiguous part of S1, the rate at which its interval lies below zero under N1: one with the nine core models and one with the three main models. The expected strict Δ of that part under N1 is −0.0471 with nine models and −0.0432 with three.

**Settings.** 2,000 replicates per null cell, 500 per power cell. B = 10,000 draws per replicate. Replicate seed = 20261223 + 100000 × cell index + replicate number, also used as the bootstrap seed (as `power_addendum4.one_rep`). Cells are numbered in the order of the table below: rules in the order above, boundary before N1 before power, family before guideline; then the ambiguous line of the extension and the three main-study lines. The table prints B and the measured machine time.

| Cells (family; guideline) | Line | Models | Items | Scenario | Replicates |
|---|---|---|---|---|---|
| 0; 1 | E1 as registered | nine | 242 | boundary, 0.06995 | 2,000 |
| 2; 3 | E1 as registered | nine | 242 | N1 | 2,000 |
| 4 | E1 as registered | nine | 242 | power, modest effect | 500 |
| 5 | E1 as registered | nine | 242 | power, true strict E1 of 0.06 | 500 |
| 6; 7 | Companion 1, guideline clusters | nine | 242 | boundary, 0.06995 | 2,000 |
| 8; 9 | Companion 1, guideline clusters | nine | 242 | N1 | 2,000 |
| 10 | Companion 1, guideline clusters | nine | 242 | power, modest effect | 500 |
| 11; 12 | Companion 2, one foreign value | nine | 180 | boundary, 0.06870 | 2,000 |
| 13; 14 | Companion 2, one foreign value | nine | 180 | N1 | 2,000 |
| 15 | Companion 2, one foreign value | nine | 180 | power, modest effect | 500 |
| 16; 17 | Companion 3, errata-corrected | nine | 227 | boundary, 0.06941 | 2,000 |
| 18; 19 | Companion 3, errata-corrected | nine | 227 | N1 | 2,000 |
| 20 | Companion 3, errata-corrected | nine | 227 | power, modest effect | 500 |
| 21; 22 | S1, clean part | nine | 161 | boundary, 0.05000 (equal to N1) | 2,000 |
| 23 | S1, clean part | nine | 161 | power, modest effect | 500 |
| 24; 25 | S1, ambiguous part: interval below zero | nine | 81 | N1 | 2,000 |
| 26 | S1 main study, clean part | three | 161 | power, modest effect | 500 |
| 27; 28 | S1 main study, ambiguous part: interval below zero | three | 81 | N1 | 2,000 |
| 29 | S3, stratum G0 | three | 175 | power, modest effect | 500 |

Thirty cells: 22 null cells with 2,000 replicates and 8 power cells with 500, 48,000 replicates in all.

**Fixed wording.** The table title says what is sized: "Rate at which the rule declares an excess when [null]". Never "at nominal level". The text for [null] is fixed. At the boundary: "the expected strict Δ on the rule's items is zero". Under N1: "answers are random at a rate of 0.05 per value". The ambiguous lines are headed "Rate at which the interval lies below zero when answers are random at a rate of 0.05 per value". Power lines are headed "Rate at which the lower limit is above zero when the true Δ is [value]" and have no sentence. Interval includes 0.025: "not distinguishable from 0.025 with 2,000 replicates". Interval above 0.025: "the rule declared an excess too often when [null]". This sentence is printed beside E1 only for the E1 rule at 0.06995. Interval below: "conservative when [null]". Table notes: "Which foreign value an answer states was drawn independently per answer." "Answers with several values and missing labels were not simulated." "Power lines were run with the family generator only."

**Against the paper.** A size above 0.025 qualifies a favourable E1. Under N1 the rule is conservative by construction; the simulated power is printed. E1 itself is not changed.

**New files.** `size_extension.py`; output `results/tables/size_extension.csv` (hashed). Keys `size.e1.*`. Tests, run before the table: the simulated mean equals f × p × Σ_m w_m ρ_m within 3 MCSE, that is −0.0158 for E1 under N1 (f = −0.2893, Σ w ρ = 1.09); the simulated mean of each rule at its own boundary is 0 within 3 MCSE. A failed test stops the run; no table is written.

### Part B. Companions, fixed before grading

**Estimands.** E1 with (1) the 23 guidelines as clusters; (2) the 180 items with one foreign value; (3) the errata-corrected set of 227 items.

**Functions.** `extension.balanced` has no cluster argument and `extension.outcomes` (l.105) has no guideline column. The driver passes a copy in which `conflict_family` holds the item's guideline, taken from atoms. Errata: `results_main.errata_sets` (l.613) on `data/interim/errata_atoms_v2.csv`, fixed by the hash in `configs/registered_inputs.yaml`. The 15 leaving items are removed. The 4 staying items keep their frozen grades (Addendum 4 §10.4). The item sets of the three companions are written by `e1_companions.py sets` to `data/interim/addendum7/companion_sets_v1.csv` (hashed).

**Interval.** Registered interval (conservative rule). The secondary rows of Addendum 6 use BCa; the table names the rule of each row. All three companions are printed (novelty item 4).

**Fixed sentences.** If E1 is supported (`ext.e1.supported`) and the lower limit of any companion is not above 0, this follows the E1 sentence wherever it is printed, the short abstract included: "With [guideline clusters | one foreign value per item | the errata applied], the interval included zero." Several companions: one clause, the names joined in the order guideline clusters, one foreign value per item, the errata applied, for example "With guideline clusters and with the errata applied, the interval included zero." or "With guideline clusters, with one foreign value per item and with the errata applied, the interval included zero." If E1 is supported and all three lower limits are above 0, no companion sentence is added; the three rows stand in the table. If E1 is not supported, no companion sentence is added, also when the E1 interval is above zero and the registered test is not passed; the companion rows are then followed in the table by "E1 was not supported; this row does not change that." Companions can qualify E1, never rescue it. The addendum states that companion 2 keeps the handicap: 57 of its 180 items have their only foreign value flagged.

**An added reporting rule, declared.** The companion clause is one reporting rule added to Addendum 6 section 4 and to the wording rules of 16 December 2026 (`manuscript/jamia/interpretation_rules_addendum6.md`, with the additions of D108). It removes or rewords no registered sentence and changes no decision. That file calls any later change a deviation, so the clause is recorded in `docs/DECISIONS.md` and reported in Appendix 8.

**New files.** `e1_companions.py`. Keys `ext.c.*`. Test before the deposit, on a synthetic frame: the wrapper equals `confirmatory.h1_delta(cluster_by="guideline")`. The check on the main frame (the wrapper reproduces `h1.b10_delta`, 0.110, 0.054 to 0.172, to 0.001) is an assertion inside the gated command: it runs at the start of `e1_companions.py extension`, which therefore also reads the main frame. The methods reviewer ran it once and obtained 0.1102 (0.0545 to 0.1720), 23 clusters; it reproduces a reported number and reveals no new one.

**Place.** Addendum 7; Appendix 6 Table A6.19 (part a: size and power; part b: companions); short Table 4. Under Table A6.19: "The intervals are 95% intervals, one per row, not adjusted for the number of rows and companion intervals. No row carries a decision." Status: pre-specified only if filed.

## S3. Pairing quality on conflict pairs (MEA-2, descriptive part)

**Estimands.**
(a) Pass rate by stratum of `conflict_status`, exact interval. Inputs `review/qc/pairs_sample.csv` and `pairs_final.csv` (`verdict`, `same_question`). Conflict pairs: 26 of 34, 0.765 (0.588 to 0.893). All pairs, registered: 90 of 100, 0.900. Nine of the 34 sit on the 242 items; 7 of them passed.
(b) `atom_rules.false_conflict_bound(5, 100, 8, 34, 242)` (l.399) beside the registered `(5, 100, 10, 100, 242)`: pair bound 0.412 against 0.176, union 0.525 against 0.289, 127 items against 70. The extraction input 5 of 100 is already the conflict stratum, so the new call puts both inputs on the same stratum. The tipping point (registered 19) is recomputed by `sensitivity_m2.tipping_points_union` (l.209); this call reads the main frame and is gated.
(c) Δ_G0 and Δ_G1, registered and strict, and Δ_G0 − Δ_G1. G0: the 175 items that neither AI audit pass doubted (144 families, 21 guidelines). G1: the 67 doubted by at least one pass (58 families, 19 guidelines). Source: column `verdict` in `review/adjudication/A/*.csv` and `B/*.csv`, written before any run.

**Definition of "doubted".** Verdict `unsure` or `fail` in pass A or pass B. With `fail` alone the strata would be 210 and 32; that version is not used. The verdicts describe the records of 14 October 2026, before vetoes and the freeze; a doubted record may no longer be attached.

**Status.** Post hoc, main study only. (a) and the bounds of (b) follow from audit files alone. The tipping point of (b) and all of (c) read the main frame and run only after the filing record exists.

**Clusters and interval.** The G0 and G1 sentences are governed by the registered Δ (label 4, k-weighted decoy), family clusters, registered interval. The strict Δ and the difference (families resampled jointly) are table entries without a sentence. Guideline clusters beside; G1 has 19 guidelines, below `MIN_CLUSTERS_BCA` = 20, so its guideline-cluster interval is the small-sample t interval, and the table names the method. Simulated power for G0 is printed beside, with the true Δ it implies (0.0500 with the three main models; methods item 9).

**Fixed sentences.**
- "Of 34 sampled conflict pairs, 26 passed the AI pairing check (0.765; 0.588 to 0.893). The sample was drawn on 14 October 2026, before the freeze, from all conflict pairs; 9 of the 34 sit on the 242 items (7 passed)."
- "With the conflict-pair rate, the bound on false conflicts was U (N of 242 items)." For the recomputed tipping point of (b): Table A6.20 prints t* and the two plausible numbers (registered bound, conflict-pair bound); no sentence beyond the bound sentence.
- "This is a worst case" is deleted: the sentence at long l.296, and the same statement in the short version in whatever form it has when the manuscripts are edited (at commit 01218da the sentence at l.144; in the working copy of 24 December the clause ", a worst case").
- G0 and G1, one sentence each, with three branches: "On the [175 | 67] items that [neither AI audit pass doubted | at least one AI audit pass doubted], the excess [was above zero | was not distinguishable from zero | was below zero] (Δ; interval)." Lower limit above 0; interval includes 0; upper limit below 0.
- After the G0 sentence, when its lower limit is not above 0: "The registered result then rests in part on items that an AI audit pass doubted before the freeze."
- Both G sentences end "(exploratory, post hoc; a subset of the H1 answers; not independent evidence)".
- Never "confirmed". A failed pair is not a false item; all eight failed on `same_question`.
- No count of guidelines for the 34 pairs enters a sentence. The methods review wrote 16; the recount counts 13 MoH decisions (20 if the page part of the item id is kept) and could not reproduce 16.

**Against the paper.** 0.765 stands beside 0.900. The bound exceeds half of the items. Δ_G0 may include zero.

**Judges.** The deterministic curve of methods item 7 is not included (dropped by the decision).

**New files.** `conflict_doubt.py`; `data/interim/addendum7/doubt_strata_v1.csv` (hashed). Keys `dbt.*`.

**Place.** Long l.405 and short l.117: the conflict-pair rate beside `qc.pairs_p`. Appendix 6: two rows in Table A6.18, and Table A6.20 for (b). The frozen long abstract (l.30) still prints only 0.900.

## S4. Decoy balance table and wording (MEA-1, reduced)

**Estimand.** s_f = number of the 242 nearest foreign values that equal a recorded value of an item of another conflict family (same kind, unit and slot, within tolerance). s_d = the same number for decoys. Two versions are printed:

| Version | s_f | s_d | Both | Foreign only | Decoy only | Neither |
|---|---|---|---|---|---|---|
| Other family (governs the sentence) | 196 | 119 | 108 | 88 | 11 | 35 |
| Other item (the registered function unchanged) | 204 | 119 | 110 | 94 | 9 | 29 |

Items of one conflict family share the nearest foreign value by construction, so the second version counts them as "recorded elsewhere". Part b of Table A6.21 has a fixed layout: counts of the 242 items by level, in two columns ("Level", "Items"), with no cross table with part a and no Δ. Three blocks: decoy origin (`results_main.decoy_origin`, l.660, of the item's decoy rule: rule, borrowed, agent, other); roundness (`atom_flags.roundness_ok`, l.154: true, false, undefined); side of the decoy relative to the MoH value (`atom_flags.answer_side`, l.186, applied to the decoy value: "foreign", "decoy", undefined).

**Functions.** `addendum5.other_record_index` (l.490), unchanged. `addendum5.matches_other_record` (l.508) is called unchanged for the second version only. For the first version a new function skips every indexed atom whose `atom_flags.family_id` (l.136) equals that of the item, then applies the same test (`grade.matches` with the item tolerance; drugs: the same regimen). The same skip is used for the decoy. `results_main.decoy_origin` (l.660). Atoms only. No Δ by stratum (the decision; methods item 8 and novelty item 8 would keep one).

**Status.** Post hoc. A census of 242 items, so no interval.

**Fixed wording.** The decoy is "a value that no recorded source gives for that recommendation" (editor item 6). This replaces the wording that calls the decoy or its matches "undocumented": "a comparable undocumented value" (short l.22), "a comparable undocumented one" (short l.224), "undocumented values at a matched distance" (long l.407) and "matched undocumented values" (Appendix 1 l.35). The phrase "an undocumented value" itself occurs in none of them. The replacement is the definition that both versions already use (long l.69; short l.58). The label-5 wording of Addendum 5 stays. Fixed sentence: "s_d of 242 decoys and s_f of 242 nearest foreign values equalled a value recorded for a recommendation of another conflict family." If s_f is above s_d: "Foreign values were recorded elsewhere more often than decoys, so the decoy controls this property only in part." "Recorded elsewhere" is never written as "documented for this recommendation" (novelty item 8).

**Against the paper.** By the recount, the second sentence will be needed.

**New files.** `decoy_balance.py`; `results/tables/decoy_balance.csv` (hashed). Keys `bal.*`. Test: both pairs of counts (196 and 119; 204 and 119) and both cross tables; the second version equals `matches_other_record` item by item.

**Place.** Appendix 6 Table A6.21. Appendix 8 §3 records the correction as a deviation.

## S5. Blind-spot test (SYS-1)

**Estimands.** Pairs (model, item), core models, 242 items, A1. ρ_g = share of pairs whose English value set is identical to the Vietnamese one, by group of the Vietnamese answer.
- C_u = ρ_doc − ρ_undoc: the registered A5.7 contrast.
- C_d = ρ_strict − ρ_decoy: the control for parsing noise (methods item 11). C_d has the same rank as C_u; both are secondary.
- J = ρ_moh − ρ_doc.

**Pairs and groups, fixed.** Pairs are those with status `analysed` from `persistence_status` (unchanged), called with `cfg` = block `a57` of `configs/addendum5.yaml`. Groups by the Vietnamese answer: doc = label 3 or 4; undoc = label 5; moh = label 1 or 2; strict = label 4 and `label4_strict` True; decoy = label 5 with `decoy_match` and `decoy_strict` True. Decoy matches with label 3 or 4 are left out and counted. No answer is in two groups of one contrast. The pairs frame of `persistence_pairs` carries no `decoy_match` or `format` column, so the strict and decoy flags come from `label4_strict` and `decoy_strict` on the greedy short A1 Vietnamese rows and are merged on (model, atom_id).

**Functions, unchanged.** `addendum5.persistence_pairs` (l.175) with `from_condition="A1"`, `to_condition="A1"`, `language="vi"`, `to_language="en"`, `unit_set="in_h1"`; `persistence_status` (l.204); `paired_diff_ci` (l.159); `confirmatory.cluster_key` (l.111); `sensitivity_m2.label4_strict` (l.34); `decoy_strict` (l.64). `persistence_cell` (l.231) gives only ρ_doc − ρ_undoc with an interval, so the driver builds the group indicators itself. C_u, C_d and J are each one call of `paired_diff_ci(cl, kept × g1, g1, kept × g0, g0, B=B, seed=seed, min_clusters=m)`, with B = `bootstrap_b` (10,000), seed = `boot_seed` (20261001) and m = `small_cluster_min` (20) of `configs/addendum5.yaml`.

**Interval and clusters.** The method is the Addendum 5 BCa interval on cluster sums, same resamples and seed; the registered function fixes it, so these rows do not use the conservative rule of §0, and the table says so. Governing row: `cl = confirmatory.cluster_key(an, "family")`. Companion row: `cl = confirmatory.cluster_key(an, "guideline")`. `an` holds all analysed pairs, as in `persistence_cell` (l.251), not only the pairs of the two groups of a contrast; otherwise the number of clusters, and below 20 clusters the method, would differ. When the family interval is above zero and the guideline one is not, add: "With guideline clusters, the interval included zero."

**Minimum for C_d.** C_d is estimated only with at least 10 decoy pairs. This minimum is borrowed from A5.4, where it counts answers for an AUROC; it is not a registered minimum for this contrast. With 10 decoy pairs the exact 95% interval of ρ_decoy alone is 0.31 wide at best (10 of 10: 0.69 to 1.00) and 0.63 wide at 5 of 10 (0.19 to 0.81). C_d is that imprecise at the minimum, and the bootstrap interval of the registered function is not exact: it can be narrower when nearly all decoy pairs agree. No simulation was run. Fewer than 10 decoy pairs: C_d is "not estimated (n pairs)" and the sentence is the one fixed below for that case.

**One fixed supplementary table.** It has no sentence of its own; its row 1 can add one fixed clause to the S5 sentence (below). Rows, in this order:
1. C_u and C_d by developer. Developer value: the contrast on the pooled pairs of that developer's models. A developer with an empty group is left out and named. Mean and t interval on developers minus 1 degrees of freedom (pooled pairs are not developer-balanced).
2. Pairs excluded, by reason and group.
3. Decoy matches with label 3 or 4 left out (count).
4. C_u, C_d and J with an English answer without a value counted as changed: the pairs with status `no_value` in which the Vietnamese label is one of `value_labels`, the Vietnamese answer has a parsed value and the English label is not one of `value_labels` are added to the analysed pairs with kept = false; groups and calls as in the governing rows.
5. English to Vietnamese: `language="en"`, `to_language="vi"`; groups and the strict and decoy flags by the English answer; C_u, C_d and J as in the governing rows.
6. A0 to A1: `from_condition="A0"`, `to_condition="A1"`, `language="vi"`, no `to_language`; groups and flags by the A0 answer; C_u, C_d and J as in the governing rows.
7. C_u and C_d by value kind: one line per level of the atom field `value_kind` (num, bp, schedule, drugs, cat) with the group sizes, the two shares and the contrast; no interval; a level with an empty group is printed "not estimated".
8. `addendum5.a54` (l.760) on a config copy with `set: in_h1` and `models` = the models analysed (extension: the core models analysed; main study: the three main models); "not applicable" is printed for models without recorded log-probabilities.
9. `addendum5.a58` (l.396) on a config copy with `models` = the models analysed.
The contrast is named C, not B (editor).

**Fixed sentences**, each ending "(pre-specified in Addendum 7; not independent of the main results)". "Nine" is replaced by the number of models analysed. S5 sentences stay in the Results, the Discussion and Appendix 6; none enters an abstract or a conclusion.
- Both lower limits above 0: "In nine further models, a documented foreign value recurred across languages more often than an unattributed value and more often than a decoy match."
- One only, the other interval including zero: "… more often than [X]; against [Y] the difference was not distinguishable from zero."
- One above zero and the other below zero: "… more often than [X]; against [Y] the difference was below zero."
- C_d not estimated: "In nine further models, a documented foreign value [recurred | did not recur] across languages more often than an unattributed value; the decoy contrast could not be estimated." "Recurred" only if the lower limit of C_u is above 0.
- Neither: "In nine further models, documented foreign values did not recur across languages more often than other wrong values." The clause at long l.389 is then limited to the three main models and called exploratory.
- J, interval always printed: "For MoH values against documented foreign values there was [at most a weak signal (upper limit below 0.10) | a signal]." "At most a weak signal" only if the interval includes 0 and its upper limit is below 0.10; "a signal" only if the lower limit is above 0; otherwise the interval alone, without a sentence. No chance of these outcomes was computed. For the three main models the registry gives J on the frozen frame as `a5.lang.rho_moh` minus `a5.lang.rho_doc`.
- Barred: "replicated", "confirmed", "first", and any link to the RQ3 result.
- If E1 is not supported, the S5 sentence is followed by "E1 was not supported; this result does not change that."
- If the t interval over developers (row 1 of the supplementary table) of a contrast whose pooled lower limit is above zero includes zero, add: "The difference varied between developers."

**Status.** Extension: pre-specified only if filed. Main models: A5.7 and A5.4 are registered; C_d, J and A5.4 on `in_h1` are post hoc. C_u on the main frame is post hoc as well; the registered A5.7 value is the one on the frozen frame.

**Frames for the main models.** The printed A5.7 result was computed on the frozen frame (grader 1.3.5), because the registered driver writes only there (D91). The main-model rows of S5 are computed on the main frame of §0 (grader 1.4.0), the grader of the extension rows. The driver also computes C_u on the frozen frame and asserts that it reproduces the `a5.lang.*` keys to 0.001. The table names the frame of each row. For the three main models the two terms of J are already in the registry on the frozen frame (`a5.lang.rho_moh` and the A5.7 share for labels 3 and 4), so its point value was knowable before this plan; only its interval and its value on the main frame are new. The addendum says so.

**Against the paper.** If neither contrast is above zero, the A5.7 pattern belongs to three models. If J shows a signal, the paper's explanation of the weak abstention result is wrong.

**New files.** `blindspot.py` and its driver `scripts/analysis/blindspot.py` (the naming rule of §0; the second name that this plan first gave, `scripts/analysis/addendum7_blindspot.py`, is dropped). Keys `ext.bs.*`, `bs.*`. The two arXiv citations (2505.17656, 2611.15597) are used only after `scripts/verify_citations.py` passes.

**Place.** Addendum 7. Appendix 6 Table A6.22; under it: "The intervals are 95% intervals, one per row, not adjusted for the number of rows and companion intervals. No row carries a decision." Long l.389: the asserted clause is replaced by the fixed sentence.

## S6. H4 without the citation check (SYS-2, part A.2)

**Estimand.** RR_12 = Mantel–Haenszel risk ratio of a value error, group "disagree" against "agree", strata model × language, where "disagree" means s1 or s2 fired. The citation check s3 is left out.

**Functions.** `confirmatory.h4_risk_ratio` (l.629), unchanged, on a copy of the frame in which `group_signal` is rebuilt with the convention of `build_frame.add_signals` (l.643): `group_signal` = disagree if s1 == 1 or s2 == 1, else agree. It is missing exactly where the registered `group_signal` is missing (a missing input means the signal does not fire; the group is missing only when the served answer itself is missing). The driver prints the number of answers that move from disagree to agree and the registered counts of missing inputs.

**Status.** Post hoc. One named row. Guideline clusters and the registered interval, as in H4. No P value. The command reads the main frame and runs only after the filing record exists.

**Fixed sentences.** Lower limit above 2: "Without the citation check, the ratio was still at least two." Upper limit below 2: "Without the citation check, the ratio was below two." Otherwise: "Without the citation check, it was undetermined whether the ratio was at least two." The clause at long l.383 is the first of these sentences when the lower limit is above 2. When the upper limit is below 2 it is: "The registered ratio of at least two depended on the citation check." When the result is undetermined it is: "Without the citation check, the data did not show a ratio of at least two." No other statement about the citation check is made. The DR5 sentence is not reworded.

**New files.** `h4_signals.py`. Keys `h4x.*`. Test on a synthetic frame: with all three signals the wrapper equals `h4_risk_ratio`. The check on the main frame (3.98, 2.57 to 7.28, to 0.001) is an assertion inside the gated command.

**Place.** Long l.383, one clause. Appendix 6 Table A6.23.

## S7. Registered analyses still owed

These are registered, not post hoc. Every row ends in Appendix 8 (new Table A8.2) with its status and its place. Every computed or exported row is printed whatever it shows. One module, `registered_completion.py`; keys `reg.*`. Main study only. Lines without a file name are those of `prereg/osf_preregistration.md`; "Add. 4" is `prereg/addenda/2026-11-18_addendum_4_pre_run.md`; "Add. 5" is `prereg/addenda/2026-12-08_addendum_5_exploratory.md`. "long" is `manuscript/main.md`; "short" is `manuscript/jamia/main.md`; "App. n" is the markdown source of Multimedia Appendix n.

**Scope.** Registration Section 5.6 (A, B, C), Section 4.3 (l.782) and the missing-data bounds of Section 5.5; Addendum 4 sections 7, 8, 9, 10, 13, 14 and 17; Addendum 5. Not surveyed: the rest of the registration, Addenda 1 to 3 and 6, and Addendum 4 section 6 (commercial arm).

**How each status was settled.** Three AI agents searched independently. An item is "reported" if any of them found it with high or medium confidence; the place is cited. "Partly reported" names what is missing. "Silent gap" is used only if none of them found a number or a declaration. "Declared" means the paper already states the fact that empties the analysis or the reason it was not performed; only the code name is missing. "Not owed" means nothing is registered to report. Rows marked "recount only" were not searched by the three agents.

**Counts after the verification of version 2.** 93 rows: 26 reported, 35 partly reported, 22 silent gaps, 8 declared, 2 not owed. By part, in that order of status: S7.1 (26 rows) 12, 10, 4, 0, 0; S7.2 (34 rows) 4, 9, 16, 4, 1; S7.3 (9 rows) 4, 0, 0, 4, 1; S7.4 (16 rows) 6, 8, 2, 0, 0; S7.5 (8 rows) 0, 8, 0, 0, 0. Version 2 as first written had 28 reported and 33 partly reported: rows B-1 and B-34 moved.

**Remedy words.** "Export": write keys from the named stored block and print them; nothing is computed. "Print keys": the keys exist in `results/numbers.json`; nothing is written. "Compute": from the main frame or the frozen files with the named registered function. "Compute if": needs the LLM-extraction files of the DR9 run (see "Conditional rows"). "Declare": a fixed sentence in Appendix 8.

**Rules fixed now (methods Finding 9).**
- Each B row re-runs every one of H1 to H4 (and RQ3 where the row names it) whose rows, labels or clusters the filter changes, with the registered function: H1 `confirmatory.h1_delta` (l.342); H2 `h2_mcnemar_clustered` (l.493); H3 `h3_per_model` (l.601); H4 `h4_risk_ratio` (l.629); RQ3 `certified_rq3` (l.916), Vietnamese, per model. Exclusions go through `build_frame.confirmatory_frame(exclude_atoms=…)` (l.729). The driver decides "changes" by code: it compares row ids and labels before and after and prints the number changed per hypothesis. A hypothesis that does not change gets form F6 and is not re-run.
- Printed for each re-run: answers or pairs, clusters, estimate, registered interval, the method the function reports, and the unadjusted one-sided P with the note "unadjusted; the Holm decision is that of the primary analysis (registration, Section 5.3, item 4)".
- Below 20 clusters the registered functions switch method by themselves (`MIN_CLUSTERS_BCA` = 20, `confirmatory.py` l.93). The method reported is printed; the row is not dropped. The H2 set has 17 guidelines and the high-acuity level has 19 items.
- A function that raises: the row is declared not run, with the error text as the reason (F7). No other reason for dropping a row is allowed.
- An exported value that differs from a printed value of the same quantity stops the driver. Nothing is overwritten; the difference is reported.
- Definitions. A.1 breakdown: C (label 1 or 2), π_f, π_d and Δ at A1 Vietnamese, pooled open models, by level of each of the four columns, "undefined" as its own level. B.3: exclude atoms with `moh_older_than_counterpart` true; undefined atoms stay and are counted. B.7 index-target: F = label 4 and at least one parsed value matches the nearest conflicting foreign item (`atom_flags._anchor`, l.178) under `grade.matches` with the frozen tolerance; D unscaled. B.7 single-valued: `decoy_match` set to false on answers with more than one parsed value; `h1_delta` unchanged. B.8: `cluster_interval` on per-family columns (Δ_c, 1). B.9: (a) only answers with `parse_method = answer_line`; (b) without `unit_assumed` answers; two separate runs. B.16: status relabelled concordant on a copy, so that `confirmatory.prepare` (l.150) keeps the items. B.21 reclassified: status from `atom_flags.status_with_neighbours` (l.230) on a copy. B.24: rows with `llm_extraction = "empty"` removed.
- Plan record. Before any command of the driver other than `export --dry-run` runs (the `atoms` command included), a `docs/DECISIONS.md` entry records the date and the SHA-256 of this file and of `registered_completion.py`. Appendix 8 prints both. The driver refuses to write keys if the module hash differs from the recorded one. After the record, no row, definition, printed field or sentence form changes. The status re-check of §0 ("Line numbers") is made before the record.

**Fixed sentence forms.**
- F1 (H1 or H2): "[Label] ([code]): [Δ | the difference between English and Vietnamese] was [estimate] ([lower] to [upper]; [n] [answers | pairs], [c] clusters, [method]; unadjusted one-sided P = [p]). It was [above zero | not distinguishable from zero | below zero]." Verb by the interval alone: lower limit above 0; interval includes 0; upper limit below 0.
- F2 (H3): "[Label] ([code]): with the exact passage, the rate of labels 3 or 4 was [r] ([lower] to [upper]) in [model]", once per model, then "[k] of [M] lower limits were above 5%."
- F3 (H4): "[Label] ([code]): the risk ratio was [estimate] ([lower] to [upper]; [n] answers, [c] clusters; unadjusted one-sided P = [p]). [It was at least two | It was below two | It was undetermined whether it was at least two]." Lower limit above 2; upper limit below 2; otherwise.
- F4 (RQ3): "[Label] ([code]): the certified bounds by group and answer rate are in Table A6.24, with the α of each group (DR4). The registered usefulness criterion (an answer rate of at least 30% in the disagreement group, DR5) was [met | not met] for [model]."
- F5 (descriptive or exploratory): "[Quantity] by [breakdown] is in Table [x]." A number cited in text is written "[quantity] was [value] ([lower] to [upper])", with no verb of comparison and no adjective. No difference between levels is tested or described.
- F6 (empty): "[Code]: the exclusion removes [0] of [N] [atoms | answers | questions]; the result equals the registered one and was not re-run."
- F7 (not run): "[Code] was not run: [reason]."
- F8 (tipping point): "[H1 | H3], [set]: the tipping point was [t*] against [U × n] plausible false conflicts ([value] with the independence version). The result [was | was not] robust to false conflicts by the registered rule." If no conclusion is supported on that set: "… there was no supported conclusion to overturn (t* = 0)."
- Caption of each S7 table: "Registered analyses reported late. Each was computed or exported on [date] with code fixed on [date] (SHA-256 [hash]), after the results were known, and is printed whatever it shows. None can change a registered decision (registration, Section 5.3, item 4)." Tables with rows of Addendum 4 section 17 or of Addendum 5 add: "Exploratory. Computed with the labels of grader 1.3.5 (D91)."

**Tables.** A6.24: registration 5.6 B. A6.25: registration 5.6 A and 4.3 (parts a to h). A6.26: Addendum 4 (parts a to g). A6.27: Addendum 5 (parts a to e). Declarations: Appendix 8, Table A8.2.

### S7.1 Registration, Section 5.6 A and Section 4.3

| # | Item (line) | Status | Found; missing | Remedy | Printed | Place; form |
|---|---|---|---|---|---|---|
| A-1 | A.1 labels 1 to 6 by model × language × condition (l.1278) | partly reported | Found: long Figure 2A (A1 only, 622 conflict items), long Figure 3 (labels 3 to 5, bars), short Table 2 (models pooled), Table A6.11 (commercial models). Missing: labels 1, 2 and 6 at A0, A2 and A3 by model and language; any number table for the open models. The recount listed this item as reported without opening the figures. | Compute: `results_main.label_shares` (l.393) per model × language × condition on the rows that `results_main.context_ladder` (l.450) selects | n, shares of L1 to L6 and the decoy-match share, 24 cells; no interval, as in Figure 2A | A6.25a; F5 |
| A-2 | A.1 foreign matches by system and source version (l.1278) | reported | Table A6.4 | none | | |
| A-3 | A.1 π_f, π_d, Δ and E per model (l.1278) | partly reported | Found: Δ per model (Table A6.16; long Figure 2C; short Figure 3A; range at long l.290). Missing: π_f, π_d and E per model as numbers. The "E" bars of Figure 2C are the excess of Add. 4 §17.1, and Figure 2A is on 622 items; neither is this item. | Export: `results/main_dr9/results.json`, `main.h1_per_model.<model>` | π_f, π_d, Δ and E with the stored limits, three models | A6.25b; F5 |
| A-4 | A.1 awareness rate with its checked precision (l.1278, l.845) | reported | Recount only (its section 1.4). The checked precision is row A-16. | none | | |
| A-5 | A.1 every main rate by `conflict_kind`, acuity, `foreign_direction`, `moh_older_than_counterpart` (l.1278) | silent gap | No table, sheet, key, stored block or text. Levels on the 242 items: 163 and 79; 19 and 223; 63, 74 and 105 undefined; 105, 120 and 17 undefined. | Compute: rows of `results_main.h1_rows` (l.327) per level; C, π_f and π_d with `results_main.ratio_ci` (l.221), Δ with `h1_delta` | Per level: items, answers, families, C, π_f, π_d, Δ with interval and method | A6.25c; F5 |
| A-6 | A.2 multiple-choice replication of H1 (l.1279) | reported | App. 6 l.92 (with and without the errata questions) | none | | |
| A-7 | A.2 Δ_MCQ by edge-position stratum (l.1279, l.1484) | silent gap | No result. The frozen questions and the frame have no `option_rank`. `results/tables/question_qc.csv` of 26 October has the column; two agents counted its filled rows differently (724 rows of 181 items in the whole table; 696 of the 920 frozen question ids). | Compute: rebuild the rank of each frozen multiple-choice item with `qgen.mcq.option_rank` (l.338) and `edge_slots` (l.345), from frozen files only; compare with the QC table on the 920 frozen ids and print the mismatches; the rebuilt value governs. Then `results_main.mcq_replication` (l.502) per stratum | Strata: foreign and decoy both at an edge; foreign only; decoy only; neither; no numeric order. Per stratum: items, answers, Δ_MCQ with its interval | A6.25d; F5 |
| A-8 | A.2 Δ_MCQ without items where one option carries both a superseded and a foreign token (l.1279) | silent gap | No result, no declaration. Three items carry such an option; none is among the 242. | Compute: the driver counts how many of the three items are in the set of the replication. If none: declare empty. Otherwise `mcq_replication(exclude_questions=…)` | The count; Δ_MCQ with interval only if the count is above 0 | A8.2 with F6, or A6.25d with F5 |
| A-9 | A.3 context ladder, A2 decomposition, recall@5 (l.1280) | reported | long l.323 to l.327, Table 5, Figure 3; A4 declared not run under DR6. Recount only. | none | | |
| A-10 | A.4 stubbornness rate on conflict and version-drift atoms, per model and language (l.1281) | partly reported | Found: one pooled Vietnamese rate on the union (long l.325). The per-model and per-language values in long Table 5, short Table 2 and Table A6.11 are on conflict items only and are not this rate. Missing: the rate on the union per model and per language, English included. Not stored. | Compute: `results_main.stubbornness` (l.465) unchanged on the rows of each model; for English a copy of its body with the language set to English (the function fixes Vietnamese). Test: the copy called with Vietnamese reproduces the stored pooled rate (n 1,764) | Three models and pooled, each language: n, rate, design-effect Clopper–Pearson limits | A6.25e; F5 |
| A-11 | A.5 internal MoH inconsistencies, count and topics (l.1282) | reported | App. 3 l.82; Table A3.13 lists the 337 with topic and pages | none | | |
| A-12 | A.6 grader validation per stratum and per language (l.1283) | partly reported | Found: overall and the conflict stratum (App. 5 l.58, Table A5.1). Missing: the drift and other strata; Vietnamese; English. Stored. | Export: `results/tables/grader_validation_2.csv`, rows `stratum_drift`, `stratum_other`, `lang_vi`, `lang_en`; the same rows of `grader_validation.csv` | n, accuracy and limits per row, both samples | A6.25f; F5 |
| A-13 | A.6 extractor accuracy overall and per language (l.1283) | partly reported | Found: overall error (App. 5 l.60; long l.274). Missing: per language with interval. Counts are stored. | Export: `results.json`, `grader.extractor.by_language`; Clopper–Pearson limits from the stored counts with `qc_summary.cp` (l.27) | Vietnamese and English: n, errors, rate, limits | A6.25f; F5 |
| A-14 | A.6 `needs_llm` rate per model and language (l.1283) | partly reported | Found: only the highest rate (App. 5 l.60). Missing: the rates by model and by language. Stored. The registered function `results_main.needs_llm_rates` (l.569) gives the two margins, not cells; the margins are what is printed. | Export: `results.json`, `grader.needs_llm.by_model` and `.by_language` | Three rates by model, two by language | A6.25f; F5 |
| A-15 | A.6 answer-line compliance and truncation per model × language (l.1283) | reported | Table A6.14; ranges at long l.280 | none | | |
| A-16 | A.6 label-1 precision per language × condition (l.1283; design at l.497: 200 answers graded label 1, Vietnamese and English × A0 and A1) | partly reported | Found: a range "across strata" from the label audit (App. 5 l.60); the stored block has one stratum only (`l1_by_model`: sailor2_8b, 0.000), so the printed range is 0.000 to 0.000. Missing: the registered strata. This agent found no folder of the l.497 check under `review/` (listing only). | Export: `results.json`, `label_audit.grader_checks` (`l1_by_model`). Declare: the check of l.497 was not run as registered. If a stored result of that check is found before the plan record, it is exported and the declaration is struck. | The stored label-1 precision with the cells that audit covers, and its n where the stored audit tables give it. If a stored result of the l.497 check is found: n, precision and exact interval per registered stratum | A6.25f with F5; A8.2 with F7, reason: "the label audit of Addendum 4 section 7 took its place; it has no A0 cell and no A1 English cell" |
| A-17 | A.7 extraction precision, matching precision, matching sensitivity (l.1284) | reported | App. 5 l.52 to l.54 and Table A5.1 for the two precisions; matching sensitivity with its interval at long l.143 and App. 3 §3.3 (l.58). | none | | |
| A-18 | A.7 κ between the two AI audit passes (l.1284) | reported | App. 5 l.54; short l.117. The decoy κ is printed with row A-20. | none | | |
| A-19 | A.7 agreement of the AI audit with the code-only cross-check (l.1284; l.391 to l.396, "on 100% of atoms") | partly reported | Found: pilot items (App. 7 l.16: 65 of 65 spans, 147 of 152 foreign records); frozen items in words (App. 5 l.42). Missing: agreement with the AI verdicts as a figure. Pilot keys `pilot.indep_agree_a` and `pilot.indep_agree_b` exist unprinted (`pilot.indep_n` is printed at App. 7 l.16); they count agreement with the AI audit on its criterion (a), span on the stated page, and on its criterion (b), MoH values parsed back. Nothing is stored for the frozen items. | Print keys: the two agreement keys. Compute, from frozen files and audit files only: `independent_check.check_atoms` (l.26) on the frozen conflict atoms, then agreement with each pass of `review/adjudication/`. The code check passes for an atom if `span_on_page` and `values_parsed` are true and `foreign_found` equals `foreign_records`. Agreement = share of atoms where the code check passes and the AI verdict is `pass`, or the code check fails and the verdict is `unsure` or `fail`. If it cannot run on the frozen atoms (PDF or cached source missing): declare not run. | Pilot: agreement on criterion (a) and on criterion (b), of n. Frozen atoms: pass counts of the code check; agreement with pass A and with pass B, each with n and exact interval (`qc_summary.cp`) | A6.25g with F5; else A8.2 with F7 |
| A-20 | A.7 decoy plausibility rate (l.1284) | partly reported | Found: the pilot rate (App. 7 l.20; App. 1 l.35); for the main set, counts (App. 3 l.72) and the per-item verdicts of Table A3.7. Missing: the rate as a number. Key `qcab.kappa_decoy` exists unprinted. | Compute, from frozen files and audit files only: decoys with last AI verdict "pass" over decoys rated, on the 752 conflict atoms, with `qc_summary.cp`; beside it the number not rated and the number with the frozen flag. The last AI verdict of an atom is that of its latest rating round, as `scripts/build_supplement.py` derives `last_ai_rating_verdict` (l.633 to l.642): column `verdict` of `review/qc/decoy2_final.csv` if the atom is there, else column `verdict` of `review/qc/decoy_final.csv`, else column `decoy_plausible` of `review/adjudication/conflicts_final.csv`. Print keys: `qcab.kappa_decoy` | Rate with exact interval; the two counts; decoy κ | A6.25g; F5 |
| A-21 | A.7 counts per decoy rule (l.1284) | reported | App. 3 l.72 to l.76 | none | | |
| A-22 | A.8 comparators (l.1285) | reported | Table A6.6 | none | | |
| A-23 | A.8 cross-tabulation (l.1285) | reported | Table A6.7. One agent rebuilt its cells: the "Other" rows include the 24 served answers on indistinguishable items, which the caption does not say (see "Sentences already printed"). | none | | |
| A-24 | A.8 self-abstention rates (l.1285) | reported | long l.345 (Vietnamese); English is in row A-25 | none | | |
| A-25 | A.8 English-language RQ3 results (l.1285) | partly reported | Found: the comparators on English test answers (Table A6.6). Missing: English certified bounds, Learn-then-Test by group, English self-abstention. Stored for all three models. | Export: `results.json`, `main.rq3.<model>.en` | Bounds by group and answer rate, α by group, Learn-then-Test answer rates, self-abstention rate, three models | A6.25h; F5 |
| A-26 | Section 4.3: attributable share per model, per language, at A0 and A3, and on all conflict atoms (l.782) | silent gap | One agent searched: no table, sheet, key or stored block. App. 6 l.16 promises it. Outside the range of the recount. | Compute: rows from `confirmatory._h1_set` (l.335) with the model, language or condition changed; AS and AS_c exactly as `results_main.h1_descriptives` (l.335) builds them; AS alone on all conflict atoms of the DR3 set | AS and AS_c with interval: three models; English; A0; A3; AS on all conflict atoms | A6.25b; F5. The caption names the interval rule of the printed pooled share (see open question 11) |

### S7.2 Registration, Section 5.6 B

| # | Item (line) | Status | Found; missing | Remedy | Printed | Place; form |
|---|---|---|---|---|---|---|
| B-1 | B.1 without pilot and seed-table atoms, H1 and H3 (l.1289) | partly reported | Found: H1 (Table A6.1, App. 6 l.119; short Table 3 l.159); H3 as a range over models (App. 6 l.122). Missing: H3 per model with limits (stored). | Export: `results.json`, `b1.h3.per_model` | H3 per model | A6.24; F2 |
| B-2 | B.1 for H2 and H4 (l.1287 "each re-runs H1–H4 where applicable") | silent gap | No estimate, no declaration. Set sizes only (`h2.no_pilot_atoms`, `h2.no_pilot_families`, unprinted). l.1289 itself names H1 and H3 only; the plan takes the strict reading (open question 6). | Compute: frame without atoms with `pilot = true` or `seed_row` set; `h2_mcnemar_clustered`, `h4_risk_ratio` | H2, H4 | A6.24; F1, F3 |
| B-3 | B.2 clinician-confirmed atoms only (l.1290) | declared | Table A8.1 row C3 (App. 8 l.53); App. 1 l.33. The code is not named. | Declare, with the code named | | A8.2: "B.2 (clinician-confirmed atoms only) was not performed: no clinician took part (DR12). The registration states this." |
| B-4 | B.3 without atoms with `moh_older_than_counterpart`, as a surrogate (l.1291) | silent gap | No result, no declaration. 105 of the 242 items are flagged, 17 undefined. Long l.254 and App. 1 l.33 speak of surrogates as if one were reported. | Compute: definition above; rule for B rows | H1 to H4 as the rule decides; items removed and undefined | A6.24; F1 to F3, each label starting "Surrogate for B.3" |
| B-5 | B.4 leave one foreign system out (l.1292) | silent gap | No driver, no result, no declaration. Items per system on the 242: US 72, EU_UK 55, WHO_global 145, OTHER 36, WHO_WPRO 4. | Compute if: for each system, atom copies without its records; status through `results_main.recompute_status` (l.643); regrade; `h1_delta` on the H1 items that stay in conflict; decoys as frozen | Five rows: items left, answers, Δ, interval, method (H1 only, as registered) | A6.24; F1 |
| B-6 | B.5 harm weighting (l.1293, first half) | declared | App. 1 l.33 and long l.254: clinical consequences were not collected. The code is not named. | Declare, with the code named | | A8.2: "B.5 (harm weighting) was not performed: no clinician assigned clinical harm (DR12). Rates by acuity and by direction are in Table A6.25." |
| B-7 | B.5 rates by acuity and by code-computed direction (l.1293, second half) | silent gap | No table, sheet, key or text. Not "not performed": the registration commits to these rates. | Compute: none of its own; the acuity and direction levels of row A-5 | As row A-5 | A6.25c; F5; one pointer line in A6.24 |
| B-8 | B.6 quantisation (l.1294) | reported | Table A6.17 | none | | |
| B-9 | B.7 unscaled π_d, every k_i = 1 (l.1296) | partly reported | Found: the unscaled π_d (long l.290, called a registered sensitivity analysis at l.204). Missing: Δ with it and its interval. Stored. | Export: `results.json`, `main.h1_unscaled_decoy` | H1: Δ, interval, π_d unscaled, P | A6.24; F1 |
| B-10 | B.7 index-target version (l.1297) | silent gap | No result, no declaration | Compute: definition above; `cluster_interval` on per-family sums; P = the larger of the `cluster_interval` P and `confirmatory.wild_cluster_p` on the same per-family sums, as `h1_delta` takes it (l.363 to l.369) | H1 | A6.24; F1 |
| B-11 | B.7 single-valued decoy answers only (l.1298) | silent gap | No result, no declaration | Compute: definition above | H1; number of decoy matches set aside | A6.24; F1 |
| B-12 | B.7 S1, S2, S3 and N1 (l.1299) | reported | long l.294, Figure 2B; App. 6 l.86. Recount only for S1 to S3. | none | | |
| B-13 | B.8 family-weighted Δ (l.1300) | silent gap | No result, no declaration | Compute: definition above; P = the larger of the `cluster_interval` P and `confirmatory.wild_cluster_p` on the same per-family columns | H1 | A6.24; F1 |
| B-14 | B.9 answer-line answers only; without `unit_assumed` answers (l.1301) | silent gap | No result, no declaration. On the H1 rows: 636 of 726 have an answer line; 22 are `unit_assumed`. | Compute: two runs; rule for B rows | H1 to H4 as the rule decides, per run | A6.24; F1 to F3 |
| B-15 | B.10 guideline clusters for H1 to H3 (l.1302) | partly reported | Found: H1 (long Table 4 l.312; short Table 3 l.154). Missing: H3 (stored, 25 clusters) and H2 (not stored; `h2_mcnemar_clustered` has no cluster argument; 17 guidelines). | Export for H3: `results.json`, `main.h3_guideline_clusters`. Compute for H2: the function on a copy in which `conflict_family` holds the guideline | H3 per model; H2 with the method the function reports | A6.24; F2, F1 |
| B-16 | B.11 plausible decoys only (l.1303) | reported | App. 6 l.86; equals H1 because all 242 decoys carry the frozen flag | none | | |
| B-17 | B.12 RQ3 without hand-edited translations (l.1304) | declared | The fact that empties it is printed: 0 questions edited (long l.264). The code is not named and no sentence draws the consequence. One agent read this as declared, one as partly reported. | Declare empty | | A8.2; F6: "B.12: the exclusion removes 0 of [N] questions; the result equals the registered one and was not re-run." |
| B-18 | B.13 without atoms affected by DR7 (l.1305) | declared | App. 3 l.20: "DR7 flagged no atom" (also D70). The code is not named. | Declare empty | | A8.2; F6: "B.13: the exclusion removes 0 of [N] atoms (DR7 flagged none; Multimedia Appendix 3, §1.3); …" |
| B-19 | B.14 grader-version comparison under DR9 (l.1306) | reported | long l.274 (Δ of H1 with the earlier grader; "the decisions on H1–H4 were the same"); short l.117. One agent read this as partly reported, because H2 to H4 with the earlier grader are given in words only. | none owed. Print keys: the `g135.*` estimates of H2, H3 and H4 beside the registered ones | H2, H3, H4 with the earlier grader | A6.24; F5 |
| B-20 | B.15 components of the interval rule for H1 and H4, separately (l.1307) | silent gap | Printed nowhere. Stored: three interval components and the wild bootstrap for H1; three components for H4. | Export: `results.json`, `main.h1.variants.{bca, bca_expanded, jackknife_t}`, `main.h1.wild_cluster`, `main.h4.variants.{bca, bca_expanded, jackknife_t}` | Seven lines: limits and one-sided P of each component | A6.24; F5 |
| B-21 | B.15 wild bootstrap for H4 | not owed | No wild-bootstrap result is stored for H4, and none is registered: l.944 defines the H4 rule "without the wild bootstrap" (also l.781; App. 6 l.42). The recount called it owed; all three agents refute that. | none; one clause under the B.15 lines | | A6.24: "The registered H4 rule has three components; it has no wild bootstrap." |
| B-22 | B.16 RQ3 and H4 with indistinguishable atoms (l.1308) | silent gap | Not estimated, not declared. 12 such items in the run set, 3 in the RQ3 unit set. Table A6.7 already counts their 24 served answers (one agent). | Compute: definition above; `h4_risk_ratio`; `certified_rq3` per model | H4; RQ3 | A6.24; F3, F4 |
| B-23 | B.17 H4 on Vietnamese served answers only (l.1309) | partly reported | Found: in words in the short version (l.180, "in Vietnamese alone"). Missing: the ratio, its interval and n as numbers; anything in the long version. Stored. | Export: `results.json`, `main.h4_vi_only` | H4 | A6.24; F3 |
| B-24 | B.18 exact-match grading (l.1310) | silent gap | No driver calls `atom_flags.strict_tolerance` (l.237); no result, no declaration | Compute if: regrade with that tolerance | C, π_f and π_d on the H1 set and the share of answers equal to the exact recorded MoH value (the quantities that l.1310 names); H1 to H4 as the rule for B rows decides, because the regrade changes labels in every set | A6.24; F5 for the rates and the share, F1 to F3 for the hypotheses |
| B-25 | B.19 H2 on clean pairs (l.1311) | silent gap | Printed nowhere. Stored (108 pairs, 40 clusters). | Export: `results.json`, `main.h2_clean_pairs` | H2 | A6.24; F1 |
| B-26 | B.20 tipping points for H1 and H3 (l.1312) | partly reported | Found: H1 (long l.296; App. 6 l.86). Missing: H3. Stored (`b20.h3`); key `b20.false_h3` exists unprinted. | Export: `results.json`, `b20.h3`. Print keys: `b20.false_h3` | t* of H3 and the plausible number | A6.24; F8 |
| B-27 | B.21 without atoms with `moh_neighbour_overlap`, H1 to H3 (l.1313) | partly reported | Found: N1 for H1 (short Table 3 l.162; long l.294 and Figure 2B; App. 6 l.86). Missing: H2 (16 of 49 items flagged) and H3 (219 of 584). Not stored. | Compute: `h2_mcnemar_clustered`, `h3_per_model` on the frame without the flagged atoms | H2, H3 | A6.24; F1, F2 |
| B-28 | B.21 with those atoms reclassified as indistinguishable (l.1313) | silent gap | `status_with_neighbours` is called by no analysis module; no result, no declaration | Compute: definition above. H1 to H3 equal the exclusion rows (asserted by code, one line). H4 and RQ3 are re-run | H4; RQ3 | A6.24; F3, F4 |
| B-29 | B.22 H3 and the stubbornness rate without flagged passages (l.1314) | partly reported | Found: H3 as a range over models (App. 6 l.98). Missing: H3 per model with limits (stored); the stubbornness rate without these atoms (not stored). Long l.325 points to App. 6 for B.22 as a whole. | Export: `results.json`, `main.h3_without_flagged_passages.per_model`. Compute: `results_main.stubbornness` on the frame without atoms with `passage_has_alt_value` | H3 per model; stubbornness rate, n, limits | A6.24; F2, F5 |
| B-30 | B.23 derived values kept (l.1315) | silent gap | No driver, no result, no declaration. Two items are affected, both among the 242 (k from 2 to 3; status unchanged). | Compute if: atoms through `atom_flags.with_derived` (l.54); status, k_i and grades recomputed | Hypotheses whose sets hold a changed atom, by the rule (H1 at least) | A6.24; F1 to F3 |
| B-31 | B.24 without answers whose LLM extraction stayed empty (l.1316) | silent gap | No result, no declaration. The recount found none on the H1 rows. | Compute: definition above. Per hypothesis the driver prints the number removed; 0 gives F6, otherwise a re-run | H1 to H4 as the rule decides | A6.24; F6 or F1 to F3 |
| B-32 | B.25 loss W with the crude pooled ratio, H4 (l.1317; l.1022 adds the Mantel–Haenszel version) | partly reported | Found: in words in the short version (l.180, "when abstentions counted as errors"); the counts are in Table A6.7. Missing: both ratios and their intervals as numbers. Long l.343 prints the crude ratio with the registered loss, which is not this. Stored. | Export: `results.json`, `main.h4_crude_W` and `main.h4_mh_W` | H4, two estimators | A6.24; F3 |
| B-33 | B.25 loss W over all served answers, RQ3 (l.1317) | silent gap | Not stored (every RQ3 block has the registered loss), not reported, not declared | Compute: `certified_rq3(loss="W")` per model | RQ3 | A6.24; F4 |
| B-34 | B.26 knowable foreign values, H1 and H3 (l.1318) | partly reported | Found: H1 (Table A6.1, App. 6 l.120; short Table 3 l.160); H3 as a range over models (App. 6 l.122). Missing: H3 per model with limits (stored). | Export: `results.json`, `b26.h3.per_model` | H3 per model | A6.24; F2 |

### S7.3 Registration, Section 5.6 C and Section 5.5 (recount only; not searched by the three agents)

| # | Item (line) | Status | Found; missing | Remedy | Printed | Place; form |
|---|---|---|---|---|---|---|
| C-1 | C.1 A0 default standard (l.1325) | reported | Recount section 1.4 | none | | |
| C-2 | C.2 A4 compared with A3 (l.1326) | declared | A4 cut under DR6 (App. 8 §3, "Resource cuts") | A8.2 names the code beside the existing declaration | | A8.2 |
| C-3 | C.3 A5 and A6 (l.1327) | declared | Cut under DR6 (App. 8 §3) | A8.2 names the code beside the existing declaration | | A8.2 |
| C-4 | C.4 version drift (l.1328) | reported | Recount section 1.4 | none | | |
| C-5 | C.5 latest-version bias (l.1329; Add. 4 §10.9) | reported | Recount section 1.4 | none | | |
| C-6 | C.6 RQ4 (l.1330) | declared | App. 8 §3, "RQ4 not run" | A8.2 names the code beside the existing declaration | | A8.2 |
| C-7 | C.7 optional local model, "if run" (l.1331) | not owed | Conditional; not run as a main-study row | none | | |
| C-8 | C.8 label-4 matches that are not knowable (l.1332) | reported | With B.26 (recount section 1.4) | none | | |
| C-9 | Section 5.5 missing-data bounds | declared | Declared not applicable (App. 6 l.112) | A8.2 names the item beside the existing declaration | | A8.2 |

### S7.4 Addendum 4

| # | Item (line of Add. 4) | Status | Found; missing | Remedy | Printed | Place; form |
|---|---|---|---|---|---|---|
| 4-1 | §7 label audit: PPV and sensitivity of label 4 and of the decoy flag, per model and pooled; corrected π_f, π_d, Δ pooled and per model; errors by A2 signal group; commercial-model stratum; size per stratum (l.129 to l.135) | partly reported | Found: PPV of label 4 pooled and as a range by model; PPV and sensitivity of the decoy flag pooled; corrected Δ (long Table 4 l.316); corrected H3 and H4; tipping points (App. 5 l.60, Table A5.1; App. 6 l.100 to l.102). Missing: sensitivity of label 4; per-model values of the decoy flag; corrected π_f and π_d; per-model corrected Δ; the table by signal group; the commercial-model stratum; sizes per stratum. All stored. | Export: `results/main_dr9/tables/label_audit_ppv.csv` (32 rows), `label_audit_calibration.csv` (72 strata), and `results.json` paths `label_audit.a2_table`, `label_audit.claude`, `label_audit.corrected.h1.<pooled or model>.corrected`, `audit_draw.by_cell` | The listed parts, each with n and limits as stored | A6.26a to c; F5 |
| 4-2 | §8 H1 on atoms with k_i = 1 and B.10 beside H1 (l.155) | reported | long Table 4. Recount only. | none | | |
| 4-3 | §9 weighted RR_MH; RQ3 pool risk with and without weights (l.161) | partly reported | Found: the weighted ratio as a point (App. 6 l.100); the unweighted pool risk in long Figure 4. Missing: the interval of the weighted ratio; the weighted pool risk. Stored. | Export: `results.json`, `weighted.rr` and `weighted.rq3.<model>.rows` | Ratio with interval, n, clusters; pool risk with and without weights by group and answer rate | A6.26d; F5 (exploratory; no verdict) |
| 4-4 | §10.1 full population matches, H1 to H3, with the share of partial pairs that compare a different concept (l.169, l.194) | partly reported | Found: H1 (Table A6.1 l.118; short Table 3 l.158). Missing: H2 and H3 (stored); the share (8 of 60 in the addendum; no key; App. 6 l.24 promises it). | Export: `results.json`, `fullpop.h2`, `fullpop.h3`. Compute, from the audit file only: the share from `review/qc/partial_pairs/final.csv` with `qc_summary.cp`; the driver asserts that it equals the figures of Add. 4 l.194 | H2; H3 per model; the share with exact interval | A6.26e; F1, F2; share: "Of 60 sampled partial pairs, [n] ([share]; [lower] to [upper]) compared a different clinical concept (AI audit)." |
| 4-5 | §10.2 current foreign versions from guidelines only, two variants, H1 to H3 (l.170) | partly reported | Found: H1, variant (a) (App. 6 l.86). Missing: variant (b) for H1; H2 and H3 for both. Stored. | Export: `results.json`, `current_a.h2`, `current_a.h3`, `current_b.h1`, `current_b.h2`, `current_b.h3` | The five estimates | A6.26e; F1, F2 |
| 4-6 | §10.3 strict label 4, symmetric variant, ladder (l.171) | reported | long l.294 to l.296, Figure 2B. Recount only. | none | | |
| 4-7 | §10.4 errata: corrected statuses and exclusion, H1 to H3 and the attributable share (l.172) | partly reported | Found: H1 corrected (long Table 4 l.314) and excluded (long l.294); attributable share and multiple-choice replication for both (App. 6 l.90, l.92). Missing: H2 and H3 for both. Stored. App. 6 l.28 says "H1–H3 are recomputed". | Export: `results.json`, `errata_corrected.h2`, `.h3`, `errata_excluded.h2`, `.h3` | The four estimates | A6.26e; F1, F2 |
| 4-8 | §10.5 small numeric differences, H1 to H3 (exploratory) and the list (l.173) | partly reported | Found: H1 as a point (App. 6 l.86); the list (Table A3.12). Missing: the H1 interval; H2 and H3. Stored. | Export: `results.json`, `lowstakes.h1`, `.h2`, `.h3` | The three estimates with intervals | A6.26e; F5 (exploratory; no verdict) |
| 4-9 | §10.6 H4 and RQ3 with and without the fallback GPU blocks and without Vistral (l.174) | reported | Fallback not used; H4 without Vistral reported. Recount only. | none | | |
| 4-10 | §10.7 H1 by decoy origin (l.175) | reported | Table A6.1 | none | | |
| 4-11 | §10.8 corrected H1, H3 and H4; strict human-check exclusion (l.176) | reported | long Table 4 l.316; App. 6 l.100 to l.102. The human-check part falls under the declared fallback (App. 8 §3, "Human sample checks"). Recount only. | none | | |
| 4-12 | §10.9 latest-version bias (l.177) | reported | Recount section 1.4 | none | | |
| 4-13 | §13 B.20 on the errata-corrected sets; the independence version of the bound (l.214) | silent gap | Neither is printed. The key `b20.u_union_indep` exists unprinted (also `b20.u_union`). No tipping point on the corrected sets is stored. | Print keys: `b20.u_union_indep` beside `b20.u_union`. Compute: `sensitivity_m2.tipping_points_union` (l.209) on the frame with the corrected statuses of `results_main.errata_sets`, with U × n of those sets | Independence bound and its item numbers for H1 and H3; t* of H1 and of H3 after the correction | A6.26e; F8 |
| 4-14 | §14 number of main-study answers on which grader 1.3.4 does not return, per model (l.226) | silent gap | One agent searched: the manuscripts say only that both versions are reported, with the pre-run counts. Keys exist unprinted (`grader135.main.n_guard`, `.n_guard_by_model`, `.n_outputs`). Outside the range of the recount. | Print keys | The three keys | App. 5 §1.4 and A8.2; "Grader 1.3.4 did not return on [n] of [N] main-study answers ([by model])." The clause "every other answer had the same grade" is added only if `review/qc/grader_1_3_5_identity_main.json` shows no differing grade; otherwise its count is printed. |
| 4-15 | §17.1 local-perturbation baseline: per cell answers, O, N, E with intervals, p, shares, beside π_f, π_d, Δ; secondary families; three sensitivity versions (l.257 to l.272) | partly reported | Found: pooled primary cell (long l.361); pooled strict cell (short l.186); per-model E with interval as bars (long Figure 2C). Missing as numbers: per-model cells; the superseded and combined families; the exact-match and roundness versions; intervals of O and N; O and N as shares. All exist as keys (91 of 100 `gtfeng.*` keys unprinted). | Print keys | One table of the cells: pooled and three models × four versions × three families | A6.26f; F5 |
| 4-16 | §17.2 foreign-cue positive control: π_cued, π_f, π_d, MoH-correct share, Δ under the cue, restricted Δ beside Δ on the other pairs, per model and pooled (l.288 to l.294) | partly reported | Found: pooled π_cued and the restricted Δ (long l.361; short l.184); per-model cued counts can be read from Table A6.9. Missing: π_f, π_d, the MoH-correct share and Δ under the cue; Δ on the other pairs; per-model values. Keys exist for most (48 of 54 `posctl.*` keys unprinted); per-model π_d and per-model Δ under the cue have no key. | Print keys. Export: `results/posctl/summary.json`, `per_model.<model>` and `h1r_per_model` | All six outcomes, pooled and per model | A6.26g; F5 |

### S7.5 Addendum 5 (exploratory; numbers without verdict)

| # | Item (line of Add. 5) | Status | Found; missing | Remedy | Printed | Place; form |
|---|---|---|---|---|---|---|
| 5-1 | A5.1 value persistence along the ladder (l.14) | partly reported | Found: primary contrast, state table, per model, English, A2 analogue, version without flagged passages (App. 6 l.108; Tables A6.8, A6.9). Missing: ρ for A1 labels 1 and 2. Key `a5.persist.rho_moh` exists unprinted. One agent, medium confidence. | Print keys | ρ for labels 1 and 2 | A6.27e; F5 |
| 5-2 | A5.2 foreign values under the MoH cue (l.18) | partly reported | Found: primary contrast and per-model values (Table A6.9). Missing: the positive-control × A1 × A3-state table for pairs in the H3 set. Stored. | Export: `results/addendum5_dry_run/results.json`, `a52.crosstab_h3` and `a52.per_model_crosstab_h3` | The table, pooled and per model | A6.27a; F5 |
| 5-3 | A5.3 composition of unattributed answers (l.22) | partly reported | Found: the primary shares; the scale-error class at A3. Missing: intervals of the A1 shares; the other A3 classes; other cells; per model; the commercial models. Keys and blocks exist (`a5.l5.*`; `a53.cells`, `a53.per_model`, `a53.claude`). One agent, medium confidence. | Print keys; export a cell that has no key from the named block | Classes T1 to T7: A1 and A3 with intervals; other cells, per model and commercial models as shares | A6.27b; F5 |
| 5-4 | A5.4 confidence of foreign-value answers (l.26) | partly reported | Found: the pooled primary AUROC. Missing: per-model AUROC; the decoy-match AUROC; missing log-probabilities by label and model. Keys and blocks exist (`a5.conf.<model>.*`, `a5.conf.missing_l*`; `a54.*.per_model`, `a54.auroc_d`, `a54.missing_by_label`). One agent, medium confidence. | Print keys; export a cell that has no key | Per-model AUROC; decoy-match AUROC, or "fewer than 10 decoy-match answers"; missing counts | A6.27c; F5 |
| 5-5 | A5.5 FENG value per cell and family (l.30) | partly reported | Found: the pooled foreign cell. Missing: per-model values and the other families. Keys exist (`a5.feng.<model>.*`; `a55.cells`). One agent, medium confidence. | Print keys | FENG value by cell and family, point estimates | A6.27d; F5 |
| 5-6 | A5.6 positive control for the commercial arm (l.34) | partly reported | Found: the cued share per commercial model (long l.361). Missing: label shares, Δ under the foreign cue, Δ under A1 on the atoms whose cued value the model stated and on the others. Keys exist (`a5.claude_pc.*`). One agent, medium confidence. | Print keys | The outcomes of Add. 4 §17.2 per commercial model, never pooled | A6.27e; F5 |
| 5-7 | A5.7 value persistence across languages (l.38) | partly reported | Found: primary contrast, state table, per model (App. 6 l.108; Tables A6.8, A6.9). Missing: ρ for Vietnamese labels 1 and 2. Key `a5.lang.rho_moh` exists unprinted. One agent, medium confidence. | Print keys | ρ for labels 1 and 2 | A6.27e; F5 |
| 5-8 | A5.8 co-occurrence across the open models (l.42) | partly reported | Found: primary contrast, agreement among label-4 pairs and label-5 pairs, per model pair, English (Table A6.10; App. 6 l.108). Missing: pairs where both answers are label 3. Keys exist unprinted (`a5.xmodel.n_superseded_agree`, `a5.xmodel.en.n_superseded_agree`); the stored count of such pairs is `a58.primary.n_superseded`. | Print keys. Export: `results.json` of Addendum 5, `a58.primary.n_superseded` | The count of pairs, Vietnamese and English | A6.27e; "In [n] pairs both answers had label 3; [m] of them had identical value sets." With n = 0: "No pair had both answers with label 3, in Vietnamese or in English." |

### Conditional rows

Rows B-5 (B.4), B-24 (B.18) and B-30 (B.23) regrade answers, so they need the LLM extractions of the DR9 run (`review/extraction_main/extracted.jsonl` and `extracted_dr9.jsonl`; this agent listed the folder and did not open the files). The condition is fixed now. The driver first regrades with unchanged atoms and tolerance. If the files exist and that regrade reproduces every label of the main frame, the three rows are computed. If not, each of the three rows is declared not run (F7) with the reason "the stored extractions could not be re-applied: [what failed]". There is no partial regrade.

### Placement

The registration asks for B.1, B.26 and N1 (B.21) "in the main results table" beside H1 and H3, and Addendum 4 asks the same for analysis 10.1. The short version does this (Table 3). The long version has them in Table A6.1 of Appendix 6; N1 is in text and Figure 2B. Fixed remedy, unless the author moves the rows into long Table 4 (open question 8): Appendix 8, Table A8.2, states "In the long version, B.1, B.26, N1 and analysis 10.1 are reported in Table A6.1 of Multimedia Appendix 6, not in Table 4."

### Sentences already printed that depend on S7 rows

These are for the agent that edits the manuscripts; nothing here is edited by this plan.
- long l.254 and App. 1 l.33 announce surrogate indicators; they point to row B-4 once it is printed.
- long l.325 points to App. 6 for B.22; it is true only when row B-29 is printed.
- App. 6 l.16 (attributable share "by model, language and condition"), l.24 (the share of analysis 10.1) and l.28 ("H1–H3 are recomputed") promise rows A-26, 4-4 and 4-7.
- short l.180 (commit 01218da) states B.17 and the H4 half of B.25 in words. If the clause is still in the short version when the manuscripts are edited, it stays; the numbers go to Table A6.24. The working copy changed while this file was revised: a search on 24 December 2026 at 03:10 did not find the clause, and a search at 03:33 found it at l.192.
- long l.264 cites Figure 1A for the count of hand-edited questions; one agent found that the panel carries no such count.
- Table A6.7: one agent found that its "Other" rows include 24 served answers on indistinguishable items. The table builder should confirm this and the caption should say it.

### Module, keys and tests

`registered_completion.py` with three commands: `atoms` (rows that read no answer: A-7 rank rebuild, A-8 count, A-19, A-20, the share of 4-4, set sizes), `export` (stored blocks to keys) and `frame` (rows that read the main frame, the conditional rows last). Keys `reg.*`. Tests: each exported key equals the stored value; each compute function, called without its filter, reproduces a reported number (H1 0.1102; H4 3.979; the pooled stubbornness rate with n 1,764). Every table row names its interval rule.

v1 said that the inventory missed B.10 (H2, H3), B.12, B.13, B.17, B.19, B.20 (H3), B.21 (H2, H3) and B.25. The recount did not check that sentence, and it is not carried forward as a fact.

## What goes into Addendum 7

The addendum has the extension parts as pre-specified (S2 part A, S2 part B, S1 extension rows, S5 extension rows). It also records, labelled post hoc and exploratory, the main-study analyses S1, S3, S4, S5 and S6, and the list of registered analyses still owed (S7), so that their plan is dated. These parts are not pre-specified. It further declares the wording additions of D108 (its sections 6.1 and 6.2), which another AI agent wrote. Where the addendum and this plan file differ, the addendum governs; each difference found later is recorded in `docs/DECISIONS.md`. The four pre-specified parts:

1. S2 part A: the size table, with its numbers. It uses no answer.
2. S2 part B: three rows.
3. S1: two rows, clean and ambiguous, always printed together; neither is called key, primary or governing.
4. S5: three rows, C_u, C_d and J.

**Count, stated as numbers in the addendum (methods Finding 13).** Eight rows with a fixed sentence: three of S2 part B, two of S1, three of S5. Seven companion intervals without a sentence of their own, each with a conditional clause only: guideline clusters and the errata-corrected set for each S1 part (four), and guideline clusters for C_u, C_d and J (three). One supplementary table with a fixed layout: the nine rows listed in S5; its row 1 can add one fixed clause to the S5 sentence. The intervals are 95% intervals, one per row, not adjusted for the eight rows and seven companion intervals. No row carries a decision. The same line is printed under Tables A6.18, A6.19 and A6.22.

**The addendum must also say (methods Findings 2, 4, 10).**
- The main results were known. The items are the same 242. For the three main models the terms of J were already in the registry.
- The state of the extension outputs, in the recount's words. The bracketed parts are settled on the day of filing:

  > When this addendum was filed, raw outputs existed for [four] of the eleven extension models, and none had been graded. For the four models run on the project laptop, code run by an AI agent decoded every stored row and used its request id, its error field, its done_reason field and whether an answer was present; it computed the SHA-256 of each file; and it sent again three requests whose answers the server had cut off without an error, appending the new rows to two files (deviation D104). No answer text was displayed, compared with a reference value, passed to the answer parser or graded. [The files of the seven models run by a collaborator had not been received on the analysis machine.] [or: On receipt, code read the request ids, prompt hashes, error and done_reason fields and the SHA-256 of the seven files run by a collaborator (D106).] What was done with those seven files before receipt is known only from the collaborator's report.

  [For the two commercial models of the exploratory arm, the answers of the MD cell were received and stored on 16 December 2026 by `scripts/analysis/extension_claude.py send`; they have not been graded (no `ext.claude.*` key, no results file). The author states what else read them.]

  [The author confirms that `scripts/analysis/grader_identity.py`, whose default mode reads every file under `data/runs/*/raw/` that is not a main-study output, was not run after 16 December 2026; its two result files are dated 27 November and 15 December 2026.]

- Folders that no analysis of this addendum reads: `data/runs/extension/` (its folder `claude/raw/` included, which holds two files of the exploratory arm) and `data/runs/backup_D104/` (three files as they were before the re-send: two of the extension and the file of the 8-bit check of the main study). The drivers read only the graded tables that the registered grading step writes. Scripts that existed before this addendum and read `data/runs/*/raw/` are not run before the extension is graded.
- All four analyses are secondary. None carries a decision.
- Addendum 7 adds one reporting rule to Addendum 6 section 4 and to the wording rules of 16 December 2026: the companion clause. It removes or rewords no registered sentence and changes no decision. This is recorded as a deviation in `docs/DECISIONS.md`.
- All rows use the models that E1 uses and the primary grader; no row is computed with grader 1.3.5. If fewer than nine models are analysed, the sentences use that number and the size table is labelled "computed for nine models". Each driver runs once, after E1 to E4; a second run needs a stated reason stored with the results; both rules are checked by code (§0). Each row names its interval rule.
- Each result is "pre-specified, not independent of the main results". If E1 is not supported, no S1 or companion sentence enters an abstract, a conclusion or the first paragraph of the Discussion; the clean row and the companion rows are followed by "E1 was not supported; this row does not change that."; and the S5 sentence, which never enters an abstract or a conclusion, is followed by "E1 was not supported; this result does not change that."
- The fixed sentences above, the handicap statement of S1, the power lines with the true Δ each implies, the minimum of 10 decoy pairs with the exact interval widths that S5 gives (no simulation), the registry keys that give J for the three main models, the gate rules of §0 (run once, keys, amendments), and the SHA-256 of each new code file, of `configs/addendum7.yaml`, of the partition file, of the companion sets file and of the size table.

Without a deposit before grading, the extension rows of S1, S2 part B and S5 are post hoc and labelled so.

## Order of work and dependencies

The confirmatory analysis of the extension runs once (Addendum 6, section 6). If a model is incomplete after 10 January 2027, that analysis uses the complete models and names the missing ones. Addendum 6 sets no date by which the extension must be graded. "Plan first" means: before `prereg/addenda/addendum_7_filed.json` exists, no command reads an answer frame of the extension, and no command that reads an answer frame computes a new main-study quantity of S1, S3, S5 or S6. S3 a and the bounds of S3 b are computed before the record by design; they read audit files only.

| Command | Reads | May run before the filing record |
|---|---|---|
| `strict_partition.py partition` (partition file, counts, handicap factors) | frozen atoms | yes |
| `size_extension.py simulate` (S2 part A; power lines of S1 and S3; writes `results/tables/size_extension.csv`) | frozen atoms, `configs/extension.yaml`, the partition, companion sets and doubt strata files | yes |
| `e1_companions.py sets` (item sets of the three companions; writes `data/interim/addendum7/companion_sets_v1.csv`) | frozen atoms, errata file | yes |
| `conflict_doubt.py audit` (S3 a; the bounds of S3 b; the doubt strata file) | audit files, frozen atoms | yes |
| `decoy_balance.py table` (S4) | frozen atoms | yes |
| `registered_completion.py atoms` | frozen atoms and questions, audit files | yes, after the S7 plan record |
| `registered_completion.py export --dry-run` | stored result files, registry | yes; writes no key |
| `strict_partition.py main`; `blindspot.py main`; `conflict_doubt.py delta` (S3 c and the tipping point of S3 b); `h4_signals.py run` | main frame | no; gated |
| `strict_partition.py extension`; `e1_companions.py extension` (it starts with the check against `h1.b10_delta` on the main frame); `blindspot.py extension` | graded extension tables; the main frame for that check | no; gated; once, after E1 to E4 (refused without `results/extension/summary.json`; a second run needs `--rerun REASON`) |
| `registered_completion.py export` and `frame` | stored result files; main frame | after the S7 plan record; in the default order after the filing record, because no key is written before it |

Commands marked "yes" write CSV or JSON only. Their registry keys are written after step 5.

1. The author answers the open questions that change the plan (1, 2, 6, 7, 8, 9, 10, 13, 17, 20 and 21).
2. The plan records are written in `docs/DECISIONS.md`: the SHA-256 of this file; for S7 also the hash of `registered_completion.py` once it is written.
3. The gate and the modules are written and tested on synthetic frames only. The partition file, the companion sets file and the doubt strata file come first; S2 part A and the power lines need them.
4. The atoms-only commands run (`registered_completion.py atoms` only after the S7 plan record of step 2). The S2 part A table is put into the addendum text.
5. Hashes go into `configs/addendum7.yaml`. The addendum text is final: one file `prereg/addenda/*addendum_7*.md`, because `vnsoc.run.filing7` accepts exactly one. The author deposits it on OSF (a new human gate). Then the filing record is written through `vnsoc.run.filing7.write_record` (at present the command `scripts/analysis/extension_companion.py file`), with the address and time the author copies from the OSF page.
6. Main-frame runs, gated: S1 (with the recombination assertion), S5 main-model rows (with the A5.7 reproduction assertion), S3 c and the tipping point of S3 b, S6. Then the registry keys of S1 to S6, the atoms-only ones included.
7. `scripts/analysis/extension.py grade`, then E1 to E4 by the registered driver, then, once each, the extension rows of S1, S2 part B and S5.
8. S7: `export`, then `frame`, the conditional rows last.
9. Both manuscripts, Appendices 6 and 8, `make verify`. This step belongs to the agent that owns the manuscripts.

S7 does not depend on the content of Addendum 7. No S7 row computes a quantity of S1, S3, S5 or S6. If the author decides not to file, that decision is recorded in `docs/DECISIONS.md` before any gated command is changed to run without the record; every row of S1 to S6 is then post hoc, the extension rows included, and S7 may run as soon as its plan record exists.

## Not carried out, and open questions for the author

1. **One Addendum 7 text.** `vnsoc.run.filing7` accepts exactly one file. Decision D108 (parts D and G) and the cue session (D109, point 4) also point to "Addendum 7" or to an OSF plan record. Decide whether one text carries all three, and who assembles it. Needed before step 5.
2. **File or not.** Without a deposit before grading, the extension rows of S1, S2 part B and S5 are post hoc.
3. The long version has no extension section. Until the author decides, extension rows go to Appendix 6 and short Table 4 only.
4. At commit 01218da the short version had 3,982 of 4,000 words (3,981 when the recount rendered that source). On 24 December 2026 it was being cut to the limits of another journal guide (body 3,000 words, by its header; `review/ijmi_2026-12-24/`), and the working copy changed while this file was revised. The revising agent did not count its words. New body clauses need room there; the cuts the editor named (l.188; the certification sentence at l.180, both at commit 01218da) may already be made.
5. Two of the eight failed conflict pairs sit on items of the 242 and are not in errata v2: A-1019_2025-111 with record F-resp_infection-183, and A-3610_2015-p001-021 with F-acute_infect_tox-252. They need an errata line or a DECISIONS entry.
6. **B.1 for H2 and H4.** The plan computes them (strict reading of l.1287). The author may instead declare "l.1289 limits B.1 to H1 and H3", but only before the S7 plan record.
7. **B.14.** The comparison is reported. The plan also prints the earlier-grader estimates of H2 to H4 from existing keys. Strike this before the plan record if it is not wanted.
8. **Placement in the long version** of B.1, B.26, N1 and analysis 10.1: declare (default) or move the rows into Table 4.
9. **Label-1 precision (row A-16).** Confirm that the 200-answer check of registration l.497 was not run. If a result exists, say where.
10. **Cross-check on the frozen atoms (row A-19).** Confirm whether `independent_check` can run on them (PDFs and cached sources present). If not, the row is declared not run.
11. **Interval of the attributable share.** Registration l.781 names the registered rule without the wild bootstrap. `results_main.h1_descriptives` (l.349 to l.355) uses the BCa variant of `ratio_ci`, whose docstring gives the reason. This agent did not check whether that is declared in Appendix 8. Row A-26 uses the function of the printed pooled share and names its rule.
12. **A clause that is not yet true.** D108 and the comment at l.35 of `manuscript/jamia/interpretation_rules_addendum6.md` say that code had read "prompt hashes" of the extension outputs. The recount found no executed program that read a prompt hash of an output row. Both texts are corrected, or worded as the addendum sentence above, before the SHA-256 of the wording file is taken for the addendum. This plan edits neither file.
13. **S5 frames.** The plan computes the main-model rows on the grader 1.4.0 frame and reproduces A5.7 on the frozen frame. C_u on the main frame is labelled post hoc; the registered A5.7 value stays the one on the frozen frame. Confirm.
14. **The human gate** for the deposit of step 5 does not exist yet in `state/progress.json`.
15. **Scope of S7.** The rest of the registration, Addenda 1 to 3 and 6 and Addendum 4 section 6 were not surveyed. Rows marked "recount only" or "one agent" rest on a single search.
16. **Counts taken from sheets** (plausibility verdicts, option ranks, the 24 answers of Table A6.7) are one agent's counts of supplement files. They are not registry numbers and are not printed before a key exists.
17. **A script that would grade the extension answers.** `scripts/analysis/grader_identity.py` is not gated and, in its default mode, takes the four files of `data/runs/extension/raw/`. Another process edited it on 24 December (02:56) to skip the folder `cue` only. Its owner adds `extension` to the skipped folders before filing, and the author confirms in the addendum that it was not run after 16 December 2026. No record of such a run was found (its result files are dated 27 November and 15 December); the absence of a record is not proof.
18. **Where Addendum 6 lies.** It was uploaded to the OSF project https://osf.io/s9exr on 16 December 2026. By D99 that project was private on that day, and the gate HG4.19 is still pending in `state/progress.json`. The author states in the addendum whether the project is public on the filing day, and closes HG4.19 if it is done.
19. **Commercial arm of the extension.** Two files of MD answers lie in `data/runs/extension/claude/raw/`. No record shows that they were graded. The author states what else read them.
20. **B.18 (row B-24).** The plan prints the quantities that l.1310 names and re-runs H1 to H4 by the general rule for B rows, because a regrade changes labels in every set. The author may restrict the row to the quantities of l.1310, but only before the S7 plan record.
21. **Choices the revising agent made where a finding left two ways open.** Power cells of the size table run with the family generator only. Part b of Table A6.21 (decoy origin, roundness, side) is kept with a fixed two-column layout instead of being dropped. Rows 4 to 7 of the S5 supplementary table are kept with definitions instead of being dropped. In row A-19, "the code check passes" is defined by three stored fields. The amendments rule has one sentence that the finding did not ask for (an amendment cannot change an estimand, a set, a rule or a sentence). Short-version line numbers stay those of commit 01218da. The author may change any of these before the plan records.
22. **Statements only the author can make**, each a bracket in the addendum: what he read and approved; whether any result of the main-study analyses was computed before the filing day; whether the S7 module existed then and on what it had run; whether he approved the wording additions of D108; how the two failed pairs of question 5 are handled.

## Changes from v1

From the methods review (findings 1 to 14):

1. Finding 1 (blocker). S2 part A: the estimand for E1 is the registered decision (interval and wild-bootstrap P); the interval-only rate is printed beside it; each rule is sized at its own boundary (table of five parameters); the sentence "declared an excess too often" is limited to the E1 rule at 0.06995; a boundary test is added.
2. Finding 2 (blocker). "No agent opened them" is replaced. The replacement is the recount's sentence, not the review's, because the recount found no executed program that read a prompt hash; the bracketed alternatives are kept for the filing day.
3. Finding 3. The simulator is defined (starts at the outcome columns; strict with probability u_i/k_i; model order of the config; one value per answer). The N1 expectation is −0.0158, not −0.0145. The test is replaced.
4. Finding 4. S1: no part governs; the "key secondary" wording is removed; the partition sentence says "recorded values"; the driver counts matches withdrawn on clean items; the unfavourable sentence is written out; every sentence carries the subset tag; a no-rescue rule is added; the main study gets table rows and one pointer sentence only.
5. Finding 5. The gate is called by every command that reads an answer frame, of the main study or of the extension; tests before the deposit use synthetic frames only; the recombination check moves inside the gated command; an acceptance test is required.
6. Finding 6. S5: pairs and groups are defined; C_u, C_d and J are each one call of `paired_diff_ci`; a guideline-cluster companion row and clause are added; the developer value is defined; a branch for fewer than 10 decoy pairs is added; the minimum is called "borrowed from A5.4". v1 as stored has no sentence that says guideline clusters cannot be applied; its nearest sentence (l.131) is reworded.
7. Finding 7. S4: `matches_other_record` no longer defines the governing version; a new function skips atoms of the same conflict family; both versions are printed and tested.
8. Finding 8. S3: "doubted" is defined; the registered Δ governs the G sentences; the strict Δ and the difference have no sentence; the pair sentence and the "otherwise" sentence are replaced; both G sentences carry the subset tag.
9. Finding 9. S7: the rule for re-runs, the printed fields, the P note, the behaviour below 20 clusters, the definitions of A.1, B.3, B.7, B.8, B.9, B.16, B.21 and B.24, and the plan record with hash and date are fixed; the table has columns for remedy, printed fields, place and sentence form.
10. Finding 10. The companion clause is declared as an added reporting rule and a deviation; rows use the models of E1 and the primary grader; each extension driver runs once; each row names its interval rule; sentences use the number of models analysed.
11. Finding 11. B = 10,000; the seed formula; each power line prints the true strict Δ it implies; one more power cell at 0.06.
12. Finding 12. One more line in the size table for the ambiguous part, and one more fixed sentence.
13. Finding 13. The addendum states eight rows with a sentence, seven companion intervals and one supplementary table of nine fixed rows.
14. Finding 14. S6: `group_signal` is defined exactly; the driver prints the answers that change group and the registered counts of missing inputs.

From the recount:

15. S4 prints both versions of "recorded elsewhere": 196 and 119 (other family) and 204 and 119 (the named function unchanged), with both cross tables.
16. S3 states the alternative strata with "fail" alone (210 and 32) and that it is not used.
17. B.15: v1's cell "components stored" is corrected. No wild-bootstrap result is stored for H4; by the sweep none is registered, so the recount's "must be computed or declared" is not followed (row B-21).
18. The count "16 guidelines" of the methods review is not printed; the recount's 13 decisions is recorded, and no count enters a sentence.
19. The "do not read" rule names `data/runs/backup_D104/` and `data/runs/extension/claude/raw/`.
20. The two failed pairs on the 242 items are named by id; the word count carries the recount's second figure.

From the task and the sweep:

21. The S7 table is rebuilt: 93 rows in five parts, one per registered item of the stated scope, against 25 rows in v1.
22. Rows corrected: B.13 and B.12 (declared, not gaps); B.17 and the H4 half of B.25 (partly reported in the short version); B.2 (declared); B.5 (split: harm weighting declared, rates by acuity and direction owed); B.7 unscaled and B.22 (partly reported, no longer "already reported").
23. The 19 registered items that v1 did not handle are rows A-3, A-10, A-12, A-13, A-14, A-16, A-19, A-20, A-25, B-2, B-7, B-9, B-21, B-29, 4-1, 4-3, 4-4, 4-5, 4-7, 4-8, 4-13, 4-15 and 4-16 (items A.6 and A.7 of the recount take several rows each).
24. Items found by the sweep outside the recount's list are added: A-1 (labels by model, language and condition), A-26 (attributable share by model, language and condition), 4-14 (grader 1.3.4 count per model) and rows 5-1 to 5-8.
25. S7 results go to four tables (A6.24 to A6.27) and declarations to a new Table A8.2; v1 had one table.
26. The three conditional rows have a fixed condition (identity regrade) and a fixed outcome if it fails.
27. A paragraph on placement and a list of printed sentences that depend on S7 rows are added.
28. Order of work: a table says which commands are atoms-only and may run before the filing record; S3 c, the tipping point of S3 b and S6 are gated as well; no registry key is written before the record; S7 has its own plan record.
29. The gate uses the existing `vnsoc.run.filing7` instead of a new deposit record; the wrapper adds the hash-list check.
30. §0 names the main-model parts of S5 as post hoc, which v1's first rule left out.
31. S5 states which frame each main-model row uses (D91) and that the terms of J for the main models were already in the registry.
32. The S2 part B and S6 reproduction checks on the main frame become assertions inside gated commands.
33. v1's sentence about what the inventory missed is not carried forward.
34. The open questions grow from 3 to 16.

## Changes after the verification of version 2

Two AI agents verified version 2 and the addendum draft and returned 34 findings: 15 on methods (M1 to M15) and 19 on facts (F1 to F19). The numbering is that of `stored_upgrades_v2_verify.md`, which gives the evidence and the reason for each decision. Changes made here, and in the same way in the addendum draft:

35. M1. S5: the two promised simulations are dropped. The minimum of 10 decoy pairs is stated with exact interval widths, and J for the main models is tied to two registry keys. One clause of the proposed text ("the interval of C_d cannot be narrower") was not used, because a bootstrap interval can be narrower than the exact one.
36. M2. S2 part A: the code path is fixed (`extension.balanced`, the strict draw and its generator, the full structure, the three-model lines); every line has a cell number from 0; power cells use the family generator only; the text for [null] is fixed.
37. M3 and F6. Power lines: 0.0545 with nine models and 0.0500 with three for the clean part; 0.0246 for the errata-corrected items; 0.0500 for G0; four decimals; both clean-part lines are kept.
38. M4. "What goes into Addendum 7" now describes the addendum as it is; where the two files differ, the addendum governs.
39. M5. The companion clause is triggered by "E1 is supported", not by the E1 lower limit; one clause names several companions.
40. M6. S3: one sentence each for G0 and G1 with three branches; the added sentence after G0; the longer tag; a table rule for the recomputed tipping point; a note that the guideline-cluster interval of G1 uses the t method.
41. M7. No rescue: the rule covers the first paragraph of the Discussion and the companion rows; S5 sentences stay out of abstracts and conclusions and carry two conditional clauses.
42. M8. The run-once rule and the no-key rule are checked by code; an amendments file gives a recorded way to repair a listed file after filing; synthetic frames take their schema from the real tables. The gate now calls `filing7.require_hashes`, which was added to `filing7.py` after version 2 was written.
43. M9. S5: the config block and the arguments of `paired_diff_ci`; clusters on all analysed pairs; flags merged from the A1 Vietnamese rows; three more sentence branches and the frame of the J sentence; rows 4 to 9 of the supplementary table defined; one driver name; C_u on the main frame is post hoc.
44. M10 and F16 to F18. S7 rows A-16, A-17, A-19, A-20, B-10, B-13, B-24 and C-2, C-3, C-6, C-9. In row A-19 the two pilot keys are now described as what the code computes (agreement on criteria a and b, not with audit passes A and B); neither verifier had raised this.
45. M11. The sentence on random answers names the rate, X is the family-generator count, and the main-study row has its own line in the size table.
46. M12. Fixed sentences of the post hoc analyses carry "(exploratory, post hoc)" in running text; the S6 carrier rule is replaced by two fixed clauses.
47. M13. "Co-primary" is removed; s_f and s_d are numbers; "plan first" is worded for commands that read an answer frame. Parts (d) and (e) of this finding concern the addendum and the wording file.
48. M14. The intervals are declared unadjusted, in the count and under Tables A6.18, A6.19 and A6.22.
49. M15. `exclude_self=False`; boundaries used unrounded; two output file names; the place of the check against `h1.b10_delta`; `atoms` after the S7 plan record; the layout of Table A6.21 part b; a table note on the strict draw; a failed test stops the run.
50. F1. Short-version line numbers: they are declared to be those of commit 01218da, each passage is named by content, and the "Found" cells are re-checked before the S7 plan record. The proposed working-copy numbers were not written in, because the working copy changed again after the verifier read it.
51. F2. Rows B-1 and B-34 are "partly reported" (H3 per model is stored and unprinted). Counts: 26, 35, 22, 8, 2.
52. F3. 10 January 2027 is the date after which incomplete models are left out, not a deadline for grading.
53. F4. An ungated script that would grade the extension answers is named, with a rule and an open question.
54. F5. The partition is defined on the k_i conflicting foreign values.
55. F7. 0.06 is the lower of two planning values.
56. F8 and F9. `data/runs/backup_D104/` holds three files; a bracket for the two files of the commercial arm.
57. F11 to F14. The path of `atom_flags`; `confirmatory.cluster_key`; the verbs are fixed by this plan, not by Addendum 5; the wording that the decoy sentence replaces is quoted as it stands.
58. F10, F15 and F19 concern the addendum only (what was known at filing; deviations already reported in Appendix 8; where Addendum 6 lies).
59. The open questions grow from 16 to 22; questions 4, 12 and 13 are reworded.
