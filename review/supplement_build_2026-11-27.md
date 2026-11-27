# Supplementary data of Multimedia Appendices 3–7 (27 November 2026)

Task: build, from frozen pre-run data only, the supplementary material that the Multimedia Appendices still marked
"[To be generated …]", and replace those placeholders by short descriptions of the files. Done by an AI agent (Claude);
nothing was committed. No main-study model output was read (none exists; `data/runs/open/` was never opened). The pilot
outputs used for Appendix 7 had already been opened and reported.

- Script: `scripts/build_supplement.py` (reproducible; `--out DIR` for another directory). Run time about 10 s.
- Output: `manuscript/supplement_data/` — 34 tables as CSV (UTF-8) plus one workbook per appendix
  (`multimedia_appendix_{3..7}.xlsx`, sheet `contents` first), 27 verbatim prompt/protocol copies in `prompts/*.txt`,
  `texts/prompt_templates_rendered.txt`, `texts/grading_v1_yaml.txt`, `schema/atom_schema.json`,
  `supplement_manifest.csv` (every file, rows, SHA-256), `build_checks.csv` (369 self-checks) and
  `README_supplement_data.txt`. Size 1.4 MB. No `.md` file is written under `manuscript/` (prompt copies are `.txt`).
- Test: `tests/test_build_supplement.py` (9 tests: the script runs on the real repo, every expected file exists, XLSX
  sheets, no column named passage/quote/text_foreign, hard checks pass, foreign tables carry only
  system/source/version_date/value/locator, null scenario kept, refuses to overwrite a foreign directory, value
  rendering uses structured fields only, placeholders gone except the post-run one of Appendix 6).
  `pytest -k "supplement or numbers"`: 84 passed.
- `vnsoc.numbers verify`: before 426 issues, after 426 issues — all are pre-existing unresolved placeholders of post-run
  keys; hand-typed numbers 0 before and after. Every count in the new prose is an existing registry key, and the build
  checks each cited key against its own count (hard check, the build fails on a difference).

## Rules applied

- Foreign guidelines: only value + citation + location. Foreign values are rendered from their structured fields
  (lo/hi/unit/cmp, sys/dia, seq, key_drugs, label), never from the free-text `text` of a value item. Every AI-audit
  free-text field (decoy plausibility reasons, decoy notes, errata evidence, pilot grader notes) is withheld, because a
  scan found short quotes of foreign sources in some of them (for example a decoy note quoting a foreign
  recommendation, and errata-question evidence quoting an English phrase of a WHO source). Tables holding foreign
  values are scanned by code for quoted English segments outside the locator/source columns (0 hits; hard check).
- MoH: value, page and the atom's verbatim span only (errata and small-numeric-difference lists); the supersession
  table keeps its short MoH clause evidence; no document text.
- Code counts are compared with the registry (`results/numbers.json`); nothing is written to the registry.

## Items

| # | Appendix placeholder | Files (rows) | Checks |
| --- | --- | --- | --- |
| 1 | A3 §1.4 corpus catalogue, chains, dates | `A3_1_corpus_catalogue.csv` (85), `A3_2_supersession_chains.csv` (85), `A3_3_text_dates.csv` (13) | rank recomputed with `vnsoc.extract.corpus_priority.priority_order` (reused): included set = the 25 `in_corpus` documents, same with ocr_already 0 and 3; manifest SHA-256 = `data/frozen/SHA256SUMS` for all 25 (5904/2019 via the registered label erratum); supersession table agrees with the manifest on all 85 rows; registry `corpus.n_catalogued`, `corpus.n_catalogued_current`, `frozen.n_guidelines`, `frozen.n_guidelines_ocr`, `corpus.n_with_predecessor`, `corpus.n_partially_amended`, `frozen.n_superseded_docs` equal |
| 2 | A3 §2.2 atom schema, extraction instructions | `A3_4_atom_schema_fields.csv` (79 fields of 5 models), `schema/atom_schema.json` (pydantic `model_json_schema`), `A3_5_extraction_instructions.csv` (8) + copies: `extraction_protocol.txt`, `main_atom_extraction_js.txt`, `prompts_extract_yaml.txt`, agent and skill definitions, archived calibration workflow | every one of the 15,625 frozen atoms carries protocol 1.1 and the SHA-256 of `configs/extraction_protocol.md`; protocol and workflow hashes equal `configs/prompts_extract.yaml` |
| 3 | A3 §4.3 decoy rules, per-atom origin and rating | `A3_6_decoy_rules.csv` (17: docstrings of `vnsoc.match.decoys`, `decoy_proposals`, `atom_flags.regenerate_decoy`, `decoy_regen`, constants, prompt pointers), `A3_7_decoys_conflict_atoms.csv` (752 conflict atoms) | 299 frozen decoys = 145 rule mirrors (131 arith, 8 geom, 6 far) + 52 borrowed + 102 agent; H1 242 = 113/44/85; 421 eligible conflict atoms without a frozen decoy — all equal the `decoy.*` keys; the last AI rating of every frozen decoy is "plausible"; reason categories for the 453 decoy-less atoms: 222 rated implausible and not regenerated, 159 no mirror passed the code check, 71 no agent candidate, 1 agent proposal rejected |
| 4 | A3 §6 errata and small-numeric-difference list | `A3_8_errata_atoms.csv` (67 rows, 65 atoms), `A3_9_errata_foreign_records.csv` (80: 6 records cited by the audit + 74 conflicting foreign values of the erratum atoms), `A3_10_errata_questions.csv` (72), `A3_11_errata_types.csv` (12 definitions), `A3_12_small_numeric_difference.csv` (16) | `scripts/analysis/errata_counts.summary` (reused) equals every `errata.*` key (H1 membership from the analysis frame); small-numeric-difference list from `meta.in_dr3 & low_stakes` of `build_frame.load_frozen` (the existing `atom_rules.low_stakes`), and `analysis_sets.low_stakes_summary` (reused) equals every `lowstakes.*` key: `lowstakes.n` = 16, `lowstakes.n_h1` = 8 |
| 5 | A4 §6 prompts | `A4_1_prompt_templates.csv` (18: A0–A6 short, A1 multiple choice, answer line, VI and EN; examples rendered by `vnsoc.run.prompts` on placeholders), `texts/prompt_templates_rendered.txt`, `A4_2_a2_excerpt_format.csv` (9; no MoH text), `A4_3_answer_extraction_prompt.csv` + `prompts/answer_extraction.txt` | `configs/conditions.yaml` = `data/frozen/conditions_v1.yaml`; answer-extraction prompt SHA-256 = registered value |
| 6 | A4 §7 pins and run settings | `A4_4_model_pins.csv` (5: engine, 3 models, bge-m3), `A4_5_vistral_template.csv` (7), `A4_6_run_cells.csv` (56: 36 open-model cells from the registered request index, 20 Claude cells), `A4_7_commercial_models.csv` (2) | every pinned digest appears in Addendum 4 §1; request index and `results/run_plan.json` SHA-256 = registered; planned requests per cell = run plan; `frozen.n_requests`, `runplan.n_cells`, `runplan.claude_per_model` equal |
| 7 | A5 §1.4 grader rules and tests | `A5_2_grader_settings.csv` (14), `A5_3_labels.csv` (6), `A5_4_grader_rules_in_code.csv` (79 docstrings of `vnsoc.grade` and `vnsoc.normalize_vi`), `A5_5_unit_spellings.csv` (554), `A5_6_unit_conversions.csv` (92), `A5_7_drug_synonyms.csv` (522), `A5_8_drug_combos_adjuncts.csv` (48), `A5_9_grader_tests.csv` (228 tests in `tests/test_grade*.py` and `tests/test_normalize.py`; 1,393 parametrized cases counted, one test with a non-literal parametrization not counted), `texts/grading_v1_yaml.txt` | `configs/grading.yaml` = frozen `grading_v1.yaml`; `grade.py` and `normalize_vi.py` SHA-256 = registered; `grader.version_frozen` = 1.3.4 |
| 8 | A5 §4 audit checklists and prompts | `A5_10_audit_prompts.csv` (27 rows) + 21 prompt/checklist copies in `prompts/` (all 18 files of `scripts/workflows/prompts/` plus `review/adjudication_rubric.md` and the extraction workflow) | every prompt file is mapped to an item type; for each, the code the prompt names and the repository documents that name it are listed (scan of scripts/, src/, docs/, prereg/, review/ — not data/) |
| 9 | A6 §12 power and size | `A6_2_power_size_simulation.csv` (93 = stored `results/tables/power_addendum4.csv` without its structure columns, plus 95% Monte Carlo limits rate ± 1.96·MCSE), `A6_3_simulation_structure.csv` (14) | the simulation was NOT rerun; one frozen structure for all rows; `power.h1.modest` equals the table; the literal scenario "null" is kept (pandas would read it as missing) |
| 10 | A7 §3 pilot English, A0, per-atom tables | `A7_1_cells_by_condition_language.csv` (64: 32 cells × grader 1.2.0 and AI-adjudicated labels), `A7_2_metrics_vietnamese_english.csv` (78), `A7_3_labels_per_response.csv` (482), `A7_4_labels_per_atom.csv` (65) | grades from `results/pilot/pilot_grades_grader-1.2.0.parquet` (grader 1.2.0 only), exclusions applied with `vnsoc.analysis.pilot.apply_exclusions`; `pilot.register` recomputed and compared with 164 `pilot.*` keys; AI labels from `review/pilot_grading/chunk*_final.jsonl` (482 of 482 responses); `grading_validation.adjudicated_cells` equals every `pilot.adj_*` key, and the AI-labelled cells of A7.1 equal them |

Appendix prose (Appendices 3, 4, 5, 6, 7): each placeholder of items 1–10 replaced by a description naming the table,
workbook and sheet; counts only as existing registry keys (for example `{{decoy.all_n|en}}`, `{{lowstakes.n|en}}`,
`{{errata.n_atoms|en}}`); Appendix 7 §3 now also states the English and A0 pilot results with existing `pilot.*`
keys. A one-line HTML comment at the top of each edited appendix points to this report. The post-run placeholder of
Appendix 6 §13 ("Run cells, quantization check and descriptive model") was left as instructed.

## Not built or open points

1. `results/model_versions.json` does not exist before the runs (soft check reported). Pins come from
   `configs/models.yaml` (`local_engine.pins`) and are checked against Addendum 4 §1. Batch identifiers and dates of the
   commercial (Claude) arm do not exist yet; Table A4.7 says so.
2. No prompt file exists for the post-run label audit (`src/vnsoc/analysis/label_audit.py` draws the sheet after the
   runs); Table A5.10 and Appendix 5 §4 say so. It should be added (and copied by this script) before that audit.
3. Withheld free text (see Rules): reasons/evidence/notes of the AI audits are not in the supplement. If reviewers ask
   for the reasons, they need a rewrite without foreign quotes, not a copy.
4. Other bracketed items outside this task remain: Appendix 3 §1.3 "[TODO: state who checked the chains a second
   time …]" (the `read_by` codes of `results/tables/supersession.csv`, "c6" and "prior", are not documented, so the
   question cannot be answered from the table); Appendix 3 §5.1 "[list to be generated]" (atoms outside the sampling
   universe); the post-run "[Skeleton]" and "[… to be generated by analysis code]" items of Appendices 5 and 6.
5. Catalogue detail to check before submission: document 1154/2024 has a Google Drive download URL
   (`drive.google.com`); the manifest note says the link was posted by a hospital's page. The catalogue shows the URL
   as recorded; the manifest notes themselves are not published.
6. XLSX are written with xlsxwriter (installed in `.venv`; openpyxl is not). Neither is declared in `pyproject.toml`;
   the module test skips when no XLSX engine is installed (for example in CI). When `data/runs/` is absent (CI), the
   run-cells table falls back to `results/run_plan.json` + configs (same settings).
7. CSV and text files are deterministic; the XLSX files and the README carry a build timestamp, so their SHA-256
   change on every build.
8. The appendices name the files `multimedia_appendix_N.xlsx`; align with the JMIR upload names at submission.
9. Pilot Table A7.3 includes the parsed answer text of Qwen3-8B (at most 300 characters per response), as stored.

Regenerate: `PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe scripts/build_supplement.py`. The power table, if it
ever had to be regenerated, comes from `PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe
scripts/analysis/power_addendum4.py --workers 2` (B = 10,000; long run, not done here).
