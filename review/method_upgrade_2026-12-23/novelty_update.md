# Novelty update, 25 November to 23 December 2026

Written 2026-12-23 by the lit-scout agent (an AI, not a person). Previous searches: `review/lit_update_2026-12-08.md`, `review/novelty_ceiling_2026-12-08.md`, `review/novelty_steerability_2026-12-16.md`. Nothing listed there is repeated here unless its status changed.

Read level is marked on every item: **[F]** full text read today, **[A]** abstract read today (from the arXiv, PubMed, Crossref or DataCite record), **[T]** title and bibliographic record only. Numbers quoted from other papers come from the text read today, not from memory. An item marked [T] must not be cited before someone reads it.

## 0. Verdict

**No paper found removes any novelty claim of the manuscript.** No study, clinical or not, was found that does the same thing (value-level attribution of wrong answers on a national clinical standard to named foreign or superseded sources, tested against a pre-specified decoy). Nothing needs to be blocked.

Three things changed and need small edits (section 6):

1. One more clinical study reports a superseded guideline value in LLM answers as a count, without a comparator (Li N et al., ABPA, section 3.1). It belongs in the list of such studies in the Introduction. It supports claim N1; it does not weaken it.
2. Two earlier papers that the previous reports missed are adjacent and should be cited: Rajesh et al. (NeurIPS 2026; "Western prescribing defaults" in Ugandan epilepsy care, with a deferral signal) and MAPLE (EMNLP 2026; models default to "a single globally dominant answer" when the locale changes). Neither is clinical value-level attribution.
3. One journal article on selective medical question answering (Liu et al., Information Processing & Management, registered 16 December 2026) could bear on RQ3. Only its title could be read. It must be read before submission.

## 1. What was searched

Window: records created or indexed from 2026-11-25 to 2026-12-23. For "earlier work that was missed", tight queries were also run on 2026-01-01 to 2026-11-24 (arXiv, PubMed) and on ACL Anthology DOIs from 2026-10-01 (Crossref prefix 10.18653).

| Source | What was run | Result |
| --- | --- | --- |
| arXiv API (`export.arxiv.org`) | 36 `abs:`/`ti:`/`au:` queries by topic (guideline and country or jurisdiction; outdated or superseded; decoy, placebo or chance baseline; Vietnamese; conformal, abstention or selective; knowledge conflict; wrong answers and other jurisdictions or versions; follow-ups by the authors of GT-FENG, AusClinBench, LocQA and Wang & Suresh). `id_list` checks of the 62 arXiv references in `manuscript/references.yaml` and of 16 papers named in the previous reports. | 472 unique records screened by title, about 30 abstracts read. |
| DataCite (`client-id=arxiv.content`) | 28 queries with `created:[2026-11-25 TO 2026-12-24]`. Four failed on the first call (HTTP 429): three succeeded on retry or were re-covered by simpler queries; the composite decoy/placebo query failed again on retry and is covered by the single-term queries (decoy; placebo). | 293 unique records screened. |
| DataCite, other repositories (Zenodo, OSF, figshare) | 2 queries (Vietnam and medical LLM, from 2026-10-01; guideline and country or superseded, from 2026-11-25). | 80 records returned (99 matched; the second query returned its 50 newest of 69); found ViOSCE (section 3.3). |
| PubMed E-utilities | 21 `esearch` queries (11 on the window, 6 more on the window with other vocabulary, 4 on earlier 2026) plus 7 title checks. | 264 unique PMIDs screened by title; 13 abstracts and 1 full text (PMC) read. |
| Crossref | 12 topic queries from 2026-11-25 (40 records each, by relevance); 12 more (5 on posted content, 3 on prefix 10.64898 bioRxiv/medRxiv, 2 on prefix 10.2196 JMIR, 2 general); a listing of prefix 10.64898 for 13 to 18 December (1,500 records, filtered by keyword) and a relevance query on that prefix for 6 to 23 December (53 records); 8 queries on ACL Anthology DOIs from 2026-10-01; 8 Vietnamese journal prefixes x 4 keywords from 2026-11-15. | 988 unique records screened by title, plus the keyword-filtered listing. |
| tapchiyhocvietnam.vn | Site search, 2026 onwards: ChatGPT; "mô hình ngôn ngữ lớn"; chatbot; "trí tuệ nhân tạo tạo sinh"; LLM; "ngôn ngữ lớn"; DeepSeek; "phác đồ trí tuệ nhân tạo"; "hướng dẫn chẩn đoán điều trị trí tuệ nhân tạo"; Gemini; GPT. | No article returned for nine of the eleven terms (the page reads "Không có kết quả phù hợp"). "Gemini" returns the chest X-ray article already known (article 17761). "GPT" returns three articles on the liver enzyme, not on language models. |

**Limits.** No Google Scholar, Semantic Scholar, ACL Anthology pages or general web search in this round (the agent's source list is the five services above). medRxiv was reached only through Crossref: 25 November to 5 December is covered by relevance queries (40 records each) and by the previous report's full scan up to 8 December; 19 to 23 December is covered by the relevance query only. Crossref has no abstracts for ACL Anthology, Elsevier and Springer records, so some items below are title only. Write "we found no ..." with the search date, not "none exists".

## 2. The novelty claims, as written, and their status

Long version, `manuscript/main.md` (line numbers of today's file):

| Code | Claim (verbatim) | Closest work found in this round | Status on 2026-12-23 |
| --- | --- | --- | --- |
| N1 | "Clinical studies report answers that follow another country's rule or an older rule as examples, as shares of the classified wrong answers or, for one revised classification, as a share of all answers [...]; TempoMed-Bench shows how often models chose an outdated option and plausible distractors side by side [...], but none tests such matches against a pre-specified chance comparator." (line 47) | Li N et al. 2026 (ABPA): count of answers giving a superseded threshold, no comparator. Tenev 2026 and Vandakudari & Aggarwal 2026: placebo and swap controls for LLM evaluation, not clinical, not source attribution. | **Stands.** PubMed query for LLM + decoy/placebo/negative control/chance + guideline or error: 0 records in the window. |
| N2 | "To our knowledge, the rate at which models keep a foreign or superseded value when given the correct national passage has not been estimated across a corpus of conflicting recommendations." (line 49) | Thio et al. 2026 (Clinical Arena): doctors with an assistant that retrieves national and local guidelines; accuracy only. Akiyama et al. 2026: on-premises model with retrieval from 14 Japanese guideline documents; 7 simulated cases, quality ratings. | **Stands.** Neither measures persistence of a competing value. |
| N3 | "To our knowledge, the combination studied here has not: value-level attribution against a pre-specified decoy for clinical guidance, for a Southeast Asian national standard with named supersession chains, in the national language and English, from no context to the exact passage." (line 71) | GT-FENG is still v3 (1 December); no clinical instance by its author (author query, 3 other papers, none on attribution). Rajesh et al. 2026: Western defaults in Ugandan prescribing, found by neurologists' review. | **Stands.** |
| N4 | "Searches of Crossref, DataCite (arXiv) and PubMed, last updated in December 2026, found no evaluation of LLMs against Vietnamese MoH guidance; they could not fully cover Vietnamese journals without a digital object identifier (DOI)." (line 71) | ViOSCE (Zenodo software, first deposited 30 November 2026): a Vietnamese benchmark of history taking and diagnosis against a fixed disease catalog. ViMed-Rad (radiology reports), ViOMuRe (citation-grounded QA, six domains). | **Stands** as of 2026-12-23. ViOSCE is a new Vietnamese clinical LLM benchmark, but its description names no MoH guideline and it scores a ranked diagnosis, not a guideline value. Its source material is not stated in the record: unknown. |
| N5 | "Neither Learn-then-Test within groups [...] nor group-wise conformal risk control [...] is new; we add a test of general, label-free disagreement signals against a national guideline." (line 389, Discussion) | Liu et al. 2026 (IP&M) [T]; Ye et al. 2026 (S2RC); Aderinko et al. 2026 (vote-margin disagreement); Venerito et al. 2026 (reasoning length as abstention signal); Rajesh et al. 2026 (deferral signal). | **Stands, narrowly**, as the 8 December report said. None uses a national guideline as the target. Liu et al. is unread and could matter. |

Short version, `manuscript/jamia/main.md` line 38: "We found no clinical study that tests matches between free-text answers and foreign guideline values against a comparator fixed in advance." and "we found no evaluation of LLMs against Vietnamese MoH clinical guidelines (searches last updated in December 2026)." **Both stand.**

Extension (Addendum 6, E2 to E4): the verdicts of `review/novelty_steerability_2026-12-16.md` are unchanged. MAPLE (section 4) is a second general-knowledge paper with the idea behind E4, so the wording "we test whether this extends to clinical guideline values" remains the right one. No clinical study of steerability by named national versus foreign documents appeared after 16 December.

## 3. New in the window

"Still ours" = what this paper does that the item does not.

### 3.1 Superseded or outdated values

| Item | Id | What it did | Closeness | Still ours |
| --- | --- | --- | --- | --- |
| Li N, Liao L, Deng L, Wu J, Lu C. Evaluating the performance of six general-purpose large language models on diagnosis and treatment questions in allergic bronchopulmonary aspergillosis. Front Med (Lausanne) 2026;13:2007768 (25 November 2026). **[F]** via PMC13848421 | doi:10.3389/fmed.2026.2007768; PMID 43163185 | Five Chinese models and GPT-5.6, 50 clinician-written questions in English, expert ratings. Separate check against the 2024 ISHAM revision of the total-IgE threshold: "Of the 144 diagnostic responses, 29 (20.1%) stated a total-IgE threshold. Fourteen of these (48%) gave the revised threshold of 500 IU/mL, and 15 (52%) cited only the superseded 1,000 IU/mL". The prompt did not name the guideline. | **Adjacent** (superseded axis, value level, one criterion). | A corpus of atoms instead of one threshold; a national standard; named supersession chains; a chance comparator; the exact-passage condition. The authors report the count "descriptively". |
| Prior M, Schultz A, Grabmair M. Asking For An Old Friend (already cited as `prior2026oldfriend`). **[A]** | arXiv 2605.23497 **v3, 21 December 2026** | New version; the arXiv comment says "Accepted as full paper at ICAIL 2026". Abstract still describes "post-cutoff staleness, where models apply superseded rules after legislative amendments". | Background (law), already cited. | No edit needed to the sentence in line 45; the venue field in `references.yaml` can be updated. |
| Sghaier OB, Delcourt K, Sahraoui H. Do LLMs and Coding Agents Know What to Ignore? **[A]** | arXiv 2612.34047 | Coding agents opened outdated test files "in up to 33% of runs"; an explicit warning reduced this for two agents and increased it for a third. | Background (software, not clinical). | Not needed. |
| Sakhawat M. Tell AI how old is too old (Zenodo preprint, "YaktAI Lab Report 4", not peer reviewed). **[A]** | doi:10.5281/zenodo.24805305 | An instruction to flag out-of-date sources, on invented policy, law and guideline scenarios; labels from AI judges; the author sells a product that uses one tested model. | Background. | **Do not cite** (invented scenarios, no human labels, conflict of interest). |

### 3.2 Country, jurisdiction and national guidelines

| Item | Id | What it did | Closeness | Still ours |
| --- | --- | --- | --- | --- |
| Thio S, Tang D, Forbes G, et al. Artificial intelligence assistant versus manual search of national and local clinical guidelines by doctors (Clinical Arena): randomised crossover study. **[A]** | arXiv 2612.29127 (17 December 2026) | 156 UK doctors, written vignettes. With an assistant that retrieved and cited national and local guidance, answers were fully correct in "243/420 (58%) v 196/422 (46%)"; the assistant's own advice was fully correct in "312/353 conversations (88%)". | Background (Implications: retrieval of national guidance helps clinicians). | No attribution of wrong answers; no competing standard. |
| Li Y, Jia Z, Wang P, Shi M, Guo Y. Guideline concordance and expert-rated potential harm of large language model responses to ovarian stimulation recommendations. Front Med 2026;13:2025731. **[A]** | doi:10.3389/fmed.2026.2025731; PMID 43200961 | 25 questions from the ESHRE 2025 guideline, four platforms, no guideline text supplied. Strict concordance 64%, 0%, 20% and 8%. "Errors included altered gonadotropin dose boundaries". | Background (value-level errors against one international guideline). | Source of the wrong value is not examined. |
| Akiyama R, Hiraoka S, Kawamura K, Itakura Y, Tanaka S. On-Premises Large Language Model With Guideline Retrieval Versus a Cloud-Based Model for Oral and Maxillofacial Treatment Planning (JMIR Preprints). **[A]** (Crossref abstract, cut off before the citation audit result) | doi:10.2196/preprints.118096 | Qwen3.5-27B on one workstation with retrieval from 14 Japanese guideline documents, against GPT-5.4 without retrieval; 7 simulated cases; three surgeon raters, one of whom built the system. | Background (on-premises open-weight model with domestic guidelines). | 7 cases, quality ratings only. |
| Sonoda Y, Yamagishi Y, Hirano Y, et al. Reasoning, Image Input, and Prompt Language of Open-Weight Vision-Language Models on the Japanese Diagnostic Radiology Board Examination. JMIR AI 2026;5:e107182 (22 December). **[A]** | doi:10.2196/107182; PMID 43227339 | 29 open-weight models, 327 questions, three language conditions. "English prompts generally outperformed Japanese prompts". | Background for H2 (prompt language) and for the choice of self-hosted models. | Examination accuracy, not a national guideline value. |
| Nishimura K, Ito H, Shirakawa H. Common Gaps in Large Language Model Responses to Simulated Japanese Medical Queries (medRxiv). **[A]** | doi:10.64898/2026.12.13.26370278 | 4 models, 20 Japanese lay queries, 349 case-specific criteria scored by two neurosurgeons. | Background. | No national-versus-foreign axis. |
| Naz M, Jogezai SFK, Katlariwala SB, et al. Sycophancy and Social Role Framing in Large Language Models: A Pilot Evaluation Using Guideline-Contradicting Clinical Vignettes (medRxiv). **[A]** | doi:10.64898/2026.12.12.26370294 | 3 models, 10 vignettes with a belief contradicted by a current guideline, four user roles; partial agreement in 5 of 120 responses. | Background. | Different question (deference to the user). |
| Keitel K, et al. silentMOOVE protocol, Tanzania, Kenya and Malawi (medRxiv). **[A]** | doi:10.64898/2026.12.16.26370656 | Protocol only. | Background. | No results. |

### 3.3 Vietnamese medical evaluation

| Item | Id | What it did | Closeness | Still ours |
| --- | --- | --- | --- | --- |
| Nguyen DN. ViOSCE: Vietnamese Outpatient Simulated Clinical Encounters, evaluation kit, official scorer and leaderboard (Zenodo software; 13 versions from 30 November; v1.5.1 on 7 December 2026). **[A]** (Zenodo description) | doi:10.5281/zenodo.24923875 (all versions: 10.5281/zenodo.24672205) | "a doctor agent interviews a simulated adult patient (at most 50 questions) and ranks at most 30 diseases from a fixed catalog". Profiles were written by language models to the author's specification. No article found (arXiv title search: 0; Crossref: 0). | **Adjacent to N4 only by country and language.** | It is not an evaluation against MoH guidance: it scores history taking and a ranked diagnosis. The record does not say which sources the catalog uses: unknown. |
| Pham NT, Pham TK, Nguyen TQ, et al. Unifying Medical Vision-Language Learning Across Imaging Modalities in Vietnamese (ViMed-Rad, ViMed-Bench; arXiv comment: accepted at ICLR 2027). **[A]** | arXiv 2612.32104 | 93,781 radiology studies with Vietnamese reports; report generation and visual question answering. | Background. | Imaging, no guideline. |
| Nguyen DB, Huynh TV, Nguyen KV, Nguyen NLT. Do Language Models Cite What They Say? Evidence from ViOMuRe. **[A]** | arXiv 2612.27085 | Vietnamese citation-grounded question answering in six domains, 13 models, with two no-answer regimes; scores on a human-audited set of 188 items. | Background. | Not medical guidance. |
| tapchiyhocvietnam.vn and eight Vietnamese journal DOI prefixes | (searches, section 1) | No article on language models and MoH guidelines. Crossref: 73 records, three with AI in the title (deep-learning MRI reconstruction, GRACE 3.0 risk model, bone density from radiographs). | None. | N4 stands. |

### 3.4 Decoy, placebo or chance comparators

No clinical study with a pre-specified decoy or placebo value was found. Two non-clinical preprints use the same logic in other evaluations; they are background for the Discussion of the decoy (reviewer concern M2), not competitors.

| Item | Id | What it did | Closeness |
| --- | --- | --- | --- |
| Tenev NH. Models Seeing Red: Causal Evaluation of Model Capabilities Using Label Randomization with an Application to VLMs. **[A]** | arXiv 2612.21601 (14 December 2026) | Proposes "synthetic randomization of outcomes (labels)" and "placebo testing" to show when a model relies on correlates; the example is vision models calling negative numbers red. | Background (placebo logic for model evaluation in general). |
| Vandakudari S, Aggarwal P. Would It Say That About Any System? Swap Tests Expose Generic Credit in LLM Threat-Model Evaluation. **[A]** | arXiv 2612.23106 (14 December 2026) | Adds a swap test (score each output against another system's expert list) and a generic checklist as controls; the judge was "validated on near-miss decoys". | Background (a chance-style control fixed outside the model's output, in security). |
| GT-FENG (already cited) | arXiv 2611.18279, still v3 of 1 December | No new version. No paper found that applies it to clinical guidance. | Unchanged. |

### 3.5 Certified abstention, conformal methods and selective answering

| Item | Id | What it did | Closeness | Still ours |
| --- | --- | --- | --- | --- |
| Liu J, Qiao D, Zhang Y, Chen X. Marginal risk control does not imply within-question safety: A counterfactual-twin audit of selective medical question answering with LLMs. Information Processing & Management 2027;64(4):105393. **[T]** (Crossref record created 16 December 2026; no abstract; not in PubMed or arXiv) | doi:10.1016/j.ipm.2026.105393 | Unknown beyond the title. | **Possibly adjacent to RQ3** (selective medical QA under marginal risk control). | Unknown. **Read before submission**; a referee for IJMI or JMIR could cite it against a marginal certificate. |
| Ye Y, Wang Z, Cheng H, Chen W, Kailkhura B, Liu Y, Xu K. Score-Stratified Risk Control for Large Language Models under Distribution Shift. **[A]** | arXiv 2612.33482 (20 December 2026) | Transfers a selective-risk guarantee to a shifted target "using labeled calibration data and unlabeled target scores without estimating a continuous density ratio", under "a shared, nondecreasing conditional error function"; five QA benchmarks, 13 models. | Adjacent (method). | National-guideline target; group structure by disagreement. See section 7 for a possible use. |
| Guo Z, Lin Y, Qian Y, Lei CT, Zhao S, Lau CP. Whose Risk Is It? Session-Level Risk Control for Selective Answering When Users Rephrase After a Refusal. **[A]** | arXiv 2612.03821 (2 December 2026) | A per-query certificate is broken when users reword a refused question; risk of the first accepted answer "reaches two to almost three times the certified level within five attempts". | Background (a limit of any per-question certificate, ours included). | One sentence in Limitations at most. |
| Venerito V, Lopalco G, Del Vescovo S, Tangaro S, Iannone F. Abstain When Reasoning Runs Long. **[A]** | arXiv 2612.31769 (19 December 2026) | Two open-weight reasoning models; abstain when reasoning exceeds a token budget; on 400 MedXpertQA items selective accuracy rose "from 45.4% to 57.3% (39.2% coverage)". | Background (another label-free abstention signal; no certificate). | Certificate; national guideline. |
| Aderinko H, Ojetola A, Ahmed S. Knowing When to Ask: Multi-LLM Disagreement for Biomedical Mapping Review (arXiv comment: accepted at IEEE BIBM 2026). **[A]** | arXiv 2612.31608 | 220 expert-graded mappings; vote margin beat verbalized confidence in sample ("0.87 vs. 0.80 at 80% coverage") but "this in-sample advantage did not survive held-out threshold selection". | Background (supports caution about disagreement signals, H4). | Different task. |
| Wang Z, Tan B, Wang Y, Shen J, et al. Risk Control Across Routing and Specialist Models in Medical AI. **[A]** | arXiv 2612.35058 (21 December 2026) | Two-stage risk control for imaging pathways; accepted misroutes counted as errors. | Background. | Imaging. |
| Li Q, Cheng Z, Cao F, Wang X, Bachani AM. Evaluating large language models for selected public health research and practice tasks. Digit Health 2026;12:20552076261490808. **[A]** | doi:10.1177/20552076261490808; PMID 43214207 | 100 questions; of ten that required abstention, "2/10 (20.0%; 5.7%-51.0%) were correct initially". | Background. | No certificate. |

## 4. Earlier work that the previous reports missed

Neither item is in `manuscript/references.yaml` or in any earlier report (checked by identifier).

| Item | Id | What it did | Closeness | Still ours |
| --- | --- | --- | --- | --- |
| Rajesh S, Sharma K, Monsoor T, Turali MY, Idro R, Kayaga J, Sebunya R, Namata TT, Pasqua JN, Roychowdhury V, Mazumder R. Teaching LLMs to Recommend and Defer in Underrepresented Epilepsy Care (arXiv comment: accepted at NeurIPS 2026). **[A]** | arXiv 2606.31036 (v1 30 June, v2 16 October 2026) | Pediatric epilepsy in Uganda; models predict anti-seizure regimens from clinic notes. "neurologists' review reveals Western prescribing defaults that do not account for local practices". A prompt-learning method learns local guidance; Bayesian prompt averaging gives a deferral signal ("its most confident half of cases achieves 95% precision" on one cohort). | **Adjacent**, on two points: a Western default in a low-resource setting, and deferral. | The default is found by expert review of prescriptions, against physicians' prescriptions and not a national guideline; no named foreign source per value, no chance comparator, no supersession axis, no certified risk. |
| Mukherjee A, Zhu Z, Anastasopoulos A. MAPLE: Metadata Conditioned LLM Pretraining for Locale-Aware Question Answering. EMNLP 2026 (main). **[A]** | arXiv 2601.15236 (v3); doi:10.18653/2026.emnlp-main.2053 | "Large language models can memorize competing locale-specific facts yet fail to select among them when the locale changes, defaulting instead to a single globally dominant answer." LocalNewsQA: 18,700 English-news items that pair the same question across two locales. | Background, adjacent in idea (same as LocQA: general knowledge). | Clinical values; an official national standard; decoy; passage conditions. |
| Muslu M, Karlı K, Çelik SN. Alignment of large language model-generated meal plans with national nutrient reference values. Nutr Health 2026 (online 15 October). **[A]** | doi:10.1177/02601060261499542; PMID 42878540 | Five models, one Turkish prompt; deviations of seven-day meal plans from the Türkiye Dietary Guidelines 2022 reference values, described without tests. | Background (numeric national reference values). | Not needed in the main text. |

ACL Anthology records from EMNLP 2026 and AACL 2026 whose titles suggest some relevance but that could **not** be read (Crossref has no abstract and no arXiv version was found by title). Titles only; do not cite:
- Kothari R, Munir S, Basak M, et al. Contextualized Divergence Detection in Health Advice: A Benchmark and Analysis. doi:10.18653/2026.findings-emnlp.1828.
- Park J, Hwang H, Lee S, et al. Meerkat2: Bridging Global Reasoning and Local Knowledge for Efficient Medical AI. doi:10.18653/2026.emnlp-main.1084.
- Yang Z, Zhao K. Country Name or Cultural Evidence? A Causal Audit of Population-Grounded Steering in Large Language Models. doi:10.18653/2026.plurvallm-1.13 (relevant to Addendum 6, E2 and E3, if at all).
- Hoi M, Zhao C, Lei C, et al. URGen: Uncertainty-guided Retrieval-augmented Generation for Guideline-Grounded Medical Question Answering. doi:10.18653/2026.findings-emnlp.184.

## 5. Versions and watch list

- arXiv `id_list` check today of all 62 arXiv references in `manuscript/references.yaml`: only `prior2026oldfriend` changed (v3, 21 December; section 3.1). GT-FENG is v3 (1 December), Feng "Right Number" v3 (1 December), AusClinBench v1, ChronoEvo v2, TempoMed-Bench v1, ProbeGuard v1, LocQA v1, Wang & Suresh v1, CPGBench v1: all as in the previous reports. The Table 1 cells need no change.
- Watch list of 8 December, unchanged: Eryılmaz et al. (doi:10.2196/109219) is still a Crossref record with "(Preprint)" in the title and is not in PubMed; Mousa & Mahmoud-Katheer (doi:10.1007/s10916-026-02495-x, PMID 43117611) is indexed as a Letter without abstract; Park (doi:10.9708/jksci.2026.31.11.071) has no abstract in Crossref and is not in PubMed. None could be read.

## 6. Edits suggested (the manuscript was not changed)

1. `main.md` line 47, list of clinical studies that report such answers: add the ABPA study. Suggested wording: "..., and for one revised diagnostic threshold, 15 of the 29 answers that stated a threshold gave only the superseded value [@li2026abpa]". This is one more study without a comparator, so the end of the sentence ("but none tests such matches against a pre-specified chance comparator") stays.
2. `main.md` line 45 (evidence of US-centered or Western defaults): add Rajesh et al. after the neuroradiology sentence, for example: "In Ugandan pediatric epilepsy care, neurologists who reviewed model prescriptions found Western prescribing defaults [@rajesh2026manana]." The short version has no room; skip it there.
3. Discussion, paragraph on the extension or on the decoy: MAPLE can stand beside LocQA as general-knowledge evidence that models keep one dominant answer when the locale changes. Optional.
4. Discussion, abstention paragraph (line 389): Rajesh et al. (a deferral signal in a low-resource setting) and Aderinko et al. (a disagreement signal that failed held-out threshold selection) are optional supports. Do not cite Liu et al. before reading it.
5. `main.md` line 71 and `jamia/main.md` line 38: "last updated in December 2026" remains true; the last search date is 23 December 2026.
6. `references.yaml`, entry `prior2026oldfriend`: the venue can read "arXiv preprint (v3, 21 December 2026); accepted at ICAIL 2026 according to the arXiv comment". Not verified against the ICAIL proceedings.

## 7. Notes for the method-upgrade workflow

These are leads from the literature, not designs; nothing here was tried on the data.

- **Reviewer concern M2 (the decoy does not measure chance alone).** Nothing new in clinical work. The general literature now has two more examples of placebo or swap controls in LLM evaluation (Tenev; Vandakudari & Aggarwal), in addition to GT-FENG. They help frame the decoy as one instance of a known control logic; they do not answer M2.
- **RQ3, transfer across guidelines.** The manuscript reports leave-guideline-out transfer without a guarantee. S2RC (Ye et al.) claims a finite-sample bound on target selective risk from labeled calibration data and unlabeled target scores, under a monotone error-given-score assumption. The disagreement scores are label-free, so target scores for the extension models exist before any extension answer is graded. A leave-guideline-out comparator of this kind could therefore be written into a new addendum now and would be pre-specified for the extension models; on the main-study models it would be post hoc and exploratory. Only the abstract was read: the full text must be read (assumptions, bin rule, what "eligible deployable methods" means) before anything is designed.
- **RQ3, marginal versus per-question guarantees.** Liu et al. (IP&M) and Guo et al. (SeRC) both point at the gap between a marginal certificate and safety for one question or one user session. If Liu et al. turns out to be what its title says, a short Limitations sentence may be needed, and the paraphrase-like structure already in the data (Vietnamese and English versions of the same atom; A2 samples) is the natural place for a within-item check. Decide only after reading it.
- **Extension (Addendum 6).** No new prior work on E1 to E4 beyond what `novelty_steerability_2026-12-16.md` lists, except MAPLE (general knowledge, idea of E4) and the unread PluralValLLM workshop paper by Yang & Zhao (title suggests country-name steering).

## 8. Proposed entries for `manuscript/references.yaml` (NOT added; none marked as checked)

Rule 1 of this workflow allows one output file, so `references.yaml` was not touched. The 17 entries below were run through a temporary copy of `scripts/verify_citations.py` outside the repository (generic client name): 17 of 17 `ok`, title similarity 1.0 except `muslu2026tuber` 0.914. The repository's `citations_verified.json` was not changed.

```yaml
- key: li2026abpa
  title: 'Evaluating the performance of six general-purpose large language models on diagnosis and treatment questions in allergic bronchopulmonary aspergillosis: cross-sectional comparative study'
  authors: Li N, Liao L, Deng L, Wu J, Lu C
  year: 2026
  venue: Frontiers in Medicine 13:2007768 (25 November 2026); PMID 43163185; PMC13848421
  doi: 10.3389/fmed.2026.2007768
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: trung_binh
  note: 'Of 29 diagnostic responses stating a total-IgE threshold, 14 gave 500 IU/mL (ISHAM 2024) and 15 only the superseded 1,000 IU/mL; descriptive, no comparator; guideline not named in the prompt. Full text read (PMC).'
- key: rajesh2026manana
  title: Teaching LLMs to Recommend and Defer in Underrepresented Epilepsy Care
  authors: Rajesh S, Sharma K, Monsoor T, Turali MY, Idro R, Kayaga J, Sebunya R, Namata TT, Pasqua JN, Roychowdhury V, Mazumder R
  year: 2026
  venue: arXiv preprint (v2, 16 October 2026); accepted at NeurIPS 2026 according to the arXiv comment
  doi: 10.48550/arXiv.2606.31036
  arxiv: '2606.31036'
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: trung_binh
  note: 'Uganda, pediatric epilepsy; neurologists found Western prescribing defaults; Bayesian prompt averaging as deferral signal. Abstract read. Missed by earlier reports.'
- key: mukherjee2026maple
  title: 'MAPLE: Metadata Conditioned LLM Pretraining for Locale-Aware Question Answering'
  authors: Mukherjee A, Zhu Z, Anastasopoulos A
  year: 2026
  venue: Proceedings of the 2026 Conference on Empirical Methods in Natural Language Processing; arXiv 2601.15236
  doi: 10.18653/2026.emnlp-main.2053
  arxiv: '2601.15236'
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: thap
  note: 'General knowledge: models default to a single globally dominant answer when the locale changes; LocalNewsQA 18,700 items. Abstract read (arXiv v3). Pages not checked.'
- key: ye2026s2rc
  title: Score-Stratified Risk Control for Large Language Models under Distribution Shift
  authors: Ye Y, Wang Z, Cheng H, Chen W, Kailkhura B, Liu Y, Xu K
  year: 2026
  venue: arXiv preprint (v1, 20 December 2026)
  doi: 10.48550/arXiv.2612.33482
  arxiv: '2612.33482'
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: thap
  note: 'Selective-risk transfer under shift from labeled calibration data and unlabeled target scores. Abstract read only; read full text before use.'
- key: liu2026marginalrisk
  title: 'Marginal risk control does not imply within-question safety: A counterfactual-twin audit of selective medical question answering with LLMs'
  authors: Liu J, Qiao D, Zhang Y, Chen X
  year: 2027
  venue: Information Processing & Management 64(4):105393
  doi: 10.1016/j.ipm.2026.105393
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: trung_binh
  note: 'CONTENT NOT READ: Crossref record only (created 16 December 2026), no abstract. Do not cite before reading.'
- key: venerito2026abstain
  title: 'Abstain When Reasoning Runs Long: Token-Budget Gating and Its Harm-Dependent Limits in Medical Question Answering'
  authors: Venerito V, Lopalco G, Del Vescovo S, Tangaro S, Iannone F
  year: 2026
  venue: arXiv preprint (v1, 19 December 2026)
  doi: 10.48550/arXiv.2612.31769
  arxiv: '2612.31769'
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: thap
  note: 'Reasoning length as abstention signal, two open-weight models, MedQA and MedXpertQA. Abstract read. Optional.'
- key: aderinko2026disagreement
  title: 'Knowing When to Ask: Multi-LLM Disagreement for Biomedical Mapping Review'
  authors: Aderinko H, Ojetola A, Ahmed S
  year: 2026
  venue: arXiv preprint; accepted at IEEE BIBM 2026 according to the arXiv comment
  doi: 10.48550/arXiv.2612.31608
  arxiv: '2612.31608'
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: thap
  note: 'Vote-margin disagreement beat verbalized confidence in sample but not after held-out threshold selection. Abstract read. Optional.'
- key: guo2026serc
  title: 'Whose Risk Is It? Session-Level Risk Control for Selective Answering When Users Rephrase After a Refusal'
  authors: Guo Z, Lin Y, Qian Y, Lei CT, Zhao S, Lau CP
  year: 2026
  venue: arXiv preprint (v1, 2 December 2026)
  doi: 10.48550/arXiv.2612.03821
  arxiv: '2612.03821'
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: thap
  note: 'Per-query certificates inflate when users rephrase after a refusal. Abstract read. Optional (Limitations).'
- key: thio2026clinicalarena
  title: 'Artificial intelligence assistant versus manual search of national and local clinical guidelines by doctors (Clinical Arena): randomised crossover study'
  authors: Thio S, Tang D, Forbes G, Roberts J, Mayhew J, Wallia A, Murphy T, Healy J, Latifi S, Stahl D, Searle T, Teo JTH, Du Y, Dobson R
  year: 2026
  venue: arXiv preprint (v1, 17 December 2026)
  doi: 10.48550/arXiv.2612.29127
  arxiv: '2612.29127'
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: thap
  note: '156 UK doctors; fully correct 58% with the assistant v 46% with manual search of the same guidance. Abstract read. Optional (Implications).'
- key: nguyen2026viosce
  title: 'ViOSCE: Vietnamese Outpatient Simulated Clinical Encounters — evaluation kit, official scorer and leaderboard'
  authors: Nguyen DN
  year: 2026
  venue: Zenodo (software, version 1.5.1, 7 December 2026)
  doi: 10.5281/zenodo.24923875
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: thap
  note: 'Software deposit, no article found. Vietnamese history-taking and diagnosis benchmark; no MoH guideline named in the record. Zenodo description read. Author name order as in the record (Nguyen, Dai-Nghia).'
- key: pham2026vimedrad
  title: 'Unifying Medical Vision-Language Learning Across Imaging Modalities in Vietnamese: A Multimodal Dataset and Benchmark'
  authors: Pham NT, Pham TK, Nguyen TQ, Dang VD, Nguyen VMD, Nguyen TT, Nguyen DT, Nguyen TT, Nguyen PL
  year: 2026
  venue: arXiv preprint (v1, 19 December 2026); accepted at ICLR 2027 according to the arXiv comment
  doi: 10.48550/arXiv.2612.32104
  arxiv: '2612.32104'
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: thap
  note: 'Vietnamese radiology report dataset and benchmark. Abstract read. Name order as on arXiv; needs a check by the user. Optional.'
- key: nguyen2026viomure
  title: 'Do Language Models Cite What They Say? Evidence from ViOMuRe, a Vietnamese Benchmark for Citation-Grounded Question Answering'
  authors: Nguyen DB, Huynh TV, Nguyen KV, Nguyen NLT
  year: 2026
  venue: arXiv preprint (v1, 16 December 2026)
  doi: 10.48550/arXiv.2612.27085
  arxiv: '2612.27085'
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: thap
  note: 'Vietnamese citation-grounded QA, six domains, not medical guidance. Abstract read. Optional.'
- key: li2026ovarian
  title: 'Guideline concordance and expert-rated potential harm of large language model responses to ovarian stimulation recommendations: a comparative study of four platforms'
  authors: Li Y, Jia Z, Wang P, Shi M, Guo Y
  year: 2026
  venue: Frontiers in Medicine 13:2025731; PMID 43200961
  doi: 10.3389/fmed.2026.2025731
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: thap
  note: 'ESHRE 2025; strict concordance 64%, 0%, 20%, 8%; errors included altered gonadotropin dose boundaries. Abstract read. Optional.'
- key: muslu2026tuber
  title: 'Alignment of large language model-generated meal plans with national nutrient reference values: A comparative analysis of five models'
  authors: Muslu M, Karlı K, Çelik SN
  year: 2026
  venue: Nutrition and Health (online ahead of print, 15 October 2026); PMID 42878540
  doi: 10.1177/02601060261499542
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: thap
  note: 'Türkiye Dietary Guidelines 2022 reference values; descriptive. Abstract read. Optional.'
- key: sonoda2026jdrbe
  title: 'Reasoning, Image Input, and Prompt Language of Open-Weight Vision-Language Models on the Japanese Diagnostic Radiology Board Examination: Comparative Evaluation Study'
  authors: Sonoda Y, Yamagishi Y, Hirano Y, Miki S, Nakao T, Hanaoka S, Nomura Y, Hamada A, Kanemaru N, Miyo R, Takahashi MM, Hosoi R, Yoshikawa T, Abe O
  year: 2026
  venue: JMIR AI 5:e107182; PMID 43227339
  doi: 10.2196/107182
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: thap
  note: '29 open-weight models; English prompts generally outperformed Japanese prompts. Abstract read. Optional (H2, self-hosted models).'
- key: tenev2026seeingred
  title: 'Models Seeing Red: Causal Evaluation of Model Capabilities Using Label Randomization with an Application to VLMs'
  authors: Tenev NH
  year: 2026
  venue: arXiv preprint (v1, 14 December 2026)
  doi: 10.48550/arXiv.2612.21601
  arxiv: '2612.21601'
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: thap
  note: 'Label randomization and placebo testing for model evaluation; not clinical. Abstract read. Optional (Discussion of the decoy).'
- key: vandakudari2026swap
  title: 'Would It Say That About Any System? Swap Tests Expose Generic Credit in LLM Threat-Model Evaluation'
  authors: Vandakudari S, Aggarwal P
  year: 2026
  venue: arXiv preprint (v1, 14 December 2026)
  doi: 10.48550/arXiv.2612.23106
  arxiv: '2612.23106'
  checked_by_human: false
  source: lit-scout 2026-12-23
  group: moi
  overlap: thap
  note: 'Swap test and generic checklist as controls in LLM evaluation; security domain. Abstract read. Optional.'
```

Priority if only a few are added: `li2026abpa`, `rajesh2026manana`, `mukherjee2026maple`; then `liu2026marginalrisk` and `ye2026s2rc` after they are read.

## 9. Not done, and unknown

- Liu et al. (IP&M), the four ACL Anthology items in section 4 and the three watch-list items were not read. Their relevance is a guess from titles.
- Whether ViOSCE draws on MoH documents is not stated in its record. The Hugging Face dataset card was not opened.
- "Accepted at NeurIPS 2026 / ICLR 2027 / ICAIL 2026 / IEEE BIBM 2026" are the authors' statements in arXiv comments, not checked against proceedings.
- arXiv dates: for some identifiers that begin with 2612 the API field `published` shows an earlier month (for example 2612.31608 shows 31 October 2026). The identifiers are verified; the first-posted date of those items is unclear.
- This workflow's rule 1 overrode two standing instructions of the lit-scout role: no file was written under `review/lit/`, and `manuscript/references.yaml` was not extended. The user or the calling agent decides on section 8.
