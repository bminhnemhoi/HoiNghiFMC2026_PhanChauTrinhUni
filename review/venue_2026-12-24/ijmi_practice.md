# What IJMI published on large language models, October 2025 to December 2026

Evidence on editorial practice, to set beside the scope text of the guide for authors. Compiled 24 December 2026 by an AI
assistant from open metadata services only. No article full text was read; every class below comes from the PubMed
abstract (or from the title where PubMed has no abstract). All pages and services named here were accessed on
24 December 2026.

## 1. Answer in short

1. **Class B studies are still being accepted.** Of 117 IJMI records about large language models (LLMs) in the set,
   76 are evaluations of model output or benchmarks without deployment (class B), 3 report deployment or
   human-user outcomes (class A), 33 are reviews, letters, surveys or other (class C) and 5 are unclear.
   Class B acceptances per quarter did not fall after the scope text changed: 13 in January to March 2026,
   13 in April to June, 14 in July to September, 10 in October to 16 December 2026 (quarter not complete).
2. **The scope sentence that names LLMs can be dated to 30 or 31 March 2026.** Archived copies of the journal's home page
   on ScienceDirect carry the earlier wording on 30 March 2026 (05:00 UTC) and the present wording on 31 March 2026
   (03:00 UTC).
3. **22 class B studies were both received and accepted after that date** (received 1 April to 25 September 2026,
   accepted 27 May to 16 December 2026). They include answer-quality and guideline-concordance evaluations of public
   chatbots, vignette benchmarks and an audit of small open-weight models, none with deployment in the abstract.
4. **A restriction on AI studies was already in the scope text from January 2025 at the latest** (softer, and without the
   words large language models). The journal accepted class B LLM studies steadily under that earlier text as well.
5. **Limit of this evidence:** only accepted papers are visible. Desk rejections are not, so the data cannot give the
   chance that a class B submission is sent to review.

## 2. Sources and queries

Client name sent with every request: `metadata-survey/1.0`. No e-mail address, key, project name or personal name was sent.

**Crossref REST API** (`https://api.crossref.org/works`)

| # | Request | Result |
|---|---|---|
| C1 | `filter=issn:1386-5056,from-pub-date:2025-10-01&query=large+language+model&rows=100&select=DOI,title,published,type` | 121 matches, ranked by relevance; used as a first look only |
| C2 | `filter=issn:1386-5056,from-pub-date:2025-10-01&rows=200&cursor=*` with `select=DOI,title,published,published-online,published-print,issued,created,abstract,assertion,type,volume,subtitle,author` (4 pages) | 739 records, the full list for the period |
| C3 | `filter=issn:1386-5056,from-pub-date:2025-01-01&rows=12` with `query=` each of: `editorial scope`; `editorial artificial intelligence journal`; `aims and scope medical informatics journal editor`; `from concept to clinic`; `clinical translation roadmap` | no record whose title announces a change of scope |
| C4 | `filter=alternative-id:S1386505623001685` and `filter=alternative-id:S1386505621001362` | the two editorials that the earlier scope text pointed to (section 5) |

Crossref holds no abstract and no received or accepted date for this journal: 0 of 739 records had an abstract, and the
`assertion` field carries only publisher, title, journal, link, content type and copyright. The `published` date in
Crossref is the cover date of the issue, which runs about three months ahead (records dated March 2027 already exist).
Abstracts and history dates therefore come from PubMed.

**NCBI E-utilities** (`https://eutils.ncbi.nlm.nih.gov/entrez/eutils/`, no key, fewer than 3 requests per second)

| # | Request | Result |
|---|---|---|
| P1 | esearch `"Int J Med Inform"[jour] AND ("2025/10/01"[dp] : "2027/12/31"[dp])` | 711 records |
| P2 | esearch `"Int J Med Inform"[jour] AND ("2025/07/01"[edat] : "2027/12/31"[edat])` | 668 records, all inside P1 |
| P3 | esearch P2 AND (`"large language model"[tiab]` OR `"large language models"[tiab]` OR `LLM[tiab]` OR `LLMs[tiab]` OR `ChatGPT[tiab]` OR `GPT[tiab]` OR `"GPT-4"[tiab]` OR `"generative AI"[tiab]` OR `"generative artificial intelligence"[tiab]` OR `chatbot[tiab]` OR `chatbots[tiab]` OR `"language model"[tiab]` OR `"language models"[tiab]` OR `"Large Language Models"[mesh]` OR `"Generative Artificial Intelligence"[mesh]`) | 139 records |
| P4 | esearch `"Int J Med Inform"[jour] AND 2026[dp]` AND (`"large language model"[tiab]` OR `"large language models"[tiab]` OR `LLM[tiab]` OR `ChatGPT[tiab]` OR `GPT[tiab]`) | 103 records |
| P5 | esearch `"Int J Med Inform"[jour] AND (editorial[pt] OR scope[ti] OR "aims and scope"[tiab] OR "editor-in-chief"[tiab])`, publication dates 2024 to 2027; then esummary | 9 records (section 5) |
| P6 | efetch (XML) for the 711 records of P1, five batches | title, abstract, author keywords, publication types, history dates |

All 711 PubMed records match a Crossref DOI from C2. The 28 Crossref-only records are 24 "Editorial Board" pages, one
reviewer acknowledgement and three research articles registered on 21 to 24 December 2026 that PubMed does not hold yet
(none has an LLM term in its title). 702 of the 711 PubMed records carry received and accepted dates; all records
classified below do.

**Internet Archive** (`https://archive.org/wayback/available`, `http://web.archive.org/cdx/search/cdx`, and archived
copies under `http://web.archive.org/web/<timestamp>id_/<url>`): see section 5.

**Saved file** `ijmi_guide.txt` (guide for authors as shown on 24 December 2026): used for the present wording.

## 3. How the set was built and classified

- A regular expression was run over title, abstract and author keywords of all 711 PubMed records. A strict pattern
  (large language model, LLM, ChatGPT, GPT, generative AI, names of model families) matched 133 records. A broad
  pattern (adding chatbot, language model, prompt, retrieval-augmented, foundation model, AI scribe, conversational
  agent, generative, and similar) matched 171.
- All 133 strict matches and 19 further records (chatbot and AI scribe papers, records without an abstract) were read
  in abstract: 152 records. The other 19 broad-only matches were not read in full; eight of them were checked at the
  matching sentence and were general AI or language-processing papers (the word prompt used in its everyday sense,
  chatbots listed among many tools). The six records that P3 found and the reading did not classify are among these.
- Result: **117 core records** (an LLM or a generative chatbot is the object or the main method), **11 adjacent
  records** (chatbots, ambient scribes or transformer models where the abstract does not name an LLM) and **24
  peripheral records** (an LLM is mentioned in passing; not counted).
- Period: every record with an issue date from October 2025 onward. Because issue dates run ahead, this covers papers
  accepted from about mid 2025 to 16 December 2026 and placed in issues dated October 2025 to March 2027.

Classes, decided from the abstract only:

| Class | Meaning |
|---|---|
| A1 | The model is integrated or deployed in a care setting, or outcomes of real patients or providers in care are reported |
| A2 | Controlled experiment with human users (clinicians, students, patients) and human outcomes, without clinical deployment |
| B | Evaluation of model answers, a benchmark, or development and offline validation of a method, without deployment |
| C | Review, letter, editorial, survey, or other paper that is not an evaluation of a model |
| unclear | The abstract does not decide between A and B, or there is no abstract |

A1 and A2 together are class A of the task. One reader (an AI assistant) assigned the classes; there was no second
reader.

## 4. Counts

### 4.1 By quarter of acceptance (core records)

| Accepted in | A1 | A2 | B | C | unclear | Total | All IJMI research records accepted in the quarter (same set) |
|---|---|---|---|---|---|---|---|
| 2025 Q2 (partial, see note) | 0 | 0 | 8 | 0 | 1 | 9 | 58 |
| 2025 Q3 | 0 | 0 | 7 | 3 | 0 | 10 | 73 |
| 2025 Q4 | 0 | 0 | 11 | 5 | 0 | 16 | 94 |
| 2026 Q1 | 0 | 1 | 13 | 6 | 0 | 20 | 109 |
| 2026 Q2 | 1 | 0 | 13 | 6 | 2 | 22 | 120 |
| 2026 Q3 | 1 | 0 | 14 | 8 | 2 | 25 | 131 |
| 2026 Q4 (to 16 December, not complete) | 0 | 0 | 10 | 5 | 0 | 15 | 92 |
| Total | 2 | 1 | 76 | 33 | 5 | 117 | 677 |

Notes. The last column counts PubMed records of the journal other than letters, errata and editorials, from the same
711-record set. 2025 Q2 is partial because only papers placed in issues dated October 2025 or later are in the set.
2026 Q4 is not complete: the latest acceptance in the data is 16 December 2026 and PubMed indexing lags by days to weeks.
The 33 class C records are 20 reviews, 4 letters, 1 editorial and 8 other (surveys, case studies, papers that use an LLM as an
instrument).

### 4.2 Before and after the change of the scope text (30 or 31 March 2026)

| Received | A1 | A2 | B | C | unclear | Total |
|---|---|---|---|---|---|---|
| before 31 March 2026 | 1 | 1 | 54 | 22 | 3 | 81 |
| on or after 31 March 2026 | 1 | 0 | 22 | 11 | 2 | 36 |

- Class B records accepted on or after 1 April 2026: 37. Of these, 22 were also received on or after 31 March 2026
  and 15 were received earlier.
- Among core records received on or after 31 March 2026 and already accepted, class B is 22 of 36; class A1 is 1.
- Days from receipt to acceptance, class B: median 98.5 for papers received before the change (n = 54) and
  83 for papers received after it (n = 22). The second figure is biased downward: papers received late in 2026 that
  take long are not accepted yet and so are not in the data.

Class B records received and accepted after the change:

| DOI | Received | Accepted | Days | Basis of class B (from the abstract) |
|---|---|---|---|---|
| 10.1016/j.ijmedinf.2026.106673 | 2026-04-01 | 2026-08-16 | 137 | vision-language model output for 100 patients rated by two reviewers |
| 10.1016/j.ijmedinf.2026.106834 | 2026-04-05 | 2026-11-27 | 236 | twelve models on published case conferences |
| 10.1016/j.ijmedinf.2026.106514 | 2026-04-13 | 2026-05-27 | 44 | six agent models in a simulated record environment built from a public database |
| 10.1016/j.ijmedinf.2026.106633 | 2026-04-20 | 2026-07-22 | 93 | two chatbots on 44 queries rated by audiologists |
| 10.1016/j.ijmedinf.2026.106650 | 2026-05-01 | 2026-08-05 | 96 | local multi-agent manuscript-editing tool tested on six manuscripts |
| 10.1016/j.ijmedinf.2026.106827 | 2026-05-07 | 2026-11-22 | 199 | LLM-assisted reasoning framework on a synthetic benchmark |
| 10.1016/j.ijmedinf.2026.106852 | 2026-05-09 | 2026-12-04 | 209 | four open-weight models in 24 scripted dialogue scenarios (called pre-deployment safety evaluation) |
| 10.1016/j.ijmedinf.2026.106605 | 2026-05-12 | 2026-07-09 | 58 | LLM-assisted coding pipeline used to audit two benchmark datasets |
| 10.1016/j.ijmedinf.2026.106729 | 2026-05-12 | 2026-09-15 | 126 | fine-tuned compact model compared with larger models on held-out cases |
| 10.1016/j.ijmedinf.2026.106652 | 2026-05-14 | 2026-08-06 | 84 | multi-agent triage system on a public benchmark and handbook cases |
| 10.1016/j.ijmedinf.2026.106594 | 2026-05-26 | 2026-07-05 | 40 | three models, repeated generation for six scenarios |
| 10.1016/j.ijmedinf.2026.106636 | 2026-05-29 | 2026-07-24 | 56 | ChatGPT on 10 patient questions at two time points rated by gynaecologists |
| 10.1016/j.ijmedinf.2026.106603 | 2026-06-11 | 2026-07-07 | 26 | six chatbots on 36 simulated questions scored against a guideline-informed standard (abstract says AI chatbots, not LLM) |
| 10.1016/j.ijmedinf.2026.106770 | 2026-06-17 | 2026-10-11 | 116 | GPT-5 and resident rewrites of 59 discharge summaries compared with linguistic metrics |
| 10.1016/j.ijmedinf.2026.106687 | 2026-07-13 | 2026-08-27 | 45 | one retrieval-augmented platform on 960 vignette prompts |
| 10.1016/j.ijmedinf.2026.106739 | 2026-07-13 | 2026-09-23 | 72 | oncology decision-support system: 110 queries rated by three oncologists (LLM not named; retrieval and prompts mentioned) |
| 10.1016/j.ijmedinf.2026.106727 | 2026-07-22 | 2026-09-14 | 54 | agent framework on a public intensive-care database, external validation |
| 10.1016/j.ijmedinf.2026.106808 | 2026-07-29 | 2026-11-06 | 100 | LLM-based meal guidance agent, retrospective proof of concept |
| 10.1016/j.ijmedinf.2026.106824 | 2026-07-29 | 2026-11-19 | 113 | prompt optimisation framework on 980 annotated records |
| 10.1016/j.ijmedinf.2026.106764 | 2026-08-19 | 2026-10-07 | 49 | prespecified conjoint audit of seven models (six small open-weight) on synthetic choice sets |
| 10.1016/j.ijmedinf.2026.106825 | 2026-09-15 | 2026-11-20 | 66 | six public chatbots on 20 questions, scored for concordance with official sources |
| 10.1016/j.ijmedinf.2026.106869 | 2026-09-25 | 2026-12-16 | 82 | retrieval-augmented complaint-handling workflow on 100 cases |

### 4.3 Answer to the question

Yes. Class B studies were accepted in every quarter of 2026, at 10 to 14 per quarter, before and after the scope text
changed, and 22 of them entered the journal after the change. In the same months only one core record received after
the change is class A1 (an on-site report-simplification system tested with outpatients), plus one adjacent record (an
ambient scribe deployed in 48 hospitals).

## 5. Dating the scope change

The present guide (saved copy of 24 December 2026) says that studies focusing only on AI, machine learning, deep learning
or large language models "will only be considered when integrated into clinical systems" that show impact through
external validation and clinical outcome evaluation. Its out-of-scope list names studies whose main outcome is technical
model performance without prospective deployment, validated patient or provider outcomes, or a documented clinical
translation roadmap, and it names algorithm performance evaluations without clinical implementation or patient impact
assessment.

**Guide for authors page itself: cannot be dated.** The Wayback availability service returns 23 February 2024 as the
closest usable copy of `https://www.sciencedirect.com/journal/international-journal-of-medical-informatics/publish/guide-for-authors`
for seven of the nine dates asked between June 2024 and December 2026, and no copy for the other two. The capture index lists three
captures since 2024: 3 January 2024, 23 February 2024 and 17 October 2026; the last one is an HTTP 403 page. The two
copies of 2024 contain none of the phrases searched (large language model, out of scope, integrated into clinical
systems, algorithm performance). The old address on elsevier.com has a copy of 3 August 2023 and only redirects since
2024. For the separate aims-and-scope page on ScienceDirect the closest copy is of 25 September 2020, and the capture
index lists none since 2024.

**Two other publisher pages carry the aims and scope text and are archived:** the Elsevier shop page of the journal and
the journal's home page on ScienceDirect. Their archived copies were fetched and searched for the phrases above.

| Publisher page (archived copy) | Capture date (UTC) | What the scope text says about AI studies |
|---|---|---|
| `shop.elsevier.com/journals/international-journal-of-medical-informatics/1386-5056` | 13 April 2024; 11 September 2024 | No out-of-scope list. Decision support with AI and machine learning is in scope; authors are pointed to the journal's checklist editorial of 2021 |
| same page | 18 January 2025; 13 May 2025; 6 August 2025; 12 December 2025 | **Earlier restriction.** AI studies are considered if integrated into clinical systems or if they evaluate impact on clinical implementation. Image-analysis papers that report only algorithm performance are out of scope. The journal says it is not interested in model description or performance comparison without novelty in method or deployment, and asks in-silico studies for a clinical application or a test on data from elsewhere. Large language models are not named |
| `www.sciencedirect.com/journal/international-journal-of-medical-informatics` (journal home) | 21 March 2026; 28 March 2026; 30 March 2026 05:00 | Same earlier wording |
| same page | 31 March 2026 02:59; then one copy a day to 6 April 2026 | **Present wording**: the sentence that names large language models, and the out-of-scope list with technical performance without deployment and the translation roadmap |
| shop page | 12 April 2026; 22 July 2026 | Present wording |
| guide for authors, saved file `ijmi_guide.txt` | 24 December 2026 | Present wording |

The wording was read in the shop copies of 13 April 2024, 11 September 2024, 18 January 2025, 12 December 2025 and
12 April 2026 and in the home-page copies of 28 March and 31 March 2026. The other copies were checked by counting the
same phrases; the counts matched the neighbouring copy that was read.

Archive timestamps, to reopen a copy as `http://web.archive.org/web/<timestamp>/<address>`: shop page 20240413045714,
20240911143109, 20250118014349, 20250513043412, 20250806220814, 20251212104845, 20260412034331, 20260722022917;
journal home 20260321092954, 20260328044559, 20260329000054 (error page), 20260330050024, 20260331025925,
20260401031823, 20260402000927, 20260403002428, 20260404024817, 20260405125603, 20260406000658; guide for authors
20240103200301, 20240223142546.

So the text changed in two steps:

1. between 11 September 2024 and 18 January 2025: a first restriction on AI studies (no mention of LLMs);
2. between 30 March 2026 05:00 UTC and 31 March 2026 03:00 UTC: the present wording, which names LLMs.

Limits of the dating: the dates are those of the journal home page and the shop page, not of the guide page; the guide
may have changed some days earlier or later. One archived copy (29 March 2026) came back as an Internet Archive error
page and was not used. The capture index of the Internet Archive failed with a service-offline page for two further
queries (other captures of the shop page between December 2025 and April 2026; the `/about/` pages in 2025 and 2026):
not fetched.

**Editorials.** PubMed (P5) lists these IJMI editorials since 2025; PubMed has no abstract for any of them and the full
texts were not fetched (ScienceDirect refuses automated requests), so their content is not known here.

| DOI | Title | Authors (PubMed) | Online |
|---|---|---|---|
| 10.1016/j.ijmedinf.2025.105908 | Digital transformation for better health and well-being in the European Region | Novillo-Ortiz D, Labrique A, de Barros J, Saigí-Rubió F, De Fatima Marin H | 10 April 2025 |
| 10.1016/j.ijmedinf.2025.106014 | Modeling unknowns: A vision for uncertainty-aware machine learning in healthcare | Campagner A, Biganzoli EM, Balsano C, Cereda C, Cabitza F | 25 June 2025 |
| 10.1016/j.ijmedinf.2026.106399 | Obstacle and the medium: a leadership compass for digital health strategy | Moura LA Jr | 20 March 2026 |
| 10.1016/j.ijmedinf.2026.106461 | Large Language Models and the return of knowledge engineering | Bellazzi R | 30 April 2026 |
| 10.1016/j.ijmedinf.2026.106774 | The bedside consequences of model design | Bellini V, Panizzi M, Bignami E | 15 October 2026 |
| 10.1016/j.ijmedinf.2026.106787 | Medical informatics as a specialty in Argentina | de Quirós FGB | 27 October 2026 |

No editorial of 2025 or 2026 has a title that announces a change of scope. The editorial on LLMs (received 26 April
2026, accepted 28 April 2026) appeared four weeks after the scope text changed; whether it discusses scope is not known.
The earlier scope text pointed authors to two older editorials, found through Crossref (C4): "Artificial intelligence
in healthcare and IJMI scope" (Marin H; volume 177, September 2023; DOI 10.1016/j.ijmedinf.2023.105150) and "The need
to separate the wheat from the chaff in medical informatics" (Cabitza F, Campagner A; volume 153, September 2021; DOI
10.1016/j.ijmedinf.2021.104510). The guide of 24 December 2026 (saved file) still links both in its section on
artificial intelligence articles. Their texts were not fetched.

## 6. What this evidence can and cannot show

It can show:

- that the journal accepted class B LLM studies in every quarter of 2026, including 22 that were submitted after the
  present scope text went online, the latest accepted on 16 December 2026;
- that the count of class B acceptances per quarter did not drop after the change;
- that class A studies are rare among the journal's LLM papers (3 core records and 1 adjacent record in the whole set).

It cannot show:

- **the rejection rate.** Only accepted papers are in the metadata. The journal may now reject most class B
  submissions at the desk and still accept the numbers seen here; the data are silent on that;
- **what the editors required.** An abstract does not show whether a paper was accepted because it added a translation
  roadmap, external validation or the journal's machine learning checklist (all named in the guide), or because of
  the way it was framed;
- **deployment hidden in the full text.** Classes come from abstracts. A class B abstract may belong to a paper with a
  pilot in the body, and a paper that says deployed may report only accuracy (5 records are marked unclear for this
  reason);
- **the future.** Acceptance lags submission by a median of about three months, so papers accepted up to December
  2026 were mostly submitted by September 2026. Enforcement may tighten later, and a change of editor or of handling
  editors would not show in these data;
- **the exact day the guide changed.** The date comes from two other publisher pages (section 5);
- **reliability of the classes.** One AI reader, no second reader, no agreement statistic.

Other limits: PubMed received dates are the publisher's; a paper transferred or resubmitted may carry a later date
than its first submission. The last weeks of 2026 are under-covered.

## 7. Opinion of the compiler (not fact)

- Opinion: for LLM papers, practice at IJMI through December 2026 has been more permissive than the scope text reads.
  The text has restricted AI studies without clinical integration since early 2025, and offline evaluations kept
  being accepted at a steady rate under both versions.
- Opinion: this lowers, but does not remove, the risk that a study of model answers without deployment is returned
  without review. The present text gives an editor a written ground to do so, and the data cannot say how often it
  is used.
- Opinion: the accepted class B papers received after the change that are closest to an audit of model answers against
  guidance are the ones to read in full before deciding (not done here): 2026.106825 (concordance of public chatbots
  with official guidance), 2026.106764 (prespecified audit of seven models, six of them small open-weight),
  2026.106852 (four open-weight models, framed as a pre-deployment safety evaluation), 2026.106603 (guideline-informed
  triage safety) and, received two weeks before the change, 2026.106456 (guideline concordance on 40 scenarios).
  Several of these abstracts frame the work as a safety or pre-deployment evaluation; whether that framing mattered
  to the editors is a guess.

## 8. Not fetched

- Full text of any article or editorial (publisher site refuses automated requests).
- A dated copy of the guide for authors page from 2025 or 2026 (none archived in usable form).
- Internet Archive capture lists for two queries (service offline at the time of the request).
- Rejection or desk-rejection figures of the journal (not in any metadata service used).

## 9. Core list: IJMI records about large language models

117 records, in order of acceptance. Online = electronic publication date in PubMed. All DOIs resolve under
`https://doi.org/`. The basis column is a paraphrase of the abstract.

| DOI | Title | Online | Received | Accepted | Class | Basis |
|---|---|---|---|---|---|---|
| 10.1016/j.ijmedinf.2025.105999 | Artificial intelligence vs human expertise: A comparison of plantar fascia thickness measurements through MRI imaging | 2025-06-03 | 2025-02-15 | 2025-05-30 | B | ChatGPT-4 measurements on archived MRI compared with a clinician |
| 10.1016/j.ijmedinf.2025.106006 | Development and evaluation of a retrieval-augmented large language model framework for enhancing endodontic education | 2025-06-03 | 2025-04-28 | 2025-06-02 | B | RAG chatbot for dental education scored by experts on 11 questions |
| 10.1016/j.ijmedinf.2025.106013 | Clinical feasibility of AI Doctors: Evaluating the replacement potential of large language models in outpatient settings for central nervous system tumors | 2025-06-12 | 2025-05-09 | 2025-06-11 | B | three models on 338 retrospective outpatient cases |
| 10.1016/j.ijmedinf.2025.106022 | From text to data: Open-source large language models in extracting cancer related medical attributes from German pathology reports | 2025-07-02 | 2025-05-22 | 2025-06-20 | B | open models extracting attributes from pathology reports against a gold standard |
| 10.1016/j.ijmedinf.2025.106026 | Comparing the accuracy of large language models and prompt engineering in diagnosing realworld cases | 2025-06-25 | 2025-01-15 | 2025-06-22 | B | four models diagnosing 1,122 retrospective records |
| 10.1016/j.ijmedinf.2025.106027 | Artificial intelligence for solving pediatric clinical cases: A Retrieval-Augmented approach utilizing Llama3.2 and structured references | 2025-06-23 | 2025-02-03 | 2025-06-22 | B | Llama with RAG on multiple-choice question sets |
| 10.1016/j.ijmedinf.2025.106029 | Deep learning-based in-ambulance speech recognition and generation of prehospital emergency diagnostic summaries using LLMs | 2025-07-07 | 2025-02-22 | 2025-06-28 | unclear | speech recognition plus LLM summaries; a shorter documentation time is reported but use in service is not stated |
| 10.1016/j.ijmedinf.2025.106034 | Comparing ChatGPT and physicians' answers to endometriosis questions on Reddit: A blind expert evaluation | 2025-07-01 | 2025-05-24 | 2025-06-30 | B | ChatGPT and physician answers to forum questions rated by experts |
| 10.1016/j.ijmedinf.2025.106035 | Enhancing AI for citation screening in literature reviews: Improving accuracy with ensemble models | 2025-07-01 | 2025-04-19 | 2025-06-30 | B | LLM ensembles for citation screening |
| 10.1016/j.ijmedinf.2025.106047 | AI in primary care: Comparing ChatGPT and family physicians on patient queries | 2025-07-12 | 2025-02-16 | 2025-07-11 | B | ChatGPT-4o and family physicians on 200 questions rated by experts |
| 10.1016/j.ijmedinf.2025.106048 | Leveraging open-source large language models (LLMs) in scoping reviews: a case study on disability and AI applications | 2025-07-23 | 2025-03-06 | 2025-07-11 | B | open models for screening and extraction in a scoping review |
| 10.1016/j.ijmedinf.2025.106053 | LLM-powered breast cancer staging from PET/CT reports: a comparative performance study | 2025-07-19 | 2025-06-06 | 2025-07-17 | B | four models staging 111 fictitious reports |
| 10.1016/j.ijmedinf.2025.106080 | New generative artificial intelligence model: ScholarGPT's performance on dental avulsion | 2025-08-13 | 2025-06-01 | 2025-08-07 | B | one chatbot on 22 questions |
| 10.1016/j.ijmedinf.2025.106088 | Diagnostic performance of newly developed large language models in critical illness cases: A comparative study | 2025-08-23 | 2025-07-07 | 2025-08-20 | B | four models on 50 published cases |
| 10.1016/j.ijmedinf.2025.106091 | Performance and improvement strategies for adapting generative large language models for electronic health record applications: A systematic review | 2025-08-28 | 2025-06-20 | 2025-08-23 | C | systematic review |
| 10.1016/j.ijmedinf.2025.106104 | Integrating rule-based NLP and large language models for statin information extraction from clinical notes | 2025-09-06 | 2025-07-23 | 2025-08-29 | B | rule-based plus LLM extraction pipeline, retrospective validation against chart review |
| 10.1016/j.ijmedinf.2025.106110 | Psychosocial challenges and substance use among suicidal autistic individuals on social media: LLM-assisted keyword generation with human-in-the-loop refinement | 2025-09-15 | 2025-03-24 | 2025-09-01 | C | other: LLM used to generate keywords for a social media analysis |
| 10.1016/j.ijmedinf.2025.106116 | Extracting language information from clinical notes using large language models | 2025-09-16 | 2025-07-23 | 2025-09-15 | B | LLM entity recognition on two annotated note sets |
| 10.1016/j.ijmedinf.2025.106130 | Balancing readability and referencing in AI-generated patient education materials for spinal surgery | 2025-10-03 | 2025-07-29 | 2025-09-30 | C | letter |
| 10.1016/j.ijmedinf.2025.106136 | MedARC: Adaptive multi-agent refinement and collaboration for enhanced medical reasoning in large language models | 2025-10-13 | 2025-08-02 | 2025-10-06 | B | multi-agent framework on question-answering benchmarks |
| 10.1016/j.ijmedinf.2025.106164 | Comparative evaluation of ChatGPT and Gemini in brain-computer interfaces patient education: A multi-dimensional analysis of reliability, accuracy, comprehensibility, and readability | 2025-10-23 | 2025-09-13 | 2025-10-18 | B | two chatbots on 13 patient questions rated by a panel |
| 10.1016/j.ijmedinf.2025.106171 | Learning from experts: A self-improving LLM framework for study population generation in clinical research | 2025-10-30 | 2025-04-14 | 2025-10-27 | B | framework generating study populations, tested on 254 published studies |
| 10.1016/j.ijmedinf.2025.106172 | Evaluating the performance of Large language models in rheumatology for connective tissue Diseases: DeepSeek-R1, ChatGPT-4.0, Copilot, and Gemini-2.0 | 2025-11-12 | 2025-03-23 | 2025-10-27 | B | four models on 250 questions rated by clinicians |
| 10.1016/j.ijmedinf.2025.106190 | Development and application of DAISY framework for benchmarking AI generated vs human-written abstracts in dental research | 2025-11-20 | 2025-03-04 | 2025-11-16 | B | AI-written and human-written abstracts rated by experts |
| 10.1016/j.ijmedinf.2025.106202 | An AI-Assisted Adaptive Boolean Rubric for exercise prescription evaluation: A pilot validation study | 2025-11-23 | 2025-09-27 | 2025-11-21 | B | GPT-4-generated scoring rubric tested by 12 experts on five cases |
| 10.1016/j.ijmedinf.2025.106205 | AI-assisted literature screening: A hybrid approach using large language models and retrieval-augmented generation | 2025-11-24 | 2025-08-20 | 2025-11-23 | B | LLM with RAG for literature screening |
| 10.1016/j.ijmedinf.2025.106213 | Incorporating information retrieval into AI chatbots for patient education on thyroid eye disease | 2025-11-30 | 2025-09-23 | 2025-11-28 | B | three chatbots on 15 patient questions rated blind |
| 10.1016/j.ijmedinf.2025.106224 | Generative artificial intelligence as a source of advice on resuscitation and first aid for laypeople: A scoping review | 2025-12-13 | 2025-06-26 | 2025-12-10 | C | scoping review |
| 10.1016/j.ijmedinf.2025.106227 | Vision-language models in diagnostic imaging: review of technical advances, clinical validation, and practical deployment | 2025-12-28 | 2025-09-16 | 2025-12-16 | C | narrative review |
| 10.1016/j.ijmedinf.2025.106230 | Efficient medical NER with limited data: Enhancing LLM performance through annotation guidelines | 2025-12-18 | 2024-11-24 | 2025-12-17 | B | prompt patterns for entity recognition on three corpora |
| 10.1016/j.ijmedinf.2025.106231 | Advancing healthcare with large language models: A scoping review of applications and future directions | 2025-12-22 | 2025-01-26 | 2025-12-17 | C | scoping review |
| 10.1016/j.ijmedinf.2025.106246 | An old disease, a new linguistic challenge for large language models: patient education on psoriasis and psoriatic arthritis in an underrepresented medical language | 2026-01-10 | 2025-11-30 | 2025-12-26 | B | seven models writing patient brochures, scored with readability and DISCERN |
| 10.1016/j.ijmedinf.2025.106247 | Leveraging large language models to automate the identification of healthcare access barriers for veterans | 2025-12-30 | 2025-06-05 | 2025-12-27 | B | LLM classification of 2,000 annotated notes |
| 10.1016/j.ijmedinf.2025.106248 | A scoping review: how evaluation methods shape our understanding of ChatGPT's effectiveness in healthcare | 2025-12-31 | 2025-11-21 | 2025-12-27 | C | scoping review |
| 10.1016/j.ijmedinf.2025.106250 | Large language models versus healthcare professionals in providing medical information to patient questions: A systematic review | 2025-12-31 | 2025-09-23 | 2025-12-28 | C | systematic review |
| 10.1016/j.ijmedinf.2026.106268 | Predicting emergency mortality risk in traumatic brain injury: comparative analysis of machine learning and large language model GPT-5 | 2026-01-05 | 2025-11-12 | 2026-01-04 | B | support vector machine and GPT-5 on one retrospective dataset |
| 10.1016/j.ijmedinf.2026.106270 | Large Language Models' Performances regarding logical observation identifiers names and codes mapping in laboratory medicine: A comparative analysis of ChatGPT-4.0, Gemini, and Perplexity | 2026-01-06 | 2025-07-10 | 2026-01-04 | B | three models mapping 75 laboratory items to codes |
| 10.1016/j.ijmedinf.2026.106272 | Assessing the safety of patient-centred discharge medication instructions generated by an AI model | 2026-01-08 | 2025-07-15 | 2026-01-07 | B | GPT-4o instructions for 140 public-database discharge summaries rated by experts |
| 10.1016/j.ijmedinf.2026.106276 | Automated extraction of fluoropyrimidine treatment and treatment-related toxicities from clinical notes using natural language processing | 2026-01-10 | 2025-09-29 | 2026-01-09 | B | extraction methods including LLM prompting on 236 annotated notes |
| 10.1016/j.ijmedinf.2026.106291 | "Calibration or contamination?" Reassessing the evaluation of large language models for clinical mortality prediction | 2026-01-14 | 2026-01-13 | 2026-01-13 | C | letter |
| 10.1016/j.ijmedinf.2026.106296 | Less time Coding, more time Caring: Performance evaluation of ChatGPT-5 for ICD-10 coding of radiology reports | 2026-01-17 | 2025-12-17 | 2026-01-15 | B | ChatGPT-5 coding fictitious radiology reports |
| 10.1016/j.ijmedinf.2026.106315 | Bridging performance and uncertainty: Cautionary notes on machine learning and large language models in TBI prognostication | 2026-01-28 | 2026-01-27 | 2026-01-27 | C | letter |
| 10.1016/j.ijmedinf.2026.106316 | Large language models as second reviewers for medical errors in real-world internal medicine reports: a prospective comparative study of open- and closed-source models | 2026-02-09 | 2025-11-13 | 2026-01-28 | B | three models locating planted or confirmed errors in 102 reports, offline |
| 10.1016/j.ijmedinf.2026.106339 | Agentic memory-augmented retrieval and evidence grounding for medical question-answering tasks | 2026-02-07 | 2025-08-18 | 2026-02-02 | B | agent system on five question-answering benchmarks |
| 10.1016/j.ijmedinf.2026.106340 | Integrating semantic retrieval and chain-of-thought reasoning in small language models for SNOMED CT normalization | 2026-02-10 | 2026-01-07 | 2026-02-04 | B | small models with retrieval mapping 2,718 reports to codes |
| 10.1016/j.ijmedinf.2026.106341 | Guideline-based, but not error-free: Multilingual risks in AI-powered patient counseling on gallstones | 2026-02-11 | 2026-01-18 | 2026-02-06 | B | three chatbots on 14 questions in two languages, scored for guideline concordance |
| 10.1016/j.ijmedinf.2026.106342 | Success and failure of human-AI collaboration in clinical reasoning: An experimental study on challenging real-world cases | 2026-02-10 | 2025-11-09 | 2026-02-08 | A2 | crossover experiment: 30 clinicians and students solve published cases with and without a model |
| 10.1016/j.ijmedinf.2026.106363 | Accuracy and completeness of large language models in Epidemic keratoconjunctivitis Queries: A Comparative study | 2026-02-21 | 2025-11-28 | 2026-02-20 | B | two chatbots on 34 questions rated by specialists |
| 10.1016/j.ijmedinf.2026.106364 | An AI-assisted framework for the ethical use of machine learning in healthcare | 2026-03-04 | 2025-12-23 | 2026-02-25 | C | other: an ethics protocol drafted with ChatGPT and refined by experts |
| 10.1016/j.ijmedinf.2026.106383 | Automated Flow and local LLM-Driven clinical Context Engineering: Precision colorectal cancer recurrence registry | 2026-03-12 | 2025-11-09 | 2026-03-07 | B | local LLM registry tool, retrospective validation against manual reference |
| 10.1016/j.ijmedinf.2026.106388 | Considerations for enhancing the clinical translational potential of LLM-Based TBI mortality prediction models | 2026-03-11 | 2026-03-10 | 2026-03-10 | C | letter |
| 10.1016/j.ijmedinf.2026.106389 | Can AI safely choose antibiotics over the knife? A STROBE-guided benchmark of GPT-4, GPT-5, and Gemini for non-operative acute appendicitis management | 2026-03-12 | 2026-01-24 | 2026-03-10 | B | three models on 50 vignettes scored against guideline principles (called in-silico benchmark) |
| 10.1016/j.ijmedinf.2026.106409 | Comparing large language models and human experts in interpreting MRI reports for personalized patient education | 2026-03-19 | 2025-12-18 | 2026-03-18 | B | two models and clinicians writing patient material from 150 reports |
| 10.1016/j.ijmedinf.2026.106413 | Artificial intelligence in gastroenterology clinical practice: Scoping review of large language model applications | 2026-03-31 | 2025-08-29 | 2026-03-23 | C | scoping review |
| 10.1016/j.ijmedinf.2026.106418 | Artificial intelligence in scholarly peer review: a scoping review of applications, risks, and governance challenges | 2026-04-06 | 2025-12-17 | 2026-03-29 | C | scoping review (AI in peer review) |
| 10.1016/j.ijmedinf.2026.106421 | Evaluating the quality of online health information: A comparative study of COPD patient information in Facebook forums versus ChatGPT | 2026-04-03 | 2025-08-25 | 2026-04-01 | B | ChatGPT answers and forum comments rated by reviewers |
| 10.1016/j.ijmedinf.2026.106422 | "Can a chatbot be used in the full-text screening in a systematic review?" | 2026-04-02 | 2026-01-04 | 2026-04-01 | B | ChatGPT for full-text screening of 170 articles |
| 10.1016/j.ijmedinf.2026.106424 | Precision Grounding: augmenting large language models with evidence-based databases for trustworthy genetic variant summarization | 2026-04-02 | 2025-10-28 | 2026-04-01 | B | grounding method for variant summaries tested on 50 variants |
| 10.1016/j.ijmedinf.2026.106453 | Examining user-AI interaction patterns in health-Information queries | 2026-04-26 | 2026-03-08 | 2026-04-21 | C | other: analysis of public logs of user conversations with a generative model |
| 10.1016/j.ijmedinf.2026.106456 | Performance of large language models and clinical decision support in perioperative management of oral anticoagulants | 2026-04-30 | 2026-03-17 | 2026-04-21 | B | three models on 40 guideline-based scenarios, scored for guideline concordance |
| 10.1016/j.ijmedinf.2026.106458 | Generative artificial intelligence use in medical research: A medical student vs. physician survey from Saudi Arabia | 2026-04-26 | 2025-12-02 | 2026-04-23 | C | other: survey of use |
| 10.1016/j.ijmedinf.2026.106460 | A scoping review on conversational AI in mental health: A human-centered perspective | 2026-04-25 | 2026-02-20 | 2026-04-24 | C | scoping review |
| 10.1016/j.ijmedinf.2026.106461 | Large Language Models and the return of knowledge engineering | 2026-04-30 | 2026-04-26 | 2026-04-28 | C | editorial (no abstract) |
| 10.1016/j.ijmedinf.2026.106463 | Empowering open medium-sized generative language models for effective structured search in biomedical systematic reviews | 2026-05-06 | 2025-05-28 | 2026-05-01 | B | fine-tuned generative models for search-query generation on two benchmarks |
| 10.1016/j.ijmedinf.2026.106466 | Safety and diagnostic accuracy of large-language model application of PECARN head injury algorithm | 2026-05-08 | 2025-12-12 | 2026-05-03 | B | LLM applying a decision rule to 122 retrospective notes |
| 10.1016/j.ijmedinf.2026.106479 | Quality and safety of large language model generated communication in psychodermatology: a bilingual scenario-based evaluation | 2026-05-15 | 2026-03-25 | 2026-05-06 | B | five models on 16 scenarios in two languages rated by clinicians |
| 10.1016/j.ijmedinf.2026.106509 | Evaluating large language models for structuring cardiology reports: a real-world clinical study on patient subtyping and trial recruitment | 2026-05-25 | 2026-02-20 | 2026-05-23 | unclear | extraction pipeline said to be deployed in hospital infrastructure; the abstract reports accuracy on 100 letters and no outcome |
| 10.1016/j.ijmedinf.2026.106513 | Safety guardrails in patient-facing large language model systems for chronic disease self-management: a realist review | 2026-05-27 | 2026-04-15 | 2026-05-26 | C | realist review |
| 10.1016/j.ijmedinf.2026.106514 | Clinical agents fail silently on patient identity | 2026-05-28 | 2026-04-13 | 2026-05-27 | B | six agent models in a simulated record environment built from a public database |
| 10.1016/j.ijmedinf.2026.106547 | Embedding LLMs in the patient portal to summarize acute minor illness information: a three-arm experimental study | 2026-06-13 | 2026-03-23 | 2026-06-11 | A1 | three-arm experiment in a primary care practice with model summaries in the patient portal; patient outcomes |
| 10.1016/j.ijmedinf.2026.106550 | Large language models exhibit greater diagnostic anchoring than physicians in a forced-choice vignette study | 2026-06-20 | 2026-02-03 | 2026-06-14 | B | eight models and 25 physicians on paired vignettes |
| 10.1016/j.ijmedinf.2026.106557 | Artificial intelligence-enhanced nurse navigation for monitoring and care of long COVID | 2026-06-27 | 2025-10-14 | 2026-06-18 | unclear | nurse navigation programme with real participants; a language model analyses messages; the role of the model in care is not stated |
| 10.1016/j.ijmedinf.2026.106561 | Large language models for automated PRISMA 2020 adherence checking | 2026-06-26 | 2025-12-22 | 2026-06-21 | B | benchmark of 19 models checking reporting-guideline adherence |
| 10.1016/j.ijmedinf.2026.106573 | Chain-of-verification prompting for NIH stroke scale extraction using small and frontier large language models | 2026-06-25 | 2026-03-04 | 2026-06-24 | B | eight models extracting a stroke score from 312 summaries |
| 10.1016/j.ijmedinf.2026.106577 | On-premises open-source large language models for privacy-preserving multimodal depression screening | 2026-06-30 | 2026-03-11 | 2026-06-25 | B | five open models for depression screening on a hospital dataset, external validation |
| 10.1016/j.ijmedinf.2026.106581 | Prompt engineering experiment on ChatGPT's ability to recommend orthopedic surgeons | 2026-06-29 | 2025-11-12 | 2026-06-27 | B | prompt experiment with 40,500 queries to ChatGPT |
| 10.1016/j.ijmedinf.2026.106582 | Integrating diversity, equity, and inclusion in generative AI applications for healthcare education: a scoping review | 2026-07-02 | 2025-07-21 | 2026-06-27 | C | scoping review |
| 10.1016/j.ijmedinf.2026.106589 | Medical students' use of large language models: a national survey | 2026-07-03 | 2026-02-23 | 2026-07-02 | C | other: survey of use |
| 10.1016/j.ijmedinf.2026.106594 | Cross-model consistency of AI-generated exercise prescriptions: A repeated generation study across three large language models | 2026-07-06 | 2026-05-26 | 2026-07-05 | B | three models, repeated generation for six scenarios |
| 10.1016/j.ijmedinf.2026.106598 | Real-world evaluation of medication recommendation workflows: Retrieval augmentation, physician-RAG collaborative workflow, and prescribing quality | 2026-07-11 | 2026-04-16 | 2026-07-05 | unclear | retrospective comparison on 800 cases of physician, model, retrieval-augmented model and physician-with-model workflows; how the joint workflow was run is not stated |
| 10.1016/j.ijmedinf.2026.106599 | Retrieval-augmented generation for medication safety: A case study using drug package inserts | 2026-07-11 | 2025-10-12 | 2026-07-06 | B | model-written and pharmacist-written education material rated blind |
| 10.1016/j.ijmedinf.2026.106603 | Triage safety of patient-facing AI chatbots for nipple discharge: A guideline-informed assessment of red-flag recognition and patient actionability | 2026-07-08 | 2026-06-11 | 2026-07-07 | B | six chatbots on 36 simulated questions scored against a guideline-informed standard (abstract says AI chatbots, not LLM) |
| 10.1016/j.ijmedinf.2026.106605 | LLM-assisted clinical coding audit through an interpretable coding pipeline | 2026-07-16 | 2026-05-12 | 2026-07-09 | B | LLM-assisted coding pipeline used to audit two benchmark datasets |
| 10.1016/j.ijmedinf.2026.106628 | Safety-aware AI for NSCLC trial pre-screening: a comparative proof-of-concept study of rule-based, single-agent, and multi-agent approaches | 2026-07-20 | 2026-03-15 | 2026-07-16 | B | rule-based and LLM agent configurations on 120 synthetic patient-trial pairs |
| 10.1016/j.ijmedinf.2026.106631 | Can ChatGPT match physicians in the diagnosis, triage, management and prevention of infectious diseases? A scoping review | 2026-07-25 | 2026-03-24 | 2026-07-19 | C | scoping review |
| 10.1016/j.ijmedinf.2026.106633 | Evaluating the efficacy of artificial intelligence in audiology: a head-to-head comparison of ChatGPT and Gemini on hearing aid management | 2026-08-02 | 2026-04-20 | 2026-07-22 | B | two chatbots on 44 queries rated by audiologists |
| 10.1016/j.ijmedinf.2026.106636 | Clinician-perceived clinical accuracy and guideline alignment of ChatGPT responses to patient questions on HPV and CIN: a two-year comparative evaluation | 2026-07-25 | 2026-05-29 | 2026-07-24 | B | ChatGPT on 10 patient questions at two time points rated by gynaecologists |
| 10.1016/j.ijmedinf.2026.106637 | AI-powered radiology report simplification in Arabic: A prospective evaluation of patient-perceived understandability and clinical safety | 2026-08-01 | 2026-05-01 | 2026-07-25 | A1 | prospective study: 98 outpatients read model-simplified versions of their own reports from an on-site system |
| 10.1016/j.ijmedinf.2026.106645 | AI-generated patient instructions as safety-critical communication: a provisional evidence-informed framework for clinical deployment | 2026-08-17 | 2026-05-22 | 2026-07-30 | C | narrative review with a framework |
| 10.1016/j.ijmedinf.2026.106648 | How large language models can be used for teamwork and communication in healthcare settings: A scoping review | 2026-08-04 | 2025-08-11 | 2026-08-02 | C | scoping review |
| 10.1016/j.ijmedinf.2026.106650 | A local, privacy-oriented multi-agent LLM framework for framework-grounded manuscript editing: A proof-of-concept | 2026-08-06 | 2026-05-01 | 2026-08-05 | B | local multi-agent manuscript-editing tool tested on six manuscripts |
| 10.1016/j.ijmedinf.2026.106651 | AI as a Clinical Co-Pilot: A Comparative Evaluation of a Locally Deployed Human-in-the-Loop Framework for Ophthalmic Surgical Record Generation | 2026-08-07 | 2026-04-20 | 2026-08-05 | unclear | no abstract in PubMed; the title names a locally deployed human-in-the-loop framework |
| 10.1016/j.ijmedinf.2026.106652 | ED-triage-agent: a multi-agent framework for human-in-the-loop emergency triage | 2026-08-18 | 2026-05-14 | 2026-08-06 | B | multi-agent triage system on a public benchmark and handbook cases |
| 10.1016/j.ijmedinf.2026.106673 | Clinical evaluation of a vision-language model for optimizing triage and clinical workflows in critical care | 2026-08-23 | 2026-04-01 | 2026-08-16 | B | vision-language model output for 100 patients rated by two reviewers |
| 10.1016/j.ijmedinf.2026.106676 | Clinician-led, AI-assisted clinical software development: multi-domain verification of a deployed ePROM application | 2026-08-27 | 2026-08-17 | 2026-08-18 | C | other: assurance report of a deployed application built by a clinician with generative-AI coding help |
| 10.1016/j.ijmedinf.2026.106687 | OpenEvidence errs on the safe side in a structured test of triage recommendations | 2026-08-29 | 2026-07-13 | 2026-08-27 | B | one retrieval-augmented platform on 960 vignette prompts |
| 10.1016/j.ijmedinf.2026.106707 | Large language models for patient-facing pathology report interpretation: A scoping review | 2026-09-03 | 2026-06-12 | 2026-09-02 | C | scoping review |
| 10.1016/j.ijmedinf.2026.106727 | ProMem-agent: Procedural memory-augmented large language model agents for clinical trajectory reasoning | 2026-09-17 | 2026-07-22 | 2026-09-14 | B | agent framework on a public intensive-care database, external validation |
| 10.1016/j.ijmedinf.2026.106729 | Fine-tuning a compact large language model on real-world cases yields diagnostic performance comparable to flagship models in rheumatology | 2026-09-16 | 2026-05-12 | 2026-09-15 | B | fine-tuned compact model compared with larger models on held-out cases |
| 10.1016/j.ijmedinf.2026.106730 | Physicians' awareness, attitudes, perceived barriers, and adoption of clinical and generative artificial intelligence in Saudi Arabia: a nationwide analytical cross-sectional survey | 2026-09-17 | 2026-08-14 | 2026-09-16 | C | other: survey (no abstract in PubMed; class from the title) |
| 10.1016/j.ijmedinf.2026.106739 | Prospective multicentre expert evaluation of an artificial intelligence-based oncology clinical decision support system across major cancer types in India | 2026-09-29 | 2026-07-13 | 2026-09-23 | B | oncology decision-support system: 110 queries rated by three oncologists (LLM not named; retrieval and prompts mentioned) |
| 10.1016/j.ijmedinf.2026.106741 | Toward a Framework for Assessing Patient-Facing Gen AI Tools in Mental Healthcare | 2026-09-29 | 2025-11-27 | 2026-09-27 | C | systematic review |
| 10.1016/j.ijmedinf.2026.106760 | Trustworthy large language models for clinical diagnosis: a medical informatics review of evidence, safety, validation, and deployment readiness | 2026-10-07 | 2026-06-15 | 2026-10-05 | C | narrative review |
| 10.1016/j.ijmedinf.2026.106762 | Applications of transformer-based pretrained language models for analyzing nursing records in adult care: A scoping review | 2026-10-08 | 2026-06-16 | 2026-10-05 | C | scoping review |
| 10.1016/j.ijmedinf.2026.106764 | Whose doctor does the AI recommend? An algorithm audit of reputation and name-based demographic signals in large language model-assisted physician choice | 2026-10-08 | 2026-08-19 | 2026-10-07 | B | prespecified conjoint audit of seven models (six small open-weight) on synthetic choice sets |
| 10.1016/j.ijmedinf.2026.106767 | Large language models for patient-facing consultation in elective aesthetic and appearance-related plastic surgery: a systematic review and exploratory meta-analysis | 2026-10-10 | 2026-08-20 | 2026-10-09 | C | systematic review and meta-analysis |
| 10.1016/j.ijmedinf.2026.106770 | Multidimensional linguistic evaluation of LLM-generated and resident-rewritten discharge summaries | 2026-10-20 | 2026-06-17 | 2026-10-11 | B | GPT-5 and resident rewrites of 59 discharge summaries compared with linguistic metrics |
| 10.1016/j.ijmedinf.2026.106783 | Physician digital health literacy and generative AI for public health communication: a five-country comparative case study with a MedVid-informed digital twin model for Shanghai | 2026-10-30 | 2026-09-27 | 2026-10-23 | C | other: comparative case study from documents |
| 10.1016/j.ijmedinf.2026.106808 | A personalized glucose-aware meal guidance agent for type 2 diabetes self-management | 2026-11-09 | 2026-07-29 | 2026-11-06 | B | LLM-based meal guidance agent, retrospective proof of concept |
| 10.1016/j.ijmedinf.2026.106816 | Automated extraction of seizures and ictal-interictal continuum patterns from EEG reports to enable large-scale neurophysiology and neurocritical care research | 2026-11-13 | 2025-09-01 | 2026-11-11 | B | rule-based plus LLM extraction pipeline validated on 1,500 expert-reviewed reports |
| 10.1016/j.ijmedinf.2026.106824 | Clin-PromptEvolve: A prompt optimization framework for checklist item state inference from Chinese hip fracture electronic medical records | 2026-11-23 | 2026-07-29 | 2026-11-19 | B | prompt optimisation framework on 980 annotated records |
| 10.1016/j.ijmedinf.2026.106825 | Safety and guideline concordance of public large language models for clonorchiasis patient information | 2026-11-21 | 2026-09-15 | 2026-11-20 | B | six public chatbots on 20 questions, scored for concordance with official sources |
| 10.1016/j.ijmedinf.2026.106827 | BreastAID: an auditable conflict-aware multimodal reasoning framework for breast cancer decision support | 2026-11-26 | 2026-05-07 | 2026-11-22 | B | LLM-assisted reasoning framework on a synthetic benchmark |
| 10.1016/j.ijmedinf.2026.106834 | Evaluating large language model clinical diagnostic accuracy using an iterative approach | 2026-11-30 | 2026-04-05 | 2026-11-27 | B | twelve models on published case conferences |
| 10.1016/j.ijmedinf.2026.106835 | Design and evaluation of conversational agents based on large language models for older adults: A scoping review | 2026-12-01 | 2026-09-08 | 2026-11-27 | C | scoping review |
| 10.1016/j.ijmedinf.2026.106852 | Evidence-inconsistent concession by general-purpose large language models in multiturn medical dialogue: a pre-deployment safety evaluation framework | 2026-12-06 | 2026-05-09 | 2026-12-04 | B | four open-weight models in 24 scripted dialogue scenarios (called pre-deployment safety evaluation) |
| 10.1016/j.ijmedinf.2026.106869 | SumLayer-RAG with staged role-play agents for medical complaint handling in public health enforcement | 2026-12-18 | 2026-09-25 | 2026-12-16 | B | retrieval-augmented complaint-handling workflow on 100 cases |

## 10. Adjacent records (the abstract does not name an LLM; not in the counts of section 4)

| DOI | Title | Online | Received | Accepted | Class | Basis |
|---|---|---|---|---|---|---|
| 10.1016/j.ijmedinf.2025.106113 | Current evidence and future directions of metrics used to evaluate ambient clinical documentation: A scoping review | 2025-09-10 | 2025-07-25 | 2025-09-09 | C | scoping review of ambient documentation |
| 10.1016/j.ijmedinf.2025.106204 | Applications of artificial intelligence-based conversational agents in healthcare: A systematic umbrella review | 2025-11-26 | 2025-08-11 | 2025-11-22 | C | umbrella review of conversational agents |
| 10.1016/j.ijmedinf.2026.106264 | From promise to practice: strengthening evidence for AI conversational agents in healthcare | 2026-01-09 | 2026-01-03 | 2026-01-03 | C | letter on conversational agents |
| 10.1016/j.ijmedinf.2026.106584 | Deployment of an ambient AI scribe in emergency care: A 12-month evaluation in a large Spanish hospital network | 2026-07-02 | 2026-05-21 | 2026-07-01 | A1 | 12-month deployment of an ambient scribe in 48 hospitals |
| 10.1016/j.ijmedinf.2026.106609 | Bridging the trust-adoption gap for AI scribes in rural communities: A machine learning approach using the 2024 Canadian digital health survey | 2026-07-14 | 2026-03-12 | 2026-07-09 | C | other: survey data on attitudes to AI scribes |
| 10.1016/j.ijmedinf.2026.106630 | Adoption and utility of digital scribes in clinical practice - A scoping review | 2026-07-23 | 2025-12-11 | 2026-07-17 | C | scoping review of digital scribes |
| 10.1016/j.ijmedinf.2026.106757 | Artificial intelligence chatbot-assisted preoperative education and perioperative anxiety in surgical patients: A systematic review and structured narrative synthesis of randomized controlled trials | 2026-10-07 | 2026-08-03 | 2026-10-05 | C | systematic review of chatbot-assisted education trials |
| 10.1016/j.ijmedinf.2026.106773 | Sindhi-HealthQA: A controlled comparative study of transformer-based models for healthcare question answering in low-resource Sindhi | 2026-10-26 | 2026-08-20 | 2026-10-14 | B | encoder-type transformer models for question answering in a low-resource language |
| 10.1016/j.ijmedinf.2026.106789 | Evaluating AI-generated clinical documentation: a narrative review of quality frameworks and the case for a purpose-built instrument | 2026-11-11 | 2026-05-18 | 2026-10-30 | C | narrative review of AI scribe documentation quality |
| 10.1016/j.ijmedinf.2026.106792 | Pre-visit artificial intelligence chatbot use and its recording by the treating physician in orthopedic outpatient consultations: A two-center paired patient-clinician survey | 2026-11-02 | 2026-08-27 | 2026-11-01 | C | other: paired patient-clinician survey on chatbot use before visits |
| 10.1016/j.ijmedinf.2026.106863 | AI scribes in primary care: a multi-country, mixed-methods deliberative workshop study | 2026-12-13 | 2026-05-18 | 2026-12-09 | C | other: workshop study on AI scribes |

## 11. Peripheral records (an LLM is mentioned in passing; read and left out)

| DOI | Title | Accepted | Why left out |
|---|---|---|---|
| 10.1016/j.ijmedinf.2025.106015 | Toward responsible AI governance: Balancing multi-stakeholder perspectives on AI in healthcare | 2025-06-12 | governance paper; LLM only in keywords |
| 10.1016/j.ijmedinf.2025.106071 | Topic modeling and sentiment analysis of Greek clinician-patient conversations in hematologic malignancies | 2025-07-29 | topic modelling study; an LLM labels topics |
| 10.1016/j.ijmedinf.2025.106115 | AI for colon cancer: A focus on classification, detection, and predictive modeling | 2025-09-11 | review of AI for colon cancer; generative AI means GANs |
| 10.1016/j.ijmedinf.2025.106119 | The synthetic Turn in healthcare AI: Promise and Peril | 2025-09-16 | viewpoint on synthetic data |
| 10.1016/j.ijmedinf.2025.106122 | Enhancing healthcare worker mental health via artificial intelligence-driven work process improvements: a scoping review | 2025-09-19 | scoping review of AI and staff wellbeing; ChatGPT listed among tools |
| 10.1016/j.ijmedinf.2025.106129 | Feelings behind words: A systematic review on how effective IS NLP-based assessment for mental health diagnosis in human studies | 2025-09-29 | systematic review of NLP in mental health; LLMs one of several methods |
| 10.1016/j.ijmedinf.2025.106186 | Healthbots for conducting clinical screening and remote monitoring with patient mood assessment: A scoping review | 2025-11-14 | scoping review of healthbots; LLMs one of several methods |
| 10.1016/j.ijmedinf.2026.106293 | When artificial intelligence guides and misguides clinicians: A critical appraisal of AI recommendation correctness and diagnostic decision-making | 2026-01-13 | letter; no abstract and no LLM term in the title |
| 10.1016/j.ijmedinf.2026.106297 | Rule-augmented constraint learning for semantic error detection in MIMIC-III knowledge graph | 2026-01-16 | knowledge-graph method; LLMs validate rules |
| 10.1016/j.ijmedinf.2026.106403 | Evolution of artificial intelligence at Hospital Italiano de Buenos Aires: A retrospective review of experience and lessons learned | 2026-03-16 | institutional history of AI at one hospital; LLM stage mentioned |
| 10.1016/j.ijmedinf.2026.106503 | Assessing the generalisability of foundation models to ultra-wide field retinal imaging for diabetic retinopathy screening in Denmark and Greenland | 2026-05-20 | vision foundation models for retinal images, not language models |
| 10.1016/j.ijmedinf.2026.106505 | Clinical text embeddings: A systematic review of methods, applications, and future directions | 2026-05-20 | systematic review of text embeddings |
| 10.1016/j.ijmedinf.2026.106525 | Artificial intelligence applications using patient-generated health data for pre-care processes in elective healthcare: a systematic review | 2026-06-02 | systematic review; LLMs in 14% of included studies |
| 10.1016/j.ijmedinf.2026.106548 | Fast healthcare interoperability resources (FHIR) implementation guide creation process: scoping review | 2026-06-12 | scoping review on FHIR guides; generative AI in the outlook |
| 10.1016/j.ijmedinf.2026.106563 | Clinical note comparison and data retrieval via embedding vectors: model selection, metrics, and convergence | 2026-06-22 | embedding models for note comparison |
| 10.1016/j.ijmedinf.2026.106592 | MedNLP-Hub: A knowledgebase platform for biomedical NLP tool discovery in clinical informatics | 2026-07-03 | knowledge base of NLP tools; three LLMs as comparators |
| 10.1016/j.ijmedinf.2026.106608 | The hardest part of medical AI is clinical, not just statistical | 2026-07-09 | letter; no abstract and no LLM term in the title |
| 10.1016/j.ijmedinf.2026.106623 | TRIAGE-AI: A clinician-facing implementation-readiness framework for evaluating artificial intelligence in cancer pathways | 2026-07-15 | readiness framework; LLM decision support given as an example |
| 10.1016/j.ijmedinf.2026.106685 | From prediction to reality: Five years of AI in healthcare. Adoption, impact, and the road ahead | 2026-08-24 | narrative review of AI adoption |
| 10.1016/j.ijmedinf.2026.106771 | Artificial intelligence in healthcare: clinical applications, evidence maturity, risks, and life-cycle governance | 2026-10-13 | narrative review of AI in healthcare; LLM only in keywords |
| 10.1016/j.ijmedinf.2026.106774 | The bedside consequences of model design | 2026-10-14 | editorial; no abstract and no LLM term in the title |
| 10.1016/j.ijmedinf.2026.106788 | Artificial intelligence-enabled interventions for smoking cessation: a systematic review and meta-analysis of randomised controlled trials | 2026-10-28 | meta-analysis of smoking-cessation trials; no trial used a generative LLM |
| 10.1016/j.ijmedinf.2026.106826 | Digital health literacy in digital health adoption: effects across patients and health professionals - A scoping review | 2026-11-20 | scoping review on digital literacy; an LLM supported screening |
| 10.1016/j.ijmedinf.2026.106864 | Artificial intelligence across the hospital medication-use system: a critical review of evidence, governance, and pharmacist-led implementation | 2026-12-10 | narrative review of AI in medication use |
