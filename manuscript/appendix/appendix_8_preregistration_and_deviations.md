<!-- manuscript/appendix/appendix_8_preregistration_and_deviations.md: Multimedia Appendix 8 (manuscript restructure; change log review/manuscript_restructure_2026-11-27.md). Full text moved from manuscript/main.md, Methods: Preregistration and Deviations. Replaces the planned Supplement S8. Wording kept; the later deviations are set out one per item, with the same sentences; only cross-references were updated. -->

# Multimedia Appendix 8. Preregistration Timeline, Deviations and Operationalizations

This appendix gives in full the preregistration timeline and every deviation that the main text lists in one line each (Methods, Preregistration and Deviations). Section names in parentheses refer to the main text unless a Multimedia Appendix is named. The registration (DOI 10.17605/OSF.IO/JCWKD) and its four addenda are on OSF; the addenda are also kept in the study repository (prereg/addenda).

## 1. Timeline

The protocol (version of September 2026), the analysis plan and the analysis code were fixed in the first author's local git repository before the pilot outputs were opened. The registration text committed at that time committed the author to upload a timestamped copy to OSF before any pilot output was opened; this was not done, so no third-party timestamp precedes the opening of the pilot outputs, and the local commit is the only record. The registration was submitted to OSF on October {{=8}}, 2026 (DOI 10.17605/OSF.IO/JCWKD), before the corpus freeze and before any main-study output existed, together with a first addendum (September 2026). That addendum gives the timeline and lists every change made since the last version committed before the opening (changes C1–C12), stating for each whether pilot outputs informed it (§2). Three addenda followed: the second at the atom freeze (October 2026), the third at the question, grader and condition freeze (October 2026), and a fourth, pre-run addendum (November 2026) that answers a pre-run review by five AI reviewer roles, which are not people. The second to fourth addenda are uploaded to OSF together before the first main-study request [DATE: TODO after the upload gate], and the runners refuse main-study requests until that upload is recorded.

## 2. Changes C1–C12 of the First Addendum and Their Provenance

Changes not informed by pilot outputs were the move to a single laptop with locally run models and no paid API (C1; its hardware and the absence of API runs were later revised by the fourth addendum, §3), the absence of clinician review with code surrogates for clinical variables (C3), the local run settings (C6), the knowable-value analysis (C9) and the rebuilding of four A3 passages from a newer document (C11). Changes informed by the pilot outputs were grader_version {{=1.3.0}}, derived from the grader errors that the AI check of the pilot grades found (C4); the multiple-choice token limit (C5); the attributable share as a co-primary descriptive outcome (C7); the plan for interpreting a non-supported H1 or H3 (C8); and the precautions for pilot atoms (C12). Two changes were partly informed (the details of the AI audit protocol, C2, and the statement of scope, C10). Because the pilot atoms remain in the main atom set and Qwen3-8B with greedy decoding will reproduce similar outputs for them, grading changes informed by the pilot could make their main-study grades optimistic. The registered precautions are that pilot atoms are never used to validate the grader, are excluded from RQ3, and that H1 and H3 without pilot atoms (B.1) are reported next to the main results.

## 3. Later Deviations

Later deviations, all declared before any main-study output existed, were these.

- **Extraction quality (DR1).** Extraction precision missed its threshold twice, and the first author decided as DR1 provides (second addendum; Multimedia Appendix 3, §2.4).
- **Grader validation.** The grader failed its held-out validation twice, and the study proceeds with the last version as registered (third addendum; Multimedia Appendix 5, §2).
- **Resource cuts (DR6).** DR6 cut A4, A5, A6 and Llama-3.1-8B-Instruct (third addendum; Multimedia Appendix 4, §4).
- **Hardware.** Every main request of the open models is served on a rented cloud GPU, whereas the registration specified one laptop (third and fourth addenda; Multimedia Appendix 4, §1.3).
- **Engine version.** The Ollama engine updated itself to version {{=0.40.16}} before any main request, and that version is registered for every main run (fourth addendum).
- **A2 context window.** A2 uses a context window of {{runplan.num_ctx_a2|en}} tokens instead of the registered {{design.num_ctx|en}}, and the grader-validation runs used the larger window for every condition (fourth addendum; Multimedia Appendix 4, §3).
- **Token log-probabilities.** The token log-probabilities that the registration lists in the record of each call had not been requested by the runners; this was found in the pre-run review and corrected before any main request (fourth addendum).
- **Commercial models.** An exploratory arm of two commercial models was added through a paid API, although the registration stated that no commercial or API model is run; the confirmatory scope is unchanged (fourth addendum; Multimedia Appendix 4, §5).
- **LLM use in grading.** The registration also stated that no LLM is used as a judge; this remains true of every label that decides a registered hypothesis, but an LLM extracts answers from outputs without a parsable answer line, and it produces the reference labels of the post-run label audit, on which the misclassification-corrected estimates depend (fourth addendum; Multimedia Appendix 5, §1.3 and §3).
- **Grader termination guard.** A rehearsal of the analysis on synthetic outputs found inputs on which the frozen grader never returned a grade; a termination guard added to the grading code grades them as the registered rule states, outside DR9, and gives the same grade as the frozen grader on every output on which that grader returns ({{grader135.n_returned|en}} answers checked, {{grader135.n_real|en}} of them model outputs); both versions are reported for the main outputs (fourth addendum; Multimedia Appendix 5, §1.4).
- **Human sample checks.** The sample checks by the co-authors, planned in the registration metadata and reported as not done in the second and third addenda, were scheduled (fourth addendum; Multimedia Appendix 5, §6).
- **Additions of the fourth addendum.** The fourth addendum also adds the post-run label audit, the sensitivity analyses listed in Multimedia Appendix 6 (§4) and the reporting rules, and fixes the errata procedure (Multimedia Appendix 3, §6).

No hypothesis, decision rule, α, δ or coverage level changed. Analyses not in the registration or its addenda are labeled exploratory.

## 4. Operationalizations

The registered machine back-translation, implemented as a code comparison of the two languages (third addendum; Multimedia Appendix 3, §5.1), the A2 excerpt format, the seeds of the sampled A2 answers and the queue order (fourth addendum; Multimedia Appendix 4, §3) are documented as operationalizations.
