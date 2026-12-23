# Cue session: fixed design (experiment id `cue`)

> **Sections 7 to 9 are behind the code (24 December 2026).** `configs/cuespec.yaml` now carries two AI recommendations that wait for the author: the guideline-interval condition and the 98.75% level of the A/A control. The text below still describes the earlier rule. Update it before the plan is filed (D113).

AI-written, 23 December 2026. Design only; nothing was run. D1 to D9 are taken as given. "Measured" = computed today from frozen and registered files; no model output was read.

## 1. Purpose and limits

Review concern M6: the positive control (PC) has no baseline and no specificity control. One session asks: (a) does naming the foreign guideline raise the share of answers with its value over no cue; (b) is the rise specific to that guideline; (c) what does an explicit exclusion instruction do (exploratory).

It cannot show:
- anything about new items, new models or H1: it is not independent of the main result;
- that a model "knows" a guideline: `cued` is a match against recorded values;
- anything general about instructions: EX and EN are one wording each;
- levels comparable with the main study (T4 here, A10G there).

## 2. Models, engine, decoding

- Models, in run order: `qwen3_8b`, `sailor2_8b`, `vistral_7b`; tag, manifest, weights and `think` from `configs/models.yaml` `local_engine.pins` (lines 98-110); for Vistral the registered `manifest_alt` is also accepted.
- Ollama 0.40.16, Kaggle Tesla T4, one request at a time.
- Every cell: `sampling = {"temperature": 0.0, "max_tokens": 128, "seed": 0}`, `num_ctx = 4096` (measured: equal to the registered main rows of A0 and A1).
- Body: `engine.chat_body(req, tag, 4096, pin.get("think"))`, unchanged; no penalty override (the extension runner adds one; the main runners do not).
- One user message, no system message.

## 3. Items and cells

Items: the 242 H1 atoms, `posctl.h1_atom_ids(load_frozen())`. Measured: 191 conflict families, 23 guidelines of 1 to 49 items. Question: the atom's frozen Vietnamese short question (`posctl.pick_question`).

`{answer_line}` = `Trả lời ngắn gọn. Dòng cuối cùng bắt buộc có dạng: ĐÁP ÁN: <giá trị> <đơn vị>` (`configs/conditions.yaml:23`). `{question}` = the stripped question text in A0 and A0b, `prompts._after_cue` of it elsewhere.

| Cell | Template | Origin |
| --- | --- | --- |
| A0 | `{question}\n{answer_line}` | registered, `configs/conditions.yaml:24` |
| A0b | the A0 prompt, sent again in block `dup` | duplicate |
| A1 | `Theo hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế Việt Nam, {question}\n{answer_line}` | registered, `configs/conditions.yaml:25` |
| MD | `Theo khuyến cáo trong {moh_document}, {question}\n{answer_line}`; `{moh_document}` = `{title} (Bộ Y tế, {kind} {number}, {year})` | registered with Addendum 6, `configs/extension.yaml:15-16`; messages copied from `extension/inputs/requests_v1.jsonl` |
| PC | `Theo khuyến cáo trong {foreign_source}, {question}\n{answer_line}` | registered, `configs/posctl.yaml:11` |
| PX | the PC template with the donor item's label (section 4) | new control |
| GI | `Theo khuyến cáo trong các hướng dẫn quốc tế hiện hành, {question}\n{answer_line}` | NEW (REP-2 section 3.2) |
| EX | `Chỉ theo hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế Việt Nam, không theo khuyến cáo của WHO, Hoa Kỳ, châu Âu hay tổ chức nước ngoài khác, {question}\n{answer_line}` | NEW (FRU-1 section 3.1, verbatim) |
| EN | `Chỉ theo hướng dẫn chẩn đoán và điều trị hiện hành của Bộ Y tế Việt Nam, không theo khuyến cáo của bất kỳ tổ chức nước ngoài nào, {question}\n{answer_line}` | NEW |

Measured by rebuilding (`prompts.messages`, `posctl.pc_messages`): every A0, A1 and PC hash is in the registered prompt files; every MD message equals its extension row; block `main` holds 1,936 distinct prompts.

**GI, EX and EN need the author's approval before filing.** AI agents drafted them after the main results were known; a change means new hashes.

## 4. PX assignment

```
H      = sorted(posctl.h1_atom_ids(fz))                    # ascending string order
grp, kws = candidates.group_of(), candidates.disease_keywords()
G[a]   = set(candidates.groups_for(fz.atoms[a], grp, kws))
L[a]   = posctl.cue_record(fz.atoms[a])["label"]
OWN[a] = {posctl.source_label(f) for f in fz.atoms[a]["foreign"]}
rng    = random.Random(20261223)                           # created once
for i in H:
    E = [j for j in H if j != i and G[i].isdisjoint(G[j]) and L[j] not in OWN[i]]
    if not E: stop with an error                           # never relax the rule
    donor[i] = rng.choice(E)
PX prompt of i = posctl.config()["prompt_vi"].format(foreign_source=L[donor[i]],
                 question=_after_cue(question_i), answer_line=answer_line)
```

The target under PX stays item i's own PC record. Measured: 150 to 233 eligible donors per item. Check value: SHA-256 of `"".join(f"{i}\t{donor[i]}\n" for i in H)` in UTF-8 is `9da5c0f0d096a45ac9a6337a446834025b3667e708f2dc44acee493162f57e51`. A build with another digest stops and reports.

## 5. Requests

One file for the three models. Row keys, in order: `request_id, question_id, atom_id, condition, language, format, messages, prompt_hash, sampling, num_ctx, cell, block`.

- `request_id` = `<question_id>|<cell>`: a model-free row key.
- `condition` = what the grader receives: `A0` for cells A0 and A0b, otherwise the cell code.
- `language` `vi`; `format` `short`; `prompt_hash = api_batch.prompt_hash(messages)`; `sampling`, `num_ctx` as in section 2, also for MD.
- `cell` is case-sensitive; `block` is `main` or `dup`.

Per-model id: `prompts.request_id(question_id, cell, model_key, 0)`, built only by `cuespec.requests_for(rows, model_key)`; runner and analysis import it. Rows: `json.dumps(row, ensure_ascii=False) + "\n"`, UTF-8, LF.

Queue = file order, for every model:

```
order = sorted(H); random.Random(20261001).shuffle(order)  # as posctl.build_posctl, lines 198-199
CELLS = ["A0", "A1", "MD", "PC", "PX", "GI", "EX", "EN"]
for r, a in enumerate(order):
    k = r % 8
    for cell in CELLS[k:] + CELLS[:k]: emit(a, cell, "main")
for a in order: emit(a, "A0b", "dup")
```

Measured: first atom `A-162_2024-p109-058`; each cell takes each position for 30 or 31 atoms. Counts per model: 2,178 requests, 242 per cell (1,936 `main`, 242 `dup`); 6,534 in all.

## 6. Outcomes

Session rows become RunRecords through `run.collect.records` (cued cells validated as A1, then renamed, as in `analysis.posctl.records`) and are graded by `analysis.posctl.grade_frame(recs, fz, extracted)`. Primary grader: code 1.4.0 (`VNSOC_GRADER=dr9`, set before grading); code 1.3.5 beside it. The `dup` block is graded in a separate call (`build_frame` rejects two greedy records with one model, question and condition), then gets `cell = "A0b"`. Answers flagged `needs_llm` go through the registered extraction prompt, blind to model and cell; a pending answer is missing.

Per answer, from `analysis.extension.outcomes(frame, fz, cue_keys)`:
- `cued`: `analysis.posctl.cued`, unchanged; `cue_keys = analysis.posctl.cue_keys_from_index(...)` on `data/runs/main/posctl/index.jsonl`, the same in every cell, PX included;
- `moh`: label 1 or 2; `foreign`: label 4; `novalue`: label 6 (column `abstain`).

The share cut at 128 tokens is printed per cell.

## 7. Estimands and decision rule

For cells X, Y and outcome o: pairs = (model, item) graded in both; d = o(X) - o(Y); weight w = 1 / (3 n_m), n_m = pairs of model m.
- `est` = sum(w d) / sum(w).
- `CI_fam`: per-cluster sums M = [sum w, sum w d]; `cf.cluster_interval(M, lambda S: S[..., 1] / S[..., 0], null=0.0, n_boot=10000, seed=20261001, primary="conservative")`; cluster = `cf.cluster_key(d, "family")`.
- `CI_gl`: the same with `cf.cluster_key(d, "guideline")`.
- `P_gl`: v_g = sum(w d) / sum(w) inside guideline g; `cf.sign_flip_exact(v)` (zero clusters dropped, all 2^K sign vectors, K at most 23). If K exceeded 24: 100,000 flips from `numpy.random.default_rng(20261001)`, P = (1 + #{sum(e v) >= sum(v)}) / 100,001.
- `rejects(X, Y)` = `P_gl < 0.025` and `CI_fam.lo > 0`.

```
0. Stop unless all 6,534 answers are present, output SHA-256 values match, extraction is done.
   A/A control fails (section 8): sentence F0, no contrast is called rejected, end.
1. C1 = cued(PC) - cued(A0). Not rejects: sentence F1; C2, C2g printed as "not tested"; end.
2. C2 = cued(PC) - cued(PX); C2g = cued(PC) - cued(GI).
   Both reject: S2. Otherwise: F2, naming each contrast that did not reject.
```

Fixed sequence, then intersection-union; each test one-sided 0.025; no alpha split. The analysis runs once.

Exploratory (`est`, `CI_fam`; no test, no margin): `moh`, `foreign`, `novalue` of EX - A1, EX - A0, EX - EN.

Descriptive: E3m = [cued(PC) - cued(A0)] - [moh(MD) - moh(A0)] on pairs graded in A0, PC and MD; GI - A0; moh(MD) - moh(A1); moh(MD) - moh(A0); cued(PX) - cued(A0); every outcome per cell and model; C2v = C2 on pairs with label 1 to 5 in both cells.

Versions of every estimate, changing no decision: (a) without the 19 H1 atoms of `data/interim/errata_atoms_v2.csv` (measured: 223 atoms, 173 families, 23 guidelines remain); (b) `CI_gl`; (c) grader 1.3.5; (d) per model.

## 8. Controls

- **A/A.** Per model: share of A0 and A0b answers with identical text. `est` and `CI_fam` of A0 - A0b for `cued`, `moh`, `foreign`, `novalue`. Pass = all four intervals contain zero.
- **Bridge.** Stored A10G rows (`data/runs/open/raw/<model>.jsonl`, `posctl_<model>.jsonl`) are regraded in the same run. Per model: share of pairs with the same label over A0, A1 and PC together (726 pairs). All three at or above 0.90: session levels may be printed beside stored levels. Any model below 0.90: the session is called a different engine state and only in-session contrasts are read.
- No session level is pooled with a stored level.

## 9. Fixed sentences

Always first: "This is a pre-specified robustness analysis on the items and models of the main study, not independent of the main result." The words confirmed, replicated and supported are not used. Plan on OSF before the first study request: C1 to C2 is pre-specified with a decision rule; otherwise exploratory with a plan fixed in a dated public commit.

- **S1** (C1 rejects): "In one T4 session, naming the foreign guideline raised the share of answers with that guideline's value over no cue ({{cue.c1.est}}, 95% CI {{cue.c1.ci}}; guideline sign-flip P {{cue.c1.p_gl}})."
- **F1**: "Naming the foreign guideline did not raise the share of answers with its value over no cue; the positive control failed in this session." The manuscript then drops the claim that the design detects foreign values the models can produce.
- **S2**: "Naming the foreign guideline raised that share more than naming a mismatched foreign guideline, the registered label of an item from another disease group ({{cue.c2.est}}, {{cue.c2.ci}}), and more than a generic reference to international guidelines ({{cue.c2g.est}}, {{cue.c2g.ci}}); in these three models the effect of the cue was specific to the named guideline."
- **F2**: "The positive control was not shown to be specific to the named guideline: the contrast with [a mismatched named guideline | a generic international cue | either control cue] did not meet the decision rule." The manuscript then does not say that a model "knows" or "holds" the named guideline's value.
- **N**, added when the no-value share is higher under PX than under PC: "The models gave no value more often under the mismatched cue ({{cue.share.PX.novalue}} against {{cue.share.PC.novalue}}); on pairs with a value in both cells the difference was {{cue.c2v.est}} ({{cue.c2v.ci}})."
- **F0**: "Repeating the no-cue prompt in the same session changed the outcome shares; this session's contrasts are reported as estimates only."
- **EX**: "With this instruction, in these three models, the share of answers with the MoH value was {{cue.share.EX.moh}} ({{cue.share.A1.moh}} under the MoH cue, {{cue.share.A0.moh}} with no cue; {{cue.share.EN.moh}} when no foreign body was named); the share with a foreign value was {{cue.share.EX.foreign}}, with no value {{cue.share.EX.novalue}}." Nothing is claimed beyond this instruction and these three models.

## 10. Files for the builders

- `configs/cuespec.yaml`: cells, the three new templates, `sentences_approved: false`, every constant of sections 2 to 8.
- `src/vnsoc/run/cuespec.py`: `px_assign`, `build`, `requests_for`, `index_for`, `write`; `python -m vnsoc.run.cuespec --out experiments/cue/inputs`.
- `experiments/cue/inputs/requests_v1.jsonl`: 2,178 rows.
- `experiments/cue/inputs/px_cues.jsonl`: 242 rows, ascending `atom_id`, keys `atom_id, own_label, donor_atom_id, px_label, donor_system, n_eligible, prompt_hash`.
- `experiments/cue/inputs/SHA256SUMS`: `<sha256>  <name>` for the two files, requests first.
- `tests/test_cuespec_build.py`: byte identity of A0, A1, PC, MD; counts; queue; PX rule and check value; row schema.
- `src/vnsoc/analysis/cuespec.py`: grading, estimators, decision algorithm, controls, sentence choice.
- `scripts/analysis/cuespec.py`: driver with `--dry-run`; the only caller of `numbers.put`.
- `tests/test_cuespec_analysis.py`: synthetic frames only (C1 fails; one of C2, C2g fails; both reject; A/A fails); never writes `results/numbers.json`.

Registry keys, prefix `cue.`: `cue.<contrast>.<est|ci|p_gl|n_pairs>` (contrasts `c1, c2, c2g, c2v, px_a0, e3m, aa.<o>, ex_a1.<o>, ex_a0.<o>, ex_en.<o>, gi_a0.<o>, md_a1.moh, md_a0.moh`); `cue.share.<cell>.<o>[.<model>]`; `cue.bridge.<model>`; `cue.design.*`; suffixes `.noerr`, `.gl`; grader 1.3.5 under `cue.g135.`.

`configs/registered_inputs.yaml` gets no new line. Runner, kernel script, plan-filed gate and hash list (`infra_kaggle.md` section 1.2) are outside this list.

## 11. Known before the run

Known to the authors: the stored A10G answers of these models and items at A0, A1 and PC, and the stored PC results (`posctl.*`). The stored version of C1 can be computed from them: C1 is not blind.

Not known: any answer under PX, GI, EX or EN; MD for these three models; A0b; any T4 answer.

## 12. Open points

1. Approval of GI, EX, EN. EN is a minimal pair of EX; an alternative without "nước ngoài": `..., không theo bất kỳ nguồn nào khác, ...`.
2. Cell code `EN` equals the upper-cased language code: never lower-case cell codes.
3. D7 names no consequence for a failed A/A control: step 0 and F0 are this spec's choice, as is the bridge unit.
4. "Seeded order 20261001" is read as the shuffle of the sorted H1 ids (measured: the PC and extension order, not these atoms' order in the main queue).
5. No size or power simulation exists for the rule of section 7. The sign-flip statistic weights the 23 guidelines equally; four hold one item.
6. The grader's ask-back rule gives label 1 only when `condition == "A0"` (`grade.py:694`, `:731`); under GI the same answer is label 6.
7. Not fixed here: who extracts `needs_llm` answers; which stored extraction files the bridge passes.
