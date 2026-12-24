# Verification of the stored-data plan (version 2) and of the Addendum 7 draft: findings and what was done

Written on 24 December 2026 by an AI agent (Claude). No person has checked this file, the findings, or the edits it describes. The findings came from two other AI agents: a methods verifier (15 findings, M1 to M15 here, in the order it returned them) and a factual verifier (19 findings, F1 to F19). Both returned the verdict "pass with fixes". Neither found a blocker.

Files edited by this agent, and no others:

- `review/method_upgrade_2026-12-23/stored_upgrades_spec_v2.md` ("the plan"; SHA-256 before `dcd92876…e085`, after `d872a19d…0f24`; 510 to 592 lines).
- `review/method_upgrade_2026-12-23/addendum7_draft_stored.md` ("the addendum"; SHA-256 before `b524864c…8831`, after `3e00e8db…70eb`; 694 to 719 lines).
- this file.

Line numbers under "Where" are those of the two files before the edits, as the verifiers gave them.

## What this agent did and did not do

- Read the code and registered lines that the findings cite: `power_addendum4.py`, `extension.py`, `sensitivity_m2.py`, `confirmatory.py`, `addendum5.py`, `filing7.py`, `atom_rules.py`, `src/vnsoc/match/atom_flags.py`, `results_main.py`, `independent_check.py`, `scripts/analysis/grader_identity.py`, `scripts/build_supplement.py`, `configs/addendum5.yaml`, `configs/extension.yaml`, registration l.1287, l.1289 and l.1310, Addendum 6 l.14 to l.16, l.84 and l.101, the wording file l.24 to l.36, and the cited lines of the long version, the appendices and the short version at commit 01218da.
- Ran the methods verifier's atoms-only script again (frozen atoms, the errata file, the audit verdict files, `configs/extension.yaml`). It reproduced every number of the findings: H1 set 242 items, 191 families, 23 guidelines; clean 161 (129, 20), ambiguous 81 (69, 20), and 53 ambiguous with `exclude_self=True`; one-value set 180; errata set 227, 153 clean, 74 ambiguous; G0 175 (144, 21), G1 67 (58, 19); multiplier 1.0900 with nine models and 1.0000 with three; boundaries 0.06995, 0.06870, 0.06941, 0.05000; implied modest effects 0.0237, 0.0545, 0.0233, 0.0246; expected strict Δ under N1 −0.0158 (242 items) and −0.0471 or −0.0432 (ambiguous part, nine or three models); foreign parameter 0.14588 for a strict E1 of 0.06.
- Read stored blocks of `results/main_dr9/results.json` (`b1.h3.per_model`, `b26.h3.per_model`, `label_audit.grader_checks`) and entries of `results/numbers.json` that already existed. Listed file names in the extension folders without opening a file.
- Did not: open or count any `.jsonl` under `data/runs/extension/`, `data/runs/backup_D104/` or `data/runs/extension/claude/raw/`; read an answer frame; compute any result of the main study by part or stratum; run a simulation, a model, a test suite, `make verify` or a build; use an outside service; commit.
- Did not read `stored_upgrades_spec.md` (version 1) again; the two verification reports on it were read in full. The "Found" cells of the 93 rows of S7 were not re-checked beyond the rows named in the findings.
- Wrote nothing to the registry, so this step has no registry key and no figure.

## Summary

| | Count | Findings |
|---|---|---|
| Applied as proposed (small wording changes only) | 28 | M2 to M7, M9 to M12, M14, M15, F2, F3, F5 to F13, F15 to F19 |
| Applied with a stated change | 4 | M1, M8, F1, F14 |
| Applied in part; the rest is outside the files this agent may edit | 2 | M13 (part e), F4 (the script edit) |
| Not applied | 0 | |
| Found wrong | 0 | F1 was right when written; its proposed line numbers were overtaken (see F1) |

Majors: 14 (M1 to M10, F1 to F4). All are applied, F1 and M1 and M8 with a stated change, F4 as far as the two files go.

Eight findings leave something that only the author or the owner of another file can do: F1, F4, F9, F19, M13 (e), M10 (row B-24), M9 (label of C_u, to confirm) and F7 (an optional cell). They are listed at the end.

S7 after the edits: 93 rows; 26 reported, 35 partly reported, 22 silent gaps, 8 declared, 2 not owed. Counted by script in both files; the 93 rows are identical in the two files except four cross-reference cells (A-16, A-23, A-26, B-2), as before.

## Findings of the methods verifier

### M1. Two promised simulations of S5 have no simulator
- Severity: major.
- Where: plan l.172, l.190, l.413; addendum l.159, l.168.
- Problem: the addendum was to print the simulated interval width of C_d at 10 decoy pairs and the simulated chance of each outcome of J. No simulator, inputs or command existed, and the natural inputs are new main-study quantities, so filling the brackets could break "plan first".
- Evidence: both brackets read "the plan names no simulator and no settings". The registry holds `a5.lang.rho_moh` and `a5.lang.rho_doc` (checked) and nothing for the strict or decoy groups.
- Fix applied, with one change. Both promises are deleted in both files. The minimum is now stated with exact widths (10 of 10: 0.69 to 1.00; 5 of 10: 0.19 to 0.81; recomputed by hand from the exact binomial limits) and "No simulation was run". The J clause says that no chance was computed and names the two registry keys. Not used: the proposed clause "the interval of C_d cannot be narrower". It is not true for the bootstrap interval of the registered function, which has zero width when all ten decoy pairs agree. The text says instead that the bootstrap interval is not exact and can be narrower when nearly all decoy pairs agree.

### M2. The simulator of S2 part A is not fixed in code terms
- Severity: major.
- Where: plan l.60 to l.64, l.82; addendum section 3.
- Problem: (a) the function that gives the limit and the P value is not named, so the wild bootstrap P could be lost; (b) no generator for the strict draw; (c) `subset_struct` listed although it only knows `k_subset`; (d) cell index fixed for five rules only, base not given; (e) generator of the power cells not said; (f) the text for [null] not fixed.
- Evidence: `extension.py` l.152 (`balanced` returns the larger of the two P values) and l.252 (decision); `power_addendum4.py` l.115 (`subset_struct`). Both read again.
- Fix applied in both files: a paragraph "Code path, fixed" with the call of `simulate_real`, the full structure, the strict draw `numpy.random.default_rng([seed, 1]).random(len(df))` drawn before rows are dropped, `extension.balanced` and `extension.weights`, the decision expressions per rule; `subset_struct` declared unused; every line of the table numbered (cells 0 to 29, replicates from 0; 22 null cells and 8 power cells, 48,000 replicates); the two [null] texts and the headings of the ambiguous and power lines. Choice made where the finding left two ways: power cells run with the family generator only, and the guideline column prints "not run".

### M3. The power lines contradict each other
- Severity: major.
- Where: plan l.35, l.78; addendum l.101, l.219, table rows, open point (ii).
- Problem: 0.055 is the nine-model value for the clean part, but the same line was said to use the three main models; the three-model lines had no estimator, order or rule; no value for the errata companion.
- Evidence: recomputed from frozen atoms (above): raw 0.0500, 0.0218, 0.0214, 0.0226; times 1.09: 0.0545, 0.0237, 0.0233, 0.0246; three models 0.0500; G0 0.0500.
- Fix applied in both files: extension lines and main-study lines are separate, each with its estimator and rule (`extension.balanced`, `lo > 0`; `confirmatory.h1_delta` after the relabelling of `sensitivity_m2._strict_frame`, `ci_lo > 0`; G0 without relabelling); the value for the errata-corrected items is added; both clean-part lines are kept and the author's choice in the open point is removed. Values are printed to four decimals (see F6).

### M4. The two files disagree on what is deposited
- Severity: major.
- Where: plan l.393, l.415; addendum sections 4, 5, 6.1, 6.2, 7.
- Problem: the plan said "Only the extension parts" and "S3, S4, S6 and S7 are not in it"; the addendum contains them. No rule of precedence.
- Evidence: addendum l.15; the plan's hash is deposited as "the plan file".
- Fix applied: the plan now describes the addendum as it is (four pre-specified parts; the main-study analyses and S7 recorded as post hoc so that their plan is dated; the D108 wording additions). Both files say that the addendum governs where they differ and that each difference found later is recorded in `docs/DECISIONS.md`.

### M5. Trigger of the companion clause
- Severity: major.
- Where: plan l.98; addendum l.133 to l.135.
- Problem: the plan triggered the clause on the E1 lower limit and then forbade it when E1 is not supported; the form with several failing companions was not fixed.
- Evidence: `extension.py` l.252, `supported = lo > 0 and p_one_sided <= alpha`.
- Fix applied in both files: trigger "E1 is supported (`ext.e1.supported`)"; one clause for several companions in a fixed order, with two examples; the same rule for the two companion intervals of S1.

### M6. S3: one of two sentences missing, a branch that could be untrue, a short tag
- Severity: major.
- Where: plan l.117, l.123, l.124; addendum l.296, l.305, l.306.
- Problem: no G1 sentence; the "otherwise" branch of G0 also covered an interval below zero; the tag lacked "exploratory" and "not independent evidence"; nothing fixed for the recomputed tipping point.
- Evidence: set sizes recounted (G0 175, G1 67 with 19 guidelines); `MIN_CLUSTERS_BCA = 20`.
- Fix applied in both files: one sentence each for G0 and G1 with three branches; the added sentence after G0; the longer tag; a table rule for the tipping point of S3 b. Also stated, from the verifier's evidence: the guideline-cluster interval of G1 is the small-sample t interval, and the table names the method.

### M7. The no-rescue rule does not cover S5
- Severity: major.
- Where: plan l.46, l.98, l.186 to l.191, l.201, l.412; addendum 2.3, 2.4.
- Problem: an S5 sentence could carry a positive claim when E1 is not supported; the pooled S5 estimate is dominated by two developers and has no clause for that.
- Evidence: `configs/extension.yaml` (Alibaba 3, Google 3, Meta 1, Mistral AI 1, Microsoft 1); wording file l.26.
- Fix applied in both files: S5 sentences stay in the Results, the Discussion and Appendix 6; the clause "E1 was not supported; this result does not change that."; the clause "The difference varied between developers."; the rule for S1 and the companions extended to the first paragraph of the Discussion; the line under the companion rows.

### M8. Order rules without a check in code; no way back after a code fix
- Severity: major.
- Where: plan l.15 to l.18, l.432 to l.434; addendum l.56, l.83, section 7.
- Problem: "runs once, after E1 to E4" and "no registry key before the record" had no refusal in code for all modules; any bug fix after filing would close the hash gate for good.
- Evidence: `scripts/analysis/extension.py` writes `results/extension/summary.json` and refuses a second run without `--rerun`; no "amend" in either file.
- Fix applied in both files, with two additions. As proposed: refusal without `summary.json`, refusal of a second run without `--rerun REASON`, the gate before every key-writing command (also in `size_extension`, `decoy_balance`, `registered_completion`), the amendments file `configs/addendum7_amendments.yaml`, synthetic frames with the schema of the real tables. Added by this agent: (1) `filing7.py` changed after version 2 was written and now has `require_hashes(root, listed, need)`; the gate is described as wrapping `require_filed` and `require_hashes`. (2) One sentence that the finding did not ask for: an amendment repairs code and cannot change an estimand, an item set, an interval rule, a printed field or a fixed sentence. The author may strike it (open question 21 of the plan).

### M9. S5 leaves code and sentences open
- Severity: major.
- Where: plan l.166 to l.190, l.193, l.199; addendum 2.3, 4.5, l.642.
- Problem: (a) config block and arguments of `paired_diff_ci`; (b) clusters on which pairs; (c) source of the strict and decoy flags; (d) three open sentence cases; (e) rows 4 to 7 of the supplementary table undefined; (f) rows 8 and 9 need the model list; (g) two driver names; (h) label of C_u on the main frame left to the author.
- Evidence: `addendum5.py` l.159, l.183 to l.193, l.204 to l.222, l.251, heads of `a54` and `a58`; block `a57` of `configs/addendum5.yaml` (all read again).
- Fix applied in both files: (a) to (d) as proposed, with `cl` built on all analysed pairs `an`; (e) rows 4 to 7 defined, not dropped (choice): cell, grouping answer, and for row 7 the atom field `value_kind` without an interval; (f) the model list; (g) one driver, `scripts/analysis/blindspot.py`; (h) "C_u on the main frame is post hoc; the registered A5.7 value is the one on the frozen frame", and the author's bracket in addendum 4.5 is removed. The author confirms (h) in open question 13 of the plan.

### M10. Six rows of S7 keep an open quantity; four declared rows have no text
- Severity: major.
- Where: rows A-16, A-19, A-20, B-10, B-13, B-24, C-2, C-3, C-6, C-9 in both files.
- Problem: no metric of agreement (A-19); no source and rule for the last AI verdict (A-20); form F1 prints a P that `cluster_interval` alone does not give as H1 takes it (B-10, B-13); B-24 prints "Δ by the rule" against the general rule; no fields for the "if found" branch of A-16; no A8.2 text for the declared C rows.
- Evidence: `confirmatory.py` l.243 and l.363 to l.369; registration l.1310 and l.1287; `scripts/build_supplement.py` l.633 to l.642 (read: `review/qc/decoy2_final.csv`, then `review/qc/decoy_final.csv`, then `review/adjudication/conflicts_final.csv`).
- Fix applied in both files, row by row, as proposed. A-20 names the three files and columns in the order the script uses. B-24: the choice the finding asked for is made as "the quantities of l.1310, and H1 to H4 as the rule for B rows decides (F1 to F3)"; the author may restrict it before the S7 plan record (open question 20). A-19: "the code check passes" needed a definition, which the finding did not give; it is `span_on_page` and `values_parsed` true and `foreign_found` equal to `foreign_records` (fields of `independent_check.check_atoms`). No status changes; the C rows stay "declared".

### M11. One X for two generator columns; no line for the main-study ambiguous row
- Severity: minor.
- Where: plan l.42, l.80; addendum l.111, l.252, l.280.
- Problem: the sentence on random answers has one X, the table two; the main-study row inherits the sentence without a line; the sentence does not say which random answers.
- Evidence: expected strict Δ of the ambiguous part under N1: −0.0432 raw, −0.0471 with nine models (recomputed).
- Fix applied in both files: X is the count with the family generator; the sentence names the rate 0.05 per value; a line "ambiguous part, three main models" (cells 27 and 28) gives the main-study row its own X. This adds two null cells to the size simulation, as the finding proposes.

### M12. The label is missing from fixed sentences of S3, S4 and S6; the S6 carrier rule
- Severity: minor.
- Where: plan l.11, l.120, l.121, l.151, l.211; addendum 4.2 to 4.4.
- Problem: sentences that go into running text do not carry "exploratory, post hoc"; "names the citation check as the carrier" has no fixed text and is not supported when the result is undetermined.
- Evidence: plan l.211.
- Fix applied in both files: the rule in section 0 of the plan and 4.0 of the addendum (running text ends "(exploratory, post hoc)" or the longer tag of its section; tables carry the label in the caption); the carrier rule replaced by the two fixed clauses and "No other statement about the citation check is made."

### M13. Smaller statements that differ or would be inexact on deposit
- Severity: minor.
- Where: plan l.163, l.409, l.138, l.419; addendum l.32, l.46, l.148, l.318, l.552.
- Problem: (a) "co-primary"; (b) s_f a share in one file and a number in the other; (c) "plan first" worded so that S3 a would break it; (d) item 5 of addendum 1.1 omits the sweep agents and the verification; (e) the wording file still says code had read "prompt hashes".
- Evidence: wording file l.35 (read); plan l.275.
- Fix applied for (a) to (d) in both files; item 5 of addendum 1.1 also says what this agent ran. Part (e) not applied: `manuscript/jamia/interpretation_rules_addendum6.md` and `docs/DECISIONS.md` are not files this agent may edit. The bracket of addendum 6.1 now says that the author corrects both texts before the SHA-256 of the wording file is taken, or keeps the note; open question 12 of the plan says the same.

### M14. Nothing says the intervals are not adjusted for their number
- Severity: minor.
- Where: addendum 2.0; plan l.400.
- Problem: eight rows with a sentence and seven companion intervals use 95% intervals and the verb "was above zero".
- Evidence: no statement on multiplicity in either file.
- Fix applied in both files: the proposed line, and its place under Tables A6.18, A6.19 and A6.22.

### M15. Small gaps that change code or output
- Severity: minor.
- Where: plan l.27 to l.31, l.68 to l.74, l.84 to l.88, l.102, l.425 to l.432, l.145.
- Problem: (a) `exclude_self`; (b) rounded or exact boundaries; (c) no file names for two hashed outputs; (d) no command for the main-frame assertion; (e) place of `atoms` against the S7 plan record; (f) no layout for the further rows of S4; (g) independent strict draw not printed as a limit; (h) no rule if a boundary test fails.
- Evidence: recomputed: 81 ambiguous with `exclude_self=False`, 53 with `True`.
- Fix applied in both files: (a) to (e), (g), (h) as proposed; file names `results/tables/size_extension.csv` and `data/interim/addendum7/companion_sets_v1.csv`, both added to section 7 of the addendum. (f) The rows are kept with a fixed layout (choice): part b of Table A6.21, counts of the 242 items in two columns, three blocks (`results_main.decoy_origin`; `atom_flags.roundness_ok`; `atom_flags.answer_side` applied to the decoy value), no cross table, no Δ.

## Findings of the factual verifier

### F1. Line numbers of the short version are those of the committed file, not of the file on disk
- Severity: major.
- Where: addendum l.304, l.314, l.376, l.425, l.439, l.453, l.457, l.461, l.465, l.470, l.472, l.495, l.506, l.507; plan l.122, l.151, l.453 and the same rows.
- Problem: `manuscript/jamia/main.md` was being shortened on 24 December (not committed). The cited numbers match commit 01218da; one passage was gone and "This is a worst case" had become a clause.
- Evidence checked against the primary file: the working copy is not stable. The verifier read 261 lines. This agent saw 260 lines, then 268 at 03:10 and again a new modification time at 03:24. At 03:33 `qc.pairs_p` stood at l.114 (verifier: 111), the clause ", a worst case" at l.139 (136), "in Vietnamese alone … abstentions counted as errors" at l.192 (181; at 03:10 it was not found at all), "a comparable undocumented one" at l.224 (217), and `{{posctl.pi_cued}}` at l.179 (verifier: nowhere).
- Fix applied with a change. The proposed replacement numbers and the proposed text for row 4-16 were not written in: they were already wrong when this agent applied the findings, and would be wrong again. Instead, both files now say that line numbers of the long version, the appendices and the short version are those of commit 01218da (the verifier confirmed that they match it), that the short version was being cut and changed during the revision, and that every "Found" cell citing the short version is checked against the committed short version before the S7 plan record; a row whose only report was cut becomes "silent gap" without a change of remedy, fields, table or sentence form. Passages are named by content. The deletion of "This is a worst case" covers both forms. Open question 4 of the plan (word count) is restated without a count of the working copy. Row 4-16 is unchanged, because the key it cites is in the working copy again. Open for the author: the re-check when the short version is committed.

### F2. Rows B-1 and B-34 are not fully reported
- Severity: major.
- Where: addendum l.439, l.472 and the count table; same rows in the plan.
- Problem: H3 under B.1 and B.26 is printed only as a range over models; row B-29 treats the same case as "partly reported".
- Evidence checked: `results/numbers.json` has only `h3.b1_range` and `h3.b26_range`; `results/main_dr9/results.json` holds `b1.h3.per_model` and `b26.h3.per_model` (three models, ten fields each); Appendix 6 l.119, l.120, l.122.
- Fix applied in both files: both rows "partly reported" with the export remedy, field "H3 per model", Table A6.24, form F2. Counts: section 5.2 is 4, 9, 16, 4, 1; total 26, 35, 22, 8, 2. Short-version lines stay l.159 and l.160 (commit 01218da; see F1).

### F3. 10 January 2027 was given as a deadline for grading
- Severity: major.
- Where: addendum l.53; plan l.419.
- Problem: Addendum 6 sets no grading deadline. The date is the day after which incomplete models are left out of the confirmatory analysis.
- Evidence checked: Addendum 6 l.101; `configs/extension.yaml`, `run_deadline: "2027-01-10"`.
- Fix applied in both files with the proposed sentence. The plan adds: "Addendum 6 sets no date by which the extension must be graded."

### F4. An existing, ungated script would grade the extension answers if run
- Severity: major.
- Where: addendum 1.2 (l.38, l.42) and 1.3 (l.56 to l.69).
- Problem: `scripts/analysis/grader_identity.py` in its default mode takes every file under `data/runs/*/raw/` that is not a main-study output, now including the four extension files, and grades each answer. A run before filing would make the statement of section 1.2 false.
- Evidence checked: the script l.73 to l.79 skips only the folder `cue` (still so at 03:33; file last changed 02:56 by another process); its two result files are dated 27 November and 15 December 2026. No record of a later run was found; the absence of a record is not proof.
- Fix applied in part. In the two files: the bracket for the author's confirmation in addendum 1.2; a paragraph "Other scripts" in addendum 1.3 and a rule in section 0 of the plan; open question 17. Not applied: the edit of the script itself (add `extension` to the skipped folders). The script is not one of the files this agent may write, and another process is changing it. Its owner does this before filing; the addendum has a bracket in which the author confirms it.

### F5. The definition of the partition in words does not give 161 and 81
- Severity: minor.
- Where: addendum l.93, l.107; plan l.27, l.38.
- Problem: "any of its recorded foreign values" read literally gives 183 ambiguous items; the counts hold for the k_i conflicting values.
- Evidence checked: `atom_rules.foreign_matches_moh_elsewhere` iterates `atom_flags.conflicting_items`; recount 161 and 81.
- Fix applied in both files: definition and fixed sentence say "conflicting foreign values".

### F6. 0.055 should be 0.0545
- Severity: minor.
- Where: addendum l.101, l.219, table row; plan l.35, l.78.
- Problem: three decimals printed by code would give 0.054, not the pre-printed 0.055.
- Evidence: 0.05 × 1.09 = 0.0545.
- Fix applied in both files: the implied effects are printed to four decimals everywhere (0.0237, 0.0545, 0.0233, 0.0246, 0.0500), with the reason stated.

### F7. Addendum 6 has two planning values for E1
- Severity: minor.
- Where: addendum l.219; plan l.78.
- Problem: "the planning value" implied one.
- Evidence checked: Addendum 6 l.84 (0.06 and 0.07).
- Fix applied in both files: "the lower of the two planning values (0.06 and 0.07)". No cell at 0.07 was added; the verifier leaves that to the author.

### F8. `data/runs/backup_D104/` holds three files
- Severity: minor.
- Where: addendum l.42; plan l.408.
- Problem: the text said two.
- Evidence checked by a folder listing, names only: `medgemma_4b.jsonl`, `qwen35_4b.jsonl`, `q8.jsonl`.
- Fix applied in both files with the proposed wording.

### F9. Nothing on the two files of the commercial arm
- Severity: minor.
- Where: addendum 1.2 (l.38).
- Problem: the statement does not say how the two files under `data/runs/extension/claude/raw/` were obtained and what read them.
- Evidence checked by listing: two files dated 16 December; `scripts/analysis/extension_claude.py` has the commands build, send and results; no `ext.*` key and no `results/extension/` folder.
- Fix applied: the proposed bracket in addendum 1.2 and in the plan; open question 19. The author states what else read the files.

### F10. Item 1 of "what was known" omits the post hoc results by model
- Severity: minor.
- Where: addendum 1.1, item 1 (l.28).
- Evidence checked: Addendum 6 l.14 to l.16.
- Fix applied in the addendum with the proposed clause. The plan has no such list.

### F11. `atom_flags.py` is not under `src/vnsoc/analysis/`
- Severity: minor.
- Where: addendum l.684; plan l.20.
- Evidence checked: the module is `src/vnsoc/match/atom_flags.py`.
- Fix applied in both files; the plan also names `src/vnsoc/qgen/mcq.py` as an exception to its naming rule.

### F12. `cluster_key` is a function of `confirmatory`
- Severity: minor.
- Where: addendum l.155, l.157; plan l.170.
- Evidence checked: `confirmatory.py` l.111.
- Fix applied in both files: `confirmatory.cluster_key`, added to the function list; the argument is `an`, all analysed pairs (see M9 b), not `pairs`.

### F13. Addendum 5 does not hold the three verbs
- Severity: minor.
- Where: addendum l.84, l.265; plan l.12.
- Evidence checked: Addendum 5 l.10 has "without P values"; "above zero", "distinguishable" and "below zero" have no hit in it.
- Fix applied in both files: "Reporting follows Addendum 5 (95% interval, no P value)"; this addendum, or this plan, fixes the verbs.

### F14. The phrase to be replaced occurs nowhere
- Severity: minor.
- Where: addendum l.331, l.612; plan l.151.
- Problem: "an undocumented value" is in none of the three sources; the replacement is already the definition in use.
- Evidence checked at commit 01218da: short l.22 and l.224, long l.407, Appendix 1 l.35; the definition at long l.69 and short l.58.
- Fix applied with a change: the four actual wordings are quoted as proposed, with the line numbers of commit 01218da (short l.224 and l.58) and not the working-copy numbers the verifier gave (l.217, l.56), for the reason of F1.

### F15. Two deviations are already reported in Appendix 8
- Severity: minor.
- Where: addendum l.619.
- Evidence checked: Appendix 8, section 3, l.38 and l.39.
- Fix applied in the addendum with the proposed sentence.

### F16. Row A-19: one of the three pilot keys is printed
- Severity: minor.
- Where: row A-19 in both files.
- Evidence checked: Appendix 7 l.16 prints `pilot.indep_n`.
- Fix applied in both files (see also "One more correction" below).

### F17. Row A-16 promises more than is stored
- Severity: minor.
- Where: row A-16 in both files.
- Evidence checked: `label_audit.grader_checks` has `l1_by_model` with one model (sailor2_8b, 0.0); `grader.label1_precision_min` and `_max` are 0.000.
- Fix applied in both files. The printed cell says "and its n where the stored audit tables give it": this agent did not check that the n is stored in that block.

### F18. Row A-17: matching sensitivity is reported; the place was missing
- Severity: minor.
- Where: row A-17 in both files.
- Evidence checked: long l.143; Appendix 3 l.58.
- Fix applied in both files with the proposed cell.

### F19. Where Addendum 6 lies
- Severity: minor.
- Where: addendum header, l.14.
- Evidence checked: `prereg/addenda/addendum_6_filed.json` (url on the OSF project s9exr, filed 2026-12-16T08:09:13+00:00); `state/progress.json`, HG4.19 "pending".
- Fix applied in the addendum with the proposed line and bracket; open question 18 of the plan. This agent did not open the OSF address.

## One more correction, raised by neither verifier

Row A-19 said that the pilot keys give "agreement with pass A and pass B". `independent_check.py` l.60 to l.63 computes `agree_a` and `agree_b` as agreement with the AI audit on its criterion (a), span on the stated page, and on its criterion (b), MoH values parsed back. The row now says so in both files, and keeps "pass A and pass B" only for the new computation on the frozen atoms.

## Consistency of the two files after the edits (checked by script)

- 93 rows of S7 in each file, the same identifiers; identical text except four cross-reference cells.
- Status counts as in the summary, in the rows and in the count table of the addendum and the count line of the plan.
- No remaining "0.055", "co-primary", "graded once, by 10 January", second driver name, or promise of a simulated width or chance.
- The size table has the same 30 cells in both files.
- `filing7.py` changed again at 03:20 during this work; `require_filed` and `require_hashes(root, listed, need)` still have the signatures the text names.

## Choices made by this agent where a finding left two ways open

They are listed as open question 21 of the plan, and the author may change each before the plan records: power cells with the family generator only; part b of Table A6.21 kept with a fixed layout; rows 4 to 7 of the S5 supplementary table kept with definitions; the definition of "the code check passes" in row A-19; the extra sentence of the amendments rule; short-version line numbers kept as those of commit 01218da; row B-24 with H1 to H4 by the general rule.

## Left for the author or for the owner of another file

1. F4: the owner of `scripts/analysis/grader_identity.py` adds `extension` to the skipped folders; the author confirms that the script was not run after 16 December 2026.
2. M13 (e): the "prompt hashes" comment in `manuscript/jamia/interpretation_rules_addendum6.md` l.35 and in D108 is corrected before the hash of the wording file is taken.
3. F1: the "Found" cells that cite the short version are re-checked against the committed short version before the S7 plan record.
4. F9 and F19: what else read the two files of the commercial arm; whether the OSF project of Addendum 6 is public on the filing day (and gate HG4.19).
5. M10: whether row B-24 re-runs H1 to H4 or only the quantities of l.1310.
6. M9: confirmation that C_u on the main frame is labelled post hoc.
7. F7: whether a power cell at 0.07 is wanted. None was added.
8. Not raised by a finding, seen while checking F1: the short version has three other phrases "in the worst case" in its Discussion (l.222, l.230 and l.242 of the working copy at 03:33; l.222 and l.230 at commit 01218da). The rule of S3 deletes only the statement beside the registered bound. Whether these phrases stay once the conflict-pair bound is printed is for the author.
