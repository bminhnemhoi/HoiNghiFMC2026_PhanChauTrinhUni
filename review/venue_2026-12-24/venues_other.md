# Venues of other publishers: facts checked on 24 December 2026

Journals: BMC Medical Informatics and Decision Making (BMC MIDM), npj Digital Medicine, PLOS Digital Health,
BMJ Health & Care Informatics (BMJ HCI), Journal of Medical Systems (JMS), Health Informatics Journal (HIJ),
Journal of Healthcare Informatics Research (JHIR).

Written by an AI assistant (Claude Code). No person has checked this note. Every statement about a journal carries a
source code from section 0; the access date of every source is 24 December 2026. Text is paraphrased; there is at most
one short quotation per journal. Judgements are in section 9 and are labelled as opinion.

**Read this first.** Only one of the seven journal websites could be opened today (PLOS Digital Health). The websites of
Springer Nature (four journals) answered that the service was unavailable for the whole run, the journal website of BMJ and the
websites of SAGE and of plos.org refused automated requests, and one SAGE hostname did not resolve on this network.
Cells that depend on those pages say "not fetched"; nothing was filled from memory. For those journals the note gives
only what a publisher-wide page that did open says (BMJ Author Hub, Springer Nature Support) and what two indexers
record (DOAJ, NLM Catalog), plus licence metadata from Crossref. Section 10 lists the pages a person should open in a
browser to close the gaps.

## 0. Sources and how they were read

All pages below were downloaded as raw HTML, XML, JSON or PDF and read as text (no summarising tool), so the statements
taken from them were seen as literal text.

| Code | Source | Note |
|---|---|---|
| PL-INFO | <https://journals.plos.org/digitalhealth/s/journal-information> | Journal's own page |
| PL-TYPES | <https://journals.plos.org/digitalhealth/s/what-we-publish> | Journal's own page |
| PL-SUBM | <https://journals.plos.org/digitalhealth/s/submission-guidelines> | Journal's own page |
| PL-ETH | <https://journals.plos.org/digitalhealth/s/ethical-publishing-practice> | Journal's own page (PLOS policy on AI tools) |
| PL-REV | <https://journals.plos.org/digitalhealth/s/editorial-and-peer-review-process> | Journal's own page |
| PL-PRE | <https://journals.plos.org/digitalhealth/s/preprints> | Journal's own page |
| PL-REP | <https://journals.plos.org/digitalhealth/s/best-practices-in-research-reporting> | Journal's own page |
| BMJ-WAIV | <https://authors.bmj.com/open-access/fees-discounts/> ("Waivers and discounts") | BMJ Author Hub, publisher-wide |
| BMJ-LIST | <https://s16086.pcdn.co/wp-content/uploads/2026/08/BMJ-Full-Waiver-List.pdf> | PDF linked from BMJ-WAIV as "BMJ full waiver list"; text extracted from the PDF (92 entries) |
| BMJ-OTHER | <https://authors.bmj.com/open-access/other-discounts/> | BMJ Author Hub |
| BMJ-CHARGE | <https://authors.bmj.com/open-access/fees-waivers/> ("Publication charges") | BMJ Author Hub |
| BMJ-AI | <https://authors.bmj.com/policies/ai-use/> | BMJ Author Hub |
| BMJ-PRE | <https://authors.bmj.com/policies/preprints/> | BMJ Author Hub |
| BMJ-REP | <https://authors.bmj.com/before-you-submit/reporting-guidelines/> | BMJ Author Hub |
| BMJ-PEER | <https://authors.bmj.com/after-submitting/peer-review-process/> | BMJ Author Hub |
| BMJ-FMT | <https://authors.bmj.com/writing-and-formatting/formatting-your-paper/> | BMJ Author Hub |
| BMJ-REG | <https://authors.bmj.com/policies/trial-registration/> | BMJ Author Hub |
| SN-WAIV | <https://support.springernature.com/en/support/solutions/articles/6000227580-apc-waivers-and-discounts> | Springer Nature Support; the page says it was modified on 16 October 2026 |
| SN-APC | <https://support.springernature.com/en/support/solutions/articles/6000211135-article-processing-charges-apc-> | Springer Nature Support; modified 13 September 2024 |
| SN-COST | <https://support.springernature.com/en/support/solutions/articles/6000084580-costs-of-publishing-in-springer-nature-journal> | Springer Nature Support; modified 21 July 2025 |
| SN-MODEL | <https://support.springernature.com/en/support/solutions/articles/6000271337-next-steps-for-publishing-your-article-how-to-choose-a-publishing-model-open-access-or-subscription> | Springer Nature Support; modified 15 July 2025 |
| SN-FIND | <https://support.springernature.com/en/support/solutions/articles/6000227571-find-the-apc-for-a-specific-journal> | Springer Nature Support; modified 15 July 2025 |
| DOAJ | DOAJ API, `https://doaj.org/api/search/journals/bibjson.title:"<journal title>"` and `.../issn:<ISSN>` | Indexer's record, entered from what the publisher reported; **not the publisher's page**. All five records found carry `last_updated` 17 September 2026 (the same morning, so probably a bulk update: the date does not show when a price was last checked). |
| NLM | NLM Catalog through E-utilities, `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nlmcatalog&retmode=xml&id=<id>`; ids found with `esearch.fcgi?db=nlmcatalog&term="<title>"[Title] AND ncbijournals[filter]` | Indexer's record: field "IndexingSourceName" with its status |
| CR | Crossref REST API, `https://api.crossref.org/journals/<ISSN>/works?filter=from-pub-date:2026-01-01,type:journal-article&rows=200&select=DOI,license,published` | Registry metadata: licence URLs of the articles each journal published in 2026 |

Pages that could not be fetched:

| Page | Result |
|---|---|
| Every page on `bmcmedinformdecismak.biomedcentral.com`, `www.biomedcentral.com`, `www.nature.com`, `link.springer.com`, `www.springer.com`, `www.springernature.com` (36 addresses: about, aims and scope, submission guidelines, fees and funding, how to publish, editorial policies, and the policy page `https://www.springernature.com/gp/open-science/policies/journal-policies/apc-waiver-countries`) | HTTP 502 or 503 on every attempt, from the first request of this run (before 18:49 local time, UTC+7) to the last at 19:25: 16 rounds of retries over all 36 addresses between 18:50 and 19:25, about two minutes apart, none successful. The error page reads that the Springer Nature service is unavailable (backend unhealthy). The pre-submission pages on `beta.springernature.com` gave the same error. |
| Fetch tool attempts (a second client) on `bmcmedinformdecismak.biomedcentral.com/about`, `informatics.bmj.com/pages/about`, `informatics.bmj.com/pages/authors`, `plos.org/fees/`, `plos.org/publish/fees/`, `www.sagepub.com/journals/Journal201654`, `journals.sagepub.com/author-instructions/JHI` | Same results as above (502, 403, 403, 403, 403, 403, connection refused at the loopback address). |
| <https://informatics.bmj.com/pages/about>, <https://informatics.bmj.com/pages/authors>, <https://informatics.bmj.com/>, <https://journals.bmj.com/our-journals/> | HTTP 403 (automated requests refused) |
| <https://plos.org/fees/>, <https://plos.org/publish/fees/>, <https://plos.org/publication-fees>, <https://plos.org/metrics/> | HTTP 403 (automated requests refused) |
| <https://journals.sagepub.com/home/jhi>, <https://journals.sagepub.com/author-instructions/JHI> | No connection: on this network the name `journals.sagepub.com` resolved to the loopback address (127.0.0.1). This was not worked around. |
| <https://www.sagepub.com/journals/Journal201654>, <https://uk.sagepub.com/en-gb/eur/gold-open-access-article-processing-charge-waivers> (redirects to `www.sagepub.com`) | HTTP 403 (automated requests refused) |
| Scopus source pages, Web of Science Master Journal List, Research4Life eligibility list | Not attempted in this run (`venues_elsevier.md` reports today that the Master Journal List returned no journal data and that the Research4Life list answered HTTP 403) |

No project, author or institution identifier was sent in any request (generic search terms and a generic client name).
Whether the authors' institutions have a publishing agreement with any of these publishers was therefore not checked.

## 1. BMC Medical Informatics and Decision Making (eISSN 1472-6947, publisher BMC / Springer Nature)

| Row | Fact | Source |
|---|---|---|
| a. Scope; non-deployed LLM evaluation | not fetched | journal site unavailable |
| b. Article types and limits | not fetched | journal site unavailable |
| c. Charge | Publisher's page: not fetched. DOAJ record: the journal has a charge; highest charge recorded EUR 2690 / USD 3090 / GBP 2390; no other charges. | DOAJ |
| c. Route without a charge | None is recorded. Every one of the first 200 Crossref records of 2026 (of 725) carries a Creative Commons licence, and the journal is in DOAJ with open access since 2001, so there is no sign of a subscription route. | CR, DOAJ |
| c. Waiver for Viet Nam | Publisher-wide: waivers and discounts "may be offered" in cases of financial need for articles in fully open access journals; the request is made at submission (a check box, then a request form to complete within 14 days) and is decided case by case. The country policy page that this article links to (income groups, country list) was **not fetched**, so what it grants to Viet Nam is not known from this run. | SN-WAIV |
| d. AI reporting guidelines; generative AI rule | not fetched | |
| e. Peer review; time to first decision | Journal page: not fetched. DOAJ record: "Open peer review"; publication time 23 weeks (submission to publication, as the publisher reported to DOAJ; this is not time to first decision). | DOAJ |
| f. Indexing and metrics | Journal page: not fetched. NLM Catalog: currently indexed for MEDLINE; also PubMed and PMC. | NLM (id 101088682) |
| g. Preprints; preregistration | not fetched | |

## 2. npj Digital Medicine (eISSN 2398-6352, publisher Nature Portfolio / Springer Nature)

| Row | Fact | Source |
|---|---|---|
| a. Scope; non-deployed LLM evaluation | not fetched | journal site unavailable |
| b. Article types and limits | not fetched | journal site unavailable |
| c. Charge | Publisher's page: not fetched. DOAJ record: highest charge recorded EUR 3390 / USD 4290 / GBP 3090; no other charges. | DOAJ |
| c. Route without a charge | None is recorded. All of the first 200 Crossref records of 2026 (of 1,315) carry a Creative Commons licence; DOAJ lists open access since 2018. | CR, DOAJ |
| c. Waiver for Viet Nam | Same publisher-wide statement as for BMC MIDM: case by case, financial need, fully open access journals, request at submission. Country policy page **not fetched**. | SN-WAIV |
| d. AI reporting guidelines; generative AI rule | not fetched | |
| e. Peer review; time to first decision | Journal page: not fetched. DOAJ record: "Single anonymous peer review"; publication time 15 weeks (as reported to DOAJ). | DOAJ |
| f. Indexing and metrics | Journal page: not fetched. NLM Catalog: currently indexed in PubMed, deposited in PMC; **no MEDLINE entry** in the record. | NLM (id 101731738) |
| g. Preprints; preregistration | not fetched | |

## 3. PLOS Digital Health (eISSN 2767-3170, publisher PLOS)

The journal's own pages were read in full; only the fee page (on `plos.org`) is missing.

| Row | Fact | Source |
|---|---|---|
| a. Scope | An interdisciplinary open access journal for academic and clinical research that uses open science practices, digital tools, technologies and data science to advance health and health care. Listed interests include e-health, imaging and diagnostics, fairness and health disparities, patient accessibility and behaviour, precision medicine. Submissions that describe methods, software, databases or tools are welcome when they meet the journal's criteria of utility, validation and availability. | PL-INFO |
| a. Sections | Authors must choose one section. Among them: *Machine Learning and Natural Language Processing for Medical Decision Support* (development and validation of AI and software for clinical decision support), *Equity and Bias in Digital Health* (unbiased algorithms, equitable health systems), *Informatics and Population Health*, *Implementation Science, Health Economics, and Health Policy*. The page asks authors of research that uses AI (it names agentic and generative AI) to pick the most relevant topical section. | PL-INFO |
| a. Non-deployed LLM evaluation | **Not addressed.** None of the seven pages read contains a statement that requires clinical deployment, clinical validation with patients, or a clinical outcome, and none excludes benchmark or performance-only studies. The words "large language model" and "LLM" do not occur in the scope, article-type or submission pages. Stated criteria for publication: originality; high importance and broad interest to researchers, engineers and clinicians in digital health; rigor and ethical standards; substantial evidence; clear utility and accessibility; open science practice. | PL-INFO, PL-TYPES, PL-SUBM |
| b. Article type | *Research Article* (original research with a clearly defined question; the type also covers articles whose main subject is a new method, software, database or tool). Reviews, Opinions and Formal Comments are commissioned or invited. | PL-TYPES |
| b. Limits | Body: no limit. "Manuscripts can be any length." No restriction on word count, number of figures or amount of supporting information. Abstract: at most 300 words, written without section headings, no citations. In addition an **Author Summary** of 150 to 200 words (non-technical, first person) directly after the abstract is asked of all research articles. References: no limit stated for research articles (a limit of about 100 is suggested for Reviews only). Tables: no limit stated; placed in the text after the paragraph that first cites them. | PL-SUBM, PL-TYPES |
| b. Supplementary material | Allowed ("supporting information"): any file type, each file under 20 MB, named S1 Table, S1 Appendix and so on; peer reviewed, published as provided, not copyedited. | PL-SUBM |
| c. Charge | The journal page says only that PLOS uses several business models and links to `plos.org/fees`; **amount on the publisher's page: not fetched** (HTTP 403). DOAJ record: highest charge USD 3165; no other charges. | PL-INFO, DOAJ |
| c. Route without a charge | No subscription route: all articles are published under CC BY (journal page); all of the first 200 Crossref records of 2026 (of 520) carry a Creative Commons licence. | PL-INFO, CR |
| c. Waiver for Viet Nam | **not fetched.** The journal page says that fee assistance information is on the fee page; that page refused the request. DOAJ records that a waiver policy exists and points to `https://plos.org/publish/fees/`. What it grants to authors in Viet Nam, and which country list it uses, is not known from this run. | PL-INFO, DOAJ |
| d. Reporting guidelines | Authors are expected to follow the reporting guideline for their study type and upload the checklist as supporting information. Named: STARD (diagnostic accuracy), STROBE (observational), CONSORT and TREND (trials), PRISMA (systematic reviews), STROBE-MR, ARRIVE, MIAME; for other health research the EQUATOR Network and FAIRsharing. **No guideline specific to AI is named** (TRIPOD+AI, TRIPOD-LLM, CONSORT-AI, DECIDE-AI, CLAIM and MI-CLAIM do not occur on the pages read). | PL-SUBM, PL-REP |
| d. Generative AI rule | AI tools may be used to develop or revise a submission but cannot be authors. Any AI use that generated or revised content, or supported the research, must be disclosed in the body of the article (a dedicated part of the Methods, the Acknowledgments, or the figure legend): name of each tool, how it was used and what it affected, and how the authors checked its output. Disclosure is not required for language improvement (spelling, grammar, rephrasing) or for the cover letter. Undisclosed use can lead to rejection or later editorial action. | PL-ETH |
| e. Peer review | Single anonymized; reviewers may sign. Authors can opt in to have the peer review history published with the article. Authors are asked to suggest editors and at least four potential reviewers. | PL-REV, PL-SUBM |
| e. Time to first decision | Not printed on the journal pages read (reviewers are normally given 14 days). The journal page refers to `plos.org/metrics` for publication timings and acceptance rates: not fetched (HTTP 403). DOAJ record: publication time 30 weeks. | PL-REV, PL-INFO, DOAJ |
| f. Indexing and metrics (as printed) | Indexed by CABI Global Health, CAPES, CNKI, Dimensions, DOAJ, EconBiz, Google Scholar, J-Global, PubMed, PubMed Central, Scopus and Web of Science. The page says the journal is still working with MEDLINE, that is, it is not in MEDLINE. No impact factor, CiteScore or quartile is printed; the page says PLOS does not regard the impact factor as a reliable measure for articles and gives it on request. NLM Catalog agrees: PubMed and PMC, no MEDLINE entry. | PL-INFO, NLM (id 9918335064206676) |
| g. Preprints | Encouraged; posting a preprint does not affect consideration. At submission authors may ask PLOS to forward the manuscript to medRxiv. Preprints with a DOI or an arXiv address may be cited. | PL-SUBM, PL-PRE |
| g. Preregistration | No rule for preregistered non-trial studies and no Registered Report article type on the pages read. A study protocol may be uploaded as supporting information; if it was registered or published elsewhere, the accession number or DOI is to be given. Trials need prospective registration. | PL-REP, PL-SUBM |
| Other requirements | All data underlying the findings must be made available without restriction, with rare exceptions, and a Data Availability Statement is required. The cover letter must say why the manuscript suits the journal. Reference style: Vancouver (ICMJE), numbered in order of citation. Tool-type submissions must show utility, validation and availability. | PL-SUBM |

## 4. BMJ Health & Care Informatics (eISSN 2632-1009, publisher BMJ)

The journal's own website refused every request, so rows a and b are empty. The cost rows rest on BMJ's publisher-wide
waiver page and the list it links, both of which were read.

| Row | Fact | Source |
|---|---|---|
| a. Scope; non-deployed LLM evaluation | not fetched | `informatics.bmj.com` HTTP 403 |
| b. Article types and limits | Journal-specific limits: not fetched. Publisher-wide formatting rules: tables in the main text in Word format; a table longer than two pages is published as online-only supplementary material; figures as separate files; online supplementary material is allowed (file designation "Supplementary File") and must be cited in the text; references in Vancouver style, numbered. | BMJ-FMT |
| c. Charge | The publisher-wide page says that charges differ by journal and are printed on each journal's website: **not fetched**. DOAJ record: highest charge GBP 2390; no other charges. | BMJ-CHARGE, DOAJ |
| c. Route without a charge | None is recorded. All 111 Crossref records of 2026 carry a Creative Commons licence; DOAJ lists open access since 2019 with licences CC BY and CC BY-NC. Whether the journal page offers anything else: not fetched. | CR, DOAJ |
| c. Waiver for Viet Nam | **No full waiver.** BMJ grants a full waiver (100% of the charge) only when all authors are located in, and the research was carried out in, a country on the "BMJ full waiver list", and the research is unfunded or has no publication funds. The list is described as based on Research4Life Group A and the World Bank country groups. The linked list (a PDF stored under an upload path of August 2026; 92 entries) **does not contain Viet Nam**; neighbours on it include Cambodia, the Lao PDR and Myanmar. For countries not on the list BMJ says it also considers partial discounts of up to 50%, case by case. The request goes through a form before or during the first submission; requests made during review or after acceptance are not considered; BMJ staff, not editors, decide. | BMJ-WAIV, BMJ-LIST |
| c. Other discounts | Reviewers who returned a full review on time: 25% for a paper submitted to the same journal within 12 months (not in every journal); members of affiliated societies in some journals; institutions with a BMJ open access agreement; subscribers of BMJ's "Research to Publication" course. | BMJ-OTHER |
| d. Reporting guidelines | Publisher-wide: every research article follows the relevant EQUATOR guideline, and the completed checklist is uploaded as a file named "Research Checklist" with page numbers. The list of frequently used guidelines names CONSORT, PRISMA, STROBE, RECORD, MOOSE, STARD, SQUIRE, TRIPOD, CHEERS, ARRIVE, CHERRIES, CODE-EHR and SAGER. No AI-specific extension is named on that page. Journal-specific requirements: not fetched. | BMJ-REP |
| d. Generative AI rule | Publisher-wide: authors must disclose and describe any use of AI technologies in the submitted content and in the work behind it; AI cannot be an author; authors answer for accuracy, attribution and absence of plagiarism; editors judge whether the declared use is acceptable, and content can be rejected for inadequate declaration. | BMJ-AI |
| e. Peer review; time to first decision | Publisher-wide page: BMJ journals use open, single, double or triple anonymised review depending on the journal; reviewers are given two weeks; the average time to first decision is printed on each journal's website (not fetched). DOAJ record for this journal: "Single anonymous peer review"; publication time 33 weeks. | BMJ-PEER, DOAJ |
| f. Indexing and metrics | Journal page: not fetched. NLM Catalog: currently indexed for MEDLINE; also PubMed and PMC. | NLM (id 101745500) |
| g. Preprints | Publisher-wide: BMJ supports preprints on any recognised not-for-profit preprint server and does not treat them as prior publication; the preprint DOI must be given at submission; accepted manuscripts are not to be placed on preprint servers. | BMJ-PRE |
| g. Preregistration | Publisher-wide policy covers clinical trials only (prospective registration). Nothing on preregistered non-trial studies on the pages read. | BMJ-REG |

## 5. Journal of Medical Systems (ISSN 0148-5598, eISSN 1573-689X, publisher Springer)

| Row | Fact | Source |
|---|---|---|
| a. Scope; non-deployed LLM evaluation | not fetched | `link.springer.com` unavailable |
| b. Article types and limits | not fetched | |
| c. Charge | Amount on the journal page: not fetched. | |
| c. Route without a charge | **Not confirmed from the journal's page.** What was read instead: (1) Springer Nature Support states that in its hybrid journals an author can choose the subscription route, "which means no APC will be charged", and that in subscription journals there is in most cases no charge, though colour figures, over-length articles or page charges can cost money in some journals. (2) The publishing model is chosen by the corresponding author after acceptance. (3) Crossref: of the 178 journal articles of 2026, 77 carry a Creative Commons licence and 101 carry only the publisher's text-mining licence. (4) The journal has no DOAJ record (searched by title and by both ISSNs). Points 3 and 4 show that the journal published non-open-access articles throughout 2026. Whether the journal page itself calls the journal hybrid, and whether it has page or colour charges, must still be read. | SN-APC, SN-COST, SN-MODEL, CR, DOAJ |
| c. Waiver for Viet Nam | Publisher-wide: waivers and discounts are described for fully open access journals only. Nothing was read that offers a waiver of the open access charge in a hybrid journal. Country policy page: not fetched. | SN-WAIV |
| d. AI reporting guidelines; generative AI rule | not fetched | |
| e. Peer review; time to first decision | not fetched | |
| f. Indexing and metrics | Journal page: not fetched. NLM Catalog: currently indexed for MEDLINE; also PubMed. | NLM (id 7806056) |
| g. Preprints; preregistration | not fetched | |

## 6. Health Informatics Journal (ISSN 1460-4582, eISSN 1741-2811, publisher SAGE)

| Row | Fact | Source |
|---|---|---|
| a. Scope; non-deployed LLM evaluation | not fetched | SAGE sites not reachable |
| b. Article types and limits | not fetched | |
| c. Charge | Publisher's page: not fetched. DOAJ record: highest charge USD 2000; no other charges. | DOAJ |
| c. Route without a charge | None is recorded. All 105 Crossref records of 2026 carry a Creative Commons licence; DOAJ lists open access since 2020, licence CC BY-NC. | CR, DOAJ |
| c. Waiver for Viet Nam | **not fetched.** DOAJ records that a waiver policy exists and points to `https://uk.sagepub.com/en-gb/eur/gold-open-access-article-processing-charge-waivers`, which refused the request. | DOAJ |
| d. AI reporting guidelines; generative AI rule | not fetched | |
| e. Peer review; time to first decision | Journal page: not fetched. DOAJ record: "Double anonymous peer review"; publication time 4 weeks (as reported to DOAJ; the figure looks too short to be the whole path from submission and should not be relied on). | DOAJ |
| f. Indexing and metrics | Journal page: not fetched. NLM Catalog: currently indexed for MEDLINE; also PubMed. | NLM (id 100883604) |
| g. Preprints; preregistration | not fetched | |

## 7. Journal of Healthcare Informatics Research (ISSN 2509-4971, eISSN 2509-498X, publisher Springer)

| Row | Fact | Source |
|---|---|---|
| a. Scope; non-deployed LLM evaluation | not fetched | `link.springer.com` unavailable |
| b. Article types and limits | not fetched | |
| c. Charge | Amount on the journal page: not fetched. | |
| c. Route without a charge | **Not confirmed from the journal's page.** Same publisher-wide statements as for JMS (subscription route of a hybrid journal carries no charge; model chosen after acceptance). Crossref: of the 31 journal articles of 2026, 22 carry a Creative Commons licence and 9 carry only the publisher's text-mining licence. No DOAJ record (title and both ISSNs). So non-open-access articles were published in 2026, but far fewer than in JMS. | SN-APC, SN-COST, SN-MODEL, CR, DOAJ |
| c. Waiver for Viet Nam | As for JMS: nothing read that offers a waiver in a hybrid journal. | SN-WAIV |
| d. AI reporting guidelines; generative AI rule | not fetched | |
| e. Peer review; time to first decision | not fetched | |
| f. Indexing and metrics | Journal page: not fetched. NLM Catalog: currently indexed in PubMed, deposited in PMC; **no MEDLINE entry** in the record. | NLM (id 101707451) |
| g. Preprints; preregistration | not fetched | |

## 8. Cost: what the fetched pages establish

1. **BMJ HCI: no full waiver for authors in Viet Nam under the publisher-wide policy.** Viet Nam is not on BMJ's full
   waiver list (BMJ-LIST). The best documented outcome is a discount of up to 50%, case by case, asked for before or
   at first submission (BMJ-WAIV); half of the DOAJ-recorded charge of GBP 2390 would remain. The journal's own page
   was not read, so an offer specific to this journal cannot be excluded.
2. **Springer Nature fully open access journals (BMC MIDM, npj Digital Medicine): unknown.** The support article says
   only that requests are decided case by case, on financial need, and are made at submission (SN-WAIV). The page
   that names income groups and countries was not reachable today, so this note cannot say whether Viet Nam gets a
   full waiver, a discount or nothing.
3. **PLOS Digital Health and Health Informatics Journal: unknown.** Both waiver pages refused the request.
4. **JMS and JHIR: a free route is not confirmed on the journal pages (opinion: it probably exists).** The publisher's support
   pages say the subscription route of a hybrid journal carries no charge, and Crossref shows both journals published
   articles without a Creative Commons licence in 2026. The journal pages (model, any page or colour charge, scope,
   limits) were not readable today.

## 9. Opinion of the AI assistant (not fact)

- Opinion: none of the five fully open access journals can be counted as a zero-cost option today. One is ruled out
  by its own list (BMJ HCI); for the other four a waiver for Viet Nam is unverified. A case-by-case request is not a
  route the plan can rely on: the answer comes only after the request is made at submission, and without a full
  waiver the charge is USD 2000 to 4290 (DOAJ figures).
- Opinion: JMS and JHIR are the only two journals here that are likely to meet the money rule, through the
  subscription route. They cannot be recommended yet, because their scope statements and limits were not read; the
  IJMI case of today shows that a scope page can exclude this kind of study outright.
- Opinion: PLOS Digital Health, the only journal whose own pages were read, fits the study on scope and format (no
  length limit, a section on bias and equity of algorithms, no demand for deployment found), and TRIPOD-LLM should
  be acceptable there under the general rule that authors follow the reporting guideline relevant to their study
  type. It only becomes an option if the fee page, read in a browser, grants authors in Viet Nam a full waiver. No
  comparison with the other six on scope is possible from this run.
- Opinion: indexing may weigh in the choice. Fact (NLM): BMC MIDM, BMJ HCI, JMS and HIJ have a current MEDLINE
  entry; npj Digital Medicine, PLOS Digital Health and JHIR have PubMed and PMC entries but no MEDLINE entry. If the
  authors' institutions count Scopus, Web of Science or a quartile, that needs a separate check, which this run
  could not do.

## 10. Pages for a person to open in a browser (to close the gaps)

Save each as plain text, as was done for the Elsevier guides.

1. JMS: <https://link.springer.com/journal/10916/aims-and-scope>, `/submission-guidelines`, `/how-to-publish-with-us`.
2. JHIR: <https://link.springer.com/journal/41666/aims-and-scope>, `/submission-guidelines`, `/how-to-publish-with-us`.
3. Springer Nature country policy: <https://www.springernature.com/gp/open-science/policies/journal-policies/apc-waiver-countries>.
   Look for: which income groups get a full waiver and which a discount, any further condition on a country, whether
   Viet Nam is named, and whether the journal in question is under a separate pricing scheme. Also the lists of fully
   open access and hybrid journals with prices at <https://www.springernature.com/gp/open-science/journals-books/journals>
   (linked from SN-FIND), to confirm that JMS and JHIR are hybrid.
4. PLOS fees and assistance: <https://plos.org/fees/> (look for PLOS Digital Health and for Viet Nam in the country lists).
5. BMC MIDM: <https://bmcmedinformdecismak.biomedcentral.com/about> and `/submission-guidelines/fees-and-funding`.
6. npj Digital Medicine: <https://www.nature.com/npjdigitalmed/aims>, `/article-processing-charges`, `/content`.
7. BMJ HCI: <https://informatics.bmj.com/pages/about> and <https://informatics.bmj.com/pages/authors>.
8. HIJ: <https://journals.sagepub.com/author-instructions/JHI> and the SAGE waiver page named in section 6.

## 11. Summary table

| Journal | Non-deployed LLM evaluation in scope? | Zero-cost route? | Body word limit | Notable requirement | Sources complete? |
|---|---|---|---|---|---|
| BMC Medical Informatics and Decision Making | not fetched | Not shown: fully open access, charge up to USD 3090 (DOAJ); waiver case by case, Viet Nam status not fetched | not fetched | not fetched (DOAJ: open peer review) | No: journal site unavailable; indexer records only |
| npj Digital Medicine | not fetched | Not shown: fully open access, charge up to USD 4290 (DOAJ); waiver case by case, Viet Nam status not fetched | not fetched | not fetched; not in MEDLINE (NLM) | No: journal site unavailable; indexer records only |
| PLOS Digital Health | Not addressed (no exclusion and no deployment requirement on the pages read) | Not shown: fully open access, charge USD 3165 (DOAJ); waiver page not fetched | None | Author Summary of 150 to 200 words; abstract 300 words; all underlying data public; AI use disclosed in the article; not in MEDLINE | Partly: journal pages complete, fee and waiver page missing |
| BMJ Health & Care Informatics | not fetched | **No** under the publisher-wide policy: Viet Nam not on the full waiver list; at most a 50% discount, case by case; charge GBP 2390 (DOAJ) | not fetched | Reporting checklist file; waiver request only before or at first submission | Partly: publisher-wide pages and waiver list read, journal site refused |
| Journal of Medical Systems | not fetched | Not confirmed on the journal page. Publisher support page: the subscription route of a hybrid journal carries no charge; Crossref: 101 of 178 articles of 2026 without a Creative Commons licence. Opinion: probably yes | not fetched | not fetched; in MEDLINE (NLM) | No: journal site unavailable |
| Health Informatics Journal | not fetched | Not shown: fully open access, charge USD 2000 (DOAJ); waiver page not fetched | not fetched | not fetched (DOAJ: double anonymous review); in MEDLINE (NLM) | No: publisher sites not reachable; indexer records only |
| Journal of Healthcare Informatics Research | not fetched | Not confirmed on the journal page. Same support page as JMS; Crossref: 9 of 31 articles of 2026 without a Creative Commons licence. Opinion: probably yes | not fetched | not fetched; not in MEDLINE (NLM) | No: journal site unavailable |
