```yaml
reviewer: rev-editor (an AI in the role of handling editor; not a person, not a clinician)
milestone: M4 (method-upgrade step, 23 December 2026)
recommendation: major
scores: {importance: 7, novelty: 6, rigor: 5, feasibility: 7, q1_likelihood: 4, fit: 7}
fatal_flaws:
  - "No person has checked that the 242 conflicts are conflicts (no physician; co-author sheets returned 0/180 and 0/230, audit_2026-12-19.md l.33). None of the nine proposals changes this, and every one of them takes the conflicts as true."
required_changes:
  - {id: 1, severity: major, where: "new Addendum 7 + new files under src/vnsoc/analysis/", what: "File ONE short addendum before any extension answer is graded, limited to: INF-2 Part A (size table) and Part B (E1 with guideline clusters, errata corrected, one foreign value); MEA-3 (E1 and registered Δ on the 161 clean and 81 ambiguous items); SYS-1 primary contrast; one supplementary table of Δ by two more pre-run item properties (AI-audit doubt, decoy as often recorded elsewhere as the foreign value). Nothing else.", acceptance: "prereg/addenda/addendum_7_filed.json has an OSF time earlier than the first file under data/processed/analysis_extension/; the addendum lists at most eight result rows, each with a reserved table cell and the SHA-256 of its code and strata files."}
  - {id: 2, severity: major, where: "manuscript/main.md l.30 and l.405; manuscript/jamia/main.md l.117 and l.144", what: "Print the pairing precision on conflict pairs (26/34, exact interval) beside the all-pairs 90/100, with the date of the sample (14 October, before the freeze) and B.20 recomputed with it beside the registered input. Registered rows stay.", acceptance: "new registry keys via vnsoc.numbers.put(); both manuscripts show both figures; make verify passes."}
  - {id: 3, severity: major, where: "Appendix 6; Appendix 8 §3", what: "Run as registered, or declare as deviations, the registered analyses with no report (prereg l.1291-1316: B.3, B.4, B.7 variants 2 and 3, B.8, B.9, B.15, B.16, B.18, B.21 variant 2, B.23, B.24; A.1 breakdowns; A.2 edge position) BEFORE any post hoc analysis is shown.", acceptance: "each code has a row in Appendix 6 or a dated line in Appendix 8 §3."}
  - {id: 4, severity: major, where: "sheets of Addendum 4 Annex A; data/interim/errata_atoms_v3.csv (new)", what: "A person, blind to model output, checks the pairing of H1 items against the two cited documents on points a non-clinician can decide (same drug or parameter, same stated age group or population, unit, value copied correctly): at least the 67 items an AI pass doubted plus a random 40 of the other 175. Freeze the result before extension grading. Report it as a document check by non-clinician authors.", acceptance: "sheet with checker and date on file; its hash in Addendum 7; no sentence uses 'clinician', 'physician' or 'validated' for it."}
  - {id: 5, severity: major, where: "manuscript/main.md l.447", what: "The CRediT paragraph credits two co-authors with checks that were not returned.", acceptance: "no sentence claims a check that state/gates/unlock.json does not record."}
  - {id: 6, severity: minor, where: "manuscript/jamia/main.md l.22; manuscript/main.md l.407", what: "'undocumented value' is wrong for about half of the decoys (119 of 242 recorded for another recommendation, to be recomputed by registered code). Write 'a value that no recorded source gives for that recommendation' and print the two shares.", acceptance: "grep finds no bare 'undocumented value' applied to the decoy."}
  - {id: 7, severity: minor, where: "INF-2 Part B", what: "extension.balanced has no cluster argument (extension.py l.161 groups on conflict_family). State how guideline clusters are passed, and fix the errata set by hash.", acceptance: "a test runs the same wrapper on the main frame and reproduces h1.b10_delta 0.110 (0.054-0.172) to 0.001."}
  - {id: 8, severity: minor, where: "MEA-3 fixed sentence", what: "Name the one estimate and the cluster units that govern the sentence; add simulated power for the 161-item subset (atoms only); remove step 3.", acceptance: "addendum text names them; power printed beside the result."}
  - {id: 9, severity: minor, where: "manuscript/jamia/main.md l.180, l.188, l.214", what: "Pay for every new clause with a named cut: commercial-arm paragraph and certification sentence to the supplement.", acceptance: "scripts/build_jamia.py passes at 4,000 words or fewer."}
```

# Editor's judgment of the nine method-upgrade proposals

What I did. Read-only. I cross-tabulated two audit files (`review/qc/pairs_sample.csv`, `pairs_final.csv`), read the frozen atoms and two design columns of the frame (`atom_id`, `in_h1`) to check set membership, and read values already in `results/numbers.json`. I read no label, no answer and nothing under `data/runs/extension/`, and computed no statistic on model output. I did not read the other judges' reports. The IJMI guide for authors could not be fetched today (HTTP 403): its limits remain unverified.

## Scores

Scale 1 to 5. Forking risk: 5 = a reviewer is likely to read it as post hoc rescue.

| Id | Scientific value | Reviewer impact | Forking risk | Feasibility | Verdict | Reason in one line |
| --- | --- | --- | --- | --- | --- | --- |
| MEA-3 | 4 | 4 | 2 | 5 | keep | The reviewer's own request (M4); partition known from atoms; one sentence |
| INF-2 | 3 | 4 | 2 | 3 | modify | Keep Part A and Part B; drop Part C |
| MEA-2 | 3 | 4 | 3 | 3 | modify | Keep the disclosure and the two strata; drop the simulation |
| SYS-1 | 4 | 3 | 2 | 4 | keep | Pre-specified replication that replaces an asserted clause; depends least on F1 |
| SYS-3 | 3 | 3 | 3 | 4 | modify | Keep estimands 1 to 3; class table to the supplement; not urgent |
| MEA-1 | 3 | 3 | 4 | 2 | modify | Keep the balance table and one stratified row; drop panel and choice model |
| INF-1 | 2 | 2 | 2 | 4 | drop | Arithmetic on printed numbers; its one unknown is MEA-3 |
| INF-3 | 2 | 2 | 1 | 5 | drop | Near copy of a registered row; its designer predicts the outcome |
| SYS-2 | 2 | 2 | 4 | 3 | drop | Explains a registered null after the bounds were read; save one row |

Ranking: MEA-3, INF-2 (Parts A and B), MEA-2 (descriptive part), SYS-1.

## Comments

**The decision at the desk does not turn on these designs.** It turns on a sentence the paper already prints, "No physician reviewed the items, foreign values, decoys, questions or grades" (`jamia/main.md` l.91), and on the blind review's forecast of "a real risk of rejection at the desk, however good the statistics are" (`blind_review.md` l.369). All nine designs take the conflicts as true (INF-1 assumption e; `proposals_inference.md` §7 note 4). Bounds, a choice model and a simulation built on items no person has seen make that weakness more visible, not less. I therefore asked of each proposal: does the reader conclude something different, for at most one sentence of main text?

**What I checked, and what it showed.**

1. MEA-2's fact is correct and it is a duty to report it. The audit files give 64 of 66 passes on concordant pairs and 26 of 34 on conflict pairs. The papers print only 0.900 (`qc.pairs_p`; long l.30 and l.405; short l.117), although the short text gives extraction precision by stratum in the same paragraph. The proposal misses two things. The sample dates from 14 October, before the freeze: 3 of the 8 failed conflict pairs are gone from the frozen atoms, 5 remain, 2 of them on H1 items. And a failed pair is not a false item. On `A-1019_2025-111` the failed record (`F-resp_infection-183`; the AI referee called it a different question) still supplies one of two conflicting values, and the item is in neither errata file. On `A-3610_2015-p001-021` the failed record holds only a value the MoH also gives, so it does not create the conflict. "About 127 plausible false conflicts" is therefore too high as an item count. I did not judge clinical content.
2. INF-1's region can be read off the registry: (75 − 55)/726 and (135 − 53)/726, from `h1.n_l4` 135, `h1.strict_wd_foreign` 60, `h1.pi_d` 0.0758 and `h1.strict_wd_decoy` 2. That is 0.028 to 0.113, against the printed 0.030 and 0.110.
3. INF-2's gap is real: Addendum 6 §5 (l.90–97) has no guideline-cluster, errata or one-foreign-value companion for E1, so E1 is held to a lower standard than H1.
4. INF-3 adds little to a registered row. The code of that row says "item uncertainty is inside the spread of the developer means" (`extension.py` l.213–215), and the short text already says the intervals "describe these models and not LLMs in general" (l.226). M8 asks for rewriting: print the planning values of Addendum 6 §4.
5. The inference designer rejects MEA-2's simulation in advance: false conflicts drawn at random leave the expected Δ unchanged, so the output "would look reassuring by construction" (`proposals_inference.md` §6). I agree.
6. No extension frame exists under `data/processed/`. The opportunity is still open.

**Why these four.** MEA-3 is item 2 of the blind review's "what would most change my mind". INF-2 Parts A and B cost little and close a gap a methods reviewer will see at once. MEA-2's disclosure protects trust. SYS-1 costs six hours, reuses registered code, and its reading (documented values are repeated across languages as steadily as correct ones) depends little on whether a conflict is clinically true. It replaces an untested clause (`main.md` l.389).

**An addendum is a debt.** The inventory (A.9) lists about a dozen registered analyses with no report and no deviation entry. I confirmed that Appendices 6 and 8 never mention the index-target or family-weighted Δ of prereg l.1295–1300. A seventh addendum with thirty more rows will be read against that record.

**Room.** The short version has 18 words left. The commercial-arm paragraph (l.188) and the certification sentence (l.180) can move to the supplement, as the blind review already advised (M10, m1). The long version should gain no figure panel.

**Scope and positioning.** The positioning against Wang and Suresh, Bazerbachi, CPGBench and TempoMed-Bench is accurate and modest (`main.md` l.45–71, Table 1), and `novelty_update.md` found no competing paper. No proposal changes it. JMIR Medical Informatics fits. IJMI is unverified until an author reads its guide (`configs/venue_jamia.yaml` l.1–3).

**Open transparency items that outrank every proposal.** The CRediT paragraph (`main.md` l.447); the OSF project that was private on 16 December (round 2 review l.441); the Zenodo DOI (`main.md` l.441).

## Flaws in the specifications

| Id | Flaw |
| --- | --- |
| INF-1 | Named "identification region for the foreign excess", yet it covers one of three stated sources of non-identification (its assumptions d and e). Its sign rule (step 7) is predicted to fail by its own author. The validity condition of the interval is quoted from memory. |
| INF-2 | (a) `extension.balanced` has no cluster argument; the guideline companion is not computable as written. (b) Part A does not model the strict relabelling, so it gives the size of the registered-Δ rule, not of E1; the table must say so. (c) "At nominal level if at most 0.0318" would pass a true size near 0.03; print the rate and its exact interval, no label. (d) The errata set is not fixed by hash. (e) Part C tests reflection symmetry, which fails when models prefer round values; 18 blocks; overlaps S2 and the unreported B.7. |
| INF-3 | The floor uses 2.802 (normal) while the interval uses t on 4 degrees of freedom. With five developers the two-way variance has no reliable reference distribution, as the spec admits. |
| MEA-1 | `doc` comes from a record that recovered 38.9% of known foreign values. Sensitivity analysis (g) by decoy origin already isolates the borrowed decoys (43 of 44 recorded elsewhere), so the stratified Δ refines an existing row. Three levels of fallback for the choice model. Its target indicator is the unreported registered B.7 outcome. |
| MEA-2 | Uses a pre-freeze sample as if it described the frozen H1 set (only 9 sampled pairs sit on H1 items, 7 pass). "Failed pair = false item" is false in at least one of the two H1 cases. The result at Γ = 1 is reassuring by construction. The stratum must be called "items on which two AI passes did not disagree", never "confirmed". |
| MEA-3 | The fixed sentence does not say which of four computed estimates governs (registered or strict; family or guideline clusters). No power is given for 161 items, although power on 242 was 0.594 at the registered modest effect, so "not shown" will be read as absence. Step 3 depends on MEA-1. It lacks the errata companion of INF-1 step 8 (11 of the 19 H1 errata items are clean items). |
| SYS-1 | The symbol B names both the primary contrast and the number of bootstrap draws. The verdict "no detectable signal" needs an upper limit below 0.10, while the planning standard error of 0.057 gives a half-width near 0.11: say in the addendum whether the rule can be met, or print the interval without a verdict. Four secondary signals and three variants need one fixed table. |
| SYS-2 | The designer has read the bounds and states the expected verdict. The pool mixes calibration and test answers and the threshold is chosen on it. Seven subsets by ten cells. |
| SYS-3 | The exact-passage prompt differs from the retrieval prompt by more than the passage (it cites the decision number), so "found but not followed" is not pure reading. The ratio of the two parts is unstable when the shortfall is small. Questions whose passage was missed are not a random subset. Class C is a new operational definition. |

## Missing

1. **A person's document check of the pairs** (required change 4). It costs no money, the sheets of Addendum 4 Annex A exist, and it is the only item that changes how F1 reads. It must be worded as a non-clinician check.
2. **Completion of the registration** (required change 3). B.4, B.7 and B.8 are registered answers to M2 and stronger than any new design.
3. **A plan to subtract.** No proposal removes anything. Each adopted row needs a named cut, and the main text should gain at most four sentences in total.

## Suited to the addendum filed before grading

INF-2 Parts A and B; MEA-3; SYS-1; the two strata of MEA-2 and the one balance stratum of MEA-1 as rows of a single supplementary table. Not suited: SYS-2 and SYS-3 (the extension has no retrieval or exact-passage cell); INF-1 for the main study (its result is already known).
