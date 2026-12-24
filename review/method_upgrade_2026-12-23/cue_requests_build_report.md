# Cue session: request builder, builder's report

AI-written. Report of an AI build agent, 23 December 2026, copied unchanged from the workflow record. No person checked it.

## Files created

- d:\phan chau trinh _ y khoa\configs\cuespec.yaml
- d:\phan chau trinh _ y khoa\src\vnsoc\run\cuespec.py
- d:\phan chau trinh _ y khoa\experiments\cue\inputs\requests_v1.jsonl
- d:\phan chau trinh _ y khoa\experiments\cue\inputs\px_cues.jsonl
- d:\phan chau trinh _ y khoa\experiments\cue\inputs\SHA256SUMS
- d:\phan chau trinh _ y khoa\experiments\cue\README.md
- d:\phan chau trinh _ y khoa\tests\test_cuespec_build.py

## Tests

tests/test_cuespec_build.py: 48 tests pass, none skipped on this laptop (about 25 s). ruff is clean on the module and the test file. Full suite, run once after the build: 2,344 passed in 601 s, exit code 0. `python -m vnsoc.run.cuespec build --check` exits 0: the three files equal the rebuilt bytes; A0 and A1 484 of 484 and PC 242 of 242 equal the main-study request files (prompt text, hash, decoding).

What the tests prove:
- Counts: 242 atoms x 9 cells = 2,178 rows; 6,534 unique per-model ids over the three models; every atom has every cell once; 191 families; 23 guidelines with the listed sizes.
- Byte identity: A0, A1, PC equal data/runs/main/requests and data/runs/main/posctl for all three models (message text, prompt_hash, sampling, num_ctx), every atom. A0, A1, PC, MD equal the tracked Addendum 6 file byte for byte, every atom. The registered builders (prompts.messages, posctl.pc_messages, extension.cell_messages) reproduce them.
- A0b text, hash and decoding equal A0; A0b has condition A0 and block dup.
- PX rule for every item: donor is another H1 item, no shared disease group, donor label is no foreign record of the item. The PX prompt equals the PC prompt with only the label changed, and equals posctl.pc_messages(question of the item, donor atom). An independent re-run of the seeded draw gives the same donors, the digest 9da5c0f0..., the two check donors, 70 labels, 150 to 233 eligible donors. A subset with no eligible donor stops the build; a changed assignment stops verify_design.
- Queue: seeded atom order, first three atoms, rotation by rank modulo 8, second atom starts with A1, each cell in each position 30 or 31 times, A0b block in the same atom order.
- Rows: request ids unique; fixed key order; validate_row accepts all 2,178 rows and rejects 16 kinds of changed row (lower-case cell code, 512 tokens, top_p, system message, extra key and others). vnsoc.schemas has no class for request rows, so rows are also checked against the keys and types of the Addendum 6 rows.
- No passage: every prompt is exactly cue + frozen question + line break + registered answer line; no A2/A3 template part; no prompt hash is an A2 or A3 hash of the main study; none of the 1,439 oracle passages of data/interim/passages.jsonl is inside any prompt (41 of them are short enough to fit).
- Files: SHA256SUMS matches, UTF-8, LF only. A fresh in-memory build equals the files. The CLI run in a second process with another PYTHONHASHSEED writes the same bytes; a second run changes no byte and does not rewrite the files; --check returns 1 after one changed byte and writes nothing.
- The rows give the registered main request body through engine.chat_body (128 tokens, no penalty override, think false for qwen3 only) and valid run records through collect.records (fixture answer text only; no model was run).

Teeth check (scratch script, not in the repo): 17 deliberate changes to the rows were each detected by the test written for that property.

Limits: the comparison with data/runs/main/ is skipped on a clean clone because data/runs/ is git-ignored; there the Addendum 6 file is the anchor. The passage check also needs a git-ignored file.

## Counts

Rows: 2,178 per model (242 atoms x 9 cells); 1,936 in block main, 242 in block dup; 6,534 over the three models. 242 rows per cell (A0, A1, MD, PC, PX, GI, EX, EN, A0b). Grader condition: A0 484, each other code 242. Distinct prompts: 1,936 (all main-block prompts differ; A0b repeats A0).

Items: 242 H1 atoms, 191 conflict families, 23 guidelines (49, 24, 21, 17, 16, 15, 15, 14, 12, 12, 8, 7, 5, 5, 4, 4, 4, 3, 3, 1, 1, 1, 1).

PC labels: 91 distinct. By system: WHO_global 105, US 70, EU_UK 43, OTHER 24. Most used labels: 14, 12, 11, 10, 8 items; 45 labels name one item each.

PX labels: 70 distinct. By donor system: WHO_global 106, EU_UK 59, US 51, OTHER 26. Most used labels: 12, 10, 9, 9, 8 items; 24 labels used once. 163 distinct donor atoms; one atom is donor at most 5 times. Eligible donors per item: min 150, median 202, max 233. Donor system equals the item's own system in 69 of 242 items. No PX label equals the item's own label. Assignment digest: 9da5c0f0d096a45ac9a6337a446834025b3667e708f2dc44acee493162f57e51 (equals the check value).

Prompt length in characters (min / mean / median / max): A0 148 / 239.6 / 233 / 459; A1 217 / 308.6 / 302 / 528; MD 251 / 357.9 / 348.5 / 570; PC 223 / 352.1 / 342 / 589; PX 245 / 352.6 / 346 / 575; GI 203 / 294.6 / 288 / 514; EX 297 / 388.6 / 382 / 608; EN 278 / 369.6 / 363 / 589; A0b as A0. All rows: 148 / 322.6 / 324 / 608; longest prompt 608 (cell EX); 702,602 characters per model.

Files: requests_v1.jsonl 1,745,631 bytes, SHA-256 6df0a1a93d6b7c4aec3980511aa7ed6af063569585f92e11a707b0d8e923b3c1; px_cues.jsonl 88,573 bytes, SHA-256 7db03063304506e46703c05c4d09450900240659405ab14687a1ab3019e1f786; SHA256SUMS 164 bytes.

## Deviations from spec

- CLI: both forms work. `python -m vnsoc.run.cuespec build [--check] [--out DIR]` (task) and `python -m vnsoc.run.cuespec --out experiments/cue/inputs` (spec section 10); the word `build` is optional. `--check` also compares A0, A1, PC with data/runs/main/ when those files are on the machine.
- `sentences_approved: false` does not stop the build. The builder writes the draft request file and prints a NOT APPROVED line. The stop is `cuespec.require_approved()` (raises NotApproved); no runner or filing step calls it yet because those files are not mine.
- `requests_for` adds two keys to each per-model row: `model_key` and `row_id` (the model-free key). It refuses any model outside the three main models. `index_for` adds `cell`, `block`, `row_id`, `seed`, `top_p: None`, `num_ctx` to the keys that collect.records needs.
- GI is stored as a full template plus `frame_label_vi`; the builder stops unless the template equals configs/posctl.yaml prompt_vi with that label. EX and EN are stored as full templates.
- Guards added beyond the spec, none relaxes a rule: an item without a disease group stops the build; the MD messages copied from the Addendum 6 file must equal extension.cell_messages; every A0, A1, PC, MD hash must equal the tracked Addendum 6 row; the PC frame with the own label must equal posctl.pc_messages; config values must equal the registered decoding, num_ctx, Ollama version, queue seed and model list.
- Functions beyond the five named in the spec: config, require_approved, check_config, validate_row, verify_design, build_all, render, load (checks SHA256SUMS, returns rows), check_registered, summary, queue_order, px_digest, frame_messages, sentence_messages, extension_rows.
- `write` leaves a file untouched when it already holds the same bytes.
- No schema for extension request rows exists in vnsoc.schemas. The row shape is checked by `cuespec.validate_row` (hand-written, no extra dependency for a runner) and against the keys and types of the Addendum 6 rows.
- configs/cuespec.yaml holds the constants of spec sections 6 to 8 under key names I chose (`grading`, `outcomes`, `analysis`, `controls`). The builder does not read them. I read the concurrent analysis driver: the keys it uses (models, totals.requests_per_model, grading.cue_keys_index, controls.bridge.min_label_agreement, analysis.n_boot, analysis.boot_seed, analysis.alpha_one_sided, outputs.requests) all exist.

## Notes

Nothing was run on a model, pushed, committed or filed. No model output was read. data/runs/extension/ was not touched. No registered or tracked file was edited; all seven files are new. The three new sentences (GI, EX, EN) are drafts and still need the author's approval; a changed sentence means a rebuilt request file and new SHA-256 values (the PX digest does not depend on them).

Findings for the orchestrator:

1. PX is not always an unrelated source. The fixed rule holds for all 242 items, but it only excludes a donor by disease group and by the item's own foreign records. Measured: 87 of 242 PX rows carry a label that is the PC label of items in more than one disease group (25 of the 91 PC labels are such multi-topic sources, for example WHO Model Formulary 2008, the WHO IMAI manual, the WHO Pocket book). For 10 items the PX label is the PC label of another item that shares a disease group with the item; for 5 of them that other item is in the same MoH document (four HIV items of 5968/2021 get a TB or blood-pressure label, one measles item gets the WHO Pocket book). This would make C2 conservative. I did not change the rule or the check value; a stricter rule (donor label is not the PC label of any item that shares a disease group) would need a new decision and a new digest.

2. Request-id collision with the main study. The per-model ids of cells A0, A1 and PC are identical to the main-study ids (same scheme `question_id|condition|model|0`), so run_id values of session answers equal those of the stored A10G answers. Session and stored rows, and above all extraction files keyed by run_id, must never be merged into one mapping. The analysis driver keeps `--extracted` and `--stored-extracted` apart; this should be checked in its tests.

3. Cell code EN: `validate_row` rejects a lower-cased cell code, and the config says codes are case-sensitive. The collision with the language code remains a naming risk.

4. The PX draw uses random.Random.choice; the result was verified on Python 3.12.6 only. On another Python version a different draw would be caught by the digest check, and the build would stop.

5. experiments/cue/inputs/ is meant to be tracked (like extension/inputs/); .gitattributes already stores every file byte for byte. The session's hash list, the runner, the kernel script and the plan-filed gate do not exist in my files. configs/registered_inputs.yaml has no line for this experiment (a test asserts it).

Interface for the other builders: `cuespec.load(folder=None)` returns the 2,178 rows after checking SHA256SUMS; `cuespec.requests_for(rows, model_key)` gives the per-model queue; `cuespec.index_for(rows, model_key)` gives the collect.records index with `condition` = grader value and `cell`; `cuespec.require_approved()` is the approval stop.

Rebuild: `PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python.exe -m vnsoc.run.cuespec build` then `... build --check`.
