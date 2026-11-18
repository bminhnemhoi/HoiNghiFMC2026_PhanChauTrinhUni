# Whose Standard of Care? — conflict set v1

This record contains structured guideline values, not guideline text. It lists recommendations in current diagnosis and treatment documents of the Vietnamese Ministry of Health (MoH) whose value conflicts with the value of a named foreign guideline. For each recommendation it gives:

- the foreign values;
- citations and versions;
- locations;
- the SHA-256 of each fetched page.

It also gives superseded MoH values and the decoy values used in the study.

It belongs to the study preregistered on OSF: https://osf.io/jcwkd (DOI 10.17605/OSF.IO/JCWKD), with Addenda 1–4. The study measures how three small open-weight language models (4-bit, served by Ollama with pinned versions and weights on one type of cloud GPU) answer these questions, and whether their non-MoH answers can be attributed to a named foreign guideline or to a superseded MoH version; two commercial models are evaluated in an exploratory arm (Addendum 4).

**What this record is not.** It does not contain the text of any MoH document or foreign guideline. Read the cited official sources for the text. The values were extracted and checked by AI agents under the protocol of Section 3.1 of the registration: two AI passes (the second reads the official page before the recorded values) and an AI referee. All passes are Claude agents, so they are separate but not independent checks. Two student co-authors are scheduled to check a sample by hand before the main analysis (Addendum 4); their results are not part of this record. **No clinician reviewed the values.** Errata found after the freeze are listed separately and never edited into this file. Do not use the record as clinical guidance.

## Files

| File | Content |
| --- | --- |
| `conflicts_v1.csv` | One row per conflict atom (752 atoms). |
| `foreign_values_v1.csv` | One row per attached foreign value (1,713 rows). |
| `provenance.json` | SHA-256 of the frozen study files (corpus manifest, atoms, questions, grader, conditions), the OSF registration, the addenda and the counts. |
| `.zenodo.json` | Record metadata. |
| `LICENSE-DATA.txt` | CC BY 4.0, for the data files. |
| `LICENSE-CODE.txt` | MIT, for code shipped with later versions. |

## Codebook — `conflicts_v1.csv`

| Column | Meaning |
| --- | --- |
| `atom_id` | Stable identifier of the recommendation ("atom"). |
| `moh_document`, `page`, `section_heading` | MoH decision or circular number, PDF page, and section path. Open the official PDF at this page to read the text. |
| `disease`, `condition`, `intervention`, `slot_type`, `value_kind`, `unit` | What the value is about. The slot is one of: dose, threshold, duration, schedule, first_line, target, classification or procedure. The kind is one of: num, bp, drugs, cat or schedule. |
| `population` | Population and setting attributes, as JSON. |
| `moh_values` | The current MoH value set, as JSON. Its items are `{lo, hi, unit, cmp}` for numbers, `{sys, dia}` for blood pressure, `{key_drugs}` for regimens, `{label}` for categories and `{seq, unit}` for schedules. |
| `superseded_values` | Values of the superseded MoH document, as JSON: `[{moh_document, values}]`. |
| `decoy`, `decoy_rule` | The decoy value: a value of the same kind that belongs to no recorded source. `decoy_rule` gives its origin: built by a registered rule (`mirror_arith`, `mirror_geom`, `mirror_far`), proposed by an AI agent (`agent_proposed`) or borrowed from another record (`borrowed`). `decoy_plausible` is the AI-audit rating. |
| `tolerance` | Matching tolerance computed by code, in the atom's unit. |
| `conflict_family`, `k_foreign` | Mechanical conflict family (the cluster unit of the analyses) and the number of distinct conflicting foreign values. |
| `confirmatory_eligible` | False when the atom restates another atom or the MoH document is internally inconsistent. |
| `grader_validation_excluded`, `pilot` | Atoms excluded from the confirmatory analyses (grader validation) or flagged as pilot atoms. |
| `valid_from`, `acuity`, `moh_scope` | Effective date, acuity surrogate, and whether the MoH lists a preferred, an acceptable or an exhaustive option set. |

## Codebook — `foreign_values_v1.csv`

| Column | Meaning |
| --- | --- |
| `atom_id` | The atom the value is attached to. |
| `record_id` | Identifier of the foreign value record. |
| `system` | US, EU_UK, WHO_global, WHO_WPRO, WHO_SEARO or OTHER. |
| `source`, `version_date`, `url`, `locator` | Citation of the foreign guideline, its version, where it was fetched, and where in it the value is. |
| `page_sha256`, `fetched_at` | SHA-256 and date of the fetched page, so the value can be re-checked. |
| `population_match` | Whether the foreign population matches the MoH population exactly or partially. |
| `values` | Structured value items, as above. |

## Licenses and citation

- **Data:** CC BY 4.0.
- **Code:** MIT.
- **Citation:** cite this record by its DOI (assigned by Zenodo on publication) together with the OSF registration.
- **Authors:** Binh Minh Ngo (corresponding; Faculty of Information Technology, Ton Duc Thang University), Binh Thong Ngo (Faculty of Medicine, Phan Chau Trinh University) and Tran Doan Mai Huong (Faculty of Odonto-Stomatology, Phan Chau Trinh University). All three are students.
