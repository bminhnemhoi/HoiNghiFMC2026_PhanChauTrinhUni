# IJMI guide for authors: what the page states (read 24 December 2026)

Source: <https://www.sciencedirect.com/journal/international-journal-of-medical-informatics/publish/guide-for-authors>,
opened on 24 December 2026 in the first author's browser. Read by the AI assistant (Claude Code), not by a person;
Hiếu's own signed note (`review/hieu/journal_fees.md`) is still awaited. Everything below is a paraphrase of the page as
shown on that date; the page can change. Nothing here is a quotation except the two section titles in quotation marks.

## 1. Limits (table "word count and other requirements"; the page says that not complying leads to rejection)

| Article type | Abstract | Full text | Figures | Tables | Summary table |
|---|---|---|---|---|---|
| Original research article | 300 | 3000 | 4 | 5 | 2-4 bullet points |
| Implementation report with robust analyses | 300 | 3000 | 3 | 3 | 2-4 bullet points |
| Review or qualitative study | 300 | 4000 | 3 | 4 | 2-4 bullet points |
| Short communication | 150 | 1500 | 1 | 1 | 2 bullet points |

- The full-text count leaves out figures, tables and appendices (column heading of the table).
- The summary table has a column of its own, apart from "Tables". The page does not say in words whether it counts
  toward the five tables; it gives no column titles for it (the titles "what was already known" and "what this study
  added" reported in issue #27 are not on the page as read; source of those titles: not confirmed).
- These numbers agree with `configs/venue_jamia.yaml` (D110).

## 2. Points that were open in D110

| Point | What the page states |
|---|---|
| Name of the article type | "Original research article" (the config had "Research paper") |
| Abstract headings | A structured abstract of at most 300 words "with appropriate headings"; no fixed list of headings is given |
| Keywords | 1 to 7 |
| Reference style | Numbers in square brackets in order of first citation; journal names abbreviated (LTWA); examples in the numbered Elsevier style; the journal applies its style at proof stage |
| Sections | Numbered sections (1, 1.1, 1.1.1); the abstract is not numbered |
| Appendices | Named A, B, ...; tables and figures inside them numbered Table A.1, Fig. A.1 |
| Summary table and the word count | Not stated in words (see section 1) |
| Peer review | Single anonymized |

## 3. Items the short version does not yet have

1. **Machine Learning checklist of IJMI**: for studies on artificial intelligence, machine learning or natural language
   processing the page requires the journal's own checklist as supplementary material at submission, and relevant
   information in an appendix; a manuscript that does not conform may be returned without review. The checklist form
   itself was not opened on 24 December (not on the page; to be fetched from the submission site or the linked
   editorials, PII S1386505621001362 and S1386505623001685).
2. **Reporting standards**: the page names TRIPOD+AI, DECIDE-AI, SPIRIT-AI, PROBAST-AI and CONSORT-AI. TRIPOD-LLM (used
   by this study) is not named on the page.
3. **Highlights** (encouraged): 3 to 5 bullet points, each at most 85 characters with spaces, as a separate editable
   file with "highlights" in the file name.
4. **Declaration of generative AI use**: required at submission when such tools were used; a separate section placed
   before the references, titled "Declaration of generative AI and AI-assisted technologies in the manuscript
   preparation process", with the tool, the purpose and a statement that the authors reviewed the content and take
   responsibility.
5. **CRediT** author statement (required); acknowledgments directly before the references.
6. **Supplementary material**: every supplementary file is cited in the text and submitted with the manuscript.

## 4. Scope: a risk for this manuscript

The aims and scope on the same page, as read on 24 December 2026:

- The journal states that it gives priority to implementation, deployment in real-world settings and measurable
  clinical or population impact over algorithmic novelty.
- In the list of what is in scope, the entry on decision support and AI says that studies focusing solely on AI,
  machine learning, deep learning or large language models are considered only when integrated into clinical systems,
  with robust external validation and an evaluation of clinical outcomes.
- The list of what is out of scope includes: studies whose primary outcome is technical model performance without
  prospective clinical deployment, validated patient or provider outcomes, or a documented "Clinical Translation
  Roadmap"; methodological studies or evaluations of algorithm performance without clinical implementation or an
  assessment of patient impact; single-site studies without a transferability analysis, unless carried out in an
  under-represented setting whose context is the main contribution.
- In scope are also: safety and policy (patient safety, legal and regulatory frameworks, ICT governance), and the
  priority area "AI implementation and governance".

Reading by the AI assistant (an opinion, not a fact): this study evaluates language models that are not deployed in a
clinical system and reports no patient or provider outcome. Under the scope as written, a return without review is a
real possibility. Arguments on the other side: the setting is under-represented (Vietnamese guidance, Vietnamese
language), the object is the governance and safety question "whose standard of care", and a clinical translation
roadmap can be documented. Whether to keep IJMI as the target is a decision for the authors (see the venue comparison
that follows this note).
