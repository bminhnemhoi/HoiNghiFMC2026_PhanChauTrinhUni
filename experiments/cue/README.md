# Cue session (experiment id `cue`): request set

AI-written, 23 December 2026. **Draft. Nothing is filed. Nothing was run. No model output exists.**

Fixed design: [`review/method_upgrade_2026-12-23/cue_session_spec.md`](../../review/method_upgrade_2026-12-23/cue_session_spec.md).
Constants: [`configs/cuespec.yaml`](../../configs/cuespec.yaml). Builder: `src/vnsoc/run/cuespec.py`. Tests: `tests/test_cuespec_build.py`.

## Not approved yet

The cells GI, EX and EN use three NEW Vietnamese sentences. AI agents drafted them after the main results were known.
The author must approve or change them before the plan is filed (`sentences_approved: false` in `configs/cuespec.yaml`).
A changed sentence means a rebuilt request file and new SHA-256 values. `vnsoc.run.cuespec.require_approved()` stops
while the flag is false; a runner or a filing step should call it.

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

## Not in this folder

The Kaggle runner, the kernel script, the plan-filed gate, the hash list of the session and the analysis code are
separate files. `configs/registered_inputs.yaml` gets no line for this experiment.
