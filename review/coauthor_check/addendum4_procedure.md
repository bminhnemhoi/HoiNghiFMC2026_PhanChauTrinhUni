# Addendum 4: human sample check by the two student co-authors (text to copy into Addendum 4)

Prepared on 18 November 2026 (task R2.4). Samples were drawn by code on that date. At that time no form had been sent to a reviewer and no main-study model output existed. This text is to be filed on OSF as part of Addendum 4, before the first main-run request.

## 1. Reason

The registration metadata states: "Planned co-author roles: sample-based human checks of conflict atoms, vignettes and grader labels, reported as agreement with the AI audit; they are never described as clinical review." Addenda 2 and 3 report that "No person checked these items". On 18 November 2026 the corresponding author decided that the two co-authors will carry out the planned check. This addendum fixes the procedure, the samples and the analysis before the check starts.

**Deviation in scope.** Vignettes are not checked. Condition A6 was cut under DR6, so no vignette is run. The human check covers conflict atoms (Part A), grader labels (Part B) and decoy plausibility (Part C). Part C is an addition to the planned roles. Part D (foreign records of the H1 set, Section 10) was added at decision gate HGM2 after the second review round.

## 2. Reviewers

- Binh Thong Ngo, student, Faculty of Medicine, Phan Chau Trinh University.
- Tran Doan Mai Huong, student, Faculty of Odonto-Stomatology, Phan Chau Trinh University.

Both are students, not physicians. Their check concerns transcription and document fidelity, not clinical correctness. It is never described as clinical review, clinician validation or expert review. Each reviewer receives a written guide in Vietnamese (`review/coauthor_check/HUONG_DAN.md`; for Part D, `HUONG_DAN_D.md`). The guide contains only self-written, fictitious examples; no item from any sample appears in it.

## 3. Samples

The draw is coded in `scripts/coauthor_check.py sample`, with `random.Random(seed)` and the seeds fixed in the code before any draw. Output files: `review/coauthor_check/sample_A.csv`, `sample_B.csv`, `sample_C.csv` and `assignment.csv`. `sample_meta.json` records the SHA-256 of every input. Running `scripts/coauthor_check.py sample --check` redraws the samples and compares them with these files.

For each part, one random stream is used in this order: the draw, then a shuffle that sets the item identifiers, then the assignment permutation and the coin that chooses the primary reviewer.

**Part A: atoms of the H1 set (seed 20261118).**

- *Pool.* Frozen atoms (`atoms_v1.jsonl`) that meet all of the following:
  - `conflict_status = conflict`;
  - `confirmatory_eligible`;
  - a frozen decoy whose AI plausibility rating is true;
  - at least one Vietnamese short-answer question in `questions_v1.jsonl`;
  - not among the 120 held-out grader-validation atoms.

  This gives 242 atoms in 191 conflict families and 23 documents.
- *Draw.* 100 atoms, stratified by guideline document. Allocation is proportional (largest remainder; ties broken by document key), with a simple random sample within each document. The sample covers 20 documents and 91 families. Three documents with a single pool atom receive no atom.
- *Task.* Using an image of the official MoH PDF page (rendered at 150 dpi), the reviewer marks five criteria as correct, wrong or unclear: verbatim span, value(s), unit, page and population/context, including conditions stated in parent headings. On text-layer pages a yellow box marks where code located the span; the guide states that this box is only a locator.

**Part B: grader-validation responses (seed 20261119).**

- *Pool.* The 466 held-out grader-validation responses: qwen3_8b greedy short answers at A1 and A3, in Vietnamese and English; 234 from sample 1 and 232 from sample 2. They were generated on 26 October 2026 for the registered grader validation (Section 3.1, item 7). Their atoms are excluded from H1–H4, DR3 and RQ3.
- *Certainty stratum (inclusion probability 1, 41 responses).* Every response that meets at least one of these conditions:
  - AI reference label 4 or grader label 4 (grader 1.3.4): 22 responses;
  - a decoy-match flag from either source: 2 responses;
  - grader label 6: 17 responses.
- *Random stratum.* A simple random sample of 159 of the remaining 425 responses (weight 425/159).
- *Task.* The reviewer assigns one of the six registered labels, plus the decoy-match flag with label 5. The definitions are those given to the AI reference labellers (`scripts/workflows/prompts/grader_reference.md`). The reviewer sees the same information they saw: question, model output (reasoning block removed), condition, language, guideline and page, parameter, unit, population, and the current MoH, foreign, superseded, neighbouring-context and decoy values.

**Part C: decoys (seed 20261120).**

- *Stratum C1.* 40 frozen decoys drawn from the 242 atoms of the Part A pool (AI rating: plausible; weight 242/40). These are the decoys used by H1.
- *Stratum C2.* 10 decoys of eligible conflict atoms that have no frozen decoy and whose last AI rating was implausible: 223 such atoms outside the grader-validation atoms (weight 223/10). The decoy shown is the last-rated decoy, taken from `review/adjudication/decoy_ratings.jsonl`, or else from `context_pass.jsonl`. Stratum C2 is included so that agreement can be estimated in both directions; the reviewer is not told that the decoys come from two strata.
- *Task.* The reviewer rates the three registered criteria (Section 3.1 "Decoy plausibility"; `decoy_rerate.md`) as met, not met or unclear: same granularity and form; within the range ever used and physiologically possible; not equal to a known value of the same parameter. The verdict follows the AI rule: plausible if all three are met, implausible if any is not met, unclear otherwise.
- *Display.* Numeric decoys are shown by their value only. A borrowed decoy keeps the label text of the record it was borrowed from, which describes another atom.

**Overlap and assignment.** 20 atoms of Part A and 40 responses of Part B are assigned to both reviewers and are used for human–human agreement. For each overlap item a random coin designates one primary reviewer, whose rating enters the human–AI and human–grader comparisons. Part C has no overlap.

| Reviewer | Part A | Part B | Part C | Estimated time |
|---|---|---|---|---|
| Binh Thong Ngo | 80 (20 shared) | 60 (40 shared) | 40 | ≈ 4.8 h |
| Tran Doan Mai Huong | 40 (20 shared) | 180 (40 shared) | 10 | ≈ 4.9 h |

Estimates assume 2.0, 1.0 and 1.25 minutes per item in Parts A, B and C, plus 20 minutes of training.

## 4. Blinding and independence

- **What the forms show.** Each reviewer receives an offline HTML form with a CSV fallback and the page images. The forms show no AI verdict or reason, no AI reference label, no grader label or flag, no decoy rule, no decoy rating and no sampling stratum. Item identifiers are randomly permuted. Reviewers do not know which items are shared. A test (`tests/test_coauthor_check.py`) confirms that the forms contain none of the AI notes or rating reasons.
- **No main-study outputs.** The forms contain no main-study output. Reviewers return their files before they see any main-study output.
- **Rules for reviewers.** Reviewers use no AI tool of any kind. They do not discuss items with each other until both have returned their files, and they do not see each other's answers. They do not open the project repository or any AI result file.
- **No adjudication.** There is no consensus or adjudication step between reviewers, or between reviewers and the AI. Each human rating is reported as given.

## 5. Measures

Analysis code: `scripts/analysis/coauthor_agreement.py`. Results enter the number registry only under the keys `coauthor.*`. Intervals are two-sided 95%. For proportions we use the design-effect Clopper–Pearson interval with atoms as clusters (`confirmatory.cp_design_effect`, as registered for the grader validation); with one item per atom it equals the exact Clopper–Pearson interval. For Cohen's κ we use a percentile cluster bootstrap over atoms, with the registered B = 10,000 and the registered bootstrap seed.

- **Part A.** For each criterion we report the share of decided cells (correct or wrong) that the reviewer marks correct. The final AI-audit verdict is "pass" for every frozen H1 atom (context check and code span check), so this share equals human–AI agreement. Cohen's κ between human and AI is not defined, because the AI verdict is constant; this is stated. "Unclear" cells are counted separately and, as a sensitivity analysis, counted as disagreement. We also report the share of atoms with all five criteria correct and the share with at least one criterion wrong.
- **Part B.**
  - Agreement between human and AI reference labels (final label after passes A and B and the referee) and between human and grader labels (1.3.4): percent agreement on the six labels with the interval above, and Cohen's κ with the bootstrap interval.
  - Agreement with the decoy flag included.
  - Estimates for all 466 responses, weighting each response by its inverse inclusion probability (point estimate with the bootstrap interval).
  - Results separately for sample 1 and sample 2. The error types of sample 1 informed grader 1.3.4, so agreement between human and grader on sample 1 is optimistic.
  - Precision (PPV) against the human label of grader label 4, AI reference label 4, grader label 6 and both decoy flags. All of these responses were sampled with certainty, so each is a complete enumeration within the 466.
  - The weighted share of human label-4 responses that the grader also labels 4.
  - Confusion matrices.
- **Part C.** We report three quantities:
  - the share of the 40 H1 decoys rated plausible by the human, which is the quantity relevant to H1;
  - the share of the 10 AI-implausible decoys that the human also rates implausible;
  - percent agreement and Cohen's κ on all 50 decoys, as a sample statistic of the stratified draw. Unclear verdicts are excluded and counted.
- **Part D.** See Section 10.7.
- **Human–human.** Percent agreement and κ between the two reviewers on the shared items: Part A pooled over the five criteria (per-criterion agreement also reported), and Part B on the labels.
- **Per reviewer** (second review round, rev-clinician#9; descriptive). Human–grader and human–AI agreement in Part B, and the Part A shares, are also reported for each reviewer separately, because the reviewers study different subjects (medicine; odonto-stomatology) and one of them labels most of the English responses.

## 6. Timing and completeness

- **Unlocking (defined in the second review round; rev-editor#2, rev-methods#10).** Unlocking is a recorded event: the first time any main-study output is graded or opened. It is written once to `state/gates/unlock.json` (time, reason, SHA-256 of the imported files) by `vnsoc.analysis.unlock`, and the analysis code refuses to read main-study output files before that record exists. Unlocking may be recorded only (a) after both reviewers' returned files are imported complete, or (b) on or after **11 December 2026** without them. The returned files were first due on 4 December 2026; because no form had been returned by then, the due date was moved on 7 December 2026, before filing, to **10 December 2026**. In case (b) the fallback statement of Section 9 applies and the record says so; the first recorded event cannot be moved.
- **Before unlocking.** The check is completed, and the returned files are imported, before unlocking.
- **Import checks.** `scripts/coauthor_check.py import` rejects a returned file with an unknown, missing, duplicated or invalid answer. A raw copy of each returned file and its SHA-256 are kept in `review/coauthor_check/returned/`.
- **Registry condition.** The analysis writes registry keys only when every assigned item has a complete answer.
- **Fallback.** If the check is not completed before unlocking (case (b)), Section 9 applies. If neither part is complete, the co-authors' CRediT role 'validation' is not claimed.

## 7. Low agreement or errors found

- **No change to frozen data.** Nothing frozen is changed in response to the human check: atoms, decoys, questions, grader 1.3.4 and conditions stay as they are, and every confirmatory analysis stays as registered.
- **Errata.** Atoms that a reviewer marks wrong on value, unit, page or population are listed with the reviewer's note in the supplement, under the registered rule "Atom errors found after the freeze". They are not corrected silently.
- **Exploratory sensitivity analysis.** An analysis of H1 that excludes H1 atoms with a human-marked error is reported, labelled exploratory.
- **When the result is stated prominently.** In each of these cases the result is stated in the abstract's limitations and next to H1:
  - the lower 95% limit for any Part A criterion is below 0.90, the extraction-precision threshold registered for DR1 (with 100 decided cells, at least 96 must be correct);
  - the lower limit of human–AI or human–grader κ in Part B is below 0.60;
  - the lower limit of the human plausibility share of H1 decoys in Part C is below 0.80 (with 40 decoys, at least 38 must be rated plausible).

  None of these cases triggers a decision rule or changes a confirmatory result.

## 8. Reporting in the paper

- **Scope stated.** The human check covers the MoH side (Part A), the grader's labels (Part B) and the decoys (Part C). The foreign side is checked by people only in Part D: a seeded sample of 30 foreign records of the H1 set (Section 10); every other foreign value and pairing is checked by AI only (wrong pairs 10/100 in the matching QC, Section 13 of Addendum 4), which is stated as a limitation. Part B shows the reviewer the reference values, so it measures agreement given that table and cannot detect errors in the table itself.
- **Separate reporting.** Human checks and AI checks are reported in separate subsections of Methods and Results, and in separate rows of the data-quality table. Wording: "checked by two student co-authors (medicine; odonto-stomatology), not physicians". Every AI check keeps its label "checked by AI, not by a person".
- **Numbers.** All numbers come from the registry keys `coauthor.*`. The manuscript placeholders `coauthor.atoms_n` and `coauthor.labels_n` are provided, together with `coauthor.decoys_n`; `coauthor.vignettes_n` is dropped because vignettes are not checked; `coauthor.d_*` for Part D.
- **CRediT.** The "validation" role is described as what each reviewer did: checking atoms against official PDF pages and rating decoy plausibility (Binh Thong Ngo); labelling graded responses (Tran Doan Mai Huong; both reviewers also did part of the other's main task), and checking a sample of foreign guideline records against the cited documents (both reviewers).

## 9. Fallback statement (applies only if the check is not completed before the confirmatory analysis is unlocked)

"Deviation from the registration metadata (Planned co-author roles). The planned sample-based human check by the co-authors was not completed before the confirmatory analysis was unlocked. Every check of the reference standard was carried out by AI under the protocol of Section 3.1 and by code; no person checked these items. Any part of the human check completed later is reported as exploratory. The co-authors' CRediT role 'validation' is limited to what was actually done."

## 10. Part D: foreign records of the H1 set (seed 20261127)

### 10.1 Reason

In the second review round of milestone M2, two AI review agents (rev-clinician#5, rev-novelty#7) noted that Parts A–C check no foreign value and no MoH–foreign pairing, although pairing is the larger error source in Section 13 of Addendum 4: wrong pairs 10/100 in the AI matching QC (U_M = 0.176) against extraction errors 5/100 (U_E = 0.113). Part D adds a small human check of the foreign side. The corresponding author adopted it at decision gate HGM2 on 7 December 2026. The sample was drawn by code on 27 November 2026. At that time no Part D form had been sent to a reviewer and the confirmatory analysis had not been unlocked.

### 10.2 Reviewers

The same two reviewers as Parts A–C (Section 2). They are students, not physicians. Part D checks document fidelity of the foreign citations and of the pairing, not clinical correctness. Each reviewer receives a written guide in Vietnamese (`review/coauthor_check/HUONG_DAN_D.md`). The guide contains only self-written, fictitious examples; no item from the sample appears in it.

### 10.3 Pool and draw

The draw is coded in `scripts/coauthor_check.py sample_d`, with `random.Random(20261127)` and the seed fixed in the code before the draw. Output files: `review/coauthor_check/sample_D.csv` and `assignment_D.csv`. `sample_D_meta.json` records the pool counts and the SHA-256 of every input. Running `scripts/coauthor_check.py sample_d --check` redraws the sample and compares it with these files.

- *Pool.* For each of the 242 atoms of the H1 set (the Part A pool, Section 3), each foreign record that holds a conflicting value item and has a URL. A record holds a conflicting value item when `vnsoc.match.atom_flags.conflicting_items`, applied to the atom with that record alone, is not empty (a verbatim value with a gap greater than 0 to every MoH value; derived values do not count). One row per (atom, record) pair, sorted by atom identifier and record identifier. This gives 368 pairs: 242 atoms, 274 distinct records and 117 distinct URLs. No conflicting record lacks a URL.
- *Strata.* Foreign system: US (84 pairs), EU_UK (61), WHO (WHO_global 178 + WHO_WPRO 4 = 182) and OTHER (41).
- *Allocation.* 30 pairs, proportional to stratum size, largest remainder (ties broken by stratum key): US 7, EU_UK 5, WHO 15, OTHER 3.
- *Draw.* Strata are taken in sorted key order (EU_UK, OTHER, US, WHO). Within a stratum, its pairs (in atom–record order) are permuted with `rng.sample` and taken in that order. A pair is skipped when its atom already has a sampled pair, so each atom contributes at most one record. Drawing stops when the stratum's allocation is reached. The stratum weights (pool size / allocation) are therefore nominal: the one-record-per-atom rule makes inclusion probabilities within a stratum only approximately equal.
- *Result.* 30 pairs from 30 atoms, 13 MoH documents, 29 distinct records and 22 distinct URLs. By system: WHO_global 15, US 7, EU_UK 5, OTHER 3 (no WHO_WPRO record was drawn).
- *Random stream.* As in Parts A–C: the draw, then a shuffle that sets the item identifiers (D001–D030), then the assignment permutation and the coin that chooses the primary reviewer.

| File | SHA-256 |
|---|---|
| `review/coauthor_check/sample_D.csv` | `27864537022e1826f0d12773d2f0978b14c94c52d27d0406e56f99bc67be63a5` |
| `review/coauthor_check/assignment_D.csv` | `1ed295827d73712e4aa6c89235ccf2794fb45bacf4870aca287cb1706a4299a7` |

### 10.4 What the reviewer sees and does

- *Shown.* (a) The MoH side, in Vietnamese, only to define the clinical question: document and page, disease, parameter, population/context and the MoH value(s) with unit. (b) The foreign record's citation: system, source title (which names the issuing body), version date, URL, locator (page, section, table or recommendation number), and the recorded value(s) with unit and the recorded note. The recorded note is a short Vietnamese summary written by the AI when the record was made (value and population condition). For a URL that returns NCBI E-utilities XML, the form also gives the PubMed Central page of the same article, derived mechanically from the identifier in the URL.
- *Not shown.* Conflict status, the AI's population rating (`population_match`), the AI verification flag, page hashes and fetch dates, the first-version date, decoys, superseded or neighbouring-context values, the MoH span, the sampling stratum and any other AI verdict. No passage of a foreign guideline is stored or shown: the foreign side carries only values, citation, locator and URL (registered rule for foreign guidelines). Derived values are not shown. A test (`tests/test_coauthor_check.py`) checks the forms against these lists.
- *Task.* The reviewer opens the URL, finds the locator and answers:
  - **D1 Source:** the document at the URL is the cited document and version (yes / no / unclear);
  - **D2 Value:** at the locator, the source states the recorded value(s) (yes / no / unclear), with an optional corrected value. A value found elsewhere in the document is "no", with the place noted; exact unit conversions count as correct; the page just before or after the locator is accepted;
  - **D3 Unit:** the unit is right (yes / no / unclear). For values without a unit (drugs, regimens, categories), "yes" unless the source attaches a unit or dose that changes the meaning;
  - **D4 Population:** the population and context of the source's recommendation at the locator, compared with the MoH population: full / partial / different / unclear;
  - **D5 Same question:** the source gives a recommendation for the same clinical question, not a mention (study result, background), a definition for another purpose (for example a diagnostic or classification threshold against a treatment threshold) or a licensing statement (yes / no / unclear);
  - a free-text note, requested whenever an answer is no, unclear, partial or different.
- *Rules.* Those of Section 4: no AI tool of any kind, including machine translation and in-browser page translation; no discussion between reviewers until both have returned their Part D files; no project or AI result files. Reviewers read only the cited document (and pages of the same document or issuing body's site needed to find the version); text search within the document is allowed.

### 10.5 Assignment and time

10 pairs are assigned to both reviewers (human–human agreement), 10 to each reviewer alone. For each shared pair a random coin designates the primary reviewer, whose answer enters the human–AI comparison. Each reviewer has 20 items. Estimated time: 3.5 minutes per item plus 10 minutes of training, about 80 minutes per reviewer. Part D is a separate pack (`<reviewer>_D/phieu_D.html` with a CSV fallback; the reviewer needs Internet access to open the URLs) and a separate returned file.

### 10.6 Import and timing

`scripts/coauthor_check.py import_d` (or `import`, which routes a returned Part D file to `import_d`) rejects a file with an unknown, missing, duplicated or invalid answer. A raw copy of each returned file and its SHA-256 are kept in `review/coauthor_check/returned_D/`; the merged answers are in `human_labels_D.csv`. The Part D files are due on 10 December 2026. Unlocking (Section 6) does not wait for Part D. If the Part D files are imported after unlocking, Part D is reported with that fact stated.

### 10.7 Measures

Analysis code: `scripts/analysis/coauthor_agreement.py --part-d`. Results enter the number registry only under the keys `coauthor.d_*`, and only when every assigned Part D item has a complete answer. Intervals are two-sided 95%. For proportions we use the design-effect Clopper–Pearson interval (`confirmatory.cp_design_effect`) with the foreign source document (URL) as the cluster, because pairs that cite the same document share D1 and are correlated; when each URL holds one pair it equals the exact Clopper–Pearson interval. For Cohen's κ we use a percentile cluster bootstrap over URLs, with the registered B = 10,000 and the registered bootstrap seed. Shares are computed on the primary reviewer's answers.

- **D1, D2, D3, D5.** The share of decided answers (yes or no) that are "yes". Every sampled record was accepted by the AI pipeline: it is in the foreign store and was attached to its atom by the automatic step after an AI pairing decision "match" or "partial" (`verified_by = auto`; no person checked it). This share therefore equals human–AI agreement; κ between human and AI is not defined, because the AI verdict is constant; this is stated. "Unclear" is counted separately and, as a sensitivity analysis, counted as not correct. D3 is also reported for the items whose recorded value has a unit.
- **D4.** Among decided answers: the share "full", the share "full or partial" and the share "different"; "unclear" counted separately. Human–AI agreement on D4 against the AI's recorded population rating (`population_match`: "partial" when the AI pairing decision or the record collector said partial, otherwise "full"), with the confusion table.
- **Pair correct.** D4 full or partial and D5 "yes", among pairs with both decided; also with "unclear" counted as not correct. This is the human counterpart of the AI matching-QC precision (0.900, 90/100).
- **Record correct on every criterion** (D1, D2, D3, D5 "yes" and D4 full or partial) and **at least one criterion wrong** (any "no", or D4 "different").
- **Descriptive.** Counts by stratum, and a point estimate of "every criterion correct" weighted by the nominal stratum weights.
- **Human–human.** Percent agreement and κ on the 10 shared pairs, pooled over D1, D2, D3 and D5, and separately for D4; per-criterion agreement also reported.

### 10.8 Errors found and reporting

- **No change to frozen data.** Nothing frozen is changed in response to Part D: atoms, foreign values, pairings, decoys, questions and grader stay as they are, and every confirmatory analysis stays as registered. Part D does not change the registered input of B.20 (U_M from the matching QC); the Part D pair-correct share is reported beside it.
- **Errata listing.** Pairs that a reviewer marks wrong on D2, D3, D4 ("different") or D5 are listed with the reviewer's note in the supplement, under the registered rule "Atom errors found after the freeze". They are not corrected silently.
- **When the result is stated prominently.** In the abstract's limitations and next to H1, if the D2 share or the pair-correct share is below 0.90 (point estimate; with 30 decided pairs, 4 or more failures). The lower-limit rule of Section 7 is not used for Part D: with 30 pairs the exact lower 95% limit is 0.884 even with no error. This does not trigger a decision rule or change a confirmatory result.
- **Wording.** "A seeded sample of 30 foreign records of the H1 set was checked against the cited documents by two student co-authors (medicine; odonto-stomatology), not physicians." Every AI check keeps its label "checked by AI, not by a person".
