# Elsevier venues: facts checked on 24 December 2026

Journals: Journal of Biomedical Informatics (JBI), Artificial Intelligence in Medicine (AIIM), and
International Journal of Medical Informatics (IJMI, for comparison). One further Elsevier journal is listed in
section 6 with partial facts.

Written by an AI assistant (Claude Code). No person has checked this note. Every statement about a journal carries a
source code from section 0; the access date of every source is 24 December 2026. Text is paraphrased; there is at most
one short quotation per journal. Judgements are in section 7 and are labelled as opinion.

## 0. Sources and how they were read

| Code | Source | How it was read |
|---|---|---|
| S-JBI | Saved file `C:/Users/Admin/AppData/Local/Temp/claude/s/921890872118/scratchpad/ijmi_guide/jbi_guide.txt` (page <https://www.sciencedirect.com/journal/journal-of-biomedical-informatics/publish/guide-for-authors>, saved from a browser today) | Read directly; line numbers given. **The file is cut at line 1006, inside the *References* section**: the sections *Submitting your manuscript* and *After receiving a final decision* are not in it. |
| S-AIIM | Saved file `C:/Users/Admin/AppData/Local/Temp/claude/s/921890872118/scratchpad/ijmi_guide/aiim_guide.txt` (page <https://www.sciencedirect.com/journal/artificial-intelligence-in-medicine/publish/guide-for-authors>) | Read directly; complete to *Author support* (1,057 lines). |
| S-IJMI | Saved file `C:/Users/Admin/AppData/Local/Temp/claude/s/921890872118/scratchpad/ijmi_guide/ijmi_guide.txt` (page <https://www.sciencedirect.com/journal/international-journal-of-medical-informatics/publish/guide-for-authors>) | Read directly; cut in the first paragraph of *Article Transfer Service* (last line of text: 1065). |
| E-PRICE | <https://www.elsevier.com/about/policies-and-standards/pricing> | Fetched; the statements used here were also found as literal strings in the raw HTML. |
| E-APC | <https://legacyfileshare.elsevier.com/els_com_pricing/article-publishing-charge.xlsx> (linked from E-PRICE) | Spreadsheet parsed directly. Its header reads: prices excluding taxes, as of 02-Dec-2026. Columns: ISSN, Title, Business model, USD, EUR, GBP, JPY. |
| E-CHOICE | <https://www.elsevier.com/researcher/author/open-access/choice> | Read through a fetch tool that returns a summary of the page. |
| E-WAIVE | <https://www.elsevier.support/publishing/answer/what-is-elseviers-waiver-policy-for-open-access-fees> (reached by redirect from `service.elsevier.com/app/answers/detail/a_id/5973/`) | Summary read, as above. The summary reports a last-updated date of 4 October 2026. |
| E-SHARE | <https://www.elsevier.com/about/policies-and-standards/sharing> | Summary read, as above. |
| E-EMB | <https://assets.ctfassets.net/o78em1y1w4i4/B9Hf8A898d6upwp0Uq2Wp/58aab9d0f341d2cf581bcb090d7c7705/Embargos-per-journal.xlsx> (linked from E-SHARE) | Spreadsheet parsed directly. Title in the file: *Journal Specific Embargo Periods 2025*; column *Embargo Period (months)*; the file says the periods are subject to change. |
| E-SHOP | `https://shop.elsevier.com/journals/<name>/<ISSN>` for JBI (`journal-of-biomedical-informatics/1532-0464`), AIIM (`artificial-intelligence-in-medicine/0933-3657`), IJMI (`international-journal-of-medical-informatics/1386-5056`), Health Policy and Technology (`health-policy-and-technology/2211-8837`), Computers in Biology and Medicine (`computers-in-biology-and-medicine/0010-4825`) | Summary read, as above. |
| NLM | NLM Catalog through E-utilities: `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nlmcatalog&id=<id>&retmode=xml`, ids 100970413 (JBI), 8915031 (AIIM), 9711057 (IJMI), found with `esearch.fcgi?db=nlmcatalog&term=<ISSN>[ISSN]` | XML read directly. This is the indexer's record, not the journal's page. |
| CR | Crossref REST API, `https://api.crossref.org/works` | JSON read directly (metadata only). |

Pages that could not be fetched (each tried once unless noted), so the cells that depend on them say "not fetched":

| Page | Result |
|---|---|
| `https://www.sciencedirect.com/journal/<journal>/publish/open-access-options` for JBI, AIIM, IJMI | HTTP 403 (all three) |
| `https://www.sciencedirect.com/journal/<journal>/about/insights` for JBI, AIIM, IJMI (speed figures, indexing list) | HTTP 403 (all three) |
| <https://www.sciencedirect.com/journal/health-policy-and-technology/publish/guide-for-authors> | HTTP 403 |
| <https://www.research4life.org/access/eligibility/> and the address that E-WAIVE links, `http://www.research4life.org/eligibility/` | HTTP 403 (both) |
| <https://mjl.clarivate.com/search-results?issn=1532-0464> (Web of Science Master Journal List) | Returned an empty application shell with no journal data; not used. Not tried for the other two journals. |
| Scopus source pages | Not attempted. |
| Aims-and-scope pages of two Springer journals (`link.springer.com/journal/10916/aims-and-scope`, `link.springer.com/journal/41666/aims-and-scope`) | HTTP 503 (twice) and 502. No fact about these journals is recorded in this note. |

Caveat on the summary reads: E-CHOICE, E-WAIVE, E-SHARE and E-SHOP were read through a tool that summarises the page.
Their content agrees with E-PRICE and with the saved guides where they overlap, but a number taken from them alone
(the five-year impact factors, the update date of E-WAIVE) should be re-read in a browser before it is cited anywhere.

No project, author or institution identifier was sent in any request. Whether the corresponding author's institution
has a publishing agreement with Elsevier was therefore not checked.

## 1. Journal of Biomedical Informatics (ISSN 1532-0464)

| Row | Fact | Source |
|---|---|---|
| a. Scope | Describes itself as a methodology journal: it publishes new methods and techniques of general applicability. A paper should address a real biomedical or clinical problem, develop a novel approach, and evaluate it against current state-of-the-art methods. Involvement of healthcare professionals in motivating the work and in evaluating the results is expected. | S-JBI line 91 |
| a. Scope (continued) | Papers should make a conceptual contribution, usually a methodological innovation or generalizable lessons from an informatics project. Topics named include clinical decision support, patient safety, natural language processing, and artificial intelligence and machine learning. Whatever the topic, the paper must centre on novel informatics methods and compare them with current approaches. | S-JBI lines 95, 97 |
| a. Country-specific work | Health systems or approaches specific to one country are considered only when they give lessons that generalize to readers in other countries, languages and health systems. | S-JBI line 99 |
| a. Machine learning papers | Considered only when the method shows substantial novelty beyond the state of the art, the evaluation is sound, and the potential for use in clinical practice is assessed. A known machine learning method applied to a novel and important clinical problem may be suitable as a Special Communication when it gives novel insights or lessons. | S-JBI line 105 |
| a. Emphasis | In the section on special issues the journal states its emphasis on methodological innovation and methodological reviews "rather than on applications or evaluations". | S-JBI line 168 |
| a. Large language models without deployment | **Not addressed.** The saved text has no statement that names large language models, benchmark studies, clinical deployment or required clinical validation as a condition of scope. The only item specific to generative AI is a reporting instruction (row d). The guide points to an editorial on which of three Elsevier journals (JBI, AIIM, Intelligence-Based Medicine) should receive AI-in-medicine manuscripts; the link target is not in the saved text and the editorial was not fetched. | S-JBI lines 87-111, 813-823 |
| b. Article types that could hold the study | *Original research* (chosen as *Research Paper* in the submission system): a biomedically or clinically motivated system or approach that required the development of innovative methods, not the application of established techniques; generalizability of the new method must be clear. | S-JBI line 116 |
| b. (continued) | *Special communication*: generalizable novel conclusions, recommendations or lessons for developers or users of informatics methods, based on the application of existing methods, with results; may report a research study, including an existing approach applied in a new informatics domain. | S-JBI line 140 |
| b. (continued) | *Commentaries* (generally shorter, often invited), *Letters to the Editor*. Methodological reviews and editorials are by invitation only. | S-JBI lines 118-152 |
| b. Limits (list headed *All submissions should*) | Structured abstract with the headings Objective, Methods, Results, Conclusion; total <= 300 words. Keywords. Body structured as Introduction, Related Work, Methods, Results, Discussion, Conclusion; total <= 6000 words. Total number of figures and tables <= 8. | S-JBI lines 156-164 (abstract also at line 600; keywords 1 to 7 at line 622) |
| b. Further required parts | *Statement of Significance*: a table at the end of the introduction, 150 words or less, with the headings Problem or Issue; What is Already Known; What this Paper Adds; Who would benefit from the new knowledge in this paper. A graphical abstract is required at submission. CRediT author statement is required. | S-JBI lines 947-957, 628, 904 |
| b. References | No limit on the number of references in the saved part. Reference format is free at submission if consistent. The rest of the *References* section is not in the saved file. | S-JBI lines 983-1006 |
| b. Supplementary material | Allowed and encouraged; each file is cited in the text and submitted with the manuscript. Appendices are allowed (named A, B, ...). | S-JBI lines 764-776, 938-944 |
| b. Research data | Option C: authors are required to deposit research data in a repository and give the link at submission, or to state at submission why sharing is not possible. The page lists repositories that may be used (among them Dataverse, Dryad, Figshare, GitHub, Mendeley Data); the Open Science Framework and Zenodo are not in the printed list, and the page does not say that other repositories are refused. | S-JBI lines 805-811, 825-883 |
| c. Article publishing charge | USD 3,550; EUR 3,240; GBP 2,840; JPY 462,320 (excluding taxes; as of 02-Dec-2026). Business model printed: *Hybrid Open Access*. | E-APC row for ISSN 1532-0464 |
| c. Route without a charge | The publisher's general page states that authors in hybrid journals can publish under the subscription model at no cost. The journal's own open access options page: not fetched (403). The saved guide only refers to that page; the journal page header prints *Supports open access*. | E-PRICE; S-JBI lines 6, 212 |
| c. Waiver or discount for Viet Nam | None for this journal: Elsevier's waiver policy does not apply to hybrid journals. (Details in section 4.) | E-PRICE, E-WAIVE |
| d. Reporting guidelines | For studies of generative-AI chatbots used to summarize clinical evidence or give health advice, the journal asks authors to use the CHART reporting items, checklist and diagram. PRISMA is required for methodological reviews. CONSORT is encouraged for randomized trials. SAGER is advised. No TRIPOD-family guideline (TRIPOD+AI, TRIPOD-LLM) and no journal checklist for machine learning is named in the saved text. | S-JBI lines 817-823, 975-981, 541-553, 421 |
| d. CHART, bibliographic pointer | Crossref lists the CHART statement under several DOIs, among them doi:10.1136/bmjmed-2025-001632 (BMJ Medicine, 2025) and doi:10.1093/bjs/znaf142 (British Journal of Surgery, 2025). The JBI page links a ScienceDirect copy whose address is not in the saved text. Metadata only; the statement itself was not read in this run. | CR |
| d. Generative AI use by authors | Must be declared at submission when used: a section placed before the references, with the tool and the purpose, and the authors' statement of responsibility. AI tools cannot be listed as authors. Basic grammar, spelling and reference tools need no declaration. Use of generative AI in a graphical abstract must follow Elsevier's policy. | S-JBI lines 331-360, 634 |
| e. Peer review | Single anonymized; normally at least two reviewers after an editor's first assessment. Time to first decision: not fetched (insights page 403; not printed in the saved guide). | S-JBI line 190 |
| f. Indexing and metrics | Printed in the header of the journal page: CiteScore 10.8, Impact Factor 5.9 (year not printed). Five-year impact factor 5.8 (E-SHOP, summary read). MEDLINE: currently indexed, full treatment, coverage from v34n1 (Feb. 2001) per the NLM Catalog record. Scopus, Science Citation Index Expanded, quartile: not fetched. | S-JBI lines 7-10; E-SHOP; NLM id 100970413 |
| g. Preprints | Sharing a preprint does not count as prior publication. Free optional posting on SSRN at submission, public after the initial desk review; the choice has no effect on the editorial outcome. Embargo for public sharing of the accepted manuscript in a repository under the subscription route: 12 months. | S-JBI lines 367-385; E-EMB |
| g. Preregistered studies | Not addressed for studies that are not clinical trials. Registration is required for clinical trials only (ICMJE). The submission declaration lists a registered report among the earlier forms that do not count as prior publication. No registered-report article type is listed. | S-JBI lines 223, 515-523 |

## 2. Artificial Intelligence in Medicine (ISSN 0933-3657)

| Row | Fact | Source |
|---|---|---|
| a. Scope | Theory and practice of AI in medicine, medically oriented human biology and health care. A manuscript is considered when it has both a potential high impact in a medical or healthcare domain and "Strong novelty of method and theory related to AI and computer science techniques". | S-AIIM lines 80-87 |
| a. Scope (continued) | Papers must refer to real medical domains, treated in depth from the technical and the medical side. A clinical assessment of usefulness and potential impact is strongly recommended (not stated as required). | S-AIIM line 89 |
| a. Novelty | The novelty sought is methodological or theoretical, and mainly in AI and computer science. A methodological paper proposes a strategy and methods, shows by experimental evaluation how they apply to medicine, compares them with other proposals and discusses what is new. Applying well-known or already published algorithms and techniques to medical data is stated not to be original research of interest to the journal. | S-AIIM lines 91, 131 |
| a. Topics named | Among others: AI-based clinical decision making; natural language processing in medicine; AI-based modeling and management of healthcare pathways and clinical guidelines; machine learning in medicine; methodological, philosophical, ethical and social issues of AI in healthcare. | S-AIIM lines 93-127 |
| a. Large language models without deployment | **Not addressed.** The saved text (complete) has no statement that names large language models, benchmark or performance-only studies, clinical deployment or required clinical validation. The restriction that applies is the novelty rule above. | S-AIIM lines 78-161 |
| b. Article types that could hold the study | *Original research contributions* (theoretical or methodological papers about novel approaches); *Position papers* (scientific challenges of a field, founded on the literature); *Methodological reviews/surveys*. Other listed kinds: editorials, guest editorials, letters to the editor, book reviews, erratum, historical perspectives, in memoriam, and *PhD projects* (for PhD candidates to present the goals and approach of a PhD project, not detailed results). | S-AIIM lines 133-155 |
| b. Limits | Abstract: at most 250 words; the section is titled *Abstract* and no headings are prescribed. Keywords: 1 to 7. **No word limit for the body and no limit on tables, figures or references is printed anywhere in the saved guide.** Highlights are encouraged (3 to 5 bullets, each at most 85 characters with spaces, separate file). Numbered sections. | S-AIIM lines 556-558, 578, 582-590, 790-799 |
| b. References | Numbered in square brackets in order of appearance; more than six authors: first six, then et al.; journal names abbreviated (LTWA); free format at submission if consistent. | S-AIIM lines 872-892 |
| b. Supplementary material | Allowed and encouraged; appendices allowed. Research data: Option B (deposit encouraged; otherwise a statement). Optional co-submission of a data or methods article to Data in Brief or MethodsX, which carries its own charge. | S-AIIM lines 719-733, 847-853, 760-788 |
| b. Other | Authors confirm at submission whether the research needs an ethics statement and, when it does not, state why. CRediT statement required. | S-AIIM lines 166, 813 |
| c. Article publishing charge | USD 3,440; EUR 3,140; GBP 2,750; JPY 448,000 (excluding taxes; as of 02-Dec-2026). Business model printed: *Hybrid Open Access*. | E-APC row for ISSN 0933-3657 |
| c. Route without a charge | Publisher's general page: subscription route at no cost in hybrid journals. The guide's submission checklist ties payment of the charge to open access articles. The journal's own open access options page: not fetched (403). | E-PRICE; S-AIIM lines 981, 1012 |
| c. Waiver or discount for Viet Nam | None for this journal (hybrid). See section 4. | E-PRICE, E-WAIVE |
| d. Reporting guidelines | No reporting guideline specific to AI studies is named. CONSORT is encouraged for randomized trials; SAGER is advised. No journal checklist for machine learning is named. | S-AIIM lines 401, 507-511 |
| d. Generative AI use by authors | Same declaration rule as JBI (section before the references; AI tools not authors; basic tools exempt). | S-AIIM lines 311-340 |
| e. Peer review | Single anonymized; normally at least two reviewers. Time to first decision: not fetched (insights page 403; not printed in the saved guide). | S-AIIM line 170 |
| f. Indexing and metrics | Printed in the header of the journal page: CiteScore 15.0, Impact Factor 7.8 (year not printed). Five-year impact factor 7.9 (E-SHOP, summary read). MEDLINE: currently indexed, full treatment, per the NLM Catalog record. Scopus, Science Citation Index Expanded, quartile: not fetched. | S-AIIM lines 7-10; E-SHOP; NLM id 8915031 |
| g. Preprints | Same as JBI (not prior publication; optional SSRN posting). Embargo for the accepted manuscript under the subscription route: 12 months. | S-AIIM lines 347-365; E-EMB |
| g. Preregistered studies | Not addressed for studies that are not clinical trials; registered report listed in the submission declaration as not prior publication; no registered-report article type. | S-AIIM lines 203, 481-489 |

## 3. International Journal of Medical Informatics (ISSN 1386-5056), for comparison

| Row | Fact | Source |
|---|---|---|
| a. Scope | Design, development, integration, implementation, deployment, evaluation and application of information and communication technologies in healthcare. Submissions are expected to put implementation fidelity, measurable clinical or population impact, equity, sustainability and governance ahead of algorithmic novelty alone. Priority areas include AI implementation and governance. In scope are also safety and policy (patient safety, legal and regulatory frameworks, governance). | S-IJMI lines 81-99 |
| a. Large language models without deployment | **Stated to be out of scope.** Studies solely on AI, machine learning, deep learning or large language models "will only be considered when integrated into clinical systems", with robust external validation and an evaluation of clinical outcomes. | S-IJMI line 93 |
| a. Out-of-scope list | Includes: studies whose primary outcome is technical model performance without prospective clinical deployment, validated patient or provider outcomes, or a documented Clinical Translation Roadmap; methodological studies or evaluations of algorithm performance without clinical implementation or assessment of patient impact; single-site studies without transferability analysis, except in under-represented settings where the context is the main contribution; conceptual models without implementation results. | S-IJMI lines 103-121 |
| b. Article types and limits | Table of limits (abstract / full text without figures, tables and appendices / figures / tables / summary table): Original research article 300 / 3000 / 4 / 5 / 2-4 bullet points; Implementation report 300 / 3000 / 3 / 3 / 2-4; Review or qualitative study 300 / 4000 / 3 / 4 / 2-4; Short communication 150 / 1500 / 1 / 1 / 2; Letter to the editor 400 words; Editorial (invited) 1000 words. The page says that not complying leads to rejection. | S-IJMI lines 123-221 |
| b. Original research article, as defined | Quantitative studies on design, deployment, evaluation or governance of health information technology in real clinical settings; studies should go beyond technical performance to patient, clinician or health-system outcomes. | S-IJMI line 223 |
| b. Other | Abstract at most 300 words with headings (no fixed list); keywords 1 to 7; highlights and graphical abstract encouraged; supplementary material allowed; research data Option B; no limit on references printed. | S-IJMI lines 633, 655, 661, 673, 800, 841 |
| c. Article publishing charge | USD 3,450; EUR 3,150; GBP 2,760; JPY 449,300 (excluding taxes; as of 02-Dec-2026). Business model printed: *Hybrid Open Access*. | E-APC row for ISSN 1386-5056 |
| c. Route without a charge; waiver | As for JBI and AIIM: subscription route at no cost (publisher's general page); no waiver for hybrid journals; journal's own open access options page not fetched (403). | E-PRICE, E-WAIVE; S-IJMI line 1052 |
| d. Reporting guidelines | For studies on AI, machine learning or natural language processing: the journal's own Machine Learning checklist as supplementary material at submission, and supporting information in an appendix; manuscripts that do not conform may be returned without review. Standards named: TRIPOD+AI, DECIDE-AI, SPIRIT-AI, PROBAST-AI, CONSORT-AI. SQUIRE 2.0 for implementation reports; PRISMA, ENTREQ or ROSES for reviews. TRIPOD-LLM is not named. | S-IJMI lines 225-251 |
| d. Editorials the page points to | PII S1386505621001362 = doi:10.1016/j.ijmedinf.2021.104510 (Cabitza, Campagner, 2021, title in Crossref: The need to separate the wheat from the chaff in medical informatics); PII S1386505623001685 = doi:10.1016/j.ijmedinf.2023.105150 (Marin, 2023, title in Crossref: Artificial intelligence in healthcare and IJMI scope). Bibliographic metadata only; the texts were not fetched. | CR (filter `alternative-id`) |
| d. Generative AI use by authors | Same declaration rule as JBI. | S-IJMI lines 396-425 |
| e. Peer review | Single anonymized; normally at least two reviewers. Time to first decision: not fetched. | S-IJMI line 255 |
| f. Indexing and metrics | Printed in the header of the journal page: CiteScore 8.8, Impact Factor 5.0 (year not printed). Five-year impact factor 5.2 (E-SHOP, summary read). MEDLINE: currently indexed, full treatment, per the NLM Catalog record. Scopus, Science Citation Index Expanded, quartile: not fetched. | S-IJMI lines 7-10; E-SHOP; NLM id 9711057 |
| g. Preprints; preregistration | Same as JBI (not prior publication; optional SSRN posting); embargo 12 months. Preregistration of studies that are not clinical trials: not addressed. | S-IJMI lines 288, 432-450, 566-570; E-EMB |

## 4. Cost: what the publisher's pages state (applies to all three journals)

1. All three journals are printed as *Hybrid Open Access* in the publisher's price list (E-APC).
2. E-PRICE states that authors in hybrid journals "can publish under the subscription model at no cost" and may use the
   publisher's sharing policy; E-CHOICE says the same.
3. E-PRICE and E-WAIVE state that the waiver policy does not apply to hybrid journals; E-WAIVE gives the reason that the
   subscription route is free of charge to authors.
4. For fully open access journals only: full waiver for authors from 69 countries (Research4Life Group A) and a 50%
   discount for authors from 57 countries (Group B); E-CHOICE adds that this applies when all author groups are in
   eligible countries. E-PRICE prints the counts, not the country names. **Whether Viet Nam is in Group A or Group B:
   not fetched** (the Research4Life eligibility page refused both attempts).
5. Geographical pricing pilot (E-PRICE): roughly 300 fully gold open access journals, price set by the income level of
   the countries of the author group. In the country table on that page Viet Nam is printed under *Upper-middle income 1
   (45% of APC to be paid)*. The pilot does not concern hybrid journals. The list of participating journals
   (`https://www.elsevier.com/about/policies-and-standards/pricing/gpoa-journals-list`) was not fetched.
6. Under the subscription route (E-SHARE, summary read): a preprint may be shared anywhere at any time; the accepted
   manuscript may be shared at once on a personal homepage or blog and, after the embargo, in an institutional
   repository under a CC-BY-NC-ND licence with a link to the published article. The embargo is 12 months for JBI, AIIM
   and IJMI (E-EMB).
7. In all three guides, eligibility for a publishing agreement and for discounts linked to it depends only on the
   affiliation of the corresponding author (S-JBI line 249; S-AIIM line 229; S-IJMI line 314).

Result for the rule "publication costs the authors 0": for JBI, AIIM and IJMI the only route found is the subscription
route. It is stated on the publisher's general pages and is consistent with the price list; it could not be confirmed on
each journal's own open access options page (not fetched). Open access in these three journals has no waiver for
authors in Viet Nam.

## 5. Answers to the questions of the task

**Does JBI or AIIM exclude or restrict studies of large language models that have no clinical deployment, as IJMI now
does?** No such statement is in either saved guide. Neither names large language models, clinical deployment, patient
or provider outcomes, or a translation roadmap as a condition of scope. JBI's only text specific to language-model
chatbots is the request to report such studies with CHART.

**Does either state requirements on methodological novelty that a measurement study would have to meet?** Yes, both.

- JBI: a novel informatics method, compared with the current state of the art, is required whatever the topic (lines
  91, 97); original research must have required innovative methods and not the application of established techniques
  (line 116); machine learning papers need substantial novelty beyond the state of the art and an assessment of the
  potential for clinical use (line 105); the stated emphasis is on methodological innovation and not on applications or
  evaluations (line 168); involvement of healthcare professionals is expected (line 91); country-specific work needs
  generalizable lessons (line 99). The one type built on existing methods is the Special Communication (line 140).
- AIIM: strong novelty of AI method or theory together with medical impact (lines 84-87); comparison with other
  proposals and an explicit account of what is new (line 91); application of known techniques to medical data is not of
  interest (line 131); a clinical assessment is strongly recommended (line 89).

**Word limits and structure, as the saved text gives them.**

| Journal | Abstract | Body | Tables and figures | Structure rule | Where |
|---|---|---|---|---|---|
| JBI | <= 300 words, structured: Objective, Methods, Results, Conclusion | <= 6000 words | total of figures and tables <= 8 | Introduction, Related Work, Methods, Results, Discussion, Conclusion; Statement of Significance table (<= 150 words) at the end of the introduction; graphical abstract required | S-JBI, list *All submissions should* (lines 156-164); *Statement of Significance* (lines 947-957); *Graphical abstract* (line 628) |
| AIIM | <= 250 words; no headings prescribed | no limit printed | no limit printed | numbered sections; highlights encouraged | S-AIIM, *Abstract* (line 558); *Article structure* (lines 790-799); *Highlights* (lines 582-590) |
| IJMI | <= 300 words (original research article) | <= 3000 words, without figures, tables and appendices | 4 figures, 5 tables, plus a summary table of 2-4 bullet points | numbered sections; AI studies add an appendix and the Machine Learning checklist | S-IJMI, table under *Article types* (lines 137-221); lines 243-247 |

## 6. One further journal (partial facts): Health Policy and Technology (Elsevier, ISSN 2211-8837)

| Row | Fact | Source |
|---|---|---|
| Scope | Cross-disciplinary journal on health policy and the role of technology in clinical and non-clinical health settings, for policy makers, health professionals, technology providers and academia. Topic areas printed include national studies on health policy and the outcomes of technology-driven initiatives, cross-national comparisons of health policy, health technology assessment methods, eHealth indicators and benchmarks, and regulation. Artificial intelligence and large language models are not named in the scope text of this page; no out-of-scope list is printed. | E-SHOP (summary read) |
| Article types, limits, reporting rules, peer review | not fetched (guide for authors: HTTP 403) | - |
| Cost | Business model *Hybrid Open Access*; charge USD 3,000; EUR 2,740; GBP 2,400; JPY 390,690. Subscription route at no cost per the publisher's general page. Embargo 12 months. | E-APC; E-PRICE; E-EMB |
| Metrics | Impact factor 3.4; five-year impact factor 3.8 (summary read). MEDLINE, Scopus, Science Citation Index Expanded, quartile: not fetched. | E-SHOP |

Checked and not added: Computers in Biology and Medicine (ISSN 0010-4825; *Hybrid Open Access*, USD 3,080 in E-APC).
The scope text on its shop page lists medical informatics among many topics, does not name language models or
evaluation studies, and says the journal does not consider papers with minor model changes or without comparison with
state-of-the-art methods. Also seen in E-APC: Intelligence-Based Medicine (ISSN 2666-5212), *Full Open Access*, USD
2,500; its scope was not fetched and no zero-cost route for authors in Viet Nam was found (items 4 and 5 of
section 4).

## 7. Opinion of the AI assistant (not fact)

1. JBI and AIIM do not carry IJMI's deployment condition, but each has a gate that a measurement study meets head-on:
   a novel method measured against the state of the art. In my reading a preregistered audit of existing models is, in
   the terms these journals use, an evaluation or an application. A return without review looks likely at AIIM and
   possible at JBI unless the manuscript is rewritten around a method.
2. If JBI is tried, the contribution would have to be presented as a generalizable method (attribution of departures to
   named standards with planted decoys as the chance comparator, and the certified abstention layer), with a Related
   Work section and a comparison with existing approaches, or be offered as a Special Communication. Three stated
   expectations work against this manuscript: involvement of healthcare professionals (there is no physician author),
   generalizable lessons beyond one country, and the data deposit rule (the project keeps guideline text and the
   dataset private, so a statement of reasons would be needed).
3. Format fit at JBI is easy on length: the short version (2,849 words, 273-word abstract) is far below 6,000 and 300.
   Its 4 tables and 4 figures equal the limit of 8 exactly, so the Statement of Significance table may count against it;
   the page does not say. The current headings of `manuscript/jamia/main.md` have no Related Work section. The long
   version was not measured here (a raw `wc -w` of the whole file, with front matter, tables and references, gives
   15,896).
4. CHART is the reporting guideline JBI names for chatbot studies; the manuscript reports with TRIPOD-LLM, which
   none of the three guides names. A CHART checklist would probably be needed in addition for JBI.
5. Health Policy and Technology fits the policy question (whose standard applies in a given jurisdiction) but its scope
   text does not mention AI; its limits and article types must be read in a browser before it is considered.
6. Before any decision, a person should open in a browser the pages this run could not fetch: the open access options
   page and the insights page of each journal, the JBI editorial on where to send AI-in-medicine manuscripts, and the
   Research4Life eligibility list.

## 8. Summary table

| Journal | Deployed-free LLM evaluation in scope? | Zero-cost route? | Body word limit | Notable requirement | Sources complete? |
|---|---|---|---|---|---|
| Journal of Biomedical Informatics | Not addressed by name. Restricted by the rule that every paper must present a novel method compared with the state of the art; emphasis not on evaluations. | Yes by the publisher's general page and price list (hybrid, subscription route). Journal's own open access page not fetched. No waiver for the open access charge (USD 3,550). | 6,000 (abstract 300; figures plus tables 8) | Novel method; healthcare-professional involvement expected; Statement of Significance table; graphical abstract; CHART for chatbot health-advice studies; data deposit or a statement (Option C) | Partial: guide cut in *References*; open access page, insights page, scope editorial not fetched |
| Artificial Intelligence in Medicine | Not addressed by name. Restricted by the rule of strong novelty in AI method or theory; application of known techniques not of interest. | Yes, same basis. No waiver for the open access charge (USD 3,440). | None printed (abstract 250) | Novelty in AI and computer science plus medical impact; clinical assessment strongly recommended; ethics-statement confirmation | Partial: guide complete; open access page and insights page not fetched |
| International Journal of Medical Informatics | Stated out of scope unless integrated into clinical systems with external validation and clinical outcomes, or with a documented Clinical Translation Roadmap. | Yes, same basis. No waiver for the open access charge (USD 3,450). | 3,000 (abstract 300; 4 figures; 5 tables) | Machine Learning checklist; TRIPOD+AI family named; summary table | Partial: guide cut after *Article Transfer Service*; open access page and insights page not fetched |
| Health Policy and Technology (further journal) | Not addressed (AI not named in the scope text read). | Yes, same basis (hybrid; open access charge USD 3,000). | not fetched | not fetched | No: only shop page, price list and embargo list |
