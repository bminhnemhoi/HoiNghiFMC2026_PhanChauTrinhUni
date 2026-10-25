# Addendum 2 to the preregistration "Whose Standard of Care?" — atom freeze

**Date.** 25 October 2026.

**Registration.** OSF, https://osf.io/jcwkd (DOI 10.17605/OSF.IO/JCWKD), submitted 8 October 2026. Addendum 1 (27 September 2026) was filed with it.

**Status.** Written at the atom freeze (task T3.12), before any main-study model output exists. No main-study question has been generated yet. The question freeze, the grader validation, the model tags and digests, and the laptop-hour forecast are reported in the next addendum (registration Sections 1.3, 3.4 and 6.x).

**Scope.** This addendum:

- records the frozen atom set;
- reports the counts that the registration asks the freeze addendum to report;
- lists every deviation from the registered protocol and every operational choice made between submission and the freeze.

It does not change any hypothesis, outcome, analysis set or decision rule of H1–H4.

Every check described here as an "AI audit" was carried out by AI agents under the registered protocol of Section 3.1: pass A follows the checklist, pass B is sceptical and reads the PDF page before it sees the recorded value, and an AI referee decides disagreements. No person checked these items. The author accepted the AI audits in place of the human checks HG3.5, HG3.6 and HG3.7 on 25 October 2026. No clinician took part (HG3.9; decision rule DR12).

The decision-log entries cited as D47–D55 are in `docs/DECISIONS.md`.

---

## 1. Frozen files

| File | SHA-256 |
| --- | --- |
| `data/frozen/manifest_v1.jsonl` (corpus, frozen 15 October 2026; 25 guidelines) | `cb26691ec8df8486…` (full hash in `data/frozen/SHA256SUMS`) |
| `data/frozen/atoms_v1.jsonl` (15,625 atoms, frozen 25 October 2026, 23:10 UTC+07:00) | `1d9fff27d8eaf236590c157bb4f901ab44e7b14d8c4f88088d8ddf1f6fd34a97` |

**A first freeze was withdrawn (D55).** An earlier `atoms_v1.jsonl` was frozen at 23:05:57 the same evening (SHA-256 prefix `22a462be0fd9`). While this addendum was being written, it was found to lack the `pilot` and `seed_row` flags that measure 3 of Section 1.3 and sensitivity analysis B.1 require. Nothing had read that file: no question generation, no sampling and no model run. With the author's permission it was deleted, and the set was frozen again after the flags were added by code (Section 3.4). The withdrawn freeze is recorded in the decision log. Apart from these flags, the two files hold the same atoms with the same values, statuses, families and decoys.

Before the freeze, `vnsoc.match.atom_flags.freeze_problems` reported no problem, as Section 3.1 "Freeze checks" requires. Every atom has an effective date on or before 15 October 2026, and its tolerance and conflict status equal their recomputation by code. Every conflict atom has passed the context check and carries its mechanical family. Every decoy has its rule, its roundness flag and a plausibility rating that matches the current decoy. Every atom in the frozen file has `span_verified = true` (`vnsoc.check jsonl atom … --require span_verified=true`).

## 2. Counts at the freeze

All counts below come from `data/frozen/atoms_v1.jsonl`, `results/tables/conflict_summary.csv`, `results/tables/extraction_qc.csv` and `results/tables/family_guideline.csv`, and are registered in `results/numbers.json` (keys `qc.*`).

| Quantity | Count |
| --- | --- |
| Atoms in the frozen set | 15,625 |
| `conflict` | 752 |
| `concordant` | 2,885 |
| `no_counterpart` | 11,967 |
| `indistinguishable` | 21 |
| Conflict atoms eligible for confirmatory analysis | 699 |
| Conflict atoms excluded as `restates` / `internal_conflict` (D38) | 12 / 42 (one atom can carry both flags; 752 − 699 = 53) |
| Conflict families of eligible atoms | 524 |
| Families spanning more than one guideline | 31 (at most 3 guidelines; 416 families hold one atom) |
| Eligible atoms with a plausible decoy (H1 and H2 set) | 278 atoms in 217 families |
| Conflict atoms without a plausible decoy (excluded from H1 and H2, kept in H3, H4 and RQ3) | 453, of which 421 are eligible |
| Atoms removed by the context check | 48 (`data/interim/atoms_removed.jsonl`) |

Conflict atoms by value kind: numeric 538, drug 166, categorical 26, blood pressure 21, schedule 1. By slot type: threshold 199, first-line 180, duration 123, dose 121, classification 70, target 41, schedule 9, procedure 9.

Decoys of the conflict atoms, by rule: mirror_arith 131, agent_proposed 102, borrowed 52, mirror_geom 8, mirror_far 6 (299 in total, all rated plausible).

DR2 (≥ 400 eligible conflict atoms and ≥ 25 families) is met, so no sample size is recalculated.

**Pilot and seed-table atoms.** 44 frozen atoms are flagged `pilot = true`. They are the main atoms that re-find 60 of the 61 pilot atoms; `P-anaphylaxis_ocr-04` was not re-found. 17 of them carry a `seed_row`. 13 of the 44 are conflict atoms, 11 are eligible, and 3 are in the H1 set. B.1 drops them.

**Validation atoms (Section 3.1 item 7).** They are not drawn yet, because they are sampled from the frozen set. Their count is reported in the next addendum.

## 3. Deviations and operational choices since submission

### 3.1 AI audit protocol: the first pass B did not follow the protocol (D49)

The prompt `scripts/workflows/prompts/conflict_adjudication.md` gave the same instructions to passes A, B and the referee. As a result, the first pass B of the context check (19 batches, 757 atoms) was run like pass A. The coordinator found this before any result was used. Those files were moved to `review/adjudication/B_nonprotocol_20261014/`, are not used, and are kept only for transparency. A blind/full step was added: pass B sees the document, page, slot and intervention first, and the recorded value only after it has read the page. Pass B was then re-run for all 27 batches.

The same happened once in the decoy re-rating: pass B for batches decoy__05–07 did not open the PDF pages. Those files are in `review/qc/B_nonprotocol_decoy/` and are not used, and the pass was re-run.

### 3.2 Context check of 100% of conflict atoms (replaces HG3.5; D51)

1,042 conflict atoms were checked: 683 passed and 359 failed. A and B agreed on 734/1,042 verdicts (κ 0.44), and 490 atoms went to the referee. Of the 359 failures, 42 had an error in the MoH atom itself and 317 only in the foreign pair.

The results were applied by code (`scripts/workflows/audit_actions.py`):

- Wrong-question pairs are vetoed: 448 pairs in `review/adjudication/pair_vetoes.jsonl` (432 from the audit, 16 equivalence thresholds). The attach step no longer attaches them.
- Atoms with an error in the MoH atom itself, or an "unsure" population, are removed: 48 atoms. Atoms are removed, not corrected, because a correction would require the pairs to be reviewed again.
- The coordinator corrected two action rows, listed in `actions/zz_orchestrator.jsonl` and in D51.

After this step there are 752 conflict atoms (699 eligible) in 524 families.

### 3.3 Context enrichment (Section 3.1 item 3)

`moh_neighbour`, `required_terms`, `moh_scope` and `acuity` were added to all 752 conflict atoms (`vnsoc.match.context`). Each value was checked against the PDF by `verify_atom`. 544 atoms have a neighbouring MoH value.

### 3.4 Extraction quality and DR1 (replaces HG3.6; D52, D54)

**Sample 1** (seed 20261003): 188/200 correct, Clopper–Pearson 95% CI [0.898, 0.969]. The lower limit is below 0.90, so DR1 was triggered.

Under the first DR1 correction, three steps were taken by procedure:

1. the context check above was applied;
2. comparison signs that disagreed with the verbatim span were corrected by code (73 atoms);
3. a second sample was drawn from the set after the context check (seed 20261004, chosen and recorded before drawing).

**Sample 2**: 183/200, 95% CI [0.867, 0.950]. The lower limit is still below 0.90. By stratum, the conflict stratum had 95/100 and the random stratum 88/100.

The two samples together give:

- conflict stratum 190/200, lower limit 0.910;
- random stratum 181/200, lower limit 0.856;
- by slot, procedure was lowest at 53/67, and the other slots lay between 0.92 and 1.00.

DR1 gives the decision at the second attempt to the first author. On 25 October 2026 the author chose to drop the procedure slot from the descriptive analyses and to keep every slot in the confirmatory set (`configs/dr1_decision.yaml`). The reason is that the confirmatory set consists of conflict atoms, whose stratum meets the threshold, and that a per-slot rule would discard almost all slots because the per-slot samples are small. Both measurements are reported in the paper, by stratum and by slot.

### 3.5 Matching quality (replaces HG3.7)

100 random attached pairs were checked: 90/100 correct, 95% CI [0.824, 0.951]. A and B agreed on 85/100 (κ 0.48). The registration sets no decision rule for this measure; it is reported.

### 3.6 Decoy plausibility and regeneration (Section 6.4; D53)

Decoys rated implausible were regenerated by `atom_flags.regenerate_decoy`. The rule first rounds the value to the granularity of the source; if that fails, it borrows a foreign value of another atom with the same kind, slot and unit. Each regenerated decoy was rated again under the same A/B/referee protocol.

The registration does not say what happens when a regenerated decoy is rated implausible again. The following operationalisation was recorded before the re-rating: the decoy is not regenerated a second time, and the atom has no decoy.

The regeneration rounds are applied in order (`data/interim/decoy_regenerated.jsonl`):

- In round 1, 241 decoys were regenerated (230 borrowed, 11 rounded), and for 33 atoms neither rule gave a valid decoy.
- In the first re-rating, 61 of 251 regenerated decoys were rated plausible (`review/qc/decoy_final.csv`; A–B κ 0.64).
- In the second re-rating, 1 of 32 was rated plausible (`review/qc/decoy2_final.csv`; κ 0.47).

A rating is applied only when it was given to the decoy the atom currently carries.

### 3.7 Effective date of guideline 162/2024 (D50)

The official PDF of 162/2024 leaves its number and signing date blank. Its atoms therefore use 22 January 2024 as an evidenced upper bound: the date the official hospital site published the document (`configs/valid_from_bounds.yaml`). The protocol's 19 January 2024 is not used, because no official source confirms it.

### 3.8 Code-filled fields

- 3,488 atoms of 9 guidelines lacked the `span_verified` flag, although the merge had verified them. The flag was set by code (`verify_atom`), and all 3,488 passed.
- `roundness_ok` is recomputed by code.
- `pilot` and `seed_row` are set by code from the re-find map (Section 2).

### 3.9 Matching sensitivity: an additional split (D47)

Besides the registered split, the analysis also reports, as additional and unregistered, pilot rows whose re-found main atom is another recommendation (`refind_mismatch`). The registered figure is unchanged.

### 3.10 Files hashed in the registration that changed

`prereg/analysis_plan/SHA256SUMS` lists 38 files. At the freeze, 5 differ from the registered hashes. None of them is confirmatory analysis code: `confirmatory.py`, `ltt.py`, `grade.py`, `normalize_vi.py`, `decoys.py` and `atom_flags.py` are unchanged.

| File | Change | New SHA-256 |
| --- | --- | --- |
| `src/vnsoc/schemas.py` | optional derived fields `k_foreign`, `us_unique`, `confirmatory_eligible` (D48) | `d53a37f3…61cb` |
| `src/vnsoc/match/review.py` | pair vetoes, context overlay, decoy regeneration applied after the decoy rule, `not_found` sampling guard (D47, D51, D53) | `b23b79b0…8e36` |
| `src/vnsoc/match/sensitivity.py` | additional `refind_mismatch` split (D47) | `abdf8d59…b733` |
| `tests/test_match_review.py` | tests for the above | `a49d074e…d736` |
| `configs/models.yaml` | quantisation fields filled for the laptop design (GGUF through Ollama; T5.0) | `b0104223…e00c` |

### 3.11 Other choices

- **Ollama updated itself** to 0.35.1 during T5.0 (D47). Automatic updates will be switched off before the main runs, and the version used is reported in the next addendum.
- **Pairs the code cannot compare** are not counterparts: same question but a different kind, unit or drug set (105 pairs, `review/matching/code_incompatible_pairs.csv`). They are reported as a coverage limitation.

## 4. What the author confirms

The author confirmed on 25 October 2026, in the project chat:

- the AI audits in place of HG3.5, HG3.6 and HG3.7;
- the absence of a clinician (HG3.9);
- the DR1 decision of Section 3.4;
- the deletion of the withdrawn first freeze (Section 1).

The second-coder check (HG3.13) is still open.
