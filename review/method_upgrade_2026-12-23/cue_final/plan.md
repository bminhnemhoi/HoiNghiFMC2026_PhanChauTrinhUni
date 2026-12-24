This report was written by an AI agent (Claude, reviewer "plan" of the final cue review, integrity role). No person has checked it.

# Final review of the cue plan text: integrity (reviewer "plan")

Written 24 to 25 December 2026. Subject: `experiments/cue/plan_v1.md` (398 lines, SHA-256 `82b7a404714c2c08f7da25bf2b5aba87976aeaeb0f7769cac8943a014f739711`, in commit `4dfbdc3`).

Question: is every statement of the plan text true, traceable and consistent with the code, the config and the registered record, so that the author can deposit it after filling the brackets?

## Short answer

- Every number, hash, model name, count, prompt and fixed sentence that I traced equals its source today. I found no invented value.
- The text cannot be deposited by following its own last line ("Order at filing"). That order leaves three lines in the deposited text which say that the rule and the A/A level "await the author's decision" (P1, blocker).
- Four more points make a statement of the plan wrong in a plausible case (P2 to P5, major). Six points are minor (P6 to P11).
- I changed no file of the repository. This report is the one file I created there. No model, Kaggle, Modal, Ollama or API was contacted. No blinded folder was opened.

## 1. What I checked and how

All scripts are my own and are in the scratch folder `C:\Users\Admin\AppData\Local\Temp\claude\s\921890872118\scratchpad\cuefinal\plan\` (a temporary folder; each finding below also says in words how to reproduce it).

### 1.1 Trace of numbers, hashes, prompts and sentences (task item 1): all equal

| What | How | Result |
| --- | --- | --- |
| Five SHA-256 values printed in section 12 | `sha256sum` on the working tree and on `git show HEAD:<file>` | all five equal the plan |
| Nine prompt templates, answer line, `{moh_document}` | own script `trace_prompts.py`: character comparison with `configs/conditions.yaml`, `configs/posctl.yaml`, `configs/extension.yaml`, `configs/cuespec.yaml`, the spec table, and all 2,178 rows of `experiments/cue/inputs/requests_v1.jsonl` rebuilt from the plan's templates | 0 differences; one user message and no system message in every row; decoding 0.0 / 128 / seed 0 / `num_ctx` 4096 in every row |
| Queue | same script | shuffle seed 20261001, start at position r mod 8, block `dup` last, 30 or 31 items per position, 1,936 + 242 rows |
| PX assignment | own script `trace_structure.py`: `random.Random(20261223)` on the frozen tables | equals `px_cues.jsonl` row for row; check value `9da5c0f0...57e51` equal; 150 to 233 eligible donors; 87 rows and 10 items for the two counts of section 5.5 |
| Items, families, guidelines, errata | same script on the frozen tables | 242 / 191 / 23, sizes as printed in line 216; 9 families in more than one guideline; 19 errata items, 223 / 173 / 23 remain |
| Registered prompts | own lookup | A0, A1, PC prompt hashes 242 of 242 in the registered prompt files; MD messages equal the extension request rows 242 of 242; `python -m vnsoc.run.cuespec build --check` passes |
| Fixed sentences and status texts of section 8 | own script `trace_sentences.py`: character comparison with the strings of `src/vnsoc/analysis/cuespec.py` | LEAD, LEAD_NO_PLAN, S1, F1, S2, F2 with its three alternatives, N, F0, EX, both bridge sentences and the four status texts equal; the three excluded words are in no sentence |
| Constants of sections 5 and 6 | same script against `configs/cuespec.yaml` and the module | 0.025, 10,000 draws, seed 20261001, `conservative`, level 0.95, K at most 24, 100,000 flips, bridge 0.90, A/A levels 0.95 and 0.9875 equal |
| Section 9 | `scripts/analysis/cuespec_design_sim.py --check-fill` on plan and spec (exit 0; 8 and 11 blocks); own script `trace_sim.py` recomputed every summary number and all 72 table rows from the per-scenario entries of `results/cue/design_sim.json` | all equal |
| "registered analysis file" | SHA-256 of `src/vnsoc/analysis/confirmatory.py` against `prereg/analysis_plan/SHA256SUMS` | equal |
| Model pins | `configs/models.yaml` against Addendum 4; the 11 extension models against the three cue models | pins equal; no shared model |
| Tests | `pytest tests/test_cuespec_analysis.py -k "fixed_sentences or saved_design or constants_mirror"` | 5 passed, 72 deselected |

### 1.2 Honesty of status (task item 2)

- Nothing in the plan calls the session confirmatory or independent evidence. Line 30 and sentence LEAD say the opposite.
- Timing rule: the same strict rule in plan sections 1, 5.3 and 8, spec section 9, the RUNBOOK and the code (`cuegate.require_plan`: `filed_at` earlier than now; `cuespec.wording`: `filed_at` earlier than the first stored request). In a scratch copy: a later, an equal and an undated first request all give `exploratory_late_plan`; a `filed_at` in the future is refused; a plan text changed after the record is refused.
- `docs/DECISIONS.md` (grep only): D108 to D113 and D116 read. D113 said that `cue_design_sim.md` was out of date and that no runner finding was fixed; D116 (line 323, added while this review ran) records the new simulation and the fixes, so the plan's two references to that report are not contradicted. D7 and D8 are design decisions of the spec, not entries of `docs/DECISIONS.md`; I did not find their text in the repository (see section 4).
- What section 1 leaves out: finding P2.

### 1.3 Completeness (task item 3)

Brackets the author fills (18 places):

| Line | Bracket |
| --- | --- |
| 18 | `[author approves the three sentences]` |
| 19 | `[author decision A]` |
| 20 | `[author decision B]` |
| 21 | `[OSF URL]` and `[date]` (day of the deposit) |
| 27 | `[date]` (state of the extension answers) |
| 106 | `[author decision A]` |
| 149 | `[author decision B]` |
| 374 to 383 | `[to be computed at filing]` in ten rows (15 values: nine single files and six bridge files) |

Brackets that are not to be filled: line 45 (a formula), line 192 (the three alternatives of F2), line 216 (the list of guideline sizes), line 365 (the sentence that explains the marker).

The command of section 12 was run exactly as printed (Git Bash, root of the repository): exit 0, 20 values, in the order of the table rows. It computes every value the table needs.

Order of filing steps against the RUNBOOK and spec section 12: finding P3.

### 1.4 Internal consistency (task item 4)

Counts (242, 191, 23, 2,178, 1,936, 6,534, 726), cell lists, section references and file names agree across sections; every named file exists except `experiments/cue/plan_filed.json`, as expected. One contradiction inside the text: finding P5. One statement that the kernel contradicts: finding P6.

### 1.5 Privacy (task item 5)

`experiments/cue/plan_v1.md`, `review/method_upgrade_2026-12-23/cue_session_spec.md`, `experiments/cue/README.md`, `experiments/cue/RUNBOOK.md` searched for e-mail addresses, account names, tokens and local paths. One hit: finding P11.

### 1.6 Registry and registered record (task item 6): nothing changed

- `results/numbers.json`: equal to git HEAD; 1,997 keys; no `cue.*` key; no string "2026-12-24".
- `configs/registered_inputs.yaml`: all 48 listed files have the listed SHA-256 and are unmodified in git.
- `git status` shows nothing under `prereg/` and `data/frozen/`.
- `experiments/cue/plan_filed.json` and `prereg/addenda/addendum_7_filed.json` do not exist. `configs/cuespec.yaml` holds `sentences_approved: false` (line 20). No folder `data/runs/cue/`.

## 2. Findings

Ratings as the task defines them. P1 is rated blocker because the task counts a false statement in the plan text as a blocker; the statement is true in today's draft and becomes false in the text that is deposited.

### P1 (blocker): the deposited text would still say that the rule and the A/A level await the author's decision

- **Where.** `experiments/cue/plan_v1.md` lines 228, 268, 333 (written by `--fill`); `scripts/analysis/cuespec_design_sim.py` lines 107, 340 to 364, 576 to 589; `configs/cuespec.yaml` lines 155 and 184; `tests/test_cuespec_analysis.py` lines 122 to 124; plan line 398 and spec line 371 (the instructions).
- **Claim.** If the author follows the "Order at filing" of line 398, the deposited plan says three times that the configured rule or level is "there as an AI recommendation that awaits the author's decision". If the author chooses A2 or B2, the plan says this about the option the AI did not recommend.
- **Evidence.** The words come from `_role` and `_aa_role`, which read `awaiting_author`. `config_state` sets that from one thing only: whether the comment above the value in `configs/cuespec.yaml` still holds the words "awaiting the author's decision". No instruction for the author says to change the comment: the plan says "the approval and decisions A and B in `configs/cuespec.yaml`", the spec says "each option is a change of one line", and the RUNBOOK and README do not mention the decisions. A test (`test_constants_mirror_the_config`) fails when the comment loses those words. Demonstration in memory on scratch copies of the config (`demo_awaiting.py`; the lines of `--refresh` and `--fill` without their writes):
  - Author sets only `sentences_approved: true` and keeps A1 and B1: `config_is_current` is True, `--refresh` labels nothing again, lines 228, 268 and 333 stay as they are.
  - Author also sets `require_guideline_interval: false`: the plan gets "**Two-condition rule** (the rule in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision)".
  - Author also sets `level: 0.95`: the plan gets "**Four intervals at level 0.95** (the level in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision)".
  The blocks are "not typed by hand" and `--check-fill` fails after a hand edit, so the author cannot correct the lines in the text. The earlier report (`cue_sim_and_plan_report.md`, section 5, observation 3) notes that the comment and the test "change together"; that note is in a review report and not in any step the author follows.
- **Proposed fix.** One of two. (a) Take the label from an explicit field, for example `analysis.decision_a: {decided_by, decided_on}` and the same for B, absent while undecided; `_role` then writes "the rule in `configs/cuespec.yaml`, decided by the author on <day>". (b) Keep the comment as the switch, and write the step into plan line 398, spec 12.1 and the RUNBOOK: "replace the comment above each of the two values by the author's decision and its day", and change the test so that it accepts a decided comment. In both cases give the brackets of lines 19, 20, 106 and 149 a fixed sentence to fill, for example "Decision of the author on [date]: option [A1 | A2]", and add a check that refuses a plan text holding "awaits the author".

### P2 (major): section 1 does not say everything that was known; "any T4 answer" is not exact

- **Where.** Plan line 3 ("No model has been run for this session") and line 28 ("Not known: ... any T4 answer").
- **Claim.** On 23 December 2026 the same three models were run on a Kaggle T4 with the same engine version for the route of this session. Their repeat behaviour at temperature 0 was known when the plan and the A/A control were written. The plan does not say so.
- **Evidence.** `review/method_upgrade_2026-12-23/smoke_t4_result.md` (lines 25, 26, 39): identical text in 13 of 15 immediate repeats and 58 of 60 reordered repeats, 60 prompts that are not study questions; "The duplicate cell A0b of the cue session measures this in the session itself". `docs/DECISIONS.md` line 316 (D109, "Tuyến GPU cho phiên gợi ý") and `docs/LOG.md` line 336 record the run. The word "smoke" is in neither the plan nor the spec. The RUNBOOK cites the speeds of that run. No study question was sent in it, so "no answer of the session exists" (line 9) stays true.
- **Proposed fix.** One bullet under "What was known": "A test kernel ran the three models on a Kaggle T4 on 23 December 2026 with prompts that are not study questions. Known from it: speed, the pins, and that a repeated prompt gave another text in 2 of 15 immediate repeats and 2 of 60 reordered repeats (`smoke_t4_result.md`). No study item was sent." Change line 28 to "any T4 answer to a study item", and line 3 to "No study request of this session has been sent to a model".

### P3 (major): the filing steps are not the same in the plan and the RUNBOOK, and the author's command accepts the unfilled text

- **Where.** Plan line 398; `experiments/cue/RUNBOOK.md` steps 1 to 3 (lines 50 to 123); `scripts/analysis/cuespec.py` `file_plan` (line 697); plan line 3.
- **Claim.** The RUNBOOK is the procedure the author runs. It has the approval, the deposit and the command `file`, in the same order as the plan and spec 12.1, but it has none of the steps between them: decisions A and B, `--refresh`, `--fill`, the brackets, the hash table. An author who follows the RUNBOOK deposits the draft as it is, and the run is labelled pre-specified.
- **Evidence.** `grep -n "refresh\|--fill\|decision A\|decision B\|bracket\|to be computed" experiments/cue/RUNBOOK.md experiments/cue/README.md` returns nothing. In a scratch copy of the needed files with `sentences_approved: true` set in the copy only (`demo_file.py`): `file_plan` accepted the plan text with 19 placeholders left (`[author approves the three sentences]`, `[author decision A]`, `[author decision B]`, `[OSF URL]`, `[date]`, `[to be computed at filing]`), wrote the record in the copy, and `cuegate.label_if_run` gave `prespecified`. Line 3 has no bracket: the deposited text would open with "Draft ... No person has checked this text ... The text becomes the plan when the author has filled every bracket". The `git add` list of RUNBOOK step 3 (lines 119 to 121) does not name `results/cue/design_sim.json`, `review/method_upgrade_2026-12-23/cue_design_sim.md` and `review/method_upgrade_2026-12-23/cue_session_spec.md`, which `--refresh` and `--fill` write again; the hash table of the plan names the first of them.
- **Proposed fix.** Put the full order of plan line 398 into RUNBOOK step 2, with the exact commands (`--refresh`; `--fill experiments/cue/plan_v1.md review/method_upgrade_2026-12-23/cue_session_spec.md`; the `sha256sum` command) and add the three files to the `git add` list. Make `file_plan` refuse a plan text that still holds `[author`, `[OSF URL]`, `[date]`, `[to be computed at filing]` or "awaits the author". Give line 3 a bracket for the author's own statement at the deposit.

### P4 (major): nothing checks sections 3, 5, 6 and 8 of the plan against the config and the module

- **Where.** Plan sections 3, 5, 6, 8 and lines 18, 173, 386; `tests/test_cuespec_analysis.py` lines 2241 to 2262 (the one test that reads the content of the plan; a search of `tests/*.py` for `plan_v1` and `PLAN_TEXT_FILE` shows no other); `--check-fill`.
- **Claim.** Today these sections equal their sources (section 1.1 above). No test or command keeps them equal. Line 173 says the sentences are "copied by code", and lines 18 and 386 list what a changed sentence entails (a rebuilt request file, new SHA-256 values) without the table of section 3. The approval step allows the author to change GI, EX or EN, and spec 12.2 point 5 allows other first words for S1. After such a change the deposited plan can print a sentence that was not sent, or not used, and every check passes.
- **Evidence.** Six changed copies of the plan in the scratch folder, each checked with `cuespec_design_sim.py --check-fill`:

  | Change in the copy | Plan line | `--check-fill` | `trace_prompts.py` and `trace_sentences.py` |
  | --- | --- | --- | --- |
  | a rate in the size table, inside a marked block (0.1990 to 0.0190) | 259 | exit 1 (found) | not run on it |
  | a count outside a block, section 5.5 (87 rows to 78 rows) | 141 | exit 0 | not found |
  | the EN sentence replaced by the alternative wording of spec 12.2 point 1 | 67 | exit 0 | found |
  | sentence S1 ("In one T4 session" to "In this session", one word added) | 189 | exit 0 | found |
  | the first digit of the PX check value | 71 | exit 0 | found |
  | the bridge threshold, section 6 (0.90 to 0.80) | 159 | exit 0 | not found |

  My two scripts compare the templates, the sentences and the PX value of a plan copy with the sources; they do not compare the counts of section 5.5 or the numbers of section 6 of a copy, so two of the six changes passed them as well.
  The plan record binds the SHA-256 of the plan text and of the config, but nothing compares the content of the two.
- **Proposed fix.** A test that reads `experiments/cue/plan_v1.md` and compares: the nine templates and the answer line with the configs; every sentence and status text of section 8 with the module strings; the PX check value, the counts of section 3 and the constants of sections 5 and 6 with `configs/cuespec.yaml`. Add "and the table of section 3" to lines 18 and 386.

### P5 (major): "exploratory" in sections 7 and 10 is not what the code and section 8 do

- **Where.** Plan lines 168 and 348 against line 180; `src/vnsoc/analysis/cuespec.py` lines 168, 173, 222 to 223; `scripts/analysis/cuespec.py` lines 604 and 790 to 791.
- **Claim.** Sections 7 and 10 promise that an analysis that departs from the plan "is labelled exploratory and gives estimates only. It uses none of the sentences S1, F1, S2 and F2". The only switch that labels a run exploratory is `--exploratory`. With a plan record that is earlier than the first request, that switch gives the state `exploratory_plan`, in which, by the plan's own table (line 180), the first sentence is LEAD and the sequence is read. So the promised kind of analysis cannot be produced by the code under a filed plan, and what is produced contradicts lines 168 and 348. The status sentence of that state is also false for an OSF deposit.
- **Evidence.** `cs.wording(<OSF record>, <later first request>, exploratory=True)` in the scratch copy: `status=exploratory_plan`, `decides=True`, lead "This is a pre-specified robustness analysis ...", text "The C1 to C2 sequence is reported as exploratory, with a plan fixed in a dated public commit." The record was an OSF deposit, not a commit. `DECIDES = ("prespecified", "exploratory_plan")`; registry keys are written in both states (plan line 184). The help text of the switch says "run without a plan record; every output is labelled exploratory and nothing is decided", which holds only when there is no record. Sections 7 and 10 name four sentences (S1, F1, S2, F2); section 8 names five for the states that are not read (with F0). The driver has a switch `--skip-bridge "reason"` (line 803) that the plan does not mention, although section 6 says the bridge is computed in the same run.
- **Not part of this finding.** That LEAD says "pre-specified" in the state `exploratory_plan` is spec 12.2 point 10, a known open point.
- **Proposed fix.** Decide which is meant and make the three places equal. If a departure must give estimates only: a state (or a switch `--deviation "reason"`) with `decides=False`, LEAD_NO_PLAN and a status sentence of its own, and `--exploratory` with an earlier record mapped to it. Give `exploratory_plan` two status texts, one for a commit and one for an OSF deposit, or restrict it to commit records. Write F0 into lines 168 and 348. Say in section 6 or 10 that a run with `--skip-bridge` is a deviation.

### P6 (minor): "in run order" and "one request at a time" are not what the kernel does

- **Where.** Plan lines 75 and 77 (spec lines 17 and 18 say the same); `kaggle/cue_kernel.py` lines 49, 50, 550 to 562.
- **Claim.** The kernel starts two Ollama servers, one per T4, and runs them at the same time: `qwen3_8b` then `sailor2_8b` on GPU 0, `vistral_7b` on GPU 1. Two requests are in flight at once (one per server), and `vistral_7b` does not run third. If server 0 does not start, the order is `vistral_7b`, `qwen3_8b`, `sailor2_8b` (line 559).
- **Evidence.** `MODELS_0 = ["qwen3_8b", "sailor2_8b"]`, `MODELS_1 = ["vistral_7b"]`; two `threading.Thread(target=lane, ...)` started in one loop. The RUNBOOK cost table says "GPU 0 runs two models one after the other".
- **Proposed fix.** "Models: ... Each model is alone on one Tesla T4 and gets one request at a time. The kernel uses the two T4 of one Kaggle session: `qwen3_8b` then `sailor2_8b` on the first, `vistral_7b` on the second at the same time."

### P7 (minor): "The registered grader of the main study. Primary: code 1.4.0" does not say what 1.4.0 is

- **Where.** Plan line 81.
- **Claim.** The grader whose bytes are registered and frozen before the main run is 1.3.5. Code 1.4.0 is the correction that the registered rule DR9 provides for; it was written and made primary on 14 December 2026, after the main outputs were unlocked on 13 December 2026.
- **Evidence.** `docs/DECISIONS.md` lines 293 (D87, unlock 13 December 23:44), 294 (D88, DR9 applies as registered: corrected version primary, frozen version beside it) and 296 (D90, 1.4.0 primary; `grade.py` 1.3.5 kept byte for byte). `configs/cuespec.yaml` line 136: "primary since D90". Addendum 6 calls it "the main study's primary grader (code 1.4.0)".
- **Proposed fix.** "The graders of the main study. Primary: code 1.4.0, the correction made under registered rule DR9 on 14 December 2026, after the main outputs were unlocked. Code 1.3.5, frozen before the main run, is reported beside it."

### P8 (minor): the sentence on the ask-back rule is not exact for an answer that also holds a number

- **Where.** Plan line 81, last sentence; `src/vnsoc/grade.py` lines 694 and 727 to 738.
- **Claim.** "under a cue the same answer has label 6" holds for an ask-back answer without a number. An output that is only an answer line which asks back and holds a number gets label 1 under A0 and label 5 under a cue.
- **Evidence.** Synthetic answers on the 242 H1 items, both graders (default and `VNSOC_GRADER=dr9`), same counts (`askback.py`, `askback2.py`, `askback3.py`; no model output is read):
  - `ĐÁP ÁN: cần biết hướng dẫn của nước nào` after one sentence of text: label 1 under A0 in 242, label 6 under A1 and PC in 242.
  - `ĐÁP ÁN: 7 ngày (hướng dẫn của nước nào?)` as the whole output: (A0, cue) = (1, 5) in 187 items; the same label in both conditions in 55 items where "7 ngày" is a value of the item's kind (2 in 4, 4 in 18, 5 in 33).
  - The same answer line after one sentence of text without a number: (1, 6) in 187 items.
  So the same text can be `moh` under A0 and neither `moh` nor `novalue` under a cue. The outcome `cued` is not touched.
- **Proposed fix.** "... gives label 1 only under condition A0; under a cue the same answer is graded like any other answer (label 6 when it holds no value, label 5 when its answer line holds a number that is not a value of the item's kind)."

### P9 (minor): side effects of the filing order on the spec and on `design_sim.json`

- **Where.** Plan line 398 against spec line 371; `scripts/analysis/cuespec_design_sim.py` lines 362 to 364; `results/cue/design_sim.json` line 67.
- **Claim.** (a) The plan says `--fill` "on this text"; the spec says "on this file and on the plan text". `--fill` needs the file names, so the plan's wording leaves the 11 blocks of the spec with the old labels after a relabel, and the test at `tests/test_cuespec_analysis.py:2241` then fails. (b) `config_is_current` compares the two values and the comment flags, not the SHA-256. After the author sets only `sentences_approved: true`, `--refresh` changes nothing and the JSON still names the SHA-256 of the config before the approval.
- **Evidence.** Demonstration of P1, first case: config SHA-256 after the approval begins `0047db0f2911ee8e`; the JSON keeps `da45d17b6526074a...` (the file of today). The plan's hash table then lists a JSON that names another config than the one in the plan record.
- **Proposed fix.** Write the command with both file names in plan line 398. Let `--refresh` always write the present SHA-256 of the config, or drop that field from the JSON.

### P10 (minor): the plan has no place for two points the spec lists as not fixed

- **Where.** Plan line 92 and line 158; spec 12.2 point 7 (line 417); `scripts/analysis/cuespec.py` line 801 (`--stored-extracted`).
- **Claim.** The plan says that a `needs_llm` answer "goes through the registered extraction prompt" and does not say who or which model runs that prompt, nor which stored extraction files the bridge gets. The spec lists both as "Not fixed here". The plan has no bracket and no sentence for them, so "filled every bracket" leaves them open in the deposit.
- **Evidence.** By plan line 158 a pair with a missing label on either side counts as different. A stored answer that needs extraction and gets none therefore lowers the agreement of the bridge, whose threshold is 0.90. The extractor also sets labels that the outcomes of section 5 read.
- **Proposed fix.** Two brackets in section 4 and section 6: "[who or which model runs the extraction prompt]" and "[stored extraction files passed to the bridge, with SHA-256]", or one sentence that says they are not fixed and are reported with the result.

### P11 (minor): a local path in the RUNBOOK

- **Where.** `experiments/cue/RUNBOOK.md` line 43: `cd "d:/phan chau trinh _ y khoa"`.
- **Claim.** The one privacy hit in the four texts: a path of the author's machine (drive and folder name; no user name). The repository is public.
- **Evidence.** Search of the four texts for `@`, `C:\Users`, `/c/Users`, `d:/`, `kaggle.com/`, token patterns. No e-mail address, no Kaggle account name (`KUSER=<Kaggle user name>` is a placeholder), no token.
- **Proposed fix.** `cd <root of the repository>`.

## 3. Points I looked at that are not findings

- Known open decisions of the author, as the task lists them, are not reported: decision A, decision B, the approval of GI, EX and EN, the first words of S1, a session continued under `--accept-new-plan-record`, the files the plan record does not bind, and LEAD in the state `exploratory_plan`.
- The five choices of the AI agent that the earlier report lists for the author (its section 4) are recorded in D116. They have no bracket in the plan; I did not count this again beyond P10.
- `data/frozen/SHA256SUMS`: 29 of 30 PDF entries equal; the one that differs (`raw/5904_2019.pdf`) is a registered erratum (`configs/registered_inputs.yaml`, `frozen_sums_errata`).
- A file `review/audit_2026-12-24_2315.md` and a file `review/method_upgrade_2026-12-23/cue_final/simulation.md` appeared while I worked. Other agents wrote them. I did not use them.

## 4. What I did not check, and why

- Any behaviour of Kaggle, Ollama or a model: forbidden in this review. The kernel and the runner were read, not run.
- The whole of `tests/test_cuespec_analysis.py` (77 tests) and the runner tests: only the five tests named in 1.1 were run, to stay inside the compute limit.
- The OSF side: whether a deposit shows the time that the author types into `--filed-at`. Nothing compares the typed time with OSF.
- The text of design decisions D7 and D8 of 23 December: the spec cites them; I did not find a file that holds them, so "this follows D8" was not checked.
- Whether the sentence of option A2 (plan line 113) is a correct statistical statement. I checked only that it equals the spec and that its number is in the simulation.
- The tokens-per-second figures of the RUNBOOK ("as quoted in the review").
- `vnsoc.numbers verify` and the manuscript: not part of this task.
- The blinded folders (`data/runs/extension/raw/`, `data/runs/backup_D104/`, `data/runs/extension/claude/raw/`, the backup folder outside the repository), `.env` and the credential files: never opened.
- The stored bridge answers and the cue-key index: only hashed by the command of section 12, not read.
