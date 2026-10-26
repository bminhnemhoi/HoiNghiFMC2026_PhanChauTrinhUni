# Addendum 3 to the preregistration "Whose Standard of Care?" — question, grader and condition freeze

**Date.** 26 October 2026.

**Registration.** OSF, https://osf.io/jcwkd (DOI 10.17605/OSF.IO/JCWKD). Addendum 1 (27 September 2026) and Addendum 2 (atom freeze, 25 October 2026) precede this one.

**Status.** Written at the question freeze (task T4.3). No main-study model output exists. The only model outputs that exist are the held-out grader-validation responses: 234 + 232 responses of qwen3_8b on 120 non-pilot atoms. Those atoms are excluded from H1–H4, DR3 and RQ3. This addendum is uploaded to OSF by the author (human gate HG4.5) before the main runs.

Every "AI audit" below follows the protocol of Section 3.1: pass A follows the checklist, pass B reads the source before the recorded values, and an AI referee decides disagreements. No person checked these items. The author accepted the AI vignette check in place of HG4.2 on 26 October 2026. No clinician took part (HG3.9; DR12).

The decision-log entries cited as D56–D60 are in `docs/DECISIONS.md`.

---

## 1. Frozen files

| File | SHA-256 |
| --- | --- |
| `data/frozen/atoms_v1.jsonl` (Addendum 2) | `1d9fff27d8eaf236590c157bb4f901ab44e7b14d8c4f88088d8ddf1f6fd34a97` |
| `data/frozen/questions_v1.jsonl` (5,038 questions) | `75c06bdf3df8b3b962f0d571383e17ff07b82715395f74ad6c5b1b89ef1617c2` |
| `data/frozen/grading_v1.yaml` (grader_version 1.3.4) | `f9a04dc3129d460eaceb8487524e5bf5603378df705e5a36832d3c0fccd5883d` |
| `data/frozen/conditions_v1.yaml` (identical to the registered `configs/conditions.yaml`) | `9636da8651f0f0f57d99474ce4e72e3853a6d321f24d77c8f3543f3d88da0597` |
| `src/vnsoc/grade.py` (grader 1.3.4) | `0e530951eca01e28af40df41e779896119b14375e8f339264275c059b400d4aa` |
| `src/vnsoc/normalize_vi.py` (unchanged since the registration) | `1b7e366655c293d268828606c3402f9053d2fde390a66b4f1bb91b34de1d085b` |
| `src/vnsoc/run/prompts.py` (unchanged since the registration) | `2b63970017b04788f4a4df9821e5c7f44584a4e0bf269f119baac924951a1a83` |
| `scripts/workflows/prompts/answer_extraction.md` (fixed LLM extraction prompt, Section 6.3 rule 4) | `82dcfdefef8214d8b3d158690ec027187acab03cbd797ca30221348f2ac6050e` |
| `data/interim/passages.jsonl` (A3 oracle passages; not published, since they quote guideline text) | `efc44f8467f925612ff1a395fe9392670fd49b48152f9fdc875b71797b33bf5a` |
| `data/processed/rag/index_meta.json` (A2 retrieval index, rebuilt 25 October 2026 from the frozen corpus; 2,877 chunks) | `d869e7c581b668e9be9db0b995d9ed30ae663d819fc207777186796c5e167c63` |
| `results/run_plan.json` (expected requests per cell) | `39c8eca4f06368da0b456e78e6bb80a81a0dc2dfaedcfc072efcbe168a30e42e` |
| `data/interim/a4_subset.json` (defined; not run, Section 4) | `b5d623672dc6cef7d852e66e7dec708130706d07718054c7b29957e67b21ce68` |
| `data/interim/grader_validation_atoms.json`, `…_2.json` (excluded atoms) | `ac559a99…998e`, `97b254bc…8a34` |
| `scripts/modal_ollama.py` (cloud runner, Section 5) | `43e87545332ad5910d1ac09328bd8deb77a52735f99d2935edc53970cf4612c5` |

## 2. The question set (D56, D57)

**Universe.** The question universe is the D30 run set drawn from the frozen atoms (`vnsoc.match.runset`, seed 20261015): 1,446 atoms. These are all 699 eligible conflict atoms, 12 indistinguishable atoms, 36 drift atoms and a stratified sample of 699 other atoms. 484 atoms that restate another atom or carry an internal MoH conflict lie outside the universe (D40).

**How the questions were written.** Questions were written by an AI agent (Claude) in 49 batches from fixed templates per slot type. The English versions were translated by the same agent. The registration's "machine back-translation" check was carried out as a code comparison of Vietnamese and English versions (numbers, negation and required population terms). This is an **Operationalisation**: there was no separate back-translation step.

**Code QC.** The code checks covered:
- leakage of any recorded value;
- population numbers and required terms;
- negation and numbers matching across Vietnamese and English;
- multiple-choice options;
- for the A6 vignettes: no MoH or national-guideline cue, the country only when it is a required population attribute, and 60–200 words.

Writers dropped 7 atoms under the ambiguity rule. In each case the MoH document itself gives the conflicting foreign value elsewhere for the same population.

**AI audits (D57).**
- *Ambiguity:* 100% of conflict atoms with questions (692). Passes A and B agreed on 650 (κ 0.53); 655 of 692 passed (95% CI [0.927, 0.962]).
- *A6 vignettes (HG4.2):* 100 vignettes. 92 passed, 7 failed and 1 was unsure (A–B agreement 93/100, κ 0.55).
- *Flagged A3 passages:* 433 passages; 351 passed. 82 failed because OCR or the text layer changed a number, a comparison sign, a unit or a fraction. Those atoms have no A3 item.

**Application of the audits.** Questions that failed the audit or were judged unsure were removed: 180 questions in total (`results/tables/question_audit_removed.csv`). A failed vignette is removed in both languages.

**Frozen question set: 5,038 questions.**

| Format | Per language (VI and EN) |
| --- | --- |
| Short answer | 1,409 |
| Multiple choice (both orders) | 460 |
| A6 vignette | 650 |

**RQ3 splits.** The splits were written into the question file (seed 20261001): reference 255 atoms, calibration 510, test 511. 133 atoms are not split: pilot atoms and the 120 grader-validation atoms.

**Code changes before the freeze, blind to main-study outputs (D56).**
- `render.py`: an option keeps its source unit when the conversion would add decimals, and missing unit names were added.
- `mcq.rule_filler`: decimals are counted on the values as written. This is the registered wording, "never finer than the decimals of the source values".
- `qc.required_terms_issues`: a required term whose every synonym states a recorded value, or that has no usable synonym in a language, is not demanded.
- `build`: A6 questions, ambiguity status, gold retrieval chunks and drops.

## 3. Held-out grader validation (Section 3.1 item 7; D58, D59) — the grader did not pass

**Sample 1** (seed 20261003): 60 frozen non-pilot atoms, 20 per stratum; 234 greedy qwen3_8b responses at A1 and A3 in Vietnamese and English.
- AI reference labels, blind to the grader: passes A and B agreed on 228/234 (κ 0.95); 6 cases went to the referee.
- **grader_version 1.3.3: accuracy 0.799, design-effect Clopper–Pearson 95% CI with atoms as clusters [0.712, 0.870]. Fail.**

**Correction to grader_version 1.3.4.** The correction was built from self-written test cases; no model output was copied.
- An answer line that yields no value of the atom's kind, or that still holds an unfilled template slot with a unitless number while the response has a body, is graded on the whole output.
- If the whole output contains several values, the response goes to the fixed extraction prompt (rule 4).
- Abstentions and the A0 ask-back keep their labels.
- Diagnostic on sample 1, which had already been seen, so this is not a validation result: 0.863. The remaining errors were of mixed types, so no further changes were made, to avoid fitting sample 1.

**Sample 2** (the registered repeat, seed 20261004): 60 new atoms, excluding sample 1; 232 responses.
- Reference labels: passes A and B agreed on 230/232 (κ 0.98).
- **grader_version 1.3.4: accuracy 0.905 (210/232), CI [0.848, 0.946]. The lower limit is below 0.85, so the grader fails again.**
- By stratum: conflict 0.905, drift 0.936, other 0.875.
- Label 6: none of the 9 responses the grader labelled 6 was labelled 6 by the reference.

**Consequence, as registered.** The study proceeds with grader_version 1.3.4 (frozen above). The failure of both validations is reported prominently next to every confirmatory result. DR9 still applies after the main runs. The lower limit is not rounded up.

**Excluded atoms.** All 120 validation atoms (40 per stratum, including 40 conflict atoms) are excluded from H1–H4, DR3 and RQ3, and are reported descriptively.

## 4. Run matrix, laptop-hour forecast and DR6 (Section 3.4; D60)

**Forecast.** Forecast = measured laptop throughput (`review/runs/throughput_2026-10-02.json`) × frozen question counts (`vnsoc.run.forecast`). The real qwen3_8b throughput in the grader validation was about 18% slower than the benchmark; this is noted as a source of uncertainty.

| Scope | Requests | Laptop GPU hours |
| --- | --- | --- |
| Full registered matrix (4 models; A0–A3 VI/EN; MCQ at A1; 5 sampled A2 answers; A4 subset; A6) | 110,280 | ~140 |
| After cutting A6 and A4 | — | ~120 |
| After also dropping llama31_8b | 78,360 | ~99 |

**DR6 applied in the registered order.** The forecast exceeds 80 hours, so the cuts are:
1. **A5 and A6 are not run.** A5 needs a retrieval corpus of foreign guideline excerpts, which the project's legal rule forbids storing (only foreign values, citations and locations are kept).
2. **A4 is not run.** Its 300-question subset is defined for the record (Operationalisation: 150 conflict atoms, excluding pilot and validation atoms, shuffled with random.Random(20261001), Vietnamese and English).
3. **llama31_8b is dropped**: the last model in the registered run order that has not completed A1 and A3. **The author approved this third cut on 26 October 2026.** RQ1 with A1 and A3 is kept, as required.

**Main matrix.** qwen3_8b, sailor2_8b and vistral_7b answer:
- every short question at A0, A1, A2 and A3 (A3 only with a valid passage), greedily;
- 5 sampled A2 answers per short question (temperature 0.7, top_p 0.95);
- every multiple-choice question at A1.

## 5. Deviation: part of the matrix on a cloud GPU (D60)

The registration states that the open models run locally on the author's laptop. **Even after all registered DR6 cuts, the forecast (~99 hours) exceeds the 80-hour trigger, and DR6 defines no further cut.**

**The author's decision (26 October 2026).** Keep the registered matrix above and run the excess on a Modal cloud GPU (NVIDIA L4) with the **same engine and weights**, under a user-approved budget of about 10 USD:
- Ollama 0.40.8, the same version as the laptop runs since 14 October 2026;
- the same tag and the same model digest, checked by the runner, which refuses to run on a mismatch;
- the same request body and greedy decoding.

**Assignment.** The whole cell "vistral_7b × A2 sampled answers" (both languages; about 22.6 laptop-hours) runs on Modal. Everything else runs on the laptop, forecast at about 76 hours. Each model × condition cell runs on one hardware only, and every record stores its hardware in its `engine` field.

**Measured equivalence.** The 234 sample-1 requests were re-run on Modal L4 with qwen3_8b:
- 0 errors;
- generation 2.2 times faster than the laptop;
- identical text in 159/234 responses;
- **identical grader label in 222/234 (94.9%)**.

Floating-point differences between GPUs change some greedy outputs. Cell-level assignment keeps every within-cell comparison on one hardware. The hardware is reported as a limitation and recorded per response.

**Condition for vistral_7b.** vistral_7b is the locally built model `vistral-7b-chat-vnsoc` (D33): weights `hf.co/uonlp/Vistral-7B-Chat-gguf:Q4_0`, blob `a754ec11de43`, Llama-2 chat template. On Modal it is built from the same Modelfile, and the runner checks the weight digest before the cell runs. A small priced test precedes the full cell.

## 6. Other

- **Ollama version.** Ollama on the laptop updated itself to 0.40.8 (D56). Automatic updates are to be switched off by the author before the main runs, and the version is recorded per response.
- **A2 index.** The A2 retrieval index was rebuilt on 25 October 2026 from the frozen corpus, because the 2 October index predated OCR corrections to three pages of 3192/2010.
- **Grader-validation outputs.** These outputs were seen. They concern only the 120 excluded atoms, which never enter H1–H4 or RQ3.
