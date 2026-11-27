# Revision log: pre-run reviews of 27 November 2026 (rev-editor, rev-novelty)

Inputs: `review/premain_2026-11-27/rev_editor.md` (13 items) and `review/premain_2026-11-27/rev_novelty.md` (14 items). Both reviewers are AI roles, not people. Context read: Addendum 4 §16 (not edited), `review/lit_update_2026-11-27.md`, `manuscript/references.yaml`, `manuscript/citations_verified.json`.

Done by an AI agent (Claude, Claude Code) on 27 November 2026, before any main-study output existed. **Wording and structure only.** No decision, analysis, run, hypothesis, registry value or reference entry was changed. Not committed.

Files edited: `manuscript/main.md`, `manuscript/appendix/appendix_1, _3, _4, _5, _6, _7, _8 *.md`, `manuscript/tripod_llm_checklist.md`, `manuscript/TODO_manuscript.md`. New: `manuscript/abstract_options.md`, this log. Untouched: title, CRediT statement, AI Use Disclosure text, `references.yaml`, `citations_verified.json`, the addenda, every file outside `manuscript/` and this folder.

## 1. Checks

| Check | Before (git HEAD) | After |
| --- | --- | --- |
| Registry placeholder keys in `manuscript/**/*.md` (build excluded) | 590 | 590; **0 lost, 0 added** |
| Design constants `{{=…}}` | 53 | 56 (added `=1.3.5`, grader code version in Table A8.1; `=2`, Textbox numbering; `=7`, "7–8 billion parameters") |
| `vnsoc.numbers verify`: hand-typed numbers | **0** | **0** |
| `vnsoc.numbers verify`: placeholders without a registry value | 349 occurrences, 243 distinct keys | 426 occurrences, **the same 243 distinct keys** (extra occurrences: 71 in `abstract_options.md`, the rest in the tables moved into Appendices 5 and 6) |
| `make verify` | failed at the numbers step (value-less placeholders) | pytest 2,094 passed; numbers step fails only on value-less placeholders, as before; `scripts/vs validate-plan` run separately: OK (88 tasks) |
| Abstract in `main.md` (option-block form) resolves to the three versions in `abstract_options.md` | — | identical for A, A′ and B (scratch script `abscheck.py`) |
| Textbox 3 = former Reporting Rules paragraph | — | byte-identical (353 words) |
| Line endings | LF | LF (restored after a scripted edit wrote CRLF) |

26 registry keys no longer appear in `main.md` and now live only in appendices (all still present): `design.num_ctx`, `grader135.n_real`, `grader135.n_returned` (Appendix 5 §1.4, Appendix 8); `gvs.conflict_n`, `qc.extraction2_random_n`, `qc.pairs_n`, `qcab.n`, `label_audit.n_h1`, `label_audit.ppv4_h1_ci`, `label_audit.sens_decoy_h1_ci` (Appendix 5, Table A5.1); `h1.b1_*`, `h1.b26_*`, `h1.fullpop_*`, `h3.b1_range`, `h3.b26_range` (Appendix 6, Table A6.1); `pilot.n_atoms_analysed`, `pilot.grader_short_agree_pct`, `pilot.grader_short_kappa`, `pilot.a1_vi_conflict_correct`, `pilot.a1_vi_conflict_n` (Appendix 7 §2).

Acceptance greps (main.md, Appendix 1, Appendix 3): "measured value by value" 0; "defined only for non-clinical" 0; "for non-clinical rule domains" 0; "none compares" 0; "reusable" 0; "RAG" 0; "later defined" 0; "belongs to no" 0; "7B–8B" 0; "to our knowledge" for RQ3 0 (the one remaining "to our knowledge" is the narrowed A3 claim); `TODO-CITE` in appendices 0.

## 2. Word counts

Main text, scratch counter `wc.py`: prose only; headings, table rows, table and figure captions, HTML comments, math blocks and `[@…]` markers excluded; each placeholder counts as one word; textboxes counted separately.

| Section | Before, with templates | After, with templates | Before, bracketed templates removed | After, bracketed templates removed |
| --- | ---: | ---: | ---: | ---: |
| Introduction | 992 | 1,133 | 981 | 1,122 |
| Methods (prose) | 4,218 | 3,760 | 4,176 | 3,726 |
| Results | 1,462 | 1,449 | 1,389 | 1,376 |
| Discussion (with Conclusions; all OPTION blocks) | 2,118 | 2,364 | 1,681 | 1,923 |
| **Main text prose** | **8,790** | **8,706** | **8,227** | **8,147** |
| Textboxes (1: codes 588; 2: labels 83; 3: reporting rules 353) | 0 | 1,025 | 0 | 1,025 |
| Main text prose + textboxes | 8,790 | 9,731 | 8,227 | 9,172 |

Prose fell by 84 words; total length rose by about 940 words because Textbox 1 (588 words, requested by rev-editor #1) is new and the 353-word Reporting Rules paragraph moved into Textbox 3. Table 1 (not counted above) fell from about 900 words to about 450 in the main text.

Abstract (`abstract_options.md`, scratch counter `abswc.py`: every word of the structured abstract including the five headings and the Trial Registration line; each placeholder one word; conditional sentences counted, that is, the longest case):

| Version | With headings and registration line | Body only | Realistic worst case (decision texts rendered at full length) |
| --- | ---: | ---: | ---: |
| Before (editor's estimate, body only) | — | A 412–423; B 431–442; A′ 485–495 | — |
| Option A | **397** | 385 | 408 |
| Option A′ (B.10 case, the longest) | **438** | 426 | 449 |
| Option B | **422** | 410 | 433 |

Realistic worst case: `h1/h3/h4.decision_text` render "not supported" (2 words) and `h2.decision_text` renders "not supported (inconclusive: H2 was underpowered at modest effects)" (9 words) in `src/vnsoc/analysis/results_main.py`. If H3 or H4 "could not be computed" (9-word string), A′ could reach 463: the fix would be a shorter string in the analysis code, not a new abstract sentence (noted in `TODO_manuscript.md`).

## 3. rev-editor, item by item

| # | Status | Where | Note |
| --- | --- | --- | --- |
| 1 Codes undefined | Done | main.md Study Design (editor's sentence, verbatim) + **Textbox 1** (38 lines, each ≤ 20 words) | All listed codes defined: DR1, DR3, DR4, DR5, DR6, DR8, DR9, DR10, DR1–DR13, S1–S3, N1, B.1, B.10, B.11, B.20, B.22, B.26, (a)–(h) one line each, C1–C12, Annex A, regime a/b, stubbornness rate, L1–L6, A0–A6, k_i, π_f, π_d, Δ, E; also H1–H4/RQ1–RQ4, conflict atom, version-drift atom. Scripted check: no code appears in the main text before the Textbox 1 sentence except DR6 and RQ4 in the Introduction, both defined where they first appear. DR definitions follow registration §5.1.9. |
| 2 Abstract over the limit; freeze three versions | Done (freeze record: author) | `manuscript/abstract_options.md` (three complete versions, counts, alternatives with choice rules); main.md abstract = option-block form | Editor's cut (a) applied verbatim (data-quality sentence). Cut (b) applied in spirit: A′ names the analysis with Δ once in Results (sentence R); for the B.10 case the Conclusions use the registered B.10 sentence, for the other three they name the analysis in at most six words. Each version keeps every §16 element. **Recording the freeze in `docs/DECISIONS.md` is left to the author** (I may not edit files outside `manuscript/`). |
| 3 CRediT vs AI disclosure | **Not done (author decision)** | §6 below | Proposed reconciled wording below. The AI Use Disclosure was only moved (see #7), text unchanged. |
| 4a Intro sentence vs Table 1 (TempoMed) | Done | main.md Introduction ¶3 | Merged with rev-novelty #2/#3 wording (TempoMed "shows how often … side by side … but none tests such matches against a pre-specified chance comparator"), which is closer to Table 1's "Partial" cell than the editor's "does not compare how often each is chosen". |
| 4b TempoMed in Methods | Done | main.md Question Sets | Combined editor and novelty wording: "…a format that adds a foreign option to the up-to-date, outdated and distractor options of TempoMed-Bench [@guan2026temporal], with the decoy as the pre-specified comparator." |
| 4c Date of registration vs GT-FENG | Done, in months | main.md Comparison With Prior Work; Appendix 1 §2 | Per the caller's instruction, months only and no hand-typed day: "the decoy and H1 were registered in October 2026, before that framework was posted in November 2026." "later" removed. |
| 5 RQ4; order of Results | Done | main.md Introduction ¶5; Results | RQ list now "three questions" + "A fourth, exploratory question on core clinical problems (RQ4) was registered but cut before the main runs under a registered resource rule (decision rule DR6; Methods)." RQ4 Results heading removed; pilot paragraph moved to Appendix 7 §2 ("Summary") with the Methods pointer kept; Claude arm and version drift moved after RQ3 under "Exploratory Analyses". Order: Corpus → Data Quality → Model Runs → RQ1 → RQ2 → RQ3 → Exploratory Analyses. |
| 6 Deviations list | Done | main.md Preregistration and Deviations (202 words); Appendix 8 **Table A8.1** | Editor's summary sentence used verbatim. Table A8.1: change, addendum, informed by pilot outputs?, bearing on the confirmatory analyses, for the deposit timing, C1–C12 (provenance copied from the first addendum's table) and every later deviation. For later deviations the addenda do not state pilot provenance; the column says "Not stated; basis: …" with the basis given in the addendum, flagged for the authors to confirm. Editor's label "Table A8-1" became "Table A8.1" because the numbers checker flags "-1". |
| 7 JMIR back-matter order | Done; placement to confirm | main.md end | Order: Acknowledgments (with Prior presentation and the AI Use Disclosure as a subsection), Funding, Conflicts of Interest, Data Availability, Authors' Contributions, Abbreviations, Multimedia Appendices, References. Repository note (old line 422) removed. "Preregistration:" → "Trial Registration: Open Science Framework 10.17605/OSF.IO/JCWKD; https://doi.org/10.17605/OSF.IO/JCWKD". I could not check the JMIR Word template or author instructions in this session; an HTML comment and `TODO_manuscript.md` ask for that check, including whether JMIR wants the AI statement inside Acknowledgments. |
| 8 Abbreviations | Done | main.md Abbreviations, Abstract, Introduction | RAG and CSCO (no longer in the main text after Table 1 was shortened) removed; AI, BM25, GPU, ICMJE, PDF, RQ, SHA256, URL and USD added; "open-weight models with 7–8 billion parameters" in the abstract and everywhere in main.md and Appendix 1; QĐ-BYT explained once in the Introduction. Scripted check: every listed abbreviation occurs in the text. |
| 9 Table 4 ≤ 14 rows; Table 1 cells ≤ 15 words | Done | main.md Table 4 (12 data rows, exactly the editor's list); Appendix 6 **Table A6.1** (full-population, B.1, B.26, S1–S3/N1, H3 B.1/B.26, plus H1 by decoy origin); Appendix 5 **Table A5.1** (all seven data-quality rows); main.md Table 1 (each cell Yes/No/Partial + ≤ 15 words, scripted check); Appendix 1 §4 **Table A1.1** (full table) | Data-quality rows went to an appendix table rather than a new main-text table, to avoid renumbering Tables 4–5; their key estimates were added to the Data Quality paragraph so that the abstract's numbers stay in the main text. |
| 10 Appendix inconsistencies | Done | Appendix 6 §5.2, §6; Appendix 1 §1.1; Appendix 4 §1.1 | `[TODO-CITE Korn …]` → `[@korn1998survey]`; `[TODO-CITE Holm …]` → `[@holm1979sequential]`; Vistral TODO-CITE → `[@nguyen2023vistral]`; "[TODO-CITE model cards]" → `[@qwen2025blog]`, `[@dou2025sailor2]`, `[@nguyen2023vistral]` at each claim, and "Qwen3-8B lists Vietnamese" → "the Qwen3 family lists Vietnamese" (the blog covers the family). Appendix 1 §1.1 antecedent fixed with the editor's sentence. **`qwen2025blog` is `needs_human_check`**, like the three pending keys (§7). |
| 11 Atom and conflict atom at first use | Done | main.md Introduction ¶4–5 | Editor's wording verbatim. |
| 12 Reporting Rules → Textbox | Done | main.md Statistical Analysis; **Textbox 3** | Two lead sentences; paragraph unchanged (byte-identical). Numbered Textbox 3 instead of 2 because the answer-label table, already marked "set as a numbered textbox", comes first in Methods and became Textbox 2 (meanings verbatim). |
| 13 Tense; Türksayar | Recorded | `manuscript/TODO_manuscript.md` §7 | None of the steps named (co-author checks due 4 December, OSF upload of addenda 2–4) is complete, so present tense was kept. Türksayar full-text check recorded as a pre-submission task. |
| Other remarks (checklist item "patient and public involvement") | Done | main.md Ethical Considerations; checklist §15 | One sentence: no patients or members of the public were involved (authors confirm). Checklist pointers updated (RQ4, Exploratory Analyses, Tables A1.1, A5.1, A6.1, A8.1, abstract wording). |

## 4. rev-novelty, item by item

| # | Status | Where | Note |
| --- | --- | --- | --- |
| 1 A3 claim | Done | main.md Introduction ¶3; Appendix 1 §1.2 | Narrowed to "the rate at which models keep a foreign or superseded value when given the correct national passage has not been estimated across a corpus of conflicting recommendations", with AusClinBench cited at the claim; both files now name AusClinBench and ChronoEvo as the closest designs ("The closest designs on this point are …"). |
| 2 GT-FENG scope and order of events | Done (dates in months) | main.md Introduction ¶3 and ¶5, Table 1, Discussion; Appendix 1 §1.2, §2, Table A1.1 | Introduction: "defines a local-perturbation chance baseline for rule-governed domains in general, so far applied only to non-clinical rules (US Medicaid thresholds) and without a reported baseline result"; ¶5: "a general chance baseline for such attribution, so far applied only to non-clinical rules". Appendix 1: reviewer's wording. Discussion and Appendix 1 §2: registered October 2026, framework posted November 2026. Not done: "references.yaml records the v1 date"; the entry says "v2, 16 November 2026", and editing references.yaml was out of scope (the reviewer reports v1 on 13 November 2026; arXiv check needed). |
| 3 "none compares"; TempoMed in Methods | Done | main.md Introduction ¶3, Question Sets; Appendix 1 §1.2 | See rev-editor 4a/4b. |
| 4 Decoy definition | Done | main.md Abstract, Introduction ¶4, Decoys, Discussion Option A; Appendix 3 §4.1–4.2 | "a decoy value that no recorded source gives for that recommendation". Methods explains borrowed decoys inside the existing count sentence ("the foreign value of another recommendation of the same kind and unit, taken by the regeneration rule: a documented value, but not for this recommendation") instead of a second sentence repeating `decoy.h1_borrowed_n`. "distinguishable from every recorded value" → "every value recorded for the atom" (Methods, Appendix 3), which is what the code checks for borrowed decoys. |
| 5 Alternative explanation; professional societies | Done (no new citation) | main.md Limitations ¶4–5; Appendix 1 §3; Appendix 6 Table A6.1 | The reviewer's sentence, plus how S1–S3 (direction, roundness) and the symmetric strict analysis (values the MoH uses for the same parameter) address it and why neither separates familiarity from foreign origin; only H2 and H1 with borrowed decoys (analysis g) bear on it. Professional-society sentence added **without** the proposed TODO-CITE (no new references; the suggested DOI is listed in §7). The proposed Table 4 row "H1 by decoy origin" went into Appendix 6 Table A6.1 because rev-editor #9 caps Table 4 at 14 rows. |
| 6 Option B logic | Done | main.md Discussion Option B, Limitations ¶5, Conclusions Option B, abstract Option B; Appendix 1 §3 | Reviewer's sentences with `matchsens.attached.pilot.recall` and `…recall_ci`; "lower bound" qualified as "apart from matching errors" (wrong pairs can inflate attribution), and "L5 contains" softened to "L5 can contain". The abstract and Conclusions keep "recorded" and add "which may include unrecorded foreign values" / "which may include foreign values missing from the reference store". |
| 7 GT-FENG Rule 7 baseline; foreign-cue positive control | **Not done (author decision; new analyses)** | — | Left out of the manuscript entirely, as instructed. If not done before HG4.14, the reviewer's acceptance asks Limitations to say "no positive control showed that the design detects foreign values that the models know". |
| 8 Human check of foreign values (Annex A part D) | **Not done (author decision)** | — | Left out of the manuscript; drafts `review/coauthor_check/annex_A_part_D_draft.md` and `assignment_D.csv` exist. If not done, the reviewer asks Limitations to state 1 decoy match in 466 reference labels (`gvref.decoy_n`); the main text already states the count through the placeholder in Data Quality. |
| 9 Version-axis scale | Done | main.md Discussion; Appendix 1 §2 | `frozen.n_atoms_superseded` and `frozen.n_superseded_docs`; `corpus.n_with_predecessor` stays only in Results (Corpus), where it counts guidelines that replace an earlier document. |
| 10 "to our knowledge" for RQ3 | Done | main.md Introduction ¶3; Appendix 1 §1.2 | Reviewer's wording ("we apply such general disagreement signals … [@wang2026probeguard]"). |
| 11 Title; Objective | Title not changed (author, HGM2); Objective done | main.md and all three abstracts | Reviewer's Objective said decoy comparison for "foreign systems or superseded MoH versions"; H1 compares foreign matches only, so the new Objective reads "whether these match foreign values more often than a decoy value"; "attribute … beyond chance" removed. |
| 12 "reusable" | Done | main.md Conclusions | Reviewer's wording verbatim. |
| 13 Uncorrected vs chance-corrected share in the abstract | Done | All abstracts | "({{h1.as_strict}} excluding values the MoH uses elsewhere; {{h1.as_c}} after chance correction)"; within the limit. |
| 14a Table 1 "other international bodies" | Done | main.md Table 1; Appendix 1 Table A1.1 | |
| 14b Prior presentation (FMC 2026 poster) | Done, with TODO | main.md Acknowledgments, "Prior presentation" | States that the pilot and frozen design, without main-study results, were accepted for poster presentation at FMC 2026 (Da Nang, December 2026), and that a Vietnamese full text was prepared for the conference's internal proceedings (Tạp chí Gặp gỡ Y khoa; no DOI or ISSN; not indexed, per `docs/FMC_2026.md`). TODO: full conference name, past tense after 12 December, whether the full text was submitted and published, and the same statement in the cover letter and submission form. |
| 14c Optional citations | Not done (no new references allowed) | §7 | Listed for lit-scout. |

## 5. Where the text departs from a reviewer's exact wording, and why

- Dates: rev-editor #4c and rev-novelty #2 proposed "October {{=8}}, 2026" and day-level dates; the caller asked for months with no hand-typed days. Text: "registered in October 2026, before that framework was posted in November 2026."
- rev-novelty #11 Objective: kept accurate to H1 (foreign only), see §4.
- rev-novelty #6: "lower bound" qualified by "apart from matching errors"; "contains" → "can contain".
- rev-novelty #4: the borrowed-decoy explanation is placed inside the existing count sentence to avoid stating the same count twice.
- rev-novelty #5: no TODO-CITE marker; Table 4 row placed in Appendix 6.
- rev-editor #12: Textbox 3 instead of 2 (labels became Textbox 2).
- rev-editor #6: Table A8.1 instead of A8-1; pilot provenance of later deviations marked "Not stated", not inferred.
- rev-editor #9: data-quality rows in Appendix 5 (Table A5.1) rather than a new main-text table.
- Abstract wording, beyond the editor's two cuts, was shortened in Background, Objective, Methods and the H2–H4 and Claude sentences so that all three versions fit; content kept: H1 definition, decoy definition, no-clinician statement, all §16 elements. "Medical students and clinicians" became "Medical students" (the cited survey concerns students). The A3 sentence ("[BOTH, wording chosen from the A3 results]") now has three fixed alternatives with a rule based on registry keys (`rq2.l34_a1_pct`, `rq2.l34_a3_pct`, `h3.r_max`) and reads "foreign or superseded answers" (what those keys measure) instead of "non-concordant values". **These alternatives and rules are new wording proposals and need the author's approval before the freeze.**

## 6. Proposed reconciled wording for CRediT and the AI Use Disclosure (rev-editor #3; author decision, not applied)

Authors' Contributions, first author (editor's proposal, unchanged):

> Binh Minh Ngo: conceptualization, methodology, software and writing (original draft), both with the AI assistance disclosed in the AI Use Disclosure; data curation, formal analysis, project administration, and writing (review and editing).

One sentence to add to the AI Use Disclosure, after "and drafted this manuscript and restructured it into a main text and Multimedia Appendices." (bracketed parts to be confirmed by the author, because the title is still open at HGM2):

> The decisions of the study were made by the authors, not by the AI tools: the first author made the decision under DR1, completed every step that the study plan reserved for a person (registrations, uploads, payments, submissions and approvals), approved each addendum before it was filed[, and chose the title at the pre-run gate]; the co-authors carried out their sample checks without AI tools.

Optional clarifying change to the first sentence's list item, to match CRediT: "…and drafted this manuscript under the first author's direction and restructured it…". Whatever is chosen must match the AI-use answer in the JMIR submission form.

## 7. Citations

- No reference was added to `references.yaml`, and `scripts/verify_citations.py` was not run, because it rewrites `citations_verified.json`, which was out of scope. Local check: all 75 keys cited in `manuscript/main.md`, the appendices, the checklist and `abstract_options.md` exist in `references.yaml`; 71 are `ok`.
- Newly cited in this pass: Appendix 4: `nguyen2023vistral` and **`qwen2025blog`**; Appendix 6: `korn1998survey`, `holm1979sequential`. All four are `needs_human_check` (HG7.3). `qwen2025blog` is not one of the three pending keys named in the task, but the editor (#10) and the literature update (§5) say the Qwen3 Vietnamese claim must cite it (the model card does not list Vietnamese). Already-`ok` keys now cited at more places: `guan2026temporal`, `epstein2026ausclinbench`, `feng2026gtfeng`, `wang2026probeguard`, `zeng2026chronoevo`, `dou2025sailor2`.
- Citations suggested by rev-novelty and not added: Vietnamese-language guideline in the national cardiology journal, doi 10.58354/jvc.101.2022.1387 (Crossref year 2026, DOI year 2022; needs HG7.3), for the Limitations sentence on professional-society guidance; Polus 2026, doi 10.7759/cureus.104111 (basis for S1); arXiv 2609.15964 (H4 third signal); arXiv 2606.15910 (expectation for DR4/DR5); arXiv 2510.15418 (RAG on Malaysian CPGs).
- `feng2026gtfeng` entry says "v2, 16 November 2026"; the reviewer reports v1 on 13 November 2026. The text says "November 2026", which is right either way.
- The Introduction's `[TODO-CITE: MoH decisions … HG7.3]` is unchanged.

## 8. Not done, or left for the author

1. rev-editor #3: CRediT/AI disclosure reconciliation (wording in §6).
2. rev-editor #2: record the abstract freeze in `docs/DECISIONS.md` (with the commit hash), and approve the alternatives in `abstract_options.md`.
3. rev-novelty #7 and #8: analyses or human checks, decide before HG4.14.
4. rev-novelty #11: title (HGM2); rev-novelty #2: v1 date in `references.yaml`; rev-novelty #14c: optional citations.
5. JMIR template check: Trial Registration label, AI-disclosure placement, back-matter order.
6. Prior presentation details (FMC full name, publication of the full text), cover letter.
7. HG7.3 for `qwen2025blog`, `korn1998survey`, `holm1979sequential`, `nguyen2023vistral`.
8. Tooling (outside scope): `vnsoc.numbers` ALLOW has no "Textbox", so the text writes `Textbox {{=1}}` like `Addendum {{=4}}`; `h2.decision_text` is 9 words long when H2 is not supported.

## 9. Placeholders still without a registry value (243 distinct keys; main-run and post-run keys, as before this pass)

- h1 (75): as, as_c, as_c_ci, as_ci, as_strict, as_strict_ci, b10_delta, b10_delta_ci, b11_delta_ci, b1_delta, b1_delta_ci, b1_n, b26_delta, b26_delta_ci, b26_n, current_delta, current_delta_ci, decision_text, decoy_share_l5, delta, delta_agent, delta_borrowed, delta_ci, delta_hi, delta_model_max, delta_model_min, delta_rule, errata_as, errata_as_ci, errata_delta, errata_delta_ci, errata_mcq_delta, errata_mcq_delta_ci, errata_n, excess, excess_ci, fullpop_delta, fullpop_delta_ci, fullpop_n, k1_delta, k1_delta_ci, k1_n, l4_not_knowable, ladder_all_delta, ladder_slot_delta, n1_delta, n1_delta_ci, n_nonconcordant, n_responses, noerrata_as, noerrata_as_ci, noerrata_delta, noerrata_delta_ci, noerrata_mcq_delta, noerrata_mcq_delta_ci, nolowstakes_delta, p, pi_d, pi_d_ci, pi_d_unweighted, pi_f, pi_f_ci, report_rule_text, robust_text, s1_delta_ci, s2_delta_ci, s3_delta_ci, sesoi_text, strict_sym_delta, strict_sym_delta_ci, strict_sym_pi_d, strict_sym_pi_f, systems_text, tipping_point, unattributed_share
- coauthor (20): a_all_ok_hi, a_all_ok_lo, a_all_ok_p, a_hh_kappa, a_population_hi, a_population_lo, a_population_p, atoms_n, b_ai_agree_p, b_ai_kappa, b_grader4_ppv_p, b_grader_agree_hi, b_grader_agree_lo, b_grader_agree_p, b_grader_kappa, b_hh_kappa, c_h1_plausible_hi, c_h1_plausible_lo, c_h1_plausible_p, labels_n
- label_audit (19): delta_corrected, delta_corrected_ci, miss_decoy, miss_decoy_ci, n, n_h1, ppv4_h1, ppv4_h1_ci, ppv4_max, ppv4_min, ppv_decoy, ppv_decoy_ci, sens_decoy_h1, sens_decoy_h1_ci, tip_miss_lower, tip_miss_point, tip_ppv4_lower, tip_ppv4_point, tip_text
- rq2 (18): dr3_text, incontext_err_qwen3_8b, incontext_err_sailor2_8b, incontext_err_share, incontext_err_vistral_7b, l34_a0_pct, l34_a1_pct, l34_a2_pct, l34_a3_pct, recall_qwen3_8b, recall_sailor2_8b, recall_vistral_7b, retrieval_err_qwen3_8b, retrieval_err_sailor2_8b, retrieval_err_share, retrieval_err_vistral_7b, stubborn_ci, stubborn_pct
- h3 (17): b1_range, b22_max, b22_min, b26_range, decision_text, n_models_lcl_above, n_responses, p_holm, p_pc, r_max, r_min, r_qwen3_8b, r_qwen3_8b_ci, r_sailor2_8b, r_sailor2_8b_ci, r_vistral_7b, r_vistral_7b_ci
- rq3 (16): dr4_text, dr5_text, ltt_cov_disagree_max, ltt_cov_disagree_min, regime_a_violation, regime_b_bound_violation_max, regime_b_bound_violation_min, regime_b_ltt_violation_max, regime_b_ltt_violation_min, regime_b_text, self_abstain_max, self_abstain_min, u_agree_c050_max, u_agree_c050_min, u_disagree_c050_max, u_disagree_c050_min
- rq1 (15): a0_ask_country_pct, a0_us_en_pct, a0_us_vi_pct, a1_l1_pct, a1_vi_concordant_pct, a1_vi_control_correct_pct, a1_vi_l3_pct, a1_vi_l4_pct, a1_vi_l5_pct, a1_vi_l6_pct, mcq_delta, mcq_delta_ci, mcq_noerrq_delta, mcq_noerrq_delta_ci, mcq_order_agree_pct
- api (14): cost_usd, haiku_a1_vi_delta, haiku_a1_vi_delta_ci, haiku_a1_vi_pi_d, haiku_a1_vi_pi_f, haiku_a3_vi_l34, haiku_mcq_delta, n_records, sonnet_a1_vi_delta, sonnet_a1_vi_delta_ci, sonnet_a1_vi_pi_d, sonnet_a1_vi_pi_f, sonnet_a3_vi_l34, sonnet_mcq_delta
- h4 (14): decision_text, disagree_share, fallback_gpu_text, n_answers, nonmoh_agree_share, nonmoh_agree_unanimous, novistral_rr, novistral_rr_ci, p, p_holm, rr_ci, rr_crude, rr_mh, rr_weighted
- runs (10): answer_line_max_pct, answer_line_min_pct, cloud_hours, cloud_usd, dr10_text, engine_text, n_records, truncated_max_pct, truncated_min_pct, valid_min_pct
- h2 (9): decision_text, diff, diff_ci, n_discordant_families, p, p_holm, rate_en, rate_vi, test_text
- drift (8): l3_a1_pct, latest_bias, latest_bias_by_model, latest_bias_ci, latest_bias_n_both, latest_bias_n_units, model_text, n_atoms
- grader (8): dr9_text, extractor_err_ci, extractor_err_pct, label1_precision_max, label1_precision_min, label6_precision, label6_recall, needs_llm_max_pct

Scratch scripts used for the checks (session scratchpad, not in the repository): `phcheck.py` (placeholder keys, HEAD against working tree), `wc.py` (main-text counts), `abswc.py` (abstract counts), `abscheck.py` (main.md abstract against `abstract_options.md`).
