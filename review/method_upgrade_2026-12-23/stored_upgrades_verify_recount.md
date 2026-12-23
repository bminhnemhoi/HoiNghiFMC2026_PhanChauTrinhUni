This report was written by an AI auditor (Claude, an AI language model). No person wrote, checked or approved any part of it.

# Independent recount of `stored_upgrades_spec.md`: S7 gap table, facts used, extension outputs

Date: 24 December 2026. Working tree of branch `t8/gpu-cue-session` at commit 01218da (the work began on `t7/long-version-review`; the spec is dated 23 December 21:43 and has 234 lines; the methods review has 128 lines).
Subject: `review/method_upgrade_2026-12-23/stored_upgrades_spec.md`. The statistical review in `stored_upgrades_verify_methods.md` is not repeated; section 4 says which of its recounts I confirm.

## 0. Method and limits

- Read-only. This file is the only file I wrote in the repository. Nothing was committed or pushed. No outside service was used. No model was run.
- My scripts are outside the repository: `C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\recount\` (`facts1.py`, `facts2.py`, `facts3.py`, `wordcount.py`, `usage.py`, output `partition_recount.csv`). They read `data/frozen/` through `build_frame.load_frozen()` (hash check passed), `data/processed/analysis_main_dr9/frame.parquet`, `data/interim/errata_atoms_v2.csv`, `review/qc/`, `review/adjudication/`, and call the registered functions unchanged.
- I did not open any `.jsonl` file under `data/runs/extension/` (neither `raw/` nor `claude/raw/`) or under `data/runs/backup_D104/`. I listed file names and read the two `.resend.json` files (ids, counts and hashes; no answer text).
- I did not compute Δ by part (clean, ambiguous), Δ in the doubt strata, or the risk ratio without the citation check. These are the results of S1, S3 and S6, which the methods review (Finding 5) says must not be produced before Addendum 7 is deposited. Only set sizes and the registered H1, strict Δ, B.10 and H4 values were recomputed.
- "Not found" below means: not in `manuscript/main.md`, `manuscript/jamia/main.md`, Appendices 1 to 8 (markdown sources), the `results/tables/a6_*.md` tables, or the keys of `results/numbers.json` (1,997 keys). The spreadsheet supplements and the figure files were not opened (section 5).
- `prereg/osf_preregistration.md` is byte-identical to `prereg/submitted/osf_preregistration.md`, and `prereg/submitted/SHA256SUMS` matches its three files.

## 1. Part 1: the S7 table

### 1.1 Result

The spec's S7 table has 25 rows.

- **20 rows confirmed** as written: A.1 breakdown, A.2 edge position, A.2 dual token, B.3, B.4, B.7 index target, B.7 single-valued, B.8, B.9, B.10 (H2, H3), B.12, B.15 (with one inexact cell, see below), B.16, B.18, B.19, B.20 (H3), B.21 exclusion, B.21 reclassified, B.23, B.24.
- **5 rows need a change**: B.13, B.17, B.25, "B.2, B.5", and the "already reported" row. Three of them would be untrue if printed as "not reported anywhere" (B.13, B.17, the H4 half of B.25). Two understate what is owed (B.5; and, inside the "already reported" row, the unscaled Δ of B.7 and the stubbornness half of B.22).
- **No row claims a report that does not exist**, except those two sub-items of the "already reported" row.
- **19 registered items are not handled by the table** (10 in the registration, 9 in Addendum 4): 15 are absent from it, and 4 are sub-items of rows that it marks as reported, not performed or stored (numbers 6 to 9 in 1.3). Two more in Addendum 5 could not be settled. All are listed in 1.3.

### 1.2 Row by row

| Spec row | Registered sentence (file `prereg/osf_preregistration.md`) | What I found | Verdict |
|---|---|---|---|
| A.1 by `conflict_kind`, acuity, `foreign_direction`, `moh_older_than_counterpart` | l.1278: "Every main rate is also reported by `conflict_kind` ("MoH differs" versus "MoH silent"), by acuity, by `foreign_direction`, and by `moh_older_than_counterpart`." | The four columns are in the frame. On the 242 H1 items: conflict_kind 163/79; acuity 19/223; direction 63/74 and 105 undefined; moh_older 105/120 and 17 undefined. No stored block, no key, no text; `conflict_kind` is used by no analysis module. | Confirmed: silent gap |
| A.2 edge position | l.1279: "Δ_MCQ by edge-position stratum of the options' numeric order (`option_rank`, Section 6.5;)" | `qgen.mcq.option_rank` exists (l.338). No `option_rank` field in the frozen questions or in the frame. No result. | Confirmed: silent gap |
| A.2 dual token | l.1279: "Δ_MCQ without atoms where one option carries both a superseded and a foreign token" | 3 items (A-1154_2024-338, A-2760_2023-p001-477, A-2760_2023-p071-032); none is in the 242 (920 multiple-choice questions, 230 items, 209 H1 items with one). No text. | Confirmed: gap; the analysis removes nothing |
| B.3 | l.1291: "exclude atoms with `moh_older_than_counterpart` instead, labelled as a surrogate" | No driver, no stored block, no text. 105 flagged, 17 undefined on the 242. | Confirmed: silent gap |
| B.4 | l.1292: "Drop each system ... in turn, recompute conflict status ... regrade, and re-estimate H1." | No driver, no stored block, no text. Items per system on the 242: US 72, EU_UK 55, WHO_global 145, OTHER 36, WHO_WPRO 4. | Confirmed: silent gap |
| B.7 index target | l.1297 | No driver, no stored block, no text. | Confirmed: silent gap |
| B.7 single-valued decoy | l.1298: "A symmetric decoy count: single-valued decoy answers only." | No driver, no stored block, no text. | Confirmed: silent gap |
| B.8 | l.1300: "A family-weighted Δ, the mean of family-level Δ" | No driver, no stored block, no text. | Confirmed: silent gap |
| B.9 | l.1301 | Columns in frame (H1 rows: answer line 636 of 726; `unit_assumed` 22). No result. | Confirmed: silent gap |
| B.10 (H2, H3) | l.1302: "Clustering by guideline instead of conflict family for H1–H3." | H3 stored (`main.h3_guideline_clusters`, 25 clusters), no key, no text. H2: absent; `h2_mcnemar_clustered` (confirmatory.py l.493) has no cluster argument. | Confirmed: partly reported (H1 only) |
| B.12 | l.1304 | 0 of 5,038 questions have `translation_hand_edited`. The count 0 is already printed (`questions.n_translation_edited`, main.md l.264); the consequence for B.12 is not stated. | Confirmed: declare not run |
| B.13 | l.1305: "Exclude atoms affected by DR7, if any." | Appendix 3 §1.3, l.20 already states: "No MoH document issued in between replaced, repealed or amended an included document, so DR7 flagged no atom." Also DECISIONS D70. The code B.13 is not named anywhere. | **Change**: the fact is already declared in the paper; only the sentence that B.13 is therefore empty is missing. Do not print "silent gap". |
| B.15 | l.1307: "The components of the registered interval rule for H1 and H4 (BCa, expanded BCa, jackknife-t, wild bootstrap) reported separately." | H1: `main.h1.variants` holds BCa, expanded BCa and jackknife-t, and `main.h1.wild_cluster` the wild bootstrap. H4: `main.h4.variants` holds three components; **no wild-bootstrap result is stored for H4** (`wild_cluster` is absent). No key, no text. | Confirmed as a gap. The cell "components stored" is inexact: the H4 wild bootstrap must be computed or declared. |
| B.16 | l.1308 | No driver; `confirmatory.prepare` drops these items (l.150). 12 such items in the run set, 3 in the RQ3 unit set. No text. | Confirmed: silent gap |
| B.17 | l.1309: "H4 on Vietnamese served answers only" | Stored (`main.h4_vi_only`: 2.91, 1.69 to 5.03, 3,611 answers), no key. **The short version already states the result in words**: `manuscript/jamia/main.md` l.180, "The interval reached below two on the reference-labeled answers alone (...), in Vietnamese alone, and when abstentions counted as errors." Nothing in the long version or Appendix 6. | **Change**: partly reported (short version, in words, no number, no key). The stored values agree with the clause. |
| B.18 | l.1310 | `strict_tolerance` exists (atom_flags.py l.237); no driver calls it; no result. | Confirmed: silent gap |
| B.19 | l.1311 | Stored (`main.h2_clean_pairs`: 108 pairs, 40 clusters), no key, no text. | Confirmed |
| B.20 (H3) | l.1312 | Stored (`b20.h3`: t* 0 against 168.8). Key `b20.false_h3` exists and is used in no manuscript source. | Confirmed |
| B.21 exclusion (H2, H3) | l.1313: "H1–H3 without atoms with `moh_neighbour_overlap` (N1 for H1), reported in the main results table next to H1–H3" | Only N1 for H1 (`h1.n1_delta`, main.md l.294; interval in Appendix 6 l.86). Flagged items: 65 of 242 (H1), 16 of 49 (H2), 219 of 584 (H3). | Confirmed |
| B.21 reclassified | l.1313 | `status_with_neighbours` (atom_flags.py l.230) is called by no analysis module. No result. | Confirmed: silent gap |
| B.23 | l.1315 | No driver. 2 items affected (A-162_2024-p037-131 and -231; both in the 242; k goes from 2 to 3; status unchanged). | Confirmed: silent gap |
| B.24 | l.1316 | Column in frame. On the H1 rows no extraction stayed empty (718 none, 8 used, 0 empty), so H1 is unchanged; 162 empty among all greedy answers of the three models. No result. | Confirmed: silent gap |
| B.25 | l.1317: "loss W with the crude pooled RR (H4), and loss W over all served answers (RQ3)" | H4: stored (`main.h4_crude_W` 1.87, 1.36 to 2.57; `main.h4_mh_W` 1.75, 1.25 to 2.45; 7,710 answers), no key; **stated in words in the short version l.180** ("when abstentions counted as errors"). The long version prints only `h4.rr_crude` (main.md l.343), which is the crude ratio with the registered loss, not loss W. RQ3 with loss W: not stored, not reported; `certified_rq3` takes a `loss` argument (confirmatory.py l.916). | **Change**: H4 half is partly reported (short version, in words); RQ3 half confirmed as a silent gap. |
| B.2, B.5 | l.1290: "Only clinician-confirmed atoms. Not performed, because no clinician takes part (DR12); this is stated." l.1293: "No clinician takes part, so rates are reported unweighted, by the acuity assigned at the AI-audited context check and by the code-computed direction." | B.2: a general statement already exists (Appendix 8, Table A8.1, l.53, row C3: "No clinician-only sensitivity analyses"); the code B.2 is not named. B.5: the second half is a commitment to report rates by acuity and by direction. Not found anywhere. | **Change**: B.2 is already declared in general terms. **B.5 is owed, not "not performed"**; it is the same computation as the A.1 row. |
| "Already reported": B.1, B.6, B.7 unscaled, B.10 (H1), B.11, B.14, B.20 (H1), B.22, B.26 | l.1289 to l.1321 | B.6 (Table A6.17), B.10 H1 (Table 4), B.11 (Appendix 6 l.86; all 242 decoys are rated plausible, so B.11 equals H1), B.14 (main.md l.274), B.20 H1, B.26 (Table A6.1): reported. B.1: reported for H1 and H3, as its own sentence asks. **B.7 unscaled**: only the unweighted π_d is printed (`h1.pi_d_unweighted`, main.md l.290); the unscaled Δ is stored (`main.h1_unscaled_decoy`: 0.128, 0.079 to 0.177) and not printed. **B.22**: l.1314 registers "H3 and the stubbornness rate without atoms whose oracle passage is flagged"; H3 is reported (Appendix 6 l.98), the stubbornness rate without those items is not found. | **Change**: 7 of 9 codes confirmed; B.7 unscaled and B.22 are partly reported. |

General point on the last row: l.1287 says each sensitivity analysis "re-runs H1–H4 where applicable". The stored blocks `b1`, `b11`, `b26` hold H1 (and H3) only. Read strictly, B.1 for H2 and H4 is also owed (2 pilot items in the H2 set: `h2.no_pilot_atoms` 47 of 49).

### 1.3 Registered items that the S7 table does not list

Class: P = partly reported (the missing part is named); S = silent (no result and no declaration found).

| # | Registered sentence (file and line) | What exists | Class |
|---|---|---|---|
| 1 | Registration l.1278 (A.1): "π_f, π_d, Δ and E per model." | Δ per model only (Appendix 6, Table A6.16, keys `h1m.*`). Per-model π_f, π_d and E are stored (`main.h1_per_model`), no key, no text. | P |
| 2 | l.1281 (A.4): "Stubbornness rate on the union of conflict and version-drift atoms, per model and language." | One pooled Vietnamese rate (`rq2.stubborn_pct`, `rq2.stubborn_ci`, main.md l.325). `results_main.stubbornness` (l.465) selects Vietnamese and pools the models. No per-model value, no English value. | P |
| 3 | l.1283 (A.6): validation "per stratum and per language"; extractor accuracy "overall and per language"; "`needs_llm` rate per model and language"; "label-1 precision per language × condition". | Overall accuracy and the conflict stratum (`gv.*`, `gvs.conflict_*`); extractor error overall (`grader.extractor_err_pct`); only the highest `needs_llm` rate (`grader.needs_llm_max_pct`); label-1 precision as a range. Answer-line compliance and truncation per cell are reported (Table A6.14). | P |
| 4 | l.1284 (A.7): "agreement between the two AI audit passes (κ) and with the code-only cross-check"; "decoy plausibility rate". | κ between passes reported (`qcab.*`). The cross-check is described (Appendix 5 l.42) with no agreement figure. Plausibility is described (Appendix 3 l.72) with no rate. Counts per decoy rule are reported. | P |
| 5 | l.1285 (A.8): "the English-language RQ3 results". | English appears in the comparator table (Table A6.6, model–language pairs). The English certified bounds are stored (`main.rq3.<model>.en`), no key, no text. | P |
| 6 | l.1314 (B.22): "... and the stubbornness rate without atoms whose oracle passage is flagged". | Not found (see the last row of 1.2). | S |
| 7 | l.1296 (B.7): "The protocol's literal unscaled π_d (every k_i = 1)." | Unscaled Δ stored, not printed (see 1.2). | P |
| 8 | l.1293 (B.5): rates "by the acuity ... and by the code-computed direction". | Not found (see 1.2). | S |
| 9 | l.1307 (B.15), H4 part. | Wild bootstrap for H4 not stored (see 1.2). | S |
| 10 | l.1287 with l.1289 (B.1 for H2 and H4; strict reading). | Not stored, not declared. | S |
| 11 | Addendum 4 l.169 (§10.1): "H1–H3 restricted to conflict atoms whose conflicting foreign record has `population_match = full`, reported in the main results table next to the main estimate (not only in the supplement), together with the AI-audited share of partial pairs that compare a different clinical concept"; l.194: "This share is reported with sensitivity analysis 10.1". | H1 reported (Table A6.1; short version table l.158). In the long version the row is in the supplement only. H2 and H3: stored (`fullpop.h2`, `fullpop.h3`), no key, no text. The share (8 of 60 sampled pairs; I recounted it from `review/qc/partial_pairs/final.csv`) is in no manuscript source, although Appendix 6 l.24 repeats the promise. | P |
| 12 | Addendum 4 l.170 (§10.2): "H1–H3 on the atoms that remain in conflict. Two variants". | H1, variant (a), reported (`h1.current_delta`). Variant (b) for H1 (`current_b.h1`) and H2, H3 for both variants: stored, no key, no text. | P |
| 13 | Addendum 4 l.172 (§10.4): corrected statuses and exclusion for "every conflict-based set (H1–H3, the attributable share)". | H1, attributable share and the multiple-choice replication reported for both. H2 and H3: stored (`errata_corrected`, `errata_excluded`), no key, no text. | P |
| 14 | Addendum 4 l.173 (§10.5): "H1–H3 without the conflict atoms ..." (exploratory). | H1 as a point without interval (`h1.nolowstakes_delta`; the interval is stored). H2, H3: stored, no key, no text. | P |
| 15 | Addendum 4 l.214 (§13): "B.20 is also reported on the conflict sets after the errata correction of analysis 10.4"; "The independence version ... is reported beside it." | No tipping point on the errata-corrected sets is stored or reported. Key `b20.u_union_indep` exists and is used in no manuscript source. | S |
| 16 | Addendum 4 l.133, l.135, l.129 (§7): "PPV and sensitivity of label 4 and of the decoy flag, per model and pooled"; "Corrected π_f, π_d and Δ (H1, pooled and per model)"; "grader errors are tabulated by A2 signal group"; Claude stratum "Reported separately and descriptively"; "the realised size per stratum is reported". | Reported: PPV of label 4 on the H1 set (pooled, range by model), PPV and sensitivity of the decoy flag (pooled), corrected Δ, corrected H3 and H4, tipping points (Appendix 5 l.60, Appendix 6 l.100 to l.102). Not found: sensitivity of label 4 (stored in `label_audit.ppv`), per-model values for the decoy flag, corrected π_f and π_d, per-model corrected Δ, the table by signal group, the Claude stratum (stored in `label_audit.claude`), sizes per stratum. | P |
| 17 | Addendum 4 l.161 (§9): "a weighted RR_MH (guideline-clustered bootstrap, B = 10,000) and the RQ3 pool risk with and without weights". | Weighted ratio printed as a point (`h4.rr_weighted`, Appendix 6 l.100); its interval is stored, not printed. Weighted pool risk stored (`weighted.rq3`), no key, no text. | P |
| 18 | Addendum 4 l.265, l.270, l.272 (§17.1): secondary families, three sensitivity versions, and "Per cell: answers analysed, O, N, E with intervals, p, and O and N divided by all H1 responses, beside π_f, π_d and Δ." | Text prints the pooled primary cell and the pooled strict cell. Per-model, superseded, combined, exact-match and roundness cells exist as keys (`gtfeng.*`: 91 of 100 keys are used in no manuscript source). Figure 2C is said to show the per-model excess. | P |
| 19 | Addendum 4 l.288 to l.294 (§17.2): outcomes "per model and pooled": π_cued, π_f, π_d, the MoH-correct share, Δ under the cue, and the restricted Δ "beside Δ on the other pairs". | Text prints pooled π_cued and the restricted Δ. The other outcomes and the per-model values exist as keys (`posctl.*`: 48 of 54 keys are used in no manuscript source). | P |

Addendum 5, low confidence (the tables print numbers directly, so key use proves nothing): the primary contrasts, the per-model values, the English and A2 versions and the state tables are reported (Appendix 6 l.108, Tables A6.8 to A6.10). I did not find the "positive-control × A1 × A3-state table" of A5.2 (l.18) or the "pairs where both are label 3" of A5.8 (l.42).

### 1.4 Registered items checked and found reported or declared

A.1 labels by model, language and condition (Figures 2A and 3; figures not opened), foreign matches by system and source version (Table A6.4), awareness rate; A.2 replication; A.3 (main.md l.323 to l.327, Table 5, Figure 3; A4 declared not run under DR6); A.5 (count in Appendix 3 l.82, list in Table A3.13; the spreadsheet was not opened); A.8 comparators (Table A6.6), cross-tabulation (Table A6.7), self-abstention (main.md l.345); B.6, B.10 (H1), B.11, B.14, B.20 (H1), B.26 with C.8; S1, S2, S3, N1; missing-data bounds declared not applicable (Appendix 6 l.112); Addendum 4 §8 (k = 1 subset and B.10 in Table 4), §10.3, §10.6 (fallback not used; H4 without Vistral), §10.7, §10.8 (corrected H1, H3, H4), §10.9; Addendum 5 primary contrasts; C.1, C.4, C.5; C.2, C.3 and C.6 declared not run. C.7 (optional local model, "if run") was not run and is conditional.

## 2. Part 2: facts the spec uses

"Own" means my own short code on the frozen files and the frame; "function" means the registered function called unchanged.

| Fact | Claimed | My value | Same? | How obtained |
|---|---|---|---|---|
| H1 set | 242 items, 191 families, 23 guidelines | 242, 191, 23 | Same | `fz.meta` (`in_h1`) and the frame; same item set in both |
| Strict partition | clean 161 (129 families, 20 guidelines); ambiguous 81 (69, 20); 7 families in both | Identical | Same | Own loop over `atom_rules.matches_moh_elsewhere` with `moh_value_index` |
| Items flagged on the foreign side / decoy side | 78 / 12 | 78 / 12 (foreign only 69, decoy only 3, both 9) | Same | Same loop |
| Flagged foreign values; k-sum of flagged decoys; unflagged foreign values against weighted decoys | 83; 13; 274 against 344 | 83; 13; 274; 344 (sum of k = 357) | Same | Same loop |
| Handicap factors | −0.289 p, 0, −0.864 p | −0.2893, 0.0000, −0.8642 | Same | Own arithmetic |
| Items with every foreign value flagged; of them decoy kept | 59; 51 | 59; 51 | Same | Own |
| Items with one foreign value; of them flagged | 180; 57 | 180; 57 (120 clean; 141 families; 22 guidelines) | Same | Own |
| N1 expected strict Δ; N2 boundary | −0.0145; 0.0700 | −0.01446 (equal weights); 0.06995 | Same | Own arithmetic. The reviewer's developer-weighted value (−0.0158) was not recomputed. |
| Errata on the 242 | 15 leave, 4 stay; 227 remain; 153 clean, 74 ambiguous | 19 errata items in H1 (of 65 in the file: 58 leaving, 7 staying); 15 leave, 4 stay; 227 (176 families, 23 guidelines); 153 / 74 | Same | `data/interim/errata_atoms_v2.csv`, column `status_if_corrected` |
| Recorded elsewhere, record of another family | foreign 196, decoy 119; split 108 / 88 / 11 / 35 | 196, 119; 108 / 88 / 11 / 35 | Same | Own, with the other-family restriction |
| Recorded elsewhere, with the function the spec names, unchanged | The spec implies 196 | **204**, 119; split 110 / 94 / 9 / 29 | **Different** | `addendum5.matches_other_record` skips only the same item; my implementation was asserted equal to it item by item. The reviewer (Finding 7) is right. |
| Pairing check | conflict pairs 26 of 34 = 0.765 (0.588 to 0.893); all pairs 90 of 100 | 26/34 = 0.765 (0.588 to 0.893); 90/100 = 0.900 (0.824 to 0.951); concordant pairs 64 of 66 | Same | `review/qc/pairs_sample.csv` joined to `pairs_final.csv` on item and record |
| Failed conflict pairs | all 8 fail on `same_question` | 8 of 8 on `same_question`, 0 on `foreign_value` | Same | Same files |
| Of the 34, on the 242; passed | 9; 7 | 9; 7 (29 of the 34 items are still in the frozen file) | Same | Same files and `fz.meta` |
| Two failed pairs on the 242, not in errata v2 | yes | A-1019_2025-111 with record F-resp_infection-183, and A-3610_2015-p001-021 with F-acute_infect_tox-252: both records still attached, status conflict, neither in errata v2 | Same | Frozen items and the errata file |
| `false_conflict_bound(5,100,8,34,242)` against `(5,100,10,100,242)` | 0.412 / 0.525 / 127 against 0.176 / 0.289 / 70 | 0.4117 / 0.5245 / 126.94 against 0.1762 / 0.2891 / 69.95 | Same | Function, and my own beta quantiles |
| Doubt strata | G0 175 (144 families, 21 guidelines); G1 67 (58, 19) | Same, **only if "doubted" means unsure or fail** in either pass. With fail alone: 210 (169, 22) and 32 (29, 12). | Same, with a definition the spec must state | `review/adjudication/` passes A and B; all 242 covered by both; verdict totals A 743/137/162, B 602/226/214 |
| H1 as registered | 0.110 (0.051 to 0.167) | 0.1102 (0.0514 to 0.1665); π_f 0.1860, π_d 0.0758, 726 answers | Same | Own point estimate; `confirmatory.h1_delta` for the interval |
| Strict Δ (whole set) | 0.030 (−0.022 to 0.079) | 0.0303 (−0.0215 to 0.0792); π_f 0.1033, π_d 0.0730; 60 of 135 foreign matches and 2 of 42 decoy matches withdrawn | Same | Own point estimate; `sensitivity_m2` with `h1_delta` |
| B.10 for H1 | 0.110 (0.054 to 0.172) | 0.1102 (0.0545 to 0.1720), 23 clusters | Same | `h1_delta(cluster_by="guideline")` |
| H4 | 3.98 (2.57 to 7.28) | 3.979 (2.574 to 7.283); 6,984 answers; 25 clusters | Same | `build_frame.confirmatory_frame` then `h4_risk_ratio` |
| Tipping point of H1 | 19 against 70 | 19 against 69.95 | Same | `confirmatory.tipping_point_h1` |
| A.1 strata, dual-token items, hand-edited questions, derived values, B.21 counts, indistinguishable items, systems | as in the S7 table | as in section 1.2 | Same | Own counts on frozen files and the frame |
| Short version length | 3,982 of 4,000 words | 3,982 on the stored build of 19 December; 3,981 when I render the current source myself | Same within one word | Own counter on the body between the body markers |
| Line references in the spec (functions and manuscript lines) | l.338, l.502, l.237, l.230, l.54, l.916, l.150; long l.296, l.405, l.407, l.30; short l.144, l.117, l.22, l.224 | All point to the named function or sentence | Same | Read |

Differences, in one list:

1. The function named for the "recorded elsewhere" analysis gives 204, not 196. The spec must either define the other-family variant as the analysis or use 204.
2. The doubt strata of S3 are 175 and 67 only under "unsure or fail". The spec does not say so.
3. The S7 cell "components stored" for B.15 is not true for the wild bootstrap of H4.
4. The methods review says the 34 conflict pairs come from 16 guidelines. I count 13 MoH decisions (by the decision number in the item id; the 29 items still frozen also give 13 distinct `guideline` values), or 20 if the page part of the id is kept. I could not reproduce 16.
5. Spec l.208, "No agent opened them", is not true as written (section 3).

## 3. Part 3: what was read from the extension outputs

Sources: `docs/DECISIONS.md` D104 and D106, `scripts/check_extension_received.py`, `extension/resend_incomplete.py`, `scripts/analysis/cutoff_answers.py`, `src/vnsoc/run/engine.py`, git history (commits 07c366c, 5fc67ea, ceacd94, 40886c6), the file names in the folders, the two `.resend.json` files and the registry.

State on 24 December 2026:

- `data/runs/extension/raw/` holds four models only: gemma3_4b, llama31_8b, medgemma_4b, qwen35_4b (the models run on the project laptop). The seven models run by a collaborator are not on this machine; `docs/HANDOFF.md` l.664 says they are awaited.
- Nothing was graded: `data/processed/analysis_extension/` does not exist, `scripts/analysis/extension.py grade` has left no output, and the registry has no `ext.*` key.

| Program | Run on extension outputs? | What it reads in each stored row |
|---|---|---|
| `extension/run_extension.py` (registered runner) | Yes; it wrote the files | Writes rows. Its `.stats.json` holds counts only (requests, errors, output tokens, answers stopped at the token limit). |
| `scripts/analysis/cutoff_answers.py` | Yes, four files (registry `cutoff.ext_files` 4, `cutoff.ext_n` 3, `cutoff.ext_left` 0) | Decodes the whole row with `json.loads`; uses `request_id`, `error`, whether an answer is present (`engine.is_ok`), and `done_reason`. |
| `extension/resend_incomplete.py` | Yes (D104, 16 December); `.resend.json` exists for medgemma_4b (1 row added) and qwen35_4b (2 rows added), none left cut off | Same fields. It sent the three requests again through the registered runner, appended the new rows, and rewrote the `.sha256` file. It prints ids and counts, never an answer. |
| `scripts/check_extension_received.py` (D106) | **No record that it was run.** Commit 40886c6 only adds the file, and the seven files it checks are absent. | Would read `request_id`, `error`, `done_reason`, `prompt_hash`, and the SHA-256 of the file. |
| Answer parser, grader, any comparison with a reference value | No | — |

Points that matter for wording:

- Every row was decoded as JSON, so the answer string was loaded into memory by code. No program displayed it, compared it, passed it to the answer parser or graded it. "No agent opened them" (spec l.208) is therefore false as written: code run by an AI agent opened the four laptop files.
- The reviewer's proposed sentence says code read "prompt hashes ... for the receipt check". No executed program has read a prompt hash of an output row so far. That clause becomes true only after the receipt check is run.
- What the collaborator did with his seven files is known only from his report as recorded in D106 (he checked `request_id` for duplicates on phi4_14b; "Không ai mở `.jsonl`"). I cannot verify a person's actions. `review/hieu/issue20/` is not on this branch.
- Blinded copies exist outside `data/runs/extension/raw/`: `data/runs/backup_D104/` (medgemma_4b.jsonl and qwen35_4b.jsonl before the re-send) and `data/runs/extension/claude/raw/` (two Claude files of the extension's exploratory arm; no `ext.claude.*` key exists). A rule that forbids reading must name these folders too.

The sentence that is true today, for the addendum (choose the bracketed clause that holds on the day of filing):

> When this addendum was filed, raw outputs existed for [four] of the eleven extension models, and none had been graded. For the four models run on the project laptop, code run by an AI agent decoded every stored row and used its request id, its error field, its done_reason field and whether an answer was present; it computed the SHA-256 of each file; and it sent again three requests whose answers the server had cut off without an error, appending the new rows to two files (deviation D104). No answer text was displayed, compared with a reference value, passed to the answer parser or graded. [The files of the seven models run by a collaborator had not been received on the analysis machine.] [or: On receipt, code read the request ids, prompt hashes, error and done_reason fields and the SHA-256 of the seven files run by a collaborator (D106).] What was done with those seven files before receipt is known only from the collaborator's report.

## 4. Recounts of the methods review

Confirmed: Finding 7 (204, not 196, with the named function); Finding 8 (67 needs unsure and fail; 32 with fail alone); verdict totals of passes A and B; all 242 covered by both passes; 9 of the 34 conflict pairs on the 242, 7 passed; 29 of the 34 items still frozen; the two bound calls (127 against 70).
Contradicted: "34 atoms, 16 guidelines" (I count 13 decisions).
Partly unsupported: the sentence proposed in Finding 2 (section 3).
Not recomputed: the developer-weighted N1 value and every simulation.
Followed: Finding 5; I produced no result of S1, S3 or S6.

## 5. Not checked, and why

- Results of S1, S3 and S6 on the main frame: withheld on purpose (see section 0).
- Simulations, power lines and the developer-weighted N1 value: not rerun (time; they are the methods reviewer's part).
- Any `.jsonl` under `data/runs/extension/` or `data/runs/backup_D104/`, and the logs `logs/extension_*.log` and `logs/resend_*.log`: not opened. I cannot say what the log files contain; the code I read logs ids and counts only.
- Spreadsheet supplements (`multimedia_appendix_*.xlsx`) and figure files: not opened. An item classed "not found" in 1.3 (numbers 3, 4, 16, 18, 19 above all) may sit in a sheet or a figure panel. Before any of these is printed as a gap in a deposited text, the sheets should be searched.
- Stored blocks of `results/main_dr9/results.json` (B.17, B.19, B.25, H3 by guideline, the Addendum 4 variants): read, not recomputed. Recomputed: H1, strict Δ, B.10 for H1, H4, the tipping point.
- `python -m vnsoc.numbers verify` and `make verify`: not run. Drive D: had 0.35 to 0.77 GB free and the build writes files.
- Whether `qgen.mcq.option_rank` reproduces the frozen option order, and whether B.4, B.18 and B.23 can be regraded from the stored extraction file: not tested.
- The spec's sentence at l.196 about what `inventory.md` missed: not checked.
- Addendum 5 sub-items: matched against the three stored tables only. Addenda 1 to 3 and 6 were outside the task.
- What any person did (the collaborator's handling of his files, issue #20): cannot be verified from this machine.
- The other checks of a full integrity audit (PDF spans, citations, foreign guideline text in release data) were not part of this task and were not done.
