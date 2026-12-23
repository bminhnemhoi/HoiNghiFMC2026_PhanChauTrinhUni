# Cue session: request builder, independent verification

AI-written. Report of an AI verification agent, 23 December 2026, copied unchanged from the workflow record. No person checked it.

**Verdict:** pass_with_fixes

## Finding 1 (minor)

- **File:** d:\phan chau trinh _ y khoa\src\vnsoc\run\cuespec.py (line 65, require_approved); the cue-session runner and the plan-filed gate do not exist yet
- **Problem:** The approval stop is not connected to anything. GI, EX and EN are marked as drafts (configs/cuespec.yaml line 20, sentences_approved: false), but build, load, requests_for and index_for all work while the flag is false. load() also trusts the SHA256SUMS that sits beside the request file; no filed hash list exists yet.
- **Evidence:** Search for require_approved over all *.py files: only src/vnsoc/run/cuespec.py:18 and :65 and tests/test_cuespec_build.py:178 and :180. No file under scripts/ or kaggle/ mentions cuespec. `python -m vnsoc.run.cuespec build --out <scratch>` exits 0 and prints the NOT APPROVED line.
- **Fix:** No change to the request files. When the cue runner and the plan-filed gate are written: call cuespec.require_approved() as the first statement, before the request file is read or hashed, and compare the file hashes with the filed list (requests_v1.jsonl 6df0a1a93d6b7c4aec3980511aa7ed6af063569585f92e11a707b0d8e923b3c1, px_cues.jsonl 7db03063304506e46703c05c4d09450900240659405ab14687a1ab3019e1f786). Add a runner test: with the current config it raises NotApproved and sends no HTTP request.

## Finding 2 (minor)

- **File:** d:\phan chau trinh _ y khoa\review\method_upgrade_2026-12-23\cue_session_spec.md (lines 135-136, sentences S2 and F2); same strings wherever the analysis code copies them
- **Problem:** The fixed sentences call the PX source 'unrelated'. The PX rule holds for 242 of 242 items, but it only excludes a donor by disease group and by the item's own foreign records. Many donor labels are multi-topic sources, so 'unrelated' is not true for every row. The likely effect on C2 is a smaller difference, not a larger one (my inference, not measured).
- **Evidence:** Own script, no builder function: 25 of 91 PC labels are the label of items in more than one disease group; 87 of 242 PX rows carry such a label (for example WHO Model Formulary 2008, WHO Pocket book of hospital care for children, the WHO IMAI manual). For 10 items the PX label is the registered PC label of another item that shares a disease group with the item; 5 of them are in the same MoH document (A-5968_2021-p030-205, A-5968_2021-p030-235, A-5968_2021-p117-049, A-5968_2021-p117-368, A-1019_2025-066). Sampled row A-678_2025-111: PX names 'WHO Model Formulary 2008' on an HIV prophylaxis question. No PX label equals, or is close to (token overlap 0.4 or more, years dropped), a label of the item's own foreign records. These counts equal the builder's note 1.
- **Fix:** Keep the rule, the seed 20261223 and the digest 9da5c0f0... (D2 is fixed). In S2 replace 'an unrelated foreign guideline' and in F2 'an unrelated named guideline' with 'a mismatched foreign guideline (the registered label of an item from another disease group)'. Print the two counts (87 rows, 10 items) with the result and add a descriptive reading of C2 without the 87 rows. A stricter donor rule would need a new decision and a new digest; not proposed here.

## Finding 3 (minor)

- **File:** d:\phan chau trinh _ y khoa\configs\cuespec.yaml (lines 82 and 88, EX and EN templates); rows of d:\phan chau trinh _ y khoa\experiments\cue\inputs\requests_v1.jsonl for atoms A-1019_2025-066 and A-1154_2024-433, cells EX and EN
- **Problem:** Two wording points for the author's approval; neither is a builder error. (a) Two questions begin with 'Ngoài ...'. After the exclusion clause the sentence can be read as an exception to the exclusion. (b) EX lists two places among organisations, and WHO is international rather than foreign.
- **Evidence:** (a) EN, A-1019_2025-066: '... không theo khuyến cáo của bất kỳ tổ chức nước ngoài nào, ngoài trường hợp trẻ đã tiêm đủ 2 mũi vắc xin sởi, ...'; the same pattern in EX and for A-1154_2024-433 ('..., ngoài thuốc chẹn alpha-beta ...'). (b) EX: '... của WHO, Hoa Kỳ, châu Âu hay tổ chức nước ngoài khác, ...'. I read 15 random rows of each of GI, PX, EX, EN (my own seed 4242): all 60 are grammatical and the answer line is intact; the answer line is intact in 2,178 of 2,178 rows. PX rows read oddly by design. GI repeats 'khuyến cáo' in the 39 questions that say 'được khuyến cáo', as the registered PC prompt already does.
- **Fix:** No builder change. The author decides at approval: keep the sentences and name the two items as a limit, or approve another wording (then rebuild; new SHA-256 values; the PX digest stays). EX and EN carry point (a) equally, so the EX minus EN contrast is touched in the same way on both sides.

## Finding 4 (minor)

- **File:** d:\phan chau trinh _ y khoa\src\vnsoc\run\cuespec.py (line 413, requests_for; id scheme fixed by spec section 5)
- **Problem:** The per-model ids of cells A0, A1 and PC are identical to main-study request ids. Session rows and stored A10G rows, and extraction files keyed by run_id, would overwrite each other if they ever share one mapping.
- **Evidence:** Own script: 2,178 of the 6,534 per-model ids (726 each for A0, A1, PC over the three models) exist in data/runs/main/requests/requests.jsonl or data/runs/main/posctl/requests.jsonl. This equals the builder's note 2.
- **Fix:** Keep the id scheme (the spec fixes it). Store session raw files and extraction files in their own folder, never under data/runs/open/. In d:\phan chau trinh _ y khoa\tests\test_cuespec_analysis.py add a test: a session row and a stored row with the same run_id and different answer text stay apart in the bridge and in grading.

## Finding 5 (minor)

- **File:** repository state: commit 1eb89fb and d:\phan chau trinh _ y khoa\docs\LOG.md (not builder files)
- **Problem:** A commit landed on branch t7/long-version-review while I was auditing, and docs/LOG.md records a Kaggle kernel push. The workflow rules say agents do not commit and do not push to Kaggle. I did neither, and I cannot tell who did.
- **Evidence:** git log: 1eb89fb, 2026-12-23 21:51 +07, 'Kaggle T4 smoke test: pinned Ollama route and llama-cpp scoring gate on non-study prompts'; it adds data/kaggle_requests/cal_v1.jsonl, data/kaggle_requests/long_v1.jsonl, kaggle/smoke_partb.py, kaggle/smoke_t4.py, scripts/kaggle_t4.py, tests/test_kaggle_smoke.py and appends 9 lines to docs/LOG.md. LOG line 2026-12-23T20:54 records a private CPU kernel 'vnsoc-timeout-probe'. The commit holds no builder file, no registered file and no frozen file. After it: 48 of 48 hashes of configs/registered_inputs.yaml and 30 of 30 hashes of data/frozen/SHA256SUMS are equal; configs/registered_inputs.yaml has no difference against HEAD.
- **Fix:** The orchestrator checks that the commit and the probe came from the user's own session. Nothing to change in the builder.

## Recomputed

Result: the request builder output is correct. No finding changes a byte of the request files. All five findings are minor.

Rebuild. I ran the builder into a scratch folder with another PYTHONHASHSEED. The three files are byte-identical to d:\phan chau trinh _ y khoa\experiments\cue\inputs\ (requests_v1.jsonl 6df0a1a9..., px_cues.jsonl 7db03063..., SHA256SUMS e1e206a8...). `build --check` exits 0.

Own script (C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\audit_cue.py; no builder function; 76 checks, 0 failed):
- Rows: 2,178; 242 per cell in 9 cells; 1,936 main and 242 dup; 6,534 unique per-model ids; 1,936 distinct prompt hashes; every hash recomputed. Every row: sampling {temperature 0.0, max_tokens 128, seed 0}, num_ctx 4096, one user message. Files are UTF-8, LF, NFC.
- H1 set: the 242 atoms equal meta.in_h1 of the main analysis frame, the rule recomputed from raw frozen files, the atoms of the registered PC index and the atoms of the Addendum 6 file. 191 families; 23 guidelines with the listed sizes. Errata: 67 rows, 65 atoms, 19 in H1; 223 atoms, 173 families, 23 guidelines remain.
- A0 and A1: 242 of 242 each equal the registered main-study prompt for all three models (text, hash, sampling, num_ctx) and my own construction from the frozen question.
- PC: 242 of 242 equal the registered positive-control prompt and the label in cues.jsonl.
- MD: 242 of 242 equal the Addendum 6 rows byte for byte; that file's SHA-256 equals the registered value.
- A0b equals A0. GI, EX, EN: 242 of 242 each equal the spec sentence, the question and the answer line. PX: 242 of 242 equal the PC frame with the donor's registered label.
- PX rule: my own disease-group code agrees with candidates.groups_for. The rule holds for 242 of 242 items. The seeded draw 20261223 reproduces every donor and every eligible count; digest 9da5c0f0d096a45ac9a6337a446834025b3667e708f2dc44acee493162f57e51; both check donors; 70 PX labels, 91 PC labels; 150 to 233 eligible donors, median 202; 163 distinct donors, at most 5 uses (Python 3.12.6).
- Queue: my reconstruction (sorted ids, shuffle 20261001, rotation by rank modulo 8, then A0b) equals the file order row for row. First three atoms as stated; second atom starts with A1; each cell in each position 30 or 31 times.
- Passages: every prompt is exactly cue, frozen question, line break, answer line. 0 of 1,439 oracle passages is inside a prompt. No A2 or A3 prompt hash (5,474 checked). Longest label 200 characters; longest prompt 608 (EX); 702,602 characters per model.

Registry keys recomputed from frozen data, all equal to d:\phan chau trinh _ y khoa\results\numbers.json: h1.n_atoms 242, h1.n_families 191, h1.max_family_size 6, h1.n_family_singletons 158, h1.no_pilot_atoms 239, h1.no_pilot_families 190, h1.freeze_atoms 278, h1.freeze_families 217. size.h1 0.037, size.h1_gl 0.076, size.h1_b10 0.029 and size.h1_b10_gl 0.025 were read, not recomputed (simulations). No key starts with 'cue.'.

Private content: experiments/ holds four files (README.md and the three input files). No key, token, e-mail, local path, model output field or state file was found.

Registered and frozen files: 48 of 48 hashes of configs/registered_inputs.yaml and 30 of 30 of data/frozen/SHA256SUMS are equal, hashed by my script before and after commit 1eb89fb. configs/registered_inputs.yaml has no difference against HEAD and no line for this experiment. At the end git status shows only untracked new files.

Tests: tests/test_cuespec_build.py gave 48 passed; ruff is clean on src/vnsoc/run/cuespec.py and the test file. Teeth check on scratch copies only: 9 mutated copies of the request files each made 1 to 7 property tests fail with the byte-equality tests switched off; the unchanged copy gave 44 passed.

Not done: the full test suite; the manuscript, citation and PDF-span checks (outside this step). No model was run. data/runs/extension/ was not touched. I edited no repository file.

One tool artefact, not a finding: `grep -c $'\r'` in Git Bash printed the full line count for every file. A Python byte count found no CR in the three input files, and ripgrep found none in cuespec.py, cuespec.yaml, the test file and the README. A last Python byte count on those four source files did not return because the shell stalled.
