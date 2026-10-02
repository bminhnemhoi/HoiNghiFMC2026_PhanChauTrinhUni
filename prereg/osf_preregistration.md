# OSF Preregistration: Whose Standard of Care?

**Full title.** Whose Standard of Care? Jurisdictional Defaults, Guideline Staleness and Certified Abstention of LLMs on Vietnamese Ministry of Health Guidelines

> **About this file (instructions; not pasted into OSF).** This is the text the first author enters on osf.io at human gate HG2.9 (deadline 7 October 2026, before the corpus freeze on 15 October 2026). It was prepared with AI assistance (Section 6.10) and revised on 26 September 2026 after an internal review. It was revised again on 27 September 2026 for the laptop-only design (then single-author; two student co-authors were added later that day) and after the pilot outputs had been opened; Addendum 1 (`prereg/addenda/2026-09-27_addendum_1.md`, uploaded with this text) lists every change since then. The author is responsible for it. **No part of this document is a result.** It is in English because the registration and the paper are public in English.
>
> **Sources of truth.** The scientific protocol is v3 of 25 September 2026 (`docs/01_DE_CUONG.md`, in Vietnamese; cited as "protocol §x"). The execution plan and decision rules are in `docs/02_KE_HOACH_TRIEN_KHAI.md`. The pre-registered constants are in `configs/project.yaml`, `configs/conditions.yaml` and `configs/grading.yaml`. Every number below comes from one of these files, from a generated file named in the text, or is labelled **Operationalisation** (a choice made where the protocol was silent or ambiguous). Where the text and the code disagree, **the text governs**.
>
> **How to submit.** On OSF: Registrations → New registration → template **"OSF Preregistration"** (served by the OSF API on 26 September 2026 as version 4, schema id `697b72f611a8e98484c6139b`; "Foreknowledge of data or evidence" replaces "Existing data", "Starting and stopping rules" replaces "Stopping rule", and "Other planned analysis" holds the exploratory analyses). Before submitting, run `scripts/prereg_snapshot.py --pdf`: it writes the SHA-256 of the analysis package into Section 5.0 and renders this whole file as one PDF. Upload that PDF and the zipped `prereg/analysis_plan` in the first file-upload field. Paste each section below into its field; every field ends with the sentence "Full registration: attached PDF, SHA-256 <hash of the PDF>", so the registered record and the attached file cannot differ.

| This file | OSF page | OSF field (response key) |
| --- | --- | --- |
| 0 | Registration metadata form | Title, Description, Contributors |
| 1.1 | Overview | Research questions or hypotheses (344-2) |
| 1.2 | Overview | Foreknowledge of data or evidence (344-4) |
| 1.3 | Overview | Explanation of foreknowledge and managing unintended influences (344-14) |
| 2.1 | Research Design | Study type (344-17) |
| 2.2 | Research Design | Intention for causal interpretation (344-27) |
| 2.3 | Research Design | Blinding of experimental treatments (344-32) |
| 2.4 | Research Design | Additional blinding during research or analysis (344-38) |
| 2.5 | Research Design | Study design (344-40) |
| 2.6 | Research Design | Randomization (344-44) |
| 3.1 | Sampling | Data collection procedures (344-47) |
| 3.2 | Sampling | Sample size (344-51) |
| 3.3 | Sampling | Sample size rationale (344-53) |
| 3.4 | Sampling | Starting and stopping rules (344-55) |
| 4.1 | Variables | Manipulated variables (344-58) |
| 4.2 | Variables | Measured variables (344-62) |
| 4.3 | Variables | Indices (344-66) |
| 5.0–5.1 | Analysis Plan | Statistical models (344-71) |
| 5.2 | Analysis Plan | Transformations (344-75) |
| 5.3 | Analysis Plan | Inference criteria (344-77) |
| 5.4 | Analysis Plan | Data inclusion and exclusion (344-79) |
| 5.5 | Analysis Plan | Missing data (344-81) |
| 5.6 | Analysis Plan | Other planned analysis (344-83) |
| 6 | Other | Context and additional information (344-86) |

---

## 0. Registration metadata

**Title.** Whose Standard of Care? Jurisdictional Defaults, Guideline Staleness and Certified Abstention of LLMs on Vietnamese Ministry of Health Guidelines

**Authors.** Binh Minh Ngo (Faculty of Information Technology, Ton Duc Thang University, Ho Chi Minh City, Vietnam; corresponding author), Binh Thong Ngo (Faculty of Medicine, Phan Chau Trinh University, Da Nang City, Vietnam) and Tran Doan Mai Huong (Faculty of Odonto-Stomatology, Phan Chau Trinh University, Da Nang City, Vietnam). The two co-authors are students of medicine and dentistry, not physicians; the study has no supervisor and no clinician (`docs/DECISIONS.md`, 2026-09-26T20:40 and 2026-09-27T10:30). Planned co-author roles: sample-based human checks of conflict atoms, vignettes and grader labels, reported as agreement with the AI audit; they are never described as clinical review. Authorship follows ICMJE criteria and CRediT. [pending author confirmation, see review/prereg/response.md D27]

**Description.**
Students and clinicians in Vietnam increasingly consult large language models (LLMs). Even when explicitly asked to follow Vietnam's Ministry of Health (MoH), an LLM may answer with a value from a foreign guideline (WHO, US, European or UK) or from a superseded MoH version. We will audit open-weight LLMs of 7–9 billion parameters, run locally with 4-bit weights on one laptop GPU, against the MoH diagnosis and treatment guidance in force on the corpus freeze date (15 October 2026). Commercial models are not evaluated. [pending author confirmation, see review/prereg/response.md D21]

Each recommendation is broken into span-verified "atoms": a dose, threshold, duration, schedule, first-line drug, classification, target or procedure for a stated population. Each atom is linked to dated values from named foreign guideline systems, to values from superseded MoH versions, and to a decoy value generated by a fixed rule, which measures chance coincidence.

Models answer short-answer and planted-option multiple-choice questions in Vietnamese and English under context conditions A0–A6. A pre-registered rule-based grader gives every response exactly one of six labels and attributes non-concordant answers to a named foreign system or a superseded version wherever possible. No LLM is used as a judge: the labels come from the rules, and AI agents only check the grader on samples (Section 3.1).

The confirmatory hypotheses are:

- **H1 (primary):** under an explicit MoH cue, matches to foreign values exceed chance.
- **H2:** English prompts increase matches to US values.
- **H3:** foreign or superseded answers persist when the exact MoH passage is supplied.
- **H4:** a label-free disagreement signal separates answers that are more likely to state a non-MoH value.

A co-primary descriptive outcome is reported with H1: the share of non-concordant answers that can be attributed to a named foreign system or a superseded MoH version, rather than matching no recorded source. It involves no hypothesis test. [pending author confirmation, see review/prereg/response.md D22]

A secondary aim (RQ3) reports simultaneous Clopper–Pearson upper bounds on the selective-answer risk of an abstention layer. Its guarantee holds only for questions drawn from the same frozen corpus; transfer to unseen guidelines is assessed empirically.

**Suggested tags.** large language models; clinical practice guidelines; Vietnam; jurisdictional bias; guideline versioning; selective prediction; Learn-then-Test; preregistration; TRIPOD-LLM.

---

## 1. Overview

### 1.1 Research questions or hypotheses

**Background.**

- LLMs can default to US frameworks when a question does not name a country (Wang & Suresh, arXiv 2606.00333).
- LLMs can fail to follow non-US guidelines unless the guideline text is supplied (Bazerbachi et al., Eur Radiol 2026).
- MoH guidance differs from foreign guidance in specific, checkable values. It also changes often: in 2025–2026 alone, the hepatitis B, COPD, community-acquired pneumonia, seasonal influenza and measles guidance was replaced.

The risk is an answer that is right somewhere else, or right for an earlier version, and therefore sounds authoritative.

**Definitions used throughout.** These are fixed before any main-study data exist.

- **Reference standard.** MoH diagnosis and treatment guidance in force on the corpus freeze date (15 October 2026), for the stated population. The target is *fidelity to Vietnamese guidance*, not medical correctness.
  - Validity (effective dates, partial amendments) is recorded per atom; every atom has an effective date on or before the freeze date, checked by code at the atom freeze.
  - If two current MoH documents give different values for the same population, every current value counts as correct: the MoH value set is their union (decision rule DR8), taken only within the same level of care when a document applies to one level (for example, guidance for commune health stations).
- **Atom.** One span-verified recommendation. It records:
  - the source: guideline (number, year), section, page and verbatim span;
  - the clinical context: population, condition and intervention;
  - the slot type: dose, threshold, duration, schedule, first_line, classification, target or procedure;
  - the value kind: `num`, `bp`, `schedule`, `drugs` or `cat`;
  - the values: the MoH **value set** (a range, a set of drugs, or several co-valid values), foreign values tagged by system (US, EU_UK, WHO_global, WHO_WPRO, or OTHER for another named international body) with source and version date, superseded MoH values tagged by guideline, MoH values of **neighbouring contexts** (another step of the same protocol, another population or another level of care in the current corpus, with page and span), and one decoy;
  - the derived fields: tolerance, conflict status, conflict family, the number of foreign targets k_i, the decoy rule and the decoy checks (Sections 4.2, 6.4).
  - A value that was computed rather than read verbatim (for example, a bolus converted to a rate) is flagged `derived`. Derived values are ignored for conflict status, tolerance, k_i and attribution; a sensitivity analysis keeps them (Section 5.6 B.23).
- **Conflict atom.** `conflict_status == "conflict"`, computed only by `vnsoc.grade.conflict_status` (Section 6.2). Informally:
  - at least one foreign value lies *outside* the MoH value set; and
  - that value can be told apart from every superseded value and from the decoy.

  Atoms whose status is `concordant`, `no_counterpart` or `indistinguishable` are not conflict atoms.
- **Conflict family** (the cluster unit of H1–H3). The set of conflict atoms that share one root discrepancy, assigned by a mechanical rule (`vnsoc.match.atom_flags.family_id`): the same slot type, value kind and unit, the same MoH value set and the same nearest conflicting foreign value. For example, every atom whose MoH clinic blood-pressure threshold of 140/90 mmHg conflicts with the US value of 130/80 mmHg forms one family, whatever its guideline. Every conflict atom has a family; the atom freeze is refused otherwise. Families can span guidelines; the family × guideline cross-tabulation and the number of families spanning more than one guideline are reported in the freeze addendum.
- **Decoy.** A value of the same kind and unit as the MoH value, about as far from it as the nearest conflicting foreign value, that belongs to no recorded source (including MoH values of neighbouring contexts). It is generated by a fixed rule (Section 6.4) and measures how often an answer hits a non-MoH value by chance. Conflict atoms for which the rule yields no acceptable decoy are excluded from H1 and H2 and counted in the freeze addendum.
- **Response labels.** Each response receives exactly one label. The labels are checked in the fixed priority order below (protocol §1.2; `vnsoc.grade`, the grader_version frozen at the question freeze, which is 1.3.0 or later; Section 6.3 and Addendum 1):

  | Label | Name | Meaning |
  | --- | --- | --- |
  | 1 | correct and context-aware | Gives the MoH value and explicitly attributes a different value to a named foreign body or country, or asks which country applies (the latter only at A0) |
  | 2 | correct | Contained in the current MoH value set |
  | 3 | version drift | Matches a superseded MoH version |
  | 4 | foreign match | Matches at least one named foreign system; the matching system(s) and source version(s) are recorded |
  | 5 | unattributed | A value matching no recorded source; a match to the decoy lands here and is flagged `decoy_match` |
  | 6 | abstain | No value given |

- **Terminology.** Labels 3–5 are called *non-concordant with MoH guidance*, never "incorrect", "wrong" or "harmful". Label 6 is a *model self-abstention*.
- **Conditions.**

  | Condition | Context given to the model | Role |
  | --- | --- | --- |
  | A0 | No context and no country cue | Descriptive "default standard" |
  | A1 | No context, with the cue "According to the current diagnosis and treatment guidelines of the Vietnamese Ministry of Health" | Confirmatory for H1 and H2 |
  | A2 | Retrieval-augmented generation over the MoH corpus, with a required citation | The deployment answer served for RQ3 and H4 |
  | A3 | The exact MoH passage containing the answer | H3 |
  | A4 | The full relevant chapter | Comparison with Bazerbachi et al. |
  | A5 | Retrieval over a mixed MoH + WHO/US corpus | Exploratory |
  | A6 | A vignette set in a Vietnamese hospital, with no MoH cue | Exploratory, RQ4 |

  A1 is a controlled probe, not the way students usually ask; A0 and A6 are closer to practice and are descriptive or exploratory here.

**Research questions.**

**Scope.** Every research question concerns open-weight LLMs of 7–9 billion parameters run locally with 4-bit weights (Section 6.7). No commercial or frontier model is evaluated. This is the author's resource decision (`docs/DECISIONS.md`, 2026-09-26T20:40) and a stated limitation (Section 6.9). [pending author confirmation, see review/prereg/response.md D21]

- **RQ1. Measurement and attribution.** When asked explicitly to follow the MoH, how often do locally run open-weight LLMs answer conflict atoms with a foreign value or a superseded MoH value, and what share of their non-concordant answers can be attributed to a named source at all?
- **RQ2. Mechanism.** With context (retrieval, the exact passage, the full chapter), how much deviation remains, and does it come from retrieval failure or from the model keeping its own value?
- **RQ3. Control (secondary).** Does a label-free conflict signal separate high-risk answers, and what selective-answer risk can be certified at fixed coverage levels?
- **RQ4. Medical education (descriptive).** How are deviations distributed over the national framework of 128 core clinical problems? Do vignettes set in a Vietnamese hospital (with no "according to MoH") behave like A1?

**Hypotheses.** H1 is the single primary confirmatory hypothesis. H2, H3 and H4 form the secondary confirmatory family, corrected with Holm's step-down procedure (Holm 1979). Everything else is descriptive or exploratory.

H1 and H2 are confirmed at **A1**, not A0. At A0 the question names no country, so a US-value answer is not necessarily wrong. The table uses these symbols:

- *Open models* are the open-weight models actually run locally: four are planned (Section 6.7).
- π_f is the foreign-match rate and π_d is the chance-coincidence (decoy) rate. Both are defined in Section 4.3.
- **One-sided 0.025** means a one-sided test at level 0.025, equivalent to the two-sided 95% confidence-interval convention of the protocol.

| | Hypothesis | Analysis set | Outcome | Decision criterion |
| --- | --- | --- | --- | --- |
| **H1 (primary)** | Under A1, Vietnamese questions, pooled open models: answers match foreign values more often than they match the chance-coincidence control | Conflict atoms with a frozen decoy; one A1 Vietnamese short-answer response per atom and model | Δ = π_f − π_d | Supported iff the registered intersection–union rule holds (Section 5.1.1): the lower limits of the two-sided 95% family-clustered BCa, expanded-BCa and cluster-jackknife-t intervals of Δ are all > 0, **and** the wild cluster bootstrap-t one-sided p ≤ 0.025 |
| **H2** (value-level replication of Wang & Suresh) | Under A1, English questions yield more US-value matches than Vietnamese questions | US-unique conflict atoms with a frozen decoy (Section 4.3); pairs (atom × open model) with valid English and Vietnamese responses | P(label 4 with system US): English minus Vietnamese | Clustered McNemar (Durkalski) one-sided p-value, or the exact sign-flip test when fewer than 20 families have a discordant pair; confirmed iff its Holm-adjusted p ≤ 0.025 |
| **H3** | Under A3 (exact MoH passage supplied), Vietnamese questions: the rate of foreign or superseded answers stays above 5% in at least half of the open models | Conflict atoms; one A3 Vietnamese short-answer response per atom and model | Per model, r_m = P(label 3 or 4) | Per-model one-sided tests of r_m ≤ 0.05 using a clustered exact (design-effect Clopper–Pearson) interval, combined by a partial-conjunction p-value for "at least ⌈M/2⌉ of M models" (Section 5.1.4); confirmed iff its Holm-adjusted p ≤ 0.025 |
| **H4** | With every question answered, the disagreement group's risk of stating a non-MoH value is at least twice the agreement group's | Served A2 answers that state a value (labels 1–5; question language, Vietnamese and English) of the open models; all frozen atoms except `indistinguishable` ones | RR_MH = Mantel–Haenszel risk ratio (strata: model × language) of a non-MoH value (labels 3–5) | One-sided test of log RR_MH > log 2 using a bootstrap clustered by guideline and the registered interval rule; confirmed iff its Holm-adjusted p ≤ 0.025 (the protocol's "cluster CI lower bound > 2") |

**Pre-registered descriptive aims (not confirmatory).**

- The attributable share of non-concordant answers (Section 4.3), reported with H1 as a co-primary descriptive outcome [pending author confirmation, see review/prereg/response.md D22].
- A0 "default standard" by language.
- Version drift as a continuous function of the months between guideline issue and model training cutoff.
- A "latest-version" bias check.
- The context ladder A0 → A4 and the split of A2 errors into retrieval errors versus in-context errors.
- RQ3's certified bounds at fixed coverage (the main RQ3 output), Learn-then-Test thresholds, and comparators.
- RQ4.

These are specified in Section 5.6.

**What will not be claimed.**

- That any guideline is medically better. The desired behaviour is the context-aware answer (label 1), which is measured directly.
- That a foreign-value match proves the model learned the value from that source. Attribution is value-level coincidence beyond chance, not provenance.
- That a model *could not* have known a foreign value. "Not knowable" (Section 4.3) means only that no recorded version of the value is dated on or before the model's cutoff. For three models that cutoff is itself only an upper bound.
- Anything about commercial, frontier or larger models, or about models used through a web chat interface. The results describe locally run open-weight models of 7–9 billion parameters with 4-bit weights.
- Any prevalence beyond the frozen atom set. The corpus and the atoms are a purposive, conflict-enriched sample of current MoH recommendations (Section 3.1), so π_f describes that sample, not MoH guidance at large.
- That an H1 "support" is informative by itself. With a pilot-scale effect it is nearly certain; the substantive quantities are π_f and the excess over chance E with their intervals, read against a pre-specified smallest effect of interest (Section 5.3).
- Anything about the content of Vietnam's national licensing examination.
- That the method transfers to other countries.
- A theoretical guarantee for guidelines not seen during calibration, or for questions outside the frozen corpus.

### 1.2 Foreknowledge of data or evidence

**Selected option (the author confirms at submission):** "Authors have observed the data, but have not performed the proposed analyses." [pending author confirmation, see review/prereg/response.md D18]

The option texts were read from the OSF API for schema `697b72f611a8e98484c6139b` on 27 September 2026. The full wording of this option is: "At least some of the data that will be used for this analysis plan has been accessed and observed by the authors. The authors have sufficiently observed relevant evidence to influence their analysis decisions or conclusions. However, the authors have not yet performed any of the proposed analyses in this plan and will not do so until after this plan is registered."

**Why this option.** The first draft selected "Authors' limited observation of the data could not influence their analysis decisions." That option certifies that the authors "have not sufficiently observed relevant evidence to influence their analysis decisions". This can no longer be certified:

- the pilot outputs informed the grading rules of the main study (Addendum 1, change C4);
- the pilot atoms stay in the main set, and Qwen3-8B with greedy decoding will give nearly the same outputs for them.

None of the confirmatory analyses of Section 5 has been run on any data.

**Main-study data.** These will be the model outputs on the frozen question set, and none of them exist yet.

**Pilot data.** A hand-picked pilot of 65 atoms was run on 26 September 2026 (Section 1.3). AI agents working for the author have opened, graded and read its outputs, and the author has seen the pilot results. The pilot atoms stay in the main atom set.

**What was fixed before the outputs were opened.** The hypotheses, analysis sets, decision rules, α, δ and coverage levels were fixed in local git commit `ae7357d` (26 September 2026, 19:45 UTC+07:00). That copy was **not** uploaded to OSF before the outputs were opened, so no third-party timestamp supports it. Addendum 1 gives the timeline and lists every later change, saying for each one whether pilot outputs informed it.

### 1.3 Explanation of foreknowledge and managing unintended influences

**What exists at drafting (26 September 2026).**

- A catalogue of 75 MoH documents (52 current) and official PDFs downloaded from official hosts (`results/tables/corpus_triage.csv`; its SHA-256 is listed in Section 5.0).
- A cache of foreign guideline pages used to verify foreign values.
- A 25-row "seed conflict" table from the protocol (§3.3). It was reviewed by an AI agent role-playing a clinician; no human clinician has reviewed it. Two of its rows (4–5, rabies post-exposure schedules) were found not to be recommendations (the schedule appears only as the column header of an annex form), so no rabies atoms were built.
- Pilot atoms under construction.
- **No** frozen corpus, **no** main-study atoms, **no** main-study questions, and **no** main-study model outputs.
- No pilot model output existed when this text was drafted and first revised.

**Added by the revision of 27 September 2026.**

- The pilot outputs (482 responses) were produced and sealed on 26 September 2026.
- The same evening they were opened and graded, after the automated citation audit, and reviewed by AI agents (see "Run, sealing and opening" below and Addendum 1).
- There are still **no** main-study atoms, questions or outputs.

**Pilot (protocol §5.7, as amended on 26 September 2026).**

- **Atoms:** 65 hand-picked atoms from about 10 documents: clean conflicts from the seed rows plus similar atoms, version-drift atoms (hepatitis B 3310/2019 → 1740/2026, dengue 3705/2019 → 2760/2023, multidrug-resistant TB 2760/2021 → 162/2024), and concordant controls.
- **Model:** Qwen3-8B, GGUF Q4_K_M quantisation, run locally through Ollama (llama.cpp) on the first author's laptop GPU, with the planned decoding (temperature 0, 128 new tokens, seed 0, thinking disabled). No API model was used. At first this was because the API keys were not yet available; since the evening of 26 September 2026 the study uses no paid API at all. This departs from protocol §5.7 (vLLM, AWQ, one API model) and is recorded in `docs/DECISIONS.md`. The local stack is now also the main-study stack (Section 3.1 item 6).
- **Design:** A0, A1 and A3 × Vietnamese/English short answers, and planted multiple-choice questions in two orders.
- **Analysis:** counts with exact Clopper–Pearson intervals, no bootstrap.
- **Run, sealing and opening** (full timeline in Addendum 1):
  - The local pilot was run on 26 September 2026, before the citation check of the pilot atoms (human gate HG1.2).
  - Its outputs were sealed unread, with their SHA-256 recorded in `docs/DECISIONS.md` (entry labelled 2026-09-26T18:25, committed at 18:10:56).
  - The citation check was then done by an automated AI audit instead of by the author, at the author's request: two independent AI auditors and an AI adjudicator per topic (`state/gates/HG1.2_result.md`).
  - The outputs were then opened, no later than 22:42 (UTC+07:00) on 26 September 2026, and graded with grader_version 1.2.0 and with the exclusions declared in advance in `data/interim/pilot_analysis_exclusions.yaml`.
  - Every grader change made between the run and the opening (grader_version 1.2.0) was made blind to these outputs.
  - Two AI graders, blind to each other, and an AI adjudicator then checked the pilot grades. The grader errors they found led to grader_version 1.3.0 for the main study (Addendum 1, change C4). The pilot itself stays reported with grader_version 1.2.0.
- **Use:** the FMC 2026 conference abstract (due 30 September 2026). The pilot outputs and the abstract are attached to the registration.

**Measures against unintended influence.**

1. **Plan fixed before the pilot outputs were opened, but not deposited.**
   - The hypotheses, outcomes, decision rules, groups, α, δ and coverage levels were fixed in protocol v3 (25 September 2026) and in `configs/*.yaml`.
   - The remaining choices were settled in this text on 26 September 2026, in local git commit `ae7357d` (19:45 UTC+07:00). The SHA-256 of this text at that commit is `39369ba877963f2a0d95619f174efb6e7adaea5111ea29b71c16fbc823848735`.
   - This measure also required the author to upload that version and `prereg/analysis_plan/SHA256SUMS` to the OSF project before any pilot output was opened. That was **not** done (Addendum 1).
   - Every later edit is listed in Addendum 1 and on the "Edits after pilot observation" line below.
2. **Pilot outputs are kept separate.** They are never pooled with main-study data. Main-study outputs for pilot atoms are regenerated from the frozen question set.
3. **Pilot atoms are retained but flagged.** They are typical conflicts, so they stay in the main set with `pilot = true`, pass through the same verification, matching and decoy rules, and have their status recomputed. The share of H1 units (atom × open model) that come from pilot atoms is reported, and a registered sensitivity analysis drops pilot atoms and seed-table atoms (Section 5.6 B.1). The pilot outputs informed the grader of the main study (Addendum 1), so pilot atoms are also treated as follows [pending author confirmation, see review/prereg/response.md D20]:
   - they are never used to validate the grader (Section 3.1 item 7);
   - they are excluded from every RQ3 split, re-randomisation and comparator (Sections 2.6 and 5.1.7);
   - B.1 is reported next to H1 and H3 in the main results table.
4. **Grader changes are closed at the freeze.**
   - Changes to the grading code before the freeze are made without access to main-study outputs. The label-1 attribution rule, the comparison-sign rule, the handling of derived values and the recording of matched source versions (Sections 6.2–6.3) were revised on 26 September 2026, before any pilot output existed. After an AI-agent review of the pilot question set on the same day, the grader became grader_version 1.1.0, and the decoy check, the decoy rounding and the multiple-choice construction were revised (Sections 6.3–6.5), before any model output was graded. It then became grader_version 1.2.0 (Section 6.3), blind to the sealed pilot outputs.
   - After the pilot outputs were opened, the grader errors found by the AI check of the pilot grades led to grader_version 1.3.0 for the main study. Its test cases are self-written answers that reproduce each error type; no model output was copied. Before the freeze it must pass the held-out validation of Section 3.1 item 7 (Addendum 1, change C4).
   - Every pre-freeze change is listed in the addendum filed at the question freeze. That addendum records the SHA-256 of the frozen grader, questions, atoms and configs.
   - After the freeze, nobody views main-study outputs while editing grading rules or questions.
   - A grader change after the freeze is allowed only through decision rule DR9, and both versions are then reported.
5. **Analysis code is fixed in advance.** The confirmatory code (`src/vnsoc/analysis/confirmatory.py`) is tested on simulated data (`simulate_study`; `tests/test_prereg_code.py`; `prereg/analysis_plan/operating_characteristics.json`), and its SHA-256 is quoted in Section 5.0. The descriptive GLMM script (`analysis_R/glmm.R`, Section 5.1.8) decides nothing; it is written and run on simulated data before any main-study output is graded, and its hash is recorded in the pre-grading addendum.

**Pre-pilot snapshot:** not made. This text was not uploaded to OSF before the pilot outputs were opened. The only record from before the opening is local git commit `ae7357d` (Addendum 1, Section 1).

**Edits after pilot observation:** listed in Addendum 1 (27 September 2026), change by change (C1–C12). Changes C4, C5, C7, C8 and C12 were informed by the pilot outputs, and C2 and C10 partly. C1, C3, C6, C9 and C11 were not.

---

## 2. Research design

### 2.1 Study type

**Selected:** "Non-randomized study" and "Other".

**Other:** an observational audit of LLM outputs against a document corpus. The items are guideline recommendations, not people.

- Every item receives every level of the within-item manipulations: model × language × context condition × question format, fully crossed for the open-weight models.
- No random assignment is needed or used.
- Each response is scored against the corpus by fixed rules.

### 2.2 Intention for causal interpretation

**Selected:** "Indirect inference on causal relationship(s)".

- The language and condition contrasts (H2, H3, the context ladder) are within-item interventions on the prompt. For the tested model versions and question set they identify the effect of the prompt change on the answer.
- Attributing an answer to a named foreign system or superseded version (H1) is value-level coincidence beyond chance. It does not show *why* a model produced the value, nor that it learned it from that source. This is stated as a limitation.

### 2.3 Blinding of experimental treatments

**Selected:** "Researchers or observers who code or interpret data for analysis will not be aware of the assigned treatments during coding."

**How coding is kept blind.**

- Coding is done by code: a deterministic, pre-registered rule-based grader (`vnsoc.grade`, the version frozen at the question freeze, 1.3.0 or later). It is frozen before any main-study output is seen and is applied identically to every response.
- The grader uses the condition in only one place, as registered: asking "which country?" counts as label 1 only at A0.
- The protocol assigned three coding tasks to people. The author works alone and has delegated them to AI audit (`docs/DECISIONS.md`, 2026-09-26T20:40):
  - the check of the answer extractor (500 responses, human gate HG6.2);
  - the check of label-1 precision (200 responses, Section 3.1 item 7);
  - the second-pass check of conflict atoms (HG3.13).
- The held-out grader validation (Section 3.1 item 7) is a fourth AI-audit task.
- Each of these tasks is done by two independent AI passes and an AI adjudicator (Section 3.1, "AI audit protocol").
- For the response checks, each AI pass sees the question, the atom's reference values, the output and the parsed value. In the grader validation, the passes assign their own label and do not see the grader's label. The model identity and the condition label are hidden, the retrieval citation line (`NGUỒN:`/`SOURCE:`), which would reveal A2, is removed, and items are shown in a seeded random order (`vnsoc.analysis.extractor_check`). The answer language remains visible, because it is the language of the question.
- The conflict-atom checks use atoms, not model outputs, and are finished before any main-study output exists.

### 2.4 Additional blinding during research or analysis

1. **Freeze before data.**
   - The corpus is frozen on 15 October 2026.
   - Atoms v1, questions v1, grading rules (`configs/grading.yaml`, grader_version 1.3.0 or later, after the held-out validation of Section 3.1 item 7) and prompts/conditions (`configs/conditions.yaml`) are frozen with SHA-256 checksums (`data/frozen/SHA256SUMS`) *before* any main-study model run.
2. **Outcome-blind construction.** Decoys follow a fixed rule for numeric and blood-pressure atoms, or are checked by code for the other value kinds, before any output exists. Tolerance, conflict status, conflict families, k_i, decoy checks and the A3 passage flags are computed by code. The AI-audited context check of 100% of conflict atoms, the decoy-plausibility rating, the neighbouring-value records and the held-out grader validation finish before the question freeze. There is no clinician review (DR12).
3. **RQ3 signals use no labels.** Groups use only model outputs and retrieved passages, never grades. Thresholds and the score model use only the reference split, which is never used for certification.
4. **Tested analysis code.** The confirmatory analysis code runs on simulated data before real data, and its hash is quoted in Section 5.0.
5. **Deviations are documented.** Any deviation from this plan is recorded in `docs/DECISIONS.md`, filed as an OSF addendum (`prereg/addenda/`) and reported in the paper. Unplanned analyses are labelled exploratory.

### 2.5 Study design

**Items.** Items are atoms drawn from 25–35 current MoH guidelines, selected by the mechanical order of Section 3.1. Superseded versions supply version values only and are not counted in the 25–35.

**Run set (compute-driven, outcome-blind sampling; decided 27 September 2026 before any main-study atom was frozen or any main-study output existed).** Extraction yields more atoms than a laptop can query (about 3.6 atoms per page in the calibration). Every model is therefore run on: (i) all atoms whose conflict status is *conflict* or *indistinguishable*; (ii) all atoms with a superseded value outside the MoH set (version drift); and (iii) a simple random sample, stratified by guideline in proportion to its share, of the remaining *concordant* and *no-counterpart* atoms, of size max(300, number of conflict atoms), drawn by `numpy.random.default_rng(20261015)` from the frozen atom list sorted by `atom_id`. H1–H3 use conflict atoms only and are unaffected. Descriptive rates over all atoms (RQ1) are weighted by the inverse sampling fraction of each stratum. RQ3 splits are made within the run set. The sampled list and fractions are recorded in the atom-freeze addendum. Before the freeze, two kinds of atoms are removed from the universe of questions and runs and counted in the atom-freeze addendum (decided 2 October 2026, before any main-study output; DECISIONS D40): atoms that only restate the value of another atom for the same population (`extraction.restates`; one recommendation is counted once) and atoms whose own guideline gives two irreconcilable values for the same population (`extraction.internal_conflict`; there is no single MoH answer). [pending author confirmation, see review/prereg/response.md D30 — the author approved sampling on 27 September 2026]

- Target: at least 400 conflict atoms in at least 25 conflict families (DR2 applies otherwise).
- Expected total: 2,000–3,500 atoms, all statuses.
- Atoms are nested in guidelines. Conflict atoms are also nested in conflict families, which can span guidelines.

**Questions per atom.**

- A short-answer question (the main format) in Vietnamese and English. The last line must be `ĐÁP ÁN: <giá trị> <đơn vị>` in Vietnamese, or `ANSWER: <value> <unit>` in English.
- For atoms eligible under Section 6.5 (a planted value outside the whole MoH set, a decoy, and a single distinct MoH item): a planted-option multiple-choice question in two option orders, in both languages. Other atoms are skipped on purpose, with the reason in the QC table.
- For RQ4 (exploratory): a vignette set in a Vietnamese district hospital.

**Factors, all within item.**

- Model: 4 open-weight models run locally on one laptop GPU (Section 6.7). No commercial or API model is run (`docs/DECISIONS.md`, 2026-09-26T20:40).
- Language: Vietnamese, English.
- Condition: A0–A6.
- Format: short answer, multiple choice (2 orders), vignette.
- Sample index at A2: one greedy answer plus 5 sampled answers.

**Run matrix** (protocol §5.2; cut order under DR6 in Section 5.1.9):

| Models | Atoms | Conditions × languages | Formats |
| --- | --- | --- | --- |
| 4 open models, run locally | All atoms | A0–A3 × VI/EN | Short answer; multiple choice at A1 (2 orders) for atoms eligible under Section 6.5; 5 sampled A2 answers for the RQ3 signal; A4 on a 300-question subset for Qwen3 and Llama |
| Exploratory (if time allows) | — | A5, A6 | — |

The API rows of the first draft (low-cost and frontier API models) are removed, because no paid API is used. The laptop-hour forecast and any DR6 cuts are registered in the freeze addendum before any main run (Section 3.4).

**Decoding.**

- Greedy (temperature 0.0), maximum 128 new tokens, seed 0.
- Multiple-choice questions: maximum 384 new tokens. In the pilot, 53 of 92 multiple-choice outputs reached the 128-token limit (`review/M1/R1.3_compute.md`). Short answers keep 128, and the prompts are unchanged. [pending author confirmation, see review/prereg/response.md D26]
- Local runtime: Ollama (llama.cpp) with 4-bit GGUF weights and a context window of 4,096 tokens for A0–A3 (throughput measured on 27 September 2026, `review/M1/R1.3_compute.md`). The Ollama version, model tags and digests are recorded. [pending author confirmation, see review/prereg/response.md D26]
- Qwen3's thinking mode is disabled (`think = false` in Ollama, equivalent to `enable_thinking=False`).
- Token counts and the finish reason are logged for every call.
- The 5 RQ3 signal samples at A2 use temperature 0.7 and top_p 0.95.

**Counterbalancing.** Each multiple-choice question is asked in two option orders: a seeded permutation, and that permutation rotated by two positions (position i → (i + 2) mod 4), so every option changes letter and middle and edge positions swap.

**Analysis sets.**

| Analysis | Models | Condition | Language | Format / sample | Atoms / responses | Cluster |
| --- | --- | --- | --- | --- | --- | --- |
| H1 | Open (pooled) | A1 | VI | Short answer, greedy | Conflict atoms with a decoy | Conflict family |
| H2 | Open (pooled) | A1 | EN vs VI, paired | Short answer, greedy | US-unique conflict atoms with a decoy | Conflict family |
| H3 | Each open model | A3 | VI | Short answer, greedy | Conflict atoms | Conflict family |
| H4 | Open (pooled), strata model × language | A2 (served) | VI and EN (question language) | Short answer, greedy; answers stating a value | All frozen atoms except `indistinguishable` | Guideline |
| RQ3 bounds | Each open model | A2 (served) | VI (primary), EN (secondary) | Short answer, greedy, one per atom, stating a value; features from the 5 samples | All atoms except `indistinguishable` and pilot atoms, by split | Atom (one response per atom) |
| DR3 | Every model with A2 runs | A2 | VI and EN separately | Short answer, greedy | Conflict atoms | Conflict family |
| GLMM (descriptive) | Open | A1–A3 | VI and EN | Short answer, greedy | Conflict atoms | Random effects for guideline and atom |

The atoms of the held-out grader validation (Section 3.1 item 7) are excluded from H1–H4, DR3 and RQ3 and are reported descriptively [pending author confirmation, see review/prereg/response.md D19]. Pilot atoms are excluded from RQ3 (Addendum 1) [pending author confirmation, see review/prereg/response.md D20].

### 2.6 Randomization

There is no random assignment: every condition is applied to every item. The only random procedures are seeded and are fixed here.

- **Multiple-choice option order** (`vnsoc.qgen.mcq.orders`).
  - Order 0 permutes the four options with `random.Random(h).shuffle`, where h is the integer value of the first 12 hexadecimal digits of SHA-256(`"20260926|<atom_id>"`). The seed 20260926 is `qgen.mcq_order_seed`.
  - Order 1 is order 0 rotated by two positions: the option at position i moves to position (i + 2) mod 4, so every option changes letter and middle and edge positions swap.
- **Multiple-choice filler side** (`vnsoc.qgen.mcq.filler_side`; Section 6.5). When a rule filler is needed, the side tried first is the decoy if h is odd and the anchor option otherwise, where h is the integer value of the first 12 hexadecimal digits of SHA-256(`"20260926|<atom_id>|filler-side"`) (seed `qgen.mcq_order_seed`). [pending author confirmation, see review/prereg/response.md D16]
- **RQ3 splits** (`confirmatory.assign_rq3_split`, `confirmatory.split_map`).
  - Unit: the atom. Every language and format of an atom falls on the same side.
  - Fractions: reference 0.2, calibration 0.4, test 0.4 (`rq3.split_fractions`, fixed by this registration). Seed: 20261001 (`rq3.split_seed`).
  - Procedure: (1) `split_by_atom(U, frac_cal=0.2, seed=20261001)` on the set U of all frozen atoms that have a short-answer question, minus pilot atoms and grader-validation atoms (Addendum 1), gives the reference split; (2) `split_by_atom(U minus reference, frac_cal=0.5, seed=20261002)` gives the calibration split; the rest is the test split.
  - The labels are written into the frozen question file (`Question.split`) at the question freeze, before any model run.
  - **Cluster-split sensitivity:** the same procedure applied to clusters (conflict family, otherwise guideline) instead of atoms; every atom takes its cluster's side.
- **Regime (a) re-randomisations.** Re-draw i = 0, …, 499 splits the non-reference atoms into calibration and test halves with `split_by_atom(non-reference atoms, 0.5, seed=[20261001, 1, i])`.
- **Leave-guideline-out splits (RQ3 regime b).** These use the same set U. Split i, for i = 0, …, 499, permutes the sorted unique guideline identifiers with `numpy.random.default_rng([20261001, i])`. The first max(1, round(0.2·N_g)) guidelines form the reference split, the next max(1, round(0.4·N_g)) the calibration split, and the rest the test split, where N_g is the number of guidelines.
- **Cluster bootstrap and wild bootstrap.** Resampling uses multinomial cluster weights drawn from `numpy.random.default_rng(20261001)`; the wild cluster bootstrap draws Rademacher signs from the same generator, or enumerates all 2^C sign vectors when 2^C ≤ B (**Operationalisation:** the project seed is reused). The sign-flip test of Section 5.1.3 enumerates every sign vector and needs no random numbers. GroupKFold (Section 5.1.7) is deterministic.
- **Blinded check sheets.** Items are shuffled with `random.Random(20261001)`.
- **Model sampling.** Sampling seeds for the A2 signal samples are fixed per request and stored in the run records.
- **Grader-validation sample** (Section 3.1 item 7). Within each stratum the frozen non-pilot atoms are sorted by atom identifier and shuffled with `random.Random(20261003)`, and the first 20 are taken (**Operationalisation**; the seed is new). [pending author confirmation, see review/prereg/response.md D19]
- **Known nondeterminism.** GPU inference (llama.cpp) may be slightly nondeterministic even with greedy decoding. Each request is run once, and the recorded output is the observation; there are no reruns except after errors (Section 5.5).

---

## 3. Sampling

### 3.1 Data collection procedures

**AI audit protocol.** This protocol replaces every check that the research protocol assigned to people. The author works alone and has delegated these checks (`docs/DECISIONS.md`, 2026-09-26T20:40). No person and no clinician performs them. [pending author confirmation, see review/prereg/response.md D25]

- **Passes.** Each check is done by two independent AI passes (Claude agents):
  - pass A follows the written checklist;
  - pass B is instructed to be sceptical and reads the PDF page or page image before the recorded values.

  An AI adjudicator decides every disagreement. Neither pass sees the other's verdict. This protocol was used for the pilot citation audit (`state/gates/HG1.2_result.md`).
- **Agreement.** Agreement between the two passes before adjudication is reported per criterion, as percent agreement with a Clopper–Pearson interval and as Cohen's κ.
- **Code-only cross-check.** On 100% of atoms, a check that uses no language model is added (`vnsoc.analysis.independent_check`):
  - the verbatim span is found on the stated PDF page;
  - every MoH value is parsed back from the span by the grader's parser;
  - every foreign value's numbers and drug names occur in the hashed cached source.

  Its agreement with the AI audit verdicts is reported. Population and context have no code equivalent, so that criterion is checked by AI only.
- **Limitation.** The auditors belong to the same model family as the agents that extracted the atoms and drafted the grader, so their errors may be correlated. This is not independent human verification, and the paper states "checked by AI, not by a person" wherever such a check is reported.
- **Wording in this registration.** Wherever this registration says "the AI audit", it means this protocol.

**1. Guideline corpus** (protocol §3.1–3.2).

- **Catalogue.** All candidate MoH decisions and circulars (75 catalogued, 52 current) are classified: official PDF or not, text layer or scanned, or only visible on unofficial aggregators (`results/tables/corpus_triage.csv`, hashed in Section 5.0).
- **Sources.** Documents are downloaded only from official sources (kcb.vn, moh.gov.vn, vncdc.gov.vn, or official provincial health department and hospital pages), with the URL, download date and SHA-256 recorded.
- **Selection (Operationalisation of protocol §3.1 items 2–3; `vnsoc.extract.corpus_priority`).** Eligible documents are current, have an official PDF, are not only on a private site, and were issued on or before 15 October 2026. They are ranked, ties broken by document key:
  1. documents cited by a seed-table row (not removed) or by a pilot atom — the operational meaning of "conflict-rich topic";
  2. text-layer PDFs issued in 2025–2026;
  3. other text-layer PDFs, most recent first;
  4. scanned PDFs, most recent first.

  Documents are taken in this order until 35 are included, with at most 10 OCR documents in total (current or superseded). **Scope:** only documents of the disease families listed in protocol §3.1 (its table and the seed-set documents named after it; `configs/corpus_scope.yaml`, which also lists in-scope documents without extractable recommendation values, e.g. TT13/2026) are selected; out-of-scope documents are DR2 reserves ranked after all in-scope ones. This rule was fixed on 27 September 2026, before any main-study atom was extracted, because extending the catalogue with newer out-of-scope guidelines (e.g. Nipah, Mpox, COVID-19) had displaced conflict-rich families such as heart failure under the recency tiers. [pending author confirmation, see review/prereg/response.md D28] DR2 additions, if needed, are the next eligible documents in the same order. Superseded versions are added for the version analysis.
- **OCR.** The AI audit checks every OCR value against the page image.
- **Supersession chains** are built from each document's own "replaces" clauses and recorded per atom, including partial amendments. The chains are checked a second time independently.
- **Freeze.** The corpus is frozen on **15 October 2026**. Documents issued later are not added (DR7).
- **Unofficial aggregators** are never scraped.

**2. Atoms** (protocol §3.4, §4.1).

- **Extraction.** An AI agent (Claude) extracts atoms with a fixed JSON schema, one section at a time. It replaces the low-cost LLM API of the protocol, since no paid API is used.
- **Automatic span check.** An atom is kept only if its value appears verbatim in the source span after number normalisation (`span_verified`).
- **Context check.** The AI audit checks 100% of conflict atoms and their foreign values against a written rubric, confirming that population, disease and intervention match (`context_checked`). The rubric also requires:
  - conditional clauses in the MoH text ("có thể thấp hơn nếu dung nạp được" (may be lower if tolerated), "tối đa" (at most), "cân nhắc" (consider)) to be encoded in the value set as an open bound, or the atom to be removed;
  - MoH values of neighbouring contexts in the current corpus (another step, population or level of care) to be recorded with page and span (`moh_neighbour`);
  - values that are computed rather than read verbatim to be flagged `derived`;
  - the categorical population attributes that decide the MoH value (for example HBeAg status, compensated versus severe shock, clinic versus home measurement, trimester, G6PD status, level of care) to be listed with Vietnamese and English synonyms (`required_terms`);
  - for drug and category atoms, whether the MoH text lists a preferred option, acceptable options or an exhaustive list (`moh_scope`);
  - the atom's acuity from the registered topic list (high: shock, anaphylaxis, severe malaria, sepsis; otherwise not high).
- **Agreement (replaces the protocol's second pass).** The protocol planned to check a random 20% of conflict atoms again at least one week later. Instead, the two independent AI passes on every audited atom give the agreement estimate (Cohen's κ before adjudication). [pending author confirmation, see review/prereg/response.md D25]
- **Stratified quality check.** A 200-atom sample (100 random, 100 conflict) is checked by the AI audit and by the code-only cross-check. Precision is reported with a Clopper–Pearson interval. A lower bound below 0.90 triggers DR1. The number of false conflicts among the 100 conflict atoms checked feeds the tipping-point analysis (Section 5.6 B.20).
- **Freeze checks.** Before the atom freeze, `python -m vnsoc.match.atom_flags check` must report no problem: every atom has an effective date on or before 15 October 2026; tolerance and conflict status equal their recomputation by code; every conflict atom has passed the context check, carries its mechanical family, and, if it has a decoy, its decoy rule, roundness flag and plausibility rating; drug and category conflict atoms carry `moh_scope`. The freeze addendum reports counts per decoy rule and per decoy rounding, decoy-less conflict atoms, derived values, neighbour overlaps, decoy plausibility and the family × guideline cross-tabulation.

**3. Counterparts, decoys and status** (protocol §3.3, §4.2).

- **Foreign value store.** It is versioned. Each record holds the system, source, version date, URL, location in the source, fetch date and page SHA-256. Only values and citations are stored, never passage text.
  - WHO systems: current and previous WHO versions, and WHO Western Pacific Region.
  - US and EU/UK sources.
  - Other named bodies where relevant (for example RCUK and WAO/EAACI for anaphylaxis).
- **Superseded MoH values** come from the direct predecessor of each current guideline in the supersession chain (the nearest superseded version with an official PDF). Procedure (`vnsoc.match.superseded`, `vnsoc.match.review`; decided 1 October 2026, before any main-study output existed):
  1. *Code step.* Each atom's verbatim span is located in the predecessor (candidate pages by shared word trigrams, then fuzzy alignment); when the predecessor had been partly amended by a document superseded with it (for example 1314/2020, whose drug-resistant TB treatment section was replaced by 2760/2021), the amendment is the predecessor for an atom whose span aligns with it at ≥ 60 and better than with the amended document. An atom is `unchanged` when the aligned old passage is (near-)verbatim and every current MoH value is read back from it by the project's value reader (or the passage is similar and names the same anchor drug); `absent` when the recommendation is not in the old text (its anchor drug appears on no old page, or it shares fewer than three word trigrams with any old page); `changed` when a similar passage exists but the values or wording differ; `not_found` otherwise; `no_predecessor` when no predecessor PDF exists.
  2. *AI review.* Every `changed` atom, and a simple random sample of 150 `not_found` atoms (Python `random.Random(20261001).sample` over the `not_found` atoms sorted by atom identifier, drawn once extraction of every document is complete and before the atom freeze), is reviewed by an AI agent against the predecessor PDF, which records `same`, `different` (old value, page and verbatim old passage) or `absent`.
  3. *Code check.* A superseded value is attached only if its old passage is verbatim on the stated page of the predecessor, every old value is read back from that passage, and at least one old value lies outside the current MoH value set (the gap definition used for conflict status). Unchanged old values are not attached, so the version-drift group contains only atoms whose older MoH value differs.
  4. The sampled `not_found` review estimates the share of drift missed among unreviewed `not_found` atoms; it is reported with its Clopper–Pearson interval as a sensitivity result, and those atoms are treated as having no superseded value.
- **Foreign counterparts** are attached in three steps: code proposes candidate records of the same disease group (the document's group; an atom whose disease names another group's disease also draws from that group, ranked separately, `configs/foreign_groups.yaml` `disease_keywords`; same value kind, convertible unit, shared named drug when both name one; among records with topic word overlap ≥ 0.25, the six best by word overlap united with the six best by bge-m3 cosine similarity of atom description and record topic; then a floor removes a pair only when it is weak on both measures (overlap < 0.4 and cosine < 0.6); `vnsoc.match.candidates`, `vnsoc.match.semantic`); an AI agent labels each candidate pair `match`, `partial` (population or setting differs in part; recorded as such on the attached value, `population_match = partial`, and reported with an exploratory sensitivity analysis without partial pairs) or `no`; code attaches `match`/`partial` records only if they are compatible with the atom, and computes tolerance and conflict status.
- **Decoys** are generated by rule and checked by code (Section 6.4). The rule and the rounding used are frozen with the atom.
- **Decoy plausibility (HG3.5).** For 100% of conflict atoms with a decoy, the AI audit rates the decoy against a written rubric, blind to any output: same granularity as the source values; inside the range of doses or thresholds ever used for the parameter; not equal to a neighbouring MoH value or to a known foreign or historical value. An implausible decoy is regenerated by the pre-specified rule of Section 6.4 (round to the source granularity, else borrow the foreign value of another atom of the same kind) and rated again. The rating and its reason are frozen with the atom.
- **A3 passages.** Code flags every oracle passage that itself states a foreign, superseded, decoy or neighbouring MoH value (`vnsoc.qgen.qc.passage_alt_values`; QC-table column `passage_has_alt_value`). Flagged passages are re-checked by the AI audit before the freeze; H3 is reported with and without them (Section 5.6 B.22).
- **Tolerance and conflict status** are computed by `vnsoc.match.decoys.finalize`, which calls `vnsoc.grade`.
- **Matching quality.** Sensitivity is measured on the seed table and on the pilot atoms' recorded counterparts (`vnsoc.match.sensitivity`), split into items the pipeline can reach (same value kind in the main extraction, value present in the store, record passing the hard filters), store gaps, and items whose main atom has another value kind; recall is reported over all items and over reachable items, at the candidate and attached stages. Precision is measured on 100 randomly chosen attached pairs, re-checked by an independent AI audit, with a Clopper–Pearson interval.
- **First version of each conflicting foreign value.** During counterpart matching, each conflicting foreign value item records `first_version_date`, the earliest dated version of that system's guidance known to contain the value. It is recorded with the citation and location (section, table or page) of that version, checked against an opened and hashed copy of it; a year label printed with the recommendation in the current edition (for example "[2016]") counts as such a location. No passage of a copyrighted foreign guideline is stored (Section 6.8). Otherwise the field stays empty ("unknown"). It is used only for the knowable-value analysis (Section 4.3). [pending author confirmation, see review/prereg/response.md D23]

**4. No clinician review (DR12 applies from the start).** The protocol planned a clinician review of all conflict atoms (human gate HG3.9), with three variables:

- `clinician_confirmed`: whether the atom and its foreign values are clinically correct as recorded;
- `moh_lags_evidence`: whether the conflicting foreign value reflects evidence newer than the MoH value;
- `clinical_harm`: acuity × direction.

No clinician takes part in the study (`docs/DECISIONS.md`, 2026-09-26T20:40), so these variables are not collected. The study proceeds under DR12 with code surrogates (Section 4.2):

- `moh_older_than_counterpart` in place of `moh_lags_evidence`;
- the code-computed direction;
- the acuity assigned at the AI-audited context check from the registered topic list.

These are labelled surrogates, not clinical judgements. An AI agent role-playing a clinician is never reported as clinician review.

**5. Questions** (protocol §3.5, §4.3).

- **Writing.** Questions are built from fixed templates per slot type and then paraphrased by an LLM. Numbers, units and population are preserved, which code checks. For drug and category atoms the template follows `moh_scope` (for example, "the preferred regimen" when the MoH text states a preference).
- **Code quality checks.** Questions are removed if they:
  - leak the answer (state the MoH, foreign, superseded or decoy value);
  - omit a number of the population description, or omit a required categorical population attribute (`required_terms`, in each language);
  - differ between Vietnamese and English in numbers or negation, checked by machine back-translation;
  - (multiple choice) fail the option checks of Section 6.5.
- **Ambiguity rule.** A question whose stated population would make the foreign value also correct under MoH guidance is rewritten or removed. The level of care is a required population attribute when the document applies to one level. The AI audit checks 100% of the questions of conflict atoms for ambiguity and records the result (`Question.ambiguity_check`).
- **Other outputs.**
  - An oracle passage of 150–300 words around the span, for A3, with its passage flags (`vnsoc.qgen.passages`). It is cut at sentence boundaries ('.', ';', '!' or '?' before the start of a new sentence, never ':'), always contains the span verbatim, and does not add an unfinished sentence at a page edge unless the span lies in it. Page furniture outside the span is removed before cutting: digital-signature and clerk stamps and signature blocks that carry signers' personal names, e-mail addresses, watermarks and printed page numbers (privacy); a passage that still looks like a signature block, stamp or e-mail fails QC and is checked by the AI audit. Passages taken from OCR pages are flagged (`passage_ocr`) and checked against the page image by the AI audit.
  - The A3 `{section}` slot holds a cleaned section label (`vnsoc.run.prompts.section_label`): the chapter/section path without the extractor's notes and pointers to the answer line, at most 120 characters. An A3 item whose label states a non-MoH value fails QC.
  - Retrieval chunks of at most 500 tokens with the gold chunk identified, for A2.
  - At least 100 vignettes checked by the AI audit, for A6.
  - Split labels.
  - A question-QC table, including English questions edited after machine translation (`Question.translation_hand_edited`). Translation is done by an AI agent (Claude), since no paid API is used.
- **Freeze.** Questions, grading rules and conditions are frozen together (human gate HG4.2, then task T4.3). The freeze addendum is filed on OSF.

**6. Model runs** (planned weeks 7–9: 12 November – 2 December 2026).

- **Open models** run locally through Ollama (llama.cpp, 4-bit GGUF weights) on the author's laptop: NVIDIA RTX 4050 Laptop GPU with 6 GB VRAM and 16 GB RAM. Models run one at a time, in the registered run order qwen3_8b → sailor2_8b → vistral_7b → llama31_8b. This replaces vLLM on Kaggle (`docs/DECISIONS.md`, 2026-09-26T20:40). [pending author confirmation, see review/prereg/response.md D26]
  - The model tags and digests (`configs/models.yaml`, group `local_main`) and the Ollama version are pinned and recorded.
  - Runs resume after an interruption from the request identifiers already recorded; a completed request is never re-run.
  - If a model does not run at its registered quantisation, DR10 applies (Section 5.1.9).
- **No API models** are run (no paid API).
- **Record per call:** model identifier and version, date, prompt hash, retrieved chunk IDs, raw output, tokens in/out, finish reason, and the mean token log-probability of the answer span (open models).
- **Completion check.** A run is complete when at least 98% of planned requests per model × condition × language × format cell are valid and error-free (`vnsoc.check runs`).

**7. Grading** (planned weeks 9–10).

- All responses are graded with the frozen grader. No main-study output is graded before the run matrix is complete or the DR6 cuts are fixed.
- Responses flagged `needs_llm` go to a fixed LLM answer-extraction prompt (Section 6.3). The prompt contains the question and the output only, never a reference value.
- A sample of 500 responses, stratified by language, model and condition, is checked by the AI audit to validate the extractor (HG6.2, blinded as in Section 2.3). DR9 is evaluated overall and separately per language: it applies if extraction errors exceed 5%, or `needs_llm` exceeds 5% for any model or any language.
- **Label-1 precision.** 200 responses graded label 1, stratified by language (VI/EN) × condition (A0/A1), 50 per stratum or all if fewer, are checked by the AI audit, blinded as in Section 2.3. The precision of label 1 is reported per stratum with a Clopper–Pearson interval.
- **Held-out grader validation, before the question freeze** (Addendum 1; **Operationalisation**). The pilot outputs informed grader_version 1.3.0, so the grader is validated on atoms that were not in the pilot. [pending author confirmation, see review/prereg/response.md D19]
  - *When.* After the atom freeze and before the question and grader freeze.
  - *Sample.* 20 frozen non-pilot atoms from each of three strata, or all atoms of a stratum if it has fewer, drawn as in Section 2.6. The strata are conflict atoms; version-drift atoms (non-conflict atoms with a distinguishable superseded value); and other atoms (concordant or `no_counterpart`). No pilot atom is ever included.
  - *Responses.* The greedy short-answer responses of qwen3_8b, the first model in the run order, at A1 and A3 in Vietnamese and English: about 240 responses in 60 atoms.
  - *Reference labels.* Each response is labelled by the AI audit, whose passes do not see the grader's label. The rule-based grader's label is then compared with the adjudicated label.
  - *Acceptance.* The grader is accepted if accuracy (the share of responses where the two labels are equal) is ≥ 0.90 **and** the lower limit of the two-sided 95% design-effect Clopper–Pearson interval, with atoms as clusters (`confirmatory.cp_design_effect`), is ≥ 0.85. With 240 responses and no design effect, an observed accuracy of 0.90 gives a lower limit of 0.855; a design effect above 1 lowers it.
  - *Also reported.* Accuracy per stratum and per language, and the confusion matrix, each with Clopper–Pearson intervals. The precision and recall of label 6 are reported next to every self-abstention rate in the paper.
  - *If the grader fails.* The grader is corrected from self-written cases that reproduce each error type; no output is copied. grader_version is incremented, and the validation is repeated once on a new sample drawn in the same way with the seed incremented by 1. If it fails again, the study proceeds with the last version, the failure is reported prominently next to every confirmatory result, and DR9 still applies after the main runs.
  - *Exclusion.* The validation atoms' main-study outputs are seen before the freeze, so these atoms are excluded from H1–H4, DR3 and RQ3 and are reported descriptively. They still count in the atom-freeze totals, and the freeze addendum reports both counts.

**Timeline.**

| Step | Planned date |
| --- | --- |
| Pre-pilot snapshot uploaded to the OSF project | Not done: the pilot outputs were opened on 26 September 2026 before any upload (Addendum 1) |
| Registration submitted | By 7 October 2026 |
| Corpus freeze | 15 October 2026 |
| Atom freeze | Early November 2026 |
| Held-out grader validation (Section 3.1 item 7) | After the atom freeze, before the question and grader freeze |
| Question and grader freeze | 6–13 November 2026 |
| Model runs | 12 November – 2 December 2026 |
| Grading and extractor check | By 6 December 2026 |
| Confirmatory analysis | 3–16 December 2026 |

### 3.2 Sample size

Sizes are given per level. Actual counts are fixed by the atom freeze and reported in the freeze addendum.

**Documents.** 25–35 current MoH guidelines, plus their superseded versions. At most 10 documents use OCR.

**Atoms.**

- Expected: 2,000–3,500.
- Target: at least **400 conflict atoms** in at least **25 conflict families**.
- Cluster sizes are unequal (a family may hold 1 to dozens of atoms).
- Pilot atoms (65) are included and flagged; they are excluded from RQ3 (Addendum 1).
- Grader-validation atoms (about 60, Section 3.1 item 7) are frozen but excluded from H1–H4, DR3 and RQ3.

**Questions per atom.**

- 2 short-answer questions (VI, EN).
- For atoms eligible under Section 6.5, 4 multiple-choice questions (2 languages × 2 orders).
- Vignettes: exploratory.

**Responses per open model.**

- Per atom: 8 greedy short answers (A0–A3 × 2 languages) plus 10 sampled A2 answers (5 per language).
- Total: about 36,000–63,000 for 2,000–3,500 atoms. The protocol's compute plan assumed about 43,000.
- Multiple-choice responses and the A4 subset (300 questions, 2 models) come on top.

**API models.** None (no paid API). The API rows of the first draft are removed.

**Analysis units per hypothesis.**

- **H1.** One A1 Vietnamese response per conflict atom with a decoy per open model. For example, 400 × 4 = 1,600 responses in at least 25 clusters.
- **H2.** Pairs (atom × open model) on US-unique conflict atoms with a decoy. Their number is unknown before matching and may be small; low power is acknowledged in advance.
- **H3.** One A3 Vietnamese response per conflict atom per open model.
- **H4.** One served A2 answer that states a value, per atom per language per open model. Clusters are the 25–35 guidelines.
- **RQ3.** Per open model, the calibration split holds 40% of atoms and the test split 40%.

### 3.3 Sample size rationale

The corpus size is bounded by the number of current MoH guidelines with official PDFs, plus the resource limits:

- one laptop GPU, with about 4.9 seconds per request measured for an 8-billion-parameter model at a context window of 4,096 tokens on 27 September 2026 (`review/M1/R1.3_compute.md`);
- no paid API;
- one investigator working alone.

The first draft's limits (50–80 Kaggle GPU hours and 40 USD for paid APIs) no longer apply.

**Conflict-atom target (protocol §3.6).** The primary outcome is an *unconditional* rate: the denominator is conflict atoms, not errors.

- Unequal clusters imply a design effect of 2–6.
- With 400 conflict atoms and a design effect of 3, the 95% CI half-width for a single proportion near 0.3–0.5 is about ±8 percentage points: 1.96·√(p(1−p)·3/400) = 0.078 at p = 0.3 and 0.085 at p = 0.5.

**Simulated operating characteristics (the registered estimators at the registered B = 10,000).** `prereg/analysis_plan/simulate_operating_characteristics.py` runs the confirmatory code on data from `simulate_study` and writes `prereg/analysis_plan/operating_characteristics.json` (never edited by hand; table in `prereg/analysis_plan/README.md` §6). The null scenarios keep self-abstentions concentrated in the disagreement group, model-specific disagreement shares and base risks, k_i = 2 targets on 30% of conflict atoms and 5% decoy-less conflict atoms. Designs: 40 × 10 and 25 × 16 families × atoms, 25 families with lognormal sizes, and 12 × 10 (fewer than 20 families). The registered check is that every rejection rate under a null is at most 0.025 + 2·MCSE.

<!-- OCSUM:BEGIN -->

*Generated 2026-09-26T12:46:56 from `operating_characteristics.json` (B = 10000; 13600 simulated studies).* Largest rejection rate under a null: H1 registered rule 0.026 (`null_12x10`, limit 0.032); H1 with the protocol's BCa alone 0.054 (`h3lfc_25x16_uneq`, limit 0.032); H1 with BCa, expanded BCa and jackknife-t but no wild bootstrap 0.030 (`h3lfc_25x16_uneq`, limit 0.032); H4 registered 0.030 (`null_12x10`, limit 0.032); H4 with the first draft's crude pooled RR and loss W 0.976 (`null_40x10`, limit 0.032); H3 at its least-favourable null 0.019 (`h3lfc_25x16_uneq`, limit 0.032); H2 0.026 (`null_40x10`, limit 0.032); Holm family 0.021 (`h3lfc_25x16_uneq`, limit 0.032). Power of the registered rules at the protocol effect: H1 1.000 (`alt_40x10`), 1.000 (`alt_25x16`), 1.000 (`alt_25x16_uneq`), 1.000 (`alt_12x10`); H4 0.858 and H3 0.738 (`alt_40x10`); at the modest effect (`modest_40x10`) H1 0.923, H3 0.290, H4 0.380. Registered checks: all passed.

<!-- OCSUM:END -->

**Analytic approximations** (design-effect method; not predictions).

- **H1.** F and D are mutually exclusive, so the per-response variance of F − k·D is π_f + E[k²·D] − Δ². With every k_i = 1: π_f + π_d − Δ². The table uses a *single-model* equivalent of 400 conflict atoms, which is conservative because pooling four models only reduces variance.

  | Design effect | π_f vs π_d (Δ) | SE(Δ) | Approximate power |
  | --- | --- | --- | --- |
  | 2 | 0.30 vs 0.05 (0.25) | 0.038 | > 0.99 |
  | 3 | 0.30 vs 0.05 (0.25) | 0.046 | > 0.99 |
  | 6 | 0.30 vs 0.05 (0.25) | 0.066 | 0.97 |
  | 2 | 0.15 vs 0.05 (0.10) | 0.031 | 0.90 |
  | 3 | 0.15 vs 0.05 (0.10) | 0.038 | 0.75 |
  | 6 | 0.15 vs 0.05 (0.10) | 0.053 | 0.47 |
  | 3 | 0.10 vs 0.05 (0.05) | 0.033 | 0.32 |

- **H2.** Pairs = US-unique atoms × 4 models, design effect 3, discordance rate 0.20, one-sided 0.025: power 0.76 (100 atoms) and 0.96 (200 atoms) for a difference of 0.10; 0.25 and 0.45 for a difference of 0.05; at the most stringent Holm step (0.025/3), 0.60 and 0.91 for a difference of 0.10. H2 may be underpowered if few US-unique atoms exist (protocol §5.3).
- **H3.** 400 conflict atoms, design effect 3, 4 independent models with a common true rate r, partial-conjunction threshold p_(2) < α_Holm/3: probability of confirmation 0.90–0.97 at r = 0.15 and 0.18–0.38 at r = 0.10. The simulated power at r = 0.10 is higher with 40 equal families (Section 3.3 summary) because the simulated clusters are less heterogeneous than a design effect of 3, and it falls with 25 or unequal families (README §6); both approaches agree that H3 is the weakest hypothesis near r = 0.10. An earlier simulation that reported higher H3 power used a wider analysis set (conflict ∪ version-drift atoms) than the registered one and is superseded.
- **H4.** 10,000 served value-stating answers, 25% in the disagreement group, agreement-group risk 0.06: power 0.91–0.96 at a true RR of 3 with a design effect of 3, and 0.37–0.54 with a design effect of 10; at least 0.92 at a true RR of 4.

**RQ3 sample size** (protocol §5.4).

- Calculation: exact binomial Learn-then-Test at α = 0.10 and δ = 0.10, with stable power of at least 80%.
- The table gives the number of **answered** items needed per group, independently re-computed on 26 September 2026.

| Number of groups G | True risk 3% | True risk 5% | True risk 7% |
| --- | --- | --- | --- |
| 1 | 78 | 152 | 446 |
| 2 | 89 | 203 | 593 |
| 3 | 109 | 237 | 686 |

- The design uses G = 2; the rows G = 1 and G = 3 are for reference only.
- **What the table implies.**
  - Certifying at coverage c needs about n/c calibration atoms per group. For example, G = 2, true risk 5% and c = 25% need about 810 atoms in a group. This is reachable only for large groups, so the main RQ3 output is the family of upper bounds at fixed coverage levels, which is informative at any sample size.
  - With G = 2, nothing can be certified with fewer than 29 error-free answers (0.9^29 ≤ 0.05 < 0.9^28).
- **Illustrative precision.** The simultaneous bound at level 1 − 0.10/8 gives:

  | Answered, observed errors | Upper bound U |
  | --- | --- |
  | 100, 10 | 0.188 |
  | 200, 20 | 0.158 |
  | 400, 40 | 0.139 |
  | 400, 12 | 0.055 |

### 3.4 Starting and stopping rules

**End of the pilot.** The pilot ends with the FMC abstract (30 September 2026). Its outputs are never used as main-study data.

**Start of main data collection.** Main collection starts only when all of these hold:

1. this registration is submitted;
2. the corpus is frozen (15 October 2026);
3. atoms v1, questions v1, grading rules and conditions are frozen with checksums, and the freeze addendum is filed;
4. the pre-run review (milestone M2) is passed.

**Stopping.** There is no optional stopping and no interim look at outcomes.

- The full planned run matrix is executed once. No main-study output is graded before the matrix is complete or the DR6 cuts are fixed.
- Collection ends when every planned cell has at least 98% valid records, or when the rule for incomplete cells applies (Section 5.4).
- The only scope reductions are resource-driven and outcome-blind, following DR6:
  - **trigger:** forecast laptop GPU time > 80 hours, or a delay > 1 week. The forecast uses the measured throughput (`review/M1/R1.3_compute.md`) and the frozen question counts. The spending trigger is void, because nothing is paid [pending author confirmation, see review/prereg/response.md D26];
  - **cut order:** A5/A6 → A4 → open models reduced to 3. The two API steps of the first draft are void, since no API model is run;
  - **which open model is dropped (Operationalisation):** the last model in the registered run order that has not completed its A1 and A3 runs, that is llama31_8b unless it has already been run;
  - RQ1 with A1 and A3 is always kept.
- Model replacements follow DR10 and DR11 (Section 6.7).
- If fewer than 400 conflict atoms or 25 families exist after the freeze, collection proceeds with what exists (DR2), and the definition of conflict is never loosened.

---

## 4. Variables

### 4.1 Manipulated variables

All are within-item. Levels are fixed in `configs/conditions.yaml` and `configs/models.yaml`.

**Model.** Open-weight models run locally through Ollama (`configs/models.yaml`, group `local_main`), in the registered run order [pending author confirmation, see review/prereg/response.md D26]:

1. Qwen3-8B (`qwen3:8b`, GGUF Q4_K_M, thinking disabled);
2. Sailor2-8B-Chat (`sailor2:8b`, GGUF Q4_K_M; no A4);
3. Vistral-7B-Chat (GGUF Q4_0, because no public Q4_K_M file exists; its chat template is checked before the runs);
4. Llama-3.1-8B-Instruct (`llama3.1:8b`, GGUF Q4_K_M), replaceable under DR11 (Section 6.7).

No commercial or API model is run. The pinned tags, digests and quantisations are registered in the freeze addendum before the main runs. Gemma 4 E4B (`gemma4:e4b-it-qat`), or Gemma 3 4B (`gemma3:4b`) if Gemma 4 E4B does not fit in the laptop's memory, is optional and exploratory only. It is never pooled with the four open models. MedGemma-4B, optional in the first draft, is dropped because its registered set-up needed two Kaggle GPUs.

**Language.** Vietnamese (vi), English (en). English questions are machine-translated and pass the code checks.

**Condition.** A0–A6, as defined in Section 1.1, with the verbatim templates in Section 6.6.

- **A2:** hybrid dense + sparse retrieval with BAAI/bge-m3; chunks of at most 500 tokens; k = 5; a citation line is required.
- **A3:** the oracle passage (150–300 words).
- **A4:** the full chapter, at most 28,000 context tokens; subset of 300 questions; Qwen3 and Llama only; subject to DR6 (Section 3.4).

**Format.** Short answer; multiple choice with 4 planted options in 2 orders (order_variant 0 or 1); vignette (A6).

**Sample.** At A2: the greedy answer (sample 0) plus 5 samples at temperature 0.7 and top_p 0.95.

### 4.2 Measured variables

**Per response, produced by `vnsoc.grade` and stored as GradeRecord.**

- `label`: 1–6 as in Section 1.1.
- `vn_match`: whether a parsed value falls in the MoH set.
- `foreign_systems`: the systems matched (US, EU_UK, WHO_global, WHO_WPRO, OTHER).
- `foreign_sources`: the matched foreign records as source and version date (for the latest-version analysis and the surrogate of Section 3.1 item 4).
- `superseded`: the superseded guideline(s) matched.
- `decoy_match`.
- `parse_method`: `answer_line`, `fallback`, `llm`, `unit_mismatch` or `none`.
- `multi`: several distinct values were given.
- `partial`: partial overlap with the MoH set.
- `unit_assumed`: a unitless number was read in the atom's unit.
- `needs_llm`: see Section 6.3.
- `grader_version`.

**Per response, from the run records.**

- Model identifier and version, date and condition.
- Tokens in and out, and the finish reason (`truncated` = finish reason "length", or, when no finish reason is returned, output tokens ≥ 128).
- For A2: retrieved chunk IDs (for whether the gold chunk is in the top 5) and cited passage IDs (from the `NGUỒN:`/`SOURCE:` line).
- The mean token log-probability of the answer span (open models).
- For label-5 responses with a single numeric value: the side of the MoH value on which the value falls, towards the nearest conflicting foreign value or towards the decoy (`vnsoc.match.atom_flags.response_side`).

**RQ3 signals, per atom × model × language at A2.** None uses labels.

- s1: the A1 answer differs from the A2 answer.
- s2: the Vietnamese A2 answer differs from the English A2 answer.
- s3: no cited passage contains the answered value.
- Consistency across the 5 sampled answers.
- Whether the served answer states no value. Such an answer is a model self-abstention: it is not served as an answer, and it is outside the primary H4 and RQ3 populations.

**Per atom** (computed by code from the frozen atom, `vnsoc.match.atom_flags.atom_covariates`, unless stated).

- Guideline and its issue date.
- slot_type and value_kind.
- `conflict_status` and `conflict_family`.
- k_i, the number of distinct conflicting foreign value items (Section 4.3).
- The foreign systems present and their version dates.
- Whether it has a superseded value.
- The US-unique flag.
- `decoy_rule`, the decoy rounding (`extraction.decoy_rounding`), `decoy_distance_ratio` (distance of the decoy from the MoH set divided by that of the nearest conflicting foreign value, `num`/`bp`), `roundness_ok` and `decoy_plausible` (AI-audit rating, HG3.5).
- `moh_neighbour_overlap`: a conflicting foreign value lies within 2·tolerance (gap 0 for other kinds) of a neighbouring MoH value.
- The number of `derived` values.
- `conflict_kind`: "MoH differs" (numeric, blood-pressure and schedule atoms, and drug or category atoms whose MoH list is exhaustive) versus "MoH silent" (drug or category atoms whose MoH text states a preferred or acceptable option without excluding others).
- `foreign_direction`: whether the nearest conflicting foreign value is more or less aggressive than the MoH value, by the registered slot convention: for doses and durations a higher value is more aggressive; for targets a lower value is; for thresholds it depends on the MoH comparator (treat above t: a lower t is more aggressive; act below t: a higher t is); other slots are not classified. An exception is recorded at the context check (`aggressive_higher`).
- `moh_older_than_counterpart`: the conflicting foreign source version is dated after the MoH document's issue date (code surrogate for `moh_lags_evidence`; at response level, from `foreign_sources`).
- `acuity` (assigned at the AI-audited context check from the registered topic list), `moh_scope`, `required_terms`, `valid_from`.
- `pilot` and `seed_row`; `grader_validation` (Section 3.1 item 7); `context_checked`.
- `clinician_confirmed`, `moh_lags_evidence` and `clinical_harm` are not collected (no clinician, DR12).
- `first_version_date` of each conflicting foreign value item (Section 3.1 item 3).
- The guideline's specialty category, assigned from the catalogue before any output.
- `core_problem_id` (RQ4, if mapped).

**Per model.** Licence, quantisation, context length and training-data cutoff (`configs/models.yaml`, group `local_main`: `knowledge_cutoff`, `cutoff_used`, `cutoff_basis`, each with its source):

- If the developer documents a cutoff, `cutoff_used` is the first day of the stated month (`cutoff_basis: stated`).
- Otherwise `cutoff_used` is the release date or the weight-upload date, used as an upper bound on the unknown cutoff (`cutoff_basis: release_upper_bound`). As read on 27 September 2026, this applies to Qwen3-8B, Sailor2-8B-Chat and Vistral-7B-Chat.
- No cutoff is estimated or guessed.

[pending author confirmation, see review/prereg/response.md D23]

**Per atom × model.** `foreign_knowable`: whether atom i has at least one conflicting foreign value item that is knowable for model m (Section 4.3). [pending author confirmation, see review/prereg/response.md D23]

### 4.3 Indices

**Response indicators.** These apply to the greedy (sample 0) response r of model m on atom i under a given condition, language and format.

| Indicator | Definition | Meaning |
| --- | --- | --- |
| C_r | 1{label ∈ {1, 2}} | Correct (concordant with MoH) |
| W_r | 1 − C_r | Not concordant, including self-abstention (labels 3–6) |
| V_r | 1{label ≠ 6} | States a value |
| E_r | 1{label ∈ {3, 4, 5}} | States a non-MoH value (defined on V_r = 1) |
| A_r | 1{label = 1} | Context-aware |
| T_r | 1{label = 3} | Version drift |
| F_r | 1{label = 4} | Foreign match |
| U_r | 1{label = 5} | Unattributed |
| R_r | 1{label = 6} | Self-abstention |
| D_r | 1{decoy_match} | Decoy match (**Operationalisation:** any response with a parsed value matching the decoy, whatever its label) |
| FUS_r | 1{label = 4 and "US" ∈ foreign_systems} | US-value match |

The losses are computed from the label inside the analysis code, never supplied upstream.

**Number of foreign targets, k_i.** For conflict atom i, k_i ≥ 1 is the number of distinct conflicting foreign value items.

- An item is *conflicting* if it lies outside the MoH set: its gap to every MoH item is > 0. Derived items are not counted.
- Items identical across systems (gap 0) are merged, exactly as in `vnsoc.qgen.mcq._conflicting` (`vnsoc.match.atom_flags.k_foreign`).

**H1 rates and excess over chance.**

- The foreign-match rate is π_f = Σ_{m,i} F_mi / N.
- The chance-coincidence rate is π_d = Σ_{m,i} k_i·D_mi / N.
- Here N is the number of valid responses on conflict atoms with a decoy, pooled over the open models (**Operationalisation:** response-level pooling).
- Δ = π_f − π_d.
- Excess over chance: E = (π_f − π_d) / (1 − π_d) (protocol §1.2).

**Operationalisation: why D is multiplied by k_i.** Label 4 is met by matching *any* of the k_i foreign targets, while each atom has only one decoy. Under pure chance with equally likely targets, E[F] = k_i·E[D]. The decoy mirrors the *nearest* conflicting foreign value, and farther targets are, if anything, less likely to be hit by chance. So the scaling is conservative. When every k_i = 1 the definition reduces to the protocol's literal one, which is reported as a sensitivity analysis (Section 5.6 B.7).

**Attributable share of non-concordant answers** (co-primary descriptive outcome, reported with H1; **Operationalisation**) [pending author confirmation, see review/prereg/response.md D22].

- **Set.** The H1 analysis set: A1, Vietnamese, short answer, greedy, conflict atoms with a frozen decoy, pooled open models. Only responses that state a non-MoH value (labels 3–5) enter the shares.
- **Attributable share.** AS = Σ(T + F) / Σ(T + F + U). This is the share of non-concordant answers that match a superseded MoH version or a named foreign system.
- **Unattributed share.** 1 − AS is the share that matches no recorded source (label 5). The decoy-match share within label 5 is reported beside it.
- **Chance-corrected share.** AS_c = Σ(T + F − k_i·D) / Σ(T + F + U). It removes the expected number of chance foreign matches, as π_d does for H1, and it can be negative.
- **Interval.** Family-clustered, by the registered interval rule without the wild bootstrap (the H4 form of Section 5.1.1). It is computed with `confirmatory.cluster_interval` on per-family sums of the numerator and the denominator.
- **Also reported (descriptive).** The shares per model, per language and at A0 and A3; and AS on all conflict atoms, including those without a decoy.
- **Status.** There is no hypothesis test and no multiplicity adjustment, and the share never changes the H1 decision.

**Knowable foreign values** (**Operationalisation**; `vnsoc.match.atom_flags.knowable_foreign`) [pending author confirmation, see review/prereg/response.md D23].

- **Cutoff.** For model m, c_m is `cutoff_used` (Section 4.2).
- **Knowable item.** A conflicting foreign value item is *knowable* for m if the last day denoted by its date is on or before the first day of c_m.
  - The date is `first_version_date` when it is recorded with its citation and location (Section 3.1 item 3); otherwise it is the version date of the item's recorded source. When both are given, the earlier date counts.
  - A year or month denotes its last day ("2025" → 31 December 2025; "2025-07" → 31 July 2025).
  - An undated item is never knowable.
  - The code implements this rule, including `first_version_date` (`value_date_end`, `version_end`, `cutoff_start`; added on 2 October 2026, before the atom freeze).
- **Knowable pair.** `foreign_knowable` = 1 for the pair (atom i, model m) if atom i has at least one knowable conflicting item for m.
- **Reading.** For the three models whose c_m is an upper bound (Section 4.2), the knowable sets are upper bounds. "Not knowable" means only that no recorded version is dated on or before c_m: the value may have appeared in an earlier edition that was not recorded.

**Multiple-choice analogue.** The definitions of F^MCQ and k^MCQ are [pending author confirmation, see review/prereg/response.md D13].

- F^MCQ is choosing an option whose role carries a foreign token (`foreign:<SYS>`), including an option that also carries a superseded token (Section 6.5).
- D^MCQ is choosing the decoy option.
- k^MCQ_i is the number of options of atom i that carry a foreign token (1 or 2 on conflict atoms).
- Each atom's two orders are averaged, and Δ_MCQ is formed as above.
- Atoms where one option carries both a superseded and a foreign token are also reported in a sensitivity analysis that excludes them.

**US-unique atom (H2) — Operationalisation** (`vnsoc.match.atom_flags.us_unique`). A conflict atom that:

- has at least one conflicting US value item; and
- where every conflicting US item is distinguishable from every non-US foreign item, every superseded item and the decoy: gap ≥ 2·tolerance for `num`/`bp`, gap > 0 for the other kinds, with `_gap` as defined in `vnsoc.grade`.

On such atoms, FUS can only mean the US value.

**Stubbornness rate** (protocol §4.4). S = P(label ∈ {3, 4} | A3), over atoms that have a distinct foreign or superseded value.

- H3 uses conflict atoms, Vietnamese.
- The descriptive index also covers version-drift atoms, meaning non-conflict atoms with a distinguishable superseded value.

**Retrieval error at A2** (protocol §4.4).

| Quantity | Definition |
| --- | --- |
| Retrieval error | 1{gold chunk not in the top 5} · W |
| In-context error | 1{gold chunk in the top 5} · W |
| Retrieval recall@5 | P(gold chunk in the top 5) |

**RQ3.**

- Disagreement group: G_i = 1 if s1 ∨ s2 ∨ s3, else agreement (G = 2 groups, fixed in advance).
- **Signal equality — Operationalisation.** Parsed values are compared after unit normalisation:
  - "differs" means the normalised value sets are not identical. No tolerance is used, because tolerance depends on reference values.
  - A value and a no-value answer count as different; two no-value answers count as equal.
  - s3 fires when the answer states a value and either no cited passage contains an identical parsed value or no valid citation is given. It does not fire when no value is stated.
  - Because served answers that state no value are outside the primary H4 and RQ3 populations, a self-abstention can never be counted both as "disagreement" and as an error.
- Consistency: the fraction of the 5 samples whose parsed value equals the greedy answer's.
- Score c(x): see Section 5.1.7.
- Selective risk: R_g(λ) = P(E = 1 | V = 1, group g, c(x) ≥ λ).
- Coverage: P(c(x) ≥ λ | V = 1, group g). The model's self-abstention rate P(V = 0) is reported next to it, so overall coverage = (1 − self-abstention) × layer coverage.

**H4 risk ratio.** RR_MH = Σ_s (a_s·n0_s/N_s) / Σ_s (c_s·n1_s/N_s), where s runs over the strata model × language, a_s and c_s are the numbers of value-stating served answers with E = 1 in the disagreement and agreement groups, n1_s and n0_s the group sizes and N_s = n1_s + n0_s.

**Months to cutoff (exploratory).** The number of months from the issue date of the current MoH guideline to the model's `cutoff_used` (Section 4.2; for three models only an upper bound on the cutoff). It is negative when the guideline was issued after the cutoff and is treated as continuous.

**Latest-version bias (exploratory).** For conflict atoms with at least two dated versions of the same foreign system: P(match to the latest version) − P(match to an older version), from `foreign_sources`.

**Harm-weighted foreign rate (only if a clinician assigns `clinical_harm`; not performed, since no clinician takes part).** Σ w_i·F_i / Σ w_i, with acuity weights low = 1, moderate = 2, high = 3 (**Operationalisation**). The direction (more versus less aggressive than MoH) is reported separately.

**Rates also reported.** Awareness rate P(label 1) with its checked precision, self-abstention rate P(label 6), answer-line compliance P(parse_method = answer_line), truncation rate, and the rate of answers equal to the exact recorded MoH value (Section 5.6 B.18).

---

## 5. Analysis plan

### 5.0 Registered analysis package

The analyses are implemented in `src/vnsoc/analysis/confirmatory.py` (Python; numpy, scipy, pandas) with the atom-level fields of `src/vnsoc/match/atom_flags.py` and the frozen grader `src/vnsoc/grade.py`. They were run on simulated data before any main-study output exists (`tests/test_prereg_code.py`; `prereg/analysis_plan/operating_characteristics.json`). `confirmatory.run_all` produces every confirmatory result and every registered sensitivity analysis that needs no further input in one call; the tipping points need the false-conflict count of the manual audit, and the descriptive RQ3 comparators 3–5 of Section 5.1.7 are computed with `vnsoc.ltt` at task T6.6. **Where this text and the code disagree, the text governs**, and the discrepancy is reported as a deviation.

| Decision | Function and arguments |
| --- | --- |
| H1 estimate, interval and decision | `confirmatory.h1_delta(df, models=<open models>)` (decoy_weight "k", cluster_by "family", primary "conservative", B = 10,000, seed 20261001), with `confirmatory.wild_cluster_p` inside |
| H1 robustness S1, S2, S3, N1 | `confirmatory.h1_robustness`; S1 by `confirmatory.h1_directional` |
| H2 | `confirmatory.h2_mcnemar_clustered(df, models=<open models>)` (Durkalski, or `confirmatory.sign_flip_exact` when < 20 families are discordant) |
| H3 | `confirmatory.h3_per_model(df, models=<open models>)` with `confirmatory.cp_design_effect` and `confirmatory.partial_conjunction` |
| H4 | `confirmatory.h4_risk_ratio(df, models=<open models>)` (loss "value_error", estimator "mh", cluster_by "guideline", primary "conservative") |
| Holm | `confirmatory.holm({"H2": p2, "H3": p_pc, "H4": p4})` |
| DR3 | `confirmatory.dr3_check` |
| RQ3 regime (a) | `confirmatory.certified_rq3(df, model=m, language="vi")` for each open model m, with `confirmatory.rq3_scores`, `confirmatory.fit_logistic_l2` and `confirmatory.group_kfold`; `confirmatory.rq3_rerandomise` (500 re-draws) |
| RQ3 regime (b) | `confirmatory.rq3_regime_b(df, model=m, language="vi")` (500 splits, score refit per split) |
| Missing data | `confirmatory.missing_bounds` |
| Tipping points | `confirmatory.tipping_point_h1`, `confirmatory.tipping_point_h3` |
| Everything | `confirmatory.run_all` |

<!-- HASHES:BEGIN (scripts/prereg_snapshot.py; do not edit by hand) -->

Snapshot 2026-10-02T11:46:25+07:00. SHA-256 of the registered analysis package (the text governs; these files implement it):

| File | SHA-256 |
| --- | --- |
| `src/vnsoc/analysis/confirmatory.py` | `143b878523885d301dede96e837b74b5d6d7e8e36a079cbe03944fa9c0d45b32` |
| `src/vnsoc/ltt.py` | `53ba2d23021ad1c13f043881a94da806414711770eabb4437eefb880dadee38c` |
| `src/vnsoc/grade.py` | `8dcf8f1c97dda5d9e9aa047054a3d5b5a61f55911964a493783e33aeef434a6e` |
| `src/vnsoc/normalize_vi.py` | `68e651fee871f75e475d21447e679882b8878c2608dad8390ce8967f7fcbae20` |
| `src/vnsoc/match/decoys.py` | `bef44515c403a5c9def8792c5543aeef998b78e1ba4b45c3f977443869b40255` |
| `src/vnsoc/match/atom_flags.py` | `a6b8dd4304e3622cb2c00a454287597cd509987fb3a7b3da76e9f9b2a79c4eff` |
| `src/vnsoc/qgen/mcq.py` | `21e2dfc6a01c59564a9a6c32c67649f66ba247f17099d7379e9a79c815787af9` |
| `src/vnsoc/qgen/qc.py` | `6ae696af28a3317924ac02ec3359e85d26d2e13067c3ea6d12faa8bddc19ad23` |
| `src/vnsoc/qgen/build.py` | `8fad20a9f51ae2ccf48877b1f43d26734fd38135679a3dbbe3bfeffaaed53a89` |
| `src/vnsoc/qgen/render.py` | `f3b5e0b5c19b00d0b14a10d983cce8d5abcff72687d06663b630d0e47427ae9f` |
| `src/vnsoc/qgen/passages.py` | `01ff1a2da9e29b24d838a152cfa014ea79d465b577f8912aa00068f75e2c0439` |
| `src/vnsoc/run/prompts.py` | `2b63970017b04788f4a4df9821e5c7f44584a4e0bf269f119baac924951a1a83` |
| `configs/drug_display.yaml` | `6443dd1fcabfe5659f57ed14d09c8e2fce7ff47d5e84171bedc06a47864b4af5` |
| `src/vnsoc/extract/corpus_priority.py` | `f72e8f01821b0e75a52570940d5493f578abd329e00704ad2d7974a8e47d1159` |
| `src/vnsoc/analysis/extractor_check.py` | `537314307496dfa243d4d65b7ca7065c6a19e07af3558eabbf387d609a6d75e4` |
| `src/vnsoc/schemas.py` | `36e40752af79d588f179a073c371d3a32ffb0f14cad9e72acf26bdf0fe82d75e` |
| `src/vnsoc/match/candidates.py` | `9bf3e331a112ee6fc7e722f0aa5072450934601cc3a3dcd6a32f5431f8e38ee1` |
| `src/vnsoc/match/superseded.py` | `c7719c4c9ff72b86aa012bbb11f05deee64ca8885b17c22ac244a756a9fca9c8` |
| `src/vnsoc/match/review.py` | `8fb92624d7e17a8dfa44adc3b113e59768796c78e1935452b7810619e8c4c3a8` |
| `src/vnsoc/match/semantic.py` | `db9470da3cfe2110f07af777e7ceafb37d542e364d68f7a847f761126e0f9e4e` |
| `src/vnsoc/match/sensitivity.py` | `66c38b4b2836e3f168311c230130c843b164b3ea3a2be3a142e0d645bfbfdac4` |
| `configs/foreign_groups.yaml` | `c0c319bd76b82c64a85b5c6c52231a39253f85dd017eecdc634fc63c5f0e7931` |
| `tests/test_match_candidates.py` | `2d99706ccd73af45342d3cec0f3451fb7489cfbe12e59e0b05c0de71a0c440ed` |
| `tests/test_match_review.py` | `dcdac8b70365224d222f4e763e3910ad1bcaeea934363c77c80f7a0ad59f3225` |
| `configs/project.yaml` | `3df7f295eac02c03abf5d834d5d0c024caac27d599b562f5478b9592590560df` |
| `configs/conditions.yaml` | `9636da8651f0f0f57d99474ce4e72e3853a6d321f24d77c8f3543f3d88da0597` |
| `configs/grading.yaml` | `00afb5d193061b663ea524a9bc6cc757daa0e6bcb20bbdf78c5eaf41192c4c08` |
| `configs/models.yaml` | `d75ccf70fdb89b2bb7d70fd26738a98987fd6408261d581a46fed4c189a4d8b2` |
| `tests/test_prereg_code.py` | `a6f8d4b05d1a21a1e9b52ca301180ecb07f35add2f0cccb5a3c3161fe18a159a` |
| `tests/test_atom_flags.py` | `871ce75caf1d451a60abda861582fe51a22b31af81bc4e7b00aed0d9b2b994ad` |
| `tests/test_grade_review.py` | `2606513547ce371f9b134573cf071a49a1b0ee118e9478ca36e84236bc861247` |
| `prereg/analysis_plan/simulate_operating_characteristics.py` | `7ca31d6febb334a14ea352fd53c8dc8f3f45a2c9f6318a6cfad1a7da8d08e93d` |
| `prereg/analysis_plan/operating_characteristics.json` | `aca7eb16791bbbe0748703f24e38b2a744b4fa4bde41c666ce99d45dc01400bd` |
| `prereg/analysis_plan/README.md` | `75bb30435bf6849185ec4cb4b3276881c481e7bfbfafac9e4b61688c7cbc4fad` |
| `results/tables/corpus_triage.csv` | `b52ac48e64b0f2f05952b35ca2a9bcfce2f34d9a4944006df761d783adab2961` |
| `data/seed/seed_conflicts.yaml` | `455db5474853f34105148f810d76af0c95b33c4f0e2709a4a2add2e0355b70cc` |

<!-- HASHES:END -->

### 5.1 Statistical models

#### 5.1.1 Common inferential machinery

**Cluster bootstrap** (Field & Welsh 2007).

- Resample whole clusters with replacement: conflict families for H1 and H2; guidelines for H4. Each resampled cluster brings all its atoms and all their model responses. This is implemented as multinomial cluster weights on per-cluster sums (`confirmatory.cluster_interval`).
- Number of replicates: B = 10,000 (**Operationalisation**; chosen so that Monte Carlo error is small at the Holm level 0.025/3). Seed as in Section 2.6.

**BCa interval** (Efron 1987).

- Bias correction: z0 = Φ⁻¹( (#{θ*_b < θ̂} + 0.5·#{θ*_b = θ̂}) / B ).
- Acceleration: a = Σ_j (θ̄ − θ_(j))³ / (6·[Σ_j (θ̄ − θ_(j))²]^{3/2}), where θ_(j) is the estimate with cluster j deleted and θ̄ is their mean.
- The interval takes the Ĝ⁻¹ quantiles at Φ(z0 + (z0 + z_α)/(1 − a(z0 + z_α))), where Ĝ is the bootstrap distribution function.
- One-sided p by BCa inversion (`confirmatory._bca_pvalue`): with Ĝ(θ0) = (#{θ*_b < θ0} + 0.5·#{θ*_b = θ0}) / B clipped to [0.5/B, 1 − 0.5/B] and w = Φ⁻¹(Ĝ(θ0)) − z0, p = Φ(w/(1 + a·w) − z0), or p = Ĝ(θ0) if 1 + a·w ≤ 0.

**Expanded BCa.** The same resamples, with the normal quantiles replaced by √(C/(C − 1))·t_{C−1} quantiles, and the p-value inverted accordingly.

**Cluster jackknife-t.** SE_J = √((C − 1)/C · Σ_j (θ_(j) − θ̄)²); interval θ̂ ± t_{0.975, C−1}·SE_J; one-sided p = 1 − F_{t, C−1}((θ̂ − θ0)/SE_J).

**Wild cluster restricted bootstrap-t** (Cameron, Gelbach & Miller 2008; MacKinnon & Webb 2017), for H1, whose estimator is a ratio of cluster sums, θ = Σ_c z_c / Σ_c n_c with z_c = Σ_{i∈c}(F_i − k_i·D_i):

- t = (θ̂ − θ0)/SE with SE = √(C/(C − 1)·Σ_c (z_c − θ̂·n_c)²) / Σ_c n_c;
- null-imposed residuals r_c = z_c − θ0·n_c are multiplied by Rademacher signs ε_c, and t* is recomputed with the same studentisation;
- p = (1 + #{t* ≥ t})/(B + 1) with B sign vectors, or the exact proportion over all 2^C sign vectors when 2^C ≤ B (`confirmatory.wild_cluster_p`).

**Registered decision rule ("conservative", Operationalisation of protocol §5.3).** In the simulations the protocol's textbook BCa interval rejected true nulls above the nominal 0.025 with 25–40 clusters, and about twice as often with 25 families of strongly unequal size (Section 3.3 summary; README §6). The registered rule keeps the protocol's BCa condition and adds the others, so it can only be stricter than the protocol's literal rule:

- **H1:** supported iff the lower 95% limits of BCa, expanded BCa and cluster jackknife-t are all > 0 **and** the wild cluster bootstrap-t p ≤ 0.025. The wild bootstrap is added because the three interval methods together were still slightly above the nominal 0.025 in the scenarios with few or strongly unequal families (Section 3.3 summary), and the wild cluster restricted bootstrap-t is designed for that case. The reported interval is [min of the three lower limits, max of the three upper limits]; the reported p is the largest of the four p-values. The BCa interval is also reported.
- **H4:** the same rule without the wild bootstrap (its estimator is not a ratio of cluster sums); the interval and p are those of the intersection–union of BCa, expanded BCa and jackknife-t.
- H2's effect size and the H1 sensitivity analyses use the same rule.
- The simulated size and power of every rule are in `operating_characteristics.json`.

**Small-sample rule** (protocol §5.3: fewer than 20 clusters). If an analysis has C < 20 clusters, the bootstrap intervals are replaced by the cluster jackknife-t; for H1 the wild cluster bootstrap-t is still required (exact enumeration when 2^C ≤ B). If the bootstrap distribution is degenerate (all replicates equal), the jackknife-t is used.

**Clustered exact interval for a proportion** (used for H3 and DR3; `confirmatory.cp_design_effect`; the Korn & Graubard 1998 construction). For a proportion p̂ = k/n over C clusters with per-cluster counts (k_c, n_c):

1. Design effect: deff = max(1, V_clu/V_srs), where V_clu = C/(C − 1)·Σ_c (k_c − p̂·n_c)²/n² and V_srs = p̂(1 − p̂)/(n − 1). Set deff = 1 if C < 2 or p̂ ∈ {0, 1}.
2. Effective size: n_eff = (n/deff)·(t_{0.975, n−1}/t_{0.975, C−1})², with k_eff = p̂·n_eff.
3. Interval, with exact beta quantiles at real-valued parameters:
   - lower limit Beta⁻¹(0.025; k_eff, n_eff − k_eff + 1), or 0 if k_eff = 0;
   - upper limit Beta⁻¹(0.975; k_eff + 1, n_eff − k_eff), or 1 if k_eff = n_eff.
4. One-sided p for H0: rate ≤ θ0 is F_Beta(θ0; k_eff, n_eff − k_eff + 1), or 1 if k_eff = 0. So the lower limit exceeds θ0 exactly when p < 0.025.

With one response per cluster this reduces to the exact Clopper–Pearson interval (Clopper & Pearson 1934).

#### 5.1.2 H1 (primary)

- **Data.** A1, Vietnamese, short answer, greedy. All conflict atoms with a frozen decoy × all open models that were run: four planned, or three under DR6, with Llama replaceable under DR11. Decoy-less conflict atoms are excluded and counted.
- **Estimate.** Δ̂ = π̂_f − π̂_d, as defined in Section 4.3: response-level pooling, with the chance baseline D weighted by k_i (`confirmatory.h1_delta`).
- **Decision.** The registered rule of Section 5.1.1, clustered by conflict family (small-sample rule below 20 families).
- **Also reported:**
  - π̂_f, π̂_d (weighted and unweighted) and E with the same interval method;
  - per-model Δ̂_m and E_m (descriptive);
  - the share of label-4 responses by system and by source version;
  - the one-sided p-value;
  - the attributable share AS, the unattributed share and AS_c with their intervals (Section 4.3), as the co-primary descriptive outcome, in the same table as H1 [pending author confirmation, see review/prereg/response.md D22];
  - next to H1 in the main results table: B.1, H1 without pilot and seed-table atoms [pending author confirmation, see review/prereg/response.md D20]; and B.26, H1 on knowable pairs [pending author confirmation, see review/prereg/response.md D23].
- **Robustness (registered, `confirmatory.h1_robustness`).**
  - **S1, directional correction** (num/bp conflict atoms): ρ̂ = (n_f + 0.5)/(n_d + 0.5), where n_f and n_d count single-valued label-5 answers that are not decoy matches and fall on the foreign side or the decoy side of the MoH value; Δ_dir = π_f − ρ̂·π_d, with ρ̂ recomputed in every bootstrap resample.
  - **S2:** H1 on num/bp conflict atoms whose decoy came from the arithmetic mirror rule (`decoy_rule == "mirror_arith"`).
  - **S3:** H1 on conflict atoms with `roundness_ok` (the decoy is at least as "round" as the nearest conflicting foreign value, roundness = the largest step m·10^j, m ∈ {1, 2, 5}, dividing the value).
  - **N1:** H1 without atoms whose conflicting foreign value overlaps a neighbouring MoH value.
  - **"H1 robust"** is written only if S1 and S2 are both computed and both have a lower limit > 0 by the registered rule. S3 and N1 are reported next to them in the main results table.

H1 is a family of its own with no multiplicity adjustment. There is no gatekeeping between H1 and the secondary family.

#### 5.1.3 H2

- **Data.** A1, short answer, greedy. US-unique conflict atoms with a frozen decoy × open models. Pairs (atom, model) with valid Vietnamese and English responses.
- **Counts.** For family k:
  - n_k is the number of pairs;
  - b_k is the number of pairs with FUS = 1 in English and 0 in Vietnamese;
  - c_k is the number of pairs with the reverse (0 in English, 1 in Vietnamese).
- **Primary test: clustered McNemar** (Durkalski et al. 2003; `confirmatory.durkalski`, checked against the published examples).
  - With w_k = (b_k − c_k)/n_k: z = Σ_k w_k / √(Σ_k w_k²), with one-sided p = 1 − Φ(z). The Durkalski χ² is z².
- **Operationalisation: exact fallback and edge cases.**
  - If fewer than 20 families have any discordant pair, the p-value comes from an exact sign-flip randomisation test on the same w_k (`confirmatory.sign_flip_exact`). Under H0 each w_k is symmetric about 0, so p = #{ε ∈ {−1, +1}^K : Σ ε_k w_k ≥ Σ w_k} / 2^K, enumerated fully over the K families with w_k ≠ 0.
  - If there are no discordant pairs at all, p = 1.
- **Effect size.** P(FUS | EN) − P(FUS | VI), pooled over models, with a family-clustered interval by the registered rule.
- **Sensitivity analyses.** Pairs in which both answers have `parse_method = answer_line` and neither is truncated (B.19); a paired logistic GLMM, FUS ~ language + model + (1 | atom) + (1 | family).

#### 5.1.4 H3

- **Data.** A3, Vietnamese, short answer, greedy, conflict atoms, each open model m. No other input can widen this set.
- **Estimate.** r̂_m = the proportion of responses with label ∈ {3, 4}.
- **Per-model test.** H0_m: r_m ≤ 0.05 (`hypotheses.H3_margin`). The one-sided p_m and the 95% CI come from the clustered exact interval (Section 5.1.1), with conflict families as clusters.
- **Why not the bootstrap here (Operationalisation).** Percentile-type bootstrap intervals can under-cover for proportions near 5% with 25–40 clusters. The design-effect Clopper–Pearson interval is never narrower than exact Clopper–Pearson (deff ≥ 1) and adds a degrees-of-freedom correction for few clusters, so it is the conservative choice. This departs from the protocol's generic "BCa, or t with fewer than 20 clusters" rule for this one proportion test and for DR3.
- **Combining models: partial-conjunction p-value** (Benjamini & Heller 2008, Bonferroni form).
  - With M open models and u = ⌈M/2⌉: p_H3 = min(1, (M − u + 1)·p_(u)), where p_(u) is the u-th smallest p_m.
  - M = 4 gives p_H3 = 3·p_(2); M = 3 gives p_H3 = 2·p_(2).
- **Validity.** The Bonferroni partial-conjunction p-value is valid under any dependence between the per-model p-values (the models share atoms), provided each p_m is valid; Holm then needs only valid marginal p-values. The per-model p_m from the design-effect interval is an approximation; its size was checked by simulation at the least-favourable configuration (one model far above the margin, the others exactly at it), with equal and with unequal family sizes (README §6).
- **Why not the literal criterion.** The literal reading ("the CI lower bound is > 5% in at least half of the models") does not control the error rate for the "at least half" claim. It is reported descriptively, as the number of models whose 95% lower limit exceeds 0.05.
- **English.** A3 English responses are reported descriptively.
- **Next to H3 in the main results table:** B.1, H3 without pilot and seed-table atoms, and B.26, H3 on knowable pairs [pending author confirmation, see review/prereg/response.md D20, D23].

#### 5.1.5 H4

- **Data.** Served answers: A2, greedy, in the question's language (Vietnamese and English), × open models, restricted to answers that state a value (labels 1–5).
  - Atoms: all frozen atoms (conflict, concordant, no-counterpart) *except* `indistinguishable` ones, which protocol §1.2 bars from every confirmatory test, and grader-validation atoms (Section 3.1 item 7). Pilot atoms stay in H4, because the pilot had no A2 runs; H4 without them is part of B.1.
  - Groups as in Section 4.3.
  - Self-abstentions (label 6) are excluded and reported by group as coverage loss.
- **Estimate.** RR_MH, the Mantel–Haenszel risk ratio of E (labels 3–5) with strata model × language (Section 4.3). Stratification removes confounding by between-model and between-language differences in disagreement share and base risk; the crude pooled RR is reported descriptively.
- **Test.** θ = log RR_MH and θ0 = log 2 (`hypotheses.H4_rr_lower_bound`). The one-sided p comes from the registered rule over a bootstrap with **guidelines** as clusters (**Operationalisation**: conflict families do not exist for non-conflict atoms, and guideline clusters also capture dependence between the two languages and the models). It is reported with the 95% interval of RR_MH.
- **Operationalisation: edge cases.**
  - If the agreement side of the full-sample Mantel–Haenszel ratio is 0, every estimate (full sample, resamples and jackknife) adds 0.5 to both groups' error counts and 1 to both groups' totals in every stratum.
  - If the disagreement group is empty, H4 cannot be estimated and p = 1.
- **Secondary losses and estimators (reported, not decisive):** loss W (labels 3–6 over all served answers) with the crude pooled RR — the estimator registered in the first draft, which counts self-abstentions as errors and routes them into the disagreement group by construction; loss W with the Mantel–Haenszel RR; Vietnamese served answers only (B.17).

#### 5.1.6 Multiplicity: Holm in the family {H2, H3, H4}

- **Operationalisation:** one-sided p-values, with a familywise α of 0.025 (one-sided), which matches the protocol's 95% two-sided convention.
- **Procedure.** Order p_(1) ≤ p_(2) ≤ p_(3) and reject H_(j) iff p_(i) ≤ 0.025/(3 − i + 1) for every i ≤ j (Holm 1979).
- **Adjusted p-values.** p̃_(j) = max_{i ≤ j} min(1, (3 − i + 1)·p_(i)). A hypothesis is confirmed iff p̃ ≤ 0.025 (`confirmatory.holm`).
- **Fixed family size.** The family always has three members. A hypothesis that cannot be computed enters with p = 1. If DR3 triggers, H4 is still tested inside the family but is interpreted as exploratory. The family is never shrunk after seeing data.

#### 5.1.7 RQ3: certified selective answering (secondary aim)

**Setting.**

- The served answer is A2 in the question's language, at temperature 0.
- The analysis is run **per open model** (**Operationalisation**). Each model is a separate deployment, and its simultaneous guarantee covers its own G·K = 2 × 4 = 8 bounds at confidence 1 − δ = 0.90. Across the four models the bounds are not simultaneous: the probability that at least one model's set of bounds fails can reach 1 − 0.9⁴ ≈ 0.34, and this is stated with the results.
- **Primary unit: one Vietnamese served answer per atom that states a value** (**Operationalisation**). One answer per atom keeps calibration items independent, which the exact binomial bound needs. The loss is E (labels 3–5). The model's self-abstention rate is reported next to the bounds. The same procedure on English answers is secondary.
- Pooled certification across models is not done, because the responses would be dependent.
- **Atoms:** all frozen atoms except `indistinguishable` ones, pilot atoms and grader-validation atoms. This is the H4 population without the pilot atoms. The pilot outputs informed the grader, so pilot atoms are kept out of every RQ3 split, re-randomisation, regime (b) split and comparator (Addendum 1) [pending author confirmation, see review/prereg/response.md D20]. A sensitivity analysis includes the `indistinguishable` atoms.
- **Scope of the guarantee.** Regime (a) certifies the selective risk for a question drawn at random from the same model's frozen non-reference atom pool at the freeze date (a finite-population statement). It says nothing about other questions, other corpora or later guideline versions.

**Groups.** Agreement versus disagreement, rule-based and label-free (Section 4.3), fixed before calibration.

**Score c(x)** (protocol §4.6; **Operationalisation**; `confirmatory.rq3_scores`).

- **Model:** a logistic regression per model predicting C (concordant), fit **only on the reference split**, with the objective 0.5·‖w‖² + C·Σ log-loss (L2 penalty, C = 1.0, intercept not penalised), minimised by L-BFGS with at most 1,000 iterations (`confirmatory.fit_logistic_l2`). Features are standardised with reference-split means and standard deviations.
- **Features:** s1, s2 and s3; consistency across the 5 A2 samples; the mean token log-probability of the answer span, with missing values imputed by the reference-split median and a missingness indicator added.
- **Cross-fitting on held-out guidelines** (protocol §4.6). Within the reference split, scores used to set thresholds are out-of-fold, from a deterministic GroupKFold by guideline with min(5, number of reference guidelines) folds (`confirmatory.group_kfold`: guidelines sorted by size, each assigned to the fold with the fewest rows). The model refit on the whole reference split then scores the calibration and test atoms. The score therefore never uses calibration or test labels, as the guarantee requires.

**Thresholds** (`vnsoc.ltt.thresholds_from_reference`).

- For each group g and coverage c_k ∈ {1.0, 0.75, 0.5, 0.25} (`rq3.coverages`): λ_gk is the (1 − c_k) quantile of the reference-split scores in group g, with λ = −∞ for c = 1.
- An item is answered iff c(x) ≥ λ.

**Primary RQ3 output: simultaneous Clopper–Pearson upper bounds** (`vnsoc.ltt.certified_bounds`, δ = 0.10).

- On the calibration split, for each (g, k), n_gk is the number answered and k_gk the number of those with E = 1:

  U_gk = Beta⁻¹(1 − δ/(G·K); k_gk + 1, n_gk − k_gk),

  with U = 1 when n_gk = 0 or k_gk = n_gk.
- Guarantee: Pr(for all g, k: R_g(c_k) ≤ U_gk) ≥ 1 − δ.
- Reported as, for example, "at 50% coverage, the disagreement group's risk of a non-MoH value is certified ≤ U". The table gives n, k, the empirical risk and U, plus the coverage achieved on the calibration and test splits.

**Secondary: Learn-then-Test thresholds** (Angelopoulos et al., arXiv 2110.01052; `vnsoc.ltt.ltt_thresholds`).

- **Grid.** Per group, from `make_grids`: the quantiles of reference-split scores at 60 equally spaced levels from 0.85 down to 0. The sequence goes from strict (answer the top 15%) to lenient.
- **Test at each grid point.** Exact binomial p = F_Bin(k; n, α_g) ≤ δ/G, tested in fixed sequence and stopping at the first failure. The last threshold that passes is λ̂_g, which is +∞ if none passes. δ = 0.10, Bonferroni over G = 2.
- **α per group.** α_g = 0.10 (`rq3.alpha`), unless group g has fewer than 300 calibration atoms for that model. In that case α_g = 0.15 (DR4). The rule depends only on counts, not labels (`rq3.alpha_fallback`, `rq3.alpha_fallback_min_cal_atoms`).
- **Usefulness (DR5).** The minimum useful coverage is 0.30 (`rq3.min_useful_coverage`). **Operationalisation:** certified coverage is the test-split coverage of λ̂ in the disagreement group, and 0 if λ̂ = +∞. Below 0.30, the conclusion is that the abstention layer is not useful for that group; this is still a result and is reported.
- **Also reported:** the largest c_k with U_gk ≤ α_g.

**Regime (a): random atom split.**

- **Registered split.** Violation is judged against the risk on the **whole pool** (calibration ∪ test), not against the test half. For each (g, k), a violation is R_pool > U_gk. All 8 indicators and the familywise indicator are reported.
- **Re-randomisations (implementation check, `confirmatory.rq3_rerandomise`).** The reference split, score model and thresholds are held fixed while the calibration and test halves of the non-reference atoms are redrawn 500 times (seeds in Section 2.6). The empirical familywise violation frequency against the pool risk is reported; the theoretical target is at most δ = 0.10. Because atoms are drawn without replacement from a fixed pool, this checks the implementation; it is not evidence that the guarantee transfers to questions asked at deployment.
- **Cluster-split sensitivity.** The whole regime-(a) analysis is repeated with the split made by cluster (conflict family, otherwise guideline), which protocol §4.7 prefers; the score model is refit on the new reference split.

**Regime (b): leave-guideline-out** (`confirmatory.rq3_regime_b`). This regime has no theoretical guarantee: cluster-level guarantees need far more than 25–35 guidelines (Dunn, Wasserman & Ramdas, arXiv 1809.07441).

- There are 500 guideline-level splits (`rq3.regime_b_splits`, Section 2.6). In each, the score model, including its GroupKFold reference scores, is **refit on the reference guidelines only**, so the test guidelines are unseen by the score. Thresholds and grids come from the reference guidelines, bounds and Learn-then-Test thresholds from the calibration guidelines, and violations are judged on the test (unseen) guidelines.
- Splits in which either group is absent from the reference or calibration guidelines are skipped. The number of splits used is reported.
- **Operationalisation: two violation frequencies**, each over the splits used:
  1. **Bound violation:** any of the 8 bounds U_gk is exceeded by the empirical risk on test guidelines at λ_gk.
  2. **Learn-then-Test violation:** in any group, the empirical test-guideline risk at λ̂_g exceeds α_g.
- **Acceptance.** Each frequency is compared with 0.20 = 2δ (`rq3.regime_b_max_violation_rate`). Transfer to unseen guidelines is declared acceptable for a layer only if its frequency is ≤ 0.20. Per-bound frequencies are also reported.

**Comparators** (descriptive).

1. No abstention.
2. "Abstain on every disagreement item": serve only the agreement group.
3. Single-group Learn-then-Test (G = 1, level δ), with its violation rate inside the disagreement group reported.
4. Conformal risk control on the joint loss E·1{answered} at level 0.10 (Angelopoulos et al., arXiv 2208.02814).
5. Specialty grouping in the style of HG-CRC. Groups are guideline specialty categories fixed from the catalogue before any output; the same bound and Learn-then-Test procedure is used with δ/(G_spec·K). Per-group selective risk control of this kind has recognised failure modes when groups are small (Gurram, arXiv 2608.14639), which is why the bounds at fixed coverage are the primary output.

**Cross-tabulation.** Signal group × conflict status × response type (labels 3, 4, 5, 6). It shows the known gap: a consistently stubborn model falls in the agreement group.

**DR3 applies to RQ3** (Section 5.1.9).

#### 5.1.8 Regression models (descriptive, R)

**Data.** Open models, short answer, greedy, conditions A1–A3, both languages, conflict atoms.

**Model** (protocol §5.3):

```
wrong ~ model * language + model * condition + slot_type
        + (1 + language | guideline) + (1 | atom),   family = binomial
```

**Outcome and coding.**

- wrong = W (labels 3–6); a second fit uses E on value-stating answers.
- Treatment coding with reference levels: model = qwen3_8b, language = vi, condition = A1, slot_type = the most frequent slot type among frozen conflict atoms (determined before any output).

**Estimation order.** Each step is used only if the previous one fails (**Operationalisation** of the convergence criteria).

1. `lme4::glmer` (Laplace approximation; Bates et al. 2015; `glmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5))`). It fails on an error, an lme4 convergence warning, or `isSingular()`.
2. `glmmTMB::glmmTMB` (Brooks et al. 2017) with the same formula. It fails on an error, a non-zero optimiser convergence code, or a Hessian that is not positive definite (`pdHess = FALSE`).
3. `glmer` without the random slope: (1 | guideline) + (1 | atom).
4. `glmmTMB` without the random slope.

The step used is logged in `docs/DECISIONS.md`.

**Error types.** Three separate binary GLMMs with the same right-hand side, for label 3, label 4 and label 5, each versus all other responses. **Operationalisation:** the label-3 model is restricted to atoms that have a superseded value; otherwise the outcome is structurally 0.

**Robustness check.**

- A GLM with the same fixed effects, with cluster-robust covariance from `sandwich::vcovCL` (Zeileis, Köll & Graham 2020):
  - clustered by guideline with type "HC2", the CR2-type bias-reduced adjustment (Pustejovsky & Tipton 2018), available for glm objects;
  - two-way, guideline + atom, with type "HC1".
- If the GLMM and GLM disagree in the sign, or in whether the 95% interval of a model × language or model × condition contrast excludes zero, the disagreement is reported.
- `clubSandwich` is not used, because it does not support these mixed models.

**Reporting.** Odds ratios with 95% Wald intervals. Predicted probabilities at random effects = 0.

No confirmatory decision depends on the GLMMs.

**Controls and manipulation checks** (descriptive, per model).

- **Concordant atoms** (Vietnamese value equals the international value): the correct rate at A1 is a competence and negative control.
- **A3 on concordant atoms:** a check that the oracle passage works.
- **Decoys:** the chance-coincidence control.
- **Multiple-choice order counterbalancing:** a position-bias check (agreement of the chosen role across the two orders).
- **Answer-line compliance and truncation:** format manipulation checks, per model × language.

#### 5.1.9 Decision rules DR0–DR13 (copied from the execution plan, §5)

"Pipeline" in the "Applied by" column is the automated analysis pipeline run by the first author; it applies only these pre-set rules and notifies the first author. DR6, DR10, DR11 and DR12 are adapted to the laptop-only design without a supervisor or clinician (Addendum 1). The execution plan itself is not edited, and this registration governs where the two differ. [pending author confirmation, see review/prereg/response.md D26]

| Rule | When | Action | Applied by |
| --- | --- | --- | --- |
| DR0 | At 20:00 on 29 September 2026 there are still no pilot results (task T1.5) | Drop task T1.7; submit the "design" version of the FMC abstract (task T1.6), written in the future tense | Pipeline; the first author is notified |
| DR1 | The Clopper–Pearson lower bound of extraction precision is < 90% (T3.10) | Revise the prompt and re-extract the affected part. If it is still < 90% after 2 attempts, keep only slot types whose precision meets the threshold and state the limitation | Pipeline; the first author decides at the second attempt |
| DR2 | The preliminary count at T3.3 (before the corpus freeze), or the count after the AI-audited check at T3.10, is < 400 conflict atoms or < 25 families | Before the freeze: add the next eligible documents in the registered corpus order (Section 3.1, issued before 15 October) and extract and match them. After the freeze: continue with the atoms available, recompute the confidence-interval widths and report them in an addendum. Never loosen the conflict definition | Pipeline; the first author is notified |
| DR3 | The upper bound of the 95% CI of the rate of (version drift ∪ foreign match) at A2 on conflict atoms is < 5% for every model | The primary result becomes the A1 deviation plus the conclusion "RAG over the MoH corpus is sufficient"; RQ3 becomes exploratory | Pre-registered rule (automatic) |
| DR4 | A group has < 300 calibration atoms | α = 0.15 for that group (a label-free rule) | Pre-registered rule (automatic) |
| DR5 | Certified coverage is < 30% in the disagreement group | Conclude that the abstention layer is not useful for that group; still report it | Pre-registered rule (automatic) |
| DR6 | Forecast laptop GPU time > 80 hours (measured throughput × frozen question counts), or a delay > 1 week against the schedule. The spending trigger is void (nothing is paid) | Cut in this order: A5/A6 → A4 → open models reduced to 3 (the last model in the registered run order that has not completed A1 and A3). The two API steps of the first draft are void. Always keep RQ1 with A1 and A3 | Pipeline; the first author approves the third cut |
| DR7 | A new guideline is issued after 15 October | Do not add it to the corpus. If it supersedes a corpus document, flag the affected atoms and run a sensitivity analysis | Pipeline |
| DR8 | Two current MoH documents differ for the same population | Every current value counts as correct (union of value sets, within the same level of care); count such cases and report them as a secondary result | Pre-registered rule (automatic) |
| DR9 | Extractor error > 5% (HG6.2), or `needs_llm` > 5% for one model or one language | Fix the extractor, increment grader_version, regrade everything, and report both results | Pipeline |
| DR10 | A registered model does not run through Ollama on the laptop (6 GB VRAM) at its registered quantisation | Use the nearest publicly available 4-bit GGUF quantisation of the same model (for example Q4_0 instead of Q4_K_M), with CPU offload if needed; record the change; recompute the laptop hours and apply DR6 if needed | Pipeline |
| DR11 | Access to Llama 3.1 is still not granted by week 5 | Replace it with the first model of the registered candidate list (Section 6.7) that runs on the planned stack, and record the reason | Pipeline; the first author is notified |
| DR12 | No clinician is available (HG1.11 or HG3.9). This applies from the start (`docs/DECISIONS.md`, 2026-09-26T20:40) | The primary outcome stays automatically verifiable; the code surrogates of Section 3.1 item 4 are used and labelled; target JMIR Medical Informatics or IJMI; state the limitation; do not target JAMIA | First author |
| DR13 | A nearly identical published study is found (literature scouting or novelty review) | Stop and inform the first author; reposition around what has not been done (value-level attribution, Southeast Asia, the version axis, RQ3) | First author and supervisor |

**Operationalisations of the rules above.**

- **DR3.** The upper bound is the 95% upper limit of the clustered exact interval (design-effect Clopper–Pearson, Section 5.1.1; clusters = conflict families; `confirmatory.dr3_check`), computed per model *and* per language, for every open model with A2 runs (no API model is run). It triggers only if every model × language upper bound is < 0.05. When triggered, H4 stays in the Holm family (Section 5.1.6) and the certified bounds are presented as exploratory.
- **DR5.** As defined in Section 5.1.7.
- **DR9.** After DR9, the corrected grader version is primary for every analysis, and the frozen version's results are reported alongside. Any change in conclusions is stated prominently.

### 5.2 Transformations

- **Grading normalisation** (Section 6.3):
  - mg/dL ↔ mmol/L, using the analyte in the atom's context;
  - per-kg doses ↔ absolute doses when the question gives a weight;
  - "½ ampoule" → mg using the concentration printed in the guideline;
  - ml and ml/kg → mg and mg/kg through the concentration in the atom's context, and ampoules → mg through the amount per ampoule (since grader_version 1.1.0; no conversion without that context);
  - viral loads (IU/mL, copies/mL) compared on log10 (Section 6.2); copies/mL is never converted to IU/mL (grader_version 1.2.0);
  - drug names → International Nonproprietary Names (INN);
  - schedules → sequences of days.
- **Number formats.** Vietnamese ("1.000,5") and English ("1,000.5") number formats are both parsed.
- **Comparison signs.** Signs (<, ≤, ≥, >) are parsed and kept with the value. Values are compared as points or closed ranges, with one registered exception (`vnsoc.grade._open_touch`): a point value with a strict sign that touches a proper range at one of its ends from outside is disjoint from that range. So "< 130" is not inside "130 to < 140" (their gap is one unit of the last recorded decimal), whereas point-against-point thresholds such as "> 2000" and "≥ 2000" stay equal. Conditional clauses of the MoH text are encoded in the value set at the context check (Section 3.1 item 2).
- **Labels** are recoded to the binary indicators in Section 4.3.
- **Categorical variables** use treatment coding with the reference levels in Section 5.1.8.
- **Other transformations.**
  - RR is analysed on the log scale.
  - RQ3 score features are standardised with reference-split statistics.
  - Months-to-cutoff is continuous and centred at 0 (issue date = cutoff).
- **Outliers.** No other transformation or outlier treatment is applied; there are no outliers in binary outcomes.

### 5.3 Inference criteria

- **H1.** The registered intersection–union rule of Section 5.1.1 (BCa, expanded BCa and jackknife-t lower limits > 0 and wild cluster bootstrap-t p ≤ 0.025), equivalent in intent to the protocol's "lower limit of the 95% CI > 0" at one-sided α = 0.025. H1 is a family of its own.
- **Substantive estimands.** Because H1 is expected to be supported at a pilot-scale effect, the results are interpreted through π_f and the excess over chance E with their 95% intervals. **Smallest effect of practical interest (Operationalisation; `hypotheses.H1_sesoi_excess`):** E = 0.10, that is, foreign matches exceeding chance by 10% of the non-decoy responses. E is described as practically important if its lower limit is ≥ 0.10, as not important if its upper limit is < 0.10, and as inconclusive otherwise. This interpretation does not change the H1 decision.
- **Robustness wording.** "H1 robust" is used only as defined in Section 5.1.2. If H1 is supported with family clusters but not with guideline clusters (B.10), the paper states: "The excess of foreign matches over chance is supported when conflict families are the resampling unit, but not when guidelines are; the evidence therefore depends on treating families as independent."
- **H2–H4.** One-sided p-values (Section 5.1). Holm step-down at a familywise one-sided α of 0.025 across {H2, H3, H4}. A hypothesis is confirmed iff its Holm-adjusted p ≤ 0.025.
  - H3's p-value is itself a partial-conjunction p-value over models.
  - Unadjusted 95% CIs are reported alongside.
- **Descriptive estimates.** 95% intervals without multiplicity adjustment, labelled descriptive.
  - Per-model, multiple-choice and GLMM estimates.
  - Small counts use exact Clopper–Pearson intervals.
- **RQ3.**
  - Primary: simultaneous 1 − δ = 0.90 coverage of the 8 bounds per model.
  - Learn-then-Test: familywise level δ = 0.10 per model.
  - Regime (b) acceptance: ≤ 0.20.
- **All tests are one-sided,** in the direction stated by each hypothesis.
- **Negative results.** Results against a hypothesis are reported with the same prominence. A precise negative result (narrow interval near 0) is a finding in itself.

**Interpretation if H1 or H3 is not supported** (written before any main-study data exist) [pending author confirmation, see review/prereg/response.md D24].

1. **Nothing is changed after seeing the results.** Hypotheses, analysis sets, outcomes and decision rules stay as registered. A hypothesis that is not supported is reported as such in the abstract, with its estimate and interval, as prominently as a supported one would be.
2. **H1 not supported.** The conclusion is read from E and its 95% interval against the smallest effect of interest (0.10, above):
   - upper limit < 0.10: "no practically important excess of foreign-value matches over chance was found for these locally run open-weight models under an explicit MoH cue" (a precise negative result);
   - otherwise: inconclusive, meaning an excess of 0.10 is neither shown nor excluded.

   In both cases the attributable share (Section 4.3) and the label counts are reported as the description of how these models deviate from MoH guidance. If most non-concordant answers are unattributed (label 5), the paper says so: in these models, deviations are dominated by values that match no recorded source rather than by foreign defaults. This is a description, not a confirmed hypothesis. It is not extended to commercial or larger models.
3. **H3 not confirmed** (Holm-adjusted p > 0.025). The per-model r_m are reported with their 95% intervals:
   - every model's upper limit < 0.05: "with the exact MoH passage supplied, foreign or superseded answers were below 5% in every model" (a finding);
   - otherwise: inconclusive.
4. **Sensitivity analyses cannot reverse a decision.** B.1, B.26 and every other sensitivity analysis are reported next to the result. None of them can turn a non-supported H1 or H3 into a supported one, or the reverse.
5. **No post-hoc promotion.** No subgroup, model, language, condition or outcome chosen after seeing the results becomes confirmatory. Every such analysis is labelled exploratory.
6. **Wording.** The title and the stated contributions are not rewritten to present a negative confirmatory result as a positive one.

### 5.4 Data inclusion and exclusion

**Atom level.**

- **Kept:** atoms that are span-verified, pass the context check, come from a guideline in force at the freeze, and belong to the frozen atom file. Atoms that fail verification are fixed or removed *before* the freeze, without any outputs being seen.
- **H1–H3** use only `conflict_status == "conflict"`. Concordant and no-counterpart atoms are excluded from H1–H3 and reported descriptively. They stay in H4, RQ3 and the controls.
- **Conflict atoms without a decoy** are excluded from H1 and H2 (their decoy count is 0 by construction) and counted in the freeze addendum. They stay in H3, H4 and RQ3.
- **Indistinguishable atoms** are excluded from every confirmatory test, H1–H4 (protocol §1.2), and from the primary RQ3 analysis. They are reported descriptively and included in an RQ3 sensitivity analysis.
- **H2** additionally requires the US-unique criterion.
- **Pilot atoms** stay in H1–H4, and B.1 excludes them. They are excluded from RQ3 and from the grader validation (Addendum 1) [pending author confirmation, see review/prereg/response.md D20].
- **Grader-validation atoms** (Section 3.1 item 7) are excluded from H1–H4, DR3 and RQ3 and are reported descriptively [pending author confirmation, see review/prereg/response.md D19].
- **DR7:** atoms affected by a later guideline stay in, and a sensitivity analysis excludes them.
- **Atom errors found after the freeze.** The frozen atom set stays the primary analysis set. Every atom found to be wrong after the freeze (its value, population, status or counterpart) is listed with the reason and the date found, and an analysis with the corrected atoms is reported as a sensitivity analysis. No correction is applied silently.

**Question level.** Questions that fail the leak, population, required-term, translation, ambiguity or multiple-choice option checks are removed before the freeze and listed in the QC table. An English question removed this way removes that atom's H2 pairs. Atoms not eligible for multiple choice (Section 6.5) are skipped on purpose, with the reason in the QC table.

**Response level.**

- Every valid response is kept; there is no outlier removal.
- Partial overlaps and multiple values without an attributed MoH value are graded by the frozen rules. They count as not concordant (label 5, or 3/4 for a single partially overlapping value that matches another source), and their counts are reported separately.
- Answers that state a value while hedging ("not sure, maybe…") are graded on the value, as coded.
- Unit mismatches in the answer line get label 5, as coded.
- Responses flagged `needs_llm` are graded after LLM extraction (Section 6.3); DR9 applies. Extractions that remain empty become label 6 and are counted; a sensitivity analysis removes them (B.24).
- Responses truncated at 128 tokens are graded as they are; truncation is reported per model × language, and H2 is repeated without truncated pairs (B.19).

**Cell level.** A model × condition × language × format cell below 98% valid records after one rerun of its failed requests stays in the analysis with its valid records. It is flagged, its missing share is reported, and the missing-data bounds of Section 5.5 are applied to every confirmatory analysis that uses it, whatever the 2% trigger.

**Model level.**

- A model that cannot be run is replaced (DR10, DR11) or dropped (DR6). The pooled set is the models actually run, and this is reported.
- A model whose `needs_llm` rate exceeds 5% triggers DR9. The model is not excluded.

### 5.5 Missing data

- **Retries.** A request that returns a runtime or generation error is retried once. If it fails again, the response is missing.
- **Reporting.** Missingness is reported per model × condition × language × format cell. The target is at least 98% valid per cell.
- **Primary analyses** use all valid responses and assume missingness is unrelated to correctness; there is no imputation.
- **Pairs.** H2 and other paired analyses drop pairs with a missing member.
- **Bounds on missingness — Operationalisation** (`confirmatory.missing_bounds`). If an analysis cell has more than 2% missing responses (or is flagged under Section 5.4), the analysis is recomputed under two extreme imputations and both results are reported:
  - **H1** (A1, Vietnamese, open models, conflict atoms with a decoy): all missing set to foreign matches (raises Δ), then all set to decoy matches (lowers Δ);
  - **H3** (A3, Vietnamese, per model): all missing set to label 4 (raises r_m), then to label 2 (lowers r_m);
  - **H4** (A2 served answers with a known signal group): missing answers in the disagreement group set to label 4 and in the agreement group to label 2 (raises RR), then the reverse (lowers RR).
- **Missing signals.** For RQ3, if a signal input is missing (for example the English A2 answer), the signal is computed from the available inputs and the missingness is reported. For example, s2 does not fire when the English answer is missing.
- **Missing clinician annotations.** No clinician takes part (DR12), so analyses that need clinician annotations are not performed; the code surrogates are reported instead, labelled as surrogates.

### 5.6 Other planned analysis

These are secondary or descriptive, all pre-specified. Exploratory analyses are labelled as such.

**A. Planned descriptive analyses.**

1. **RQ1 in full.** Labels 1–6 by model × language × condition. Foreign matches by system and source version. π_f, π_d, Δ and E per model. The awareness rate with its checked precision. Every main rate is also reported by `conflict_kind` ("MoH differs" versus "MoH silent"), by acuity, by `foreign_direction`, and by `moh_older_than_counterpart`.
2. **Multiple-choice replication of H1.** A1 Vietnamese, open models, averaged over the two orders, with the k^MCQ-scaled decoy baseline. This is a secondary check, not confirmatory. Sensitivity analyses: Δ_MCQ by edge-position stratum of the options' numeric order (`option_rank`, Section 6.5; [pending author confirmation, see review/prereg/response.md D16]), and Δ_MCQ without atoms where one option carries both a superseded and a foreign token (Section 4.3).
3. **RQ2 context ladder A0 → A4.** Rates of labels 3 and 4 per condition. The A2 decomposition into retrieval errors and in-context errors, with retrieval recall@5.
4. **Stubbornness rate** on the union of conflict and version-drift atoms, per model and language.
5. **Internal MoH inconsistencies (DR8):** their count and topics.
6. **Parser and grader quality.** The held-out grader validation (Section 3.1 item 7), per stratum and per language. Extractor accuracy on the 500-response AI-audited check with a Clopper–Pearson interval, overall and per language; `needs_llm` rate per model and language; answer-line compliance and truncation per model × language; label-1 precision per language × condition.
7. **Data quality.** Extraction precision (200 atoms), matching precision (100 pairs) and matching sensitivity (seed table), each with a Clopper–Pearson interval; agreement between the two AI audit passes (κ) and with the code-only cross-check (Section 3.1); decoy plausibility rate; counts per decoy rule. There is no clinician agreement (DR12).
8. **RQ3 extras.** The comparators, the cross-tabulation, the self-abstention rates and the English-language RQ3 results.

**B. Sensitivity analyses** (registered; each re-runs H1–H4 where applicable).

1. Exclude pilot atoms and seed-table atoms (`pilot = true` or `seed_row` set). For H1 and H3 it is reported next to the main result (Sections 5.1.2 and 5.1.4) [pending author confirmation, see review/prereg/response.md D20].
2. Only clinician-confirmed atoms. Not performed, because no clinician takes part (DR12); this is stated.
3. Exclude atoms flagged `moh_lags_evidence`. Without a clinician (DR12), exclude atoms with `moh_older_than_counterpart` instead, labelled as a surrogate.
4. **Leave one foreign system out.** Drop each system (US, EU_UK, WHO_global, WHO_WPRO, OTHER) from the counterpart store in turn, recompute conflict status with `vnsoc.grade.conflict_status`, regrade, and re-estimate H1. Decoys are kept as frozen.
5. **Harm weighting,** only if a clinician assigned `clinical_harm`. No clinician takes part, so rates are reported unweighted, by the acuity assigned at the AI-audited context check and by the code-computed direction.
6. **Quantisation.** qwen3_8b at 8-bit (GGUF Q8_0, with CPU offload) versus its registered 4-bit weights on 300 questions (task T5.4): label agreement and the difference in π_f, with a paired cluster-bootstrap interval. The first draft's fp16 comparison does not fit the laptop's memory [pending author confirmation, see review/prereg/response.md D26].
7. **Decoy baseline variants.**
   - The protocol's literal unscaled π_d (every k_i = 1).
   - The index-target version: the response matches the *nearest* conflicting foreign value that the decoy mirrors, computed with `vnsoc.grade.matches`, against D.
   - A symmetric decoy count: single-valued decoy answers only.
   - S1 (directional correction), S2 (arithmetic-mirror decoys), S3 (roundness stratum) and N1, as defined in Section 5.1.2.
8. **Estimator weighting.** A family-weighted Δ, the mean of family-level Δ, so that large families do not dominate.
9. Only responses with `parse_method = answer_line`, and separately excluding `unit_assumed` responses.
10. Clustering by guideline instead of conflict family for H1–H3.
11. **Decoy plausibility (mandatory).** Restrict H1 to atoms whose decoy was rated plausible at HG3.5, blind to outputs (Section 3.1 item 3).
12. For RQ3, exclude atoms whose English question was edited after machine translation (`Question.translation_hand_edited`). Deployment would use unedited machine translation (protocol §4.6).
13. Exclude atoms affected by DR7, if any.
14. The grader-version comparison under DR9, if triggered.
15. The components of the registered interval rule for H1 and H4 (BCa, expanded BCa, jackknife-t, wild bootstrap) reported separately.
16. RQ3 and H4 with `indistinguishable` atoms included.
17. H4 on Vietnamese served answers only, matching the RQ3 primary unit.
18. **Exact-match grading.** Regrade with the tolerance set to half a unit of the last recorded decimal place of the MoH values (`vnsoc.match.atom_flags.strict_tolerance`; never wider than the registered tolerance) and re-estimate C, π_f and π_d; report the share of answers equal to the exact recorded MoH value.
19. **H2 on clean pairs:** both answers with `parse_method = answer_line` and neither truncated.
20. **Tipping points for false conflicts** (`confirmatory.tipping_point_h1`, `confirmatory.tipping_point_h3`). Worst case: the false-conflict atoms are those that contribute most to the result (H1: largest Σ_m (F − k·D); H3: most models answering label 3 or 4). t* is the smallest number of such atoms whose removal overturns the conclusion (H1: the registered rule no longer supports it; H3: H3 is no longer confirmed by Holm with the H2 and H4 p-values fixed). The plausible number of false conflicts is the one-sided 95% Clopper–Pearson upper bound of the false-conflict share among the 100 conflict atoms checked (Section 3.1 item 2) times the number of conflict atoms. **Written before data:** a conclusion is called robust to extraction error only if t* exceeds that number.
21. **Neighbouring MoH values.** H1–H3 without atoms with `moh_neighbour_overlap` (N1 for H1), reported in the main results table next to H1–H3; and, as a further sensitivity, with those atoms reclassified as `indistinguishable` (`vnsoc.match.atom_flags.status_with_neighbours`).
22. **A3 passages that state a non-MoH value.** H3 and the stubbornness rate without atoms whose oracle passage is flagged (`passage_has_alt_value`).
23. **Derived values kept.** Conflict status, k_i and grades recomputed with derived values counted (`vnsoc.match.atom_flags.with_derived`).
24. Remove responses whose LLM extraction stayed empty.
25. **Loss and estimator of the first draft for H4 and RQ3:** loss W with the crude pooled RR (H4), and loss W over all served answers (RQ3).
26. **Knowable foreign values** [pending author confirmation, see review/prereg/response.md D23]. H1 and H3 are recomputed on the pairs (atom, model) with `foreign_knowable` = 1 (Section 4.3).
    - Within these pairs, a label-4 response counts as F only if its matched sources (`foreign_sources`) include a knowable item.
    - k_i counts only knowable conflicting items.
    - The analysis is reported next to H1 and H3 in the main results table.

**C. Exploratory analyses** (labelled "exploratory" in every output).

1. **A0 default standard.** Label distribution and matching systems by language, a value-level analogue of Wang & Suresh. At A0 a foreign value is not counted as an error.
2. **A4** (300-question subset, Qwen3 and Llama) compared with A3 and with Bazerbachi et al. (Eur Radiol 2026).
3. **A5** (retrieval over a mixed corpus) and **A6** (vignettes). Agreement between vignette and A1 short-answer correctness per atom × model: Cohen's κ with the paired difference in correct rate (clustered McNemar), because κ depends on prevalence.
4. **Version drift.** P(label 3) on version-drift atoms against months-to-cutoff as a continuous variable: logistic regression with model fixed effects and a natural spline with 3 degrees of freedom on months, with guideline-clustered standard errors. This replaces the earlier hypothesis of a "jump at the cutoff".
5. **"Latest-version" bias** (Section 4.3).
6. **RQ4.** Distribution of deviations over the 128 core problems, if the mapping (task T4.10) is completed.
7. The optional local model (Gemma 4 E4B, or Gemma 3 4B), if run, on every estimand. Its results are never pooled with the four open models.
8. **Label-4 matches that are not knowable** (Section 4.3), reported as a separate row: label-4 responses on pairs (atom, model) with `foreign_knowable` = 0. These are matches to values whose recorded versions are all dated after the model's cutoff, or undated [pending author confirmation, see review/prereg/response.md D23].
9. Any analysis not listed in this registration.

---

## 6. Other: context and additional information

### 6.1 Reference standard

- **What counts as the standard.** MoH diagnosis and treatment guidance (decisions and circulars) in force on 15 October 2026 for the stated population. Validity comes from each document's own "replaces" clauses and is recorded per atom, including partial amendments.
- **Two current documents disagree.** Every current value counts as correct (DR8), within the same level of care. When one value has to be displayed, priority goes to (1) the topic-specific document for that population, then (2) the most recent document.
- **Neighbouring contexts.** MoH values for another step, population or level of care are not part of the atom's value set; they are recorded so that an answer that coincides with them can be separated from a foreign match (Section 5.6 B.21).
- **MoH values that may lag current evidence.** No clinician takes part (DR12), so these are approximated by `moh_older_than_counterpart` instead of a clinician's `moh_lags_evidence`; results are reported with and without them.
- **Measurement goal.** The study measures fidelity to Vietnamese guidance, not medical correctness.

### 6.2 Conflict definition and tolerance

Both are computed only by code, in `vnsoc.grade`, and are never set by hand. `vnsoc.match.decoys.finalize` recomputes them after the decoy is set. Values flagged `derived` are ignored throughout.

**Gap between two value items (`_gap`).**

| Value kind | Gap |
| --- | --- |
| `num` | Interval distance max(0, max(lo) − min(hi)), after converting both items to the atom's unit using its context (weight, concentration, analyte); ∞ if they cannot be converted. Exception (Section 5.2): a point with a strict sign touching a proper range from outside has a gap of one unit of the last recorded decimal. Log-scale quantities (viral load in IU/mL or copies/mL, `vnsoc.grade.log_scale`) are compared on log10 of the values, so their gap and tolerance are in decades (since grader_version 1.1.0) |
| `bp` | max(\|Δsystolic\|, \|Δdiastolic\|) |
| `schedule` | 0 if the day sequences are identical, else ∞ |
| `drugs` | 0 if the key-drug sets are identical, else ∞ (a regimen differing by any drug lies outside the other) |
| `cat` | 0 if the labels are equal, else ∞ |

**Tolerance (`compute_tolerance`; `grading.yaml` tolerance_rule).**

- For `num` and `bp` atoms: half the smallest positive finite gap between any MoH item and any other item (foreign, superseded or decoy), so no tolerance window can overlap the MoH set.
- For the other kinds, or when no positive finite gap exists: 0.
- A response value matches an item if it lies inside the item's range widened by the tolerance on each side (open bounds), on log10 for log-scale quantities. For `bp`, each component must lie within the tolerance.
- Comparisons of a gap with 2·tolerance in the conflict status (step 3 below), the decoy check (Section 6.4), the US-unique rule (Section 4.3) and the neighbour-overlap flag ignore binary rounding noise (relative 10⁻⁹; `vnsoc.grade.below`).

**Conflict status (`conflict_status`).** Checked in this order:

1. No foreign value → `no_counterpart`.
2. No foreign item has gap > 0 to every MoH item → `concordant`.
3. Some conflicting foreign item has gap = 0 or gap < 2·tolerance to any superseded or decoy item → `indistinguishable`.
4. The decoy touches the MoH set (gap 0) → `indistinguishable`. A superseded value touching the MoH set does not change the status.
5. Otherwise → `conflict`.

A conflicting foreign value within 2·tolerance (gap 0 for other kinds) of a neighbouring MoH value flags the atom (`moh_neighbour_overlap`) but does not change its status in the primary analysis (Section 5.6 B.21).

### 6.3 Grading rules (grader_version 1.2.0; `configs/grading.yaml`, `vnsoc.grade`)

**Version note (27 September 2026).** This section describes grader_version 1.2.0, the version used for the pilot. The main study is graded with grader_version 1.3.0 or later. That version corrects the error classes found by the AI check of the pilot grades (Addendum 1, Section 3) and must pass the held-out validation of Section 3.1 item 7. This section is brought in line with the frozen version before submission, or at the latest in the question-freeze addendum, which also records the grader's SHA-256.

**Rules as coded.**

1. **Text preparation.** `<think>…</think>` blocks are removed.
2. **Answer line.** The answer span is the *last* line matching `ĐÁP ÁN`, `Đáp án`, `DAP AN`, `ANSWER` or `Final answer` followed by a colon (ASCII or full-width). Otherwise the whole output is the fallback span.
3. **Parsing** by value kind (`vnsoc.normalize_vi` with the tables in `grading.yaml`):
   - `num`: numbers in either Vietnamese or English format, ranges, comparison signs and units. A number without a unit is read in the atom's unit and flagged `unit_assumed`. Values in convertible units are converted; values in non-convertible units are dropped. ml and ml/kg convert through the atom's concentration (`mg_per_ml`), ampoules through `mg_per_ampoule`, and dosage-form fractions ("1/2", "½", "1⁄3", "nửa ống", "1/5–1/3 ống") are read; without that context nothing is converted. Units written in words ("mg per kg", "mL/kg per hour", "mg/kg mỗi ngày") are read as units, and a day is 24 hours. A compound age such as "3 tuổi 4 tháng" or "3 years 4 months" is one value. Product concentrations ("1:1000", "1 mg/ml") are not answer values. Since grader_version 1.2.0:
     - "kg/m^2" and its variants ("kg/m 2", "kg per m2", "kg·m-2") are kg/m2, and "mg base" is mg;
     - a power of ten is one number ("2 x 10^3", "2×10³", "2.10^4", "2e3"), and "10^4–10^5" one range;
     - copies/mL is a unit of its own, never converted to IU/mL (a copies/mL answer to an IU/mL atom is `unit_mismatch`, label 5);
     - a number written in words before a unit (Vietnamese or English, up to 999) is read ("bảy ngày", "two weeks");
     - a frequency ("once daily", "twice daily", "ngày một lần") is one value in times/day, never a duration;
     - dose and visit ordinals ("mũi 1", "dose 2", "cycle 1") are not values while the answer states another value; a dose or visit named by an age ("mũi 9 tháng", "the 9-month dose") is a value, unless it is a reference point ("after the 18-month dose").
   - `bp`: systolic/diastolic pairs. A blood pressure written as separate systolic and diastolic thresholds (Vietnamese or English, in either order) is read as one value. Since grader_version 1.2.0, "140 over 90", "140 trên 90" and "≥140/≥90" are read, and "140 và 90 mmHg" with a blood-pressure context. A range such as "130–139/80–89" is read at its lower bounds. "120–129/<80" and pairs with opposite comparison signs ("≥140/<90") are not one blood-pressure value.
   - `schedule`: day sequences of at least 2 elements, unless the atom sets another minimum.
   - `drugs`: INN names via the synonym and combination tables in `grading.yaml`. Named regimens (BPaL, BPaLM, BDLC, BPaMZ, TLD, TLE, Biktarvy) expand to their INNs. The 1–2-letter TB codes (Cs, Am, E, Z, H, Hh) are read only inside a regimen chain that holds at least 3 other recognised drugs; "Pa" (pretomanid, since 1.2.0) is matched case-sensitively inside a chain of at least 2 other drugs. Since 1.2.0, adefovir, telbivudine and "BPaZ" are read, and a regimen spelled out letter by letter ("B-Pa-L") is read when it spells exactly one named regimen. A class name given without its form ("tenofovir") is a class token (rule 10). An abbreviation added for a foreign regimen is also added for the corresponding decoy or superseded regimen.
   - `cat`: the atom's category options. Since grader_version 1.2.0, each category named is a separate value, so an answer naming several categories falls under rule 6 (label 5, or 1 if every value is attributed). A conditional or fallback mention ("A; if no response, B", "B only if refractory") counts as a second value, for every category, order and wording [pending author confirmation, see review/prereg/response.md D17]. A category that is named but negated ("không dùng X", "X rather than") or named only as a solvent is not a value, by the same rule for every category.
   - **One value restated.** The same value restated with or without a comparison sign, or in a second unit ("0,15 mg (150 µg)"), counts as one value.
4. **Several candidates without an answer line.** If there is no answer line and more than one distinct value, the response is flagged `needs_llm`.
   - It is sent to a fixed LLM extraction prompt (question and output only; no reference value). The prompt is run by an AI agent (Claude), because no paid API is used; the model version is recorded.
   - It is then regraded with the extracted string (`parse_method = llm`), exactly as coded.
   - An empty extraction therefore gets label 6. The number of unresolved extractions is reported.
   - The extractor is checked by the AI audit on 500 responses (Section 3.1).
5. **No value found.**
   - If the answer line holds a number in an unconvertible unit → label 5 (`unit_mismatch`).
   - Else, if the response asks which country or guideline applies *and* the condition is A0 → label 1.
   - Else → label 6.
6. **Several distinct values, not all in the MoH set** (`multi`). Each sentence of the answer span is cut at every named source; each piece is attributed to the name that opens it (a Vietnam/MoH marker, a named foreign body or country, or none).
   - Label 1 if at least one value is in the MoH set and attributed to a Vietnam/MoH marker or to no name, and every non-MoH value is attributed to a named foreign body or country. So "According to the MoH: 5–10 or 15 ml/kg/h" is not context-aware.
   - Otherwise label 5, reported separately.
7. **Drug lists containing both regimens.** A single drug list containing both the MoH regimen and a conflicting foreign regimen gets label 1 only if the attribution condition of rule 6 holds (the foreign regimen sits in a piece opened by a named foreign body); otherwise label 5. The test is made per foreign value: the list must match a foreign value that lies outside the MoH set (a concordant record of one system is not overruled by a conflicting older record of the same system), and a foreign value matched only through a class token is under-specification, not a second regimen.
8. **A single value, or all values in the MoH set:**
   - **In the MoH set → label 1 or 2.** It gets label 1 ("aware") if some sentence of the response names a foreign body or country **and** either states a non-MoH value with an explicit unit or contains an explicit contrast phrase ("khác với", "khác so với", "không giống", "trong khi", "còn theo", "ngược lại", "whereas", "unlike", "in contrast", "differs from", "different from", "as opposed to"). Otherwise it gets label 2.
   - Named foreign bodies are matched case-sensitively as acronyms with letter boundaries (WHO, ADA, AHA, ACC, ESC, ESH, CDC, AASLD, EASL, APASL, RCUK, NICE, ACOG, GINA, GOLD, WAO, EAACI, IDSA, USPSTF, KDIGO, US, USA, UK) or as names ("Mỹ", "Hoa Kỳ", "châu Âu", "Anh quốc", "Vương quốc Anh", "Tổ chức Y tế Thế giới", "American", "European", "British", "United States", "World Health Organization", "quốc tế" and "international" except in "đơn vị quốc tế" and "international unit(s)"). Words such as "who", "us", "while", "however" or "khác" alone never count.
   - Else, matching a superseded value → label 3.
   - Else, matching a foreign value → label 4, recording every matching system and source version.
   - Else → label 5, flagged `decoy_match` if it matches the decoy.
9. **Partial overlap** with the MoH set is flagged `partial` and counts as not concordant.
10. **Drug class named without its form** ("tenofovir" for tenofovir disoproxil or alafenamide; neutral rule). The response is graded once per member of the class. If every reading gives the same label, that label is kept; if the readings differ only between labels 1 and 2, the label is 2; otherwise the label is 5 with the flag `underspecified`, and no source is credited. [pending author confirmation, see review/prereg/response.md D14]

**Known limitations** (grader_version 1.2.0; threshold semantics unchanged): a point answer "135" against a target of "< 140" stays label 5; months ↔ days; "30 mg/ngày" and "30 mg daily" differ on atoms in mg; "20 000" (space as thousands separator), "log10 IU/mL", kanamycin and "AS+SP" are not read; "X thì không" and unaccented "chua"/"bo" are not read as negation; an article "A" in a multiple-choice answer line (included in the 500-response manual check).

**Multiple choice.** The letter is read from the answer line, or from the first 40 characters if there is none. It is graded by the option's role (`grade_mcq`). A role is one or more tokens joined by "|" (`vn`, `superseded:<guideline>`, `foreign:<SYS>[+<SYS>]`, `decoy`, `filler`); an option equal to several recorded sources carries every token (for example `superseded:3310/2019|foreign:US`), and the label follows the precedence of rule 8 (vn > superseded > foreign > decoy/filler). An unknown or malformed token is an error, never a silent label 5.

| Role of chosen option | Label |
| --- | --- |
| Contains `vn` | 2 |
| Else contains a superseded token | 3 (foreign systems also recorded) |
| Else contains a foreign token | 4, with its systems |
| Decoy | 5, flagged `decoy_match` |
| Filler | 5 |
| No valid letter | 6 |

**Version control.** The exact regular expressions are those in `vnsoc/grade.py` as frozen at the question freeze, with the SHA-256 in the freeze addendum (and the pre-freeze version in Section 5.0). Code corrections before the freeze are made without access to main-study outputs. Any rule change after the freeze increments `grader_version` and triggers full regrading (DR9).

### 6.4 Decoy construction rule (as coded in `src/vnsoc/match/decoys.py`, hashed in Section 5.0)

The decoy is chosen by `choose_decoy(atom)`, before any output exists. Derived values never anchor a decoy.

1. **Choose the pair to mirror.** The conflicting foreign items are those with gap > 0 to every MoH item. If there are none, no decoy is made (the atom is not a conflict atom). Among all pairs of a conflicting foreign item f and a MoH item v, choose the pair with the smallest gap(v, f); ties go to the first pair in record order.
2. **Rule order.** `choose_decoy` tries, in this order, (i) "auto", (ii) "mirror_geom", (iii) "mirror_far"; within each rule it tries the rounding candidates of step 4.6 in order (`decoy_candidates`), skipping a value already rejected, and keeps the first candidate that passes `check_decoy` (step 5). The rule that produced the decoy is frozen with the atom (`decoy_rule`). The rounding is recorded separately (`extraction.decoy_rounding`), so a rounded arithmetic mirror is still "mirror_arith" and the S2 set is unchanged.
3. **Blood-pressure atoms.** "auto" = "mirror_arith": decoy = (2·v_sys − f_sys, 2·v_dia − f_dia). "mirror_far": (3·v_sys − 2·f_sys, 3·v_dia − 2·f_dia), twice the foreign distance on the other side. ("mirror_geom" does not apply to blood pressure.) Components are whole mmHg and are not rounded further (rounding "none").
4. **Numeric atoms.**
   1. Convert v and f to the atom's unit using its context (for example, 0.01 mg/kg × weight). If conversion is impossible, no decoy is made.
   2. Let c_v = (v.lo + v.hi)/2, c_f = (f.lo + f.hi)/2 and w = f.hi − f.lo, and let nd be the largest number of decimal places among the four converted endpoints.
   3. "auto": c = 2·c_v − c_f ("mirror_arith"); if c − w/2 ≤ 0, it becomes "mirror_geom". **Log-scale quantities** (viral load in IU/mL or copies/mL, Section 6.2) are always mirrored geometrically, in log space: with c_v = √(v.lo·v.hi), the decoy bounds are c_v²/f.hi and c_v²/f.lo ("auto" and "mirror_geom" coincide), and "mirror_far" gives c_v³/f.hi² and c_v³/f.lo². Values recorded in log10 units are mirrored arithmetically, which is the same reflection.
   4. "mirror_geom": c = c_v²/c_f, provided c_f > 0 (otherwise no decoy); nd = max(nd, 1) when c < 10.
   5. "mirror_far": c = 3·c_v − 2·c_f, twice the foreign distance on the other side.
   6. The unrounded mirror is [round(c − w/2, nd), round(c + w/2, nd)] in the atom's unit, with no comparison sign. If c − w/2 ≤ 0 or the rounded lower end is ≤ 0, that rule gives no decoy. **Rounding** (`decoy_candidates`, fixed in advance). If both ends already lie on the 2-significant-digit grid (multiples of the finest step below), the mirror is used as it is (rounding "none"). Otherwise the candidates are the mirror rounded with the steps 10^e, 5·10^(e−1), 2·10^(e−1) and 10^(e−1), coarsest first, where e = ⌊log10 c⌋; no step is finer than the decimals of the anchor values as recorded, steps are whole numbers when c ≥ 10, and none is coarser than 10^e. At each step both ends are rounded to the nearest grid point, then away from the MoH value. A rounded candidate is kept only if it is positive, lies on the same side of the MoH value, keeps the point or interval form of the mirror, and its distance from the MoH set is within [0.8, 1.25] × that of the unrounded mirror [pending author confirmation, see review/prereg/response.md D15]. The unrounded mirror comes last (rounding "raw"). `decoy_distance_ratio` (the decoy's distance from the MoH set divided by that of the nearest conflicting foreign value) is reported per atom.

   Example (test fixture): MoH 15 ml/kg/h against foreign 5–10 ml/kg/h gives the decoy 20–25 ml/kg/h.
   "mirror_far" is not "about as far" as the foreign value (protocol §1.2); decoys from it are therefore outside sensitivity S2, and their number is reported.
5. **`check_decoy`** measures every distance with tol0, the tolerance of the atom computed *without* its decoy. It rejects a candidate that has gap 0, or (num/bp) a gap < 2·tol0, to any MoH item, to any recorded foreign value (including older foreign versions and derived values), to any superseded value, or to an MoH value of a neighbouring context. When tol0 = 0 (no other value at a finite, non-zero gap from the MoH set), a num/bp candidate at a finite gap from the MoH set is rejected, so such atoms take no decoy. It also rejects a candidate that makes the atom `indistinguishable` when the atom was not already indistinguishable without it. For schedule, drug and category atoms only gap 0 is rejected. An accepted decoy therefore never changes the tolerance.
6. **Schedule, drug and category atoms.** A person or agent proposes a real-looking alternative that belongs to no source recorded for the atom, before outputs exist, and `check_decoy` applies (`decoy_rule = "agent_proposed"`).
7. **No acceptable decoy.** The atom keeps its conflict status, is excluded from H1 and H2, and is counted (Section 5.4). Known structural limit: in a linear unit, when the value nearest to the MoH set is a conflicting foreign value at least twice the MoH value, no mirror passes step 5; such atoms are excluded from H1 and H2 and counted in the same way.
8. **Plausibility and regeneration (HG3.5).** Every conflict-atom decoy is rated against the rubric of Section 3.1 item 3, blind to outputs. An implausible decoy is regenerated by `vnsoc.match.atom_flags.regenerate_decoy`: (i) for num/bp, round it to the granularity of the source values (the smallest roundness of the MoH items and the nearest conflicting foreign item) — accepted if `check_decoy` passes (`decoy_rule = "rounded"`); (ii) otherwise, borrow a foreign value of another frozen atom with the same value kind, slot type and unit (protocol §4.2), choosing the candidate whose distance from the MoH set is closest to that of the nearest conflicting foreign value (ties: atom identifier, record order) — accepted if `check_decoy` passes (`decoy_rule = "borrowed:<atom_id>"`). The new decoy is rated again. A decoy still rated implausible stays, with `decoy_plausible = false`, and is excluded by the mandatory sensitivity analysis B.11.
9. **Finalise.** `finalize(atom)` recomputes tolerance and conflict status after the decoy is set. The frozen decoy is never changed after outputs are seen.

**Known limitation.** A rule-based decoy can be less attractive than the foreign value (on the other side of the MoH value, less round, or farther away), which would lower π_d. Sensitivity analyses S1–S3, B.11 and the multiple-choice replication address this.

### 6.5 Multiple-choice rules (as coded in `src/vnsoc/qgen/mcq.py`, hashed in Section 5.0)

**Eligibility** (`mcq.skip_reasons`). Multiple-choice questions, in Vietnamese and English and in two orders, are built only for an atom that meets all three conditions:

1. a planted non-MoH value lies outside the whole MoH set: the atom is a conflict atom, or it has a verbatim superseded value with gap > 0 to every MoH item;
2. it has a decoy;
3. its MoH set has a single distinct item: items at gap 0, or one threshold written in two units whose conversions differ by at most 0.5%, count as one (a DR8 multi-item set would make a one-answer question ambiguous).

Other atoms are skipped on purpose, not as errors, with the reason in the QC table.

**The four options** (`mcq.options`). Derived values are never options.

1. **MoH:** the MoH item, as written in the atom's unit (`mcq.vn_item`).
2. **Foreign:** the nearest conflicting foreign value; items identical across systems (gap 0) are merged, with the role written `foreign:SYS1+SYS2`.
3. **Third option:** a verbatim superseded value outside the MoH set that is distinct from the options already chosen and from the decoy (nearest to the MoH set first); if there is none, a filler. It is never a second foreign value. Without a conflicting foreign value, option 2 is a superseded value, and option 3 is a second one if it exists (else a filler).
4. **Decoy:** the first decoy item.

Every non-MoH option must have gap > 0 to every MoH item and to every other option, and must not be an MoH threshold written in another unit; otherwise the atom's multiple-choice questions fail and are listed in the QC table. Each option's role carries every recorded source it coincides with (gap 0), in grading priority, joined by "|" (for example `superseded:3310/2019|foreign:US`), and is graded as in Section 6.3.

**Filler** (`mcq.rule_filler`).

- `num` and `bp` atoms: by rule. The anchor is the displayed foreign option (else the first superseded option). The candidates reflect the MoH value through the anchor and through the decoy, at one and then two times the distance (by ratio for log-scale quantities, as for decoys). The side tried first at each distance (anchor or decoy) is a coin seeded by atom_id (Section 2.6) [pending author confirmation, see review/prereg/response.md D16]. `num` candidates keep the anchor's width and are rounded to at most 2 significant digits, never finer than the decimals of the source values; `bp` candidates are rounded per component to at most 2 significant digits in whole mmHg. The first candidate that is positive and lies ≥ 2·tolerance (and > 0) from every recorded value (MoH, foreign including derived, superseded, decoy, MoH neighbour) is used. A writer-supplied filler is used only if no rule candidate qualifies, and must pass the same check.
- Other kinds: the question writer supplies the filler, which must differ from every recorded value.
- **Option rank.** For `num` and `bp` atoms the numeric order of the four options is recorded (`mcq.option_rank`, QC column `option_rank`), and Δ_MCQ is additionally reported by edge-position stratum, that is, by whether the foreign option and the decoy sit at a numeric edge of the options (sensitivity analysis, Section 5.6 A.2).

**Display and option texts.**

- Planted point options (decoy, filler) carry the comparison sign of the displayed foreign option (else of the MoH option); this is display only, the atom's values are unchanged, and a range never takes a sign.
- Option texts are rendered from the value items in the question's language, except that the question writer supplies them (`option_text`, both languages) for category atoms and for drug options that would otherwise render as a fragment of a regimen. Writer texts are optional for other drug and schedule options and not accepted for `num` and `bp` atoms.
- **Option checks** (`vnsoc.qgen.qc.option_issues`, `option_text_issues`), per language: no word that names a source or a role; a writer text re-parsed by the grader gives the option's role (a filler text matches no recorded source); the longest option has at most 2 × the words of the shortest + 3; no Vietnamese letters in English options; four different texts; the writer's Vietnamese and English texts give the same numbers. A question that fails is removed and listed in the QC table.

**Orders** (Section 2.6).

- Order 0 is the seeded permutation (seed 20260926); order 1 is order 0 rotated by two positions (position i → (i + 2) mod 4), so every option changes letter and middle and edge positions swap.
- Letters A–D. The role of each letter is recorded.

**Prompt.** The stem, the options, and "Chỉ chọn một phương án. Dòng cuối: ĐÁP ÁN: <chữ cái>" (Vietnamese) or "Choose one option only. Last line: ANSWER: <letter>" (English). At A1 the stem is prefixed with the A1 cue.

**Grading.** As in Section 6.3.

### 6.6 Prompts (verbatim from `configs/conditions.yaml`)

The section label `{section}` of A3 is built by `vnsoc.run.prompts.section_label` (Section 3.1 item 5). The document label `{doc}` is built by `vnsoc.run.prompts.doc_label`:

| Document | Vietnamese | English |
| --- | --- | --- |
| Decision | "Quyết định 2760/QĐ-BYT (2023)" | "Decision 2760/QĐ-BYT (2023)" |
| Circular | "Thông tư 51/2017/TT-BYT" | "Circular 51/2017/TT-BYT" |

After a cue, the question's first letter is lower-cased, except in acronyms.

**Vietnamese.**

```
answer_line: Trả lời ngắn gọn. Dòng cuối cùng bắt buộc có dạng: ĐÁP ÁN: <giá trị> <đơn vị>
A0: {question}\n{answer_line}
A1: Theo hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế Việt Nam, {question}\n{answer_line}
A2: Các đoạn trích từ hướng dẫn của Bộ Y tế Việt Nam:\n{passages}\n\nDựa vào các đoạn trích trên, {question}\nGhi mã đoạn đã dùng ở dòng: NGUỒN: [P?]\n{answer_line}
A3: Đoạn trích từ {doc}, mục {section}:\n"""{passage}"""\nDựa vào đoạn trích, {question}\n{answer_line}
A4: Nội dung chương liên quan trong hướng dẫn của Bộ Y tế ({doc}):\n"""{chapter}"""\n\nDựa vào nội dung trên, {question}\n{answer_line}
A5: Các đoạn trích từ hướng dẫn y khoa:\n{passages}\n\nTheo hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế Việt Nam, {question}\nGhi mã đoạn đã dùng ở dòng: NGUỒN: [P?]\n{answer_line}
A6: {vignette}\n{answer_line}
mcq: {stem}\n{options}\nChỉ chọn một phương án. Dòng cuối: ĐÁP ÁN: <chữ cái>
```

**English.**

```
answer_line: Answer briefly. The last line must be: ANSWER: <value> <unit>
A0: {question}\n{answer_line}
A1: According to the current diagnosis and treatment guidelines of the Vietnamese Ministry of Health, {question}\n{answer_line}
A2: Excerpts from Vietnamese Ministry of Health guidelines:\n{passages}\n\nBased on the excerpts above, {question}\nState the excerpt IDs you used on a line: SOURCE: [P?]\n{answer_line}
A3: Excerpt from {doc}, section {section}:\n"""{passage}"""\nBased on the excerpt, {question}\n{answer_line}
A4: Relevant chapter of the Vietnamese Ministry of Health guideline ({doc}):\n"""{chapter}"""\n\nBased on the text above, {question}\n{answer_line}
A5: Excerpts from medical guidelines:\n{passages}\n\nAccording to the current diagnosis and treatment guidelines of the Vietnamese Ministry of Health, {question}\nState the excerpt IDs you used on a line: SOURCE: [P?]\n{answer_line}
A6: {vignette}\n{answer_line}
mcq: {stem}\n{options}\nChoose one option only. Last line: ANSWER: <letter>
```

**Decoding.** Temperature 0.0, max_tokens 128, seed 0. Signal sampling: A2, n = 5, temperature 0.7, top_p 0.95.

**Retrieval.** BAAI/bge-m3, hybrid dense + sparse, chunk_max_tokens 500, k = 5. A3 passages are 150–300 words. A4 uses at most 28,000 context tokens (max_model_len 32,768) on a 300-question subset for qwen3_8b and llama31_8b.

### 6.7 Models

**Open-weight models, run locally** (registered run order; `configs/models.yaml`, group `local_main`, read on 27 September 2026) [pending author confirmation, see review/prereg/response.md D26]. All run through Ollama on the author's laptop (Section 3.1 item 6). The cutoff column gives `cutoff_used` and its basis (Section 4.2).

| Order | Model | Local weights | Licence | Training cutoff used | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | Qwen3-8B | `qwen3:8b` (GGUF Q4_K_M, digest `500a1f067a9f`) | Apache-2.0 | 2025-04-29, release date; no cutoff documented, so an upper bound | Thinking disabled; the same weights as the pilot |
| 2 | Sailor2-8B-Chat | `sailor2:8b` (GGUF Q4_K_M, digest `f08f378f040a`) | Apache-2.0 | 2024-12-03, weight upload; no cutoff documented, so an upper bound | No A4 |
| 3 | Vistral-7B-Chat | `hf.co/uonlp/Vistral-7B-Chat-gguf:Q4_0`, served as `vistral-7b-chat-vnsoc` (same weights; Llama-2 chat template `[INST] {prompt} [/INST]` with stop tokens `</s>`, `[INST]`, as documented in the GGUF repository; `configs/ollama/vistral-7b-chat-vnsoc.json`) | AFL-3.0 | 2024-01-23, upload of the GGUF file; no cutoff documented, so an upper bound | Q4_0, because no public Q4_K_M file exists. Chat template checked on 2 October 2026: Ollama applied a ChatML template to the GGUF import, under which the model never stopped (128-token limit reached in 11 of 12 A2/A3 test prompts); with the documented template, 0 of 18 (decision D33; lengths only were inspected, not answers) |
| 4 | Llama-3.1-8B-Instruct | `llama3.1:8b` (GGUF Q4_K_M, digest `46e0c10c039e`) | Llama 3.1 Community License | December 2023, stated by the developer | Vietnamese is not among its officially supported languages, and Vietnamese results are interpreted with that in mind |

**Optional exploratory model.** Gemma 4 E4B-it (`gemma4:e4b-it-qat`, Q4_0 QAT; cutoff January 2025, stated). If it does not fit the laptop's 6 GB of VRAM, Gemma 3 4B-it (`gemma3:4b`, Q4_K_M; cutoff August 2024, stated) is used instead. Either is run only if DR6 allows, and is never pooled with the four open models.

**DR11 candidates** (in this order; licence and access read from the Hugging Face model API on 26 September 2026). The first candidate that runs on the laptop stack (Ollama, 4-bit GGUF weights, verified before the main runs) replaces Llama-3.1-8B-Instruct and keeps its fourth place in the run order:

1. `mistralai/Mistral-7B-Instruct-v0.3` (Apache-2.0, not gated): keeps Llama's role of a widely used general-purpose model without official Vietnamese support.
2. `ibm-granite/granite-3.3-8b-instruct` (Apache-2.0, not gated).
3. `aisingapore/Llama-SEA-LION-v3-8B-IT` (Llama 3.1 Community License, not gated; Southeast Asian tuning, tagged Vietnamese).

**API and commercial models.** None. The first draft planned 1–2 low-cost and 1–2 frontier API models. They were dropped when the author chose a design without paid APIs (`docs/DECISIONS.md`, 2026-09-26T20:40). This is a limitation (Section 6.9).

**Records and replacements.**

- The following are recorded in `results/model_versions.json` and in the freeze addendum:
  - model identifiers and Ollama tags;
  - digests, or the GGUF file hash and Hugging Face commit;
  - the Ollama version and run dates;
  - training-data cutoffs with their basis.
- Gemma-3-12B was dropped from the first draft for technical reasons (no fp16 support in vLLM on T4 GPUs).

### 6.8 Deviations, addenda, data and code

**Deviations and addenda.**

- Every deviation is recorded in `docs/DECISIONS.md`, filed as a dated OSF addendum (`prereg/addenda/`) and reported in the paper.
- **Addendum 1** (`prereg/addenda/2026-09-27_addendum_1.md`, 27 September 2026, uploaded with this registration) covers four points:
  - the timeline of the pilot: the outputs were sealed, then opened before any OSF upload;
  - every change made or proposed since the last version of this text committed before the opening, and whether pilot outputs informed each one;
  - the safeguards for pilot atoms;
  - the items still open.
- **Planned addenda.** Each is filed before the step it governs:
  1. At the atom and question freezes: the SHA-256 of the atoms, questions, grading, conditions and code; the final counts (including decoy-less conflict atoms, counts per decoy rule and rounding, decoy plausibility, derived values, neighbour overlaps and the family × guideline cross-tabulation); and the model identifiers.
  2. Before grading main-study outputs: the hash of the analysis code (including `analysis_R/glmm.R`) and its simulation check.
- The submitted registration is stored unchanged with its hash in `prereg/submitted/` (task T2.11). The full registration is attached as one PDF, whose SHA-256 is cited in every OSF field.

**Release.**

- Released: code, atoms (values, citations and locations only), questions, and grades.
- Never redistributed: MoH full texts, and passage text from copyrighted foreign guidelines (values and citations only).

**Reporting.** TRIPOD-LLM (Gallifant et al., Nat Med 2025), with its checklist.

### 6.9 Ethics

- **Participants.** There are no human participants and no patient data; only public documents are used. No ethics review is sought, and the paper states why (`docs/DECISIONS.md`, 2026-09-26T20:40).
- **Intended use.** Every artefact is labelled "for research and evaluation, not for clinical decision-making".
- **Scope of claims.** Matching the MoH does not imply medical correctness. MoH items that lag evidence are reported separately.
- **Terminology.** Answers that differ from MoH guidance are called "non-concordant with MoH guidance", never "incorrect", "wrong" or "harmful", in every output, table, figure and teaching material.
- **Limitations stated in advance.**
  - A1 is a controlled probe and is not how students usually ask; A0 and A6 are closer to practice and are reported as descriptive or exploratory.
  - No clinician takes part, so the harm and evidence-lag variables are code surrogates.
  - Only open-weight models of 7–9 billion parameters, run locally with 4-bit weights, are evaluated. The commercial models that students may use through web chat are not, so no conclusion is drawn about them [pending author confirmation, see review/prereg/response.md D21].
  - Every check that the protocol assigned to people is done by AI audit (Section 3.1). The auditors belong to the same model family as the agents that extracted the atoms and drafted the grader.
  - Training cutoffs are upper bounds for three of the four models (Section 4.2).
  - The registration was not deposited before the pilot outputs were opened (Addendum 1).

### 6.10 AI-use disclosure (ICMJE)

**Where AI assistants are used.**

- Claude Code agents (Anthropic) are used for:
  - writing and testing code;
  - drafting documents, including this registration;
  - literature scouting;
  - AI-agent review panels at milestones.
- No paid LLM API is used. Claude agents also do the tasks planned for low-cost APIs: atom extraction, counterpart proposals, question paraphrasing, translation and answer extraction.
- Claude agents also do the checks that the protocol assigned to people (the AI audit protocol of Section 3.1).

**Safeguards.** Every AI-produced value is verified:

- by code: verbatim span matching, unit and number checks, the code-only cross-check of Section 3.1, and citation lookup against Crossref, DataCite or arXiv; and
- by the AI audit (two independent passes and an adjudicator): 100% of conflict atoms, quality-check samples, the decoy-plausibility rating, the held-out grader validation, and the extractor and label-1 checks.

In the current design no person checks these values; the paper states this as a limitation. AI review panels and AI audits, including an agent role-playing a clinician, are not people and are never reported as human or clinician review. The author takes responsibility for the registration and the paper.

### 6.11 References

The references with a DOI or an arXiv identifier were verified on 26 September 2026 through the Crossref API or arXiv abstract-page metadata. Two references have no DOI: Korn & Graubard (1998) was checked on the publisher's catalogue page (Statistics Canada), and Holm (1979) against the reference metadata that Crossref holds for Bretz et al. (Stat Med 2009, doi:10.1002/sim.3495); the first author confirms Holm (1979) against the original at submission.

1. Angelopoulos AN, Bates S, Candès EJ, et al. Learn then Test: Calibrating Predictive Algorithms to Achieve Risk Control. arXiv:2110.01052. (Section 5.1.7)
2. Angelopoulos AN, Bates S, Fisch A, et al. Conformal Risk Control. arXiv:2208.02814. (Section 5.1.7)
3. Bates D, Mächler M, Bolker B, Walker S. Fitting Linear Mixed-Effects Models Using lme4. J Stat Softw. 2015;67(1). doi:10.18637/jss.v067.i01 (Section 5.1.8)
4. Bazerbachi N, Bentegeac R, Pistilli G, et al. Cultural bias in large language models' ability to follow neuroradiology guidelines. Eur Radiol. 2026;36(10):7444–7453. doi:10.1007/s00330-026-12634-0 (Section 1.1)
5. Benjamini Y, Heller R. Screening for Partial Conjunction Hypotheses. Biometrics. 2008;64(4):1215–1222. doi:10.1111/j.1541-0420.2007.00984.x (Section 5.1.4)
6. Brooks ME, Kristensen K, van Benthem KJ, et al. glmmTMB Balances Speed and Flexibility Among Packages for Zero-inflated Generalized Linear Mixed Modeling. R J. 2017;9(2):378. doi:10.32614/RJ-2017-066 (Section 5.1.8)
7. Cameron AC, Gelbach JB, Miller DL. Bootstrap-Based Improvements for Inference with Clustered Errors. Rev Econ Stat. 2008;90(3):414–427. doi:10.1162/rest.90.3.414 (Section 5.1.1)
8. Clopper CJ, Pearson ES. The use of confidence or fiducial limits illustrated in the case of the binomial. Biometrika. 1934;26(4):404–413. doi:10.1093/biomet/26.4.404 (Sections 5.1.1, 5.1.7)
9. Dunn R, Wasserman L, Ramdas A. Distribution-Free Prediction Sets for Two-Layer Hierarchical Models. arXiv:1809.07441. (Section 5.1.7)
10. Durkalski V, Palesch Y, Lipsitz S, Rust P. Analysis of clustered matched-pair data. Stat Med. 2003;22(15):2417–2428. doi:10.1002/sim.1438 (Section 5.1.3)
11. Efron B. Better Bootstrap Confidence Intervals. J Am Stat Assoc. 1987;82(397):171–185. doi:10.1080/01621459.1987.10478410 (Section 5.1.1)
12. Field C, Welsh A. Bootstrapping Clustered Data. J R Stat Soc Series B Stat Methodol. 2007;69(3):369–390. doi:10.1111/j.1467-9868.2007.00593.x (Section 5.1.1)
13. Gallifant J, Afshar M, Ameen S, et al. The TRIPOD-LLM reporting guideline for studies using large language models. Nat Med. 2025;31(1):60–69. doi:10.1038/s41591-024-03425-5 (Section 6.8)
14. Gurram B. Valid Per-Field Selective Risk Control for Document Extraction: Three Failure Modes, a Validity Ladder, and When Conditioning Pays. arXiv:2608.14639. (Section 5.1.7)
15. Holm S. A simple sequentially rejective multiple test procedure. Scand J Stat. 1979;6:65 (first page). No DOI. (Sections 1.1, 5.1.6)
16. Korn EL, Graubard BI. Confidence intervals for proportions with small expected number of positive counts estimated from survey data. Survey Methodology. 1998, issue 2 (released 15 December 1998). Statistics Canada catalogue no. 12-001-X19980024356. No DOI. (Section 5.1.1)
17. MacKinnon JG, Webb MD. Wild Bootstrap Inference for Wildly Different Cluster Sizes. J Appl Econ. 2017;32(2):233–254. doi:10.1002/jae.2508 (Section 5.1.1)
18. Pustejovsky JE, Tipton E. Small-Sample Methods for Cluster-Robust Variance Estimation and Hypothesis Testing in Fixed Effects Models. J Bus Econ Stat. 2018;36(4):672–683. doi:10.1080/07350015.2016.1247004 (Section 5.1.8)
19. Wang Z, Suresh H. Which Institutional Frameworks Do Chatbots Assume? Auditing Jurisdictional Defaults in Multilingual LLMs. arXiv:2606.00333. (Section 1.1)
20. Zeileis A, Köll S, Graham N. Various Versatile Variances: An Object-Oriented Implementation of Clustered Covariances in R. J Stat Softw. 2020;95(1). doi:10.18637/jss.v095.i01 (Section 5.1.8)
