# Cue session (experiment id `cue`): request set

AI-written, 23 December 2026; the runner section was revised on 24 December 2026 after the independent review.
No person has checked this file. **Draft. Nothing is filed. Nothing was run. No model output exists.**

Fixed design: [`review/method_upgrade_2026-12-23/cue_session_spec.md`](../../review/method_upgrade_2026-12-23/cue_session_spec.md).
Constants: [`configs/cuespec.yaml`](../../configs/cuespec.yaml). Builder: `src/vnsoc/run/cuespec.py`. Tests: `tests/test_cuespec_build.py`.

## Not approved yet

The cells GI, EX and EN use three NEW Vietnamese sentences. AI agents drafted them after the main results were known.
The author must approve or change them before the plan is filed (`sentences_approved: false` in `configs/cuespec.yaml`).
A changed sentence means a rebuilt request file and new SHA-256 values. `vnsoc.run.cuespec.require_approved()` stops
while the flag is false. The runner (`run_cue.py`) calls it before anything else, `scripts/kaggle_t4.py render-cue
--mode run` reads the flag in the bundle, and the author's command that writes the plan record calls it too.
The runner also checks that every GI, EX and EN prompt of the request file is built from the sentence in
`configs/cuespec.yaml`, so a sentence that was edited without a rebuild stops the run.

## Files

| File | Content |
| --- | --- |
| `inputs/requests_v1.jsonl` | 2,178 request rows (242 H1 atoms x 9 cells), in queue order, shared by the three models |
| `inputs/px_cues.jsonl` | The PX assignment: 242 rows, ascending `atom_id` |
| `inputs/SHA256SUMS` | `<sha256>  <name>` for the two files, request file first |

All three are UTF-8 with LF line ends. The request file holds frozen questions, MoH document titles and foreign
guideline titles only. It holds no guideline passage (no A2 or A3 material).

```
python -m vnsoc.run.cuespec build            # write the three files; a second run changes no byte
python -m vnsoc.run.cuespec build --check    # rebuild in memory, compare with the files, write nothing
```

`--check` also compares the A0, A1 and PC prompts with the main-study request files under `data/runs/main/` when they
are on the machine (they are not in the repository).

## Cells

| Cell | Prompt | Origin |
| --- | --- | --- |
| A0 | question, answer line | registered (`configs/conditions.yaml`), built by `prompts.messages` |
| A1 | MoH cue, question, answer line | registered, built by `prompts.messages` |
| MD | the atom's MoH document named by title and number | registered with Addendum 6; copied from `extension/inputs/requests_v1.jsonl` and rebuilt with `extension.cell_messages` |
| PC | the item's foreign guideline named by title | registered (`configs/posctl.yaml`), built by `posctl.pc_messages` |
| PX | the PC sentence with the PC title of another item | new control; no new sentence |
| GI | generic international cue in the PC sentence | NEW sentence |
| EX | explicit exclusion instruction that names WHO, the US and Europe | NEW sentence |
| EN | the same instruction, no foreign body named | NEW sentence |
| A0b | the A0 prompt a second time | duplicate for the A/A control |

Decoding is the registered main decoding in every cell: temperature 0, seed 0, 128 new tokens, `num_ctx` 4096. MD does
not use the 512 tokens or the penalty override of the extension study.

## Row format

Keys, in order: `request_id, question_id, atom_id, condition, language, format, messages, prompt_hash, sampling,
num_ctx, cell, block`.

- `request_id` is the model-free key `<question_id>|<cell>`.
- `condition` is what the grader receives: `A0` for the cells A0 and A0b, otherwise the cell code.
- `cell` is case-sensitive (`EN` is a cell, `en` is a language). `block` is `main` or `dup`.
- Per-model ids are built only by `cuespec.requests_for(rows, model_key)`; `cuespec.index_for` gives the index that
  `vnsoc.run.collect.records` needs. Only `qwen3_8b`, `sailor2_8b` and `vistral_7b` are accepted.

## Queue

File order is the queue of every model. Atoms: sorted H1 ids shuffled with `random.Random(20261001)` (the order of the
positive-control and extension request files). The eight `main` cells of the atom of rank `r` are rotated by `r mod 8`
over `A0, A1, MD, PC, PX, GI, EX, EN`. The 242 `A0b` rows follow, in the same atom order.

## PX assignment

Items in ascending `atom_id` order, one `random.Random(20261223)`. A donor shares no disease group with the item
(`configs/foreign_groups.yaml`, primary and keyword groups) and its PC title is not the title of any foreign record of
the item. The build stops if an item has no eligible donor or if the assignment digest differs from the check value in
`configs/cuespec.yaml` (`px.check_sha256`).

## Runner (added 24 December 2026, revised the same day after the review; tested with fake servers only, never run on a GPU)

| File | Content |
| --- | --- |
| `run_cue.py` | Runs one model on a local Ollama server. A study request is sent only behind the pass of the gate sequence: sentences approved; a valid and complete plan record; request files as built, built from the approved sentences and equal to the hashes in the record; engine, model and GPU as fixed; an output file whose rows are all rows of this session |
| `RUNBOOK.md` | The commands in order. Who may run a step is marked at the step |
| `plan_filed.json` | The plan record. **It does not exist. Only the author writes it**, with `scripts/analysis/cuespec.py file`, after the plan text is deposited |
| `plan_v1.md` (default name) | The plan text: one file in this folder. A draft written by an AI agent exists since 24 December 2026; the author has not approved or deposited it. A plan text in another folder is refused by the gate and by the bundle |
| `src/vnsoc/run/cuegate.py` | The one reader of the plan record, and its gate (standard library only). The runner and the analysis both use it |
| `kaggle/cue_kernel.py` | Kaggle T4 x2 kernel template; `scripts/kaggle_t4.py render-cue` fills it (mode `check` or `run`). The bundle packs five named files of `configs/` and refuses any file that holds an e-mail address |
| `tests/test_cue_runner.py`, `tests/test_kaggle_smoke.py` | Tests of the files above: fake server objects, and a small HTTP server on 127.0.0.1 |

What the review found and what was changed: `review/method_upgrade_2026-12-23/cue_runner_review.md` and
`review/method_upgrade_2026-12-23/cue_runner_fix.md`.

## Not in this folder

The hash list of the session and the analysis code are separate files. `configs/registered_inputs.yaml` gets no
line for this experiment.
