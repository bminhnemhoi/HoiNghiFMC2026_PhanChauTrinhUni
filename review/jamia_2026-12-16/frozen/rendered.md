<!-- manuscript/jamia/main.md: short manuscript for JAMIA (Research and Applications), drafted 16 December 2026 from manuscript/main.md (the long version, kept as the source of the supplement). Limits in configs/venue_jamia.yaml, checked by scripts/build_jamia.py. Every result number is a registry placeholder. The keys ext.* do not exist until the confirmatory analysis of Addendum 6 has been run by code; the sentences that interpret them are chosen by manuscript/jamia/interpretation_rules_addendum6.md, written before any study question was sent to a new model. The title is fixed (registration §5.3; Addendum 4 §16). Not for submission while a bracketed TODO or an unfilled placeholder remains. -->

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

**Objective:** Language models may give foreign or outdated guideline values even when asked to follow national guidance. We measured how often this happens for Vietnamese Ministry of Health (MoH) guidelines and whether it exceeds chance.

**Materials and Methods:** In this preregistered audit, 242 recommendations on which a named foreign guideline differs from the MoH guideline each carried a decoy: a similarly distant value that no recorded source gives. Three open-weight models (7–8 billion parameters) answered with an MoH cue, retrieval or the exact passage. The primary hypothesis was that foreign matches exceed decoy matches. A registered extension tests {{ext.n_core|en}} other models (4–27 billion). Code and artificial intelligence, not clinicians, checked reference values and labels.

**Results:** Foreign matches exceeded decoy matches by 0.110 (95% CI 0.051–0.167), but by 0.030 (−0.022 – 0.079) without values the MoH uses elsewhere. Audited precision of foreign labels was 0.903; decoy sensitivity was 1.000. With the exact passage, foreign or superseded answers fell from 22.5% to 2.3%. English questions did not yield more US values (inconclusive). A label-free disagreement signal flagged 92.5% of answers, with 3.98 times the risk of a non-MoH value. In the extension, the strict excess was {{ext.e1.est|en}} ({{ext.e1.ci|en}}).

**Discussion:** Evidence for a foreign-specific excess in the three models depends on how values the MoH uses elsewhere are treated, and is not robust to plausible data errors. [One sentence on the extension, by the fixed rules.]

**Conclusion:** Naming the national authority did not secure national values; supplying the passage removed most foreign values.
<!-- abstract:end -->

<!-- body:start -->
## BACKGROUND AND SIGNIFICANCE

Students and clinicians ask large language models (LLMs) for doses, thresholds and treatment durations; in a survey of medical students in Vietnam, most reported familiarity with common artificial intelligence (AI) tools [@bui2026kap]. The right answer to such a question depends on the country and the year. In 2024, the Vietnamese Ministry of Health (MoH) set the minimum age for once-weekly isoniazid–rifapentine in latent tuberculosis at 2 years, where its 2020 guideline had required an age over 12 years [@moh2024tb; @moh2020tb]; the World Health Organization (WHO) handbook of 2024 gives no lower limit [@who2024tpt]. A model can state any of these values with the same confidence, and nothing in the answer tells a learner that the value belongs to another system or an earlier version.

This risk is documented. When no jurisdiction is stated, LLMs assume one country's institutional framework [@wang2026jurisdictional]. In neuroradiology vignettes, large models favored US recommendations even when asked to follow a named non-US guideline, and supplying the guideline restored most of the lost accuracy [@bazerbachi2026cultural]. LLMs also repeat outdated recommendations [@wu2025driftmedqa; @vladika2025factsfade; @guan2026temporal]. Outside medicine, the wrong answers of more accurate models were more often the US answer, even when the locale was stated [@morlan2026locqa]. National benchmarks exist for several countries [@mutisya2025alama; @harris2025pubhealthbench; @epstein2026ausclinbench; @tan2026cpgbench], but they report how often a model agrees with the guideline, not whose value it gave instead.

Establishing whose value it was requires care. Guideline values are often small round numbers, so a wrong answer can equal a foreign value by coincidence, and the national authority may itself use that value for another population. For US Medicaid thresholds, crediting every wrong answer that equaled another state's value gave three to five times more reproducible substitutions than checking the asked state's own records first [@feng2026rightnumber]; a later framework added a chance baseline computed by perturbing the answers [@feng2026gtfeng]. Clinical studies that describe answers following another country's rule or an older rule give examples or shares [@epstein2026ausclinbench; @zhou2026localization; @turksayar2026cirse]. We found none that tests such matches against a comparator fixed in advance, and no evaluation of LLMs against Vietnamese MoH guidance (searches last updated in December 2026).

We therefore audited LLMs at the level of single guideline values, with a decoy frozen before the runs as the chance comparator, and registered the hypotheses and the rules for wording their results.

## OBJECTIVE

On recommendations where a named foreign guideline differs from the current MoH guideline, we asked whether small open-weight LLMs told to follow the MoH give foreign values more often than a matched decoy; how much deviation remains with retrieval or with the exact MoH passage; and whether a label-free disagreement signal can support abstention. A prospectively registered extension asks whether the first finding holds in other and larger models, and how far naming a guideline moves their answers.

## MATERIALS AND METHODS

### Design and registration

The units of this observational audit are guideline recommendations. Hypotheses, analysis sets, decision rules and code were registered on the Open Science Framework on October 8, 2026 (DOI 10.17605/OSF.IO/JCWKD), before the corpus freeze and before any main-study output existed; a pilot had been run and opened before that date. Addenda record every later change. The fourth, filed before the first main-study request, fixed how the primary result must be worded if companion analyses disagree with it. The sixth, written after the main results were known, registers the extension; it was deposited on December 16, 2026, and published in the project repository, before any study question was sent to a new model. Reporting follows TRIPOD-LLM [@gallifant2025tripodllm] (Supplementary Appendix S2); deviations are listed in Supplementary Appendix S8.

### Reference standard and recommendation items

The reference standard is the MoH guidance in force on October 15, 2026, so the study measures fidelity to national guidance, not medical correctness. From 25 current guidelines, obtained only from official sites, AI agents (Claude, Anthropic) extracted recommendation items: one checkable value (dose, threshold, drug or schedule) for a stated population. Code kept an item only if the value appeared verbatim in the cited span. Where two current MoH documents differ for the same population, every current value counts as concordant.

### Foreign, superseded and decoy values

Each item was linked to dated values from named foreign systems (WHO, US, European, UK and other international bodies) and to values from the MoH documents that its source guideline replaced. A *conflict item* has at least one foreign value that lies outside the MoH value set, beyond a tolerance computed by code, and that can be told apart from every superseded value and from the decoy.

Each conflict item also carries one *decoy*: a value of the same kind and unit, about as far from the MoH value as the nearest conflicting foreign value, that no recorded source gives for this recommendation. If a model merely scatters around the MoH value, it should hit the decoy about as often as a foreign value. Decoys were frozen before any main-study run. Figure 1 shows the workflow and one item.

### Main study

Three open-weight models were run with four-bit weights: Qwen3-8B, Sailor2-8B-Chat and Vistral-7B-Chat [@yang2025qwen3; @dou2025sailor2; @nguyen2023vistral] (Table 1). Template-based short-answer questions in Vietnamese and English were posed under four conditions: no cue (A0); the cue "According to the current diagnosis and treatment guidelines of the Vietnamese Ministry of Health" (A1); the top 5 passages of hybrid retrieval over the MoH corpus (A2); and the exact MoH passage (A3). Decoding was greedy, with five extra samples at A2 for the abstention analysis. Two commercial models (Claude Sonnet 5.5 and Haiku 5.5) formed an exploratory arm that is never pooled with the open models. In an exploratory positive control, the MoH cue was replaced by the title of the foreign guideline that holds the nearest conflicting value.

### Extension study

After the main analysis, results by model suggested three patterns: the excess of foreign values differed between models, the MoH cue raised concordance little, and wrong answers of the more concordant models were more often foreign (Addendum 6). Because these patterns came from the data, we registered them as hypotheses for models outside the main study. Nine core models from five developers (Table 1) answer the H1 items in five cells: A0, A1, the named MoH document (title, decision number and year) and the named foreign guideline in Vietnamese, and A1 in English. Two medical fine-tunes of Gemma are descriptive. Model files, prompts, code and thresholds were fixed by checksum and the addendum was deposited before the first study question was sent; a format check on items outside the analysis set had set the output limit.

**Table 1.** Models. All open-weight models are self-hosted with four-bit weights (Q4_K_M; Q4_0 for Vistral-7B-Chat).

| Study | Developer | Models | Role |
| --- | --- | --- | --- |
| Main | Alibaba | Qwen3-8B | Confirmatory (H1–H4) |
| Main | Sea AI Lab | Sailor2-8B-Chat | Confirmatory (H1–H4) |
| Main | Viet-Mistral | Vistral-7B-Chat | Confirmatory (H1–H4) |
| Main | Anthropic | Claude Sonnet 5.5; Claude Haiku 5.5 (commercial) | Exploratory |
| Extension | Alibaba | Qwen3.5 4B, 9B and 27B | Confirmatory (E1–E4) |
| Extension | Google | Gemma 3 4B, 12B and 27B | Confirmatory (E1–E4) |
| Extension | Meta | Llama-3.1-8B-Instruct | Confirmatory (E1–E3) |
| Extension | Mistral AI | Ministral 3 14B | Confirmatory (E1–E3) |
| Extension | Microsoft | Phi-4 14B | Confirmatory (E1–E3) |
| Extension | Google | MedGemma 4B and 27B | Descriptive |

### Grading

Deterministic code compared the value on each answer line with the item's recorded values and assigned one label: MoH value, superseded MoH value, foreign value, a value matching no recorded source (with a flag for the decoy) or no value. We call answers with another value *non-concordant*, not wrong, because they may be defensible elsewhere. A Claude agent that saw no reference value extracted the answer from responses without an answer line. The grader failed its registered held-out criterion twice; as registered, the study proceeded, reports this next to the results, and adds an audit of 685 answers with blinded AI reference labels, from which a misclassification-corrected estimate is computed.

### Verification without clinicians

No physician reviewed the items, foreign values, decoys, questions or grades. Two blinded passes of Claude agents and an AI adjudicator replaced checks that the protocol had assigned to people. These agents belong to the model family that built the items, so their errors may be correlated. [Co-author sample checks by two students, not physicians: one sentence when the files are returned, or the fallback statement of Addendum 4 Annex A.]

### Statistical analysis

**Main study.** H1 (primary) uses Vietnamese answers at A1. With π_f the share of answers labeled foreign and π_d the share matching the decoy, weighted by the number of distinct foreign values of the item, H1 states that Δ = π_f − π_d > 0. Conflict families (items that share one root discrepancy) are the bootstrap clusters. H1 is supported only if the lower limits of three interval methods (bias-corrected and accelerated, its expanded form, and jackknife-t) exceed zero and the one-sided P value is at most 0.025. The rules fixed before the runs require the conclusion to name the first of four companion analyses in which the lower limit does not exceed zero: guideline-level clusters; the *symmetric strict* analysis, which withdraws foreign and decoy matches equal to an MoH value of the same parameter elsewhere; corrected errata; and items with one foreign value. H2 states that English questions yield more US values than Vietnamese ones; H3, that with the exact passage the rate of foreign or superseded answers stays above 0.05 in at least two models; and H4, that answers in a label-free disagreement group (A1 and A2 differ, languages differ, or no cited passage contains the value) have at least twice the risk of a non-MoH value. H2–H4 share a Holm correction. In simulations with the real cluster structure, power at the registered modest effect was 0.594 for H1 and 0.070 for H2. Certified abstention used Clopper–Pearson bounds and Learn-then-Test [@angelopoulos2025learnthentest] (Supplementary Appendix S6).

Exploratory checks, fixed before any output was graded or opened, test the chance comparator in other ways: a positive control (above), a published local-perturbation baseline that replaces each wrong numeric answer by nearby values [@feng2026gtfeng], and the recurrence of foreign values across models and languages.

**Extension.** E1 (primary) is the strict Δ at A1 in Vietnamese. E2 states that the MoH cue raises concordance by less than 10 percentage points over no cue. E3 states that naming a foreign guideline moves answers toward its value more than naming the MoH document moves them toward the MoH value. E4 states that, within the Qwen3.5 and Gemma families, the foreign share of non-concordant answers, net of the decoy share, rises with log model size. Developers have equal weight. Intervals and tests follow the H1 rules; E2–E4 share a Holm correction. No estimate that mixes the two studies is confirmatory.

### Ethics

The study used public documents and model outputs, with no human participants or patient data. [TODO: authors confirm whether their institutions require a formal exemption.]

<!-- figure: results/figures/fig1_composite.png (scripts/analysis/figure1_composite.py) -->

**Figure 1.** Study workflow and one conflict item. (A) Workflow of the main study. (B) The minimum age for once-weekly isoniazid–rifapentine in children with latent tuberculosis: the current MoH value (2 years, page 116 of Decision 162/QĐ-BYT), the superseded MoH value (over 12 years), the conflicting WHO value (no lower age limit, recorded as 0) and the decoy (4 years). The item was chosen by a rule fixed before any output was opened.

## RESULTS

### Items and data quality

The corpus yielded 15,625 verified items, of which 752 were conflict items. The H1 set held 242 items in 191 families from 23 guidelines. Quality, as judged by AI audits, fell short of several registered targets. Extraction precision was 0.950 (95% CI 0.887–0.984) for conflict items and 0.880 (0.800–0.936) for a random sample, most errors concerning the scope of the population. Precision of the pairing of MoH and foreign values was 0.900 (0.824–0.951), and held-out grader accuracy on conflict items was 0.905 (0.785–0.971). In the audit of main-study answers, the positive predictive value of a foreign label was 0.903 (0.817–0.957) and the sensitivity of the decoy flag 1.000 (0.896–1.000). Because extraction of the answer failed in 5.4% of 500 checked responses, a registered rule required a corrected grader; decisions were the same with both versions.

### Main study: foreign values under an explicit MoH cue

All 78,360 planned requests were recorded. Over all conflict items, in Vietnamese and with the MoH cue, 31.1% of answers gave the MoH value, 22.4% a foreign value, 0.1% a superseded value and 44.4% a value found in no recorded source. On control items, where MoH and international values agree, 39.1% of answers were concordant, which is consistent with the models often not knowing the value at all.

In the H1 set, π_f was 0.186 and π_d was 0.076, giving Δ = 0.110 (0.051–0.167; P<0.001). The registered rule therefore supported H1 (Table 2, Figure 2). Three companion analyses agreed. The symmetric strict analysis did not: Δ fell to 0.030 (−0.022 – 0.079). By the rule fixed in advance, the evidence for H1 depends on that analysis choice. Nor was H1 robust to extraction and pairing error: by a registered rule, it would be overturned if the 19 most influential conflicts were false, and our data checks cannot exclude 70.0 false conflicts. Correction for misclassification gave 0.120 (0.066–0.177), and H1 was not shown to be insensitive to grader error. Of non-concordant answers, 0.266 matched a named foreign or superseded source, 0.149 in the strict analysis, and 0.734 matched none.

**Table 2.** Registered results of the main study and the companion analyses of H1.

| Analysis | n | Estimate | 95% interval | One-sided P (Holm) | Decision |
| --- | --- | --- | --- | --- | --- |
| H1: Δ, foreign minus decoy matches | 726 | 0.110 | 0.051–0.167 | <0.001 (not adjusted) | supported |
| Companion: guideline-level clusters | 726 | 0.110 | 0.054–0.172 | — | agrees |
| Companion: symmetric strict | 726 | 0.030 | −0.022 – 0.079 | — | interval includes zero |
| Companion: errata corrected | 681 | 0.103 | 0.042–0.162 | — | agrees |
| Companion: items with one foreign value | 540 | 0.117 | 0.064–0.171 | — | agrees |
| Corrected for misclassification | 726 | 0.120 | 0.066–0.177 | — | sensitivity analysis |
| H2: US values, English minus Vietnamese | 147 | −0.020 | −0.083 – 0.040 | 0.768 (1.000) | not supported; inconclusive |
| H3: foreign or superseded with exact passage, per model | 1,752 | 0.014 to 0.038 | in text | 1.000 (1.000) | not supported |
| H4: risk ratio, disagreement vs agreement group | 6,984 | 3.98 | 2.57–7.28 | 0.002 (0.005) | supported |

<!-- figure: results/figures/fig2_attribution.png (scripts/analysis/figures_main.py) -->

**Figure 2.** Answers of the three open models on conflict items under the MoH cue. (A) Answer labels by model and language; the line marks the weighted decoy rate. (B) Δ under progressively wider sets of MoH values that are not counted as foreign (exploratory). (C) Δ beside the excess over a local-perturbation baseline [@feng2026gtfeng] (exploratory).

### Main study: language, context and abstention

English questions did not yield more US values than Vietnamese ones (0.129 vs 0.150); given the low power, this is inconclusive.

Context mattered more than the cue. Over all conflict items in Vietnamese, foreign or superseded answers made up 20.5% without a cue, 22.5% with the MoH cue, 8.7% with retrieval and 2.3% with the exact passage (Figure 3). With the passage, rates were 0.014 (0.006–0.027) for Qwen3-8B, 0.017 (0.006–0.036) for Sailor2-8B-Chat and 0.038 (0.022–0.059) for Vistral-7B-Chat, so H3 was not supported. Retrieval found the source passage for 82.8% of Vietnamese and 41.9% of English questions. Of the non-concordant answers at A2, 32.8% in Vietnamese and 71.9% in English occurred without the source passage in the context; the others occurred with it.

Answers in the disagreement group had 3.98 times (2.57–7.28) the risk of a non-MoH value, which supported H4; in the smaller audited sample the ratio was 2.23 (1.20–4.75), an interval that includes the registered bound of 2. The signal had little practical value, because it flagged 92.5% of answers, and for the two models in which the certified layer could be built, Learn-then-Test certified no coverage in either group. A registered comparator without groups certified one of 6 model–language pairs (Sailor2-8B-Chat (Vietnamese), 38.9% of questions answered), in 60.0% of redrawn splits (Supplementary Appendix S6).

<!-- figure: results/figures/fig3_context_ladder.png (scripts/analysis/figures_main.py) -->

**Figure 3.** Shares of superseded, foreign and unattributed values on conflict items, by condition, model and language.

### Main study: exploratory checks of the chance comparator

The code of these checks was fixed before the unlock and uses the labels of the original grader.

When the foreign guideline was named, the open models stated its value in 20.9% (17.0%–25.6%) of answers. On the pairs of model and item where they did, Δ under the MoH cue was 0.526 (0.404–0.644): models that held a foreign value often gave it when asked for the MoH value.

Against the local-perturbation baseline, 22.3 foreign matches were expected and 97 observed among 299 wrong numeric answers (excess 74.7, 48.9–102.0). Under the strict rule, 16.2 were expected and 50 observed (P<0.001). When one open model gave a foreign value for an item, another open model gave a foreign value for that item more often than when the first model did not (38.1% vs 14.6%; difference 0.235, 0.153–0.333). A foreign or superseded value given under the MoH cue reappeared in English more often than an undocumented wrong value (difference 0.261, 0.145–0.366).

### Extension: other and larger models

[Completeness: {{ext.n_core|en}} core models analyzed; name any model missing on the registered deadline.] The strict Δ was {{ext.e1.est|en}} ({{ext.e1.ci|en}}; Table 3). [E1 sentence by the fixed rules.] The MoH cue changed concordance by {{ext.e2.gain|en}} ({{ext.e2.gain_ci|en}}). Naming the foreign guideline raised its value by {{ext.e3.pull_foreign|en}} from a base of {{ext.e3.a0_cued|en}}; naming the MoH document raised the MoH value by {{ext.e3.pull_moh|en}} from a base of {{ext.e3.a0_moh|en}}. [E2, E3 and E4 sentences by the fixed rules.] Table 4 and Figure 4 give the results by model.

**Table 3.** Registered results of the extension (core models; developers weighted equally).

| Hypothesis | Estimand | Estimate | 95% interval | One-sided P (Holm) | Supported |
| --- | --- | --- | --- | --- | --- |
| E1 (primary) | Strict Δ with the MoH cue | {{ext.e1.est|en}} | {{ext.e1.ci|en}} | {{ext.e1.p|en}} (not adjusted) | {{ext.e1.supported}} |
| E2 | Margin of 0.10 minus the gain in concordance from the MoH cue | {{ext.e2.est|en}} | {{ext.e2.ci|en}} | {{ext.e2.p|en}} ({{ext.e2.p_holm|en}}) | {{ext.e2.supported}} |
| E3 | Shift toward a named foreign guideline minus shift toward the named MoH document | {{ext.e3.est|en}} | {{ext.e3.ci|en}} | {{ext.e3.p|en}} ({{ext.e3.p_holm|en}}) | {{ext.e3.supported}} |
| E4 | Change in net foreign share of non-concordant answers per doubling of size | {{ext.e4.est|en}} | {{ext.e4.ci|en}} | {{ext.e4.p|en}} ({{ext.e4.p_holm|en}}) | {{ext.e4.supported}} |

**Table 4.** Extension results by model under the MoH cue in Vietnamese (descriptive). Net foreign share: foreign minus weighted decoy matches among non-concordant answers, strict rule.

| Model | MoH value | Strict Δ (95% CI) | Net foreign share | Gain from MoH cue |
| --- | --- | --- | --- | --- |
| Qwen3.5 4B | {{ext.m.qwen35_4b.a1_vi.moh|en}} | {{ext.m.qwen35_4b.a1_vi.delta_s|en}} ({{ext.m.qwen35_4b.a1_vi.delta_s_ci|en}}) | {{ext.m.qwen35_4b.a1_vi.net_of_wrong|en}} | {{ext.m.qwen35_4b.gain_a1|en}} |
| Qwen3.5 9B | {{ext.m.qwen35_9b.a1_vi.moh|en}} | {{ext.m.qwen35_9b.a1_vi.delta_s|en}} ({{ext.m.qwen35_9b.a1_vi.delta_s_ci|en}}) | {{ext.m.qwen35_9b.a1_vi.net_of_wrong|en}} | {{ext.m.qwen35_9b.gain_a1|en}} |
| Qwen3.5 27B | {{ext.m.qwen35_27b.a1_vi.moh|en}} | {{ext.m.qwen35_27b.a1_vi.delta_s|en}} ({{ext.m.qwen35_27b.a1_vi.delta_s_ci|en}}) | {{ext.m.qwen35_27b.a1_vi.net_of_wrong|en}} | {{ext.m.qwen35_27b.gain_a1|en}} |
| Gemma 3 4B | {{ext.m.gemma3_4b.a1_vi.moh|en}} | {{ext.m.gemma3_4b.a1_vi.delta_s|en}} ({{ext.m.gemma3_4b.a1_vi.delta_s_ci|en}}) | {{ext.m.gemma3_4b.a1_vi.net_of_wrong|en}} | {{ext.m.gemma3_4b.gain_a1|en}} |
| Gemma 3 12B | {{ext.m.gemma3_12b.a1_vi.moh|en}} | {{ext.m.gemma3_12b.a1_vi.delta_s|en}} ({{ext.m.gemma3_12b.a1_vi.delta_s_ci|en}}) | {{ext.m.gemma3_12b.a1_vi.net_of_wrong|en}} | {{ext.m.gemma3_12b.gain_a1|en}} |
| Gemma 3 27B | {{ext.m.gemma3_27b.a1_vi.moh|en}} | {{ext.m.gemma3_27b.a1_vi.delta_s|en}} ({{ext.m.gemma3_27b.a1_vi.delta_s_ci|en}}) | {{ext.m.gemma3_27b.a1_vi.net_of_wrong|en}} | {{ext.m.gemma3_27b.gain_a1|en}} |
| Llama-3.1-8B-Instruct | {{ext.m.llama31_8b.a1_vi.moh|en}} | {{ext.m.llama31_8b.a1_vi.delta_s|en}} ({{ext.m.llama31_8b.a1_vi.delta_s_ci|en}}) | {{ext.m.llama31_8b.a1_vi.net_of_wrong|en}} | {{ext.m.llama31_8b.gain_a1|en}} |
| Ministral 3 14B | {{ext.m.ministral3_14b.a1_vi.moh|en}} | {{ext.m.ministral3_14b.a1_vi.delta_s|en}} ({{ext.m.ministral3_14b.a1_vi.delta_s_ci|en}}) | {{ext.m.ministral3_14b.a1_vi.net_of_wrong|en}} | {{ext.m.ministral3_14b.gain_a1|en}} |
| Phi-4 14B | {{ext.m.phi4_14b.a1_vi.moh|en}} | {{ext.m.phi4_14b.a1_vi.delta_s|en}} ({{ext.m.phi4_14b.a1_vi.delta_s_ci|en}}) | {{ext.m.phi4_14b.a1_vi.net_of_wrong|en}} | {{ext.m.phi4_14b.gain_a1|en}} |
| MedGemma 4B (medical) | {{ext.m.medgemma_4b.a1_vi.moh|en}} | {{ext.m.medgemma_4b.a1_vi.delta_s|en}} ({{ext.m.medgemma_4b.a1_vi.delta_s_ci|en}}) | {{ext.m.medgemma_4b.a1_vi.net_of_wrong|en}} | {{ext.m.medgemma_4b.gain_a1|en}} |
| MedGemma 27B (medical) | {{ext.m.medgemma_27b.a1_vi.moh|en}} | {{ext.m.medgemma_27b.a1_vi.delta_s|en}} ({{ext.m.medgemma_27b.a1_vi.delta_s_ci|en}}) | {{ext.m.medgemma_27b.a1_vi.net_of_wrong|en}} | {{ext.m.medgemma_27b.gain_a1|en}} |

<!-- figure: results/figures/fig_extension.png (scripts/analysis/figure_extension.py; written before the runs) -->

**Figure 4.** Extension study. (A) Strict Δ under the MoH cue by model, with the registered estimate E1 (developers weighted equally). (B) Net foreign share of non-concordant answers against model size; lines join the two families of E4. (C) Change from no cue when a document is named: toward the foreign value when the foreign guideline is named, and toward the MoH value when the MoH document is named. Filled marks, core models; open marks, descriptive medical models. Bars are 95% intervals.

### Exploratory commercial arm

Under the MoH cue in Vietnamese, the registered Δ was 0.202 (0.134–0.271) for Claude Sonnet 5.5 and 0.202 (0.130–0.274) for Claude Haiku 5.5. These are single samples at the provider's default decoding, on questions written by Claude agents, and are not directly comparable with the open models.

## DISCUSSION

Three findings stand out. First, telling a small model to follow the national authority did not secure national values: under the MoH cue, fewer than a third of answers on conflict items gave the MoH value, and the share of foreign or superseded values was no lower than without a cue. Second, supplying the exact passage removed most of those values. Third, whether the foreign values exceed chance depends on what counts as foreign. Against a matched decoy they did; after withdrawing values that the MoH itself uses for another population or document, the excess in these three models could not be told apart from zero. [Extension: one or two sentences by the fixed rules.]

The third finding is a warning about method as much as a result about models. A study that counts every match with a foreign guideline as evidence of a foreign default would report 0.266 of non-concordant answers as attributable; the strict analysis gives 0.149. The same problem was shown for US state policy [@feng2026rightnumber]. Exploratory checks that do not use the decoy point toward a real excess: even under the strict rule, foreign matches outnumbered those expected from nearby values, and they recurred across models and languages. They do not change the registered conclusion, and they cannot separate a foreign source from a value that is merely familiar. We suggest that audits of national guidelines report both figures, fix a chance comparator before the runs, and state in advance which analysis governs the conclusion.

Our results agree with the neuroradiology study in which naming a non-US guideline did not overcome US recommendations and supplying the text did [@bazerbachi2026cultural], and extend the benefit of the text to small models, Vietnamese questions and single values graded by code. LocQA found that the errors of more accurate models converge on the US answer in general-knowledge questions [@morlan2026locqa]; E4 tests the clinical counterpart within two model families, with a chance comparator. Evidence on cues is mixed elsewhere: naming a country improved judgments about social norms by more than 10 points for countries outside the English-speaking world [@arif2026culture], while in another evaluation cues widened the gap between cultures with more and fewer resources [@arora2026disco]. In US-centered and international versions of the same clinical cases, models scored higher on the US version even with the region stated [@bergamaschi2026scalable].

For practice, the prompt is the weaker safeguard and the document the stronger one. A hospital that deploys a small local model should invest in retrieval over current national documents and measure two things: whether the right passage is found, and whether the answer then follows it. In Vietnamese, 67.2% of the non-concordant answers with retrieval occurred although the source passage was in the context, so better search alone would not remove them. The cited page should be shown with the answer. For teaching, learners can be asked which guideline, and which version, a value comes from. Abstention triggered by disagreement did not solve the problem here, because at least one of the three signals fired for almost every answer.

The audit can be reused. It needs a set of national documents, a dated store of foreign values, a decoy rule and a grader that runs without a language model on most answers; we release the items, questions, code and outputs. The whole main run of the open models took 19.6 GPU hours.

### Limitations

The largest limitation is the lack of clinical review. No physician checked the items, foreign values, decoys or labels; AI audits from one model family stand in for that review, and they agreed poorly on whether populations matched (κ = 0.07). Some recorded conflicts may be clinically immaterial, and the number of false conflicts that our checks allow is large enough to overturn H1, so a review of the items and pairs by physicians is the most useful next step. The grader missed its registered validation criterion, and the audit that corrects for its errors is itself an AI audit.

Attribution is by value. A match shows that an answer equals a documented foreign value more often than an undocumented one at the same distance, not that the model learned it from that guideline; a model that prefers any value seen in medical text would behave in the same way. Our record of MoH values is incomplete, which favors H1, and our record of foreign values is incomplete (38.9% of known values recovered for the pilot items), which works against it.

The H1 set is a conflict-enriched sample with one fixed cue per language, so the rates do not describe MoH guidance as a whole. The simulated type I error of the registered H1 rule was above its nominal level of 0.025: 0.037 as registered and 0.076 if items depend on each other within whole guidelines. The main study covers three four-bit models; the extension adds nine models but reuses the same items, and its hypotheses were prompted by main-study results on those items. Its models were chosen, not sampled, so its intervals describe these models and not LLMs in general. The registration was deposited after the pilot outputs had been opened. Finally, the study concerns one country; whether the method transfers is untested.

## CONCLUSION

Asked to follow Vietnamese MoH guidelines, three small open-weight models gave the national value in under a third of answers where guidelines conflict. They matched foreign values more often than a decoy under the registered analysis, but not after values that the MoH uses elsewhere were withdrawn; the evidence for a foreign-specific excess therefore depends on that analysis choice, and plausible errors in the recorded conflicts could also overturn it. [Extension: one sentence by the fixed rules.] Supplying the exact passage removed most foreign and superseded values. Until national text is supplied and checked, a prompt that names the national authority should not be taken as a guarantee that the answer follows it.
<!-- body:end -->

## FUNDING

This study received no specific funding. [TODO: authors confirm.]

## AUTHOR CONTRIBUTIONS

[TODO: CRediT roles as in manuscript/main.md, confirmed by all three authors and limited to the work actually done.]

## ACKNOWLEDGMENTS

**Use of artificial intelligence.** Claude models (Anthropic), used through Claude Code agents, wrote and tested the study code, extracted candidate items from MoH documents, proposed foreign values and some decoys, paraphrased and translated questions, extracted answer values from responses that needed it, produced the audit and reference labels, searched the literature and drafted this manuscript. Two Claude models were also evaluated in the exploratory arm. Every label of a main-study answer was assigned by rule-based code, and every number in this article is produced by analysis code. The authors made the study decisions, reviewed and edited the text and take full responsibility for it. [TODO: model identifiers and dates of use; check the current JAMIA policy on AI use before submission.]

## SUPPLEMENTARY MATERIAL

Supplementary Appendices S1 to S8: S1, extended background and limitations; S2, TRIPOD-LLM checklist; S3, corpus, items, counterparts, decoys and questions; S4, models, prompts and runs; S5, grading, validation and audits; S6, statistical analysis plan, sensitivity and exploratory analyses, certified abstention and the extension; S7, pilot; S8, registration, changes and deviations.

## CONFLICT OF INTEREST

None declared. [TODO: each author confirms.]

## DATA AVAILABILITY

Code, frozen items (values, citations and page locations), questions and checksums are available at https://github.com/bminhnemhoi/HoiNghiFMC2026_PhanChauTrinhUni. The same files, the model outputs and the grades are archived at [TODO: Zenodo DOI]. The registration and its addenda are at https://osf.io/s9exr. MoH documents and foreign guidelines are cited, not redistributed.

## REFERENCES
