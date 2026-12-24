# Cue session: fixed design (experiment id `cue`)

AI-written, 23 December 2026; sections 6 to 10 and 12 revised by an AI agent on 24 December 2026 (section 13). No person has checked this file. Design only; nothing was run. D1 to D9 are taken as given. "Measured" = computed from frozen and registered files on the day named; no model output was read.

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

Three cases, as the code treats them:
- **Cut-off answer** (decision D104: a reply without an error that carries no stop reason). The runner sends the request again, up to its limit of tries. If the last try is still cut off, that row is the answer in use: it is kept and graded like every other answer, as in the registered extension analysis. The number of such answers is printed per model and cell (`cut_off_counts`); no decision reads it.
- **Missing answer** (no reply without an error, or a run error). The answer has no label, the session is not complete, and step 0 of section 7 stops the analysis before any estimate.
- **Extraction.** An answer flagged `needs_llm` waits for the registered extraction prompt under an id that shows neither model nor cell; the same answer text to the same question gets the same id. While one waits, the run stops before any estimate and before any outcome frame is written. An extraction that returns nothing gives label 6 (no value), as in the main analysis.

## 7. Estimands and decision rule

For cells X, Y and outcome o: pairs = (model, item) graded in both; d = o(X) - o(Y); weight w = 1 / (3 n_m), n_m = pairs of model m.
- `est` = sum(w d) / sum(w).
- `CI_fam`: per-cluster sums M = [sum w, sum w d]; `cf.cluster_interval(M, lambda S: S[..., 1] / S[..., 0], null=0.0, n_boot=10000, seed=20261001, primary="conservative")`, two-sided level 0.95; cluster = `cf.cluster_key(d, "family")`.
- `CI_gl`: the same with `cf.cluster_key(d, "guideline")`.
- `P_gl`: v_g = sum(w d) / sum(w) inside guideline g; `cf.sign_flip_exact(v)` (zero clusters dropped, all 2^K sign vectors, K at most 23). If K exceeded 24: 100,000 flips from `numpy.random.default_rng(20261001)`, P = (1 + #{sum(e v) >= sum(v)}) / 100,001.

### 7.1 The rule

**Configured rule: three conditions.** `rejects(X, Y)` is true when all three hold:
1. `P_gl < 0.025`;
2. `CI_fam.lo > 0`;
3. `CI_gl.lo > 0`.

Every inequality is strict. The test is one-sided. An interval that cannot be computed has no lower limit above zero. Condition 3 is asked for by `configs/cuespec.yaml` `analysis.require_guideline_interval: true`. That value is an AI recommendation of 24 December 2026 and waits for the author (section 12, decision A). The code holds no copy of it: `vnsoc.analysis.cuespec.decision_config` reads the file on every call, and `estimate` returns `rejects` and the three `rule_parts`.

**Alternative: two conditions.** With `require_guideline_interval: false` a contrast rejects when conditions 1 and 2 hold. This was the rule of this spec on 23 December 2026.

Why the two rules differ (finding A.1 of `cue_analysis_verify.md`). Condition 1 tests that the guideline means are symmetric about zero, whatever the dependence inside a guideline. Condition 2 tests the item-weighted mean when families are independent. When the guidelines differ in sign and the answers of one guideline share a component, the first rejects often and the second is too narrow at the same time. The two-condition rule keeps the one-sided error at 0.025 when the true difference is 0 in every guideline; the simulation below shows where it does not. Condition 3 is the interval for the item-weighted mean with guidelines as clusters.

### 7.2 Simulated error rates and power of both rules

Design simulation on the cluster structure of the 242 H1 items; no model output is read. The text between the markers is written from `results/cue/design_sim.json` by `scripts/analysis/cuespec_design_sim.py --fill` and is not typed by hand. In these texts one simulated contrast is called a run.

<!-- BEGIN design_sim:run (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
- Size scenarios: 3000 runs each. Monte Carlo standard error of a true rate of 0.025: 0.0029. Limit = 0.025 + 2 standard errors = 0.0307.
- Power scenarios: 1000 runs each. Monte Carlo standard error of a rate near 0.5: 0.0158.
- A/A scenarios: 1000 runs each. Monte Carlo standard error of a rate near 0.05: 0.0069; near 0.15: 0.0113.
- Bootstrap resamples per interval: 10000 (seed 20261001), as registered. Run of 2026-12-24T20:24:55+07:00, 2898 s on 4 worker process(es).
- Checked against the registered functions: 75 runs, all equal bit for bit.
- Numbers: `results/cue/design_sim.json`; full report: `review/method_upgrade_2026-12-23/cue_design_sim.md`; script: `scripts/analysis/cuespec_design_sim.py`.
<!-- END design_sim:run -->

What was simulated:

<!-- BEGIN design_sim:model (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
- Real cluster structure of the H1 set: 242 items, 191 conflict families, 23 guidelines with [49, 24, 21, 17, 16, 15, 15, 14, 12, 12, 8, 7, 5, 5, 4, 4, 4, 3, 3, 1, 1, 1, 1] items; 9 families hold items of more than one guideline. 3 models, so 726 paired differences per contrast.
- One run = one simulated contrast: d in {-1, 0, +1} per (model, item). P(d != 0) is the discordance rate. P(d = +1) - P(d = -1) is the true difference.
- Dependence: one standard normal latent value per pair with two thresholds. `share_gl` is the share of its variance that all pairs of a guideline have in common. Set `plain`: nothing else is shared. Set `nested`: also a family share of 0.1 and an item share of 0.3 (the three models answer one item alike).
- Unequal guideline effects (sets `het1`, `het5`): the item-weighted true difference is exactly 0, but the guidelines differ. `het1`: the 1 largest guideline(s) at -0.10, all the others at the positive value that makes the item-weighted mean 0. `het5`: the 5 largest guideline(s) at -0.15, all the others at the positive value that makes the item-weighted mean 0. Discordance 0.20. With `share_gl` 0 the pairs are independent; with `share_gl` above 0 the pairs of a guideline share a component.
- Scenario names: `size.<set>.d<discordance x 100>.gl<share_gl x 10>`; a power scenario ends with `.e<true difference x 100>`.
- A/A control: each (model, item) pair: answer class at A0 drawn independently with the shares below; the answer of A0b is the same answer, drawn again from the same shares with probability q. Shares of the answer classes (design values, not estimates of any model): moh 0.40, foreign_cued 0.10, foreign 0.10, other_value 0.25, no_value 0.15. Outcomes: `cued` = foreign_cued; `moh` = moh; `foreign` = foreign_cued or foreign; `novalue` = no_value. Every outcome has a true difference of 0 and the changes are independent across pairs.
<!-- END design_sim:model -->

Size (item-weighted true difference 0). `Limit` = 0.025 + 2 Monte Carlo standard errors of a true rate of 0.025.

<!-- BEGIN design_sim:size_summary (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
- **Two-condition rule** (the alternative; not the rule in `configs/cuespec.yaml`): the rejection rate was at or below the limit in 18 of 24 size scenarios and ABOVE the limit in 6: `size.het1.d20.gl01` (0.0533), `size.het1.d20.gl02` (0.0427), `size.het1.d20.gl03` (0.0523), `size.het5.d20.gl01` (0.1077), `size.het5.d20.gl02` (0.1650), `size.het5.d20.gl03` (0.1990). There this rule does not keep the one-sided error at the nominal level. Largest rate 0.1990 (Monte Carlo standard error 0.0073) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025.
- **Three-condition rule** (the rule in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): the rejection rate was at or below the limit in 24 of 24 size scenarios. Largest rate 0.0173 (Monte Carlo standard error 0.0024) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025. This describes the scenarios that were run; it is not a proof for other nulls.
- **Two-condition rule**: the rejection rate was at or below the limit in 0 of 6 scenarios with unequal effects and a shared guideline component and ABOVE the limit in 6: `size.het1.d20.gl01` (0.0533), `size.het1.d20.gl02` (0.0427), `size.het1.d20.gl03` (0.0523), `size.het5.d20.gl01` (0.1077), `size.het5.d20.gl02` (0.1650), `size.het5.d20.gl03` (0.1990). There this rule does not keep the one-sided error at the nominal level. Largest rate 0.1990 (Monte Carlo standard error 0.0073) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025.
- **Three-condition rule**: the rejection rate was at or below the limit in 6 of 6 scenarios with unequal effects and a shared guideline component. Largest rate 0.0173 (Monte Carlo standard error 0.0024) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025. This describes the scenarios that were run; it is not a proof for other nulls.
<!-- END design_sim:size_summary -->

<!-- BEGIN design_sim:size_table (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
| Scenario | Runs | Limit | Two-condition rule: rate (SE) | At or below the limit | Three-condition rule: rate (SE) | At or below the limit |
| --- | --- | --- | --- | --- | --- | --- |
| `size.plain.d10.gl00` | 3000 | 0.0307 | 0.0047 (0.0012) | yes | 0.0037 (0.0011) | yes |
| `size.plain.d10.gl01` | 3000 | 0.0307 | 0.0213 (0.0026) | yes | 0.0100 (0.0018) | yes |
| `size.plain.d10.gl02` | 3000 | 0.0307 | 0.0157 (0.0023) | yes | 0.0057 (0.0014) | yes |
| `size.plain.d10.gl03` | 3000 | 0.0307 | 0.0237 (0.0028) | yes | 0.0093 (0.0018) | yes |
| `size.plain.d20.gl00` | 3000 | 0.0307 | 0.0077 (0.0016) | yes | 0.0057 (0.0014) | yes |
| `size.plain.d20.gl01` | 3000 | 0.0307 | 0.0187 (0.0025) | yes | 0.0080 (0.0016) | yes |
| `size.plain.d20.gl02` | 3000 | 0.0307 | 0.0240 (0.0028) | yes | 0.0080 (0.0016) | yes |
| `size.plain.d20.gl03` | 3000 | 0.0307 | 0.0197 (0.0025) | yes | 0.0073 (0.0016) | yes |
| `size.nested.d10.gl00` | 3000 | 0.0307 | 0.0110 (0.0019) | yes | 0.0080 (0.0016) | yes |
| `size.nested.d10.gl01` | 3000 | 0.0307 | 0.0177 (0.0024) | yes | 0.0120 (0.0020) | yes |
| `size.nested.d10.gl02` | 3000 | 0.0307 | 0.0163 (0.0023) | yes | 0.0060 (0.0014) | yes |
| `size.nested.d10.gl03` | 3000 | 0.0307 | 0.0213 (0.0026) | yes | 0.0087 (0.0017) | yes |
| `size.nested.d20.gl00` | 3000 | 0.0307 | 0.0070 (0.0015) | yes | 0.0050 (0.0013) | yes |
| `size.nested.d20.gl01` | 3000 | 0.0307 | 0.0130 (0.0021) | yes | 0.0053 (0.0013) | yes |
| `size.nested.d20.gl02` | 3000 | 0.0307 | 0.0170 (0.0024) | yes | 0.0070 (0.0015) | yes |
| `size.nested.d20.gl03` | 3000 | 0.0307 | 0.0207 (0.0026) | yes | 0.0093 (0.0018) | yes |
| `size.het1.d20.gl00` | 3000 | 0.0307 | 0.0150 (0.0022) | yes | 0.0020 (0.0008) | yes |
| `size.het5.d20.gl00` | 3000 | 0.0307 | 0.0063 (0.0014) | yes | 0.0000 (0.0000) | yes |
| `size.het1.d20.gl01` | 3000 | 0.0307 | 0.0533 (0.0041) | NO | 0.0167 (0.0023) | yes |
| `size.het1.d20.gl02` | 3000 | 0.0307 | 0.0427 (0.0037) | NO | 0.0143 (0.0022) | yes |
| `size.het1.d20.gl03` | 3000 | 0.0307 | 0.0523 (0.0041) | NO | 0.0150 (0.0022) | yes |
| `size.het5.d20.gl01` | 3000 | 0.0307 | 0.1077 (0.0057) | NO | 0.0030 (0.0010) | yes |
| `size.het5.d20.gl02` | 3000 | 0.0307 | 0.1650 (0.0068) | NO | 0.0120 (0.0020) | yes |
| `size.het5.d20.gl03` | 3000 | 0.0307 | 0.1990 (0.0073) | NO | 0.0173 (0.0024) | yes |
<!-- END design_sim:size_table -->

Each condition alone, for every scenario, is in `review/method_upgrade_2026-12-23/cue_design_sim.md`. The guideline interval alone is above the limit in some scenarios there: alone it is not a test with a guaranteed level, and in the three-condition rule it is one condition of three.

Power:

<!-- BEGIN design_sim:power_summary (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
- **Two-condition rule** (the alternative; not the rule in `configs/cuespec.yaml`): power between 0.077 in `power.nested.d20.gl01.e03` (discordance 0.20, guideline share 0.1, family and item components, true difference 0.03) and 0.983 in `power.plain.d10.gl00.e08` (discordance 0.10, guideline share 0.0, true difference 0.08), over the power scenarios whose power is not fixed by construction (42 of 48).
- **Three-condition rule** (the rule in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): power between 0.032 in `power.plain.d20.gl03.e03` (discordance 0.20, guideline share 0.3, true difference 0.03) and 0.983 in `power.plain.d10.gl00.e08` (discordance 0.10, guideline share 0.0, true difference 0.08), over the power scenarios whose power is not fixed by construction (42 of 48).
- The three-condition rule rejects only where the two-condition rule rejects, so its power is never higher. Largest difference 0.212 in `power.plain.d20.gl03.e10` (discordance 0.20, guideline share 0.3, true difference 0.10): 0.538 against 0.326. Median difference over these scenarios 0.067; no difference in 3 of 42.
<!-- END design_sim:power_summary -->

<!-- BEGIN design_sim:power_table (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
| Scenario | Runs | Two-condition rule: power (SE) | Three-condition rule: power (SE) |
| --- | --- | --- | --- |
| `power.plain.d10.gl00.e03` | 1000 | 0.349 (0.015) | 0.321 (0.015) |
| `power.plain.d10.gl00.e05` | 1000 | 0.744 (0.014) | 0.741 (0.014) |
| `power.plain.d10.gl00.e08` | 1000 | 0.983 (0.004) | 0.983 (0.004) |
| `power.plain.d10.gl00.e10` (a) | 1000 | 1.000 (0.000) | 1.000 (0.000) |
| `power.plain.d10.gl01.e03` | 1000 | 0.239 (0.013) | 0.146 (0.011) |
| `power.plain.d10.gl01.e05` | 1000 | 0.560 (0.016) | 0.426 (0.016) |
| `power.plain.d10.gl01.e08` | 1000 | 0.949 (0.007) | 0.926 (0.008) |
| `power.plain.d10.gl01.e10` (a) | 1000 | 1.000 (0.000) | 0.999 (0.001) |
| `power.plain.d10.gl02.e03` | 1000 | 0.211 (0.013) | 0.121 (0.010) |
| `power.plain.d10.gl02.e05` | 1000 | 0.468 (0.016) | 0.306 (0.015) |
| `power.plain.d10.gl02.e08` | 1000 | 0.918 (0.009) | 0.819 (0.012) |
| `power.plain.d10.gl02.e10` (a) | 1000 | 1.000 (0.000) | 0.995 (0.002) |
| `power.plain.d10.gl03.e03` | 1000 | 0.136 (0.011) | 0.070 (0.008) |
| `power.plain.d10.gl03.e05` | 1000 | 0.377 (0.015) | 0.220 (0.013) |
| `power.plain.d10.gl03.e08` | 1000 | 0.876 (0.010) | 0.689 (0.015) |
| `power.plain.d10.gl03.e10` (a) | 1000 | 1.000 (0.000) | 0.971 (0.005) |
| `power.plain.d20.gl00.e03` | 1000 | 0.164 (0.012) | 0.132 (0.011) |
| `power.plain.d20.gl00.e05` | 1000 | 0.427 (0.016) | 0.409 (0.016) |
| `power.plain.d20.gl00.e08` | 1000 | 0.811 (0.012) | 0.809 (0.012) |
| `power.plain.d20.gl00.e10` | 1000 | 0.918 (0.009) | 0.918 (0.009) |
| `power.plain.d20.gl01.e03` | 1000 | 0.112 (0.010) | 0.061 (0.008) |
| `power.plain.d20.gl01.e05` | 1000 | 0.223 (0.013) | 0.142 (0.011) |
| `power.plain.d20.gl01.e08` | 1000 | 0.579 (0.016) | 0.433 (0.016) |
| `power.plain.d20.gl01.e10` | 1000 | 0.807 (0.012) | 0.679 (0.015) |
| `power.plain.d20.gl02.e03` | 1000 | 0.087 (0.009) | 0.041 (0.006) |
| `power.plain.d20.gl02.e05` | 1000 | 0.199 (0.013) | 0.114 (0.010) |
| `power.plain.d20.gl02.e08` | 1000 | 0.443 (0.016) | 0.262 (0.014) |
| `power.plain.d20.gl02.e10` | 1000 | 0.635 (0.015) | 0.445 (0.016) |
| `power.plain.d20.gl03.e03` | 1000 | 0.088 (0.009) | 0.032 (0.006) |
| `power.plain.d20.gl03.e05` | 1000 | 0.162 (0.012) | 0.084 (0.009) |
| `power.plain.d20.gl03.e08` | 1000 | 0.359 (0.015) | 0.213 (0.013) |
| `power.plain.d20.gl03.e10` | 1000 | 0.538 (0.016) | 0.326 (0.015) |
| `power.nested.d10.gl00.e03` | 1000 | 0.252 (0.014) | 0.224 (0.013) |
| `power.nested.d10.gl00.e05` | 1000 | 0.670 (0.015) | 0.652 (0.015) |
| `power.nested.d10.gl00.e08` | 1000 | 0.962 (0.006) | 0.962 (0.006) |
| `power.nested.d10.gl00.e10` (a) | 1000 | 1.000 (0.000) | 1.000 (0.000) |
| `power.nested.d10.gl01.e03` | 1000 | 0.183 (0.012) | 0.116 (0.010) |
| `power.nested.d10.gl01.e05` | 1000 | 0.507 (0.016) | 0.399 (0.015) |
| `power.nested.d10.gl01.e08` | 1000 | 0.920 (0.009) | 0.886 (0.010) |
| `power.nested.d10.gl01.e10` (a) | 1000 | 1.000 (0.000) | 1.000 (0.000) |
| `power.nested.d20.gl00.e03` | 1000 | 0.095 (0.009) | 0.077 (0.008) |
| `power.nested.d20.gl00.e05` | 1000 | 0.286 (0.014) | 0.261 (0.014) |
| `power.nested.d20.gl00.e08` | 1000 | 0.639 (0.015) | 0.628 (0.015) |
| `power.nested.d20.gl00.e10` | 1000 | 0.833 (0.012) | 0.829 (0.012) |
| `power.nested.d20.gl01.e03` | 1000 | 0.077 (0.008) | 0.034 (0.006) |
| `power.nested.d20.gl01.e05` | 1000 | 0.199 (0.013) | 0.126 (0.010) |
| `power.nested.d20.gl01.e08` | 1000 | 0.499 (0.016) | 0.380 (0.015) |
| `power.nested.d20.gl01.e10` | 1000 | 0.694 (0.015) | 0.562 (0.016) |

(a) Scenarios in which the true difference equals the discordance rate (6 of 48): no pair is -1, every non-zero pair is +1, and the power is 1 by construction. They carry no information about the rule.
<!-- END design_sim:power_table -->

The sentence "specific to the named guideline" needs C2 and C2g together; its probability is at most the smaller of the two single powers and was not simulated. The true differences, discordance rates and variance shares are design values, not estimates.

### 7.3 Sequence

```
0. Stop (NOT READY, no estimate) unless all 6,534 answers are present with a grader label, the output
   SHA-256 values match and no answer waits for the extraction prompt.
   The sequence is read only under a plan record dated before the first study request (section 9).
   Otherwise every contrast of the sequence is "estimate only" and no sentence of the sequence applies.
   A/A control fails (section 8): sentence F0; C1, C2, C2g are "estimate only"; end.
1. C1 = cued(PC) - cued(A0). Does not reject: sentence F1; C2, C2g printed as "not tested"; end.
2. C2 = cued(PC) - cued(PX); C2g = cued(PC) - cued(GI).
   Both reject: S2. Otherwise: F2, naming the contrast that did not reject (or "either control cue").
```

Fixed sequence, then intersection-union; each test one-sided 0.025; no alpha split. `P_gl` is never computed for a contrast that is not tested. The analysis runs once: a second run needs `--rerun "reason"`, and the reason is kept in the results file.

### 7.4 Exploratory, descriptive, versions

Exploratory (`est`, `CI_fam`; no test, no margin): `moh`, `foreign`, `novalue` of EX - A1, EX - A0, EX - EN.

Descriptive: E3m = [cued(PC) - cued(A0)] - [moh(MD) - moh(A0)] on pairs graded in A0, PC and MD; GI - A0; moh(MD) - moh(A1); moh(MD) - moh(A0); cued(PX) - cued(A0); every outcome per cell and model; C2v = C2 on pairs with label 1 to 5 in both cells.

Descriptive, added on 24 December 2026 (finding A.8; no P value, no decision):
- Two counts of the PX labels (`px_label_flags`). `n_multi_group`: PX rows whose label is the registered PC label of items in more than one disease group. `n_shared_group`: items whose PX label is the registered PC label of another item that shares a disease group with the item. Measured on the committed `px_cues.jsonl` on 24 December 2026: 87 rows and 10 items of 242.
- C2 split by the first flag (`px_split`): `est` and `CI_fam` of C2 on the items without, and on the items with, a PX label of more than one disease group.
- The number of cut-off answers in use per model and cell (section 6).

Versions of every estimate, changing no decision: (a) without the 19 H1 atoms of `data/interim/errata_atoms_v2.csv` (measured: 223 atoms, 173 families, 23 guidelines remain); (b) `CI_gl`; (c) grader 1.3.5; (d) per model. A version never tests a contrast that the primary sequence did not test.

## 8. Controls

Order: controls first. The A/A control is read before any contrast is tested; the gate C1 is the positive control of the session and is tested before C2 and C2g; the bridge is computed in the same run and decides only whether session levels may be printed beside stored levels.

- **A/A.** Per model: share of A0 and A0b answers with identical text. `est` and `CI_fam` of A0 - A0b for `cued`, `moh`, `foreign`, `novalue`, each interval at the two-sided level `controls.aa.level` of `configs/cuespec.yaml`. Configured level: 0.9875 (1 - 0.05/4: at nominal coverage at most 0.05 of sessions with nothing wrong have one of the four intervals outside zero). Alternative: 0.95, the level of every other interval and the rule of this spec on 23 December 2026. No other value is accepted. The value is an AI recommendation that waits for the author (section 12, decision B). Pass = all four intervals contain zero (lower limit <= 0 <= upper limit; an interval that cannot be computed fails). Fail: sentence F0, no contrast is tested, C1, C2 and C2g are reported as estimates only. The level of every other interval stays 0.95.

  Simulated share of sessions with nothing wrong (repeat noise only) in which the control fails, at both levels (written from `results/cue/design_sim.json`; model in section 7.2; q = probability that an answer of the duplicate block is drawn again from the same answer shares):

<!-- BEGIN design_sim:aa_summary (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
- **Four intervals at level 0.95** (the alternative; not the level in `configs/cuespec.yaml`): share of simulated sessions with repeat noise only in which the control failed: q = 0.02: 0.120 (Monte Carlo standard error 0.010); q = 0.05: 0.162 (Monte Carlo standard error 0.012); q = 0.20: 0.130 (Monte Carlo standard error 0.011).
- **Four intervals at level 0.9875** (the level in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): share of simulated sessions with repeat noise only in which the control failed: q = 0.02: 0.011 (Monte Carlo standard error 0.003); q = 0.05: 0.032 (Monte Carlo standard error 0.006); q = 0.20: 0.039 (Monte Carlo standard error 0.006).
<!-- END design_sim:aa_summary -->

<!-- BEGIN design_sim:aa_table (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
| q | Runs | Share of pairs whose answer class changed | Control fails, four intervals at 0.95: rate (SE) | Control fails, four intervals at 0.9875: rate (SE) | Single outcomes outside zero at 0.95 (cued, moh, foreign, novalue) | Single outcomes outside zero at 0.9875 (cued, moh, foreign, novalue) |
| --- | --- | --- | --- | --- | --- | --- |
| 0.02 | 1000 | 0.015 | 0.120 (0.010) | 0.011 (0.003) | 0.020, 0.037, 0.054, 0.026 | 0.000, 0.006, 0.004, 0.001 |
| 0.05 | 1000 | 0.036 | 0.162 (0.012) | 0.032 (0.006) | 0.052, 0.056, 0.053, 0.033 | 0.003, 0.015, 0.015, 0.004 |
| 0.20 | 1000 | 0.147 | 0.130 (0.011) | 0.039 (0.006) | 0.044, 0.034, 0.036, 0.042 | 0.011, 0.008, 0.011, 0.014 |
<!-- END design_sim:aa_table -->

- **Positive control.** C1 = cued(PC) - cued(A0) under the rule of section 7. If it does not reject: sentence F1, C2 and C2g are not tested, and the manuscript drops the claim that the design detects foreign values the models can produce.
- **Bridge.** Stored A10G rows (`data/runs/open/raw/<model>.jsonl`, `posctl_<model>.jsonl`) are regraded in the same run. Per model: share of the session's (item, cell) pairs over A0, A1 and PC (726 pairs) whose label equals the label of the stored answer. Every session pair counts: a pair with a missing label on either side, or with no stored row, counts as different, and a model with a session pair that has no stored row is never at or above the threshold (finding A.7). All three models at or above 0.90: session levels may be printed beside stored levels. Any model below 0.90: the session is called a different engine state and only in-session contrasts are read. The bridge changes no decision of section 7.
- No session level is pooled with a stored level.

## 9. Fixed sentences and wording states

The sentences below are the strings of `src/vnsoc/analysis/cuespec.py`, copied by code on 24 December 2026; `tests/test_cuespec_analysis.py` compares them with this section. `{{key|en}}` is a registry placeholder printed in the English number format (finding A.11); sentence N prints its two shares on the 0-1 scale of the difference beside them (keys ending in `.prop`). No sentence holds a result typed by hand. The words confirmed, replicated and supported are not used.

**Wording states (D8; function `wording`).** The time of the plan record (`filed_at` of an OSF deposit, `committed_at` of a commit) is compared with the time of the first study request. The analysis reads that time from the three `<model>.stats.json` files of the runner (the earliest `first_request_at`); a hand-typed time is refused in the real folders.

| State | When | First sentence | Sequence C1 to C2 |
| --- | --- | --- | --- |
| `prespecified` | an OSF deposit earlier than the first study request | LEAD | read. "The C1 to C2 sequence is reported as pre-specified with a decision rule: the plan was deposited on OSF before the first study request." |
| `exploratory_plan` | a commit record earlier than the first study request, or any earlier record under the switch `--exploratory` | LEAD | read. "The C1 to C2 sequence is reported as exploratory, with a plan fixed in a dated public commit." |
| `exploratory_late_plan` | a record that is not earlier than the first study request, or the time of the record or of the first request is not given (a stats file of the runner holds no dated first request or carries `first_request_at_note`; in the real folders an absent stats file stops the run) | LEAD_NO_PLAN | not read: C1, C2, C2g are "estimate only" and none of S1, F1, S2, F2, F0 is printed. "The plan record is not shown to be earlier than the first study request. Every output of this run is exploratory." |
| `exploratory_no_plan` | no plan record (the run then needs `--exploratory`) | LEAD_NO_PLAN | not read, as above. "No plan record exists. Every output of this run is exploratory." |

Registry keys are written (`--put`) only in the first two states. In the real folders the record must also pass the gate of the runner and carry every binding (plan text with SHA-256, SHA-256 of the request file, of the PX assignment and of `configs/cuespec.yaml`); otherwise the run is NOT READY.

- **LEAD**: "This is a pre-specified robustness analysis on the items and models of the main study, not independent of the main result."
- **LEAD_NO_PLAN**: "This is an exploratory analysis on the items and models of the main study, not independent of the main result."
- **S1** (C1 rejects): "In one T4 session, naming the foreign guideline raised the share of answers with that guideline's value over no cue ({{cue.c1.est|en}}, 95% CI {{cue.c1.ci|en}}; guideline sign-flip P {{cue.c1.p_gl|en}})."
- **F1** (C1 does not reject): "Naming the foreign guideline did not raise the share of answers with its value over no cue; the positive control failed in this session." The manuscript then drops the claim that the design detects foreign values the models can produce.
- **S2** (C1, C2 and C2g reject): "Naming the foreign guideline raised that share more than naming a mismatched foreign guideline, the registered label of an item from another disease group ({{cue.c2.est|en}}, {{cue.c2.ci|en}}), and more than a generic reference to international guidelines ({{cue.c2g.est|en}}, {{cue.c2g.ci|en}}); in these three models the effect of the cue was specific to the named guideline."
- **F2** (C1 rejects; C2 or C2g does not): "The positive control was not shown to be specific to the named guideline: the contrast with [a mismatched named guideline | a generic international cue | either control cue] did not meet the decision rule." The manuscript then does not say that a model "knows" or "holds" the named guideline's value.
- **N**, added in every state when the no-value share is higher under PX than under PC: "The models gave no value more often under the mismatched cue ({{cue.share.PX.novalue.prop|en}} against {{cue.share.PC.novalue.prop|en}}); on pairs with a value in both cells the difference was {{cue.c2v.est|en}} ({{cue.c2v.ci|en}})."
- **F0** (the A/A control fails): "Repeating the no-cue prompt in the same session changed the outcome shares; this session's contrasts are reported as estimates only."
- **EX** (always): "With this instruction, in these three models, the share of answers with the MoH value was {{cue.share.EX.moh|en}} ({{cue.share.A1.moh|en}} under the MoH cue, {{cue.share.A0.moh|en}} with no cue; {{cue.share.EN.moh|en}} when no foreign body was named); the share with a foreign value was {{cue.share.EX.foreign|en}}, with no value {{cue.share.EX.novalue|en}}." Nothing is claimed beyond this instruction and these three models.
- **Bridge**, one of the two: "Label agreement with the stored A10G answers was at or above the threshold for every model: session levels may be printed beside stored levels. No level is pooled." or "Label agreement with the stored A10G answers was below the threshold for at least one model: the session is a different engine state and only in-session contrasts are read."

Order of the sentences of one run: the first sentence; then, when the sequence is read, exactly one of F0, F1, S1 with S2, S1 with F2; then N when it applies; then EX.

## 10. Files for the builders

- `configs/cuespec.yaml`: cells, the three new templates, `sentences_approved: false`, every constant of sections 2 to 8.
- `src/vnsoc/run/cuespec.py`: `px_assign`, `build`, `requests_for`, `index_for`, `write`; `python -m vnsoc.run.cuespec --out experiments/cue/inputs`.
- `experiments/cue/inputs/requests_v1.jsonl`: 2,178 rows.
- `experiments/cue/inputs/px_cues.jsonl`: 242 rows, ascending `atom_id`, keys `atom_id, own_label, donor_atom_id, px_label, donor_system, n_eligible, prompt_hash`.
- `experiments/cue/inputs/SHA256SUMS`: `<sha256>  <name>` for the two files, requests first.
- `tests/test_cuespec_build.py`: byte identity of A0, A1, PC, MD; counts; queue; PX rule and check value; row schema.
- `src/vnsoc/analysis/cuespec.py`: grading, estimators, decision algorithm, controls, sentence choice.
- `scripts/analysis/cuespec.py`: driver with `--dry-run`; the caller of `numbers.put` for the keys of the session. Its sub-command `file` is the author's command that writes the plan record.
- `scripts/analysis/cuespec_design_sim.py`: design simulation of both rules and of the A/A control; with `--put` it writes the keys `cue.design.*` (finding A.12); `--fill` writes the marked blocks of this file and of the plan text.
- `experiments/cue/plan_v1.md`: the plan text for the deposit (draft of 24 December 2026).
- `tests/test_cuespec_analysis.py`: synthetic frames only (C1 fails; one of C2, C2g fails; both reject; A/A fails); never writes `results/numbers.json`.

Registry keys, prefix `cue.` (written by the driver with `--put`; `<contrast>` is one of `c1, c2, c2g, c2v, px_a0, e3m, aa.<o>, ex_a1.<o>, ex_a0.<o>, ex_en.<o>, gi_a0.<o>, md_a1.moh, md_a0.moh`; `<o>` is an outcome):
- run: `cue.status`, `cue.n_items`, `cue.n_answers`, `cue.rule.conditions`, `cue.sequence.step`, `cue.sequence.sentences`, `cue.sequence.specific`, `cue.<c1|c2|c2g>.decision`;
- contrasts: `cue.<contrast>.<est|ci|n_pairs>`, `cue.<contrast>.ci.gl`, and for `c1, c2, c2g` also `cue.<contrast>.p_gl` (the P value, or the text "not tested");
- A/A control: `cue.aa.passed`, `cue.aa.level`, `cue.aa.identical.<model>`;
- shares: `cue.share.<cell>.<o|cut>`, `cue.share.<cell>.<o|cut>.ci`, `cue.share.<cell>.<o|cut>.<model>`, and for sentence N `cue.share.PX.novalue.prop` and `cue.share.PC.novalue.prop`;
- PX labels: `cue.px.n_multi_group`, `cue.px.n_shared_group`; C2 split: `cue.c2.<est|ci|n_pairs>.<single|multi>`;
- cut-off answers in use: `cue.cutoff.<model>` (all cells) and `cue.cutoff.<model>.<cell>`;
- bridge: `cue.bridge.<model>`, `cue.bridge.same_state`;
- versions: per model `cue.<contrast>.<est|ci>.<model>`; without the errata atoms the suffix `.noerr` and `cue.n_items.noerr`; grader 1.3.5 under `cue.g135.` (contrasts, `cue.g135.share.<cell>.<o>`, `cue.g135.bridge.<model>`, `cue.g135.bridge.same_state`);
- design simulation (written by `scripts/analysis/cuespec_design_sim.py --put`, not by the driver): `cue.design.rule`, `cue.design.n_size`, `cue.design.n_power`, `cue.design.<two|three>.size_max`, `cue.design.<two|three>.size_within`, `cue.design.<two|three>.<scenario>`, `cue.design.aa.l<95|9875>.q<02|05|20>`.

`configs/registered_inputs.yaml` gets no new line. Runner, kernel script, plan-filed gate and hash list (`infra_kaggle.md` section 1.2) are outside this list.

## 11. Known before the run

Known to the authors: the stored A10G answers of these models and items at A0, A1 and PC, and the stored PC results (`posctl.*`). The stored version of C1 can be computed from them: C1 is not blind.

Not known: any answer under PX, GI, EX or EN; MD for these three models; A0b; any T4 answer.

## 12. Open points for the author

### 12.1 Two decisions before the plan is filed

Both values are in `configs/cuespec.yaml`; each option is a change of one line. The SHA-256 of that file is part of the plan record, so both are decided before the record is written. After a change: `scripts/analysis/cuespec_design_sim.py --refresh`, then `--fill` on this file and on the plan text (the simulated numbers do not change, only which option is called configured).

**Decision A: three-condition rule or two-condition rule (`analysis.require_guideline_interval`).**

- Option A1, `true` (configured now): conditions 1, 2 and 3 of section 7.1.
- Option A2, `false`: conditions 1 and 2. The plan and the limitations then carry this sentence: "The rule keeps the one-sided error at 0.025 when the true difference is 0 in every guideline. It is not shown to keep it when only the item-weighted mean is 0 or below, guidelines differ in sign and answers inside a guideline are dependent." with the largest simulated rate of the two-condition rule from the lines below.

Numbers of both options (written from `results/cue/design_sim.json`):

<!-- BEGIN design_sim:size_summary (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
- **Two-condition rule** (the alternative; not the rule in `configs/cuespec.yaml`): the rejection rate was at or below the limit in 18 of 24 size scenarios and ABOVE the limit in 6: `size.het1.d20.gl01` (0.0533), `size.het1.d20.gl02` (0.0427), `size.het1.d20.gl03` (0.0523), `size.het5.d20.gl01` (0.1077), `size.het5.d20.gl02` (0.1650), `size.het5.d20.gl03` (0.1990). There this rule does not keep the one-sided error at the nominal level. Largest rate 0.1990 (Monte Carlo standard error 0.0073) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025.
- **Three-condition rule** (the rule in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): the rejection rate was at or below the limit in 24 of 24 size scenarios. Largest rate 0.0173 (Monte Carlo standard error 0.0024) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025. This describes the scenarios that were run; it is not a proof for other nulls.
- **Two-condition rule**: the rejection rate was at or below the limit in 0 of 6 scenarios with unequal effects and a shared guideline component and ABOVE the limit in 6: `size.het1.d20.gl01` (0.0533), `size.het1.d20.gl02` (0.0427), `size.het1.d20.gl03` (0.0523), `size.het5.d20.gl01` (0.1077), `size.het5.d20.gl02` (0.1650), `size.het5.d20.gl03` (0.1990). There this rule does not keep the one-sided error at the nominal level. Largest rate 0.1990 (Monte Carlo standard error 0.0073) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025.
- **Three-condition rule**: the rejection rate was at or below the limit in 6 of 6 scenarios with unequal effects and a shared guideline component. Largest rate 0.0173 (Monte Carlo standard error 0.0024) in `size.het5.d20.gl03` (unequal guideline effects `het5`, guideline share 0.3); nominal 0.025. This describes the scenarios that were run; it is not a proof for other nulls.
<!-- END design_sim:size_summary -->

<!-- BEGIN design_sim:power_summary (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
- **Two-condition rule** (the alternative; not the rule in `configs/cuespec.yaml`): power between 0.077 in `power.nested.d20.gl01.e03` (discordance 0.20, guideline share 0.1, family and item components, true difference 0.03) and 0.983 in `power.plain.d10.gl00.e08` (discordance 0.10, guideline share 0.0, true difference 0.08), over the power scenarios whose power is not fixed by construction (42 of 48).
- **Three-condition rule** (the rule in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): power between 0.032 in `power.plain.d20.gl03.e03` (discordance 0.20, guideline share 0.3, true difference 0.03) and 0.983 in `power.plain.d10.gl00.e08` (discordance 0.10, guideline share 0.0, true difference 0.08), over the power scenarios whose power is not fixed by construction (42 of 48).
- The three-condition rule rejects only where the two-condition rule rejects, so its power is never higher. Largest difference 0.212 in `power.plain.d20.gl03.e10` (discordance 0.20, guideline share 0.3, true difference 0.10): 0.538 against 0.326. Median difference over these scenarios 0.067; no difference in 3 of 42.
<!-- END design_sim:power_summary -->

AI recommendation (not a decision): A1. Reason: the decision of the session is read once, and the error rate of the rule that is filed should not rest on the assumption that every guideline has the same true difference. The price is the loss of power shown in the last line above and in the table of section 7.2. If the author prefers A2, the sentence above states its limit.

**Decision B: level of the four A/A intervals (`controls.aa.level`).**

- Option B1, `0.9875` (configured now): four intervals, at nominal coverage at most 0.05 of sessions with nothing wrong fail.
- Option B2, `0.95`: the rule of this spec on 23 December 2026. Section 8 then states the simulated share of sessions with nothing wrong that end at F0.

Numbers of both options (written from `results/cue/design_sim.json`):

<!-- BEGIN design_sim:aa_summary (written from results/cue/design_sim.json by scripts/analysis/cuespec_design_sim.py --fill; not typed by hand) -->
- **Four intervals at level 0.95** (the alternative; not the level in `configs/cuespec.yaml`): share of simulated sessions with repeat noise only in which the control failed: q = 0.02: 0.120 (Monte Carlo standard error 0.010); q = 0.05: 0.162 (Monte Carlo standard error 0.012); q = 0.20: 0.130 (Monte Carlo standard error 0.011).
- **Four intervals at level 0.9875** (the level in `configs/cuespec.yaml`, there as an AI recommendation that awaits the author's decision): share of simulated sessions with repeat noise only in which the control failed: q = 0.02: 0.011 (Monte Carlo standard error 0.003); q = 0.05: 0.032 (Monte Carlo standard error 0.006); q = 0.20: 0.039 (Monte Carlo standard error 0.006).
<!-- END design_sim:aa_summary -->

AI recommendation (not a decision): B1. Reason: a failed A/A control ends the only run with sentence F0, so a control that fails often with nothing wrong costs the whole session. The wider intervals detect a real shift between A0 and A0b less often; that is the price.

### 12.2 Other open points

1. Approval of GI, EX, EN (`sentences_approved` in `configs/cuespec.yaml`; only the author sets it). EN is a minimal pair of EX; an alternative without "nước ngoài": `..., không theo bất kỳ nguồn nào khác, ...`.
2. Cell code `EN` equals the upper-cased language code: never lower-case cell codes.
3. D7 names no consequence for a failed A/A control: step 0 and F0 are this spec's choice, as is the bridge unit.
4. "Seeded order 20261001" is read as the shuffle of the sorted H1 ids (measured: the PC and extension order, not these atoms' order in the main queue).
5. Sentence S1 begins "In one T4 session". The runner can continue a model in a later Kaggle session under the same plan record, and the analysis does not read how many sessions a model took. If a model needs more than one session, S1 as fixed is not true. The plan text treats this as a deviation that is reported with the number of sessions; the author may prefer other words for S1 before filing (a change of S1 changes the module, the test and this section together).
6. The grader's ask-back rule gives label 1 only when `condition == "A0"` (`grade.py:694`, `:731`); under GI the same answer is label 6.
7. Not fixed here: who extracts `needs_llm` answers; which stored extraction files the bridge passes.
8. The plan record binds the files of `experiments/cue/inputs/`, the plan text and `configs/cuespec.yaml`. It does not bind `data/runs/main/posctl/index.jsonl` (the cue keys) or the stored bridge inputs (finding A.9, last bullet): a change of those files between filing and analysis is not detected by the record.
9. A session that was continued with the runner flag `--accept-new-plan-record` is NOT READY in the analysis. This is the choice of an AI agent (audit report, section 3.4); the author confirms or changes it.
10. In the state `exploratory_plan` the first sentence is LEAD ("pre-specified robustness analysis") and the status text says that the sequence is reported as exploratory. This follows D8; the author may want one wording for both.

## 13. Changes

24 December 2026, by an AI agent (Claude Fable 5.2, statistician role); no person has checked them. Nothing was run on a model.

- Banner "Sections 7 to 9 are behind the code" removed: sections 7 to 9 now describe `src/vnsoc/analysis/cuespec.py` and `configs/cuespec.yaml` as they are.
- Section 6: how a cut-off answer, a missing answer and an extraction are treated (as the code does; no change of an outcome).
- Section 7: the three-condition rule as the configured rule and the two-condition rule as the alternative (finding A.1); simulated error rates and power of both, written from `results/cue/design_sim.json` (24 size scenarios, six of them new: unequal guideline effects with a shared guideline component; 48 power scenarios); the sequence with the plan-record condition and the status "estimate only"; the two PX counts, the split C2 and the cut-off counts as descriptive outputs (finding A.8).
- Section 8: the A/A control at the configured level with the simulated false-stop rates of both levels (finding A.2); the positive control named; the bridge on all session pairs (finding A.7); the order "controls first".
- Section 9: the four wording states, the late-plan state included (finding A.4); sentence strings equal to the module (`|en`, `.prop`; finding A.11).
- Section 10: the simulation script is a second caller of `numbers.put` (finding A.12); the list of registry keys completed (PX counts, split C2, cut-off counts, A/A level, decisions, design keys).
- Section 12: two decisions for the author (A: rule; B: A/A level), each with both options, the simulated numbers and the AI recommendation; open point 5 of 23 December (no simulation) is closed; four points added from the audit of 24 December.
