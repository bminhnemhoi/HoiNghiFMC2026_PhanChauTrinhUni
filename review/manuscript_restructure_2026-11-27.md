# Manuscript restructure for JMIR Medical Informatics (27 November 2026)

Task: shorten `manuscript/main.md` to a concise main text and move (not delete) every removed detail into JMIR-style Multimedia Appendices, before any main-study result exists. Done by an AI agent (Claude); nothing was committed. No scientific content, decision, hypothesis, claim, title or author TODO was changed (see "Unsure / for the authors" for the few wording-level judgement calls).

## 1. Word counts

Counting method (scratch script `wc_sections.py`): prose words only; excluded are headings, table rows, figure and table captions, HTML comments, fenced blocks and citation markers `[@...]`; each registry placeholder counts as one word. Main text = Introduction + Methods + Results + Discussion (Conclusions is a subsection of Discussion in this manuscript).

| Section | Before | After |
| --- | ---: | ---: |
| Introduction (Table 1 excluded) | 1,291 | 947 |
| Methods | 11,012 | 4,234 |
| - of which Statistical Analysis | 3,067 | 1,257 |
| - of which Models, Conditions and Runs | 1,814 | 498 |
| - of which Rule-Based Grading | 1,022 | 329 |
| - of which Verification Protocol | 825 | 244 |
| - of which Preregistration and Deviations | 833 | 473 |
| Results | 2,632 | 1,462 |
| Discussion | 4,411 | 2,055 |
| - of which Principal Findings (all OPTION blocks) | 785 | 738 |
| - of which Comparison With Prior Work | 1,046 | 328 |
| - of which Limitations | 2,053 | 493 |
| - of which Conclusions (all OPTION blocks) | 324 | 324 |
| **Main text, as drafted** | **19,346** | **8,698** |
| Main text with one OPTION kept in Principal Findings and Conclusions (estimate) | about 18,800 | about 8,150–8,200 |

The as-drafted count includes all three pre-written OPTION blocks (A, A′, B) and their bracketed instructions, which the authors reduce to one after the confirmatory analysis; the final main text will be about 8,150–8,200 words. As drafted it is about 2% above 8,500.

Abstract (structured body, Background to Conclusions): 742 words as drafted before, 682 after. Estimated final length with one option kept and the bracketed instructions replaced by their sentences: option A 416–436; option B 435–455; option A′ 467–487 (A′ must carry the registered B.10 sentence). Before the restructure the same estimates were 455–483, 474–502 and 506–534. The abstract structure and all Conclusions options were kept verbatim; only Methods and Results were tightened. **Risk:** with option A′, and with option B if both conditional Results sentences apply, the abstract still exceeds 450 words; the existing `[TODO at submission ...]` marker stays.

Appendix sizes (same method): Appendix 1, 3,891; Appendix 3, 2,586; Appendix 4, 1,944; Appendix 5, 2,900; Appendix 6, 3,808; Appendix 7, 587; Appendix 8, 992.

## 2. New structure

| Multimedia Appendix | File | Replaces planned supplement | Content |
| --- | --- | --- | --- |
| 1 | `manuscript/appendix/appendix_1_extended_background_and_discussion.md` | (new) | §1 background and related work in full (old Introduction paragraphs 2–3); §2 comparison with prior work in full; §3 limitations in full (all ten original paragraphs) |
| 2 | `manuscript/tripod_llm_checklist.md` (kept in place, as requested) | S6 | completed TRIPOD-LLM checklist, every item re-pointed |
| 3 | `manuscript/appendix/appendix_3_corpus_atoms_questions.md` | S1, S2 | §1 corpus, ranking, DR2/DR7, supersession chains, catalogue placeholder; §2 atoms, extraction, context rubric, DR1 and freeze checks; §3 counterparts, conflict status, matching precision and full matching sensitivity, currency flags; §4 decoys (construction, plausibility, origin counts); §5 question sets, multiple choice, passages, chunks, vignettes, freeze; §6 errata |
| 4 | `manuscript/appendix/appendix_4_models_conditions_runs.md` | S3 | §1 models, pins, Vistral template, cutoffs, hardware, capacity fallback, full reproducibility tests; §2 conditions; §3 decoding, request set, queue, call record, log-probabilities; §4 DR6, cloud move, overrun plan, DR10; §5 exploratory Claude arm in full; §6 verbatim prompts (placeholder); §7 version pins (placeholder) |
| 5 | `manuscript/appendix/appendix_5_grading_and_verification.md` | S4 | §1 grading rules, LLM use, termination guard; §2 held-out validation, extractor check, DR9, L1/L6 checks; §3 post-run label audit in full; §4 AI audits; §5 code checks; §6 student co-author sample checks in full; §7 full data-quality results (old Results, Data Quality, all paragraphs, plus the label-audit tipping points) |
| 6 | `manuscript/appendix/appendix_6_statistical_analysis_plan.md` | S5 | §1 outcome indicators; §2 H1 rule rationale and attributable share; §3 robustness S1–S3, N1, B.1, B.10, B.11, B.20, B.26; §4 analyses (a)–(h) of the fourth addendum; §5 H2, H3, H4; §6 multiplicity; §7 analysis sets, power and size in full; §8 knowable values; §9 descriptive and exploratory analyses; §10 missing data; §11 certified abstention in full; §12 simulated operating characteristics (placeholder); §13 results of sensitivity and exploratory analyses |
| 7 | `manuscript/appendix/appendix_7_pilot.md` | S7 | §1 pilot design; §2 pilot results in full; §3 English results (placeholder) |
| 8 | `manuscript/appendix/appendix_8_preregistration_and_deviations.md` | S8 | §1 timeline; §2 changes C1–C12 with provenance; §3 every later deviation in full, one item each, including the grader termination guard; §4 operationalizations |

Appendices are numbered in the order of their first citation in the main text (checked: 1, 2, 3, ..., 8). Each appendix starts with a one-line HTML provenance comment (skipped by `numbers verify`).

## 3. What moved where

Moved text was copied verbatim; only cross-references were changed (for example "Supplement S5" to "Multimedia Appendix 6, §12", "(Methods)" to "(main text, Methods)", "below" to a section number).

| Original main.md location | Main text now | Moved to |
| --- | --- | --- |
| Introduction ¶2 (evidence) and ¶3 (benchmarks, attribution, abstention) | condensed; every citation kept | App 1 §1.1, §1.2 (full) |
| Methods, Guideline Corpus | short | App 3 §1 (ranking rule, seed rows, DR2, DR7, chain examples) |
| Methods, Recommendation Atoms | short; DR1 outcome kept | App 3 §2 (schema, OCR check, rubric details, freeze checks) |
| Methods, Foreign and Superseded Counterparts | definitions of tolerance, conflict, families, k_i, US-unique kept | App 3 §3 (store fields, earliest-version dates, full matching sensitivity, currency flags) |
| Methods, Decoys | short; H1 decoy-origin counts kept | App 3 §4 (mirror rules, regeneration, all decoy-origin counts) |
| Methods, Question Sets | short | App 3 §5, §6 (multiple-choice seed and rotation, passage cutting, vignettes, errata scan) |
| Methods, Open-Weight Models | short; label-level reproducibility claim kept | App 4 §1 (pins, Vistral template, cutoff dates, hardware, fallback, all reproducibility numbers) |
| Methods, Conditions; Decoding and the Request Set | short | App 4 §2, §3, §4 (excerpt storage, call record, log-probability fix, queue blocks, DR6 history, overrun plan, DR10) |
| Methods, Exploratory Arm | short; scope, self-preference caveat kept | App 4 §5 (full) |
| Methods, Rule-Based Grading | label table and core rules kept; label-audit trigger rule for the abstract kept | App 5 §1–§3 (parsing rules, extraction prompt, validation sampling, extractor check, label-audit design, tipping-point rule, dropped worst-case bound) |
| Methods, Verification Protocol | AI-audit and co-author honesty statements kept | App 5 §4–§6 (full) |
| Methods, Outcome Indicators | short | App 6 §1 (full) |
| Methods, H1 (Primary) | **kept in full** (definition, analysis set, π_f, π_d, Δ, E, clusters, decision rule, α, small-cluster rule, SESOI) except the one-sentence rationale for the intersection–union rule | rationale in App 6 §2 |
| Methods, Attributable Share; Robustness; Sensitivity (a)–(h) | short list; "H1 robust" definition and strict L4 definition kept | App 6 §2–§4 (full) |
| Methods, H2; H3; H4; Multiplicity | merged, short | App 6 §5, §6 (full) |
| Methods, Analysis Sets and Power | short (H1, H2 power; H1 size inflation) | App 6 §7 (all power, size and analytic figures) |
| Methods, Reporting Rules Fixed Before the Runs | **kept verbatim** | — |
| Methods, Knowable; Descriptive and Exploratory; Missing Data | one paragraph "Other Analyses" | App 6 §8–§10 (full) |
| Methods, Certified Abstention (RQ3) | short; guarantee scope, DR3–DR5 kept | App 6 §11 (full) |
| Methods, Pilot | short; pilot-before-registration statement kept | App 7 §1 |
| Methods, Preregistration and Deviations | timeline and one bullet per deviation, including the termination guard | App 8 (full) |
| Methods, Ethical Considerations | kept, lightly tightened; TODO kept | — |
| Results, Data Quality (six paragraphs) | short; key numbers kept or in Table 4 | App 5 §7 (full, plus tipping points) |
| Results, RQ1: other robustness, errata variants, A0 default standard | H1, attributable share, reporting-rule analyses, ladder, multiple choice, H2 kept | App 6 §13 |
| Results, H3 B.22; H4 sensitivity; RQ3 violation checks; version-drift latest-version bias; Claude A3 and multiple-choice | pointers | App 6 §13 |
| Results, Pilot | one sentence | App 7 §2 (full) |
| Discussion, Comparison With Prior Work | condensed; every citation kept | App 1 §2 (full) |
| Discussion, Limitations | condensed into six paragraphs | App 1 §3 (full, verbatim) |
| Discussion, Principal Findings; Conclusions | **OPTION blocks kept verbatim**; only the "BOTH" template paragraph of Principal Findings was tightened | — |

Tables and figures: all kept in the main text (Table 1 prior work, label table, Tables 2–5, Figures 1–5). None moved. In Results, sentences that only repeated numbers already in Table 4 (B.10, strict L4, errata and k_i = 1 deltas; PPV of L4 and corrected Δ) now point to Table 4; those placeholders remain in Table 4.

Declarations: unchanged except (a) the AI Use Disclosure now says Claude "drafted this manuscript and restructured it into a main text and Multimedia Appendices" (true for this task), and (b) the Multimedia Appendices list was rewritten for the new numbering. Title, registered title, HGM2 note, author TODOs (ORCID, postal address, ethics exemption, CRediT confirmation, conflicts, funding, acknowledgments) are unchanged.

## 4. Placeholder-key check (scratch script `check_restructure.py`)

- Registry keys in the old main.md: 521. Still in the new main.md: 279. Now only in an appendix: 242. Missing everywhere: **0**. No new key was introduced.
- Design constants `{{=x}}` in the old main.md: 49. Missing everywhere: **0**. Now only in appendices: `=0.20`, `=1.3.3`, `=1.5`, `=12`, `=20260926`, `=25`, `=3`, `=400`, `=4050`.
- Citation keys `[@...]` in the old main.md: 69. Still cited in the new main.md: **69** (no appendix-only references, so the JMIR reference list is unaffected). No new citation key; `references.yaml` and `citations_verified.json` untouched.
- First citation order of Multimedia Appendices in the main text: 1, 2, 3, 4, 5, 6, 7, 8.
- Every "Multimedia Appendix N, §x" pointer in main.md, the appendices and the checklist resolves to a numbered heading.
- No "Supplement S…" pointer remains in main.md, the appendices or the checklist, except in the one-line HTML provenance comment of five appendix files ("Replaces the planned Supplement S3", etc.), which is intentional.

## 5. `vnsoc.numbers verify` before and after

| | Before | After |
| --- | ---: | ---: |
| Problems reported (exit code 1 both times) | 341 | 349 |
| Placeholder occurrences without a value | 341 (all in main.md) | 349 (main.md 249; Appendix 1, 1; Appendix 5, 46; Appendix 6, 53) |
| Unique keys without a value | 243 | 243 (identical set) |
| Hand-typed numbers | 0 | 0 |
| Design constants not in configs | 0 | 0 |

The unique-key set is identical, so the higher occurrence count only reflects keys now written both in the main text and in an appendix. All 243 keys wait for main-run (or not yet computed) analysis code, as before.

`pytest` (full suite, part of `make verify`): exit code 0, no failures. `scripts/vs validate-plan`: OK. `numbers verify` fails, as expected, only because main-run placeholders have no values yet, so `make verify` as a whole is still red for that reason alone.

## 6. Companion code change

`src/vnsoc/numbers.py`: the verifier treated "Multimedia Appendix 3" as a hand-typed number. "Appendix" was added to the existing label pattern that already allows "Supplement S5", "Phụ lục" (Vietnamese for appendix), "Table" and "Figure". Two assertions were added to `tests/test_budget_numbers.py` (labels allowed; a real number after the label is still caught: "Appendix 3 lists 12 atoms" flags "12"). Section numbers in pointers use "§x", which was already allowed. Appendix headings are numbered "## 1." / "### 1.2", which were already allowed.

## 7. Unsure / for the authors

1. **Word target.** 8,698 as drafted with all three options; about 8,150–8,200 with one option kept. If the editor counts the draft as is, the Limitations or the Introduction can lose another 200 words (the full text is in Appendix 1).
2. **Abstract.** Option A′, and option B with both conditional sentences, would still be above 450 words; trimming must happen at submission without dropping the Claude qualifier, the upper limit and power of the negative-H1 option, or the label-audit sentence (Addendum 4 §16).
3. **Deviation bullet C1–C3.** The bullet reads "one laptop without paid API runs (C1, later revised), an AI audit protocol for the checks the protocol assigned to people (C2), and no clinician review, with code surrogates for clinical variables (C3)". The original text called C2 "the details of the AI audit protocol"; please confirm that C2 is the right label for the delegation of human checks to AI.
4. **Condensed literature sentences.** The Introduction now groups several studies in one sentence ("Related evidence comes from ... [liu2026guidelineconflicts], ... [siepmann2025hepatitisb]"). The per-study descriptions are in Appendix 1, §1. The pre-submission check of these studies against their full texts (TODO_manuscript.md, §2) still applies.
5. **Duplication between main text and appendices.** Appendices hold the full text, so some sentences exist in both places (for example the label-audit rule in Methods and Appendix 5 §3, the deviations in Methods and Appendix 8 §3). Any later change must be made in both.
6. **Placeholders for planned supplement content.** Appendices 3, 4, 5, 6 and 7 contain bracketed "[To be generated ...]" sections for material that does not exist yet (document catalogue, verbatim prompts, version pins, grading rules and test cases, audit prompts, simulation tables, pilot English results). Nothing was invented.
7. **Checklist.** Item 12 (compute) described "one laptop GPU and a cloud GPU for assigned cells", which no longer matched the manuscript; it now says every main request runs on the rented cloud GPU and the laptop serves none. Item 2i now points to the abstract Results for the interval of Δ. All other statuses are unchanged.
8. **Not touched.** `manuscript/TODO_manuscript.md` still refers to Supplements S1–S8 (mapping: S1, S2 → Appendix 3; S3 → 4; S4 → 5; S5 → 6; S6 → 2; S7 → 7; S8 → 8; new Appendix 1). `manuscript/build/` was not re-rendered. FMC files were not touched. American spelling kept throughout.
9. **Appendix 2 location.** The checklist stays at `manuscript/tripod_llm_checklist.md` (as asked) rather than in `manuscript/appendix/`; the Multimedia Appendices list in main.md says so.

## 8. How to re-check

```
cd "/d/phan chau trinh _ y khoa"
PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe -m vnsoc.numbers verify
PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe -m pytest -q tests/test_budget_numbers.py
```

The scratch scripts (`wc_sections.py`, `check_restructure.py`, `splice.py`) and the pre-restructure snapshot `main_before.md` are in the session scratchpad, not in the repository.
