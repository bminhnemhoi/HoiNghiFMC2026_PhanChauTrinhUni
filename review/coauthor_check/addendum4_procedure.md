# Addendum 4: human sample check by the two student co-authors (text to copy into Addendum 4)

Prepared on 18 November 2026 (task R2.4). Samples were drawn by code on that date. At that time no form had been sent to a reviewer and no main-study model output existed. This text is to be filed on OSF as part of Addendum 4, before the first main-run request.

## 1. Reason

The registration metadata states: "Planned co-author roles: sample-based human checks of conflict atoms, vignettes and grader labels, reported as agreement with the AI audit; they are never described as clinical review." Addenda 2 and 3 report that "No person checked these items". On 18 November 2026 the corresponding author decided that the two co-authors will carry out the planned check. This addendum fixes the procedure, the samples and the analysis before the check starts.

**Deviation in scope.** Vignettes are not checked. Condition A6 was cut under DR6, so no vignette is run. The human check covers conflict atoms (Part A), grader labels (Part B) and decoy plausibility (Part C). Part C is an addition to the planned roles.

## 2. Reviewers

- Binh Thong Ngo, student, Faculty of Medicine, Phan Chau Trinh University.
- Tran Doan Mai Huong, student, Faculty of Odonto-Stomatology, Phan Chau Trinh University.

Both are students, not physicians. Their check concerns transcription and document fidelity, not clinical correctness. It is never described as clinical review, clinician validation or expert review. Each reviewer receives a written guide in Vietnamese (`review/coauthor_check/HUONG_DAN.md`). The guide contains only self-written, fictitious examples; no item from any sample appears in it.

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
- **Human–human.** Percent agreement and κ between the two reviewers on the shared items: Part A pooled over the five criteria (per-criterion agreement also reported), and Part B on the labels.
- **Per reviewer** (second review round, rev-clinician#9; descriptive). Human–grader and human–AI agreement in Part B, and the Part A shares, are also reported for each reviewer separately, because the reviewers study different subjects (medicine; odonto-stomatology) and one of them labels most of the English responses.

## 6. Timing and completeness

- **Unlocking (defined in the second review round; rev-editor#2, rev-methods#10).** Unlocking is a recorded event: the first time any main-study output is graded or opened. It is written once to `state/gates/unlock.json` (time, reason, SHA-256 of the imported files) by `vnsoc.analysis.unlock`, and the analysis code refuses to read main-study output files before that record exists. Unlocking may be recorded only (a) after both reviewers' returned files are imported complete, or (b) on or after **11 December 2026** without them. The returned files are due on **4 December 2026**. In case (b) the fallback statement of Section 9 applies and the record says so; the first recorded event cannot be moved.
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

- **Scope stated.** The human check covers the MoH side (Part A), the grader's labels (Part B) and the decoys (Part C). No person checks the foreign values or the MoH–foreign pairing, which are checked by AI only (the larger error source in Section 13 of Addendum 4: wrong pairs 10/100 against extraction errors 5/100); this is stated as a limitation. Part B shows the reviewer the reference values, so it measures agreement given that table and cannot detect errors in the table itself.
- **Separate reporting.** Human checks and AI checks are reported in separate subsections of Methods and Results, and in separate rows of the data-quality table. Wording: "checked by two student co-authors (medicine; odonto-stomatology), not physicians". Every AI check keeps its label "checked by AI, not by a person".
- **Numbers.** All numbers come from the registry keys `coauthor.*`. The manuscript placeholders `coauthor.atoms_n` and `coauthor.labels_n` are provided, together with `coauthor.decoys_n`; `coauthor.vignettes_n` is dropped because vignettes are not checked.
- **CRediT.** The "validation" role is described as what each reviewer did: checking atoms against official PDF pages and rating decoy plausibility (Binh Thong Ngo); labelling graded responses (Tran Doan Mai Huong; both reviewers also did part of the other's main task).

## 9. Fallback statement (applies only if the check is not completed before the confirmatory analysis is unlocked)

"Deviation from the registration metadata (Planned co-author roles). The planned sample-based human check by the co-authors was not completed before the confirmatory analysis was unlocked. Every check of the reference standard was carried out by AI under the protocol of Section 3.1 and by code; no person checked these items. Any part of the human check completed later is reported as exploratory. The co-authors' CRediT role 'validation' is limited to what was actually done."
