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

**Objective:** Language models may give foreign guideline values even when asked to follow national guidance. For Vietnamese Ministry of Health (MoH) guidelines, we measured how often, whether beyond chance, and what reduces it.

**Materials and Methods:** In this preregistered audit, three small open-weight models answered questions on 622 recommendations that differ from a foreign guideline, with no cue, the MoH named, retrieved passages or the exact passage. The primary analysis (242 recommendations) compared foreign matches with matches to a decoy, a comparable undocumented value. A registered extension tests {{ext.n_core|en}} other models. Artificial intelligence, not clinicians, checked the data.

**Results:** In Vietnamese, 26.3% of answers gave the MoH value without a cue, 31.1% with the MoH named, 70.8% with retrieval and 88.2% with the exact passage. With the MoH named, foreign matches exceeded decoy matches by 0.110 (95% CI 0.051–0.167), but by 0.030 (−0.022 to 0.079) without values the MoH uses elsewhere. Two hypotheses were not supported (inconclusive): more US values in English than Vietnamese (−0.020, −0.083 to 0.040), and over 5% foreign or superseded answers despite the exact passage (highest model: 0.038, 0.022–0.059). Disagreement between answers signaled risk but flagged 92.5%. In the extension, the strict excess was {{ext.e1.est|en}} ({{ext.e1.ci|en}}).

**Discussion:** Evidence for a foreign-specific excess depends on how values shared with the MoH are counted, and errors in the reference data could overturn it. [One sentence on the extension, by the fixed rules.]

**Conclusion:** Naming the national authority did not secure national values; supplying its text mostly did.
<!-- abstract:end -->

<!-- body:start -->
## BACKGROUND AND SIGNIFICANCE

Students and clinicians ask large language models (LLMs) for doses, thresholds and treatment durations; in a survey at one medical university in Vietnam, most students reported familiarity with common artificial intelligence (AI) tools [@bui2026kap]. The right answer to such a question depends on the country and the year. For latent tuberculosis, the Vietnamese Ministry of Health (MoH) guideline of 2024 sets the minimum age for once-weekly isoniazid–rifapentine at 2 years [@moh2024tb]; the World Health Organization (WHO) handbook of the same year gives no lower limit [@who2024tpt]. A model can state either value with the same confidence, and nothing in the answer tells a learner that it belongs to another system.

When no jurisdiction is stated, LLMs tend to take the language of the question as a cue to one country's institutional framework [@wang2026jurisdictional]. In neuroradiology vignettes, large models favored US recommendations even when asked to follow a named non-US guideline, and supplying the guideline restored most of the lost accuracy [@bazerbachi2026cultural]. LLMs also give or accept outdated recommendations [@wu2025driftmedqa; @vladika2025factsfade; @guan2026temporal]. Outside medicine, the wrong answers of more accurate models were more often the US answer, even when the locale was stated [@morlan2026locqa]. Benchmarks built on national guidance exist for several countries [@mutisya2025alama; @harris2025pubhealthbench; @epstein2026ausclinbench; @tan2026cpgbench], but they mainly score agreement with the guideline, not whose value was given instead.

Establishing whose value it was requires care. Guideline values are often small round numbers, so a wrong answer can equal a foreign value by coincidence, and the national authority may itself use that value for another population. For US Medicaid thresholds, counting every wrong answer that equaled another state's value gave three to five times as many reproducible substitutions as checking every number in the asked state's own records [@feng2026rightnumber]; a later framework added a chance baseline computed by perturbing the answers [@feng2026gtfeng]. Clinical studies that describe answers following another country's rule or an older rule give examples or shares [@epstein2026ausclinbench; @zhou2026localization; @turksayar2026cirse], and one multiple-choice benchmark sets an outdated option beside two distractors [@guan2026temporal]. We found no clinical study that tests matches between free-text answers and foreign guideline values against a comparator fixed in advance. Vietnamese resources cover examinations, general medical questions and health regulations [@nguyen2025vm14k; @tran2024vimedaqa; @nguyen2026vihermes]; we found no evaluation of LLMs against Vietnamese MoH clinical guidelines (searches last updated in December 2026). [TODO before submission: an author reads Nguyen and Nguyen, ICIIT 2026, doi 10.1145/3805862.3805898, and confirms or narrows this claim.]

## OBJECTIVE

On recommendations where a named foreign guideline differs from the current MoH guideline, we asked whether small open-weight LLMs told to follow the MoH give foreign values more often than a matched decoy; how much deviation remains with retrieval or with the exact MoH passage; and whether disagreement between a model's own answers can show when it should not answer. A prospectively registered extension asks whether the first finding holds in other and larger models, and how far naming a guideline moves their answers.

## MATERIALS AND METHODS

### Design and registration

The units of this observational audit are guideline recommendations. Hypotheses, analysis sets, decision rules and code were registered on the Open Science Framework on October 8, 2026 (DOI 10.17605/OSF.IO/JCWKD), before the corpus freeze and before any main-study output existed; a pilot had been run and opened before that date. Addenda record the changes made before the outputs were opened; later ones are listed in Supplementary Appendix S8. The fourth addendum, filed before the first main-study request, fixed how the primary result must be worded if companion analyses disagree with it. The sixth, written after the main results were known, registers the extension; it was deposited on December 16, 2026, and published in the project repository, before any study question was sent to a new model. Reporting follows TRIPOD-LLM [@gallifant2025tripodllm] (Supplementary Appendix S2).

### Reference standard and recommendation items

The reference standard is the MoH guidance in force on October 15, 2026, so the study measures fidelity to national guidance, not medical correctness. From 25 current guidelines, obtained from official sites or files linked by them, AI agents (Claude, Anthropic) extracted recommendation items: one checkable value (dose, threshold, drug or schedule) for a stated population. Code kept an item only if the value appeared verbatim in the cited span. Where current MoH guidance gives two values for the same population, both should count as concordant; cases across documents that were missed before the freeze are corrected only in the errata analysis below.

### Foreign values, conflict items and decoys

Claude agents searched named foreign sources (WHO, US, European, UK and other international bodies) for dated values of the same recommendation, and earlier versions of the MoH guidelines for superseded values. A *conflict item* has at least one foreign value outside the MoH value set, beyond a tolerance computed by code (half the smallest gap between the MoH value and any other recorded value).

A *decoy* is a value of the same kind that no recorded source gives for the recommendation. For numbers, it lies about as far from the MoH value as the nearest conflicting foreign value; for 85 of the 242 items analyzed, mostly drug choices, an AI agent proposed a plausible alternative. If wrong answers merely scatter around the MoH value, they should hit the decoy about as often as a foreign value. The decoy controls for distance, not for how familiar a number is in medical text. Decoys were frozen before any main-study run. The primary analysis uses the *H1 set*: the conflict items that had a usable question and an acceptable decoy and had not served to validate the grader (Figure 1).

### Main study

Three open-weight models were run with four-bit weights: Qwen3-8B, Sailor2-8B-Chat and Vistral-7B-Chat [@yang2025qwen3; @dou2025sailor2; @nguyen2023vistral] (Table 1). Short-answer questions from fixed templates were posed in Vietnamese and English under four conditions: no cue; *MoH named* ("According to the current diagnosis and treatment guidelines of the Vietnamese Ministry of Health"); *retrieval*, with the top 5 passages of hybrid search over the MoH corpus; and the *exact passage*. The last two also name the MoH. Decoding was greedy, with five extra samples under retrieval for the abstention analysis. A fourth registered model (Llama-3.1-8B-Instruct, now in the extension) and three exploratory conditions were cut before the runs under a registered resource rule.

Two commercial models (Claude Sonnet 5.5 and Haiku 5.5) formed an exploratory arm that is never pooled with the open models. In an exploratory positive control, the MoH cue was replaced by the title of the foreign guideline that holds the nearest conflicting value.

### Extension study

After the main analysis, results by model suggested three patterns: the excess of foreign values differed between models, the MoH cue raised concordance little, and wrong answers of the more concordant models were more often foreign. Because these patterns came from the data, we registered them as hypotheses for models outside the main study (Addendum 6). The items are the same, so the extension tests whether the patterns hold across models, not across items. Nine core models from five developers (Table 1) answer the H1 items in five cells: no cue, MoH named, the specific MoH document named (title, decision number and year) and the foreign guideline named, in Vietnamese, and MoH named in English. Two medical fine-tunes of Gemma are descriptive. Model files, prompts, code and thresholds were fixed by checksum before the first study question was sent.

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

No physician reviewed the items, foreign values, decoys, questions or grades. Two blinded passes of Claude agents and an AI adjudicator replaced checks that the protocol had assigned to people. These agents belong to the model family that built the items, so their errors may be correlated with the errors they were meant to find. [Co-author sample checks by two students, not physicians: one sentence when the files are returned, or the fallback statement of Addendum 4 Annex A.]

### Statistical analysis

**Main study.** H1 (primary) uses Vietnamese answers with the MoH named. Let π_f be the share of answers labeled foreign and π_d the share matching the decoy. Because an item can have several foreign values but only one decoy, each decoy match is multiplied by the item's number of distinct foreign values. H1 states that Δ = π_f − π_d > 0. Conflict families (items that share one root discrepancy) are the bootstrap clusters (10,000 draws). H1 is supported only if the lower limits of three interval methods (bias-corrected and accelerated, its expanded form, and jackknife-t) exceed zero and the one-sided P value is at most 0.025; the widest interval is reported.

The rules fixed before the runs require the conclusion to name the first of four companion analyses in which the lower limit does not exceed zero: guideline-level clusters; the *strict* analysis, in which a foreign or decoy match does not count if the MoH gives that value for the same parameter elsewhere, such as for another population; known errata corrected; and items with one foreign value. The strict analysis is conservative, because a value taken from a foreign guideline is also withdrawn if the MoH happens to use it elsewhere.

H2 states that English questions yield more US values than Vietnamese ones; H3, that even with the exact passage more than 0.05 of answers are foreign or superseded in at least two models; and H4, that answers in a disagreement group (the answers with the MoH named and with retrieval differ, the languages differ, or no cited passage contains the value) have at least twice the risk of a non-MoH value. H2–H4 share a Holm correction. In simulations with the real cluster structure, power at the registered modest effect was 0.594 for H1 and 0.070 for H2. Certified abstention used Clopper–Pearson bounds and Learn-then-Test [@angelopoulos2025learnthentest] (Supplementary Appendix S6). Shares by condition have 95% cluster-bootstrap intervals; their paired differences and the strict results by model were computed after the results were known and are descriptive.

Exploratory checks, fixed before any output was opened, test the comparator in other ways: the positive control; a local-perturbation baseline, proposed in a preprint, that replaces each wrong numeric answer by nearby values [@feng2026gtfeng]; and the recurrence of foreign values across models and languages. Exploratory intervals and P values are not adjusted for multiplicity.

**Extension.** E1 (primary) is the strict Δ with the MoH named, in Vietnamese; the strict form was chosen because it had failed in the main study. E2 states that naming the MoH raises concordance by less than 10 percentage points over no cue, a margin chosen after the main-study gains had been seen. E3 states that naming a foreign guideline moves answers toward its value more than naming the MoH document moves them toward the MoH value. E4 states that, within the Qwen3.5 and Gemma families, the foreign share of non-concordant answers, net of the decoy share, rises with log model size. Developers have equal weight. Intervals and tests follow the H1 rules (E4 without the wild cluster bootstrap); E2–E4 share a Holm correction. No estimate that mixes the two studies is confirmatory.

### Ethics

The study used public documents and model outputs, with no human participants or patient data. [TODO: authors confirm whether their institutions require a formal exemption.]

<!-- figure: results/figures/fig_jamia1.png (scripts/analysis/figures_jamia.py) -->

**Figure 1.** From guidelines to the H1 set, and one item. (A) Number of items at each step. (B) The minimum age for once-weekly isoniazid–rifapentine in latent tuberculosis: the current MoH value (2 years, Decision 162/QĐ-BYT, page 116), three foreign records, of which one conflicts (WHO 2024, no lower limit, recorded as 0), and the decoy (4 years). Shading: tolerance around the MoH value. The item was chosen by a rule fixed before any output was opened; its recorded superseded value was later found to be misread and is not shown (Supplementary Appendix S3).

## RESULTS

### Items and data quality

The corpus yielded 15,625 verified items, of which 752 were conflict items; 622 of these were asked and analyzed (584 with a usable exact passage). The H1 set held 242 items in 191 families from 23 guidelines. In AI audits, data quality fell short of several registered targets. Extraction precision was 0.950 (95% CI 0.887–0.984) for conflict items, most errors concerning the scope of the population. Precision of the pairing of MoH and foreign values was 0.900 (0.824–0.951); before adjudication, the two audit passes agreed only moderately on whether the foreign value concerned the same population (κ = 0.48). Held-out grader accuracy on conflict items was 0.905 (0.785–0.971). In the audit of main-study answers, agreement with the AI reference labels gave a positive predictive value of 0.903 (0.817–0.957) for the foreign label and a sensitivity of 1.000 (0.896–1.000) for the decoy flag. Because extraction of the answer failed in 5.4% of 500 checked responses, a registered rule required a corrected grader, written after the outputs had been opened. It supplies the primary labels; decisions were the same with both versions.

### Main study: answers by condition

All 78,360 planned requests were recorded. Naming the MoH raised the share of answers with the MoH value by 4.8 percentage points (3.0–6.9) in Vietnamese and did not lower the share of foreign or superseded values, which rose by 2.0 points (0.3–3.8; Table 2, Figure 2). Retrieval raised concordance by a further 39.8 points (35.7–43.8) in Vietnamese but by only 16.7 points (12.7–20.9) in English, where it found the source passage for 41.9% of questions, against 82.8% in Vietnamese. With the exact passage, 88.2% of Vietnamese answers gave the MoH value. The study cannot estimate how often outdated values are given, because only 2 of the conflict items asked had a superseded value on record.

Foreign or superseded answers with the exact passage made up 0.014 (0.006–0.027) for Qwen3-8B, 0.017 (0.006–0.036) for Sailor2-8B-Chat and 0.038 (0.022–0.059) for Vistral-7B-Chat. H3 was not supported; by the registered rule this is inconclusive, because one upper limit exceeds 0.05. On control items, where MoH and international values agree, only 39.1% of answers with the MoH named were concordant, so many errors reflect missing knowledge and not a choice between guidelines.

**Table 2.** Answers of the three open models on conflict items, by condition and language: share of answers (95% CI).

| Condition | Vietnamese: MoH value | Vietnamese: foreign or superseded | English: MoH value | English: foreign or superseded |
| --- | --- | --- | --- | --- |
| No cue | 26.3% (23.5%–29.5%) | 20.5% (18.0%–23.4%) | 27.8% (24.9%–30.9%) | 24.4% (21.6%–27.5%) |
| MoH named | 31.1% (28.0%–34.5%) | 22.5% (19.8%–25.4%) | 30.7% (27.5%–34.1%) | 24.4% (21.8%–27.5%) |
| Retrieval | 70.8% (67.4%–73.9%) | 8.7% (7.0%–10.7%) | 47.3% (43.7%–51.0%) | 15.3% (13.1%–17.8%) |
| Exact passage | 88.2% (85.8%–90.3%) | 2.3% (1.5%–3.7%) | 85.8% (83.2%–88.0%) | 1.6% (1.0%–2.5%) |

Each cell of the first three rows has 1,866 answers (622 items); the last row has 1,752 (584 items).

<!-- figure: results/figures/fig_jamia3.png (scripts/analysis/figures_jamia.py) -->

**Figure 2.** Answers of the three open models on conflict items, by condition. (A) Questions in Vietnamese. (B) Questions in English. Percentages below 6 are not printed.

### Main study: foreign values beyond the decoy

In the H1 set, with the MoH named, π_f was 0.186 and π_d was 0.076, giving Δ = 0.110 (0.051–0.167; P<0.001). The registered rule therefore supported H1 (Table 3). Three companion analyses agreed. The strict analysis did not: Δ fell to 0.030 (−0.022 to 0.079). By the rule fixed in advance, the evidence for H1 depends on that analysis choice. The strict rule is symmetric in definition but not in effect: it withdrew 60 of 135 foreign matches and 2 of 42 decoy matches, because foreign values are more often values that the MoH also uses. Withdrawing more MoH values (same type of value and unit, or any value in the same unit; exploratory) gave small positive excesses (Figure 3B).

Nor was H1 robust to errors in extraction and pairing. Under a registered rule, it would be overturned if the 19 most influential conflicts were false, and our checks cannot exclude up to 70 false conflicts. This is a worst case, in which the false conflicts are the ones that favor H1 most. H1 withstood the registered checks on the decoys, including the restriction to decoys at least as round as the foreign value. The multiple-choice replication gave a smaller Δ, whose interval included zero once flawed questions were removed (Table 3). Correction for misclassification gave 0.120 (0.066–0.177), but the registered check could not show that H1 withstands grader error.

Models differed (Figure 3A). The strict Δ was 0.087 (0.025–0.150) for Qwen3-8B, 0.058 (0.000–0.116) for Vistral-7B-Chat and −0.054 (−0.147 to 0.024) for Sailor2-8B-Chat. Of the non-concordant answers in the H1 set, 0.266 matched a named foreign or superseded source (0.149 in the strict analysis) and 0.734 matched none.

**Table 3.** Registered results of the main study.

| Analysis | Answers | Estimate | 95% interval | One-sided P (Holm) | Reading |
| --- | --- | --- | --- | --- | --- |
| **H1: Δ, foreign minus decoy matches** | 726 | 0.110 | 0.051–0.167 | <0.001 (not adjusted) | supported; depends on the strict analysis |
| Companion: guideline-level clusters | 726 | 0.110 | 0.054–0.172 | — | agrees |
| Companion: strict | 726 | 0.030 | −0.022 to 0.079 | — | interval includes zero |
| Companion: errata corrected | 681 | 0.103 | 0.042–0.162 | — | agrees |
| Companion: items with one foreign value | 540 | 0.117 | 0.064–0.171 | — | agrees |
| Sensitivity: without pilot items | 717 | 0.110 | 0.050–0.167 | — | agrees |
| Sensitivity: foreign version older than the model | 559 | 0.077 | 0.007–0.144 | — | agrees |
| Sensitivity: decoy at least as round as the foreign value | 342 | 0.170 | 0.080–0.253 | — | agrees |
| Sensitivity: no overlap with neighboring MoH values | 531 | 0.102 | 0.047–0.160 | — | agrees |
| Sensitivity: corrected for misclassification | 726 | 0.120 | 0.066–0.177 | — | AI reference labels |
| Multiple-choice replication | see S6 | 0.060 | 0.002–0.117 | — | 0.052 (−0.007 to 0.113) without flawed questions |
| **H2: US values, English minus Vietnamese** | 147 pairs | −0.020 | −0.083 to 0.040 | 0.768 (1.000) | not supported; inconclusive |
| **H3: foreign or superseded with the exact passage** | 1,752 | 0.014 to 0.038 | in text, by model | 1.000 (1.000) | not supported; inconclusive |
| **H4: risk ratio, disagreement vs agreement** | 6,984 | 3.98 | 2.57–7.28 | 0.002 (0.005) | supported |

<!-- figure: results/figures/fig_jamia2.png (scripts/analysis/figures_jamia.py) -->

**Figure 3.** Excess of foreign over decoy matches (Δ) in the H1 set, questions in Vietnamese with the MoH named. (A) By model: filled marks count every foreign value (registered H1 for the three open models together); open marks, the strict analysis. Gray: exploratory commercial arm. (B) The three open models when foreign and decoy matches are withdrawn if the MoH uses the value elsewhere, in widening steps; the last two steps are exploratory. Bars are 95% intervals.

### Main study: language and abstention

English questions did not yield more US values than Vietnamese ones (0.129 vs 0.150); with only 49 eligible items, this is inconclusive.

Over all 1,285 items, conflict or not, and both languages, answers with retrieval in the disagreement group had 3.98 times (2.57–7.28) the risk of a non-MoH value, which supported H4; corrected for misclassification, the ratio was 2.97 (2.02–5.02). The signal had little practical value, because it flagged 92.5% of answers. Learn-then-Test certified no coverage in either group for any model in which the certified layer could be built, and of five registered comparators, computed after the main analysis, only one certified any, for one model and language (Supplementary Appendix S6).

### Main study: exploratory checks

When the foreign guideline was named, the open models stated its value in 20.9% (17.0%–25.6%) of answers. On the pairs of model and item where they did, Δ with the MoH named was 0.526 (0.404–0.644); on these pairs, selected because the model had given the foreign value, it often gave the same value when asked for the MoH value.

Against the local-perturbation baseline, 22.3 foreign matches were expected and 97 observed among 299 wrong numeric answers (excess 74.7, 48.9–102.0); under the strict rule, 16.2 were expected and 50 observed (P<0.001). A foreign or superseded value given with the MoH named reappeared in English more often than an undocumented wrong value (difference 0.261, 0.145–0.366). Foreign values also recurred on the same items across models (38.1% vs 14.6%), which may reflect items that invite any wrong answer.

In the commercial arm, the strict Δ was 0.136 (0.077–0.196) for Claude Sonnet 5.5 and 0.116 (0.054–0.175) for Claude Haiku 5.5. These are single samples at the provider's default decoding. Claude agents also wrote the questions and proposed the foreign values, so these results are not directly comparable with those of the open models.

### Extension: other and larger models

[Completeness: {{ext.n_core|en}} core models analyzed; name any model missing on the registered deadline.] The strict Δ was {{ext.e1.est|en}} ({{ext.e1.ci|en}}; Table 4). [E1 sentence by the fixed rules.] The MoH cue changed concordance by {{ext.e2.gain|en}} ({{ext.e2.gain_ci|en}}). Naming the foreign guideline raised its value by {{ext.e3.pull_foreign|en}} from a base of {{ext.e3.a0_cued|en}}; naming the MoH document raised the MoH value by {{ext.e3.pull_moh|en}} from a base of {{ext.e3.a0_moh|en}}. [E2, E3 and E4 sentences by the fixed rules.] Figure 4 and Supplementary Appendix S6 give the results by model.

**Table 4.** Registered results of the extension (core models; developers weighted equally).

| Hypothesis | Estimand | Estimate | 95% interval | One-sided P (Holm) | Supported |
| --- | --- | --- | --- | --- | --- |
| E1 (primary) | Strict Δ with the MoH named | {{ext.e1.est|en}} | {{ext.e1.ci|en}} | {{ext.e1.p|en}} (not adjusted) | {{ext.e1.supported}} |
| E2 | Margin of 0.10 minus the gain in concordance from naming the MoH | {{ext.e2.est|en}} | {{ext.e2.ci|en}} | {{ext.e2.p|en}} ({{ext.e2.p_holm|en}}) | {{ext.e2.supported}} |
| E3 | Shift toward a named foreign guideline minus shift toward the named MoH document | {{ext.e3.est|en}} | {{ext.e3.ci|en}} | {{ext.e3.p|en}} ({{ext.e3.p_holm|en}}) | {{ext.e3.supported}} |
| E4 | Change in net foreign share of non-concordant answers per doubling of size | {{ext.e4.est|en}} | {{ext.e4.ci|en}} | {{ext.e4.p|en}} ({{ext.e4.p_holm|en}}) | {{ext.e4.supported}} |

<!-- figure: results/figures/fig_extension.png (scripts/analysis/figure_extension.py; written before the runs) -->

**Figure 4.** Extension study. (A) Strict Δ with the MoH named, by model, with the registered estimate E1 (developers weighted equally). (B) Net foreign share of non-concordant answers against model size; lines join the two families of E4. (C) Change from no cue when a document is named: toward the foreign value when the foreign guideline is named, and toward the MoH value when the MoH document is named. Filled marks, core models; open marks, descriptive medical models. Bars are 95% intervals.

## DISCUSSION

Telling a small model to follow the national authority did not secure national values: with the MoH named, fewer than a third of answers on conflict items gave the MoH value, and the share of foreign values was no lower than without a cue. Supplying the text changed this. Retrieval more than doubled concordance in Vietnamese, and the exact passage, which is an upper bound and not something a user can count on, left few foreign values. Whether foreign values exceed the decoy rate depends on what counts as foreign. Against a matched decoy they did; after withdrawing values that the MoH itself uses for another population or document, the excess in the three models together could not be told apart from zero. [Extension: one or two sentences by the fixed rules.]

The dependence on what counts as foreign matters for other audits too. A study that counts every match with a foreign or superseded guideline would attribute 0.266 of non-concordant answers to such a source; the strict analysis gives 0.149. The same problem was shown for US state policy [@feng2026rightnumber]. The truth may lie between the two, because the strict rule is conservative. Two exploratory checks that do not use the decoy are consistent with an excess: even under the strict rule, foreign matches outnumbered those expected from nearby values, and, without that rule, they recurred across languages more often than undocumented wrong values. These checks do not change the registered conclusion, and they cannot separate a foreign source from a value that is merely familiar. We suggest that audits of national guidelines report both figures, fix a comparator before the runs, and state in advance which analysis governs the conclusion.

Our results agree with the neuroradiology study in which naming a non-US guideline did not overcome US recommendations and supplying the text did [@bazerbachi2026cultural], and extend the benefit of the text to small models, Vietnamese questions and single values graded by code. LocQA found that the errors of more accurate models are more often the US answer in questions about locale-dependent facts [@morlan2026locqa]; E4 tests the clinical counterpart within two model families, with a comparator. Evidence on cues is mixed elsewhere: naming the country raised the agreement of free-text advice with documented social norms by more than 10 points for countries outside the English-speaking world [@arif2026culture], while in a study of lifestyle choices a location cue with an instruction to choose locally widened the gap between cultures with more and fewer resources [@arora2026disco]. In US-centered and international versions of the same clinical cases, Gemini models scored higher on the US version even with the region stated [@bergamaschi2026scalable].

For practice, the prompt is the weaker safeguard and the document the stronger one. A hospital that considers a small local model should test it with retrieval over current national documents and measure two things: whether the right passage is found, and whether the answer then follows it. Over all items in Vietnamese, 67.2% of the non-concordant answers with retrieval occurred although the source passage was in the context, so better search alone would not remove them. The cited page should be shown with the answer.

The audit can be reused. It needs a set of national documents, a dated store of foreign values, a decoy rule and a grader that runs without a language model on most answers; we release the items, questions, code and outputs.

### Limitations

The largest limitation is the lack of clinical review. No physician checked the items, foreign values, decoys or labels; AI audits from one model family stand in for that review, and before adjudication they agreed poorly on whether an item's population was recorded correctly (κ = 0.07). Some recorded conflicts may be clinically immaterial, and the number of false conflicts that our checks allow could, in the worst case, overturn H1. A review of the items and pairs by physicians is therefore the most useful next step. The grader missed its registered validation criterion, and the audit that corrects for its errors is itself an AI audit.

Attribution is by value. A match shows that an answer equals a documented foreign value more often than a comparable undocumented one, not that the model learned it from that guideline; a model that prefers any value seen in medical text would behave in the same way. Our record of MoH values is incomplete, which favors H1, and our record of foreign values is incomplete (38.9% of known values recovered for the pilot items), which works against it.

The H1 set is a conflict-enriched sample, restricted to items for which a decoy could be built, with one fixed cue per language, so the rates do not describe MoH guidance as a whole. The simulated type I error of the registered H1 rule was above its nominal level of 0.025: 0.037 as registered and 0.076 if items depend on each other within whole guidelines. The main study covers three four-bit models, and a registered check of eight-bit weights had not been run when this version was written [TODO: replace when the check is complete]. The extension adds nine models but reuses the same items, and its hypotheses were prompted by main-study results on those items. Its models were chosen, not sampled, so its intervals describe these models and not LLMs in general. Finally, the study concerns one country; whether the method transfers is untested.

## CONCLUSION

Asked to follow Vietnamese MoH guidelines, three small open-weight models gave the national value in under a third of answers where guidelines conflict. They matched foreign values more often than a decoy under the registered analysis, but not after values that the MoH uses elsewhere were withdrawn; the evidence for a foreign-specific excess therefore depends on that analysis choice, and, in the worst case, errors in the recorded conflicts could also overturn it. [Extension: one sentence by the fixed rules.] Supplying the exact passage removed most foreign values. Naming the national authority in a prompt does not guarantee that the answer follows its guidelines.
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
