<!-- manuscript/jamia/main.md: short manuscript, drafted 16 December 2026 and revised the same day after three independent AI reviews (review/jamia_2026-12-16/); shortened on 24 December 2026 to the limits of the journal's guide (body 3,000 words, abstract 300, five tables, four figures, summary table), with every cut or move logged in review/ijmi_2026-12-24/cut_log.md; the shortened text was then checked by three AI reviewers and their findings applied the same day (review/ijmi_2026-12-24/cut_verify.md). Target: International Journal of Medical Informatics, because the registered rule DR12 excludes JAMIA when no clinician takes part (DECISIONS D103); the folder keeps its first name. Written from manuscript/main.md (the long version, kept as the source of the supplement). Limits in configs/venue_jamia.yaml, checked by scripts/build_jamia.py. Every result number is a registry placeholder. The keys ext.* do not exist until the confirmatory analysis of Addendum 6 has been run by code; the sentences that interpret them are chosen by manuscript/jamia/interpretation_rules_addendum6.md, written before any study question was sent to a new model. The title is fixed (registration §5.3; Addendum 4 §16). Not for submission while a bracketed TODO or an unfilled placeholder remains. -->

# Whose Standard of Care? Foreign and Superseded Guideline Values in the Answers of Small Open-Weight Language Models Asked to Follow Vietnamese Ministry of Health Guidelines: Preregistered Audit Study

*Registered title (OSF):* Whose Standard of Care? Jurisdictional Defaults, Guideline Staleness and Certified Abstention of LLMs on Vietnamese Ministry of Health Guidelines.
*[Title chosen by the first author at human gate HGM2, before the first main-study request (Addendum {{=4}} §16). Under registration §5.3, the title is not rewritten after the results are seen.]*

**Authors:** Binh Minh Ngo¹; Binh Thong Ngo²; Tran Doan Mai Huong³

¹ Faculty of Information Technology, Ton Duc Thang University, Ho Chi Minh City, Vietnam
² Faculty of Medicine, Phan Chau Trinh University, Da Nang City, Vietnam
³ Faculty of Odonto-Stomatology, Phan Chau Trinh University, Da Nang City, Vietnam

**Corresponding author:** Binh Minh Ngo, Faculty of Information Technology, Ton Duc Thang University, [postal address: TODO], Ho Chi Minh City, Vietnam. Email: ngobinhminh.st@tdtu.edu.vn

*[TODO before submission: ORCID iDs; approval of the submitted version by all authors. The second and third authors are students, not physicians.]*

**Keywords:** large language models; practice guidelines as topic; Vietnam; clinical decision support; preregistration

<!-- abstract:start -->
## ABSTRACT

**Objective:** Language models told to follow national guidance may give foreign values. For Vietnamese Ministry of Health (MoH) guidelines, we measured how often this happens, whether it exceeds chance, and what reduces it.

**Materials and Methods:** In this preregistered audit, three small open-weight models answered questions on {{h3.n_atoms_before_a3|en}} recommendations that differ from a foreign guideline, with no cue, the MoH named, retrieval or the exact passage. The primary analysis ({{h1.n_atoms|en}} recommendations) compared foreign matches with matches to a decoy, a comparable undocumented value. A registered extension tests {{ext.n_core|en}} other models. Artificial intelligence, not clinicians, checked the data.

**Results:** In Vietnamese, {{ctx.a0_vi.moh|en}} of answers gave the MoH value without a cue, {{ctx.a1_vi.moh|en}} with the MoH named, {{ctx.a2_vi.moh|en}} with retrieval and {{ctx.a3_vi.moh|en}} with the exact passage. With the MoH named, foreign matches exceeded decoy matches by {{h1.delta|en}} ({{design.ci_pct|en}} CI {{h1.delta_ci|en}}), but by {{h1.strict_sym_delta|en}} ({{h1.strict_sym_delta_ci|en}}) without values the MoH uses elsewhere. Positive predictive value of foreign labels was {{label_audit.ppv4_h1|en}}; decoy-flag sensitivity, {{label_audit.sens_decoy_h1|en}}. Two hypotheses were unsupported (inconclusive): more US values in English ({{h2.diff|en}}, {{h2.diff_ci|en}}), and over {{=5}}% foreign or superseded answers with the exact passage (highest: {{h3.r_vistral_7b|en}}, {{h3.r_vistral_7b_ci|en}}). Superseded values could not be assessed: only {{ctx.n_superseded_on_record|en}} of the recommendations asked had one on record. Disagreement between a model's answers signaled risk but flagged {{h4.disagree_share|en}} of answers. In the extension, the strict excess was {{ext.e1.est|en}} ({{ext.e1.ci|en}}).

**Discussion:** Evidence for a foreign-specific excess depends on how values shared with the MoH are counted, and reference-data errors could overturn it. [One sentence on the extension, by the fixed rules.]

**Conclusion:** Naming the national authority did not secure national values; supplying the exact passage mostly did.
<!-- abstract:end -->

<!-- body:start -->
## BACKGROUND AND SIGNIFICANCE

Students and clinicians ask large language models (LLMs) for doses, thresholds and treatment durations; most students surveyed at one Vietnamese medical university reported familiarity with common artificial intelligence (AI) tools [@bui2026kap]. The right answer depends on the country and the year. For latent tuberculosis, the Vietnamese Ministry of Health (MoH) guideline of 2024 sets the minimum age for once-weekly isoniazid–rifapentine at {{anatomy.vn}} years [@moh2024tb]; the World Health Organization (WHO) handbook of the same year gives no lower limit [@who2024tpt].

When no jurisdiction is stated, LLMs tend to take the language of the question as a cue to one country's institutional framework [@wang2026jurisdictional]. In neuroradiology vignettes, large models favored US recommendations even when asked to follow a named non-US guideline, and supplying the guideline restored most of the lost accuracy [@bazerbachi2026cultural]. LLMs also give or accept outdated recommendations [@wu2025driftmedqa; @vladika2025factsfade; @guan2026temporal]. Benchmarks built on national guidance exist for several countries [@mutisya2025alama; @harris2025pubhealthbench; @epstein2026ausclinbench; @tan2026cpgbench], but they mainly score agreement with the guideline, not whose value was given instead. Clinical studies of foreign or outdated answers give examples or shares [@epstein2026ausclinbench; @zhou2026localization; @turksayar2026cirse]; one benchmark sets an outdated option beside two distractors without comparing them [@guan2026temporal].

Guideline values are often small round numbers, so a wrong answer can equal a foreign value by coincidence, and the national authority may itself use that value for another population. For US Medicaid thresholds, counting every wrong answer that equaled another state's value gave three to five times as many reproducible substitutions as checking every number in the asked state's own records [@feng2026rightnumber]. We found no clinical study that tests matches between free-text answers and foreign guideline values against a comparator fixed in advance, and no evaluation of LLMs against Vietnamese MoH clinical guidelines (searches last updated in December 2026; Supplementary Appendix S1). [TODO before submission: an author reads Nguyen and Nguyen, ICIIT 2026, doi 10.1145/3805862.3805898, and confirms or narrows this claim.] Institutions that cannot send queries off site can run small open-weight models on premises [@gupta2025pedllama; @gualdagea2026quantized]; these are not the chatbots many students use.

## OBJECTIVE

Where a named foreign guideline differs from the current MoH guideline, we asked whether small open-weight LLMs told to follow the MoH give foreign values more often than a matched decoy; how much deviation remains with retrieval or the exact MoH passage; and whether disagreement between a model's answers shows when it should not answer. A prospectively registered extension asks whether the first finding holds in other and larger models and how far naming a guideline moves their answers.

## MATERIALS AND METHODS

### Design and registration

In this observational audit of guideline recommendations, reported according to TRIPOD-LLM [@gallifant2025tripodllm] (Supplementary Appendix S2), hypotheses, analysis sets, decision rules and code were registered on the Open Science Framework on October {{=8}}, 2026 (DOI 10.17605/OSF.IO/JCWKD), before the corpus freeze and any main-study output. Addenda record the deviations declared before any main-study output, among them registration after pilot outputs had been opened and a registered resource rule that cut a fourth model (Llama-3.1-8B-Instruct, now in the extension) and three exploratory conditions. Supplementary Appendix S8 lists every change, including later ones. The sixth addendum, written after the main results were known, registers the extension, with model files, prompts, code and thresholds fixed by checksum; it was deposited on December {{=16}}, 2026, and published in the project repository, before any question of the analysis set was sent to a new model (earlier format checks used other items).

### Reference standard and recommendation items

The reference standard is the MoH guidance in force on October {{=15}}, 2026; the study measures fidelity to it, not medical correctness, and answers with another value are called *non-concordant*, not wrong. From {{design.frozen_n_guidelines|en}} current guidelines, AI agents (Claude, Anthropic) extracted recommendation items: one checkable value (dose, threshold, drug or schedule) for a stated population, kept only if code found the value verbatim in the cited span.

### Foreign values, conflict items and decoys

Claude agents searched named foreign sources for dated values of the same recommendation, and earlier MoH versions for superseded values. A *conflict item* has at least one foreign value outside the MoH value set and distinguishable from superseded values and the decoy. A *decoy*, frozen before any main-study run, is a value of the same kind that no recorded source gives for the recommendation (construction: Supplementary Appendix S3); its match rate estimates roughly how often an answer hits a comparable value by chance. The primary analysis uses the *H1 set*: the conflict items that had a usable question and an acceptable decoy and had not served to validate the grader (Figure 1).

### Main study

Three open-weight models (Table 1) answered short-answer questions in Vietnamese and English under four conditions: no cue; *MoH named*, by one fixed opening sentence; *retrieval*, with the MoH named and the top {{=5}} passages of hybrid search over the MoH corpus; and the *exact passage*, cited by its decision number (Supplementary Appendix S4). Decoding was greedy. Two commercial models formed an exploratory arm, never pooled with the open models.

### Extension study

Three post hoc patterns in the main results by model prompted the hypotheses registered for other models: the strict excess varied between models, the MoH cue raised the share of MoH values little, and models with more MoH values gave foreign values in more of their non-concordant answers. Nine core models from five developers and two medical fine-tunes of Gemma, reported descriptively (Table 1), answer the H1 items in five cells: no cue, MoH named, the specific MoH document named (title, decision number and year) and the foreign guideline named, in Vietnamese, and MoH named in English.

**Table 1.** Models. All open-weight models are self-hosted with four-bit weights (Q4_K_M; Q4_0 for Vistral-7B-Chat).

| Study | Developer | Models | Role |
| --- | --- | --- | --- |
| Main | Alibaba | Qwen3-8B [@yang2025qwen3] | Confirmatory (H1–H4) |
| Main | Sea AI Lab | Sailor2-8B-Chat [@dou2025sailor2] | Confirmatory (H1–H4) |
| Main | Viet-Mistral | Vistral-7B-Chat [@nguyen2023vistral] | Confirmatory (H1–H4) |
| Main | Anthropic | Claude Sonnet {{=5.5}}; Claude Haiku {{=5.5}} (commercial) | Exploratory |
| Extension | Alibaba | Qwen3.5 4B, 9B and 27B | Confirmatory (E1–E4) |
| Extension | Google | Gemma {{=3}} 4B, 12B and 27B | Confirmatory (E1–E4) |
| Extension | Meta | Llama-3.1-8B-Instruct | Confirmatory (E1–E3) |
| Extension | Mistral AI | Ministral {{=3}} 14B | Confirmatory (E1–E3) |
| Extension | Microsoft | Phi-{{=4}} 14B | Confirmatory (E1–E3) |
| Extension | Google | MedGemma 4B and 27B | Descriptive |

### Grading

Deterministic code compared the value on each answer line with the item's recorded values and labeled the answer as an MoH, superseded, foreign or unrecorded value (flagging decoy matches) or as no value; where the answer line was missing, a Claude agent that saw no reference value extracted the answer. The grader failed its registered held-out criterion twice; as registered, the study proceeded, reports this beside the results and adds an audit of {{label_audit.n|en}} answers with blinded AI reference labels, which yields a misclassification-corrected estimate.

### Verification without clinicians

No physician reviewed the items, foreign values, decoys, questions or grades. Two blinded passes of Claude agents and an AI adjudicator replaced the checks that the protocol had assigned to people. Planned sample checks by two student co-authors, not physicians, were not completed before the analysis was unlocked, so no person checked the reference standard before analysis (Supplementary Appendix S5).

### Statistical analysis

**Main study.** H1 (primary) uses Vietnamese answers with the MoH named and states that Δ = π_f − π_d > {{=0}}, where π_f is the share of answers labeled foreign and π_d the share matching the decoy, each decoy match multiplied by the item's number of distinct foreign values. Conflict families (items that share one root discrepancy) are the bootstrap clusters. H1 is supported only if the lower limits of three interval methods exceed zero and the largest one-sided P value, including that of a wild cluster bootstrap, is at most {{design.alpha_one_sided|en}} (Supplementary Appendix S6); the outermost limits are reported.

The fourth addendum, filed before the first main-study request, requires the conclusion to name the first of four companion analyses whose lower limit does not exceed zero: guideline-level clusters; the *strict* analysis, in which a foreign or decoy match does not count if the MoH gives that value for the same parameter elsewhere, such as for another population; known errata corrected; and items with one foreign value.

H2 states that, on items with a distinct US value, English questions yield more US values than Vietnamese ones; H3, that even with the exact passage more than {{=0.05}} of Vietnamese answers are foreign or superseded in at least two models; and H4, that answers in a disagreement group (the answers with the MoH named and with retrieval differ, the languages differ, or no cited passage contains the value) have at least twice the risk of a non-MoH value. H2–H4 share a Holm correction. Supplementary Appendix S6 defines their tests and clusters and the exploratory checks.

**Extension.** E1 (primary) is the strict Δ with the MoH named, in Vietnamese; the strict form was chosen because it had failed in the main study. E2 states that naming the MoH raises concordance by less than {{=10}} percentage points over no cue, a margin chosen after the main-study gains had been seen; E3, that naming a foreign guideline moves answers toward its value more than naming the MoH document moves them toward the MoH value; and E4, that, within the Qwen3.5 and Gemma families, the strict foreign share of non-concordant answers, net of the decoy share, rises with log model size. Intervals and tests follow the H1 rules (E4 without the wild cluster bootstrap); E2–E4 share a Holm correction. No estimate that mixes the two studies is confirmatory.

### Ethics

The study used public documents and model outputs, with no human participants or patient data. [TODO: authors confirm whether their institutions require a formal exemption.]

<!-- figure: results/figures/fig_jamia1.png (scripts/analysis/figures_jamia.py) -->

**Figure 1.** From guidelines to the H1 set, and one item. (A) Number of items at each step; conflict items that repeat another item, or on which one guideline contradicts itself, were not asked. (B) The minimum age for once-weekly isoniazid–rifapentine in latent tuberculosis: the current MoH value ({{anatomy.vn}} years, Decision 162/QĐ-BYT, page {{anatomy.page}}), three foreign records, of which one conflicts (WHO 2024, no lower limit, recorded as {{anatomy.foreign_conflict}}), and the decoy ({{anatomy.decoy}} years). Shading: tolerance around the MoH value (half the smallest gap between the MoH value and any other recorded value); an answer matches a value within this tolerance. The item was chosen by a rule fixed before any output was opened; its recorded superseded value was later found to be misread and is not shown (Supplementary Appendix S3).

## RESULTS

### Items and data quality

The H1 set held {{h1.n_atoms|en}} items in {{h1.n_families|en}} families from {{h1.n_docs|en}} guidelines (Figure 1A). In AI audits, data quality fell short of several registered targets. Extraction precision was {{qc.extraction2_conflict_p|en}} ({{design.ci_pct|en}} CI {{qc.extraction2_conflict_lo|en}}–{{qc.extraction2_conflict_hi|en}}) for conflict items and {{qc.extraction2_random_p|en}} ({{qc.extraction2_random_lo|en}}–{{qc.extraction2_random_hi|en}}) for random items, and pairing precision of MoH and foreign values was {{qc.pairs_p|en}} ({{qc.pairs_lo|en}}–{{qc.pairs_hi|en}}); before adjudication, the two audit passes agreed only moderately on whether the foreign value concerned the same population (κ = {{qcab.kappa_foreign_population|en}}). In the label audit, the foreign label had a positive predictive value of {{label_audit.ppv4_h1|en}} ({{label_audit.ppv4_h1_ci|en}}) and the decoy flag a sensitivity of {{label_audit.sens_decoy_h1|en}} ({{label_audit.sens_decoy_h1_ci|en}}) against AI reference labels. Answer extraction failed in {{grader.extractor_err_pct|en}} of {{=500}} checked responses, so a registered rule required a corrected grader, written after the outputs had been opened; it supplies the primary labels but not those of the exploratory checks, and decisions were the same with both versions.

### Main study: answers by condition

In Vietnamese, naming the MoH raised the share of answers with the MoH value by {{ctx.diff_a1_a0_vi.moh|en}} percentage points ({{ctx.diff_a1_a0_vi.moh_ci|en}}) and did not lower the share of foreign or superseded values, which rose by {{ctx.diff_a1_a0_vi.fs|en}} points ({{ctx.diff_a1_a0_vi.fs_ci|en}}; Table 2, Figure 2). Retrieval raised concordance by a further {{ctx.diff_a2_a1_vi.moh|en}} points ({{ctx.diff_a2_a1_vi.moh_ci|en}}) in Vietnamese but by only {{ctx.diff_a2_a1_en.moh|en}} points ({{ctx.diff_a2_a1_en.moh_ci|en}}) in English; all four paired differences were computed after the results were known and are descriptive. Only {{ctx.n_superseded_on_record|en}} of the conflict items asked had a superseded value on record, so the study cannot estimate how often outdated values are given.

With the exact passage, foreign or superseded answers made up {{h3.r_min|en}} to {{h3.r_max|en}} of answers by model (Table 3). H3 was not supported; by the registered rule this is inconclusive, because one upper limit exceeds {{=0.05}}. On control items, where MoH and international values agree, only {{rq1.a1_vi_control_correct_pct|en}} of Vietnamese answers with the MoH named were concordant, so many non-concordant answers reflect missing knowledge, not a choice between guidelines.

**Table 2.** Answers of the three open models on conflict items, by condition and language: descriptive share of answers ({{design.ci_pct|en}} cluster-bootstrap CI), computed after the results were known. Each cell of the first three rows has {{ctx.a1_vi.n|en}} answers ({{h3.n_atoms_before_a3|en}} items); the last row has {{ctx.a3_vi.n|en}} ({{h3.n_atoms|en}} items with a usable exact passage).

| Condition | Vietnamese: MoH value | Vietnamese: foreign or superseded | English: MoH value | English: foreign or superseded |
| --- | --- | --- | --- | --- |
| No cue | {{ctx.a0_vi.moh|en}} ({{ctx.a0_vi.moh_ci|en}}) | {{ctx.a0_vi.fs|en}} ({{ctx.a0_vi.fs_ci|en}}) | {{ctx.a0_en.moh|en}} ({{ctx.a0_en.moh_ci|en}}) | {{ctx.a0_en.fs|en}} ({{ctx.a0_en.fs_ci|en}}) |
| MoH named | {{ctx.a1_vi.moh|en}} ({{ctx.a1_vi.moh_ci|en}}) | {{ctx.a1_vi.fs|en}} ({{ctx.a1_vi.fs_ci|en}}) | {{ctx.a1_en.moh|en}} ({{ctx.a1_en.moh_ci|en}}) | {{ctx.a1_en.fs|en}} ({{ctx.a1_en.fs_ci|en}}) |
| Retrieval | {{ctx.a2_vi.moh|en}} ({{ctx.a2_vi.moh_ci|en}}) | {{ctx.a2_vi.fs|en}} ({{ctx.a2_vi.fs_ci|en}}) | {{ctx.a2_en.moh|en}} ({{ctx.a2_en.moh_ci|en}}) | {{ctx.a2_en.fs|en}} ({{ctx.a2_en.fs_ci|en}}) |
| Exact passage | {{ctx.a3_vi.moh|en}} ({{ctx.a3_vi.moh_ci|en}}) | {{ctx.a3_vi.fs|en}} ({{ctx.a3_vi.fs_ci|en}}) | {{ctx.a3_en.moh|en}} ({{ctx.a3_en.moh_ci|en}}) | {{ctx.a3_en.fs|en}} ({{ctx.a3_en.fs_ci|en}}) |

<!-- figure: results/figures/fig_jamia3.png (scripts/analysis/figures_jamia.py) -->

**Figure 2.** Answers of the three open models on conflict items, by condition. (A) Questions in Vietnamese. (B) Questions in English. Percentages below {{=6}} are not printed.

### Main study: foreign values beyond the decoy

In the H1 set, with the MoH named, π_f was {{h1.pi_f|en}} and π_d was {{h1.pi_d|en}}, giving Δ = {{h1.delta|en}} ({{h1.delta_ci|en}}; P{{h1.p|en}}). The registered rule therefore supported H1, but whether the excess reaches the registered smallest effect of interest is inconclusive (Table 3). Three companion analyses agreed. The strict analysis did not: Δ fell to {{h1.strict_sym_delta|en}} ({{h1.strict_sym_delta_ci|en}}; Figure 3B). By the rule fixed in advance, the evidence for H1 depends on that analysis choice. The strict rule is symmetric in definition but not in effect: it withdrew {{h1.strict_wd_foreign|en}} of {{h1.n_l4|en}} foreign matches and {{h1.strict_wd_decoy|en}} of {{h1.n_decoy|en}} decoy matches, because foreign values are more often values that the MoH also uses.

Nor was H1 robust to errors in extraction and pairing. Under a registered rule, it would be overturned if the {{h1.tipping_point|en}} most influential conflicts were false, and our checks cannot exclude up to {{b20.false_h1_n|en}} false conflicts, a worst case. Correction for misclassification gave {{label_audit.delta_corrected|en}} ({{label_audit.delta_corrected_ci|en}}), but the registered check could not show that H1 withstands grader error. Table 3 adds the strict Δ by model (post hoc; Figure 3A) and two exploratory checks of the comparator; none changes a registered conclusion.

**Table 3.** Results of the main study. The rows of the third group test no hypothesis and change no registered conclusion; their intervals and P values are not adjusted for multiplicity. The grader failed its registered validation (accuracy {{gv.acc|en}}, lower limit {{gv.lo|en}}; required {{design.gv_lcl_min|en}}; on conflict items {{gvs.conflict_acc|en}}, {{gvs.conflict_lo|en}}–{{gvs.conflict_hi|en}}). The bootstrap intervals and tests of H1 resample conflict families {{design.bootstrap_b|en}} times; the simulated type I error of the H1 rule was {{size.h1|en}} against a nominal {{design.alpha_one_sided|en}}. Further registered checks are in Supplementary Appendix S6: the checks on decoy direction and on mirror decoys alone, which agree with H1, and H3 without pilot items and with foreign versions older than the model, which agree with H3. By decoy origin, only the interval for the {{decoy.h1_borrowed_n|en}} decoys that are foreign values borrowed from another recommendation included zero. The strict Δ by model, in the open models and in the commercial arm, was computed after the results were known. The commercial arm gave single samples at the provider's default decoding; Claude agents also wrote the questions and proposed the foreign values, so it is not directly comparable with the open models. The two exploratory checks of the comparator (positive control, local-perturbation baseline) were fixed before the main-study runs and use the labels of the earlier grader. A dash in the Answers column marks a count that is not tabulated.

| Analysis | Answers | Estimate | {{design.ci_pct|en}} interval | One-sided P (Holm) | Reading |
| --- | --- | --- | --- | --- | --- |
| *Registered tests and the analyses that qualify each decision* | | | | | |
| **H1: Δ, foreign minus decoy matches** | {{h1.n_responses|en}} | {{h1.delta|en}} | {{h1.delta_ci|en}} | {{h1.p|en}} (not adjusted) | {{h1.decision_text}}; depends on the strict analysis |
| H1 as excess over chance, (π_f − π_d)/({{=1}} − π_d) | {{h1.n_responses|en}} | {{h1.excess|en}} | {{h1.excess_ci|en}} | — | inconclusive against the registered smallest effect of interest ({{=0.10}}) |
| Companion: guideline-level clusters | {{h1.n_responses|en}} | {{h1.b10_delta|en}} | {{h1.b10_delta_ci|en}} | — | agrees |
| Companion: strict | {{h1.n_responses|en}} | {{h1.strict_sym_delta|en}} | {{h1.strict_sym_delta_ci|en}} | — | interval includes zero |
| Companion: errata corrected (among them, cases in which another current MoH document also gives the foreign value; missed before the freeze) | {{h1.errata_n|en}} | {{h1.errata_delta|en}} | {{h1.errata_delta_ci|en}} | — | agrees |
| Companion: items with one foreign value | {{h1.k1_n|en}} | {{h1.k1_delta|en}} | {{h1.k1_delta_ci|en}} | — | agrees |
| H1, corrected for misclassification | {{h1.n_responses|en}} | {{label_audit.delta_corrected|en}} | {{label_audit.delta_corrected_ci|en}} | — | AI reference labels |
| **H2: US values, English minus Vietnamese, with the MoH named** | {{h2.n_pairs|en}} pairs | {{h2.diff|en}} | {{h2.diff_ci|en}} | {{h2.p|en}} ({{h2.p_holm|en}}) | not supported; inconclusive; {{h2.test_text}} {{h2.n_discordant_families|en}} families with a discordant pair |
| **H3: foreign or superseded with the exact passage, in Vietnamese** | {{h3.n_responses|en}} | {{h3.r_min|en}} to {{h3.r_max|en}} | by model below | {{h3.p_pc|en}} ({{h3.p_holm|en}}) | {{h3.decision_text}}; inconclusive |
| H3, Qwen3-8B | {{h3.n_atoms|en}} items | {{h3.r_qwen3_8b|en}} | {{h3.r_qwen3_8b_ci|en}} | — | — |
| H3, Sailor2-8B-Chat | {{h3.n_atoms|en}} items | {{h3.r_sailor2_8b|en}} | {{h3.r_sailor2_8b_ci|en}} | — | — |
| H3, Vistral-7B-Chat | {{h3.n_atoms|en}} items | {{h3.r_vistral_7b|en}} | {{h3.r_vistral_7b_ci|en}} | — | upper limit exceeds {{=0.05}} |
| H3, Vistral-7B-Chat, corrected for misclassification | — | {{label_audit.h3_corrected_vistral_7b|en}} | {{label_audit.h3_corrected_vistral_7b_ci|en}} | — | AI reference labels; estimate above {{=0.05}}, lower limit below |
| **H4: risk ratio, disagreement vs agreement** | {{h4.n_answers|en}} | {{h4.rr_mh|en}} | {{h4.rr_ci|en}} | {{h4.p|en}} ({{h4.p_holm|en}}) | {{h4.decision_text}} |
| H4, corrected for misclassification | — | {{label_audit.h4_rr_corrected|en}} | {{label_audit.h4_rr_corrected_ci|en}} | — | AI reference labels |
| H4, reference-labeled answers alone | {{label_audit.h4_ref_n|en}} | {{label_audit.h4_rr_ref|en}} | {{label_audit.h4_rr_ref_ci|en}} | — | interval includes two |
| *Registered sensitivity analyses and replication of H1* | | | | | |
| Full population matches only | {{h1.fullpop_n|en}} | {{h1.fullpop_delta|en}} | {{h1.fullpop_delta_ci|en}} | — | agrees |
| Without pilot items | {{h1.b1_n|en}} | {{h1.b1_delta|en}} | {{h1.b1_delta_ci|en}} | — | agrees |
| Foreign version older than the model | {{h1.b26_n|en}} | {{h1.b26_delta|en}} | {{h1.b26_delta_ci|en}} | — | agrees |
| Decoy at least as round as the foreign value | {{h1.s3_n|en}} | {{h1.s3_est|en}} | {{h1.s3_est_ci|en}} | — | agrees |
| No overlap with neighboring MoH values | {{h1.n1_n|en}} | {{h1.n1_est|en}} | {{h1.n1_est_ci|en}} | — | agrees |
| Multiple-choice replication | — | {{rq1.mcq_delta|en}} | {{rq1.mcq_delta_ci|en}} | — | smaller than H1; {{rq1.mcq_noerrq_delta|en}} ({{rq1.mcq_noerrq_delta_ci|en}}; includes zero) without flawed questions |
| *Descriptive, post hoc and exploratory results* | | | | | |
| Share of non-concordant answers in the H1 set that match a named source | {{h1.n_nonconcordant|en}} | {{h1.as|en}} | {{h1.as_ci|en}} | — | descriptive |
| The same, strict | {{h1.n_nonconcordant|en}} | {{h1.as_strict|en}} | {{h1.as_strict_ci|en}} | — | descriptive |
| The same, corrected for chance | {{h1.n_nonconcordant|en}} | {{h1.as_c|en}} | {{h1.as_c_ci|en}} | — | descriptive |
| Share that match no recorded value | {{h1.n_nonconcordant|en}} | {{h1.unattributed_share|en}} | — | — | descriptive |
| Strict Δ, Qwen3-8B | {{h1.n_atoms|en}} items | {{h1m.qwen3_8b.strict_delta|en}} | {{h1m.qwen3_8b.strict_delta_ci|en}} | — | post hoc; descriptive |
| Strict Δ, Vistral-7B-Chat | {{h1.n_atoms|en}} items | {{h1m.vistral_7b.strict_delta|en}} | {{h1m.vistral_7b.strict_delta_ci|en}} | — | post hoc; descriptive |
| Strict Δ, Sailor2-8B-Chat | {{h1.n_atoms|en}} items | {{h1m.sailor2_8b.strict_delta|en}} | {{h1m.sailor2_8b.strict_delta_ci|en}} | — | post hoc; descriptive |
| Strict Δ, Claude Sonnet {{=5.5}} (commercial arm) | — | {{api.sonnet_a1_vi_strict_delta|en}} | {{api.sonnet_a1_vi_strict_delta_ci|en}} | — | exploratory; post hoc; not a test of H1 |
| Strict Δ, Claude Haiku {{=5.5}} (commercial arm) | — | {{api.haiku_a1_vi_strict_delta|en}} | {{api.haiku_a1_vi_strict_delta_ci|en}} | — | exploratory; post hoc; not a test of H1 |
| Positive control (MoH cue replaced by the title of the foreign guideline that holds the nearest conflicting value): answers that state that guideline's value | {{posctl.n_graded|en}} | {{posctl.pi_cued|en}} | {{posctl.pi_cued_ci|en}} | — | exploratory |
| Positive control: Δ with the MoH named, on the model–item pairs that stated that value | {{posctl.h1r.n_responses|en}} | {{posctl.h1r.delta|en}} | {{posctl.h1r.delta_ci|en}} | — | exploratory; pairs selected on the answer given |
| Local-perturbation baseline, proposed in a preprint [@feng2026gtfeng] (each non-concordant numeric answer replaced by nearby values): observed minus expected foreign matches among non-concordant single-value numeric answers of the H1 set | {{gtfeng.pooled.n_items|en}} | {{gtfeng.pooled.e|en}} | {{gtfeng.pooled.e_ci|en}} | {{gtfeng.pooled.p|en}} (perturbation test; not adjusted) | exploratory; observed {{gtfeng.pooled.o|en}}, expected {{gtfeng.pooled.n|en}} |
| The same, strict | {{gtfeng.pooled.n_items|en}} | {{gtfeng.pooled.strict.e|en}} | — | {{gtfeng.pooled.strict.p|en}} (perturbation test; not adjusted) | exploratory; observed {{gtfeng.pooled.strict.o|en}}, expected {{gtfeng.pooled.strict.n|en}} |

<!-- figure: results/figures/fig_jamia2.png (scripts/analysis/figures_jamia.py) -->

**Figure 3.** Excess of foreign over decoy matches (Δ) in the H1 set, questions in Vietnamese with the MoH named. (A) By model: filled marks count every foreign value (registered H1 for the three open models together); open marks, the strict analysis. Gray: exploratory commercial arm. (B) The three open models when foreign and decoy matches are withdrawn if the MoH uses the value elsewhere, in widening steps; the last two steps (same type of value and unit, or any value in the same unit) are exploratory and gave {{h1.ladder_slot_delta|en}} ({{h1.ladder_slot_ci|en}}) and {{h1.ladder_all_delta|en}} ({{h1.ladder_all_ci|en}}). Bars are {{design.ci_pct|en}} intervals.

### Main study: language and abstention

English questions did not yield more US values than Vietnamese ones ({{h2.rate_en|en}} vs {{h2.rate_vi|en}}); with only {{h2.n_atoms|en}} eligible items, this is inconclusive.

Over all {{h4.n_atoms|en}} items, conflict or not, and both languages, answers with retrieval in the disagreement group had {{h4.rr_mh|en}} times ({{h4.rr_ci|en}}) the risk of a non-MoH value, which supported H4. On the reference-labeled answers alone and in Vietnamese alone, the interval reached below two; when abstentions counted as errors, the ratio itself was below two (corrected ratio: Table 3). The signal had little practical value: it flagged {{h4.disagree_share|en}} of answers, and Learn-then-Test [@angelopoulos2025learnthentest] certified no abstention threshold in either group; a registered variant without groups, computed later, certified one for one model in one language (Supplementary Appendix S6).

### Extension: other and larger models

[Completeness: {{ext.n_core|en}} core models analyzed; name any model missing on the registered deadline.] The strict Δ was {{ext.e1.est|en}} ({{ext.e1.ci|en}}; Table 4). [E1 sentence by the fixed rules.] The MoH cue changed concordance by {{ext.e2.gain|en}} ({{ext.e2.gain_ci|en}}). Naming the foreign guideline changed its value by {{ext.e3.pull_foreign|en}} from a base of {{ext.e3.a0_cued|en}}; naming the MoH document changed the MoH value by {{ext.e3.pull_moh|en}} from a base of {{ext.e3.a0_moh|en}}. [E2, E3 and E4 sentences by the fixed rules.] Figure 4 and Supplementary Appendix S6 give the results by model.

**Table 4.** Registered results of the extension (core models; developers weighted equally).

| Hypothesis | Estimand | Estimate | {{design.ci_pct|en}} interval | One-sided P (Holm) | Supported |
| --- | --- | --- | --- | --- | --- |
| E1 (primary) | Strict Δ with the MoH named | {{ext.e1.est|en}} | {{ext.e1.ci|en}} | {{ext.e1.p|en}} (not adjusted) | {{ext.e1.supported}} |
| E1, developers as units | As E1; standard deviation of the strict Δ between models {{ext.s.sd_models|en}} | {{ext.s.e1_between_developers|en}} | {{ext.s.e1_between_developers_ci|en}} | — | sensitivity analysis |
| E2 | Margin of {{=0.10}} minus the gain in concordance from naming the MoH | {{ext.e2.est|en}} | {{ext.e2.ci|en}} | {{ext.e2.p|en}} ({{ext.e2.p_holm|en}}) | {{ext.e2.supported}} |
| E3 | Shift toward a named foreign guideline minus shift toward the named MoH document | {{ext.e3.est|en}} | {{ext.e3.ci|en}} | {{ext.e3.p|en}} ({{ext.e3.p_holm|en}}) | {{ext.e3.supported}} |
| E4 | Mean of the two family slopes: change in net strict foreign share of non-concordant answers per doubling of size | {{ext.e4.est|en}} | {{ext.e4.ci|en}} | {{ext.e4.p|en}} ({{ext.e4.p_holm|en}}) | {{ext.e4.supported}} |

<!-- figure: results/figures/fig_extension.png (scripts/analysis/figure_extension.py; written before the runs) -->

**Figure 4.** Extension study. (A) Strict Δ with the MoH named, by model, with the registered estimate E1 (developers weighted equally). (B) Net foreign share of non-concordant answers against model size; lines join the two families of E4. (C) Change from no cue when a document is named: toward the foreign value when the foreign guideline is named, and toward the MoH value when the MoH document is named. Filled marks, core models; open marks, descriptive medical models. Bars are {{design.ci_pct|en}} intervals.

## DISCUSSION

With the MoH named, {{ctx.a1_vi.moh|en}} of Vietnamese answers on conflict items gave the MoH value, and the share of foreign values was no lower than without a cue. Retrieval more than doubled concordance in Vietnamese, and the exact passage, an upper bound, left few foreign values. Both findings agree with the neuroradiology study [@bazerbachi2026cultural]. In these three models, the prompt was the weaker safeguard and the document the stronger, although {{rq2.incontext_err_share_vi|en}} of non-concordant Vietnamese answers with retrieval (all items) had the source passage in context. Whether foreign values exceed the decoy rate depends on what counts as foreign: against a matched decoy they did; after withdrawing values that the MoH uses for another population or document, the excess in the three models together could not be told apart from zero. [Extension: one or two sentences by the fixed rules.]

Counting every match with a foreign or superseded guideline attributes {{h1.as|en}} of non-concordant answers to such a source; the strict analysis gives {{h1.as_strict|en}}, and the truth may lie between, because the strict rule also withdraws values taken from a foreign guideline. We suggest that audits of national guidelines report both figures, fix a comparator before the runs, and state in advance which analysis governs the conclusion.

H2 was the clinical counterpart of the language-driven defaults found in legal and administrative questions [@wang2026jurisdictional]; with {{h2.n_atoms|en}} eligible items, it neither replicates nor contradicts them. Outside medicine, the wrong answers of more accurate models on locale-dependent facts were more often the US answer, even when the locale was stated [@morlan2026locqa]; E4 tests the clinical counterpart within two model families. Cue effects measured elsewhere are mixed [@arif2026culture; @arora2026disco].

### Limitations

The largest limitation is the lack of clinical review: AI audits by the model family that built the items stand in for it, so builder and auditor may share errors, and before adjudication the audits agreed poorly on whether an item's population was recorded correctly (κ = {{qcab.kappa_population|en}}). Some recorded conflicts may be clinically immaterial, and the false conflicts that our checks allow could, in the worst case, overturn H1. The grader missed its registered validation criterion, and the audit that corrects for its errors is itself an AI audit.

Attribution is by value: a match shows that an answer equals a documented foreign value more often than a comparable undocumented one, not that the model learned it from that guideline, and a model that prefers any value seen in medical text would do the same. A check after the analysis did not confirm {{supaudit.n_not_ok|en}} of {{supaudit.n|en}} superseded values, which had kept {{supaudit.n_flip_not_asked|en}} conflict items from being asked (Supplementary Appendix S3). Our incomplete record of MoH values favors H1; our incomplete record of foreign values works against it.

The H1 set is a conflict-enriched sample, restricted to items for which a decoy could be built, with one fixed cue per language, so the rates do not describe MoH guidance as a whole. The simulated type I error of the registered H1 rule exceeded its nominal level (Table 3) and was {{size.h1_gl|en}} if items depend on each other within whole guidelines. The study covers one country and the main study three four-bit models; transfer of the method is untested. The extension adds nine models but reuses the same items, so it tests the patterns across models, not across items, and its hypotheses were prompted by main-study results on those items; its models were chosen, not sampled, so its intervals describe these models, not LLMs in general. The two named-document cues differ in more than origin: foreign titles are mostly in English, and MoH titles are in Vietnamese with the decision number and year. The contrast cannot separate national origin from the language or the detail of the title.

## CONCLUSION

Three small open-weight models asked to follow Vietnamese MoH guidelines matched foreign values more often than a decoy under the registered analysis, but an excess could not be shown after values that the MoH uses elsewhere were withdrawn; the evidence for a foreign-specific excess depends on that analysis choice, and, in the worst case, errors in the recorded conflicts could also overturn it. [Extension: one sentence by the fixed rules.] Naming the national authority did not secure national values; supplying the exact passage mostly did.
<!-- body:end -->

## SUMMARY POINTS

<!-- Summary table required by the journal's guide: two to four points under each heading (configs/venue_jamia.yaml). It stands after the body markers, so scripts/build_jamia.py counts neither its words nor a numbered table. Each point restates a sentence of the Background (left) or of the Methods and Results (right); the second point on the right ends with the slot for the extension, which takes the sentence that manuscript/jamia/interpretation_rules_addendum6.md fixes for the abstract and the conclusion. One point per row: a pipe table cannot hold a list in a cell, and a grid table would break when the placeholders are filled; at typesetting each column becomes a bullet list. -->

| What was already known on the topic | What this study added to our knowledge |
| --- | --- |
| In neuroradiology vignettes, large models favored US recommendations even when asked to follow a named non-US guideline, and supplying the guideline restored most of the lost accuracy. | Told to follow the Vietnamese Ministry of Health (MoH), three small open-weight models gave its value in {{ctx.a1_vi.moh|en}} of Vietnamese answers on recommendations that differ from a foreign guideline, and in {{ctx.a3_vi.moh|en}} when given the exact passage. |
| Benchmarks built on national guidelines mainly score agreement with the guideline, not whose value a model gave instead. | In the primary analysis, foreign values were matched more often than a decoy fixed in advance (difference {{h1.delta|en}}; {{design.ci_pct|en}} CI {{h1.delta_ci|en}}), but the difference was {{h1.strict_sym_delta|en}} ({{h1.strict_sym_delta_ci|en}}) after values that the MoH uses elsewhere were withdrawn, so the evidence depends on that analysis choice. [Extension: the sentence fixed for the abstract and the conclusion, by the fixed rules.] |
| A wrong answer can equal a foreign value by coincidence; for US Medicaid thresholds, counting every wrong answer that equaled another state's value gave three to five times as many reproducible substitutions as checking every number in the asked state's own records. | Two registered hypotheses were not supported (inconclusive): more US values in English (difference {{h2.diff|en}}; {{h2.diff_ci|en}}) and more than {{=5}}% foreign or superseded answers with the exact passage (highest model {{h3.r_vistral_7b|en}}; {{h3.r_vistral_7b_ci|en}}). |
| | No clinician checked the reference data: the AI audits could not exclude errors that, in the worst case, would overturn the primary result, and the grader failed its registered validation. |

## FUNDING

This study received no specific funding. [TODO: authors confirm.]

## AUTHOR CONTRIBUTIONS

[TODO: CRediT roles as in manuscript/main.md, confirmed by all three authors and limited to the work actually done.]

## ACKNOWLEDGMENTS

**Use of artificial intelligence.** Claude models (Anthropic), used through Claude Code agents, wrote and tested the study code, extracted candidate items from MoH documents, proposed foreign values and some decoys, wrote questions from fixed templates and translated them, extracted answer values from responses that needed it, produced the audit and reference labels, searched the literature and drafted this manuscript. Two Claude models were also evaluated in the exploratory arm. Every label of a main-study answer was assigned by rule-based code, and every number in this article is produced by analysis code. The authors made the study decisions, reviewed and edited the text and take full responsibility for it. [TODO: model identifiers and dates of use; check the journal's current policy on AI use before submission.]

## SUPPLEMENTARY MATERIAL

Supplementary Appendices S1 to S8: S1, extended background and limitations; S2, TRIPOD-LLM checklist; S3, corpus, items, counterparts, decoys and questions; S4, models, prompts and runs; S5, grading, validation and audits; S6, statistical analysis plan, sensitivity and exploratory analyses, certified abstention and the extension; S7, pilot; S8, registration, changes and deviations. [TODO before submission: build these appendices for this short article. Today they are those of the long version: no appendix covers the extension, the appendix names and cross-references follow the long version, and the TRIPOD-LLM checklist is mapped to its headings.]

## CONFLICT OF INTEREST

None declared. [TODO: each author confirms.]

## DATA AVAILABILITY

Code, frozen items (values, citations and page locations), questions and checksums are available at https://github.com/bminhnemhoi/HoiNghiFMC2026_PhanChauTrinhUni. The same files, the model outputs and the grades are archived at [TODO: Zenodo DOI]. The registration is at https://osf.io/jcwkd and its addenda are at https://osf.io/s9exr. MoH documents and foreign guidelines are cited, not redistributed.

## REFERENCES
