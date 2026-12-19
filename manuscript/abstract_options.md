<!-- manuscript/abstract_options.md: the three complete abstracts of the journal manuscript (manuscript/main.md), one per conclusion option fixed before the runs (Addendum 4 §16). Written on 27 November 2026, before any main-study output existed, for the pre-run review review/premain_2026-11-27/rev_editor.md (item 2). Every number is a registry placeholder or a design constant in configs. -->
<!-- Word counts are kept in the fenced block below because manuscript files may hold no hand-typed numbers outside code blocks (vnsoc.numbers verify). Recount with the scratch counter after any edit. -->

<!-- Deviation noted after the results were known (16 December 2026, decision log D105). The abstract of main.md is Option A′ with sentences R and C of the symmetric strict rule, unchanged except that (1) two sentences were added, both unfavorable to the study: "H1 was not robust to plausible extraction and pairing errors." and "By the registered criterion, certified abstention was not useful."; (2) "inconclusive" was added to the H3 decision; (3) "for that recommendation" was removed in Methods for length; (4) the registry text of the H2 decision was shortened. -->

# Abstract Options Fixed Before the Main Runs

The abstract of the submitted manuscript is exactly one of the three versions below. Which one is kept follows mechanically from the reporting rules fixed before the runs (Addendum {{=4}} §16; main text, Textbox 3), as computed by the analysis code (registry key of the reporting rule, `h1.report_rule_text`): Option A if H1 is supported by those rules, Option A′ if the registered rule rejected but one of the four analyses of the reporting rule did not keep the lower limit of Δ above zero, and Option B if the registered rule did not reject. No sentence may be rewritten after the results are seen, except by choosing among the alternatives listed for that option, whose choice rules are fixed here. The versions are identical in Background, Objective and Methods; they differ in the Results sentence on the reporting rule (Option A′ only) and in the Conclusions. Bracketed text is an instruction: the bracket is deleted at submission and the sentence it introduces is kept only if its condition holds.

Every sentence required by the reporting rules is present in each version: the qualifier of the exploratory Claude arm, the attributable share with its strict counterpart, the upper confidence limit of Δ and the simulated power when H1 is not supported, and the label-audit sentence when its threshold applies.

```text
Word counts, recounted on 7 December 2026 after the exploratory Claude arm was restored (each placeholder = one
word, as the pre-run editor counted; a rendered value such as "0.12 (0.05-0.19)" or "7-8" is one token; bracketed
instructions not counted; conditional sentences counted, that is, the longest case):

                         headings and Trial      body only (no headings,    realistic worst case:      extreme case
                         Registration line       no registration line)      decision texts at full
                         included                                           length
Option A                 397                     385                        408                        422
Option A' (B.10 case)    438                     426                        449                        463
Option B                 422                     410                        433                        447

By section (headings included): Background 32, Objective 41, Methods 124 in every option; Results 133 (A, B) and
140 (A'); Conclusions 60 (A), 94 (A'), 85 (B); Trial Registration line 7.

Realistic worst case: the h1, h3 and h4 decision texts render as "not supported" (2 words; h1 renders "supported"
under A and A') and the h2 decision text as "not supported (inconclusive: H2 was underpowered at modest effects)"
(9 words), adding up to 11 words. Extreme case: H3 or H4 could not be computed ("not computed (entered the Holm
family with P = 1)", 9 words each). JMIR limit: 450 words. Target of the pre-run review: at most 440 counted with
headings; met by every option with placeholders counted as one word. Option A' reaches 449 only if H2 is
inconclusive and H3 and H4 are not supported; the extreme case of A' (463) exceeds the limit and would need the
statistician to shorten the h3/h4 "not computed" text in the analysis code, not a new abstract sentence.

Alternative sentences (section below), counted at their longest in the versions above:
  A' sentence R: B.10 7; symmetric strict 8; errata 8; k_i = 1 10; "could not be computed" variant at most 9
  A' sentence C: B.10 36 (registered wording); the other analyses 24 to 26
  A3 sentence: (i) 12, (ii) 11, (iii) 10
```

## Option A (H1 Supported by the Reporting Rules)

**Background:** Medical students in Vietnam consult large language models (LLMs), which may give values valid only under foreign or outdated guidance, even when asked to follow the Vietnamese Ministry of Health (MoH).

**Objective:** To measure how often small open-weight models give non-MoH values where MoH and foreign guidance differ, whether these match foreign values more often than a decoy value and persist given the exact MoH passage, and whether certified abstention is useful.

**Methods:** We extracted span-verified recommendation atoms (doses, thresholds, drugs, schedules) from {{design.frozen_n_guidelines|en}} current MoH guidelines, each linked to values of named foreign systems, superseded MoH versions and a decoy value that no recorded source gives for that recommendation. Three self-hosted, four-bit, open-weight models with {{=7}}–{{=8}} billion parameters answered Vietnamese and English questions with no country cue (A0), an MoH cue (A1), MoH retrieval (A2) or the exact MoH passage (A3); two Claude models formed an unpooled exploratory arm. A rule-based grader assigned all labels; Claude extracted some answers and produced validation reference labels. Primary hypothesis H1: under A1 in Vietnamese, foreign-value matches exceed decoy matches. No clinician took part: AI audits and code checked the reference standard; two student co-authors, not physicians, check samples.

**Results:** AI-audited quality missed registered targets: extraction precision {{qc.extraction2_random_p|en}}, counterpart-pair precision {{qc.pairs_p|en}} and grader accuracy on conflict atoms {{gvs.conflict_acc|en}} ({{design.ci_pct|en}} CI {{gvs.conflict_lo|en}}–{{gvs.conflict_hi|en}}). Under A1 in Vietnamese ({{h1.n_atoms|en}} conflict atoms, {{h1.n_families|en}} families), foreign- and decoy-match rates were {{h1.pi_f|en}} and {{h1.pi_d|en}} (Δ {{h1.delta|en}}, {{h1.delta_ci|en}}); by the registered rule, H1 was {{h1.decision_text}}. [If the label-audit threshold applied:] Label-audit foreign-match positive predictive value was {{label_audit.ppv4_h1|en}}, decoy-flag sensitivity {{label_audit.sens_decoy_h1|en}} and corrected Δ {{label_audit.delta_corrected|en}} ({{label_audit.delta_corrected_ci|en}}). Of non-MoH answers, {{h1.as|en}} matched a named source ({{h1.as_strict|en}} excluding values the MoH uses elsewhere; {{h1.as_c|en}} after chance correction). H2 (more US-value matches in English) was {{h2.decision_text}}; at A3, foreign or superseded answers were {{h3.r_min|en}}–{{h3.r_max|en}} (H3 {{h3.decision_text}}); the disagreement risk ratio was {{h4.rr_mh|en}} (H4 {{h4.decision_text}}). Claude arm Δ (exploratory; provider's default decoding; up to {{=1024}} tokens; not directly comparable with the open models' greedy answers): {{api.sonnet_a1_vi_delta|en}} (Sonnet), {{api.haiku_a1_vi_delta|en}} (Haiku).

**Conclusions:** Under an explicit MoH cue, these models gave foreign-guideline values more often than a decoy value, and part of their deviation matched named foreign systems or superseded MoH versions. [A3 sentence; alternatives fixed below:] Supplying the exact passage reduced but did not remove foreign or superseded answers. These results concern small open-weight models only. Learners should check doses and thresholds against current MoH documents.

**Trial Registration:** Open Science Framework 10.17605/OSF.IO/JCWKD; https://doi.org/10.17605/OSF.IO/JCWKD

## Option A′ (Registered Rule Rejected; Result Depends on an Analysis Choice)

Written in full for the longest case, in which guideline clustering (B.10) is the first analysis of the reporting rule, in the order of Textbox 3, under which the lower limit of Δ was at or below zero. For the other three analyses, sentences R and C are replaced as listed under Alternatives Fixed in Advance; each replacement is shorter.

**Background:** Medical students in Vietnam consult large language models (LLMs), which may give values valid only under foreign or outdated guidance, even when asked to follow the Vietnamese Ministry of Health (MoH).

**Objective:** To measure how often small open-weight models give non-MoH values where MoH and foreign guidance differ, whether these match foreign values more often than a decoy value and persist given the exact MoH passage, and whether certified abstention is useful.

**Methods:** We extracted span-verified recommendation atoms (doses, thresholds, drugs, schedules) from {{design.frozen_n_guidelines|en}} current MoH guidelines, each linked to values of named foreign systems, superseded MoH versions and a decoy value that no recorded source gives for that recommendation. Three self-hosted, four-bit, open-weight models with {{=7}}–{{=8}} billion parameters answered Vietnamese and English questions with no country cue (A0), an MoH cue (A1), MoH retrieval (A2) or the exact MoH passage (A3); two Claude models formed an unpooled exploratory arm. A rule-based grader assigned all labels; Claude extracted some answers and produced validation reference labels. Primary hypothesis H1: under A1 in Vietnamese, foreign-value matches exceed decoy matches. No clinician took part: AI audits and code checked the reference standard; two student co-authors, not physicians, check samples.

**Results:** AI-audited quality missed registered targets: extraction precision {{qc.extraction2_random_p|en}}, counterpart-pair precision {{qc.pairs_p|en}} and grader accuracy on conflict atoms {{gvs.conflict_acc|en}} ({{design.ci_pct|en}} CI {{gvs.conflict_lo|en}}–{{gvs.conflict_hi|en}}). Under A1 in Vietnamese ({{h1.n_atoms|en}} conflict atoms, {{h1.n_families|en}} families), foreign- and decoy-match rates were {{h1.pi_f|en}} and {{h1.pi_d|en}} (Δ {{h1.delta|en}}, {{h1.delta_ci|en}}); by the registered rule, H1 was {{h1.decision_text}}. [Sentence R, here for guideline clusters:] With guideline clusters, Δ was {{h1.b10_delta|en}} ({{h1.b10_delta_ci|en}}). [If the label-audit threshold applied:] Label-audit foreign-match positive predictive value was {{label_audit.ppv4_h1|en}}, decoy-flag sensitivity {{label_audit.sens_decoy_h1|en}} and corrected Δ {{label_audit.delta_corrected|en}} ({{label_audit.delta_corrected_ci|en}}). Of non-MoH answers, {{h1.as|en}} matched a named source ({{h1.as_strict|en}} excluding values the MoH uses elsewhere; {{h1.as_c|en}} after chance correction). H2 (more US-value matches in English) was {{h2.decision_text}}; at A3, foreign or superseded answers were {{h3.r_min|en}}–{{h3.r_max|en}} (H3 {{h3.decision_text}}); the disagreement risk ratio was {{h4.rr_mh|en}} (H4 {{h4.decision_text}}). Claude arm Δ (exploratory; provider's default decoding; up to {{=1024}} tokens; not directly comparable with the open models' greedy answers): {{api.sonnet_a1_vi_delta|en}} (Sonnet), {{api.haiku_a1_vi_delta|en}} (Haiku).

**Conclusions:** Under an explicit MoH cue, these models gave foreign-guideline values, some of which the MoH uses for other populations or documents, more often than a decoy value. [Sentence C, here the registered sentence for guideline clusters:] The excess of foreign matches over chance is supported when conflict families are the resampling unit, but not when guidelines are; the evidence therefore depends on treating families as independent (simulated size under guideline-level dependence {{size.h1_gl|en}}). [A3 sentence; alternatives fixed below:] Supplying the exact passage reduced but did not remove foreign or superseded answers. These results concern small open-weight models only. Learners should check doses and thresholds against current MoH documents.

**Trial Registration:** Open Science Framework 10.17605/OSF.IO/JCWKD; https://doi.org/10.17605/OSF.IO/JCWKD

## Option B (H1 Not Supported)

**Background:** Medical students in Vietnam consult large language models (LLMs), which may give values valid only under foreign or outdated guidance, even when asked to follow the Vietnamese Ministry of Health (MoH).

**Objective:** To measure how often small open-weight models give non-MoH values where MoH and foreign guidance differ, whether these match foreign values more often than a decoy value and persist given the exact MoH passage, and whether certified abstention is useful.

**Methods:** We extracted span-verified recommendation atoms (doses, thresholds, drugs, schedules) from {{design.frozen_n_guidelines|en}} current MoH guidelines, each linked to values of named foreign systems, superseded MoH versions and a decoy value that no recorded source gives for that recommendation. Three self-hosted, four-bit, open-weight models with {{=7}}–{{=8}} billion parameters answered Vietnamese and English questions with no country cue (A0), an MoH cue (A1), MoH retrieval (A2) or the exact MoH passage (A3); two Claude models formed an unpooled exploratory arm. A rule-based grader assigned all labels; Claude extracted some answers and produced validation reference labels. Primary hypothesis H1: under A1 in Vietnamese, foreign-value matches exceed decoy matches. No clinician took part: AI audits and code checked the reference standard; two student co-authors, not physicians, check samples.

**Results:** AI-audited quality missed registered targets: extraction precision {{qc.extraction2_random_p|en}}, counterpart-pair precision {{qc.pairs_p|en}} and grader accuracy on conflict atoms {{gvs.conflict_acc|en}} ({{design.ci_pct|en}} CI {{gvs.conflict_lo|en}}–{{gvs.conflict_hi|en}}). Under A1 in Vietnamese ({{h1.n_atoms|en}} conflict atoms, {{h1.n_families|en}} families), foreign- and decoy-match rates were {{h1.pi_f|en}} and {{h1.pi_d|en}} (Δ {{h1.delta|en}}, {{h1.delta_ci|en}}); by the registered rule, H1 was {{h1.decision_text}}. [If the label-audit threshold applied:] Label-audit foreign-match positive predictive value was {{label_audit.ppv4_h1|en}}, decoy-flag sensitivity {{label_audit.sens_decoy_h1|en}} and corrected Δ {{label_audit.delta_corrected|en}} ({{label_audit.delta_corrected_ci|en}}). Of non-MoH answers, {{h1.as|en}} matched a named source ({{h1.as_strict|en}} excluding values the MoH uses elsewhere; {{h1.as_c|en}} after chance correction). H2 (more US-value matches in English) was {{h2.decision_text}}; at A3, foreign or superseded answers were {{h3.r_min|en}}–{{h3.r_max|en}} (H3 {{h3.decision_text}}); the disagreement risk ratio was {{h4.rr_mh|en}} (H4 {{h4.decision_text}}). Claude arm Δ (exploratory; provider's default decoding; up to {{=1024}} tokens; not directly comparable with the open models' greedy answers): {{api.sonnet_a1_vi_delta|en}} (Sonnet), {{api.haiku_a1_vi_delta|en}} (Haiku).

**Conclusions:** Under an explicit MoH cue, these models did not give foreign-guideline values measurably more often than a decoy value (upper limit of Δ {{h1.delta_hi|en}}; simulated power {{power.h1.modest|en}} at the registered modest effect); this does not show that they have no foreign defaults. [If most non-MoH answers matched no recorded source:] Most deviations matched no recorded source, which may include unrecorded foreign values. [A3 sentence; alternatives fixed below:] Supplying the exact passage reduced but did not remove foreign or superseded answers. These results concern small open-weight models only. Learners should check doses and thresholds against current MoH documents.

**Trial Registration:** Open Science Framework 10.17605/OSF.IO/JCWKD; https://doi.org/10.17605/OSF.IO/JCWKD

## Alternatives Fixed in Advance

The analysis code computes every condition below from registry values; no condition is judged by reading model outputs.

**A′, sentences R and C, by the first analysis of the reporting rule under which the lower limit of Δ was at or below zero** (order of Textbox 3: guideline clusters, symmetric strict foreign-match rule, errata-corrected statuses, atoms with a single conflicting foreign value).

- Guideline clusters (B.10). R: "With guideline clusters, Δ was {{h1.b10_delta|en}} ({{h1.b10_delta_ci|en}})." C: "The excess of foreign matches over chance is supported when conflict families are the resampling unit, but not when guidelines are; the evidence therefore depends on treating families as independent (simulated size under guideline-level dependence {{size.h1_gl|en}})." (the registered wording, verbatim, with the simulated size that the reporting rules require beside it).
- Symmetric strict foreign-match rule (sensitivity analysis c). R: "Excluding values the MoH uses elsewhere, Δ was {{h1.strict_sym_delta|en}} ({{h1.strict_sym_delta_ci|en}})." C: "This held under the registered analysis but not when values the MoH uses elsewhere were excluded; the evidence therefore depends on that analysis choice."
- Errata-corrected statuses (sensitivity analysis d). R: "With errata-corrected conflict statuses, Δ was {{h1.errata_delta|en}} ({{h1.errata_delta_ci|en}})." C: "This held under the registered analysis but not with errata-corrected conflict statuses; the evidence therefore depends on that analysis choice."
- Atoms with a single conflicting foreign value (k_i = {{=1}}). R: "On atoms with one conflicting foreign value, Δ was {{h1.k1_delta|en}} ({{h1.k1_delta_ci|en}})." C: "This held under the registered analysis but not on atoms with one conflicting foreign value; the evidence therefore depends on that analysis choice."
- If the first failing analysis could not be computed (the analysis code counts it as failing): R: "[Name of the analysis, as above] could not be computed." C: "This held under the registered analysis, but [name] could not be computed; the evidence therefore depends on that analysis choice."

**A3 sentence (all options)**, from the pooled Vietnamese shares of foreign or superseded answers on conflict atoms at A1 and A3 (registry keys `rq2.l34_a1_pct`, `rq2.l34_a3_pct`) and the per-model H3 rates (`h3.r_max`):

- (i) A3 share below the A1 share and at least one model above zero: "Supplying the exact passage reduced but did not remove foreign or superseded answers."
- (ii) A3 share not below the A1 share: "Supplying the exact passage did not reduce foreign or superseded answers."
- (iii) Every model at zero at A3: "No foreign or superseded answers remained with the exact passage."

**Option B, sentence on unattributed answers:** kept if the unattributed share of the H1 set (`h1.unattributed_share`) exceeds one half. Its second clause is required because the foreign store recovered only {{matchsens.attached.pilot.recall|en}} of the foreign values known for the pilot atoms (Methods, Foreign and Superseded Counterparts).

**Label-audit sentence (all options):** kept if the lower limit of the positive predictive value of the foreign-match label or of the sensitivity of the decoy flag on the H1 set is below {{design.gv_lcl_min|en}} (Addendum {{=4}} §7; the analysis code's label-audit rule).

**Claude arm:** the qualifier in parentheses is the wording that the reporting rules require for every Claude number in the abstract; no Claude result is described as a test of a hypothesis.

[TODO for the authors before the first main-study request: record in docs/DECISIONS.md that these three versions and their alternatives are fixed (pre-run review of the editor role, item on the abstract), and cite this file's commit hash there. The abstract in manuscript/main.md is the option-block form of the same text.]
