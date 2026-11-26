# Annex A, Part D: human check of the foreign records (DRAFT, add only if Part D is adopted at decision gate HGM2)

> **Note to the corresponding author (delete this box before filing).** This is a proposed new Section 10 of Annex A
> (`review/coauthor_check/addendum4_procedure.md`) plus the sentences to replace elsewhere in Annex A. Neither Annex A
> nor Addendum 4 has been edited. Decisions that are yours:
> 1. Adopt Part D or not (HGM2). If not, leave Annex A §8 as it is ("No person checks the foreign values…").
> 2. The due date of the Part D files (`4 December 2026` below and in `HUONG_DAN_D.md`).
> 3. Unlocking. The text below keeps the registered unlocking rule unchanged: unlocking does not wait for Part D
>    (`vnsoc.analysis.unlock` checks Parts A–C only). If you want Part D to be a condition of unlocking, say so;
>    that needs a code change and a different sentence.
> 4. When the result is stated prominently (§10.8): the draft uses a point-estimate threshold of 0.90 because, with 30
>    pairs, the lower 95% limit cannot reach 0.90 even with no error (30/30 gives 0.884).
> 5. Confirm when filing that no main-study model output existed at the time of the draw (27 November 2026). On that
>    date there was no unlocking record (`state/gates/unlock.json`) and no Part D form had been sent.

## 10. Part D: foreign records of the H1 set (seed 20261127)

### 10.1 Reason

In the second review round of milestone M2, two AI review agents (rev-clinician#5, rev-novelty#7) noted that Parts A–C check no foreign value and no MoH–foreign pairing, although pairing is the larger error source in Section 13 of Addendum 4: wrong pairs 10/100 in the AI matching QC (U_M = 0.176) against extraction errors 5/100 (U_E = 0.113). Part D adds a small human check of the foreign side. The corresponding author adopted it at decision gate HGM2 on [DATE]. The sample was drawn by code on 27 November 2026. At that time no Part D form had been sent to a reviewer and the confirmatory analysis had not been unlocked.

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

`scripts/coauthor_check.py import_d` (or `import`, which routes a returned Part D file to `import_d`) rejects a file with an unknown, missing, duplicated or invalid answer. A raw copy of each returned file and its SHA-256 are kept in `review/coauthor_check/returned_D/`; the merged answers are in `human_labels_D.csv`. The Part D files are due on 4 December 2026. Unlocking (Section 6) does not wait for Part D. If the Part D files are imported after unlocking, Part D is reported with that fact stated.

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

### Consequential edits elsewhere in Annex A (if Part D is adopted)

- §1, "Deviation in scope": add "Part D (foreign records of the H1 set, Section 10) was added at decision gate HGM2 after the second review round."
- §2, last paragraph: "Each reviewer receives a written guide in Vietnamese (`HUONG_DAN.md`; for Part D, `HUONG_DAN_D.md`)."
- §5: add the line "**Part D.** See Section 10.7."
- §8, "Scope stated", replace the second sentence by: "The foreign side is checked by people only in Part D: a seeded sample of 30 foreign records of the H1 set (Section 10); every other foreign value and pairing is checked by AI only (wrong pairs 10/100 in the matching QC, Section 13 of Addendum 4), which is stated as a limitation."
- §8, "Numbers": add "`coauthor.d_*` for Part D".
- §8, "CRediT": add "and checking a sample of foreign guideline records against the cited documents (both reviewers)".
