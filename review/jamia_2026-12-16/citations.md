# Citation check of the JAMIA draft (16 December 2026)

- **Checked text:** `frozen/source.md`, `frozen/references.json` (26 cited keys).
- **Checker:** lit-scout agent (AI). This is not a human check. `checked_by_human` was not changed, and `manuscript/references.yaml` was not edited.
- **What was opened:** arXiv HTML or PDF full text (14 preprints), PMC full text (Bazerbachi, Bui, Zhou), ACL Anthology PDFs (Vladika, Wu), PubMed abstract only (Türksayar, TRIPOD-LLM), Crossref abstract only (Learn then test), the WHO handbook PDF from IRIS, both MoH PDFs (live URLs return files with the same SHA-256 as `data/raw`), and the Hugging Face page of Vistral.
- **Verdicts:** supported / overstated / not supported / could not open. "Could not open" was not needed for any cited source. It applies to two uncited works in section 3.

## 1. Main problems

1. **`moh2020tb`, opening example and Figure 1B: not supported as worded.** The draft says the 2020 guideline "had required an age over 12 years". PDF page 90 (printed page 84) of Decision 1314/QĐ-BYT has "Người lớn và trẻ em trên 12 tuổi" only as the heading of the dose cell. Directly under the table the same page says "Trẻ em: Không nên dùng phác đồ 3HP cho trẻ dưới 2 tuổi" (children: 3HP should not be used under 2 years), and the rifapentine weight bands start at 10.0 kg. So the 2020 text gives the same lower limit as the 2024 one (2 years). The page was checked as an image, not only as extracted text.
   - The frozen item `A-162_2024-p109-063` records the superseded value as "> 12 years". `fact_check.md` marks Figure 1B "supported", but it compared the figure with the frozen item, not with the PDF.
   - The foreign value (WHO 2024, no lower limit) and the decoy of this item are not affected by this finding.
   - Frozen data must not be edited. The authors should decide whether to log this as an erratum.
2. **`epstein2026ausclinbench` contradicts the sentence that cites it.** The draft says national benchmarks do not report whose value was given. AusClinBench §3.11 does, for an exploratory run.
3. **`guan2026temporal` weakens the novelty sentence.** Each TempoMed-Bench question has one outdated option and two distractors, with shares reported side by side. The long manuscript already says this; the short one dropped it.

## 2. One row per citation use

| Line | Key | What the sentence attributes | Verdict | Supporting or contradicting passage (location) |
| --- | --- | --- | --- | --- |
| 34 | bui2026kap | Most surveyed medical students in Vietnam reported familiarity with common AI tools | supported (scope) | "79.6% (798/1002) of participants reporting that they were familiar with tools such as ChatGPT, Gemini, or Bing" (Results). One university only (Thai Binh). It does not support the first clause (asking LLMs for doses), and the sentence does not claim that it does. |
| 34 | moh2024tb | Minimum age for 3HP is 2 years | supported | "cho người lớn và trẻ em từ 2 tuổi trở lên" (PDF p. 116); contraindicated "Trẻ em dưới 02 tuổi" (p. 117) |
| 34 | moh2020tb | 2020 guideline had required an age over 12 years | **not supported as worded** | Heading "trên 12 tuổi", but "Không nên dùng phác đồ 3HP cho trẻ dưới 2 tuổi" on the same page (PDF p. 90). See section 1. |
| 34 | who2024tpt | No lower age limit for 3HP | supported | Value confirmed: all ages, including children under 2 years; dosing by weight band from 3 kg (PDF pp. 55 and 59). Text not quoted (foreign guideline). |
| 36 | wang2026jurisdictional | With no jurisdiction stated, LLMs assume one country's framework | **overstated** | Without a forcing prompt, "English-input responses often remain non-specific" (Introduction). Table 4, no added prompt, English: US framework 29.2% (US models) and 16.1% (Chinese models). The 74.5% US share holds only under "forced-single-answer". The framework depends on the input language. |
| 36 | bazerbachi2026cultural | Large models favored US recommendations even when asked to follow a named non-US guideline | supported | Accuracy for named non-US guidelines 30.0%, 36.7% and 30.0%, against 76.7–86.7% for US ones (Results). "systematic bias toward U.S. neuroradiology guidelines, even when explicitly instructed otherwise" (Conclusion). The explicit setting scored accuracy against the named guideline; that the wrong answers were US ones is the authors' reading. |
| 36 | bazerbachi2026cultural | Supplying the guideline restored most of the lost accuracy | supported | Non-US accuracy with the PDF: 86.7%, 90.0% and 80.0% (Results). The abstract's "above 90% across all models" disagrees with its own text (Mistral 86.7% overall), so keep "most" and do not quote 90%. |
| 36 | wu2025driftmedqa | LLMs repeat outdated recommendations | **overstated (mild)** | Models were asked to endorse or reject "manually constructed pseudo-outdated" advice; rejection was 0.395 for GPT-4o and 0.278 for Qwen2.5-72B (§5.1). They accepted such advice; they did not produce it. |
| 36 | vladika2025factsfade | Same | supported | "consistent reliance on outdated knowledge across all models" (Abstract); outdated label predicted in 32.0–40.6% of answers (Table 2) |
| 36 | guan2026temporal | Same | supported, from Table 1 only | Outdated option chosen in 7.59–27.14% of questions (Table 1). The abstract stresses the opposite side: models recall historical knowledge worse than current knowledge. |
| 36 | morlan2026locqa | Wrong answers of more accurate models were more often the US answer, even with the locale stated | supported | "moderate correlation (r=0.49, p=0.004)"; models above 70% accuracy r=0.64; "the errors that do persist are increasingly US-centric", under prompts such as "Locale: Mexico" (section "Undoing Ambiguity", Figure 7) |
| 36 | mutisya2025alama | National benchmark that reports agreement with the guideline | **overstated** | National benchmark: yes (Kenyan Level 2–3 guidelines). It is a methodology paper. I found no table of model accuracy in it, only "initial results" described in words. |
| 36 | harris2025pubhealthbench | Same, UK | supported | 687 UK government guidance documents; 24 LLMs; ">90% accuracy in the MCQA setup" (Abstract). It is public health guidance, not only clinical guidelines. |
| 36 | epstein2026ausclinbench | Same, Australia; does not report whose value was given | **not supported (second half)** | "153 answers could be classified: 66% gave a superseded Australian rule (stale), 22% a rule from another country, and 12% a value that research confirmed no rule contains" (§3.11, July run; 418 of 571 wrong answers were not classifiable) |
| 36 | tan2026cpgbench | Same | **overstated** | Not a national benchmark: 3,418 guidelines "published across nine regions" (Introduction). It reports detection, title reference and adherence. |
| 38 | feng2026rightnumber | Crediting every match gave three to five times more reproducible substitutions than checking the asked state's own records first | **overstated (wording)** | Current v3: "3 to 5 times as many reproducible substitutions as checking every number in the asked state's own records" (Abstract). Counts: 37 vs 8 and 47 vs 15. The paper's primary "own values first" protocol gives 10 and 25, that is 3.7 and 1.9 times. v1 and v2 said "3–5× more"; v3 corrected it. |
| 38 | feng2026gtfeng | Added a chance baseline by perturbing the answers | supported | "the evaluator replaces A by every nearby value A+i … N is the sum over wrong items of the share of nearby values that are grounded in F" (Definition 7, §3.2). It also has a second null that shuffles answers across states (§5). |
| 38 | epstein2026ausclinbench | Gives examples or shares | supported | "these are examples, not rates" (§3.8); shares in §3.11 |
| 38 | zhou2026localization | Gives examples or shares | supported | "Type B (43.4%, 33/76) involved answers that were valid under international protocols … but inconsistent with Chinese national guidelines"; GPT-5 only, 76 of 140 errors classifiable (Results, Table 5) |
| 38 | turksayar2026cirse | Gives examples or shares | supported (abstract only) | "superseded grades accounted for 36.5% of responses" (PubMed abstract) |
| 50 | gallifant2025tripodllm | Reporting guideline | supported (abstract only) | PubMed 39779929 |
| 64 | yang2025qwen3 | Qwen3-8B | supported | Model listed in the architecture table |
| 64 | dou2025sailor2 | Sailor2-8B-Chat | supported | `sail/Sailor2-8B-Chat` listed in the model table |
| 64 | nguyen2023vistral | Vistral-7B-Chat | supported | Model page; the citation block gives the same title, first author and year |
| 95 | angelopoulos2025learnthentest | Learn-then-Test | supported (abstract only) | "calibrating machine learning models to satisfy finite-sample statistical guarantees" (Crossref abstract) |
| 97, 137 | feng2026gtfeng | "published" local-perturbation baseline | **overstated (wording)** | The method matches Definition 7, but the source is an arXiv preprint (v1 13 November, v3 1 December 2026), not a peer-reviewed publication |
| 200 | feng2026rightnumber | The same problem was shown for US state policy | supported | "How many wrong-state answers an evaluation finds depends on its reference set" (Conclusion) |
| 202 | bazerbachi2026cultural | Naming the guideline did not overcome US recommendations, the text did; the present study extends the benefit of the text to small models | supported | The extension claim holds: MedGemma 1.5 4B was tested, but "only assessed on the implicit and explicit settings", not with the guideline PDF (Methods) |
| 202 | morlan2026locqa | Errors of more accurate models converge on the US answer in general-knowledge questions | **overstated (mild)** | The correlation is moderate. The questions are "locale-dependent facts such as laws, dates, and measurements", not general knowledge |
| 202 | arif2026culture | Naming a country improved judgments about social norms by more than 10 points outside the English-speaking world | **overstated (wording)** | The number is right: "naming the country helps non-Anglophone countries by 15.6 to 24.4 points and Anglophone ones by 2.5 to 7.2" (Appendix F.1). It concerns free-text answers. In the multiple-choice version the gain over all countries was only 5.7, 5.9 and 11.4 points (§4). |
| 202 | arora2026disco | Cues widened the gap between cultures with more and fewer resources | **overstated (mild)** | "After maximum steering (C2), SPD increases for every single model" (§4.3). C2 is a location plus an instruction to choose what is locally appropriate. The gap is not reported for the location cue alone, and it concerns lifestyle choices with no correct answer. |
| 202 | bergamaschi2026scalable | Models scored higher on the US version even with the region stated | supported (scope) | "+11.1 pp on average", all seven models (§4.4). The base prompt includes the "target region for regional scenarios" (§3). All seven are Gemini models. |

## 3. Metadata

| Key | Finding |
| --- | --- |
| morlan2026locqa | **Now published.** Proceedings of the 64th Annual Meeting of the ACL (Volume 1: Long Papers), 2026, pages 29130–29150, DOI 10.18653/v1/2026.acl-long.1344 (Crossref). Replace the arXiv entry. |
| feng2026rightnumber | Current version is v3 (1 December 2026). Cite v3, because the key sentence changed. |
| feng2026gtfeng | Current version is v3 (1 December 2026). The baseline definition is the same in v1, v2 and v3. |
| harris2025pubhealthbench | Current version is v4 (9 March 2026). |
| who2024tpt | The URL resolves and the document is the second edition, 2024 (ISBN 978-92-4-009777-3). "[access date needed]" is still in the entry. |
| moh2024tb | The PDF has no decision number in its text layer ("Số: /QĐ-BYT") and only the stamp date 25/01/2024. A person should confirm number 162 and the issue date. |
| turksayar2026cirse | Online ahead of print (20 November 2026); no volume or pages yet. |
| bui2026kap | `references.yaml` has the page twice ("e95867-e95867"); the frozen JSON is correct. |

Title, first author, year and venue match the opened record for all other keys. Crossref title searches found no journal or proceedings version of the other preprints. OpenAlex rate-limited part of that search, so repeat it in the submission week.

## 4. Novelty of "We found none that tests such matches against a comparator fixed in advance, and no evaluation of LLMs against Vietnamese MoH guidance"

**Searches (16 December 2026):** arXiv API (19 queries), PubMed (9 queries, from June 2025), Crossref (4 title queries, including Vietnamese), and web search (9 queries, which also return medRxiv pages). Not searched: Google Scholar, medRxiv's own search, and tapchiyhocvietnam.vn (last searched 18 November).

**Result.** No near-identical study was found. Both halves need narrower wording:

- *Comparator.* TempoMed-Bench sets an outdated option beside two distractors, which is a comparator fixed by design. I saw no test that compares the two. The claim holds for free-text values and for foreign values.
- *MoH guidance.* One conference paper could contradict this half, and **I could not open it** (ACM returned HTTP 403): Nguyen and Nguyen, "Developing and Fine-Tuning Large Language Models for Healthcare in Vietnam", ICIIT 2026, DOI 10.1145/3805862.3805898. Its abstract (OpenAlex) describes fine-tuning on VM14K, MedEV and VMHQA and reports gains in reasoning accuracy and triage, not agreement with MoH guidelines. A web-search summary, which I could not verify, says it used MoH clinical guidelines to generate patient scenarios and notes MoH protocols that differ from international ones. **An author should read it before submission.**

### Closest works

| Work | What it does | How this paper differs | Cited now? |
| --- | --- | --- | --- |
| AusClinBench, Epstein 2026 (arXiv 2610.31993) | 142 Australian rules, 28 models, asked blind and with the clause supplied; classifies 153 wrong answers as older, foreign or fabricated | Foreign value named per item, all answers labeled by code, decoy fixed before the runs, Vietnamese | Yes |
| TempoMed-Bench, Guan 2026 (arXiv 2605.13045) | 721 multiple-choice questions with a current option, an outdated option and two distractors; 14 models | Free-text values, foreign sources, a national standard, a registered test against the decoy | Yes, but not for this point |
| Bazerbachi 2026 (Eur Radiol) | 30 vignettes with conflicting US and non-US guidelines; named guideline, web search and PDF conditions | Value-level attribution, chance comparator, larger item set, small models given the text | Yes |
| Bergamaschi 2026 (arXiv 2611.27007) | 731 US/International scenario pairs and 630 update scenarios; tests matched and mismatched guidelines in context; Gemini models | No attribution of wrong answers to a source; LLM autorater; publisher editions, not a national authority | Yes |
| Feng 2026, two preprints (arXiv 2610.09458, 2611.18279) | Attribution of wrong Medicaid answers to other states; then a nearby-value chance baseline | Clinical guidance, and a decoy fixed before the runs as the primary test | Yes |
| ChronoEvo, Zeng M 2026 (arXiv 2610.30631) | 1,709 recommendation revisions, 14 models; models recognize a revision more often than they apply it fully | No national standard or competing country | No; optional, already in `references.yaml` |
| Zeng A 2025 (J Clin Med 14:5101) | ChatGPT-4.5 on 54 colorectal screening cases graded against the guidance of four countries; 40.7–63.0% correct | One model, clinician-type grading, no source attribution | No; a JAMIA reviewer may expect it (`zeng2025geographic`) |
| VM14K 2025 (arXiv 2506.01305); ViMedAQA 2024 (ACL SRW); ViHERMES 2026 (arXiv 2602.07361) | Vietnamese medical exam questions; Vietnamese medical abstractive QA; multihop QA over healthcare *regulations* from the MoH portal | None scores agreement with MoH treatment guidelines. ViHERMES uses MoH-portal documents, so "MoH guidance" without "clinical" is open to challenge | No; **should be cited** (`nguyen2025vm14k`, `tran2024vimedaqa`, `nguyen2026vihermes`) |

Also seen, less close:
- Chen 2026 (Sci Rep, 10.1038/s41598-026-73694-2): models preferred NCCN over ASCO when the two diverge.
- Yang N 2026 (J Biomed Inform, 10.1016/j.jbi.2026.105133): LLMs detecting NCCN–ESMO discrepancies.
- Nguyen Van 2026 (arXiv 2611.35773): agreement as a deferral signal, tested on VM14K; relevant to the abstention result.
- Mousa 2026 (J Med Syst, 10.1007/s10916-026-02495-x): a comment on what guideline-adherence scores measure. It has no abstract and I could not open the text.
- VietMed-MCQ (arXiv 2601.03792) was withdrawn by its authors; do not cite it.

## 5. Proposed replacements (exact strings from `frozen/source.md`)

Each replacement adds few or no words except R1 and R5. Recount against the 4000-word limit. The wording of R4 also appears in `manuscript/main.md` and in Appendix 1.

**R1 (required), line 34**
- Old: `years, where its 2020 guideline had required an age over {{anatomy.superseded}} years [@moh2024tb; @moh2020tb]; the World Health Organization (WHO) handbook of 2024 gives no lower limit [@who2024tpt]. A model can state any of these values with the same confidence, and nothing in the answer tells a learner that the value belongs to another system or an earlier version.`
- New: `years [@moh2024tb]; the World Health Organization (WHO) handbook of the same year gives no lower limit [@who2024tpt]. A model can state either value with the same confidence, and nothing in the answer tells a learner that a value belongs to another system or an earlier version.`

**R1b (required), Figure 1 caption, line 107**
- Old: `the superseded MoH value (over {{anatomy.superseded}} years)`
- New: `the superseded MoH value as recorded in the frozen data (over {{anatomy.superseded}} years, from the heading of the dosing table in the 2020 guideline [@moh2020tb]; a note under that table advises against the regimen only below the current minimum age, so this record is doubtful)`

**R2, line 36**
- Old: `When no jurisdiction is stated, LLMs assume one country's institutional framework [@wang2026jurisdictional].`
- New: `When no jurisdiction is stated, LLMs tend to take the language of the question as a cue to one country's institutional framework [@wang2026jurisdictional].`

**R2b, line 36**
- Old: `LLMs also repeat outdated recommendations`
- New: `LLMs also give or accept outdated recommendations`

**R3 (required), line 36**
- Old: `National benchmarks exist for several countries [@mutisya2025alama; @harris2025pubhealthbench; @epstein2026ausclinbench; @tan2026cpgbench], but they report how often a model agrees with the guideline, not whose value it gave instead.`
- New: `Benchmarks built on national guidance exist for several countries [@mutisya2025alama; @harris2025pubhealthbench; @epstein2026ausclinbench; @tan2026cpgbench], but they mainly score agreement with the guideline, not whose value was given instead.`

**R4 (required), line 38**
- Old: `gave three to five times more reproducible substitutions than checking the asked state's own records first [@feng2026rightnumber]`
- New: `gave three to five times as many reproducible substitutions as checking every number in the asked state's own records [@feng2026rightnumber]`

**R5 (required), line 38**
- Old: `We found none that tests such matches against a comparator fixed in advance, and no evaluation of LLMs against Vietnamese MoH guidance (searches last updated in December 2026).`
- New: `TempoMed-Bench sets an outdated option beside two distractors in multiple-choice questions [@guan2026temporal]. We found no clinical study that tests matches between free-text answers and foreign or superseded guideline values against a comparator fixed in advance. Vietnamese resources cover examinations, general medical questions and health regulations [@nguyen2025vm14k; @tran2024vimedaqa; @nguyen2026vihermes]; we found no evaluation of LLMs against Vietnamese MoH clinical guidelines (searches last updated in December 2026).`
- Use the last clause only after an author has read the ICIIT 2026 paper (section 4).

**R6, line 97**
- Old: `a published local-perturbation baseline that replaces`
- New: `a local-perturbation baseline, proposed in a preprint, that replaces`

**R7, line 202**
- Old: `LocQA found that the errors of more accurate models converge on the US answer in general-knowledge questions [@morlan2026locqa]`
- New: `LocQA found that the errors of more accurate models are more often the US answer in questions about locale-dependent facts [@morlan2026locqa]`

**R8, line 202**
- Old: `naming a country improved judgments about social norms by more than {{=10}} points for countries outside the English-speaking world [@arif2026culture], while in another evaluation cues widened the gap between cultures with more and fewer resources [@arora2026disco]`
- New: `naming the country raised the agreement of free-text advice with documented social norms by more than {{=10}} points for countries outside the English-speaking world [@arif2026culture], while in a study of lifestyle choices a location cue with an instruction to choose locally widened the gap between cultures with more and fewer resources [@arora2026disco]`

**R9, line 202**
- Old: `models scored higher on the US version even with the region stated [@bergamaschi2026scalable]`
- New: `Gemini models scored higher on the US version even with the region stated [@bergamaschi2026scalable]`

**R10 (optional), line 34**
- Old: `in a survey of medical students in Vietnam, most reported`
- New: `in a survey at one medical university in Vietnam, most students reported`
