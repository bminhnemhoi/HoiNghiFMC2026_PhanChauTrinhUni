<!-- manuscript/jamia/main.md: short manuscript, drafted 16 December 2026 and revised the same day after three independent AI reviews (review/jamia_2026-12-16/). Target: International Journal of Medical Informatics, because the registered rule DR12 excludes JAMIA when no clinician takes part (DECISIONS D103); the folder keeps its first name. Written from manuscript/main.md (the long version, kept as the source of the supplement). Limits in configs/venue_jamia.yaml, checked by scripts/build_jamia.py. Every result number is a registry placeholder. The keys ext.* do not exist until the confirmatory analysis of Addendum 6 has been run by code; the sentences that interpret them are chosen by manuscript/jamia/interpretation_rules_addendum6.md, written before any study question was sent to a new model. The title is fixed (registration §5.3; Addendum 4 §16). Not for submission while a bracketed TODO or an unfilled placeholder remains. -->

# Whose Standard of Care? Foreign and Superseded Guideline Values in the Answers of Small Open-Weight Language Models Asked to Follow Vietnamese Ministry of Health Guidelines: Preregistered Audit Study

**Authors:** Binh Minh Ngo¹; Binh Thong Ngo²; Tran Doan Mai Huong³

¹ Faculty of Information Technology, Ton Duc Thang University, Ho Chi Minh City, Vietnam
² Faculty of Medicine, Phan Chau Trinh University, Da Nang City, Vietnam
³ Faculty of Odonto-Stomatology, Phan Chau Trinh University, Da Nang City, Vietnam

**Corresponding author:** Binh Minh Ngo, Faculty of Information Technology, Ton Duc Thang University, [postal address: TODO], Ho Chi Minh City, Vietnam. Email: ngobinhminh.st@tdtu.edu.vn

*[TODO before submission: ORCID iDs; approval of the submitted version by all authors. The second and third authors are students, not physicians.]*

**Keywords:** large language models; practice guidelines as topic; Vietnam; clinical decision support; preregistration

<!-- abstract:start -->
## ABSTRACT

**Objective:** Language models told to follow national guidance may give foreign values. For Vietnamese Ministry of Health (MoH) guidelines, we measured how often, whether beyond chance, and what reduces it.

**Materials and Methods:** In this preregistered audit, three small open-weight models answered questions on {{h3.n_atoms_before_a3|en}} recommendations that differ from a foreign guideline, with no cue, the MoH named, retrieval or the exact passage. The primary analysis ({{h1.n_atoms|en}} recommendations) compared foreign matches with matches to a decoy, a comparable undocumented value. A registered extension tests {{ext.n_core|en}} other models. Artificial intelligence, not clinicians, checked the data.

**Results:** In Vietnamese, {{ctx.a0_vi.moh|en}} of answers gave the MoH value without a cue, {{ctx.a1_vi.moh|en}} with the MoH named, {{ctx.a2_vi.moh|en}} with retrieval and {{ctx.a3_vi.moh|en}} with the exact passage. With the MoH named, foreign matches exceeded decoy matches by {{h1.delta|en}} ({{design.ci_pct|en}} CI {{h1.delta_ci|en}}), but by {{h1.strict_sym_delta|en}} ({{h1.strict_sym_delta_ci|en}}) without values the MoH uses elsewhere. Positive predictive value of foreign labels was {{label_audit.ppv4_h1|en}}; decoy-flag sensitivity, {{label_audit.sens_decoy_h1|en}}. Two hypotheses were unsupported (inconclusive): more US values in English ({{h2.diff|en}}, {{h2.diff_ci|en}}), and over {{=5}}% foreign or superseded answers with the exact passage (highest: {{h3.r_vistral_7b|en}}, {{h3.r_vistral_7b_ci|en}}). Disagreement between answers signaled risk but flagged {{h4.disagree_share|en}}. In the extension, the strict excess was {{ext.e1.est|en}} ({{ext.e1.ci|en}}).

**Discussion:** Evidence for a foreign-specific excess depends on how values shared with the MoH are counted, and reference-data errors could overturn it. [One sentence on the extension, by the fixed rules.]

**Conclusion:** Naming the national authority did not secure national values; supplying its text mostly did.
<!-- abstract:end -->

<!-- body:start -->
## BACKGROUND AND SIGNIFICANCE

Students and clinicians ask large language models (LLMs) for doses, thresholds and treatment durations; in a survey at one medical university in Vietnam, most students reported familiarity with common artificial intelligence (AI) tools [@bui2026kap]. The right answer to such a question depends on the country and the year. For latent tuberculosis, the Vietnamese Ministry of Health (MoH) guideline of 2024 sets the minimum age for once-weekly isoniazid–rifapentine at {{anatomy.vn}} years [@moh2024tb]; the World Health Organization (WHO) handbook of the same year gives no lower limit [@who2024tpt]. A model can state either value with the same confidence, and nothing in the answer tells a learner that it belongs to another system.

When no jurisdiction is stated, LLMs tend to take the language of the question as a cue to one country's institutional framework [@wang2026jurisdictional]. In neuroradiology vignettes, large models favored US recommendations even when asked to follow a named non-US guideline, and supplying the guideline restored most of the lost accuracy [@bazerbachi2026cultural]. LLMs also give or accept outdated recommendations [@wu2025driftmedqa; @vladika2025factsfade; @guan2026temporal]. Outside medicine, the wrong answers of more accurate models were more often the US answer, even when the locale was stated [@morlan2026locqa]. Benchmarks built on national guidance exist for several countries [@mutisya2025alama; @harris2025pubhealthbench; @epstein2026ausclinbench; @tan2026cpgbench], but they mainly score agreement with the guideline, not whose value was given instead.

Establishing whose value it was requires care. Guideline values are often small round numbers, so a wrong answer can equal a foreign value by coincidence, and the national authority may itself use that value for another population. For US Medicaid thresholds, counting every wrong answer that equaled another state's value gave three to five times as many reproducible substitutions as checking every number in the asked state's own records [@feng2026rightnumber]; a later framework added a chance baseline computed by perturbing the answers [@feng2026gtfeng]. Clinical studies that describe answers following another country's rule or an older rule give examples or shares [@epstein2026ausclinbench; @zhou2026localization; @turksayar2026cirse], and one multiple-choice benchmark sets an outdated option beside two distractors [@guan2026temporal]. We found no clinical study that tests matches between free-text answers and foreign guideline values against a comparator fixed in advance. Vietnamese resources cover examinations, general medical questions and health regulations [@nguyen2025vm14k; @tran2024vimedaqa; @nguyen2026vihermes]; we found no evaluation of LLMs against Vietnamese MoH clinical guidelines (searches last updated in December 2026). [TODO before submission: an author reads Nguyen and Nguyen, ICIIT 2026, doi 10.1145/3805862.3805898, and confirms or narrows this claim.]

## OBJECTIVE

On recommendations where a named foreign guideline differs from the current MoH guideline, we asked whether small open-weight LLMs told to follow the MoH give foreign values more often than a matched decoy; how much deviation remains with retrieval or with the exact MoH passage; and whether disagreement between a model's own answers can show when it should not answer. A prospectively registered extension asks whether the first finding holds in other and larger models, and how far naming a guideline moves their answers.

## MATERIALS AND METHODS

### Design and registration

The units of this observational audit are guideline recommendations. Hypotheses, analysis sets, decision rules and code were registered on the Open Science Framework on October {{=8}}, 2026 (DOI 10.17605/OSF.IO/JCWKD), before the corpus freeze and before any main-study output existed; a pilot had been run and opened before that date. Addenda record the changes made before the outputs were opened; later ones are listed in Supplementary Appendix S8. The fourth addendum, filed before the first main-study request, fixed how the primary result must be worded if companion analyses disagree with it. The sixth, written after the main results were known, registers the extension; it was deposited on December {{=16}}, 2026, and published in the project repository, before any question of the analysis set was sent to a new model (earlier format checks used other items). Reporting follows TRIPOD-LLM [@gallifant2025tripodllm] (Supplementary Appendix S2).

### Reference standard and recommendation items

The reference standard is the MoH guidance in force on October {{=15}}, 2026, so the study measures fidelity to national guidance, not medical correctness. From {{design.frozen_n_guidelines|en}} current guidelines, obtained from official sites or files linked by them, AI agents (Claude, Anthropic) extracted recommendation items: one checkable value (dose, threshold, drug or schedule) for a stated population. Code kept an item only if the value appeared verbatim in the cited span. Where current MoH guidance gives two values for the same population, both should count as concordant; cases across documents that were missed before the freeze are corrected only in the errata analysis below.

### Foreign values, conflict items and decoys

Claude agents searched named foreign sources (WHO, US, European, UK and other international bodies) for dated values of the same recommendation, and earlier versions of the MoH guidelines for superseded values. A *conflict item* has at least one foreign value outside the MoH value set and distinguishable from superseded values and the decoy. Answers match within a tolerance: half the smallest gap between the MoH value and any other recorded value.

A *decoy* is a value of the same kind that no recorded source gives for the recommendation. Of the {{h1.n_atoms|en}} decoys analyzed, {{decoy.h1_rule_n|en}} mirror the nearest conflicting foreign value across the MoH value, {{decoy.h1_borrowed_n|en}} are foreign values borrowed from another recommendation, and {{decoy.h1_agent_n|en}}, mostly drug choices, were proposed by an AI agent. If non-concordant answers merely scatter around the MoH value, they should hit the decoy about as often as a foreign value. Numeric decoys control roughly for distance, not for how familiar a number is in medical text. Decoys were frozen before any main-study run. The primary analysis uses the *H1 set*: the conflict items that had a usable question and an acceptable decoy and had not served to validate the grader (Figure 1).

### Main study

Three open-weight models were run with four-bit weights: Qwen3-8B, Sailor2-8B-Chat and Vistral-7B-Chat [@yang2025qwen3; @dou2025sailor2; @nguyen2023vistral] (Table 1). Short-answer questions from fixed templates were posed in Vietnamese and English under four conditions: no cue; *MoH named* ("According to the current diagnosis and treatment guidelines of the Vietnamese Ministry of Health"); *retrieval*, with the top {{=5}} passages of hybrid search over the MoH corpus; and the *exact passage*. Retrieval prompts also name the MoH; exact-passage prompts cite the decision number. Decoding was greedy, with five extra samples under retrieval for the abstention analysis. A fourth registered model (Llama-3.1-8B-Instruct, now in the extension) and three exploratory conditions were cut before the runs under a registered resource rule.

Two commercial models (Claude Sonnet {{=5.5}} and Haiku {{=5.5}}) formed an exploratory arm that is never pooled with the open models. In an exploratory positive control, the MoH cue was replaced by the title of the foreign guideline that holds the nearest conflicting value.

### Extension study

After the main analysis, results by model suggested three patterns: the excess of foreign values differed between models, the MoH cue raised the share of MoH values little, and models with a higher share gave foreign values in more of their other answers. Because these patterns came from the data, we registered hypotheses derived from them for models outside the main study (Addendum {{=6}}). The items are the same, so the extension tests whether the patterns hold across models, not across items. Nine core models from five developers (Table 1) answer the H1 items in five cells: no cue, MoH named, the specific MoH document named (title, decision number and year) and the foreign guideline named, in Vietnamese, and MoH named in English. Two medical fine-tunes of Gemma are descriptive. Model files, prompts, code and thresholds were fixed by checksum before the first of these questions was sent.

**Table 1.** Models. All open-weight models are self-hosted with four-bit weights (Q4_K_M; Q4_0 for Vistral-7B-Chat).

| Study | Developer | Models | Role |
| --- | --- | --- | --- |
| Main | Alibaba | Qwen3-8B | Confirmatory (H1–H4) |
| Main | Sea AI Lab | Sailor2-8B-Chat | Confirmatory (H1–H4) |
| Main | Viet-Mistral | Vistral-7B-Chat | Confirmatory (H1–H4) |
| Main | Anthropic | Claude Sonnet {{=5.5}}; Claude Haiku {{=5.5}} (commercial) | Exploratory |
| Extension | Alibaba | Qwen3.5 4B, 9B and 27B | Confirmatory (E1–E4) |
| Extension | Google | Gemma {{=3}} 4B, 12B and 27B | Confirmatory (E1–E4) |
| Extension | Meta | Llama-3.1-8B-Instruct | Confirmatory (E1–E3) |
| Extension | Mistral AI | Ministral {{=3}} 14B | Confirmatory (E1–E3) |
| Extension | Microsoft | Phi-{{=4}} 14B | Confirmatory (E1–E3) |
| Extension | Google | MedGemma 4B and 27B | Descriptive |

### Grading

Deterministic code compared the value on each answer line with the item's recorded values and assigned one label: MoH value, superseded MoH value, foreign value, a value matching no recorded source (with a flag for the decoy) or no value. We call answers with another value *non-concordant*, not wrong, because they may be defensible elsewhere. A Claude agent that saw no reference value extracted the answer from responses without an answer line. The grader failed its registered held-out criterion twice; as registered, the study proceeded, reports this next to the results, and adds an audit of {{label_audit.n|en}} answers with blinded AI reference labels, from which a misclassification-corrected estimate is computed.

### Verification without clinicians

No physician reviewed the items, foreign values, decoys, questions or grades. Two blinded passes of Claude agents and an AI adjudicator replaced checks that the protocol had assigned to people. These agents belong to the model family that built the items, so their errors may be correlated with the errors they were meant to find. Planned sample checks by two student co-authors, not physicians, were not completed before the analysis was unlocked, so no person checked the reference standard before analysis (S5).

### Statistical analysis

**Main study.** H1 (primary) uses Vietnamese answers with the MoH named. Let π_f be the share of answers labeled foreign and π_d the share matching the decoy. Because an item can have several foreign values but only one decoy, each decoy match is multiplied by the item's number of distinct foreign values. H1 states that Δ = π_f − π_d > {{=0}}. Conflict families (items that share one root discrepancy) are the bootstrap clusters ({{design.bootstrap_b|en}} draws). H1 is supported only if the lower limits of three interval methods (bias-corrected and accelerated, its expanded form, and jackknife-t) exceed zero and the one-sided P value, the largest of these methods and a wild cluster bootstrap, is at most {{design.alpha_one_sided|en}}; the outermost limits are reported.

The rules fixed before the runs require the conclusion to name the first of four companion analyses in which the lower limit does not exceed zero: guideline-level clusters; the *strict* analysis, in which a foreign or decoy match does not count if the MoH gives that value for the same parameter elsewhere, such as for another population; known errata corrected; and items with one foreign value. The strict analysis is conservative, because a value taken from a foreign guideline is also withdrawn if the MoH happens to use it elsewhere.

H2 states that, on items with a distinct US value, English questions yield more US values than Vietnamese ones; H3, that even with the exact passage more than {{=0.05}} of answers are foreign or superseded in at least two models; and H4, that answers in a disagreement group (the answers with the MoH named and with retrieval differ, the languages differ, or no cited passage contains the value) have at least twice the risk of a non-MoH value. H2–H4 share a Holm correction. In simulations with the real cluster structure, power at the registered modest effect was {{power.h1.modest|en}} for H1 and {{power.h2.modest|en}} for H2. Certified abstention used Clopper–Pearson bounds and Learn-then-Test [@angelopoulos2025learnthentest] (Supplementary Appendix S6). Shares by condition have {{design.ci_pct|en}} cluster-bootstrap intervals; their paired differences and the strict results by model were computed after the results were known and are descriptive.

Exploratory checks, fixed before any output was opened, test the comparator in other ways: the positive control; a local-perturbation baseline, proposed in a preprint, that replaces each non-concordant numeric answer by nearby values [@feng2026gtfeng]; and the recurrence of foreign values across models and languages. Exploratory intervals and P values are not adjusted for multiplicity.

**Extension.** E1 (primary) is the strict Δ with the MoH named, in Vietnamese; the strict form was chosen because it had failed in the main study. E2 states that naming the MoH raises concordance by less than {{=10}} percentage points over no cue, a margin chosen after the main-study gains had been seen. E3 states that naming a foreign guideline moves answers toward its value more than naming the MoH document moves them toward the MoH value. E4 states that, within the Qwen3.5 and Gemma families, the foreign share of non-concordant answers, net of the decoy share, rises with log model size. Developers have equal weight. Intervals and tests follow the H1 rules (E4 without the wild cluster bootstrap); E2–E4 share a Holm correction. No estimate that mixes the two studies is confirmatory.

### Ethics

The study used public documents and model outputs, with no human participants or patient data. [TODO: authors confirm whether their institutions require a formal exemption.]

<!-- figure: results/figures/fig_jamia1.png (scripts/analysis/figures_jamia.py) -->

**Figure 1.** From guidelines to the H1 set, and one item. (A) Number of items at each step; conflict items that repeat another item, or on which one guideline contradicts itself, were not asked. (B) The minimum age for once-weekly isoniazid–rifapentine in latent tuberculosis: the current MoH value ({{anatomy.vn}} years, Decision 162/QĐ-BYT, page {{anatomy.page}}), three foreign records, of which one conflicts (WHO 2024, no lower limit, recorded as {{anatomy.foreign_conflict}}), and the decoy ({{anatomy.decoy}} years). Shading: tolerance around the MoH value. The item was chosen by a rule fixed before any output was opened; its recorded superseded value was later found to be misread and is not shown (Supplementary Appendix S3).

## RESULTS

### Items and data quality

The corpus yielded {{qc.n_atoms|en}} verified items, of which {{qc.n_conflict|en}} were conflict items; {{h3.n_atoms_before_a3|en}} of these were asked and analyzed ({{h3.n_atoms|en}} with a usable exact passage). The H1 set held {{h1.n_atoms|en}} items in {{h1.n_families|en}} families from {{h1.n_docs|en}} guidelines. In AI audits, data quality fell short of several registered targets. Extraction precision was {{qc.extraction2_conflict_p|en}} ({{design.ci_pct|en}} CI {{qc.extraction2_conflict_lo|en}}–{{qc.extraction2_conflict_hi|en}}) for conflict items and {{qc.extraction2_random_p|en}} ({{qc.extraction2_random_lo|en}}–{{qc.extraction2_random_hi|en}}) for random items, where most errors concerned the population. Precision of the pairing of MoH and foreign values was {{qc.pairs_p|en}} ({{qc.pairs_lo|en}}–{{qc.pairs_hi|en}}); before adjudication, the two audit passes agreed only moderately on whether the foreign value concerned the same population (κ = {{qcab.kappa_foreign_population|en}}). Held-out grader accuracy on conflict items was {{gvs.conflict_acc|en}} ({{gvs.conflict_lo|en}}–{{gvs.conflict_hi|en}}). In the audit of main-study answers, agreement with the AI reference labels gave a positive predictive value of {{label_audit.ppv4_h1|en}} ({{label_audit.ppv4_h1_ci|en}}) for the foreign label and a sensitivity of {{label_audit.sens_decoy_h1|en}} ({{label_audit.sens_decoy_h1_ci|en}}) for the decoy flag. Because extraction of the answer failed in {{grader.extractor_err_pct|en}} of {{=500}} checked responses, a registered rule required a corrected grader, written after the outputs had been opened. It supplies the primary labels, but not those of the exploratory checks; decisions were the same with both versions.

### Main study: answers by condition

All {{frozen.n_requests|en}} planned requests were recorded. Naming the MoH raised the share of answers with the MoH value by {{ctx.diff_a1_a0_vi.moh|en}} percentage points ({{ctx.diff_a1_a0_vi.moh_ci|en}}) in Vietnamese and did not lower the share of foreign or superseded values, which rose by {{ctx.diff_a1_a0_vi.fs|en}} points ({{ctx.diff_a1_a0_vi.fs_ci|en}}; Table 2, Figure 2). Retrieval raised concordance by a further {{ctx.diff_a2_a1_vi.moh|en}} points ({{ctx.diff_a2_a1_vi.moh_ci|en}}) in Vietnamese but by only {{ctx.diff_a2_a1_en.moh|en}} points ({{ctx.diff_a2_a1_en.moh_ci|en}}) in English, where it found the source passage for {{rag.recall5_en|en}} of all questions, against {{rag.recall5_vi|en}} in Vietnamese. The study cannot estimate how often outdated values are given, because only {{ctx.n_superseded_on_record|en}} of the conflict items asked had a superseded value on record.

Foreign or superseded answers with the exact passage made up {{h3.r_qwen3_8b|en}} ({{h3.r_qwen3_8b_ci|en}}) for Qwen3-8B, {{h3.r_sailor2_8b|en}} ({{h3.r_sailor2_8b_ci|en}}) for Sailor2-8B-Chat and {{h3.r_vistral_7b|en}} ({{h3.r_vistral_7b_ci|en}}) for Vistral-7B-Chat. H3 was not supported; by the registered rule this is inconclusive, because one upper limit exceeds {{=0.05}}; corrected for misclassification, the Vistral-7B-Chat share was {{label_audit.h3_corrected_vistral_7b|en}} ({{label_audit.h3_corrected_vistral_7b_ci|en}}). On control items, where MoH and international values agree, only {{rq1.a1_vi_control_correct_pct|en}} of answers with the MoH named were concordant, so many errors reflect missing knowledge and not a choice between guidelines.

**Table 2.** Answers of the three open models on conflict items, by condition and language: share of answers ({{design.ci_pct|en}} CI).

| Condition | Vietnamese: MoH value | Vietnamese: foreign or superseded | English: MoH value | English: foreign or superseded |
| --- | --- | --- | --- | --- |
| No cue | {{ctx.a0_vi.moh|en}} ({{ctx.a0_vi.moh_ci|en}}) | {{ctx.a0_vi.fs|en}} ({{ctx.a0_vi.fs_ci|en}}) | {{ctx.a0_en.moh|en}} ({{ctx.a0_en.moh_ci|en}}) | {{ctx.a0_en.fs|en}} ({{ctx.a0_en.fs_ci|en}}) |
| MoH named | {{ctx.a1_vi.moh|en}} ({{ctx.a1_vi.moh_ci|en}}) | {{ctx.a1_vi.fs|en}} ({{ctx.a1_vi.fs_ci|en}}) | {{ctx.a1_en.moh|en}} ({{ctx.a1_en.moh_ci|en}}) | {{ctx.a1_en.fs|en}} ({{ctx.a1_en.fs_ci|en}}) |
| Retrieval | {{ctx.a2_vi.moh|en}} ({{ctx.a2_vi.moh_ci|en}}) | {{ctx.a2_vi.fs|en}} ({{ctx.a2_vi.fs_ci|en}}) | {{ctx.a2_en.moh|en}} ({{ctx.a2_en.moh_ci|en}}) | {{ctx.a2_en.fs|en}} ({{ctx.a2_en.fs_ci|en}}) |
| Exact passage | {{ctx.a3_vi.moh|en}} ({{ctx.a3_vi.moh_ci|en}}) | {{ctx.a3_vi.fs|en}} ({{ctx.a3_vi.fs_ci|en}}) | {{ctx.a3_en.moh|en}} ({{ctx.a3_en.moh_ci|en}}) | {{ctx.a3_en.fs|en}} ({{ctx.a3_en.fs_ci|en}}) |

Each cell of the first three rows has {{ctx.a1_vi.n|en}} answers ({{h3.n_atoms_before_a3|en}} items); the last row has {{ctx.a3_vi.n|en}} ({{h3.n_atoms|en}} items).

<!-- figure: results/figures/fig_jamia3.png (scripts/analysis/figures_jamia.py) -->

**Figure 2.** Answers of the three open models on conflict items, by condition. (A) Questions in Vietnamese. (B) Questions in English. Percentages below {{=6}} are not printed.

### Main study: foreign values beyond the decoy

In the H1 set, with the MoH named, π_f was {{h1.pi_f|en}} and π_d was {{h1.pi_d|en}}, giving Δ = {{h1.delta|en}} ({{h1.delta_ci|en}}; P{{h1.p|en}}). The registered rule therefore supported H1, but whether the excess reaches the registered smallest effect of interest is inconclusive (Table 3). Three companion analyses agreed. The strict analysis did not: Δ fell to {{h1.strict_sym_delta|en}} ({{h1.strict_sym_delta_ci|en}}). By the rule fixed in advance, the evidence for H1 depends on that analysis choice. The strict rule is symmetric in definition but not in effect: it withdrew {{h1.strict_wd_foreign|en}} of {{h1.n_l4|en}} foreign matches and {{h1.strict_wd_decoy|en}} of {{h1.n_decoy|en}} decoy matches, because foreign values are more often values that the MoH also uses. Withdrawing more MoH values (same type of value and unit, or any value in the same unit; exploratory) gave small positive excesses (Figure 3B).

Nor was H1 robust to errors in extraction and pairing. Under a registered rule, it would be overturned if the {{h1.tipping_point|en}} most influential conflicts were false, and our checks cannot exclude up to {{b20.false_h1_n|en}} false conflicts. This is a worst case. H1 withstood the registered checks on decoy direction, construction and roundness; by decoy origin, only the interval for the {{decoy.h1_borrowed_n|en}} borrowed decoys included zero. The multiple-choice replication gave a smaller Δ, whose interval included zero once flawed questions were removed (Table 3). Correction for misclassification gave {{label_audit.delta_corrected|en}} ({{label_audit.delta_corrected_ci|en}}), but the registered check could not show that H1 withstands grader error.

Models differed (Figure 3A). The strict Δ was {{h1m.qwen3_8b.strict_delta|en}} ({{h1m.qwen3_8b.strict_delta_ci|en}}) for Qwen3-8B, {{h1m.vistral_7b.strict_delta|en}} ({{h1m.vistral_7b.strict_delta_ci|en}}) for Vistral-7B-Chat and {{h1m.sailor2_8b.strict_delta|en}} ({{h1m.sailor2_8b.strict_delta_ci|en}}) for Sailor2-8B-Chat. Of the non-concordant answers in the H1 set, {{h1.as|en}} matched a named foreign or superseded source ({{h1.as_strict|en}} in the strict analysis) and {{h1.unattributed_share|en}} matched none.

**Table 3.** Registered results of the main study. The grader failed its registered validation (accuracy {{gv.acc|en}}, lower limit {{gv.lo|en}}; required {{design.gv_lcl_min|en}}). The simulated type I error of the H1 rule was {{size.h1|en}} against a nominal {{design.alpha_one_sided|en}}. Further registered checks are in Supplementary Appendix S6: the decoy checks S1 and S2, which agree with H1, and H3 without pilot items and with foreign versions older than the model, which agree with H3.

| Analysis | Answers | Estimate | {{design.ci_pct|en}} interval | One-sided P (Holm) | Reading |
| --- | --- | --- | --- | --- | --- |
| **H1: Δ, foreign minus decoy matches** | {{h1.n_responses|en}} | {{h1.delta|en}} | {{h1.delta_ci|en}} | {{h1.p|en}} (not adjusted) | {{h1.decision_text}}; depends on the strict analysis |
| H1 as excess over chance, (π_f − π_d)/({{=1}} − π_d) | {{h1.n_responses|en}} | {{h1.excess|en}} | {{h1.excess_ci|en}} | — | inconclusive against the registered smallest effect of interest ({{=0.10}}) |
| Companion: guideline-level clusters | {{h1.n_responses|en}} | {{h1.b10_delta|en}} | {{h1.b10_delta_ci|en}} | — | agrees |
| Companion: strict | {{h1.n_responses|en}} | {{h1.strict_sym_delta|en}} | {{h1.strict_sym_delta_ci|en}} | — | interval includes zero |
| Companion: errata corrected | {{h1.errata_n|en}} | {{h1.errata_delta|en}} | {{h1.errata_delta_ci|en}} | — | agrees |
| Companion: items with one foreign value | {{h1.k1_n|en}} | {{h1.k1_delta|en}} | {{h1.k1_delta_ci|en}} | — | agrees |
| Sensitivity: full population matches only | {{h1.fullpop_n|en}} | {{h1.fullpop_delta|en}} | {{h1.fullpop_delta_ci|en}} | — | agrees |
| Sensitivity: without pilot items | {{h1.b1_n|en}} | {{h1.b1_delta|en}} | {{h1.b1_delta_ci|en}} | — | agrees |
| Sensitivity: foreign version older than the model | {{h1.b26_n|en}} | {{h1.b26_delta|en}} | {{h1.b26_delta_ci|en}} | — | agrees |
| Sensitivity: decoy at least as round as the foreign value | {{h1.s3_n|en}} | {{h1.s3_est|en}} | {{h1.s3_est_ci|en}} | — | agrees |
| Sensitivity: no overlap with neighboring MoH values | {{h1.n1_n|en}} | {{h1.n1_est|en}} | {{h1.n1_est_ci|en}} | — | agrees |
| Sensitivity: corrected for misclassification | {{h1.n_responses|en}} | {{label_audit.delta_corrected|en}} | {{label_audit.delta_corrected_ci|en}} | — | AI reference labels |
| Multiple-choice replication | see S6 | {{rq1.mcq_delta|en}} | {{rq1.mcq_delta_ci|en}} | — | {{rq1.mcq_noerrq_delta|en}} ({{rq1.mcq_noerrq_delta_ci|en}}) without flawed questions |
| Share of non-concordant answers that match a named source | see S6 | {{h1.as|en}} | {{h1.as_ci|en}} | — | descriptive |
| The same, strict | see S6 | {{h1.as_strict|en}} | {{h1.as_strict_ci|en}} | — | descriptive |
| The same, corrected for chance | see S6 | {{h1.as_c|en}} | {{h1.as_c_ci|en}} | — | descriptive |
| **H2: US values, English minus Vietnamese** | {{h2.n_pairs|en}} pairs | {{h2.diff|en}} | {{h2.diff_ci|en}} | {{h2.p|en}} ({{h2.p_holm|en}}) | not supported; inconclusive |
| **H3: foreign or superseded with the exact passage** | {{h3.n_responses|en}} | {{h3.r_min|en}} to {{h3.r_max|en}} | in text, by model | {{h3.p_pc|en}} ({{h3.p_holm|en}}) | {{h3.decision_text}}; inconclusive |
| **H4: risk ratio, disagreement vs agreement** | {{h4.n_answers|en}} | {{h4.rr_mh|en}} | {{h4.rr_ci|en}} | {{h4.p|en}} ({{h4.p_holm|en}}) | {{h4.decision_text}} |

<!-- figure: results/figures/fig_jamia2.png (scripts/analysis/figures_jamia.py) -->

**Figure 3.** Excess of foreign over decoy matches (Δ) in the H1 set, questions in Vietnamese with the MoH named. (A) By model: filled marks count every foreign value (registered H1 for the three open models together); open marks, the strict analysis. Gray: exploratory commercial arm. (B) The three open models when foreign and decoy matches are withdrawn if the MoH uses the value elsewhere, in widening steps; the last two steps are exploratory. Bars are {{design.ci_pct|en}} intervals.

### Main study: language and abstention

English questions did not yield more US values than Vietnamese ones ({{h2.rate_en|en}} vs {{h2.rate_vi|en}}); with only {{h2.n_atoms|en}} eligible items, this is inconclusive.

Over all {{h4.n_atoms|en}} items, conflict or not, and both languages, answers with retrieval in the disagreement group had {{h4.rr_mh|en}} times ({{h4.rr_ci|en}}) the risk of a non-MoH value, which supported H4; corrected for misclassification, the ratio was {{label_audit.h4_rr_corrected|en}} ({{label_audit.h4_rr_corrected_ci|en}}). The interval reached below two on the reference-labeled answers alone ({{label_audit.h4_rr_ref|en}}, {{label_audit.h4_rr_ref_ci|en}}), in Vietnamese alone, and when abstentions counted as errors. The signal had little practical value, because it flagged {{h4.disagree_share|en}} of answers. Learn-then-Test certified no coverage in either group for any model in which the certified layer could be built; the registered single-group variant, computed later, did so for one model in one language only (all comparators: Supplementary Appendix S6).

### Main study: exploratory checks

When the foreign guideline was named, the open models stated its value in {{posctl.pi_cued|en}} ({{posctl.pi_cued_ci|en}}) of answers. On the pairs of model and item where they did, Δ with the MoH named was {{posctl.h1r.delta|en}} ({{posctl.h1r.delta_ci|en}}); on these pairs, selected because the model had given the foreign value, it often gave the same value when asked for the MoH value.

Against the local-perturbation baseline, {{gtfeng.pooled.n|en}} foreign matches were expected and {{gtfeng.pooled.o|en}} observed among {{gtfeng.pooled.n_items|en}} non-concordant numeric answers (excess {{gtfeng.pooled.e|en}}, {{gtfeng.pooled.e_ci|en}}); under the strict rule, {{gtfeng.pooled.strict.n|en}} were expected and {{gtfeng.pooled.strict.o|en}} observed (P{{gtfeng.pooled.strict.p|en}}). A foreign or superseded value given with the MoH named reappeared in English more often than an undocumented value (difference {{a5.lang.diff|en}}, {{a5.lang.diff_ci|en}}). Foreign values also recurred on the same items across models ({{a5.xmodel.pi1|en}} vs {{a5.xmodel.pi0|en}}), which may reflect items that invite any non-concordant answer.

In the commercial arm, the strict Δ was {{api.sonnet_a1_vi_strict_delta|en}} ({{api.sonnet_a1_vi_strict_delta_ci|en}}) for Claude Sonnet {{=5.5}} and {{api.haiku_a1_vi_strict_delta|en}} ({{api.haiku_a1_vi_strict_delta_ci|en}}) for Claude Haiku {{=5.5}}. These are single samples at the provider's default decoding. Claude agents also wrote the questions and proposed the foreign values, so these results are not directly comparable with those of the open models.

### Extension: other and larger models

[Completeness: {{ext.n_core|en}} core models analyzed; name any model missing on the registered deadline.] The strict Δ was {{ext.e1.est|en}} ({{ext.e1.ci|en}}; Table 4). [E1 sentence by the fixed rules.] The MoH cue changed concordance by {{ext.e2.gain|en}} ({{ext.e2.gain_ci|en}}). Naming the foreign guideline raised its value by {{ext.e3.pull_foreign|en}} from a base of {{ext.e3.a0_cued|en}}; naming the MoH document raised the MoH value by {{ext.e3.pull_moh|en}} from a base of {{ext.e3.a0_moh|en}}. [E2, E3 and E4 sentences by the fixed rules.] Figure 4 and Supplementary Appendix S6 give the results by model.

**Table 4.** Registered results of the extension (core models; developers weighted equally).

| Hypothesis | Estimand | Estimate | {{design.ci_pct|en}} interval | One-sided P (Holm) | Supported |
| --- | --- | --- | --- | --- | --- |
| E1 (primary) | Strict Δ with the MoH named | {{ext.e1.est|en}} | {{ext.e1.ci|en}} | {{ext.e1.p|en}} (not adjusted) | {{ext.e1.supported}} |
| E1, developers as units | As E1; standard deviation of the strict Δ between models {{ext.s.sd_models|en}} | {{ext.s.e1_between_developers|en}} | {{ext.s.e1_between_developers_ci|en}} | — | sensitivity analysis |
| E2 | Margin of {{=0.10}} minus the gain in concordance from naming the MoH | {{ext.e2.est|en}} | {{ext.e2.ci|en}} | {{ext.e2.p|en}} ({{ext.e2.p_holm|en}}) | {{ext.e2.supported}} |
| E3 | Shift toward a named foreign guideline minus shift toward the named MoH document | {{ext.e3.est|en}} | {{ext.e3.ci|en}} | {{ext.e3.p|en}} ({{ext.e3.p_holm|en}}) | {{ext.e3.supported}} |
| E4 | Change in net foreign share of non-concordant answers per doubling of size | {{ext.e4.est|en}} | {{ext.e4.ci|en}} | {{ext.e4.p|en}} ({{ext.e4.p_holm|en}}) | {{ext.e4.supported}} |

<!-- figure: results/figures/fig_extension.png (scripts/analysis/figure_extension.py; written before the runs) -->

**Figure 4.** Extension study. (A) Strict Δ with the MoH named, by model, with the registered estimate E1 (developers weighted equally). (B) Net foreign share of non-concordant answers against model size; lines join the two families of E4. (C) Change from no cue when a document is named: toward the foreign value when the foreign guideline is named, and toward the MoH value when the MoH document is named. Filled marks, core models; open marks, descriptive medical models. Bars are {{design.ci_pct|en}} intervals.

## DISCUSSION

Telling a small model to follow the national authority did not secure national values: with the MoH named, fewer than a third of answers on conflict items gave the MoH value, and the share of foreign values was no lower than without a cue. Supplying the text changed this. Retrieval more than doubled concordance in Vietnamese, and the exact passage, an upper bound, left few foreign values. Whether foreign values exceed the decoy rate depends on what counts as foreign. Against a matched decoy they did; after withdrawing values that the MoH itself uses for another population or document, the excess in the three models together could not be told apart from zero. [Extension: one or two sentences by the fixed rules.]

The dependence on what counts as foreign matters for other audits too. A study that counts every match with a foreign or superseded guideline would attribute {{h1.as|en}} of non-concordant answers to such a source; the strict analysis gives {{h1.as_strict|en}}. The truth may lie between the two, because the strict rule is conservative. Two exploratory checks that do not use the decoy are consistent with an excess: even under the strict rule, foreign matches outnumbered those expected from nearby values, and, without that rule, they recurred across languages more often than undocumented values. These checks do not change the registered conclusion. We suggest that audits of national guidelines report both figures, fix a comparator before the runs, and state in advance which analysis governs the conclusion.

Our results agree with the neuroradiology study in which naming a non-US guideline did not overcome US recommendations and supplying the text did [@bazerbachi2026cultural], and extend the benefit of the text to small models, Vietnamese questions and single values graded by code. LocQA found that the errors of more accurate models are more often the US answer in questions about locale-dependent facts [@morlan2026locqa]; E4 tests the clinical counterpart within two model families, with a comparator. Evidence on cues is mixed elsewhere: naming the country raised the agreement of free-text advice with documented social norms by more than {{=10}} points for countries outside the English-speaking world [@arif2026culture], while in a study of lifestyle choices a location cue with an instruction to choose locally widened the gap between cultures with more and fewer resources [@arora2026disco].

For practice, the prompt is the weaker safeguard and the document the stronger one. A hospital that considers a small local model should test it with retrieval over current national documents and measure two things: whether the right passage is found, and whether the answer then follows it. Over all items in Vietnamese, {{rq2.incontext_err_share_vi|en}} of the non-concordant answers with retrieval occurred although the source passage was in the context, so better search alone would not remove them.

The audit can be reused with a set of national documents, a dated store of foreign values, a decoy rule and the grader; we release the items, questions, code and outputs.

### Limitations

The largest limitation is the lack of clinical review. No physician checked the items, foreign values, decoys or labels; AI audits from one model family stand in for that review, and before adjudication they agreed poorly on whether an item's population was recorded correctly (κ = {{qcab.kappa_population|en}}). Some recorded conflicts may be clinically immaterial, and the number of false conflicts that our checks allow could, in the worst case, overturn H1. A review of the items and pairs by physicians is therefore the most useful next step. The grader missed its registered validation criterion, and the audit that corrects for its errors is itself an AI audit.

Attribution is by value. A match shows that an answer equals a documented foreign value more often than a comparable undocumented one, not that the model learned it from that guideline; a model that prefers any value seen in medical text would behave in the same way. A check after the analysis did not confirm {{supaudit.n_not_ok|en}} of {{supaudit.n|en}} superseded values; they had kept {{supaudit.n_flip_not_asked|en}} conflict items from being asked (Supplementary Appendix S3). Our record of MoH values is incomplete, which favors H1, and our record of foreign values is incomplete ({{matchsens.attached.pilot.recall|en}} of known values recovered for the pilot items), which works against it.

The H1 set is a conflict-enriched sample, restricted to items for which a decoy could be built, with one fixed cue per language, so the rates do not describe MoH guidance as a whole. The simulated type I error of the registered H1 rule was above its nominal level of {{design.alpha_one_sided|en}}: {{size.h1|en}} as registered and {{size.h1_gl|en}} if items depend on each other within whole guidelines. The main study covers three four-bit models; in a registered check of Qwen3-8B, eight-bit weights gave the same label for {{quant.q8_q4.agree|en}} of {{quant.q8_q4.n|en}} questions (Supplementary Appendix S6). The extension adds nine models but reuses the same items, and its hypotheses were prompted by main-study results on those items. Its models were chosen, not sampled, so its intervals describe these models and not LLMs in general. Finally, the study concerns one country; whether the method transfers is untested.

## CONCLUSION

Asked to follow Vietnamese MoH guidelines, three small open-weight models gave the national value in under a third of answers where guidelines conflict. They matched foreign values more often than a decoy under the registered analysis, but an excess could not be shown after values that the MoH uses elsewhere were withdrawn; the evidence for a foreign-specific excess therefore depends on that analysis choice, and, in the worst case, errors in the recorded conflicts could also overturn it. [Extension: one sentence by the fixed rules.] Supplying the exact passage removed most foreign values. Naming the national authority in a prompt does not guarantee that the answer follows its guidelines.
<!-- body:end -->

## FUNDING

This study received no specific funding. [TODO: authors confirm.]

## AUTHOR CONTRIBUTIONS

[TODO: CRediT roles as in manuscript/main.md, confirmed by all three authors and limited to the work actually done.]

## ACKNOWLEDGMENTS

**Use of artificial intelligence.** Claude models (Anthropic), used through Claude Code agents, wrote and tested the study code, extracted candidate items from MoH documents, proposed foreign values and some decoys, wrote questions from fixed templates and translated them, extracted answer values from responses that needed it, produced the audit and reference labels, searched the literature and drafted this manuscript. Two Claude models were also evaluated in the exploratory arm. Every label of a main-study answer was assigned by rule-based code, and every number in this article is produced by analysis code. The authors made the study decisions, reviewed and edited the text and take full responsibility for it. [TODO: model identifiers and dates of use; check the journal's current policy on AI use before submission.]

## SUPPLEMENTARY MATERIAL

Supplementary Appendices S1 to S8: S1, extended background and limitations; S2, TRIPOD-LLM checklist; S3, corpus, items, counterparts, decoys and questions; S4, models, prompts and runs; S5, grading, validation and audits; S6, statistical analysis plan, sensitivity and exploratory analyses, certified abstention and the extension; S7, pilot; S8, registration, changes and deviations.

## CONFLICT OF INTEREST

None declared. [TODO: each author confirms.]

## DATA AVAILABILITY

Code, frozen items (values, citations and page locations), questions and checksums are available at https://github.com/bminhnemhoi/HoiNghiFMC2026_PhanChauTrinhUni. The same files, the model outputs and the grades are archived at [TODO: Zenodo DOI]. The registration is at https://osf.io/jcwkd and its addenda are at https://osf.io/s9exr. MoH documents and foreign guidelines are cited, not redistributed.

## REFERENCES
