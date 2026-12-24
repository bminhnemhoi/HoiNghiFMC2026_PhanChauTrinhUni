# Independent fact check of `venue_decision_brief.md`

Checked on 24 December 2026 by an AI assistant in the role of integrity auditor. No person has checked this file. The
brief was not edited. Every source below was opened again in this run on 24 December 2026 (client name sent:
`generic-client/1.0`; no project, personal or author identifier in any request). Line numbers `ijmi:`, `jbi:`, `aiim:`
are those of the three saved guide files in `C:/Users/Admin/AppData/Local/Temp/claude/s/921890872118/scratchpad/ijmi_guide/`.

## Verdict

PASS with corrections. No error was found in any amount of money, in any statement that a route costs 0, in any
statement on waivers and Viet Nam, or in any word limit. The claim about the IJMI scope text agrees with the saved guide.
Two statements are not supported or wrong (items 87 and 117), four are imprecise (items 3, 28, 107, 119), and one group
of counts could be traced only to the evidence report (item 30). No person is called a physician.

## How each source was read

| Source | Method in this run | Result |
|---|---|---|
| Three saved guides (IJMI, JBI, AIIM) | read as text files | opened |
| Elsevier pricing, waiver, open access choice, sharing pages; five shop pages | raw HTML through curl, converted to text | opened (HTTP 200); the brief's "read as summaries" caveat can be dropped for the figures below |
| Elsevier price list and embargo list (.xlsx) | downloaded, parsed with the standard library | opened |
| IJMI open access options page on ScienceDirect | curl and fetch tool | not fetched (HTTP 403; curl is redirected to an error page) |
| NLM Catalog, PubMed, PubMed Central (E-utilities); Crossref; DOAJ | API, XML or JSON | opened |
| JMIR journal pages (scope, fees, indexing, instructions) | raw HTML | opened |
| JMIR support articles 115004950787, 115002798327, 115001277847, 13387268671771 | raw HTML | opened |
| JMIR support articles 115001312147, 360021623072, 37982552280987, 115001575267 | HTML refused (HTTP 403); the publisher's own help-centre API on the same host, `https://support.jmir.org/api/v2/help_center/en-us/articles/<id>.json`, returned the article body | opened |
| World Bank country and lending groups page | raw HTML | opened |
| Oxford pages (JAMIA, JAMIA Open, charges, waiver policy) | raw HTML refused (HTTP 403); read through a fetch tool whose reader model was asked for verbatim sentences. Same method as the brief | opened through a reader only |
| PLOS Digital Health, seven journal pages | raw HTML | opened; `https://plos.org/publish/fees/` not fetched (HTTP 403) |
| BMJ fees page, full waiver list (PDF, text taken with PyMuPDF), reporting page | raw | opened |
| Springer Nature Support, four articles | raw HTML | opened |
| SAGE waiver page | curl | not fetched (HTTP 403) |
| Internet Archive copies of the IJMI home page, timestamps 20260330050024 and 20260331025925 | raw HTML | opened (archive copy, not the publisher's live page) |

## Items (one line each)

Status words: CONFIRMED; CONFIRMED-READER (confirmed through the reader tool only); IMPRECISE; NOT SUPPORTED; WRONG;
TRACED ONLY (agrees with the evidence report, not reproduced here).

### IJMI

1. CONFIRMED | Studies solely on AI or large language models are considered only when integrated into clinical systems with external validation and clinical outcome evaluation | ijmi:93
2. CONFIRMED | Out of scope: technical performance as primary outcome without prospective deployment, validated outcomes or a documented translation roadmap | ijmi:105
3. IMPRECISE | Out of scope: algorithm performance evaluations "without clinical implementation" (brief rows IJMI, 3.1, 3.5 item 3) | ijmi:117 ends with a second alternative, patient impact assessment, which the brief leaves out. The study has neither, so the conclusion stands; the sentence should be given in full
4. CONFIRMED | Original research article: abstract 300, body 3,000 (figures, tables, appendices not counted), 4 figures, 5 tables, summary table of 2 to 4 points | ijmi:137-161
5. CONFIRMED | A breach of these limits leads to rejection | ijmi:137
6. CONFIRMED | AI studies: information as appendix and the journal's Machine Learning checklist as supplementary material; non-conforming manuscripts may be returned without review | ijmi:245
7. CONFIRMED | Standards named are TRIPOD+AI, DECIDE-AI, SPIRIT-AI, PROBAST-AI, CONSORT-AI; TRIPOD-LLM is not named anywhere in the file | ijmi:247
8. CONFIRMED | Cross-national evidence across regulatory and linguistic contexts; priority areas include AI implementation and governance; safety and policy entry | ijmi:81, 85, 99
9. CONFIRMED | Numbered sections | ijmi:872
10. CONFIRMED | Generative AI: tools only with human oversight; declaration in a new section before the reference list, with the section title given | ijmi:400, 418-421
11. CONFIRMED | CRediT statement required | ijmi:888
12. CONFIRMED | Declarations tool always completed; standard sentence when there is no funding | ijmi:368, 392
13. CONFIRMED | Highlights encouraged, separate editable file, 3 to 5 points, at most 85 characters with spaces | ijmi:661-667
14. CONFIRMED | Appendices named A, B; every supplementary file cited in the text | ijmi:926, 804
15. CONFIRMED | Source as .doc/.docx or .tex; full postal address of each affiliation | ijmi:611, 625
16. CONFIRMED | Research data Option B: deposit encouraged | ijmi:841
17. CONFIRMED | References numbered in square brackets, in order of appearance | ijmi:959, 961 (the brief cites the note of 24 December; the saved file supports it)
18. CONFIRMED | Charge tied to open access articles; transfer service; the saved file ends at line 1065 | ijmi:1052, 1063-1065
19. CONFIRMED | No section on presubmission enquiries in the saved file; only a sentence on contacting the editorial office about a delay | ijmi:600; search of the file for enquiry, inquiry, presubmission: no hit
20. CONFIRMED | A preprint does not count as prior publication (all three Elsevier guides) | ijmi:432; jbi:367; aiim:347
21. CONFIRMED | Page header: CiteScore 8.8, Impact Factor 5.0, no year printed | ijmi:7-10
22. CONFIRMED | Hybrid; open access charge USD 3,450; price list dated 2 December 2026 | https://legacyfileshare.elsevier.com/els_com_pricing/article-publishing-charge.xlsx (row ISSN 1386-5056)
23. CONFIRMED | Subscription route of a hybrid Elsevier journal costs the author nothing; the waiver policy does not apply to hybrid journals | https://www.elsevier.com/about/policies-and-standards/pricing ; https://www.elsevier.support/publishing/answer/what-is-elseviers-waiver-policy-for-open-access-fees ; https://www.elsevier.com/researcher/author/open-access/choice (raw text of all three)
24. CONFIRMED | The journal's own open access options page: not fetched | https://www.sciencedirect.com/journal/international-journal-of-medical-informatics/publish/open-access-options returned HTTP 403 again
25. CONFIRMED | Five-year impact factor 5.2 | https://shop.elsevier.com/journals/international-journal-of-medical-informatics/1386-5056 (raw text; the page also prints Impact factor 5)
26. CONFIRMED | MEDLINE, currently indexed | NLM Catalog id 9711057
27. CONFIRMED | Subscription route: preprint shareable at any time; accepted manuscript in an institutional repository after the embargo; embargo 12 months | https://www.elsevier.com/about/policies-and-standards/sharing ; embargo list (row ISSN 1386-5056: 12)
28. IMPRECISE | "22 ... received after the text changed (31 March 2026)" (table, 3.1, Vietnamese summary) | Archive copies re-fetched: the copy of 30 March 2026 05:00 UTC lacks the sentence that names large language models, the copy of 31 March 2026 02:59 UTC has it. This dates the journal home page, not the guide page; `ijmi_practice.md` says "30 or 31 March" and states that limit. Earliest receipt among the 22 is 1 April 2026
29. CONFIRMED | 22 records: received 1 April to 25 September 2026, accepted 27 May to 16 December 2026, median 83 days | All 22 DOIs of `ijmi_practice.md` section 4.2 found in PubMed as Int J Med Inform; every received and accepted date matches; median recomputed as 83. The class (offline evaluation) is one AI reading of abstracts and was not redone
30. TRACED ONLY | 117 records, 76 offline evaluations, 3 with deployment or user outcomes; 13, 13, 14, 10 per quarter; 22 of 36; median 98.5 days before the change | Equal to `ijmi_practice.md` sections 1, 4.1, 4.2. Not reproduced: it needs the 711-record set and the classification
31. CONFIRMED | Examples: a prespecified audit of seven models (six small open-weight); a concordance study of six public chatbots with official sources | PubMed PMID 42868645, 43098050 (abstracts)
32. CONFIRMED | DOIs 10.1016/j.ijmedinf.2026.106825, .106764, .106852, .106603, .106456 | all in PubMed, journal and dates as in the report; .106456 received 17 March 2026 (before the change), as the report says
33. CONFIRMED | Editorial DOIs 10.1016/j.ijmedinf.2021.104510 and 10.1016/j.ijmedinf.2023.105150 | Crossref: both exist in this journal; the first is the article the guide links at ijmi:249

### JAMIA (all through the reader tool; raw fetch refused)

34. CONFIRMED-READER | Research and Applications: body 4,000, structured abstract 250, 4 tables, 6 figures; headings Objective, Materials and Methods, Results, Discussion, Conclusion | https://academic.oup.com/jamia/pages/General_Instructions
35. CONFIRMED-READER | Two different rules on what the word count leaves out | same page
36. CONFIRMED-READER | Hybrid; without the open access option the paper appears under subscription access and the author is not charged | same page
37. CONFIRMED-READER | No intake, page or colour charge printed | same page (terms absent)
38. CONFIRMED-READER | Open access charge amount: not fetched | https://academic.oup.com/journals/pages/open_access/charges prints no amount for the journal. Note for the person who re-reads it: the calculator on that page shows a figure of 3625 USD that is not tied to any journal
39. CONFIRMED-READER | No deployment or clinical validation requirement, no exclusion of performance-only studies, no clinician-author rule; authorship follows contribution | General_Instructions (terms absent)
40. CONFIRMED-READER | AI use disclosed in the cover letter and in Methods or Acknowledgements; AI tools are not authors | same page
41. CONFIRMED-READER | Related published material, conference papers included, supplied as appendices for review only | same page
42. CONFIRMED-READER | Tables longer than 2 pages go online only | same page
43. CONFIRMED-READER | Data Availability Statement required; code sharing optional | same page
44. CONFIRMED-READER | No reporting guideline or checklist named; no presubmission enquiry; review model and decision time not on the page | same page
45. CONFIRMED-READER | A preprint does not prevent sending the paper to the journal | same page
46. CONFIRMED-READER | 2025 Impact Factor 7.1, five-year 6.9, CiteScore 11.7; no quartile, no indexing list | https://academic.oup.com/jamia/pages/About
47. CONFIRMED-READER | Second page: Impact Factor 4.6 (2024), rank 10 in Medical Informatics | https://academic.oup.com/jamia/pages/jamia_publishing
48. CONFIRMED | MEDLINE, currently indexed | NLM Catalog id 9430800
49. CONFIRMED | Two examples of 2026 | PubMed PMID 42281378, 42995166 (J Am Med Inform Assoc)

### Journal of Biomedical Informatics

50. CONFIRMED | Novel method compared with the state of the art; healthcare professionals expected; original research needs innovative methods | jbi:91, 97, 116
51. CONFIRMED | Emphasis on method and not on applications or evaluations | jbi:168 (the sentence stands in the paragraph on special issues and refers to the aims and scope)
52. CONFIRMED | Country-specific work only with lessons that hold elsewhere | jbi:99
53. CONFIRMED | Special Communication: lessons from applying existing methods; may report research studies | jbi:140
54. CONFIRMED | Body 6,000; abstract 300 with Objective, Methods, Results, Conclusion; figures plus tables at most 8 | jbi:158-164
55. CONFIRMED | Related Work section; Statement of Significance table; graphical abstract required; data deposit or a statement of reasons (Option C); CHART items for chatbot studies | jbi:162, 947-949, 628, 805-811, 817
56. CONFIRMED | Hybrid; open access charge USD 3,550 | Elsevier price list (row ISSN 1532-0464)
57. CONFIRMED | Header CiteScore 10.8, Impact Factor 5.9; five-year 5.8 | jbi:7-10; https://shop.elsevier.com/journals/journal-of-biomedical-informatics/1532-0464
58. CONFIRMED | MEDLINE, currently indexed | NLM Catalog id 100970413
59. CONFIRMED | Saved file cut at line 1006 inside the reference section; no presubmission section in the saved part | jbi:1000-1006
60. CONFIRMED | Language models and deployment are not named | search of the file: no hit for "language model" or "deploy"

### Artificial Intelligence in Medicine

61. CONFIRMED | Needs high medical impact together with strong novelty of AI method or theory; clinical assessment strongly recommended; applying known techniques is not of interest | aiim:84-91, 131
62. CONFIRMED | Abstract 250; no limit printed for body, tables, figures; saved file complete | aiim:558; search of the file for limits; file ends with the support section
63. CONFIRMED | Ethics confirmation at submission | aiim:166
64. CONFIRMED | Hybrid; open access charge USD 3,440 | Elsevier price list (row ISSN 0933-3657)
65. CONFIRMED | Header CiteScore 15.0, Impact Factor 7.8; five-year 7.9; MEDLINE currently indexed | aiim:7-10; shop page; NLM Catalog id 8915031

### JMIR Medical Informatics

66. CONFIRMED | AI submissions must show utility beyond algorithm performance on static datasets; clinical applicability expected | https://medinform.jmir.org/about-journal/focus-and-scope
67. CONFIRMED | Scope editorial of 4 September 2026 (DOI 10.2196/109008): submissions on stand-alone generative AI applications tend not to advance to review or publication | Crossref record; PubMed Central PMC13544690
68. CONFIRMED | Three examples of 2026, all received before the editorial | PubMed PMID 43003398 (received 18 June 2026), 42970790 (30 June 2026), 42622617 (13 February 2026)
69. CONFIRMED | Fully open access; fee USD 2,750 | https://medinform.jmir.org/about-journal/article-processing-fees ; DOAJ record prints the same
70. CONFIRMED | Full waiver considered only when all authors are in a low-income economy; none for lower-middle or upper-middle income | https://support.jmir.org/hc/en-us/articles/115001312147 (through the help-centre API); the policy links the World Bank page
71. CONFIRMED | World Bank page lists Vietnam under upper-middle-income economies (fiscal year 2027) | https://datahelpdesk.worldbank.org/knowledgebase/articles/906519-world-bank-country-and-lending-groups
72. CONFIRMED | No strict maximum; 10,000 words recommended; the count includes abstract, tables, captions and end statements | https://support.jmir.org/hc/en-us/articles/115002798327
73. CONFIRMED | Abstract 450, structured | https://support.jmir.org/hc/en-us/articles/115004950787 ; article 37982552280987 (API)
74. CONFIRMED | Soft limit 5 tables, 8 figures | https://support.jmir.org/hc/en-us/articles/360021623072 (API)
75. CONFIRMED | All generative AI conversations used for the manuscript handed in as an appendix | https://support.jmir.org/hc/en-us/articles/13387268671771
76. CONFIRMED | MEDLINE, PubMed, PMC, DOAJ, Scopus, SCIE; 2025 Impact Factor 5.0 (five-year 4.5), Q2, rank 17 of 54; CiteScore 7.5, Q1 Health Informatics | https://medinform.jmir.org/about-journal/indexing-and-impact-factor

### JMIR AI

77. CONFIRMED | Scope page has no deployment condition and no exclusion of benchmark studies | https://ai.jmir.org/about-journal/focus-and-scope
78. CONFIRMED | Three examples of 2026, one received 18 September 2026 | PubMed PMID 43222638 (received 18 September 2026), 42896177, 42456175
79. CONFIRMED | Fee USD 1,985 | https://ai.jmir.org/about-journal/article-processing-fees
80. CONFIRMED | Relevant checklists uploaded with the manuscript | https://ai.jmir.org/author-information/instructions-for-authors
81. CONFIRMED | PMC, PubMed, Web of Science (ESCI), Scopus; 2025 Impact Factor 6.1 (five-year 6.0), Q1, rank 13 of 54; CiteScore 5.0; MEDLINE not printed | https://ai.jmir.org/about-journal/indexing-and-impact-factor

### Journal of Medical Internet Research

82. CONFIRMED | Topic list takes evaluations of AI tools in real care settings and excludes standalone benchmarks; authors must explain real-world implications | https://www.jmir.org/about-journal/focus-and-scope
83. CONFIRMED | Three benchmark-style studies in the second half of 2026, all received before October 2026 | PubMed PMID 42772748 (received 13 April), 42809827 (30 March), 43066929 (1 April 2026)
84. CONFIRMED | Fee USD 3,350 | https://www.jmir.org/about-journal/article-processing-fees
85. CONFIRMED | Indexing list; 2025 Impact Factor 8.2, Q1, rank 4 of 54 in Medical Informatics; CiteScore 10.4 | https://www.jmir.org/about-journal/indexing-and-impact-factor

### JAMIA Open (Oxford pages through the reader tool)

86. CONFIRMED-READER | No out-of-scope list, no deployment requirement | https://academic.oup.com/jamiaopen/pages/General_Instructions (the reader saw the page truncated in its last part)
87. NOT SUPPORTED | "the charge is due on acceptance" | Asked twice, the reader found no sentence on that page that states when the charge is due; the page says a licence is signed after acceptance and that an open access licence needs a charge. "Fully open access" is confirmed. Correct wording: fully open access, a charge applies; time of payment not stated on the page read
88. CONFIRMED | Publisher's amount not fetched; DOAJ prints at most USD 3,582 | https://doaj.org/api/search/journals/issn:2574-2531 (record updated 17 September 2026)
89. CONFIRMED-READER | Viet Nam: 25% discount, not a waiver; a small number of discretionary waivers case by case; policy covers fully open access journals | https://academic.oup.com/pages/open-research/open-access/charges-licences-and-self-archiving/apc-waiver-policy
90. CONFIRMED-READER | Research and Applications: body 4,000, abstract 250, 4 tables, 6 figures; lay summary of at most 200 words | General_Instructions
91. CONFIRMED-READER | PMC, Scopus, ESCI; 2025 Impact Factor 4.7 (five-year 3.9); CiteScore 5.8; MEDLINE not printed | https://academic.oup.com/jamiaopen/pages/About
92. CONFIRMED | Two examples of 2026 | PubMed PMID 42840750, 43142108 (JAMIA Open)

### Health Policy and Technology

93. CONFIRMED | Scope text on the shop page does not name AI or language models and has no out-of-scope list | https://shop.elsevier.com/journals/health-policy-and-technology/2211-8837 (raw text)
94. CONFIRMED | Hybrid; open access charge USD 3,000 | Elsevier price list (row ISSN 2211-8837)
95. CONFIRMED | Impact factor 3.4, five-year 3.8 | same shop page

### PLOS Digital Health

96. CONFIRMED | No deployment requirement and no exclusion on the seven journal pages | all seven pages of source 26 fetched and searched
97. CONFIRMED | Fee and assistance page not fetched; DOAJ prints USD 3,165 | https://plos.org/publish/fees/ returned HTTP 403; https://doaj.org/api/search/journals/issn:2767-3170
98. CONFIRMED | No body limit; abstract 300 without headings; Author Summary of 150 to 200 words | https://journals.plos.org/digitalhealth/s/submission-guidelines
99. CONFIRMED | Underlying data public without restriction (the page adds: with rare exception) | same page
100. CONFIRMED | PubMed, PMC, Scopus, Web of Science, DOAJ; MEDLINE still being worked on; no impact factor printed | https://journals.plos.org/digitalhealth/s/journal-information

### BMJ Health & Care Informatics

101. CONFIRMED | Viet Nam is not on the full waiver list; partial discounts up to 50%, case by case | https://s16086.pcdn.co/wp-content/uploads/2026/08/BMJ-Full-Waiver-List.pdf ; https://authors.bmj.com/open-access/fees-discounts/
102. CONFIRMED | DOAJ prints GBP 2,390 | https://doaj.org/api/search/journals/issn:2632-1009
103. CONFIRMED | Publisher-wide: reporting checklist uploaded as a file | https://authors.bmj.com/before-you-submit/reporting-guidelines/
104. CONFIRMED | MEDLINE, currently indexed | NLM Catalog id 101745500

### Springer Nature and SAGE journals

105. CONFIRMED | BMC Medical Informatics and Decision Making: waiver on request, case by case (fully open access journals); DOAJ USD 3,090; MEDLINE currently indexed | Springer Nature Support article 6000227580; DOAJ issn 1472-6947; NLM id 101088682
106. CONFIRMED | npj Digital Medicine: same waiver page; DOAJ USD 4,290; PubMed and PMC, no MEDLINE entry | DOAJ issn 2398-6352; NLM id 101731738
107. IMPRECISE | "the subscription route of a hybrid journal carries no charge" (rows Journal of Medical Systems, Journal of Healthcare Informatics Research; section 3.2 "Cost 0 probable") | Support article 6000211135 says the subscription route means no article processing charge. Article 6000084580 (also in source 28) adds that subscription journals are free of charge in most cases and that colour figures, over-length articles and page charges may cost money at some journals, as shown on each journal page. Correct wording: no article processing charge; other charges depend on the journal page (not fetched)
108. CONFIRMED | Journal of Medical Systems: 101 of 178 articles of 2026 without a Creative Commons licence; MEDLINE currently indexed | Crossref, ISSN 1573-689X (recount: 178 records, 77 with such a licence); NLM id 7806056
109. CONFIRMED | Journal of Healthcare Informatics Research: 9 of 31; PubMed and PMC, no MEDLINE entry | Crossref, ISSN 2509-4971 (31 records, 22 with such a licence); NLM id 101707451
110. CONFIRMED | Health Informatics Journal: waiver page refused; DOAJ USD 2,000; MEDLINE currently indexed | SAGE page HTTP 403 again; DOAJ issn 1460-4582; NLM id 100883604

### Journals left out

111. CONFIRMED | Computers in Biology and Medicine: hybrid, USD 3,080; comparison with state-of-the-art methods asked | price list (row ISSN 0010-4825); shop page (the sentence is in a list of submissions the journal does not consider)
112. CONFIRMED | Intelligence-Based Medicine: fully open access, USD 2,500 | price list (row ISSN 2666-5212)

### Project facts used in statements about journals

113. CONFIRMED | Registered DR12: aim at JMIR Medical Informatics or IJMI, not at JAMIA, when no clinician is available | `prereg/submitted/osf_preregistration.md` line 1165; `docs/02_KE_HOACH_TRIEN_KHAI.md` line 252
114. CONFIRMED | D103 keeps the long version for JMIR Medical Informatics | `docs/DECISIONS.md` line 310
115. CONFIRMED | Manuscript lines cited (14, 23-31, 35, 51, 233-242, 250, 254, 258, 266) and 34 `ext.*` placeholders | `manuscript/jamia/main.md` (grep count 34)
116. CONFIRMED | Raw count of `manuscript/main.md`: 15,896 words | recount
117. WRONG | "nine TODO items" (required change 4, section 4, Vietnamese summary "9 TODO") | `manuscript/jamia/main.md` holds 10 bracketed TODO items, at lines 14, 16, 41, 104, 246, 250, 254, 258, 262, 266 (plus the word in the header comment at line 1). Reproduce: `sed -n '2,$p' manuscript/jamia/main.md | grep -o '\[[^]]*TODO[^]]*\]' | wc -l`
118. not checked | Six bracketed extension sentences; Table 3 caption of 226 words and 35 rows; 150 reserved words | project facts outside this check

### Vietnamese summary against the English part

119. IMPRECISE | "Phải sửa cho IJMI" lists Highlights, the plain statement in the cover letter and the appendix on what must be shown before deployment | The English part marks highlights as encouraged (ijmi:661) and gives the other two as advice of the brief, not as journal rules. The summary also repeats the count of 9 TODO (item 117) and gives 31/3/2026 as an exact date (item 28). Every other sentence of the summary is supported by the English part: scope text, 22 papers, latest 16 December 2026, unknown share returned, the three recommendations, USD 2,750 with no waiver for Viet Nam, cost 0 by the subscription route at all three, the five decisions for the authors
120. CONFIRMED | No person is called a physician | search of the brief for physician, doctor, bác sĩ: no hit; "clinician" appears only in the text of DR12 and in the statement that JAMIA prints no clinician-author rule

## Counts

120 items checked; 112 confirmed (94 directly, 18 through the reader tool only); 1 traced only (item 30); 1 not checked
(item 118); 6 with a problem (1 wrong: item 117; 1 not supported: item 87; 4 imprecise: items 3, 28, 107, 119).

## Corrections proposed for the brief (the brief was not edited)

1. JAMIA Open row: delete "the charge is due on acceptance" or replace it with "time of payment not stated on the page read" (item 87).
2. Replace "nine TODO items" and "9 TODO" by 10 (item 117).
3. Springer rows and section 3.2: write "no article processing charge under the subscription route; colour, length or page charges depend on the journal page, not fetched" (item 107).
4. IJMI row and 3.1: give the sentence of ijmi:117 in full, with its second alternative (item 3).
5. Table, 3.1 and Vietnamese summary: write "30 or 31 March 2026, dated on the journal home page; the guide page itself is not dated" (item 28).
6. Vietnamese summary: mark Highlights as encouraged and the two advice items as advice (item 119).
7. Sources 6, 7, 8: the words "read as summaries" can be replaced by "raw text re-read on 24 December 2026, figures confirmed" for the figures in items 23, 25, 27, 57, 65, 93, 95, 111.

## Still open after this check

- The Oxford pages were read through a reader model in the brief and here. Two independent reads agree, but no raw text was obtained (HTTP 403). The person's check asked for in section 5 row 3 of the brief is still needed for the zero-cost route at JAMIA.
- The zero-cost route at IJMI, JBI and AIIM is confirmed on three publisher-wide Elsevier pages and by the price list (hybrid). The journal's own open access options page is still not fetched.
- The classification behind the counts of item 30 was made by one AI reader from abstracts and has not been repeated.
