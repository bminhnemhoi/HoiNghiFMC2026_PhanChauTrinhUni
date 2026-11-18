<!-- manuscript/tripod_llm_checklist.md: Supplement S6 draft (task T4.8; review M2 rev-editor#9). Item numbers and scope codes from the TRIPOD-LLM checklist (Gallifant et al, Nat Med 2025; PMC author manuscript PMC12104976, tables "TRIPOD-LLM Checklist" and "TRIPOD-LLM for Abstracts", read 18 November 2026). Item texts are summarized, not copied. Section names refer to manuscript/main.md. Page or line numbers are added at typesetting. -->

# Supplement S6. TRIPOD-LLM Checklist, Mapped to the Manuscript (Draft)

**Reporting guideline.** TRIPOD-LLM [@gallifant2025tripodllm] (doi:10.1038/s41591-024-03425-5). Each item below gives a short summary of the checklist item, where the manuscript reports it, and its status. The full item wording is in the published checklist.

**Research design and task (TRIPOD-LLM categories).** Research design: LLM evaluation, with a new evaluation method (value-level attribution of non-concordant answers with a decoy control). The study is not an evaluation in a healthcare setting, does not develop or fine-tune a model, and uses no patient data. LLM tasks: short-answer question answering, multiple-choice question answering (classification) and question answering with retrieved passages.

**Status codes.** *Reported*: written in the manuscript now. *After main runs*: the design is reported; the values are registry placeholders that analysis code fills after the main runs. *After co-author check*: values come from the sample checks pre-specified in Addendum {{=4}}. *Not applicable*: the item does not apply to this design (reason given). *TODO*: still to be written.

---

## Title and Abstract

### 1. Title
- **Item:** identify the study as developing, fine-tuning or evaluating an LLM, with the task, the target population and the outcome.
- **Where:** Title.
- **Status:** Reported. The title names the evaluated models (small open-weight language models, with an exploratory comparison of two commercial models), the reference standard (Vietnamese Ministry of Health guidelines), the outcome (deviations attributed to foreign and superseded sources) and the design (preregistered audit study).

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
- **Where:** Abstract, Methods (corpus freeze, locally run open models, two languages, four context conditions, exploratory commercial arm). **Status:** Reported.

#### 2e. Data used, data splits and any selective use of data
- **Where:** Abstract, Methods (atoms, counterparts, decoys, request count) and Results (H1 set). The RQ3 splits are described in the main text only (Methods, Certified Abstention). **Status:** Reported in part; splits in the main text.

#### 2f. Name and version of the LLMs
- **Where:** Abstract, Methods, which gives the model class and number ("three open-weight 7B–8B models", "two Claude models"); names and pinned versions are in Methods and Table 3. **Status:** TODO: add the five model names to the abstract if the word limit allows.

#### 2g. LLM-building steps (fine-tuning, reward modeling, RLHF)
- **Status:** Not applicable (no model was built or tuned).

#### 2h. Tasks performed by the LLMs, with key inputs and outputs
- **Where:** Abstract, Methods (questions in two languages under four context conditions; answers labeled by a rule-based grader). **Status:** Reported.

#### 2i. Evaluation data, endpoint, held-out status and measures
- **Where:** Abstract, Methods (H1 endpoint, decoy baseline, family-clustered intervals; checks of the reference standard). **Status:** Reported.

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
- **Where:** Introduction (MoH guidance as the reference that matters in Vietnam; evidence of jurisdictional defaults and outdated knowledge; national-guideline benchmarks; Table 1, positioning against the closest prior work).
- **Status:** Reported.

### 3b. Target population, intended use and intended users
- **Where:** Introduction (medical students and clinicians in Vietnam who consult LLMs; open models that institutions can deploy on premises); Discussion, Implications for Medical Education in Vietnam; Ethical Considerations (released materials are not for clinical decisions).
- **Status:** Reported.

### 4. Objectives
- **Item:** study objectives, stating whether the study develops, fine-tunes or evaluates an LLM.
- **Where:** Abstract, Objective; Introduction (RQ1–RQ4, with RQ4 not run under DR6); Methods, Study Design and Reporting.
- **Status:** Reported (evaluation only; the commercial-model arm is exploratory).

---

## Methods

### 5a. Data sources and rationale
- **Item:** sources of training, tuning and evaluation data, and why they were used.
- **Where:** Methods, Guideline Corpus and Supersession Chains; Recommendation Atoms and Verbatim Verification; Foreign and Superseded Counterparts; Question Sets. The training data of the evaluated models are not known beyond the developers' documentation (Methods, Open-Weight Models; Exploratory Arm).
- **Status:** Reported.

### 5b. Description of the data points
- **Item:** quantitative and qualitative description of the data (source, languages, countries of origin).
- **Where:** Results, Corpus, Atoms and Questions; Table 2; Figure 1; Supplements S1 and S2.
- **Status:** Reported (pre-run counts from the registry; Table 2 generated at build).

### 5c. Dates of the oldest and newest text items
- **Where:** Methods, Reference Standard (corpus freeze date) and Guideline Corpus (eligibility by issue date); Table 2 (year of each guideline); Methods, Open-Weight Models (training cutoffs used as upper bounds) and Exploratory Arm (stated cutoff of the commercial models).
- **Status:** TODO: state the issue dates of the oldest and newest corpus documents and the range of version dates of the foreign records, generated from the frozen manifest and the counterpart store, in Table 2 or Supplement S1.

### 5d. Pre-processing and quality checking
- **Where:** Methods, Recommendation Atoms (span verification by code, context check, extraction quality and DR1); Decoys (plausibility rating and regeneration); Question Sets (code checks, AI ambiguity audit, passage checks, errata after the freezes); Verification Protocol (AI audits, checks by code, student co-author sample checks); Results, Data Quality.
- **Status:** Reported for the pre-run checks; the post-run label audit after main runs; the co-author results after co-author check.

### 5e. Missing and imbalanced data; reasons for omitting data
- **Where:** Methods, Missing Data; Decoys (atoms without an acceptable decoy excluded from H1 and H2); Question Sets (removed questions); Statistical Analysis (indistinguishable, grader-validation and pilot exclusions); Decoding and the Request Set (DR6 cuts); H4 (run set over-represents conflict atoms; weighted analyses exploratory).
- **Status:** Reported for the design; missingness per run cell after main runs.

### 6a. LLM name, version and last date of training
- **Where:** Methods, Open-Weight Models (pinned Ollama tags and SHA256 digests of manifests and weights; training cutoffs as upper bounds); Exploratory Arm (model identifiers; stated cutoff); Table 3; Supplement S3.
- **Status:** Reported.

### 6b. LLM development process (architecture, training, fine-tuning, alignment)
- **Status:** Not applicable (no model developed or fine-tuned). The developers' model cards are cited in Methods (one citation still TODO-CITE).

### 6c. Text generation: prompts and inference settings
- **Item:** prompt engineering, consistency of outputs, and inference settings (seed, temperature, maximum tokens).
- **Where:** Methods, Conditions; Decoding and the Request Set (greedy decoding, token limits, context windows, seeds of the sampled A2 answers); Exploratory Arm (thinking, effort, default decoding); Supplement S3 (verbatim prompts). Consistency: Methods, Open-Weight Models (repeatability across model loads and hardware).
- **Status:** Reported; repeatability values after main runs.

### 6d. Initial and post-processed output
- **Where:** Methods, Conditions (required answer line); Rule-Based Grading (parsing of the answer line or the whole output, LLM extraction for responses with several candidate values, labels L1–L6).
- **Status:** Reported.

### 6e. Classification details and thresholds
- **Where:** Methods, Rule-Based Grading (label definitions, priority order, tolerance of each atom); Certified Abstention (scores, quantile thresholds on the reference split, Learn-then-Test thresholds, DR4 and DR5).
- **Status:** Reported.

### 7a. Metrics of output quality compared with the reference standard
- **Where:** Methods, Statistical Analysis (outcome indicators, H1 to H4, attributable share, multiple-choice replication, context ladder, retrieval decomposition); Certified Abstention (consistency signal).
- **Status:** Reported for the design; values after main runs.

### 7b. Relevance of the metrics to the downstream task; correlation with human evaluation
- **Where:** Introduction and Discussion (what a non-concordant value means for a learner); Methods, Verification Protocol (student co-author labels compared with the grader and with the AI reference labels); Results, Data Quality.
- **Status:** Reported for the design; agreement values after co-author check.

### 7c. Outcome definition, how predictions were computed, date of inference for closed models
- **Where:** Methods, Statistical Analysis (formulas for π_f, π_d, Δ and E; estimators); Rule-Based Grading (deterministic code); Exploratory Arm (Message Batches API, pinned model identifiers); Results, Model Runs.
- **Status:** Reported for the design. TODO after main runs: date of the commercial-model batches.

### 7d. Subjective assessment: assessors, instructions, agreement
- **Where:** Methods, Verification Protocol (AI audits with written checklists, two passes and an AI adjudicator; student co-authors of medicine and odonto-stomatology, not physicians, with a written guide; human–human agreement on shared items); Results, Data Quality.
- **Status:** Reported for the AI audits; human results after co-author check.

### 7e. Comparison with other LLMs, humans and benchmarks
- **Where:** Methods, Statistical Analysis (per-model estimates; decoy baseline); Exploratory Arm (descriptive comparison with two commercial models, no test); Discussion, Comparison With Prior Work; Table 1. No comparison with human answers was made.
- **Status:** Reported for the design; values after main runs.

### 8a. Annotation: how text was labeled, guidelines with examples
- **Where:** Methods, Rule-Based Grading (label table and rules); Verification Protocol (AI audit checklists and prompts, Supplement S4; the co-authors' written guide with fictitious examples, Addendum {{=4}} Annex A).
- **Status:** Reported.

### 8b. Number of annotators, share labeled more than once, agreement
- **Where:** Methods, Verification Protocol (every audited item checked by two AI passes and adjudicated; {{cosample.a_both|en}} atoms and {{cosample.b_both|en}} responses checked by both student co-authors); Results, Data Quality (agreement of the AI passes before adjudication).
- **Status:** Reported for the AI audits; human agreement after co-author check.

### 8c. Background of annotators; models used in labeling
- **Where:** Methods, Verification Protocol (Claude agents of the same model family as the extraction agents, with correlated errors; student co-authors, not physicians); Rule-Based Grading (Claude extraction for responses with several candidate values; Claude reference labels); AI Use Disclosure.
- **Status:** Reported.

### 9a. Prompt design, curation and selection
- **Where:** Methods, Conditions (one fixed wording per condition and language; required answer line); Question Sets (templates, AI paraphrase, translation and code checks; frozen before any main-study output); Supplement S3.
- **Status:** Reported.

### 9b. Data used to develop the prompts
- **Where:** Methods, Question Sets; Preliminary Feasibility Study (Pilot); Preregistration and Deviations (pilot-informed changes C1–C12).
- **Status:** Reported.

### 10. Pre-processing before summarization
- **Status:** Not applicable (no summarization task).

### 11. Instruction tuning or alignment
- **Status:** Not applicable (no tuning or alignment).

### 12. Compute
- **Where:** Methods, Open-Weight Models (one laptop GPU and a cloud GPU for assigned cells); Decoding and the Request Set ({{frozen.n_requests|en}} planned requests; DR6 forecast); Exploratory Arm (batch API and cost cap); Results, Model Runs (GPU hours by hardware and cost of the exploratory arm).
- **Status:** Reported for the design; hours and costs after main runs.

### 13. Ethical approval
- **Where:** Methods, Ethical Considerations (no human participants or patient data; the sample checks are done by authors).
- **Status:** Reported in part. TODO: authors confirm whether their institutions require a formal exemption statement.

### 14a. Funding
- **Where:** Funding. **Status:** Reported (TODO: authors confirm).

### 14b. Conflicts of interest
- **Where:** Conflicts of Interest. **Status:** Reported (TODO: each author confirms).

### 14c. Access to the protocol
- **Where:** Methods, Study Design and Reporting; Preregistration and Deviations; Data Availability (registration, addenda and decision log on OSF). **Status:** Reported (item scoped to healthcare-setting evaluations; reported anyway).

### 14d. Registration
- **Where:** Abstract (Preregistration); Methods, Study Design and Reporting (OSF, doi:10.17605/OSF.IO/JCWKD; date of registration); Preregistration and Deviations (four addenda). **Status:** Reported. TODO: date of the OSF upload of the second to fourth addenda.

### 14e. Data availability
- **Where:** Data Availability. **Status:** Reported (TODO: repository URL and archived DOI).

### 14f. Code availability
- **Where:** Data Availability. **Status:** Reported (TODO: repository URL and archived DOI).

### 15. Patient and public involvement
- **Status:** Item scoped to healthcare-setting evaluations; not required for this design. TODO: add one sentence stating that no patients or members of the public were involved (authors confirm).

---

## Results

### 16a. Flow of patient or EHR data through the study
- **Status:** Not applicable (no patient or EHR data). The flow of documents, atoms, questions and requests is reported in Results, Corpus, Atoms and Questions, and Figure 1.

### 16b. Characteristics of each data source (patient or EHR data)
- **Status:** Not applicable. Characteristics of the guideline corpus are in Table 2 and Supplement S1.

### 16c. Distribution of variables between development and evaluation data
- **Status:** Not applicable (no development data). The H1 set is compared with the other eligible conflict atoms by slot type, guideline and foreign system (Limitations; Supplement S5).

### 16d. Number of participants and outcome events per analysis (patient or EHR data)
- **Status:** Not applicable. Numbers of atoms, families and responses per analysis set are given in Methods, Analysis Sets and Power, and Table 4.

### 17. Performance on the pre-specified metrics
- **Where:** Results, RQ1, RQ2 and RQ3; Exploratory Arm; Table 4; Table 5; Figure 2; Figure 3; Figure 4; Figure 5.
- **Status:** After main runs.

### 18. LLM updating
- **Status:** Not applicable (no model was updated). Changes of the grader, which is not an LLM (grader_version {{=1.3.0}} after the pilot, {{grader.version_frozen}} after the held-out validation), are reported in Methods and Results, Data Quality.

---

## Discussion

### 19a. Overall interpretation, including fairness and previous studies
- **Where:** Discussion, Principal Findings (pre-written options chosen after the confirmatory analysis); Comparison With Prior Work. Fairness is addressed as differences between languages (H2) and between national and foreign standards.
- **Status:** After main runs.

### 19b. Limitations: biases, statistical uncertainty, generalizability
- **Where:** Discussion, Limitations.
- **Status:** Reported.

### 19c. Challenges of the data for the task and domain
- **Where:** Discussion, Limitations (incomplete same-jurisdiction reference set, OCR documents, partial population pairs, superseded or non-guideline foreign sources, templated questions, low retrieval recall for English questions).
- **Status:** Reported.

### 19d. Intended use: input, end user, autonomy and human oversight
- **Where:** Introduction; Discussion, Implications for Medical Education in Vietnam (learners check every value against the current MoH decision); Ethical Considerations (not for clinical decision-making).
- **Status:** Reported.

### 19e. Handling of poor-quality or unavailable input in use
- **Where:** Methods, Certified Abstention (abstention layer, DR3); Discussion (retrieval failures).
- **Status:** TODO after main runs: one sentence on what a deployment should do when retrieval fails or the model abstains, from the A2 decomposition and RQ3.

### 19f. User interaction and expertise required
- **Where:** Discussion, Implications for Medical Education in Vietnam.
- **Status:** Reported in part. TODO after main runs: state the expertise a learner needs to check a value (finding the current MoH decision and its version).

### 19g. Next steps for future research
- **Where:** Discussion and Conclusions.
- **Status:** TODO after main runs: future work (other national standards, larger models, review by clinicians, real clinical questions).
