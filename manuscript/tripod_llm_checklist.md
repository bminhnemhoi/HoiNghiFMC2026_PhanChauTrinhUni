<!-- manuscript/tripod_llm_checklist.md: Multimedia Appendix 2 draft (task T4.8; review M2 rev-editor#9; locations updated for the JMIR restructure into a main text plus Multimedia Appendices, change log review/manuscript_restructure_2026-11-27.md). Item numbers and scope codes from the TRIPOD-LLM checklist (Gallifant et al, Nat Med 2025; PMC author manuscript PMC12104976, tables "TRIPOD-LLM Checklist" and "TRIPOD-LLM for Abstracts", read 18 November 2026). Item texts are summarized, not copied. Section names without an appendix refer to the main text, manuscript/main.md; Multimedia Appendices 1 and 3-8 are the files manuscript/appendix/appendix_N_*.md. Page or line numbers are added at typesetting. -->

# Multimedia Appendix 2. TRIPOD-LLM Checklist, Mapped to the Manuscript (Draft)

**Reporting guideline.** TRIPOD-LLM [@gallifant2025tripodllm] (doi:10.1038/s41591-024-03425-5). Each item below gives a short summary of the checklist item, where the manuscript reports it, and its status. The full item wording is in the published checklist. "Main text" locations are sections of the article; "Multimedia Appendix N, §x" locations are numbered sections of the appendix files.

**Research design and task (TRIPOD-LLM categories).** Research design: LLM evaluation, with a new evaluation method (value-level attribution of non-concordant answers with a decoy control). The study is not an evaluation in a healthcare setting, does not develop or fine-tune a model, and uses no patient data. LLM tasks: short-answer question answering, multiple-choice question answering (classification) and question answering with retrieved passages.

**Status codes.** *Reported*: written in the manuscript now. *After main runs*: the design is reported; the values are registry placeholders that analysis code fills after the main runs. *After co-author check*: the sample checks pre-specified in Addendum {{=4}} were not completed before unlocking; the fallback statement of Annex A is reported instead. *Not applicable*: the item does not apply to this design (reason given). *TODO*: still to be written.

---

## Title and Abstract

### 1. Title
- **Item:** identify the study as developing, fine-tuning or evaluating an LLM, with the task, the target population and the outcome.
- **Where:** Title.
- **Status:** Reported. The title names the evaluated models (small open-weight language models), the reference standard (Vietnamese Ministry of Health guidelines), the outcome (foreign and superseded guideline values in the answers) and the design (preregistered audit study). The title was chosen by the first author at human gate HGM2, before the first main-study request.

### 2. Abstract
- **Item:** structured abstract following TRIPOD-LLM for Abstracts (items listed below).
- **Where:** Abstract.
- **Status:** Reported for the design; results after main runs.

#### 2a. Title (abstract checklist)
- **Where:** Title. **Status:** Reported.

#### 2b. Background: healthcare context, use case and rationale
- **Where:** Abstract, Background. **Status:** Reported.

#### 2c. Objectives, including evaluation versus development or tuning
- **Where:** Abstract, Objective. **Status:** Reported (evaluation only).

#### 2d. Key elements of the study setting
- **Where:** Abstract, Methods (corpus freeze, self-hosted open models, two languages, four context conditions, exploratory commercial arm). **Status:** Reported.

#### 2e. Data used, data splits and any selective use of data
- **Where:** Abstract, Methods (atoms, counterparts, decoys, request count) and Results (H1 set). The RQ3 splits are described in the main text (Methods, Certified Abstention (RQ3)) and in full in Multimedia Appendix 6, §11. **Status:** Reported in part; splits in the main text and Multimedia Appendix 6.

#### 2f. Name and version of the LLMs
- **Where:** Abstract, Methods, which gives the model class and number ("three self-hosted, four-bit, open-weight models with {{=7}}–{{=8}} billion parameters", "two Claude models"); names and pinned versions are in Methods, Open-Weight Models (Confirmatory) and Exploratory Arm; Table 3; Multimedia Appendix 4, §1.1, §5 and §7. **Status:** Model names are not in the abstract: every abstract version is at the word limit (manuscript/abstract_options.md); they are in Methods and Table 3.

#### 2g. LLM-building steps (fine-tuning, reward modeling, RLHF)
- **Status:** Not applicable (no model was built or tuned).

#### 2h. Tasks performed by the LLMs, with key inputs and outputs
- **Where:** Abstract, Methods (questions in two languages under four context conditions; answers labeled by a rule-based grader). **Status:** Reported.

#### 2i. Evaluation data, endpoint, held-out status and measures
- **Where:** Abstract, Methods (H1 endpoint, decoy baseline; checks of the reference standard) and Results (Δ with its interval). **Status:** Reported.

#### 2j. Overall report and interpretation of the main results
- **Where:** Abstract, Results and Conclusions. **Status:** After main runs (placeholders and pre-written options).

#### 2k. Broader implications or concerns
- **Where:** Abstract, Conclusions (scope limited to the evaluated models; learners check values against the current MoH document). **Status:** Reported.

#### 2l. Registration number and registry
- **Where:** Abstract, Preregistration (OSF, doi:10.17605/OSF.IO/JCWKD). **Status:** Reported (item scoped to healthcare-setting evaluations; reported anyway).

---

## Introduction

### 3a. Background
- **Item:** healthcare context and use case, rationale for evaluating the LLM, references to existing approaches and models.
- **Where:** Introduction (MoH guidance as the reference that matters in Vietnam; evidence of jurisdictional defaults and outdated knowledge; national-guideline benchmarks; Table 1, positioning against the closest prior work); full account of prior work in Multimedia Appendix 1, §1, and the full version of Table 1 in Multimedia Appendix 1, §4 (Table A1.1).
- **Status:** Reported.

### 3b. Target population, intended use and intended users
- **Where:** Introduction (medical students and clinicians in Vietnam who consult LLMs; open models that institutions can deploy on premises); Discussion, Implications for Medical Education in Vietnam; Methods, Ethical Considerations (released materials are not for clinical decisions).
- **Status:** Reported.

### 4. Objectives
- **Item:** study objectives, stating whether the study develops, fine-tunes or evaluates an LLM.
- **Where:** Abstract, Objective; Introduction (RQ1–RQ3; RQ4 registered and not run: conditional mapping not done, vignette condition cut under DR6); Methods, Study Design and Reporting (codes in Textbox 1).
- **Status:** Reported (evaluation only; the commercial-model arm is exploratory).

---

## Methods

### 5a. Data sources and rationale
- **Item:** sources of training, tuning and evaluation data, and why they were used.
- **Where:** Methods, Reference Standard; Guideline Corpus and Supersession Chains; Recommendation Atoms and Verbatim Verification; Foreign and Superseded Counterparts; Question Sets; in full in Multimedia Appendix 3, §1 to §5. The training data of the evaluated models are not known beyond the developers' documentation (Methods, Open-Weight Models (Confirmatory); Multimedia Appendix 4, §1.2 and §5).
- **Status:** Reported.

### 5b. Description of the data points
- **Item:** quantitative and qualitative description of the data (source, languages, countries of origin).
- **Where:** Results, Corpus, Atoms and Questions; Table 2; Figure 1 (panel A, workflow; panel B, one conflict atom); Multimedia Appendix 3 (§1.4 document catalogue, §2.1 atom content, §3.1 foreign value store).
- **Status:** Reported (pre-run counts from the registry; Table 2 and the catalogue generated at build).

### 5c. Dates of the oldest and newest text items
- **Where:** Methods, Reference Standard (corpus freeze date) and Guideline Corpus and Supersession Chains (eligibility by issue date); Table 2 (year of each guideline); Methods, Open-Weight Models (Confirmatory) (training cutoffs used as upper bounds; Multimedia Appendix 4, §1.2); Multimedia Appendix 4, §5 (stated cutoff of the commercial models).
- **Status:** TODO: state the issue dates of the oldest and newest corpus documents and the range of version dates of the foreign records, generated from the frozen manifest and the counterpart store, in Table 2 or Multimedia Appendix 3, §1.4 (placeholder there).

### 5d. Pre-processing and quality checking
- **Where:** Methods, Recommendation Atoms and Verbatim Verification (span verification by code, context check, extraction quality and DR1); Decoys (plausibility rating and regeneration); Question Sets (code checks, AI ambiguity audit, errata after the freezes); Verification Protocol (AI audits, checks by code, planned student co-author sample checks (not completed)); Results, Data Quality. In full: Multimedia Appendix 3, §2.2 to §2.4, §4.2, §5 and §6; Multimedia Appendix 5, §4 to §7.
- **Status:** Reported for the pre-run checks; the post-run label audit after main runs; the co-author check not completed (fallback statement).

### 5e. Missing and imbalanced data; reasons for omitting data
- **Where:** Methods, Other Analyses and Multimedia Appendix 6, §10 (missing data); Methods, Decoys (atoms without an acceptable decoy excluded from H1 and H2); Results, Corpus, Atoms and Questions (removed questions) and Multimedia Appendix 3, §5.1; Methods, H1 (Primary) and Certified Abstention (RQ3) (grader-validation, indistinguishable and pilot exclusions); Methods, Preregistration and Deviations (DR6 cuts); Methods, H2, H3 and H4 (the run set over-represents conflict atoms) and Multimedia Appendix 6, §5.3 (weighted analyses exploratory).
- **Status:** Reported for the design; missingness per run cell after main runs (Multimedia Appendix 6, §13).

### 6a. LLM name, version and last date of training
- **Where:** Methods, Open-Weight Models (Confirmatory) (pinned Ollama version, tags and digests; training cutoffs as upper bounds); Exploratory Arm (model identifiers); Table 3; Multimedia Appendix 4, §1.1, §1.2, §5 (stated cutoff) and §7 (version pins).
- **Status:** Reported.

### 6b. LLM development process (architecture, training, fine-tuning, alignment)
- **Status:** Not applicable (no model developed or fine-tuned). The developers' model cards are cited in Methods, Open-Weight Models (Confirmatory) and Multimedia Appendix 4, §1.1 (one citation still TODO-CITE).

### 6c. Text generation: prompts and inference settings
- **Item:** prompt engineering, consistency of outputs, and inference settings (seed, temperature, maximum tokens).
- **Where:** Methods, Conditions; Decoding and the Request Set (greedy decoding, token limits, context windows, seeded A2 samples); Exploratory Arm (thinking, token limit, default decoding); Multimedia Appendix 4, §2, §3 and §5, and §6 (verbatim prompts). Consistency: Methods, Open-Weight Models (Confirmatory) (reproducibility of labels across containers) and Multimedia Appendix 4, §1.4 (reproducibility tests across containers, context windows, GPU types and machines).
- **Status:** Reported; repeatability values after main runs.

### 6d. Initial and post-processed output
- **Where:** Methods, Conditions (required answer line); Rule-Based Grading (parsing of the answer line, LLM extraction for responses with several candidate values and no answer line, labels L1–L6); Multimedia Appendix 5, §1.
- **Status:** Reported.

### 6e. Classification details and thresholds
- **Where:** Methods, Rule-Based Grading (label definitions, priority order, tolerance of each atom); Certified Abstention (RQ3) (score, group and coverage bounds, Learn-then-Test thresholds, DR4 and DR5); Multimedia Appendix 5, §1; Multimedia Appendix 6, §11 (quantile thresholds on the reference split).
- **Status:** Reported.

### 7a. Metrics of output quality compared with the reference standard
- **Where:** Methods, Statistical Analysis (Outcome Indicators; H1 (Primary); Attributable Share and Sensitivity Analyses; H2, H3 and H4; Other Analyses: multiple-choice replication, context ladder, retrieval decomposition); Certified Abstention (RQ3) (consistency signal); in full in Multimedia Appendix 6, §1 to §11.
- **Status:** Reported for the design; values after main runs.

### 7b. Relevance of the metrics to the downstream task; correlation with human evaluation
- **Where:** Introduction and Discussion (what a non-concordant value means for a learner); Methods, Verification Protocol (planned comparison of student co-author labels with the grader and the AI reference labels, not done because the check was not completed; Multimedia Appendix 5, §6); Results, Data Quality and Multimedia Appendix 5, §7.
- **Status:** Reported for the design; no human agreement values (co-author check not completed; fallback statement).

### 7c. Outcome definition, how predictions were computed, date of inference for closed models
- **Where:** Methods, H1 (Primary) (formulas for π_f, π_d, Δ and E; estimators) and Outcome Indicators; Rule-Based Grading (deterministic code); Exploratory Arm (Message Batches API, pinned model identifiers); Results, Model Runs; Multimedia Appendix 4, §5 and §7.
- **Status:** Reported for the design. TODO after main runs: date of the commercial-model batches (Multimedia Appendix 4, §7).

### 7d. Subjective assessment: assessors, instructions, agreement
- **Where:** Methods, Verification Protocol (AI audits with written checklists, two passes and an AI adjudicator; planned checks by student co-authors of medicine and odonto-stomatology, not physicians, with a written guide; not completed); Results, Data Quality; in full in Multimedia Appendix 5, §4 and §6 (procedures) and §7 (results, including human–human agreement on shared items).
- **Status:** Reported for the AI audits; no human results (co-author check not completed; fallback statement).

### 7e. Comparison with other LLMs, humans and benchmarks
- **Where:** Methods, Statistical Analysis (per-model estimates; decoy baseline); Exploratory Arm (descriptive comparison with two commercial models, no test); Discussion, Comparison With Prior Work; Table 1; Multimedia Appendix 1, §2; Multimedia Appendix 6, §13 (commercial-arm results on shared atoms). No comparison with human answers was made.
- **Status:** Reported for the design; values after main runs.

### 8a. Annotation: how text was labeled, guidelines with examples
- **Where:** Methods, Rule-Based Grading (label table and rules); Verification Protocol; Multimedia Appendix 5, §1 (grading rules and test cases) and §4 (AI audit checklists and prompts); the co-authors' written guide with fictitious examples, Addendum {{=4}} Annex A (Multimedia Appendix 5, §6).
- **Status:** Reported (grading rules, test cases and audit prompts to be generated into Multimedia Appendix 5).

### 8b. Number of annotators, share labeled more than once, agreement
- **Where:** Methods, Verification Protocol (every audited item checked by two AI passes and adjudicated); Multimedia Appendix 5, §6 ({{cosample.a_both|en}} atoms and {{cosample.b_both|en}} responses planned for both student co-authors; not completed) and §7 (agreement of the AI passes before adjudication); Results, Data Quality.
- **Status:** Reported for the AI audits; no human agreement (co-author check not completed; fallback statement).

### 8c. Background of annotators; models used in labeling
- **Where:** Methods, Verification Protocol (Claude agents of the same model family as the extraction agents, with correlated errors; student co-authors, not physicians); Rule-Based Grading (Claude extraction for responses with several candidate values; Claude reference labels); AI Use Disclosure; Multimedia Appendix 5, §1.3, §4 and §6.
- **Status:** Reported.

### 9a. Prompt design, curation and selection
- **Where:** Methods, Conditions (one fixed wording per condition and language; required answer line); Question Sets (templates, AI paraphrase, translation and code checks; frozen before any main-study output); Multimedia Appendix 3, §5; Multimedia Appendix 4, §2 and §6.
- **Status:** Reported.

### 9b. Data used to develop the prompts
- **Where:** Methods, Question Sets; Preliminary Feasibility Study (Pilot); Preregistration and Deviations (pilot-informed changes C1–C12); Multimedia Appendix 7; Multimedia Appendix 8, §2 and Table A8.1.
- **Status:** Reported.

### 10. Pre-processing before summarization
- **Status:** Not applicable (no summarization task).

### 11. Instruction tuning or alignment
- **Status:** Not applicable (no tuning or alignment).

### 12. Compute
- **Where:** Methods, Open-Weight Models (Confirmatory) (every main request on a rented cloud GPU; the development laptop serves none); Decoding and the Request Set ({{frozen.n_requests|en}} planned requests); Exploratory Arm (batch API and paid-API cap); Results, Model Runs (cloud GPU hours and costs, cost of the exploratory arm); Multimedia Appendix 4, §1.3 (hardware and capacity fallback) and §4 (DR6 forecast and overrun plan).
- **Status:** Reported for the design; hours and costs after main runs.

### 13. Ethical approval
- **Where:** Methods, Ethical Considerations (no human participants or patient data).
- **Status:** Reported in part. TODO: authors confirm whether their institutions require a formal exemption statement.

### 14a. Funding
- **Where:** Funding. **Status:** Reported (TODO: authors confirm).

### 14b. Conflicts of interest
- **Where:** Conflicts of Interest. **Status:** Reported (TODO: each author confirms).

### 14c. Access to the protocol
- **Where:** Methods, Study Design and Reporting; Preregistration and Deviations; Multimedia Appendix 8; Data Availability (registration, addenda and decision log on OSF). **Status:** Reported (item scoped to healthcare-setting evaluations; reported anyway).

### 14d. Registration
- **Where:** Abstract (Preregistration); Methods, Study Design and Reporting (OSF, doi:10.17605/OSF.IO/JCWKD; date of registration); Preregistration and Deviations (five addenda, the fifth uploaded before the unlock event; every deviation in one line); Multimedia Appendix 8 (timeline, changes C1–C12 with provenance, deviations in full). **Status:** Reported. TODO: date of the OSF upload of the second to fourth addenda.

### 14e. Data availability
- **Where:** Data Availability. **Status:** Reported (TODO: repository URL and archived DOI).

### 14f. Code availability
- **Where:** Data Availability. **Status:** Reported (TODO: repository URL and archived DOI).

### 15. Patient and public involvement
- **Where:** Methods, Ethical Considerations. **Status:** Item scoped to healthcare-setting evaluations; reported anyway in one sentence (no patients or members of the public were involved; authors confirm).

---

## Results

### 16a. Flow of patient or EHR data through the study
- **Status:** Not applicable (no patient or EHR data). The flow of documents, atoms, questions and requests is reported in Results, Corpus, Atoms and Questions, and Figure 1.

### 16b. Characteristics of each data source (patient or EHR data)
- **Status:** Not applicable. Characteristics of the guideline corpus are in Table 2 and Multimedia Appendix 3, §1.4.

### 16c. Distribution of variables between development and evaluation data
- **Status:** Not applicable (no development data). The H1 set is compared with the other eligible conflict atoms by slot type, guideline and foreign system (Multimedia Appendix 1, §3; Multimedia Appendix 6, §13).

### 16d. Number of participants and outcome events per analysis (patient or EHR data)
- **Status:** Not applicable. Numbers of atoms, families and responses per analysis set are given in Results, Corpus, Atoms and Questions; Methods, Analysis Sets and Power; Table 4; Multimedia Appendix 6, §7.

### 17. Performance on the pre-specified metrics
- **Where:** Results, RQ1, RQ2 and RQ3; Exploratory Analyses; Table 4; Table 5; Figure 2; Figure 3; Figure 4; Figure 5; sensitivity and exploratory results in Multimedia Appendix 6, §13 and Table A6.1; data-quality results in Multimedia Appendix 5, §7 and Table A5.1.
- **Status:** After main runs.

### 18. LLM updating
- **Status:** Not applicable (no model was updated). Changes of the grader, which is not an LLM (grader_version {{=1.3.0}} after the pilot, {{grader.version_frozen}} after the held-out validation, and the termination guard of the fourth addendum), are reported in Methods, Rule-Based Grading and Preregistration and Deviations; Results, Data Quality; Multimedia Appendix 5, §1.4 and §7; Multimedia Appendix 8, §2 and §3.

---

## Discussion

### 19a. Overall interpretation, including fairness and previous studies
- **Where:** Discussion, Principal Findings (pre-written options chosen after the confirmatory analysis); Comparison With Prior Work; Multimedia Appendix 1, §2. Fairness is addressed as differences between languages (H2) and between national and foreign standards.
- **Status:** After main runs.

### 19b. Limitations: biases, statistical uncertainty, generalizability
- **Where:** Discussion, Limitations (summary); Multimedia Appendix 1, §3 (full text).
- **Status:** Reported.

### 19c. Challenges of the data for the task and domain
- **Where:** Discussion, Limitations and Multimedia Appendix 1, §3 (incomplete same-jurisdiction reference set, OCR documents, partial population pairs, superseded or non-guideline foreign sources, templated questions and vignettes, low retrieval recall for English questions).
- **Status:** Reported.

### 19d. Intended use: input, end user, autonomy and human oversight
- **Where:** Introduction; Discussion, Implications for Medical Education in Vietnam (learners check every value against the current MoH decision); Methods, Ethical Considerations (not for clinical decision-making).
- **Status:** Reported.

### 19e. Handling of poor-quality or unavailable input in use
- **Where:** Methods, Certified Abstention (RQ3) (abstention layer, DR3) and Multimedia Appendix 6, §11; Discussion (retrieval failures).
- **Status:** TODO after main runs: one sentence on what a deployment should do when retrieval fails or the model abstains, from the A2 decomposition and RQ3.

### 19f. User interaction and expertise required
- **Where:** Discussion, Implications for Medical Education in Vietnam.
- **Status:** Reported in part. TODO after main runs: state the expertise a learner needs to check a value (finding the current MoH decision and its version).

### 19g. Next steps for future research
- **Where:** Discussion and Conclusions.
- **Status:** TODO after main runs: future work (other national standards, larger models, review by clinicians, real clinical questions).
