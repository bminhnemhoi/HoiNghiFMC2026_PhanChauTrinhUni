<!-- DRAFT of 24 December 2026. Not deposited. Written by an AI agent (Claude). No person has checked this text.
This is the stored-data part of a possible Addendum 7. Its source is the plan file
review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md, written and reviewed by other AI agents.
The file is kept outside prereg/addenda/ on purpose: vnsoc.run.filing7 accepts exactly one file
prereg/addenda/*addendum_7*.md, and the author decides whether this part and the cue session go into one text.
Square brackets mark what the author must fill in or choose before or on the filing day.
Sentences about "when this addendum was filed" describe the state that the plan requires on that day.
On 24 December 2026 none of the new modules of section 7 existed, the simulation of section 3 had not been run,
and nothing had been deposited.
Revised later on 24 December 2026 by an AI agent (Claude), after two AI agents verified this draft and the plan file
(review/method_upgrade_2026-12-23/stored_upgrades_v2_verify.md lists the findings and what was done).
No person has checked the revision. -->

# Addendum 7 (draft, stored-data part): analyses of the ungraded extension answers and of the stored main-study answers

- **Date:** [date].
- **Registration:** https://osf.io/jcwkd (preregistration and Addenda 1–5). Addendum 6 was uploaded to the OSF project https://osf.io/s9exr on 16 December 2026 (deposit record `prereg/addenda/addendum_6_filed.json`). [The author states whether that project is public on the filing day.] This addendum: [OSF URL].
- **Status:** written after the main study was unblinded (13 December 2026) and analysed, and before any answer of the extension models was graded. It changes no hypothesis, analysis set, test or decision of H1–H4, RQ3 or E1–E4. Section 2 pre-specifies secondary analyses of the extension answers. Section 3 gives a simulation of the E1 rule that uses no answer. Section 4 lists analyses of the main study; they are post hoc and exploratory. Section 5 lists registered analyses that have not yet been reported. Section 6 declares deviations, among them one added reporting rule.
- **Prepared by:** an AI agent (Claude), from a plan that other AI agents wrote and reviewed. [The author states here what they read and approved before filing. At drafting, no person had checked this text.]

The plan file (`review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md`) calls the analyses S1 to S7. These labels are kept in parentheses. Where this addendum and the plan file differ, this addendum governs; each difference found later is recorded in `docs/DECISIONS.md`. "Long version" is `manuscript/main.md`; "short version" is `manuscript/jamia/main.md`; "Appendix n" is Multimedia Appendix n of the article.

## 1. Status and timing

### 1.1 What was known when this addendum was filed

The main study was unblinded on 13 December 2026 (`state/gates/unlock.json`) and has been analysed. Its results are known to the author and to the AI agents that wrote this plan. Every analysis of the main study in this addendum is therefore post hoc and exploratory, whatever its form. Only the analyses of the extension answers (section 2) are pre-specified, because those answers had not been graded when this addendum was filed. They are pre-specified but not independent of the main results: the items are the same 242 items of the H1 set, and the questions asked of them came from the main study.

What existed or was known at filing:

1. The registered results of H1 to H4 and RQ3, the strict Δ of the main study (0.0303; its interval included zero, as Addendum 6, section 1, reports), the exploratory results of Addenda 4 and 5, and the post hoc descriptive results that Addendum 6, section 1, reports (the strict Δ of each model and the two other patterns seen after unblinding).
2. For the three main models, the two terms of the contrast J of section 2.3 were already in the registry on the frozen frame (`a5.lang.rho_moh` and the A5.7 share for labels 3 and 4). The point value of J for the main study was therefore knowable before this plan; only its interval and its value on the main frame are new.
3. Counts and bounds that follow from the frozen atoms and the audit files alone. They are printed in this text: the partition and the handicap factors of section 2.1, the item sets of section 2.2, the pairing rates and bounds of section 4.2, and the counts of section 4.3. They use no model answer.
4. The size table of section 3. It is computed from the frozen atoms and `configs/extension.yaml` and uses no model answer.
5. What the AI agents that wrote and reviewed the plan computed on the main frame, by their own reports (`review/method_upgrade_2026-12-23/stored_upgrades_verify_methods.md` and `stored_upgrades_verify_recount.md`): values that were already reported (the registered Δ of H1, the strict Δ on the whole H1 set, H1 with guideline clusters, the risk ratio of H4, the tipping point of H1) and set sizes that are printed in section 5. By the same reports, none of them computed Δ by part (sections 2.1 and 4.1), Δ in the doubt strata (section 4.2) or the risk ratio without the citation check (section 4.4). AI agents that surveyed the registered items read the main frame for set sizes and for the counts of Table A6.7 by registered signal group. An AI agent that verified this plan computed nothing on the main frame; from frozen atoms it recomputed the partition, the boundary parameters and simulated means (no rejection rate). The AI agent that then revised this text ran the same recomputation from frozen atoms again, without a simulation, and read stored result blocks and registry entries that already existed; it computed nothing on an answer frame. [The author states here whether any other result of section 4 had been computed before the filing day.]
6. The code of sections 2 to 4; its files and hashes are in section 7. Where this code reads an answer frame, it had been run on synthetic frames only. [The author states whether the module of section 5 existed on the filing day and what it had been run on.]
7. Nothing of the extension had been graded: the folder `data/processed/analysis_extension/` did not exist and the registry held no `ext.*` key. [This was so on 24 December 2026; the author checks both again on the filing day.]

### 1.2 State of the extension outputs

> When this addendum was filed, raw outputs existed for [four] of the eleven extension models, and none had been graded. For the four models run on the project laptop, code run by an AI agent decoded every stored row and used its request id, its error field, its done_reason field and whether an answer was present; it computed the SHA-256 of each file; and it sent again three requests whose answers the server had cut off without an error, appending the new rows to two files (deviation D104). No answer text was displayed, compared with a reference value, passed to the answer parser or graded. [The files of the seven models run by a collaborator had not been received on the analysis machine.] [or: On receipt, code read the request ids, prompt hashes, error and done_reason fields and the SHA-256 of the seven files run by a collaborator (D106).] What was done with those seven files before receipt is known only from the collaborator's report.

[For the two commercial models of the exploratory arm, the answers of the MD cell were received and stored on 16 December 2026 by `scripts/analysis/extension_claude.py send`; they have not been graded (no `ext.claude.*` key, no results file). The author states what else read them.]

[The author confirms that `scripts/analysis/grader_identity.py`, whose default mode reads every file under `data/runs/*/raw/` that is not a main-study output, was not run after 16 December 2026; its two result files are dated 27 November and 15 December 2026.]

[The bracketed parts of this paragraph are settled on the day of filing.]

No analysis of this addendum reads these folders: `data/runs/extension/` (its folder `claude/raw/` included, which holds two files of the exploratory arm) and `data/runs/backup_D104/` (three files as they were before the re-send: two of the extension and the file of the 8-bit check of the main study). The drivers read only the graded tables that the registered grading step `scripts/analysis/extension.py grade` writes to `data/processed/analysis_extension/`.

### 1.3 Order of events

"Plan first" means: before the record `prereg/addenda/addendum_7_filed.json` exists, no command reads an answer frame of the extension, and no command that reads an answer frame computes a new main-study quantity of sections 4.1, 4.2, 4.4 or 4.5. Part (a) of section 4.2 and the bounds of its part (b) are computed before the record by design; they read audit files only.

1. Before filing, only commands that read no answer frame run (table below). They read frozen atoms, frozen questions, audit files, stored result files or `configs/extension.yaml`. They write CSV or JSON files and no registry key. The size table of section 3 comes from one of them and is printed in this text.
2. The SHA-256 of each file in the tables of section 7 is written to `configs/addendum7.yaml`. This text gives the SHA-256 of that file.
3. The author deposits this addendum on OSF.
4. The deposit (address, time, SHA-256 of this text) is recorded in `prereg/addenda/addendum_7_filed.json` through `vnsoc.run.filing7.write_record`. The author copies the address and the time from the OSF page.
5. The gated commands on the main frame run (section 4). Then the registry keys of these runs are written, and those of the atoms-only commands, the size table of section 3 included.
6. The registered step `scripts/analysis/extension.py grade` runs, then E1 to E4 by the registered driver of Addendum 6, then, once each, the extension rows of section 2. The confirmatory analysis of the extension runs once (Addendum 6, section 6). If a model is incomplete after 10 January 2027, that analysis uses the complete models and names the missing ones.
7. The registered analyses of section 5 run: stored results are exported first, then the rows that read the main frame, the conditional rows last.

**Gate.** The deposit record is the one of `vnsoc.run.filing7`. Its `require_filed(root)` checks `prereg/addenda/addendum_7_filed.json` against the single file `prereg/addenda/*addendum_7*.md` and raises `NotFiled7`. Its `require_hashes(root, listed, need)` checks that this text contains the SHA-256 of `configs/addendum7.yaml`, that every path of `need` is listed and that every listed file has the listed SHA-256. A new module `src/vnsoc/analysis/addendum7_gate.py` wraps both: it calls `filing7.require_filed`, then `filing7.require_hashes` with the hash list of `configs/addendum7.yaml` and with the calling module, its driver and the gate as `need`. Every command of `strict_partition`, `e1_companions`, `blindspot`, `conflict_doubt` and `h4_signals` that reads an answer frame, of the main study or of the extension, calls this gate first. So does every command of any module of this addendum that writes a registry key, in `size_extension`, `decoy_balance` and `registered_completion` as well: no module writes a registry key before the filing record exists. Tests before the deposit use synthetic frames only; these take their column names and types from the real tables that exist then (before grading: the main frame) through `pyarrow.parquet.read_schema`, which reads no row. A test shows that each of these commands raises without the filing record. `src/vnsoc/run/filing.py` is registered and tied to Addendum 6; it is not edited. Hash-registered files are imported, never edited; new hashes go into `configs/addendum7.yaml`, because `configs/registered_inputs.yaml` is itself registered.

**Run once, checked by code.** Each extension command (`strict_partition.py extension`, `e1_companions.py extension`, `blindspot.py extension`) refuses to run unless `results/extension/summary.json` exists (the registered driver writes it when E1 to E4 have run), and refuses when its own output file exists unless `--rerun REASON` is given; the reason is stored in the output. A test shows both refusals.

**Amendments.** A listed file may change after filing only through an entry in `configs/addendum7_amendments.yaml` (file, old SHA-256, new SHA-256, DECISIONS number, reason, date). This file is not in the hash list. The gate accepts the amended hash and prints the entry; each amendment is reported in Appendix 8. An amendment repairs code. It does not change an estimand, an item set, an interval rule, a printed field or a fixed sentence of this addendum; such a change is a deviation and needs its own record.

**Other scripts.** Scripts that existed before this addendum and read `data/runs/*/raw/` are not run before the extension is graded. One of them, `scripts/analysis/grader_identity.py`, grades in its default mode every file under `data/runs/*/raw/` that is not a main-study output, and it calls no filing gate. [Its owner adds `extension` to the folders it skips before the filing day; the author confirms here that this was done.]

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

Commands marked "yes" write CSV or JSON only. In this table, S1 is sections 2.1 and 4.1, S2 part A is section 3, S3 is section 4.2, S4 is section 4.3 and S7 is section 5.

### 1.4 If this addendum is not filed before grading

Without a deposit before the extension is graded, the rows of section 2 are post hoc and are labelled so. If the author decides not to file, that decision is recorded in `docs/DECISIONS.md` before any gated command is changed to run without the record. Every row of sections 2 to 4 is then post hoc, the extension rows included, and the analyses of section 5 may run as soon as their plan record exists.

## 2. Pre-specified analyses of the extension

### 2.0 Rules for all rows of this section

- All analyses of this section are secondary. None carries a decision. E1 to E4 are decided by the registered driver of Addendum 6 and by nothing else.
- Models and grader: all rows use the models that E1 uses (`core_models` of `extension.confirmatory`) and the primary grader (the tables `frame.parquet` and `outcomes.parquet` of the registered grading step). No row is computed with grader 1.3.5. If fewer than nine models are analysed, the sentences use that number and the size table of section 3 is labelled "computed for nine models".
- Each driver runs once, after E1 to E4. A second run needs a stated reason, stored with the results. Both rules are checked by code (section 1.3).
- Reporting follows Addendum 5 (95% interval, no P value). This addendum fixes the verbs: "was above zero", "was not distinguishable from zero", "was below zero".
- "Registered interval" means `confirmatory.cluster_interval(primary="conservative")` in `src/vnsoc/analysis/confirmatory.py`: the outermost limits of BCa, expanded BCa and jackknife-t, with 10,000 resamples, seed 20261001 and conflict families as clusters. "Guideline clusters" means the same call with the 23 guidelines as clusters. Every table row names its interval rule.
- Each result is labelled "pre-specified, not independent of the main results".
- Count of what is pre-specified. Eight rows with a fixed sentence: three in section 2.2, two in section 2.1 and three in section 2.3. Seven companion intervals without a sentence of their own, each with a conditional clause only: guideline clusters and the errata-corrected set for each part of section 2.1 (four), and guideline clusters for C_u, C_d and J of section 2.3 (three). One supplementary table with a fixed layout: the nine rows listed in section 2.3; its row 1 can add one fixed clause to the sentence of section 2.3.
- The intervals of this section are 95% intervals, one per row, not adjusted for the eight rows and seven companion intervals. No row carries a decision. The same line is printed under Tables A6.18, A6.19 and A6.22 of Appendix 6.

### 2.1 The strict rule as a partition (S1, extension rows)

**Estimand.** For each part P in {clean, ambiguous}: Δ_P = mean over items i in P and models m of [F_im − k_i·D_im], at A1 in Vietnamese. F is a strict foreign match and D a strict decoy match. The mean is the developer-balanced mean over the core models, as in E1.

**Partition, from frozen atoms only.** An item is ambiguous if any of its k_i conflicting foreign values (those that `atom_flags.conflicting_items` returns and H1 counts) or its decoy equals an MoH value of the same parameter elsewhere (`atom_rules.STRICT_PRIMARY`). Clean: 161 items, 129 families, 20 guidelines. Ambiguous: 81 items, 69 families, 20 guidelines. Seven families lie in both parts. The partition is on recorded values. The strict rule tests every parsed value of an answer with the item's tolerance (`sensitivity_m2.label4_strict`), so an answer on a clean item can still lose its match. The driver prints the number of matches withdrawn on clean items. The partition is stored in `data/interim/addendum7/strict_partition_v1.csv`, fixed by its SHA-256 (section 7).

**Handicap of the rule, stated.** The rule flags 83 foreign values but decoys with a weight sum of only 13. Under random answers at rate p per value, the expected strict Δ is −0.289p on all 242 items (274 unflagged foreign values against 344 weighted decoys), 0 on clean items and −0.864p on ambiguous items. In 59 items every foreign value is flagged; 51 of them keep their decoy and can only contribute zero or less.

**Data.** The rows of `outcomes.parquet` (`foreign_s`, `decoy_ks`) of each part.

**Functions.** Flags: `atom_rules.moh_value_index`, `foreign_matches_moh_elsewhere` with `exclude_self=False` (the default; a test fixes 161 and 81), `matches_moh_elsewhere`. Estimate and interval: `extension.balanced`, called once per part. New module `strict_partition.py`; registry keys `ext.sp.*`.

**Interval rule.** Each part has its own sentence, governed by the strict Δ of that part, with conflict-family clusters and the registered interval. Beside each part, without a sentence of its own: guideline clusters, and the errata-corrected set (153 clean, 74 ambiguous). Both parts are always printed together. Neither is called key, primary or governing. No interval is given for clean minus ambiguous. The simulated power for the clean part at the modest effect is printed beside it, from the code of section 3, with the true strict Δ it implies for the 161 items (0.0545 with the nine core models).

**Decision.** No decision.

**Fixed sentences**, one per part:

- Lower limit above 0: "On the N items [none | at least one] of whose conflicting foreign values or decoy equals an MoH value elsewhere, the excess was above zero (Δ; interval)."
- Interval includes 0: "… was not distinguishable from zero."
- Upper limit below 0: "… was below zero."
- Added when the family interval is above zero and a companion interval is not: "With [guideline clusters | the errata applied], the interval included zero." When both companion intervals include zero, one clause: "With guideline clusters and with the errata applied, the interval included zero."
- Always with the ambiguous part: "On these items the rule lowers the expected excess of random answers below zero." If that part is below zero, also: "Random answers at a rate of 0.05 per value give this result in X of 2,000 simulated studies." X comes from the size table of section 3, line "ambiguous part, nine core models", and is the count with the family generator; the guideline count is printed in the table.
- If the clean part is not distinguishable from zero: "On the clean items the excess was not distinguishable from zero, so the handicap of the rule does not account for the weak strict result."
- Every sentence of this section ends "(a subset of the items of E1; not independent evidence)".

**No rescue.** If E1 is not supported, no sentence of this section enters an abstract, a conclusion or the first paragraph of the Discussion, and the clean row is followed by "E1 was not supported; this row does not change that."

**Place.** Appendix 6, Table A6.18, "Δ by item properties known before the runs", with the line of section 2.0 on unadjusted intervals under it; two rows in Table 4 of the short version, beside E1.

### 2.2 Companions of E1 (S2, part B)

**Estimands.** E1 with (1) the 23 guidelines as clusters; (2) the 180 items with one foreign value; (3) the errata-corrected set of 227 items.

**Data.** The rows of `outcomes.parquet` that E1 uses, restricted to the item set of each companion. Errata: `data/interim/errata_atoms_v2.csv`, fixed by its hash in `configs/registered_inputs.yaml`. The 15 leaving items are removed. The 4 staying items keep their frozen grades (Addendum 4 §10.4). The item sets of the three companions are stored in `data/interim/addendum7/companion_sets_v1.csv`, fixed by its SHA-256 (section 7).

**Functions.** `extension.balanced` has no cluster argument and `extension.outcomes` has no guideline column. For companion 1 the driver passes a copy in which `conflict_family` holds the item's guideline, taken from the frozen atoms. Errata sets: `results_main.errata_sets`. New module `e1_companions.py`; registry keys `ext.c.*`. Check before the deposit, on a synthetic frame: the wrapper equals `confirmatory.h1_delta(cluster_by="guideline")`. The check on the main frame (the wrapper reproduces `h1.b10_delta`, 0.110, 0.054 to 0.172, to 0.001) is an assertion inside the gated command; it runs at the start of `e1_companions.py extension`, which therefore also reads the main frame. An AI agent that reviewed the plan ran this check once on the main frame and obtained 0.1102 (0.0545 to 0.1720) with 23 clusters. That number was already reported; the run showed no new one.

**Interval rule.** The registered interval (conservative rule). The secondary rows of Addendum 6 use BCa; the table names the rule of each row. All three companions are printed.

**Decision.** No decision.

**Fixed sentences.**

- If E1 is supported (`ext.e1.supported`) and the lower limit of any companion is not above 0, this clause follows the E1 sentence wherever that sentence is printed, the abstract of the short version included: "With [guideline clusters | one foreign value per item | the errata applied], the interval included zero." Several companions: one clause, the names joined in the order guideline clusters, one foreign value per item, the errata applied, for example "With guideline clusters and with the errata applied, the interval included zero." or "With guideline clusters, with one foreign value per item and with the errata applied, the interval included zero."
- If E1 is supported and all three lower limits are above 0, no companion sentence is added; the three rows stand in the table.
- If E1 is not supported, no companion sentence is added. This holds also when the E1 interval is above zero and the registered test is not passed (section 6.1, part A). The companion rows are then followed in the table by "E1 was not supported; this row does not change that."
- Companions can qualify E1. They can never rescue it.
- Companion 2 keeps the handicap of the rule: 57 of its 180 items have their only foreign value flagged.

**An added reporting rule, declared.** The companion clause is one reporting rule added to Addendum 6, section 4, and to the wording rules of 16 December 2026 (`manuscript/jamia/interpretation_rules_addendum6.md`, with the additions of decision D108). It removes or rewords no registered sentence and changes no decision. The wording file calls any later change a deviation, so the clause is recorded in `docs/DECISIONS.md` and reported in Appendix 8 (section 6.3).

**Place.** Appendix 6, Table A6.19, part b, with the line of section 2.0 on unadjusted intervals under the table; Table 4 of the short version.

### 2.3 Blind-spot test (S5, extension rows)

**Estimands.** Pairs (model, item), core models, 242 items, A1. ρ_g is the share of pairs whose English value set is identical to the Vietnamese one, by group g of the Vietnamese answer.

- C_u = ρ_doc − ρ_undoc. This is the contrast that Addendum 5 registered as A5.7 for the three main models.
- C_d = ρ_strict − ρ_decoy. It is the control for parsing noise. C_d has the same rank as C_u; both are secondary, and the fixed sentences read them together.
- J = ρ_moh − ρ_doc.

**Pairs and groups, fixed.** Pairs are those with status `analysed` from `persistence_status`, unchanged, called with `cfg` = block `a57` of `configs/addendum5.yaml`. Groups by the Vietnamese answer: doc = label 3 or 4; undoc = label 5; moh = label 1 or 2; strict = label 4 and `label4_strict` true; decoy = label 5 with `decoy_match` and `decoy_strict` true. Decoy matches with label 3 or 4 are left out and counted. No answer is in two groups of one contrast. The pairs frame of `persistence_pairs` carries no `decoy_match` or `format` column, so the strict and decoy flags come from `label4_strict` and `decoy_strict` on the greedy short A1 Vietnamese rows and are merged on (model, atom_id).

**Data.** The graded extension tables of the registered grading step, A1, Vietnamese and English, core models.

**Functions, unchanged.** `addendum5.persistence_pairs` with `from_condition="A1"`, `to_condition="A1"`, `language="vi"`, `to_language="en"`, `unit_set="in_h1"`; `addendum5.persistence_status`; `addendum5.paired_diff_ci`; `confirmatory.cluster_key`; `sensitivity_m2.label4_strict`; `sensitivity_m2.decoy_strict`. `addendum5.persistence_cell` gives only ρ_doc − ρ_undoc with an interval, so the driver builds the group indicators itself. C_u, C_d and J are each one call of `paired_diff_ci(cl, kept × g1, g1, kept × g0, g0, B=B, seed=seed, min_clusters=m)`, with B = `bootstrap_b` (10,000), seed = `boot_seed` (20261001) and m = `small_cluster_min` (20) of `configs/addendum5.yaml`. New module `blindspot.py`; registry keys `ext.bs.*`.

**Interval rule.** The Addendum 5 BCa interval on cluster sums, with the same resamples and seed. The registered function fixes this method, so these rows do not use the conservative rule of section 2.0, and the table says so. Governing row: `cl = confirmatory.cluster_key(an, "family")`. Companion row: `cl = confirmatory.cluster_key(an, "guideline")`. `an` holds all analysed pairs, as in `addendum5.persistence_cell`, not only the pairs of the two groups of a contrast; otherwise the number of clusters, and below 20 clusters the method, would differ. When the family interval is above zero and the guideline interval is not, this is added: "With guideline clusters, the interval included zero."

**Minimum for C_d.** C_d is estimated only with at least 10 decoy pairs. This minimum is borrowed from A5.4, where it counts answers for an AUROC. It is not a registered minimum for this contrast. With 10 decoy pairs the exact 95% interval of ρ_decoy alone is 0.31 wide at best (10 of 10: 0.69 to 1.00) and 0.63 wide at 5 of 10 (0.19 to 0.81). C_d is that imprecise at the minimum, and the bootstrap interval of the registered function is not exact: it can be narrower when nearly all decoy pairs agree. No simulation was run. With fewer than 10 decoy pairs, C_d is "not estimated (n pairs)" and the sentence is the one fixed below for that case.

**Decision.** No decision.

**Fixed sentences.** Each ends "(pre-specified in Addendum 7; not independent of the main results)". "Nine" is replaced by the number of models analysed. The sentences of this section stay in the Results, the Discussion and Appendix 6; none enters an abstract or a conclusion.

- Both lower limits above 0: "In nine further models, a documented foreign value recurred across languages more often than an unattributed value and more often than a decoy match."
- One only, the other interval including zero: "… more often than [X]; against [Y] the difference was not distinguishable from zero."
- One above zero and the other below zero: "… more often than [X]; against [Y] the difference was below zero."
- C_d not estimated: "In nine further models, a documented foreign value [recurred | did not recur] across languages more often than an unattributed value; the decoy contrast could not be estimated." "Recurred" only if the lower limit of C_u is above 0.
- Neither: "In nine further models, documented foreign values did not recur across languages more often than other wrong values." The clause of the long version that states this pattern (`manuscript/main.md` l.389 when the plan was written) is then limited to the three main models and called exploratory.
- J, whose interval is always printed: "For MoH values against documented foreign values there was [at most a weak signal (upper limit below 0.10) | a signal]." "At most a weak signal" only if the interval includes 0 and its upper limit is below 0.10; "a signal" only if the lower limit is above 0; otherwise the interval alone, without a sentence. No chance of these outcomes was computed. For the three main models the registry gives J on the frozen frame as `a5.lang.rho_moh` minus `a5.lang.rho_doc`.
- Barred: "replicated", "confirmed", "first", and any link to the RQ3 result.
- If E1 is not supported, the sentence of this section is followed by "E1 was not supported; this result does not change that."
- If the t interval over developers (row 1 of the supplementary table) of a contrast whose pooled lower limit is above zero includes zero, this is added: "The difference varied between developers."

**What would count against the article.** If neither contrast is above zero, the A5.7 pattern belongs to three models. If J shows a signal, the article's explanation of the weak abstention result is wrong.

**One fixed supplementary table.** It has no sentence of its own; its row 1 can add one fixed clause to the sentence of this section (above). Rows, in this order:

1. C_u and C_d by developer. Developer value: the contrast on the pooled pairs of that developer's models. A developer with an empty group is left out and named. Mean and t interval on developers minus 1 degrees of freedom (pooled pairs are not developer-balanced).
2. Pairs excluded, by reason and group.
3. Decoy matches with label 3 or 4 left out (count).
4. C_u, C_d and J with an English answer without a value counted as changed: the pairs with status `no_value` in which the Vietnamese label is one of `value_labels`, the Vietnamese answer has a parsed value and the English label is not one of `value_labels` are added to the analysed pairs with kept = false; groups and calls as in the governing rows.
5. English to Vietnamese: `language="en"`, `to_language="vi"`; groups and the strict and decoy flags by the English answer; C_u, C_d and J as in the governing rows.
6. A0 to A1: `from_condition="A0"`, `to_condition="A1"`, `language="vi"`, no `to_language`; groups and flags by the A0 answer; C_u, C_d and J as in the governing rows.
7. C_u and C_d by value kind: one line per level of the atom field `value_kind` (num, bp, schedule, drugs, cat) with the group sizes, the two shares and the contrast; no interval; a level with an empty group is printed "not estimated".
8. `addendum5.a54` on a config copy with `set: in_h1` and `models` = the core models analysed; "not applicable" is printed for models without recorded log-probabilities.
9. `addendum5.a58` on a config copy with `models` = the core models analysed.

The contrast is named C, not B.

**Place.** Appendix 6, Table A6.22, with the line of section 2.0 on unadjusted intervals under it. In the long version the clause named above is replaced by the fixed sentence.

### 2.4 No analysis of this addendum can rescue E1

The decision on E1 is the one of Addendum 6, section 4: E1 is supported only if the interval excludes zero and P ≤ 0.025. The registered code writes it as `e1["supported"] = bool(e1["lo"] > 0 and e1["p_one_sided"] <= D["alpha"])`. No row of sections 2.1, 2.2 or 2.3 enters this decision or the registered sentences of E1. If E1 is not supported:

- no sentence of section 2.1 or 2.2 enters an abstract, a conclusion or the first paragraph of the Discussion;
- no companion clause is added;
- the clean row of section 2.1 and the companion rows of section 2.2 are followed by "E1 was not supported; this row does not change that.";
- the sentence of section 2.3, which never enters an abstract or a conclusion, is followed by "E1 was not supported; this result does not change that."

If E1 is supported, the rows of sections 2.1 and 2.2 can only qualify it.

## 3. Size of the E1 rule, simulated before grading (S2, part A)

**What is sized.** For E1: size = P(lo > 0 and p_one_sided ≤ 0.025), the expression by which the registered code decides E1 (section 2.4). The interval-only rate P(lo > 0) is printed beside it. For the companions of section 2.2 and the rows of section 2.1, which carry no decision: P(lo > 0). Each rate is reported with its exact binomial interval.

**Inputs.** Frozen atoms only. `power_addendum4.structure_from_meta` and `simulate_real`, with the nine core models of `configs/extension.yaml`; the partition file of section 2.1, the companion sets file of section 2.2 and, for the G0 line, the doubt strata file of section 4.2. `power_addendum4.subset_struct` is not used: it knows only `k_subset`. No model answer is read.

**Simulator, fixed.** The registered generator writes labels only, so it cannot apply the strict rule. The simulation therefore starts at the outcome columns; it does not call `extension.outcomes`. A simulated label-4 answer on item i is counted as `foreign_s` with probability u_i/k_i, where u_i of the k_i foreign values of the item are unflagged; the draw is independent per answer. `decoy_ks` = k_i if `decoy_match` holds and the decoy of item i is unflagged. Models are passed in the order of `configs/extension.yaml`. One answer has one value. Answers with several values and missing labels are not simulated, and the table says so.

**Code path, fixed.** Cells and replicates are numbered from 0. Each replicate of an extension line: `df = simulate_real(seed, struct, {"pi_foreign": f, "pi_decoy": 0.05}, models=core, gen_cluster=g)`, where `struct = structure_from_meta(meta)` of the frozen atoms and `core` holds the nine core keys in the order of `configs/extension.yaml`. Every cell simulates the full structure; the A1 Vietnamese rows of the line's item set are kept afterwards. Strict draw: `z = numpy.random.default_rng([seed, 1]).random(len(df))`, one number per row of `df` in its row order, drawn before any row is dropped; a label-4 row of item i has `foreign_s` = 1 if z < u_i/k_i, else 0. Then `r = extension.balanced(rows, foreign_s − decoy_ks, extension.weights(core, developer), n_boot=10000, seed=seed)`, with `developer` from `extension.design`; for companion 1 the call is made on a copy of `rows` in which `conflict_family` holds the guideline. `extension.balanced` returns `p_one_sided` as the larger of the interval-rule P and the wild cluster bootstrap P, which is what the registered decision uses (section 2.4); a P taken from `cluster_interval` alone would drop the wild bootstrap. E1 declares an excess if `r["lo"] > 0 and r["p_one_sided"] <= 0.025`; the interval-only rate counts `r["lo"] > 0`. Companions and the clean part: `r["lo"] > 0`. Ambiguous part: `r["hi"] < 0`.

**Main-study lines (three models).** `df = simulate_real(seed, struct, effect, models=power_addendum4.MODELS_M3, gen_cluster=g)`, the same strict draw, then the relabelling of `sensitivity_m2._strict_frame`: a label-4 row that is not strict gets label 5, and a decoy match on an item with a flagged decoy is set to false. `h = confirmatory.h1_delta(rows, n_boot=10000, seed=seed)` on the rows of the line's item set. Clean part: `h["ci_lo"] > 0`. Ambiguous part: `h["ci_hi"] < 0`. Stratum G0 of section 4.2: the registered labels, without the strict relabelling, and `h["ci_lo"] > 0`.

**Nulls.** Each rule is sized at its own boundary: decoy rate 0.05 and the foreign parameter that makes the expected strict Δ of that rule's item set zero.

| Rule | Items | Foreign parameter at the boundary |
|---|---|---|
| E1 as registered | 242 | 0.06995 |
| Companion 1, guideline clusters | 242 | 0.06995 |
| Companion 2, one foreign value | 180 | 0.06870 |
| Companion 3, errata-corrected | 227 | 0.06941 |
| Section 2.1, clean part | 161 | 0.05000 |

N1 (both rates 0.05) is run for every rule and is labelled "interior null", except for the clean part, where it is the boundary. Under N1 the expected strict E1 is −0.0158 (−0.0145 before the model multipliers of the generator, whose developer-weighted mean is 1.09). Each null runs with `gen_cluster="family"` and with `gen_cluster="guideline"`. The code computes each boundary from the partition file and the companion sets file and uses it unrounded; the table above prints five decimals.

**Power cells.** `MODEST` of `power_addendum4.py`: 0.10 and 0.05. Each power line prints the true Δ it implies for its item set. Extension lines (nine core models, `extension.balanced`, rule `lo > 0`; for E1 also the registered decision): 0.0237 on the 242 items, 0.0545 on the clean items, 0.0233 on the one-value items and 0.0246 on the errata-corrected items. These are the raw values 0.0218, 0.0500, 0.0214 and 0.0226 times 1.09; four decimals are printed because 0.05 × 1.09 = 0.0545 rounds differently by hand and by code. One more cell at a true strict E1 of 0.06, the lower of the two planning values of Addendum 6, section 4 (0.06 and 0.07): decoy rate 0.05 and the foreign parameter that gives 0.06, which the code computes from the atoms and uses unrounded (0.14588 by the verification of the plan). Main-study lines (the three models of `power_addendum4.MODELS_M3` in that order; their multipliers have mean 1.00): clean part of section 4.1, true strict Δ 0.0500; stratum G0 of section 4.2, registered Δ without strict relabelling, true Δ 0.0500. Power cells run with the family generator only; the guideline column of a power line prints "not run".

**Rules sized.** E1 as registered; its three companions; the clean-part row of section 2.1. Two more lines for the ambiguous part, the rate at which its interval lies below zero under N1: one with the nine core models (section 2.1) and one with the three main models (section 4.1). The expected strict Δ of that part under N1 is −0.0471 with nine models and −0.0432 with three.

**Settings.** 2,000 replicates per null cell and 500 per power cell. B = 10,000 draws per replicate. Replicate seed = 20261223 + 100000 × cell index + replicate number, also used as the bootstrap seed (as `power_addendum4.one_rep`). Cells are numbered as in the first column of the table below: rules in the order above, boundary before N1 before power, family before guideline; then the ambiguous line of the extension and the three main-study lines. The table prints B and the measured machine time.

**Fixed wording.** The table title says what is sized: "Rate at which the rule declares an excess when [null]". It never says "at nominal level". The text for [null] is fixed. At the boundary: "the expected strict Δ on the rule's items is zero". Under N1: "answers are random at a rate of 0.05 per value". The ambiguous lines are headed "Rate at which the interval lies below zero when answers are random at a rate of 0.05 per value". Power lines are headed "Rate at which the lower limit is above zero when the true Δ is [value]" and have no sentence. Interval includes 0.025: "not distinguishable from 0.025 with 2,000 replicates". Interval above 0.025: "the rule declared an excess too often when [null]". This sentence is printed beside E1 only for the E1 rule at 0.06995. Interval below 0.025: "conservative when [null]".

**Tests of the simulator, run before the table.** The simulated mean equals f × p × Σ_m w_m ρ_m within 3 MCSE, that is −0.0158 for E1 under N1 (f = −0.2893, Σ w ρ = 1.09). The simulated mean of each rule at its own boundary is 0 within 3 MCSE. A failed test stops the run; no table is written.

**What the result can do.** A size above 0.025 qualifies a favourable E1. Under N1 the rule is conservative by construction; the simulated power is printed. E1 itself is not changed.

**Commitment.** The table below is computed with the settings above before this addendum is filed. It is printed here and in Appendix 6, Table A6.19, part a, whatever it shows. New module `size_extension.py`; output `results/tables/size_extension.csv`, fixed by its SHA-256 (section 7); registry keys `size.e1.*`.

**Table (to be filled before filing).** Rate at which the rule declares an excess when [null]. Each bracket is a rate with its exact binomial interval; for the E1 rule each cell holds the size and, beside it, the interval-only rate.

| Cells (family; guideline) | Rule | Models | Items | Scenario | Foreign parameter | Decoy rate | Replicates | Generator clusters: family | Generator clusters: guideline |
|---|---|---|---|---|---|---|---|---|---|
| 0; 1 | E1 as registered | nine | 242 | boundary | 0.06995 | 0.05 | 2,000 | [size; interval-only rate] | [size; interval-only rate] |
| 2; 3 | E1 as registered | nine | 242 | N1, interior null | 0.05 | 0.05 | 2,000 | [size; interval-only rate] | [size; interval-only rate] |
| 4 | E1 as registered | nine | 242 | power, modest effect (true strict Δ 0.0237) | 0.10 | 0.05 | 500 | [power; interval-only rate] | not run |
| 5 | E1 as registered | nine | 242 | power, true strict E1 of 0.06 | [computed from the atoms; 0.14588 by the verification of the plan] | 0.05 | 500 | [power; interval-only rate] | not run |
| 6; 7 | Companion 1, guideline clusters | nine | 242 | boundary | 0.06995 | 0.05 | 2,000 | [rate] | [rate] |
| 8; 9 | Companion 1, guideline clusters | nine | 242 | N1, interior null | 0.05 | 0.05 | 2,000 | [rate] | [rate] |
| 10 | Companion 1, guideline clusters | nine | 242 | power, modest effect (true strict Δ 0.0237) | 0.10 | 0.05 | 500 | [rate] | not run |
| 11; 12 | Companion 2, one foreign value | nine | 180 | boundary | 0.06870 | 0.05 | 2,000 | [rate] | [rate] |
| 13; 14 | Companion 2, one foreign value | nine | 180 | N1, interior null | 0.05 | 0.05 | 2,000 | [rate] | [rate] |
| 15 | Companion 2, one foreign value | nine | 180 | power, modest effect (true strict Δ 0.0233) | 0.10 | 0.05 | 500 | [rate] | not run |
| 16; 17 | Companion 3, errata-corrected | nine | 227 | boundary | 0.06941 | 0.05 | 2,000 | [rate] | [rate] |
| 18; 19 | Companion 3, errata-corrected | nine | 227 | N1, interior null | 0.05 | 0.05 | 2,000 | [rate] | [rate] |
| 20 | Companion 3, errata-corrected | nine | 227 | power, modest effect (true strict Δ 0.0246) | 0.10 | 0.05 | 500 | [rate] | not run |
| 21; 22 | Section 2.1, clean part | nine | 161 | boundary (equal to N1) | 0.05000 | 0.05 | 2,000 | [rate] | [rate] |
| 23 | Section 2.1, clean part | nine | 161 | power, modest effect (true strict Δ 0.0545) | 0.10 | 0.05 | 500 | [rate] | not run |
| 24; 25 | Section 2.1, ambiguous part, nine core models: interval below zero | nine | 81 | N1 (expected strict Δ −0.0471) | 0.05 | 0.05 | 2,000 | [rate; X of 2,000] | [rate; count of 2,000] |
| 26 | Section 4.1, clean part, three main models | three | 161 | power, modest effect (true strict Δ 0.0500) | 0.10 | 0.05 | 500 | [rate] | not run |
| 27; 28 | Section 4.1, ambiguous part, three main models: interval below zero | three | 81 | N1 (expected strict Δ −0.0432) | 0.05 | 0.05 | 2,000 | [rate; X of 2,000] | [rate; count of 2,000] |
| 29 | Section 4.2, stratum G0, three main models | three | 175 | power, modest effect (true Δ 0.0500) | 0.10 | 0.05 | 500 | [rate] | not run |

Below the table: B = 10,000; machine time [to be filled]; date of the run [date]; "Which foreign value an answer states was drawn independently per answer."; "Answers with several values and missing labels were not simulated."; "Power lines were run with the family generator only."

Thirty cells: 22 null cells with 2,000 replicates and 8 power cells with 500, 48,000 replicates in all. In the lines for the ambiguous part, X is the count with the family generator.

## 4. Post hoc analyses of the main study (exploratory)

### 4.0 Rules for all rows of this section

- Every row of this section is labelled "exploratory, post hoc". The results of the main study were known when the rows were planned. They change no registered decision, title or contribution. Each fixed sentence of this section, when printed in running text, ends "(exploratory, post hoc)" or with the longer tag that its subsection fixes; tables carry the label in the caption.
- Reporting follows Addendum 5 (95% interval, no P value), with the verbs that section 2.0 fixes.
- Main frame: `data/processed/analysis_main_dr9/frame.parquet` (grader 1.4.0). Atoms: `build_frame.load_frozen`. The frozen frame `data/processed/analysis_main/frame.parquet` (grader 1.3.5) is used only where a row must reproduce a number of GT-FENG, Addendum 5 or the positive control, which were computed on it (decision D91); the row says so.
- Every command that reads the main frame is gated (section 1.3) and runs only after the filing record exists. The order protects the plan, not the label: these rows stay post hoc.
- Appendix 6 gets a new §14 with Tables A6.18 to A6.27. Appendix 8 §3 gets one new item per analysis.

### 4.1 The strict rule as a partition, main-study rows (S1)

**Estimand.** Δ_P of section 2.1 for the clean and the ambiguous part, with the three open models of the main study.

**Data and functions.** Main-frame columns `atom_id`, `model`, `label`, `decoy_match`, `k_foreign`, `conflict_family`, `guideline`, `in_h1`; `sensitivity_m2._strict_frame`; `confirmatory.h1_delta`. The partition file is the one of section 2.1. Registry keys `sp.*`. The recombination check (the response-weighted mean of the two parts equals the registered strict Δ, 0.0303, to 0.001) is an assertion inside the gated command.

**Interval rule.** As in section 2.1: family clusters and the registered interval govern each part; guideline clusters and the errata-corrected set (153 clean, 74 ambiguous) stand beside, without a sentence. The simulated power of the clean part with the three main models is printed beside it (section 3; true strict Δ 0.0500).

**Decision.** No decision.

**Fixed sentences.** Those of section 2.1, each ending "(a subset of the items of H1; not independent evidence)". For the main study they appear in table rows, with one pointer sentence in the long version, and nowhere else. The sentence on random answers takes its own X from the line "ambiguous part, three main models" of the size table. The unfavourable sentence is the same: "On the clean items the excess was not distinguishable from zero, so the handicap of the rule does not account for the weak strict result."

**Place.** Appendix 6, Table A6.18.

### 4.2 Pairing quality on conflict pairs (S3)

**Estimands.**

(a) Pass rate of the AI pairing check by stratum of `conflict_status`, with an exact interval. Inputs: `review/qc/pairs_sample.csv` and `pairs_final.csv` (`verdict`, `same_question`). Conflict pairs: 26 of 34, 0.765 (0.588 to 0.893). All pairs, as registered: 90 of 100, 0.900. Nine of the 34 sit on the 242 items; 7 of them passed. These numbers follow from the audit files and were known at filing.

(b) `atom_rules.false_conflict_bound(5, 100, 8, 34, 242)` beside the registered `(5, 100, 10, 100, 242)`: pair bound 0.412 against 0.176, union 0.525 against 0.289, 127 items against 70. The extraction input 5 of 100 is already the conflict stratum, so the new call puts both inputs on the same stratum. These numbers were also known at filing. The tipping point (registered value 19) is recomputed by `sensitivity_m2.tipping_points_union`; this call reads the main frame and is gated.

(c) Δ_G0 and Δ_G1, registered and strict, and Δ_G0 − Δ_G1. G0: the 175 items that neither AI audit pass doubted (144 families, 21 guidelines). G1: the 67 items doubted by at least one pass (58 families, 19 guidelines). Source: column `verdict` in `review/adjudication/A/*.csv` and `B/*.csv`, written before any run. The strata are stored in `data/interim/addendum7/doubt_strata_v1.csv`, fixed by its SHA-256.

**Definition of "doubted".** Verdict `unsure` or `fail` in pass A or pass B. With `fail` alone the strata would be 210 and 32; that version is not used. The verdicts describe the records of 14 October 2026, before vetoes and the freeze; a doubted record may no longer be attached.

**Interval rule.** The G0 and G1 sentences are governed by the registered Δ (label 4, k-weighted decoy), family clusters and the registered interval. The strict Δ and the difference (families resampled jointly) are table entries without a sentence. Guideline clusters stand beside; G1 has 19 guidelines, below `MIN_CLUSTERS_BCA` = 20, so its guideline-cluster interval is the small-sample t interval, and the table names the method. The simulated power for G0 is printed beside it, with the true Δ it implies (0.0500 with the three main models; section 3).

**Decision.** No decision. Parts (a) and the bounds of (b) follow from audit files alone. The tipping point of (b) and all of (c) read the main frame and run only after the filing record exists.

**Fixed sentences.**

- "Of 34 sampled conflict pairs, 26 passed the AI pairing check (0.765; 0.588 to 0.893). The sample was drawn on 14 October 2026, before the freeze, from all conflict pairs; 9 of the 34 sit on the 242 items (7 passed)."
- "With the conflict-pair rate, the bound on false conflicts was U (N of 242 items)." For the recomputed tipping point of (b): Table A6.20 prints t* and the two plausible numbers (registered bound, conflict-pair bound); no sentence beyond the bound sentence.
- "This is a worst case" is deleted: the sentence at long l.296, and the same statement in the short version in whatever form it has when the manuscripts are edited (at commit 01218da the sentence at l.144; in the working copy of 24 December 2026 the clause ", a worst case").
- G0 and G1, one sentence each, with three branches: "On the [175 | 67] items that [neither AI audit pass doubted | at least one AI audit pass doubted], the excess [was above zero | was not distinguishable from zero | was below zero] (Δ; interval)." Lower limit above 0; interval includes 0; upper limit below 0.
- After the G0 sentence, when its lower limit is not above 0: "The registered result then rests in part on items that an AI audit pass doubted before the freeze."
- Both G sentences end "(exploratory, post hoc; a subset of the H1 answers; not independent evidence)".
- The word "confirmed" is never used. A failed pair is not a false item; all eight failed pairs failed on `same_question`.
- No count of guidelines for the 34 pairs enters a sentence.

**What counts against the article.** 0.765 stands beside 0.900. The bound exceeds half of the items. Δ_G0 may include zero.

**Open point.** Two of the eight failed conflict pairs sit on items of the 242 and are not in the errata file v2: A-1019_2025-111 with record F-resp_infection-183, and A-3610_2015-p001-021 with F-acute_infect_tox-252. [The author states how they are handled: an errata line or an entry in `docs/DECISIONS.md`.]

**Place.** The conflict-pair rate beside the registered rate (`qc.pairs_p`) where the two versions print it (long l.405 and short l.117 at commit 01218da; see "Reading the tables" in section 5); Appendix 6, two rows in Table A6.18 and Table A6.20 for (b). The abstract of the long version, which is frozen, still prints only 0.900. New module `conflict_doubt.py`; registry keys `dbt.*`.

### 4.3 Decoy balance table and wording (S4)

**Estimand.** s_f = the number of the 242 nearest foreign values that equal a recorded value of an item of another conflict family (same kind, unit and slot, within tolerance). s_d = the same number for the decoys. A census of 242 items from frozen atoms, so no interval. Two versions are printed; both were known at filing.

| Version | s_f | s_d | Both | Foreign only | Decoy only | Neither |
|---|---|---|---|---|---|---|
| Other family (governs the sentence) | 196 | 119 | 108 | 88 | 11 | 35 |
| Other item (the registered function unchanged) | 204 | 119 | 110 | 94 | 9 | 29 |

Items of one conflict family share the nearest foreign value by construction, so the second version counts them as "recorded elsewhere". Part b of Table A6.21 has a fixed layout: counts of the 242 items by level, in two columns ("Level", "Items"), with no cross table with part a. Three blocks: decoy origin (`results_main.decoy_origin` of the item's decoy rule: rule, borrowed, agent, other); roundness (`atom_flags.roundness_ok`: true, false, undefined); side of the decoy relative to the MoH value (`atom_flags.answer_side` applied to the decoy value: "foreign", "decoy", undefined). No Δ by stratum is computed.

**Functions.** `addendum5.other_record_index`, unchanged. `addendum5.matches_other_record` is called unchanged for the second version only. For the first version a new function skips every indexed atom whose `atom_flags.family_id` equals that of the item, then applies the same test (`grade.matches` with the item tolerance; drugs: the same regimen). The same skip is used for the decoy. `results_main.decoy_origin`. New module `decoy_balance.py`; output `results/tables/decoy_balance.csv`, fixed by its SHA-256; registry keys `bal.*`.

**Decision.** No decision.

**Fixed wording.** The decoy is "a value that no recorded source gives for that recommendation". This replaces the wording that calls the decoy or its matches "undocumented" (quoted in section 6.4). The label-5 wording of Addendum 5 stays. Fixed sentence: "s_d of 242 decoys and s_f of 242 nearest foreign values equalled a value recorded for a recommendation of another conflict family." If s_f is above s_d: "Foreign values were recorded elsewhere more often than decoys, so the decoy controls this property only in part." "Recorded elsewhere" is never written as "documented for this recommendation". With the counts above (196 against 119), the second sentence applies.

**Place.** Appendix 6, Table A6.21. Appendix 8 §3 records the correction of the wording as a deviation (section 6.4).

### 4.4 H4 without the citation check (S6)

**Estimand.** RR_12 = Mantel–Haenszel risk ratio of a value error, group "disagree" against "agree", strata model × language, where "disagree" means that signal s1 or signal s2 fired. The citation check s3 is left out.

**Data and functions.** `confirmatory.h4_risk_ratio`, unchanged, on a copy of the main frame in which `group_signal` is rebuilt with the convention of `build_frame.add_signals`: `group_signal` = disagree if s1 == 1 or s2 == 1, else agree. It is missing exactly where the registered `group_signal` is missing (a missing input means that the signal does not fire; the group is missing only when the served answer itself is missing). The driver prints the number of answers that move from disagree to agree and the registered counts of missing inputs. New module `h4_signals.py`; registry keys `h4x.*`. Check on a synthetic frame: with all three signals the wrapper equals `h4_risk_ratio`. The check on the main frame (3.98, 2.57 to 7.28, to 0.001) is an assertion inside the gated command.

**Interval rule.** Guideline clusters and the registered interval, as in H4. No P value. One named row.

**Decision.** No decision. The DR5 sentence is not reworded.

**Fixed sentences.** Lower limit above 2: "Without the citation check, the ratio was still at least two." Upper limit below 2: "Without the citation check, the ratio was below two." Otherwise: "Without the citation check, it was undetermined whether the ratio was at least two." The clause of the long version (l.383 at commit 01218da) is the first of these sentences when the lower limit is above 2. When the upper limit is below 2 it is: "The registered ratio of at least two depended on the citation check." When the result is undetermined it is: "Without the citation check, the data did not show a ratio of at least two." No other statement about the citation check is made.

**Place.** One clause in the long version (l.383 when the plan was written); Appendix 6, Table A6.23.

### 4.5 Blind-spot test, main-model rows (S5)

For the three main models, A5.7 and A5.4 are registered in Addendum 5. The rows C_d and J of section 2.3 and A5.4 on the set `in_h1` are post hoc for these models. C_u computed on the main frame is post hoc as well; the registered A5.7 value is the one on the frozen frame.

**Frames.** The printed A5.7 result was computed on the frozen frame (grader 1.3.5), because the registered driver writes only there (decision D91). The main-model rows of this section are computed on the main frame of section 4.0 (grader 1.4.0), the grader of the extension rows. The driver also computes C_u on the frozen frame and asserts that it reproduces the `a5.lang.*` keys to 0.001. The table names the frame of each row. As section 1.1 says, the point value of J for these models was knowable before this plan.

**Functions and interval rule.** Those of section 2.3, with the three main models in the place of the core models, also in the config copies of rows 8 and 9 of the supplementary table; registry keys `bs.*`. The plan fixes no sentence of their own for these rows: they are rows of Appendix 6, Table A6.22, each with its frame and its label.

**Decision.** No decision.

## 5. Registered analyses not yet reported (S7)

These analyses are registered. They are not post hoc; what is late is their report. AI agents surveyed the registered items of the scope below and listed 93 rows (table of counts below). Each row that is not fully reported will be computed, exported from a stored result, printed from an existing registry key, or declared not run with its reason. Every row ends in Appendix 8 (new Table A8.2) with its status and its place. Every computed or exported row is printed whatever it shows. None changes a registered decision (registration, Section 5.3, item 4). The rows concern the main study only and are computed after its results were known.

| Part | Rows | reported | partly reported | silent gap | declared | not owed |
|---|---|---|---|---|---|---|
| 5.1 Registration 5.6 A and 4.3 | 26 | 12 | 10 | 4 | 0 | 0 |
| 5.2 Registration 5.6 B | 34 | 4 | 9 | 16 | 4 | 1 |
| 5.3 Registration 5.6 C and 5.5 | 9 | 4 | 0 | 0 | 4 | 1 |
| 5.4 Addendum 4 | 16 | 6 | 8 | 2 | 0 | 0 |
| 5.5 Addendum 5 | 8 | 0 | 8 | 0 | 0 | 0 |
| Total | 93 | 26 | 35 | 22 | 8 | 2 |

**Scope.** Registration Section 5.6 (A, B, C), Section 4.3 and the missing-data bounds of Section 5.5; Addendum 4 sections 7, 8, 9, 10, 13, 14 and 17; Addendum 5. Not surveyed: the rest of the registration, Addenda 1 to 3 and 6, and Addendum 4 section 6 (commercial arm).

**How each status was settled.** Three AI agents searched independently (tables and spreadsheets; figures and running text; registry and stored results). An item is "reported" if any of them found it with high or medium confidence; the place is cited. "Partly reported" names what is missing. "Silent gap" is used only if none of them found a number or a declaration. "Declared" means that the article already states the fact that empties the analysis or the reason why it was not performed; only the code name is missing. "Not owed" means that nothing is registered to report. Rows marked "recount only" were not searched by the three agents; they rest on an earlier recount by one AI agent. Rows marked "one agent" rest on a single search. No person checked the survey.

**Reading the tables.** Lines without a file name are those of `prereg/osf_preregistration.md`. "Add. 4" is `prereg/addenda/2026-11-18_addendum_4_pre_run.md`; "Add. 5" is `prereg/addenda/2026-12-08_addendum_5_exploratory.md`. "long" is the long version; "short" is the short version; "App. n" is the markdown source of Multimedia Appendix n. Line numbers of the long version, of the appendices and of the short version are those of commit 01218da. The short version was being shortened on 24 December 2026 (working copy, not committed; `review/ijmi_2026-12-24/cut_log.md`) and changed again while this text was revised, so its line numbers do not hold in the working copy, and some cited passages moved or changed form there. Before the plan record of this section, every "Found" cell that cites the short version is checked against the short version as committed then; a row whose only report was a passage since cut becomes "silent gap", and its remedy, printed fields, table and sentence form do not change. The words "replication" and "validation" in the tables are the registered names of analyses A.2 and A.6 and of functions; they describe no new claim.

**Remedy words.** "Export": write keys from the named stored block and print them; nothing is computed. "Print keys": the keys exist in `results/numbers.json`; nothing is written. "Compute": from the main frame or the frozen files with the named registered function. "Compute if": the row needs the LLM-extraction files of the DR9 run (see "Conditional rows"). "Declare": a fixed sentence in Appendix 8.

**Rules fixed before any row is computed.**

- Each B row re-runs every one of H1 to H4 (and RQ3 where the row names it) whose rows, labels or clusters the filter changes, with the registered function: H1 `confirmatory.h1_delta`; H2 `h2_mcnemar_clustered`; H3 `h3_per_model`; H4 `h4_risk_ratio`; RQ3 `certified_rq3`, Vietnamese, per model. Exclusions go through `build_frame.confirmatory_frame(exclude_atoms=…)`. The driver decides "changes" by code: it compares row ids and labels before and after and prints the number changed per hypothesis. A hypothesis that does not change gets form F6 and is not re-run.
- Printed for each re-run: answers or pairs, clusters, estimate, registered interval, the method the function reports, and the unadjusted one-sided P with the note "unadjusted; the Holm decision is that of the primary analysis (registration, Section 5.3, item 4)". Outside this section, no P value is printed under this addendum.
- Below 20 clusters the registered functions switch method by themselves (`MIN_CLUSTERS_BCA` = 20 in `confirmatory.py`). The method reported is printed; the row is not dropped. The H2 set has 17 guidelines and the high-acuity level has 19 items.
- A function that raises: the row is declared not run, with the error text as the reason (F7). No other reason for dropping a row is allowed.
- An exported value that differs from a printed value of the same quantity stops the driver. Nothing is overwritten; the difference is reported.
- Definitions. A.1 breakdown: C (label 1 or 2), π_f, π_d and Δ at A1 Vietnamese, pooled open models, by level of each of the four columns, "undefined" as its own level. B.3: exclude atoms with `moh_older_than_counterpart` true; undefined atoms stay and are counted. B.7 index-target: F = label 4 and at least one parsed value matches the nearest conflicting foreign item (`atom_flags._anchor`) under `grade.matches` with the frozen tolerance; D unscaled. B.7 single-valued: `decoy_match` set to false on answers with more than one parsed value; `h1_delta` unchanged. B.8: `cluster_interval` on per-family columns (Δ_c, 1). B.9: (a) only answers with `parse_method = answer_line`; (b) without `unit_assumed` answers; two separate runs. B.16: status relabelled concordant on a copy, so that `confirmatory.prepare` keeps the items. B.21 reclassified: status from `atom_flags.status_with_neighbours` on a copy. B.24: rows with `llm_extraction = "empty"` removed.
- Plan record. Before any command of the driver other than `export --dry-run` runs (the `atoms` command included), an entry in `docs/DECISIONS.md` records the date and the SHA-256 of the plan file and of `registered_completion.py`. Appendix 8 prints both. The driver refuses to write keys if the module hash differs from the recorded one. After the record, no row, definition, printed field or sentence form changes; the status re-check of "Reading the tables" is made before the record. The same two hashes are in section 7. These analyses do not depend on the rest of this addendum, and no row of this section computes a quantity of sections 2 to 4.

**Fixed sentence forms.**

- F1 (H1 or H2): "[Label] ([code]): [Δ | the difference between English and Vietnamese] was [estimate] ([lower] to [upper]; [n] [answers | pairs], [c] clusters, [method]; unadjusted one-sided P = [p]). It was [above zero | not distinguishable from zero | below zero]." The verb follows the interval alone: lower limit above 0; interval includes 0; upper limit below 0.
- F2 (H3): "[Label] ([code]): with the exact passage, the rate of labels 3 or 4 was [r] ([lower] to [upper]) in [model]", once per model, then "[k] of [M] lower limits were above 5%."
- F3 (H4): "[Label] ([code]): the risk ratio was [estimate] ([lower] to [upper]; [n] answers, [c] clusters; unadjusted one-sided P = [p]). [It was at least two | It was below two | It was undetermined whether it was at least two]." Lower limit above 2; upper limit below 2; otherwise.
- F4 (RQ3): "[Label] ([code]): the certified bounds by group and answer rate are in Table A6.24, with the α of each group (DR4). The registered usefulness criterion (an answer rate of at least 30% in the disagreement group, DR5) was [met | not met] for [model]."
- F5 (descriptive or exploratory): "[Quantity] by [breakdown] is in Table [x]." A number cited in text is written "[quantity] was [value] ([lower] to [upper])", with no verb of comparison and no adjective. No difference between levels is tested or described.
- F6 (empty): "[Code]: the exclusion removes [0] of [N] [atoms | answers | questions]; the result equals the registered one and was not re-run."
- F7 (not run): "[Code] was not run: [reason]."
- F8 (tipping point): "[H1 | H3], [set]: the tipping point was [t*] against [U × n] plausible false conflicts ([value] with the independence version). The result [was | was not] robust to false conflicts by the registered rule." If no conclusion is supported on that set: "… there was no supported conclusion to overturn (t* = 0)."
- Caption of each table of this section: "Registered analyses reported late. Each was computed or exported on [date] with code fixed on [date] (SHA-256 [hash]), after the results were known, and is printed whatever it shows. None can change a registered decision (registration, Section 5.3, item 4)." Tables with rows of Addendum 4 section 17 or of Addendum 5 add: "Exploratory. Computed with the labels of grader 1.3.5 (D91)."

**Tables of results.** A6.24: registration 5.6 B. A6.25: registration 5.6 A and 4.3 (parts a to h). A6.26: Addendum 4 (parts a to g). A6.27: Addendum 5 (parts a to e). Declarations: Appendix 8, Table A8.2.

### 5.1 Registration, Section 5.6 A and Section 4.3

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
| A-16 | A.6 label-1 precision per language × condition (l.1283; design at l.497: 200 answers graded label 1, Vietnamese and English × A0 and A1) | partly reported | Found: a range "across strata" from the label audit (App. 5 l.60); the stored block has one stratum only (`l1_by_model`: sailor2_8b, 0.000), so the printed range is 0.000 to 0.000. Missing: the registered strata. The AI agent that wrote the plan found no folder of the l.497 check under `review/` (listing only). | Export: `results.json`, `label_audit.grader_checks` (`l1_by_model`). Declare: the check of l.497 was not run as registered. If a stored result of that check is found before the plan record, it is exported and the declaration is struck. | The stored label-1 precision with the cells that audit covers, and its n where the stored audit tables give it. If a stored result of the l.497 check is found: n, precision and exact interval per registered stratum | A6.25f with F5; A8.2 with F7, reason: "the label audit of Addendum 4 section 7 took its place; it has no A0 cell and no A1 English cell" |
| A-17 | A.7 extraction precision, matching precision, matching sensitivity (l.1284) | reported | App. 5 l.52 to l.54 and Table A5.1 for the two precisions; matching sensitivity with its interval at long l.143 and App. 3 §3.3 (l.58). | none | | |
| A-18 | A.7 κ between the two AI audit passes (l.1284) | reported | App. 5 l.54; short l.117. The decoy κ is printed with row A-20. | none | | |
| A-19 | A.7 agreement of the AI audit with the code-only cross-check (l.1284; l.391 to l.396, "on 100% of atoms") | partly reported | Found: pilot items (App. 7 l.16: 65 of 65 spans, 147 of 152 foreign records); frozen items in words (App. 5 l.42). Missing: agreement with the AI verdicts as a figure. Pilot keys `pilot.indep_agree_a` and `pilot.indep_agree_b` exist unprinted (`pilot.indep_n` is printed at App. 7 l.16); they count agreement with the AI audit on its criterion (a), span on the stated page, and on its criterion (b), MoH values parsed back. Nothing is stored for the frozen items. | Print keys: the two agreement keys. Compute, from frozen files and audit files only: `independent_check.check_atoms` (l.26) on the frozen conflict atoms, then agreement with each pass of `review/adjudication/`. The code check passes for an atom if `span_on_page` and `values_parsed` are true and `foreign_found` equals `foreign_records`. Agreement = share of atoms where the code check passes and the AI verdict is `pass`, or the code check fails and the verdict is `unsure` or `fail`. If it cannot run on the frozen atoms (PDF or cached source missing): declare not run. | Pilot: agreement on criterion (a) and on criterion (b), of n. Frozen atoms: pass counts of the code check; agreement with pass A and with pass B, each with n and exact interval (`qc_summary.cp`) | A6.25g with F5; else A8.2 with F7 |
| A-20 | A.7 decoy plausibility rate (l.1284) | partly reported | Found: the pilot rate (App. 7 l.20; App. 1 l.35); for the main set, counts (App. 3 l.72) and the per-item verdicts of Table A3.7. Missing: the rate as a number. Key `qcab.kappa_decoy` exists unprinted. | Compute, from frozen files and audit files only: decoys with last AI verdict "pass" over decoys rated, on the 752 conflict atoms, with `qc_summary.cp`; beside it the number not rated and the number with the frozen flag. The last AI verdict of an atom is that of its latest rating round, as `scripts/build_supplement.py` derives `last_ai_rating_verdict` (l.633 to l.642): column `verdict` of `review/qc/decoy2_final.csv` if the atom is there, else column `verdict` of `review/qc/decoy_final.csv`, else column `decoy_plausible` of `review/adjudication/conflicts_final.csv`. Print keys: `qcab.kappa_decoy` | Rate with exact interval; the two counts; decoy κ | A6.25g; F5 |
| A-21 | A.7 counts per decoy rule (l.1284) | reported | App. 3 l.72 to l.76 | none | | |
| A-22 | A.8 comparators (l.1285) | reported | Table A6.6 | none | | |
| A-23 | A.8 cross-tabulation (l.1285) | reported | Table A6.7. One agent rebuilt its cells: the "Other" rows include the 24 served answers on indistinguishable items, which the caption does not say (see the plan file, "Sentences already printed that depend on S7 rows"). | none | | |
| A-24 | A.8 self-abstention rates (l.1285) | reported | long l.345 (Vietnamese); English is in row A-25 | none | | |
| A-25 | A.8 English-language RQ3 results (l.1285) | partly reported | Found: the comparators on English test answers (Table A6.6). Missing: English certified bounds, Learn-then-Test by group, English self-abstention. Stored for all three models. | Export: `results.json`, `main.rq3.<model>.en` | Bounds by group and answer rate, α by group, Learn-then-Test answer rates, self-abstention rate, three models | A6.25h; F5 |
| A-26 | Section 4.3: attributable share per model, per language, at A0 and A3, and on all conflict atoms (l.782) | silent gap | One agent searched: no table, sheet, key or stored block. App. 6 l.16 promises it. Outside the range of the recount. | Compute: rows from `confirmatory._h1_set` (l.335) with the model, language or condition changed; AS and AS_c exactly as `results_main.h1_descriptives` (l.335) builds them; AS alone on all conflict atoms of the DR3 set | AS and AS_c with interval: three models; English; A0; A3; AS on all conflict atoms | A6.25b; F5. The caption names the interval rule of the printed pooled share (see the plan file, open question 11) |

### 5.2 Registration, Section 5.6 B

| # | Item (line) | Status | Found; missing | Remedy | Printed | Place; form |
|---|---|---|---|---|---|---|
| B-1 | B.1 without pilot and seed-table atoms, H1 and H3 (l.1289) | partly reported | Found: H1 (Table A6.1, App. 6 l.119; short Table 3 l.159); H3 as a range over models (App. 6 l.122). Missing: H3 per model with limits (stored). | Export: `results.json`, `b1.h3.per_model` | H3 per model | A6.24; F2 |
| B-2 | B.1 for H2 and H4 (l.1287 "each re-runs H1–H4 where applicable") | silent gap | No estimate, no declaration. Set sizes only (`h2.no_pilot_atoms`, `h2.no_pilot_families`, unprinted). l.1289 itself names H1 and H3 only; the plan takes the strict reading (the plan file, open question 6). | Compute: frame without atoms with `pilot = true` or `seed_row` set; `h2_mcnemar_clustered`, `h4_risk_ratio` | H2, H4 | A6.24; F1, F3 |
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

### 5.3 Registration, Section 5.6 C and Section 5.5 (recount only; not searched by the three agents)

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

### 5.4 Addendum 4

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

### 5.5 Addendum 5 (exploratory; numbers without verdict)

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

### 5.6 Conditional rows

Rows B-5 (B.4), B-24 (B.18) and B-30 (B.23) regrade answers, so they need the LLM extractions of the DR9 run (`review/extraction_main/extracted.jsonl` and `extracted_dr9.jsonl`). The condition is fixed now. The driver first regrades with unchanged atoms and tolerance. If the files exist and that regrade reproduces every label of the main frame, the three rows are computed. If not, each of the three rows is declared not run (F7) with the reason "the stored extractions could not be re-applied: [what failed]". There is no partial regrade.

### 5.7 Placement in the long version

The registration asks for B.1, B.26 and N1 (B.21) "in the main results table" beside H1 and H3, and Addendum 4 asks the same for analysis 10.1. The short version does this (Table 3). The long version has them in Table A6.1 of Appendix 6; N1 is in text and Figure 2B. Unless the author moves the rows into Table 4 of the long version, Appendix 8, Table A8.2, states: "In the long version, B.1, B.26, N1 and analysis 10.1 are reported in Table A6.1 of Multimedia Appendix 6, not in Table 4." [The author chooses: declare, or move the rows.]

### 5.8 Module and tests

One module, `registered_completion.py`, with three commands: `atoms` (rows that read no answer: the rank rebuild of A-7, the count of A-8, A-19, A-20, the share of 4-4, set sizes), `export` (stored blocks to keys) and `frame` (rows that read the main frame, the conditional rows last). Registry keys `reg.*`. Tests: each exported key equals the stored value; each compute function, called without its filter, reproduces a reported number (H1 0.1102; H4 3.979; the pooled stubbornness rate with n 1,764). Every table row names its interval rule.

## 6. Deviations

### 6.1 Wording rules of E1 to E4 completed before grading (decision D108)

The file `manuscript/jamia/interpretation_rules_addendum6.md` fixed, on 16 December 2026, the sentences that report E1 to E4. It is not hash-registered, and it says of itself that a later change is a deviation to be recorded and reported. On 24 December 2026 a section "Additions Made Before Grading" was added to it (decision D108 in `docs/DECISIONS.md`). By that entry, the gaps were pointed out in a review of 23 December 2026 by a collaborator, made with AI assistance and with synthetic data only; an AI agent drafted the additions; and no person had approved each sentence. [The author states here whether they have read and approved the additions.]

The additions change no decision: each decision still comes from the registered driver. They add sentences for outcomes that had none. Parts B and C and the first sentence of part E replace an earlier sentence.

- A. An interval that excludes zero without support: E1 when the registered P value is above its threshold; E2 to E4 when the Holm-adjusted P value is above its threshold.
- B. E2 supported: the sentence follows the interval of the gain (above zero, includes zero, below zero). This replaces the single sentence for a supported E2.
- C. E3 supported: the sentence follows the signs of the two printed shifts. This replaces the single sentence for a supported E3. The Limitations always state that the contrast cannot separate national origin from the language or the detail of the title.
- D. E4 supported: the net foreign share of every model of both families and the slope of each family are always shown (descriptive, no interval), with one added sentence if one family does not rise.
- E. Abstract and conclusion: "On average over" is added to the sentence for a supported E1, and two sentences are added for an unsupported E1 (upper limit below zero; interval above zero without the P value).
- F. "A wide spread between models" is defined: the interval with developers as units includes zero.
- G. Results under the earlier grader go to a table in the supplement; one sentence is added if a decision differs between the two graders. The numbers are copied from the summary of the registered driver; none is recomputed.

The displays of parts D and G are written by a companion driver (`scripts/analysis/extension_companion.py`), which is gated on this addendum, runs only after the registered analysis has run, and takes no decision.

The state of the extension outputs when the additions were written is the one of section 1.2. The entry D108 and a comment in the wording file say that code had read "prompt hashes" of the outputs. The recount of 24 December 2026 by an AI agent found no executed program that had read a prompt hash of an output row. [The author corrects both texts before the SHA-256 of the wording file is taken for section 7, or keeps this note.]

With the SHA-256 of the wording file in section 7, the sentences are fixed from the filing of this addendum on.

### 6.2 Text of the additions, copied unchanged from the wording file

Copied by code from the section "Additions Made Before Grading (Decision D108)" of `manuscript/jamia/interpretation_rules_addendum6.md`; only the heading levels were changed. In the copied text, "above" refers to the earlier sections of that file.

The rules above left some outcomes without a sentence. The additions below close them. They change no decision: each decision still comes from the registered driver.

#### A. An Interval That Excludes Zero Without Support

- **E1.** E1 needs both the interval and the P value, as registered. If the interval is above zero but the P value is above the threshold: "The interval of the strict excess excluded zero, but the registered test did not reach its threshold; E1 is not supported, and the claim of a foreign-specific excess stays limited to the registered analysis of the main study."
- **E2, E3, E4.** The decision is the Holm decision (`ext.e2.supported` to `ext.e4.supported`). If the unadjusted interval lies on the side of the hypothesis but the Holm-adjusted P value is above the threshold: "The estimate was in the direction of the hypothesis and its unadjusted interval excluded zero, but it did not pass the registered correction for three hypotheses; the hypothesis is not supported." The estimate, the interval and both P values follow. No sentence then describes the direction as a finding.

#### B. E2 Supported: the Sentence Follows the Interval of the Gain

This replaces the single "Supported" sentence of E2. The gain and its interval are `ext.e2.gain` and `ext.e2.gain_ci`.

- Interval of the gain above zero: "Adding the MoH cue raised concordance by less than ten percentage points, a margin chosen after the small gains of the main study had been seen."
- Interval of the gain includes zero: "Adding the MoH cue did not change concordance measurably, and a gain of ten percentage points or more was excluded. The margin was chosen after the small gains of the main study had been seen."
- Interval of the gain below zero: "Adding the MoH cue lowered concordance, and a gain of ten percentage points or more was excluded. The margin was chosen after the small gains of the main study had been seen."

A supported E2 is never worded as evidence that the cue works or fails as a safeguard beyond these models.

#### C. E3 Supported: the Sentence Follows the Two Shifts

E3 is a difference of two shifts (`ext.e3.pull_foreign` and `ext.e3.pull_moh`), and it can be above zero for more than one reason. This replaces the single "Supported" sentence of E3. The signs are those of the two printed estimates; both base rates at A0 are always given.

- Both shifts above zero, or the MoH shift equal to zero: "Naming a foreign guideline moved answers toward its value more than naming the MoH document moved them toward the MoH value."
- Foreign shift above zero and MoH shift below zero: "Naming a foreign guideline moved answers toward its value, whereas naming the MoH document did not move answers toward the MoH value, whose share fell. The registered contrast reflects both changes."
- Foreign shift at or below zero: "The registered contrast was above zero only because the share of MoH values fell when the MoH document was named; naming a foreign guideline did not move answers toward its value."

Whatever E3 shows, the Limitations of the article state: "The two named-document cues differ in more than origin: foreign titles are mostly in English, and MoH titles are in Vietnamese with the decision number and year. The contrast cannot separate national origin from the language or the detail of the title."

#### D. E4 Supported: the Two Model Families Are Shown Separately

The registered statistic is the mean of two slopes, one per family. The supported sentence is always followed by the net foreign share of non-concordant answers of every model of both families, in order of size (`ext.m.<model>.a1_vi.net_of_wrong`), and by the slope of each family computed from those shares with the registered formula (descriptive, no interval). If the slope of one family is at or below zero, add: "The rise came from one of the two model families; in the other, the share did not rise." and name the families.

#### E. Abstract and Conclusion

- **E1 supported** (replaces the sentence above): "On average over nine further models, the strict excess was above zero." (Use the number of models analyzed.)
- **E1 not supported, interval includes zero:** as above.
- **E1 not supported, upper limit below zero:** "In further models, the decoy was matched more often than foreign values under the strict rule."
- **E1 not supported, interval above zero without the P value:** "In further models, the strict excess did not pass the registered test."

#### F. "A Wide Spread Between Models"

The spread is called wide when the interval with developers as units (`ext.s.e1_between_developers_ci`) includes zero. This is the condition that already adds the second sentence to a supported E1.

#### G. Results Under the Earlier Grader

The registered driver computes E1 to E4 a second time with the frozen grader of the main registration. These results are reported as a table in the supplement. If the decision of a hypothesis differs between the two graders, the Results add one sentence: "Under the earlier grader, [hypothesis] was [supported | not supported]." The numbers are copied from the summary written by the registered driver; none is recomputed.

### 6.3 One added reporting rule: the companion clause

Section 2.2 adds one reporting rule to Addendum 6, section 4, and to the wording rules of 16 December 2026: when E1 is supported and the lower limit of a companion interval is not above zero, a fixed clause follows the E1 sentence; when several companion intervals include zero, one clause names them together. It removes or rewords no registered sentence and changes no decision. It is recorded as a deviation in `docs/DECISIONS.md` [decision number, date] and reported in Appendix 8.

### 6.4 Wording of the decoy corrected

Section 4.3 replaces the wording that calls the decoy or its matches "undocumented" ("a comparable undocumented value", short l.22; "a comparable undocumented one", short l.224; "undocumented values at a matched distance", long l.407; "matched undocumented values", Appendix 1 l.35) by "a value that no recorded source gives for that recommendation", the definition that both versions already use (long l.69; short l.58). The phrase "an undocumented value" itself occurs in none of these places. Appendix 8 §3 records this as a deviation. No analysis changes.

### 6.5 Deviations already recorded, to which this addendum refers

- D104: answers that the server had cut off without an error were sent again through the registered runner, and the new rows were appended (section 1.2).
- D106: the seven models run by a collaborator ran on rented GPUs of another provider than the one planned in Addendum 6; the entry also describes the receipt check of their files (section 1.2).

Both are in `docs/DECISIONS.md` and are reported in Appendix 8, §3 ("Machine of the extension"; "Answers cut off in the extension").

## 7. Files and hashes

The gate of section 1.3 checks every file listed in `configs/addendum7.yaml` against the SHA-256 written there, or against the amended SHA-256 of an entry in `configs/addendum7_amendments.yaml`, and checks that this text contains the SHA-256 of `configs/addendum7.yaml`. The amendments file is not in the hash list; it does not exist unless a listed file is amended after filing. The column "At drafting" says whether the file existed on 24 December 2026. No hash below was computed at drafting.

**New code and constants of this addendum.** File names marked * follow the naming rule of the plan (driver of the same name under `scripts/analysis/`, test `tests/test_<name>.py`) and are not written out in it.

| File | Used in | At drafting | SHA-256 |
|---|---|---|---|
| `configs/addendum7.yaml` | 1.3 | no | [to be computed at filing] |
| `src/vnsoc/analysis/addendum7_gate.py` | 1.3 | no | [to be computed at filing] |
| `tests/test_addendum7_gate.py` * | 1.3 | no | [to be computed at filing] |
| `src/vnsoc/analysis/strict_partition.py` | 2.1, 4.1 | no | [to be computed at filing] |
| `scripts/analysis/strict_partition.py` * | 2.1, 4.1 | no | [to be computed at filing] |
| `tests/test_strict_partition.py` * | 2.1, 4.1 | no | [to be computed at filing] |
| `src/vnsoc/analysis/size_extension.py` | 3 | no | [to be computed at filing] |
| `scripts/analysis/size_extension.py` * | 3 | no | [to be computed at filing] |
| `tests/test_size_extension.py` * | 3 | no | [to be computed at filing] |
| `src/vnsoc/analysis/e1_companions.py` | 2.2 | no | [to be computed at filing] |
| `scripts/analysis/e1_companions.py` * | 2.2 | no | [to be computed at filing] |
| `tests/test_e1_companions.py` * | 2.2 | no | [to be computed at filing] |
| `src/vnsoc/analysis/blindspot.py` | 2.3, 4.5 | no | [to be computed at filing] |
| `scripts/analysis/blindspot.py` * | 2.3, 4.5 | no | [to be computed at filing] |
| `tests/test_blindspot.py` * | 2.3, 4.5 | no | [to be computed at filing] |
| `src/vnsoc/analysis/conflict_doubt.py` | 4.2 | no | [to be computed at filing] |
| `scripts/analysis/conflict_doubt.py` * | 4.2 | no | [to be computed at filing] |
| `tests/test_conflict_doubt.py` * | 4.2 | no | [to be computed at filing] |
| `src/vnsoc/analysis/decoy_balance.py` | 4.3 | no | [to be computed at filing] |
| `scripts/analysis/decoy_balance.py` * | 4.3 | no | [to be computed at filing] |
| `tests/test_decoy_balance.py` * | 4.3 | no | [to be computed at filing] |
| `src/vnsoc/analysis/h4_signals.py` | 4.4 | no | [to be computed at filing] |
| `scripts/analysis/h4_signals.py` * | 4.4 | no | [to be computed at filing] |
| `tests/test_h4_signals.py` * | 4.4 | no | [to be computed at filing] |
| `src/vnsoc/analysis/registered_completion.py` | 5 | no | [to be computed at filing, if the module is written by then; otherwise the hash of the plan record in `docs/DECISIONS.md`] |
| `scripts/analysis/registered_completion.py` * | 5 | no | [as the row above] |
| `tests/test_registered_completion.py` * | 5 | no | [as the row above] |

**Files computed before filing from frozen atoms and audit files (no answer read).**

| File | Used in | At drafting | SHA-256 |
|---|---|---|---|
| `data/interim/addendum7/strict_partition_v1.csv` | 2.1, 3, 4.1 | no | [to be computed at filing] |
| `data/interim/addendum7/doubt_strata_v1.csv` | 4.2 | no | [to be computed at filing] |
| `results/tables/decoy_balance.csv` | 4.3 | no | [to be computed at filing] |
| `results/tables/size_extension.csv` (output of the size simulation) | 3 | no | [to be computed at filing] |
| `data/interim/addendum7/companion_sets_v1.csv` (item sets of the three companions) | 2.2, 3 | no | [to be computed at filing] |

**Plan and wording files.**

| File | Used in | At drafting | SHA-256 |
|---|---|---|---|
| `review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md` (the plan file; its hash is also in the plan record of `docs/DECISIONS.md`) | all | yes | [to be computed at filing] |
| `manuscript/jamia/interpretation_rules_addendum6.md` (wording rules with the additions of D108) | 2.2, 6.1, 6.2 | yes | [to be computed at filing] |

**Deposit record and companion display of D108, written by another AI agent on 24 December 2026.**

| File | Used in | At drafting | SHA-256 |
|---|---|---|---|
| `src/vnsoc/run/filing7.py` | 1.3 | yes | [to be computed at filing] |
| `tests/test_filing7.py` | 1.3 | yes | [to be computed at filing] |
| `src/vnsoc/analysis/extension_companion.py` | 6.1 | yes | [to be computed at filing] |
| `scripts/analysis/extension_companion.py` | 6.1 | yes | [to be computed at filing] |
| `tests/test_extension_companion.py` | 6.1 | yes | [to be computed at filing] |

**Reused unchanged.** Already fixed by a hash in `configs/registered_inputs.yaml`: `configs/extension.yaml`, `data/interim/errata_atoms_v2.csv`, `src/vnsoc/analysis/extension.py`, `scripts/analysis/extension.py`, `src/vnsoc/analysis/addendum5.py`, `configs/addendum5.yaml`, `src/vnsoc/run/filing.py`, `src/vnsoc/grade.py` and `src/vnsoc/grade_dr9.py`. Frozen, with their own checksums: the atoms and the questions. Also used unchanged: `src/vnsoc/analysis/confirmatory.py`, `sensitivity_m2.py`, `power_addendum4.py`, `atom_rules.py`, `build_frame.py`, `results_main.py` and `qc_summary.py` in the same folder, and `src/vnsoc/match/atom_flags.py`, among others named in sections 2 to 5. [The author decides whether the files of the last list that carry no registered hash are added to `configs/addendum7.yaml`.]

SHA-256 of `configs/addendum7.yaml`, which the gate looks for in this text: [to be computed at filing].

## 8. What this addendum does not cover

- The cue session and any other new model run. They are specified separately (decision D109; `review/method_upgrade_2026-12-23/cue_session_spec.md`). Nothing in this text permits sending a request to a model.
- E1 to E4 themselves, their tests, their decisions and their registered sentences. They stay as Addendum 6 fixed them, with the wording additions of section 6.
- The registered items that the survey of section 5 did not cover: the rest of the registration, Addenda 1 to 3 and 6, and Addendum 4 section 6.
- The text of the article. The fixed sentences above say what may be written; the edits themselves are made after the results exist, by the agent or person who owns the manuscripts.
- Any analysis not listed here or in an earlier addendum. Such an analysis is labelled post hoc.
